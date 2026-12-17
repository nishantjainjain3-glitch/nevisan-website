"""Keep structured data and social metadata on content pages normalized and aligned."""
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import importlib.util
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('normalize_content_schema', ROOT / 'scripts/normalize_content_schema.py')
normalizer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(normalizer)

BASE = 'https://nevisan.in/'
IMAGE = 'https://nevisan.in/hero-bg.jpg'
ORGANIZATION = {'@type': 'Organization', 'name': 'Nevisan Tea', 'url': BASE}
WEBSITE = {'@type': 'WebSite', 'name': 'Nevisan Tea', 'url': BASE}
PAGES = {
    'bulk/index.html': ('WebPage', 'Bulk & Wholesale'),
    'journal/index.html': ('CollectionPage', 'Journal'),
    'compare/index.html': ('CollectionPage', 'Compare teas'),
    'faq/index.html': ('WebPage', 'FAQ'),
    'how-to-brew/index.html': ('WebPage', 'How to brew'),
    'locations/index.html': ('WebPage', 'Where to buy'),
    'quiz/index.html': ('WebPage', 'Tea finder quiz'),
    'privacy-policy.html': ('WebPage', 'Privacy Policy'),
    'terms-of-service.html': ('WebPage', 'Terms of Service'),
    'reviews/index.html': ('CollectionPage', 'Customer Reviews'),
}
BREADCRUMB_ONLY = {'contact.html': 'Contact'}
EXPECTED_TYPES = {
    'index.html': ['@graph'],
    'bulk/index.html': ['Organization', 'WebPage', 'BreadcrumbList'],
    'journal/index.html': ['Organization', 'CollectionPage', 'BreadcrumbList'],
    'compare/index.html': ['CollectionPage', 'BreadcrumbList'],
    'faq/index.html': ['FAQPage', 'WebPage', 'BreadcrumbList'],
    'how-to-brew/index.html': ['WebPage', 'BreadcrumbList'],
    'locations/index.html': ['WebPage', 'BreadcrumbList'],
    'quiz/index.html': ['WebPage', 'BreadcrumbList'],
    'contact.html': ['LocalBusiness', 'BreadcrumbList'],
    'privacy-policy.html': ['WebPage', 'BreadcrumbList'],
    'terms-of-service.html': ['WebPage', 'BreadcrumbList'],
    'reviews/index.html': ['CollectionPage', 'BreadcrumbList'],
}
TWITTER_ALIGNED = {'privacy-policy.html', 'terms-of-service.html', 'reviews/index.html'}
BLOCK_RE = re.compile(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', re.S)


class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == 'meta':
            self.meta[data.get('property', data.get('name', ''))] = data.get('content')


def read_page(rel):
    text = (ROOT / rel).read_text(encoding='utf-8')
    head_html = text[:text.index('</head>')]
    parser = Head()
    parser.feed(head_html)
    title = unescape(re.search(r'<title>(.*?)</title>', head_html, re.S)[1])
    description = parser.meta['description']
    if rel == 'index.html':
        canonical = BASE
    else:
        canonical = re.search(r'<link rel="canonical" href="([^"]+)">', head_html)[1]
    return text, head_html, parser.meta, title, description, canonical


def entities(text):
    return [json.loads(raw) for raw in BLOCK_RE.findall(text)]


class ContentSchemaTests(unittest.TestCase):
    def test_page_entities_and_breadcrumbs_are_normalized(self):
        for rel, (page_type, label) in PAGES.items():
            with self.subTest(page=rel):
                text, head_html, meta, title, description, canonical = read_page(rel)
                self.assertEqual(len(entities(text)), len(entities(head_html)), 'JSON-LD must stay inside <head>')
                items = entities(text)
                pages = [item for item in items if item.get('@type') == page_type]
                self.assertEqual(len(pages), 1)
                self.assertEqual(pages[0], {
                    '@context': 'https://schema.org',
                    '@type': page_type,
                    '@id': canonical,
                    'url': canonical,
                    'name': title,
                    'description': description,
                    'image': IMAGE,
                    'publisher': ORGANIZATION,
                    'isPartOf': WEBSITE,
                })
                breadcrumbs = [item for item in items if item.get('@type') == 'BreadcrumbList']
                self.assertEqual(breadcrumbs, [{
                    '@context': 'https://schema.org',
                    '@type': 'BreadcrumbList',
                    'itemListElement': [
                        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE},
                        {'@type': 'ListItem', 'position': 2, 'name': label, 'item': canonical},
                    ],
                }])
                self.assertEqual(meta['og:url'], canonical)
                self.assertEqual(meta['og:title'], title)
                self.assertEqual(meta['twitter:title'], title)
                self.assertEqual(meta['og:image'], IMAGE)
                self.assertEqual(meta['twitter:image'], IMAGE)
                if rel in TWITTER_ALIGNED:
                    self.assertEqual(meta['twitter:description'], description)

    def test_contact_keeps_local_business_and_adds_only_breadcrumb(self):
        text, head_html, meta, title, description, canonical = read_page('contact.html')
        self.assertEqual(len(entities(text)), len(entities(head_html)))
        items = entities(text)
        self.assertEqual([item.get('@type') for item in items], EXPECTED_TYPES['contact.html'])
        local = items[0]
        self.assertEqual(local['name'], 'Nevisan Tea')
        self.assertEqual(local['url'], canonical)
        self.assertEqual(local['telephone'], '+91-9864245687')
        self.assertEqual(local['priceRange'], '₹₹')
        self.assertIn('sameAs', local)
        self.assertEqual(items[1], {
            '@context': 'https://schema.org',
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE},
                {'@type': 'ListItem', 'position': 2, 'name': 'Contact', 'item': canonical},
            ],
        })
        self.assertEqual(meta['og:image'], IMAGE)
        self.assertEqual(meta['twitter:image'], IMAGE)

    def test_reviews_collection_has_no_rating_or_review_entities(self):
        text, head_html, meta, title, description, canonical = read_page('reviews/index.html')
        self.assertEqual([item.get('@type') for item in entities(text)], EXPECTED_TYPES['reviews/index.html'])
        serialized = json.dumps(entities(text), ensure_ascii=False)
        for key in ('AggregateRating', 'Rating', 'Review', 'ratingValue', 'reviewCount', 'aggregateRating', 'review'):
            self.assertNotIn(f'"{key}"', serialized)
        self.assertEqual(meta['twitter:title'], title)
        self.assertEqual(meta['twitter:description'], description)

    def test_preserved_blocks_remain_on_faq_and_library_pages(self):
        for rel in ('bulk/index.html', 'journal/index.html', 'faq/index.html'):
            with self.subTest(page=rel):
                text, head_html, *_ = read_page(rel)
                self.assertEqual(len(entities(text)), len(entities(head_html)))
                items = entities(text)
                self.assertEqual([item.get('@type') for item in items], EXPECTED_TYPES[rel])
                preserved = items[0]
                self.assertEqual(preserved.get('name'), 'Nevisan Tea' if rel != 'faq/index.html' else preserved.get('name'))
                if rel == 'faq/index.html':
                    self.assertTrue(preserved['mainEntity'])
                else:
                    self.assertIn('url', preserved)

    def test_home_has_only_the_populated_graph(self):
        text, head_html, *_ = read_page('index.html')
        self.assertEqual(len(entities(text)), 1)
        self.assertEqual(len(entities(head_html)), 1)
        self.assertEqual(text.count('"@graph": []'), 0)
        graph = entities(text)[0]['@graph']
        self.assertTrue(graph)
        self.assertTrue(any(item.get('@type') == 'Organization' for item in graph))
        self.assertTrue(any(item.get('@type') == 'WebSite' for item in graph))

    def test_normalizer_is_idempotent(self):
        self.assertEqual(normalizer.build(), [])


if __name__ == '__main__':
    unittest.main()
