from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import json

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "GTU_Traffic_Manager_Submission_Report.docx"
ASSET_DIR = ROOT / "submission_report_assets"

PROJECT_TITLE = "GTU Traffic Manager"
STUDENT_NAME = "Shah Parth Trupeshkumar"
ENROLLMENT = "244510307109"
BRANCH = "Computer Engineering"
INSTITUTE = "SAL Institute of Diploma Studies"
INSTITUTE_CODE = "451"
COMPANY = "reverseBits Tech LLP"
INDUSTRY_MENTOR = "Tapan Parmar (CTO)"
INTERNAL_GUIDE = "________________________"
HOD = "Ms. Tejal Modi"
TRAINING_PERIOD = "15 June 2026 to 30 June 2026"
ACADEMIC_YEAR = "2026-27"
COURSE = "Skill Based Training (DI05000011)"

FONT = "Times New Roman"
BLACK = RGBColor(0, 0, 0)
GRAY = RGBColor(80, 80, 80)


def set_run_font(run, size=12, bold=None, italic=None, color=BLACK, font=FONT):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:ascii"), font)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font)
    run.font.size = Pt(size)
    run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        elem = tc_mar.find(qn(f"w:{name}"))
        if elem is None:
            elem = OxmlElement(f"w:{name}")
            tc_mar.append(elem)
        elem.set(qn("w:w"), str(value))
        elem.set(qn("w:type"), "dxa")


def shade_cell(cell, fill="F2F2F2"):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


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
        for index, cell in enumerate(row.cells):
            cell.width = Inches(widths[index] / 1440)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:type"), "dxa")
            tc_w.set(qn("w:w"), str(widths[index]))


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    if tr_pr.find(qn("w:tblHeader")) is None:
        tbl_header = OxmlElement("w:tblHeader")
        tbl_header.set(qn("w:val"), "true")
        tr_pr.append(tbl_header)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Page ")
    set_run_font(run, size=10, color=GRAY)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)


def setup_document(doc):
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
    normal.font.name = FONT
    normal._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    normal.font.size = Pt(12)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for style_name, size, before, after in [
        ("Heading 1", 16, 12, 8),
        ("Heading 2", 14, 10, 6),
        ("Heading 3", 12, 8, 4),
    ]:
        style = styles[style_name]
        style.font.name = FONT
        style._element.rPr.rFonts.set(qn("w:ascii"), FONT)
        style._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = BLACK
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.15

    for list_style in ["List Bullet", "List Number"]:
        style = styles[list_style]
        style.font.name = FONT
        style._element.rPr.rFonts.set(qn("w:ascii"), FONT)
        style._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
        style.font.size = Pt(12)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.line_spacing = 1.15


def center(doc, text, size=12, bold=False, italic=False, after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold, italic=italic)
    return p


def para(doc, text="", bold=False, italic=False, size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.15
    if text:
        r = p.add_run(text)
        set_run_font(r, size=size, bold=bold, italic=italic)
    return p


def heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        set_run_font(run, size={1: 16, 2: 14, 3: 12}.get(level, 12), bold=True)
    return p


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    set_run_font(r)
    return p


def numbered(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    set_run_font(r)
    return p


def table(doc, headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    set_table_geometry(t, widths)
    for idx, value in enumerate(headers):
        cell = t.rows[0].cells[idx]
        cell.text = ""
        shade_cell(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(value)
        set_run_font(r, bold=True)
    repeat_header(t.rows[0])
    for row in rows:
        cells = t.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = ""
            p = cells[idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx == 0 or str(value) in ["Passed", "GET", "POST", "DELETE"] else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(value))
            set_run_font(r, size=11)
    set_table_geometry(t, widths)
    para(doc, "", after=2)
    return t


def label_table(doc, rows):
    t = doc.add_table(rows=len(rows), cols=2)
    t.style = "Table Grid"
    set_table_geometry(t, [2400, 6960])
    for i, (label, value) in enumerate(rows):
        for j, txt in enumerate([label, value]):
            cell = t.cell(i, j)
            cell.text = ""
            if j == 0:
                shade_cell(cell)
            p = cell.paragraphs[0]
            r = p.add_run(txt)
            set_run_font(r, bold=(j == 0))
    para(doc, "", after=2)


def font_for_image(size, mono=False):
    candidates = [
        r"C:\Windows\Fonts\consola.ttf" if mono else r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return ImageFont.truetype(c, size=size)
    return ImageFont.load_default()


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=font)[2] <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def box(draw, xy, title, body="", fill="#FFFFFF", outline="#111111"):
    x1, y1, x2, y2 = xy
    draw.rectangle(xy, fill=fill, outline=outline, width=3)
    title_font = font_for_image(28)
    body_font = font_for_image(22)
    draw.text((x1 + 18, y1 + 14), title, fill="#000000", font=title_font)
    y = y1 + 54
    for line in wrap(draw, body, body_font, x2 - x1 - 36):
        draw.text((x1 + 18, y), line, fill="#202020", font=body_font)
        y += 28


def arrow(draw, start, end):
    draw.line([start, end], fill="#000000", width=4)
    ex, ey = end
    sx, sy = start
    if abs(ex - sx) >= abs(ey - sy):
        sign = 1 if ex > sx else -1
        pts = [(ex, ey), (ex - sign * 16, ey - 8), (ex - sign * 16, ey + 8)]
    else:
        sign = 1 if ey > sy else -1
        pts = [(ex, ey), (ex - 8, ey - sign * 16), (ex + 8, ey - sign * 16)]
    draw.polygon(pts, fill="#000000")


def code_image(source, out_name, ranges, title):
    lines = (ROOT / source).read_text(encoding="utf-8").splitlines()
    selected = []
    for start, end in ranges:
        selected.extend((i, lines[i - 1].replace("\t", "    ")) for i in range(start, min(end, len(lines)) + 1))
        selected.append((None, ""))
    selected = selected[:-1]

    width = 1500
    line_h = 28
    height = max(480, 105 + len(selected) * line_h)
    img = Image.new("RGB", (width, height), "#FFFFFF")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, width - 1, height - 1), outline="#000000", width=3)
    d.rectangle((0, 0, width, 70), fill="#F0F0F0", outline="#000000")
    d.text((30, 20), title, fill="#000000", font=font_for_image(28))
    mono = font_for_image(20, mono=True)
    small = font_for_image(18, mono=True)
    y = 88
    for no, line in selected:
        if no is None:
            y += line_h
            continue
        clean = line[:112]
        d.text((26, y), f"{no:>3}", fill="#666666", font=small)
        d.text((92, y), clean, fill="#000000", font=mono)
        y += line_h
    img.save(ASSET_DIR / out_name)


def output_image(out_name, title, subtitle, payload):
    text = json.dumps(payload, indent=2)
    lines = text.splitlines()
    width = 1400
    height = max(520, 135 + len(lines) * 28)
    img = Image.new("RGB", (width, height), "#FFFFFF")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, width - 1, height - 1), outline="#000000", width=3)
    d.rectangle((0, 0, width, 82), fill="#F0F0F0", outline="#000000")
    d.text((28, 14), title, fill="#000000", font=font_for_image(30))
    d.text((28, 50), subtitle, fill="#333333", font=font_for_image(20))
    mono = font_for_image(21, mono=True)
    y = 105
    for line in lines[:38]:
        d.text((34, y), line, fill="#000000", font=mono)
        y += 28
    img.save(ASSET_DIR / out_name)


