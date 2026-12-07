# Wholesale Supplies Plus — Ginseng Extract, Water Soluble

The held official URL returned a numeric material price of **19.33 for the selected 2 oz pack**, observed on 7 December 2026 at **04:54:43 UTC**. The title identifies Wholesale Supplies Plus as merchant and Crafter’s Choice as brand. Both regular and sale price read $19.33. **Currency remains unknown**: the returned extraction contains only “$,” not USD or another explicit currency code. No exact SKU or pack-specific stock state was exposed. [1]

This is presented as a cosmetic-formulation input, not supplement-only goods: the source specifies external use and incorporation into lotions, shampoos and soap. Its current stated INCI is Glycerin, Water, Panax Ginseng Root Extract, Sodium Benzoate and Potassium Sorbate. The held 2025 listing abbreviates this to “Glycerin, Water, Ginseng Extract”; that historical composition remains unchanged and must not be silently equated with the fuller source statement. No efficacy or certificate validation was attempted. [1] [2]

The page lists 0.5 oz, 1 lb and 7 lb options, but their total prices were not securely mapped in the returned text. Displayed unit rates were not used to derive other pack prices. “Special Order: 30 Day Lead Time” is not clearly bound to the selected 2 oz pack, so it does not establish that pack’s availability. Pack size is not asserted to be MOQ. [1]

## Frozen identity and counting

The selected ID is `supplier_844c79b1b3624bba1e2c79522b6fe28952a0b4a7dd3c8705a6549c0f0fee516b`; its frozen `has_numeric_price_indication` is **false**. It remains false. All 35 frozen numeric-priced candidate names were reviewed; neither Wholesale Supplies Plus nor Crafter’s Choice is an evident name match to those names. However, the CSV already contains another unpriced Wholesale Supplies Plus row, `supplier_9a0008ebe599448c85e99481b2430ca1a49a3880272459586312e52015a35243`, and an unpriced Crafters Choice row, `supplier_5307f09ed7532f6154087ac33c7bcedbe56f4fee3ad4966bd6b0169048e85fa4`. These are alias/duplicate-review cautions, not additional supplier increments or verified legal-entity relationships. The current product’s brand and merchant must not be counted separately. [3]

## Remaining fields and access limit

The next missing field is **explicit currency evidence for the 19.33 offer**, followed by exact purchasable SKU/variant ID and stock state for the 2 oz pack. A successful fresh extraction was followed by a plain raw request returning HTTP 429 at **04:54:54.630635 UTC**, with Retry-After 60; no retry or workaround was attempted. Robots.txt had returned Allow: / for the public product route at 04:54:42 UTC, with restrictions on account/cart/checkout routes. No restricted route was used. [1] [4] [5]

This is a captured public numeric price with unresolved currency and stock, not an automatic numerical gain. The frozen **35/975** baseline was not edited; the requested 14 is only the arithmetic gap to 49/975, not a preverified supplier list. No quote was requested, and no supplier was contacted.

## References

[1]: https://www.wholesalesuppliesplus.com/products/ginseng-extract-water-soluble.aspx "Official held product URL, returned extraction observed 7 December 2026 at 04:54:43 UTC; saved in source_excerpt.md"
[2]: /home/ubuntu/pcsdbx-current/listings/Raw_Materials/Adaptogens/wholesale_supplies_plus_ginseng.json "Held original listing dated 4 December 2025; historical assertions not refreshed in place"
[3]: /home/ubuntu/pcsdbx-current/data/reviews/2026-12-05-capture-efficiency/candidate_pricing_overlap.csv "Frozen candidate identity and numeric pricing flags; read-only comparison"
[4]: https://www.wholesalesuppliesplus.com/robots.txt "Merchant robots directives observed 7 December 2026 at 04:54:42 UTC"
[5]: /home/ubuntu/pcsdbx-14-candidates-2026-12-07/wsp/product_source_metadata.json "Plain public HTTP request metadata documenting 429 at 04:54:54.630635 UTC"
