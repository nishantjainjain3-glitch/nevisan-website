"""Sanity-check the printable cards: text and QR must stay inside the card.

Run after scripts/build_share_assets.py. Layout is checked geometrically
because it is easy to regress silently when copy changes.
"""
from pathlib import Path
import subprocess
import sys

import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parents[1] / 'share' / 'print'
# Card geometry mirrors scripts/build_share_assets.py (A5 landscape, centred).
PAGE_W, PAGE_H = 595.28, 841.89
CARD_W, CARD_H = 148 * 72 / 25.4, 105 * 72 / 25.4
MARGIN_X = (PAGE_W - CARD_W) / 2

failures = 0
for pdf in sorted(ROOT.glob('*.pdf')):
    document = pdfium.PdfDocument(str(pdf))
    page = document[0]
    width, height = page.get_size()
    for index, (x0, y0) in enumerate([(MARGIN_X, PAGE_H / 2 + 10 * 72 / 25.4), (MARGIN_X, 25 * 72 / 25.4)]):
        for item in page.get_objects():
            bounds = item.get_bounds()
            if bounds is None:
                continue
            left, bottom, right, top = bounds
            # Only judge content that starts inside this card.
            if not (x0 <= left <= x0 + CARD_W and y0 <= bottom <= y0 + CARD_H):
                continue
            if right > x0 + CARD_W - 2 or top > y0 + CARD_H - 2 or left < x0 - 0.5 or bottom < y0 - 0.5:
                failures += 1
                print(f'OVERFLOW {pdf.name} card{index}: object at ({left:.1f},{bottom:.1f})-({right:.1f},{top:.1f})')
    print('checked', pdf.name, 'page', f'{width:.0f}x{height:.0f}pt')
print('FAIL' if failures else 'OK: all card content inside the card bounds')
sys.exit(1 if failures else 0)
