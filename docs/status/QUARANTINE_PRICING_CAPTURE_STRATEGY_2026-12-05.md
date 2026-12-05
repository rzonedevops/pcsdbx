**The 1,304 quarantined listings are mainly a contract-drift problem, not a single overly strict rule.** Invalid source labels affect 1,195 files, out-of-enum tags affect 1,110, and missing category IDs affect 778. These groups overlap: removing only the source enum makes just 90 additional whole files valid; dropping the category-ID requirement alone makes none valid. Keep the historical schema and source files intact, and introduce a versioned capture/normalization layer rather than making the old validator accept everything. [1] [2]

Numeric pricing is a separate bottleneck. The frozen screen found 35 of 975 supplier candidates overall, or 3.6%, and 30 of 635 raw-material candidates, or 4.7%, with recorded numeric indications. Forty of 45 raw-material categories have none. The practical next target is 49 priced candidates overall: 14 additional distinct candidates at the fixed denominator, alongside first numeric evidence in five currently unpriced categories. These are targets, not forecasts or counts of qualified offers. [7] [8]

Author: Manus AI. Assessment date: 5 December 2026. Listing audit revision: `b3cf34a1fa6b0a61efeea3dfade31b4034c73ca3`; the earlier frozen pricing review remains tied to `468f62c0a68185f32963a117788ec6777f13a643`. The listing payloads and supplier-ID sets match across those snapshots. PR #244 remains a proposed read-only pilot, not a deployed integration. [1] [7] [13]

![Overlapping quarantine causes and largest categories without numeric price indications](images/quarantine_pricing_gaps_2026-12-05.png)

## What is actually failing

The catalog audit reproduces **1,449 files: 145 schema-valid, 1,299 parseable but invalid, and five malformed**. The last two groups form the 1,304 quarantined files. Percentages below use that quarantine denominator and must not be added. [1]

The 1,000-listing volume milestone has therefore been surpassed, but it is not a 1,000-verified-supplier milestone: the current identity model groups 975 candidates, and structural validity is not source verification. The qualified pilot still has no established products or comparable offers in its qualified collections. Progress toward formulation/compliance integration now depends on evidence and contract gates rather than further raw file growth. [7] [13]

**Provenance and tag vocabulary drift dominate.** `metadata.data_source` has invalid values in 1,195 files, or 91.6% of quarantine. Its 72 invalid labels often contain research-document names where the legacy schema expects a capture channel. Tags fail their enum in 1,110 files, or 85.1%, spanning 2,424 distinct unrecognized strings. Some are useful descriptors such as `barrier-repair`, but they are not approved vocabulary merely because they appear frequently. Another 46 files use `web_research` as a validation method, although that field permits `manual`, `automated` or `hybrid`. A research channel is not a review method. [1]

**Required identity/taxonomy fields are incomplete in 778 files, or 59.7%.** All lack `category_id`; 66 also lack other required fields. Seventy files use an alternative `id/name/category/contact` shape. This is not fixed by declaring category IDs optional: the other failures still disqualify those files. A local directory name must not be presented as a verified upstream category ID. [1] [2]

**Contact-format failures are mostly placeholders or incomplete locators.** All 288 invalid emails are empty strings. Of 298 invalid websites, four are empty and 294 omit a URI scheme, for example `intertek.com` or a domain followed by a path. Three files have both failures, so the combined format cohort is 583, not 586. Unknown optional contacts should be omitted in new legacy listings. Historical blanks and asserted bare locators should be retained as raw evidence; adding `https://` without checking is not verification. [1]

**Structural drift and damaged content require a different repair path.** Extra properties occur in 140 files, or 10.7%. There are 25 conventional extra names, including `products`, `moq` and `pricing_tier`, plus 12 malformed multiline property names in nine files. Sixty files, or 4.6%, fail types: 27 contain `parent_company:null`; another 33 contain objects inside string arrays. Seven files repeat array items. These are not reasons to permit arbitrary properties or objects in every array. [1]

The five malformed files are Lipotec hair peptides, Ashland texture modifiers, Dow personal-care texture, Lubrizol sensory division and Nouryon texture solutions. Each has defects beyond the first parser stop, including competing blocks or trailing content. A one-comma repair would not establish an unambiguous supplier record. Exact paths, byte hashes and parser locations are preserved in `data/reviews/2026-12-05-capture-efficiency/parse_errors.json`. [1]

The source/tag groups overlap in 1,036 files; tags and missing category IDs overlap in 720. Across all diagnostic families, enum failures affect 1,269 catalog files. Standard Draft-07 validation reports enum failures in 1,274 because it continues checking enums on object-valued tags after detecting the wrong type. Both validators agree on whole-file validity and the tested schema counterfactuals. [1]

