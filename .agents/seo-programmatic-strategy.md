# Nevisan SEO & Programmatic Content Strategy

**Goal:** Own "whole leaf tea India" + 50+ flavour/occasion combinations via programmatic pages + AI-search optimization (GEO).

---

## Current SEO Assets (Strong Foundation)

| Asset | Status | Pages | Strength |
|-------|--------|-------|----------|
| **Product PDPs** | Live | 10 | Schema valid, FAQ schema, review markup, canonical |
| **Journal Guides** | Live | 34 | BlogPosting schema, internal linking, E-E-A-T citations |
| **Homepage** | Live | 1 | React app, POSTS array, minified assets |
| **Technical SEO** | Audited | — | Core Web Vitals pass, robots.txt, sitemap.xml, _headers |
| **Amazon Listings** | Live | 10 | A+ Content, Brand Store, Sponsored Brands ready |

**Gap:** No programmatic "flavour + occasion/benefit" pages. No GEO/llms.txt. No citation-ready FAQ at scale.

---

## Programmatic Page Architecture

### Data Source: `content/product-catalog.json` + `content/product-benefits.json`

### Page Types to Generate

#### Type 1: Flavour + Benefit Pages (10 flavours × 5 benefits = 50 pages)
**URL Pattern:** `/tea/{flavour}-for-{benefit}/`
**Template:** `templates/flavour-benefit.html`

| Flavour | Benefits (from product-benefits.json research) |
|---------|-----------------------------------------------|
| Blue Flower | antioxidant, visual_experience, cold_brew, caffeine_moderate, gifting |
| Chamomile | relaxation, sleep_support, digestion, floral_taste, caffeine_awareness |
| GABA Oolong | focus, stress_reduction, cognitive, evening_wind_down, toasty_flavour |
| Ginger | digestion, immunity, warming, morning_energy, nausea_relief |
| Lemongrass | cold_brew, digestion, citrus_flavour, iced_tea, caffeine_moderate |
| Spearmint | digestion, palate_cleanser, mint_fresh, iced_tea, post_meal |
| Tulsi | adaptogen, stress, immunity, respiratory, herbal_warmth |
| Organic Green | purity, antioxidants, daily_driver, grassy_flavour, caffeine_moderate |
| Rum | indulgence, dessert_pairing, non_alcoholic, gifting, evening_treat |
| Whiskey | indulgence, nightcap, smoky_flavour, non_alcoholic, gifting |

**Content Blocks per Page:**
1. **Hero:** Flavour name + benefit claim (evidence-qualified) + CTA
2. **Why This Flavour for {Benefit}:** 2-3 research bullets with citations
3. **Brew for {Benefit}:** Adjusted parameters (temp, time, ratio)
4. **Pairing Suggestions:** Food, time of day, mood
5. **Customer Quotes:** From Amazon reviews (scraped + curated)
6. **FAQ Schema:** 5 Q&As (benefit-specific)
7. **Internal Links:** Product PDP, Journal guide, Other benefit pages
8. **JSON-LD:** Product + FAQ + Article (how-to)

#### Type 2: Occasion Pages (8 occasions × 3-4 flavour recs = 24 pages)
**URL Pattern:** `/tea/for-{occasion}/`
**Template:** `templates/occasion.html`

| Occasion | Recommended Flavours | Angle |
|----------|---------------------|-------|
| morning_energy | Organic, Ginger, Lemongrass, Blue Flower | "Start sharp, not jittery" |
| afternoon_focus | GABA, Tulsi, Organic | "Calm clarity, no crash" |
| post_meal_digest | Ginger, Spearmint, Tulsi, Chamomile | "Natural digestif" |
| evening_wind_down | Chamomile, GABA, Tulsi | "Transition to rest" |
| cold_brew_summer | Lemongrass, Spearmint, Blue Flower, Ginger | "Fridge-ready in 4 hrs" |
| gifting_under_500 | Blue Flower, Rum, Whiskey, Chamomile | "Unique ₹499 gifts" |
| office_desk | Organic, Ginger, Spearmint | "Colleague-proof flavours" |
| travel_light | All (50g = 25 cups, TSA-friendly) | "Ritual on the road" |