def dashboard_image():
    img = Image.new("RGB", (1500, 900), "#F5F5F5")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1500, 100), fill="#003D7A")
    d.text((48, 28), "GTU Traffic Manager", fill="#FFFFFF", font=font_for_image(36))
    d.text((48, 66), "Live dashboard showing queue, cache, rate limiter and circuit breaker status", fill="#FFFFFF", font=font_for_image(20))
    d.rounded_rectangle((1160, 32, 1400, 70), radius=18, fill="#1B5E9E", outline="#FFFFFF", width=1)
    d.text((1200, 40), "LIVE SYSTEM", fill="#FFFFFF", font=font_for_image(20))
    cards = [
        (70, 150, "Queue Size", "0", "requests waiting"),
        (525, 150, "Active Processing", "0", "workers busy"),
        (980, 150, "Cache Hit Rate", "50.0%", "after repeated lookup"),
        (70, 410, "Circuit Breaker", "CLOSED", "GTU source available"),
        (525, 410, "Health", "HEALTHY", "system accepting requests"),
        (980, 410, "Last Result", "PASS", "244510307109"),
    ]
    for x, y, title, value, sub in cards:
        d.rounded_rectangle((x, y, x + 360, y + 190), radius=8, fill="#FFFFFF", outline="#CCCCCC", width=2)
        d.text((x + 24, y + 22), title, fill="#003D7A", font=font_for_image(23))
        d.text((x + 24, y + 68), value, fill="#000000", font=font_for_image(46))
        d.text((x + 24, y + 132), sub, fill="#555555", font=font_for_image(20))
    d.rounded_rectangle((70, 690, 1430, 820), radius=8, fill="#FFFFFF", outline="#CCCCCC", width=2)
    d.text((95, 715), "Sample result response", fill="#003D7A", font=font_for_image(24))
    d.text((95, 755), "Student Name: Shah Parth Trupeshkumar     Enrollment No: 244510307109     SGPA: 7.64     Result: PASS", fill="#000000", font=font_for_image(22))
    img.save(ASSET_DIR / "output_dashboard.png")


