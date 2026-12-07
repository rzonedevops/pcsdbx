# SkinTwin read-only pilot runtime

`scripts/skintwin_pilot_api.py` is a standard-library **reference implementation**, not a deployed service or a production API gateway. It reads `data/cognitive/catalog.json` once at startup, detaches the parsed values into recursively immutable mappings and tuples, and answers requests from that snapshot. No request opens a catalog file, writes a file or database, contacts a supplier, fetches a website, or invokes an optimizer. The only POST computes validation and missing-evidence diagnostics; it never generates procurement or clinical advice.

The catalog builder and the future architecture/OpenAPI contract are separate concerns. This runtime does not rebuild the catalog or modify its source assertions. The catalog's `schema_version` must be `1.0.0`; `dataset_version` and `source_revision` must be nonempty strings. `suppliers`, `categories`, `listings`, `claims`, `evidence`, `ingredients`, `products`, `offers`, and `certificates` must be arrays with unique bounded string IDs per collection. `quality_summary` must be an object and `documents` an array. Startup checks protect runtime structure; they do not replace the catalog schema validator or authenticate supplier claims.

## Local execution and test-only use

Python 3.10 or later is required. There are no third-party runtime dependencies. Supply a nonempty, whitespace-free `PCARE_PILOT_TOKEN` through the environment; missing or invalid tokens fail startup. Do not put credentials in source files, command-line arguments, or recorded curl examples.

```bash
# With PCARE_PILOT_TOKEN already provided through your local environment:
python3 scripts/skintwin_pilot_api.py
# Optional local port/catalog override:
python3 scripts/skintwin_pilot_api.py --port 8765 --catalog data/cognitive/catalog.json
```

The default bind address is `127.0.0.1` and the default port is `8765`. Non-loopback host arguments are rejected, including `0.0.0.0`. The program prints one startup line without credentials or catalog contents. Stop it with Ctrl-C. No service registration, deployment, public forwarding, or persistence is included or performed.

The `PilotAPI.dispatch(method, target, headers, body)` interface can be used without a listening socket. It returns a frozen `Response` with `status`, `headers`, `body`, and a convenience `json()` method. `CatalogSnapshot.from_path(...)` performs the one startup read; `CatalogSnapshot.from_mapping(...)` accepts detached test fixtures. Tests inject the current UTC date for reproducibility. HTTP adapter tests use ephemeral loopback ports and close their servers before completing.

Run only the focused suite from the repository root:

```bash
python3 -m unittest discover -s tests -p 'test_skintwin_pilot_api.py' -v
```

The suite covers all documented read routes, auth and constant-time token comparison, minimal health output, unknown routes and IDs, unsupported methods, immutable snapshots, fresh response containers, sorting and bounded pagination, malformed and stale cursors, filters, search, ETags, offer expiry/evidence gating, JSON framing/media/size, dates, decimal strings, ISO codes, optional fields and bounds, error sanitization, and fail-closed POST computation. It also checks that POST does not change a temporary catalog's bytes, add files, or change snapshot memory. It does not run the rest of the repository tests.

## Request lifecycle and security boundary

The HTTP adapter uses `HTTPServer` with a ten-second socket timeout and closes each connection. Every `/pilot...` route, including unknown pilot paths and the diagnostic POST, requires `Authorization: Bearer <token>`. Header names are case-insensitive; the `Bearer ` scheme spelling is exact. Token bytes are compared with `hmac.compare_digest`, which avoids content-dependent short-circuit comparison; this does not make the whole authentication transaction timing-independent. Python documents residual type/length timing considerations.[2]

Authorization runs before pilot route lookup, body parsing, evidence queries, and conditional GET evaluation. HTTP framing errors can be rejected before application authentication. The adapter refuses chunked transfer encoding and ambiguous duplicate Content-Length fields, caps the accepted POST body at 65,536 bytes before reading, and does not read bodies for rejected mutation routes. There is no CORS enablement. URL, query, header, token, request-body and exception logging are disabled, rather than stored without limits. Internal dispatcher exceptions become a sanitized JSON 500 response; socket-handler failures do not emit tracebacks.

This is **not production authentication, HTTPS, tenant isolation, audit logging, rate limiting, certificate verification, authorization policy, or an optimized serving stack**. Python explicitly warns that `http.server` is not recommended for production.[1] A separately reviewed gateway would need HTTPS, managed credentials and rotation, tenant/perimeter controls, request limits, rate limiting, appropriately redacted observability, and production concurrency behavior. None is silently assumed here.