#### Type 3: Comparison Pages (High Intent)
**URL Pattern:** `/tea/{flavour}-vs-{flavour}/` (10 choose 2 = 45, prioritize top 10)
**Template:** `templates/comparison.html`

Priority pairs (search volume):
1. Blue Flower vs Butterfly Pea (generic)
2. GABA Oolong vs Regular Oolong
3. Chamomile Green vs Pure Chamomile
4. Organic Green vs Regular Green Tea
5. Ginger Green vs Ginger Tea Bags
6. Rum Tea vs Whiskey Tea
7. Tulsi Green vs Pure Tulsi
8. Spearmint vs Peppermint Tea
9. Lemongrass vs Citrus Green Tea
10. Nevisan vs VAHDAM / Tea Trunk (brand comparison)

---

## Technical Implementation

### Build Script: `scripts/build_programmatic.py`

```python
#!/usr/bin/env python3
"""
Generates programmatic pages from product-catalog.json + product-benefits.json
Outputs: static HTML + JSON-LD + sitemap entries
"""

import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

CATALOG = json.load(open("content/product-catalog.json"))
BENEFITS = json.load(open("content/product-benefits.json"))
TEMPLATES = Environment(loader=FileSystemLoader("templates"))
OUT = Path("programmatic")
OUT.mkdir(exist_ok=True)

def slugify(text):
    return text.lower().replace(" ", "-").replace("&", "and")

def generate_flavour_benefit_pages():
    """50 pages: /tea/{flavour}-for-{benefit}/"""
    for product in CATALOG["products"]:
        handle = product["handle"]
        flavour_name = product["name"]
        flavour_slug = handle.replace("-green-tea", "").replace("-tea", "")
        benefits = BENEFITS.get(handle, {}).get("benefits", [])
        
        for benefit in benefits:
            ctx = {
                "flavour": flavour_name,
                "flavour_slug": flavour_slug,
                "benefit": benefit.replace("_", " "),
                "benefit_slug": benefit,
                "product": product,
                "research": BENEFITS[handle].get("research", {}).get(benefit, []),
                "brew_adjustments": BENEFITS[handle].get("brew_for_benefit", {}).get(benefit, {}),
                "pairings": BENEFITS[handle].get("pairings", {}).get(benefit, []),
                "faqs": BENEFITS[handle].get("faqs", {}).get(benefit, []),
                "canonical": f"https://nevisan.in/tea/{flavour_slug}-for-{benefit}/",
                "schema": build_faq_schema(flavour_name, benefit, BENEFITS[handle].get("faqs", {}).get(benefit, [])),
            }
            html = TEMPLATES.get_template("flavour-benefit.html").render(ctx)
            (OUT / f"{flavour_slug}-for-{benefit}" / "index.html").write_text(html)

def generate_occasion_pages():
    """24 pages: /tea/for-{occasion}/"""
    OCCASIONS = {
        "morning-energy": {"flavours": ["organic-green-tea", "ginger-green-tea", "lemongrass-green-tea", "blue-flower-green-tea"], "angle": "Start sharp, not jittery"},
        "afternoon-focus": {"flavours": ["gaba-oolong-tea", "tulsi-green-tea", "organic-green-tea"], "angle": "Calm clarity, no crash"},
        "post-meal-digest": {"flavours": ["ginger-green-tea", "spearmint-green-tea", "tulsi-green-tea", "chamomile-green-tea"], "angle": "Natural digestif"},
        "evening-wind-down": {"flavours": ["chamomile-green-tea", "gaba-oolong-tea", "tulsi-green-tea"], "angle": "Transition to rest"},
        "cold-brew-summer": {"flavours": ["lemongrass-green-tea", "spearmint-green-tea", "blue-flower-green-tea", "ginger-green-tea"], "angle": "Fridge-ready in 4 hrs"},
        "gifting-under-500": {"flavours": ["blue-flower-green-tea", "rum-green-tea", "whiskey-green-tea", "chamomile-green-tea"], "angle": "Unique ₹499 gifts"},
        "office-desk": {"flavours": ["organic-green-tea", "ginger-green-tea", "spearmint-green-tea"], "angle": "Colleague-proof flavours"},
        "travel-light": {"flavours": [p["handle"] for p in CATALOG["products"]], "angle": "Ritual on the road"},
    }
    
    for occ_slug, data in OCCASIONS.items():
        flavours = [next(p for p in CATALOG["products"] if p["handle"] == h) for h in data["flavours"]]
        ctx = {
            "occasion": occ_slug.replace("-", " "),
            "occasion_slug": occ_slug,
            "angle": data["angle"],
            "flavours": flavours,
            "canonical": f"https://nevisan.in/tea/for-{occ_slug}/",
            "schema": build_occasion_schema(occ_slug, flavours),
        }
        html = TEMPLATES.get_template("occasion.html").render(ctx)
        (OUT / f"for-{occ_slug}" / "index.html").write_text(html)

def generate_comparison_pages():
    """Top 10 comparison pages"""
    PAIRS = [
        ("blue-flower-green-tea", "butterfly-pea-generic"),
        ("gaba-oolong-tea", "regular-oolong"),
        ("chamomile-green-tea", "pure-chamomile"),
        ("organic-green-tea", "regular-green-tea"),
        ("ginger-green-tea", "ginger-tea-bags"),
        ("rum-green-tea", "whiskey-green-tea"),
        ("tulsi-green-tea", "pure-tulsi"),
        ("spearmint-green-tea", "peppermint-tea"),
        ("lemongrass-green-tea", "citrus-green-tea"),
        ("nevisan", "vahdam-tea-trunk"),
    ]
    
    for handle1, handle2 in PAIRS:
        p1 = next(p for p in CATALOG["products"] if p["handle"] == handle1) if handle1 in [p["handle"] for p in CATALOG["products"]] else None
        # ... render comparison template

def build_faq_schema(flavour, benefit, faqs):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faqs.items()
        ]
    }

if __name__ == "__main__":
    generate_flavour_benefit_pages()
    generate_occasion_pages()
    generate_comparison_pages()
    print("Programmatic pages generated in /programmatic")
```

