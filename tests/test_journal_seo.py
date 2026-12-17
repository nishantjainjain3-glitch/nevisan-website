"""Keep journal snippets, linked facts and structured data aligned with the page."""
from datetime import date, datetime
from pathlib import Path
from html import unescape
from html.parser import HTMLParser
import importlib.util
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUIDES = json.loads((ROOT/'content/journal-guides.json').read_text(encoding='utf-8'))
PRODUCTS = {p['handle']:p for p in json.loads((ROOT/'content/product-catalog.json').read_text(encoding='utf-8'))['products']}
spec = importlib.util.spec_from_file_location('seo', ROOT/'scripts/audit_seo.py')
seo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seo)

class Head(HTMLParser):
    def __init__(self):
        super().__init__(); self.meta={}
    def handle_starttag(self, tag, attrs):
        data=dict(attrs)
        if tag=='meta': self.meta[data.get('property',data.get('name',''))]=data.get('content')

class JournalSeoTests(unittest.TestCase):
    def test_social_and_article_metadata_match_visible_article_and_image(self):
        for page in (ROOT/'journal').glob('*/index.html'):
            with self.subTest(page=page.parent.name):
                text=page.read_text(encoding='utf-8'); head=Head(); head.feed(text)
                title=unescape(re.sub('<[^>]+>','',re.search(r'<h1\b[^>]*>(.*?)</h1>',text,re.S)[1]))
                canonical='https://nevisan.in/journal/'+page.parent.name+'/'
                image='https://nevisan.in'+re.search(r'<figure class="journal-cover">.*?\bsrc="([^"]+)"',text,re.S)[1]
                entities=[json.loads(raw) for raw in re.findall(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',text,re.S)]
                article=[o for o in entities if o.get('@type') in ['Article','BlogPosting']]
                self.assertEqual(len(article),1)
                self.assertEqual(article[0]['headline'],title)
                self.assertEqual(article[0]['mainEntityOfPage']['@id'],canonical)
                self.assertEqual(article[0]['image'],image)
                self.assertEqual(head.meta['og:title'],title)
                self.assertEqual(head.meta['twitter:title'],title)
                self.assertEqual(head.meta['og:image'],image)
                for entity in entities:
                    if entity.get('@type')=='BreadcrumbList':
                        self.assertEqual(entity['itemListElement'][-1]['item'],canonical)

    def test_every_article_has_normalized_blogposting_and_breadcrumb_schema(self):
        self.assertTrue((ROOT/'nevisan-logo.jpeg').is_file())
        for page in sorted((ROOT/'journal').glob('*/index.html')):
            with self.subTest(page=page.parent.name):
                text=page.read_text(encoding='utf-8'); slug=page.parent.name; head=Head(); head.feed(text)
                canonical='https://nevisan.in/journal/'+slug+'/'
                blocks=re.findall(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',text,re.S)
                self.assertEqual(text.count('application/ld+json'),2)
                self.assertEqual(len(blocks),2)
                self.assertEqual(text.count('application/ld+json',0,text.find('</head>')),2)
                article,breadcrumb=[json.loads(raw) for raw in blocks]
                self.assertEqual(article['@type'],'BlogPosting')
                self.assertEqual(breadcrumb['@type'],'BreadcrumbList')
                title=unescape(re.sub('<[^>]+>','',re.search(r'<h1\b[^>]*>(.*?)</h1>',text,re.S)[1]))
                description=head.meta['description']
                cover=re.search(r'<figure class="journal-cover">.*?\bsrc="([^"]+)"',text,re.S)[1]
                image='https://nevisan.in'+cover
                self.assertTrue((ROOT/cover.lstrip('/')).is_file())
                self.assertEqual(article['headline'],title)
                self.assertEqual(article['description'],description)
                self.assertEqual(head.meta['og:description'],description)
                self.assertEqual(head.meta['twitter:description'],description)
                self.assertEqual(article['image'],image)
                self.assertEqual(article['mainEntityOfPage'],{'@type':'WebPage','@id':canonical})
                self.assertEqual(head.meta['og:url'],canonical)
                self.assertEqual(re.search(r'<link rel="canonical" href="([^"]+)">',text)[1],canonical)
                self.assertEqual(article['author'],{'@type':'Organization','name':'Nevisan Tea','url':'https://nevisan.in/'})
                self.assertEqual(article['publisher'],{'@type':'Organization','name':'Nevisan Tea','logo':{'@type':'ImageObject','url':'https://nevisan.in/nevisan-logo.jpeg'}})
                self.assertNotIn('url',article)
                self.assertNotIn('articleSection',article)
                byline=re.search(r'<p class="journal-meta">(.*?)</p>',text,re.S)[1]
                stamp=re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})">(.*?)</time>',byline)
                self.assertIsNotNone(stamp)
                self.assertEqual(datetime.strptime(stamp[2],'%d %B %Y').date().isoformat(),stamp[1])
                self.assertEqual(article['dateModified'],stamp[1])
                if 'datePublished' in article:
                    published=article['datePublished']
                    self.assertEqual(date.fromisoformat(published).isoformat(),published)
                    self.assertLessEqual(published,article['dateModified'])
                self.assertEqual(breadcrumb['itemListElement'],[
                    {'@type':'ListItem','position':1,'name':'Home','item':'https://nevisan.in/'},
                    {'@type':'ListItem','position':2,'name':'Journal','item':'https://nevisan.in/journal/'},
                    {'@type':'ListItem','position':3,'name':title,'item':canonical},
                ])

    def test_rewritten_guides_show_catalog_facts_attribution_and_useful_next_links(self):
        hub=(ROOT/'journal/index.html').read_text(encoding='utf-8')
        for guide in GUIDES['guides']:
            with self.subTest(slug=guide['slug']):
                text=(ROOT/'journal'/guide['slug']/'index.html').read_text(encoding='utf-8')
                main=re.search(r'<main\b.*?</main>',text,re.S)[0]
                product=PRODUCTS[guide['product']]
                visible=unescape(re.sub('<[^>]+>',' ',main))
                for fact in [product['ingredients'],product['brew']['water'],product['brew']['leaves'],product['brew']['time'],'50g · MRP ₹499','Contains caffeine']:
                    self.assertIn(fact,visible)
                self.assertIn('AI assistance',visible)
                self.assertIn(f'datetime="{GUIDES["updated"]}"',main)
                self.assertIn('/contact.html',main)
                self.assertIn('/compare/',main)
                for related in guide['related']: self.assertIn('/journal/'+related+'/',main)
                self.assertIn(guide['title'].replace('&','&amp;'),hub)

    def test_health_and_cold_preparation_limits_are_sourced(self):
        pcos=(ROOT/'journal/pcos-spearmint-tea-daily-routine/index.html').read_text(encoding='utf-8')
        self.assertIn('https://pubmed.ncbi.nlm.nih.gov/19585478/',pcos)
        self.assertIn('no statistically significant improvement',pcos)
        self.assertIn('did not test Nevisan',pcos)
        cold=(ROOT/'journal/cold-brew-green-tea-guide/index.html').read_text(encoding='utf-8')
        self.assertIn('www.ua-bw.de',cold)
        self.assertIn('does not establish a tested cold-infusion time',cold)
        iced=(ROOT/'journal/cold-brew-lemongrass-iced-tea/index.html').read_text(encoding='utf-8')
        self.assertIn('It is not a cold-infusion recipe',iced)

    def test_audit_rejects_stray_quote_fragments_in_meta_tags(self):
        parser=seo.Metadata()
        parser.feed('<meta property="og:title" content="A beginner"s Guide">')
        self.assertTrue(parser.meta_errors)
        parser=seo.Metadata()
        parser.feed('<meta property="og:title" content="A beginner&#x27;s guide">')
        self.assertEqual(parser.meta_errors,[])
