# BlueChip relaunch: run sheet

Made Dec 31, 2026, while the store was closed (HTTP 402). Do the steps in order. Stop at any step that fails and log it in `LOG.md`.

| # | Step | Who | How | Done when |
|---|---|---|---|---|
| 1 | Pay the Shopify bill | Bekir | Shopify admin, Settings, Billing | `node social/godsquad/store/relaunch.mjs check` prints OPEN |
| 2 | Connect BlueChip's Shopify as a SECOND connector | Bekir | claude.ai, Settings, Connectors | `shop { myshopifyDomain }` answers `bluechipfinancial.myshopify.com` |
| 3 | Compare the store with our snapshot | Claude | `relaunch.mjs check`, then run the output of `relaunch.mjs query` and save the answer to a file | No MISSING, VARIANT GONE or PRICE line, or each one explained |
| 4 | Add the 23 pictures | Claude | `relaunch.mjs plan <file.json>` prints one mutation; run it; run the query and plan again | Plan prints "All pictures are already up" |
| 5 | Clear the flags | Claude | Same `plan` output: shirts not on Printful, files marked as shipped, price changes | Plan prints "No flags" |
| 6 | Prove a buyer gets the file | Claude | Check out Stock Pitch Lite, which is free, and open the file it sends | The Excel file opens |
| 7 | Test shirt order | Claude, ONLY after Bekir says yes | It costs money: one real shirt plus shipping | The order shows up in Printful by itself |
| 8 | Bring the store links back on mnaprep.com | Claude | On `staging`: `python3 tools/shop_build.py`, then `python3 tools/llms_build.py`, test, push. Ships with the next batch | /shop/ shows the products |
| 9 | Wake the two store tasks | Claude | Turn on `trig_017ySUR35ELc8M5BkkK4nDWK` and `trig_01VxSNQ8dECRLFrQ6LiKUGKg` | Both show enabled |

## Rules
- Never switch the current Shopify connection. It belongs to DueBack, and a switch cuts DueBack off. `plan` refuses any store that is not BlueChip.
- The pictures load from `main` on GitHub, so this branch must be merged before step 4.
- Do not send traffic (posts, links, ads) until step 6 passes. The covers promise an instant download, and nobody has checked that yet.

## Checked Dec 31, 2026
- Pictures: the old 23 were wrong. Four Excel products and the mixed bundle said "Printable PDF", and the Internship Kit left out its PDF. All 23 were made again from the live listings (`assets/gallery/_cards.cjs`).
- Shirts: all 193 sizes and colors of the 4 listed tees carry Printful-style SKUs. Each one matches Printful's public catalog on size and color, and is in stock in the US. So they look linked already. Step 5 proves it.
- Three older slogan tees (Not A Loss, Lost Money, Unpaid) are gone from the public list. Look for them in admin after step 2.
- Finance Bro sells at one price for every size, while the blank costs more in big sizes. Check the 5XL margin after shipping before any ad.
