# PCSDBX status and next steps toward SKIN-TWIN

PCSDBX has exceeded the historical 1,000-listing volume goal, but it is not an evidence-ready formulation or procurement platform. The audited main snapshot contains **1,449 listing JSON files**, of which 1,444 parse and five are malformed. Only **145 pass the full authoritative Draft-07 schema check**. Listing volume therefore cannot substantiate earlier claims of 100% compliance or completed SKIN-TWIN integration. This assessment is dated 4 December 2026 and uses base commit `5f92dadf950268ae092dbe44b53859201c5da8c2`, committed 26 April 2026. [1] [2]

## What the current corpus establishes

The five domains contain 1,031 Raw Materials, 130 Equipment, 123 Business Services, 112 Packaging and 53 Labels & Sleeves files, across 87 nonempty category folders. Repeated suppliers appear in multiple categories. There are 839 exact company_name strings and 833 after Unicode/case/whitespace normalization, but those are name candidates, not verified unique legal suppliers. A canonical identity review must distinguish corporate groups, manufacturers, brands, divisions and distributors.

The source-page catalog has 313 entries: four informational and 309 category entries representing **308 distinct paths**, because Actives repeats. Only **13 populated folder paths exactly match** the source catalog. The other paths require a reviewed crosswalk. Reporting 87/309 as taxonomy coverage would be misleading. [3]

The historical 1,000-file target is at **144.9% by count**. The later 3,000-listing strategic target is at **48.3% by count**, leaving 1,551 files. The 200-category strategic target and the ultimate source taxonomy are different perimeters. These are volume positions, not overall project completion. The vision contains conflicting intermediate counts and dates; neither June nor December milestone acceptance is proven merely by those plans. [1]

The source contracts drift substantially. There are 778 parseable records missing category_id, 63 missing schema_version and 60 missing listing_id. Many tags and metadata.data_source values fall outside the schema's closed enums. Some failures are descriptive schema drift rather than false facts; do not delete useful source evidence just to inflate a validation percentage. The five malformed files include one hair-care and four texture-modifier records. Nine other parseable records contain escaped field fragments as property names. [2] [4]

## What exists, and what does not

At the audited base, the dashboard implements four public tRPC queries under `/api/trpc`: overview, listings, categories and network data. It uses MySQL through Drizzle, whereas older design documentation proposes SQLite/PostgreSQL. It does not register the planned `/api/v1` supplier/search/pricing/optimize surface or implement SKIN-TWIN consumer acceptance. No live database or deployment was inspected. [5] [6] [7]

The importer points at the wrong nested listings location, ignores company_name in favor of name/filename and globally keys basenames, allowing cross-category collisions. Its narrow database model drops source provenance, status, certification and commercial/product evidence. Dashboard pages hard-code compliance/growth, substitute fallback counts when data are absent, label suppliers USA/active and consume inconsistent network/static-analytics shapes. A visually complete dashboard is therefore not a readiness metric. [7] [8]

The corpus includes descriptive product highlights and 16 extended prose mapping records, but no reviewed canonical SKU/grade/INCI-to-offer system. Two pricing_intelligence examples are attributed to industry knowledge and typical export pricing; they are not supplier-issued, dated, scoped quotations. No solver, validated objective/units or real SKIN-TWIN adapter is established at the audited base. [9] [10]

## What this change adds

The implementation branch adds a **lossless canonical discovery view**, not a destructive source migration. Original listings and historical research are preserved. The builder inventories every listing and first-party reference document, retains source hashes/payloads, assigns stable IDs, records unverified assertions and exposes schema failures through quarantine/quality diagnostics. Candidate supplier clusters are deliberately not legal-entity assertions.

It also adds an explicit versioned architecture, OpenAPI contract, future qualification schema and a tested local read-only reference runtime. Discovery reads are distinct from qualified ingredient/product/offer/certificate data. The initial qualified collections remain empty rather than being populated with guessed quotes or certifications. Recommendation queries have no side effects and return explicit missing-evidence or unimplemented-engine errors; **no successful optimization is claimed**.