## Read routes

All paths below except `/healthz` require the bearer token.

- `GET /healthz` returns only `{"status":"ok"}`, with `Cache-Control: no-store`, no dataset version, counts, source revision or secrets.
- `GET /pilot/v1/dataset` returns metadata: `source_revision`, `collections` mapping collection names to counts, and `document_count`. It does not return the whole catalog or an unbounded documents array.
- `GET /pilot/v1/categories` returns category records, preserving source `id` and `path`.
- `GET /pilot/v1/suppliers` and `GET /pilot/v1/suppliers/{id}` return supplier candidates without upgrading `identity_status` or any asserted claim.
- `GET /pilot/v1/listings` and `GET /pilot/v1/listings/{id}` preserve source paths, SHA-256, source payloads, validation status and evidence references. Invalid listings remain visible as evidence; schema validity is not truth verification.
- `GET /pilot/v1/ingredients` is discovery only. Each returned record is annotated with `discovery_only: true` and `suitability_assessed: false`; absent `evidence_status` defaults to `unverified` and absent `evidence` to `[]`. Existing `evidence_ids` and asserted records are preserved. No ingredient is declared safe, clinically suitable, available, or purchasable.
- `GET /pilot/v1/products` exposes trade product records separately from generic ingredient identity. The current approved catalog has no trade products.
- `GET /pilot/v1/offers` returns only records with exact `evidence_status: verified` and a real ISO `valid_until` date greater than or equal to the request `as_of` date. Missing or invalid expiry excludes a record. An optional `valid_from` must also be valid and not after `as_of`. The default `as_of` is the current UTC calendar date. Filtering for `asserted` or `unverified` never bypasses this gate.
- `GET /pilot/v1/certificates` returns certificate evidence records without asserting their authenticity or suitability.
- `GET /pilot/v1/evidence` and `GET /pilot/v1/evidence/{id}` let callers dereference provenance IDs to the preserved source path, hash, kind and verification scope. They do not open those paths, download attachments, or contact the cited source.
- `GET /pilot/v1/search` searches all catalog collections, including claims, and returns wrappers with `id`, `collection`, and `record`. It applies the same offer gate as `/offers`, and annotates ingredient records as discovery only. Search is text matching over preserved JSON fields, not semantic retrieval or an evidence-ranking model.
- `GET /pilot/v1/quality` returns the persisted `quality_summary` object. This is an aggregate object, not a separately paginated collection. Its existing diagnostic arrays are preserved.

There are no `/optimize`, `/commit`, purchase, mutation, file-server or raw-download routes. GET on an unknown pilot route or unknown supported entity ID returns 404. Unsupported methods, including HEAD, PUT, PATCH, DELETE and OPTIONS, return 405 after pilot authorization. On `/pilot/v1/recommendations/query`, only POST is accepted. Authorized non-GET attempts against an unknown pilot endpoint return 405. An `Allow` header names the permitted method.

## Query parameters and pagination

Collection GETs and `/search` accept `limit`, `cursor`, and `q`. `q` is case-insensitive literal substring matching over a record's JSON representation, at most 256 characters, with no control characters. Empty `q` performs no text restriction. Unknown parameters, repeated parameters, malformed query structure, and invalid filter values return 422. Query text is capped at 4,096 characters, the complete request target at 8,192 characters, and parameter count at sixteen.

`/categories` accepts `category_id`. `/suppliers`, `/listings`, `/ingredients`, `/products`, `/offers`, `/certificates`, `/evidence`, and `/search` accept `category_id`, `supplier_id`, and `evidence_status`. Filters only match preserved relationships; the runtime never infers missing supplier/category associations. Supplier category filtering uses the snapshot's listings. `supplier_id` on the supplier collection matches that supplier's ID. `category_id` on the category collection matches that category's ID. A missing evidence status is treated as `unverified` for filtering. `/offers` and `/search` additionally accept `as_of`. Metadata, quality, detail and POST routes accept no query parameters.

Sorting is ascending by `id` before slicing. Search uses `(id, collection)` to break possible cross-collection ID ties. Default `limit` is 25; accepted values are integer strings from 1 through 100. The emitted page object is `{"limit":25,"next_cursor":null}` at the end, or an opaque URL-safe base64 cursor when more results remain. The cursor encodes exactly `{"dataset_version":"...","offset":25}` without padding. Treat it as opaque, not as a security credential.

