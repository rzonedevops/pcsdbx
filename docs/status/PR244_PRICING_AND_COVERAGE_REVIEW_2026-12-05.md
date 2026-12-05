**About 3.6% of held supplier candidates have a recorded numeric price indication: 35 of 975 across all domains. For raw-material supplier candidates, the figure is 4.7%: 30 of 635. Current, reviewed, comparable pilot offers remain at 0%.** The existing indications include historical estimates and generic price bands, not verified quotations. A rough percentage of all commercially available personal-care raw materials cannot yet be calculated: neither a complete supplier-product numerator nor an equivalent market denominator has been established. [1] [2]

Author: Manus AI. Review date: 5 December 2026. Measurements refer to PR #244 at commit `468f62c0a68185f32963a117788ec6777f13a643`, catalog SHA256 `c9be1f239f6c091aef3e0ce8e237ffd0326d1273996f9df742cd04719a3e8c71`. This follow-up adds documentation and observations; it does not alter the measured listing sources or qualify new offers.

![Schema-valid and quarantined listing proportions alongside recorded numeric pricing coverage](images/PR244_QUALITY_PRICING_2026-12-05.png)

## What “pricing available” means here

The denominator uses the catalog's candidate IDs, which group normalized asserted names, observed website hosts and role tags. These are not verified unique legal suppliers. Different divisions or identities can remain separate; one priced candidate is even a pooled “Various Chinese Manufacturers” lead. Using named candidates only gives essentially the same rounded result: 35/968 overall and 30/632 for raw materials. The older 833 normalized company-name strings are a different counting method and must not be mixed with these numerators. [1] [3]

The numeric-price scan found 36 source files representing 35 candidates, including 31 raw-material files representing 30 candidates. Every numeric-currency match was screened; BulkSupplements' “free shipping over $59” was excluded because it is not an ingredient price. This measures pricing recorded in listing payloads, not every price the suppliers may publish externally or provide privately. Numeric-only prices without a currency, or information outside these payloads, are not established by this scan. [1]

Price-related field presence is more common: 94/975 candidates, or 9.6%, have nonempty price-related content. That can mean “premium,” “competitive,” terms or contact-for-quote placeholders. It must not be reported as actual numeric pricing availability. Only two files have structured `pricing_intelligence.price_examples`; Corbion's lactic-acid and sodium-lactate bands and Weifang Ensign's citric-acid band explicitly rely partly or wholly on industry knowledge. Their collection dates do not establish current quote validity. [1] [4] [5]

All 31 raw-material numeric-price files are quarantined against the legacy schema. The only schema-valid numeric-price file is Universal Companies' $295 brand-launch service. This shows why filtering to valid files alone would hide retained price leads. It does not justify treating those leads as approved offers. Numeric raw-material indications are concentrated in Squalane 10 files, Adaptogens 9, Azelaic Acid 9, pH Adjusters 2 and Alpha Arbutin 1. [1]

## Schema-valid versus quarantined files

There are 1,449 listing files: 1,444 parseable and 145 fully schema-valid, or 10.0%. The 1,304 quarantined files comprise 1,299 parseable schema failures and five malformed files. Quarantine preserves original bytes, hashes and useful assertions; it is not deletion and does not prove that every assertion is false. Conversely, schema validity does not prove supplier identity, certificate authenticity or commercial availability. [1] [2] [3]

The domain breakdown is:

- **Raw materials:**1,031 files;106 valid and 925 quarantined;10.3% valid.
- **Packaging:**112 files;24 valid and 88 quarantined;21.4% valid.
- **Business services:**123 files;13 valid and 110 quarantined;10.6% valid.
- **Labels and sleeves:**53 files;1 valid and 52 quarantined;1.9% valid.
- **Equipment:**130 files;1 valid and 129 quarantined;0.8% valid. [1]

Failure groups overlap. Enum violations affect 1,269 files, missing required fields 778, format violations 583, disallowed additional properties 140, type failures 60 and duplicate array values 7. Do not sum these groups. The largest specific gaps include 1,195 invalid `metadata.data_source` values,778 missing `category_id` fields,298 website-format failures and 288 email-format failures. Old research filename labels and commercial/product fields often conflict with the authoritative closed legacy schema. Its current allowed fields—not obsolete templates—should govern new legacy records. [1] [6]

The five malformed sources are Lipotec hair peptides, and the Ashland, Dow, Lubrizol and Nouryon texture-modifier files. The file-level inventory and failure inventory accompany this report so corrections can be scoped without destroying historical content. Of the 145 valid files,141 have named candidates and 125 contain top-level product highlights; these are still discovery assertions, not qualified product dossiers. [1]

