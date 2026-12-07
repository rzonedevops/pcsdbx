# Returned public-source excerpts

These are limited excerpts from successful stateless fetch returns, not a full site snapshot. Observation times are the UTC equivalents of the tool-result timestamps on 7 December 2026. No historical source has been relabeled as a fresh observation.

## Exact held URL

URL: https://pureingredients.us/product/bifida-ferment-filtrate-powder/
Observed at UTC: 2026-12-07T04:54:56Z
Fetch status: success. The tool reported the requested URL; it did not expose an HTTP redirect chain. Returned text links its review/canonical-looking product path to https://pureingredients.us/product/bifida-ferment-filtrate/ . That second product path was not separately requested.

Relevant returned text:

> Bifida Ferment Filtrate – Skin Barrier Support & Soothing Ferment Active

> $ 44.95 – $ 184.95 Price range: $44.95 through $184.95

> Bifida Ferment Filtrate Liquid: ferment-derived skin-conditioning raw material, supplied as a raw material for cosmetic formulators.

> Form: Clear to amber liquid or concentrated ferment preparation depending on grade

> Size: 10 g, 20 g, 50 g, 100 g

> SKU: PI-RM-0030

> Supplied in a sealed container appropriate to the liquid grade.

> Estimated Delivery: 10–15 Business Days

> For cosmetic formulation use only. Not for direct application to skin.

Assessment: displayed range has no observed size mapping; explicit currency absent; stock absent. The current liquid attribution conflicts with the held powder listing. No efficacy or document claim was verified.

## Merchant homepage

URL: https://pureingredients.us/
Observed at UTC: 2026-12-07T04:54:53Z
Fetch status: success.

> PURE INGREDIENTS, cosmetic and personal care raw materials for formulators, laboratories, indie brands and small-batch manufacturers. Small pack sizes, shipped to the United States and Canada.

The homepage also called the target “Bifida Ferment Filtrate Liquid.” Destination geography does not establish the currency.

## Terms

URL: https://pureingredients.us/terms-of-service/
Observed at UTC: 2026-12-07T04:55:03Z
Fetch status: success.

> This website is operated by Pure Ingredients US.

> Prohibited activities include but are not limited to unauthorized data collection, transmission of malware, and harassment.

Section 2 also restricted reproducing, copying or exploiting the service without written permission. Further automated collection stopped after reading these terms; the proposed HTML/variant inspection was not performed.

## Robots policy

URL: https://pureingredients.us/robots.txt
Observed at UTC: 2026-12-07T04:54:47Z
Fetch status: success.

Policy excerpt:

```text
User-agent: *
Disallow: /*?add-to-cart=
Disallow: /*?*add-to-cart=
Disallow: /wp-admin/
Disallow: /cart/
Disallow: /checkout/
Disallow: /my-account/
Disallow: /wc-api/
Disallow: /wc-stripe/
Disallow: /*?wc-ajax=
Disallow: /*&wc-ajax=
Disallow: /?s=
Disallow: /*?orderby=
Disallow: /*?filter_
```

No excluded route was requested.

## Discovery only

Search query: `Pure Ingredients bifida ferment filtrate powder pureingredients.us price`
Search returned at UTC: 2026-12-07T04:54:45Z
Search results pointed to the current product path without “powder” and to the merchant homepage. Snippets were used only to locate primary pages, not as verified pricing evidence. No second search was used.

## Local frozen evidence

Read on 7 December 2026:

- `/home/ubuntu/pcsdbx-current/listings/Raw_Materials/Postbiotics/pure_ingredients_postbiotics.json`: company Pure Ingredients; category Raw_Materials/Postbiotics; powder specialization and notes; last_validated 2025-12-10.
- `/home/ubuntu/pcsdbx-current/data/reviews/2026-12-05-capture-efficiency/candidate_pricing_overlap.csv`: selected ID supplier_d5718726d795a0b83ea3eddf6d8a7a7cd22fc0b6c3a47b73752bb7f8b1450a0b has has_numeric_price_indication=False. The 35 true-row candidate names were read for alias comparison; neither Pure Ingredients nor Pure Ingredients US matches one.
- `/home/ubuntu/pcsdbx-current/docs/research/research_microbiome_pilot_2026-12-04.md`: read as required context; its Solabia/BASF/Greentech product assertions do not validate this Pure Ingredients product or its price.

No input file was modified.