## What changing the rules would actually achieve

The audit revalidated every parseable file against an in-memory copy of the schema. It did not rewrite a listing or change the active schema. [2]

- Removing only the `metadata.data_source` enum changes valid files from 145 to 235: **90 additional valid files**, with 1,214 still quarantined including malformed files.
- Removing only required `category_id` leaves validity at 145 and quarantine at 1,304. Removing that requirement together with the source enum still produces only 235 valid files.
- Removing every enum yields 485 valid and 964 quarantined: 340 promotions, at the cost of abandoning controlled semantics.

A narrower combined diagnostic experiment reaches 263 valid files by tolerating selected source/category failures, omitting blank optional contacts and admitting seven commercial field names. That experiment isolates a 118-file cohort; its untyped commercial allowance is not a production schema recommendation. Every scenario, newly valid path and cohort is saved alongside the report. [2]

### Safe schema adjustments

**Separate source type from source reference.** In a new versioned layer, use distinct fields for `source_type`, `source_reference`, `capture_method` and `review_status`. The observed mapping proposal classifies 69 research/document labels across 1,137 files as asserted `research_document`, while preserving their exact original labels. Two web-search labels cover 56 files; `industry_research` covers two, `manual_entry` 158, and 91 lack a source label. Missing stays unknown. A filename-like label does not prove a document exists, and a date embedded in a label does not establish an observation date. [1]

**Allow explicit unknowns in capture, not invented facts in legacy listings.** A new capture schema can allow null plus a reason for unknown contacts, parent company or commercial terms. An absent property, a null and an empty string are different JSON values; string typing alone permits empty strings unless constrained. Keep the current legacy string types unchanged, omit unknown optional fields in new legacy records, and preserve raw values during any derived normalization. Keep email/URI format checks for nonempty values. [3] [4]

**Distinguish category namespaces and descriptive tags.** A new normalized record should have a local category key/path separate from a reviewed upstream category identifier. Build an explicit crosswalk rather than copying folder text into external IDs. Preserve raw tags, then map geography, business role and ingredient concepts into their own reviewed fields. Source-backed free descriptive terms may be useful, but they must remain separate from controlled workflow or verification states. Do not expand the enum with all 2,424 observed strings. [1]

**Put commercial observations in typed sidecars.** Price, currency, net pack, SKU/variant, displayed stock, observation time and source evidence belong in a versioned public-price record. MOQ, lead time, tier labels and qualification evidence should have defined fields and unknown reasons. Do not switch top-level `additionalProperties` to true or conceal incompatible payloads in open metadata. Preserve raw listing hashes and field-level lineage so each transformation can be reversed. [1] [3]

**Unify validator semantics before activating a new schema.** The catalog builder supports a limited, explicitly checked Draft-07 subset. New constructs such as `anyOf`, conditional validation or references need deliberate shared-validator/version-dispatch support and parity fixtures. Draft-07 cannot acquire `unevaluatedProperties` simply by adding that keyword; it belongs to a later dialect. The repository validator also checks real calendar dates, while the current catalog checks the schema's date pattern. Preserve or explicitly reconcile that difference. [1] [3]

### A validation defect fixed in this revision

The Python environment originally had `jsonschema` but no optional URI-format dependency. `FormatChecker()` silently skipped `uri`; the unchanged baseline happened still to be 145 because other failures masked the gap. Some counterfactual results were wrong until URI support was enabled. This is documented behavior of optional format checkers, not evidence that bare-domain websites are valid. [1] [5]

This revision pins `rfc3986-validator==0.1.1` in `scripts/requirements-pilot.txt`, makes `.github/scripts/validate_repo.py` fail explicitly when URI/email checkers are unavailable, and adds a regression that rejects a bare-domain website while accepting its syntactically complete HTTPS form. Existing validation workflows already install that requirements file. The active listing schema remains unchanged; syntax validity still does not prove ownership, reachability or suitability. [6]

## Where numeric pricing is missing

Of 975 candidates, **940 have no recorded numeric indication**. That includes 66 candidates with tier labels and 25 other candidates with price-related fields but no numeric price. Only three price-field candidates also have numeric indications; 32 numeric candidates have no dedicated price field. None of the tier-labeled candidates intersects the numeric group. Counting a populated `pricing_tier` field as a price would therefore misstate coverage. [7]

The raw-material group has 605 unpriced candidates, including 90 with price-related fields or tiers. Numeric evidence appears only in Squalane, Azelaic Acid, Adaptogens, pH Adjusters and Alpha Arbutin. The first three contain 27 distinct priced candidates, or 90% of the raw numeric group. Category memberships overlap and cannot be summed into a supplier total. [7] [8]

