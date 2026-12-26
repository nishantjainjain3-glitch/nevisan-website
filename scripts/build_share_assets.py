"""Build printable acquisition assets (A4 sheets, one per asset) for Nevisan.

Outputs into share/print/:
  counter-card.pdf   A5 counter/insert card, 2 per A4 sheet, with QR + order steps
  review-card.pdf    "Brewed yours?" review-request card with QR to the review wall
  referral-card.pdf  Give ₹100, Get ₹100 referral card with WhatsApp QR

Run after changing copy or regenerating the QR codes:

    python scripts/build_share_assets.py
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'share' / 'print'
QR = ROOT / 'share' / 'qr'
FONT_DIR = Path('C:/Windows/Fonts')

PAGE_W, PAGE_H = A4
FOREST = colors.HexColor('#15271B')
GOLD = colors.HexColor('#C9A84C')
SOFT_GOLD = colors.HexColor('#DFC78E')
CREAM = colors.HexColor('#F6F2E9')
INK = colors.HexColor('#1F2E24')
MUTED = colors.HexColor('#5C7064')


def _font(name, filename, fallback):
    path = FONT_DIR / filename
    if path.exists():
        pdfmetrics.registerFont(TTFont(name, str(path)))
        return name
    return fallback


SERIF = _font('Georgia', 'georgia.ttf', 'Times-Roman')
SERIF_BOLD = _font('Georgia-Bold', 'georgiab.ttf', 'Times-Bold')
SANS = _font('SegoeUI', 'segoeui.ttf', 'Helvetica')
SANS_BOLD = _font('SegoeUI-Bold', 'segoeuib.ttf', 'Helvetica-Bold')

CARD_W, CARD_H = 148 * mm, 105 * mm  # A5 landscape


def qr(c, name, x, y, size):
    c.drawImage(ImageReader(str(QR / f'{name}.png')), x, y, size, size, mask='auto')


def wrap(c, text, x, y, width, font, size, leading, color=INK):
    """Greedy word wrap on a reportlab canvas; returns the next baseline y."""
    c.setFont(font, size)
    c.setFillColor(color)
    line = ''
    for word in text.split():
        candidate = (line + ' ' + word).strip()
        if c.stringWidth(candidate, font, size) <= width:
            line = candidate
        else:
            c.drawString(x, y, line)
            y -= leading
            line = word
    if line:
        c.drawString(x, y, line)
        y -= leading
    return y


def card_frame(c, x, y, w, h, dark=True):
    c.setFillColor(FOREST if dark else CREAM)
    c.roundRect(x, y, w, h, 3 * mm, stroke=0, fill=1)
    if dark:
        c.setStrokeColor(colors.HexColor('#2A3D2E'))
        c.setLineWidth(0.6)
        c.roundRect(x + 3 * mm, y + 3 * mm, w - 6 * mm, h - 6 * mm, 2 * mm, stroke=1, fill=0)
        c.setFillColor(GOLD)
        c.rect(x, y, w, 1.6 * mm, stroke=0, fill=1)


def wordmark(c, x, y, color=CREAM, size=13):
    c.setFillColor(color)
    c.setFont(SERIF_BOLD, size)
    c.drawString(x, y, 'NEVISAN')
    c.setFont(SANS, size * 0.55)
    c.drawString(x + c.stringWidth('NEVISAN', SERIF_BOLD, size) + 2.5 * mm, y + 0.6 * mm, 'TEA · ASSAM')


def counter_card(c, x, y):
    card_frame(c, x, y, CARD_W, CARD_H)
    pad = 10 * mm
    wordmark(c, x + pad, y + CARD_H - 14 * mm)
    c.setFillColor(SOFT_GOLD)
    c.setFont(SANS_BOLD, 7.5)
    c.drawString(x + pad, y + CARD_H - 21 * mm, 'WHOLE-LEAF ASSAM · 50 g POUCH · MRP ₹499')
    c.setFillColor(CREAM)
    c.setFont(SERIF, 23)
    c.drawString(x + pad, y + CARD_H - 34 * mm, 'Ten teas.')
    c.drawString(x + pad, y + CARD_H - 44 * mm, 'One ritual.')
    text_w = CARD_W - 2 * pad - 42 * mm
    yy = y + CARD_H - 54 * mm
    yy = wrap(c, 'Whole-leaf green and oolong teas from Golaghat, Assam. Free shipping across India.', x + pad, yy, text_w, SANS, 9, 12, colors.HexColor('#C9D2C3'))
    c.setFillColor(SOFT_GOLD)
    c.setFont(SANS_BOLD, 8)
    c.drawString(x + pad, y + 22 * mm, 'SCAN TO SHOP')
    c.setFillColor(CREAM)
    c.setFont(SANS, 8)
    c.drawString(x + pad, y + 17 * mm, 'nevisan.in · any 3 pouches ₹1,399')
    c.drawString(x + pad, y + 12 * mm, 'WhatsApp +91 98642 45687')
    qr(c, 'collection', x + CARD_W - pad - 32 * mm, y + 12 * mm, 32 * mm)


def review_card(c, x, y):
    card_frame(c, x, y, CARD_W, CARD_H, dark=False)
    pad = 10 * mm
    wordmark(c, x + pad, y + CARD_H - 14 * mm, color=FOREST)
    c.setFillColor(GOLD)
    c.setFont(SANS_BOLD, 7.5)
    c.drawString(x + pad, y + CARD_H - 21 * mm, 'THANK YOU FOR BREWING WITH US')
    c.setFillColor(FOREST)
    c.setFont(SERIF, 23)
    c.drawString(x + pad, y + CARD_H - 34 * mm, 'How was')
    c.drawString(x + pad, y + CARD_H - 44 * mm, 'your first cup?')
    text_w = CARD_W - 2 * pad - 42 * mm
    yy = wrap(c, 'Scan to read tea notes from other drinkers, or leave yours. A photo of your cup is welcome.', x + pad, y + CARD_H - 54 * mm, text_w, SANS, 9, 12, MUTED)
    c.setFillColor(FOREST)
    c.setFont(SANS_BOLD, 8)
    c.drawString(x + pad, y + 22 * mm, 'nevisan.in/reviews')
    c.setFont(SANS, 8)
    c.setFillColor(MUTED)
    c.drawString(x + pad, y + 17 * mm, 'care@nevisan.in · Guwahati, Assam')
    qr(c, 'review', x + CARD_W - pad - 32 * mm, y + 12 * mm, 32 * mm)


def referral_card(c, x, y):
    card_frame(c, x, y, CARD_W, CARD_H)
    pad = 10 * mm
    wordmark(c, x + pad, y + CARD_H - 14 * mm)
    c.setFillColor(SOFT_GOLD)
    c.setFont(SANS_BOLD, 7.5)
    c.drawString(x + pad, y + CARD_H - 21 * mm, 'THE NEVISAN REFERRAL')
    c.setFillColor(CREAM)
    c.setFont(SERIF, 25)
    c.drawString(x + pad, y + CARD_H - 35 * mm, 'Give ₹100.')
    c.drawString(x + pad, y + CARD_H - 46 * mm, 'Get ₹100.')
    text_w = CARD_W - 2 * pad - 42 * mm
    yy = wrap(c, 'A friend gets ₹100 off their first order; you get ₹100 credit when they order. Ask on WhatsApp for your share link.', x + pad, y + CARD_H - 56 * mm, text_w, SANS, 9, 12, colors.HexColor('#C9D2C3'))
    c.setFillColor(SOFT_GOLD)
    c.setFont(SANS_BOLD, 8)
    c.drawString(x + pad, y + 22 * mm, 'SCAN TO CHAT')
    c.setFillColor(CREAM)
    c.setFont(SANS, 8)
    c.drawString(x + pad, y + 17 * mm, 'WhatsApp +91 98642 45687')
    qr(c, 'whatsapp', x + CARD_W - pad - 32 * mm, y + 12 * mm, 32 * mm)


def cut_marks(c):
    c.setStrokeColor(colors.HexColor('#BDBDBD'))
    c.setLineWidth(0.4)
    c.setDash(2, 3)
    mid = PAGE_H / 2
    c.line(6 * mm, mid, PAGE_W - 6 * mm, mid)
    c.setDash()


def build(name, draw_card):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setTitle('Nevisan ' + name.replace('.pdf', '').replace('-', ' ').title())
    c.setAuthor('Nevisan Tea')
    margin_x = (PAGE_W - CARD_W) / 2
    cut_marks(c)
    draw_card(c, margin_x, PAGE_H / 2 + 10 * mm)
    draw_card(c, margin_x, 25 * mm)
    c.showPage()
    c.save()
    print('wrote', path.relative_to(ROOT))


if __name__ == '__main__':
    build('counter-card.pdf', counter_card)
    build('review-card.pdf', review_card)
    build('referral-card.pdf', referral_card)
