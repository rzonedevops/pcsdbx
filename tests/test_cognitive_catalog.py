#!/usr/bin/env python3
"""Cognitive catalog tests. Run python3 tests/test_cognitive_catalog.py or pytest."""
import base64
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_cognitive_catalog", ROOT / "scripts/build_cognitive_catalog.py")
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)
BASE_REVISION = "5f92dadf950268ae092dbe44b53859201c5da8c2"


def valid_listing(name="Example Manufacturing", website="https://example.com"):
    return {"schema_version": "1.0", "category_id": 1828, "listing_id": "example",
            "category_path": "Raw_Materials/Actives", "url": "https://example.com/listing",
            "status": "active", "date_added": "2025-11-03", "company_name": name,
            "website": website, "metadata": {"validation_method": "manual", "quality_score": 100},
            "certifications": ["ISO 9001"], "product_highlights": ["Ingredient example USD 10"]}


class CatalogFixtureTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.put("scripts/validation/listing_schema.json", (ROOT / "scripts/validation/listing_schema.json").read_bytes())
        self.put("README.md", b"# Historical source\n")
        self.put("docs/research/research.md", b"Historical speculative research; not verified.\n")
        self.put("docs/archive/old.md", b"Archived assertions.\n")
        self.put("messages/inbox/copilot-2-manus/note.md", b"Manual validation completed.\n")
        self.put("copilot-2-manus/note.md", b"Separate collaboration folder.\n")
        self.put("manus-2-copilot/note.md", b"Separate outbound folder.\n")
        self.put("data/source_pages.json", json.dumps({"category_listings": [
            {"category": "Raw_Materials/Actives", "category_id": 1828},
            {"category": "Equipment/Mixers", "category_id": 1801}]}).encode())
        self.put("listings/Raw_Materials/Actives/1828_example.json", json.dumps(valid_listing()).encode())
        self.put("dashboard/node_modules/vendor.md", b"Dependency; exclude.\n")
        self.put("vendor/README.md", b"Dependency; exclude.\n")
        subprocess.run(["git", "-C", str(self.root), "add", "."], check=True)

    def tearDown(self):
        self.temporary.cleanup()

    def put(self, path, raw):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        return target

    def build(self):
        return module.build_catalog(self.root, BASE_REVISION)

    def write(self):
        return module.write_artifacts(self.root, "data/cognitive/catalog.json", BASE_REVISION)

    def test_deterministic_byte_generation_and_readonly_check(self):
        first = self.write()
        raw = (self.root / "data/cognitive/catalog.json").read_bytes()
        second = self.write()
        self.assertEqual(first, second)
        self.assertEqual(raw, (self.root / "data/cognitive/catalog.json").read_bytes())
        self.assertEqual(first["revision_id"], module.revision_for(first))
        self.assertEqual(first, module.write_artifacts(self.root, "data/cognitive/catalog.json", BASE_REVISION, check=True))
        self.assertNotIn("generated_at", first)
        self.assertEqual(first["source_revision"], BASE_REVISION)
        self.assertEqual(len(list((self.root / "data/cognitive/versions").iterdir())), 1)

    def test_complete_manifest_new_documents_and_exclusions(self):
        self.put("docs/research/new_precommit.md", b"New first-party research.\n")
        catalog, manifest, _ = self.build()
        paths = {s["source_path"] for s in manifest["sources"]}
        expected = set(module.first_party_paths(self.root))
        self.assertEqual(paths, expected)
        self.assertIn("docs/research/new_precommit.md", paths)
        for path in ("docs/archive/old.md", "messages/inbox/copilot-2-manus/note.md", "data/source_pages.json"):
            self.assertIn(path, paths)
        self.assertFalse(any("node_modules" in p or p.startswith("vendor/") for p in paths))
        self.assertFalse(any(p.startswith("data/cognitive/") for p in paths))
        documents = {d["source_path"] for d in catalog["documents"]}
        self.assertEqual(documents, paths - {l["source_path"] for l in catalog["listings"]})
        self.assertEqual(catalog["quality_summary"]["manifest_validation"]["unrepresented_sources"], [])

    def test_staging_new_documents_does_not_change_revision(self):
        self.put("docs/new_document.md", b"Precommit source\n")
        before = self.build()[0]
        subprocess.run(["git", "-C", str(self.root), "add", "docs/new_document.md"], check=True)
        after = self.build()[0]
        self.assertEqual(before, after)

    def test_untracked_runtime_reports_do_not_cause_time_drift(self):
        before = self.build()[0]
        self.put(".github/maintenance_report.md", b"Observed: generated timestamp\n")
        self.assertEqual(before, self.build()[0])
        subprocess.run(["git", "-C", str(self.root), "add", ".github/maintenance_report.md"], check=True)
        self.assertIn(".github/maintenance_report.md", {d["source_path"] for d in self.build()[0]["documents"]})

    def test_sha_equality_lossless_payload_and_root(self):
        raw = b'{\n "schema_version": "1.0", "extra": {"anything": [1, null, true]}\n}\n'
        self.put("listings/Raw_Materials/Actives/invalid.json", raw)
        catalog, manifest, _ = self.build()
        source = next(l for l in catalog["listings"] if l["source_path"].endswith("invalid.json"))
        self.assertEqual(base64.b64decode(source["source_bytes_base64"]), raw)
        self.assertEqual(source["source_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(source["source_payload"], json.loads(raw))
        for source in manifest["sources"]:
            self.assertEqual(source["source_sha256"], hashlib.sha256((self.root / source["source_path"]).read_bytes()).hexdigest())
        root = module.sha256(module.canonical_bytes([{k: s[k] for k in ("source_path", "source_sha256")} for s in manifest["sources"]]))
        self.assertEqual(root, manifest["source_hash_root"])

    def test_no_verification_promotion_no_invented_products(self):
        catalog, _, _ = self.build()
        self.assertEqual(catalog["listings"][0]["validation_status"], "valid")
        for key in module.COLLECTIONS:
            for entity in catalog[key]:
                self.assertIn(entity["evidence_status"], {"asserted", "unverified"})
        for key in ("ingredients", "products", "offers", "certificates"):
            self.assertEqual(catalog[key], [])
        self.assertEqual(catalog["quality_summary"]["counts"]["verified_claims"], 0)
        self.assertTrue(all(s["identity_status"] == "candidate" for s in catalog["suppliers"]))

    def test_invalid_quarantine_unknown_claims_and_nonobjects(self):
        unknown = valid_listing()
        unknown["verification_status"] = "verified"
        unknown["mystery/field"] = {"raw": ["unknown"]}
        unknown["metadata"]["quality_score"] = 101
        self.put("listings/Raw_Materials/Actives/unknown.json", json.dumps(unknown).encode())
        self.put("listings/Raw_Materials/Actives/broken.json", b'{"malformed":')
        self.put("listings/Raw_Materials/Actives/list.json", b'[1,"root assertion"]')
        self.put("listings/Raw_Materials/Actives/null.json", b'null')
        catalog, _, quarantine = self.build()
        self.assertEqual(len(catalog["listings"]), 5)
        self.assertEqual(len(quarantine["records"]), 4)
        claims = [c for c in catalog["claims"] if c["field"] == "/mystery~1field"]
        self.assertEqual(claims[0]["value"], {"raw": ["unknown"]})
        self.assertFalse(claims[0]["known_schema_field"])
        self.assertEqual(claims[0]["evidence_status"], "asserted")
        codes = {e["code"] for q in quarantine["records"] for e in q["diagnostics"]}
        self.assertTrue({"additionalProperties", "maximum", "parse_error", "type"} <= codes)

    def test_stable_ids_across_assertion_changes_and_isolated_domain_candidates(self):
        before = self.build()[0]
        edited = valid_listing()
        edited["notes"] = "New unverified assertion"
        self.put("listings/Raw_Materials/Actives/1828_example.json", json.dumps(edited).encode())
        after = self.build()[0]
        self.assertEqual(before["listings"][0]["id"], after["listings"][0]["id"])
        self.assertEqual(before["suppliers"][0]["id"], after["suppliers"][0]["id"])
        self.assertNotEqual(before["listings"][0]["evidence_ids"], after["listings"][0]["evidence_ids"])
        self.assertNotEqual(before["revision_id"], after["revision_id"])
        distributor = valid_listing("Example Distributor", "https://www.example.com")
        self.put("listings/Raw_Materials/Actives/distributor.json", json.dumps(distributor).encode())
        same_name_different_role = valid_listing()
        same_name_different_role["tags"] = ["global-distributor"]
        self.put("listings/Raw_Materials/Actives/role.json", json.dumps(same_name_different_role).encode())
        catalog = self.build()[0]
        self.assertEqual(len(catalog["suppliers"]), 3)
        self.assertEqual(len(catalog["quality_summary"]["duplicate_domain_candidates"]), 1)

    def test_taxonomy_directory_retained_and_conflict_reported(self):
        data = valid_listing()
        data["category_path"] = "Business_Services/Auditing"
        self.put("listings/Raw_Materials/Actives/1828_example.json", json.dumps(data).encode())
        catalog = self.build()[0]
        cid = catalog["listings"][0]["category_id"]
        self.assertEqual(next(c["path"] for c in catalog["categories"] if c["id"] == cid), "Raw_Materials/Actives")
        self.assertEqual(catalog["listings"][0]["source_payload"]["category_path"], "Business_Services/Auditing")
        self.assertTrue(catalog["quality_summary"]["taxonomy_conflicts"])

    def test_duplicate_keys_and_exact_decimal_tokens(self):
        raw = b'{"price": 1.2300, "price": 2.3400, "tiny": 0.0000000000000000001}'
        self.put("listings/Raw_Materials/Actives/decimals.json", raw)
        catalog = self.build()[0]
        source = next(l for l in catalog["listings"] if l["source_path"].endswith("decimals.json"))
        self.assertEqual(source["source_payload"]["price"], "2.3400")
        self.assertEqual(source["source_payload"]["tiny"], "1E-19")
        self.assertEqual(source["decimal_value_paths"], ["/price", "/tiny"])
        self.assertEqual(base64.b64decode(source["source_bytes_base64"]), raw)
        self.assertIn("duplicate_key", {d["code"] for d in source["diagnostics"]})

    def test_snapshot_immutability_and_stale_check(self):
        catalog = self.write()
        self.assertEqual(module.structural_source_revision(self.root), BASE_REVISION)
        version = self.root / "data/cognitive/versions" / catalog["revision_id"] / "catalog.json"
        version.write_bytes(b"corrupt snapshot")
        with self.assertRaisesRegex(ValueError, "immutable snapshot"):
            self.write()
        self.put("docs/new.md", b"Changed source")
        with self.assertRaisesRegex(ValueError, "missing or stale"):
            module.write_artifacts(self.root, "data/cognitive/catalog.json", BASE_REVISION, check=True)

    def test_no_output_escape_and_unsupported_schema_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "protect historical"):
            module.write_artifacts(self.root, "listings/danger.json", BASE_REVISION)
        with self.assertRaisesRegex(ValueError, "Unsupported schema"):
            module.check_schema_contract({"type": "object", "allOf": []})

    def test_boolean_not_integer_nested_enum_unique_and_bounds(self):
        data = valid_listing()
        data["category_id"] = True
        data["tags"] = ["organic", "organic"]
        data["metadata"]["validation_method"] = "confirmed"
        data["metadata"]["quality_score"] = -1
        schema = json.loads((ROOT / "scripts/validation/listing_schema.json").read_text())
        errors = module.schema_diagnostics(data, schema)
        self.assertTrue({"type", "uniqueItems", "enum", "minimum"} <= {e["code"] for e in errors})


class RepositoryCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog, cls.manifest, cls.quarantine = module.build_catalog(ROOT, BASE_REVISION)

    def test_every_repository_listing_covered_and_hash_equal(self):
        expected = {p.relative_to(ROOT).as_posix() for p in (ROOT / "listings").rglob("*") if p.is_file() and not module.excluded(p.relative_to(ROOT).as_posix())}
        actual = {l["source_path"] for l in self.catalog["listings"]}
        self.assertEqual(expected, actual)
        for listing in self.catalog["listings"]:
            raw = (ROOT / listing["source_path"]).read_bytes()
            self.assertEqual(base64.b64decode(listing["source_bytes_base64"]), raw)
            self.assertEqual(listing["source_sha256"], hashlib.sha256(raw).hexdigest())

    def test_catalog_schema_validates(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("Optional jsonschema not installed; use project validation venv")
        schema = json.loads((ROOT / "data/cognitive/catalog_schema.json").read_text())
        jsonschema.Draft7Validator.check_schema(schema)
        jsonschema.Draft7Validator(schema).validate(self.catalog)

    def test_manifest_completeness_and_referential_integrity(self):
        paths = {s["source_path"] for s in self.manifest["sources"]}
        self.assertTrue(set(module.first_party_paths(ROOT)) <= paths)
        for source in self.manifest["sources"]:
            self.assertEqual(source["source_sha256"], hashlib.sha256((ROOT / source["source_path"]).read_bytes()).hexdigest(), source["source_path"])
        suppliers = {s["id"] for s in self.catalog["suppliers"]}
        categories = {c["id"] for c in self.catalog["categories"]}
        listings = {l["id"] for l in self.catalog["listings"]}
        evidence = {e["id"] for e in self.catalog["evidence"]}
        for listing in self.catalog["listings"]:
            self.assertTrue(listing["supplier_id"] is None or listing["supplier_id"] in suppliers)
            self.assertTrue(listing["category_id"] is None or listing["category_id"] in categories)
            self.assertTrue(set(listing["evidence_ids"]) <= evidence)
        for claim in self.catalog["claims"]:
            self.assertIn(claim["listing_id"], listings)
            self.assertTrue(set(claim["evidence_ids"]) <= evidence)
            self.assertEqual(claim["evidence_status"], "asserted")
        self.assertEqual(len(listings), len(self.catalog["listings"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
