#!/usr/bin/env python3
"""Generate an Arabic nutrition plan PDF from the latest InBody results."""

from fpdf import FPDF

FONT_REG = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
FONT_LATIN_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_LATIN_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Colors
PRIMARY = (180, 30, 40)       # InBody-like red
DARK = (40, 40, 40)
LIGHT_BG = (245, 245, 245)
GREEN = (40, 130, 70)
ORANGE = (220, 130, 30)
GREY = (110, 110, 110)


def ar(text: str) -> str:
    """Pass-through; HarfBuzz shaping is enabled on the PDF object."""
    return text


def ltr(text: str) -> str:
    """Wrap LTR snippets so they don't get visually reversed in RTL paragraph."""
    return "⁦" + text + "⁩"


class NutritionPDF(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.add_font("Naskh", "", FONT_REG)
        self.add_font("Naskh", "B", FONT_BOLD)
        self.add_font("Latin", "", FONT_LATIN_REG)
        self.add_font("Latin", "B", FONT_LATIN_BOLD)
        self.set_fallback_fonts(["Latin"])
        self.set_text_shaping(True, direction="rtl")
        self.set_auto_page_break(auto=True, margin=18)
        self.set_margins(left=15, top=22, right=15)
        self.page_w = 210
        self.usable_w = 210 - 30

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Naskh", "B", 9)
        self.set_text_color(*GREY)
        self.set_xy(15, 7)
        self.cell(self.usable_w, 5, ar("خطة غذائية مخصصة - بناءً على نتائج InBody"),
                 align="R")
        self.set_draw_color(*PRIMARY)
        self.set_line_width(0.4)
        self.line(15, 14, 195, 14)
        self.set_y(22)

    def footer(self):
        self.set_y(-12)
        self.set_font("Naskh", "", 8)
        self.set_text_color(*GREY)
        self.cell(0, 5, ar(f"صفحة {self.page_no()}"), align="C")

    def rtl_text(self, x, y, w, h, text, font="Naskh", style="", size=11,
                 color=DARK, align="R", fill=False, border=0):
        self.set_xy(x, y)
        self.set_font(font, style, size)
        self.set_text_color(*color)
        self.cell(w, h, ar(text), align=align, fill=fill, border=border)

    def section_title(self, text, color=None):
        if color is None:
            color = PRIMARY
        self.ln(3)
        y = self.get_y()
        self.set_fill_color(*color)
        self.rect(195 - 4, y + 1, 4, 8, "F")
        self.set_xy(15, y)
        self.set_font("Naskh", "B", 14)
        self.set_text_color(*color)
        self.cell(self.usable_w - 6, 10, ar(text), align="R")
        self.ln(11)

    def subsection(self, text):
        self.ln(1)
        self.set_font("Naskh", "B", 12)
        self.set_text_color(*PRIMARY)
        self.cell(self.usable_w, 7, ar("◀  " + text), align="R")
        self.ln(7)

    def paragraph(self, text, size=11, color=None, indent=0, line_h=6):
        if color is None:
            color = DARK
        self.set_font("Naskh", "", size)
        self.set_text_color(*color)
        # Use multi_cell with RTL via reshaped+bidi text
        self.set_x(15 + indent)
        self.multi_cell(self.usable_w - indent, line_h, ar(text), align="R")

    def bullet_list(self, items, size=11, color=None):
        if color is None:
            color = DARK
        self.set_font("Naskh", "", size)
        self.set_text_color(*color)
        for it in items:
            self.set_x(15)
            self.multi_cell(self.usable_w, 6, ar("•  " + it), align="R")

    def two_col_kv(self, rows, label_color=None, value_color=None):
        if label_color is None:
            label_color = DARK
        if value_color is None:
            value_color = PRIMARY
        col_w = self.usable_w / 2
        for label, value in rows:
            y = self.get_y()
            self.set_font("Naskh", "B", 10)
            self.set_text_color(*value_color)
            self.set_xy(15, y)
            self.cell(col_w, 7, ar(value), align="R")
            self.set_font("Naskh", "", 10)
            self.set_text_color(*label_color)
            self.set_xy(15 + col_w, y)
            self.cell(col_w, 7, ar(label), align="R")
            self.ln(7)


# ============================================================
# Build the document
# ============================================================
pdf = NutritionPDF()

# ---------- COVER PAGE ----------
pdf.add_page()
pdf.set_fill_color(*PRIMARY)
pdf.rect(0, 0, 210, 55, "F")

pdf.set_xy(15, 18)
pdf.set_font("Naskh", "B", 26)
pdf.set_text_color(255, 255, 255)
pdf.cell(180, 12, ar("الخطة الغذائية الشخصية"), align="R")

pdf.set_xy(15, 33)
pdf.set_font("Naskh", "", 14)
pdf.cell(180, 10, ar("تحليل نتائج InBody وبرنامج تغذوي مُحدَّث"), align="R")

# Patient summary card
pdf.set_y(70)
pdf.set_fill_color(*LIGHT_BG)
pdf.rect(15, 70, 180, 60, "F")
pdf.set_draw_color(*PRIMARY)
pdf.set_line_width(0.4)
pdf.rect(15, 70, 180, 60)

pdf.set_xy(15, 73)
pdf.set_font("Naskh", "B", 13)
pdf.set_text_color(*PRIMARY)
pdf.cell(180, 8, ar("بيانات الحالة"), align="R")

info_rows = [
    ("الجنس", "ذكر"),
    ("العمر", "41 سنة"),
    ("الطول", "189 سم"),
    ("الوزن الحالي", ltr("119.0") + " كجم"),
    ("نسبة الدهون", ltr("27.0%")),
    ("الكتلة العضلية", ltr("49.8") + " كجم"),
    ("مؤشر كتلة الجسم", ltr("33.3")),
    ("درجة InBody", ltr("83 / 100")),
]

# arrange in 2 columns x 4 rows
col_w = 88
row_h = 10
start_x_right = 15 + 90  # right column starts deeper (RTL)
start_y = 85
for idx, (lbl, val) in enumerate(info_rows):
    col = idx % 2
    row = idx // 2
    # Right column (first) for RTL feel: anchor labels on right edge
    x = 15 if col == 1 else 15 + 92
    y = start_y + row * row_h
    pdf.set_xy(x, y)
    pdf.set_font("Naskh", "", 10)
    pdf.set_text_color(*GREY)
    pdf.cell(40, 6, ar(lbl + ":"), align="R")
    pdf.set_xy(x, y)
    pdf.set_font("Naskh", "B", 11)
    pdf.set_text_color(*DARK)
    pdf.cell(85, 6, ar(val), align="L")

# Comparison strip
pdf.set_y(140)
pdf.set_font("Naskh", "B", 14)
pdf.set_text_color(*PRIMARY)
pdf.cell(180, 8, ar("ملخّص التقدّم بين القياسين"), align="R")
pdf.ln(10)

# Boxes: each shows metric, before -> after, delta
def comp_box(x, y, w, h, title, before, after, delta, good=True):
    pdf.set_fill_color(255, 255, 255)
    pdf.set_draw_color(*PRIMARY)
    pdf.rect(x, y, w, h, "DF")
    color = GREEN if good else ORANGE
    pdf.set_fill_color(*color)
    pdf.rect(x, y, w, 7, "F")
    pdf.set_xy(x, y)
    pdf.set_font("Naskh", "B", 10)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(w, 7, ar(title), align="C")
    half = w / 2
    pdf.set_xy(x, y + 9)
    pdf.set_font("Naskh", "", 8)
    pdf.set_text_color(*GREY)
    pdf.cell(half, 5, ar("بعد"), align="C")
    pdf.set_xy(x + half, y + 9)
    pdf.cell(half, 5, ar("قبل"), align="C")
    pdf.set_xy(x, y + 14)
    pdf.set_font("Naskh", "B", 12)
    pdf.set_text_color(*DARK)
    pdf.cell(half, 7, after, align="C")
    pdf.set_xy(x + half, y + 14)
    pdf.cell(half, 7, before, align="C")
    pdf.set_xy(x, y + 23)
    pdf.set_font("Naskh", "B", 12)
    pdf.set_text_color(*color)
    pdf.cell(w, 7, delta, align="C")


bw = 56
bh = 32
gap = 6
box_y = 152
comp_box(15, box_y, bw, bh, "كتلة الدهون (كجم)", "34.1", "32.2", "▼ 1.9", good=True)
comp_box(15 + bw + gap, box_y, bw, bh, "الكتلة العضلية (كجم)", "47.9", "49.8", "▲ 1.9", good=True)
comp_box(15 + 2 * (bw + gap), box_y, bw, bh, "نسبة الدهون %", "28.9", "27.0", "▼ 1.9", good=True)

box_y2 = box_y + bh + gap
comp_box(15, box_y2, bw, bh, "دهون حشوية", "15", "14", "▼ 1.0", good=True)
comp_box(15 + bw + gap, box_y2, bw, bh, "محيط/ورك", "1.06", "1.03", "▼ 0.03", good=True)
comp_box(15 + 2 * (bw + gap), box_y2, bw, bh, "درجة InBody", "78", "83", "▲ 5.0", good=True)

# Highlight box
pdf.set_y(box_y2 + bh + 10)
pdf.set_fill_color(*GREEN)
pdf.rect(15, pdf.get_y(), 180, 18, "F")
pdf.set_xy(15, pdf.get_y() + 2)
pdf.set_font("Naskh", "B", 11)
pdf.set_text_color(255, 255, 255)
pdf.cell(180, 6, ar("نتيجة ممتازة: إعادة تركيب جسدي ناجحة"), align="C")
pdf.set_xy(15, pdf.get_y() + 7)
pdf.set_font("Naskh", "", 10)
pdf.cell(180, 5, ar("اكتساب 1.9 كجم عضل مع فقدان 1.9 كجم دهون خلال ~24 يوماً."), align="C")

# Date footer for cover
pdf.set_y(270)
pdf.set_font("Naskh", "", 9)
pdf.set_text_color(*GREY)
pdf.cell(180, 5, ar("تاريخ الإصدار: 2026/05/12  •  بناءً على قياس InBody270"), align="C")


# ---------- PAGE 2 - ANALYSIS ----------
pdf.add_page()
pdf.section_title("١. التحليل التفصيلي للنتائج")

pdf.subsection("ما الذي تغيّر بين القياسين؟")
pdf.paragraph(
    "بمقارنة قياس 2026/04/18 بقياس 2026/05/12 (فارق ≈ 24 يوماً) "
    "نلاحظ الآتي: الوزن الكلي ارتفع 1.2 كجم فقط، بينما انخفضت كتلة الدهون "
    "1.9 كجم وارتفعت الكتلة العضلية الهيكلية 1.9 كجم. هذا يعني أنّ الزيادة "
    "في الميزان لا تعكس زيادة دهنية، بل اكتساب عضلي حقيقي مع حرق دهون "
    "في الوقت نفسه — وهو ما يُسمّى بإعادة التركيب الجسدي (Body Recomposition) "
    "ويُعدّ من أصعب النتائج في علم التغذية والتدريب وأكثرها قيمة.")

pdf.subsection("المؤشرات الإيجابية")
pdf.bullet_list([
    "انخفاض نسبة الدهون من 28.9% إلى 27.0% خلال شهر تقريباً.",
    "ارتفاع درجة InBody من 78 إلى 83 — تحسّن لافت في جودة التركيب.",
    "تراجع الدهون الحشوية من 15 إلى 14، وهي أخطر أنواع الدهون.",
    "تحسّن نسبة الخصر إلى الورك من 1.06 إلى 1.03.",
    "بروتين الجسم والمعادن أعلى من المعدّل الطبيعي، ما يدلّ على بنية عضلية قوية.",
])

pdf.subsection("النقاط التي تحتاج تركيزاً")
pdf.bullet_list([
    "مؤشر كتلة الجسم BMI لا يزال 33.3 (سمنة درجة أولى) — لأنّ BMI لا يميّز "
    "بين العضل والدهن، فالاعتماد على نسبة الدهون والمحيطات أدق.",
    "الدهون الحشوية 14 لا تزال فوق المستوى المثالي (≤ 10).",
    "نسبة الدهون 27% لا تزال أعلى من النطاق الصحي للرجال (15–20%).",
    "هناك اختلال طفيف بين الجذع والأطراف: الجذع +367.7% دهون مقطعية، "
    "بينما الأطراف العلوية والسفلية ضمن المستوى الزائد فقط — يدلّ على "
    "تركّز دهون البطن.",
])

pdf.subsection("احتياج الطاقة اليومي المُقدَّر")
pdf.paragraph(
    "بناءً على الكتلة الخالية من الدهن (86.8 كجم) ومعادلة Katch-McArdle، "
    "معدّل الأيض الأساسي ≈ 2245 سعرة. مع مستوى نشاط متوسط (×1.5) يصبح "
    "الاحتياج الكلي ≈ 3370 سعرة. لاستمرار خسارة الدهون مع الحفاظ على "
    "العضل سنستهدف عجزاً قدره 600–700 سعرة، أي ≈ 2700 سعرة يومياً.")

pdf.subsection("الهدف القادم")
pdf.paragraph(
    "بمعدّل التحسّن الحالي، يمكن الوصول إلى نسبة دهون 22–23% خلال 8–10 أسابيع، "
    "ووزن مستهدف 110–112 كجم (وزن أقل لكن كتلة عضلية أعلى — هذا أهم من رقم "
    "الميزان). الهدف النهائي الذي يقترحه الجهاز (102.2 كجم) واقعي خلال 5–6 أشهر "
    "إذا التزمنا بالخطة.")


# ---------- PAGE 3 - MACROS + GUIDELINES ----------
pdf.add_page()
pdf.section_title("٢. توزيع السعرات والماكروز")

pdf.subsection("هدف الخطة")
pdf.paragraph(
    "خسارة الدهون مع الحفاظ على الكتلة العضلية المكتسبة (والاستمرار في زيادتها "
    "إن أمكن). الإطار العام: 2700 سعرة، عالي البروتين، كربوهيدرات متوسطة، "
    "دهون صحية متوازنة.")

# Macro card
pdf.ln(2)
pdf.set_fill_color(*LIGHT_BG)
pdf.rect(15, pdf.get_y(), 180, 38, "F")
pdf.set_draw_color(*PRIMARY)
pdf.rect(15, pdf.get_y(), 180, 38)

y0 = pdf.get_y()
pdf.set_xy(15, y0 + 2)
pdf.set_font("Naskh", "B", 12)
pdf.set_text_color(*PRIMARY)
pdf.cell(180, 7, ar("التوزيع اليومي المستهدف"), align="C")

mac_rows = [
    ("السعرات", ltr("2700") + " سعرة"),
    ("البروتين", ltr("190") + " جم  " + ltr("(≈28%)")),
    ("الكربوهيدرات", ltr("270") + " جم  " + ltr("(≈40%)")),
    ("الدهون", ltr("95") + " جم  " + ltr("(≈32%)")),
    ("الألياف", ltr("35–40") + " جم"),
    ("الماء", ltr("4.0–4.5") + " لتر"),
]

for i, (lbl, val) in enumerate(mac_rows):
    col = i % 3
    row = i // 3
    x = 15 + col * 60
    y = y0 + 11 + row * 12
    pdf.set_xy(x, y)
    pdf.set_font("Naskh", "", 9)
    pdf.set_text_color(*GREY)
    pdf.cell(58, 5, ar(lbl), align="C")
    pdf.set_xy(x, y + 5)
    pdf.set_font("Naskh", "B", 11)
    pdf.set_text_color(*DARK)
    pdf.cell(58, 6, ar(val), align="C")

pdf.set_y(y0 + 42)

pdf.subsection("قواعد ذهبية")
pdf.bullet_list([
    "البروتين أولاً في كل وجبة: 35–45 جم بروتين × 5 وجبات.",
    "الكربوهيدرات الأعلى قبل وبعد التمرين، والأقل في وجبة العشاء.",
    "ابتعد عن السكر المضاف والمشروبات الغازية والعصائر المُحلّاة.",
    "زيت الزيتون البكر والأفوكادو والمكسرات النيئة هي مصادر الدهون المفضّلة.",
    "تجنّب الزيوت المهدرجة وزيت دوار الشمس في القلي.",
    "كوب ماء قبل كل وجبة بـ 15 دقيقة — يساعد على الشبع وتقليل السعرات.",
    "يوم واحد مرن (Refeed) كل 10–14 يوماً بزيادة الكربوهيدرات 50% فقط.",
])


# ---------- PAGE 4 - WEEKLY MEAL PLAN ----------
pdf.add_page()
pdf.section_title("٣. الخطة الأسبوعية للوجبات")

pdf.paragraph(
    "كل يوم يحتوي على 4 وجبات رئيسية + سناك. الكميات تقريبية ويمكن تبديل "
    "البروتينات والنشويات بين الأيام بنفس الوزن.", size=10, color=GREY)

days = [
    {
        "title": "السبت",
        "meals": [
            ("الإفطار", "4 بيضات أومليت + 60 جم شوفان مع حليب لوز + ملعقة زبدة لوز + كوب توت"),
            ("سناك",   "30 جم لوز نيء + تفاحة"),
            ("الغداء", "200 جم صدر دجاج مشوي + 200 جم أرز بسمتي مطبوخ + سلطة كبيرة بزيت زيتون"),
            ("ما قبل التمرين", "موزة + قهوة سوداء"),
            ("العشاء", "200 جم سلمون مشوي + 250 جم بطاطا حلوة + خضار سوتيه"),
        ],
    },
    {
        "title": "الأحد",
        "meals": [
            ("الإفطار", "بانكيك شوفان (60 جم شوفان + 3 بيض + موزة) + ملعقة عسل خام"),
            ("سناك",   "زبادي يوناني 200 جم + ملعقة بذور شيا + فراولة"),
            ("الغداء", "250 جم لحم بقري قليل الدهن مشوي + 200 جم كينوا + سلطة"),
            ("ما قبل التمرين", "تمرتان + قهوة"),
            ("العشاء", "200 جم تونة + 200 جم بطاطس مسلوقة + بروكلي مطهي بالبخار"),
        ],
    },
    {
        "title": "الإثنين",
        "meals": [
            ("الإفطار", "شكشوكة (3 بيضات + طماطم + فلفل) + خبز شوفان شريحتان + جبن قريش"),
            ("سناك",   "30 جم جوز عين الجمل + تفاحة"),
            ("الغداء", "200 جم سمك دنيس مشوي + 200 جم أرز بني + سلطة جرجير ورمان"),
            ("ما قبل التمرين", "كوب لبن خفيف + تمرتان"),
            ("العشاء", "200 جم صدر ديك رومي + كوسا وقرنبيط مشوي + زيت زيتون"),
        ],
    },
    {
        "title": "الثلاثاء",
        "meals": [
            ("الإفطار", "60 جم شوفان مطبوخ بالحليب قليل الدسم + بذور كتان + موز شرائح"),
            ("سناك",   "بيضتان مسلوقتان + خيار"),
            ("الغداء", "230 جم دجاج محشي بالخضار + 200 جم برغل + سلطة فتوش بدون خبز مقلي"),
            ("ما قبل التمرين", "كوب قهوة + ملعقة عسل"),
            ("العشاء", "سلطة تونة كبيرة + أفوكادو نصف ثمرة + شريحة خبز أسمر"),
        ],
    },
    {
        "title": "الأربعاء",
        "meals": [
            ("الإفطار", "4 بيضات عيون + شريحتا خبز شوفان + شريحة جبن شيدر قليل الدسم"),
            ("سناك",   "زبادي يوناني + 20 جم فستق + توت"),
            ("الغداء", "250 جم كبدة دجاج مشوية + 200 جم أرز بسمتي + سلطة خضراء"),
            ("ما قبل التمرين", "موزة + ملعقة زبدة فول سوداني"),
            ("العشاء", "200 جم روبيان مشوي + بطاطا حلوة مشوية 200 جم + خضار"),
        ],
    },
    {
        "title": "الخميس",
        "meals": [
            ("الإفطار", "عجة بالسبانخ (3 بيض + سبانخ + بصل) + شريحة خبز أسمر + أفوكادو"),
            ("سناك",   "30 جم لوز + برتقالة"),
            ("الغداء", "230 جم لحم غنم قليل الدهن مشوي + 180 جم أرز + تبولة"),
            ("ما قبل التمرين", "تمرتان + قهوة"),
            ("العشاء", "صدر دجاج مشوي 200 جم + سلطة كينوا بالخضار + زيت زيتون"),
        ],
    },
    {
        "title": "الجمعة (يوم مرن)",
        "meals": [
            ("الإفطار", "فول مدمس بزيت زيتون + 2 بيضة + شريحة خبز أسمر + جبن"),
            ("سناك",   "زبادي + 30 جم مكسرات مشكلة"),
            ("الغداء", "وجبة مفتوحة منزلية (مشاوي/مندي خفيف) — تحكّم بالكمية، أوقف عند 80% شبع"),
            ("سناك",   "فاكهة موسمية"),
            ("العشاء", "سلطة دجاج كبيرة + خبز شوفان شريحة"),
        ],
    },
]

for day in days:
    # Day header
    if pdf.get_y() > 240:
        pdf.add_page()
    pdf.ln(2)
    pdf.set_fill_color(*PRIMARY)
    pdf.rect(15, pdf.get_y(), 180, 7, "F")
    pdf.set_xy(15, pdf.get_y())
    pdf.set_font("Naskh", "B", 11)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(180, 7, ar(day["title"]), align="C")
    pdf.ln(8)

    for meal_name, meal_text in day["meals"]:
        if pdf.get_y() > 270:
            pdf.add_page()
        y = pdf.get_y()
        pdf.set_fill_color(*LIGHT_BG)
        # Meal label box on right
        pdf.set_xy(15 + 130, y)
        pdf.set_font("Naskh", "B", 10)
        pdf.set_text_color(*PRIMARY)
        pdf.cell(50, 8, ar(meal_name), align="R", fill=False)
        # Meal description (multi-line, fills available width)
        pdf.set_xy(15, y)
        pdf.set_font("Naskh", "", 10)
        pdf.set_text_color(*DARK)
        pdf.multi_cell(130, 5.5, ar(meal_text), align="R")
        # ensure spacing if multi-line ended above
        new_y = pdf.get_y()
        pdf.set_y(max(new_y, y + 8))
        pdf.ln(0.5)


# ---------- PAGE - SUPPLEMENTS + TRAINING + SLEEP ----------
pdf.add_page()
pdf.section_title("٤. المكمّلات والتدريب ونمط الحياة")

pdf.subsection("مكمّلات مقترحة (اختيارية)")
pdf.bullet_list([
    "بروتين مصل اللبن (Whey): 30 جم بعد التمرين عند صعوبة الوصول لـ 190 جم بروتين.",
    "الكرياتين مونوهيدرات: 5 جم يومياً — يدعم الأداء والاحتفاظ بالكتلة.",
    "فيتامين D3: 2000–4000 وحدة يومياً (يُفضّل بعد فحص مستوى الفيتامين).",
    "زيت السمك أوميغا-3: 2 جم EPA+DHA يومياً.",
    "مغنيسيوم جلايسينات: 300–400 ملج قبل النوم.",
])

pdf.subsection("التمرين")
pdf.bullet_list([
    "تمارين مقاومة 4 مرات أسبوعياً (تقسيم: علوي/سفلي أو Push/Pull/Legs).",
    "كارديو منخفض الشدة (مشي سريع 6–7 كم/ساعة) 30–40 دقيقة × 4 أيام.",
    "10,000 خطوة يومياً كهدف غير تفاوضي — يرفع النشاط خارج التمرين (NEAT).",
    "تجنّب الكارديو العنيف فور تمرين المقاومة لحماية اكتساب العضل.",
])

pdf.subsection("النوم والإجهاد")
pdf.bullet_list([
    "7–8 ساعات نوم متواصل — نقص النوم يرفع الكورتيزول ويعطّل خسارة الدهون.",
    "تجنّب الشاشات قبل النوم بـ 60 دقيقة.",
    "تقنيات تنفّس (4-7-8) أو 10 دقائق مشي بعد العشاء لتحسين هضم الكاربوهيدرات.",
])

pdf.subsection("المتابعة والقياس")
pdf.bullet_list([
    "إعادة قياس InBody كل 4 أسابيع في نفس التوقيت ونفس الشروط (صباحاً، صائماً).",
    "تصوير الوزن صباحاً 3 مرات أسبوعياً وأخذ المتوسّط بدل القراءة اليومية.",
    "صور أمامية وجانبية شهرياً — أصدق دليل بصري من الميزان.",
    "قياس محيط الخصر والذراع والفخذ مرة كل أسبوعين.",
])


# ---------- LAST PAGE - DOs / DON'Ts ----------
pdf.add_page()
pdf.section_title("٥. افعل / لا تفعل", color=DARK)

# DOs section in green
pdf.ln(1)
pdf.set_fill_color(*GREEN)
pdf.rect(15, pdf.get_y(), 180, 8, "F")
pdf.set_xy(15, pdf.get_y())
pdf.set_font("Naskh", "B", 12)
pdf.set_text_color(255, 255, 255)
pdf.cell(180, 8, ar("✓  افعل دائماً"), align="C")
pdf.ln(10)

dos = [
    "تناول البروتين أولاً في كل وجبة.",
    "اشرب الماء طوال اليوم، وكوب قبل كل وجبة.",
    "نَم مبكراً وأطفئ الأنوار للحصول على نوم عميق.",
    "حضّر وجبات اليوم التالي مساءً لتجنّب القرارات السريعة.",
    "اقرأ ملصقات الأطعمة وتحقّق من السكر المُضاف.",
    "خصّص يوماً مرناً واستمتع به دون شعور بالذنب.",
    "كافئ نفسك على الالتزام بمقاييس غير غذائية (ملابس، نشاط).",
]
pdf.bullet_list(dos, color=DARK)

pdf.ln(4)
pdf.set_fill_color(*ORANGE)
pdf.rect(15, pdf.get_y(), 180, 8, "F")
pdf.set_xy(15, pdf.get_y())
pdf.set_font("Naskh", "B", 12)
pdf.set_text_color(255, 255, 255)
pdf.cell(180, 8, ar("✗  تجنّب قدر الإمكان"), align="C")
pdf.ln(10)

donts = [
    "المشروبات الغازية والعصائر الجاهزة وكل شراب يحتوي سكراً مضافاً.",
    "الزيوت المهدرجة والوجبات السريعة المقلية.",
    "تخطّي وجبة الإفطار ثم الإفراط ليلاً.",
    "اتباع حميات قاسية (أقل من 1800 سعرة) — تُفقد العضل لا الدهن.",
    "وزن نفسك يومياً والشكوى من تذبذب الأرقام — الاتجاه الأسبوعي هو المهم.",
    "السهر بعد منتصف الليل — يُبطئ الأيض ويزيد الجوع التالي.",
    "التدخين والشيشة — تعطّل امتصاص فيتامين C وأوميغا-3.",
]
pdf.bullet_list(donts, color=DARK)

# Closing note
pdf.ln(6)
pdf.set_fill_color(*LIGHT_BG)
pdf.set_draw_color(*PRIMARY)
y = pdf.get_y()
pdf.rect(15, y, 180, 30, "DF")
pdf.set_xy(15, y + 3)
pdf.set_font("Naskh", "B", 12)
pdf.set_text_color(*PRIMARY)
pdf.cell(180, 6, ar("ملاحظة مهمة"), align="C")
pdf.set_xy(15, y + 11)
pdf.set_font("Naskh", "", 10)
pdf.set_text_color(*DARK)
pdf.multi_cell(180, 5.5,
               ar("هذه الخطة استرشادية بناءً على بيانات جهاز InBody فقط، ولا تُغني "
                  "عن استشارة طبيب أو أخصائي تغذية إذا كان هناك حالات مزمنة "
                  "(سكري، ضغط، غدة درقية، حساسية غذائية)."), align="C")


# ============================================================
out = "/home/user/watchman/nutrition_plan/خطة_غذائية_2026-05-12.pdf"
pdf.output(out)
print(f"PDF written to: {out}")
