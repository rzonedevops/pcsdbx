# SKIN-TWIN read-only pilot: architecture and contract

The pilot separates **supplier discovery** from **qualified commercial comparison**. Existing supplier listings become a lossless, versioned discovery catalog. They do not become verified ingredients, certificates or quotes merely because they parse as JSON. The pilot exposes that catalog through a small authenticated read-only API. Recommendation requests fail closed until a reviewed product-level cohort and a comparison engine exist.

This design is version 1.0.0, dated 4 December 2026. It accompanies a local Python reference runtime, not a deployed production service. The machine-readable HTTP contract is [openapi.json](openapi.json). Future qualified records are defined by [qualification.schema.json](qualification.schema.json). The current source-projection format is defined separately in [COGNITIVE_DATA_MODEL.md](COGNITIVE_DATA_MODEL.md). These schemas have different purposes; the legacy listing schema remains authoritative for `listings/`.

## Four stages, with explicit trust boundaries

```text
Legacy JSON listings + source-page catalog + research/archive/message documents
  -> deterministic catalog builder and strict source-schema diagnostics
  -> immutable catalog, evidence pointers, claim records and quarantine index
  -> authenticated /pilot/v1 discovery API

Approved product dossiers + dated route-specific quotations + reviewed certificates
  -> separate qualification validation and human review [not implemented]
  -> qualified Ingredient / Product / SupplyRoute / Offer / Certificate records
  -> filtered pilot API + comparison engine [not implemented]
  -> SKIN-TWIN vessel adapter and formulator review [not implemented]
```

**Source layer.** Keep original file paths, bytes and Git history. Each record/document has a SHA-256 hash. The catalog preserves a listing's source payload, even if the payload uses an older or incompatible schema. Invalid JSON or non-object records are quarantined with a source pointer and diagnostic rather than discarded. An archive is historical evidence, not current availability.

**Canonical discovery layer.** Use stable IDs for listing, candidate supplier, category, assertion and evidence pointers. Supplier groups are candidate identity clusters, not resolved legal entities. Distinct manufacturer, brand, distributor and corporate group identities require explicit reviewed relationships. Shared website domains or similar names do not prove identity. Folder paths remain available alongside declared taxonomy so conflicts are detectable.

**Qualified layer.** Keep generic ingredient identity separate from manufacturer trade product, grade and SKU. Attach a quotation to the exact selling entity and supply route. Store assurance evidence with holder, scope, issuer, certificate number, validity and reviewer. This layer is empty in the initial projection. Research prose is not automatically parsed into commercial records.

**Serving layer.** Load one catalog snapshot into memory at startup. Do not write to Git, a database, supplier systems or customer records from any API request. Discovery endpoints can return unverified assertions with their status; they must never present them as purchase-ready. A server restart loads a different snapshot. A production implementation may atomically swap snapshots, but must not mix versions within one response or paginated result.

## Versioning, identity and provenance

`schema_version` is a semantic contract version, initially `1.0.0`. The legacy listing `schema_version` remains `1.0` or another supported legacy version and is retained inside `source_payload`. A breaking field/type/meaning change requires `/pilot/v2`; an additive optional field requires a documented minor schema version.

`dataset_version` is a content-derived snapshot identifier. Source revision and hashes are retained so a consumer can reproduce which files informed a recommendation. The catalog's document inventory excludes generated catalog files and dependencies to avoid self-hashing and irrelevant package noise. Changes to first-party source documents can legitimately change the dataset version. Never hand-edit a generated catalog.

New IDs are opaque stable strings; do not derive legal identity from a listing ID. Relationships use IDs, never fuzzy names. A future approved alias map must record old ID, canonical ID, relationship type, evidence and reviewer. A source listing can map to a candidate cluster without asserting a manufacturer/distributor relationship.

Every future qualified fact must reference one or more evidence records with an absolute source URL or retained source path, SHA-256, locator, observed date, publication date if available, source kind, evidence status and review decision. `observed_at` is not `published_at`; a web page fetched today may describe a 2022 study. A review proves the specified fact, not the entire supplier profile or regulatory suitability.

## Exact record responsibilities

