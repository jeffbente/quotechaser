"""Builds dist/QuoteChaser-Kit.pdf — The Quote Chaser Kit for freelancers.

Run: python3 build_kit.py
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, NextPageTemplate, Flowable, CondPageBreak,
)

# ---------- fonts ----------
FD = "/usr/share/fonts/truetype/crosextra/"
JB = "/usr/share/fonts/truetype/jetbrains-mono/"
pdfmetrics.registerFont(TTFont("Body", FD + "Carlito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Body-B", FD + "Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-I", FD + "Carlito-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Body-BI", FD + "Carlito-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("Serif", FD + "Caladea-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Serif-B", FD + "Caladea-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Serif-I", FD + "Caladea-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Mono", JB + "JetBrainsMono-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Mono-B", JB + "JetBrainsMono-Bold.ttf"))
from reportlab.lib.fonts import addMapping
addMapping("Body", 0, 0, "Body"); addMapping("Body", 1, 0, "Body-B")
addMapping("Body", 0, 1, "Body-I"); addMapping("Body", 1, 1, "Body-BI")

# ---------- palette ----------
INK = colors.HexColor("#1B1F2A")
ACCENT = colors.HexColor("#E4572E")
ACCENT_SOFT = colors.HexColor("#FCE9E2")
PAPER = colors.HexColor("#F6F1E9")
MUTED = colors.HexColor("#6B7280")
RULE = colors.HexColor("#D9D3C7")
GREEN = colors.HexColor("#2E7D5B")
GREEN_SOFT = colors.HexColor("#E3F1EA")
WHITE = colors.white

W, H = letter
M = 0.75 * inch

# ---------- styles ----------
def S(name, **kw):
    base = dict(fontName="Body", fontSize=10.5, leading=15, textColor=INK)
    base.update(kw)
    return ParagraphStyle(name, **base)

body = S("body")
body_sm = S("body_sm", fontSize=9.5, leading=13)
muted = S("muted", fontSize=9.5, leading=13, textColor=MUTED)
kicker = S("kicker", fontName="Mono-B", fontSize=8.5, leading=11, textColor=ACCENT)
h1 = S("h1", fontName="Serif-B", fontSize=28, leading=32, spaceAfter=6)
lede = S("lede", fontName="Serif-I", fontSize=13, leading=18, textColor=MUTED, spaceAfter=14)
h2 = S("h2", fontName="Serif-B", fontSize=15, leading=19, spaceBefore=10, spaceAfter=6)
h3 = S("h3", fontName="Body-B", fontSize=11, leading=14, spaceAfter=3)
cell = S("cell", fontSize=9.5, leading=12.5)
cell_b = S("cell_b", fontName="Body-B", fontSize=9.5, leading=12.5)
cell_h = S("cell_h", fontName="Mono-B", fontSize=7.5, leading=10, textColor=WHITE)
mono = S("mono", fontName="Mono", fontSize=8.5, leading=12)
email = S("email", fontSize=10, leading=14.5)
bullet = S("bullet", leftIndent=14, bulletIndent=2, spaceAfter=3)

FIELD_N = [0]

# ---------- flowables ----------
class Section(Flowable):
    """Zero-size marker that sets the running header text."""
    def __init__(self, label):
        super().__init__(); self.label = label
    def wrap(self, aw, ah): return (0, 0)
    def draw(self): self.canv._section = self.label


class Field(Flowable):
    """A fillable text field drawn as an underline."""
    def __init__(self, width, height=18, label=None, multiline=False, name=None,
                 line=True, fontsize=10):
        super().__init__()
        self.width, self.height = width, height
        self.label, self.multiline, self.line, self.fs = label, multiline, line, fontsize
        FIELD_N[0] += 1
        self.name = name or f"f{FIELD_N[0]}"

    def wrap(self, aw, ah): return (self.width, self.height)

    def draw(self):
        c = self.canv
        if self.line:
            c.setStrokeColor(RULE); c.setLineWidth(0.8)
            if self.multiline:
                y = self.height - 18
                while y >= 0:
                    c.line(0, y, self.width, y); y -= 18
            else:
                c.line(0, 0, self.width, 0)
        x, y = c.absolutePosition(0, 0)
        c.acroForm.textfield(
            name=self.name, x=x, y=y + 1, width=self.width, height=self.height - 2,
            borderWidth=0, fillColor=None, borderColor=None, textColor=INK,
            fontName="Helvetica", fontSize=self.fs,
            fieldFlags="multiline" if self.multiline else "",
            forceBorder=False,
        )


class Check(Flowable):
    def __init__(self, size=10):
        super().__init__(); self.s = size
        FIELD_N[0] += 1; self.name = f"c{FIELD_N[0]}"
    def wrap(self, aw, ah): return (self.s, self.s)
    def draw(self):
        x, y = self.canv.absolutePosition(0, 0)
        self.canv.acroForm.checkbox(name=self.name, x=x, y=y, size=self.s,
                                    borderColor=MUTED, fillColor=WHITE,
                                    buttonStyle="check", borderWidth=0.8,
                                    textColor=ACCENT, forceBorder=True)


def P(t, st=body): return Paragraph(t, st)


def header(kick, title, intro=None):
    out = [P(kick.upper(), kicker), Spacer(1, 4), P(title, h1)]
    if intro: out.append(P(intro, lede))
    else: out.append(Spacer(1, 8))
    return out


def callout(text, title=None, bg=ACCENT_SOFT, bar=ACCENT, width=W - 2 * M):
    inner = []
    if title: inner.append(P(title, S("ct", fontName="Body-B", fontSize=10.5, leading=14, textColor=bar)))
    inner.append(P(text, body_sm))
    t = Table([[inner]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, bar),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return t


def bullets(items, st=bullet):
    return [Paragraph(i, st, bulletText="\u2022") for i in items]


def grid(data, widths, header_row=True, zebra=True, valign="TOP", pad=6, head_bg=INK):
    rows = []
    for r_i, r in enumerate(data):
        row = []
        for c in r:
            if isinstance(c, str):
                row.append(P(c, cell_h if (header_row and r_i == 0) else cell))
            else:
                row.append(c)
        rows.append(row)
    t = Table(rows, colWidths=widths, repeatRows=1 if header_row else 0)
    st = [
        ("VALIGN", (0, 0), (-1, -1), valign),
        ("LEFTPADDING", (0, 0), (-1, -1), pad), ("RIGHTPADDING", (0, 0), (-1, -1), pad),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, RULE),
    ]
    if header_row:
        st += [("BACKGROUND", (0, 0), (-1, 0), head_bg)]
    if zebra:
        for i in range(1 + header_row, len(rows), 2):
            st.append(("BACKGROUND", (0, i), (-1, i), PAPER))
    t.setStyle(TableStyle(st))
    return t


def email_card(num, title, when, subject, lines, note=None):
    head = Table([[P(f"<font name='Mono-B' color='#E4572E'>{num}</font>&nbsp;&nbsp;<b>{title}</b>",
                     S("eh", fontSize=11.5, leading=14)),
                   P(when, S("ew", fontName="Mono", fontSize=8, leading=10, textColor=MUTED, alignment=2))]],
                 colWidths=[(W - 2 * M) * 0.68, (W - 2 * M) * 0.32])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    inner = [P(f"<font name='Mono' size='8' color='#6B7280'>SUBJECT</font>&nbsp;&nbsp;<b>{subject}</b>", email),
             Spacer(1, 6)]
    for ln in lines:
        inner.append(P(ln, email)); inner.append(Spacer(1, 5))
    box = Table([[inner]], colWidths=[W - 2 * M])
    box.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.8, RULE), ("BACKGROUND", (0, 0), (-1, -1), WHITE),
        ("LEFTPADDING", (0, 0), (-1, -1), 14), ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 11), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    parts = [head, box]
    if note:
        parts += [Spacer(1, 4), P(f"<font color='#2E7D5B'><b>Why it works:</b></font> {note}", muted)]
    parts.append(Spacer(1, 14))
    return KeepTogether(parts)


# ---------- page decorations ----------
def on_body(c, doc):
    c.saveState()
    c.setFillColor(ACCENT); c.rect(M, H - 0.5 * inch, 18, 3, stroke=0, fill=1)
    c.setFont("Mono-B", 7.5); c.setFillColor(MUTED)
    c.drawString(M + 26, H - 0.5 * inch - 1, "THE QUOTE CHASER KIT")
    sec = getattr(c, "_section", "")
    c.drawRightString(W - M, H - 0.5 * inch - 1, sec.upper())
    c.setStrokeColor(RULE); c.setLineWidth(0.5)
    c.line(M, 0.55 * inch, W - M, 0.55 * inch)
    c.setFont("Mono", 7.5)
    c.drawString(M, 0.38 * inch, "Personal-use licence. Not for resale or redistribution.")
    c.setFont("Mono-B", 8); c.setFillColor(INK)
    c.drawRightString(W - M, 0.38 * inch, f"{doc.page:02d}")
    c.restoreState()


def on_cover(c, doc):
    c.saveState()
    c.setFillColor(INK); c.rect(0, 0, W, H, stroke=0, fill=1)
    # stacked "quote cards" motif
    for i, (dx, dy, col) in enumerate([(70, -40, colors.HexColor("#2A3040")),
                                        (40, -20, colors.HexColor("#353C50")),
                                        (0, 0, PAPER)]):
        x, y = W - 3.6 * inch + dx, 4.35 * inch + dy
        c.setFillColor(col); c.roundRect(x, y, 2.6 * inch, 3.3 * inch, 8, stroke=0, fill=1)
    x, y = W - 3.6 * inch, 4.35 * inch
    c.setFillColor(INK); c.setFont("Mono-B", 8); c.drawString(x + 18, y + 3.3 * inch - 28, "QUOTE #0427")
    c.setFillColor(MUTED); c.setFont("Mono", 7); c.drawString(x + 18, y + 3.3 * inch - 40, "VALID UNTIL 14 DAYS")
    c.setStrokeColor(RULE)
    for k in range(5):
        yy = y + 3.3 * inch - 70 - k * 22
        c.setLineWidth(5); c.setStrokeColor(colors.HexColor("#E2DBCF"))
        c.line(x + 18, yy, x + 18 + (120 - k * 14), yy)
        c.setFillColor(INK); c.setFont("Mono", 7); c.drawRightString(x + 2.6 * inch - 18, yy - 2, ["$1,200", "$800", "$650", "$400", "$350"][k])
    c.setFillColor(ACCENT); c.roundRect(x + 18, y + 22, 2.6 * inch - 36, 34, 5, stroke=0, fill=1)
    c.setFillColor(WHITE); c.setFont("Body-B", 12); c.drawCentredString(x + 1.3 * inch, y + 34, "ACCEPTED  \u2713")
    # title block
    c.setFillColor(ACCENT); c.rect(M, H - 1.35 * inch, 28, 4, stroke=0, fill=1)
    c.setFont("Mono-B", 9); c.setFillColor(colors.HexColor("#B9BDC7"))
    c.drawString(M, H - 1.1 * inch, "A FREELANCER'S FIELD KIT")
    c.setFillColor(WHITE); c.setFont("Serif-B", 54)
    c.drawString(M, 3.55 * inch, "The Quote")
    c.drawString(M, 2.85 * inch, "Chaser Kit")
    c.setFont("Serif-I", 16); c.setFillColor(colors.HexColor("#C9CDD6"))
    c.drawString(M, 2.35 * inch, "Price with confidence. Write quotes that close.")
    c.drawString(M, 2.05 * inch, "Follow up without feeling pushy.")
    c.setFont("Mono", 8.5); c.setFillColor(colors.HexColor("#8B91A0"))
    c.drawString(M, 1.35 * inch, "RATE CALCULATOR  \u00b7  QUOTE TEMPLATES  \u00b7  11 EMAIL SCRIPTS  \u00b7  OBJECTION PLAYBOOK  \u00b7  TRACKERS")
    c.setStrokeColor(colors.HexColor("#3A4152")); c.setLineWidth(0.6)
    c.line(M, 1.1 * inch, W - M, 1.1 * inch)
    c.drawString(M, 0.8 * inch, "Fillable PDF  \u00b7  Print-friendly  \u00b7  Edition 2027")
    c.restoreState()


# ---------- content ----------
def build(path):
    doc = BaseDocTemplate(path, pagesize=letter, leftMargin=M, rightMargin=M,
                          topMargin=0.85 * inch, bottomMargin=0.8 * inch,
                          title="The Quote Chaser Kit", author="Quote Chaser",
                          subject="Pricing, quoting and follow-up system for freelancers",
                          keywords="freelance, pricing, quote template, proposal, follow-up emails")
    fr = Frame(M, 0.8 * inch, W - 2 * M, H - 1.65 * inch, id="f", leftPadding=0, rightPadding=0,
               topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("cover", frames=[fr], onPage=on_cover),
                          PageTemplate("body", frames=[fr], onPageEnd=on_body)])
    CW = W - 2 * M
    s = [NextPageTemplate("body"), PageBreak()]

    # ---- 1. Welcome / how to use
    s += [Section("Start here")]
    s += header("Start here", "Most quotes don't lose.<br/>They go quiet.",
                "Around half of freelance quotes never get a yes or a no. They just stop. "
                "This kit is a system for the three places that happens: the price, the quote, and the follow-up.")
    rows = [["PART", "WHAT YOU'LL DO", "TIME"],
            [P("<b>1. Price</b>", cell), "Work out the lowest rate you can take, then the rate you should quote. Build three packages.", "30 min"],
            [P("<b>2. Quote</b>", cell), "Use the 9-part quote structure, a finished example and a blank template, then check scope before you send.", "20 min / quote"],
            [P("<b>3. Chase</b>", cell), "Follow a 30-day follow-up schedule with 11 email scripts you can copy and paste.", "5 min / touch"],
            [P("<b>4. Handle</b>", cell), "Answer the 8 most common objections. Negotiate without cutting your rate.", "As needed"],
            [P("<b>5. Track</b>", cell), "Log every quote, then review each win and loss so your close rate goes up each quarter.", "10 min / week"]]
    s += [grid(rows, [0.9 * inch, CW - 1.9 * inch, 1.0 * inch]), Spacer(1, 16)]
    s += [P("Your first 7 days", h2)]
    plan = [
        ("Day 1", "Fill in the Rate Calculator (p.3). Write your floor rate on a sticky note."),
        ("Day 2", "Build your Good / Better / Best packages (p.5)."),
        ("Day 3", "Turn your last quote into the 9-part structure (p.6\u20138)."),
        ("Day 4", "Load the 11 follow-up scripts (p.11\u201313) into your email templates or a text expander."),
        ("Day 5", "List every open quote from the last 90 days in the Tracker (p.16)."),
        ("Day 6", "Send the right script to each open quote. Most people get at least one reply on this day."),
        ("Day 7", "Book a weekly 10-minute 'chase block' in your calendar. Keep it every week."),
    ]
    prow = []
    for d, t in plan:
        prow.append([Check(10), P(f"<font name='Mono-B' color='#E4572E'>{d.upper()}</font>", cell), P(t, cell)])
    pt = Table(prow, colWidths=[22, 0.8 * inch, CW - 22 - 0.8 * inch])
    pt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("LINEBELOW", (0, 0), (-1, -1), 0.5, RULE),
                            ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                            ("LEFTPADDING", (0, 0), (-1, -1), 2)]))
    s += [pt, Spacer(1, 14)]
    s += [callout("Every blank line and checkbox in this PDF can be filled in. Open it in Acrobat Reader, Preview, "
                  "or your browser, type in your numbers and save. You can also print it. The pages are designed "
                  "to work in black and white.", "This PDF is fillable", GREEN_SOFT, GREEN)]
    s += [PageBreak()]

    # ---- 2. Rate calculator
    s += [Section("Part 1 \u00b7 Price")]
    s += header("Part 1 \u00b7 Price", "Rate Calculator",
                "Your rate isn't what you'd like to earn per hour. It's what each billable hour has to cover. "
                "Start from the life you need to pay for and work backwards.")

    def calc_row(n, label, hint, ex, name):
        return [P(f"<font name='Mono-B' color='#E4572E'>{n}</font>", cell),
                P(f"<b>{label}</b><br/><font color='#6B7280' size='8.5'>{hint}</font>", cell),
                P(f"<font name='Mono' color='#6B7280'>{ex}</font>", cell),
                Field(1.45 * inch, 18, name=name)]
    crow = [["#", "LINE ITEM", "EXAMPLE", "YOURS"],
            calc_row("A", "Take-home pay you want (per year)", "What you'd like to have after tax and costs", "$70,000", "rc_a"),
            calc_row("B", "Income + self-employment tax", "25\u201335% of A is a safe guess. Ask your accountant for your real figure.", "$25,000", "rc_b"),
            calc_row("C", "Business expenses", "Software, gear, insurance, accounting, coworking, training", "$8,000", "rc_c"),
            calc_row("D", "Benefits + buffer", "Retirement, health cover, and 2\u20133 months of savings for quiet periods", "$12,000", "rc_d"),
            calc_row("=", "Required revenue  (A+B+C+D)", "What the business has to bring in", "$115,000", "rc_rev"),
            calc_row("E", "Working weeks per year", "52, minus vacation, holidays and sick days", "46", "rc_e"),
            calc_row("F", "Billable hours per week", "Usually 50\u201360% of hours worked. Admin and sales aren't billable.", "22", "rc_f"),
            calc_row("=", "Billable hours per year  (E\u00d7F)", "", "1,012", "rc_hrs"),
            ]
    ct = grid(crow, [0.35 * inch, CW - 0.35 * inch - 1.0 * inch - 1.6 * inch, 1.0 * inch, 1.6 * inch], valign="MIDDLE")
    ct.setStyle(TableStyle([("BACKGROUND", (0, 5), (-1, 5), ACCENT_SOFT), ("BACKGROUND", (0, 8), (-1, 8), ACCENT_SOFT)]))
    s += [ct, Spacer(1, 14)]

    res = Table([
        [P("FLOOR RATE", kicker), P("QUOTE RATE", kicker), P("DAY RATE", kicker)],
        [P("Revenue \u00f7 billable hours", muted), P("Floor \u00d7 1.25 to 1.5", muted), P("Quote rate \u00d7 6", muted)],
        [P("<font name='Mono' size='9' color='#6B7280'>e.g. $114/hr</font>", cell), P("<font name='Mono' size='9' color='#6B7280'>e.g. $145\u2013170/hr</font>", cell), P("<font name='Mono' size='9' color='#6B7280'>e.g. $870\u20131,020</font>", cell)],
        [Field(1.9 * inch, 24, name="rc_floor", fontsize=14), Field(1.9 * inch, 24, name="rc_quote", fontsize=14), Field(1.9 * inch, 24, name="rc_day", fontsize=14)],
    ], colWidths=[CW / 3] * 3)
    res.setStyle(TableStyle([("BOX", (0, 0), (0, -1), 1, ACCENT), ("BOX", (1, 0), (1, -1), 1, INK), ("BOX", (2, 0), (2, -1), 1, INK),
                             ("LEFTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, 0), 10),
                             ("BOTTOMPADDING", (0, -1), (-1, -1), 12)]))
    s += [res, Spacer(1, 14)]
    s += [callout("Your <b>floor rate</b> is where you break even. It is not the rate to quote. Quote between 1.25\u00d7 and 1.5\u00d7 "
                  "your floor. That margin covers scope creep, late payers and the quotes that never close. "
                  "A day rate is about 6 billable hours. Clients usually pay a little less per hour for a day booking, "
                  "and in return you get a whole day of work in one booking.", "Floor rate vs. quote rate")]
    s += [PageBreak()]

    # ---- 3. Pricing models
    s += [Section("Part 1 \u00b7 Price")]
    s += header("Part 1 \u00b7 Price", "Choose your pricing model",
                "Hourly pricing caps what you can earn, because you're paid less as you get faster. Use this table "
                "to choose a model for each project.")
    pm = [["MODEL", "BEST FOR", "WATCH OUT FOR", "HOW TO QUOTE IT"],
          [P("<b>Hourly</b>", cell), "Unclear scope, ongoing support, discovery calls", "Clients ask about your hours, and you earn less as you get faster", "Cap it: \u201cestimated 12\u201315 hrs, capped at 15 unless you approve more.\u201d"],
          [P("<b>Fixed project</b>", cell), "Clear deliverables you've done before", "Scope creep. Always write an 'out of scope' list.", "Estimated hours \u00d7 quote rate \u00d7 1.2 risk buffer, then round up"],
          [P("<b>Value-based</b>", cell), "Work tied to revenue, leads or cost savings", "Needs a discovery call where you get real numbers", "10\u201320% of the first-year value the client says the work will bring"],
          [P("<b>Retainer</b>", cell), "Ongoing content, design, dev or ops", "Unused hours. Say whether they roll over or expire.", "Monthly fee for a set amount of work, paid up front, 3-month minimum"],
          [P("<b>Productized</b>", cell), "Repeatable offers: audits, logos, setups", "Clients asking for custom changes. Price any extras separately.", "One fixed price, a fixed process and a fixed timeline. Listed publicly."],
          ]
    s += [grid(pm, [1.05 * inch, 1.75 * inch, 1.85 * inch, CW - 4.65 * inch]), Spacer(1, 16)]
    s += [P("The fixed-price formula", h2)]
    ft = Table([[P("<font name='Mono-B' size='11'>(estimated hours \u00d7 quote rate) \u00d7 1.2 + costs passed through = project price</font>", S("fx", textColor=WHITE, fontSize=11, leading=15))]],
               colWidths=[CW])
    ft.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), INK), ("LEFTPADDING", (0, 0), (-1, -1), 14),
                            ("TOPPADDING", (0, 0), (-1, -1), 12), ("BOTTOMPADDING", (0, 0), (-1, -1), 12)]))
    s += [ft, Spacer(1, 8)]
    s += bullets([
        "<b>The 1.2 buffer</b> covers the 20% you didn't plan for: extra feedback rounds, delays and calls. Every project has some.",
        "<b>Round up to a 'confident' number.</b> $3,850 sounds like you worked it out from hours. $4,000 sounds like you know what the work is worth.",
        "<b>Leave hours out of the quote.</b> Clients pay for an outcome. If they see hours, they start negotiating hours.",
    ])
    s += [Spacer(1, 10), P("Work it out for your next project", h2)]
    fx = Table([[P("Estimated hours", cell_b), Field(1.0 * inch, name="fx_h"), P("\u00d7 rate", cell_b), Field(1.0 * inch, name="fx_r"),
                 P("\u00d7 1.2 + costs", cell_b), Field(0.9 * inch, name="fx_c"), P("= price", cell_b), Field(1.0 * inch, name="fx_p")]],
               colWidths=[1.05 * inch, 1.05 * inch, 0.55 * inch, 1.05 * inch, 0.85 * inch, 0.95 * inch, 0.5 * inch, CW - 6.0 * inch])
    fx.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("LEFTPADDING", (0, 0), (-1, -1), 2)]))
    s += [fx, PageBreak()]

    # ---- 4. Package builder
    s += [Section("Part 1 \u00b7 Price")]
    s += header("Part 1 \u00b7 Price", "Good / Better / Best",
                "With one price, the client decides yes or no. With three options, they decide which one. "
                "Most buyers choose the middle option, so build that one first.")
    s += bullets([
        "<b>Better</b> is the package you actually want to sell. Price it at your full quote rate.",
        "<b>Good</b> is about 60% of Better. Remove things the client will miss, not things that are essential.",
        "<b>Best</b> is about 2\u20132.5\u00d7 Better. It makes Better look reasonable, and some clients will buy it.",
        "Name packages after outcomes (\u201cLaunch\u201d, \u201cGrow\u201d, \u201cDominate\u201d), not sizes (\u201cS / M / L\u201d).",
    ])
    s += [Spacer(1, 10)]

    def pkg_col(tier, mult, color, key):
        col = [P(tier.upper(), S("pk", fontName="Mono-B", fontSize=9, leading=11, textColor=color)),
               P(mult, muted), Spacer(1, 6),
               P("Package name", S("pl", fontSize=8, leading=10, textColor=MUTED)), Field(2.0 * inch, 20, name=f"{key}_n"),
               Spacer(1, 6),
               P("Price", S("pl", fontSize=8, leading=10, textColor=MUTED)), Field(2.0 * inch, 22, name=f"{key}_p", fontsize=13),
               Spacer(1, 8), P("What's included", S("pl", fontSize=8, leading=10, textColor=MUTED)),
               Field(2.0 * inch, 150, multiline=True, name=f"{key}_i"), Spacer(1, 6),
               P("Delivery time", S("pl", fontSize=8, leading=10, textColor=MUTED)), Field(2.0 * inch, 20, name=f"{key}_t")]
        return col
    pk = Table([[pkg_col("Good", "\u2248 0.6\u00d7 Better", MUTED, "pg"),
                 pkg_col("Better \u2605", "Your full quote rate", ACCENT, "pb"),
                 pkg_col("Best", "\u2248 2\u20132.5\u00d7 Better", INK, "px")]],
               colWidths=[CW / 3] * 3)
    pk.setStyle(TableStyle([("BOX", (0, 0), (0, 0), 0.8, RULE), ("BOX", (1, 0), (1, 0), 1.6, ACCENT), ("BOX", (2, 0), (2, 0), 0.8, RULE),
                            ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#FFF8F5")),
                            ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 12),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 12), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    s += [pk, Spacer(1, 14)]
    s += [callout("Brand designer: <b>Launch $1,800</b> (logo + colors), <b>Brand Kit $3,200</b> (logo, type, colors, "
                  "social templates, 20-page guidelines), <b>Brand Partner $7,500</b> (Brand Kit + website design + 3 months of "
                  "on-call design support). Most clients will choose Brand Kit. The $7,500 option is the reason "
                  "$3,200 feels reasonable.", "Example")]
    s += [PageBreak()]

    # ---- 5. Quote anatomy
    s += [Section("Part 2 \u00b7 Quote")]
    s += header("Part 2 \u00b7 Quote", "The 9-part quote that closes",
                "A price list tells the client what things cost. A quote that closes shows them you understood the problem "
                "and makes the next step easy.")
    parts = [
        ("01", "Their problem, in their words", "Quote the client from your discovery call. When they read it, they should think \u201cyes, that's it.\u201d"),
        ("02", "The outcome", "Describe what changes for them once the work is done. Put this before the list of deliverables."),
        ("03", "Scope: what's included", "Specific deliverables with numbers: \u201c5 pages\u201d, \u201c2 revision rounds\u201d, \u201c1 training call\u201d."),
        ("04", "Out of scope", "The section that protects your margin. Anything not listed is quoted separately."),
        ("05", "Timeline & milestones", "Dates for each milestone, plus what you need from them and by when."),
        ("06", "Options & investment", "Your Good / Better / Best packages, with Better marked as the recommended option."),
        ("07", "Payment terms", "50% deposit to start, 50% on delivery (or monthly in advance). Late fee and kill fee."),
        ("08", "Expiry date", "\u201cValid for 14 days.\u201d A real deadline is a fair reason to follow up later."),
        ("09", "One clear next step", "\u201cReply 'Go with Better' and I'll send the invoice and kickoff dates.\u201d Give them one action only."),
    ]
    rows = []
    for n, t, d in parts:
        rows.append([P(f"<font name='Mono-B' size='14' color='#E4572E'>{n}</font>", cell),
                     P(f"<b>{t}</b><br/>{d}", cell)])
    at = Table(rows, colWidths=[0.6 * inch, CW - 0.6 * inch])
    at.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.5, RULE),
                            ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                            ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    s += [at, Spacer(1, 14)]
    s += [callout("Send your quote within <b>24 hours</b> of the discovery call. The client is most interested right after "
                  "the call, and each day you wait makes a yes less likely. If you need longer, say when it will arrive: "
                  "\u201cYou'll have it by Thursday 10am.\u201d Then send it on time.", "Speed matters")]
    s += [PageBreak()]

    # ---- 6. Example quote
    s += [Section("Part 2 \u00b7 Quote")]
    s += header("Part 2 \u00b7 Quote", "A finished example",
                "A fictional web project written in the 9-part structure. Swap in your own client and work.")
    qhead = Table([[P("<font name='Serif-B' size='16'>Website Refresh Proposal</font><br/>"
                      "<font color='#6B7280'>Prepared for Harbor &amp; Pine Dental \u00b7 Quote #0427 \u00b7 Valid until March 14</font>", body),
                    P("<font name='Mono-B' color='#E4572E'>RECOMMENDED</font><br/><font name='Serif-B' size='18'>$6,400</font>",
                      S("qr", alignment=2, leading=20))]], colWidths=[CW * 0.7, CW * 0.3])
    qhead.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 1.5, INK), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
    s += [qhead, Spacer(1, 10)]
    qs = S("qs", fontSize=9.8, leading=13.5)
    ql = S("ql", fontName="Mono-B", fontSize=7.5, leading=10, textColor=ACCENT, spaceBefore=6)
    s += [P("01 \u00b7 WHAT YOU TOLD ME", ql),
          P("\u201cWe get lots of visitors but almost no online bookings. Most new patients still phone us, and the front desk can't keep up.\u201d", qs),
          P("02 \u00b7 THE OUTCOME", ql),
          P("A site that turns visitors into booked appointments without a phone call. The goal is to move 30% of new-patient bookings online within 90 days of launch.", qs),
          P("03 / 04 \u00b7 SCOPE", ql)]
    sc = Table([[P("<b>Included</b>", qs), P("<b>Not included</b> (quoted separately if needed)", qs)],
                [P("\u2022 Redesign of 6 pages<br/>\u2022 Online booking connected to your scheduling system<br/>\u2022 Mobile-first build, page speed score 90+<br/>\u2022 2 revision rounds per milestone<br/>\u2022 60-min staff training + recorded walkthrough", qs),
                 P("\u2022 Copywriting (I'll edit your copy for length)<br/>\u2022 Photography<br/>\u2022 Ongoing SEO or ads<br/>\u2022 Hosting fees<br/>\u2022 Changes after sign-off ($145/hr)", qs)]],
               colWidths=[CW / 2] * 2)
    sc.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, -1), GREEN_SOFT), ("BACKGROUND", (1, 0), (1, -1), PAPER),
                            ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    s += [sc, P("05 \u00b7 TIMELINE", ql),
          P("<b>Wk 1</b> Kickoff + you send content \u2192 <b>Wk 2\u20133</b> Design \u2192 <b>Wk 4\u20135</b> Build + booking setup \u2192 <b>Wk 6</b> Testing, training, launch. "
            "The schedule depends on content arriving by the end of week 1.", qs),
          P("06 \u00b7 OPTIONS", ql)]
    op = [["", "ESSENTIALS", "GROWTH  \u2605", "PARTNER"],
          [P("<b>Investment</b>", qs), P("$3,900", qs), P("<b>$6,400</b>", qs), P("$12,500", qs)],
          [P("Includes", qs), P("4-page refresh, booking button", qs), P("Everything above in scope", qs), P("Growth + 6 months of monthly updates & reporting", qs)]]
    ot = grid(op, [1.0 * inch, (CW - 1.0 * inch) / 3, (CW - 1.0 * inch) / 3, (CW - 1.0 * inch) / 3], zebra=False)
    ot.setStyle(TableStyle([("BACKGROUND", (2, 1), (2, -1), ACCENT_SOFT), ("BACKGROUND", (2, 0), (2, 0), ACCENT)]))
    s += [ot, P("07 / 08 / 09 \u00b7 TERMS & NEXT STEP", ql),
          P("50% deposit to book your start date, 50% on launch. Invoices are due within 7 days. This quote is valid until <b>March 14</b>. "
            "<b>Next step:</b> reply \u201cGrowth\u201d and I'll send the deposit invoice and confirm April 3 as the kickoff date.", qs)]
    s += [PageBreak()]

    # ---- 7. Blank quote template
    s += [Section("Part 2 \u00b7 Quote")]
    s += header("Part 2 \u00b7 Quote", "Your quote, drafted", None)
    lab = S("lab", fontName="Mono-B", fontSize=7.5, leading=10, textColor=ACCENT, spaceBefore=4, spaceAfter=2)
    top = Table([[[P("CLIENT", lab), Field(CW / 2 - 12, name="q_client")],
                  [P("QUOTE # / VALID UNTIL", lab), Field(CW / 2 - 12, name="q_num")]]], colWidths=[CW / 2] * 2)
    top.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    s += [top]
    for key, label, h in [("q_prob", "01 \u00b7 THEIR PROBLEM, IN THEIR WORDS", 40), ("q_out", "02 \u00b7 THE OUTCOME", 40)]:
        s += [P(label, lab), Field(CW, h, multiline=True, name=key)]
    sc2 = Table([[[P("03 \u00b7 INCLUDED", lab), Field(CW / 2 - 12, 76, multiline=True, name="q_in")],
                  [P("04 \u00b7 NOT INCLUDED", lab), Field(CW / 2 - 12, 76, multiline=True, name="q_outsc")]]], colWidths=[CW / 2] * 2)
    sc2.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    s += [sc2, P("05 \u00b7 TIMELINE & MILESTONES", lab), Field(CW, 40, multiline=True, name="q_time"),
          P("06 \u00b7 OPTIONS & INVESTMENT", lab)]
    opt = [["", "OPTION A", "OPTION B  \u2605", "OPTION C"],
           [P("<b>Name</b>", cell), Field(1.7 * inch, name="qa_n"), Field(1.7 * inch, name="qb_n"), Field(1.7 * inch, name="qc_n")],
           [P("<b>Price</b>", cell), Field(1.7 * inch, name="qa_p"), Field(1.7 * inch, name="qb_p"), Field(1.7 * inch, name="qc_p")],
           [P("<b>Includes</b>", cell), Field(1.7 * inch, 40, multiline=True, name="qa_i"), Field(1.7 * inch, 40, multiline=True, name="qb_i"), Field(1.7 * inch, 40, multiline=True, name="qc_i")]]
    s += [grid(opt, [0.95 * inch] + [(CW - 0.95 * inch) / 3] * 3, zebra=False, valign="BOTTOM")]
    tail = Table([[[P("07 \u00b7 PAYMENT TERMS", lab), Field(CW / 2 - 12, 36, multiline=True, name="q_pay")],
                   [P("09 \u00b7 THE ONE NEXT STEP", lab), Field(CW / 2 - 12, 36, multiline=True, name="q_next")]]], colWidths=[CW / 2] * 2)
    tail.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    s += [tail, PageBreak()]

    # ---- 8. Scope checklist
    s += [Section("Part 2 \u00b7 Quote")]
    s += header("Part 2 \u00b7 Quote", "Pre-send scope checklist",
                "Most freelance disputes come from something the quote didn't mention. Spend two minutes on this list before every send.")
    groups = [
        ("Scope", ["Deliverables are numbered and countable",
                   "Number of revision rounds is stated, plus the rate for extra rounds",
                   "'Not included' list is written out",
                   "It's clear who supplies content, copy, images and logins, and by when",
                   "Change request process: \u201cnew requests are quoted before work starts\u201d"]),
        ("Money", ["Deposit before work starts (30\u201350%)",
                   "Payment due date (net 7 or net 14, not net 30)",
                   "Late fee (e.g. 1.5% per month on overdue invoices)",
                   "Kill fee if they cancel partway through (e.g. 25% of remaining balance)",
                   "Rush fee for timelines shorter than standard (+25\u201350%)",
                   "Costs passed through (fonts, plugins, stock, hosting) are listed"]),
        ("Protection", ["Ownership of the work transfers on final payment, not before",
                        "You can show the work in your portfolio (or it's marked as confidential)",
                        "Communication channel and your response time are stated",
                        "Project pauses if they go silent for more than 10 business days",
                        "Quote has an expiry date"]),
        ("Closing", ["The client's own words appear in the first section",
                     "One option is marked as recommended",
                     "Only one call to action",
                     "Proofread names, dates and totals. A misspelled name costs trust."]),
    ]
    for g, items in groups:
        rows = [[Check(10), P(i, cell)] for i in items]
        t = Table(rows, colWidths=[22, CW - 22])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 3),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 2)]))
        s += [KeepTogether([P(g, h3), t, Spacer(1, 8)])]
    s += [PageBreak()]

    # ---- 9. Follow-up cadence
    s += [Section("Part 3 \u00b7 Chase")]
    s += header("Part 3 \u00b7 Chase", "The 30-day follow-up schedule",
                "Most freelancers send one follow-up, or none, and then wait. Clients are rarely saying no when they go quiet. "
                "Usually they're busy. A follow-up schedule that keeps being useful will win back many of those quotes.")
    cad = [["DAY", "TOUCH", "GOAL", "SCRIPT"],
           ["0", P("<b>Send the quote</b> + ask when they'll decide", cell), "Agree a decision date", "#1"],
           ["1", P("<b>Short video walkthrough</b> (optional)", cell), "Stand out and answer questions early", "#2"],
           ["3", P("<b>Something useful</b>: a resource, idea or quick win", cell), "Show value without asking for anything", "#3"],
           ["7", P("<b>Check-in</b> with one easy question", cell), "Find out what's holding them up", "#4"],
           ["12", P("<b>Calendar slot</b> about to go", cell), "A real reason to decide now", "#5"],
           ["17", P("<b>Expiry notice</b>", cell), "Give a firm date and a smaller option", "#6"],
           ["24", P("<b>Short version</b> (scaled-down option)", cell), "Offer a smaller first step", "#7"],
           ["30", P("<b>Closing-the-file email</b>", cell), "Get a clear answer, which is often a yes", "#8"],
           ["90", P("<b>Reconnect</b>", cell), "Catch them when timing is better", "#9"],
           ]
    for r in cad[1:]:
        r[0] = P(f"<font name='Mono-B' size='13' color='#E4572E'>{r[0]}</font>", cell)
        r[3] = P(f"<font name='Mono-B'>{r[3]}</font>", cell)
    s += [grid(cad, [0.6 * inch, 2.9 * inch, CW - 4.2 * inch, 0.7 * inch], valign="MIDDLE"), Spacer(1, 14)]
    s += [P("Rules of the chase", h2)]
    s += bullets([
        "<b>Each message must be useful by itself.</b> \u201cJust checking in\u201d doesn't give them anything. Add new information each time.",
        "<b>Reply in the same email thread.</b> The quote stays one click away.",
        "<b>Stop when they answer.</b> Any reply, even \u201cnot yet\u201d, ends the schedule. Then agree a date for the next contact.",
        "<b>Change channel once.</b> If email gets no reply by day 12, send one short message on LinkedIn or by text.",
        "<b>Keep it short.</b> Follow-ups should be under 90 words. The quote has already done the detailed explaining.",
    ])
    s += [Spacer(1, 6), callout("Following up is part of good service. People who request a quote mean to act on it, then other "
                                "work gets in the way. If you follow up politely and give a clear deadline, you make the decision "
                                "easier for them.", "On feeling pushy", GREEN_SOFT, GREEN)]
    s += [PageBreak()]

    # ---- 10-13. Email scripts
    s += [Section("Part 3 \u00b7 Chase")]
    s += header("Part 3 \u00b7 Chase", "11 follow-up scripts",
                "Copy and paste these. Change the [brackets] and keep the structure. Nine follow the schedule above. "
                "Two are for specific situations.")
    s += [email_card("#1", "The send", "DAY 0", "Your [project] proposal \u2013 3 options inside", [
        "Hi [Name],",
        "Thanks again for the call. It's clear [their problem, in their words] is costing you [time/money/patients].",
        "The proposal is attached. I've recommended <b>[Option B]</b> because [one-line reason linked to their goal].",
        "When do you expect to decide? I'm holding [start date] for you until [expiry date].",
        "[Your name]"],
        "Asking for a decision date gets them to commit to a timeline. Each later follow-up can refer to it.")]
    s += [email_card("#2", "The walkthrough", "DAY 1", "2-min walkthrough of your proposal", [
        "Hi [Name], I recorded a 2-minute video that walks through the proposal, mainly the [timeline/option B] part: [link]",
        "That way you can share it with [partner/team] without having to explain it yourself.",
        "[Your name]"],
        "Quotes often need approval from someone who wasn't on the call. The video lets your client pass it on easily.")]
    s += [email_card("#3", "The value-add", "DAY 3", "Idea for [their business] (whatever you decide)", [
        "Hi [Name],",
        "I was looking at [their site/process] again and noticed [specific small issue]. A quick fix: [1\u20132 sentence actionable tip].",
        "This is useful whether or not we work together. If you do go ahead with [Option B], it's already included.",
        "[Your name]"],
        "Helping them for free makes them more likely to want to repay you. It also shows the kind of thinking they'd be paying for.")]
    s += [email_card("#4", "The one-question check-in", "DAY 7", "Re: Your [project] proposal", [
        "Hi [Name], a quick question: is anything in the proposal unclear, or does it need adjusting to fit?",
        "Happy to change the scope, timeline or payment schedule if that helps.",
        "[Your name]"],
        "A yes-or-no question about a possible problem is easy to answer. Clients reply to it far more than to \u201cany update?\u201d")]
    s += [email_card("#5", "The calendar", "DAY 12", "Holding [start date] for you", [
        "Hi [Name],",
        "Another project has asked about [start date]. I'd like to keep the slot for you, but I can only hold it until [day].",
        "If you'd like to go ahead, reply \u201chold it\u201d and I'll send the deposit invoice.",
        "[Your name]"],
        "This is only true if it's true. Never invent a competing client. Your calendar does fill up, so use it when it's real.")]
    s += [email_card("#6", "The expiry", "DAY 17", "Proposal expires Friday", [
        "Hi [Name], your proposal expires this Friday, [date]. After that I'll need to re-quote based on my schedule and rates at that time.",
        "If timing or budget is the issue, I can also start with just [smaller first phase] for [price].",
        "[Your name]"],
        "A real deadline together with a smaller option gives them two ways to say yes.")]
    s += [email_card("#7", "The smaller start", "DAY 24", "A smaller way to start", [
        "Hi [Name],",
        "If the full project is too much right now, here's a smaller version: <b>[single deliverable]</b> for <b>[price]</b>, done in [time].",
        "It solves [the most urgent part of their problem], and you can add the rest later.",
        "[Your name]"],
        "This lowers the risk of saying yes. A small project is how many larger client relationships begin.")]
    s += [email_card("#8", "The closing-the-file email", "DAY 30", "Should I close your file?", [
        "Hi [Name],",
        "I haven't heard back, so I'm guessing [project] isn't a priority right now, which is completely fine.",
        "I'll close the file on my side for now. If anything changes, reply to this email and we'll pick it up from here.",
        "[Your name]"],
        "Saying you'll close the file often gets a reply when nothing else has. Many clients answer with \u201cno, wait!\u201d")]
    s += [email_card("#9", "The reconnect", "DAY 90", "Checking back on [project]", [
        "Hi [Name], it's been a few months since we talked about [project]. How are [their problem] and [their goal] going?",
        "I have availability from [month] if it's back on the list.",
        "[Your name]"],
        "Budgets change by quarter. This short message reaches them when they're planning the next one.")]
    s += [email_card("+A", "After a \u201cno\u201d", "SITUATIONAL", "Re: Your [project] proposal", [
        "Thanks for letting me know, [Name]. I appreciate the straight answer.",
        "To help me improve: was it mainly price, timing, scope, or fit? A one-word reply is plenty.",
        "Best of luck with [project]. My door's open if anything changes.",
        "[Your name]"],
        "This gives you data for your win/loss review. About 1 in 10 of these turns back into a project.")]
    s += [email_card("+B", "The LinkedIn / text nudge", "SITUATIONAL", "(no subject \u2013 short message)", [
        "Hi [Name], I sent over the [project] proposal on [date]. It may have gone to spam. Shall I send it again here?"],
        "Use this once, around day 12, if email is getting no reply. Mentioning spam lets them reply without feeling bad about the delay.")]
    s += [PageBreak()]

    # ---- 14-15. Objections
    s += [Section("Part 4 \u00b7 Handle")]
    s += header("Part 4 \u00b7 Handle", "The objection playbook",
                "An objection usually means the client has a question, not that they've said no. Agree with how they feel, "
                "ask what's behind it, then make it easy for them to say yes.")
    objs = [
        ("\u201cIt's more than we expected.\u201d",
         "Is it more than the result is worth to you, or more than you can spend right now?",
         "Ask before you change anything. If it's <b>cash flow</b>, offer to split the payment into 3. If it's <b>value</b>, go back to their numbers (\u201cyou said each new client is worth $2,000\u2026\u201d). If it's <b>budget</b>, remove scope to lower the price. Don't drop the rate."),
        ("\u201cWe need to think about it.\u201d",
         "Of course. Usually that means one part doesn't feel right yet. Which part is it for you?",
         "Find the real concern. Then agree a decision date: \u201cShall I check back Thursday?\u201d"),
        ("\u201cWe got a cheaper quote.\u201d",
         "That makes sense. Can I ask what's included in theirs? I want to make sure you're comparing the same things.",
         "Compare scope line by line: revisions, support, what isn't included. If theirs genuinely covers the same work for less, wish them well. You won't win every quote on price, and you don't need to."),
        ("\u201cCan you do it for less?\u201d",
         "Yes. Here's what I'd remove to get to [lower price]: [items].",
         "Lower the price only by removing scope. Your rate stays the same. This also shows the client what the full price pays for."),
        ("\u201cNow's not a good time.\u201d",
         "Understood. When would be? I'll make a note to contact you then, and I can hold a start date with a smaller deposit.",
         "Get a date. Add it to your tracker. Use script #9 when the date comes."),
        ("\u201cI need to check with my partner / boss.\u201d",
         "Makes sense. What do you think they'll ask about first? I can prepare that, or join a 15-minute call with you both.",
         "Help your client present it to the decision-maker. Send them script #2 (the video) to forward on."),
        ("\u201cSend me more information.\u201d",
         "Happy to. So I send the right thing, what would help you decide: examples, process, or references?",
         "Sometimes this is a polite no. A specific question tells you whether they're still interested."),
        ("\u201cWe'll do it in-house.\u201d",
         "That can work well. Would a 1-hour strategy session to set your team up be useful? It's [price].",
         "Turn the no into a smaller paid piece of work. It may grow into the full project later."),
    ]
    for q, say, how in objs:
        t = Table([[P(f"<font name='Serif-B' size='12.5'>{q}</font>", body)],
                   [P(f"<font name='Mono-B' size='7.5' color='#2E7D5B'>SAY</font>&nbsp;&nbsp;<i>\u201c{say}\u201d</i>", body_sm)],
                   [P(f"<font name='Mono-B' size='7.5' color='#E4572E'>THEN</font>&nbsp;&nbsp;{how}", body_sm)]],
                  colWidths=[CW])
        t.setStyle(TableStyle([("LINEBELOW", (0, -1), (-1, -1), 0.5, RULE), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, -1), (-1, -1), 8)]))
        s += [KeepTogether([t, Spacer(1, 3)])]
    s += [PageBreak()]

    # ---- 16. Negotiation rules
    s += [Section("Part 4 \u00b7 Handle")]
    s += header("Part 4 \u00b7 Handle", "Negotiating without cutting your rate",
                "Write these rules down before a negotiation starts. It's much harder to stick to your price when you're deciding on the spot.")
    rules = [
        ("Trade something for every concession.", "If they get something, you get something back: a smaller scope, faster payment, a case study or a referral."),
        ("Lower scope, not your rate.", "Cutting your rate tells the client your first price was padded. Cutting scope keeps your price believable."),
        ("Agree a discount for paying in full up front.", "Offer 5% off for full payment before work starts. They save money and you get paid with no risk."),
        ("Don't negotiate against yourself.", "After you state a price, stop talking. Don't add \u201cbut I'm flexible\u201d before they've replied."),
        ("Know your walk-away number.", "Write it below. If a deal is below this number, decline it."),
        ("Put every change in writing.", "Send an updated quote after any change, even a small one. Spoken agreements lead to disputes."),
    ]
    for i, (t, d) in enumerate(rules, 1):
        s += [Table([[P(f"<font name='Mono-B' size='16' color='#E4572E'>{i}</font>", body), P(f"<b>{t}</b><br/>{d}", body)]],
                    colWidths=[0.45 * inch, CW - 0.45 * inch],
                    style=TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                      ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))]
    s += [Spacer(1, 6), P("Your trade menu", h2),
          P("Things you can offer instead of a lower rate. Fill these in now so you have them ready during a negotiation.", muted), Spacer(1, 6)]
    tm = [["IF THEY WANT\u2026", "I CAN OFFER\u2026", "IN EXCHANGE FOR\u2026"],
          [P("<i>A lower price</i>", cell), P("<i>Remove the training call</i>", cell), P("<i>Same timeline</i>", cell)],
          ] + [[Field(2.0 * inch, name=f"tm{i}a"), Field(2.2 * inch, name=f"tm{i}b"), Field(2.2 * inch, name=f"tm{i}c")] for i in range(5)]
    s += [grid(tm, [CW / 3] * 3, zebra=False, valign="BOTTOM"), Spacer(1, 14)]
    wa = Table([[P("<b>My walk-away number</b><br/><font color='#6B7280' size='9'>I won't take a project below this price:</font>", body),
                 Field(2.4 * inch, 26, name="walkaway", fontsize=14)]], colWidths=[CW - 2.6 * inch, 2.6 * inch])
    wa.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.2, ACCENT), ("LEFTPADDING", (0, 0), (-1, -1), 14),
                            ("TOPPADDING", (0, 0), (-1, -1), 12), ("BOTTOMPADDING", (0, 0), (-1, -1), 12), ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
    s += [wa, PageBreak()]

    # ---- 17. Quote tracker
    s += [Section("Part 5 \u00b7 Track")]
    s += header("Part 5 \u00b7 Track", "Quote tracker",
                "Every open quote goes on this list. Use the \u2018Next touch\u2019 column as your follow-up list each week. "
                "Print several copies or duplicate the page.")
    cols = [1.25, 1.2, 0.7, 0.6, 0.75, 0.8, CW / inch - 5.3]
    tr = [["CLIENT", "PROJECT", "VALUE", "SENT", "NEXT TOUCH", "STAGE", "NOTES"]]
    for i in range(16):
        tr.append([Field(c * inch - 8, 18, name=f"tr{i}_{j}", line=False, fontsize=8.5) for j, c in enumerate(cols)])
    tt = Table(tr, colWidths=[c * inch for c in cols], repeatRows=1)
    tts = [("BACKGROUND", (0, 0), (-1, 0), INK), ("GRID", (0, 0), (-1, -1), 0.5, RULE),
           ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
           ("TOPPADDING", (0, 1), (-1, -1), 4), ("BOTTOMPADDING", (0, 1), (-1, -1), 4), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]
    for i in range(2, 17, 2): tts.append(("BACKGROUND", (0, i), (-1, i), PAPER))
    tr[0] = [P(x, cell_h) for x in tr[0]]
    tt = Table(tr, colWidths=[c * inch for c in cols], repeatRows=1); tt.setStyle(TableStyle(tts))
    s += [tt, Spacer(1, 10),
          P("<font name='Mono-B' size='8' color='#6B7280'>STAGES</font>&nbsp;&nbsp;"
            "<b>S</b> Sent \u00b7 <b>E</b> Engaged (replied) \u00b7 <b>N</b> Negotiating \u00b7 <b>W</b> Won \u00b7 <b>L</b> Lost \u00b7 <b>P</b> Paused (follow-up date set)", body_sm)]
    s += [PageBreak()]

    # ---- 18. Win/loss + metrics
    s += [Section("Part 5 \u00b7 Track")]
    s += header("Part 5 \u00b7 Track", "Quarterly review",
                "These four numbers show where you're losing work. Calculate them once a quarter and work on the weakest one.")
    mt = [["METRIC", "FORMULA", "GOOD TARGET", "Q1", "Q2", "Q3", "Q4"]]
    for name, f, tgt in [("Close rate", "Won \u00f7 quotes sent", "35\u201350%"),
                         ("Average deal", "Revenue won \u00f7 deals won", "Rising"),
                         ("Days to close", "Average days from sent to yes", "< 14"),
                         ("Touches to close", "Average follow-ups before a yes", "3\u20135"),
                         ("Reply rate", "Quotes with any reply \u00f7 sent", "> 80%")]:
        mt.append([P(f"<b>{name}</b>", cell), P(f, cell), P(f"<font name='Mono'>{tgt}</font>", cell)] +
                  [Field(0.55 * inch, name=f"m_{name[:4]}{q}") for q in range(4)])
    s += [grid(mt, [1.15 * inch, 2.0 * inch, 0.95 * inch] + [(CW - 4.1 * inch) / 4] * 4, valign="BOTTOM"), Spacer(1, 12)]
    s += [P("What the numbers tell you", h2)]
    diag = [["IF THIS IS LOW\u2026", "THE PROBLEM IS PROBABLY\u2026", "FIX"],
            ["Reply rate", "Follow-up", "Use the full 30-day schedule. Most people stop after the first follow-up."],
            ["Close rate (good replies)", "The quote itself", "Check the 9 parts. Put their problem first and include three options."],
            ["Average deal", "Pricing", "Raise your Better package by 10\u201315%. Track whether close rate changes."],
            ["Days to close is long", "No deadline", "Add an expiry date and ask for a decision date in script #1."]]
    s += [grid(diag, [1.6 * inch, 1.5 * inch, CW - 3.1 * inch]), Spacer(1, 14)]
    s += [P("Win / loss notes", h2)]
    wl = Table([[[P("WHY WE WON", S("w", fontName="Mono-B", fontSize=8, textColor=GREEN)), Field(CW / 2 - 16, 80, multiline=True, name="won")],
                 [P("WHY WE LOST", S("l", fontName="Mono-B", fontSize=8, textColor=ACCENT)), Field(CW / 2 - 16, 80, multiline=True, name="lost")]]],
               colWidths=[CW / 2] * 2)
    wl.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    s += [wl, Spacer(1, 8), P("One change I'll make next quarter:", h3), Field(CW, 20, name="change")]
    s += [PageBreak()]

    # ---- 19. Closing
    s += [Section("Keep going")]
    s += header("Keep going", "Your 10-minute weekly routine",
                "Pick a time, for example Monday at 9:00, and put it in your calendar as a recurring event.")
    weekly = ["Open the Quote Tracker. Sort by \u2018Next touch\u2019.",
              "Send each script that's due. That's usually 3 to 6 emails.",
              "Update stages. Move any quote with no reply after 30 days to Paused, and set a 90-day reminder.",
              "Write one line in Win / Loss notes for any quote that closed.",
              "Check: did every new quote go out within 24 hours of the call?"]
    for i, w in enumerate(weekly, 1):
        s += [Table([[Check(11), P(f"<b>{i}.</b>&nbsp; {w}", body)]], colWidths=[24, CW - 24],
                    style=TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, -1), 0.5, RULE),
                                      ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9), ("LEFTPADDING", (0, 0), (-1, -1), 2)]))]
    s += [Spacer(1, 22)]
    big = Table([[P("<font name='Serif-B' size='22' color='#FFFFFF'>Your price, your quote, and your follow-up are all under your control.</font>", S("b", leading=28)),],
                 [P("<font color='#C9CDD6'>You can't control whether a client says yes. You can control a fair price, a clear quote and steady "
                    "follow-up. This kit covers all three.</font>", S("b2", fontSize=11, leading=16))]],
                colWidths=[CW])
    big.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), INK), ("LEFTPADDING", (0, 0), (-1, -1), 22),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 22), ("TOPPADDING", (0, 0), (0, 0), 22),
                             ("BOTTOMPADDING", (0, -1), (-1, -1), 22)]))
    s += [big, Spacer(1, 22)]
    s += [P("Licence", h3),
          P("This kit is licensed to the original purchaser for personal and business use with your own clients. You may adapt the "
            "templates and scripts in your own quotes and emails. You may not resell, share, or redistribute this PDF or its "
            "contents, whether whole or in part, as a template, course, or product. Nothing here is legal or tax advice. Check contract "
            "terms and tax rates with a professional in your country.", muted)]

    doc.build(s)


if __name__ == "__main__":
    os.makedirs("dist", exist_ok=True)
    out = "dist/QuoteChaser-Kit.pdf"
    build(out)
    print("wrote", out)
