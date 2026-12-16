# Nevisan WhatsApp Automation Flows

**Platform:** WhatsApp Business API (Gupshup / Interakt / Direct)
**Integration:** `cart-bridge.js` → WhatsApp → Order → Post-purchase flows
**Goal:** Convert Amazon buyers → WhatsApp contacts → Repeat customers → Referrers

---

## Template Library (Pre-Approved)

### Transactional (No Opt-in Required)
| Template Name | Category | Language | Variables | Use Case |
|---------------|----------|----------|-----------|----------|
| `order_confirmed` | TRANSACTIONAL | en_IN, hi_IN | {{1}} Order ID, {{2}} Items, {{3}} Total, {{4}} ETA | Post-payment (Amazon + WhatsApp) |
| `shipping_update` | TRANSACTIONAL | en_IN, hi_IN | {{1}} Order ID, {{2}} Courier, {{3}} Tracking, {{4}} ETA | Dispatch + delivery |
| `delivery_confirmed` | TRANSACTIONAL | en_IN, hi_IN | {{1}} Order ID, {{2}} Items | Delivered — triggers Day 0 flow |

### Marketing (Opt-in Required)
| Template Name | Category | Language | Variables | Use Case |
|---------------|----------|----------|-----------|----------|
| `brew_guide` | MARKETING | en_IN, hi_IN | {{1}} Flavour, {{2}} Brew URL | Day 0 post-delivery |
| `reorder_nudge` | MARKETING | en_IN, hi_IN | {{1}} Flavour, {{2}} Reorder URL, {{3}} Discount | Day 7, 30, 90 |
| `cross_sell` | MARKETING | en_IN, hi_IN | {{1}} Current Flavour, {{2}} Suggested Flavour, {{3}} Reason, {{4}} URL | Day 14 |
| `winback_30` | MARKETING | en_IN, hi_IN | {{1}} Name, {{2}} Discount URL | 30 days no order |
| `winback_90` | MARKETING | en_IN, hi_IN | {{1}} Name, {{2}} New Flavour, {{3}} URL | 90 days no order |
| `birthday_gift` | MARKETING | en_IN, hi_IN | {{1}} Name, {{2}} Gift URL | Birthday (if known) |
| `referral_invite` | MARKETING | en_IN, hi_IN | {{1}} Name, {{2}} Referral Link, {{3}} Credit Amount | Post-purchase + monthly |
| `subscription_renewal` | MARKETING | en_IN, hi_IN | {{1}} Box Contents, {{2}} Manage URL | 3 days before charge |
| `festival_offer` | MARKETING | en_IN, hi_IN | {{1}} Offer Details, {{2}} URL | Diwali, New Year, etc. |

---

## Flow 1: First Order Experience (5 Messages over 21 Days)

### Trigger: `delivery_confirmed` webhook → Flow Start

| Day | Template | Content (EN) | Content (HI) | Goal |
|-----|----------|--------------|--------------|------|
| **0** (Delivery) | `brew_guide` | "Your {{flavour}} is delivered! ☕\n\nQuick brew: 2g leaves, 90°C water, 2 min steep. Full guide: {{url}}\n\nFirst sip photo? Reply with pic → ₹50 credit on next order." | "आपका {{flavour}} पहुँच गया! ☕\n\nझटपट ब्रू: 2g पत्ती, 90°C पानी, 2 मिनट। पूरी गाइड: {{url}}\n\nपहली चुस्की की फोटो भेजें → अगले ऑर्डर पर ₹50 क्रेडिट।" | Reduce brew anxiety; UGC seed |
| **3** | Custom (Session) | "How was the first cup? Reply 1–5:\n1️⃣ Loved it\n2️⃣ Good\n3️⃣ Okay\n4️⃣ Not for me\n5️⃣ Issues (we'll fix)" | "पहली चाय कैसी लगी? 1–5 में जवाब दें:\n1️⃣ बहुत पसंद\n2️⃣ अच्छी\n3️⃣ ठीक\n4️⃣ पसंद नहीं\n5️⃣ प्रॉब्लम (हम ठीक करेंगे)" | NPS + segment for win-back |
| **7** | `reorder_nudge` | "Running low on {{flavour}}? 📦\n\nReorder in 1 tap: {{url}}\n\nWant variety? Build a 3-pack (pick any 3) for ₹1,399 → {{bundle_url}}" | "{{flavour}} खत्म हो रहा? 📦\n\nएक टैप में रीऑर्डर: {{url}}\n\nवैरायटी चाहिए? 3-पैक (कोई भी 3) ₹1,399 में → {{bundle_url}}" | Reorder convenience + bundle intro |
| **14** | `cross_sell` | "Loved {{current}}? Try {{suggested}} next — {{reason}}.\n\nExample: Blue Flower (visual) → GABA (calm). Ginger (digestion) → Tulsi (adaptogen).\n\nShop: {{url}} | {{current}} पसंद आया? अगली बार {{suggested}} ट्राई करें — {{reason}}।\n\nउदाहरण: ब्लू फ्लावर (दृश्य) → GABA (शांति)। अदरक (पाचन) → तुलसी (एडाप्टोजेन)।\n\nखरीदें: {{url}}" | Cross-sell logic + education |
| **21** | `referral_invite` | "Enjoying Nevisan? Share ₹100, Get ₹100 🔁\n\nYour link: {{link}}\n\nFriend gets ₹100 off first order. You get ₹100 credit per friend. No limit." | "नेविसन पसंद आया? ₹100 शेयर करें, ₹100 पाएं 🔁\n\nआपका लिंक: {{link}}\n\nदोस्त को पहली खरीद पर ₹100 छूट। आपको प्रति दोस्त ₹100 क्रेडिट। कोई लिमिट नहीं।" | Referral activation |

