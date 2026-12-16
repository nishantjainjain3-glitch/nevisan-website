# Nevisan Amazon Ads Optimization Checklist

**Current State (Live, Verified 200 OK):**
- **Endpoint:** `https://advertising-api-eu.amazon.com`
- **Profile:** `1804721439283520` (India | A21TJRUUN4KGV | INR)
- **Client ID:** `amzn1.application-oa2-client.c0527990ba8340bc968fdf0af6f5b63b`
- **Total Daily Budget:** ₹600/day (₹18K/mo)
- **6 Active SP Exact Campaigns**

---

## Current Campaign Audit

| Campaign | Campaign ID | Daily Budget | Targeting | Status | Notes |
|----------|-------------|--------------|-----------|--------|-------|
| NEVISAN_SP_Spearmint_PCOS_Exact | 152074770763226 | ₹100 | Exact | Active | "spearmint tea pcos" - niche medical |
| NEVISAN_SP_BlueFlower_SkinHair_Exact | 16771028305196 | ₹100 | Exact | Active | "blue flower tea skin hair" - visual benefit |
| NEVISAN_SP_Ginger_Immunity_Exact | 192190744765315 | ₹100 | Exact | Active | "ginger tea immunity" - high intent |
| NEVISAN_SP_GABA_Oolong_Relax_Exact | 221733347011890 | ₹100 | Exact | Active | "gaba oolong relax" - functional |
| NEVISAN_SP_ClassicHerbal_Wellness_Exact | 90767635231021 | ₹100 | Exact | Active | "herbal tea wellness" - broad |
| Campaign - 23/7/2026 (Auto/Combos) | 250363507074364 | ₹100 | Auto | Active | Discovery + combo cross-sell |

**Issues Identified:**
1. **All Exact Match** — No Broad/Phrase for keyword harvesting
2. **No Sponsored Brands** — Missing brand halo + video
3. **No Sponsored Display** — No retargeting
4. **Single Keyword per Campaign** — Hard to optimize bids
5. **No Negative Keywords** — Wasted spend on irrelevant
6. **Auto Campaign Untuned** — Likely wasting budget on poor matches
7. **No Bid Rules** — Manual bid management at scale

---

## 90-Day Optimization Roadmap

### Phase 1: Foundation (Week 1–2)

#### 1.1 Keyword Harvesting Structure
```
Current: 6 campaigns × 1 keyword each
Target: 3-tier structure per SKU

TIER 1: Exact (High Intent) — Current campaigns, optimized
TIER 2: Phrase (Harvest) — "buy {{keyword}}", "{{keyword}} online", "best {{keyword}}"
TIER 3: Broad (Discover) — "{{category}}", "loose leaf {{category}}", "assam {{category}}"
```

#### 1.2 Campaign Restructure (Per SKU → 3 Campaigns)
| SKU | Exact Campaign | Phrase Campaign | Broad Campaign |
|-----|----------------|-----------------|----------------|
| Blue Flower | ✅ Exists | Create: "blue flower tea" phrase | Create: "butterfly pea tea" broad |
| Chamomile | ❌ | Create: "chamomile green tea" | Create: "chamomile tea" |
| GABA Oolong | ✅ Exists | Create: "gaba oolong tea" | Create: "gaba tea" |
| Ginger | ✅ Exists | Create: "ginger green tea" | Create: "ginger tea" |
| Lemongrass | ❌ | Create: "lemongrass tea" | Create: "lemongrass green tea" |
| Organic | ❌ | Create: "organic green tea" | Create: "organic tea" |
| Rum | ❌ | Create: "rum flavoured tea" | Create: "flavoured green tea" |
| Spearmint | ✅ Exists | Create: "spearmint tea" | Create: "mint tea" |
| Tulsi | ❌ | Create: "tulsi green tea" | Create: "tulsi tea" |
| Whiskey | ❌ | Create: "whiskey flavoured tea" | Create: "flavoured tea" |

**Budget Allocation (Per SKU, Daily):**
- Exact: ₹60 (high ROAS, protect)
- Phrase: ₹25 (harvest, optimize)
- Broad: ₹15 (discover, mine negatives)

**Total Daily:** 10 SKUs × ₹100 = ₹1,000/day (scale from ₹600)

