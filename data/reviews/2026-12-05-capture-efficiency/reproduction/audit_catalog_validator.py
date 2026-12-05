#!/usr/bin/env python3
"""Compare the source catalog builder's actual validation with the stored inventory.

Imports only pure parser/schema diagnostic functions; never calls build/write.
No source tree writes, including .pyc. Output is confined outside the repo.
"""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import subprocess
import sys
sys.dont_write_bytecode=True


def ptr_get(obj,p):
    if not p:return obj
    for part in p[1:].split('/'):
        part=part.replace('~1','/').replace('~0','~')
        obj=obj[int(part)] if isinstance(obj,list) else obj[part]
    return obj


def no_enum(v):
    if isinstance(v,dict):return {k:no_enum(c) for k,c in v.items() if k!='enum'}
    if isinstance(v,list):return [no_enum(c) for c in v]
    return v


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path('/home/ubuntu/pcsdbx-current'))
    p.add_argument('--output-dir',type=Path,default=Path('/home/ubuntu/pcsdbx-schema-audit'))
    p.add_argument('--expected-revision',default='b3cf34a1fa6b0a61efeea3dfade31b4034c73ca3')
    args=p.parse_args(); root=args.root.resolve(); out=args.output_dir.resolve()
    assert not out.is_relative_to(root)
    rev=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
    assert rev==args.expected_revision
    modpath=root/'scripts/build_cognitive_catalog.py'
    spec=importlib.util.spec_from_file_location('readonly_catalog_validator',modpath)
    builder=importlib.util.module_from_spec(spec); spec.loader.exec_module(builder)
    schema=json.loads((root/'scripts/validation/listing_schema.json').read_bytes())
    inv=json.loads((root/'data/reviews/2026-12-05/schema_failure_inventory.json').read_bytes())
    invmap={v['source_path']:v['diagnostics'] for v in inv}
    src=deepcopy(schema); del src['properties']['metadata']['properties']['data_source']['enum']
    cat=deepcopy(schema); cat['required'].remove('category_id')
    both=deepcopy(src); both['required'].remove('category_id')
    scenarios={'baseline':schema,'remove_only_data_source_enum':src,'remove_only_category_id_required':cat,'remove_both':both,'remove_all_enum_checks':no_enum(schema)}
    counters={k:{'valid_parseable_files':0,'still_failing_parseable_files':0,'unchanged_parse_errors':0,'still_failing_all_files':0,'newly_valid_vs_baseline':0,'newly_valid_paths':[]} for k in scenarios}
    buckets=defaultdict(lambda:defaultdict(lambda:{'paths':set(),'occurrences':0}))
    codes=defaultdict(set); group_files=defaultdict(set); signatures=Counter(); error_counts=Counter()
    formats=defaultdict(lambda:defaultdict(set)); types=defaultdict(lambda:defaultdict(set)); extras=defaultdict(set); required=defaultdict(set)
    match=True; diffs=[]; parse=[]; duplicate=[]; base_valid=[]; manifests={}
    file_records=[]; only=defaultdict(list)
    for path in sorted((root/'listings').rglob('*.json')):
        rel=path.relative_to(root).as_posix(); raw=path.read_bytes(); manifests[rel]=hashlib.sha256(raw).hexdigest()
        obj,pe=builder.parse_source(raw)
        if any(e['code']=='parse_error' for e in pe):
            parse.append({'source_path':rel,'diagnostics':pe}); es=pe
            for c in counters.values():c['unchanged_parse_errors']+=1;c['still_failing_all_files']+=1
        else:
            if pe:duplicate.append({'source_path':rel,'diagnostics':pe})
            es=pe+builder.schema_diagnostics(obj,schema)
            if not es:base_valid.append(rel)
            for name,s in scenarios.items():
                curr=es if name=='baseline' else pe+builder.schema_diagnostics(obj,s)
                c=counters[name]
                if curr:c['still_failing_parseable_files']+=1;c['still_failing_all_files']+=1
                else:
                    c['valid_parseable_files']+=1
                    if es:c['newly_valid_vs_baseline']+=1;c['newly_valid_paths'].append(rel)
        sorted_es=sorted(es,key=lambda e:(e['field'],e['code'],e['message']))
        if sorted_es!=invmap.get(rel,[]):match=False;diffs.append({'source_path':rel,'actual':sorted_es,'inventory':invmap.get(rel,[])})
        groups=set()
        for e in es:
            code=e['code'];field=e['field']; codes[code].add(rel);error_counts[code]+=1
            try:v=builder.json_safe(ptr_get(obj,field))
            except (KeyError,TypeError,ValueError,IndexError):v=None
            family='/'+field.split('/')[1]+'/*' if reindex(field) else field
            group=code+':'+family if code in {'enum','required','format','type'} else code
            groups.add(group)
            if code=='enum':
                val=json.dumps(v,sort_keys=True,ensure_ascii=False);b=buckets[family][val];b['paths'].add(rel);b['occurrences']+=1
            if code=='format':formats[field][json.dumps(v,sort_keys=True,ensure_ascii=False)].add(rel)
            if code=='type':types[family][json.dumps(v,sort_keys=True,ensure_ascii=False)].add(rel)
            if code=='additionalProperties':extras[field].add(rel)
            if code=='required':required[field].add(rel)
        for g in groups:group_files[g].add(rel)
        if groups:signatures[tuple(sorted(groups))]+=1
        if es:
            for g in groups:
                if groups=={g}:only[g].append(rel)
        file_records.append({'source_path':rel,'source_sha256':manifests[rel],'diagnostics':es,'groups':sorted(groups)})
    assert all(hashlib.sha256((root/k).read_bytes()).hexdigest()==v for k,v in manifests.items())
    enum_rows=[]
    for field,bs in sorted(buckets.items()):
        for val,b in sorted(bs.items(),key=lambda kv:(-len(kv[1]['paths']),kv[0])):
            enum_rows.append({'field':field,'value':json.loads(val),'files':len(b['paths']),'occurrences':b['occurrences'],'example_paths':sorted(b['paths'])[:3]})
    result={'revision':rev,'root':str(root),'builder_sha256':hashlib.sha256(modpath.read_bytes()).hexdigest(),
        'inventory_exact_match':match,'inventory_mismatches':diffs,'valid_files':len(base_valid),'valid_paths':base_valid,'parse_errors':parse,'duplicate_keys':duplicate,
        'counterfactuals':counters,'failure_files_by_code':{k:len(v) for k,v in sorted(codes.items())},'error_counts_by_code':dict(sorted(error_counts.items())),
        'root_groups':[{'group':g,'files':len(v)} for g,v in sorted(group_files.items(),key=lambda kv:(-len(kv[1]),kv[0]))],
        'root_exact_signatures':[{'groups':list(k),'files':n} for k,n in signatures.most_common()],
        'root_pairwise_cooccurrence':[{'a':a,'b':b,'files':len(group_files[a]&group_files[b])} for a,b in itertools.combinations(sorted(group_files),2) if group_files[a]&group_files[b]],
        'enum_values':enum_rows,'enum_summary':[{'field':f,'files':len(set().union(*(b['paths'] for b in bs.values()))),'occurrences':sum(b['occurrences'] for b in bs.values()),'distinct_invalid_values':len(bs)} for f,bs in buckets.items()],
        'format_values':[{'field':f,'value':json.loads(v),'files':len(paths),'example_paths':sorted(paths)[:3]} for f,vs in formats.items() for v,paths in sorted(vs.items(),key=lambda kv:(-len(kv[1]),kv[0]))],
        'type_values':[{'field':f,'value':json.loads(v),'files':len(paths),'example_paths':sorted(paths)[:3]} for f,vs in types.items() for v,paths in vs.items()],
        'additional_properties':[{'field':f,'files':len(paths),'example_paths':sorted(paths)[:3]} for f,paths in sorted(extras.items(),key=lambda kv:(-len(kv[1]),kv[0]))],
        'required':[{'field':f,'files':len(paths)} for f,paths in sorted(required.items(),key=lambda kv:(-len(kv[1]),kv[0]))],
        'only_one_root_group':{k:{'files':len(v),'paths':v} for k,v in only.items()}}
    out.mkdir(parents=True,exist_ok=True)
    (out/'catalog_validator_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    with (out/'catalog_file_failures.jsonl').open('w') as s:
        for r in file_records:s.write(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n')
    print(json.dumps({'inventory_exact_match':match,'failure_files_by_code':result['failure_files_by_code'],
        'enum_summary':result['enum_summary'],'counterfactuals':{k:{kk:vv for kk,vv in v.items() if kk!='newly_valid_paths'} for k,v in counters.items()},
        'format_values':result['format_values']},indent=2))


def reindex(field):
    parts=field.split('/')
    return len(parts)==3 and parts[-1].isdigit()


if __name__=='__main__':main()