## How much of the raw-material universe is covered?

The repository holds 1,031 raw-material listing occurrences associated with 635 candidates across 45 populated raw-material folders. Suppliers repeat across categories, and the records do not capture their complete portfolios. Product highlights appear in 593 raw files; products arrays appear in 79. Neither is a deduplicated, qualified union of commercial products, INCI identities or grades. The suppliers may offer substantially more than the repository records. [1] [2]

The directory taxonomy has 43 raw-material rows representing 42 distinct paths, but only six exact overlaps with the 45 populated folders. A reviewed semantic crosswalk is missing. Neither 45/42 nor the full repository's 87 populated folders divided by 309 source rows is a defensible material-coverage percentage. The catalog's 382-category union is an index, not a market denominator. [1] [3]

The Personal Care Products Council's official wINCI page states **more than 30,000 INCI names**, updated nightly. INCI is standardized ingredient nomenclature, not a count of current purchasable grades. PCPC explains that different grades can share a name and must not be assumed interchangeable; INCI and CAS identifiers are not necessarily one-to-one. Its INCIpedia homepage's “more than 29,000” is another lower-threshold statement, not an exact conflicting inventory total. [7] [8] [9] [10]

The European Commission's CosIng database contains current and historical information dating from 1976. An “active” entry does not prove current manufacture or stock. The glossary is neither exhaustive nor an authorized-ingredients list. Those databases cannot supply the denominator for “all available raw materials.” Dividing 1,031 supplier/category occurrences by roughly 30,000 ingredient names would mix counting units and produce a misleading result. [11] [12]

A measurable next metric would be coverage of a declared, dated ingredient benchmark after product-to-INCI mapping. A procurement metric additionally needs a destination, intended use, exact grade, observation date and authorized supply route. Until those inputs exist, the answer is **unquantified material coverage**, not 0% real supply and not an invented percentage range.

## Read-only architecture and OpenAPI review

PR #244 implements a deterministic discovery catalog and a loopback-only reference API with bearer-token authentication and an immutable startup snapshot. `/pilot/v1` supports discovery reads, search and snapshot-bound pagination. The response envelope includes `schema_version`, `dataset_version`, `request_id`, `data` and `page`; errors use `errors`. Pagination defaults to 25 and caps at 100; stale snapshot cursors produce 409. Stable snapshot reads use ETags; time-sensitive offers/search without explicit `as_of` use `no-store`. [13] [14]

Ingredient, Product, Offer and Certificate collections are intentionally empty. A structurally valid recommendation request returns 422 `INSUFFICIENT_EVIDENCE`. Presence-complete synthetic inputs can return 501 `RECOMMENDATION_ENGINE_NOT_IMPLEMENTED`, not recommendations; there is no successful ranking response. The non-mutating POST is not procurement, clinical advice or regulatory clearance. The duplicated OpenAPI `Qualified*` definitions match the separate qualification-schema definitions after reference translation. [13] [14] [15]

Three concrete gaps must be resolved before qualified records are admitted. First, several advertised filters do not match the closed record shapes. For example, Product has `manufacturer_id`, but `/products` filtering looks directly for `supplier_id` and `category_id`, neither of which Product permits. A schema-shaped synthetic product appears unfiltered but disappears under either filter. Ingredient, certificate and offer filtering has related issues. This is currently a future-ingestion defect, not loss from the empty qualified arrays. [14] [15]

Second, runtime “eligible offer” checks cover asserted verified status and dates, not full qualification. Startup does not validate qualified records against their schema. An incomplete synthetic offer can pass despite missing `valid_from`; recommendation preflight does not yet enforce all route/evidence references, certificate scope, destination, currency, quantity, lead-time or two-comparable-offer requirements. It still returns 501 rather than unsafe advice. `PILOT_RUNTIME.md` explicitly discloses the preliminary checks. [14] [16]

Third, SupplyRoute has a proposed schema, but no catalog collection or retrieval route yet. The unresolved candidate supplier index cannot itself establish reviewed manufacturer/seller identity or distribution authority. Contract alignment and relational/evidence validation are therefore prerequisites to populated qualified collections, not optional polish. HTTPS staging, scoped credentials, privacy controls, the SKIN-TWIN adapter and formulator acceptance also remain outstanding. [13] [14] [15]

## Copilot handoff and the next supplier evidence