#### 1.3 Negative Keyword List (Global + Per Campaign)
**Global Negatives (Apply to All):**
```
free, sample, trial, diy, homemade, recipe, how to make, 
tea bag, bags, sachet, instant, powder, premix, 
cheap, discount, sale, offer, coupon, promo,
wholesale, bulk, kg, kilogram, 1kg, 500g,
review, comparison, vs, versus, best, top 10,
side effects, danger, warning, banned, fake,
job, career, hiring, franchise, dealership
```

**Per-Campaign Negatives (Examples):**
- Blue Flower: `hair dye, fabric dye, food coloring, butterfly pea powder`
- GABA: `supplement, capsule, pill, powder, gaba supplement`
- Ginger: `ginger powder, ginger extract, ginger shot, ginger ale`
- Rum/Whiskey: `alcohol, liquor, bottle, abv, proof, cocktail`

#### 1.4 Bid Rules (Automate)
```json
{
  "rules": [
    {
      "name": "Exact - ROAS Target",
      "condition": "ROAS < 3.0 for 7 days",
      "action": "Decrease bid by 10%"
    },
    {
      "name": "Exact - ROAS Scale",
      "condition": "ROAS > 5.0 for 7 days & Impression Share < 50%",
      "action": "Increase bid by 15%"
    },
    {
      "name": "Phrase/Broad - Harvest",
      "condition": "Search term > 2 orders & not in Exact",
      "action": "Add as Exact keyword (bid = Phrase bid × 1.2)"
    },
    {
      "name": "Phrase/Broad - Negative",
      "condition": "Search term > 20 clicks & 0 orders",
      "action": "Add as Negative Exact"
    },
    {
      "name": "Budget Pace",
      "condition": "Daily spend < 80% budget by 6 PM",
      "action": "Increase bids 5% (Exact only)"
    }
  ]
}
```

---

### Phase 2: Expansion (Week 3–6)

#### 2.1 Sponsored Brands (Brand Halo)
| Campaign | Format | Creative | Budget | Targeting |
|----------|--------|----------|--------|-----------|
| SB_Video_Hero | Video | 15s hero (Blue Flower + GABA + Organic) | ₹200/day | Brand + Category |
| SB_Product_Collection | Product Collection | 3 hero SKUs + "Shop All 10" | ₹150/day | Brand + Competitors |
| SB_Store_Spotlight | Store Spotlight | Brand Store homepage | ₹100/day | Brand Defense |

**Video Specs (for SB Video):**
- 15-30s, 16:9, ≤500MB
- First 3s: Pouch + pour + colour change (Blue Flower)
- No CTAs, no pricing, logo only
- Captions burned in (EN + HI)

#### 2.2 Sponsored Display (Retargeting)
| Audience | Creative | Budget | Bid Strategy |
|----------|----------|--------|--------------|
| **Views 14d** (Product detail) | Carousel: 3 viewed SKUs + "Complete the set" | ₹100/day | CPC optimize |
| **Purchases 30d** (All) | Single: "Reorder {{flavour}}" + Bundle CTA | ₹50/day | CPC optimize |
| **Similar Audiences** (Auto) | Brand logo + "10 Flavours, One Price" | ₹50/day | View optimize |

#### 2.3 Keyword Expansion (From Search Term Reports)
**Weekly Process (Monday):**
1. Download Search Term Report (30 days)
2. Filter: `Clicks > 10` AND `Orders = 0` → Add Negative
3. Filter: `Orders >= 2` AND `Not in Exact` → Add to Exact Campaign
4. Filter: `Orders >= 1` AND `CTR > 0.5%` → Add to Phrase Campaign
5. Update Bid Rules based on new keyword performance

---

### Phase 3: Advanced (Week 7–12)

#### 3.1 Dayparting (If Data Supports)
| Hour (IST) | Bid Modifier | Rationale |
|------------|--------------|-----------|
| 6-10 AM | +20% | Morning tea intent high |
| 10 AM-1 PM | +10% | Mid-morning research |
| 1-5 PM | Base | Standard |
| 5-9 PM | +15% | Evening shopping |
| 9 PM-12 AM | -20% | Low conversion |
| 12-6 AM | -50% | Sleep hours |

