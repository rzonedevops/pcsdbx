"""Focused reference API tests; no deployment or repository catalog writes."""
import base64
import copy
from datetime import date
import http.client
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "skintwin_pilot_api.py"
SPEC = importlib.util.spec_from_file_location("skintwin_pilot_api", MODULE_PATH)
pilot = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pilot
SPEC.loader.exec_module(pilot)
TOKEN = "test-token-not-a-production-secret"
AUTH = {"Authorization": "Bearer " + TOKEN}
TODAY = date(2026, 12, 4)


def catalog_fixture():
    catalog = {"schema_version": "1.0.0", "dataset_version": "fixture-v1", "source_revision": "fixture-source",
               "quality_summary": {"counts": {"verified_claims": 0}}, "documents": [],
               **{name: [] for name in pilot.COLLECTIONS}}
    catalog["categories"] = [{"id": "cat-b", "path": "second"}, {"id": "cat-a", "path": "first"}]
    catalog["suppliers"] = [{"id": "supplier-b", "display_name": "Beta", "aliases": [],
                              "website_hosts": [], "listing_ids": ["listing-b"], "identity_status": "candidate"},
                             {"id": "supplier-a", "display_name": "Alpha", "aliases": ["Alias Alpha"],
                              "website_hosts": ["alpha.invalid"], "listing_ids": ["listing-a"], "identity_status": "candidate"}]
    catalog["listings"] = [{"id": "listing-b", "supplier_id": "supplier-b", "category_id": "cat-b",
                             "source_path": "listings/b.json", "source_sha256": "b" * 64,
                             "source_payload": {"name": "Beta", "details": {"asserted": True}},
                             "validation_status": "valid", "evidence_status": "asserted"},
                            {"id": "listing-a", "supplier_id": "supplier-a", "category_id": "cat-a",
                             "source_path": "listings/a.json", "source_sha256": "a" * 64,
                             "source_payload": {"name": "Alpha"}, "validation_status": "valid", "evidence_status": "asserted"}]
    catalog["evidence"] = [{"id": "evidence-a", "source_path": "listings/a.json", "source_sha256": "a" * 64,
                            "evidence_status": "unverified", "verification_scope": "repository_bytes_only"}]
    return catalog


def valid_query():
    return {"ingredient_ids": ["ingredient-a"], "quantity": {"value": "1.25", "unit": "kg"},
            "destination_country": "ZA", "currency": "ZAR", "as_of": "2026-12-04",
            "required_certifications": ["certification-a"], "max_lead_time_days": None}


