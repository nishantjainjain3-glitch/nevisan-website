"""Build brew-guide.pdf from content/product-catalog.json.

The welcome email links to /brew-guide.pdf, so this file must stay in sync with
the catalog. Run after editing brew data:

    python scripts/build_brew_guide_pdf.py
"""
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, NextPageTemplate,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONT_DIR = Path('C:/Windows/Fonts')


def _register(name, filename, fallback):
    path = FONT_DIR / filename
    if path.exists():
        pdfmetrics.registerFont(TTFont(name, str(path)))
        return name
    return fallback


# Georgia gives the editorial display face; Segoe UI covers body text and the
# rupee sign (Helvetica's WinAnsi encoding has no U+20B9).
SERIF_BOLD = _register('Georgia-Bold', 'georgiab.ttf', 'Times-Bold')
SANS = _register('SegoeUI', 'segoeui.ttf', 'Helvetica')
SANS_BOLD = _register('SegoeUI-Bold', 'segoeuib.ttf', 'Helvetica-Bold')
SANS_ITALIC = _register('SegoeUI-Italic', 'segoeuii.ttf', 'Helvetica-Oblique')

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'brew-guide.pdf'

TEAL = colors.HexColor('#15271B')
GOLD = colors.HexColor('#C9A84C')
CREAM = colors.HexColor('#F8F6F2')
INK = colors.HexColor('#1F2E24')
MUTED = colors.HexColor('#5C7064')
LINE = colors.HexColor('#E2DDD5')

STYLES = {
    'cover_title': ParagraphStyle('cover_title', fontName=SERIF_BOLD, fontSize=40,
                                  leading=46, textColor=colors.white, spaceAfter=10),
    'cover_sub': ParagraphStyle('cover_sub', fontName=SANS, fontSize=15,
                                leading=22, textColor=colors.HexColor('#E0DDD5')),
    'cover_eyebrow': ParagraphStyle('cover_eyebrow', fontName=SANS_BOLD, fontSize=10,
                                    leading=14, textColor=GOLD, spaceAfter=14),
    'h1': ParagraphStyle('h1', fontName=SERIF_BOLD, fontSize=26, leading=32,
                         textColor=TEAL, spaceAfter=4),
    'lead': ParagraphStyle('lead', fontName=SANS, fontSize=11, leading=17,
                           textColor=MUTED, spaceAfter=12),
    'tea': ParagraphStyle('tea', fontName=SANS_BOLD, fontSize=11.5, leading=15, textColor=TEAL),
    'flavour': ParagraphStyle('flavour', fontName=SANS_ITALIC, fontSize=9, leading=12, textColor=MUTED),
    'cell': ParagraphStyle('cell', fontName=SANS, fontSize=10, leading=13, textColor=INK),
    'cell_bold': ParagraphStyle('cell_bold', fontName=SANS_BOLD, fontSize=10, leading=13, textColor=TEAL),
    'th': ParagraphStyle('th', fontName=SANS_BOLD, fontSize=8, leading=11,
                         textColor=GOLD),
    'h2': ParagraphStyle('h2', fontName=SERIF_BOLD, fontSize=17, leading=21,
                         textColor=TEAL, spaceBefore=14, spaceAfter=6),
    'body': ParagraphStyle('body', fontName=SANS, fontSize=10.5, leading=16,
                           textColor=INK, spaceAfter=6),
    'bullet': ParagraphStyle('bullet', fontName=SANS, fontSize=10.5, leading=16,
                             textColor=INK, leftIndent=14, bulletIndent=2, spaceAfter=3),
    'foot': ParagraphStyle('foot', fontName=SANS, fontSize=8.5, leading=12,
                           textColor=MUTED, alignment=1),
}


def cover_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(TEAL)
    canvas.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
    canvas.setFillColor(GOLD)
    canvas.rect(0, 0, A4[0], 8, fill=1, stroke=0)
    canvas.restoreState()


def content_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(CREAM)
    canvas.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
    canvas.setFillColor(GOLD)
    canvas.rect(0, A4[1] - 6, A4[0], 6, fill=1, stroke=0)
    canvas.setFont(SANS, 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 12 * mm, 'NEVISAN · Whole-leaf Assam tea')
    canvas.drawRightString(A4[0] - 18 * mm, 12 * mm, f'Page {doc.page}')
    canvas.restoreState()