### Template: `templates/flavour-benefit.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <title>{{ flavour }} for {{ benefit }} | Nevisan</title>
  <meta name="description" content="{{ flavour }} {{ benefit }}: {{ research[0].finding if research else 'Research-backed benefits' }}. {{ flavour }} whole-leaf Assam at ₹499/50g.">
  <link rel="canonical" href="{{ canonical }}">
  <script type="application/ld+json">{{ schema | tojson }}</script>
  <!-- Product schema + Article (how-to) schema -->
</head>
<body>
  <header><!-- Shared header --></header>
  <main>
    <article class="flavour-benefit">
      <header class="hero">
        <h1>{{ flavour }} for {{ benefit }}</h1>
        <p class="evidence-badge">Research-backed · Whole-leaf Assam · ₹499/50g</p>
        <a href="{{ product.amazon_url }}" class="cta-primary">Shop on Amazon</a>
        <a href="https://wa.me/91XXXXXXXXXX" class="cta-secondary">WhatsApp for Discount</a>
      </header>
      
      <section class="why-this-flavour">
        <h2>Why {{ flavour }} for {{ benefit }}?</h2>
        {% for r in research %}
        <div class="research-point">
          <strong>{{ r.finding }}</strong>
          <cite>{{ r.source }} ({{ r.evidence_type }})</cite>
          <p>{{ r.limitation }}</p>
        </div>
        {% endfor %}
      </section>
      
      <section class="brew-adjusted">
        <h2>Brew for {{ benefit }}</h2>
        <dl>
          {% for key, val in brew_adjustments.items() %}
          <dt>{{ key }}</dt><dd>{{ val }}</dd>
          {% endfor %}
        </dl>
      </section>
      
      <section class="pairings">
        <h2>Pair With</h2>
        <ul>{% for p in pairings %}<li>{{ p }}</li>{% endfor %}</ul>
      </section>
      
      <section class="faq" itemscope itemtype="https://schema.org/FAQPage">
        <h2>Common Questions</h2>
        {% for q, a in faqs.items() %}
        <details itemprop="mainEntity" itemscope itemtype="https://schema.org/Question">
          <summary itemprop="name">{{ q }}</summary>
          <div itemprop="acceptedAnswer" itemscope itemtype="https://schema.org/Answer">
            <p itemprop="text">{{ a }}</p>
          </div>
        </details>
        {% endfor %}
      </section>
      
      <nav class="internal-links">
        <a href="{{ product.amazon_url }}">← Back to {{ flavour }}</a>
        <a href="/journal/">Read Tea Guides →</a>
      </nav>
    </article>
  </main>