**Ingredient.** Chemical or defined-composition identity: `id`, `inci_name`, `cas_numbers`, `functions`, `evidence_ids`, `evidence_status`, `review`. An INCI string alone does not identify concentration, carrier, grade, purity or interchangeability. Composition, safety limits and process constraints belong in the product dossier; patient suitability is outside the pilot.

**Product.** Purchasable trade identity: `id`, `manufacturer_id`, `trade_name`, `sku`, `grade`, `ingredient_ids`, composition and technical constraints, dossier evidence, assurance status and review. One INCI can occur in many non-equivalent products. Product IDs are independent of the candidate supplier name and must be approved against current manufacturer documentation.

**SupplyRoute.** Selling entity and authority: `id`, `seller_id`, `manufacturer_id`, `product_id`, `role`, origin and destination countries, territory and authorization evidence, status and review. “Global shipping” in a listing does not prove delivery, import clearance or distributor authorization for South Africa or any other destination.

**Offer.** A dated quotation: `id`, `supplier_id`, `product_id`, `supply_route_id`, `ingredient_ids`, `currency`, `price_tiers`, `moq`, `pack_size`, `lead_time_days`, `incoterm`, named place, origin/destination, tax/freight terms, `valid_from`, `valid_until`, `evidence_ids`, evidence status and review. Prices are decimal strings, not binary floats. Each tier uses a lower-bound quantity in kilograms and a unit price per kilogram. There is no automatic USD/ZAR conversion and no price comparison between unlike Incoterms or grades.

**Certificate.** Product/site/entity assurance: `id`, `holder_id`, `product_ids`, `site`, `certification_id`, `scheme`, `issuer`, `certificate_number`, `valid_from`, `valid_until`, `scope`, evidence IDs, status and review. A manufacturer webpage saying “COSMOS,” an organic company name, a patent, a palm-free claim or an ISO 16128 natural-origin percentage is not a substitute for a current scope-specific certificate. Certificate verification is distinct from ingredient safety and market compliance.

**Unknowns.** Optional but material unknown facts are explicit `null`. An empty array means no records available in this snapshot, not that no suppliers, offers or certifications exist globally. Unknown price is not zero. Unknown date is not today's date. No `pricing_tier` label can substitute for a dated currency-specific quote. No marketing claim is translated into a verified clinical or regulatory result.

The qualification JSON Schema specifies exact field types and closed objects. JSON Schema alone does not prove source authenticity or relational correctness. Before publishing qualified records, a separate gate must enforce referential integrity, quantity bounds, validity ordering, actual country/currency membership, reviewed evidence scope and document authenticity. That gate is required future work; the current projection does not implement it by pretending to verify empty data.

## HTTP surface

The API base is `/pilot/v1`. Discovery reads are `GET /dataset`, `/categories`, `/suppliers`, `/suppliers/{id}`, `/listings`, `/listings/{id}`, `/products`, `/ingredients`, `/evidence`, `/evidence/{id}`, `/certificates`, `/offers`, `/search` and `/quality`. `/healthz` returns only minimal liveness. All pilot routes require a bearer credential. There are no create, update, delete, order-placement, sample-submission or procurement-approval endpoints.

Collection responses use `{schema_version,dataset_version,request_id,data,page}`. `page` contains the effective `limit` and an opaque `next_cursor` or `null`. Default limit is 25, maximum 100. Sort by stable record ID before slicing. A cursor binds an offset to the dataset version; malformed cursors fail validation and a cursor from another snapshot returns 409. Consumers must start over, rather than silently continue against a changed dataset. Detail, dataset and quality endpoints use `page:{"limit":null,"next_cursor":null}`. Cursors are not signed or query-bound: retain the same route, filters and explicit `as_of` across pages.

`GET /search?q=...` is deterministic local discovery, not semantic similarity or an LLM answer. Filters and parameter limits are exactly those in OpenAPI and the reference runtime. Missing data remains visible in quality diagnostics. Search results are not procurement recommendations.

Snapshot-stable reads carry an ETag and `Cache-Control: private, max-age=60`; conditional reads can return 304 after authentication and parameter validation. Offer/search reads without explicit `as_of` instead use `no-store`, omit ETag and ignore conditional validators, because default-date results can change across midnight. Request IDs support diagnostics. Error bodies use `errors:[{code,message,details}]`, not data/page, and do not contain secrets, stack traces or raw request bodies. Statuses include 401 for authentication, 404 for unknown records, 405 for forbidden methods, 409 for stale cursors, 413 for oversized bodies, 415 for wrong media type, 422 for invalid values or insufficient evidence, and 501 for unimplemented comparison.