def build():
    catalog = json.loads((ROOT / 'content/product-catalog.json').read_text(encoding='utf-8'))
    products = catalog['products']

    doc = BaseDocTemplate(str(OUT), pagesize=A4,
                          leftMargin=18 * mm, rightMargin=18 * mm,
                          topMargin=20 * mm, bottomMargin=20 * mm,
                          title='The Nevisan Brew Guide', author='Nevisan Tea')
    cover_frame = Frame(22 * mm, 30 * mm, A4[0] - 44 * mm, A4[1] - 60 * mm, id='cover', showBoundary=0)
    body_frame = Frame(18 * mm, 20 * mm, A4[0] - 36 * mm, A4[1] - 40 * mm, id='body', showBoundary=0)
    doc.addPageTemplates([
        PageTemplate(id='cover', frames=[cover_frame], onPage=cover_page),
        PageTemplate(id='body', frames=[body_frame], onPage=content_page),
    ])

    story = []
    story.append(Spacer(1, 45 * mm))
    story.append(Paragraph('NEVISAN · GOLAGHAT, ASSAM', STYLES['cover_eyebrow']))
    story.append(Paragraph('The Nevisan<br/>Brew Guide', STYLES['cover_title']))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph(
        'Temperature, time and leaf ratios for all ten whole-leaf teas — '
        'plus cold brew, iced tea and a few rules worth memorising.',
        STYLES['cover_sub']))
    story.append(Spacer(1, 40 * mm))
    story.append(Paragraph('Your ₹100 welcome credit is waiting on WhatsApp.', STYLES['cover_sub']))

    story.append(NextPageTemplate('body'))
    story.append(PageBreak())

    # Page 2 — the ten teas.
    story.append(Paragraph('Brewing chart', STYLES['h1']))
    story.append(Paragraph(
        f'Every Nevisan tea is whole-leaf Assam leaf, packed in a {products[0]["net_weight_g"]}g pouch. '
        'Measure by cup — the leaf expands several times its dry size, so a little goes a long way.',
        STYLES['lead']))

    header = [
        Paragraph('TEA', STYLES['th']),
        Paragraph('WATER', STYLES['th']),
        Paragraph('LEAF', STYLES['th']),
        Paragraph('STEEP', STYLES['th']),
    ]
    rows = [header]
    for p in products:
        brew = p.get('brew', {})
        rows.append([
            Paragraph(f'{p["name"]}<br/><font size="8" color="#8A9A92">{p.get("flavour", "")}</font>', STYLES['cell_bold']),
            Paragraph(brew.get('water', '85–90°C'), STYLES['cell']),
            Paragraph(brew.get('leaves', '2–2.5g per cup'), STYLES['cell']),
            Paragraph(brew.get('time', '1.5–2 minutes'), STYLES['cell']),
        ])

    table = Table(rows, colWidths=[70 * mm, 26 * mm, 36 * mm, 36 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), TEAL),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, CREAM]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('LINEBELOW', (0, 0), (-1, -1), 0.4, LINE),
        ('BOX', (0, 0), (-1, -1), 0.6, LINE),
    ]))
    story.append(table)

    story.append(Paragraph('The four rules', STYLES['h2']))
    for b in [
        '<b>Water, not lava.</b> 85–90°C. Boiling water scorches green leaf and turns it bitter. '
        'Boil, wait 60 seconds, then pour.',
        '<b>Two grams per cup.</b> 2–2.5g of whole leaf for 200–250ml. Use a scale once, then eyeball it.',
        '<b>Short steeps.</b> Start at 2 minutes. Whole leaf can be re-steeped 2–3 times — '
        'each round is smoother than the first.',
        '<b>Never over-steep.</b> Bitter green tea is almost always time, not the tea. '
        'Pull the leaves early and add time on the next cup.',
    ]:
        story.append(Paragraph(b, STYLES['bullet'], bulletText='•'))

    story.append(PageBreak())

    # Page 3 — cold brew, iced, storage, contact.
    story.append(Paragraph('Cold brew & iced tea', STYLES['h1']))
    story.append(Paragraph(
        'Cold extraction pulls sweetness and aroma instead of bitterness. It is the easiest '
        'way to make a clean iced tea at home.', STYLES['lead']))

    cold = [
        [Paragraph('METHOD', STYLES['th']), Paragraph('RATIO', STYLES['th']),
         Paragraph('TIME', STYLES['th']), Paragraph('FINISH', STYLES['th'])],
        [Paragraph('Cold brew', STYLES['cell_bold']),
         Paragraph('4g leaf per 500ml cold water', STYLES['cell']),
         Paragraph('6–8 hours in the fridge', STYLES['cell']),
         Paragraph('Strain, serve over ice', STYLES['cell'])],
        [Paragraph('Flash iced', STYLES['cell_bold']),
         Paragraph('2–2.5g per 200ml hot water', STYLES['cell']),
         Paragraph('2 minutes, then pour over ice', STYLES['cell']),
         Paragraph('Add mint or lemon', STYLES['cell'])],
    ]
    t = Table(cold, colWidths=[30 * mm, 52 * mm, 44 * mm, 42 * mm], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), TEAL),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, CREAM]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 9),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('LINEBELOW', (0, 0), (-1, -1), 0.4, LINE),
        ('BOX', (0, 0), (-1, -1), 0.6, LINE),
    ]))
    story.append(t)
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        '<b>Good with cold brew:</b> Blue Flower, Chamomile, Lemongrass, Spearmint, Tulsi. '
        'The flavoured greens (Ginger, Rum, Whiskey) work hot, not cold.', STYLES['body']))

    story.append(Paragraph('Storing your leaf', STYLES['h2']))
    for b in [
        'Keep it in the resealable pouch, pressed flat to push out air.',
        'Store away from light, heat and spices — a cupboard, not above the stove.',
        'Whole-leaf tea keeps its flavour for 12 months sealed, longer in the fridge in an airtight jar.',
        'Do not put tea in the freezer; condensation flattens the aroma.',
    ]:
        story.append(Paragraph(b, STYLES['bullet'], bulletText='•'))

    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph(
        'Questions about your order? WhatsApp <b>+91 98642 45687</b> or email '
        '<b>care@nevisan.in</b>. Your ₹100 welcome credit applies on your first WhatsApp order '
        'with the code from your signup email.',
        STYLES['body']))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph(
        'Nevisan Tea · Packed and marketed by Mahabir Enterprise, Guwahati, Assam · '
        'FSSAI 10325001000313 · nevisan.in', STYLES['foot']))

    doc.build(story)
    print(f'Wrote {OUT} ({OUT.stat().st_size // 1024} KB) with {len(products)} teas.')


if __name__ == '__main__':
    build()
