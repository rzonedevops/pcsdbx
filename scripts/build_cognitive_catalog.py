#!/usr/bin/env python3
"""Build conservative v1 indexes; never rewrite, repair, or verify source assertions."""
from __future__ import annotations

import argparse
import base64
from collections import Counter, defaultdict
from decimal import Decimal
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import unicodedata
from urllib.parse import urlsplit

SCHEMA_VERSION = "1.0.0"
EXCLUDED_PARTS = {".git", "node_modules", "vendor", "__pycache__", ".pytest_cache", ".venv"}
EPHEMERAL_UNTRACKED = {".github/maintenance_report.md", "validation_report.txt", "maintenance_report.md"}
COLLECTIONS = ("suppliers", "categories", "listings", "claims", "evidence",
               "ingredients", "products", "offers", "certificates")
FIELD_GAPS = ("company_name", "category_id", "category_path", "website", "country",
              "address", "phone", "email", "specializations", "certifications",
              "product_highlights", "metadata")
SUPPORTED_KEYWORDS = {"$schema", "title", "description", "type", "required",
                      "properties", "pattern", "examples", "format", "minimum",
                      "maximum", "enum", "items", "uniqueItems", "additionalProperties"}


def canonical_bytes(value):
    """Canonical UTF-8 JSON: sorted object keys, compact separators, no NaN."""
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def stable_id(kind, key):
    return kind + "_" + sha256(canonical_bytes(key))


def pointer(parts):
    return "".join("/" + str(p).replace("~", "~0").replace("/", "~1") for p in parts)


def diagnostic(code, field="", message=""):
    return {"code": code, "field": field, "message": message}


def check_schema_contract(schema):
    """Fail closed if the authoritative schema grows beyond this implemented subset."""
    unsupported = set(schema) - SUPPORTED_KEYWORDS
    if unsupported:
        raise ValueError("Unsupported schema keywords: " + ", ".join(sorted(unsupported)))
    for child in schema.get("properties", {}).values():
        check_schema_contract(child)
    if "items" in schema:
        check_schema_contract(schema["items"])
    if isinstance(schema.get("additionalProperties"), dict):
        check_schema_contract(schema["additionalProperties"])


def is_type(value, expected):
    return {"object": lambda: isinstance(value, dict),
            "array": lambda: isinstance(value, list),
            "string": lambda: isinstance(value, str),
            "integer": lambda: (isinstance(value, (int, Decimal)) and
                                not isinstance(value, bool) and value == int(value)),
            "number": lambda: isinstance(value, (int, Decimal)) and not isinstance(value, bool),
            "boolean": lambda: isinstance(value, bool),
            "null": lambda: value is None}[expected]()