Malformed cursors return 422 `INVALID_CURSOR`; cursors bound to another dataset version return 409 `SNAPSHOT_MISMATCH`. Offset must be a nonnegative integer, never a boolean. An offset beyond the result set yields an empty final page. The cursor is snapshot-bound, **not query-bound or signed**: callers must retain the same route, filters and `as_of` throughout pagination. A restart loads a new snapshot; there is no hot reload or mixed-snapshot page sequence within one process.

## Envelopes and conditional GET

Successful authenticated responses have exactly these envelope keys:

```json
{
  "schema_version": "1.0.0",
  "dataset_version": "fixture-v1",
  "request_id": "server-generated-uuid",
  "data": [],
  "page": {"limit": 25, "next_cursor": null}
}
```

Detail, metadata and quality responses use the same envelope, with an object in `data` and `page: {"limit":null,"next_cursor":null}`. Errors omit `data` and `page` and instead include `errors: [{"code":"...","message":"...","details":{...}}]`. Responses use UTF-8 JSON. A validated POST `request_id`, if supplied, replaces the generated UUID for its computed 422 or 501 result; validation errors retain a server-generated UUID. Authenticated envelopes include the dataset version even on failures. Error text does not reflect invalid raw body contents, exception text or credentials.

Snapshot-stable pilot GETs set `Cache-Control: private, max-age=60` and an ETag equal to the quoted lowercase SHA-256 hex digest of UTF-8 `dataset_version`. `If-None-Match` supports an exact ETag, weak-prefixed ETag, comma-separated alternatives or `*`. A matching validator returns 304 with no body, but only after authorization, route existence and query/cursor validation succeed. Error and computation responses use `Cache-Control: no-store` and have no ETag. Health has no ETag. The HTTP adapter adds Content-Length and closes the connection.

The ETag is deliberately a **dataset validator**, not a hash of every filtered representation. Cache validators must remain scoped to the exact URL and request filters. Use explicit `as_of` for offer/search pagination and conditional requests. Offer/search reads without `as_of` use `Cache-Control: no-store`, omit ETag and ignore conditional validators, because their default-current-date result can change across UTC midnight without changing the catalog version.

## Non-mutating recommendation query

`POST /pilot/v1/recommendations/query` requires `Content-Type: application/json`, with an optional content-type parameter, and a UTF-8 JSON object at most 64 KiB. Invalid JSON, duplicate JSON object keys, non-finite JSON constants, or invalid UTF-8 return 400 `MALFORMED_JSON`. An unsupported/missing content type returns 415 `UNSUPPORTED_MEDIA_TYPE`; an oversized body returns 413 `PAYLOAD_TOO_LARGE`.

The exact accepted shape is:

```json
{
  "request_id": "optional-bounded-client-id",
  "ingredient_ids": ["ingredient-id"],
  "quantity": {"value": "1.25", "unit": "kg"},
  "destination_country": "ZA",
  "currency": "ZAR",
  "as_of": "2026-12-04",
  "required_certifications": ["certification-id"],
  "max_lead_time_days": null
}
```

Required fields are `ingredient_ids`, `quantity`, `destination_country`, `currency`, `as_of`, and `required_certifications`. `request_id` and `max_lead_time_days` are optional; omitting the latter behaves like null. Other fields are rejected.

`ingredient_ids` is an array of 1–100 unique strings. Each identifier is 1–128 characters, excluding whitespace, slash, ASCII controls and DEL. `required_certifications` is an array of 0–25 unique identifiers with the same identifier rules. The optional client `request_id` uses the stricter header-safe ASCII pattern `^[A-Za-z0-9._:-]{1,128}$`. These IDs are references, not free-text ingredient names, trade SKUs or inferred certification claims. Unknown ingredient IDs appear in structured missing-evidence reasons; they are not invented or silently accepted as verified identities.