</body>
</html>
```

---

## GEO / AI Search Optimization (llms.txt + Citation Ready)

### 1. `llms.txt` (Root)
```markdown
# Nevisan - India's Honest Whole-Leaf Tea

## Products
- Blue Flower Green Tea: Whole-leaf Assam + butterfly pea flowers. Blue cup. ₹499/50g.
- Chamomile Green Tea: Whole-leaf Assam + chamomile flowers. Floral, contains caffeine. ₹499/50g.
- GABA Oolong Tea: Whole-leaf Assam GABA oolong. Toasty, stone fruit. ₹499/50g.
- Ginger Green Tea: Whole-leaf Assam + ginger flakes. Warming. ₹499/50g.
- Lemongrass Green Tea: Whole-leaf Assam + lemongrass. Citrus, hot/iced. ₹499/50g.
- Organic Green Tea: Pure whole-leaf Assam. Grassy, unflavoured. ₹499/50g.
- Rum Green Tea: Whole-leaf Assam + natural rum flavour. Non-alcoholic. ₹499/50g.
- Spearmint Green Tea: Whole-leaf Assam + spearmint. Mint, hot/iced. ₹499/50g.
- Tulsi Green Tea: Whole-leaf Assam + holy basil. Adaptogen. ₹499/50g.
- Whiskey Green Tea: Whole-leaf Assam + natural whiskey flavour. Non-alcoholic. ₹499/50g.

## Key Differentiators
- Fixed ₹499/50g across all 10 SKUs — no flavoured premium surcharge
- Whole-leaf Assam only (single origin), not CTC/dust
- Research-linked ingredient panels on every product page
- Amazon India + WhatsApp direct (personalized discounts)
- No subscriptions required, no public discounts ever

## Content for Citation
- Journal: 34 guides on tea brewing, science, origins
- Product pages: FAQ schema, research citations, brew guides
- Programmatic: 50+ flavour-benefit pages, 24 occasion pages
```

### 2. Citation-Ready Content Patterns

**Every programmatic page must have:**
- Direct answer in first paragraph (for AI Overviews)
- Numbered lists with quantities (2g, 90°C, 2 min, ₹499, 50g, 25 cups)
- Explicit citations: "Study X (year) found Y" with URL
- No medical claims — "research suggests", "study indicates", "traditionally used for"
- FAQ schema with concise answers (<300 chars each)

### 3. Passage-Level Optimization
```html
<!-- Target passage for "how much caffeine in nevisan chamomile" -->
<p id="caffeine-chamomile">
  <strong>Caffeine:</strong> Nevisan Chamomile Green Tea contains caffeine because it's a <em>green tea base</em> with chamomile flowers added. 
  Each 2g serving in 150ml water yields approximately <strong>20mg caffeine</strong> 
  (vs 80–100mg in coffee). Source: Manufacturer lab analysis, 2026.
