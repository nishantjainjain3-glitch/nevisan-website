"""Normalize structured data and social metadata on core content pages.

Idempotent: safe to re-run after the page markup has already been normalized.
"""
from html import unescape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://nevisan.in/'
IMAGE = 'https://nevisan.in/hero-bg.jpg'
ORGANIZATION = {'@type': 'Organization', 'name': 'Nevisan Tea', 'url': BASE}
WEBSITE = {'@type': 'WebSite', 'name': 'Nevisan Tea', 'url': BASE}

PAGE_ENTITIES = [
    ('bulk/index.html', 'WebPage', 'Bulk & Wholesale'),
    ('journal/index.html', 'CollectionPage', 'Journal'),
    ('compare/index.html', 'CollectionPage', 'Compare teas'),
    ('faq/index.html', 'WebPage', 'FAQ'),
    ('how-to-brew/index.html', 'WebPage', 'How to brew'),
    ('locations/index.html', 'WebPage', 'Where to buy'),
    ('quiz/index.html', 'WebPage', 'Tea finder quiz'),
    ('privacy-policy.html', 'WebPage', 'Privacy Policy'),
    ('terms-of-service.html', 'WebPage', 'Terms of Service'),
    ('reviews/index.html', 'CollectionPage', 'Customer Reviews'),
]
BREADCRUMB_ONLY = [
    ('contact.html', 'Contact'),
]
SOCIAL_PAGES = [
    'bulk/index.html',
    'journal/index.html',
    'compare/index.html',
    'how-to-brew/index.html',
]
POLICY_PAGES = [
    'privacy-policy.html',
    'terms-of-service.html',
]
REVIEWS_PAGE = 'reviews/index.html'
BLOCK_RE = re.compile(r'^[ \t]*<script type="application/ld\+json">.*?</script>[ \t]*\n?', re.S | re.M)


def escape_attr(value):
    return value.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def read_page(rel):
    path = ROOT / rel
    raw = path.read_bytes()
    if raw.startswith(b'\xef\xbb\xbf'):
        raise ValueError(f'{rel}: unexpected UTF-8 BOM')
    text = raw.decode('utf-8')
    crlf = '\r\n' in text
    if crlf:
        text = text.replace('\r\n', '\n')
        if '\r' in text:
            raise ValueError(f'{rel}: unexpected mixed line endings')
    return path, text, crlf


def write_page(path, text, crlf):
    data = text.replace('\n', '\r\n') if crlf else text
    path.write_bytes(data.encode('utf-8'))


def split_head(text):
    start = text.index('<head>') + len('<head>')
    end = text.index('</head>', start)
    return text[:start], text[start:end], text[end:]


def page_metadata(head):
    title = unescape(re.search(r'<title>(.*?)</title>', head, re.S)[1])
    description = unescape(re.search(r'<meta name="description" content="([^"]*)">', head)[1])
    canonical = re.search(r'<link rel="canonical" href="([^"]+)">', head)[1]
    return title, description, canonical


def block(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + '\n</script>\n'


def page_block(page_type, canonical, title, description):
    return {
        '@context': 'https://schema.org',
        '@type': page_type,
        '@id': canonical,
        'url': canonical,
        'name': title,
        'description': description,
        'image': IMAGE,
        'publisher': dict(ORGANIZATION),
        'isPartOf': dict(WEBSITE),
    }


def breadcrumb_block(canonical, label):
    return {
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE},
            {'@type': 'ListItem', 'position': 2, 'name': label, 'item': canonical},
        ],
    }


def block_data(raw):
    inner = re.search(r'<script[^>]*>(.*?)</script>', raw, re.S)[1]
    return json.loads(inner)


def replaceable(data, canonical, breadcrumb_only):
    if data.get('@type') == 'BreadcrumbList':
        return True
    if breadcrumb_only:
        return False
    return data.get('@type') in ('WebPage', 'CollectionPage') and data.get('url') == canonical


