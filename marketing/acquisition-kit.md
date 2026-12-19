# Nevisan customer-acquisition kit

Ready-to-use copy for the channels Nevisan already runs. Every link, price and
template here exists in the repo as of December 2026; re-check prices before
posting anything.

Facts used throughout:

- 50g pouch, MRP ₹499. Any 3 pouches ₹1,399. Free shipping on direct orders.
- Order: https://nevisan.in/checkout/ · WhatsApp +91 98642 45687
- Amazon and Flipkart store links are on every product page.
- No medical claims. Ingredient research lives on the product pages, not in ads.

## What already exists (do not rebuild)

| Asset | Where | Status |
|---|---|---|
| Email capture with ₹100 welcome credit | site popup → `capture-email` function | live |
| WhatsApp CRM, 8 approved templates | `wacrm/templates.json` | approved |
| 13 WhatsApp automations (menu, 3-pack, reorder, winback) | `wacrm/automations.json` | configured |
| Referral template ("Share ₹100, Get ₹100") | `wacrm/templates.json` → `referral_invite` | approved, no share flow yet |
| Google Business Profile | maps cid 18279221689810477164 | listed |
| Amazon + Flipkart storefronts | linked from every product page | live |

## Assets in this folder

| File | Use |
|---|---|
| `qr/*.png`, `qr/*.svg` | Print or digital QR codes: collection, checkout, quiz, compare, journal, bulk, WhatsApp chat, reviews |
| `print/counter-card.pdf` | Package insert / counter card: "Ten teas. One ritual." + shop QR |
| `print/review-card.pdf` | Package insert: review request + review-wall QR |
| `print/referral-card.pdf` | Package insert: "Give ₹100, Get ₹100" + WhatsApp QR |

Rebuild with `node scripts/build_share_qr.js` and `python scripts/build_share_assets.py`;
check them with `python scripts/verify_share_qr.py` and `python scripts/verify_share_assets.py`.
The QR PNGs are verified to decode to their exact URLs.

## 1. Instagram captions (with reels already on the profile)

Reels exist on the homepage (`instagram.com/reel/...`). Caption bank:

1. **Blue Flower reveal** - "Butterfly pea flowers make the cup blue; a squeeze of lemon turns it purple. Whole-leaf Assam green tea, 50g, ₹499. Order at nevisan.in or WhatsApp +91 98642 45687. #WholeLeafTea #ButterflyPeaTea #AssamTea"
2. **Three steeps** - "A good whole leaf gives you more than one cup: steep it again and again. Same 2g, up to 3 rounds. 50g pouch, ₹499. nevisan.in #LooseLeafTea #GreenTeaIndia"
3. **Cold brew** - "4g in 500ml cold water, 6-8 hours in the fridge. Clean, sweet iced tea with no bitterness. Try it with Blue Flower, Spearmint or Lemongrass. nevisan.in"
4. **The fresh cup** - "85-90°C water, 2 minutes. That is the whole secret to green tea that is not bitter. Our brew guide is free at nevisan.in/how-to-brew/"
5. **Gift idea** - "Ten flavours, one ritual. A 50g pouch makes an easy ₹499 gift. Any 3 for ₹1,399. WhatsApp +91 98642 45687 to build a box."

Hashtags (pick 5-8): #NevisanTea #WholeLeafTea #AssamTea #GreenTeaIndia #LooseLeafTea #TeaRitual #ButterflyPeaTea #GABA #SpearmintTea #TeaIndia

## 2. Google Business Profile posts (weekly)

- **Product post**: "New to Nevisan? Ten whole-leaf Assam teas at ₹499 per 50g. Free shipping. Order at nevisan.in"
- **Offer post**: "Any 3 pouches for ₹1,399. Build your box at nevisan.in/#collection or on WhatsApp +91 98642 45687."
- **Update post**: "The Nevisan brew guide is free: water at 85-90°C, 2 minutes, 2g per cup. Read it at nevisan.in/how-to-brew/"
- **Photo post**: upload a lifestyle photo with "Whole-leaf tea from Golaghat, Assam. Packed in Guwahati."

Ask every happy customer for a Google review; the profile is at maps cid 18279221689810477164.

## 3. WhatsApp messages (use existing approved templates first)

Every free-form message must start a conversation the customer opened, or use an
approved template. Existing templates in `wacrm/templates.json`:

- `brew_guide` after an order: already sent by the "Brew Guide (Post-Order)" automation.
- `referral_invite`: "Share ₹100, Get ₹100. Your link: {{1}} ... Total earned so far: ₹{{2}}"
- `cross_sell`, `reorder_nudge`, `winback_30`, `festival_offer`.

Suggested fill for `referral_invite` (the link: generate a wa.me link with the
referrer's code encoded, e.g. `https://wa.me/919864245687?text=Hi%20Nevisan%2C%20I%27d%20like%20to%20order%20using%20REFERRAL%20{{CODE}}`):

> Hi {{name}}! Enjoying your Nevisan? Share ₹100, Get ₹100: your friend gets ₹100 off their first order, and you get ₹100 credit when they order. Your link: {{link}} · Credit so far: ₹{{total}}

## 4. Referral mechanics (proposed, matches the approved template)

1. Customer asks on WhatsApp for their share link (or you send it after an order).
2. Link is `wa.me/919864245687` with a prefilled text containing their referral code
   (`REF{{first letters of name}}{{number}}`).
3. Friend orders; you tag the contact `referred-by-{{code}}` in the CRM.
4. Both get ₹100 credit on the next order. Log each pair in a sheet to keep it honest.

## 5. Amazon / Flipkart listing hooks

- Title/description template: "Nevisan [Tea name] - Whole-Leaf Assam Green Tea - 50g Loose Leaf - ₹499"
- Use the A+ content images already in `teas/` (lifestyle + packaging).
- Amazon Posts: reuse the Instagram captions above.

## 6. Review-collection script (after delivery)

> Namaste {{name}}! Your Nevisan parcel should have arrived. How was your first cup? Reply with a photo and we will feature it. If you loved it, a short review helps other drinkers find us: {{review link}}

Review wall: https://nevisan.in/reviews/ · Google: maps cid 18279221689810477164

## 7. Weekly cadence (30 minutes)

| Day | Action |
|---|---|
| Mon | Post the Google Business update |
| Tue | Publish 1 Reel from the caption bank |
| Thu | Send the post-delivery review message to the week's orders |
| Fri | Post 1 Reel + 1 Amazon Post |
| Sun | Check new WhatsApp contacts; send referral link to customers with 2+ orders |
