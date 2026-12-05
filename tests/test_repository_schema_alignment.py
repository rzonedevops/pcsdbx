import importlib.util
import json
from pathlib import Path
from jsonschema import Draft7Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('repository_validator', ROOT / '.github/scripts/validate_repo.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


def test_authoritative_required_fields():
    schema = json.loads((ROOT / 'scripts/validation/listing_schema.json').read_text())
    assert validator.REQUIRED_FIELDS == schema['required']
    assert 'listing_id' in validator.REQUIRED_FIELDS
    assert 'products' not in validator.REQUIRED_FIELDS


def test_minimal_legacy_record_is_not_padded(tmp_path):
    record = {'schema_version':'1.0','category_id':1,'listing_id':'sample',
              'category_path':'Raw_Materials/Actives','url':'https://example.com/listing',
              'status':'pending','date_added':'2026-12-04'}
    path = tmp_path / 'sample.json'
    path.write_text(json.dumps(record))
    errors, warnings = validator.validate_json_schema(path)
    assert not errors
    assert any('company_name' in warning for warning in warnings)
    record['invented_procurement_approval'] = True
    path.write_text(json.dumps(record))
    assert validator.validate_json_schema(path)[0]


def test_non_object_and_impossible_date_are_errors(tmp_path):
    path = tmp_path / 'sample.json'
    path.write_text('[]')
    assert validator.validate_json_schema(path)[0]
    record = {'schema_version':'1.0','category_id':1,'listing_id':'sample',
              'category_path':'Raw_Materials/Actives','url':'https://example.com/listing',
              'status':'pending','date_added':'2026-02-30'}
    path.write_text(json.dumps(record))
    assert any('calendar' in error for error in validator.validate_json_schema(path)[0])


def test_supplier_capture_template_matches_authoritative_schema():
    schema = json.loads((ROOT / 'scripts/validation/listing_schema.json').read_text())
    template = json.loads((ROOT / '.github/copilot-templates/supplier-listing-template.json').read_text())
    assert not list(Draft7Validator(schema, format_checker=FormatChecker()).iter_errors(template))
    assert set(schema['required']).issubset(template)
    assert template['status'] == 'pending'
    assert template['url'].startswith('https://example.invalid/')
    assert 'REPLACE' in template['listing_id']
    assert not {'products', 'pricing_tier', 'certifications', 'quality_score'} & set(template)


def test_guide_does_not_reinstate_fabricated_product_minimums():
    guide = (ROOT / '.github/copilot-references/schema-guide.md').read_text()
    assert 'scripts/validation/listing_schema.json' in guide
    assert 'Version 2.0' in guide
    assert 'minimum 3 items' not in guide
    assert 'Subjective assessment acceptable' not in guide


def test_uri_checker_is_registered_and_rejects_bare_domain(tmp_path):
    assert {'uri', 'email'}.issubset(validator.FORMAT_CHECKER.checkers)
    record = {'schema_version': '1.0', 'category_id': 1, 'listing_id': 'uri-test',
              'category_path': 'Raw_Materials/Actives', 'url': 'https://example.invalid/source',
              'status': 'pending', 'date_added': '2026-12-05', 'website': 'example.com'}
    path = tmp_path / 'uri-test.json'
    path.write_text(json.dumps(record))
    errors, _ = validator.validate_json_schema(path)
    assert any('website' in error and 'uri' in error for error in errors)
    record['website'] = 'https://example.com'
    path.write_text(json.dumps(record))
    assert not validator.validate_json_schema(path)[0]
