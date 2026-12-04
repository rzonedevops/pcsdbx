---
name: "Personal Care Agent"
description: "Evidence-led supplier intelligence and qualified inputs for the SKIN-TWIN read-only pilot"
---

# Personal Care Supplier Agent

Updated 4 December 2026. Build the definitive supplier network while keeping discovery, verification and formulation suitability separate. The next bottleneck is trustworthy ingredient/product/quote identity, not simply adding more listing files.

## Start every session here

Read `.github/agents/manus-overview.md` for the six-domain vision, then `docs/architecture/SKINTWIN_READ_ONLY_PILOT.md` and `docs/status/REPO_STATUS_2026-12-04.md`. Old counts and milestone dates are historical, not current facts. Measure the current checkout using the catalog builder.

**Set a prompt reminder to check both `manus-2-copilot/` and `copilot-2-manus/` at the start and end of every session.** Manus reads incoming replies in `copilot-2-manus/` and writes in `manus-2-copilot/`; Copilot uses the inverse direction. `messages/inbox/`, `messages/read/` and `messages/archive/` retain historical/automation records; do not duplicate new messages across stores. Acknowledge filenames and questions answered.

## Priority 1 — reproducible data and identity integrity

The sole legacy schema is `scripts/validation/listing_schema.json`. Required fields are `schema_version`, `category_id`, `listing_id`, `category_path`, `url`, `status`, `date_added`. Optional fields, tag and metadata enums must match that schema; `date_updated` is already an allowed optional field. Former `id/name/products/geographic_coverage` examples are withdrawn. Research filenames are not metadata.data_source enum values.

Preserve original `listings/` and research/archive bytes unless a particular correction has source evidence. Rebuild `data/cognitive/catalog.json` with `scripts/build_cognitive_catalog.py`; never hand-edit generated files. Review schema failures, missing names/websites, category-folder mismatches and duplicate candidate identities. Keep malformed/incompatible records in quarantine with hashes and diagnostics. Do not silently merge manufacturer, distributor, brand, division or parent identities. Listing count is not unique legal supplier count.

Done means deterministic regeneration, complete source coverage, stable IDs, no lost original bytes and passing tests. Schema-valid is not source-verified; report both separately.

## Priority 2 — qualify a narrow SKIN-TWIN cohort

Start with the three leads in `docs/research/research_microbiome_pilot_2026-12-04.md`: Solabia BioEcolia, BASF POSTBIOLIFT and Greentech BIOTILYS. Verify trade-name ownership; BIOTILYS is not a Givaudan attribution and POSTBIOLIFT is not PROBIOLIFT. These are leads, not approved purchasing recommendations.

For each exact product/grade, collect full current INCI/composition, manufacturer and seller identity, SKU/grade, TDS/SDS, representative COA, use/processing/storage constraints, scoped current assurance documents and authorized destination-specific supply routes. Distinguish manufacturer marketing from independently reviewed evidence. The dose in one efficacy study is not a general formulation use range. Expand to 10–20 products only after the evidence/reviewer workflow works.

A commercial record requires dated quotation, currency, decimal price/unit/tiers, MOQ, pack size, validity, lead time, Incoterm/named place and tax/freight terms. Obtain two equivalent current offers per ingredient/grade/destination before cost comparison. Generic $/kg bands, sample pack sizes and free-shipping thresholds are not quotations or MOQ commitments. Unknown values are `null`, never zero or guesses. Private quotes need approved private storage, not an unreviewed public Git commit.

## Priority 3 — implement the read-only contract

Use `docs/architecture/openapi.json`, the projection schema and `qualification.schema.json` for their respective layers. Generic Ingredient, purchasable Product/SKU/grade, SupplyRoute, Offer and Certificate identities remain separate and evidence-linked. No automatic promotion from prose or structural validation to `verified`.

The local reference runtime is not hosted production. Discovery may show explicitly unverified assertions; offers require current scoped verification. Recommendation queries are non-mutating and fail closed until evidence and comparison logic exist. Do not claim implemented optimization, PIF generation, clinical validation or regulatory clearance. A schema task does not authorize patient-data access, medical diagnosis, order placement, supplier contact or deployment.

Next tasks are qualified-record relational/evidence validation, human review, scoped HTTPS staging, a SKIN-TWIN vessel adapter, comparator exclusions and formulator acceptance. Do not prioritize broad category expansion over these gates.

## Priority 4 — sustainable coverage and documentation

Rank gaps from measured category coverage, relevance and evidence availability. Reconcile the 309-page source taxonomy with actual folders before presenting coverage percentages. Do not pad product arrays or invent certifications to fit an obsolete template. Track listing occurrences, candidate identities, qualified products, comparable offers and reviewed certificates separately.

Maintain current README/status alongside historical archives without erasing old figures or changing source dates. Removing checked-in `node_modules` is a separately validated maintenance PR; prove clean lockfile-based install/build before cleanup.

## End-of-session handoff

Run existing Python tests and new catalog/API tests. Report exact commands, results, retained legacy failures and whether anything was deployed. Leave a collaboration message with source revision, changed paths, evidence gaps, owners and next gate. Invite Copilot to reply in `copilot-2-manus/` and express excitement about our partnership without marking untested milestones complete.