### Branching Logic
- **Reply "1" or "2" (Day 3):** Tag `promoter` → Priority for referral invite + beta access
- **Reply "4" or "5" (Day 3):** Tag `detractor` → Human follow-up call + win-back flow
- **Reply "3" (Day 3):** Tag `passive` → Standard flow
- **Click reorder (Day 7):** Tag `reorder_ready` → Pause Day 14 cross-sell
- **Click bundle (Day 7):** Tag `bundler` → Bundle-focused future comms

---

## Flow 2: Subscription "Monthly Tea Club" (Ongoing)

### Trigger: Subscription created via WhatsApp

| Timing | Message | Content |
|--------|---------|---------|
| **T+0** | Welcome | "Welcome to Monthly Tea Club! 🎉\n\nThis month: {{flavour_1}}, {{flavour_2}}, {{flavour_3}}.\n\nShips {{date}}. Manage/pause: {{url}}\n\nPrivate subscriber group: {{group_link}} (brewing tips, vote next flavour)" |
| **T+3 days before ship** | Box Preview | "Your {{month}} box is packing! 📦\n\nInside: {{flavour_1}} ({{note_1}}), {{flavour_2}} ({{note_2}}), {{flavour_3}} ({{note_3}}).\n\nWant to swap? Reply 'SWAP' by tomorrow 6 PM." |
| **T+Ship Day** | Dispatch | "Box shipped! 🚚 Tracking: {{tracking}}\n\nBrew guides for all 3: {{url}}\n\nSubscribers get first taste of Reserve previews — check your pouch!" |
| **T+7 post-delivery** | Feedback | "How's the {{month}} box? Rate each:\n{{flavour_1}}: 1–5\n{{flavour_2}}: 1–5\n{{flavour_3}}: 1–5\n\nReply with three numbers (e.g., 5 4 5)" |
| **T+Monthly** | Renewal Reminder | "Next box charges {{date}} (₹1,350).\n\nThis month: {{preview_flavours}}.\n\nPause/skip: {{url}} | Cancel anytime, no questions." |

### Subscriber-Only Perks (Communicated via Group + Broadcast)
- Early access to Reserve tier (48h before public)
- Vote on next Reserve flavour (quarterly)
- Free 15g sachet of experimental blend (quarterly)
- Birthday: Free 50g pouch of choice
- Referral: Double credit (₹200/₹200) for subscribers

---

## Flow 3: Win-Back Sequences

### Segment: 30 Days No Order (All Buyers)
| Day | Message | Incentive |
|-----|---------|-----------|
| 30 | "Miss your {{last_flavour}}? 😔\n\nHere's ₹100 off a 3-pack (any flavours): {{url}}\n\nValid 7 days. No code needed — auto-applied on WhatsApp." | ₹100 off 3-pack |
| 37 | "Still thinking? Your ₹100 expires in 3 days.\n\nQuick pick: {{top_3_recommendations}} → {{url}}" | Urgency |
| 45 | Final: "We'll pause promos for a bit. But the door's open.\n\nWhenever you're ready: {{url}}" | Soft close |

