import importlib.util
import json
from pathlib import Path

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