Repository instructions now reference the actual legacy schema instead of conflicting examples. The maintenance validator delegates to full Draft-07 validation rather than imposing fictional product-count/headquarters fields. README navigation is corrected. New messages use the root directional collaboration folders; historical message stores are preserved. The old inbox-only message monitor still needs a separately tested routing update before automatic detection of root messages can be claimed.

The new technical model is explained in [SKINTWIN_READ_ONLY_PILOT.md](../architecture/SKINTWIN_READ_ONLY_PILOT.md). Projection details and generated quality diagnostics are in [COGNITIVE_DATA_MODEL.md](../architecture/COGNITIVE_DATA_MODEL.md) and `data/cognitive/`. The implementation is local code, not deployed hosting, production OAuth, clinical validation or automatic supplier contact.

## Next evidence and engineering gates

First, review a narrow microbiome cohort: **Solabia BioEcolia, BASF POSTBIOLIFT and Greentech BIOTILYS**. Primary-source research added this session establishes product-level leads, not current commercial offers or independently verified certification validity. Solabia's public COSMOS statement needs its current scope document. BASF's 2022 study uses a specific 1% cream and is not a general processing/use specification. BIOTILYS belongs to Greentech in the inspected primary source; trade-name ownership must not be inferred from a search phrase. The complete requests and sources are in [research_microbiome_pilot_2026-12-04.md](../research/research_microbiome_pilot_2026-12-04.md).

For each exact product/grade, obtain current complete INCI/composition, TDS/SDS/COA, processing/storage/use constraints, manufacturer and seller identity, scoped assurance evidence and destination-specific authorized supply route. Keep private quotes in approved private storage. Obtain at least two equivalent current offers per selected ingredient/grade/destination, with currency, quantity tiers, MOQ, pack size, lead time, validity, Incoterm and tax/freight terms. No comparable offers means no defensible cost recommendation.

Then implement qualified-record referential/evidence validation and human approval, reconcile the category crosswalk, add an HTTPS/scoped staging gateway and SKIN-TWIN vessel adapter, and test comparison exclusions before acceptance by a formulator. Repair dashboard source loading and metrics against the canonical snapshot. A separate dependency-maintenance PR should remove tracked node_modules only after a clean lockfile-based install/build works.

For subsequent coverage, prioritize the existing six-file microbiome-preservative category and preservation compatibility, specific barrier grades, texture/mild-surfactant systems, and delivery/UV technical dossiers. Advanced Delivery Systems already contains 25 files, so the old 10-to-25 quota is stale. UV Filters has 22 records including seven archived; do not inflate active coverage with archived listings. Equipment already has 130 files; the old three-listing equipment gap is also stale.

## Completion estimate: gated scenarios, not one percentage

There is **no defensible single overall completion percentage**. Supplier discovery, qualified commercial intelligence, read-only API delivery, formulation science, regulatory documentation and the wider six-domain platform have different acceptance criteria. None of the remaining phases can be inferred from listing counts.

A **10–12-week qualified read-only pilot from an agreed kickoff** is plausible with two dedicated data/backend engineers, part-time QA/DevOps, a named formulator/regulatory reviewer, access to the actual SKIN-TWIN consumer and responsive suppliers. Weeks 1–2 agree jurisdiction, cohort, taxonomy/identity decisions, evidence policy and contracts. Weeks 3–5 obtain and review dossiers/quotes, starting with three leads and expanding toward 10–20 products only if evidence is available. Weeks 5–8 implement qualified retrieval, comparison eligibility and the adapter. Weeks 9–12 test the real consumer, security, snapshot consistency and explanation/review workflow. The new reference implementation reduces setup effort but does not remove these evidence gates. Missing documents or consumer access reduce the result to a discovery prototype, not a qualified comparison pilot.

