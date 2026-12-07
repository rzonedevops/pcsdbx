# Pure Ingredients — held powder not commercially verified

**Result: product_scope_blocked.** The exact held URL returned a page for “Bifida Ferment Filtrate – Skin Barrier Support & Soothing Ferment Active” at **2026-12-07T04:54:56Z**. Its introduction calls the material “Bifida Ferment Filtrate Liquid,” and its physical-form description says clear-to-amber liquid or concentrated ferment preparation depending on grade. It therefore does not validate the held **Bifida ferment filtrate powder**. The held listing's powder attribution is preserved as a conflict, not silently replaced. The current page explicitly describes a cosmetic-formulation raw material, not a dietary supplement. [1]

The page displayed **$44.95–$184.95**, parent SKU **PI-RM-0030**, and separate size options **10 g, 20 g, 50 g and 100 g**. No exact price-to-pack mapping was observed. The dollar symbol alone does not establish USD, so currency remains **unknown**. This is a rejected/unallocated range, not a verified powder offer or a set of four pack prices. No stock state was stated in the returned product text. An estimated 10–15-business-day delivery statement is not proof of stock. The smallest listed option is not an established MOQ. [1]

**Next missing field:** confirmation of a purchasable powder grade/SKU under the held attribution. If that is established, the remaining commercial fields are an exact price for that pack/variant, explicit currency, and stock state. No quote was requested, and no efficacy or certificate validation was performed.

## Frozen identity and counting

The selected frozen row is `supplier_d5718726d795a0b83ea3eddf6d8a7a7cd22fc0b6c3a47b73752bb7f8b1450a0b`, “Pure Ingredients,” `Raw_Materials/Postbiotics`, with `has_numeric_price_indication=False`; all its other frozen pricing flags are also false. The source listing is `listings/Raw_Materials/Postbiotics/pure_ingredients_postbiotics.json`, last validated in that file as 2025-12-10. This historical date is not presented as today's check.

The homepage identifies “Pure Ingredients”; the terms identify the operator as “Pure Ingredients US.” These are treated as merchant-name variants of this one candidate, not two increments. Neither name matches any of the **35** frozen numeric-priced candidate names reviewed in `candidate_pricing_overlap.csv`; in particular, “Simply Ingredients” is a different frozen name and was not assumed to be an alias. This name comparison is not legal-supplier verification. [2] [3]

**No gain is claimed.** The frozen baseline remains **35/975**, and `baseline_numeric` remains **false** for this ID. Four pack options, a renamed page, or a product/category copy cannot create additional supplier increments. The requested fourteen is an arithmetic target, not evidence that this candidate qualifies.

## Access limitation

One targeted search was used and three relevant merchant pages were opened, plus robots.txt. The robots policy did not disallow the public product path but disallowed transactional and several query routes. No browser, account, form submission, cart action, contact or purchase was used. Generic “Product has been added to your cart” text appeared in the page extraction; it was not an action performed by this investigation. [4]

The terms, observed at **2026-12-07T04:55:03Z**, prohibit unauthorized data collection and restrict copying/exploitation of the service. Further automated HTML/feed retrieval was stopped after this observation; no variant endpoint was queried and no restriction was bypassed. Only limited evidentiary excerpts are retained, rather than a full merchant-site mirror. [3]

## References

[1]: https://pureingredients.us/product/bifida-ferment-filtrate-powder/ "Exact held product URL, returned current liquid-grade product text, observed 7 December 2026 at 04:54:56 UTC"
[2]: https://pureingredients.us/ "Pure Ingredients merchant homepage, observed 7 December 2026 at 04:54:53 UTC"
[3]: https://pureingredients.us/terms-of-service/ "Pure Ingredients US terms and access restriction, observed 7 December 2026 at 04:55:03 UTC"
[4]: https://pureingredients.us/robots.txt "Pure Ingredients robots policy, observed 7 December 2026 at 04:54:47 UTC"
