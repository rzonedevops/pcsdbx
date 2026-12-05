# Supplier capture and legacy schema guide

Version 2.0 — 5 December 2026. This replaces the obsolete February guide. `scripts/validation/listing_schema.json` is the sole authoritative legacy schema. The former `id/name/category/subcategory/products/headquarters/geographic_coverage/last_updated` example was incompatible; do not use it or pad product arrays to meet invented minimums.

## Which record are you producing?

A legacy supplier listing belongs in `listings/` only after it satisfies the existing schema. A source-grounded public price observation can be saved in `docs/research/` before a full quote or technical dossier exists. A reviewed Offer belongs to the future qualification layer and must meet `docs/architecture/qualification.schema.json` plus implemented relational/evidence gates. These are distinct artifacts; structural success never means commercial approval.

Use `docs/research/CAPTURE_WORKFLOW.md` to choose a lane, claim a supplier-level work item, capture once and hand off the smallest unresolved field. Qualified API collections remain empty while contract and qualification gates are incomplete. Public-price capture is not blocked by those implementation tasks.

## Existing listing rules

The seven required fields are `schema_version`, `category_id`, `listing_id`, `category_path`, `url`, `status` and `date_added`. Read their types and allowed values from the schema rather than repeating a second schema here. Category and listing IDs support strings or integers, but accepting a string structurally does not establish a reviewed taxonomy identity. Do not invent an external category number to make validation pass.

`company_name`, `website`, `email`, `description`, `product_highlights`, `certifications` and other schema-declared properties are optional. Omit an unknown optional email or website in a new legacy record. The current schema does not permit JSON null for those string fields. Do not write empty strings, “Unknown,” “contact supplier” or guessed domains. Preserve any historical raw values during a separately reviewed normalization.

Top-level `additionalProperties:false` is active. `pricing_tier`, `products`, `minimum_order`, `lead_time`, `contact_email`, `linkedin` and `key_products` are not permitted legacy top-level properties. Keep source observations and typed price packets outside legacy listing payloads; do not hide structured data in arbitrary metadata keys. Never enable all unknown properties just to improve a compliance statistic.

Use permitted tag and metadata enums only. `metadata.data_source` currently accepts `website`, `manual_entry`, `api` or `scraper`; neither a research filename nor `ai_research` is an allowed value. Record detailed provenance in the research packet. An allowed source enum describes a capture channel, not trust or review status. Dates and observation times must reflect what actually occurred, not a re-run date or invented validity period.

The adjacent `supplier-listing-template.json` is a schema-valid example with explicit replacement sentinels, not a live supplier. Replace its identifiers, path, URL and date; never copy it into `listings/` unchanged. No product count, certification, shipping geography or price is prefilled.

## Validation before publication

Install `scripts/requirements-pilot.txt` first; it pins `rfc3986-validator` so URI checks are registered. Validate affected files with `Draft7Validator(schema, format_checker=FormatChecker())`, and use `.github/scripts/validate_repo.py`'s `validate_json_schema(path)` for its calendar-date and folder diagnostics. Python jsonschema needs both an explicit checker and its format dependencies; a missing optional dependency can silently skip URI validation. The repository validator fails explicitly if URI/email checkers are unavailable, with a bare-domain regression test. Schema-valid URL/email syntax does not prove the address works or belongs to the supplier.

Run `python -m pytest tests/test_repository_schema_alignment.py -q` during template work. Before publication, run the full Python tests and OpenAPI validation, finish all source edits, regenerate the catalog once and check deterministic regeneration. Preserve old immutable snapshots and archived measurement baselines. The preexisting 1,304 quarantined files are a known backlog, not a reason to disable validation of new records.

## Proposed changes are not active rules

The schema-adjustment review recommends a separate versioned capture/normalization layer with explicit unknowns, provenance and category resolution. It does not weaken the legacy schema or promote old files. Any actual schema migration needs positive/negative fixtures, explicit version dispatch and compatibility tests across the repository validator, catalog builder, templates, importer and API. Draft-07 does not support `unevaluatedProperties`; do not silently mix schema dialects.