A **6–12-month PCSDBX-to-SKIN-TWIN production scenario** assumes stable funded scope, three to five engineering/data/QA staff, scientific/regulatory ownership and permitted data use. It includes broader qualified coverage, current quotations, incremental refresh, reconciled persistence, scoped access, monitoring, backup/restore, performance testing and production consumer acceptance. Supplier delays and regulatory gaps can extend it. This is not a promise that all 308 source paths or chemical interaction simulation will be complete.

The **wider six-domain vision is a speculative 12–24+ month integration programme** with separate domain teams and accessible mature component systems. PIF safety automation, academic-agent governance, therapeutic evidence and formal verification each need independent validation; clinical/therapeutic work may exceed this horizon. The repository cannot establish their present maturity. Historical date targets should be re-baselined by accountable owners rather than silently declared achieved.

## Validation and remaining failures

The unchanged Python baseline passes **103 tests**. Strict real-corpus validation nevertheless finds 1,304 failing source files; fixture/unit success must not be equated with corpus quality. New catalog, API and schema-alignment tests cover deterministic projection, complete source preservation, auth, pagination, stale cursors, HTTP errors and fail-closed behavior. The integrated run passes151 tests with194 subtests, and the OpenAPI specification validates. These include real-snapshot response-to-contract checks; they do not prove supplier truth or deployment.

The dashboard test command was attempted and fails before running tests with `ERR_MODULE_NOT_FOUND` for `vitest/dist/cli.js`, because the checked-in dependency tree is incomplete. The repository tracks **23,872 node_modules paths**; these are excluded from the canonical first-party document inventory. No dashboard build, live database parity, production deploy, clinical safety or quote authenticity is claimed by the new passing tests.

## References

[1]: https://github.com/rzonedevops/pcsdbx/blob/5f92dadf950268ae092dbe44b53859201c5da8c2/.github/agents/manus-overview.md "Audited overarching six-domain vision and strategic targets"
[2]: https://github.com/rzonedevops/pcsdbx/blob/5f92dadf950268ae092dbe44b53859201c5da8c2/scripts/validation/listing_schema.json "Authoritative legacy listing JSON Schema"
[3]: https://github.com/rzonedevops/pcsdbx/blob/5f92dadf950268ae092dbe44b53859201c5da8c2/data/source_pages.json "Source page and category catalog"
[4]: https://github.com/rzonedevops/pcsdbx/tree/5f92dadf950268ae092dbe44b53859201c5da8c2/listings "Audited source listing corpus"
[5]: https://github.com/rzonedevops/pcsdbx/blob/5f92dadf950268ae092dbe44b53859201c5da8c2/dashboard/server/routers/dashboard.ts "Implemented dashboard tRPC queries"
[6]: https://github.com/rzonedevops/pcsdbx/blob/5f92dadf950268ae092dbe44b53859201c5da8c2/docs/API_DESIGN.md "Historical planned API and persistence design"
[7]: https://github.com/rzonedevops/pcsdbx/blob/5f92dadf950268ae092dbe44b53859201c5da8c2/dashboard/migrate-data.ts "Audited dashboard importer"
[8]: https://github.com/rzonedevops/pcsdbx/tree/5f92dadf950268ae092dbe44b53859201c5da8c2/dashboard/client/src/pages "Audited dashboard client metrics and data consumption"
[9]: https://github.com/rzonedevops/pcsdbx/blob/5f92dadf950268ae092dbe44b53859201c5da8c2/listings/Raw_Materials/pH_Adjusters/9005_weifang_ensign_ph_adjusters.json "Industry-knowledge price examples, not a current supplier quote"
[10]: https://github.com/rzonedevops/pcsdbx/blob/5f92dadf950268ae092dbe44b53859201c5da8c2/listings/Raw_Materials/pH_Adjusters/9005_corbion_ph_adjusters.json "Website and industry-knowledge price examples"