### Segment: 90 Days No Order (Churned)
| Day | Message | Incentive |
|-----|---------|-----------|
| 90 | "It's been a while. We've added {{new_flavour}} — {{hook}}.\n\nCome try? ₹150 off any 3-pack: {{url}}" | ₹150 off + novelty |
| 97 | "{{new_flavour}} is {{research_fact}}.\n\nYour ₹150 expires soon: {{url}}" | Education + urgency |
| 105 | "No pressure. Just good tea when you want it. {{url}}" | Brand warmth |

---

## Flow 4: Referral Mechanics

### Referral Link Structure
```
https://wa.me/91XXXXXXXXXX?text=Hi%20Nevisan%2C%20I%27d%20like%20to%20order%20using%20{{referrer_code}}%20referral
```

### Referrer Journey
| Trigger | Message | Action |
|---------|---------|--------|
| **First share** (Flow 1 Day 21) | "Your link: {{link}}\n\nShare on WhatsApp/IG/Email. Track referrals: {{dashboard_url}}" | Enable tracking |
| **Friend orders** (Webhook) | "🎉 {{friend_name}} ordered! ₹100 credit added to your account.\n\nBalance: ₹{{balance}}\n\nUse on next order: {{url}}" | Instant gratification |
| **Monthly summary** | "This month: {{referrals}} friends joined. ₹{{earned}} earned.\n\nTop referrer this month: {{leaderboard}}\n\nKeep sharing: {{link}}" | Gamification |
| **Milestone: 5 referrals** | "5 friends! 🏆 You've earned ₹500 + free 50g pouch of choice.\n\nClaim: {{url}}" | Tiered reward |

### Referee Journey (Friend Clicks Link)
| Step | Message | Action |
|------|---------|--------|
| **Click link** | Auto-opens WhatsApp with pre-filled: "Hi Nevisan, I'd like to order using {{referrer_code}} referral" | Zero friction |
| **Bot replies** | "Welcome! 🎁 You have ₹100 off your first order.\n\nBrowse all 10 flavours: {{catalog_url}}\n\nOr tell me your vibe: Energy / Calm / Digest / Indulge" | Personalized start |
| **Orders** | Auto-applies ₹100 discount → Confirms via `order_confirmed` template | Seamless |
| **Post-purchase** | Enters Flow 1 (First Order Experience) | Standard onboarding |

---

## Flow 5: Gifting ("Send a Sampler")

### Sender Flow
| Trigger | Message |
|---------|---------|
| **Initiate** (Menu: "Gift Tea") | "Send a 3-flavour sampler (3×15g) for ₹299 + handwritten note 🎁\n\n1. Pick 3 flavours (or 'Surprise Me')\n2. Recipient name & WhatsApp\n3. Your note (max 160 chars)\n4. Pay ₹299 → We handle rest" |
| **Confirm** | "Sampler for {{recipient}} with note: \"{{note}}\"\n\nFlavours: {{flavours}}\n\nTotal: ₹299. Confirm? [Yes / Edit]" |
| **Post-pay** | "Sent! 🎉 {{recipient}} gets WhatsApp message from Nevisan.\n\nYou get ₹100 credit (auto-applied next order).\n\nTrack: {{tracking_url}}" |

### Recipient Flow
| Trigger | Message |
|---------|---------|
| **Receive** | "🎁 {{sender_name}} sent you a Nevisan sampler!\n\n3 flavours: {{flavours}}\n\nNote: \"{{note}}\"\n\nClaim yours: [View Flavours] → [Confirm Address]" |
| **Claim** | Address collection → `order_confirmed` → Flow 1 (First Order) |
| **No claim (7 days)** | "Your sampler from {{sender_name}} expires in 3 days.\n\nClaim free: {{url}}" |
| **No claim (14 days)** | "Sampler returned to {{sender_name}} (₹299 refunded).\n\nWant to send another? {{url}}" |

---

## Flow 6: Festival / Seasonal Campaigns

### Diwali (Oct–Nov)
| Week | Message | Offer |
|------|---------|-------|
| Oct 1 | "Diwali gifting sorted. Curated boxes, handwritten notes, pan-India delivery." | Early bird: 10% off boxes |
| Oct 15 | "Corporate gifting: 50 boxes in 5 mins. GST invoice. Custom branding." | Bulk pricing |
| Oct 25 | "Last week for Diwali delivery. Order by Oct 28." | Urgency |
| Nov 1 | "Diwali boxes delivered! Share unboxing → ₹100 credit." | UGC |

