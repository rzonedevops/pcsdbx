# Trulux — exact LIPLEX 22 public prices captured

The exact held product **LIPLEX 22**, base SKU **RMTR-000978-00**, has public pack-specific prices. A fresh stateless HTTP response from the primary product URL was received at **2026-12-07T04:55:09.434329Z**, HTTP 200, redirecting to `https://www.trulux.com/products/liplex-22`. These are material-pack prices, not the related-product carousel, service fees or shipping thresholds. The page places it in Ceramides & Lipids within raw materials. No other L22 product was substituted. [1]

The observed offers are **AUD 169.20 / 50 g** — `RMTR-000978-00-19`; **AUD 288.60 / 100 g** — `RMTR-000978-00-23`; **AUD 536.80 / 250 g** — `RMTR-000978-00-37`; **AUD 863.80 / 500 g** — `RMTR-000978-00-43`; and **AUD 1,389.90 / 1 kg** — `RMTR-000978-00-45`. Every variant's returned public HTML data explicitly identifies `unitPrice.currency` as `AUD`; currency is not inferred from the visible dollar sign. Every variant reports `availabilityDisplay: preorder` and “Available to order. Ships when the full order is ready.” This does **not** establish stock on hand or a delivery date. The visible quantity-field default of zero is not a stock quantity. [1]

The server's price evidence was evaluated at **2026-12-07T04:55:08.371Z** and marked valid until **04:56:38.371Z**. These are point-in-time observations, not a promised continuing quotation. The terms page, observed at **04:55:20.774670Z**, separately states that listed prices are AUD and include applicable Australian GST; it also says ex-works, excluding shipping/transport. Its separate manufacturing quotation section says GST excluded. That tax-basis distinction is retained rather than silently normalized. No checkout or destination-specific calculation was performed. [1] [2]

## Frozen record and attribution

The selected frozen ID is `supplier_61f306fea348f06eddd50c7febf5fff6472ff13bdd162090578658217a9b22be`. Its `has_numeric_price_indication` remains **false**. The frozen CSV contains 35 numeric-price candidates; neither it nor the held listing was edited. The held listing's “Premium,” “5–25 kg,” “3–4 weeks,” USA address and North America coverage are historical assertions, not confirmed current commercial terms. The current page footer instead identifies Trulux Pty Ltd and an Australian address. This conflict is preserved; no legal-entity verification was performed. [1]

The held name is confirmed exactly, but the initial extraction also described L22 only as a similar/equivalent product. Equivalence is not proof of the same manufacturer, trademark ownership or supply route. No Cargill/L22 attribution was transferred to this offer. The primary page currently leaves full INCI and technical documentation available on request; this investigation does not independently verify efficacy, patents or certificates. [1]

All 35 frozen priced candidate names were checked for merchant/brand overlap: no Trulux-named priced match was found. However, a separate **Trulux** row already exists as `supplier_94b573610293e9b8292b39941e304934d0dd8ee7c0265a90f406da79d5bdeb64` for Niacinamide and Prebiotics, also frozen numeric false. This product/category copy must not become a second supplier increment. The five variants are one merchant/product capture, not five additional candidates. No automatic gain toward 49/975 is asserted.

## Exact remaining commercial gap

Numeric price, currency, pack, variant SKU and preorder state are now captured. **Confirmed material MOQ/minimum pack count** is the next missing commercial field: returned variant data says it is not configured. Restock/dispatch date and numeric lead time are also missing. The 50 g offer is a displayed pack, not an established MOQ or a sample commitment. The held 5–25 kg MOQ and 3–4 week lead time must not be reused as fresh facts. No quote was requested. [1]

One targeted search and three relevant primary pages were inspected: product, terms and its search-returned category page. The category page was observed at **04:55:23.603536Z** and supplied only a “from” price, not independent pack or availability proof. [3] Robots allowed the product/terms/category paths and disallowed account/cart/checkout/search/API routes; none of those routes was accessed. Site terms restrict commercial copying/use; no further retrieval was made after noting this. Only compact factual source excerpts and response metadata are retained, rather than full site copies. The original product-response hash is in `source_excerpt.json`.

## References

[1]: https://www.trulux.com/products/liplex-22 "Trulux LIPLEX 22 primary product page, fresh HTTP observation 7 December 2026 at 04:55:09.434329 UTC"
[2]: https://www.trulux.com/terms-conditions "Trulux terms, observed 7 December 2026 at 04:55:20.774670 UTC; page effective date 1 January 2024"
[3]: https://www.trulux.com/collections/raw-materials/active-ingredients/by-type/ceramides-and-lipids "Trulux Ceramides and Lipids category page, observed 7 December 2026 at 04:55:23.603536 UTC"
