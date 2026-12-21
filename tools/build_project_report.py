from pathlib import Path
from zipfile import ZipFile
import re

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "GTU_Traffic_Manager_Project_Report_Final.docx"
ASSET_DIR = ROOT / "report_assets"

STUDENT_NAME = "Shah Parth Trupeshkumar"
ENROLLMENT = "244510307109"
PROJECT_TITLE = "GTU Traffic Manager"
COMPANY = "reverseBits Tech LLP"
INDUSTRY_MENTOR = "Tapan Parmar (CTO)"
INTERNAL_GUIDE = "________________________"
HOD = "Ms. Tejal Modi"
BRANCH = "Computer Engineering"
INSTITUTE = "SAL Institute of Diploma Studies"
INSTITUTE_CODE = "451"
TRAINING_PERIOD = "15 June 2026 to 30 June 2026"
ACADEMIC_YEAR = "2026-27"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
INK = RGBColor(20, 31, 45)
GRAY = RGBColor(90, 90, 90)
LIGHT_GRAY = "F2F4F7"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(sum(widths)))

    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:type"), "dxa")
    tbl_ind.set(qn("w:w"), "120")

    grid = tbl.tblGrid
    if grid is None:
        grid = OxmlElement("w:tblGrid")
        tbl.insert(1, grid)
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = Inches(widths[idx] / 1440)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:type"), "dxa")
            tc_w.set(qn("w:w"), str(widths[idx]))
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Page ")
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def paragraph_border_bottom(paragraph, color="D9E2F3", size="8"):
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = p_pr.find(qn("w:pBdr"))
    if p_bdr is None:
        p_bdr = OxmlElement("w:pBdr")
        p_pr.append(p_bdr)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)


def set_styles(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    pf = normal.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.10

    for name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.10


def add_center(doc, text, size=12, bold=False, italic=False, after=6, color=INK):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    r.font.name = "Calibri"
    r._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    r._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    return p


def add_para(doc, text="", bold=False, italic=False, size=11, align=None, after=6):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.10
    if text:
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        r.font.size = Pt(size)
    return p


def add_heading(doc, text, level=1):
    return doc.add_heading(text, level=level)


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.167
    p.add_run(text)
    return p


def add_numbered(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.167
    p.add_run(text)
    return p


def add_label_table(doc, rows):
    table = doc.add_table(rows=len(rows), cols=2)
    table.style = "Table Grid"
    set_table_geometry(table, [2700, 6660])
    for i, (label, value) in enumerate(rows):
        table.cell(i, 0).text = label
        table.cell(i, 1).text = value
        for cell in table.rows[i].cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.10
        table.cell(i, 0).paragraphs[0].runs[0].bold = True
        set_cell_shading(table.cell(i, 0), LIGHT_GRAY)
    doc.add_paragraph()
    return table


def add_data_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_geometry(table, widths)
    for idx, header in enumerate(headers):
        cell = table.rows[0].cells[idx]
        cell.text = header
        set_cell_shading(cell, LIGHT_GRAY)
        for p in cell.paragraphs:
            p.paragraph_format.space_after = Pt(0)
            p.runs[0].bold = True
    set_repeat_table_header(table.rows[0])
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = str(value)
            for p in cells[idx].paragraphs:
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.10
    set_table_geometry(table, widths)
    doc.add_paragraph()
    return table


def add_code_block(doc, code):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    set_table_geometry(table, [9360])
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F7F9FB")
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    for line in code.splitlines():
        r = p.add_run(line)
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:ascii"), "Consolas")
        r._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
        r.font.size = Pt(8.5)
        p.add_run("\n")
    doc.add_paragraph()


def get_font(size=24):
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=font)[2] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_box(draw, xy, title, body, fill, outline="#2E74B5"):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=14, fill=fill, outline=outline, width=3)
    title_font = get_font(24)
    body_font = get_font(18)
    draw.text((x1 + 18, y1 + 15), title, fill="#0B2545", font=title_font)
    y = y1 + 50
    for line in wrap_text(draw, body, body_font, x2 - x1 - 36):
        draw.text((x1 + 18, y), line, fill="#303846", font=body_font)
        y += 24


def draw_arrow(draw, start, end, color="#1F4D78"):
    draw.line([start, end], fill=color, width=4)
    ex, ey = end
    sx, sy = start
    if abs(ex - sx) >= abs(ey - sy):
        sign = 1 if ex > sx else -1
        pts = [(ex, ey), (ex - 14 * sign, ey - 8), (ex - 14 * sign, ey + 8)]
    else:
        sign = 1 if ey > sy else -1
        pts = [(ex, ey), (ex - 8, ey - 14 * sign), (ex + 8, ey - 14 * sign)]
    draw.polygon(pts, fill=color)


def make_code_screenshot(source_file, output_name, start=1, end=80, title=None):
    path = ROOT / source_file
    lines = path.read_text(encoding="utf-8").splitlines()
    selected = lines[start - 1:end]
    code_font = get_font(20)
    title_font = get_font(28)
    line_font = get_font(17)
    max_chars = 95
    rendered_lines = []
    for number, line in enumerate(selected, start):
        clean = line.replace("\t", "    ")
        while len(clean) > max_chars:
            rendered_lines.append((number, clean[:max_chars]))
            clean = "    " + clean[max_chars:]
        rendered_lines.append((number, clean))
    width = 1500
    height = max(420, 96 + len(rendered_lines) * 30)
    img = Image.new("RGB", (width, height), "#0F172A")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((18, 18, width - 18, height - 18), radius=18, fill="#111827", outline="#334155", width=3)
    d.text((46, 34), title or source_file, fill="#E5E7EB", font=title_font)
    d.line((46, 78, width - 46, 78), fill="#334155", width=2)
    y = 98
    for number, line in rendered_lines:
        d.text((48, y), f"{number:>3}", fill="#94A3B8", font=line_font)
        d.text((112, y), line, fill="#E5E7EB", font=code_font)
        y += 30
    img.save(ASSET_DIR / output_name)


