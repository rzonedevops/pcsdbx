# Efficient supplier capture: three independent work lanes

Version 1.0 — 5 December 2026. This is the shared execution guide for the supplier agent and Copilot. It does not change the legacy schema or admit qualified API records.

## Start with a delta, not another full research pass

At session start, check both root handoff folders and acknowledge new filenames. Read `.github/agents/manus-overview.md` on first use or when the vision changes; use the current supplier prompt and this workflow for execution. Read only the relevant dossier and source packets for the selected work item. Identify the checkout revision and consult the frozen baseline, but do not rewrite it or copy old milestone counts as current results.

Choose one lane and one acceptance criterion. Before fetching, look up the supplier candidate ID, role and known source URLs. A supplier appearing in several categories is one supplier-level research task; product/grade variants remain separate. Candidate grouping does not resolve legal identity. Reuse existing observations by supplier/product/source and actual observed time; do not re-fetch unchanged evidence merely to fill another category file.

For a research batch, a suggested initial budget is ten minutes per candidate. Stop earlier after the required evidence is captured. At the limit, save the unresolved field and a reason code rather than searching indefinitely. This is an operating proposal, not measured productivity or an unattended automation. Revisit when new evidence or an agreed review date justifies it.

## Lane A — public numeric-price capture

Goal: capture a supplier's displayed material price once, even when quote, destination or dossier fields are unresolved. A public price observation is not a reviewed Offer and does not need two offers to be saved. Respect website terms, rate limits and access boundaries; do not log in, contact suppliers or purchase without applicable authorization.

Use `.github/copilot-templates/price-observation-template.json` as a **draft packet**, saved under `docs/research/price_observations/`. The template is not a registered ingestion schema and is not an API record. Replace its sentinels; incomplete packets stay draft. Preserve source URL, actual timezone-aware observation time, source excerpt/locator and the candidate ID used to link existing discovery records. Prefer an official variant feed or catalog over repeatedly extracting prose when legitimately public and attributable to the same supplier.

Capture the exact product/trade name and seller SKU/variant. Record manufacturer and full INCI only when supported; otherwise keep them null with a reason. For price, retain original currency text and amount, pack quantity/unit, displayed availability and any customer/tax/discount context. A lone `$` does not establish USD. `in_stock`, `out_of_stock` and `unknown` are different; the absence of an availability field is not proof of stock. Shipping weights are not net pack contents.

If a range cannot be mapped to variants, keep a range observation with unmapped variants; never pair its cheapest price with its largest pack. Exclude free-shipping thresholds, whole-store promotions and service fees from ingredient-price counts. Sample pack size is not MOQ. Keep nulls and reason codes for missing currency, net quantity, validity, delivery or tax terms. Do not calculate mass/volume conversions without reviewed density and basis. A displayed unit-price calculation can be saved as derived arithmetic but is not landed cost or a valid quote.

A candidate is newly covered only if it was not already priced under the chosen metric. Extra packs and categories improve product depth, not the distinct-candidate numerator. Report this lane separately from the frozen listing-payload 35/975 baseline until a reviewed union metric is implemented. Numeric estimates, fresh public prices, orderable observations and reviewed comparable offers need separate counters.

## Lane B — technical and commercial qualification

Goal: qualify the existing BioEcolia/POSTBIOLIFT/BIOTILYS cohort, then carefully widen it. Reuse Lane A packets rather than fetching prices again. Establish exact product/grade identity and reviewed manufacturer/seller links; collect TDS/SDS, composition and COA with scope. Record certificate issuer/holder/site/product and actual validity. Marketing assertions remain assertions.

A reviewed commercial Offer additionally needs quote issue/validity dates, exact currency/decimal price/basis, quantity tiers, MOQ, net pack, lead time, Incoterm/named place, tax/freight and destination-specific authorized route. Unresolved fields block qualification, not Lane A capture. Two equivalent current offers are required for comparison, not for observing the first public price. Store private quotes only in approved private storage.

## Lane C — schema and contract repairs

Goal: align the authoritative schema, template/importer and qualified runtime. Do not modify legacy source bytes or relax the active schema just to reduce quarantine. Propose versioned capture and normalization rules with raw values, reason codes and migration provenance. Category IDs require a reviewed crosswalk; neither null nor an invented ID is a valid current legacy shortcut. Optional unknown email/website fields are omitted in new legacy records; a future nullable capture layer must be explicitly versioned.

Before qualified data enters the pilot, implement closed-schema filter joins, SupplyRoute and reviewed seller/manufacturer lookup, schema/referential validation and scoped evidence review. Retain the existing empty qualified collections and 422/501 no-ranking behavior until those gates work. These implementation blockers do not block independent public research.

## Handoff, quality and efficiency

Use `.github/copilot-templates/message-template.md`: task ID, inspected revision, owner, lane, exact paths, state, next missing field and acceptance test. Ownership requested in a message remains proposed until acknowledged. The default division is Manus proposing source/evidence packets and Copilot proposing extractor/schema/test changes; it does not imply that Copilot has accepted a task.

Measure distinct newly priced candidates per actual effort, first-pass accepted packets, exact product/variant mappings, duplicate source fetches avoided, stale/unavailable prices and reviewer-ready dossiers. Keep the total denominator and price definition beside each percentage. Do not reward more category copies, larger prose documents or unsupported quality scores. Record “quote required” and other negative results so the next session does not repeat the same failed search.

Validate changed templates and affected records early. Run the full tests and OpenAPI checks before publication. Finish source edits, then regenerate the catalog once and check it; preserve old immutable versions. Report inherited quarantine and hosted-CI blockers separately. Set start/end prompt reminders to check both root handoff folders; no watcher or schedule is implied.