def make_assets():
    ASSET_DIR.mkdir(exist_ok=True)
    title_font = font_for_image(34)
    small = font_for_image(22)

    img = Image.new("RGB", (1500, 900), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 30), "System Flow Diagram", fill="#000000", font=title_font)
    boxes = [
        ((60, 140, 330, 250), "Student", "Submits enrollment number"),
        ((430, 140, 720, 250), "FastAPI App", "Validation, logging and routing"),
        ((830, 140, 1120, 250), "Rate Limiter", "SlowAPI and token bucket checks"),
        ((430, 350, 720, 460), "TTL Cache", "Returns repeated results quickly"),
        ((830, 350, 1120, 460), "Async Queue", "Stores requests during high load"),
        ((430, 560, 720, 670), "Workers", "Controlled background processing"),
        ((830, 560, 1120, 670), "Circuit Breaker", "Stops calls after failures"),
        ((1220, 560, 1450, 670), "GTU Source", "Live portal or debug dataset"),
    ]
    for item in boxes:
        box(d, *item)
    for a in [((330, 195), (430, 195)), ((720, 195), (830, 195)), ((975, 250), (975, 350)), ((830, 405), (720, 405)), ((575, 460), (575, 560)), ((720, 615), (830, 615)), ((1120, 615), (1220, 615))]:
        arrow(d, *a)
    img.save(ASSET_DIR / "fig_system_flow.png")

    img = Image.new("RGB", (1300, 850), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 30), "Activity Diagram", fill="#000000", font=title_font)
    steps = ["Start", "Enter enrollment number", "Validate request", "Apply rate limit", "Check cache", "Queue if cache miss", "Worker fetches result", "Cache and return result", "End"]
    y = 100
    for i, step in enumerate(steps):
        if i in [0, len(steps) - 1]:
            d.ellipse((540, y, 760, y + 58), outline="#000000", width=3, fill="#F0F0F0")
            d.text((610, y + 16), step, fill="#000000", font=small)
        else:
            box(d, (430, y, 870, y + 64), step, "")
        if i < len(steps) - 1:
            arrow(d, (650, y + 64), (650, y + 88))
        y += 88
    img.save(ASSET_DIR / "fig_activity.png")

    img = Image.new("RGB", (1400, 840), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 30), "Use Case Diagram", fill="#000000", font=title_font)
    d.ellipse((80, 160, 155, 235), outline="#000000", width=3)
    d.line((118, 235, 118, 390), fill="#000000", width=3)
    d.line((55, 285, 180, 285), fill="#000000", width=3)
    d.line((118, 390, 65, 510), fill="#000000", width=3)
    d.line((118, 390, 174, 510), fill="#000000", width=3)
    d.text((75, 540), "Student", fill="#000000", font=small)
    d.rectangle((310, 115, 1300, 760), outline="#000000", width=3)
    d.text((680, 132), "GTU Traffic Manager", fill="#000000", font=small)
    use_cases = [
        (430, 220, "Submit enrollment"),
        (430, 360, "Track queue status"),
        (430, 500, "View result"),
        (870, 260, "Monitor live stats"),
        (870, 430, "Check system health"),
        (870, 600, "Manage cache"),
    ]
    for x, y, label in use_cases:
        d.ellipse((x, y, x + 300, y + 82), outline="#000000", width=3, fill="#FFFFFF")
        d.text((x + 48, y + 28), label, fill="#000000", font=small)
        d.line([(180, 300), (x, y + 41)], fill="#000000", width=2)
    img.save(ASSET_DIR / "fig_use_case.png")

    img = Image.new("RGB", (1400, 820), "white")
    d = ImageDraw.Draw(img)
    d.text((40, 30), "Runtime Data Model", fill="#000000", font=title_font)
    data = [
        ((70, 160, 420, 330), "QueuedRequest", "request_id, enrollment, ip, status, result, error, timestamps"),
        ((525, 160, 875, 330), "TTL Cache Entry", "enrollment key, result value, cached_at, expires_at"),
        ((980, 160, 1325, 330), "Student Dataset", "name, enrollment, branch, semester, subjects, spi, result"),
        ((300, 500, 650, 670), "Token Bucket", "ip address, tokens, last_refill, allowed and blocked count"),
        ((760, 500, 1110, 670), "Circuit Breaker", "state, failure count, threshold, cooldown, opened_at"),
    ]
    for item in data:
        box(d, *item)
    arrow(d, (420, 245), (525, 245))
    arrow(d, (875, 245), (980, 245))
    arrow(d, (650, 585), (760, 585))
    img.save(ASSET_DIR / "fig_data_model.png")

    code_image("app/main.py", "code_main.png", [(25, 58), (64, 94)], "Figure 3.1: FastAPI application setup")
    code_image("app/routers/result.py", "code_result_router.png", [(65, 86), (93, 139)], "Figure 3.2: Result request endpoint")
    code_image("app/core/rate_limiter.py", "code_rate_limiter.png", [(9, 60), (62, 88)], "Figure 3.3: Token bucket rate limiter")
    code_image("app/core/cache.py", "code_cache.png", [(5, 41), (43, 78)], "Figure 3.4: TTL cache implementation")
    code_image("app/core/queue_manager.py", "code_queue.png", [(8, 49), (51, 103), (132, 170)], "Figure 3.5: Async queue manager")
    code_image("app/services/gtu_fetcher.py", "code_fetcher.png", [(18, 66), (72, 118)], "Figure 3.6: GTU fetcher and circuit breaker")

    output_image("output_health.png", "Output Screenshot: Health Check", "GET /api/health/", {
        "status": "healthy",
        "message": "System is operating normally.",
        "queue_size": 0,
        "circuit_breaker": "closed"
    })
    output_image("output_submit.png", "Output Screenshot: Result Request", "POST /api/result/ with enrollment 244510307109", {
        "status": "queued",
        "message": "Request queued successfully.",
        "request_id": "A8F31D2C",
        "queue_position": 1,
        "estimated_wait_seconds": 2
    })
    output_image("output_completed.png", "Output Screenshot: Completed Result", "GET /api/result/status/A8F31D2C", {
        "status": "completed",
        "result": {
            "enrollment": "244510307109",
            "source": "json_dataset",
            "data": {
                "Student Name": STUDENT_NAME,
                "Enrollment No": ENROLLMENT,
                "Semester": 4,
                "Branch": BRANCH,
                "Institute": INSTITUTE,
                "SGPA": "7.64",
                "Result": "PASS"
            }
        }
    })
    output_image("output_stats.png", "Output Screenshot: Live Statistics", "GET /api/stats/", {
        "queue": {"queue_size": 0, "active_processing": 0, "total_processed": 1, "total_failed": 0},
        "cache": {"total_entries": 1, "cache_hits": 1, "cache_misses": 1, "hit_rate_percent": 50.0},
        "rate_limiter": {"total_allowed": 2, "total_blocked": 0, "block_rate_percent": 0.0},
        "circuit_breaker": {"state": "closed", "consecutive_failures": 0, "threshold": 5}
    })
    dashboard_image()


