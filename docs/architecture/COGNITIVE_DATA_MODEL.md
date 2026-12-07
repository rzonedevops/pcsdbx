# Cognitive data model v1

The catalog is a deterministic, conservative **index**, not a verified supplier register. Historical listings, research, archives, and collaboration paths stay intact. No source file is repaired or relocated. Schema compliance, manual-validation labels, source citations, badges, and repository presence do **not** prove the truth of a supplier assertion.

## Generate and check

```sh
python3 scripts/build_cognitive_catalog.py --root . --output data/cognitive/catalog.json
python3 scripts/build_cognitive_catalog.py --root . --output data/cognitive/catalog.json --check
```

The generator uses only Python's standard library. It recursively implements every validation keyword currently present in `scripts/validation/listing_schema.json`, failing closed on unsupported future keywords. It checks URI/email syntax without contacting any website. Dates are validated against the authoritative schema pattern, not independently authenticated. Existing `jsonschema` can validate the resulting catalog against `data/cognitive/catalog_schema.json`.

`--source-revision FULL_SHA` overrides the structural source revision. By default the existing catalog's source-revision anchor is preserved. On first generation without a catalog it uses the last Git commit touching `listings/**` or `data/source_pages.json`, not necessarily HEAD. The authorized initial snapshot is anchored to `5f92dadf950268ae092dbe44b53859201c5da8c2`. This prevents commits containing only derived output from changing source revision. All manifested source bytes still participate in content hashing: changing documentation or code deliberately changes the dataset revision. To advance the Git provenance anchor, explicitly pass the new full source SHA.

## Top-level contract

`schema_version` is `1.0.0`. `source_revision` is a full Git SHA. `revision_id` is SHA256 of compact canonical UTF-8 JSON with sorted object keys, excluding only `revision_id` and `dataset_version`. `dataset_version` is `1.0.0+sha256.<revision_id>`. There are no generated timestamps. The arrays are `suppliers`, `categories`, `listings`, `claims`, `evidence`, `ingredients`, `products`, `offers`, `certificates`, and `documents`; `quality_summary` and `normalization_policy` are objects.

Every entity has `id`. IDs have a type prefix and full SHA256 over a canonical identity key. Listing and document IDs are path-based and remain stable when assertions change; evidence IDs include path and byte hash, so source changes create distinct evidence. Claims are keyed by listing ID and JSON pointer. Supplier IDs are deterministic candidate-cluster IDs and may change if asserted identity keys change. Moving a source path intentionally creates a different listing/document identity.

## Listings and quarantine

Each listing has `id`, `supplier_id`, `category_id`, `source_path`, `source_sha256`, `source_payload`, `source_bytes_base64`, `decimal_value_paths`, `evidence_ids`, `validation_status`, `diagnostics`, and `evidence_status`.

Every file beneath `listings/` is represented, including malformed, non-object, and schema-invalid JSON. Invalid records remain in `listings` with `validation_status: invalid` and appear in `quarantine.json`. Consumers **must explicitly choose** whether to include them. Normalized relationships for invalid but readable assertions remain candidates, not a promotion to valid status. Unreadable/unnamed sources are not guessed from filenames or prose; unresolvable relationship fields are `null`.

`source_payload` retains the decoded JSON, including unknown fields and nested values; each top-level field becomes an asserted claim. `source_bytes_base64` is the exact, lossless original byte stream, including whitespace, encoding, malformed syntax, duplicate keys, and numeric lexemes. SHA256 is computed on those original bytes. Duplicate keys quarantine the source; the parsed view follows JSON's last-value behavior, with the full bytes retained. Decimal tokens are stored as exact strings in the parsed view and identified by `decimal_value_paths`, never rounded through a float. Unknown is `null`, not an invented zero. No commercial currency is extracted or calculated.

## Suppliers and categories

Supplier keys combine NFKC/casefold/whitespace-normalized **primary asserted name**, observed website-host set, and explicit manufacturer/distributor role tags. Name variants and `former_names` become `aliases` but do not union clusters. Host normalization strips `www.`, case, and a trailing dot; it does not collapse all subdomains or infer websites from emails. Different asserted names sharing a host remain separate; missing names are isolated by path. A common domain alone never merges manufacturer and distributor.