#### 3.2 Placement Optimization
| Placement | Current | Target | Action |
|-----------|---------|--------|--------|
| Top of Search (First Page) | Unknown | 40%+ Impression Share | Bid +20% for Exact |
| Product Pages | Unknown | 30% Share | Bid +10% for Phrase |
| Rest of Search | Unknown | Remainder | Standard bids |

#### 3.3 Competitor Targeting (Sponsored Display + SB)
- **ASIN Targeting:** Top 5 competitor ASINs (VAHDAM, Tea Trunk, etc.)
- **Category Targeting:** "Green Tea" → "Loose Leaf" → "Assam"
- **Budget:** ₹100/day test

#### 3.4 Amazon Marketing Cloud (AMC) — If Access
- Path to purchase: Ad click → Detail page → Cart → Purchase
- New-to-brand % by campaign
- Optimal frequency cap
- Cross-channel attribution (if DSP later)

---

## Measurement Dashboard (Weekly Monday)

| Metric | Current | Target (90 Days) | Source |
|--------|---------|------------------|--------|
| **Total Spend** | ₹18K/mo | ₹30K/mo | Ads Console |
| **Blended ROAS** | Unknown | 4.0x | Ads Console |
| **Blended ACOS** | Unknown | 25% | Ads Console |
| **New-to-Brand %** | Unknown | 60%+ | Ads Console |
| **Impression Share (Exact, Top)** | Unknown | 40% | Placement Report |
| **Search Terms Harvested** | 0 | 50+/mo | Search Term Report |
| **Negatives Added** | 0 | 200+ total | Negative Keywords |
| **Sponsored Brands ROAS** | N/A | 3.5x | Ads Console |
| **Sponsored Display ROAS** | N/A | 2.5x | Ads Console |
| **Organic Rank Lift (Brand)** | Page 1 | Position 1-3 | Helium 10 / Manual |
| **Organic Rank Lift (Category)** | Page 2-3 | Page 1 Top 5 | Helium 10 |

---

## Automation Scripts (Python + Amazon Ads API)

### `scripts/amazon_ads_optimizer.py`
```python
#!/usr/bin/env python3
"""
Weekly Amazon Ads Optimization Automation
- Harvests search terms
- Applies negatives
- Promotes winners to Exact
- Adjusts bids per rules
- Generates Monday report
"""

import os
import json
import requests
from datetime import datetime, timedelta

CLIENT_ID = os.getenv("AMAZON_ADS_CLIENT_ID")
CLIENT_SECRET = os.getenv("AMAZON_ADS_CLIENT_SECRET")
REFRESH_TOKEN = os.getenv("AMAZON_ADS_REFRESH_TOKEN")
PROFILE_ID = "1804721439283520"
BASE_URL = "https://advertising-api-eu.amazon.com"

def get_access_token():
    # OAuth2 refresh flow
    ...

def get_search_terms(start_date, end_date):
    # /v2/sp/searchTerms/report
    ...

def apply_negatives(campaign_id, keywords):
    # /v2/sp/negativeKeywords
    ...

def add_keywords(campaign_id, keywords, match_type):
    # /v2/sp/keywords
    ...

def adjust_bids(campaign_id, bid_changes):
    # /v2/sp/keywords (bid update)
    ...

def main():
    token = get_access_token()
    end = datetime.now()
    start = end - timedelta(days=30)
    
    # 1. Get search terms
    terms = get_search_terms(start, end)
    
    # 2. Process per rules
    negatives = []
    exact_promotions = []
    phrase_promotions = []
    bid_changes = {}
    
    for term in terms:
        clicks = term['clicks']
        orders = term['orders']
        ctr = term['ctr']
        campaign_id = term['campaignId']
        keyword = term['searchTerm']
        
        if clicks > 20 and orders == 0:
            negatives.append((campaign_id, keyword))
        elif orders >= 2 and term['matchType'] != 'EXACT':
            exact_promotions.append((campaign_id, keyword))
        elif orders >= 1 and ctr > 0.005 and term['matchType'] == 'BROAD':
            phrase_promotions.append((campaign_id, keyword))
        
        # Bid rules (simplified)
        if orders > 0:
            roas = term['sales'] / term['cost'] if term['cost'] > 0 else 0
            if roas < 3.0:
                bid_changes[keyword] = -0.10
            elif roas > 5.0:
                bid_changes[keyword] = +0.15
    
    # 3. Apply changes
    for camp_id, kw in negatives:
        apply_negatives(camp_id, [kw])
    for camp_id, kw in exact_promotions:
        add_keywords(camp_id, [kw], 'EXACT')
    for camp_id, kw in phrase_promotions:
        add_keywords(camp_id, [kw], 'PHRASE')
    for kw, change in bid_changes.items():
        adjust_bids(kw, change)
    
    # 4. Generate report
    report = {
        "date": str(end.date()),
        "negatives_added": len(negatives),
        "exact_promotions": len(exact_promotions),
        "phrase_promotions": len(phrase_promotions),
        "bid_adjustments": len(bid_changes),
        "top_negatives": negatives[:10],
        "top_promotions": exact_promotions[:10],
    }
    
    with open(f"reports/ads_optimization_{end.date()}.json", "w") as f:
        json.dump(report, f, indent=2)
    
    print("Optimization complete. Report saved.")

if __name__ == "__main__":
    main()
```

