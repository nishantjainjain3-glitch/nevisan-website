"""Build Nevisan's programmatic tea guides from checked catalog content.

Emits /tea/ (hub), /tea/for-<occasion>/ and /tea/<a>-vs-<b>/ pages.
Copy lives in content/programmatic-pages.json and product facts come from
content/product-catalog.json, so no page invents a product claim.

The generated HTML carries empty brand-shell, order-policy and email-capture
markers. Run these afterwards to fill them in the shared house style:

    python scripts/sync_brand_shell.py
    python scripts/sync_order_policy.py
    python scripts/sync_email_capture.py
"""
from pathlib import Path
from html import escape
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://nevisan.in'
TODAY = '2026-12-17'
CONTENT = json.loads((ROOT / 'content/programmatic-pages.json').read_text(encoding='utf-8'))
CATALOG = {p['handle']: p for p in json.loads((ROOT / 'content/product-catalog.json').read_text(encoding='utf-8'))['products']}
HEADER_START, HEADER_END = '<!-- nevisan-brand-header:start -->', '<!-- nevisan-brand-header:end -->'
FOOTER_START, FOOTER_END = '<!-- nevisan-brand-footer:start -->', '<!-- nevisan-brand-footer:end -->'
POLICY_START, POLICY_END = '<!-- nevisan-order-policy:start -->', '<!-- nevisan-order-policy:end -->'
CAPTURE_START, CAPTURE_END = '<!-- nevisan-email-capture:start -->', '<!-- nevisan-email-capture:end -->'
IMAGE_SIZES = {
    '/teas/editorial/organic-serving.webp': (1254, 1254),
    '/teas/editorial/gaba-hot.webp': (1400, 1050),
    '/teas/editorial/spearmint-cup.webp': (1254, 1254),
    '/teas/editorial/chamomile-ritual.webp': (1254, 941),
    '/teas/editorial/lemongrass-iced.webp': (1254, 514),
    '/teas/editorial/blue-flower-cup.webp': (1254, 1254),
    '/teas/editorial/organic-branded-ritual.webp': (1254, 1254),
    '/teas/editorial/tulsi-serving.webp': (1254, 1254),
}


