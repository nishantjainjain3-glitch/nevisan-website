"""Check that every link and price in marketing/acquisition-kit.md is real.

Fails if the kit mentions a local page that does not exist, an external link
that is not one of the verified destinations, or a price that disagrees with
content/product-catalog.json.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / 'marketing' / 'acquisition-kit.md'

VERIFIED_HOSTS = {
    'nevisan.in', 'www.nevisan.in', 'wa.me', 'instagram.com', 'www.instagram.com',
    'maps.google.com', 'www.google.com', 'amazon.in', 'www.amazon.in',
    'flipkart.com', 'www.flipkart.com',
}

errors = []
text = KIT.read_text(encoding='utf-8')

for url in sorted(set(re.findall(r'https?://[^\s)<>"`]+', text))):
    url = url.rstrip('.,')
    parts = urlsplit(url)
    if parts.netloc not in VERIFIED_HOSTS:
        errors.append(f'unverified host: {url}')
        continue
    if parts.netloc in {'nevisan.in', 'www.nevisan.in'}:
        target = ROOT / parts.path.lstrip('/')
        if parts.path.endswith('/'):
            target /= 'index.html'
        if parts.path and not target.exists():
            errors.append(f'missing local page: {url}')

catalog = json.loads((ROOT / 'content/product-catalog.json').read_text(encoding='utf-8'))['products']
prices = {p['price'] for p in catalog}
for mentioned in re.findall(r'₹([\d,]+)', text):
    value = int(mentioned.replace(',', ''))
    if value not in prices and value not in {1399, 100}:  # 3-pack and referral credit
        errors.append(f'price not in catalog: ₹{mentioned}')

if not text.count('₹499') >= 2:
    errors.append('expected the ₹499 single-pouch price to appear')

for error in errors:
    print('FAIL', error)
print('OK: every link and price in the kit is verified' if not errors else f'{len(errors)} problem(s)')
sys.exit(1 if errors else 0)
