#!/usr/bin/env python3
"""Structural validation against the authoritative legacy listing schema.

Syntax/schema validity is not supplier, certificate or commercial verification.
"""
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from jsonschema import Draft7Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
LISTINGS_DIR = ROOT / "listings"
SCHEMA_PATH = ROOT / "scripts/validation/listing_schema.json"
REQUIRED_FIELDS = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))["required"]
FORMAT_CHECKER = FormatChecker()
MISSING_FORMATS = {"uri", "email"} - set(FORMAT_CHECKER.checkers)
if MISSING_FORMATS:
    raise RuntimeError(
        "Missing required JSON Schema format checkers: "
        + ", ".join(sorted(MISSING_FORMATS))
        + "; install scripts/requirements-pilot.txt"
    )


def validate_json_schema(filepath):
    errors, warnings = [], []
    try:
        data = json.loads(Path(filepath).read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        return [f"Invalid/unreadable JSON: {exc}"], []
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    for error in sorted(Draft7Validator(schema, format_checker=FORMAT_CHECKER).iter_errors(data), key=lambda e: str(list(e.path))):
        location = ".".join(str(part) for part in error.path) or "$"
        errors.append(f"{location}: {error.message}")
    if isinstance(data, dict):
        if isinstance(data.get("date_added"), str):
            try:
                datetime.strptime(data["date_added"], "%Y-%m-%d")
            except ValueError:
                errors.append("date_added: not a real YYYY-MM-DD calendar date")
        if not data.get("company_name"):
            warnings.append("No company_name; structural validity does not prove identity")
        if not data.get("website"):
            warnings.append("No supplier website; provenance requires qualification")
        try:
            folder = Path(filepath).resolve().parent.relative_to(LISTINGS_DIR).as_posix()
            if data.get("category_path") != folder:
                warnings.append(f"Declared category_path differs from source folder {folder}")
        except ValueError:
            pass
    return errors, warnings


def validate_repository():
    report = {
        "total_files": 0, "valid_files": 0, "files_with_errors": 0,
        "files_with_warnings": 0, "errors": {}, "warnings": {},
        "duplicate_ids": [], "category_counts": defaultdict(int),
        "subcategory_counts": defaultdict(lambda: defaultdict(int))
    }
    seen = {}
    for filepath in sorted(LISTINGS_DIR.rglob("*.json")):
        key = filepath.relative_to(LISTINGS_DIR).as_posix()
        report["total_files"] += 1
        errors, warnings = validate_json_schema(filepath)
        if errors:
            report["files_with_errors"] += 1
            report["errors"][key] = errors
        else:
            report["valid_files"] += 1
        if warnings:
            report["files_with_warnings"] += 1
            report["warnings"][key] = warnings
        try:
            data = json.loads(filepath.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if not isinstance(data, dict):
            continue
        path, identifier = data.get("category_path"), data.get("listing_id")
        if isinstance(path, str) and isinstance(identifier, (str, int)):
            identity = (path, str(identifier))
            if identity in seen:
                report["duplicate_ids"].append({"id": list(identity), "files": [seen[identity], key]})
            seen[identity] = key
        parts = filepath.parent.relative_to(LISTINGS_DIR).as_posix().split("/")
        report["category_counts"][parts[0]] += 1
        report["subcategory_counts"][parts[0]]["/".join(parts[1:])] += 1
    return report


def generate_report(report):
    lines = ["# Repository structural validation", "",
             f"Observed: {datetime.now(timezone.utc).isoformat()}", "",
             f"Total JSON source files: {report['total_files']}",
             f"Schema/calendar-valid: {report['valid_files']}",
             f"Files with errors: {report['files_with_errors']}",
             f"Files with warnings: {report['files_with_warnings']}", "",
             "Legacy failures remain source records and are quarantined in the cognitive catalog. Schema compliance is not factual verification.", ""]
    for label, group in (("Errors", report["errors"]), ("Warnings", report["warnings"])):
        lines.extend([f"## {label}", ""])
        for path, messages in sorted(group.items()):
            lines.extend([f"### `{path}`", ""] + [f"- {message}" for message in messages] + [""])
    lines.extend(["## Duplicate category-scoped listing IDs", "", json.dumps(report["duplicate_ids"], indent=2), ""])
    return "\n".join(lines)


def main():
    report = validate_repository()
    (ROOT / ".github/maintenance_report.md").write_text(generate_report(report), encoding="utf-8")
    issues = bool(report["files_with_errors"] or report["duplicate_ids"])
    print(json.dumps({key: report[key] for key in ("total_files", "valid_files", "files_with_errors", "files_with_warnings")}, indent=2))
    if output := os.getenv("GITHUB_OUTPUT"):
        with open(output, "a", encoding="utf-8") as stream:
            stream.write(f"issues_found={str(issues).lower()}\ntotal_files={report['total_files']}\nvalid_files={report['valid_files']}\nerror_count={report['files_with_errors']}\n")
    return int(issues)


if __name__ == "__main__":
    sys.exit(main())
