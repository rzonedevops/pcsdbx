# Personal Care Suppliers Database — PCSDBX

PCSDBX is the supplier-data foundation for the SKIN-TWIN formulation ecosystem. It contains legacy supplier listings and research, plus a reproducible canonical discovery catalog and a local read-only pilot API. Supplier discovery is **not** verified procurement, chemical compatibility or finished-product safety.

## Current measured position

The audited April 26, 2026 main snapshot contains **1,449 listing JSON files in 87 populated category folders**. Five files are malformed and only 145 pass the full authoritative Draft-07 schema check. Repeated category listings are not unique legal suppliers. Earlier 100% compliance and dashboard growth figures are not supported by the strict corpus audit.

The historical 1,000-listing volume goal is exceeded. The 3,000-listing strategic goal is at 48.3% by file count, not overall project completion. `data/source_pages.json` contains 309 category entries but 308 distinct paths; only 13 populated folder paths exactly overlap, so a taxonomy crosswalk is still required. See the [current status and completion scenarios](docs/status/REPO_STATUS_2026-12-04.md).

## Data and architecture

```text
listings/                    Original legacy supplier JSON; retained unchanged
  Raw_Materials/             Equipment/, Business_Services/, Packaging/, Labels__Sleeves/
data/source_pages.json       Original source-page taxonomy
data/cognitive/             Generated canonical catalog, schemas and quality diagnostics
docs/research/               Source-cited supplier/product research
docs/archive/                Historical status, research and handoffs
docs/architecture/           Exact pilot contract, data model and reference-runtime notes
scripts/                     Catalog/API tools plus legacy conversion/quality/validation
tests/                       Existing and new regression tests
dashboard/                   Existing React/tRPC/MySQL prototype; not the pilot API
manus-2-copilot/              New Manus → Copilot messages
copilot-2-manus/              New Copilot → Manus replies
messages/                    Retained historical/automation message stores
```

The [pilot architecture](docs/architecture/SKINTWIN_READ_ONLY_PILOT.md) explains identity, trust boundaries, provenance, unknown values and acceptance gates. The [OpenAPI contract](docs/architecture/openapi.json) defines `/pilot/v1`. The [canonical model](docs/architecture/COGNITIVE_DATA_MODEL.md) describes the lossless projection. The [qualification schema](docs/architecture/qualification.schema.json) defines future reviewed Ingredient, Product/SKU/grade, SupplyRoute, Offer, Certificate and Evidence records.

Original source files are not silently repaired or discarded. Generated IDs represent candidate clusters until identity review. Research claims remain unverified; initial qualified product/ingredient/offer/certificate collections are empty. No category price band becomes a quote and unknown price is never zero.

## Reproduce and test

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r scripts/requirements-pilot.txt
python scripts/build_cognitive_catalog.py --root . --output data/cognitive/catalog.json
python -m pytest tests -q
python -m openapi_spec_validator docs/architecture/openapi.json
```

Never hand-edit `data/cognitive/`. Follow the builder documentation for snapshot provenance and regeneration checks. To report strict source-schema failures independently:

```bash
python .github/scripts/validate_repo.py
```

That command writes `.github/maintenance_report.md` and exits nonzero while legacy errors remain. This is intentional: source failures must not be hidden by passing fixture tests. The sole legacy listing schema is [scripts/validation/listing_schema.json](scripts/validation/listing_schema.json); old `id/name/products` prompt examples are withdrawn. Do not invent fields or certificates to satisfy obsolete templates.

## Local read-only pilot

Follow [PILOT_RUNTIME.md](docs/architecture/PILOT_RUNTIME.md) to start the reference service with `PCARE_PILOT_TOKEN` and loopback binding. Do not publish a token in Git or terminal logs. Discovery endpoints are authenticated and snapshot-bound. Recommendation queries have no procurement side effects and explicitly fail while qualified evidence or comparison logic is absent. There is no live deployment, hosted production OAuth, automatic order placement or clinical integration in this change.

The existing dashboard is separate. Its clean-checkout test command is currently blocked by an incomplete checked-in dependency tree. Reconcile its importer/metrics and prove a clean lockfile install before a separate `node_modules` cleanup; this change preserves that tree and historical consumer paths.

## Next research and collaboration

Qualify the exact products in [the microbiome pilot research](docs/research/research_microbiome_pilot_2026-12-04.md): Solabia BioEcolia, BASF POSTBIOLIFT and Greentech BIOTILYS. Obtain current dossiers, scoped certificate evidence, authorized supply routes and comparable destination-specific quotations. Private quotes require approved private storage. A formulator must review technical suitability and exclusions.

Both agents should set prompt reminders to check the root directional collaboration folders at each session start/end. Historical automation is described in [AUTOMATION.md](docs/AUTOMATION.md), but its inbox-only watcher does not prove new root messages are automatically detected. See [the latest Manus handoff](manus-2-copilot/MESSAGE_2026-12-04_SKINTWIN_READ_ONLY_PILOT.md).

## Other documentation

See [data quality](docs/DATA_QUALITY.md), [contributing](docs/CONTRIBUTING.md), [listing index](docs/LISTINGS_INDEX.md), [legacy tools](scripts/README.md), [tests](tests/README.md) and [the overarching vision](.github/agents/manus-overview.md). Historical planning documents are preserved; use the measured status and versioned pilot contract for current implementation. Submit source corrections and code changes as pull requests with evidence and tests.

## License

See [LICENSE](LICENSE). Source-document and supplier quotation rights require separate review; the repository license does not automatically grant rights to third-party material.