`quantity` contains exactly `value` and `unit`. `value` is a positive finite decimal string of at most 64 characters, matching `^(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$`; numeric JSON values, exponents, leading signs, leading zeroes, commas, NaN, infinity and zero are rejected. The unit is exactly `kg`; no implicit conversion is performed. `as_of` must be a real calendar date formatted exactly `YYYY-MM-DD`. Country is an uppercase ISO 3166-1 alpha-2 code from the explicit static `COUNTRIES` set, not merely any two letters. Currency is an uppercase ISO 4217 code from the explicit static `CURRENCIES` allowlist, excluding test/no-currency, precious-metal and selected fund codes. These static sets are validation references, not live registry or FX services. `max_lead_time_days` is null or a non-boolean integer from 0 through 36,500. Schema and field failures return 422 `VALIDATION_ERROR` with a bounded field name where applicable.

The approved current catalog has no verified ingredients, products, offers or certificates. A syntactically valid computation therefore returns 422 `INSUFFICIENT_EVIDENCE`, never a ranking or a procurement instruction. The reason list reports unknown and unverified ingredient identity, absent verified trade product mapping, absent verified current offers, absent current verified certificate records, and any missing required certification IDs. Generic ingredient identity is not a trade product, SKU or grade: the diagnostic gate maps `products[*].ingredient_ids` to an offer's `product_id`, and requires that offer to have `supplier_id` and `supply_route_id`. It does not accept the deprecated ingredient-direct offer shape.

Representative empty-catalog result, using fixture IDs and dataset version rather than claiming they exist in the real catalog:

```json
{
  "schema_version": "1.0.0",
  "dataset_version": "fixture-v1",
  "request_id": "optional-bounded-client-id",
  "errors": [{
    "code": "INSUFFICIENT_EVIDENCE",
    "message": "No recommendation can be produced by this read-only pilot.",
    "details": {
      "missing": [
        {"code": "UNKNOWN_INGREDIENT_ID", "ingredient_ids": ["ingredient-id"]},
        {"code": "NO_VERIFIED_INGREDIENTS", "message": "No verified ingredient identities with evidence are available."},
        {"code": "INGREDIENT_IDENTITY_UNVERIFIED", "ingredient_ids": ["ingredient-id"]},
        {"code": "NO_VERIFIED_TRADE_PRODUCT", "ingredient_id": "ingredient-id"},
        {"code": "NO_VERIFIED_CURRENT_OFFER", "ingredient_id": "ingredient-id"},
        {"code": "NO_VERIFIED_CURRENT_CERTIFICATES", "message": "Certificate coverage cannot be established."},
        {"code": "REQUIRED_CERTIFICATION_UNVERIFIED", "certification_id": "certification-id"}
      ],
      "as_of": "2026-12-04",
      "recommendation_generated": false,
      "procurement_advice": false,
      "clinical_advice": false
    }
  }]
}
```

If a synthetic fixture passes these preliminary evidence-presence checks, POST still returns **501 `RECOMMENDATION_ENGINE_NOT_IMPLEMENTED`**, with `missing: []` and the same false output/advice flags. This is not a successful recommendation. These checks do not establish price, quantity availability, identity authenticity, certificate scope, destination legality, currency compatibility, actual lead time, supply-route validity or clinical suitability. The quantity, destination, currency and lead time are validated but never optimized or represented as satisfied. A future solver would need separately reviewed evidence requirements and its own implementation. No such behavior is enabled here.

## Error vocabulary

The dispatcher standardizes 400 `BAD_REQUEST` or `MALFORMED_JSON`, 401 `UNAUTHORIZED`, 404 `NOT_FOUND`, 405 `METHOD_NOT_ALLOWED`, 409 `SNAPSHOT_MISMATCH`, 413 `PAYLOAD_TOO_LARGE`, 415 `UNSUPPORTED_MEDIA_TYPE`, 422 `VALIDATION_ERROR`, `INVALID_CURSOR` or `INSUFFICIENT_EVIDENCE`, 500 `INTERNAL_ERROR`, and the explicit 501 `RECOMMENDATION_ENGINE_NOT_IMPLEMENTED`. Each error has `code`, a non-sensitive `message`, and structured `details`. Unauthorized responses include `WWW-Authenticate: Bearer`; method errors include `Allow`. Raw protocol errors emitted before application dispatch use a sanitized JSON 400/413 envelope; HEAD responses follow HTTP semantics and have no response body.

## References

[1]: https://docs.python.org/3/library/http.server.html "Python HTTP server documentation and production warning"
[2]: https://docs.python.org/3/library/hmac.html "Python hmac compare_digest timing guidance"
