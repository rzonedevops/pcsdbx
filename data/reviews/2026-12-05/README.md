# Frozen PR #244 review measurements

These artifacts describe listing payloads in commit `468f62c0a68185f32963a117788ec6777f13a643`, catalog SHA256 `c9be1f239f6c091aef3e0ce8e237ffd0326d1273996f9df742cd04719a3e8c71`, inspected on 5 December 2026. They are an archived analysis, not a new qualified product or offer collection. The live generated catalog can advance without rewriting this historical measurement.

`measurement.json` contains denominators, definitions, schema failures, taxonomy diagnostics and pricing source pointers. `listing_inventory.csv` retains one row per listing with source hashes and pricing/validation flags. `pricing_evidence.json` preserves source excerpts for manual interpretation. `schema_failure_inventory.json` lists file-level diagnostics. Numeric-currency matches were manually screened for this frozen snapshot; the BulkSupplements free-shipping threshold was excluded. Generic bands and industry estimates remain unverified indications. Currencyless numeric fields and research prose outside listing payloads are not independently established by this screen.

The reviewed portable script is `scripts/measure_pricing_coverage.py`. Run a new measurement without overwriting this archive:

```sh
python3 scripts/measure_pricing_coverage.py --root . --output-dir /tmp/pcsdbx-current-pricing > /tmp/pcsdbx-current-pricing.log
```

The script reads the current generated catalog and records its hash/version and the inspected checkout's HEAD. New or changed numeric matches require renewed manual interpretation; its flags are not automatic quote approval. To reproduce the frozen outputs, supply a root containing the frozen catalog and source-page registry; do not replace a historical immutable snapshot with newer files.

Read `docs/status/PR244_PRICING_AND_COVERAGE_REVIEW_2026-12-05.md` for the finished interpretation. Candidate clusters are not verified legal suppliers; field presence is not numeric price availability; category counts are not global material coverage. No qualified offers were created.
