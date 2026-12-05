#!/usr/bin/env python3
"""Read-only measurements against PR244's frozen catalog; no supplier facts verified."""
import argparse
import collections
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--root', type=Path, default=Path.cwd())
parser.add_argument('--output-dir', type=Path, default=Path('/tmp/pcsdbx-pricing-analysis'))
args = parser.parse_args()
root = args.root.resolve()
out = args.output_dir.resolve()
out.mkdir(parents=True, exist_ok=True)
raw = (root / 'data/cognitive/catalog.json').read_bytes()
catalog = json.loads(raw)
suppliers = {s['id']: s for s in catalog['suppliers']}
# Numeric currency indicators are discovery evidence only, not supplier-issued quotes.
numeric_price = re.compile(r'(?:[$€£]|\b(?:USD|EUR|GBP|ZAR|RMB|CNY)\b)\s*\d[\d.,]*(?:\s*[-–]\s*\d[\d.,]*)?|\b\d[\d.,]*\s*(?:USD|EUR|GBP|ZAR|RMB|CNY)\b', re.I)
placeholders = {'', 'unknown', 'n/a', 'na', 'none', 'not available', 'not specified', 'contact for quotes', 'contact for quote', 'contact supplier', 'on request', 'upon request'}

def leaves(v, path=()):
    if isinstance(v, dict):
        for k, child in v.items():
            yield from leaves(child, path + (str(k),))
    elif isinstance(v, list):
        for index, child in enumerate(v):
            yield from leaves(child, path + (str(index),))
    else:
        yield path, v


def json_pointer(path):
    return ''.join('/' + p.replace('~', '~0').replace('/', '~1') for p in path)

rows = []
price_examples = []
failures = []
by_domain = collections.defaultdict(list)
for listing in catalog['listings']:
    payload = listing['source_payload']
    fields = []
    labels = []
    numeric = []
    if isinstance(payload, dict):
        for path, value in leaves(payload):
            price_key = any('pric' in p.lower() or 'quote' in p.lower() for p in path if not p.isdigit())
            if price_key and value not in (None, '', [], {}):
                fields.append({'pointer': json_pointer(path), 'value': value})
                if isinstance(value, str) and not numeric_price.search(value) and value.strip().casefold() not in placeholders:
                    labels.append({'pointer': json_pointer(path), 'value': value})
            if isinstance(value, str) and numeric_price.search(value):
                numeric.append({'pointer': json_pointer(path), 'value': value, 'matches': numeric_price.findall(value)})
    domain = listing['source_path'].split('/')[1]
    sid = listing['supplier_id']
    supplier = suppliers.get(sid, {})
    row = {
        'source_path': listing['source_path'], 'source_sha256': listing['source_sha256'],
        'listing_id': listing['id'], 'supplier_id': sid,
        'candidate_name': supplier.get('display_name'),
        'domain': domain, 'category_path': str(Path(listing['source_path']).parent).removeprefix('listings/'),
        'validation_status': listing['validation_status'],
        'source_status': payload.get('status') if isinstance(payload, dict) else None,
        'has_price_related_content': bool(fields), 'has_qualitative_price_content': bool(labels),
        'has_numeric_currency_text': bool(numeric),
        'has_numeric_price_indication': bool(numeric) and listing['source_path'] != 'listings/Raw_Materials/Prebiotics/bulksupplements_prebiotics.json',
        'has_structured_numeric_price_examples': isinstance(payload, dict) and isinstance(payload.get('pricing_intelligence'), dict) and bool(numeric_price.search(str(payload['pricing_intelligence'].get('price_examples', '')))),
        'has_any_price_indication': bool(labels) or (bool(numeric) and listing['source_path'] != 'listings/Raw_Materials/Prebiotics/bulksupplements_prebiotics.json'),
        'price_fields': fields, 'qualitative_labels': labels, 'numeric_currency_text': numeric,
        'has_top_level_pricing_tier': isinstance(payload, dict) and bool(payload.get('pricing_tier')),
        'has_product_highlights': isinstance(payload, dict) and bool(payload.get('product_highlights')),
        'has_products': isinstance(payload, dict) and bool(payload.get('products')),
    }
    rows.append(row)
    by_domain[domain].append(row)
    if fields or numeric:
        price_examples.append(row)
    if listing['diagnostics']:
        failures.append({'source_path': listing['source_path'], 'validation_status': listing['validation_status'], 'diagnostics': listing['diagnostics']})


def pct(n, d):
    return round(100 * n / d, 4) if d else None