class PilotAPITests(unittest.TestCase):
    def setUp(self):
        self.catalog = catalog_fixture()
        self.snapshot = pilot.CatalogSnapshot.from_mapping(self.catalog)
        self.api = pilot.PilotAPI(self.snapshot, TOKEN, today=lambda: TODAY)

    def get(self, route, query=None, headers=None):
        target = "/pilot/v1/" + route
        if query:
            target += "?" + urlencode(query)
        return self.api.dispatch("GET", target, AUTH if headers is None else headers)

    def post(self, payload=None, raw=None, headers=None):
        headers = {**AUTH, "Content-Type": "application/json"} if headers is None else headers
        raw = json.dumps(valid_query() if payload is None else payload).encode() if raw is None else raw
        return self.api.dispatch("POST", "/pilot/v1/recommendations/query", headers, raw)

    def error_code(self, response):
        return response.json()["errors"][0]["code"]

    def test_implicit_date_reads_disable_conditional_cache(self):
        for route in ("offers", "search"):
            response = self.get(route, headers={**AUTH, "If-None-Match": "*"})
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers["Cache-Control"], "no-store")
            self.assertNotIn("ETag", response.headers)
            explicit = self.get(route, {"as_of": TODAY.isoformat()}, {**AUTH, "If-None-Match": "*"})
            self.assertEqual(explicit.status, 304)

    def test_missing_startup_token(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                pilot.PilotAPI(self.snapshot)
        for token in ("", " ", "test token", "token\n"):
            with self.subTest(token=repr(token)), self.assertRaises(ValueError):
                pilot.PilotAPI(self.snapshot, token)

    def test_auth_all_pilot_routes_and_constant_time_compare(self):
        for route in ("dataset", "quality", "search", "categories", "suppliers", "suppliers/supplier-a",
                      "listings", "listings/listing-a", "ingredients", "products", "offers", "certificates",
                      "evidence", "evidence/evidence-a", "unknown", "recommendations/query"):
            for authorization in (None, "Bearer wrong", "Basic " + TOKEN, "bearer " + TOKEN):
                headers = {} if authorization is None else {"Authorization": authorization}
                with self.subTest(route=route, authorization=authorization):
                    response = self.get(route, headers=headers)
                    self.assertEqual(response.status, 401)
                    self.assertEqual(self.error_code(response), "UNAUTHORIZED")
                    self.assertEqual(response.headers["WWW-Authenticate"], "Bearer")
        with patch.object(pilot.hmac, "compare_digest", wraps=pilot.hmac.compare_digest) as compare:
            self.assertEqual(self.get("dataset").status, 200)
            compare.assert_called_once_with(TOKEN.encode(), TOKEN.encode())
        self.assertEqual(self.get("dataset", headers={"authorization": "Bearer " + TOKEN}).status, 200)

    def test_health_is_minimal_and_unauthenticated(self):
        response = self.api.dispatch("GET", "/healthz", {})
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertNotIn("ETag", response.headers)
        self.assertNotIn(TOKEN.encode(), response.body)
        self.assertEqual(self.api.dispatch("POST", "/healthz").status, 405)

    def test_all_read_routes_and_envelopes(self):
        for route in ("dataset", "categories", "suppliers", "suppliers/supplier-a", "listings", "listings/listing-a",
                      "ingredients", "products", "offers", "certificates", "search", "quality", "evidence", "evidence/evidence-a"):
            with self.subTest(route=route):
                response = self.get(route)
                self.assertEqual(response.status, 200)
                self.assertEqual(set(response.json()), {"schema_version", "dataset_version", "request_id", "data", "page"})
                self.assertEqual(response.json()["schema_version"], "1.0.0")
                self.assertEqual(response.json()["dataset_version"], "fixture-v1")
                self.assertEqual(response.headers["X-Request-ID"], response.json()["request_id"])
                expected_cache = "no-store" if route in ("offers", "search") else "private, max-age=60"
                self.assertEqual(response.headers["Cache-Control"], expected_cache)
        self.assertEqual(self.get("evidence/evidence-a").json()["data"]["source_sha256"], "a" * 64)

    def test_unknown_routes_and_entities(self):
        for route in ("unknown", "optimize", "listings/nope", "suppliers/nope", "evidence/nope", "suppliers/a/b", "claims"):
            with self.subTest(route=route):
                self.assertEqual(self.get(route).status, 404)
        self.assertEqual(self.api.dispatch("GET", "/other", AUTH).status, 404)

    def test_mutation_methods_never_supported(self):
        for method in ("POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD", "TRACE", "CONNECT"):
            with self.subTest(method=method):
                response = self.api.dispatch(method, "/pilot/v1/suppliers", AUTH, b"ignored")
                self.assertEqual(response.status, 405)
                self.assertEqual(response.headers["Allow"], "GET")
        self.assertEqual(self.api.dispatch("POST", "/pilot/v1/optimize", AUTH).status, 405)
        self.assertEqual(self.get("recommendations/query").headers["Allow"], "POST")

    def test_bounded_pagination_sorted_by_id(self):
        self.catalog["suppliers"] = [{"id": "s%03d" % number} for number in reversed(range(130))]
        self.api = pilot.PilotAPI(pilot.CatalogSnapshot.from_mapping(self.catalog), TOKEN)
        response = self.get("suppliers")
        self.assertEqual(len(response.json()["data"]), 25)
        self.assertEqual(response.json()["data"][0]["id"], "s000")
        cursor = response.json()["page"]["next_cursor"]
        decoded = json.loads(base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4)))
        self.assertEqual(decoded, {"dataset_version": "fixture-v1", "offset": 25})
        next_page = self.get("suppliers", {"cursor": cursor, "limit": "100"}).json()
        self.assertEqual(len(next_page["data"]), 100)
        self.assertEqual(next_page["data"][0]["id"], "s025")
        final_page = self.get("suppliers", {"cursor": next_page["page"]["next_cursor"], "limit": "100"}).json()
        self.assertEqual(len(final_page["data"]), 5)
        self.assertIsNone(final_page["page"]["next_cursor"])
        for limit in ("0", "101", "-1", "1.0", "abc", "", "9999999"):
            with self.subTest(limit=limit):
                self.assertEqual(self.get("suppliers", {"limit": limit}).status, 422)

    def test_cursor_snapshot_mismatch_and_malformed(self):
        cursor = pilot.PilotAPI.encode_cursor("old-dataset", 1)
        response = self.get("suppliers", {"cursor": cursor})
        self.assertEqual(response.status, 409)
        self.assertEqual(self.error_code(response), "SNAPSHOT_MISMATCH")
        raw_cursors = (b"{}", b'[]', b'{"dataset_version":"fixture-v1","offset":true}',
                       b'{"dataset_version":"fixture-v1","offset":-1}',
                       b'{"dataset_version":"fixture-v1","offset":1,"extra":0}',
                       b'{"dataset_version":"fixture-v1","offset":1,"offset":2}')
        malformed = ["!bad", "", "a", "a" * 2049] + [base64.urlsafe_b64encode(value).decode().rstrip("=") for value in raw_cursors]
        for cursor in malformed:
            with self.subTest(cursor=cursor[:80]):
                response = self.get("suppliers", {"cursor": cursor})
                self.assertEqual(response.status, 422)
                self.assertEqual(self.error_code(response), "INVALID_CURSOR")
        self.assertEqual(self.get("suppliers", {"cursor": pilot.PilotAPI.encode_cursor("fixture-v1", 500)}).json()["data"], [])

    def test_filters_and_search(self):
        self.assertEqual([record["id"] for record in self.get("suppliers", {"category_id": "cat-a"}).json()["data"]], ["supplier-a"])
        self.assertEqual([record["id"] for record in self.get("listings", {"supplier_id": "supplier-b", "category_id": "cat-b", "evidence_status": "asserted"}).json()["data"]], ["listing-b"])
        self.assertEqual(len(self.get("categories", {"q": "SECOND"}).json()["data"]), 1)
        self.assertEqual(self.get("listings", {"q": "not-here"}).json()["data"], [])
        results = self.get("search", {"q": "Alpha", "supplier_id": "supplier-a"}).json()["data"]
        self.assertEqual({item["collection"] for item in results}, {"suppliers", "listings"})
        self.assertEqual(self.get("listings", {"evidence_status": "verified"}).json()["data"], [])
        for suffix in ("?unknown=value", "?limit=1&limit=2", "?limit", "?q=" + "x" * 257, "?q=%00"):
            with self.subTest(suffix=suffix[:50]):
                self.assertEqual(self.api.dispatch("GET", "/pilot/v1/listings" + suffix, AUTH).status, 422)

    def test_etag_auth_and_validation_before_conditional_get(self):
        response = self.get("dataset")
        tag = response.headers["ETag"]
        for incoming in (tag, "W/" + tag, '"other", ' + tag, "*"):
            conditional = self.get("dataset", headers={**AUTH, "If-None-Match": incoming})
            self.assertEqual(conditional.status, 304)
            self.assertEqual(conditional.body, b"")
            self.assertEqual(conditional.headers["ETag"], tag)
        self.assertEqual(self.get("dataset", headers={"If-None-Match": tag}).status, 401)
        self.assertEqual(self.get("suppliers", {"limit": "101"}, headers={**AUTH, "If-None-Match": tag}).status, 422)
        self.assertEqual(self.get("listings/nope", headers={**AUTH, "If-None-Match": tag}).status, 404)
        self.assertNotIn("ETag", self.post().headers)
        changed = catalog_fixture()
        changed["dataset_version"] = "fixture-v2"
        self.assertNotEqual(pilot.CatalogSnapshot.from_mapping(changed).etag, tag)

    def test_offer_date_and_evidence_gating_in_list_and_search(self):
        self.catalog["offers"] = [{"id": "valid", "evidence_status": "verified", "valid_until": "2026-12-05"},
                                  {"id": "inclusive", "evidence_status": "verified", "valid_until": "2026-12-04"},
                                  {"id": "expired", "evidence_status": "verified", "valid_until": "2026-12-03"},
                                  {"id": "unknown", "valid_until": "2030-01-01"},
                                  {"id": "asserted", "evidence_status": "asserted", "valid_until": "2030-01-01"},
                                  {"id": "missing-expiry", "evidence_status": "verified"},
                                  {"id": "bad-expiry", "evidence_status": "verified", "valid_until": "2026-02-30"},
                                  {"id": "future", "evidence_status": "verified", "valid_from": "2027-01-01", "valid_until": "2030-01-01"}]
        self.api = pilot.PilotAPI(pilot.CatalogSnapshot.from_mapping(self.catalog), TOKEN, today=lambda: TODAY)
        self.assertEqual([record["id"] for record in self.get("offers").json()["data"]], ["inclusive", "valid"])
        self.assertEqual(self.get("offers", {"evidence_status": "asserted"}).json()["data"], [])
        search = self.get("search", {"limit": "100"}).json()["data"]
        self.assertEqual({record["id"] for record in search if record["collection"] == "offers"}, {"inclusive", "valid"})
        self.assertEqual(self.get("offers", {"as_of": "2026-12-06"}).json()["data"], [])
        self.assertEqual(self.get("offers", {"as_of": "2026-02-30"}).status, 422)

    def test_ingredient_discovery_is_explicitly_not_suitability(self):
        self.catalog["ingredients"] = [{"id": "ingredient-a", "name": "Asserted ingredient", "evidence_status": "asserted", "evidence_ids": ["evidence-a"]}]
        self.api = pilot.PilotAPI(pilot.CatalogSnapshot.from_mapping(self.catalog), TOKEN)
        result = self.get("ingredients").json()["data"][0]
        self.assertEqual(result["evidence_status"], "asserted")
        self.assertEqual(result["evidence_ids"], ["evidence-a"])
        self.assertTrue(result["discovery_only"])
        self.assertFalse(result["suitability_assessed"])
        self.assertEqual(result["evidence"], [])

    def test_malformed_json_and_media_and_size(self):
        for raw in (b"", b"{", b"\xff", b'{"x":NaN}', b'{"x":1,"x":2}'):
            with self.subTest(raw=raw):
                response = self.post(raw=raw)
                self.assertEqual(response.status, 400)
                self.assertEqual(self.error_code(response), "MALFORMED_JSON")
        self.assertEqual(self.post(raw=b"[]").status, 422)
        self.assertEqual(self.post(headers=AUTH).status, 415)
        self.assertEqual(self.post(headers={**AUTH, "Content-Type": "text/plain"}).status, 415)
        self.assertEqual(self.post(raw=b" " * (pilot.MAX_BODY_BYTES + 1)).status, 413)
        self.assertEqual(self.post(raw=b" " * pilot.MAX_BODY_BYTES).status, 400)
        self.assertEqual(self.post(headers={"Content-Type": "application/json"}, raw=b" " * (pilot.MAX_BODY_BYTES + 1)).status, 401)

    def test_invalid_dates(self):
        for value in ("2026-02-30", "2026-13-01", "20261204", "2026-1-1", "2026-12-04T00:00:00Z", None, 20261204):
            payload = valid_query()
            payload["as_of"] = value
            with self.subTest(value=value):
                self.assertEqual(self.post(payload).status, 422)
                self.assertEqual(self.post(payload).json()["errors"][0]["details"]["field"], "as_of")

    def test_invalid_decimal(self):
        for value in ("NaN", "Infinity", "1e3", "0", "0.0", "-1", "+1", "01", ".5", "1.", "1,5", " 1 ", 1.25, None, "9" * 65):
            payload = valid_query()
            payload["quantity"]["value"] = value
            with self.subTest(value=value):
                self.assertEqual(self.post(payload).status, 422)
                self.assertEqual(self.post(payload).json()["errors"][0]["details"]["field"], "quantity.value")
        payload = valid_query()
        payload["quantity"]["value"] = "0.0001"
        self.assertEqual(self.error_code(self.post(payload)), "INSUFFICIENT_EVIDENCE")

    def test_invalid_country_currency(self):
        for field, values in (("destination_country", ("ZZ", "za", "ZAF", "EU", "UK", "1A", None, [])),
                              ("currency", ("ZZZ", "zar", "ZA", "123", "XXX", "XTS", None, []))):
            for value in values:
                payload = valid_query()
                payload[field] = value
                with self.subTest(field=field, value=value):
                    self.assertEqual(self.post(payload).status, 422)
                    self.assertEqual(self.post(payload).json()["errors"][0]["details"]["field"], field)

    def test_invalid_input_shapes_and_bounds(self):
        examples = []
        for field in ("ingredient_ids", "quantity", "destination_country", "currency", "as_of", "required_certifications"):
            payload = valid_query()
            del payload[field]
            examples.append(payload)
        for key, value in (("ingredient_ids", []), ("ingredient_ids", ["a"] * 101), ("ingredient_ids", ["a", "a"]),
                           ("ingredient_ids", [True]), ("ingredient_ids", "a"), ("ingredient_ids", ["bad/id"]),
                           ("quantity", {"value": "1", "unit": "g"}), ("quantity", {"value": "1", "unit": "kg", "extra": 1}),
                           ("required_certifications", None), ("required_certifications", ["a", "a"]),
                           ("required_certifications", ["x" + str(n) for n in range(26)]),
                           ("max_lead_time_days", True), ("max_lead_time_days", -1), ("max_lead_time_days", 36501),
                           ("request_id", "bad id"), ("request_id", "x" * 129), ("request_id", "non-ascii-\u2603"),
                           ("request_id", "header\r\ninjection"), ("unexpected", "value")):
            payload = valid_query()
            payload[key] = value
            examples.append(payload)
        for payload in examples:
            with self.subTest(payload=payload):
                self.assertEqual(self.post(payload).status, 422)
                self.assertEqual(self.error_code(self.post(payload)), "VALIDATION_ERROR")

    def test_fail_closed_with_structured_missing_reasons(self):
        payload = valid_query()
        payload["request_id"] = "bounded-client-request-id"
        response = self.post(payload)
        self.assertEqual(response.status, 422)
        self.assertEqual(response.json()["request_id"], payload["request_id"])
        error = response.json()["errors"][0]
        self.assertEqual(error["code"], "INSUFFICIENT_EVIDENCE")
        codes = {item["code"] for item in error["details"]["missing"]}
        self.assertTrue({"UNKNOWN_INGREDIENT_ID", "NO_VERIFIED_INGREDIENTS", "INGREDIENT_IDENTITY_UNVERIFIED",
                         "NO_VERIFIED_TRADE_PRODUCT", "NO_VERIFIED_CURRENT_OFFER", "NO_VERIFIED_CURRENT_CERTIFICATES",
                         "REQUIRED_CERTIFICATION_UNVERIFIED"} <= codes)
        self.assertFalse(error["details"]["recommendation_generated"])
        self.assertFalse(error["details"]["procurement_advice"])
        self.assertFalse(error["details"]["clinical_advice"])
        self.assertNotIn("data", response.json())

    def test_synthetic_complete_evidence_still_has_no_optimizer(self):
        self.catalog["ingredients"] = [{"id": "ingredient-a", "evidence_status": "verified", "evidence_ids": ["evidence-a"]}]
        self.catalog["products"] = [{"id": "product-a", "ingredient_ids": ["ingredient-a"], "evidence_status": "verified", "evidence_ids": ["evidence-a"]}]
        self.catalog["offers"] = [{"id": "offer-a", "product_id": "product-a", "supplier_id": "supplier-a",
                                  "supply_route_id": "route-a", "evidence_status": "verified", "valid_until": "2027-01-01"}]
        self.catalog["certificates"] = [{"id": "certificate-a", "certification_id": "certification-a",
                                        "evidence_status": "verified", "valid_until": "2027-01-01"}]
        self.api = pilot.PilotAPI(pilot.CatalogSnapshot.from_mapping(self.catalog), TOKEN, today=lambda: TODAY)
        response = self.post()
        self.assertEqual(response.status, 501)
        self.assertEqual(self.error_code(response), "RECOMMENDATION_ENGINE_NOT_IMPLEMENTED")
        self.assertFalse(response.json()["errors"][0]["details"]["recommendation_generated"])
        # An ingredient-direct offer is NOT a valid trade product mapping.
        self.catalog["offers"][0].pop("product_id")
        self.catalog["offers"][0]["ingredient_id"] = "ingredient-a"
        self.api = pilot.PilotAPI(pilot.CatalogSnapshot.from_mapping(self.catalog), TOKEN)
        self.assertEqual(self.post().status, 422)

    def test_no_files_or_memory_writes_after_post_or_get(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "catalog.json"
            original = json.dumps(self.catalog).encode()
            path.write_bytes(original)
            snapshot = pilot.CatalogSnapshot.from_path(path)
            self.api = pilot.PilotAPI(snapshot, TOKEN)
            before = pilot.thaw(snapshot.catalog)
            with patch.object(Path, "write_bytes", side_effect=AssertionError("API write")), \
                 patch.object(Path, "write_text", side_effect=AssertionError("API write")):
                self.assertEqual(self.post().status, 422)
                self.assertEqual(self.get("listings").status, 200)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual([item.name for item in Path(temp).iterdir()], ["catalog.json"])
            self.assertEqual(pilot.thaw(snapshot.catalog), before)
        with self.assertRaises(TypeError):
            snapshot.catalog["suppliers"][0]["id"] = "changed"
        self.catalog["listings"][0]["source_payload"]["name"] = "changed outside"
        self.assertEqual(self.snapshot.catalog["listings"][0]["source_payload"]["name"], "Beta")
        response_data = self.get("listings/listing-b").json()["data"]
        response_data["source_payload"]["name"] = "changed response"
        self.assertEqual(self.get("listings/listing-b").json()["data"]["source_payload"]["name"], "Beta")

    def test_startup_rejects_bad_catalog(self):
        invalid = []
        for key, value in (("schema_version", "2.0.0"), ("dataset_version", ""), ("source_revision", None),
                           ("suppliers", {}), ("quality_summary", []), ("documents", {})):
            catalog = catalog_fixture()
            catalog[key] = value
            invalid.append(catalog)
        catalog = catalog_fixture()
        catalog["suppliers"] = [{"id": "duplicate"}, {"id": "duplicate"}]
        invalid.append(catalog)
        for catalog in invalid:
            with self.subTest(catalog=catalog), self.assertRaises(ValueError):
                pilot.CatalogSnapshot.from_mapping(catalog)

    def test_internal_errors_do_not_leak(self):
        with patch.object(self.api, "_filter", side_effect=RuntimeError("secret-body-or-path")):
            response = self.get("suppliers")
        self.assertEqual(response.status, 500)
        self.assertEqual(self.error_code(response), "INTERNAL_ERROR")
        self.assertNotIn(b"secret-body-or-path", response.body)
        self.assertNotIn(TOKEN.encode(), response.body)

    def test_invalid_request_and_get_body(self):
        self.assertEqual(self.api.dispatch("GET", "https://evil.invalid/pilot/v1/dataset", AUTH).status, 400)
        self.assertEqual(self.api.dispatch("GET", "/pilot/v1/dataset#fragment", AUTH).status, 400)
        self.assertEqual(self.api.dispatch("GET", "/pilot/v1/dataset", AUTH, b"body").status, 400)


class HTTPAdapterTests(unittest.TestCase):
    """Ephemeral loopback sockets only; shut down inside each test fixture."""
    def setUp(self):
        self.api = pilot.PilotAPI(pilot.CatalogSnapshot.from_mapping(catalog_fixture()), TOKEN, today=lambda: TODAY)
        self.server = pilot.create_server(self.api, port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_actual_http_auth_etag_and_post(self):
        status, _, body = self.request("GET", "/pilot/v1/dataset")
        self.assertEqual(status, 401)
        self.assertEqual(json.loads(body)["errors"][0]["code"], "UNAUTHORIZED")
        status, headers, _ = self.request("GET", "/pilot/v1/dataset", headers=AUTH)
        self.assertEqual(status, 200)
        status, _, body = self.request("GET", "/pilot/v1/dataset", headers={**AUTH, "If-None-Match": headers["ETag"]})
        self.assertEqual((status, body), (304, b""))
        status, _, body = self.request("POST", "/pilot/v1/recommendations/query", json.dumps(valid_query()), {**AUTH, "Content-Type": "application/json"})
        self.assertEqual(status, 422)
        self.assertEqual(json.loads(body)["errors"][0]["code"], "INSUFFICIENT_EVIDENCE")

    def test_http_size_framing_method_and_log_suppression(self):
        with patch("sys.stderr", new_callable=io.StringIO) as stderr:
            status, _, _ = self.request("GET", "/pilot/v1/search?q=do-not-log-this", headers=AUTH)
            self.assertEqual(status, 200)
            status, _, body = self.request("POST", "/pilot/v1/recommendations/query", headers={**AUTH, "Content-Type": "application/json", "Content-Length": str(pilot.MAX_BODY_BYTES + 1)})
            self.assertEqual(status, 413)
            self.assertEqual(json.loads(body)["errors"][0]["code"], "PAYLOAD_TOO_LARGE")
            status, _, _ = self.request("PUT", "/pilot/v1/suppliers", headers=AUTH)
            self.assertEqual(status, 405)
            status, _, body = self.request("CUSTOM", "/pilot/v1/suppliers")
            self.assertEqual(status, 401)
            self.assertEqual(json.loads(body)["errors"][0]["code"], "UNAUTHORIZED")
            status, _, body = self.request("CUSTOM", "/pilot/v1/suppliers", headers=AUTH)
            self.assertEqual(status, 405)
            self.assertEqual(json.loads(body)["errors"][0]["code"], "METHOD_NOT_ALLOWED")
            self.assertEqual(stderr.getvalue(), "")
        status, _, body = self.request("POST", "/pilot/v1/recommendations/query", b"{}", {**AUTH, "Content-Type": "application/json", "Transfer-Encoding": "chunked"})
        self.assertEqual(status, 400)
        self.assertEqual(json.loads(body)["errors"][0]["code"], "BAD_REQUEST")

    def test_loopback_only(self):
        with self.assertRaises(ValueError):
            pilot.create_server(self.api, "0.0.0.0", 0)


if __name__ == "__main__":
    unittest.main()
