import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import skintwin_pilot_api as pilot


def test_actual_snapshot_responses_match_openapi():
    spec = json.loads((ROOT / 'docs/architecture/openapi.json').read_text())
    snapshot = pilot.CatalogSnapshot.from_path(ROOT / 'data/cognitive/catalog.json')
    api = pilot.PilotAPI(snapshot, token='contract-fixture-token')
    for path, methods in spec['paths'].items():
        if 'get' not in methods or '{id}' in path or path == '/healthz':
            continue
        response = api.dispatch('GET', path, {'Authorization':'Bearer contract-fixture-token'})
        assert response.status == 200, path
        response_schema = methods['get']['responses']['200']['content']['application/json']['schema']
        root_schema = {**response_schema, 'components': spec['components']}
        Draft202012Validator(root_schema, format_checker=FormatChecker()).validate(response.json())
    for collection in ('suppliers','listings','evidence'):
        identifier = snapshot.catalog[collection][0]['id']
        response = api.dispatch('GET', f'/pilot/v1/{collection}/{identifier}', {'Authorization':'Bearer contract-fixture-token'})
        response_schema = spec['paths'][f'/pilot/v1/{collection}/{{id}}']['get']['responses']['200']['content']['application/json']['schema']
        Draft202012Validator({**response_schema,'components':spec['components']}).validate(response.json())


def test_post_contract_has_no_successful_optimizer_response():
    spec = json.loads((ROOT / 'docs/architecture/openapi.json').read_text())
    operation = spec['paths']['/pilot/v1/recommendations/query']['post']
    assert '200' not in operation['responses']
    assert {'422','501'} <= set(operation['responses'])
    assert operation['x-read-only'] is True
    assert operation['x-max-body-bytes'] == pilot.MAX_BODY_BYTES