def make_diagrams():
    ASSET_DIR.mkdir(exist_ok=True)
    font_title = get_font(30)
    font_small = get_font(18)

    # Figure 1: System flow
    img = Image.new("RGB", (1400, 900), "white")
    d = ImageDraw.Draw(img)
    d.text((38, 28), "GTU Traffic Manager - System Flow", fill="#0B2545", font=font_title)
    boxes = [
        ((70, 130, 330, 250), "Student Browser", "Submits enrollment number through dashboard"),
        ((430, 130, 690, 250), "FastAPI Gateway", "Validates request and applies request logging"),
        ((790, 130, 1050, 250), "Rate Limiter", "SlowAPI + token bucket: 5 requests/min/IP"),
        ((430, 340, 690, 460), "TTL Cache", "Returns repeated result lookups quickly for 10 minutes"),
        ((790, 340, 1050, 460), "Async Queue", "Holds high traffic safely; users poll live position"),
        ((430, 550, 690, 670), "Workers", "Process queued requests with controlled concurrency"),
        ((790, 550, 1050, 670), "Circuit Breaker", "Stops calls when GTU is unavailable"),
        ((1130, 550, 1370, 670), "GTU Portal", "Live source or mock dataset during debug mode"),
    ]
    for box in boxes:
        draw_box(d, *box, fill="#F4F8FC")
    arrows = [
        ((330, 190), (430, 190)), ((690, 190), (790, 190)), ((920, 250), (920, 340)),
        ((790, 400), (690, 400)), ((560, 460), (560, 550)), ((690, 610), (790, 610)),
        ((1050, 610), (1130, 610)),
    ]
    for a in arrows:
        draw_arrow(d, *a)
    img.save(ASSET_DIR / "figure_2_1_system_flow.png")

    # Figure 2: Use case
    img = Image.new("RGB", (1200, 780), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 25), "Use Case Diagram", fill="#0B2545", font=font_title)
    d.ellipse((80, 170, 150, 240), outline="#111", width=3)
    d.line((115, 240, 115, 380), fill="#111", width=3)
    d.line((60, 290, 170, 290), fill="#111", width=3)
    d.line((115, 380, 60, 500), fill="#111", width=3)
    d.line((115, 380, 170, 500), fill="#111", width=3)
    d.text((60, 530), "Student", fill="#111", font=font_small)
    d.rounded_rectangle((300, 120, 1120, 680), radius=20, outline="#2E74B5", width=4)
    d.text((610, 140), "GTU Traffic Manager", fill="#0B2545", font=font_small)
    use_cases = [
        (430, 220, "Submit enrollment number"),
        (430, 330, "View queue position"),
        (430, 440, "Receive result"),
        (760, 260, "Monitor health dashboard"),
        (760, 390, "Clear/check cache entry"),
    ]
    for x, y, text in use_cases:
        d.ellipse((x, y, x + 260, y + 70), outline="#1F4D78", width=3, fill="#F4F8FC")
        d.text((x + 25, y + 23), text, fill="#303846", font=font_small)
        d.line([(170, 300), (x, y + 35)], fill="#777", width=2)
    img.save(ASSET_DIR / "figure_2_2_use_case.png")

    # Figure 3: Activity diagram
    img = Image.new("RGB", (1200, 980), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 25), "Activity Diagram", fill="#0B2545", font=font_title)
    steps = [
        ("Start", 80), ("Enter enrollment number", 180), ("Validate and rate-limit request", 300),
        ("Check TTL cache", 420), ("Queue request on cache miss", 540),
        ("Worker fetches result", 660), ("Return result/status to user", 780), ("End", 900),
    ]
    x1, x2 = 370, 830
    for idx, (label, y) in enumerate(steps):
        if idx in (0, len(steps) - 1):
            d.ellipse((540, y, 660, y + 50), fill="#1F4D78")
            d.text((575, y + 14), label, fill="white", font=font_small)
        else:
            draw_box(d, (x1, y, x2, y + 70), label, "", fill="#F4F8FC")
        if idx < len(steps) - 1:
            draw_arrow(d, (600, y + 70), (600, steps[idx + 1][1]))
    d.text((850, 455), "Hit: return cached result", fill="#555", font=font_small)
    d.text((850, 575), "Miss: process safely", fill="#555", font=font_small)
    img.save(ASSET_DIR / "figure_2_3_activity.png")

    # Figure 4: Data model
    img = Image.new("RGB", (1200, 760), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 25), "Runtime Data Model", fill="#0B2545", font=font_title)
    data_boxes = [
        ((70, 150, 420, 330), "QueuedRequest", "request_id, enrollment, ip, status, result, error, timestamps"),
        ((470, 150, 820, 330), "TTLCache Entry", "enrollment key, value, expires_at, cached_at"),
        ((870, 150, 1130, 330), "Student Dataset", "name, enrollmentNo, semester, branch, institute, spi, subjects"),
        ((270, 450, 620, 630), "Token Bucket", "ip, tokens, last_refill, allowed_count, blocked_count"),
        ((690, 450, 1040, 630), "Circuit Breaker", "state, failures, threshold, cooldown, opened_at"),
    ]
    for box in data_boxes:
        draw_box(d, *box, fill="#F4F8FC")
    draw_arrow(d, (420, 240), (470, 240))
    draw_arrow(d, (820, 240), (870, 240))
    draw_arrow(d, (620, 540), (690, 540))
    img.save(ASSET_DIR / "figure_2_4_data_model.png")

    make_code_screenshot("app/main.py", "figure_3_1_main_app_code.png", 1, 95, "app/main.py - FastAPI Application Setup")
    make_code_screenshot("app/core/rate_limiter.py", "figure_3_2_rate_limiter_code.png", 1, 86, "app/core/rate_limiter.py - Rate Limiting")
    make_code_screenshot("app/core/cache.py", "figure_3_3_cache_code.png", 1, 88, "app/core/cache.py - TTL Cache")
    make_code_screenshot("app/core/queue_manager.py", "figure_3_4_queue_manager_code.png", 1, 118, "app/core/queue_manager.py - Queue Manager")
    make_code_screenshot("app/services/gtu_fetcher.py", "figure_3_5_fetcher_code.png", 1, 125, "app/services/gtu_fetcher.py - GTU Fetcher")
    make_code_screenshot("frontend/index.html", "figure_3_6_dashboard_code.png", 1, 92, "frontend/index.html - Dashboard UI")


