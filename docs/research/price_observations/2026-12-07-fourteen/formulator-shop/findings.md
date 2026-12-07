# The Formulator Shop — Tranexamic acid

Public numeric material prices were captured from the held product URL on **7 December 2026 at 04:55:03.241958 UTC**; the HTTP response completed at 04:55:06.203438 UTC. These are today's observed website displays, not supplier quotations or evidence of when the merchant last updated its prices. The frozen selected ID remains `baseline_numeric: false`; no baseline or repository file was changed.

The public page identifies INCI as Tranexamic acid and says its products are for cosmetic and personal-care formulations and external use. This supports cosmetic-input scope rather than supplement-only scope, but does not verify grade, efficacy, certificates or legal supplier identity. [1]

## Exact observed offers

The returned HTML's `data-product_variations` connects each current sale amount to `attribute_size` and a variation ID. All prices below are marked **Inc VAT**, with `is_in_stock: true` and `is_purchasable: true`. [1]

- **30g: USD 7.74**, variation **2548**, “In stock”.
- **50g: USD 11.61**, variation **2549**, “In stock”.
- **100g: USD 21.07**, variation **2550**, “In stock”.
- **250g: USD 49.45**, variation **11385**, “In stock”.
- **500g: USD 90.30**, variation **11386**, “In stock”.
- **1kg: USD 165.12**, variation **11387**, “Only 5 left in stock”.
- **3kg: USD 477.30**, variation **242015**, “Only 2 left in stock”.

USD is not inferred from a dollar sign: the same response contains `woocs_current_currency.name = USD`, an active currency-switcher entry `data-currency=USD`, and body class `currency-usd`. Default currency is separately NGN. The JSON-LD AggregateOffer says NGN 9,675.00–596,625.00 and also contains a sale-price specification of NGN 12.50 with no pack mapping. That latter field is inconsistent with the displayed offers and is **not accepted as another material offer**. No exchange-rate conversion or mapping of aggregate range endpoints to packs was needed. The response's exact displayed variant prices are the observations above. [1]

Each variation's `sku` is empty and the visible product SKU is “N/A”; JSON-LD labels `2064` as SKU while the HTML identifies `2064` as the parent product ID. Preserve this conflict: variation IDs are usable source locators, not confirmed merchant SKUs. The generic additional-information “Weight 50 g” is not applied to every offer; explicit size attributes determine the packs. No smallest pack, stock count or form quantity is treated as MOQ. [1]

## Identity and counting

The held listing attributes the product to The Formulator Shop at `theformulatorshop.com`, with historical validation and update dates of 2025-12-10 and source attribution `high_value_actives_research_dec_9_2025.md`. Those historical assertions were not relabeled as fresh verification. The terms call the operator “The Formulator Shop” and also use “Formulator Shop”; the source footer gives a Lagos location. These names were compared with all 35 frozen numeric-priced candidate names, with no matching merchant alias identified. [2]

Frozen CSV contains other “Formulator Sample Shop” and FSS product/category names. No evidence here establishes they are this merchant, and they were neither merged nor researched as extra candidates. Search results for Formulatorscounty, Formulatorshaven and The Formula Shop were not used as this merchant's evidence. The reviewed microbiome dossier concerns separate products and does not supply this candidate's commercial facts.

This packet is one candidate review, **not seven supplier increments**. No automatic gain from 35/975 to any revised number is asserted. Merchant distinctness still requires review; legal-supplier identity is not verified.

## Remaining field and access constraint

The next missing field is an **authoritative merchant SKU or grade identifier linked to these variants**, followed by reconciliation of the inconsistent NGN sale-price specification if machine-readable offers are to be imported. MOQ, delivery and destination terms were not established, and no quote was requested.

Robots.txt allowed the product path and disallowed administrative/upload and add-to-cart paths. After the product capture, the terms page was read at approximately 04:55:16 UTC and its Section 12 prohibited spidering, crawling or scraping; Section 21 restricted reproduction. **All further merchant requests stopped at that point**. No API feed, currency-switching action, browser, login, contact, form, cart or purchase was used. A minimal factual source extract is retained rather than a redistributed full-page snapshot. [2] [3]

## References

[1]: https://theformulatorshop.com/product/tranexamic-acid/ "The Formulator Shop Tranexamic acid product page, observed 7 December 2026 at 04:55:03 UTC"
[2]: https://theformulatorshop.com/terms-conditions/ "The Formulator Shop terms, observed 7 December 2026 at approximately 04:55:16 UTC"
[3]: https://theformulatorshop.com/robots.txt "The Formulator Shop robots policy, observed 7 December 2026 at approximately 04:54:51 UTC"