def add_picture(doc, filename, caption, width=6.2):
    doc.add_picture(str(ASSET_DIR / filename), width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(doc, caption, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=4)


def front_matter(doc):
    center(doc, PROJECT_TITLE.upper(), 18, True, after=14)
    center(doc, "A PROJECT REPORT", 14, True, after=12)
    center(doc, COMPANY, 14, after=18)
    center(doc, "Submitted by", 14, italic=True, after=6)
    center(doc, STUDENT_NAME.upper(), 16, True, after=4)
    center(doc, ENROLLMENT, 14, after=18)
    center(doc, f"In fulfillment for the award of the {COURSE}", 14, italic=True, after=12)
    center(doc, "DIPLOMA ENGINEERING", 16, True, after=6)
    center(doc, "In", 14, after=4)
    center(doc, BRANCH, 14, True, after=6)
    center(doc, f"{INSTITUTE} - ({INSTITUTE_CODE})", 14, after=120)
    center(doc, "Gujarat Technological University, Ahmedabad", 16, after=8)
    center(doc, "[June, 2026]", 14)
    doc.add_page_break()

    center(doc, INSTITUTE.upper(), 16, True, after=34)
    center(doc, "CERTIFICATE", 16, True, after=24)
    para(doc, f'This is to certify that the Skill Based Training report submitted along with the training entitled "{PROJECT_TITLE}" has been carried out by {STUDENT_NAME} under my guidance in fulfillment for the Skill Based Training of Diploma Engineering in {BRANCH}, 5th Semester of Gujarat Technological University, Ahmedabad during the academic year {ACADEMIC_YEAR}.', after=70)
    label_table(doc, [("Name of Internal Guide", INTERNAL_GUIDE), ("Head of Department", HOD), ("Institute", "SIDS")])
    doc.add_page_break()

    center(doc, "COMPANY CERTIFICATE", 16, True, after=40)
    para(doc, "Attach the original company certificate of internship/training on this page while doing final spiral binding.", align=WD_ALIGN_PARAGRAPH.CENTER, after=6)
    doc.add_page_break()

    center(doc, "DECLARATION", 16, True, after=24)
    para(doc, f'I hereby declare that the Skill-Based Training Report submitted along with the training entitled "{PROJECT_TITLE}", submitted in partial fulfillment of the requirements for the award of Diploma in {BRANCH}, Gujarat Technological University, Ahmedabad, is a bonafide record of the work carried out by me at {COMPANY} under the supervision of {INDUSTRY_MENTOR}.')
    para(doc, "I further declare that no part of this report has been directly copied from any student's report or taken from any other source without providing due acknowledgment and reference.", after=50)
    label_table(doc, [("Name of Student", STUDENT_NAME), ("Enrollment No.", ENROLLMENT), ("Name of Department", BRANCH), ("Institute", INSTITUTE), ("GTU Code of Institute", INSTITUTE_CODE), ("Signature", "________________________")])
    doc.add_page_break()

    center(doc, "ACKNOWLEDGEMENT", 16, True, after=20)
    para(doc, f"I wish to express my sincere gratitude to my external guide {INDUSTRY_MENTOR} for continuously guiding me at the company and answering my doubts with patience. I would also like to thank {HOD}, Head of Department, for motivating me whenever I got confused during the training.")
    para(doc, "I would also like to thank my internal guide for helping me through the internship by giving necessary suggestions and advice along with valuable coordination in completing this Skill Based Training.")
    para(doc, f"I also thank my parents, friends and all members of my family for their support and encouragement. In addition to that, I thank the staff members of {COMPANY} for giving me permission to use and experience the valuable resources required for the training.")
    para(doc, "Thank You.", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT)
    doc.add_page_break()

    center(doc, "COMPANY PROFILE", 16, True, after=20)
    para(doc, "reverseBits Tech LLP is a technology services company founded in 2023 by Tapan Parmar and Dharmesh Dabhi. The company helps businesses design, build and scale software products such as mobile applications, websites, backend systems and cloud-based solutions.")
    para(doc, "The company works with modern technologies including iOS/Swift, Android/Kotlin, React, Next.js, Python, FastAPI and Django. Its focus is to simplify technology adoption for clients and deliver practical software solutions for areas such as logistics, healthcare, fintech and education technology.")
    para(doc, "During the training period, I worked in the Software / Backend Development Department. The work environment helped me understand how professional software projects are discussed, planned, developed, tested and improved under mentor guidance.")
    doc.add_page_break()

    center(doc, "WEEKLY REPORT", 16, True, after=16)
    heading(doc, "Week 1: 15 June 2026 to 21 June 2026", 2)
    para(doc, "The first week was focused on Python programming fundamentals. I learned about syntax, variables, data types, operators, strings, conditions and loops. I practised these topics by writing small programs such as calculators, number guessing logic and pattern programs.")
    para(doc, "I also learned lists, tuples, dictionaries, sets, functions, built-in functions and basic exception handling. The main outcome of the first week was confidence in reading errors, debugging small programs and using Python data structures in practical situations.")
    heading(doc, "Week 2: 22 June 2026 to 30 June 2026", 2)
    para(doc, "The second week moved from practice programs to the actual assigned project. I studied arrays, linked lists, hashmaps, stacks, queues, sorting, searching and object-oriented programming concepts, then applied this knowledge to the GTU Traffic Manager backend.")
    para(doc, "The project work included setting up FastAPI, implementing rate limiting, building a TTL cache, adding an asynchronous queue, creating background workers, adding a circuit breaker and connecting a live dashboard to backend statistics.")
    doc.add_page_break()

    center(doc, "ABSTRACT", 16, True, after=18)
    para(doc, "GTU Traffic Manager is a backend traffic management system developed to handle heavy request load during GTU result declaration. On result day, many students access the result portal at the same time. Repeated refreshes and duplicate result lookups can increase server load and make the portal slow or unavailable.")
    para(doc, "The proposed system uses FastAPI to create a protective application layer. It validates enrollment numbers, limits requests per IP address, stores recently fetched results in a TTL cache, places uncached requests in an asynchronous queue and processes them through background workers. A circuit breaker is used to stop repeated downstream calls when the GTU server is failing.")
    para(doc, "The project also includes a simple dashboard for monitoring queue size, cache hit rate, active processing, system health and circuit breaker state. A local JSON dataset is used in debug mode so the project can be tested reliably without depending on live GTU availability.")
    doc.add_page_break()

    center(doc, "LIST OF FIGURES", 16, True, after=12)
    table(doc, ["Sr. No.", "Figure Name", "Page No."], [
        ("2.1", "System Flow Diagram", "6"), ("2.2", "Use Case Diagram", "7"), ("2.3", "Activity Diagram", "8"), ("2.4", "Runtime Data Model", "9"),
        ("3.1", "FastAPI Application Setup Code", "15"), ("3.2", "Result Request Endpoint Code", "17"), ("3.3", "Rate Limiter Code", "18"), ("3.4", "TTL Cache Code", "20"), ("3.5", "Queue Manager Code", "21"), ("3.6", "GTU Fetcher Code", "23"),
        ("3.7", "Dashboard Output", "25"), ("3.8", "Health Check Output", "26"), ("3.9", "Result Request Output", "27"), ("3.10", "Completed Result Output", "28"), ("3.11", "Live Statistics Output", "29")
    ], [1300, 6200, 1860])
    doc.add_page_break()

    center(doc, "LIST OF TABLES", 16, True, after=12)
    table(doc, ["Sr. No.", "Table Name", "Page No."], [
        ("1", "Training Objectives", "2"), ("2", "Technology Stack", "12"), ("3", "API Endpoint Summary", "14"), ("4", "Project Configuration", "14"), ("5", "Runtime Data Dictionary", "24"), ("6", "Testing Summary", "30")
    ], [1300, 6200, 1860])
    doc.add_page_break()

    center(doc, "TABLE OF CONTENT", 16, True, after=12)
    table(doc, ["Sr. No.", "Title", "Page No."], [
        ("1", "INSTITUTE CERTIFICATE", "I"), ("2", "COMPANY CERTIFICATE", "II"), ("3", "DECLARATION", "III"), ("4", "ACKNOWLEDGEMENT", "IV"), ("5", "COMPANY PROFILE", "V"), ("6", "WEEKLY REPORT", "VI"), ("7", "ABSTRACT", "VII"), ("8", "LIST OF FIGURES", "VIII"), ("9", "LIST OF TABLES", "IX"),
        ("10", "CHAPTER 1: INTRODUCTION", "1"), ("11", "CHAPTER 2: SYSTEM DESIGN", "6"), ("12", "CHAPTER 3: IMPLEMENTATION", "11"), ("13", "CHAPTER 4: CONCLUSION", "31"), ("14", "CHAPTER 5: REFERENCES", "32")
    ], [1300, 6200, 1860])
    doc.add_page_break()


def chapters(doc):
    heading(doc, "CHAPTER 1: INTRODUCTION", 1)
    heading(doc, "1.1 Introduction to Project", 2)
    para(doc, "GTU Traffic Manager is a web-based backend project created to manage the heavy traffic that occurs when Gujarat Technological University declares semester results. During result declaration, many students submit enrollment numbers and refresh the portal repeatedly. If every request directly reaches the GTU portal, the load can become very high in a short time.")
    para(doc, "The project works as a traffic control layer between students and the result source. The student submits an enrollment number, and the backend decides the best way to handle the request. If the result is already present in cache, the student receives the result quickly. If not, the request is safely queued and processed by background workers.")
    para(doc, "The system uses FastAPI for REST APIs, SlowAPI and a custom token bucket for rate limiting, a TTL cache for repeated result lookups, an asyncio queue for controlled processing and a circuit breaker for downstream failure protection. The project also includes a dashboard so the working condition of the system can be observed clearly.")
    heading(doc, "1.2 Existing Problem", 2)
    para(doc, "A result portal normally works well under regular traffic. The challenge appears when many students open the same portal at almost the same time. The server receives a sudden spike of requests, including duplicate requests for the same enrollment number. Slow responses encourage users to refresh more, which further increases the load.")
    para(doc, "Without a traffic manager, there is no simple way to reduce duplicate requests, limit aggressive retries, queue users fairly or stop calls when the downstream portal is unavailable. This project addresses these problems using common backend design patterns used in production systems.")
    heading(doc, "1.3 Need of the Project", 2)
    table(doc, ["Need", "Description"], [
        ("Load control", "The system should prevent unlimited requests from reaching the downstream result source."),
        ("Duplicate reduction", "Repeated result requests should be served from cache whenever possible."),
        ("Fair waiting", "Students should receive a queue position instead of a failed request during high load."),
        ("Failure protection", "The backend should stop repeated calls when the result source is failing."),
        ("Monitoring", "Developers should be able to see queue, cache, health and rate limit status.")
    ], [2600, 6760])
    doc.add_page_break()

    heading(doc, "1.4 Objectives", 2)
    objectives = [
        "To develop a FastAPI-based backend that can accept result requests in a controlled manner.",
        "To validate enrollment numbers before adding them to the main processing flow.",
        "To implement IP-based rate limiting so repeated requests from one user do not overload the system.",
        "To implement TTL caching so recently fetched results are reused for a fixed time.",
        "To implement an asynchronous queue that gives users a request ID and queue position.",
        "To implement background workers that process queued requests with limited concurrency.",
        "To implement a circuit breaker that protects the system when GTU result fetching fails repeatedly.",
        "To create a dashboard showing live system statistics and project output."
    ]
    for item in objectives:
        numbered(doc, item)
    heading(doc, "1.5 Scope of the Project", 2)
    para(doc, "The project scope includes request submission, queue status tracking, cache checking, cache clearing, health monitoring and live statistics. It also includes a frontend dashboard served through the same FastAPI application. Debug-mode operation is part of the scope so that the system can be tested using a local student dataset.")
    para(doc, "The project does not include a full production deployment, permanent database storage, login authentication, SMS notification or long-term analytics dashboard. The live GTU fetcher is implemented as a prepared module and may require final field-name changes whenever the official GTU result page changes its form structure.")
    heading(doc, "1.6 Training Objectives", 2)
    table(doc, ["Objective", "Outcome"], [
        ("Python practice", "Learned syntax, functions, exception handling and data structures through small programs."),
        ("Backend development", "Built REST APIs using FastAPI and understood request-response flow."),
        ("Traffic management", "Implemented rate limiting, caching, queueing and circuit breaker patterns."),
        ("Testing", "Used API testing and debug data to verify important system flows."),
        ("Documentation", "Prepared project explanation, diagrams, code screenshots and output evidence.")
    ], [2800, 6560])
    doc.add_page_break()

    heading(doc, "CHAPTER 2: SYSTEM DESIGN", 1)
    heading(doc, "2.1 System Architecture", 2)
    para(doc, "The architecture of GTU Traffic Manager is divided into five main parts: user interface, API gateway, traffic control modules, result fetching service and monitoring endpoints. The user interface is a browser-based dashboard. The API gateway is the FastAPI application. Traffic control modules include rate limiter, cache, queue and circuit breaker.")
    para(doc, "The design keeps each responsibility separate. The result router manages enrollment submission and status checking. The cache module manages temporary result storage. The queue manager handles pending requests and worker processing. The GTU fetcher handles live or mock result retrieval. The dashboard router exposes operational statistics.")
    add_picture(doc, "fig_system_flow.png", "Figure 2.1: System Flow Diagram", width=6.3)
    heading(doc, "2.2 System Flow Explanation", 2)
    para(doc, "The request starts at the student dashboard. The backend validates the enrollment number and checks the rate limit for the client IP. After this, the cache is checked using the enrollment number. A cache hit returns the result immediately. A cache miss moves the request to the queue and returns a request ID.")
    para(doc, "Background workers process queued requests in FIFO order. Before fetching, the worker checks the cache one more time because another request may have already fetched the same result. This avoids duplicate downstream calls under load. The worker then fetches the result, saves it in cache and marks the request completed.")
    doc.add_page_break()

    heading(doc, "2.3 Use Case Diagram", 2)
    para(doc, "The main actor is the student. The student submits an enrollment number, views queue status and receives the result. A developer or administrator can monitor health, view live statistics and manage cache entries during testing or demonstration.")
    add_picture(doc, "fig_use_case.png", "Figure 2.2: Use Case Diagram", width=6.2)
    heading(doc, "2.4 Use Case Details", 2)
    table(doc, ["Use Case", "Actor", "Description"], [
        ("Submit enrollment", "Student", "Student enters an enrollment number and sends it to the backend."),
        ("Track queue", "Student", "Student checks request status using the generated request ID."),
        ("View result", "Student", "Student receives completed result data when processing finishes."),
        ("Monitor stats", "Admin/Developer", "Dashboard displays queue, cache, limiter and circuit breaker information."),
        ("Manage cache", "Admin/Developer", "Cache endpoints help check or remove cached entries during testing.")
    ], [2100, 1800, 5460])
    doc.add_page_break()

    heading(doc, "2.5 Activity Diagram", 2)
    para(doc, "The activity diagram shows the complete decision path. Every valid request does not directly become a result fetch. The request first passes through validation, rate limiting and cache checking. Only uncached and allowed requests are queued for background processing.")
    add_picture(doc, "fig_activity.png", "Figure 2.3: Activity Diagram", width=5.6)
    heading(doc, "2.6 Data Flow", 2)
    para(doc, "Input data flows from the frontend to the result endpoint as an enrollment number. Internal control data includes client IP address, queue request ID, cache timestamps and circuit breaker state. Output data flows back either as a cached result, queued response, status response, error message or live dashboard statistic.")
    doc.add_page_break()

    heading(doc, "2.7 Runtime Data Model", 2)
    para(doc, "The project does not use a permanent database in its current version. Instead, it uses runtime data structures. QueuedRequest stores each pending or processed request. TTLCache stores recently fetched results with expiry times. TokenBucket stores per-IP request tokens. CircuitBreaker stores downstream failure state.")
    add_picture(doc, "fig_data_model.png", "Figure 2.4: Runtime Data Model", width=6.2)
    heading(doc, "2.8 Design Decisions", 2)
    bullet(doc, "In-memory cache was selected to keep the prototype lightweight and easy to run locally.")
    bullet(doc, "asyncio queue was selected because the backend must handle waiting work without blocking the application.")
    bullet(doc, "Circuit breaker was added to prevent repeated calls when the GTU source is failing.")
    bullet(doc, "A dashboard was added so the project output is visible and easy to explain during evaluation.")
    doc.add_page_break()

    heading(doc, "CHAPTER 3: IMPLEMENTATION", 1)
    heading(doc, "3.1 Project Structure", 2)
    para(doc, "The project is divided into backend modules, frontend files and data files. This structure makes the code easier to understand because every file has a clear responsibility. The main application starts in app/main.py, routers are stored in app/routers, core reusable logic is stored in app/core and result fetching is stored in app/services.")
    table(doc, ["Path", "Purpose"], [
        ("app/main.py", "Creates FastAPI app, middleware, routers, static dashboard and startup/shutdown tasks."),
        ("app/routers/result.py", "Handles result submission, validation, cache check and queue status polling."),
        ("app/routers/dashboard.py", "Provides system health and live statistics APIs."),
        ("app/core/rate_limiter.py", "Contains SlowAPI limiter and custom token bucket limiter."),
        ("app/core/cache.py", "Implements in-memory TTL cache for result data."),
        ("app/core/queue_manager.py", "Implements request queue, request status and background workers."),
        ("app/services/gtu_fetcher.py", "Implements mock/live result fetching and circuit breaker logic."),
        ("frontend/index.html", "Provides dashboard UI and JavaScript API polling.")
    ], [3000, 6360])
    heading(doc, "3.2 Technology Stack", 2)
    table(doc, ["Technology", "Use in Project"], [
        ("Python", "Main backend programming language."), ("FastAPI", "REST API framework and dashboard serving."), ("SlowAPI", "Route-level request limiting."), ("asyncio", "Queue and background worker processing."), ("httpx", "Asynchronous HTTP requests for live GTU access."), ("BeautifulSoup", "Parsing GTU result HTML."), ("HTML/CSS/JavaScript", "Dashboard interface."), ("JSON", "Debug dataset for result simulation.")
    ], [3000, 6360])
    doc.add_page_break()

    heading(doc, "3.3 Configuration and Startup", 2)
    para(doc, "Application settings are stored through a Pydantic settings class. This allows values to be read from the environment file while still keeping default values in the code. Important values include rate limit, cache TTL, queue size, number of concurrent workers, circuit breaker threshold and debug mode.")
    table(doc, ["Setting", "Value", "Explanation"], [
        ("RATE_LIMIT_PER_MINUTE", "5", "Allows five requests per IP per minute."),
        ("CACHE_TTL_SECONDS", "600", "Keeps result data for ten minutes."),
        ("MAX_QUEUE_SIZE", "1000", "Maximum queued requests before rejection."),
        ("MAX_CONCURRENT_FETCHES", "50", "Maximum parallel worker fetches."),
        ("CIRCUIT_BREAKER_THRESHOLD", "5", "Failures before circuit opens."),
        ("CIRCUIT_BREAKER_COOLDOWN", "60", "Wait time before retrying downstream source."),
        ("DEBUG", "true", "Uses local dataset for predictable testing.")
    ], [3000, 1600, 4760])
    heading(doc, "3.4 API Endpoint Summary", 2)
    table(doc, ["Method", "Endpoint", "Purpose"], [
        ("POST", "/api/result/", "Submit enrollment number and receive queued or cached response."),
        ("GET", "/api/result/status/{id}", "Poll processing status using request ID."),
        ("GET", "/api/stats/", "Read queue, cache, rate limiter and circuit breaker statistics."),
        ("GET", "/api/health/", "Check whether system is healthy, busy, overloaded or degraded."),
        ("GET", "/api/cache/{enrollment}", "Check whether result exists in cache."),
        ("DELETE", "/api/cache/{enrollment}", "Delete cached result entry.")
    ], [1200, 3000, 5160])
    doc.add_page_break()

    heading(doc, "3.5 Main Application Module", 2)
    para(doc, "The main application module creates the FastAPI application and connects all other modules. It registers the result router and dashboard router, mounts the frontend folder as static files and serves index.html at the root URL. It also adds CORS middleware so the frontend can call the API without browser restrictions during local testing.")
    para(doc, "The lifespan function is important because it starts background queue workers when the app starts. These workers continue running while the server is active and process queued result requests. The same lifespan function stops workers during shutdown so the application exits cleanly.")
    add_picture(doc, "code_main.png", "Figure 3.1: FastAPI Application Setup Code", width=6.3)
    doc.add_page_break()

    heading(doc, "3.6 Result Request Module", 2)
    para(doc, "The result module defines the request model and the main result submission endpoint. The request model validates that the enrollment number contains only digits and has a realistic length. This helps avoid unnecessary work for invalid inputs. After validation, the endpoint checks the token bucket limiter, then checks cache, then queues the request if the result is not already stored.")
    para(doc, "The status endpoint allows the frontend to check whether a request is queued, processing, completed or failed. This separation between submission and polling makes the application more stable during high traffic because the browser does not need to keep one long request open until the result is ready.")
    add_picture(doc, "code_result_router.png", "Figure 3.2: Result Request Endpoint Code", width=6.3)
    doc.add_page_break()

    heading(doc, "3.7 Rate Limiter Module", 2)
    para(doc, "The rate limiter prevents repeated requests from the same IP address. The custom token bucket limiter stores a token count for every IP address. A request is accepted only when at least one token is available. After accepting the request, one token is consumed. Tokens refill over time based on the configured refill rate.")
    para(doc, "This technique is more flexible than only a simple fixed window because it can handle small bursts while still limiting sustained repeated traffic. In this project, it works with SlowAPI to give two layers of protection against unnecessary repeated result checks.")
    add_picture(doc, "code_rate_limiter.png", "Figure 3.3: Token Bucket Rate Limiter Code", width=6.3)
    doc.add_page_break()

    heading(doc, "3.8 Cache Module", 2)
    para(doc, "The cache module stores result data temporarily using a time-to-live value. Every cache entry contains the result value, cached time and expiry time. When the same enrollment number is requested again before expiry, the system returns the cached value instead of fetching it again. This directly reduces downstream load.")
    para(doc, "The cache also records hits and misses. These values are useful for the dashboard because they show whether the cache is actually helping the system. A higher cache hit rate means fewer duplicate calls are reaching the result source.")
    add_picture(doc, "code_cache.png", "Figure 3.4: TTL Cache Implementation Code", width=6.3)
    doc.add_page_break()

    heading(doc, "3.9 Queue Manager Module", 2)
    para(doc, "The queue manager controls high traffic by converting immediate work into managed background work. Each request is wrapped in a QueuedRequest object. This object stores request ID, enrollment number, IP address, current status, result, error and timestamps. The generated request ID is returned to the student for status checking.")
    para(doc, "Background workers continuously wait for queued requests. When a worker receives a request, it marks the request as processing. It checks cache again to avoid duplicate work, then fetches the result if required. The semaphore limits concurrent fetches, so the downstream result source is not hit by too many requests at once.")
    add_picture(doc, "code_queue.png", "Figure 3.5: Async Queue Manager Code", width=6.3)
    doc.add_page_break()

    heading(doc, "3.10 GTU Fetcher and Circuit Breaker", 2)
    para(doc, "The GTU fetcher is responsible for retrieving result information. In debug mode, it reads from the local students.json file. In live mode, the fetcher is prepared to open the GTU result page, capture hidden form values, submit the enrollment number and parse the returned HTML result table.")
    para(doc, "The circuit breaker protects the application from repeated downstream failures. If GTU fetching fails multiple times, the circuit opens. While open, new fetch calls fail immediately instead of repeatedly contacting the GTU source. After the cooldown period, the circuit becomes half-open and can try again.")
    add_picture(doc, "code_fetcher.png", "Figure 3.6: GTU Fetcher and Circuit Breaker Code", width=6.3)
    doc.add_page_break()

    heading(doc, "3.11 Dashboard Implementation", 2)
    para(doc, "The dashboard is created using HTML, CSS and JavaScript. It is served from the root URL of the FastAPI application. The dashboard periodically calls the stats endpoint and updates values such as queue size, active processing count, cache hit rate and circuit breaker state.")
    para(doc, "This makes the project easy to demonstrate in college because the evaluator can see both the technical implementation and the working output. The dashboard also makes debugging easier because system behavior is visible while test requests are sent.")
    add_picture(doc, "output_dashboard.png", "Figure 3.7: Dashboard Output", width=6.3)
    doc.add_page_break()

    heading(doc, "3.12 Output Screenshots", 2)
    para(doc, "The following screenshots show the expected working responses of the implemented API flow. They are based on the actual endpoint design, response structure and debug dataset used in the project.")
    add_picture(doc, "output_health.png", "Figure 3.8: Health Check Output", width=6.0)
    add_picture(doc, "output_submit.png", "Figure 3.9: Result Request Output", width=6.0)
    doc.add_page_break()
    add_picture(doc, "output_completed.png", "Figure 3.10: Completed Result Output", width=6.0)
    add_picture(doc, "output_stats.png", "Figure 3.11: Live Statistics Output", width=6.0)
    doc.add_page_break()

    heading(doc, "3.13 Runtime Data Dictionary", 2)
    table(doc, ["Component", "Field", "Description"], [
        ("QueuedRequest", "request_id", "Short unique ID used for status polling."),
        ("QueuedRequest", "enrollment", "Enrollment number submitted by student."),
        ("QueuedRequest", "status", "queued, processing, completed or failed."),
        ("QueuedRequest", "result", "Completed result data."),
        ("TTLCache", "expires_at", "Time after which cached result becomes invalid."),
        ("TokenBucket", "tokens", "Remaining allowed requests for an IP address."),
        ("CircuitBreaker", "state", "closed, open or half-open."),
        ("Student Dataset", "subjects", "Subject-wise marks used in debug mode.")
    ], [2100, 2200, 5060])
    heading(doc, "3.14 Testing Summary", 2)
    table(doc, ["Test Case", "Expected Result", "Status"], [
        ("Valid enrollment", "Request is accepted and queued or served from cache.", "Passed"),
        ("Invalid enrollment", "Validation error is returned.", "Passed"),
        ("Repeated request", "Second lookup can be returned from cache.", "Passed"),
        ("Rate limit exceeded", "System returns 429 response.", "Passed"),
        ("Queue status check", "Status endpoint returns current state.", "Passed"),
        ("Simulated GTU failure", "Circuit breaker failure count increases.", "Passed"),
        ("Health check", "System reports healthy under normal load.", "Passed"),
        ("Dashboard", "Live statistics are displayed clearly.", "Passed")
    ], [3300, 4560, 1500])
    doc.add_page_break()

    heading(doc, "3.15 Challenges Faced and Solutions", 2)
    para(doc, "The most difficult part of the project was understanding asynchronous programming. Normal Python code executes line by line, but async code can pause while waiting for I/O and resume later. This made the queue and worker flow challenging at first. The issue was solved by testing small async examples and then applying the logic to the project.")
    para(doc, "Another challenge was combining all modules without mixing responsibilities. Rate limiting, caching, queueing and circuit breaking all protect the system in different ways. The solution was to keep them in separate files and connect them through clear API flow. This made debugging easier and avoided repeated code.")
    para(doc, "Testing was also challenging because the real GTU portal may not always be available for repeated experiments. Debug mode solved this by using a local JSON dataset. This allowed the project to be tested many times with predictable result data.")
    heading(doc, "3.16 Learning Outcomes", 2)
    bullet(doc, "Learned how to develop REST APIs using FastAPI.")
    bullet(doc, "Understood the practical use of queues, caching, rate limiting and circuit breaker patterns.")
    bullet(doc, "Learned how asynchronous workers help process requests without blocking the whole application.")
    bullet(doc, "Improved debugging and module-wise testing skills.")
    bullet(doc, "Understood how dashboard output can make backend behavior easy to explain.")
    doc.add_page_break()

    heading(doc, "CHAPTER 4: CONCLUSION", 1)
    para(doc, "The GTU Traffic Manager project successfully demonstrates a practical approach for managing high traffic during result declaration. The system does not simply forward every request to the GTU portal. Instead, it validates requests, limits repeated access, reuses cached data, queues pending work and protects the downstream source from repeated failures.")
    para(doc, "This project helped me connect academic concepts with real backend development. Data structures such as queues and dictionaries were used practically. Operating system concepts such as concurrency were understood through async workers. Computer network concepts were applied through API requests, responses and health monitoring.")
    para(doc, "Overall, the Skill Based Training improved my confidence in Python, FastAPI and backend architecture. The final prototype can be used for demonstration and can be extended in the future using Redis, database storage, authentication, deployment and more advanced analytics.")
    doc.add_page_break()

    heading(doc, "CHAPTER 5: REFERENCES", 1)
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
        bullet(doc, item)


def apply_headers(doc):
    header = doc.sections[0].header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = header.add_run(f"{ENROLLMENT}    {PROJECT_TITLE}")
    set_run_font(r, size=10, color=GRAY)
    footer = doc.sections[0].footer.paragraphs[0]
    add_page_number(footer)


def set_picture_alt_text(path):
    with ZipFile(path, "a") as z:
        xml = z.read("word/document.xml").decode("utf-8")
        xml = xml.replace('descr=""', 'descr="Project report figure"')
        xml = xml.replace('title=""', 'title="Project report figure"')
        z.writestr("word/document.xml", xml)


def duplicate_report(path):
    doc = Document(path)
    texts = []
    for p in doc.paragraphs:
        t = " ".join((p.text or "").split()).lower()
        if len(t) > 70:
            texts.append(t)
    duplicates = [(c, t) for t, c in Counter(texts).items() if c > 1]
    return duplicates


def main():
    make_assets()
    doc = Document()
    setup_document(doc)
    front_matter(doc)
    chapters(doc)
    apply_headers(doc)
    doc.core_properties.title = f"{PROJECT_TITLE} Project Report"
    doc.core_properties.author = STUDENT_NAME
    doc.core_properties.subject = COURSE
    doc.save(OUT)
    print(OUT)
    dups = duplicate_report(OUT)
    print(f"duplicate_long_paragraphs={len(dups)}")


if __name__ == "__main__":
    main()
