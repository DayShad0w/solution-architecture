from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Task2" / "nairobi-slide.pptx"

NAVY = RGBColor(20, 45, 68)
BLUE = RGBColor(35, 96, 137)
TEAL = RGBColor(11, 114, 133)
LIGHT = RGBColor(237, 244, 249)
PALE = RGBColor(247, 250, 252)
AMBER = RGBColor(181, 108, 0)
AMBER_LIGHT = RGBColor(255, 244, 214)
RED = RGBColor(180, 35, 24)
WHITE = RGBColor(255, 255, 255)
GREY = RGBColor(88, 101, 115)
GREEN = RGBColor(27, 127, 77)

prs = Presentation()
prs.slide_width = Inches(13.333333)
prs.slide_height = Inches(7.5)
slide = prs.slides.add_slide(prs.slide_layouts[6])
background = slide.background.fill
background.solid()
background.fore_color.rgb = WHITE


def rect(x, y, w, h, fill, line=None, radius=True):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line or fill
    return shape


def text(x, y, w, h, value, size=16, color=NAVY, bold=False, align=PP_ALIGN.LEFT, font="Arial", margin=0.04, valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    box.text_frame.clear()
    box.text_frame.margin_left = Inches(margin)
    box.text_frame.margin_right = Inches(margin)
    box.text_frame.margin_top = Inches(margin)
    box.text_frame.margin_bottom = Inches(margin)
    box.text_frame.vertical_anchor = valign
    box.text_frame.word_wrap = True
    lines = value.split("\n")
    for index, line in enumerate(lines):
        paragraph = box.text_frame.paragraphs[0] if index == 0 else box.text_frame.add_paragraph()
        paragraph.text = line
        paragraph.alignment = align
        paragraph.space_after = Pt(3)
        paragraph.font.name = font
        paragraph.font.size = Pt(size)
        paragraph.font.bold = bold
        paragraph.font.color.rgb = color
    return box


rect(0, 0, 13.333, 0.18, TEAL, radius=False)
text(0.45, 0.38, 12.35, 0.62, "15 октября: MVP без ставки компании на 10 млн пользователей", 25, NAVY, True)
text(0.47, 1.03, 12.2, 0.34, "Решение: модульный монолит в страновых ячейках  |  8 недель  |  6 контракторов", 14, TEAL, True)

columns = [
    (0.45, "ЧТО ЗАПУСКАЕМ", TEAL, [
        "2 страны · 100 продавцов · 5 000 SKU",
        "8 из 29 функций; PWA + Android",
        "M-Pesa / Flutterwave · Sendbox / Sendy",
        "ПДн, ключи и backup — только в стране",
    ]),
    (4.72, "ПОЧЕМУ НЕ 40–50 СЕРВИСОВ", RED, [
        "16 недель вместо 8 · 19 FTE вместо 9",
        "$38,1k/мес. вместо $4,7k",
        "$41,34M контролируемого TCO вместо $14,22M",
        "$1,57M переплаты за год при 50k users",
    ]),
    (8.99, "ЧТО УТВЕРЖДАЕМ СЕГОДНЯ", AMBER, [
        "Scope freeze 8/29 · никаких live/wallet/ML",
        "SLO 99,9% → 99,99% только после DR gate",
        "PSP all-in ≤2,5% · договоры до 11.09",
        "10M concurrent-capable — отдельный CTO gate",
    ]),
]
for x, heading, color, bullets in columns:
    rect(x, 1.55, 3.9, 2.32, PALE, RGBColor(218, 226, 233))
    rect(x, 1.55, 3.9, 0.08, color, radius=False)
    text(x + 0.16, 1.76, 3.56, 0.38, heading, 13, color, True)
    for index, bullet in enumerate(bullets):
        text(x + 0.16, 2.18 + index * 0.39, 3.56, 0.36, "• " + bullet, 11.5, NAVY)

metrics = [
    (0.45, "$163,50M", "полный TCO A / 5 лет\nC = $190,62M"),
    (3.57, "$8,70 → $4,56", "run-rate на заказ\nзапуск → M12"),
    (6.69, "$220k", "прямой reverse error\nпри быстром росте"),
    (9.81, "$1,57M", "цена oversized-ошибки\nза первый год"),
]
for x, value, caption in metrics:
    rect(x, 4.09, 2.97, 1.05, LIGHT, RGBColor(207, 222, 233))
    text(x + 0.1, 4.22, 2.77, 0.37, value, 20, BLUE, True, PP_ALIGN.CENTER)
    text(x + 0.1, 4.64, 2.77, 0.38, caption, 10.5, GREY, False, PP_ALIGN.CENTER)

text(0.47, 5.39, 5.2, 0.31, "Контролируемый TCO, 5 лет", 13, NAVY, True)
bar_values = [("A  $14,22M", 14.22234, TEAL), ("B  $14,45M", 14.45378, BLUE), ("C  $41,34M", 41.34262, RED)]
for index, (label, value, color) in enumerate(bar_values):
    y = 5.83 + index * 0.36
    text(0.47, y - 0.02, 1.3, 0.25, label, 10.5, NAVY, True)
    rect(1.87, y, 4.0 * value / 41.34262, 0.19, color, radius=False)

rect(6.69, 5.35, 6.19, 1.38, AMBER_LIGHT, RGBColor(240, 207, 128))
text(6.9, 5.55, 5.8, 0.33, "РЕШЕНИЕ ИНВЕСТОРА / CEO / CFO", 13, AMBER, True)
text(6.9, 5.91, 5.72, 0.68, "GO на ограниченный MVP. Без обещания 99,99% до evidence.\nСледующие расходы — по legal, SLO и unit-cost gates.", 12, NAVY, True)

text(0.47, 7.05, 12.3, 0.22, "Допущения и формулы: Task2/tco-model.xlsx · Варианты A/B отличаются в контролируемом TCO на 1,6% — выбор определяют обратимость и риск.", 8.5, GREY)

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"Created {OUT} with {len(prs.slides)} slide")
