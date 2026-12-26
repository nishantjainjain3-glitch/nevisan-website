"""Generate the ingredient research library at /research/.

Source copy lives in content/ingredient-research.json. The generated pages are
plain static HTML so they can be crawled, read and archived without scripts.
"""
from html import escape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'content/ingredient-research.json').read_text(encoding='utf-8'))
CATALOG = json.loads((ROOT / 'content/product-catalog.json').read_text(encoding='utf-8'))
BY_HANDLE = {p['handle']: p for p in CATALOG['products']}
BASE = 'https://nevisan.in'
REVIEWED = DATA['reviewed_at']
REVIEWED_LABEL = DATA['reviewed_label']

HEAD_LINKS = '''<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="icon" type="image/jpeg" href="/nevisan-logo.jpeg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.json">
<script src="/consent.js?v=2" defer></script>
<link rel="stylesheet" href="/brand-fonts.css?v=1">
<link rel="stylesheet" href="/order-policy.css?v=1">
<link rel="stylesheet" href="/brand-system.css?v=1">
<link rel="stylesheet" href="/research.css?v=1">
<script src="/brand-shell.js?v=1" defer></script>
<link rel="stylesheet" href="/motion.css?v=2">
<script src="/motion.js?v=2" defer></script>'''

def schema_json(value):
    return json.dumps(value, ensure_ascii=False, indent=2)

def head(title, description, canonical, image, page_type, crumbs):
    page = {
        '@context': 'https://schema.org',
        '@type': page_type,
        '@id': canonical,
        'url': canonical,
        'name': title,
        'description': description,
        'isPartOf': {'@type': 'WebSite', 'name': 'Nevisan Tea', 'url': BASE + '/'},
        'dateModified': REVIEWED,
        'image': image
    }
    breadcrumb = {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': index + 1, 'name': name, 'item': url}
            for index, (name, url) in enumerate(crumbs)
        ]
    }
    return f'''<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description, quote=True)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{escape(title, quote=True)}">
<meta property="og:description" content="{escape(description, quote=True)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Nevisan Tea">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title, quote=True)}">
<meta name="twitter:description" content="{escape(description, quote=True)}">
<meta name="twitter:image" content="{image}">
<meta name="theme-color" content="#15271b">
{HEAD_LINKS}
<script type="application/ld+json">
{schema_json(page)}
</script>
<script type="application/ld+json">
{schema_json(breadcrumb)}
</script>
</head>'''

def brew_sentence(product):
    brew = product['brew']
    leaves = brew['leaves'] if 'per cup' in brew['leaves'] else brew['leaves'] + ' per cup'
    return f"{leaves} at {brew['water']} for {brew['time']}"

def product_links(handles):
    parts = []
    for handle in handles:
        product = BY_HANDLE[handle]
        parts.append(f'<a href="/products/{handle}/">{escape(product["name"])}</a>')
    return ', '.join(parts)

def study_card(study, number):
    links = [f'<a href="{escape(study["url"], quote=True)}" target="_blank" rel="noopener">{escape(study["url_label"])} ↗</a>']
    if study.get('doi'):
        links.append(f'<a href="https://doi.org/{escape(study["doi"], quote=True)}" target="_blank" rel="noopener">DOI ↗</a>')
    if study.get('pmid'):
        links.append(f'<a href="https://pubmed.ncbi.nlm.nih.gov/{escape(study["pmid"], quote=True)}/" target="_blank" rel="noopener">PMID {escape(study["pmid"])} ↗</a>')
    return f'''<article class="research-study" aria-labelledby="study-{number}-title">
<p class="research-tag">{escape(study['tag'])}</p>
<h3 id="study-{number}-title">{escape(study['title'])}</h3>
<div class="study-block"><h4>What was tested</h4><p>{escape(study['design'])}</p></div>
<div class="study-block"><h4>What the study reported</h4><p>{escape(study['finding'])}</p></div>
<div class="study-block study-limits"><h4>What it does not establish</h4><p>{escape(study['limits'])}</p></div>
<p class="study-links">{' · '.join(links)}</p>
<p class="study-citation">{escape(study['citation'])}</p>
</article>'''

