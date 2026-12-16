"""Inject the Nevisan email-capture popup into every customer page.

Mirrors sync_order_policy.py: a marked block is replaced in place, so the
script is idempotent and safe to re-run after editing the component.

Assets:
  assets/email-capture.css          styles (split from components/email-capture.html)
  assets/email-capture.js           behaviour (split from components/email-capture.html)
  components/email-capture-markup.html  markup block injected into each page
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START, END = '<!-- nevisan-email-capture:start -->', '<!-- nevisan-email-capture:end -->'
SKIP_DIRS = {'.git', '.agents', 'node_modules', '.netlify', 'wacrm'}
CSS_TAG = '<link rel="stylesheet" href="/assets/email-capture.css?v=1">'
JS_TAG = '<script src="/assets/email-capture.js?v=1" defer></script>'


def main():
    markup = (ROOT / 'components/email-capture-markup.html').read_text(encoding='utf-8').strip()
    block = START + markup + END

    pages = 0
    for path in sorted(ROOT.rglob('*.html')):
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        html = path.read_text(encoding='utf-8')
        if '<main' not in html and path != ROOT / 'index.html':
            continue

        # 1. Remove any previous injection.
        if START in html:
            import re
            html = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '', html, flags=re.S)

        # 2. Stylesheet in <head>.
        if CSS_TAG not in html:
            html = html.replace('</head>', CSS_TAG + '\n</head>', 1)

        # 3. Markup before the shared brand footer (falls back to <footer> / </body>).
        position = html.rfind('<!-- nevisan-brand-footer:start -->')
        if position == -1:
            position = html.rfind('<footer')
        if position == -1:
            position = html.rfind('</body>')
        html = html[:position] + block + '\n' + html[position:]

        # 4. Behaviour before </body>.
        if JS_TAG not in html:
            html = html.replace('</body>', JS_TAG + '\n</body>', 1)

        path.write_text(html, encoding='utf-8')
        pages += 1

    print(f'Email capture injected into {pages} customer pages.')


if __name__ == '__main__':
    main()