### Cron Schedule
```bash
# Weekly optimization (Monday 6 AM)
0 6 * * 1 cd /path/to/nevisan-website-src && python scripts/amazon_ads_optimizer.py >> logs/ads_optimization.log 2>&1

# Daily budget pace check (6 PM)
0 18 * * * cd /path/to/nevisan-website-src && python scripts/amazon_budget_pace.py >> logs/budget_pace.log 2>&1
```

---

## Budget Scaling Triggers

| Trigger | Action | New Daily Budget |
|---------|--------|------------------|
| Blended ROAS > 4.0 for 14 days | Scale Exact + Phrase | ₹1,500/day |
| Blended ROAS > 5.0 for 14 days | Add SB + SD | ₹2,000/day |
| New-to-Brand > 70% | Increase Broad discovery | ₹2,500/day |
| Organic rank Page 1 for 3+ category terms | Reduce Broad, protect Exact | ₹2,000/day |
| **Seasonal (Diwali Oct-Nov)** | **Aggressive: +50% budget, +20% bids** | **₹3,000/day** |

---

## Creative Testing Matrix (For SB Video + SD)

| Variable | Test A | Test B | Test C | Metric |
|----------|--------|--------|--------|--------|
| **Hook (0-3s)** | Colour change | Steam pour | Leaf close-up | VTR (Video) / CTR (Static) |
| **SKU Focus** | Single hero | 3-flavour carousel | All 10 grid | CVR |
| **CTA** | "Shop Now" | "WhatsApp Discount" | "See All Flavours" | CTR |
| **Audio** | Trending music | ASMR brew sounds | Voiceover (EN) | Engagement |
| **Caption** | EN only | HI only | EN+HI (Hinglish) | Reach |

---

## Compliance & Brand Safety

- [ ] No medical claims in ad copy ("cures", "treats", "prevents")
- [ ] "Supports" / "Can help" only with research citation on landing page
- [ ] FSSAI license number in Brand Store
- [ ] MRP ₹499 visible in all creatives (no strike-through pricing)
- [ ] No "Discount" / "Sale" language (brand policy)
- [ ] Competitor brand names ONLY in ASIN targeting (not keywords)
- [ ] Children under 18 excluded from targeting

---

## Next Steps (This Week)

1. [ ] **Audit Current 6 Campaigns:** Download 30-day search term reports
2. [ ] **Build Negative List:** 200+ global + per-campaign negatives
3. [ ] **Create Missing Campaigns:** 24 new campaigns (Phrase + Broad for 8 SKUs)
4. [ ] **Set Up Bid Rules:** In Ads Console or via API script
5. [ ] **Submit SB Video Creative:** 15s hero (use video-content-strategy.md assets)
6. [ ] **Launch SD Retargeting:** 14-day view + 30-day purchase audiences
7. [ ] **Schedule Weekly Optimization:** Monday 6 AM cron + Monday 10 AM review

---

*Part of marketing-plan-nevisan.md §4 | Live API verified | Update weekly based on Monday report*