def citation_item(study):
    links = [f'<a href="{escape(study["url"], quote=True)}" target="_blank" rel="noopener">Source</a>']
    if study.get('doi'):
        doi = escape(study['doi'])
        links.append(f'<a href="https://doi.org/{escape(study["doi"], quote=True)}" target="_blank" rel="noopener">doi:{doi}</a>')
    return f'<li><p>{escape(study["citation"])}</p><p class="citation-links">{" · ".join(links)}</p></li>'

def detail_page(item):
    slug = item['slug']
    canonical = f'{BASE}/research/{slug}/'
    image = BASE + item['image']
    crumbs = [('Home', BASE + '/'), ('Ingredient research', BASE + '/research/'), (item['h1'], canonical)]
    product = BY_HANDLE[item['product_handles'][0]]
    facts = f'''<dl class="research-facts">
<div><dt>Blends on this page</dt><dd>{product_links(item['product_handles'])}</dd></div>
<div><dt>Ingredients</dt><dd>{escape(product['ingredients'])}</dd></div>
<div><dt>Brewing</dt><dd>{escape(brew_sentence(product))}</dd></div>
<div><dt>Caffeine</dt><dd>This blend contains caffeine; the amount depends on the leaf, serving size and how you brew it.</dd></div>
</dl>'''
    further = ''
    if item.get('further_reading'):
        further = '<section class="research-further" aria-labelledby="further-title"><h2 id="further-title">Further reading</h2><ul>' + ''.join(
            f'<li><a href="{escape(link["url"], quote=True)}" target="_blank" rel="noopener">{escape(link["label"])} ↗</a></li>'
            for link in item['further_reading']) + '</ul></section>'
    return f'''<!DOCTYPE html>
<html lang="en">
{head(item['title'], item['description'], canonical, image, 'WebPage', crumbs)}
<body class="brand-unified premium-site">
<main id="main-content" class="research-page">
<nav class="research-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><a href="/research/">Ingredient research</a><span aria-hidden="true">/</span><span aria-current="page">{escape(item['name'])}</span></nav>
<header class="research-hero">
<div class="research-hero__copy">
<p class="lux-eyebrow">INGREDIENT RESEARCH</p>
<h1>{escape(item['h1'])}</h1>
<p class="research-lede">{escape(item['lede'])}</p>
<p class="research-meta"><strong>Studied area:</strong> {escape(item['focus'])}<br><span>Reviewed {REVIEWED_LABEL}. The studies concern the ingredient or preparation named below, not a clinical test of this Nevisan blend.</span></p>
</div>
<figure class="research-hero__media">
<img src="{escape(item['image'], quote=True)}" width="640" height="640" alt="{escape(item['image_alt'], quote=True)}" fetchpriority="high">
</figure>
</header>
<section class="research-takeaway" aria-labelledby="takeaway-title">
<p class="lux-eyebrow">IN SHORT</p>
<h2 id="takeaway-title">What this evidence can and cannot support</h2>
<p>{escape(item['takeaway'])}</p>
<p class="research-badge">{escape(item['evidence_label'])}</p>
</section>
<section class="research-studies" aria-labelledby="studies-title">
<p class="lux-eyebrow">THE STUDIES</p>
<h2 id="studies-title">What was studied</h2>
<p>Two references are summarised here. The original papers are linked in full so you can check the wording, population and preparation yourself.</p>
{''.join(study_card(study, index + 1) for index, study in enumerate(item['studies']))}
</section>
<section class="research-cup" aria-labelledby="cup-title">
<p class="lux-eyebrow">IN THE CUP</p>
<h2 id="cup-title">How {escape(item['name'].lower())} is used in the cup</h2>
{''.join(f'<p>{escape(paragraph)}</p>' for paragraph in item['cup_paragraphs'])}
{facts}
<p class="research-cta"><a class="research-button" href="/products/{item['product_handles'][0]}/">See the blend</a><a class="research-button research-button--ghost" href="/research/">All ingredient research</a></p>
</section>
<section class="research-citations" aria-labelledby="citations-title">
<h2 id="citations-title">Citations</h2>
<ol>{''.join(citation_item(study) for study in item['studies'])}</ol>
</section>
{further}
<aside class="research-notice" aria-label="Important limits">{escape(DATA['disclaimer'])}</aside>
</main>
</body>
</html>'''

