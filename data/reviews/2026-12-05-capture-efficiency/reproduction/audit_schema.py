#!/usr/bin/env python3
"""Reproduce PCSDBX schema quarantine causes without writing to the source tree.

Run using /home/ubuntu/pcsdbx-venv/bin/python. Counterfactual schema changes and
optional-record normalization happen exclusively on deep-copied in-memory data.
File counts are distinct source paths, never the sum of overlapping errors.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import csv
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from jsonschema import Draft7Validator, FormatChecker


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pointer(parts):
    return ''.join('/' + str(p).replace('~', '~0').replace('/', '~1') for p in parts)


def serial(v):
    return json.dumps(v, sort_keys=True, ensure_ascii=False)


def jtype(v):
    if v is None: return 'null'
    if isinstance(v, bool): return 'boolean'
    if isinstance(v, dict): return 'object'
    if isinstance(v, list): return 'array'
    if isinstance(v, str): return 'string'
    if isinstance(v, int): return 'integer'
    return 'number'


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def write_csv(path, rows, columns):
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, columns)
        writer.writeheader()
        writer.writerows({k: serial(v) if isinstance(v, (dict, list)) else v for k,v in row.items()} for row in rows)


def parse(raw):
    duplicates = []
    def pairs(items):
        d = {}
        for k,v in items:
            if k in d: duplicates.append(k)
            d[k] = v
        return d
    def reject(v):
        raise ValueError('Non-JSON numeric constant: ' + v)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=reject), duplicates


def no_enums(obj):
    if isinstance(obj, dict):
        return {k:no_enums(v) for k,v in obj.items() if k != 'enum'}
    if isinstance(obj, list): return [no_enums(v) for v in obj]
    return obj


def atomic_errors(errors):
    """Expand root required/additionalProperties; split duplicate array indices.

    Preserve raw jsonschema errors elsewhere; the atomic form is used to compare
    the inventory's per-extra-property / per-duplicate-item diagnostics.
    """
    out=[]
    for e in errors:
        base={'code':e.validator, 'field':pointer(e.absolute_path),
              'schema_path':pointer(e.absolute_schema_path), 'message':e.message,
              'actual':e.instance, 'actual_type':jtype(e.instance), 'constraint':e.validator_value}
        if e.validator == 'required' and isinstance(e.instance, dict):
            # jsonschema emits one error per missing key; extract that key only.
            match=re.match(r"^'(.*)' is a required property$", e.message)
            if not match: raise RuntimeError('Unexpected required message: '+e.message)
            key=match.group(1)
            out.append({**base, 'field':pointer(tuple(e.absolute_path)+(key,)), 'actual':None, 'actual_type':'missing'})
        elif e.validator == 'additionalProperties' and isinstance(e.instance, dict):
            props=e.schema.get('properties',{})
            patterns=e.schema.get('patternProperties',{})
            for k in sorted(e.instance):
                if k not in props and not any(re.search(p,k) for p in patterns):
                    out.append({**base, 'field':pointer(tuple(e.absolute_path)+(k,)), 'actual':e.instance[k], 'actual_type':jtype(e.instance[k])})
        elif e.validator == 'uniqueItems' and isinstance(e.instance,list):
            seen=set()
            for i,v in enumerate(e.instance):
                key=serial(v)
                if key in seen:
                    out.append({**base,'field':pointer(tuple(e.absolute_path)+(i,)), 'actual':v, 'actual_type':jtype(v)})
                seen.add(key)
        else: out.append(base)
    return sorted(out, key=lambda e:(e['field'],e['code'],e['schema_path']))


def root_group(e):
    if e['code']=='enum':
        if e['field'].startswith('/tags/'): return 'enum:tags'
        return 'enum:'+e['field'].lstrip('/')
    if e['code']=='required': return 'required:'+e['field'].lstrip('/')
    if e['code'] in {'type','format'}: return e['code']+':'+e['field'].lstrip('/')
    return e['code']


def selected_safe_class(e, commercial_fields):
    if e['code']=='enum' and e['field']=='/metadata/data_source': return 'data_source_enum'
    if e['code']=='required' and e['field']=='/category_id': return 'category_id_required'
    if e['code']=='format' and e['field'] in {'/email','/website'} and isinstance(e['actual'],str) and not e['actual'].strip(): return 'blank_optional_contact'
    if e['code']=='additionalProperties' and e['field'].lstrip('/') in commercial_fields: return 'extra_commercial_field'
    return 'other'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path('/home/ubuntu/pcsdbx-current'))
    p.add_argument('--schema-path',type=Path,default=Path('scripts/validation/listing_schema.json'))
    p.add_argument('--listings-path',type=Path,default=Path('listings'))
    p.add_argument('--inventory-path',type=Path,default=Path('data/reviews/2026-12-05/schema_failure_inventory.json'))
    p.add_argument('--measurement-path',type=Path,default=Path('data/reviews/2026-12-05/measurement.json'))
    p.add_argument('--expected-revision',default='b3cf34a1fa6b0a61efeea3dfade31b4034c73ca3')
    p.add_argument('--output-dir',type=Path,default=Path('/home/ubuntu/pcsdbx-schema-audit'))
    args=p.parse_args()
    root=args.root.resolve(); out=args.output_dir.resolve()
    if out.is_relative_to(root): p.error('Output directory must be outside the repository')
    git=lambda *a:subprocess.check_output(['git','-C',str(root),*a],text=True).strip()
    rev=git('rev-parse','HEAD')
    if rev != args.expected_revision: p.error('HEAD differs from --expected-revision: '+rev)
    status_before=git('status','--porcelain=v1')
    sp=root/args.schema_path; ip=root/args.inventory_path; mp=root/args.measurement_path
    schema=json.loads(sp.read_bytes()); inventory=json.loads(ip.read_bytes()); measurement=json.loads(mp.read_bytes())
    initial_input_hashes={path.relative_to(root).as_posix():digest(path.read_bytes()) for path in [sp,ip,mp]}
    Draft7Validator.check_schema(schema)
    if 'uri' not in FormatChecker().checkers:
        p.error('URI support is missing: rerun with PYTHONPATH=/home/ubuntu/pcsdbx-schema-audit/deps; see audit-local requirements.txt')
    sc_source=deepcopy(schema); del sc_source['properties']['metadata']['properties']['data_source']['enum']
    sc_category=deepcopy(schema); sc_category['required'].remove('category_id')
    sc_both=deepcopy(sc_source); sc_both['required'].remove('category_id')
    scenarios={'baseline':schema,'remove_only_data_source_enum':sc_source,
               'remove_only_category_id_required':sc_category,'remove_both':sc_both,
               'remove_all_enum_checks':no_enums(schema)}
    validators={k:Draft7Validator(s, format_checker=FormatChecker()) for k,s in scenarios.items()}
    # Explicit analysis cohort, not an authoritative commercial schema proposal.
    commercial_fields={'products','geographic_coverage','lead_time','moq','pricing_tier',
                       'pricing_intelligence','product_categories'}
    files=sorted((root/args.listings_path).rglob('*.json'))
    invmap={r['source_path']:r for r in inventory}
    codes=defaultdict(set); code_errors=Counter(); fields=defaultdict(set)
    enum_buckets=defaultdict(lambda:defaultdict(lambda:{'files':set(),'occurrences':0,'examples':[]}))
    extras=defaultdict(lambda:{'files':set(),'types':Counter(),'examples':[]})
    required=defaultdict(set); format_examples=[]; type_examples=[]; parse_errors=[]
    source_values=defaultdict(lambda:{'files':set(),'invalid_files':set(),'schema_invalid_files':set(),'examples':[]})
    group_sets={}; signatures=Counter(); keyword_signatures=Counter(); file_records=[]
    failed_by_scenario={k:set() for k in scenarios}; scenario_error_count=Counter()
    mismatches=[]; duplicate_keys=[]; snapshots={}
    only_cohorts=defaultdict(list); subset_combinations=Counter(); normalized_subset_pass=[]
    normal_after_pass=[]; schema_versions=Counter(); raw_extra_names=Counter()
    for index,path in enumerate(files,1):
        rel=path.relative_to(root).as_posix(); raw=path.read_bytes(); snapshots[rel]=digest(raw)
        try: obj,dups=parse(raw)
        except (ValueError,UnicodeError) as exc:
            item={'source_path':rel,'source_sha256':digest(raw),'message':str(exc)}
            if isinstance(exc,json.JSONDecodeError):
                lines=raw.decode('utf-8').splitlines()
                item.update({'line':exc.lineno,'column':exc.colno,'char_offset':exc.pos,
                             'context':[{'line':n,'text':lines[n-1]} for n in range(max(1,exc.lineno-2),min(len(lines),exc.lineno+2)+1)]})
            parse_errors.append(item); codes['parse_error'].add(rel)
            file_records.append({'source_path':rel,'source_sha256':digest(raw),'parseable':False,'errors':[{'code':'parse_error','field':'','message':str(exc)}]})
            continue
        if dups: duplicate_keys.append({'source_path':rel,'duplicate_keys':dups})
        if isinstance(obj,dict): schema_versions[serial(obj.get('schema_version','__MISSING__'))]+=1
        raw_errors=list(validators['baseline'].iter_errors(obj)); errors=atomic_errors(raw_errors)
        for name,v in validators.items():
            es=raw_errors if name=='baseline' else list(v.iter_errors(obj))
            if es: failed_by_scenario[name].add(rel)
            scenario_error_count[name]+=len(es)
        for e in errors:
            codes[e['code']].add(rel); code_errors[e['code']]+=1
            fields[(e['code'],e['field'])].add(rel)
            if e['code']=='required': required[e['field']].add(rel)
            if e['code']=='enum':
                field='/tags/*' if e['field'].startswith('/tags/') else e['field']
                b=enum_buckets[field][serial(e['actual'])]
                b['files'].add(rel); b['occurrences']+=1
                if len(b['examples'])<3: b['examples'].append({'source_path':rel,'field':e['field']})
            if e['code']=='additionalProperties':
                b=extras[e['field']]; b['files'].add(rel); b['types'][e['actual_type']]+=1
                if len(b['examples'])<3: b['examples'].append({'source_path':rel,'actual':e['actual']})
            if e['code']=='format': format_examples.append({'source_path':rel,**e,'blank_string':isinstance(e['actual'],str) and not e['actual'].strip()})
            if e['code']=='type': type_examples.append({'source_path':rel,**e})
        ks={e['code'] for e in errors}; gs={root_group(e) for e in errors}
        group_sets[rel]=gs
        if errors:
            keyword_signatures[tuple(sorted(ks))]+=1; signatures[tuple(sorted(gs))]+=1
        original={(e['code'],e['field']) for e in invmap.get(rel,{}).get('diagnostics',[])}
        now={(e['code'],e['field']) for e in errors}
        if original != now: mismatches.append({'source_path':rel,'only_inventory':sorted(original-now),'only_jsonschema':sorted(now-original)})
        if isinstance(obj,dict):
            md=obj.get('metadata')
            value=md.get('data_source','__MISSING__') if isinstance(md,dict) else '__MISSING__'
            b=source_values[serial(value)]; b['files'].add(rel)
            if any(e['code']=='enum' and e['field']=='/metadata/data_source' for e in errors): b['invalid_files'].add(rel)
            if errors: b['schema_invalid_files'].add(rel)
            if len(b['examples'])<3: b['examples'].append(rel)
        labels={selected_safe_class(e,commercial_fields) for e in errors}
        if errors:
            for c in ['data_source_enum','category_id_required','blank_optional_contact','extra_commercial_field']:
                if labels=={c}: only_cohorts['only_'+c].append(rel)
            if 'other' not in labels:
                only_cohorts['only_union_of_four_classes'].append(rel)
                subset_combinations[tuple(sorted(labels))]+=1
                normalized_subset_pass.append(rel)
        # Additional optional counterfactual: omit only blank optional top-level email/website,
        # remove source enum + category requirement, and allow only this explicit extra-field set.
        # No mutation of obj or original schemas and no writes of normalized listings.
        norm=deepcopy(obj); s=deepcopy(sc_both)
        if isinstance(norm,dict):
            for k in ['email','website']:
                if isinstance(norm.get(k),str) and not norm[k].strip(): del norm[k]
            for k in commercial_fields:
                s['properties'][k]={}
        if not list(Draft7Validator(s,format_checker=FormatChecker()).iter_errors(norm)):
            normal_after_pass.append(rel)
        file_records.append({'source_path':rel,'source_sha256':digest(raw),'parseable':True,'validation_status':'invalid' if errors else 'valid',
            'raw_jsonschema_error_count':len(raw_errors),'atomic_error_count':len(errors),'codes':sorted(ks),'groups':sorted(gs),
            'scenario_valid':{name:rel not in failed_by_scenario[name] for name in scenarios},'errors':errors})
        if index%250==0: print(f'Validated {index}/{len(files)} source files',flush=True)
    snapshots.update(initial_input_hashes)
    changed=[rel for rel,h in snapshots.items() if digest((root/rel).read_bytes())!=h]
    status_after=git('status','--porcelain=v1')
    assert not changed, changed
    assert git('rev-parse','HEAD')==rev
    parseable=len(files)-len(parse_errors); base=failed_by_scenario['baseline']
    counterfactuals={name:{'parseable_files':parseable,'valid_parseable_files':parseable-len(failed),
        'still_failing_parseable_files':len(failed),'unchanged_parse_errors':len(parse_errors),
        'still_failing_all_files':len(failed)+len(parse_errors),
        'newly_valid_vs_baseline':len(base-failed),'raw_jsonschema_error_count':scenario_error_count[name],
        'newly_valid_paths':sorted(base-failed)} for name,failed in failed_by_scenario.items()}
    enum_rows=[]
    for field,buckets in sorted(enum_buckets.items()):
        for val,b in sorted(buckets.items(),key=lambda kv:(-len(kv[1]['files']),kv[0])):
            enum_rows.append({'field':field,'value':json.loads(val),'files':len(b['files']),'occurrences':b['occurrences'],'examples':b['examples']})
    enum_summary=[]
    for field,buckets in sorted(enum_buckets.items()):
        paths=set().union(*(b['files'] for b in buckets.values()))
        enum_summary.append({'field':field,'files':len(paths),'error_occurrences':sum(b['occurrences'] for b in buckets.values()),'distinct_invalid_values':len(buckets)})
    extra_rows=[{'field':k,'files':len(v['files']),'actual_type_counts':dict(v['types']),'examples':v['examples']} for k,v in sorted(extras.items(),key=lambda kv:(-len(kv[1]['files']),kv[0]))]
    format_summary=[]
    for key,grp in itertools.groupby(sorted(format_examples,key=lambda e:(e['field'],e['constraint'])),key=lambda e:(e['field'],e['constraint'])):
        rows=list(grp)
        counts=Counter(serial(e['actual']) for e in rows)
        format_summary.append({'field':key[0],'format':key[1],'files':len({e['source_path'] for e in rows}),
            'blank_files':len({e['source_path'] for e in rows if e['blank_string']}),
            'actual_values':[{'value':json.loads(v),'files':n,'example_paths':[e['source_path'] for e in rows if serial(e['actual'])==v][:3]} for v,n in counts.most_common()]})
    type_summary=[]
    ts=defaultdict(list)
    for e in type_examples: ts[(e['field'],serial(e['constraint']),e['actual_type'])].append(e)
    for (field,expected,actual),es in sorted(ts.items()):
        type_summary.append({'field':field,'expected':json.loads(expected),'actual_type':actual,'files':len({e['source_path'] for e in es}),'error_occurrences':len(es),'examples':es[:3]})
    group_files=defaultdict(set)
    for rel,gs in group_sets.items():
        for g in gs:group_files[g].add(rel)
    pairwise=[{'a':a,'b':b,'files':len(group_files[a]&group_files[b])} for a,b in itertools.combinations(sorted(group_files),2) if group_files[a]&group_files[b]]
    keyword_pairwise=[{'a':a,'b':b,'files':len(codes[a]&codes[b])} for a,b in itertools.combinations(sorted(codes),2) if codes[a]&codes[b]]
    source_rows=[{'value':json.loads(v),'files':len(b['files']),'invalid_enum_files':len(b['invalid_files']),'baseline_invalid_files':len(b['schema_invalid_files']),'example_paths':b['examples']} for v,b in sorted(source_values.items(),key=lambda kv:(-len(kv[1]['files']),kv[0]))]
    cohorts={k:{'files':len(v),'paths':v} for k,v in only_cohorts.items()}
    for c in ['data_source_enum','category_id_required','blank_optional_contact','extra_commercial_field']:
        cohorts.setdefault('only_'+c,{'files':0,'paths':[]})
    cohorts['commercial_field_allowlist']=sorted(commercial_fields)
    cohorts['union_exact_signatures']=[{'classes':list(k),'files':n} for k,n in subset_combinations.most_common()]
    cohorts['union_counterfactual']={'valid_parseable_files':len(normal_after_pass),'newly_valid_vs_baseline':len(set(normal_after_pass)&base),'still_failing_parseable_files':parseable-len(normal_after_pass),'still_failing_all_files':len(files)-len(normal_after_pass),'note':'Diagnostic experiment only: allowlisted commercial extra names untyped; never a production recommendation.'}
    invcodes=defaultdict(set)
    for r in inventory:
        for e in r['diagnostics']:invcodes[e['code']].add(r['source_path'])
    results={'audit_version':'1.0.0','generated_utc':datetime.now(timezone.utc).isoformat(),'root':str(root),'revision':rev,
        'parameters':{k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()},
        'runtime':{'python':sys.version,'jsonschema':importlib.metadata.version('jsonschema'),'validator':'Draft7Validator','format_checker':'jsonschema.FormatChecker()',
                   'enabled_formats':sorted(FormatChecker().checkers),'rfc3986-validator':importlib.metadata.version('rfc3986-validator')},
        'provenance':{'input_sha256':{str(path.relative_to(root)):digest(path.read_bytes()) for path in [sp,ip,mp]},
           'listing_manifest_sha256':digest(serial(sorted((k,v) for k,v in snapshots.items() if k.startswith(args.listings_path.as_posix()+'/'))).encode()),
           'measurement_reviewed_pr_commit':measurement.get('reviewed_pr_commit'),'measurement_dataset_version':measurement.get('dataset_version'),
           'git_status_before':status_before,'git_status_after':status_after,'source_hash_changes':changed},
        'totals':{'listing_files':len(files),'parseable_files':parseable,'parse_errors':len(parse_errors),'valid_files':parseable-len(base),'parseable_invalid_files':len(base),'quarantined_files':len(base)+len(parse_errors)},
        'inventory_comparison':{'inventory_failure_files':len(inventory),'inventory_failure_files_by_code':{k:len(v) for k,v in sorted(invcodes.items())},
            'inventory_vs_jsonschema_diagnostic_mismatches':mismatches,'parse_error_inventory_paths_match':set(r['source_path'] for r in inventory if any(e['code']=='parse_error' for e in r['diagnostics']))=={e['source_path'] for e in parse_errors}},
        'failure_files_by_code':{k:len(v) for k,v in sorted(codes.items())},'atomic_error_counts_by_code':dict(sorted(code_errors.items())),
        'failure_files_by_field':[{'code':c,'field':f,'files':len(v)} for (c,f),v in sorted(fields.items(),key=lambda kv:(kv[0][0],-len(kv[1]),kv[0][1]))],
        'root_cause_groups':[{'group':g,'files':len(v)} for g,v in sorted(group_files.items(),key=lambda kv:(-len(kv[1]),kv[0]))],
        'root_cause_exact_signatures':[{'groups':list(k),'files':n} for k,n in signatures.most_common()],
        'keyword_exact_signatures':[{'codes':list(k),'files':n} for k,n in keyword_signatures.most_common()],
        'root_cause_pairwise_cooccurrence':pairwise,'keyword_pairwise_cooccurrence':keyword_pairwise,
        'invalid_enum_summary':enum_summary,'invalid_enum_values':enum_rows,'data_source_values':source_rows,
        'additional_properties':extra_rows,'missing_required_fields':[{'field':k,'files':len(v),'example_paths':sorted(v)[:3]} for k,v in sorted(required.items(),key=lambda kv:(-len(kv[1]),kv[0]))],
        'format_summary':format_summary,'type_summary':type_summary,'parse_errors':parse_errors,'duplicate_keys':duplicate_keys,
        'schema_version_distribution':dict(schema_versions),'counterfactuals':counterfactuals,'only_failure_cohorts':cohorts,
        'semantics':'Schema validity and source labels are structural assertions only, not evidence of authenticity, supplier identity, availability or commercial trust.'}
    out.mkdir(parents=True,exist_ok=True)
    dump(out/'results.json',results)
    dump(out/'counterfactuals.json',counterfactuals); dump(out/'cohorts.json',cohorts)
    dump(out/'parse_errors.json',parse_errors); dump(out/'source_values.json',source_rows)
    dump(out/'format_type_examples.json',{'format':format_examples,'type':type_examples})
    with (out/'file_failures.jsonl').open('w',encoding='utf-8') as stream:
        for r in file_records:stream.write(serial(r)+'\n')
    write_csv(out/'file_audit.csv',[{k:r.get(k) for k in ['source_path','source_sha256','parseable','validation_status','raw_jsonschema_error_count','atomic_error_count','codes','groups','scenario_valid']} for r in file_records],['source_path','source_sha256','parseable','validation_status','raw_jsonschema_error_count','atomic_error_count','codes','groups','scenario_valid'])
    write_csv(out/'invalid_enum_values.csv',enum_rows,['field','value','files','occurrences','examples'])
    write_csv(out/'additional_properties.csv',extra_rows,['field','files','actual_type_counts','examples'])
    dump(out/'input_hashes.json',snapshots)
    print(json.dumps({'totals':results['totals'],'counterfactuals':{k:{kk:vv for kk,vv in v.items() if kk!='newly_valid_paths'} for k,v in counterfactuals.items()},'diagnostic_mismatch_count':len(mismatches),'files_by_code':results['failure_files_by_code'],'outputs':str(out)},indent=2))


if __name__=='__main__':main()
