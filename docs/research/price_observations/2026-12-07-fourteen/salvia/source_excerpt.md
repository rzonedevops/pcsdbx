# Shoprythm alpha-arbutin source excerpt

Source URL: https://www.shoprythm.com/products/alpha-arbutin-powder
Observed at UTC: 2026-12-07T04:54:48Z
Acquisition: core fetch, max_age_seconds=0; returned status success, untruncated extracted Markdown, 11,413 characters. This is an observation time, not a merchant publication or price-update date. The following are selected verbatim passages from the returned extraction, not independently validated product claims.

> # Alpha Arbutin Powder
>
> Available:
>
> Only 75 items in stock
>
> 75 items in stock
>
> In stock
>
> Out of stock
>
> Back in stock
>
> Rs.652.00
>
> MRP: MRP incl. of all taxes
>
> 58 % Rs.917.00
>
> Size
>
> 30g
>
> 1KG
>
> 2Kg
>
> 5Kg
>
> 10Kg
>
> 25Kg
>
> 50Kg

> MYOC Alpha Arbutin Powder is a fine, **water-soluble** alpha arbutin powder supplied as a cosmetic grade alpha arbutin powder **raw material for formulators** , **skincare brands** , and **DIY cosmetic makers** .

> This alpha arbutin powder is packed by Salvia Cosmeceuticals in New Delhi

The returned product-details table preserves explicit column alignment:

| Field | First pack column | Second pack column |
| --- | --- | --- |
| Product Name | Alpha Arbutin Powder | |
| Form | Fine Crystalline Powder | |
| Grade | Cosmetic Grade | |
| Appearance | White to Off-White Crystalline Powder | |
| Suitable For | Cosmetic Formulations | |
| Country of Origin | India | |
| Manufacturer / Packer / Importer : | Salvia Cosmeceuticals Private Limited | |
| Address | A-48, Third Floor, Rama Rd, Najafgarh Road Industrial Area, New Delhi 110015 | |
| Item Dimensions LxWxH (cm): | (12*3.5*19) | (20*5*29) |
| Net Quantity: | 30G | 1kg |
| MRP (Rs): | 1569 | 20860 |

> Q: Is this meant for direct application on skin?
>
> No, it is a cosmetic raw material and should be used only after proper formulation and dilution.

The returned breadcrumb linked “Alpha Arbutin Powder” to https://www.shoprythm.com/products/myoc-alpha-arbutin-powder while the requested/returned URL was https://www.shoprythm.com/products/alpha-arbutin-powder. This linked alternate slug was not opened.

## Interpretation limits

The product-details MRP figures are mapped explicitly to 30G and 1kg. The live-display 652.00 is not safely mapped to a selected size by this extraction. The nearby 917.00 and percentage are not promoted to a pack-linked material offer. “Rs” is preserved literally; no ISO currency code was observed. The extracted stock messages include mutually exclusive template states, so exact per-variant availability remains unknown. No variant ID or SKU was captured.

## Robots and later access blocker

Robots URL: https://www.shoprythm.com/robots.txt
Observed at UTC: 2026-12-07T04:54:44Z through core fetch.
Relevant returned directives: “User-agent: *”, “Allow: /”, and disallows for admin, account, cart, checkout, orders, recommendations and several filtered paths. No disallow for this product path or its .js feed was returned.

A subsequent stateless raw HTTP request to the product page returned HTTP 429 at 2026-12-07T04:55:00.300305+00:00. The separately attempted public product .js feed returned HTTP 429 at 2026-12-07T04:55:01.669861+00:00. Both responses contained “local_rate_limited” and Retry-After: 60. No retries, proxy changes, browser, login, contact, cart, form or purchase actions followed. Error-response snapshots and headers are saved in product_page.html, product_page_metadata.json, product_feed.json and product_feed_metadata.json; those bodies are blockers, not successful HTML/feed captures.