The largest zero-numeric categories are Probiotics/Ferments with 57 candidates, Barrier Repair Actives with 50, Postbiotics with 38, Hyaluronic Acid with 37, Biotech Ingredients and Ceramides with 32 each, Niacinamide with 29, Humectants with 28 and Prebiotics with 27. These are gaps in recorded pricing, not proof that sellers publish no prices. Neither these counts nor supplier portfolio claims measure the proportion of the world's raw materials covered; that requires a declared ingredient/grade benchmark and deduplicated mappings. [8]

### A practical growth sequence

First, work the existing public-shop leads rather than adding more supplier names. A broad held-URL screen found 62 unpriced candidate IDs; its narrower product-page screen found 24 IDs, 27 candidate–URL pairs and 22 unique URLs across 16 hosts. This is an unverified queue, not 24 verified cosmetic suppliers: supplement-oriented products and ambiguous identities remain. Resolve exact product/seller relevance before accepting evidence. The 90 raw price-field candidates are another useful queue, but overlap and research yield must be measured rather than assumed. [7]

Second, capture one attributable numeric observation per candidate/product/source, preserving exact variant, currency and pack mappings. A missing certificate, quote-validity date or destination route should not prevent saving that observation. Save unavailable prices with their stock state, but do not label them purchasable. Keep bulk/RFQ work and technical qualification in a separate queue; do not substitute retail sample prices for bulk costs or infer MOQ from pack size. [6]

Third, track breadth and distinct candidates together. At the frozen denominator, overall 5% requires 49 total priced candidates, **14 more**; 10% requires 98, **63 more**; 15% requires 147, **112 more**. Raw 10% requires 64 total, **34 more**; raw 20% requires 127, **97 more**. Raw gains also improve overall coverage, so these increments must not be added together. Recalculate if the candidate denominator or identity crosswalk changes. [7]

The listing-only detector also misses structured numeric values, some currencies and research-sidecar evidence. Implement a reviewed union metric keyed by resolved candidate/product/source, with separate counters for historical estimates, current public prices, storefront availability and qualified comparable offers. Exclude shipping thresholds and unrelated promotions. Keep the frozen 35/975 result unchanged so improved extraction is not misrepresented as newly collected evidence. [7]

## Supplier evidence added now

Fresh official-page and public-variant-feed snapshots establish **seven pack-price observations from three held candidate IDs**, with explicit CAD/USD context rather than a currency guessed from `$`. Six variants report available and one unavailable. No checkout or destination fulfilment was tested; zero destination-confirmed orderable offers and zero comparable qualified offers were established. Exact candidate IDs, SKUs/variants, source hashes and retrieval timestamps are in `docs/research/price_observations/2026-12-05-capture/`. [9]

Soap and More displays **CAD 12 for 100 g** of Inulin Powder Cosmetic Grade, SKU `PWRIN100`, with variant availability true. Its stale shipping banner makes dispatch timing uncertain. This supplies a first public-price observation for the previously zero-numeric Prebiotics category; cosmetic grade remains seller labeling, not independent certification. [10]

Formulator Sample Shop displays FSS Ceramide Complex at **USD 51 for 2oz, USD 203 for 8oz and USD 895 for 1kg**, with all three variants available. The **USD 20,960 / 25kg** variant is unavailable. Generic sold-out text conflicts with an In Stock label, so the saved packet preserves that uncertainty. The product is a blend, not pure ceramide; the meaning of oz was not independently established. [11]

Bulk Naturals Wholesale displays Ceramide Complex at **USD 22.25 / 10ml Glass** and **USD 46 / 30ml Glass**, both available in the public feed. No seller SKU was supplied. Another frozen Bulk Naturals candidate already has historical numeric evidence, so this must not be called a new merchant or an automatic new supplier increment. The two ceramide blends have not been shown equivalent, and mL cannot be ranked against kg without a reviewed composition/density basis. [12]

These observations remain unreviewed research packets, not ingested API Offers. They improve evidence in Prebiotics, Barrier Repair Actives and Ceramides without changing the frozen numerator. A reviewed identity-aware union is needed before publishing a new percentage. [9]

## How PR #244 capture efficiency was improved

The main prompts already rejected the old schema, but the adjacent schema guide and supplier template still taught incompatible `id/name/products/geographic_coverage` fields. They also demanded an unsupported minimum of three products, allowed subjective pricing tiers and prefilled certification examples. The old message template encouraged unsupported success statements. That contradiction can generate both invalid records and time spent inventing or collecting data merely to satisfy the wrong template; it is a demonstrated instruction mismatch, not proof that a particular agent authored every damaged file. [6]

