# Xclusive Organics — public number found; pack mapping unresolved

The held product URL returned “Pure Saccharomyces/Rice Ferment Filtrate (SRF), Bulk | Cosmetic Raw Material” with **$125.00 USD** at **2026-12-07T04:54:52Z**. USD is explicit text, not an inference from a dollar sign or address. The page describes a cosmetic raw material and lists serum, lotion, mask and ampoule applications, rather than a supplement-only product. This is a current public numeric observation, not a quotation or confirmed purchasable offer. [1]

The page lists **1kg/bag and 15kg/barrel**, but the returned extraction does not connect USD 125.00 to either pack or supply a SKU/variant. Therefore the priced pack and SKU remain null; **USD 125/kg is not established**. Stock wording is “Sale Sold out”; the extraction does not resolve a specific variant's inventory. Conditional dispatch language is not proof of stock. No MOQ is established, and no shipping, duty or service amount is treated as material price. The exact next missing field is the purchasable SKU/variant and corresponding pack attached to USD 125.00, followed by unambiguous variant availability. [1]

## Identity and frozen overlap

The raw held listing attributes the product to **Xclusive Organics**, calls it **DropCare® SRF**, and records **United States**. The same held URL now uses the merchant styling **XCLUSIV ORGANICS**, the trademark **XCLUSIV ORGANICS SRF**, and a **Toronto, Canada** footer address. It gives the fuller INCI “SACCHAROMYCES/RICE FERMENT FILTRATE, WATER, TREHALOSE, XANTHAN.” Preserve these differences; the unchanged URL and matching ferment description support continuity of the source, not proof that the legacy DropCare-branded grade is identical or that the footer establishes a legal supplier. No efficacy or certificate claim was verified. [1] [4]

The frozen CSV selected row `supplier_3bf6c19c967e30fafe4acbc3846084f387b4dc7ada549b73e4cf7cc18c1cce22` has `has_numeric_price_indication=False` and two listing files. It stays **false**. The CSV also contains `supplier_c5a4e1de9bca37bc1de4a0b95bbe25d0e703f8148191967577a2421be28782bb`, named “Xclusive Organics - DropCare® SRF Saccharomyces/Rice Ferment,” also numeric false. That is a probable merchant/product duplicate, not a second supplier increment. Xclusive Organics, XCLUSIV ORGANICS and DropCare were compared against all 35 frozen numeric-priced candidate names; no matching name or evident alias was found. This name-level result does not establish legal independence. [5]

The frozen **35/975** baseline is unchanged. Public number capture is separate from counting: the legacy-brand conflict, unmapped price/pack and unresolved stock mean no automatic gain toward 49/975. No repository file was edited. The supplied microbiome dossier was read; it contains no Xclusive-specific commercial verification and does not fill these gaps. [6]

## Access limitation

One targeted search and the primary page were checked, alongside robots and agent rules. Robots allows public product HTML. The subsequently returned agent rules require agent identification and Web Bot Auth for server-to-server access; this fetch interface did not expose those credentials. Further merchant access stopped rather than trying alternate feeds or workarounds. No browser, login, contact, form, cart or purchase was used, and no quote was requested. The successful returned primary text and relevant rules are retained in `source_snapshot.md`. [2] [3]

## References

[1]: https://www.xclusivorganics.com/products/dropcare%C2%AE-srf-saccharomyces-rice-ferment-filtrate "Merchant SRF product page, observed 7 December 2026 at 04:54:52 UTC"
[2]: https://www.xclusivorganics.com/robots.txt "Merchant robots rules, observed 7 December 2026 at 04:54:45 UTC"
[3]: https://www.xclusivorganics.com/agents.md "Merchant agent access rules, observed 7 December 2026 at 04:54:51 UTC"
[4]: /home/ubuntu/pcsdbx-current/listings/Raw_Materials/Probiotics_Ferments/xclusive_organics_dropcare.json "Held raw listing, historical validation dated 21 December 2025"
[5]: /home/ubuntu/pcsdbx-current/data/reviews/2026-12-05-capture-efficiency/candidate_pricing_overlap.csv "Frozen candidate pricing overlap CSV, selected numeric baseline remains false"
[6]: /home/ubuntu/pcsdbx-current/docs/research/research_microbiome_pilot_2026-12-04.md "Supplied microbiome pilot dossier, dated 4 December 2026"