def head(title, description, path, image, og_type='article'):
    url = BASE + path
    schema = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'WebPage',
                '@id': url,
                'url': url,
                'name': title,
                'description': description,
                'image': BASE + image,
                'publisher': {'@type': 'Organization', 'name': 'Nevisan Tea', 'url': BASE + '/'},
                'isPartOf': {'@type': 'WebSite', 'name': 'Nevisan Tea', 'url': BASE + '/'},
            },
            {
                '@type': 'BreadcrumbList',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/'},
                    {'@type': 'ListItem', 'position': 2, 'name': 'Tea guides', 'item': BASE + '/tea/'},
                    {'@type': 'ListItem', 'position': 3, 'name': title.split(' | ')[0], 'item': url},
                ],
            },
        ],
    }
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Nevisan Tea">
<meta property="og:image" content="{BASE + image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title)}">
<meta name="twitter:description" content="{escape(description)}">
<meta name="twitter:image" content="{BASE + image}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="icon" type="image/jpeg" href="/nevisan-logo.jpeg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.json">
<script src="/consent.js?v=2"></script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-W3Q7DNWTKP"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-W3Q7DNWTKP');
</script>
<link rel="stylesheet" href="/site-polish.css?v=6">
<link rel="stylesheet" href="/tea-programmatic.css?v=1">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(',', ':'))}</script>
<link rel="stylesheet" href="/order-policy.css?v=1">
<link rel="stylesheet" href="/brand-system.css?v=1">
<script src="/brand-shell.js?v=1" defer></script>
<meta name="theme-color" content="#15271b">
<link rel="stylesheet" href="/assets/email-capture.css?v=1">
</head>
<body class="brand-unified premium-site">
{HEADER_START}{HEADER_END}
'''


def tail():
    return f'''{POLICY_START}{POLICY_END}
{CAPTURE_START}{CAPTURE_END}
{FOOTER_START}{FOOTER_END}
<script src="/assets/email-capture.js?v=1" defer></script>
</body>
</html>
'''


def faq_schema(faqs):
    return json.dumps({
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in faqs
        ],
    }, ensure_ascii=False, separators=(',', ':'))


def faq_block(faqs, heading='Questions'):
    items = ''.join(
        f'<details class="tea-faq"><summary>{escape(q)}</summary><p>{escape(a)}</p></details>'
        for q, a in faqs
    )
    return f'<section class="tea-section" aria-labelledby="tea-faq"><h2 id="tea-faq">{heading}</h2>{items}</section>'


def product_card(handle, reason=None):
    product = CATALOG[handle]
    brew = product['brew']
    body = f'<p>{escape(reason)}</p>' if reason else ''
    return (
        '<li class="tea-card">'
        f'<h3><a href="/products/{handle}/">{escape(product["name"])} <span aria-hidden="true">↗</span></a></h3>'
        f'{body}'
        '<dl class="tea-card__facts">'
        f'<dt>Flavour</dt><dd>{escape(product["flavour"])}</dd>'
        f'<dt>Ingredients</dt><dd>{escape(product["ingredients"])}</dd>'
        f'<dt>Brew</dt><dd>{escape(brew["water"])} · {escape(brew["leaves"])} · {escape(brew["time"])}</dd>'
        f'<dt>Packet</dt><dd>50g loose leaf · MRP ₹{product["mrp"]}</dd>'
        '</dl>'
        '<p class="tea-card__note">Contains caffeine. Follow the instructions on your pouch.</p>'
        '</li>'
    )


def guide_links(current_path, kind):
    """Cross-link every guide so no page is orphaned."""
    links = []
    for occasion in CONTENT['occasions']:
        path = f'/tea/for-{occasion["slug"]}/'
        if path != current_path:
            links.append((path, occasion['h1']))
    for comparison in CONTENT['comparisons']:
        path = comparison_path(comparison)
        if path != current_path:
            links.append((path, comparison_h1(comparison)))
    links.sort(key=lambda item: item[1])
    label = 'More tea guides' if kind == 'occasion' else 'Keep comparing'
    return (
        f'<nav class="tea-more" aria-label="{label}"><h2>{label}</h2><ul>'
        + ''.join(f'<li><a href="{path}">{escape(title)}</a></li>' for path, title in links)
        + '</ul></nav>'
    )


def short_handle(handle):
    for suffix in ('-green-tea', '-oolong-tea'):
        if handle.endswith(suffix):
            return handle[:-len(suffix)]
    return handle


def comparison_path(comparison):
    return f'/tea/{short_handle(comparison["a"])}-vs-{short_handle(comparison["b"])}/'


def comparison_h1(comparison):
    return f'{CATALOG[comparison["a"]]["name"]} vs {CATALOG[comparison["b"]]["name"]}'


def occasion_page(occasion):
    path = f'/tea/for-{occasion["slug"]}/'
    cards = ''.join(product_card(tea['handle'], tea['reason']) for tea in occasion['teas'])
    steps = ''.join(
        f'<li><h3>{escape(title)}</h3><p>{escape(text)}</p></li>'
        for title, text in occasion['steps']
    )
    h1 = occasion['h1']
    html = head(occasion['title'], occasion['description'], path, occasion['image'])
    html += f'''<main id="main-content" class="tea-guide">
<nav class="tea-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><a href="/tea/">Tea guides</a><span aria-hidden="true">/</span><span aria-current="page">{escape(occasion['nav'])}</span></nav>
<p class="tea-eyebrow">{escape(occasion['eyebrow'])}</p>
<h1>{escape(h1)}</h1>
<p class="tea-lede">{escape(occasion['intro'])}</p>
<figure class="tea-hero"><img src="{occasion['image']}" width="{IMAGE_SIZES[occasion['image']][0]}" height="{IMAGE_SIZES[occasion['image']][1]}" alt="{escape(occasion['image_alt'])}" fetchpriority="high" decoding="async"><figcaption>Illustrative Nevisan tea image. Check your physical pouch for current product declarations.</figcaption></figure>
<section class="tea-section" aria-labelledby="tea-picks"><h2 id="tea-picks">Which blends suit it</h2><p>Every Nevisan tea is a whole-leaf Assam blend in a 50g resealable packet at MRP ₹499. All ten contain caffeine.</p><ul class="tea-picks">{cards}</ul></section>
<section class="tea-section" aria-labelledby="tea-brew"><h2 id="tea-brew">How to brew the cup</h2><ol class="tea-steps">{steps}</ol></section>
{faq_block(occasion['faqs'])}
<aside class="tea-note"><h2>About this guide</h2><p>Prepared for Nevisan with AI assistance using our checked product catalog and published preparation guidance. Serving suggestions only: not laboratory tests or clinical advice. Product details checked {CONTENT['reviewed_at']}.</p><p><a href="/compare/">Compare all ten teas</a> · <a href="/how-to-brew/">Read the brewing guide</a> · <a href="/contact.html">Ask a product question</a></p></aside>
{guide_links(path, 'occasion')}
</main>
'''
    html += f'<script type="application/ld+json">{faq_schema(occasion["faqs"])}</script>\n'
    return path, html + tail()


def comparison_page(comparison):
    path = comparison_path(comparison)
    a, b = CATALOG[comparison['a']], CATALOG[comparison['b']]
    choose_a = ''.join(f'<li>{escape(text)}</li>' for text in comparison['choose_a'])
    choose_b = ''.join(f'<li>{escape(text)}</li>' for text in comparison['choose_b'])
    rows = ''.join(
        f'<tr><th scope="row">{escape(label)}</th><td>{escape(left)}</td><td>{escape(right)}</td></tr>'
        for label, left, right in comparison['differences']
    )
    facts = ''.join(
        f'<tr><th scope="row"><a href="/products/{product["handle"]}/">{escape(product["name"])}</a></th>'
        f'<td>{escape(product["ingredients"])}</td>'
        f'<td>{escape(product["brew"]["water"])} · {escape(product["brew"]["leaves"])} · {escape(product["brew"]["time"])}</td>'
        f'<td>50g · MRP ₹{product["mrp"]}</td></tr>'
        for product in (a, b)
    )
    h1 = comparison_h1(comparison)
    html = head(comparison['title'], comparison['description'], path, f'/teas/{short_handle(a["handle"])}-lifestyle-640.webp')
    html += f'''<main id="main-content" class="tea-guide">