### New Year (Dec–Jan)
| Week | Message | Offer |
|------|---------|-------|
| Dec 20 | "New Year, new ritual. Monthly Tea Club = 12 months of discovery." | Free bottle with 6-mo |
| Jan 1 | "Resolution: Better tea. Starter Kit (Blue Flower + GABA + Organic) ₹1,399." | Bundle |
| Jan 15 | "Dry January? Rum/Whiskey tea = flavour without alcohol." | Indulgent alt |

---

## Technical Implementation

### Webhook Events (Required)
```javascript
// cart-bridge.js → WhatsApp API
POST /webhook/whatsapp
{
  "event": "order_confirmed | shipped | delivered | subscription_created | referral_converted",
  "phone": "91XXXXXXXXXX",
  "data": { ... }
}
```

### User State Machine (Redis/DB)
```python
class WhatsAppUser:
    phone: str
    state: Enum[NEW, ACTIVE, SUBSCRIBER, CHURNED, REFERRER]
    tags: List[str]  # promoter, bundler, detractor, etc.
    last_order_date: datetime
    total_orders: int
    referral_code: str
    referral_balance: int
    subscription_id: Optional[str]
    preferences: Dict  # language, frequency, flavours
```

### Message Scheduler (Cron + Queue)
| Flow | Schedule | Queue |
|------|----------|-------|
| First Order | Event-driven (delivery webhook) | High priority |
| Subscription | Cron (daily 9 AM) + Event (ship) | Medium |
| Win-back | Cron (daily 10 AM) | Low |
| Referral | Event-driven (conversion webhook) | High |
| Gifting | Event-driven (sender pay + recipient claim) | Medium |
| Festival | Cron (scheduled dates) | Medium |

### Opt-Out Management
- **STOP** keyword → `marketing_opt_out = true` (retain transactional)
- **PAUSE** keyword → `pause_days = 30` (auto-resume)
- **FREQUENCY** keyword → Menu: Daily / Weekly / Monthly / Only offers
- **LANGUAGE** keyword → Toggle EN/HI

---

## Analytics Dashboard (Weekly)

| Metric | Target | Source |
|--------|--------|--------|
| **Opt-in Rate** (Amazon buyers → WhatsApp) | 60% → 80% | Webhook |
| **Flow 1 Completion** (Day 21) | 40% | State machine |
| **Reorder Rate** (Day 7 nudge) | 15% | UTM + Orders |
| **Bundle Attach** (Day 7) | 20% of reorders | Orders |
| **Cross-sell Rate** (Day 14) | 10% | UTM + Orders |
| **Referral Share Rate** | 15% of buyers | Referral links |
| **Referral Conversion** | 20% of shares | Webhook |
| **Win-back 30d Conversion** | 8% | Orders |
| **Win-back 90d Conversion** | 5% | Orders |
| **Subscription Retention** (Month 3) | 60% | Subscriptions |
| **Avg Messages/User/Month** | <8 (avoid spam) | Platform |

---

## Compliance Checklist (ASCI + TRAI + Meta)

- [ ] All marketing templates pre-approved by Meta
- [ ] Opt-in collected at: Website popup, Amazon insert, First order delivery
- [ ] Opt-out honored within 24h (STOP keyword + webhook)
- [ ] No promotional messages 9 PM – 9 AM (IST)
- [ ] Transactional templates: No marketing content
- [ ] Influencer/Referral disclosures: "Sponsored" / "Referral link" in UGC
- [ ] Data retention: 90 days post-opt-out, then purge
- [ ] Privacy policy linked in first marketing message

---

## Next Steps (Week 1–2)

1. [ ] **Select Provider:** Gupshup (₹0.15/msg) vs Interakt (₹0.20/msg + CRM) vs Direct (dev effort)
2. [ ] **Submit Templates:** 12 templates (2 transactional + 10 marketing) → 48h approval
3. [ ] **Build Webhooks:** `cart-bridge.js` → Provider API → State machine
4. [ ] **Test Flow 1:** End-to-end with 5 test numbers
5. [ ] **Launch:** Enable for all new WhatsApp orders (Week 3)

---

*Part of marketing-plan-nevisan.md §5, §6, §7 | Update flows monthly based on conversion data*