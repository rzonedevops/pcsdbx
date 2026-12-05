# PCSDBX schema-quarantine audit

Revision: `b3cf34a1fa6b0a61efeea3dfade31b4034c73ca3`. Source root: `/home/ubuntu/pcsdbx-current`. Generated: `2026-12-05T17:18:53.954696+00:00`.

## Findings in brief
The stored quarantine is reproduced exactly by the catalog builder: **1,449 files; 1,444 parseable; 145 valid; 1,299 parseable invalid; 5 malformed; 1,304 quarantined**. The requested Draft-07 + active URI/email FormatChecker run gives the same file-level baseline and every requested counterfactual result. Causes overlap heavily: 1,195 invalid source labels are not 1,195 otherwise-valid files. Removing only that enum makes 90 whole files valid; removing only category_id makes none valid; removing both still leaves 1,209 parseable files invalid, plus all 5 malformed.

This is mainly contract/vocabulary drift plus specific structural damage, not one universal schema defect. Seventy files carry alternative top-level name/id/category/contact shape; 66 miss more than one required field; 9 contain 12 malformed multi-line property names; 33 have objects embedded in string arrays; 27 assert parent_company:null. These observations suggest incompatible capture/merge outputs, but no author or generating tool is attributed without history evidence.

## Exact overlapping failure counts
| Failure keyword | Catalog/inventory files | Draft7+active formats files |
| --- | --- | --- |
| additionalProperties | 140 | 140 |
| enum | 1269 | 1274 |
| format | 583 | 583 |
| parse_error | 5 | 5 |
| required | 778 | 778 |
| type | 60 | 60 |
| uniqueItems | 7 | 7 |

Catalog atomic diagnostics: additionalProperties=978, enum=8,150, format=586, parse_error=5, required=1,151, type=95, uniqueItems=22. These diagnostic counts are **not file counts**. Distinct groups and all file-level diagnostics are exported in catalog_validator_results.json and catalog_file_failures.jsonl. Nothing failed pattern/minimum/maximum checks in this snapshot.