def normalize_page(rel, page_type, label, breadcrumb_only=False):
    path, text, crlf = read_page(rel)
    before, head, after = split_head(text)
    title, description, canonical = page_metadata(head)
    generated = ''
    if page_type:
        generated += block(page_block(page_type, canonical, title, description))
    generated += block(breadcrumb_block(canonical, label))

    matches = list(BLOCK_RE.finditer(head))
    replaceable_matches = [m for m in matches if replaceable(block_data(m.group(0)), canonical, breadcrumb_only)]
    if replaceable_matches:
        pieces = []
        cursor = 0
        first = True
        for match in replaceable_matches:
            pieces.append(head[cursor:match.start()])
            if first:
                pieces.append(generated)
                first = False
            cursor = match.end()
        pieces.append(head[cursor:])
        head = ''.join(pieces)
    else:
        if rel == REVIEWS_PAGE:
            anchor = '\n\n  <link rel="icon" type="image/x-icon" href="/favicon.ico">'
            if anchor not in head:
                raise ValueError(f'{rel}: reviews anchor not found')
            head = head.replace(anchor, '\n\n' + generated.rstrip('\n') + anchor, 1)
        else:
            preserved = []
            for match in matches:
                data = block_data(match.group(0))
                if data.get('@type') in ('FAQPage', 'LocalBusiness', 'Organization'):
                    preserved.append(match)
            if len(preserved) != 1:
                raise ValueError(f'{rel}: expected one preserved JSON-LD block, found {len(preserved)}')
            end = preserved[0].end()
            head = head[:end] + generated + head[end:]

    if rel in SOCIAL_PAGES and 'property="og:image"' not in head:
        anchor = '<meta property="og:type" content="website">\n'
        if anchor not in head:
            raise ValueError(f'{rel}: og:type anchor not found')
        head = head.replace(anchor, anchor + '    <meta property="og:image" content="' + IMAGE + '">\n', 1)

    if rel in POLICY_PAGES:
        head, count = re.subn(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="' + escape_attr(title) + '">', head, count=1)
        if count != 1:
            raise ValueError(f'{rel}: twitter:title not found')
        head, count = re.subn(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="' + escape_attr(description) + '">', head, count=1)
        if count != 1:
            raise ValueError(f'{rel}: twitter:description not found')

    if rel == REVIEWS_PAGE and 'name="twitter:title"' not in head:
        anchor = '  <meta name="twitter:card" content="summary_large_image">\n'
        if anchor not in head:
            raise ValueError(f'{rel}: twitter:card anchor not found')
        added = (anchor
                 + '  <meta name="twitter:title" content="' + escape_attr(title) + '">\n'
                 + '  <meta name="twitter:description" content="' + escape_attr(description) + '">\n')
        head = head.replace(anchor, added, 1)

    return path, before + head + after, crlf


def remove_empty_home_graph():
    path, text, crlf = read_page('index.html')
    old = ('</script>\n\n<script type="application/ld+json">{\n'
           '  "@context": "https://schema.org",\n'
           '  "@graph": []\n'
           '}</script>\n\n<link rel="preconnect" href="https://fonts.googleapis.com">')
    new = '</script>\n\n<link rel="preconnect" href="https://fonts.googleapis.com">'
    if old in text:
        text = text.replace(old, new, 1)
    else:
        empty = re.search(r'<script[^>]*type="application/ld\+json"[^>]*>\s*\{\s*"@context":\s*"https://schema\.org",\s*"@graph":\s*\[\]\s*\}\s*</script>', text)
        if empty:
            raise ValueError('index.html: empty @graph block has an unexpected layout')
    return path, text, crlf


def build():
    changed = []
    path, text, crlf = remove_empty_home_graph()
    if path.read_bytes() != (text.replace('\n', '\r\n') if crlf else text).encode('utf-8'):
        write_page(path, text, crlf)
        changed.append('index.html')
    for rel, page_type, label in PAGE_ENTITIES:
        path, text, crlf = normalize_page(rel, page_type, label)
        if path.read_bytes() != (text.replace('\n', '\r\n') if crlf else text).encode('utf-8'):
            write_page(path, text, crlf)
            changed.append(rel)
    for rel, label in BREADCRUMB_ONLY:
        path, text, crlf = normalize_page(rel, None, label, breadcrumb_only=True)
        if path.read_bytes() != (text.replace('\n', '\r\n') if crlf else text).encode('utf-8'):
            write_page(path, text, crlf)
            changed.append(rel)
    return changed


if __name__ == '__main__':
    updated = build()
    print('Normalized content schema:', ', '.join(updated) if updated else 'already current')
