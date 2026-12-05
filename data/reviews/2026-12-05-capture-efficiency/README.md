# Quarantine and pricing capture review — 5 December 2026

This folder supplements, and does not replace, `data/reviews/2026-12-05/`. The finished explanation is `docs/status/QUARANTINE_PRICING_CAPTURE_STRATEGY_2026-12-05.md`.

The listing/schema audit inspected revision `b3cf34a1fa6b0a61efeea3dfade31b4034c73ca3`. The pricing flags come from the older frozen measurement at `468f62c0a68185f32963a117788ec6777f13a643`. Candidate sets and listing payloads were unchanged. Raw files, active listing schema and frozen measurements were not rewritten. Audit records retain original scratch paths to describe where that historical audit actually ran; those paths are provenance, not installation instructions.

`catalog_validator_results.json` exactly reproduces the stored file-level catalog diagnostics. `results.json` and `file_audit.csv` use standard Draft-07 with active URI/email checkers. They agree on validity and counterfactual totals; diagnostic traversal differs for object-valued tags. `counterfactuals.json` records paths newly valid under each in-memory schema change. None of those changes is active. `cohorts.json`, `parse_errors.json`, the enum/property exports and `proposed_source_mapping.json` provide bounded repair queues and proposal-only mappings.

`pricing_growth_metrics.json`, candidate/bucket CSVs and all-category CSVs retain the listing-only definitions and distinct nonempty supplier-ID denominator. The held-URL CSVs are unverified research queues, not confirmed cosmetic suppliers. `candidate_repeat_occurrences.json` quantifies listing reuse opportunities, not actual wasted browser work. Fresh price packets and byte-preserving official source snapshots are separately under `docs/research/price_observations/2026-12-05-capture/` and are not added to the frozen numerator.

## Reproduction

Install `scripts/requirements-pilot.txt` from the repository root. In particular, `rfc3986-validator` must be available: optional URI checking otherwise silently disappears from `FormatChecker`. The audit scripts assert required format registration. Use an output directory outside the checkout and pass paths explicitly. For the historical revision, run in a checkout at the recorded SHA; for a new audit, pass the current SHA and retain the resulting new input hashes and outputs separately.

```bash
python data/reviews/2026-12-05-capture-efficiency/reproduction/audit_schema.py \
  --root "$PWD" --output-dir /tmp/pcsdbx-quarantine-recheck \
  --expected-revision "$(git rev-parse HEAD)"
python data/reviews/2026-12-05-capture-efficiency/reproduction/audit_catalog_validator.py \
  --root "$PWD" --output-dir /tmp/pcsdbx-quarantine-recheck \
  --expected-revision "$(git rev-parse HEAD)"
```

The scripts perform no catalog generation or listing writes. Current main/PR changes unrelated to listings may change manifest hashes without changing these supplier-level counts. Preserve the historical results rather than relabeling them as a fresh current snapshot.