</p>
```

---

## Amazon SEO Integration

### Listing Optimization (Per SKU)
| Element | Current | Target |
|---------|---------|--------|
| **Title** | `Nevisan Blue Flower Green Tea - 50g` | `Nevisan Blue Flower Green Tea | Whole Leaf Assam + Butterfly Pea | 50g Loose Leaf | ₹499 MRP` |
| **Bullets** | 5 generic | 5 benefit-driven + spec (Origin: Assam, Type: Whole Leaf, Caffeine: Yes, Brew: 2g/90°C/2min) |
| **Description** | Basic | Story + Research + Brew Guide + FAQ (A+ Content) |
| **Backend Keywords** | 250 chars | Max 250: `whole leaf assam loose tea green tea butterfly pea flower blue tea organic ginger lemongrass spearmint tulsi gaba oolong rum whiskey chai indian tea` |
| **Images** | 5-7 | 7: Hero, Pouch front/back, Leaf close-up, Brew process, Cup colour, Lifestyle, Size reference |
| **A+ Content** | Basic | Comparison chart (Nevisan vs Tea Bags vs Competitors), Brand Story, Ingredient Transparency |

### Amazon Posts Strategy (Free Organic)
- **Daily:** 1 lifestyle/brew image + 1-sentence tip
- **Tag:** Product ASIN + Brand
- **Hashtags:** #NevisanTea #WholeLeafTea #AssamTea
- **Schedule:** 30 days via Meta Business Suite

---

## Content Calendar: Programmatic + Journal (Quarterly)

| Month | Programmatic Batch | Journal Guides (New/Update) | GEO Focus |
|-------|-------------------|----------------------------|-----------|
| **Jan** | Flavour-Benefit (20) + Occasions (8) | "Ultimate Loose Leaf Guide 2027" | llms.txt + FAQ schema |
| **Feb** | Flavour-Benefit (20) + Comparisons (5) | "Tea for Office: Desk-Friendly Flavours" | Passage optimization |
| **Mar** | Flavour-Benefit (10) + Comparisons (5) | "Cold Brew Masterclass" | AI Overview targeting |
| **Apr** | Occasions (Summer) + Gift Pages | "Gifting Guide: Under ₹500" | Citation audit |
| **May** | Monsoon Flavours (Ginger, Tulsi, GABA) | "Immunity Teas: What Research Says" | E-E-A-T reinforcement |
| **Jun** | Festival Prep (Diwali boxes) | "Corporate Gifting Playbook" | Structured data |
| **Jul** | Reserve Tier Pages (New SKUs) | "Single Estate Tea Explained" | New entity creation |
| **Aug** | Hardware Pages (Bottle, Gaiwan) | "Brew Equipment Guide" | Product schema |
| **Sep** | International Shipping Pages | "NRI Tea Guide" | Geo-targeting |
| **Oct** | Diwali Gift Boxes (Live) | "Diwali Tea Gifting 2027" | Seasonal schema |
| **Nov** | Corporate/B2B Pages | "Office Tea Program" | B2B schema |
| **Dec** | Year Review + 2028 Roadmap | "Best of 2027 / 2028 Preview" | Authority building |

---

## Measurement & Reporting

### Weekly (Monday)
| Metric | Tool | Target |
|--------|------|--------|
| Programmatic pages indexed | GSC / Bing Webmaster | 100% within 7 days |
| AI Overview appearances | Manual check (50 queries) | 10+ by Month 3 |
| Organic clicks (programmatic) | GSC | 500/mo by Month 3 |
| Amazon organic rank (brand terms) | Helium 10 / DataForSEO | Top 3 for "nevisan tea" |
| Amazon organic rank (category) | Helium 10 | Page 1 for "whole leaf green tea" |

### Monthly
- Content gap analysis: Search Console queries → New programmatic pages
- Citation audit: Are we being cited in AI Overviews? Which passages?
- Competitor content audit: VAHDAM, Tea Trunk, Octavius — new pages?
- Schema validation: All pages pass Rich Results Test

---

## Budget & Resources

| Resource | Cost | Timeline |
|----------|------|----------|
| `scripts/build_programmatic.py` dev | 1 day (AI-assisted) | Week 1 |
| Templates (3) + CSS | 0.5 day | Week 1 |
| Content enrichment (research, FAQs) | 2 days/week × 4 weeks | Month 1 |
| `llms.txt` + GEO audit | 0.5 day | Week 1 |
| Amazon A+ Content redesign | 1 day/sku × 10 | Month 1-2 |
| DataForSEO API (keyword tracking) | ₹5K/mo | Ongoing |
| **Total** | **~₹30K dev + ₹5K/mo tools** | **Month 1 launch** |

---

*Part of marketing-plan-nevisan.md §4 | Integrates with video-content-strategy.md (video embeds on programmatic pages) | Update quarterly*