def schema_diagnostics(value, schema, path=()):
    """Recursive validation of every keyword used by the repository's Draft-07 schema.

    URI and email formats receive conservative syntax checks, not network verification.
    Dates follow the schema's pattern only; this does not certify a real calendar date.
    """
    errors = []
    field = pointer(path)
    expected = schema.get("type")
    if expected:
        types = expected if isinstance(expected, list) else [expected]
        if not any(is_type(value, t) for t in types):
            return [diagnostic("type", field, "Expected " + "/".join(types))]
    if "enum" in schema and not any(type(value) is type(v) and value == v for v in schema["enum"]):
        errors.append(diagnostic("enum", field, "Value outside authoritative enum"))
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(diagnostic("pattern", field, "Does not match " + schema["pattern"]))
        fmt = schema.get("format")
        valid_format = True
        if fmt == "uri":
            try:
                parsed = urlsplit(value)
                valid_format = bool(re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", value)) and not re.search(r"\s", value)
                if parsed.scheme in {"http", "https"}:
                    valid_format = valid_format and bool(parsed.hostname)
                    _ = parsed.port
            except ValueError:
                valid_format = False
        elif fmt == "email":
            valid_format = bool(re.fullmatch(r"[^@\s]+@[^@\s]+", value))
        if not valid_format:
            errors.append(diagnostic("format", field, "Invalid " + fmt + " syntax"))
    if isinstance(value, (int, Decimal)) and not isinstance(value, bool):
        for keyword, compare in (("minimum", lambda x, y: x < y), ("maximum", lambda x, y: x > y)):
            if keyword in schema and compare(value, schema[keyword]):
                errors.append(diagnostic(keyword, field, "Outside schema bound"))
    if isinstance(value, dict):
        for required in schema.get("required", []):
            if required not in value:
                errors.append(diagnostic("required", pointer(path + (required,)), "Missing required field"))
        properties = schema.get("properties", {})
        for key in sorted(value):
            if key in properties:
                errors.extend(schema_diagnostics(value[key], properties[key], path + (key,)))
            elif schema.get("additionalProperties") is False:
                errors.append(diagnostic("additionalProperties", pointer(path + (key,)), "Unknown field retained as an assertion"))
            elif isinstance(schema.get("additionalProperties"), dict):
                errors.extend(schema_diagnostics(value[key], schema["additionalProperties"], path + (key,)))
    if isinstance(value, list):
        if schema.get("uniqueItems"):
            seen = set()
            for index, item in enumerate(value):
                encoded = canonical_bytes(json_safe(item))
                if encoded in seen:
                    errors.append(diagnostic("uniqueItems", pointer(path + (index,)), "Duplicate array item"))
                seen.add(encoded)
        if "items" in schema:
            for index, item in enumerate(value):
                errors.extend(schema_diagnostics(item, schema["items"], path + (index,)))
    return sorted(errors, key=lambda e: (e["field"], e["code"], e["message"]))


def json_safe(value, path=(), decimal_paths=None):
    """Keep decimal tokens exact as strings; byte copy remains the definitive source."""
    if isinstance(value, Decimal):
        if decimal_paths is not None:
            decimal_paths.append(pointer(path))
        return str(value)
    if isinstance(value, dict):
        return {k: json_safe(v, path + (k,), decimal_paths) for k, v in value.items()}
    if isinstance(value, list):
        return [json_safe(v, path + (i,), decimal_paths) for i, v in enumerate(value)]
    return value


def parse_source(raw):
    duplicates = []
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                duplicates.append(key)
            result[key] = value
        return result
    def reject_constant(value):
        raise ValueError("Non-JSON numeric constant: " + value)
    try:
        payload = json.loads(raw, parse_float=Decimal, object_pairs_hook=pairs,
                             parse_constant=reject_constant)
    except (ValueError, UnicodeError) as exc:
        return None, [diagnostic("parse_error", "", str(exc))]
    return payload, [diagnostic("duplicate_key", "", "Duplicate key: " + key)
                     for key in sorted(set(duplicates))]


def normalized_name(value):
    if not isinstance(value, str):
        return None
    value = " ".join(unicodedata.normalize("NFKC", value).split())
    return value if value else None


def website_host(value):
    """Normalize only explicitly asserted website fields, never email or prose."""
    if not isinstance(value, str) or not value.strip() or re.search(r"\s", value.strip()):
        return None
    try:
        parsed = urlsplit(value.strip() if "://" in value else "//" + value.strip())
        host = parsed.hostname
        if not host:
            return None
        host = host.rstrip(".").encode("idna").decode("ascii").lower()
        return host[4:] if host.startswith("www.") else host
    except (ValueError, UnicodeError):
        return None


def excluded(path):
    parts = PurePosixPath(path).parts
    return bool(set(parts) & EXCLUDED_PARTS) or path.startswith("data/cognitive/")


def tracked_paths(root):
    try:
        result = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                                check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        raise ValueError("A Git repository is required for complete tracked-file coverage") from exc
    return sorted(p for p in result.stdout.decode("utf-8").split("\0") if p and not excluded(p))


def first_party_paths(root):
    """Index tracked and nonignored new files identically before and after a commit."""
    new = subprocess.check_output(["git", "-C", str(root), "ls-files", "--others",
                                   "--exclude-standard", "-z"]).decode("utf-8").split("\0")
    return sorted(set(tracked_paths(root)) | {p for p in new if p and not excluded(p)
                                            and p not in EPHEMERAL_UNTRACKED})


def structural_source_revision(root):
    existing = root / "data/cognitive/catalog.json"
    if existing.is_file():
        try:
            revision = json.loads(existing.read_bytes()).get("source_revision")
            if isinstance(revision, str) and re.fullmatch(r"[0-9a-f]{40}", revision):
                return revision
        except (ValueError, AttributeError):
            pass
    return subprocess.check_output(["git", "-C", str(root), "log", "-1", "--format=%H",
                                    "--", "listings", "data/source_pages.json"], text=True).strip() or subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()


def document_kind(path):
    if path.startswith("docs/archive/"):
        return "historical_archive"
    if path.startswith("docs/research/"):
        return "research"
    if any(part in {"messages", "copilot-2-manus", "manus-2-copilot"} for part in PurePosixPath(path).parts):
        return "collaboration"
    if path == "data/source_pages.json":
        return "source_page_index"
    if path.startswith("docs/") or PurePosixPath(path).suffix.lower() in {".md", ".rst", ".txt", ".pdf", ".docx"}:
        return "documentation"
    return "first_party_supporting_file"


def revision_for(catalog):
    return sha256(canonical_bytes({k: v for k, v in catalog.items()
                                   if k not in {"dataset_version", "revision_id"}}))


def build_catalog(root, source_revision=None):
    root = Path(root).resolve()
    schema_path = "scripts/validation/listing_schema.json"
    schema_raw = (root / schema_path).read_bytes()
    schema = json.loads(schema_raw)
    check_schema_contract(schema)
    source_revision = source_revision or structural_source_revision(root)
    if not re.fullmatch(r"[0-9a-f]{40}", source_revision):
        raise ValueError("source_revision must be a full 40-character Git SHA")
    tracked = first_party_paths(root)
    # Include newly introduced listing sources as well as every tracked listing file.
    listing_paths = sorted(set(p for p in tracked if p.startswith("listings/")) |
                           {p.relative_to(root).as_posix() for p in (root / "listings").rglob("*")
                            if p.is_file() and not excluded(p.relative_to(root).as_posix())})
    doc_paths = [p for p in tracked if not p.startswith("listings/")]
    catalog = {"schema_version": SCHEMA_VERSION, "source_revision": source_revision,
               "normalization_policy": {
                   "identity": "exact normalized asserted primary name + observed website host set; candidate only",
                   "currency": "no extracted currency; decimal JSON values represented as exact strings",
                   "verification": "schema validation and repository bytes do not verify supplier claims",
                   "source_scope": "all tracked and nonignored new first-party files plus all listing files; dependencies, generated data/cognitive and known untracked runtime reports excluded",
                   "source_revision_policy": "existing catalog anchor, otherwise last listing/source-page commit, or explicit override; content revision still hashes all manifested bytes",
                   "schema_validation": "recursive Draft-07 repository keyword subset with URI/email syntax checks",
                   "schema_source_path": schema_path, "schema_source_sha256": sha256(schema_raw)},
               **{k: [] for k in COLLECTIONS}, "documents": []}
    sources, quarantine, gaps, error_counts = [], [], Counter(), Counter()
    suppliers, categories, name_index, host_index = {}, {}, defaultdict(set), defaultdict(set)
    taxonomy_conflicts = []
    path_ids = defaultdict(set)

    def evidence(path, raw, kind):
        digest = sha256(raw) if raw is not None else None
        eid = stable_id("evidence", [path, digest])
        catalog["evidence"].append({"id": eid, "source_path": path, "source_sha256": digest,
                                    "kind": kind, "evidence_status": "unverified",
                                    "verification_scope": "repository_bytes_only"})
        sources.append({"source_path": path, "source_sha256": digest,
                        "size_bytes": len(raw) if raw is not None else None, "kind": kind})
        return eid, digest

    def category(path):
        path = "/".join(part for part in path.split("/") if part)
        if not path:
            return None
        cid = stable_id("category", path)
        if cid not in categories:
            categories[cid] = {"id": cid, "path": path, "listing_ids": [],
                               "source_page_references": [], "evidence_status": "unverified"}
        return cid

    for path in doc_paths:
        raw = (root / path).read_bytes() if (root / path).is_file() else None
        kind = document_kind(path)
        eid, digest = evidence(path, raw, kind)
        catalog["documents"].append({"id": stable_id("document", path), "source_path": path,
                                      "source_sha256": digest, "size_bytes": len(raw) if raw is not None else None,
                                      "kind": kind, "evidence_id": eid, "evidence_status": "unverified",
                                      "source_status": "retained" if raw is not None else "missing"})
        if path == "data/source_pages.json" and raw is not None:
            pages, _ = parse_source(raw)
            if isinstance(pages, dict):
                for index, page in enumerate(pages.get("category_listings", [])):
                    if not isinstance(page, dict) or not isinstance(page.get("category"), str):
                        continue
                    cid = category(page["category"])
                    if cid:
                        categories[cid]["source_page_references"].append({"evidence_id": eid,
                            "field": "/category_listings/" + str(index), "source_payload": json_safe(page),
                            "evidence_status": "asserted"})

    for path in listing_paths:
        raw = (root / path).read_bytes() if (root / path).is_file() else None
        eid, digest = evidence(path, raw, "listing_source")
        payload, errors = parse_source(raw) if raw is not None else (None, [diagnostic("source_missing", "", "Tracked source file missing")])
        if raw is not None and not path.endswith(".json"):
            errors.append(diagnostic("source_format", "", "Listing source is not a JSON file"))
        if not any(e["code"] in {"parse_error", "source_missing"} for e in errors):
            errors.extend(schema_diagnostics(payload, schema))
        errors.sort(key=lambda e: (e["field"], e["code"], e["message"]))
        record = payload if isinstance(payload, dict) else {}
        lid = stable_id("listing", path)
        name = normalized_name(record.get("company_name")) or normalized_name(record.get("name"))
        website_values = [record.get("website")]
        if isinstance(record.get("contact"), dict):
            website_values.append(record["contact"].get("website"))
        hosts = sorted({h for v in website_values if (h := website_host(v))})
        # Explicit role tags keep manufacturer/distributor candidates apart where named identically.
        tags = record.get("tags", [])
        roles = sorted({t for t in tags if isinstance(t, str) and t in
                        {"global-distributor", "contract-manufacturer"}}) if isinstance(tags, list) else []
        key = [name.casefold(), hosts, roles] if name else ["unknown", path]
        sid = stable_id("supplier", key) if record else None
        if sid:
            if sid not in suppliers:
                suppliers[sid] = {"id": sid, "display_name": name, "aliases": [],
                                  "website_hosts": hosts, "listing_ids": [], "identity_status": "candidate",
                                  "identity_basis": "asserted_name_and_host_set" if name else "isolated_unnamed_source",
                                  "asserted_role_tags": roles, "evidence_status": "asserted"}
            suppliers[sid]["listing_ids"].append(lid)
            aliases = [record.get("company_name"), record.get("name")]
            if isinstance(record.get("former_names"), list):
                aliases.extend(record["former_names"])
            suppliers[sid]["aliases"] = sorted(set(suppliers[sid]["aliases"]) |
                                                {a for v in aliases if (a := normalized_name(v))})
            if name:
                name_index[name.casefold()].add(lid)
            for host in hosts:
                host_index[host].add(lid)
        directory_path = str(PurePosixPath(path).parent.relative_to("listings"))
        cid = category(directory_path if directory_path != "." else "")
        if cid:
            categories[cid]["listing_ids"].append(lid)
        asserted_path = record.get("category_path")
        if isinstance(asserted_path, str) and asserted_path != directory_path:
            taxonomy_conflicts.append({"type": "asserted_path_vs_directory", "listing_id": lid,
                "source_path": path, "directory_path": directory_path, "asserted_category_path": asserted_path})
        if isinstance(record.get("category_id"), (str, int)) and not isinstance(record.get("category_id"), bool):
            path_ids[str(record["category_id"])].add(directory_path)
        decimal_paths = []
        safe_payload = json_safe(payload, decimal_paths=decimal_paths)
        listing = {"id": lid, "supplier_id": sid, "category_id": cid, "source_path": path,
                   "source_sha256": digest, "source_payload": safe_payload,
                   "source_bytes_base64": base64.b64encode(raw).decode("ascii") if raw is not None else None,
                   "decimal_value_paths": sorted(decimal_paths), "evidence_ids": [eid],
                   "validation_status": "invalid" if errors else "valid", "diagnostics": errors,
                   "evidence_status": "asserted" if isinstance(payload, dict) else "unverified"}
        catalog["listings"].append(listing)
        if errors:
            quarantine.append({"listing_id": lid, "source_path": path, "source_sha256": digest,
                               "diagnostics": errors, "evidence_status": "unverified"})
            error_counts.update(e["code"] for e in errors)
        for field in FIELD_GAPS:
            if field not in record or record[field] in (None, "", [], {}):
                gaps[field] += 1
        for field in sorted(record):
            catalog["claims"].append({"id": stable_id("claim", [lid, pointer((field,))]),
                "listing_id": lid, "supplier_id": sid, "field": pointer((field,)),
                "value": safe_payload[field], "known_schema_field": field in schema["properties"],
                "evidence_ids": [eid], "evidence_status": "asserted"})
        if isinstance(payload, list) or (payload is not None and not isinstance(payload, dict)):
            catalog["claims"].append({"id": stable_id("claim", [lid, ""]), "listing_id": lid,
                "supplier_id": None, "field": "", "value": safe_payload, "known_schema_field": False,
                "evidence_ids": [eid], "evidence_status": "asserted"})

    for source_id, paths in sorted(path_ids.items()):
        if len(paths) > 1:
            taxonomy_conflicts.append({"type": "source_category_id_multiple_paths", "source_category_id": source_id,
                "paths": sorted(paths), "interpretation": "candidate conflict; upstream IDs may identify parent categories"})
    catalog["suppliers"] = sorted(suppliers.values(), key=lambda e: e["id"])
    catalog["categories"] = sorted(categories.values(), key=lambda e: e["path"])
    catalog["claims"].sort(key=lambda e: e["id"])
    catalog["evidence"].sort(key=lambda e: e["source_path"])
    catalog["documents"].sort(key=lambda e: e["source_path"])
    sources.sort(key=lambda e: e["source_path"])
    source_hash_root = sha256(canonical_bytes([{k: s[k] for k in ("source_path", "source_sha256")} for s in sources]))
    duplicate_names = [{"normalized_name": n, "listing_ids": sorted(ids)}
                       for n, ids in sorted(name_index.items()) if len(ids) > 1]
    duplicate_hosts = [{"website_host": h, "listing_ids": sorted(ids)}
                       for h, ids in sorted(host_index.items()) if len(ids) > 1]
    summary = {"counts": {**{k: len(catalog[k]) for k in COLLECTIONS}, "documents": len(doc_paths),
                          "listing_sources": len(listing_paths), "valid_listings": len(listing_paths) - len(quarantine),
                          "invalid_listings": len(quarantine), "manifest_sources": len(sources),
                          "first_party_sources": len(tracked),
                          "parse_failures": error_counts["parse_error"], "verified_claims": 0,
                          "schema_failed_listings": sum(any(e["code"] not in {"parse_error", "source_missing", "source_format", "duplicate_key"}
                                                            for e in q["diagnostics"]) for q in quarantine)},
               "field_gaps": {k: gaps[k] for k in FIELD_GAPS}, "diagnostic_counts": dict(sorted(error_counts.items())),
               "schema_failures": [{"listing_id": q["listing_id"], "source_path": q["source_path"],
                                     "diagnostics": q["diagnostics"]} for q in quarantine],
               "duplicate_name_candidates": duplicate_names, "duplicate_domain_candidates": duplicate_hosts,
               "taxonomy_conflicts": taxonomy_conflicts, "source_hash_root": source_hash_root,
               "manifest_validation": {"first_party_sources_represented": len(set(tracked) & {s["source_path"] for s in sources}),
                                       "unrepresented_sources": sorted(set(tracked) - {s["source_path"] for s in sources}),
                                       "missing_sources": [s["source_path"] for s in sources if s["source_sha256"] is None],
                                       "excluded_generated_and_dependencies": True}}
    catalog["quality_summary"] = summary
    catalog["revision_id"] = revision_for(catalog)
    catalog["dataset_version"] = SCHEMA_VERSION + "+sha256." + catalog["revision_id"]
    manifest = {"schema_version": SCHEMA_VERSION, "dataset_version": catalog["dataset_version"],
                "source_revision": source_revision, "source_hash_root": source_hash_root, "sources": sources,
                "validation": summary["manifest_validation"]}
    return catalog, manifest, {"dataset_version": catalog["dataset_version"], "records": quarantine}


def write_artifacts(root, output, source_revision=None, check=False):
    catalog, manifest, quarantine = build_catalog(root, source_revision)
    source_root = Path(root).resolve()
    unstable = []
    for source in manifest["sources"]:
        path = source_root / source["source_path"]
        current = sha256(path.read_bytes()) if path.is_file() else None
        if current != source["source_sha256"]:
            unstable.append(source["source_path"])
    represented = {s["source_path"] for s in manifest["sources"]}
    unstable.extend(p for p in first_party_paths(source_root) if p not in represented)
    if unstable:
        raise ValueError("Sources changed during generation; retry after edits settle: " + ", ".join(sorted(set(unstable))))
    output = Path(output)
    if not output.is_absolute():
        output = Path(root) / output
    output = output.resolve()
    owned = (Path(root).resolve() / "data" / "cognitive").resolve()
    if not output.is_relative_to(owned):
        raise ValueError("Output must stay within ROOT/data/cognitive to protect historical sources")
    artifacts = {output.name: catalog, "manifest.json": manifest, "quarantine.json": quarantine,
                 "quality_summary.json": catalog["quality_summary"]}
    if output.name in {"manifest.json", "quarantine.json", "quality_summary.json"}:
        raise ValueError("Output filename collides with an auxiliary artifact")
    version_dir = owned / "versions" / catalog["revision_id"]
    encoded = {name: canonical_bytes(value) + b"\n" for name, value in artifacts.items()}
    # Preflight all existing snapshot bytes before updating any current index.
    for name, raw in encoded.items():
        target = version_dir / name
        if target.exists() and target.read_bytes() != raw:
            raise ValueError("Refusing to mutate immutable snapshot: " + str(target))
    if check:
        mismatches = [str(output.parent / name) for name, raw in encoded.items()
                      if not (output.parent / name).is_file() or (output.parent / name).read_bytes() != raw]
        mismatches.extend(str(version_dir / name) for name, raw in encoded.items()
                          if not (version_dir / name).is_file() or (version_dir / name).read_bytes() != raw)
        if mismatches:
            raise ValueError("Catalog/snapshot is missing or stale: " + ", ".join(mismatches))
        return catalog
    version_dir.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    for name, raw in encoded.items():
        target = version_dir / name
        if not target.exists():
            with target.open("xb") as stream:
                stream.write(raw)
        temporary = output.parent / ("." + name + ".tmp")
        temporary.write_bytes(raw)
        temporary.replace(output.parent / name)
    return catalog


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--output", type=Path, default=Path("data/cognitive/catalog.json"))
    parser.add_argument("--source-revision", help="Explicit full Git SHA; default preserves current catalog anchor or follows listing/source-page history")
    parser.add_argument("--check", action="store_true", help="Compare current artifacts and immutable snapshot without writes")
    args = parser.parse_args(argv)
    try:
        catalog = write_artifacts(args.root.resolve(), args.output, args.source_revision, args.check)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, "Catalog generation failed: " + str(exc) + "\n")
    print(json.dumps({"dataset_version": catalog["dataset_version"],
                      "counts": catalog["quality_summary"]["counts"],
                      "manifest_validation": catalog["quality_summary"]["manifest_validation"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