### Non-mutating recommendation query

`POST /recommendations/query` computes against a pinned snapshot without changing it. The exact input is:

```json
{
  "ingredient_ids": ["ing_example"],
  "quantity": {"value": "25", "unit": "kg"},
  "destination_country": "ZA",
  "currency": "ZAR",
  "as_of": "2026-12-04",
  "required_certifications": ["COSMOS"],
  "max_lead_time_days": 30
}
```

This is a structural example, not a real qualified ingredient or quotation. The body is capped at 64 KiB. Date parsing must reject impossible calendar dates. Quantity must be a finite positive decimal string in kg. Currency and country must be recognized identifiers. Unknown ingredient IDs, missing current quotes, missing authority, expired certificates or missing grade/composition evidence block a purchase-ready result.

The initial runtime returns **422 `INSUFFICIENT_EVIDENCE`**, with reasons, because the initial catalog has no qualified ingredient/offer/certificate cohort. If test data passes this initial evidence preflight, it returns **501 `RECOMMENDATION_ENGINE_NOT_IMPLEMENTED`**. It does not rank suppliers, simulate chemistry or substitute ingredient grades. This deliberate boundary makes an incomplete engine visible rather than returning invented optimization.

A later comparator must select current, scoped and verified offers; check product and route identity; choose a price tier for the requested quantity; apply MOQ/pack rounding; verify required certifications for the exact holder/site/product; compare only equivalent cost bases; and explain exclusions. Freight, tax or FX gaps must prevent a “landed cost” claim. Input/output snapshot IDs and all evidence IDs must be retained. A formulators' review is mandatory before this output informs a finished formulation.

## Security and operations

The reference process binds to `127.0.0.1` by default and requires `PCARE_PILOT_TOKEN` at startup. It uses constant-time bearer comparison and does not log request bodies or credentials. This is **not** production OAuth, tenancy or a protected hosting deployment.

Before hosted pilot access, add an HTTPS gateway, per-client credentials with `supplier:read` scope, revocation and rotation, network restrictions, secret management and query-rate/body-size enforcement. Proposed gateway limit is 60 requests per minute per client with a burst of 10 and 429 plus `Retry-After`; this limit is a design target, not implemented in the reference HTTP server. Reject or allowlist cross-origin clients; do not enable wildcard credentialed CORS. Restrict logs to request ID, route template, status, latency and dataset version; redact query strings and private quote content. Retain logs for 30 days unless the pilot owner agrees a different policy.

Private quotes require access-controlled storage and must not be committed into this public repository without permission. The current catalog holds public legacy discovery records and document metadata; it is not a secrets store. Serving full source payloads should be reviewed for business-contact and quote disclosure before external access.

## SKIN-TWIN mapping and go/no-go gates

Supplier candidate IDs can populate a discovery Supplier Vessel, marked unresolved. Approved manufacturer/seller IDs populate separate Supplier Vessels after review. Ingredient IDs map to Ingredient Vessels, product/SKU IDs map to purchased ingredient products and evidence IDs map to dossier/SDS/COA references. Formulation Vessels must refer to approved ingredient/product IDs and pin a dataset version. Do not copy an undated legacy `pricing_zar` field into an ingredient's intrinsic properties: pricing is a dated route-specific offer relationship.

Gate 1 is a reproducible lossless catalog, stable IDs, complete source coverage, visible quarantine and passing contract tests. Gate 2 is an agreed 10–20-product cohort, reviewed INCI/composition/grade, SDS/TDS, assurance evidence and explicit missing constraints. Gate 3 is at least two comparable current route-specific offers for every ingredient selected for cost comparison, with destination, quantity, currency, MOQ, pack and delivery terms. Gate 4 is a scoped staging API, security testing, a SKIN-TWIN adapter, reviewed exclusion explanations and acceptance by a formulation scientist. Only then is a beta read-only comparison pilot ready.

These gates do not establish production stability, finished-product safety, a complete PIF, therapeutic efficacy, a clinical platform or automated dispensing. Those are separate milestones with separate owners, evidence and validation.