### Enum distributions
| Field | Catalog files | Invalid occurrences | Distinct invalid values |
| --- | --- | --- | --- |
| /metadata/data_source | 1195 | 1195 | 72 |
| /tags/* | 1110 | 6909 | 2424 |
| /metadata/validation_method | 46 | 46 | 1 |

All 46 invalid validation_method values are exactly `web_research` (allowed: manual/automated/hybrid). Do not silently equate research source with review method. All 72 invalid data_source values and their precise file counts are in proposed_source_mapping.json/source_values.json; tags have 2,424 distinct invalid strings, so a full distribution is supplied as machine-readable results rather than an unwieldy prose list.

Most frequent invalid tags (distinct-file counts; values overlap within files):
| Tag | Files | Occurrences |
| --- | --- | --- |
| usa-based | 136 | 138 |
| microbiome | 70 | 72 |
| usa | 67 | 67 |
| pharmaceutical-grade | 65 | 65 |
| anti-aging | 58 | 59 |
| barrier-repair | 50 | 50 |
| postbiotics | 47 | 47 |
| distributor | 43 | 43 |
| global-supplier | 41 | 43 |
| innovation | 41 | 41 |
| technical-support | 41 | 41 |
| probiotics | 40 | 40 |
| personal-care | 39 | 39 |
| manufacturer | 37 | 37 |
| wholesale | 36 | 36 |

The 34-value v1 tag enum mixes business roles and descriptors; the corpus additionally uses geography, INCI/product families, performance claims and services. Treat these as unverified terms to classify/map in a versioned vocabulary, not automatic additions to a supposedly authoritative enum.

### Required fields
| Missing field | Files |
| --- | --- |
| /category_id | 778 |
| /date_added | 63 |
| /schema_version | 63 |
| /status | 63 |
| /category_path | 62 |
| /url | 62 |
| /listing_id | 60 |

All files missing any required field also lack category_id (778 total). Sixty-six miss multiple required fields. Do not manufacture external category IDs from folder names or filenames. A new local category key is a different identifier namespace and needs an explicit crosswalk.

### Additional properties
There are 978 extra-property diagnostics across 140 files and **37 distinct names**: 25 conventional names listed below, plus 12 malformed multiline names across 9 files. The latter are reproduced exactly in additional_properties.csv/results.json; allowing arbitrary properties would hide syntactically parseable corruption.
| Extra field | Files |
| --- | --- |
| /products | 82 |
| /geographic_coverage | 72 |
| /lead_time | 72 |
| /moq | 72 |
| /pricing_tier | 72 |
| /category | 70 |
| /contact | 70 |
| /id | 70 |
| /name | 70 |
| /subcategory | 70 |
| /source | 60 |
| /validation_status | 60 |
| /formulation_support | 16 |
| /ingredient_types | 16 |
| /product_categories | 16 |
| /region | 16 |
| /strategic_intelligence | 14 |
| /supply_chain | 14 |
| /certifications_intelligence | 11 |
| /product_page | 11 |
| /data_source | 4 |
| /fax | 3 |
| /contact_name | 2 |
| /pricing_intelligence | 2 |
| /contact_person | 1 |

The seven observed commercial-ish names used for the optional diagnostic cohort are products, geographic_coverage, lead_time, moq, pricing_tier, pricing_intelligence and product_categories. An extra property does not imply a valid product or quote; terms and prices require their own source/effective-date/currency/quantity/grade/destination basis before qualification.

### Format failures: actual values
Email: **288 files, all `""`**. Website: **298 files**, comprising **4 empty strings and 294 nonblank strings without a URI scheme**; 247 distinct invalid website values including the blank. Email and website failures overlap in 3 files, giving 583 files with a format failure. Required listing url has no format failures. Every invalid example/value and path is in format_type_examples.json and format_summary in results.json.

Actual examples:
| Source path | Field | Actual value |
| --- | --- | --- |
| listings/Business_Services/Auditing/bureau_veritas.json | email | "" |
| listings/Business_Services/Compliance_and_Certification/1813_intertek_compliance.json | website | intertek.com |
| listings/Equipment/Capping_Equipment/1305_acasi_machinery.json | website | "" |
| listings/Raw_Materials/Probiotics_Ferments/9200_boc_sciences_bio_fermen.json | website | bio-fermen.bocsci.com/services/fermentation-cdmo-service-for-cosmetic-industry.html |

Omit unknown optional email/website in new normalized records and retain the raw blank assertion. A relative/bare-host website may be retained as an asserted raw locator, but do not invent HTTPS reachability or a verified canonical URL. Network/source review is separate. No date_added calendar errors were found in the separate CI-style check; the authoritative schema alone checks its date pattern, not calendar truth.

### Type failures: actual examples
| Type family | Files | Occurrences |
| --- | --- | --- |
| /parent_company → null | 27 | 27 |
| /tags/* → object | 15 | 32 |
| /specializations/* → object | 12 | 24 |
| /certifications/* → object | 6 | 12 |

These file sets are disjoint here: 27 null-parent files plus 33 string-array-corruption files = 60 files; 95 atomic type failures. Nested objects can contain entire contradictory listing copies. Keep the string-item constraints; never stringify, flatten or choose a nested competing supplier without review.

- `listings/Business_Services/Regulatory_Consulting/ccsmg.json` at `/parent_company`: `null`; expected `string`.

- `listings/Raw_Materials/Hyaluronic_Acid/9101_falcon_trading_international.json` at `/tags/4`: `{"notes": "USA-based supplier of European quality hyaluronic acid and sodium hyaluronate."}`; expected `string`.

- `listings/Labels__Sleeves/RFID_Labels/avery_dennison_rfid.json` at `/specializations/7`: `{"notes": "Global leader in RFID solutions for retail with focus on beauty and personal care. Enhances customer shopping experience and streamlines inventory management. Industry-leading technology for seamless retail operations."}`; expected `string`.

- `listings/Raw_Materials/Ceramides/ceramides_evonik.json` at `/certifications/3`: `{"notes": "Major global specialty chemicals company and leading supplier of synthetic ceramides with pharmaceutical-grade quality standards."}`; expected `string`.

Seven files also fail uniqueItems (22 duplicated occurrences under the catalog diagnostic convention). Do not delete duplicate evidence by editing the raw source; a derived normalized set needs a reversible mapping.

## Co-occurrence: why removing one failure does not fix a file
| Cause A | Cause B | Files with both |
| --- | --- | --- |
| enum:/metadata/data_source | enum:/tags/* | 1036 |
| enum:/tags/* | required:/category_id | 720 |
| enum:/metadata/data_source | required:/category_id | 687 |
| enum:/tags/* | format:/website | 294 |
| format:/email | required:/category_id | 288 |
| enum:/metadata/data_source | format:/website | 284 |
| enum:/metadata/data_source | format:/email | 272 |
| enum:/tags/* | format:/email | 244 |
| format:/website | required:/category_id | 198 |
| additionalProperties | enum:/tags/* | 122 |
| additionalProperties | required:/category_id | 92 |
| additionalProperties | enum:/metadata/data_source | 73 |
| additionalProperties | format:/email | 23 |
| additionalProperties | format:/website | 6 |
| format:/email | format:/website | 3 |

Largest **exact** cause signatures (no additional catalog causes in each row):
| Exact signature | Files |
| --- | --- |
| enum:/metadata/data_source + enum:/tags/* + required:/category_id | 225 |
| enum:/metadata/data_source + enum:/tags/* + format:/email + required:/category_id | 219 |
| enum:/metadata/data_source + enum:/tags/* | 204 |
| enum:/metadata/data_source + enum:/tags/* + format:/website + required:/category_id | 178 |
| enum:/metadata/data_source + enum:/tags/* + format:/website | 96 |
| enum:/metadata/data_source | 90 |
| additionalProperties + enum:/tags/* + required:/category_id + required:/category_path + required:/date_added + required:/listing_id + required:/schema_version + required:/status + required:/url | 52 |
| additionalProperties + enum:/metadata/data_source + enum:/tags/* | 43 |
| enum:/metadata/data_source + enum:/metadata/validation_method | 33 |
| enum:/metadata/data_source + enum:/tags/* + type:/parent_company | 27 |

Complete exact signatures and pairwise co-occurrence tables are in catalog_validator_results.json. Parse errors remain a separate non-schema cohort.

## In-memory counterfactuals
Each row revalidates every existing parseable listing from scratch; only a deep-copied schema changes. Original listings, schema, catalog and repository files are never rewritten by this audit. Catalog and fully enabled Draft7+FormatChecker agree on all counts below.
| Scenario | Valid / 1,444 | Still failing parseable | Malformed unchanged | Still failing / 1,449 | Newly valid |
| --- | --- | --- | --- | --- | --- |
| baseline | 145 | 1299 | 5 | 1304 | 0 |
| remove_only_data_source_enum | 235 | 1209 | 5 | 1214 | 90 |
| remove_only_category_id_required | 145 | 1299 | 5 | 1304 | 0 |
| remove_both | 235 | 1209 | 5 | 1214 | 90 |
| remove_all_enum_checks | 485 | 959 | 5 | 964 | 340 |

Thus 1,195 source-enum errors → only 90 whole-file promotions; 778 missing category IDs → 0 whole-file promotions. Removing all enums still leaves 959 parseable failures. These are sensitivity experiments, **not recommendations to weaken the legacy validator**.

Optional bounded cohort: only data_source enum = 90 files; only category_id required = 0; only blank optional email/website = 0; only allowlisted commercial extras = 0. The union contains **118** otherwise-failing files: 90 source-only; 26 source enum + category required + blank email; 2 category required + blank email + pricing_intelligence extra. An in-memory diagnostic allowing just those source/category failures, omitting blank optional contact fields, and admitting the seven commercial names yields **263 valid, 1,181 still invalid parseable, 1,186 total still failing**. It uses untyped commercial allowances solely to isolate the cohort, not as production schema design. Paths are in cohorts.json.

## All five malformed files
| Path | First parser stop | Diagnosis |
| --- | --- | --- |
| listings/Raw_Materials/Hair_Care_Actives/lipotec_hair_peptides.json | line 34, column 3, char 1879: Expecting comma delimiter | Missing comma after the notes string on line 33, before website on line 34. Also duplicate company_name (lines 6–7), repeated competing website/array/metadata/notes blocks. Adding one comma would not establish an unambiguous listing. |
| listings/Raw_Materials/Texture_Modifiers/ashland_texture_modifiers.json | line 18, column 5, char 655: Expecting comma delimiter | Missing comma between specialization strings on lines 17–18. Also missing comma at tags lines 44–45, repeated bio-based, and a second notes/closing-brace block after the object closes (lines 57–59). |
| listings/Raw_Materials/Texture_Modifiers/dow_personal_care_texture.json | line 18, column 3, char 649: Expecting comma delimiter | The specializations array opened on line 12 is not closed with ], before country on line 18. Further concatenated product strings, malformed escaped property text, orphan array items, competing blocks, and notes after the object closes occur later. |
| listings/Raw_Materials/Texture_Modifiers/lubrizol_sensory_division.json | line 19, column 5, char 699: Expecting comma delimiter | Missing comma between specialization strings on lines 18–19. Further missing comma at product_highlights lines 36–37, duplicate company_name, escaped multiline property corruption, competing certification block, and trailing notes outside the object. |
| listings/Raw_Materials/Texture_Modifiers/nouryon_texture_solutions.json | line 18, column 5, char 746: Expecting comma delimiter | Missing comma between specialization strings on lines 17–18 (the string is repeated). Further missing commas at product_highlights lines 32–33 and later array content, escaped multiline property corruption, repeated certifications, and trailing notes outside the object. |

parse_errors.json includes exact current byte hashes and line contexts. First parser stop is not a complete defect list. No repairs or repaired-validity claims are made.

## Proposed versioned capture and normalization (no legacy rewrite)
1. **Retain v1 and its quarantine unchanged.** Introduce a new capture envelope and separately versioned normalization output with source path, byte hash, input revision, schema ID/version, raw field pointer, transformation rule/version and review status. New normalized validity is not retrospective v1 validity. Keep source_payload/source bytes immutable and reversible lineage for every extracted assertion.
2. **Split provenance type from reference and verification.** Current metadata.data_source conflates capture label with a research filename: 1,137 files use 69 document/research references; 56 use two web-search labels; 2 say industry_research; 158 say manual_entry; 91 have no top-level source label. Exact mapping for every observed value is in proposed_source_mapping.json. Proposed v2 source_type enum: website, manual_entry, api, scraper, web_search, research_document, industry_research, unknown. website/api/scraper are retained legacy options but are not observed here. Map each filename-like label to research_document and preserve it unchanged as asserted_source_reference/raw_source_label; do not equate a document-looking string with an existing trustworthy document. Map both web_search and web_search_2025-12-06 to web_search while retaining the date-bearing raw label; do not infer capture date. Keep manual_entry/industry_research as asserted labels only; missing stays unknown, not invented manual_entry. All begin unverified. Evidence/offer/supplier review states are separate from JSON type or source type.
3. **Define identifiers by namespace.** In new normalized records, distinguish local category key/path from upstream_category_id (unknown allowed explicitly). Resolve actual external IDs through an evidence-backed taxonomy crosswalk rather than manufacturing IDs from directories or stripping the legacy category_id requirement. Alternate id/name/contact/products shapes need explicit per-profile mappings, with collisions flagged.
4. **Normalize optional emptiness, not evidence.** New capture omits unknown optional email/website/parent_company; derived normalization may omit blanks/nulls with retained raw pointers and explicit rules. Do not broaden string arrays to accept arbitrary objects; route embedded listing fragments and malformed names to human-reviewed extraction. Controlled tag mapping should preserve raw tags and separate geography, role, product/INCI and claims.
5. **Separate commercial observations.** Create typed, versioned terms/offer/product assertion objects rather than setting additionalProperties:true. Preserve pricing_tier/moq/lead_time/geographic_coverage/products/pricing_intelligence exactly as unverified assertions until quantity, unit, currency, source document, effective time, grade and destination are established. Qualitative tier or numeric-looking prose is not a qualified quote.
6. **Unify validator semantics and pin format dependencies first.** The current builder implements only a whitelisted Draft-07 subset via schema_diagnostics and check_schema_contract. Adding anyOf/if/then/minLength/$ref or a new required source envelope without changing the builder would be rejected or inconsistent. Use a shared version-dispatched validator/schema registry for CI and catalog (or extend the builder deliberately with parity fixtures) before introducing those keywords. Pin URI support, assert required formats are registered, test blank/bare-host/invalid-host inputs, and preserve date/calendar policy. Keep v1 historical results available as v2 runs are added.

Dangerous shortcuts: deleting enums en masse; admitting any string as authoritative tags/source; enabling unrestricted extras; dropping all required identity/category fields; coercing nested objects to strings; guessing dates/IDs/HTTPS; silently repairing comma errors or duplicate keys; promoting records because source_type says website/manual_entry. None is justified by schema pass rates.

## Validator differences and reproducibility
The inventory is an **exact match** to a fresh call of the catalog builder’s pure parse_source/schema_diagnostics functions. Draft7 with active formats emits 32 extra enum diagnostics on object-valued tags in 15 files, because the builder returns immediately on an item type mismatch. Consequently enum affects 1,269 catalog files vs 1,274 Draft7 files; tags affect 1,110 vs 1,115. Both engines keep every such file invalid, so no counterfactual file count differs.
The requested virtualenv has jsonschema 4.26.0 but initially no URI-format dependency. A naked FormatChecker silently ignored uri: baseline happened still to equal 145, but source-enum removal falsely appeared to free 91, category removal 2, and all-enum removal 437. These native-environment artifacts are preserved under native-no-uri/. Final results explicitly enable URI via audit-local rfc3986-validator 0.1.1; neither repo nor virtualenv was modified. Required-format availability is now asserted by the script. Email syntax still is not network validation; URI syntax alone does not prove an HTTP(S) website or ownership.

Reproduce:
```bash
/home/ubuntu/pcsdbx-venv/bin/python -m pip install --no-input \
  --target /home/ubuntu/pcsdbx-schema-audit/deps \
  -r /home/ubuntu/pcsdbx-schema-audit/requirements.txt
PYTHONPATH=/home/ubuntu/pcsdbx-schema-audit/deps \
/home/ubuntu/pcsdbx-venv/bin/python /home/ubuntu/pcsdbx-schema-audit/audit_schema.py \
  --root /home/ubuntu/pcsdbx-current \
  --output-dir /home/ubuntu/pcsdbx-schema-audit \
  --expected-revision b3cf34a1fa6b0a61efeea3dfade31b4034c73ca3
/home/ubuntu/pcsdbx-venv/bin/python /home/ubuntu/pcsdbx-schema-audit/audit_catalog_validator.py \
  --root /home/ubuntu/pcsdbx-current --output-dir /home/ubuntu/pcsdbx-schema-audit
/home/ubuntu/pcsdbx-venv/bin/python /home/ubuntu/pcsdbx-schema-audit/summarize_audit.py
```

Schema/listing/inventory/measurement hashes and root/parameters/runtime/revision are recorded. The measurement was originally stamped with reviewed_pr_commit 468f62c0a68185f32963a117788ec6777f13a643, not today’s HEAD; that old stamp was not substituted for the actual current revision. Templates/docs/tests were concurrently edited by the parent in the shared checkout and were not used as a root-cause basis. Audit input hashes were stable; this task made no repo edits, commits or publication.

### Output index
| File | Purpose |
| --- | --- |
| results.json | Full Draft7+active-format aggregate audit and per-value distributions |
| catalog_validator_results.json | Exact catalog inventory reproduction, group signatures, overlaps, counterfactuals |
| file_audit.csv / file_failures.jsonl | Every source path/hash and Draft7 failures/scenario validity |
| catalog_file_failures.jsonl | Every source path/hash and catalog-compatible diagnostics |
| invalid_enum_values.csv / additional_properties.csv | Full exact invalid values and extra names, including malformed names |
| format_type_examples.json / parse_errors.json | All actual format/type values and all parse stops |
| counterfactuals.json / cohorts.json | Whole-file scenario counts and exact newly-valid/cohort paths |
| proposed_source_mapping.json | Proposal-only exact mapping for every observed top-level source label |
| input_hashes.json / requirements.txt / run.log | Reproduction inputs and runtime evidence |
| native-no-uri/ | Preserved initial diagnostic run demonstrating missing-URI dependency risk |

