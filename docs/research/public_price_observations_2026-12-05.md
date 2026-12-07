# Public price observations for the next pricing pilot

Observed 5 December 2026. These are public storefront observations for two already-held supplier leads, not supplier-issued offers, certificate verification, approved product dossiers or destination-specific availability. They do not change the frozen PR #244 pricing-coverage numerator. No supplier contact, order, login or payment occurred.

## Lotioncrafter — Neossance Squalane

The primary product page identifies INCI Squalane and CAS 111-01-3, displays $8.45, and says it is sold by weight rather than volume. Its public product response associates seven prices with pack labels and seller SKUs. All seven variants and the product itself reported `available:false` when fetched. Displayed price does not establish current purchasability. The `weight` fields in that response differ from the pack labels and must not be treated as net ingredient quantity. [1] [2]

- 1.7 oz: $8.45; SKU NEOSQUAL-017.
- 3.5 oz: $13.45; SKU NEOSQUAL-035.
- 7 oz: $23.95; SKU NEOSQUAL-07.
- 14 oz: $44.95; SKU NEOSQUAL-14.
- 28 oz: $82.95; SKU NEOSQUAL-28.
- 7 lbs: $316.95; SKU NEOSQUAL-7.
- 15 kg: $1,196.00; SKU NEOSQUAL-15.

These are the supplier's displayed dollar prices; the product JSON alone does not establish settlement currency. Do not infer buyer-currency conversion from them. The exact 15 kg pack yields a displayed pack-price arithmetic equivalent of $79.7333/kg, calculated as 1196/15, but **not a current comparable or landed-cost offer**. Confirm currency, seller authorization, current manufacturer identity, stock, quote validity, tax/freight, destination and certificates before promotion. Product-page legacy manufacturer text and the linked SDS naming should be reconciled against the current dossier, not guessed from trade-name history. [1] [2]

The legacy PCSDBX notes give a generic $55–85/kg band and `status:active`. These assertions must not override the newly observed false storefront availability. Preserve the legacy bytes and record the new observation separately. [3]

## Sophix Natural — Alpha Arbutin Powder 99%

The primary product page displayed a dollar range of $2.14–$446.12 and explicitly NGN ₦2,880–₦600,000. Pack choices include 10 g, 25 g, 50 g, 100 g, 250 g, 500 g, 1 kg, 3 kg and 5 kg. The extracted page does not map each option to an exact price, so the range is not a per-kg quotation or volume-discount schedule. It gives INCI Alpha-Arbutin, CAS 84380-01-8, cosmetic-grade/99% claims and says COA/MSDS access requires purchase/login; no underlying certificate or dossier was obtained. Do not adopt manufacturer marketing or use-range claims as a reviewed safety conclusion. [4]

The current displayed range differs from the legacy $2.50–$529.29 note. Currency selection/conversion, pack prices, stock, expiry, destination shipping, exact composition and seller/manufacturer identity remain qualification questions. [4] [5]

## Next evidence request

First resolve size–price–currency–stock mappings for these public-price leads, retaining URL, observed date, SKU and availability. Then obtain dated supplier-issued terms for a fixed destination and exact product/grade. Keep private quotes in approved private storage. These two leads are a low-friction pricing-discovery workstream alongside the BioEcolia/POSTBIOLIFT/BIOTILYS technical-dossier cohort; they are not certified substitutes for that cohort.

## References

[1]: https://lotioncrafter.com/products/neossance-squalane "Lotioncrafter Neossance Squalane primary product page observed 5 December 2026"
[2]: https://lotioncrafter.com/products/neossance-squalane.js "Lotioncrafter public variant data with pack labels prices SKUs and false availability"
[3]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/listings/Raw_Materials/Squalane/lotion_crafter_squalane.json "Frozen PCSDBX Lotion Crafter squalane discovery notes"
[4]: https://sophixnatural.com/product/alpha-arbutin-powder-99/ "Sophix Natural primary Alpha Arbutin product page and displayed currencies"
[5]: https://github.com/rzonedevops/pcsdbx/blob/468f62c0a68185f32963a117788ec6777f13a643/listings/Raw_Materials/Alpha_Arbutin/sophix_natural_alpha_arbutin.json "Frozen PCSDBX Sophix Natural alpha arbutin discovery notes"