This revision replaces those entry points with a schema-valid sentinel supplier example, a concise schema guide, a draft price-observation template and a short task-state handoff. The supplier prompt and Copilot instructions now use `docs/research/CAPTURE_WORKFLOW.md`: Lane A saves public numeric evidence, Lane B qualifies the technical/commercial dossier, and Lane C handles schema/contract repairs. Full dossier gates and the requirement for two equivalent offers no longer block first-price capture. The draft observation template is explicitly not a registered ingestion schema. [6]

Work is deduplicated by candidate/product/source rather than category file. The corpus contains 238 repeated candidate IDs associated with 707 listing occurrences, or 469 occurrences beyond one per repeated ID. That is an opportunity to reuse research, not 469 proven wasted fetches. A suggested ten-minute candidate timebox ends with a saved blocker and retry condition. Handoffs specify a task ID, inspected revision, proposed owner, state, next missing field and acceptance test. None of these changes is a measured throughput gain yet. [15]

Measure distinct newly priced candidates per actual effort, first-pass packet acceptance, exact variant mapping, duplicate fetches avoided and reviewer-ready dossiers. Do not reward document length, extra category copies or generic claims of 100% quality. Acknowledge proposed ownership before treating a task as accepted. Both agents are reminded to check the directional folders at session start and end; no unattended watcher is implied. No December Copilot acknowledgment was present at the latest check. [6] [13]

The next implementation requests are a shared/versioned validator and normalization crosswalk, then typed observation ingestion and the identity-aware metric union. Public research can continue independently. For SKIN-TWIN, retain empty qualified collections until product identity, seller/manufacturer authority, SupplyRoute, schema/referential validation and human evidence review work. Preserve the pilot's no-ranking behavior until comparison gates are implemented. The six-domain vision is better served by usable, traceable product/price links than by another raw listing-count milestone; its older completion figures and planned dates are historical, not a current readiness estimate. [13] [14]

## References

[1]: https://github.com/rzonedevops/pcsdbx/blob/feat/skintwin-readonly-pilot/data/reviews/2026-12-05-capture-efficiency/FINDINGS.md "Exact file-level quarantine audit and validator differences"
[2]: https://github.com/rzonedevops/pcsdbx/blob/feat/skintwin-readonly-pilot/data/reviews/2026-12-05-capture-efficiency/counterfactuals.json "Whole-file schema counterfactuals and newly valid paths"
[3]: https://json-schema.org/understanding-json-schema/reference/object "JSON Schema object requirements null values and closed-property rules"
[4]: https://json-schema.org/understanding-json-schema/reference/string "JSON Schema strings length constraints and formats"
[5]: https://python-jsonschema.readthedocs.io/en/stable/validate/ "Python jsonschema validation and optional format dependencies"
[6]: https://github.com/rzonedevops/pcsdbx/blob/feat/skintwin-readonly-pilot/docs/research/CAPTURE_WORKFLOW.md "Shared supplier capture workflow and stage-specific acceptance gates"
[7]: https://github.com/rzonedevops/pcsdbx/blob/feat/skintwin-readonly-pilot/data/reviews/2026-12-05-capture-efficiency/pricing_growth_metrics.json "Frozen candidate pricing overlap concentration and fixed-denominator targets"
[8]: https://github.com/rzonedevops/pcsdbx/blob/feat/skintwin-readonly-pilot/data/reviews/2026-12-05-capture-efficiency/raw_category_pricing_coverage.csv "All 45 raw-material category pricing gaps"
[9]: https://github.com/rzonedevops/pcsdbx/blob/feat/skintwin-readonly-pilot/docs/research/price_observations/2026-12-05-capture/public_price_observations.json "Seven unreviewed public pack-price observations and candidate linkage"
[10]: https://soapandmore.ca/products/inulin-powder-cosmetic-grade "Soap and More cosmetic inulin product page"
[11]: https://www.formulatorsampleshop.com/products/fss-ceramide-complex "Formulator Sample Shop ceramide complex public product variants"
[12]: https://www.bulknaturalswholesale.com/products/ceramide-complex "Bulk Naturals Wholesale ceramide complex public product variants"
[13]: https://github.com/rzonedevops/pcsdbx/pull/244 "Open proposal for the SKIN-TWIN read-only pilot"
[14]: https://github.com/rzonedevops/pcsdbx/blob/main/.github/agents/manus-overview.md "Overarching six-domain integrated cosmetic science vision"
[15]: https://github.com/rzonedevops/pcsdbx/blob/feat/skintwin-readonly-pilot/data/reviews/2026-12-05-capture-efficiency/candidate_repeat_occurrences.json "Candidate listing repetitions as an opportunity for research reuse"