Supplier records have `display_name`, `aliases`, `website_hosts`, `listing_ids`, `identity_status: candidate`, `identity_basis`, `asserted_role_tags`, and `evidence_status: asserted`. This is candidate identity clustering, **not legal-entity proof** or a company-registration match. Duplicate-name/domain candidates in the quality summary are review leads, not deduplication authorization.

Categories use canonical source-directory `path` and SHA ID, with `listing_ids`, `source_page_references`, and `evidence_status: unverified`. Declared category paths are preserved in claims even when they disagree with their source directory; the quality summary reports that conflict. Source-page categories are also indexed, including categories without listings. Shared numeric upstream category IDs across paths are flagged for review, not automatically declared erroneous; they may identify parent families.

## Claims, evidence, and documents

A claim has `id`, `listing_id`, nullable `supplier_id`, `field` (JSON pointer), `value`, `known_schema_field`, `evidence_ids`, and `evidence_status: asserted`. Unknown fields, claimed verification labels, certification assertions, product prose, prices, and quality scores remain assertions without reinterpretation. Non-object JSON gets a root-pointer claim when parseable.

Evidence has `id`, `source_path`, `source_sha256`, `kind`, `evidence_status: unverified`, and `verification_scope: repository_bytes_only`. Evidence proves retention of bytes, not that an external URL was visited, that an assertion is current, or that a certificate is authentic. Sources mentioned in notes are not automatically resolved or fetched.

Documents have `id`, `source_path`, `source_sha256`, `size_bytes`, `kind`, `evidence_id`, `evidence_status: unverified`, and `source_status` (`retained` or `missing`). The manifest indexes **all tracked and nonignored new first-party files**, including docs/research, docs/archive, root docs, collaboration folders/messages, and data/source_pages.json. New authored files are included before commit, so a commit alone does not change the catalog. All listing files are included even if untracked. Dependencies (`node_modules`, `vendor`), Git internals, caches, virtual environments, and generated `data/cognitive/**` are excluded to avoid vendored noise and recursive self-hashing. Known untracked runtime outputs (`.github/maintenance_report.md`, `maintenance_report.md`, `validation_report.txt`) are also excluded because rerunning validation regenerates timestamped output; if explicitly tracked, these historical reports are included. Supporting source code/configuration is included for reproducibility. Missing tracked files are retained as null-hash diagnostics, not silently dropped.

## SKIN-TWIN pilot gates

`ingredients`, `products`, `offers`, and `certificates` intentionally start empty. Product highlights and research prose are **not** verified chemical identities, commercial SKUs, quantities, prices, or certificate documents. A future explicitly reviewed ingestion must use:

- **Ingredient:** stable chemical/INCI identity with asserted CAS/EC identifiers, evidence IDs, and verification status. Product-specific grades remain separate.
- **Product:** supplier ID, optional ingredient IDs, exact trade name, SKU, grade/specification, and evidence IDs. Missing identifiers remain null; an ingredient is not automatically a purchasable trade product.
- **Offer:** product ID, currency code, exact decimal-string unit amount (or integer minor units with declared scale), quantity/unit, MOQ, validity, and evidence IDs. No floats, inferred prices, or prose-derived lead times.
- **Certificate:** supplier/product scope, issuer, identifier, issue/expiry dates, original document evidence, and independently reviewed status. A listing's `certifications` string is only a claim.

These are planned fields, not populated entities or schema guarantees for a live procurement workflow. v1 does not enable purchasing, regulatory clearance, formulation safety decisions, or availability promises.

## Quality, versions, and integrity

`quality_summary` contains collection/source counts, field gaps (absent/null/empty values), schema/parse diagnostics, duplicate candidates, taxonomy conflicts, and `source_hash_root`. Field gaps count source-field absence, even if a candidate fallback name/contact exists; schema failures do not imply falsehood and schema success does not imply verification.

`manifest.json` lists path, SHA256, size, and kind for every retained source. Its root is SHA256 of canonical sorted `{source_path, source_sha256}` pairs. `quality_summary.json` is the same object as the catalog summary. `versions/<revision_id>/` contains immutable byte-identical catalog, manifest, quarantine, and quality snapshots. Rebuilding the same content writes the same bytes and refuses to mutate an existing snapshot. Before writing, source hashes and path coverage are checked again; concurrent edits cause a safe failure and require regeneration after editing settles. `--check` checks current artifacts and their exact snapshot without writing. Current indexes may advance to a new revision; historical sources and prior snapshots remain intact.