def summarize(rs):
    ids = {r['supplier_id'] for r in rs if r['supplier_id']}
    named = {sid for sid in ids if suppliers[sid]['display_name']}
    result = {'listing_files': len(rs), 'parseable_files': sum(r['supplier_id'] is not None for r in rs), 'supplier_candidates': len(ids), 'named_supplier_candidates': len(named), 'unnamed_supplier_candidates': len(ids - named)}
    for field in ['has_price_related_content', 'has_qualitative_price_content', 'has_numeric_currency_text', 'has_numeric_price_indication', 'has_structured_numeric_price_examples', 'has_any_price_indication', 'has_top_level_pricing_tier', 'has_product_highlights', 'has_products']:
        selected = [r for r in rs if r[field]]
        selected_ids = {r['supplier_id'] for r in selected if r['supplier_id']}
        result[field] = {'listing_files': len(selected), 'listing_percent': pct(len(selected), len(rs)), 'supplier_candidates': len(selected_ids), 'supplier_percent': pct(len(selected_ids), len(ids)), 'named_supplier_candidates': len(selected_ids & named), 'named_supplier_percent': pct(len(selected_ids & named), len(named))}
    validity = collections.Counter(r['validation_status'] for r in rs)
    result['schema_valid_files'] = validity['valid']
    result['schema_valid_percent'] = pct(validity['valid'], len(rs))
    result['quarantined_files'] = validity['invalid']
    result['quarantined_percent'] = pct(validity['invalid'], len(rs))
    result['valid_files_with_named_candidate'] = sum(r['validation_status'] == 'valid' and bool(r['candidate_name']) for r in rs)
    result['valid_files_with_top_level_product_highlights'] = sum(r['validation_status'] == 'valid' and r['has_product_highlights'] for r in rs)
    result['source_status_counts'] = dict(collections.Counter(str(r['source_status']) for r in rs))
    return result

pages = json.loads((root / 'data/source_pages.json').read_text())['category_listings']
source_categories = {p['category'] for p in pages}
raw_source_categories = {p for p in source_categories if p.startswith('Raw_Materials/')}
populated = {r['category_path'] for r in rows}
raw_populated = {p for p in populated if p.startswith('Raw_Materials/')}
field_failures = collections.defaultdict(set)
code_failures = collections.defaultdict(set)
for failure in failures:
    for error in failure['diagnostics']:
        code_failures[error['code']].add(failure['source_path'])
        field_failures[(error['code'], error['field'])].add(failure['source_path'])
summary = {
    'measurement_schema_version': '1.0.0', 'reviewed_pr_commit': subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip(),
    'dataset_version': catalog['dataset_version'], 'catalog_sha256': hashlib.sha256(raw).hexdigest(),
    'definitions': {
        'supplier': 'PR244 candidate IDs, not verified unique legal entities; named-only alternatives shown',
        'price_related_content': 'nonempty leaf under an exact or malformed key containing pric or quote; includes qualitative descriptions, terms and contact-for-quote placeholders; not actual price availability',
        'qualitative_price_content': 'non-placeholder nonnumeric string under a price-related key; broad lexical indicator, not comparative price',
        'numeric_currency_text': 'currency sign/code plus numeric text anywhere in payload; manual source review required; no current-quote inference',
        'numeric_price_indication': 'manual review of numeric-currency matches; excludes BulkSupplements prebiotic free-shipping-over-$59 threshold; retains estimated/generic prices, equipment prices and service launch price; no freshness, authenticity, grade or destination validation',
        'structured_numeric_price_examples': 'numeric currency amount under top-level pricing_intelligence.price_examples; these two historical records still cite industry knowledge, not supplier-issued quotes',
        'any_price_indication': 'union of qualitative price content and manually screened numeric price indications; cannot be called quantitative pricing availability',
        'schema_valid': 'full authoritative source schema, NOT reviewed supplier or offer status',
        'raw_material_scope': 'source files physically under listings/Raw_Materials/',
        'coverage': 'category presence only; no unique INCI, product/grade, destination-availability or market-share numerator exists',
    },
    'all': summarize(rows), 'by_domain': {d: summarize(rs) for d, rs in sorted(by_domain.items())},
    'failure_files_by_code': {code: len(paths) for code, paths in sorted(code_failures.items())},
    'largest_overlapping_field_failure_groups': [{'code': code, 'field': field, 'files': len(paths)} for (code, field), paths in sorted(field_failures.items(), key=lambda x: -len(x[1]))[:25]],
    'taxonomy': {'source_category_rows': len(pages), 'distinct_source_paths': len(source_categories), 'populated_folder_paths': len(populated), 'exact_source_folder_overlaps': sorted(source_categories & populated), 'raw_source_rows': sum(p['category'].startswith('Raw_Materials/') for p in pages), 'raw_distinct_source_paths': len(raw_source_categories), 'raw_populated_folder_paths': len(raw_populated), 'raw_exact_source_folder_overlaps': sorted(raw_source_categories & raw_populated), 'warning': 'raw folder counts/source path counts are NOT reconciled semantic coverage percentages'},
    'qualified_counts': {k: len(catalog[k]) for k in ['ingredients', 'products', 'offers', 'certificates']},
    'numeric_price_sources': [{'source_path': r['source_path'], 'supplier_id': r['supplier_id'], 'candidate_name': r['candidate_name'], 'numeric_currency_text': r['numeric_currency_text']} for r in rows if r['has_numeric_currency_text']],
}
(out / 'measurement.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
(out / 'pricing_evidence.json').write_text(json.dumps(price_examples, ensure_ascii=False, indent=2) + '\n')
with (out / 'listing_inventory.csv').open('w', newline='') as stream:
    columns = ['source_path', 'source_sha256', 'listing_id', 'supplier_id', 'candidate_name', 'domain', 'category_path', 'validation_status', 'source_status', 'has_price_related_content', 'has_qualitative_price_content', 'has_numeric_currency_text', 'has_numeric_price_indication', 'has_structured_numeric_price_examples', 'has_any_price_indication', 'has_top_level_pricing_tier', 'has_product_highlights', 'has_products']
    writer = csv.DictWriter(stream, fieldnames=columns, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(rows)
(out / 'schema_failure_inventory.json').write_text(json.dumps(failures, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(summary, ensure_ascii=False, indent=2))