def index_page():
    canonical = f'{BASE}/research/'
    image = BASE + DATA['ingredients'][0]['image']
    crumbs = [('Home', BASE + '/'), ('Ingredient research', canonical)]
    cards = ''.join(f'''<li class="research-card"><a href="/research/{item['slug']}/">
<img src="{escape(item['image'], quote=True)}" width="640" height="640" alt="{escape(item['image_alt'], quote=True)}" loading="lazy">
<div class="research-card__copy"><span class="research-tag">{escape(item['evidence_label'])}</span><h3>{escape(item['name'])} <em>{escape(item['latin'])}</em></h3><p>{escape(item['takeaway'])}</p><span class="research-card__link">Read the {escape(item['name'].lower())} research →</span></div>
</a></li>''' for item in DATA['ingredients'])
    principles = ''.join(f'<div class="research-principle"><h2>{escape(item["title"])}</h2><p>{escape(item["text"])}</p></div>' for item in DATA['index']['principles'])
    return f'''<!DOCTYPE html>
<html lang="en">
{head(DATA['index']['title'], DATA['index']['description'], canonical, image, 'CollectionPage', crumbs)}
<body class="brand-unified premium-site">
<main id="main-content" class="research-page">
<nav class="research-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Ingredient research</span></nav>
<header class="research-hub-hero">
<p class="lux-eyebrow">INGREDIENT RESEARCH LIBRARY</p>
<h1>{escape(DATA['index']['h1'])}</h1>
<p class="research-lede">{escape(DATA['index']['lede'])}</p>
<p class="research-meta">Reviewed {REVIEWED_LABEL}. Eight ingredient dossiers, each with two references, the preparation tested and a plain statement of the limits.</p>
</header>
<section class="research-principles" aria-labelledby="principles-title">
<div class="research-section-head"><p class="lux-eyebrow">HOW TO READ THIS LIBRARY</p><h2 id="principles-title">Three rules we apply to every entry</h2></div>
<div class="research-principle-grid">{principles}</div>
</section>
<section aria-labelledby="ingredients-title">
<div class="research-section-head"><p class="lux-eyebrow">THE DOSSIERS</p><h2 id="ingredients-title">Eight ingredients, two references each</h2><p>Choose an ingredient to see what researchers tested, what they reported and what the findings do not establish.</p></div>
<ul class="research-grid">{cards}</ul>
</section>
<section class="research-flavour" aria-labelledby="flavour-title">
<h2 id="flavour-title">{escape(DATA['index']['flavour_heading'])}</h2>
<p>{escape(DATA['index']['flavour_note'])}</p>
<a class="research-button" href="/research/green-tea/">Read the green-tea research</a>
</section>
<aside class="research-notice" aria-label="Important limits">{escape(DATA['disclaimer'])}</aside>
</main>
</body>
</html>'''

def update_sitemap():
    path = ROOT / 'sitemap.xml'
    text = path.read_text(encoding='utf-8')
    text = re.sub(r'\s*<url>\s*<loc>https://nevisan\.in/research/.*?</url>', '', text, flags=re.S)
    entries = ['''  <url>
    <loc>https://nevisan.in/research/</loc>
    <lastmod>{date}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.7</priority>
  </url>'''.format(date=REVIEWED)]
    for item in DATA['ingredients']:
        entries.append('''  <url>
    <loc>https://nevisan.in/research/{slug}/</loc>
    <lastmod>{date}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.6</priority>
  </url>'''.format(slug=item['slug'], date=REVIEWED))
    text = text.replace('</urlset>', '\n'.join(entries) + '\n</urlset>')
    path.write_text(text, encoding='utf-8')

def main():
    target = ROOT / 'research'
    target.mkdir(exist_ok=True)
    (target / 'index.html').write_text(index_page(), encoding='utf-8')
    for item in DATA['ingredients']:
        folder = target / item['slug']
        folder.mkdir(exist_ok=True)
        (folder / 'index.html').write_text(detail_page(item), encoding='utf-8')
    update_sitemap()
    print(f"Wrote {len(DATA['ingredients']) + 1} research pages and updated sitemap.xml.")

if __name__ == '__main__':
    main()