<nav class="tea-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><a href="/tea/">Tea guides</a><span aria-hidden="true">/</span><span aria-current="page">{escape(a['name'])} vs {escape(b['name'])}</span></nav>
<p class="tea-eyebrow">SIDE BY SIDE</p>
<h1>{escape(h1)}</h1>
<p class="tea-lede">{escape(comparison['intro'])}</p>
<div class="tea-versus">
<figure><img src="/teas/{short_handle(a["handle"])}-lifestyle-640.webp" width="640" height="640" alt="Nevisan {escape(a["name"])} packet and tea scene" loading="lazy" decoding="async"><figcaption><a href="/products/{a["handle"]}/">{escape(a["name"])}</a> · 50g · MRP ₹{a["mrp"]}</figcaption></figure>
<figure><img src="/teas/{short_handle(b["handle"])}-lifestyle-640.webp" width="640" height="640" alt="Nevisan {escape(b["name"])} packet and tea scene" loading="lazy" decoding="async"><figcaption><a href="/products/{b["handle"]}/">{escape(b["name"])}</a> · 50g · MRP ₹{b["mrp"]}</figcaption></figure>
</div>
<section class="tea-section" aria-labelledby="tea-choose"><h2 id="tea-choose">Which should you choose?</h2>
<div class="tea-choose"><div><h3>Choose {escape(a["name"])} if</h3><ul>{choose_a}</ul></div><div><h3>Choose {escape(b["name"])} if</h3><ul>{choose_b}</ul></div></div></section>
<section class="tea-section" aria-labelledby="tea-differences"><h2 id="tea-differences">The differences</h2>
<div class="tea-table-wrap" role="region" aria-label="Difference table" tabindex="0"><table><caption>{escape(a["name"])} compared with {escape(b["name"])}</caption><thead><tr><th scope="col">Point</th><th scope="col">{escape(a["name"])}</th><th scope="col">{escape(b["name"])}</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section class="tea-section" aria-labelledby="tea-facts"><h2 id="tea-facts">Ingredients and brewing</h2><p>These are the declared ingredients and pouch directions. Both packets are 50g of loose leaf at MRP ₹499, and both contain caffeine.</p>
<div class="tea-table-wrap" role="region" aria-label="Ingredients and brewing" tabindex="0"><table><caption>Declared ingredients and starting brew directions</caption><thead><tr><th scope="col">Tea</th><th scope="col">Ingredients</th><th scope="col">Water · leaf · time</th><th scope="col">Packet</th></tr></thead><tbody>{facts}</tbody></table></div></section>
<section class="tea-section" aria-labelledby="tea-verdict"><h2 id="tea-verdict">The short answer</h2><p>{escape(comparison['verdict'])}</p><p><a class="tea-cta" href="/#collection">Choose your tea →</a> <a href="/compare/">Compare all ten teas →</a></p></section>
{faq_block(comparison['faqs'])}
<aside class="tea-note"><h2>About this comparison</h2><p>Prepared for Nevisan with AI assistance using our checked product catalog and published preparation guidance. Flavour descriptions are tasting notes, not laboratory analysis or clinical advice. Product details checked {CONTENT['reviewed_at']}.</p><p><a href="/how-to-brew/">Read the brewing guide</a> · <a href="/contact.html">Ask a product question or report a correction</a></p></aside>
{guide_links(path, 'comparison')}
</main>
'''
    html += f'<script type="application/ld+json">{faq_schema(comparison["faqs"])}</script>\n'
    return path, html + tail()


def hub_page():
    path = '/tea/'
    title = 'Tea Guides: Choose by Occasion or Compare Two Blends | Nevisan'
    description = 'Nevisan tea guides by occasion, plus side-by-side comparisons of ten whole-leaf Assam blends. Brew times, ingredients and honest caffeine notes.'
    occasions = ''.join(
        f'<li><a href="/tea/for-{item["slug"]}/"><strong>{escape(item["nav"])}</strong><span>{escape(item["h1"])}</span></a></li>'
        for item in CONTENT['occasions']
    )
    comparisons = ''.join(
        f'<li><a href="{comparison_path(item)}"><strong>{escape(CATALOG[item["a"]]["name"])} vs {escape(CATALOG[item["b"]]["name"])}</strong><span>{escape(item["description"].split(". ")[0])}.</span></a></li>'
        for item in CONTENT['comparisons']
    )
    html = head(title, description, path, '/teas/editorial/organic-serving.webp', og_type='website')
    html += f'''<main id="main-content" class="tea-guide">