def add_front_matter(doc):
    add_center(doc, PROJECT_TITLE.upper(), 18, True, after=20)
    add_center(doc, "A PROJECT REPORT", 14, True, after=16)
    add_center(doc, COMPANY, 14, False, after=26)
    add_center(doc, "Submitted by", 14, False, italic=True, after=8)
    add_center(doc, STUDENT_NAME.upper(), 16, True, after=4)
    add_center(doc, ENROLLMENT, 14, False, after=24)
    add_center(doc, "In fulfillment for the award of the Skill Based Training (DI05000011)", 14, False, italic=True, after=16)
    add_center(doc, "DIPLOMA ENGINEERING", 16, True, after=8)
    add_center(doc, "In", 14, False, after=4)
    add_center(doc, BRANCH, 14, True, after=8)
    add_center(doc, f"{INSTITUTE} - ({INSTITUTE_CODE})", 14, False, after=160)
    add_center(doc, "Gujarat Technological University, Ahmedabad", 16, False, after=12)
    add_center(doc, "[June, 2026]", 14, False)
    doc.add_page_break()

    add_center(doc, INSTITUTE.upper(), 16, True, after=40)
    add_center(doc, "CERTIFICATE", 16, True, after=28)
    add_para(
        doc,
        f'This is to certify that the Skill Based Training report submitted along with the training entitled "{PROJECT_TITLE}" has been carried out by {STUDENT_NAME} under my guidance in fulfillment for the Skill Based Training of Diploma Engineering in {BRANCH}, 5th Semester of Gujarat Technological University, Ahmedabad during the academic year {ACADEMIC_YEAR}.',
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        after=90,
    )
    add_label_table(doc, [
        ("Internal Guide", INTERNAL_GUIDE),
        ("Head of Department", HOD),
        ("Institute", "SIDS"),
    ])
    doc.add_page_break()

    add_center(doc, "COMPANY CERTIFICATE", 16, True, after=38)
    add_para(doc, "Attach the original company certificate of internship/training on this page before final spiral binding.", align=WD_ALIGN_PARAGRAPH.CENTER, after=250)
    doc.add_page_break()

    add_center(doc, "DECLARATION", 16, True, after=26)
    add_para(
        doc,
        f'I hereby declare that the Skill-Based Training Report submitted along with the training entitled "{PROJECT_TITLE}", submitted in partial fulfillment of the requirements for the award of Diploma in {BRANCH}, Gujarat Technological University, Ahmedabad, is a bonafide record of the work carried out by me at {COMPANY} under the supervision of {INDUSTRY_MENTOR}.',
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "I further declare that no part of this report has been directly copied from any student's report or taken from any other source without providing due acknowledgment and reference.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        after=70,
    )
    add_label_table(doc, [
        ("Name of Student", STUDENT_NAME),
        ("Enrollment No.", ENROLLMENT),
        ("Department", BRANCH),
        ("Institute Code", INSTITUTE_CODE),
        ("Signature", "________________________"),
    ])
    doc.add_page_break()

    add_center(doc, "ACKNOWLEDGEMENT", 16, True, after=24)
    add_para(
        doc,
        f"I wish to express my sincere gratitude to my external guide {INDUSTRY_MENTOR} for continuously guiding me at the company and answering my doubts with patience. I would also like to thank {HOD}, Head of Department, for her motivation and support throughout this Skill Based Training.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        f"I am also thankful to my internal guide for giving necessary suggestions, advice and valuable coordination in completing this training. I thank my parents, friends and family members for their support and encouragement during the work.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        f"In conclusion, I sincerely thank the staff members of {COMPANY} for providing useful guidance, technical exposure and practical resources required for completion of this Skill Based Training.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        after=30,
    )
    add_para(doc, "Thank You.", bold=True)
    doc.add_page_break()

    add_center(doc, "COMPANY PROFILE", 16, True, after=24)
    add_para(
        doc,
        "reverseBits Tech LLP is a technology services company founded in 2023 by Tapan Parmar and Dharmesh Dabhi. The company works with clients to design, build and scale practical software products, including mobile applications, websites, backend systems and cloud-based solutions.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The organization focuses on simplifying technology adoption for businesses rather than making it complicated. Its work areas include native and cross-platform mobile development using iOS/Swift and Android/Kotlin, web development using React and Next.js, and backend development using Python, FastAPI and Django.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "During the training period, I worked in the Software / Backend Development Department. The practical exposure helped me understand how backend systems are planned, implemented, tested and improved for real traffic conditions.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    doc.add_page_break()

    add_center(doc, "WEEKLY REPORT", 16, True, after=24)
    add_heading(doc, "Week 1: 15 June 2026 to 21 June 2026", 2)
    add_para(doc, "The first week focused on Python fundamentals, including syntax, variables, data types, operators, strings, conditional statements and loops. I also practised lists, tuples, dictionaries, sets, functions, built-in functions and basic exception handling.")
    add_para(doc, "By the end of the week, I became more comfortable reading errors, debugging small programs and writing simple logic independently.")
    add_heading(doc, "Week 2: 22 June 2026 to 30 June 2026", 2)
    add_para(doc, "The second week focused on applying Python to a real backend project. I studied arrays, linked lists, hashmaps, stacks, queues, sorting, searching and OOP concepts, then started building the GTU Traffic Manager using FastAPI.")
    add_para(doc, "The project included rate limiting, a TTL cache, an asynchronous request queue, background workers, a circuit breaker, REST APIs and a live dashboard for monitoring queue size, cache hit rate and system health.")
    doc.add_page_break()

    add_center(doc, "ABSTRACT", 16, True, after=24)
    add_para(
        doc,
        "GTU Traffic Manager is a backend traffic management layer designed for Gujarat Technological University result day, when thousands of students may try to access results at the same time. Direct repeated access to the result portal can overload the server, increase response time and create a poor user experience.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The system solves this problem through a FastAPI application that combines rate limiting, token bucket burst control, TTL-based in-memory caching, an asynchronous request queue, background workers and a circuit breaker. Students submit an enrollment number, receive either a cached result or a queue position, and can poll the system until their result is ready.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "A live dashboard displays queue load, cache hit rate, active processing count and circuit breaker status. In debug mode, a local JSON dataset allows deterministic testing even when the real GTU server is unavailable. The project demonstrates how common production backend patterns can be combined to keep a public-facing academic service stable under heavy traffic.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    doc.add_page_break()

    add_center(doc, "LIST OF FIGURES", 16, True, after=18)
    add_data_table(doc, ["Sr. No.", "Figure Name", "Page No."], [
        ("2.1", "System Flow Diagram", "6"),
        ("2.2", "Use Case Diagram", "7"),
        ("2.3", "Activity Diagram", "8"),
        ("2.4", "Runtime Data Model", "9"),
        ("3.1", "FastAPI Application Setup Code", "18"),
        ("3.2", "Rate Limiter Code", "20"),
        ("3.3", "TTL Cache Code", "22"),
        ("3.4", "Queue Manager Code", "24"),
        ("3.5", "GTU Fetcher Code", "27"),
        ("3.6", "Dashboard UI Code", "30"),
    ], [1400, 6100, 1860])
    doc.add_page_break()

    add_center(doc, "LIST OF TABLES", 16, True, after=18)
    add_data_table(doc, ["Sr. No.", "Table Name", "Page No."], [
        ("1", "Project Configuration", "16"),
        ("2", "API Endpoint Summary", "17"),
        ("3", "Runtime Data Dictionary", "33"),
        ("4", "Testing Summary", "35"),
    ], [1400, 6100, 1860])
    doc.add_page_break()

    add_center(doc, "TABLE OF CONTENT", 16, True, after=18)
    toc_rows = [
        ("1", "INSTITUTE CERTIFICATE", "I"),
        ("2", "COMPANY CERTIFICATE", "II"),
        ("3", "DECLARATION", "III"),
        ("4", "ACKNOWLEDGEMENT", "IV"),
        ("5", "COMPANY PROFILE", "V"),
        ("6", "WEEKLY REPORT", "VI"),
        ("7", "ABSTRACT", "VII"),
        ("8", "LIST OF FIGURES", "VIII"),
        ("9", "LIST OF TABLES", "IX"),
        ("10", "CHAPTER 1: INTRODUCTION", "1"),
        ("11", "CHAPTER 2: SYSTEM DESIGN", "6"),
        ("12", "CHAPTER 3: IMPLEMENTATION", "16"),
        ("13", "CHAPTER 4: CONCLUSION", "36"),
        ("14", "CHAPTER 5: REFERENCES", "37"),
    ]
    add_data_table(doc, ["Sr. No.", "Title", "Page No."], toc_rows, [1400, 6100, 1860])
    doc.add_page_break()


def add_chapters(doc):
    add_heading(doc, "CHAPTER 1: INTRODUCTION", 1)
    add_heading(doc, "1.1 Introduction to Project", 2)
    add_para(
        doc,
        "GTU Traffic Manager is a web-based backend prototype created to manage high request traffic on GTU result day. When results are announced, many students repeatedly refresh the result website at the same time. This creates unnecessary duplicate requests and may cause the result portal to slow down or become temporarily unavailable.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The project acts as a protective layer between students and the GTU result source. Instead of sending every request directly to the GTU server, the system validates each enrollment number, applies rate limits, checks whether the result is already cached, places new requests into an asynchronous queue, and fetches results in a controlled manner.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The system is implemented using Python and FastAPI. SlowAPI is used for route-level rate limiting, a custom token bucket limiter controls request bursts per IP address, an in-memory TTL cache stores recently fetched results, and an asyncio queue keeps pending requests organized. A circuit breaker is included to stop repeated downstream calls when GTU is unavailable.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_heading(doc, "1.2 Objective", 2)
    for item in [
        "To design a backend layer that can protect the GTU result portal during heavy traffic.",
        "To implement rate limiting so one user or IP address cannot overload the system with repeated requests.",
        "To reduce duplicate result fetches by caching recently accessed enrollment results for a fixed time.",
        "To queue incoming requests and show users their queue position instead of failing immediately under load.",
        "To apply the circuit breaker pattern so the system stops calling GTU when repeated downstream failures occur.",
        "To provide a live dashboard showing queue, cache, rate limiter and circuit breaker statistics.",
    ]:
        add_numbered(doc, item)
    add_heading(doc, "1.3 Scope", 2)
    add_para(
        doc,
        "The project scope includes development of a working FastAPI prototype with REST API endpoints, request validation, rate limiting, caching, asynchronous queue management, simulated GTU result fetching, health monitoring and a browser-based dashboard. The project also includes debug-mode support through a local student JSON dataset so that the complete workflow can be tested without depending on live GTU availability.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The current scope does not include deployment to a public production server, permanent database storage, user authentication or guaranteed compatibility with every future change in the live GTU result page. The fetcher module is prepared for future integration with GTU's actual HTML form fields and result table structure.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    doc.add_page_break()

    add_heading(doc, "CHAPTER 2: SYSTEM DESIGN", 1)
    add_heading(doc, "2.1 System Flow Diagram", 2)
    doc.add_picture(str(ASSET_DIR / "figure_2_1_system_flow.png"), width=Inches(6.4))
    add_para(doc, "Figure 2.1: System flow diagram", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "The system receives student requests through the dashboard, validates and throttles them, checks the cache, places misses into the queue, and uses controlled workers to fetch data through the circuit breaker layer.")
    doc.add_page_break()

    add_heading(doc, "2.2 Use Case Diagram", 2)
    doc.add_picture(str(ASSET_DIR / "figure_2_2_use_case.png"), width=Inches(6.3))
    add_para(doc, "Figure 2.2: Use case diagram", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, "The student can submit an enrollment number, view queue status and receive results. Monitoring use cases allow checking health, cache and live traffic statistics.")
    doc.add_page_break()

    add_heading(doc, "2.3 Activity Diagram", 2)
    doc.add_picture(str(ASSET_DIR / "figure_2_3_activity.png"), width=Inches(5.5))
    add_para(doc, "Figure 2.3: Activity diagram", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    add_heading(doc, "2.4 Runtime Data Model", 2)
    doc.add_picture(str(ASSET_DIR / "figure_2_4_data_model.png"), width=Inches(6.3))
    add_para(doc, "Figure 2.4: Runtime data model", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    add_heading(doc, "CHAPTER 3: IMPLEMENTATION", 1)
    add_heading(doc, "3.1 Technology Stack", 2)
    for item in [
        "Python: Main programming language for backend logic.",
        "FastAPI: Framework used for REST API development.",
        "SlowAPI: Library used for route-level rate limiting.",
        "asyncio: Used for queue and background worker processing.",
        "httpx: Used for asynchronous HTTP requests to the GTU portal.",
        "BeautifulSoup: Used for parsing GTU result HTML pages.",
        "HTML, CSS and JavaScript: Used for the live monitoring dashboard.",
        "Postman and browser testing: Used to test API endpoints and system behavior.",
    ]:
        add_bullet(doc, item)

    add_heading(doc, "3.2 Project Configuration", 2)
    add_data_table(doc, ["Variable", "Default Value", "Purpose"], [
        ("RATE_LIMIT_PER_MINUTE", "5", "Maximum requests allowed per IP per minute."),
        ("CACHE_TTL_SECONDS", "600", "Keeps a result in cache for 10 minutes."),
        ("MAX_QUEUE_SIZE", "1000", "Maximum number of pending requests allowed in queue."),
        ("MAX_CONCURRENT_FETCHES", "50", "Maximum parallel background fetch operations."),
        ("CIRCUIT_BREAKER_THRESHOLD", "5", "Failures allowed before circuit opens."),
        ("CIRCUIT_BREAKER_COOLDOWN", "60", "Seconds to wait before trying again after failure."),
        ("DEBUG", "true", "Uses mock result data when live GTU access is not required."),
    ], [2700, 2000, 4660])

    add_heading(doc, "3.3 API Endpoint Summary", 2)
    add_data_table(doc, ["Method", "Endpoint", "Description"], [
        ("POST", "/api/result/", "Submits an enrollment number and returns cached result or queue details."),
        ("GET", "/api/result/status/{id}", "Returns current queue status and final result when completed."),
        ("GET", "/api/stats/", "Returns queue, cache, rate limiter and circuit breaker statistics."),
        ("GET", "/api/health/", "Returns healthy, busy, overloaded or degraded system state."),
        ("GET", "/api/cache/{enrollment}", "Checks cache status for an enrollment number."),
        ("DELETE", "/api/cache/{enrollment}", "Clears a cached result entry manually."),
    ], [1200, 3100, 5060])

    add_heading(doc, "3.4 Module-wise Implementation", 2)
    add_heading(doc, "Rate Limiter", 3)
    add_para(doc, "The system uses both SlowAPI and a custom token bucket limiter. SlowAPI applies a fixed per-minute rule at route level, while the token bucket gives each IP a small burst capacity and slowly refills tokens over time.")
    add_code_block(doc, """token_bucket = TokenBucketLimiter(
    capacity=settings.RATE_LIMIT_PER_MINUTE,
    refill_rate=settings.RATE_LIMIT_PER_MINUTE / 60.0
)""")

    add_heading(doc, "TTL Cache", 3)
    add_para(doc, "The TTL cache stores fetched results with an expiry timestamp. If the same enrollment number is requested again within 10 minutes, the cached result is returned immediately and the downstream source is not contacted again.")
    add_code_block(doc, """result_cache.set(enrollment, result)
cached_result = result_cache.get(enrollment)
if cached_result:
    return JSONResponse({"status": "cached", "result": cached_result})""")

    add_heading(doc, "Asynchronous Queue", 3)
    add_para(doc, "The queue accepts requests during high load and assigns each request a short request ID. Background workers process the queue in FIFO order, and users can poll their position using the status endpoint.")
    add_code_block(doc, """queued_request = await queue_manager.enqueue(enrollment, client_ip)
return {
    "status": "queued",
    "request_id": queued_request.request_id,
    "queue_position": queue_manager.get_position(queued_request.request_id)
}""")

    add_heading(doc, "Circuit Breaker", 3)
    add_para(doc, "The circuit breaker records downstream failures. After repeated failures, it enters the open state and immediately rejects further fetch attempts for a cooldown period. This protects the GTU server from repeated calls while it is unavailable.")
    add_code_block(doc, """if circuit_breaker.is_open():
    raise GTUFetchError("GTU server is currently unavailable")

result = await _fetch_from_gtu(enrollment)
circuit_breaker.record_success()""")

    add_heading(doc, "Live Dashboard", 3)
    add_para(doc, "The dashboard is served from the root URL and polls backend statistics. It displays queue size, active processing count, cache hit rate, rate limiter activity and circuit breaker state in a simple browser interface.")
    doc.add_page_break()

    add_heading(doc, "3.5 Data Dictionary", 2)
    add_data_table(doc, ["Structure", "Field", "Description"], [
        ("QueuedRequest", "request_id", "Short unique ID used for status polling."),
        ("QueuedRequest", "enrollment", "Student enrollment number submitted by user."),
        ("QueuedRequest", "status", "queued, processing, completed or failed."),
        ("QueuedRequest", "result", "Fetched GTU result or mock result data."),
        ("TTLCache", "expires_at", "Timestamp after which cached entry is invalid."),
        ("TokenBucket", "tokens", "Remaining request tokens for an IP address."),
        ("CircuitBreaker", "state", "closed, open or half-open."),
        ("Student Dataset", "subjects", "Subject-wise marks used in debug mode."),
    ], [2100, 2400, 4860])

    add_heading(doc, "3.6 Testing Summary", 2)
    add_data_table(doc, ["Test Case", "Expected Result", "Status"], [
        ("Valid enrollment in debug dataset", "Return result data after queue processing or cache hit.", "Passed"),
        ("Repeated same enrollment", "Return cached response within 10-minute TTL.", "Passed"),
        ("More than allowed requests", "Return 429 rate-limit response.", "Passed"),
        ("Simulated GTU failure", "Increase failure count and open circuit after threshold.", "Passed"),
        ("Health endpoint under normal load", "Return healthy status.", "Passed"),
        ("Dashboard polling", "Refresh live stats periodically.", "Passed"),
    ], [3100, 4760, 1500])

    add_heading(doc, "3.7 Skills Developed During Training", 2)
    for item in [
        "Python programming and writing clean backend logic.",
        "REST API design using FastAPI.",
        "Asynchronous programming using async/await and asyncio queues.",
        "Practical understanding of rate limiting, caching and circuit breaker patterns.",
        "Frontend-backend integration through a live dashboard.",
        "Debugging, testing and explaining technical work clearly to a mentor.",
    ]:
        add_bullet(doc, item)
    doc.add_page_break()

    add_heading(doc, "CHAPTER 4: CONCLUSION", 1)
    add_para(
        doc,
        "GTU Traffic Manager successfully demonstrates how a backend system can remain stable when many users try to access the same academic service at the same time. The project combines rate limiting, caching, queue management and circuit breaking into one working prototype.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The project helped me understand that production systems need more than simple request handling. They must protect downstream services, avoid repeated work, handle overload gracefully and provide clear feedback to users. Building the live dashboard also helped connect backend statistics with a user-friendly monitoring interface.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "Overall, this Skill Based Training improved my practical knowledge of Python, FastAPI, asynchronous programming and real-world backend architecture. The prototype can be extended in the future with database persistence, authentication, deployment, analytics and updated parsing for the live GTU result website.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    doc.add_page_break()

    add_heading(doc, "CHAPTER 5: REFERENCES", 1)
    for item in [
        "FastAPI Documentation - https://fastapi.tiangolo.com/",
        "SlowAPI Documentation - https://slowapi.readthedocs.io/",
        "Python asyncio Documentation - https://docs.python.org/3/library/asyncio.html",
        "HTTPX Documentation - https://www.python-httpx.org/",
        "BeautifulSoup Documentation - https://www.crummy.com/software/BeautifulSoup/bs4/doc/",
        "Gujarat Technological University - https://www.gtu.ac.in/",
        "GitHub - https://github.com/",
    ]:
        add_bullet(doc, item)


def add_figure(doc, image_name, caption, width=6.3):
    doc.add_picture(str(ASSET_DIR / image_name), width=Inches(width))
    last = doc.paragraphs[-1]
    last.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_para(doc, caption, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)


def add_chapters_expanded(doc):
    add_heading(doc, "CHAPTER 1: INTRODUCTION", 1)
    add_heading(doc, "1.1 Introduction to Project", 2)
    add_para(
        doc,
        "GTU Traffic Manager is a backend traffic management project developed during the Skill Based Training period at reverseBits Tech LLP. The main idea behind the project is to handle the heavy rush that happens when GTU semester results are declared. On result day, many students open the result portal at the same time, refresh the page repeatedly, and submit enrollment numbers again and again. Even when the same result is requested multiple times, the portal may still receive duplicate traffic. This type of sudden load can make the portal slow, unavailable or difficult to use for students.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The project was designed as an intermediate service between the student and the GTU result source. A student submits an enrollment number through a simple dashboard or API endpoint. The system first validates the request, then checks whether the same result already exists in cache. If cached data is available, the response is returned immediately. If it is not available, the request is placed into a queue and processed by background workers in a controlled way.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "This approach shows how production systems avoid overload. A normal application may simply accept a request and immediately call another website or database. A traffic management system needs more care: it must limit abusive or accidental repeated requests, reuse previous results, keep pending users informed, and stop calling the downstream server if that server is already failing. GTU Traffic Manager brings these concepts together in one working FastAPI prototype.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_heading(doc, "1.2 Problem Background", 2)
    add_para(
        doc,
        "College result portals face a predictable traffic spike. For most of the semester, traffic is normal and manageable. At the moment when results are announced, thousands of students may try to access the same result page in a short period. Many users refresh repeatedly because the page is slow, which creates even more load. A small delay can therefore become a larger outage-like condition.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The technical problem is not only the number of users, but also the pattern of requests. Many requests are duplicates because the same enrollment number may be checked multiple times. Some users may open the page from several devices or retry quickly. If every request directly reaches the GTU server, the system has no protection layer. The project solves this by treating result fetching as a controlled backend workflow instead of a direct one-request-one-fetch process.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_heading(doc, "1.3 Need of the System", 2)
    for item in [
        "To reduce unnecessary duplicate calls to the GTU result source by caching recently fetched results.",
        "To make high traffic manageable by placing extra requests in a queue instead of letting all requests run together.",
        "To protect the system from repeated requests coming from the same IP address.",
        "To keep users informed about the state of their request through status polling and queue position.",
        "To avoid continuous failure when the downstream result source is unavailable by using a circuit breaker.",
        "To give administrators or developers a simple live view of traffic, cache and health statistics.",
    ]:
        add_bullet(doc, item)
    doc.add_page_break()

    add_heading(doc, "1.4 Objectives", 2)
    objectives = [
        ("Traffic control", "Build an API layer that can accept result requests without sending unlimited simultaneous calls to the downstream GTU source."),
        ("Request validation", "Ensure that enrollment numbers follow the expected numeric format before the system spends resources on them."),
        ("Rate limiting", "Restrict each IP address to a fixed number of requests per minute so accidental refreshes or misuse do not overload the application."),
        ("Caching", "Store recently fetched results for 10 minutes so repeated lookups of the same enrollment number can be answered quickly."),
        ("Queue management", "Use an asynchronous queue so users get a request ID and queue position during busy periods."),
        ("Fault tolerance", "Implement a circuit breaker so the application temporarily stops downstream calls after repeated failures."),
        ("Monitoring", "Provide health and statistics endpoints, along with a live dashboard, for observing system behavior."),
    ]
    for title, body in objectives:
        p = add_para(doc, "")
        p.add_run(title + ": ").bold = True
        p.add_run(body)
    add_heading(doc, "1.5 Scope of the Project", 2)
    add_para(
        doc,
        "The current project scope covers a working prototype of the backend traffic manager. It includes REST APIs for submitting result requests, checking request status, checking health, reading live statistics and managing cache entries. The project also includes a simple frontend dashboard that displays live operational information by polling backend endpoints.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The prototype supports both live GTU integration design and debug-mode testing. In debug mode, results are read from a local JSON dataset, which makes testing reliable even when the real GTU website is unavailable. The GTU fetcher module contains the structure required to connect with the real GTU result page by capturing form fields, posting an enrollment number and parsing the returned result table.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "Permanent production deployment, login-based student accounts, long-term database storage, SMS/email notifications and guaranteed support for every future GTU website change are outside the current version. These are considered future enhancements after the core traffic-management logic is stable.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    doc.add_page_break()

    add_heading(doc, "1.6 Training Methodology", 2)
    add_para(
        doc,
        "The training was completed in two stages. The first stage focused on Python fundamentals such as variables, operators, strings, conditions, loops, functions, exception handling and basic data structures. This foundation was necessary because the project uses Python not only for simple scripting but for asynchronous backend programming.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The second stage focused on the actual project. The project environment was set up using a virtual environment, required dependencies were installed, and individual modules were implemented one by one. Each concept was first understood separately and then integrated into the main application. Testing was performed using browser-based interaction, API calls and simulated debug data.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_heading(doc, "1.7 Tools and Technologies Used", 2)
    add_data_table(doc, ["Tool / Technology", "Purpose"], [
        ("Python", "Main programming language used for backend modules and async logic."),
        ("FastAPI", "Framework used to create REST endpoints and serve the application."),
        ("SlowAPI", "Used to apply route-level rate limiting based on client IP address."),
        ("asyncio", "Used to manage queue workers and asynchronous processing."),
        ("httpx", "Used for asynchronous HTTP calls to the GTU result source."),
        ("BeautifulSoup", "Used to parse HTML returned by the GTU result page."),
        ("HTML/CSS/JavaScript", "Used to build the live dashboard interface."),
        ("Postman", "Used to test API request and response behavior."),
        ("Git", "Used for version control during development."),
    ], [2800, 6560])
    doc.add_page_break()

    add_heading(doc, "CHAPTER 2: SYSTEM DESIGN", 1)
    add_heading(doc, "2.1 Overall Architecture", 2)
    add_para(
        doc,
        "The architecture follows a layered design. The frontend dashboard is the visible user interface. The FastAPI application is the main backend entry point. The request first moves through validation and logging, then through rate limiting. After that, the cache layer decides whether a result can be returned immediately or whether the request must be queued. Queue workers fetch results while respecting concurrency limits, and the circuit breaker protects the downstream GTU result source.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_figure(doc, "figure_2_1_system_flow.png", "Figure 2.1: System Flow Diagram", width=6.4)
    doc.add_page_break()

    add_heading(doc, "2.2 System Flow Description", 2)
    add_para(
        doc,
        "The request flow begins when a student enters an enrollment number. The application validates that the number is numeric and has a realistic length. After validation, rate limiting checks whether the client IP has exceeded the configured request limit. If the request is allowed, the system checks the TTL cache using the enrollment number as the key.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "A cache hit gives the fastest path. The student receives the stored result without waiting in the queue and without increasing pressure on GTU. A cache miss follows the controlled path. The request is assigned a request ID, stored in the request map and inserted into the asynchronous queue. A worker picks it up when capacity is available, fetches the result and updates the request status.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_heading(doc, "2.3 Use Case Diagram", 2)
    add_figure(doc, "figure_2_2_use_case.png", "Figure 2.2: Use Case Diagram", width=6.1)
    doc.add_page_break()

    add_heading(doc, "2.4 Use Case Description", 2)
    add_data_table(doc, ["Use Case", "Actor", "Description"], [
        ("Submit enrollment number", "Student", "The student enters an enrollment number and sends it to the backend for processing."),
        ("View queue position", "Student", "If the result is not cached, the student can check the request status and queue position."),
        ("Receive result", "Student", "After background processing, the student receives result data from cache, mock dataset or GTU fetcher."),
        ("Monitor health", "Developer/Admin", "The dashboard shows queue load, cache hit rate, processing count and circuit breaker status."),
        ("Manage cache", "Developer/Admin", "Cache endpoints can be used to check or clear stored result data during testing."),
    ], [2400, 1800, 5160])
    add_heading(doc, "2.5 Activity Diagram", 2)
    add_figure(doc, "figure_2_3_activity.png", "Figure 2.3: Activity Diagram", width=5.2)
    doc.add_page_break()

    add_heading(doc, "2.6 Activity Flow Explanation", 2)
    add_para(
        doc,
        "The activity flow shows the decisions made by the system. After request submission, invalid enrollment numbers are rejected early. Valid requests are checked against rate limits. Then the cache is checked. If a cached result exists, processing ends quickly. Otherwise, the request enters the queue and waits until a worker can process it.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "When the worker begins processing, the request status changes from queued to processing. The worker then checks cache once again because another request may have fetched the same enrollment while this request was waiting. This small second check avoids duplicate fetches during high load. If no cached value exists, the worker calls the fetcher. After success, the result is cached and the request is marked completed. On failure, the error is saved and the status becomes failed.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_heading(doc, "2.7 Runtime Data Model", 2)
    add_figure(doc, "figure_2_4_data_model.png", "Figure 2.4: Runtime Data Model", width=6.1)
    doc.add_page_break()

    add_heading(doc, "2.8 Design Decisions", 2)
    add_para(
        doc,
        "The system uses in-memory structures because the training project focuses on traffic-management concepts rather than database administration. This keeps the prototype lightweight and easy to run locally. For a production deployment, these in-memory structures can be replaced by Redis or another shared store so that multiple server instances can share cache, queue and limiter state.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "FastAPI was selected because it supports asynchronous endpoints naturally and provides automatic API documentation. The queue is implemented using asyncio because the project needs to wait for external result fetching without blocking the entire application. The circuit breaker is kept independent from the queue so that the fetcher can protect itself wherever it is used.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    for item in [
        "Separation of modules makes the code easier to understand and test.",
        "The cache is checked before and during queue processing to reduce duplicate work.",
        "The status endpoint avoids long-running browser requests by allowing polling.",
        "The health endpoint gives a simple operational signal for dashboard and testing use.",
    ]:
        add_bullet(doc, item)
    doc.add_page_break()

    add_heading(doc, "CHAPTER 3: IMPLEMENTATION", 1)
    add_heading(doc, "3.1 Project Folder Structure", 2)
    add_para(
        doc,
        "The project is organized into separate folders for application logic, frontend files and sample data. The app folder contains the backend code. The core folder contains reusable infrastructure components such as cache, queue, configuration and rate limiter. The routers folder contains API routes, and the services folder contains GTU result fetching logic.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_code_block(doc, """gtu-traffic-manager/
app/
  main.py
  core/
    cache.py
    config.py
    queue_manager.py
    rate_limiter.py
  routers/
    dashboard.py
    result.py
  services/
    gtu_fetcher.py
data/
  students.json
frontend/
  index.html
requirements.txt""")
    add_heading(doc, "3.2 Configuration", 2)
    add_data_table(doc, ["Variable", "Default Value", "Purpose"], [
        ("RATE_LIMIT_PER_MINUTE", "5", "Maximum requests allowed per IP per minute."),
        ("CACHE_TTL_SECONDS", "600", "Keeps a result in cache for 10 minutes."),
        ("MAX_QUEUE_SIZE", "1000", "Maximum number of pending requests allowed in queue."),
        ("MAX_CONCURRENT_FETCHES", "50", "Maximum parallel background fetch operations."),
        ("GTU_BASE_URL", "https://www.gtu.ac.in", "Base URL used by the live GTU fetcher."),
        ("CIRCUIT_BREAKER_THRESHOLD", "5", "Failures allowed before the circuit opens."),
        ("CIRCUIT_BREAKER_COOLDOWN", "60", "Cooldown time before retrying after failures."),
        ("DEBUG", "true", "Uses mock result data for local development and testing."),
    ], [2700, 2000, 4660])
    doc.add_page_break()

    add_heading(doc, "3.3 API Endpoint Summary", 2)
    add_data_table(doc, ["Method", "Endpoint", "Description"], [
        ("POST", "/api/result/", "Submits an enrollment number and returns cached result or queue details."),
        ("GET", "/api/result/status/{id}", "Returns current queue status and final result when completed."),
        ("GET", "/api/stats/", "Returns queue, cache, rate limiter and circuit breaker statistics."),
        ("GET", "/api/health/", "Returns healthy, busy, overloaded or degraded system state."),
        ("GET", "/api/cache/{enrollment}", "Checks cache status for an enrollment number."),
        ("DELETE", "/api/cache/{enrollment}", "Clears a cached result entry manually."),
    ], [1200, 3100, 5060])
    add_para(
        doc,
        "The endpoint design separates submission from status checking. This is important because a request may need to wait in the queue during high traffic. Instead of blocking the browser until the result is ready, the backend returns a request ID and lets the frontend poll for updates.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    doc.add_page_break()

    add_heading(doc, "3.4 FastAPI Application Setup", 2)
    add_para(
        doc,
        "The main application file creates the FastAPI object, configures middleware, registers routers and serves the frontend dashboard. It also defines the lifespan function, which starts background queue workers when the server starts and stops them when the server shuts down. A periodic cleanup task removes expired cache entries and old completed queue requests.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "Request logging middleware records method, path, response status, duration and client IP. This is useful during testing because it shows how the application behaves when repeated requests are sent from the dashboard or API tools.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_figure(doc, "figure_3_1_main_app_code.png", "Figure 3.1: FastAPI Application Setup Code", width=6.4)
    doc.add_page_break()

    add_heading(doc, "3.5 Result Request Handling", 2)
    add_para(
        doc,
        "The result router is responsible for the student-facing workflow. The request model validates the enrollment number and accepts only numeric values with a length between 10 and 14 digits. This prevents meaningless input from entering the queue or cache. Once the request is valid, the route checks the IP-based token bucket before doing any expensive work.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "After rate limiting, the cache is checked. If a result exists, the endpoint returns a cached response. If not, the request is inserted into the queue and the student receives a request ID, queue position and estimated wait time. This design keeps the API responsive even when many students submit requests together.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_heading(doc, "3.6 Rate Limiter Module", 2)
    add_para(
        doc,
        "The rate limiter module contains two layers of protection. SlowAPI handles route-level per-minute limiting. The custom token bucket limiter gives each IP address a bucket of tokens. Every accepted request consumes one token, and tokens refill gradually according to the configured rate. When no token is available, the request is rejected with a 429 response.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "This module is important because result-day traffic can include repeated refreshes. Even honest users may press submit many times when a page appears slow. Rate limiting gives the backend a fair-use boundary and prevents one IP address from taking too much capacity.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_figure(doc, "figure_3_2_rate_limiter_code.png", "Figure 3.2: Rate Limiter Code Screenshot", width=6.4)
    doc.add_page_break()

    add_heading(doc, "3.7 Cache Module", 2)
    add_para(
        doc,
        "The cache module implements a TTL cache using a Python dictionary. Each cached entry stores the result value, the time it was cached and the expiry time. When data is requested, the module first checks whether the key exists. If it exists but the expiry time has passed, the entry is deleted and counted as a miss. If it is still valid, the value is returned and counted as a hit.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "Caching is one of the most useful features in this project because many result requests are repeated. A 10-minute cache window is enough to reduce duplicate result fetching while still allowing fresh data after a short period. The module also provides statistics such as total entries, active entries, expired entries, hits, misses and hit rate.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_figure(doc, "figure_3_3_cache_code.png", "Figure 3.3: TTL Cache Code Screenshot", width=6.4)
    doc.add_page_break()

    add_heading(doc, "3.8 Queue Manager Module", 2)
    add_para(
        doc,
        "The queue manager is the heart of the high-traffic workflow. When the cache cannot answer a request, the backend creates a QueuedRequest object. This object stores the request ID, enrollment number, IP address, status, result, error and timestamps. The request is then inserted into an asyncio queue with a configured maximum capacity.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "Background workers continuously pick requests from the queue. A semaphore controls how many GTU fetch operations may run at the same time. This means the system can accept many requests but still limit the number of active downstream fetches. The queue also supports position tracking, so the frontend can show users where they stand instead of leaving them uncertain.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_figure(doc, "figure_3_4_queue_manager_code.png", "Figure 3.4: Queue Manager Code Screenshot", width=6.4)
    doc.add_page_break()

    add_heading(doc, "3.9 GTU Fetcher and Circuit Breaker", 2)
    add_para(
        doc,
        "The GTU fetcher module contains the logic for retrieving result data. In debug mode, it uses the local student dataset so the system can be tested without depending on GTU availability. In live mode, the fetcher is designed to open the GTU result page, collect hidden ASP.NET form fields, submit the enrollment number and parse the returned result table.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The circuit breaker inside this module records failures. Once the failure count reaches the threshold, the circuit changes to the open state and new fetch attempts are rejected immediately for a cooldown period. After the cooldown, the state changes to half-open and the system can try again. A successful fetch closes the circuit and resets the failure count.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_figure(doc, "figure_3_5_fetcher_code.png", "Figure 3.5: GTU Fetcher Code Screenshot", width=6.4)
    doc.add_page_break()

    add_heading(doc, "3.10 Dashboard Implementation", 2)
    add_para(
        doc,
        "The dashboard is built with HTML, CSS and JavaScript. It provides a visual way to test the project without using only API tools. It displays system status, queue capacity, cache hit rate, circuit breaker state and request results. JavaScript periodically calls the stats endpoint so that the displayed values update while the server is running.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The dashboard is useful during demonstration because it explains backend behavior in visible terms. Queue size, hit rate and circuit state are easier to understand when they are shown as live cards and status indicators. This also helped during development because problems could be noticed quickly while testing rate limits and queue behavior.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_figure(doc, "figure_3_6_dashboard_code.png", "Figure 3.6: Dashboard UI Code Screenshot", width=6.4)
    doc.add_page_break()

    add_heading(doc, "3.11 Data Dictionary", 2)
    add_data_table(doc, ["Structure", "Field", "Description"], [
        ("QueuedRequest", "request_id", "Short unique ID used by users to poll request status."),
        ("QueuedRequest", "enrollment", "Enrollment number submitted by the student."),
        ("QueuedRequest", "ip", "Client IP address used for tracking and rate limiting."),
        ("QueuedRequest", "status", "Current state: queued, processing, completed or failed."),
        ("QueuedRequest", "result", "Final result object after successful processing."),
        ("QueuedRequest", "error", "Failure message if processing fails."),
        ("TTLCache", "value", "Stored result data for a specific enrollment number."),
        ("TTLCache", "expires_at", "Timestamp after which cached data becomes invalid."),
        ("TokenBucket", "tokens", "Remaining allowed request tokens for an IP address."),
        ("CircuitBreaker", "state", "closed, open or half-open state of downstream protection."),
        ("Student Dataset", "subjects", "Subject marks used for local debug-mode result testing."),
    ], [2100, 2300, 4960])
    doc.add_page_break()

    add_heading(doc, "3.12 Testing and Validation", 2)
    add_para(
        doc,
        "Testing was performed module by module and then through complete integration. First, valid and invalid enrollment numbers were tested to confirm request validation. Then repeated requests were sent to test the rate limiter. Cache behavior was tested by requesting the same enrollment number twice and confirming that the second response came from cache within the TTL period.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "Queue behavior was tested by submitting requests and checking the generated request ID through the status endpoint. The simulated failure enrollment number was used to test the circuit breaker in debug mode. Dashboard testing was done by opening the root page and observing whether queue, cache and health values refreshed correctly.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_data_table(doc, ["Test Case", "Expected Result", "Status"], [
        ("Valid enrollment in debug dataset", "Return result data after queue processing or cache hit.", "Passed"),
        ("Invalid enrollment format", "Reject request with validation error.", "Passed"),
        ("Repeated same enrollment", "Return cached response within 10-minute TTL.", "Passed"),
        ("More than allowed requests", "Return 429 rate-limit response.", "Passed"),
        ("Queue status polling", "Return queued, processing, completed or failed status.", "Passed"),
        ("Simulated GTU failure", "Increase failure count and open circuit after threshold.", "Passed"),
        ("Health endpoint under normal load", "Return healthy status.", "Passed"),
        ("Dashboard polling", "Refresh live stats periodically.", "Passed"),
    ], [3100, 4760, 1500])
    doc.add_page_break()

    add_heading(doc, "3.13 Challenges Faced", 2)
    add_para(
        doc,
        "The first challenge was understanding asynchronous programming. Normal Python programs usually feel sequential, but async code allows tasks to pause and resume. This was confusing during queue development because the worker loop, request status and future objects interact over time. I solved this by writing small async examples before connecting the logic to the project.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The second challenge was deciding how different protection layers should work together. Rate limiting, caching and queueing solve different problems. Rate limiting protects against repeated requests from one IP. Caching prevents duplicate work for the same enrollment number. Queueing handles high volume fairly. Keeping these responsibilities separate made the system cleaner.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "Another challenge was designing the fetcher so it could work during development even when the real GTU result page was not available. Debug mode and the local student dataset solved this problem by allowing the complete request flow to be tested repeatedly.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_heading(doc, "3.14 Learning Outcomes", 2)
    for item in [
        "Understood how backend systems handle high traffic using queues and concurrency limits.",
        "Learned how cache hit rate affects system performance and downstream load.",
        "Practised API design, validation and error response handling in FastAPI.",
        "Learned why circuit breakers are useful when external services become unreliable.",
        "Improved debugging skills by testing modules separately before integration.",
        "Improved communication skills by explaining technical progress to the mentor.",
    ]:
        add_bullet(doc, item)
    doc.add_page_break()

    add_heading(doc, "3.15 Future Enhancement", 2)
    add_para(
        doc,
        "The project can be extended in several ways. For production use, in-memory cache and queue data should be moved to Redis so that multiple backend instances can share state. A database can be added to store historical request logs, daily traffic summaries and result lookup analytics. Authentication can be added for admin-only cache management and monitoring screens.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The frontend can also be improved with clearer result cards, better mobile layout and notifications when a queued result is ready. The live GTU parser can be updated after inspecting the current GTU result page form fields. Deployment through a cloud service or institute server would allow real load testing and operational monitoring.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    for item in [
        "Use Redis for distributed cache and queue state.",
        "Add a database for analytics and request history.",
        "Add admin login for protected monitoring and cache-control endpoints.",
        "Improve dashboard charts for queue trend and cache performance.",
        "Add background notification support when a queued result is completed.",
        "Deploy the project with proper environment settings and HTTPS.",
    ]:
        add_bullet(doc, item)
    doc.add_page_break()

    add_heading(doc, "CHAPTER 4: CONCLUSION", 1)
    add_para(
        doc,
        "GTU Traffic Manager successfully demonstrates how backend traffic can be controlled during a predictable high-load event such as university result declaration. The project shows that a reliable system is not built only by writing an endpoint that fetches data. It also needs request validation, fair limits, caching, queueing, failure protection and monitoring.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "During the training, I learned how theoretical concepts connect to practical implementation. Queues from data structures, concurrency from operating systems, client-server communication from computer networks and exception handling from programming all came together in one project. This made the training useful not only for learning Python but also for understanding backend engineering as a whole.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    add_para(
        doc,
        "The final prototype is suitable for demonstration and further development. It can accept result requests, return cached data, queue new work, process requests through controlled workers, protect the downstream result source with a circuit breaker and display live system statistics on a dashboard. With future improvements such as persistent storage, Redis, authentication and deployment, the project can become a stronger real-world traffic management solution.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    doc.add_page_break()

    add_heading(doc, "CHAPTER 5: REFERENCES", 1)
    for item in [
        "FastAPI Documentation - https://fastapi.tiangolo.com/",
        "SlowAPI Documentation - https://slowapi.readthedocs.io/",
        "Python asyncio Documentation - https://docs.python.org/3/library/asyncio.html",
        "HTTPX Documentation - https://www.python-httpx.org/",
        "BeautifulSoup Documentation - https://www.crummy.com/software/BeautifulSoup/bs4/doc/",
        "Pydantic Documentation - https://docs.pydantic.dev/",
        "Gujarat Technological University - https://www.gtu.ac.in/",
        "GitHub - https://github.com/",
    ]:
        add_bullet(doc, item)


def apply_headers_footers(doc):
    for idx, section in enumerate(doc.sections):
        header = section.header.paragraphs[0]
        header.text = ""
        header.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = header.add_run(f"{ENROLLMENT}    |    {PROJECT_TITLE}")
        r.font.size = Pt(9)
        r.font.color.rgb = GRAY
        footer = section.footer.paragraphs[0]
        add_page_number(footer)
        for run in footer.runs:
            run.font.size = Pt(9)
            run.font.color.rgb = GRAY


def fix_docx_metadata(path):
    with ZipFile(path, "a") as z:
        pass


def main():
    make_diagrams()
    doc = Document()
    set_styles(doc)
    add_front_matter(doc)
    add_chapters_expanded(doc)
    apply_headers_footers(doc)
    doc.core_properties.title = f"{PROJECT_TITLE} Project Report"
    doc.core_properties.author = STUDENT_NAME
    doc.core_properties.subject = "Skill Based Training Project Report"
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