The 4 December handoff and both revised instruction surfaces require root directional-folder checks at session start and end, source-backed facts, explicit unknowns and two comparable current offers for an exact grade and destination. These prompt instructions are not proof that a persistent watcher is installed. The 11 inspected Copilot replies are historical February/April messages; none acknowledges the December pilot handoff. The old April claim that four texture files were repaired conflicts with their present malformed state and must not substitute for current validation. [17] [18] [19]

The narrow dossier cohort remains Solabia BioEcolia, BASF POSTBIOLIFT and Greentech BIOTILYS. Fresh pricing-discovery observations were also saved separately for Sophix Alpha Arbutin and Lotioncrafter Neossance Squalane. Sophix displays a changed dollar range and NGN range, but the extraction does not associate a price with each pack. Lotioncrafter's public variant data maps seven packs to prices, yet every variant reported `available:false`. Displayed prices therefore do not establish orderable supply. These observations remain unqualified and do not increase the frozen pricing numerator. [20] [21]

The follow-up prompt and handoff prioritize exact item/price/stock mappings and qualification-contract repairs before broader expansion. PR #244 remains a proposal, not a deployment. Previously attempted GitHub checks did not start because of an account-billing restriction; local validation must be reported separately from hosted CI. [22]

## References

[1]: https://github.com/rzonedevops/pcsdbx/blob/feat/skintwin-readonly-pilot/data/reviews/2026-12-05/measurement.json "Frozen PR244 pricing and quality measurements with file-level source pointers"
[2]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/docs/status/REPO_STATUS_2026-12-04.md "PCSDBX repository status assessment of4 December2026"
[3]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/docs/architecture/COGNITIVE_DATA_MODEL.md "Lossless catalog identity quarantine and source-version policy"
[4]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/listings/Raw_Materials/pH_Adjusters/9005_corbion_ph_adjusters.json "Corbion historical pricing examples citing website and industry knowledge"
[5]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/listings/Raw_Materials/pH_Adjusters/9005_weifang_ensign_ph_adjusters.json "Weifang Ensign historical indicative export pricing"
[6]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/scripts/validation/listing_schema.json "Authoritative legacy listing schema"
[7]: https://www.personalcarecouncil.org/resources/winci-web-based-ingredient-dictionary/ "PCPC wINCI more than30000 names and nightly updates"
[8]: https://incipedia.personalcarecouncil.org/inci-faqs/ "PCPC INCI FAQs on grades interchangeability and retired names"
[9]: https://www.personalcarecouncil.org/resources/inci/inci-and-cas/ "PCPC INCI and CAS relationship limitations"
[10]: https://incipedia.personalcarecouncil.org/ "Official INCIpedia lower-threshold promotional name count"
[11]: https://single-market-economy.ec.europa.eu/sectors/cosmetics/cosmetic-ingredient-database_en "European Commission CosIng scope and important notice"
[12]: https://single-market-economy.ec.europa.eu/sectors/cosmetics/cosmetic-ingredient-database/cosing-glossary-ingredients_en "European Commission glossary is neither exhaustive nor an authorization list"
[13]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/docs/architecture/SKINTWIN_READ_ONLY_PILOT.md "Read-only pilot architecture and future acceptance gates"
[14]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/scripts/skintwin_pilot_api.py "Local reference API implementation and preliminary qualification checks"
[15]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/docs/architecture/openapi.json "OpenAPI3.1 pilot contract and qualified record definitions"
[16]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/docs/architecture/PILOT_RUNTIME.md "Implemented runtime behavior and disclosed preliminary gates"
[17]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/manus-2-copilot/MESSAGE_2026-12-04_SKINTWIN_READ_ONLY_PILOT.md "Original December collaboration handoff"
[18]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/.github/agents/personal-care-agent.md "Reviewed evidence-first personal-care agent prompt"
[19]: https://github.com/rzonedevops/pcsdbx/tree/468f62c0a68185f32963a117788ec6777f13a643/copilot-2-manus "Historical Copilot replies inspected during review"
[20]: https://github.com/rzonedevops/pcsdbx/blob/feat/skintwin-readonly-pilot/docs/research/public_price_observations_2026-12-05.md "Fresh primary-source pack prices availability and unresolved qualification questions"
[21]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/docs/research/research_microbiome_pilot_2026-12-04.md "Source-grounded microbiome dossier cohort"
[22]: https://github.com/rzonedevops/pcsdbx/pull/244#issuecomment-7425231519 "PR244 GitHub billing blocker disclosure"