<nav class="tea-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Tea guides</span></nav>
<p class="tea-eyebrow">FIND YOUR CUP</p>
<h1>Tea guides by occasion and comparison</h1>
<p class="tea-lede">Two ways to choose: start from the moment you want the cup for, or put two blends side by side. Every guide uses our checked product catalog. All ten Nevisan teas are whole-leaf Assam blends in 50g packets at MRP ₹499, and all ten contain caffeine.</p>
<section class="tea-section" aria-labelledby="tea-occasions"><h2 id="tea-occasions">Choose by occasion</h2><ul class="tea-index">{occasions}</ul></section>
<section class="tea-section" aria-labelledby="tea-comparisons"><h2 id="tea-comparisons">Compare two blends</h2><ul class="tea-index">{comparisons}</ul></section>
<section class="tea-section" aria-labelledby="tea-start"><h2 id="tea-start">Not sure where to start?</h2><p>Organic Green Tea is the plainest cup: one ingredient, nothing added. If you want to see every blend at once, the comparison table lists ingredients, brewing and caffeine for all ten. The brewing guide covers hot tea, iced tea and re-steeping.</p><p><a class="tea-cta" href="/#collection">Choose your tea →</a> <a href="/compare/">Compare all ten teas →</a> <a href="/how-to-brew/">How to brew →</a></p></section>
<aside class="tea-note"><h2>About these guides</h2><p>Prepared for Nevisan with AI assistance using our checked product catalog and published preparation guidance. Serving suggestions only: not laboratory tests or clinical advice. Product details checked {CONTENT['reviewed_at']}.</p><p><a href="/contact.html">Ask a product question or report a correction</a></p></aside>
</main>
'''
    return path, html + tail()


def update_sitemap(paths):
    sitemap = ROOT / 'sitemap.xml'
    text = sitemap.read_text(encoding='utf-8')
    text = re.sub(r'\s*<url>\s*<loc>https://nevisan\.in/tea/.*?</url>', '', text, flags=re.S)
    blocks = []
    for path in sorted(paths):
        priority = '0.8' if path == '/tea/' else '0.7'
        blocks.append(
            f'  <url>\n    <loc>{BASE + path}</loc>\n    <lastmod>{TODAY}</lastmod>\n'
            f'    <changefreq>monthly</changefreq>\n    <priority>{priority}</priority>\n  </url>\n'
        )
    text = text.replace('</urlset>', ''.join(blocks) + '</urlset>')
    sitemap.write_text(text, encoding='utf-8')


def main():
    pages = [hub_page()]
    pages += [occasion_page(item) for item in CONTENT['occasions']]
    pages += [comparison_page(item) for item in CONTENT['comparisons']]
    paths = []
    for path, html in pages:
        target = ROOT / path.strip('/') / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding='utf-8')
        paths.append(path)
    update_sitemap(paths)
    print(f'Wrote {len(paths)} tea guides under /tea/ and updated sitemap.xml.')


if __name__ == '__main__':
    main()
