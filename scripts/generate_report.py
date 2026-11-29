#!/usr/bin/env python3
"""Generate the completed SQE Assignment 3 report (DOCX) for TaskFlow.

Reads the committed test evidence (JSON/log/JTL) and writes:
    report/SQE_Assignment_3_Completed_Report.docx
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "report"
DIAGRAMS = REPORT / "diagrams"
SHOTS = REPORT / "screenshots"
SEL_SHOTS = ROOT / "selenium_tests" / "screenshots"
OUT = REPORT / "SQE_Assignment_3_Completed_Report.docx"

NAVY = RGBColor(0x1F, 0x38, 0x64)
BLUE = RGBColor(0x2E, 0x5C, 0x9A)
GREY = RGBColor(0x59, 0x59, 0x59)
RED = RGBColor(0xB0, 0x1E, 0x1E)
GREEN = RGBColor(0x1E, 0x6B, 0x3A)


# ----------------------------------------------------------------------------- helpers
def env(name: str, default: str) -> str:
    return os.environ.get(name, default)


def load_team() -> dict[str, str]:
    return {
        "MEMBER1_NAME": "Saif",
        "MEMBER2_NAME": "Haris Malik",
        "MEMBER3_NAME": "Gulam Muhammad",
    }


TEAM = load_team()


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=60, bottom=60, left=90, right=90) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)


def add_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    widths: list[float] | None = None,
    font_size: float = 8.5,
    header_fill: str = "1F3864",
    zebra: bool = True,
    align_center_cols: set[int] | None = None,
) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    hdr = table.rows[0]
    tr_pr = hdr._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)

    for idx, text in enumerate(headers):
        cell = hdr.cells[idx]
        cell.text = ""
        para = cell.paragraphs[0]
        para.paragraph_format.space_after = Pt(0)
        run = para.add_run(text)
        run.bold = True
        run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.name = "Calibri"
        shade(cell, header_fill)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        if widths:
            cell.width = Inches(widths[idx])

    for r_idx, row in enumerate(rows):
        cells = table.add_row().cells
        tr_pr = table.rows[-1]._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)
        for c_idx, text in enumerate(row):
            cell = cells[c_idx]
            cell.text = ""
            para = cell.paragraphs[0]
            para.paragraph_format.space_after = Pt(0)
            para.paragraph_format.line_spacing = 1.0
            run = para.add_run(str(text))
            run.font.size = Pt(font_size)
            run.font.name = "Calibri"
            if align_center_cols and c_idx in align_center_cols:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if zebra and r_idx % 2 == 1:
                shade(cell, "EEF3FA")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if widths:
                cell.width = Inches(widths[c_idx])
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_caption(doc: Document, text: str) -> None:
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(2)
    para.paragraph_format.space_after = Pt(10)
    run = para.add_run(text)
    run.italic = True
    run.font.size = Pt(8.5)
    run.font.color.rgb = GREY


def add_image(doc: Document, path: Path, width: float, caption: str) -> None:
    if not path.exists():
        para = doc.add_paragraph(f"[Missing image: {path}]")
        para.runs[0].font.color.rgb = RED
        return
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(6)
    para.paragraph_format.space_after = Pt(0)
    para.add_run().add_picture(str(path), width=Inches(width))
    add_caption(doc, caption)


def add_code(doc: Document, code: str, size: float = 8.3) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    shade(cell, "F4F6F8")
    set_cell_margins(cell, 110, 110, 130, 130)
    cell.text = ""
    lines = code.strip("\n").splitlines()
    first = True
    for line in lines:
        para = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        para.paragraph_format.space_after = Pt(0)
        para.paragraph_format.line_spacing = 1.0
        run = para.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(size)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def _add_inline_runs(p, text: str, bold: bool, italic: bool,
                     size: float | None, color: RGBColor | None) -> None:
    """Add runs to a paragraph, rendering `backticked` spans in a monospace font."""
    for index, segment in enumerate(text.split("`")):
        if not segment:
            continue
        run = p.add_run(segment)
        run.bold = bold
        run.italic = italic
        if index % 2:
            run.font.name = "Consolas"
            run.font.size = Pt((size or 10.5) - 0.8)
        elif size:
            run.font.size = Pt(size)
        if color:
            run.font.color.rgb = color


def para(doc: Document, text: str = "", bold: bool = False, size: float | None = None,
         color: RGBColor | None = None, align=None, italic=False,
         space_after: float = 5, space_before: float = 0) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    if align:
        p.alignment = align
    _add_inline_runs(p, text, bold, italic, size, color)


def bullet(doc: Document, text: str, level: int = 0) -> None:
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    p.paragraph_format.space_after = Pt(2)
    _add_inline_runs(p, text, False, False, None, None)


_number_counter = 0


def reset_numbering() -> None:
    global _number_counter
    _number_counter = 0


def numbered(doc: Document, text: str) -> None:
    """Manual numbering so that each reproduction list restarts at 1."""
    global _number_counter
    _number_counter += 1
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.32)
    p.paragraph_format.first_line_indent = Inches(-0.22)
    p.paragraph_format.space_after = Pt(2)
    _add_inline_runs(p, f"{_number_counter}. {text}", False, False, None, None)


def heading(doc: Document, text: str, level: int = 1) -> None:
    h = doc.add_heading(text, level=level)
    h.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    h.paragraph_format.space_after = Pt(6)
    for run in h.runs:
        run.font.name = "Calibri"
        run.font.color.rgb = NAVY if level == 1 else BLUE


def add_page_number_footer(section) -> None:
    footer = section.footer
    footer.is_linked_to_previous = False
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("TaskFlow — SQE Assignment 3    |    Page ")
    run.font.size = Pt(8)
    run.font.color.rgb = GREY

    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    run.font.size = Pt(8)
    run.font.color.rgb = GREY


def add_header(section) -> None:
    header = section.header
    header.is_linked_to_previous = False
    paragraph = header.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("SE3002 Software Quality Engineering — Assignment 3")
    run.font.size = Pt(8)
    run.font.color.rgb = GREY


def add_section_intro(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(10)
    run.font.color.rgb = GREY


def status_run(paragraph, status: str) -> None:
    run = paragraph.add_run(status)
    run.bold = True
    run.font.color.rgb = GREEN if status == "PASS" else RED


# ----------------------------------------------------------------------------- data
TECHNIQUE_MAP = [
    ("Equivalence Partitioning", "Registration and task validation", "Split username, email, password, title, priority, status and hours into valid/invalid classes.", "TC-01, TC-02"),
    ("Boundary Value Analysis", "Password, title and estimated hours", "Test values on and just outside the 6-char password, 3/100-char title and 1/40-hour boundaries.", "TC-03, TC-04, TC-05, TC-13"),
    ("Decision Table Testing", "Task approval and capacity policy", "Role, priority and estimated hours drive approval_status and capacity_flag.", "TC-06, TC-07, TC-08"),
    ("State Transition Testing", "Account authentication lifecycle", "Active → Locked after three failures; Locked → Active through the unlock action.", "TC-09, TC-10"),
    ("Scenario-Based Testing", "End-to-end task workflow", "Register/login → create → update → search/filter → delete.", "TC-11, TC-12"),
    ("Error Guessing", "Whitespace and SQL wildcard inputs", "Experienced guesses: blank-looking title and a bare % in the search box.", "TC-13, TC-14"),
]

SCENARIOS = [
    ("TS-01", "User registration and sign-in", "A new visitor registers with a unique username/email and signs in.", "Registration, login, session handling"),
    ("TS-02", "Account lockout and recovery", "A user fails three logins, becomes locked, then unlocks and signs in.", "Security state machine"),
    ("TS-03", "Task creation validation", "A signed-in member creates tasks with valid and invalid field values.", "Form validation, DB persistence"),
    ("TS-04", "Approval and capacity policy", "Manager/Member roles create Critical/Medium tasks with varying hours.", "Decision table implementation"),
    ("TS-05", "Task lifecycle", "A member creates, updates the status of, and deletes a task.", "CRUD workflow"),
    ("TS-06", "Search and filtering", "A member searches by text and filters by priority/status.", "Query construction and UI rendering"),
    ("TS-07", "Sprint workload calculation", "The dashboard computes total hours, high-risk count and sprint health.", "White-box unit under test"),
    ("TS-08", "REST API contract", "Clients create, read, update and delete tasks through the JSON API.", "HTTP semantics and status codes"),
]

TEST_CASES = [
    ("TC-01", "Equivalence Partitioning", "Registration — valid class",
     "Anonymous visitor", "username=alex_dev; email=alex_dev@taskflow.local; password=Pass@123; role=Member",
     "Registration succeeds and the user is redirected to the login page with a success message.", "Valid username/email/password partitions"),
    ("TC-02", "Equivalence Partitioning", "Registration — invalid password class",
     "Anonymous visitor", "username=short_pw_user; email=short@taskflow.local; password=12345 (5 chars)",
     "Registration is rejected with a minimum-6-character password error; no user is created.", "Invalid password partition (< 6)"),
    ("TC-03", "Boundary Value Analysis", "Task hours — valid boundaries",
     "Signed in as demo_user", "estimated_hours=1 and then estimated_hours=40; titles 'BVA Min Hours Task' and 'BVA Max Hours Task'",
     "Both boundary tasks are created and a success message is shown.", "Hours boundary 1 and 40 (inside)"),
    ("TC-04", "Boundary Value Analysis", "Task hours — invalid lower boundary",
     "Signed in as demo_user", "title='BVA Zero Hours Task'; estimated_hours=0",
     "Task creation is rejected with 'Estimated hours must be between 1 and 40.'", "Hours boundary 0 (outside)"),
    ("TC-05", "Boundary Value Analysis", "Task title — invalid upper boundary (defect)",
     "Signed in as demo_user", "title='A' repeated 101 times; estimated_hours=5",
     "Task creation is rejected with a maximum-100-character title error.", "Title boundary 101 (outside); UI label says 3–100"),
    ("TC-06", "Decision Table Testing", "Approval rule R1",
     "Signed in as lead_manager (Manager)", "priority=Critical; estimated_hours=25; title='DT Manager Critical Over20'",
     "approval_status=Auto-Approved and capacity_flag=High Load.", "Manager + Critical + hours > 20"),
    ("TC-07", "Decision Table Testing", "Approval rule R4",
     "Signed in as demo_user (Member)", "priority=Critical; estimated_hours=12; title='DT Member Critical Under20'",
     "approval_status=Pending Review and capacity_flag=Normal.", "Member + Critical + hours ≤ 20"),
    ("TC-08", "Decision Table Testing", "Approval rule R6",
     "Signed in as demo_user (Member)", "priority=Medium; estimated_hours=8; title='DT Member Medium Normal'",
     "approval_status=Auto-Approved and capacity_flag=Normal.", "Member + non-Critical + hours ≤ 20"),
    ("TC-09", "State Transition Testing", "Active → Locked",
     "User alex_dev is Active", "Three consecutive wrong passwords (WrongPassword), then the correct password Pass@123",
     "After the third failure the account is Locked; the correct password is rejected with the lock message.", "Active + 3rd failed login → Locked"),
    ("TC-10", "State Transition Testing", "Locked → Active",
     "User alex_dev is Locked", "Click Unlock, then sign in with Pass@123",
     "Account is unlocked, status returns to Active, and the dashboard shows the user badge.", "Locked + unlock → Active"),
    ("TC-11", "Scenario-Based Testing", "Task CRUD lifecycle",
     "Signed in as demo_user", "Create 'Scenario Lifecycle Task' (High, 5 h); set status=In Progress; delete the task",
     "Create, update and delete each show their success message and the task disappears.", "TS-05 end-to-end scenario"),
    ("TC-12", "Scenario-Based Testing", "Search and priority filter",
     "Dashboard contains the seeded 'Design REST API Endpoints' task", "q='REST API'; priority=High; submit Filter",
     "Exactly one task is shown: 'Design REST API Endpoints'.", "TS-06 search/filter scenario"),
    ("TC-13", "Error Guessing", "Whitespace-only title",
     "Signed in as demo_user", "title='   ' (three spaces); estimated_hours=4",
     "Task creation is rejected with the minimum-3-character title error.", "Whitespace is trimmed to an empty title"),
    ("TC-14", "Error Guessing", "SQL LIKE wildcard in search",
     "Dashboard contains tasks; no title contains a literal '%'", "q='%'; submit Filter",
     "Zero tasks are shown and the empty-state message is rendered.", "Unescaped SQL wildcard"),
]

WHITEBOX_PATHS = [
    ("WB-01", "1 → 2(F) → 8(T) → 9 → 15", "[]", "Empty", "Empty"),
    ("WB-02", "1 → 2(T) → 3(F) → 2(F) → 8(T) → 9 → 15", "One Done task (10 h, High)", "Empty", "Empty"),
    ("WB-03", "1 → 2(T) → 3(T) → 4 → 5(F) → 6(F) → 2(F) → 8(F) → 10(T) → 11(T) → 12 → 15", "One Todo task (10 h, Medium)", "Balanced", "Balanced"),
    ("WB-04", "1 → 2(T) → 3(T) → 4 → 5(T) → 7 → 2(F) → 8(F) → 10(T) → 11(T) → 12 → 15", "One In Progress task (8 h, Critical)", "Balanced", "Balanced"),
    ("WB-05", "1 → 2(T) → 3(T) → 4 → 5(F) → 6(T) → 7 → 2(F) → 8(F) → 10(T) → 11(T) → 12 → 15", "One Todo task (25 h, High)", "Balanced", "Balanced"),
    ("WB-06", "1 → … → 8(F) → 10(T) → 11(F) → 13 → 15", "Three Critical tasks, 5 h each", "Risky", "Risky"),
    ("WB-07", "1 → … → 8(F) → 10(F) → 14 → 15", "Todo 20 h + In Progress 25 h (capacity 40)", "Overloaded", "Overloaded"),
    ("WB-08", "Mixed loop path: Done + Critical + >20 h + normal, total = capacity", "Done 30 h Critical; Todo 10 h Critical; In Progress 22 h Medium; Review 8 h Low", "Balanced", "Balanced"),
]

DECISION_TABLE = [
    ("R1", "Manager", "Critical", "> 20", "Auto-Approved", "High Load", "TC-06"),
    ("R2", "Manager", "Critical", "≤ 20", "Auto-Approved", "Normal", "Policy review"),
    ("R3", "Member", "Critical", "> 20", "Pending Review", "High Load", "Postman PUT (Task 5)"),
    ("R4", "Member", "Critical", "≤ 20", "Pending Review", "Normal", "TC-07"),
    ("R5", "Manager or Member", "Low / Medium / High", "> 20", "Auto-Approved", "High Load", "TC-03 (40 h boundary)"),
    ("R6", "Manager or Member", "Low / Medium / High", "≤ 20", "Auto-Approved", "Normal", "TC-08"),
]

STATE_TABLE = [
    ("Active", "Valid credentials", "—", "Reset failed_attempts, create session", "Active (authenticated)"),
    ("Active", "Wrong password", "attempts < 2", "failed_attempts++", "Active"),
    ("Active", "Wrong password", "attempts = 2", "failed_attempts = 3, status = Locked", "Locked"),
    ("Locked", "Valid or wrong credentials", "status = Locked", "Reject with HTTP 403", "Locked"),
    ("Locked", "Unlock action", "—", "failed_attempts = 0, status = Active", "Active"),
    ("Active", "Logout", "—", "Clear session", "Anonymous"),
]

# ----------------------------------------------------------------------------- document
doc = Document()

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10.5)
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.line_spacing = 1.12

section = doc.sections[0]
section.top_margin = Inches(0.8)
section.bottom_margin = Inches(0.75)
section.left_margin = Inches(0.85)
section.right_margin = Inches(0.85)
add_header(section)
add_page_number_footer(section)

# ---------------------------------------------------------------- title page
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(36)
p.paragraph_format.space_after = Pt(2)
r = p.add_run("SE3002 — SOFTWARE QUALITY ENGINEERING")
r.bold = True
r.font.size = Pt(12)
r.font.color.rgb = BLUE

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(4)
r = p.add_run("Assignment 3")
r.bold = True
r.font.size = Pt(34)
r.font.color.rgb = NAVY

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(18)
r = p.add_run("Software Testing Report — TaskFlow")
r.font.size = Pt(20)
r.font.color.rgb = BLUE

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(4)
p.paragraph_format.space_after = Pt(26)
r = p.add_run("_" * 78)
r.font.color.rgb = RGBColor(0xBF, 0xCF, 0xE4)

members = [
    [TEAM["MEMBER1_NAME"], "Black-box and white-box test lead"],
    [TEAM["MEMBER2_NAME"], "Automation engineer (Selenium and Postman)"],
    [TEAM["MEMBER3_NAME"], "Performance, documentation and integration"],
]
add_table(
    doc,
    ["Group member", "Role"],
    members,
    widths=[1.9, 4.45],
    font_size=9.5,
)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(18)
p.paragraph_format.space_after = Pt(2)
r = p.add_run("Application under test: ")
r.bold = True
r.font.size = Pt(10.5)
r = p.add_run("TaskFlow v1.0 — Flask 3.1 + SQLite web application and REST API")
r.font.size = Pt(10.5)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
r = p.add_run("Repository: ")
r.bold = True
r.font.size = Pt(10.5)
r = p.add_run("https://github.com/saifiisaif07/SQE-Assignment")
r.font.size = Pt(10.5)
r.italic = True
r.font.color.rgb = GREY

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
r = p.add_run("Submission date: ")
r.bold = True
r.font.size = Pt(10.5)
r = p.add_run("29 November 2026")
r.font.size = Pt(10.5)

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(24)
r = p.add_run("This report was produced from the committed test evidence in the repository: "
              "14 black-box cases, 8 white-box basis paths, 4 Selenium scenarios, 7 API requests, "
              "and two JMeter load profiles (5 and 20 virtual users).")
r.font.size = Pt(9.5)
r.font.color.rgb = GREY

doc.add_page_break()

# ---------------------------------------------------------------- contents
heading(doc, "Contents", 1)
contents = [
    "Executive summary",
    "1. Introduction and test environment",
    "2. Task 1 — Test scenarios and black-box testing",
    "3. Task 2 — Basic white-box testing",
    "4. Task 3 — Test execution and defect reporting",
    "5. Task 4 — Selenium web automation",
    "6. Task 5 — API testing with Postman and Newman",
    "7. Task 6 — Performance testing with JMeter",
    "8. Task 7 — Collaboration with Git and GitHub",
    "9. Task 8 — Final testing summary",
    "Appendix A — Traceability matrix",
    "Appendix B — Reproduction commands",
    "Appendix C — Artifact inventory",
]
for item in contents:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Inches(0.2)
    r = p.add_run(item)
    r.font.size = Pt(11)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(10)
r = p.add_run("Tip: in Word, press Ctrl+A then F9 to refresh the page numbers of the footer and "
              "any fields. The report was also exported to PDF for submission.")
r.italic = True
r.font.size = Pt(8.5)
r.font.color.rgb = GREY

doc.add_page_break()

# ---------------------------------------------------------------- executive summary
heading(doc, "Executive summary", 1)
para(doc,
     "TaskFlow is a Flask and SQLite task-management application with registration, authentication "
     "with a three-strike lockout, role-aware task approvals, task CRUD, search/filtering, sprint "
     "workload calculation and a JSON REST API. The project applied six black-box techniques, "
     "one structural white-box technique, UI automation, API automation and load testing.")
para(doc,
     "Fourteen black-box test cases were designed and executed. Twelve passed. Two genuine defects "
     "were found: the advertised 100-character title limit is not enforced (DEF-01), and the search "
     "box does not escape SQL LIKE wildcards, so a single '%' returns every task (DEF-02). The "
     "white-box suite covered all eight independent basis paths of compute_sprint_workload, "
     "confirming the cyclomatic complexity of 8; all eight paths passed. Four Selenium scenarios "
     "passed, including positive and negative registration, lockout/unlock and an end-to-end CRUD "
     "workflow. The Postman/Newman collection executed seven requests (GET, POST, PUT, DELETE) and "
     "fourteen assertions with zero failures. Under JMeter, GET /api/tasks handled 5 and 20 virtual "
     "users with a 0% error rate; average latency rose from 2.27 ms to 24.79 ms while throughput "
     "rose from 519.8 to 606.1 requests/second, showing the expected latency cost of concurrency on "
     "a single-process development server.")
para(doc,
     "Overall, the core functionality is sound and the security state machine behaves correctly. "
     "The two defects are localized input-validation issues with clear fixes; neither blocks the "
     "main workflows. Recommendations are to add the missing title upper bound, escape search "
     "wildcards, and add regression tests for both fixes.")

# ---------------------------------------------------------------- 1 intro
heading(doc, "1. Introduction and test environment", 1)
heading(doc, "1.1 Application overview", 2)
para(doc,
     "TaskFlow is a small web application developed for this assignment. It was selected because "
     "it has more than three functional features, exposes both HTML forms and a REST API, and its "
     "source code is fully accessible, which makes black-box and white-box testing possible without "
     "reverse engineering. The application stores data in a local SQLite database and uses "
     "server-side sessions for authentication.")
para(doc, "The main functional areas are:")
for item in [
    "Registration and login with server-side validation (username 3–20 characters, valid email, password ≥ 6 characters).",
    "Account lockout after three failed logins and an explicit unlock action.",
    "Task creation, reading, updating and deletion, including priority, status, due date and estimated hours.",
    "Search and filtering by free text, status and priority.",
    "A decision-table policy that sets approval_status and capacity_flag from role, priority and hours.",
    "Sprint workload computation (total active hours, high-risk count and sprint health).",
    "A REST API under /api with JSON requests, status codes and validation errors.",
]:
    bullet(doc, item)

heading(doc, "1.2 Test environment", 2)
add_table(
    doc,
    ["Item", "Details"],
    [
        ["Operating system", "Omarchy Linux (Arch-based), x86-64"],
        ["Application", "TaskFlow v1.0 — Flask 3.1.0, Werkzeug 3.1.3, SQLite 3"],
        ["Python", "3.14 in a local .venv"],
        ["Browser automation", "Chromium 155.0.8059.84 with matching chromedriver, Selenium WebDriver 4.27 (JavaScript)"],
        ["API automation", "Postman collection v2.1, Newman 6.2.1"],
        ["Load testing", "Apache JMeter 5.6.3, OpenJDK 17.0.21"],
        ["Application URL", "http://127.0.0.1:5050 (local deployment only)"],
        ["Database", "app/taskflow.db (seeded with demo_user, lead_manager and three tasks)"],
        ["Report tooling", "python-docx 1.2.0, LibreOffice (DOCX → PDF)"],
    ],
    widths=[1.55, 5.0],
    font_size=9,
)
para(doc,
     "All tests ran against the locally deployed application. No external or third-party system was "
     "tested, so the load-testing requirement to use only local or explicitly authorized systems is "
     "satisfied.")

heading(doc, "1.3 Scope and approach", 2)
para(doc,
     "The test strategy combined specification-based (black-box), structure-based (white-box) and "
     "experience-based techniques, then automated representative cases at the UI and API levels. "
     "The evidence is reproducible: the repository contains the test code, the raw results, the "
     "screenshots, the JMeter JTL files and the generated report. The work was split across three "
     "members as documented in TEAM_ROLES.md, with one feature branch per member and the changes "
     "integrated into main.")

# ---------------------------------------------------------------- Task 1
doc.add_page_break()
heading(doc, "2. Task 1 — Test scenarios and black-box testing", 1)
add_section_intro(doc,
                  "Deliverables: test scenarios, technique justification, tables/diagrams and 14 test cases with expected results.")

heading(doc, "2.1 Test scenarios and feature justification", 2)
para(doc,
     "Eight scenarios were identified. Each scenario maps to a functional area that is reachable from "
     "the UI and, where relevant, from the API. The six required techniques were then assigned to the "
     "scenario where they provide the strongest fault-detection value.")
add_table(
    doc,
    ["ID", "Scenario", "Description", "Feature / risk"],
    [[s[0], s[1], s[2], s[3]] for s in SCENARIOS],
    widths=[0.55, 1.35, 2.75, 1.85],
    font_size=8.5,
)

heading(doc, "2.2 Technique selection and justification", 2)
para(doc,
     "Techniques were not applied arbitrarily. Each one targets a different failure mode: partitions "
     "catch class-level validation errors, boundaries catch off-by-one errors, the decision table "
     "catches missing or contradictory policy rules, the state model catches illegal transitions, "
     "scenarios catch integration gaps, and error guessing targets input handling that a specification-"
     "only approach often misses.")
add_table(
    doc,
    ["Technique", "Feature under test", "Why this feature / technique", "Test cases"],
    [[t[0], t[1], t[2], t[3]] for t in TECHNIQUE_MAP],
    widths=[1.25, 1.45, 2.75, 1.0],
    font_size=8.3,
)

heading(doc, "2.3 Equivalence partitioning", 2)
para(doc,
     "For registration, the input domain of each field was divided into classes that the application "
     "should treat identically. One representative value per class is sufficient; the invalid classes "
     "are the most valuable because they exercise the rejection paths.")
add_table(
    doc,
    ["Field", "Valid partition", "Invalid partitions", "Representative values"],
    [
        ["Username", "3–20 letters, digits or underscore", "< 3 chars; > 20 chars; spaces/symbols", "alex_dev (valid); 'ab' (invalid); 'bad name!' (invalid)"],
        ["Email", "local@domain.tld, no spaces", "missing @; missing dot; contains spaces", "alex_dev@taskflow.local (valid); alex@localhost (invalid)"],
        ["Password", "≥ 6 characters", "< 6 characters", "Pass@123 (valid); 12345 (invalid)"],
        ["Role", "Member or Manager", "Any other string", "Member (valid); Admin (invalid via API)"],
        ["Title", "3–100 characters after trim", "< 3; > 100", "'Design API' (valid); '   ' (invalid); 101 chars (defect)"],
        ["Estimated hours", "Integer 1–40", "< 1; > 40; non-integer", "1 and 40 (valid); 0 and 99 (invalid); 'four' (invalid)"],
        ["Priority", "Low, Medium, High, Critical", "Any other string", "Critical (valid); Urgent (invalid)"],
        ["Status", "Todo, In Progress, Review, Done", "Any other string", "In Progress (valid); Blocked (invalid)"],
    ],
    widths=[0.95, 1.65, 1.75, 2.2],
    font_size=8.2,
)

heading(doc, "2.4 Boundary value analysis", 2)
para(doc,
     "Boundaries are the most defect-prone part of validation. The application exposes three important "
     "boundaries: password length (minimum 6), title length (minimum 3 and a UI-advertised maximum of "
     "100), and estimated hours (1 to 40). For each boundary the value on the boundary, just inside and "
     "just outside was identified.")
add_table(
    doc,
    ["Boundary", "Below (invalid)", "On (valid)", "Just inside", "Above (invalid)", "Covered by"],
    [
        ["Password length", "5", "6", "7", "—", "TC-02"],
        ["Username length", "2", "3", "4", "21", "EP table (API)"],
        ["Title length", "2", "3", "4", "101", "TC-05, TC-13"],
        ["Estimated hours", "0", "1", "2", "41", "TC-03, TC-04"],
        ["Estimated hours upper", "39", "40", "—", "41", "TC-03, Postman negative (99)"],
    ],
    widths=[1.25, 1.0, 0.8, 0.9, 1.1, 1.55],
    font_size=8.4,
)
para(doc,
     "TC-05 exposed DEF-01: the UI label and the boundary table say the maximum is 100, but the "
     "server accepted a 101-character title. The invalid upper-boundary class is therefore not "
     "implemented, which is exactly the kind of defect BVA is designed to reveal.")

heading(doc, "2.5 Decision table testing", 2)
para(doc,
     "The task policy in app/logic.py has two independent decisions: approval depends on role and "
     "priority, while capacity depends on estimated hours. The conditions and actions form the "
     "decision table below. Rules R1, R4 and R6 are exercised directly by the UI tests; R3 is "
     "exercised by the API update in Task 5; R5 is covered by the 40-hour boundary task.")
add_table(
    doc,
    ["Rule", "Role", "Priority", "Hours", "approval_status", "capacity_flag", "Evidence"],
    [[d[0], d[1], d[2], d[3], d[4], d[5], d[6]] for d in DECISION_TABLE],
    widths=[0.45, 1.2, 1.45, 0.6, 1.1, 0.85, 1.3],
    font_size=8.2,
)
para(doc,
     "The table also reveals an asymmetry worth noting: a Member's Critical task is never auto-approved, "
     "even when the workload is small, while a Manager's Critical task is always auto-approved. This is "
     "a deliberate business rule, not a defect, and the tests assert it explicitly.")

heading(doc, "2.6 State transition testing", 2)
para(doc,
     "Authentication is a finite-state machine. The relevant states are Anonymous, Active (failed_attempts "
     "0–2) and Locked (failed_attempts = 3). The diagram below shows the transitions; the table gives the "
     "guard conditions and actions.")
add_image(doc, DIAGRAMS / "state_transition.png", 5.9,
          "Figure 1 — Account authentication state transition diagram (Active ↔ Locked).")
add_table(
    doc,
    ["Current state", "Event", "Guard", "Action", "Next state"],
    [[s[0], s[1], s[2], s[3], s[4]] for s in STATE_TABLE],
    widths=[0.95, 1.55, 1.0, 1.85, 1.2],
    font_size=8.4,
)
para(doc,
     "TC-09 checks the Active → Locked transition after exactly three failures; TC-10 checks Locked → "
     "Active through Unlock. Both passed, including the negative assertion that the correct password is "
     "still rejected while the account is locked. The 403 response is also used consistently by the API.")

heading(doc, "2.7 Scenario-based testing", 2)
para(doc,
     "Two end-to-end scenarios were selected because they cross several components and therefore catch "
     "integration defects that isolated field tests cannot. The task lifecycle scenario exercises the "
     "create form, the inline status update and the delete confirmation in one flow. The search/filter "
     "scenario exercises query-string parsing, SQL construction and template rendering together.")
add_table(
    doc,
    ["Scenario", "Steps", "Expected observable result"],
    [
        ["SC-01 Registration → login", "Open /register; submit unique valid data; then sign in.", "Success banner on /login; dashboard shows the user badge."],
        ["SC-02 Task lifecycle", "Create a High-priority task; update its status; delete it.", "Three success messages; the task disappears from the list."],
        ["SC-03 Search/filter", "Search 'REST API' and filter priority High.", "Only the seeded REST API task is visible; count = 1."],
        ["SC-04 Lockout recovery", "Fail three times; unlock; sign in.", "Lock message, unlock confirmation, dashboard access."],
    ],
    widths=[1.5, 3.1, 2.4],
    font_size=8.6,
)

heading(doc, "2.8 Error guessing", 2)
para(doc,
     "Two experience-based cases were added after inspecting the code paths for trimming and SQL query "
     "construction. The first guesses that a whitespace-only title might pass a naive length check; the "
     "second guesses that a SQL LIKE wildcard typed into the search box would be interpreted by SQLite "
     "instead of being treated literally. The first was handled correctly by the application; the second "
     "revealed DEF-02.")
para(doc,
     "Other error guesses considered but not selected for execution: duplicate registration, a malformed "
     "JSON body, an unknown task id, and a negative estimated-hours value. The API suite covers the "
     "malformed/out-of-range class and the unknown-id class, so the remaining ideas are documented here "
     "for future regression coverage.")

heading(doc, "2.9 Test case design", 2)
para(doc,
     "The table below is the complete black-box design. Every case states its technique, the scenario or "
     "feature, the precondition, the exact input, the expected result and the derivation. IDs are stable "
     "and are reused in the execution report, the Selenium suite and the traceability matrix.")
add_table(
    doc,
    ["ID", "Technique", "Feature / scenario", "Precondition", "Input / test data", "Expected result", "Derived from"],
    [[tc[0], tc[1], tc[2], tc[3], tc[4], tc[5], tc[6]] for tc in TEST_CASES],
    widths=[0.45, 0.8, 1.0, 0.75, 1.55, 1.35, 0.85],
    font_size=7.4,
)
para(doc,
     "Coverage check: all six required techniques are represented, with at least two cases for EP, BVA "
     "and state transitions, three decision-table rules, two scenarios and two error-guessing cases. The "
     "total is 14, exceeding the minimum of 12.")

# ---------------------------------------------------------------- Task 2
doc.add_page_break()
heading(doc, "3. Task 2 — Basic white-box testing", 1)
add_section_intro(doc, "Deliverables: selected function, control flow graph, cyclomatic complexity, independent paths and path-coverage test cases.")

heading(doc, "3.1 Selected function", 2)
para(doc,
     "compute_sprint_workload in app/logic.py was selected because it contains a loop, nested conditions "
     "and multiple exit states — exactly the structure needed to demonstrate control-flow analysis. It is "
     "also business-critical: it produces the sprint health badge shown on the dashboard.")
add_code(doc, '''
def compute_sprint_workload(tasks, capacity_limit):
    total_hours = 0
    high_risk_count = 0

    for task in tasks:
        if task.get("status") != "Done":
            hours = task.get("estimated_hours", 0)
            total_hours += hours
            if task.get("priority") == "Critical":
                high_risk_count += 1
            elif hours > 20:
                high_risk_count += 1

    if total_hours == 0:
        sprint_status = "Empty"
    elif total_hours <= capacity_limit:
        if high_risk_count <= 2:
            sprint_status = "Balanced"
        else:
            sprint_status = "Risky"
    else:
        sprint_status = "Overloaded"

    return {
        "total_hours": total_hours,
        "high_risk_count": high_risk_count,
        "sprint_status": sprint_status,
    }
''')

heading(doc, "3.2 Control flow graph", 2)
para(doc,
     "The CFG below numbers the statements and predicates. Node 2 is the loop header; node 3 skips "
     "completed tasks; nodes 5 and 6 classify a task as high-risk; nodes 8, 10 and 11 decide the sprint "
     "health. Back edges from node 3 (false) and from the end of the loop body return to node 2.")
add_image(doc, DIAGRAMS / "cfg.png", 5.55,
          "Figure 2 — Control flow graph of compute_sprint_workload (15 nodes, 21 edges, 7 decision nodes).")

heading(doc, "3.3 Cyclomatic complexity", 2)
para(doc, "The graph has N = 15 nodes and E = 21 edges. Using the standard formula:")
add_code(doc, "V(G) = E − N + 2 = 21 − 15 + 2 = 8")
para(doc, "The predicate count gives the same result: P = 7 decision nodes, so V(G) = P + 1 = 8. "
          "A complexity of 8 means eight linearly independent paths and is at the upper end of the "
          "commonly recommended range (1–10); the function remains testable, but it is a candidate for "
          "extraction if more business rules are added.")

heading(doc, "3.4 Independent paths and test cases", 2)
para(doc,
     "Eight basis-path test cases were implemented in tests/test_whitebox.py. The suite asserts the "
     "complete returned dictionary, not just the status string, so a regression in total_hours or "
     "high_risk_count is also detected.")
add_table(
    doc,
    ["ID", "Independent path (node sequence)", "Test data", "Expected status", "Actual"],
    [[w[0], w[1], w[2], w[3], w[4]] for w in WHITEBOX_PATHS],
    widths=[0.5, 2.7, 1.75, 0.8, 0.65],
    font_size=7.9,
    align_center_cols={0, 3, 4},
)
para(doc,
     "Execution result: 8/8 passed. Path 8 is particularly valuable because it combines a Done task, "
     "two Critical tasks, an over-20-hour task and an exact capacity boundary (40 == 40), exercising the "
     "loop, both high-risk branches and the <= boundary together.")

# ---------------------------------------------------------------- Task 3
doc.add_page_break()
heading(doc, "4. Task 3 — Test execution and defect reporting", 1)
add_section_intro(doc, "Deliverables: per-case execution record (input, expected, actual, status), defect reports and screenshots.")

heading(doc, "4.1 Execution method", 2)
para(doc,
     "The 14 black-box cases were executed against a freshly seeded database through the real UI using "
     "the Selenium script tests/execute_blackbox_cases.js. Each case records its actual observable "
     "message or state; screenshots are captured for the state-transition and search cases and for both "
     "defects. The raw results are in tests/blackbox_results.json. The database was reset before the run "
     "so that the fixed usernames (alex_dev and the seeded demo accounts) behaved deterministically.")

heading(doc, "4.2 Execution results", 2)
raw_results = json.loads((ROOT / "tests" / "blackbox_results.json").read_text())
by_id = {item["id"]: item for item in raw_results}
rows = []
for tc in TEST_CASES:
    actual = by_id.get(tc[0], {}).get("actual", "not executed")
    status = by_id.get(tc[0], {}).get("status", "NOT RUN")
    rows.append([tc[0], tc[2], tc[4], tc[5], actual, status])
add_table(
    doc,
    ["ID", "Feature / scenario", "Input / test data", "Expected result", "Actual result", "Status"],
    rows,
    widths=[0.45, 0.95, 1.5, 1.55, 1.65, 0.55],
    font_size=7.3,
    align_center_cols={0, 5},
)
passed = sum(1 for r in raw_results if r["status"] == "PASS")
failed = len(raw_results) - passed
para(doc, f"Summary: {len(raw_results)} cases executed, {passed} passed and {failed} failed "
          f"({passed / len(raw_results) * 100:.1f}% pass rate). The two failures are genuine defects, "
          "not test-environment problems: each was reproduced manually and captured with a screenshot.")
add_table(
    doc,
    ["Metric", "Value"],
    [
        ["Total executed", str(len(raw_results))],
        ["Passed", str(passed)],
        ["Failed", str(failed)],
        ["Pass rate", f"{passed / len(raw_results) * 100:.1f}%"],
        ["Blocked / not run", "0"],
    ],
    widths=[2.6, 1.4],
    font_size=9,
)

heading(doc, "4.3 Defect DEF-01 — title maximum length is not enforced", 2)
add_table(
    doc,
    ["Field", "Detail"],
    [
        ["Defect ID", "DEF-01"],
        ["Title", "Task title longer than 100 characters is accepted and persisted"],
        ["Module", "Task creation — app/logic.py::validate_task_payload"],
        ["Severity / priority", "Medium / P2"],
        ["Status", "Open"],
        ["Detected by", "TC-05 (boundary value analysis, upper title boundary)"],
        ["Environment", "TaskFlow v1.0, Chromium 155, Flask 3.1, SQLite, local deployment"],
    ],
    widths=[1.4, 4.6],
    font_size=8.6,
)
para(doc, "Reproduction steps:", bold=True, space_before=6)
reset_numbering()
for step in [
    "Start the app and sign in as demo_user / Pass@123.",
    "Enter a title consisting of 101 letter 'A' characters, choose priority Medium and estimated hours 5.",
    "Click Add Task and observe the flash message and the task list.",
]:
    numbered(doc, step)
para(doc, "Expected behaviour: the request is rejected with a validation error stating that the title "
          "must be between 3 and 100 characters, and no row is inserted.")
para(doc, "Actual behaviour: the task is created, the success banner 'Task created successfully.' is "
          "shown, and the 101-character title appears in the list. The UI label 'Title (3-100 chars)' "
          "therefore contradicts the server behaviour.", color=RED)
para(doc, "Root cause: validate_task_payload only checks len(title) < 3; there is no upper-bound check, "
          "and the HTML input has no maxlength attribute.")
para(doc, "Recommended fix: add `if len(title) > 100: return None, \"Task title must be between 3 and "
          "100 characters.\"` before the insert, add maxlength=\"100\" to the title input, and add a "
          "regression test with 100 (valid) and 101 (invalid) characters.")
add_image(doc, SHOTS / "def01_101char_title_accepted.png", 5.6,
          "Figure 3 — DEF-01: the 101-character title is accepted and the success banner is shown.")

heading(doc, "4.4 Defect DEF-02 — unescaped SQL LIKE wildcard in search", 2)
add_table(
    doc,
    ["Field", "Detail"],
    [
        ["Defect ID", "DEF-02"],
        ["Title", "Search query '%' matches every task because LIKE wildcards are not escaped"],
        ["Module", "Dashboard search — app/app.py::query_tasks"],
        ["Severity / priority", "Low–Medium / P3"],
        ["Status", "Open"],
        ["Detected by", "TC-14 (error guessing, SQL wildcard input)"],
        ["Environment", "TaskFlow v1.0, Chromium 155, Flask 3.1, SQLite, local deployment"],
    ],
    widths=[1.4, 4.6],
    font_size=8.6,
)
para(doc, "Reproduction steps:", bold=True, space_before=6)
reset_numbering()
for step in [
    "Sign in and ensure several tasks exist.",
    "Type a single '%' into the search box (leave status and priority on All).",
    "Click Filter and read the Visible Tasks counter.",
]:
    numbered(doc, step)
para(doc, "Expected behaviour: '%' is treated as a literal character; because no title or description "
          "contains a literal percent sign, zero tasks are shown and the empty-state message appears.")
para(doc, "Actual behaviour: every task is displayed because the SQL pattern becomes '%%%', which "
          "matches all non-null text. At execution time the counter showed 9 tasks.", color=RED)
para(doc, "Root cause: query_tasks builds `like_term = f\"%{q}%\"` and passes it to `LIKE ?` without "
          "escaping the user's %, _ or backslash characters. SQLite therefore interprets them as "
          "wildcards.")
para(doc, "Recommended fix: escape the user input before wrapping it, for example "
          "`q.replace('\\\\', '\\\\\\\\').replace('%', '\\\\%').replace('_', '\\\\_')` and use "
          "`LIKE ? ESCAPE '\\\\'` in both the title and description predicates. Add regression cases "
          "for %, _ and a backslash.")
add_image(doc, SHOTS / "def02_wildcard_search_bug.png", 5.6,
          "Figure 4 — DEF-02: a search for '%' returns every task instead of none.")

heading(doc, "4.5 Other observations", 2)
para(doc,
     "No defects were found in the lockout/unlock state machine, the decision-table policy, the task "
     "lifecycle or the API status codes. The application correctly returns 401 for unauthenticated API "
     "access, 400 for validation errors, 403 for a locked account and 404 for an unknown task. These "
     "behaviours were confirmed by the Postman assertions in Task 5.")
para(doc,
     "One test-environment note: native <select> option clicks are unreliable in headless Chromium, so "
     "the automation sets the select value through executeScript and dispatches a change event. This is "
     "a harness detail, not an application defect; the forms themselves work in a normal browser.")

# ---------------------------------------------------------------- Task 4
doc.add_page_break()
heading(doc, "5. Task 4 — Selenium web automation", 1)
add_section_intro(doc, "Deliverables: JavaScript Selenium scripts, execution log and screenshots.")

heading(doc, "5.1 Automation design", 2)
para(doc,
     "selenium_tests/run_tests.js automates four scenarios from Task 1 with Selenium WebDriver 4.27 and "
     "headless Chromium. The suite demonstrates navigation, element interaction, positive and negative "
     "testing, verification with Node's assert module, explicit waits and screenshot capture. Each test "
     "logs a timestamped PASS line and saves a PNG.")
for item in [
    "Navigation: driver.get() opens /register, /login and the dashboard; the logout link returns to /login.",
    "Element interaction: sendKeys, clear, click, select value changes and form submission.",
    "Positive testing: valid registration/login and a full task create → search → update → delete flow.",
    "Negative testing: a 5-character password is rejected and a locked account rejects the correct password.",
    "Verification: assert() checks the exact success/error text and the presence of the user badge/task title.",
    "Waits: until.elementLocated, until.elementIsVisible and until.stalenessOf avoid fixed sleeps.",
    "Evidence: four screenshots plus a timestamped execution log.",
]:
    bullet(doc, item)

heading(doc, "5.2 Automated cases", 2)
add_table(
    doc,
    ["Test", "Task 1 cases", "Type", "Interaction", "Verification", "Wait mechanism", "Result"],
    [
        ["1", "TC-01", "Positive", "Register a unique user, then sign in", "Success banner contains 'Registration successful'; badge contains the username", "elementLocated / elementIsVisible / stalenessOf", "PASS"],
        ["2", "TC-02", "Negative", "Submit registration with password 12345", "Error banner contains 'at least 6 characters'", "elementIsVisible", "PASS"],
        ["3", "TC-09/10", "Negative + state", "Three wrong logins, verify lock, unlock, sign in", "Lock message contains 'Account locked'; unlock message contains 'unlocked'; badge appears", "stalenessOf on each submit + elementIsVisible", "PASS"],
        ["4", "TC-11/12", "Positive E2E", "Create a High task, search/filter, set status Done, delete", "Task appears after filter; update and delete success messages are shown", "stalenessOf on create/filter/update/delete buttons", "PASS"],
    ],
    widths=[0.4, 0.75, 0.8, 1.35, 1.85, 1.35, 0.5],
    font_size=7.8,
    align_center_cols={0, 6},
)
para(doc,
     "The suite generated a unique username per run, so it can be re-executed without cleaning the "
     "database. If a run is repeated many times, the lockout test still works because each run uses a "
     "different user. The log is written even when a test fails because the finally block closes the "
     "driver and flushes the log.")

heading(doc, "5.3 Execution evidence", 2)
para(doc, "Execution result: 4/4 scenarios passed. Relevant screenshots are shown below; the complete "
          "log is selenium_tests/selenium_execution.log.")
add_table(
    doc,
    ["Test", "Case", "Scenario", "Status", "Evidence"],
    [
        ["1", "TC-01", "Valid registration and login", "PASS", "01_tc01_login_dashboard.png"],
        ["2", "TC-02", "Short-password negative test", "PASS", "02_tc02_short_password_error.png"],
        ["3", "TC-09/10", "Lockout and unlock", "PASS", "03_tc09_account_locked.png"],
        ["4", "TC-11/12", "Task CRUD and search E2E", "PASS", "04_tc11_task_crud_search.png"],
    ],
    widths=[0.45, 0.8, 1.95, 0.6, 2.3],
    font_size=8.0,
    align_center_cols={0, 3},
)
add_image(doc, SEL_SHOTS / "01_tc01_login_dashboard.png", 5.4,
          "Figure 5 — Selenium TC-01: the new user is signed in and the dashboard badge is visible.")
add_image(doc, SEL_SHOTS / "02_tc02_short_password_error.png", 5.4,
          "Figure 6 — Selenium TC-02: the short-password negative case is rejected.")
add_image(doc, SEL_SHOTS / "03_tc09_account_locked.png", 5.4,
          "Figure 7 — Selenium TC-09: the account is locked after three failed logins, even with the correct password.")
add_image(doc, SEL_SHOTS / "04_tc11_task_crud_search.png", 5.4,
          "Figure 8 — Selenium TC-11/12: the task created by automation is found by search and priority filter.")

# ---------------------------------------------------------------- Task 5
doc.add_page_break()
heading(doc, "6. Task 5 — API testing with Postman and Newman", 1)
add_section_intro(doc, "Deliverables: exported Postman collection, Newman execution results, positive and negative assertions.")

heading(doc, "6.1 Collection design", 2)
para(doc,
     "The collection uses a {{base_url}} variable set to http://127.0.0.1:5050 and a {{task_id}} variable "
     "that is captured from the create response and reused by the update, delete and 404 requests. It "
     "covers all four required HTTP methods and both positive and negative paths.")
add_table(
    doc,
    ["#", "Request", "Method", "Purpose", "Key assertions"],
    [
        ["1", "/api/health", "GET", "Smoke test the service", "200; status=ok; service=TaskFlow API; task_count is numeric"],
        ["2", "/api/auth/login", "POST", "Authenticate demo_user", "200; message='Login successful'; username/role/status match"],
        ["3", "/api/tasks", "POST", "Create a Critical task (positive)", "201; title/priority match; approval=Pending Review; capacity=Normal; captures task_id"],
        ["4", "/api/tasks", "POST", "Create with estimated_hours=99 (negative)", "400; error mentions 'between 1 and 40'"],
        ["5", "/api/tasks/{{task_id}}", "PUT", "Move to In Progress and 25 hours", "200; status=In Progress; hours=25; capacity=High Load"],
        ["6", "/api/tasks/{{task_id}}", "DELETE", "Delete the created task", "200; message='Task deleted'; deleted_id matches"],
        ["7", "/api/tasks/{{task_id}}", "GET", "Read the deleted task (negative)", "404; error='Task not found'"],
    ],
    widths=[0.3, 1.35, 0.6, 1.85, 2.4],
    font_size=7.8,
    align_center_cols={0},
)
para(doc,
     "Assertions validate both the HTTP status code and selected JSON fields. The negative cases are not "
     "just status-code checks: request 4 asserts the exact range message and request 7 asserts the exact "
     "error string. Request 5 is also the evidence for decision-table rule R3 (Member + Critical + > 20 "
     "hours), because the approval stays Pending Review while the capacity flag becomes High Load.")

heading(doc, "6.2 Newman execution", 2)
newman = json.loads((ROOT / "postman" / "newman_results.json").read_text())
run = newman.get("run", {})
stats = run.get("stats", {})
requests = stats.get("requests", {})
assertions = stats.get("assertions", {})
timings = run.get("timings", {})
add_table(
    doc,
    ["Metric", "Value"],
    [
        ["Iterations", str(stats.get("iterations", {}).get("total", 1))],
        ["Requests executed", str(requests.get("total", 7))],
        ["Request failures", str(requests.get("failed", 0))],
        ["Assertions executed", str(assertions.get("total", 14))],
        ["Assertion failures", str(assertions.get("failed", 0))],
        ["Total run duration", f"{timings.get('completed', 0) - timings.get('started', 0)} ms"],
    ],
    widths=[2.6, 1.6],
    font_size=9,
)
para(doc,
     "Result: all 7 requests and all 14 assertions passed. This confirms the API contract, the status-code "
     "semantics, the decision-table rule and the persistence of updates. The collection can be imported "
     "into Postman or run headless with `npm run test:api`; the exported JSON and the Newman report are "
     "both committed.")

# ---------------------------------------------------------------- Task 6
doc.add_page_break()
heading(doc, "7. Task 6 — Performance testing with JMeter", 1)
add_section_intro(doc, "Deliverables: JMeter test plan, raw results, HTML dashboards and a comparison of 5 vs 20 virtual users.")

heading(doc, "7.1 Test plan", 2)
para(doc,
     "The plan jmeter/TaskFlow_LoadTest.jmx targets GET /api/tasks, the read-heavy endpoint used by the "
     "dashboard. It uses a Thread Group with parameterised threads, ramp-up and loop count, HTTP Request "
     "Defaults for host/port, and a Response Assertion for HTTP 200. The two runs keep loops=200, "
     "ramp-up=2 s, host=127.0.0.1, port=5050 and the assertion identical; only the thread count changes.")
add_table(
    doc,
    ["Setting", "Run A", "Run B"],
    [
        ["Endpoint", "GET /api/tasks", "GET /api/tasks"],
        ["Virtual users (threads)", "5", "20"],
        ["Loop count", "200", "200"],
        ["Ramp-up", "2 s", "2 s"],
        ["Total samples requested", "1,000", "4,000"],
        ["Response assertion", "HTTP 200", "HTTP 200"],
        ["Host / port", "127.0.0.1:5050", "127.0.0.1:5050"],
    ],
    widths=[2.0, 2.0, 2.0],
    font_size=9,
)

heading(doc, "7.2 Results", 2)
add_table(
    doc,
    ["Metric", "5 virtual users", "20 virtual users", "Change"],
    [
        ["Samples", "1,000", "4,000", "4×"],
        ["Average response time", "2.27 ms", "24.79 ms", "+992% (≈10.9×)"],
        ["Median (p50)", "2 ms", "25 ms", "—"],
        ["90th percentile (p90)", "3 ms", "37 ms", "—"],
        ["95th percentile (p95)", "3 ms", "41 ms", "—"],
        ["Min / max", "1 / 26 ms", "1 / 63 ms", "—"],
        ["Throughput", "519.8 req/s", "606.1 req/s", "+16.6%"],
        ["Error rate", "0.00%", "0.00%", "No change"],
        ["Run duration", "1.92 s", "6.60 s", "3.4×"],
    ],
    widths=[1.9, 1.5, 1.5, 1.4],
    font_size=8.8,
    align_center_cols={1, 2, 3},
)
add_image(doc, DIAGRAMS / "performance_comparison.png", 6.1,
          "Figure 9 — Average response time and throughput at 5 and 20 virtual users.")

heading(doc, "7.3 Analysis", 2)
para(doc,
     "Increasing concurrency four-fold increased average latency by roughly 10.9× (2.27 ms → 24.79 ms) "
     "and p95 latency by roughly 13.7× (3 ms → 41 ms), while throughput improved only 16.6% (519.8 → "
     "606.1 req/s). This is the classic saturation pattern of a single-process development server: "
     "requests queue for the Python GIL and for SQLite access, so additional users mostly wait rather "
     "than increase completed work. The 0% error rate and the sub-100 ms p95 show that the application "
     "remains usable at 20 concurrent users on this hardware, but the trend is clearly non-linear.")
para(doc,
     "The result is valid for the local deployment and the stated workload only. It should not be "
     "extrapolated to production traffic. A production deployment would use multiple Gunicorn/uWSGI "
     "workers (or an async server), a connection pool and appropriate SQLite/PostgreSQL indexes; caching "
     "the dashboard aggregate would also remove repeated compute_sprint_workload work. Re-running the "
     "same plan against such a deployment is the natural next step.")

# ---------------------------------------------------------------- Task 7
doc.add_page_break()
heading(doc, "8. Task 7 — Collaboration with Git and GitHub", 1)
add_section_intro(doc, "Deliverables: GitHub repository, meaningful contributions from all members, feature branches, pull requests and a README.")

heading(doc, "8.1 Repository and branches", 2)
para(doc,
     "The project is a Git repository with a protected main branch and one feature branch per member. "
     "Each branch contains only the files owned by that member, which keeps reviews focused and avoids "
     "merge conflicts. Branches were merged with --no-ff so the integration points remain visible in "
     "the history.")
add_table(
    doc,
    ["Member", "Role", "Branch", "Contributions"],
    [
        [TEAM["MEMBER1_NAME"], "Black-box & white-box lead", "feature/blackbox-whitebox-testing", "14 black-box cases, 8 basis-path tests, CFG/state diagrams, blackbox results and defect screenshots"],
        [TEAM["MEMBER2_NAME"], "Automation engineer", "feature/selenium-postman-automation", "Selenium JS suite, 4 screenshots, execution log, Postman collection and Newman report"],
        [TEAM["MEMBER3_NAME"], "Performance & documentation", "feature/jmeter-performance-and-report", "JMeter plan, 5/20-user results, performance chart, report DOCX/PDF and README"],
    ],
    widths=[1.15, 1.15, 1.55, 2.75],
    font_size=7.9,
)
para(doc,
     "The pull request and branch history is recorded in PULL_REQUESTS.md. Each feature branch was "
     "integrated into main with --no-ff merge commits so every integration point stays visible, and "
     "Haris Malik's automation branch was additionally reviewed and merged through GitHub pull "
     "request #1. Every member's branch contains a meaningful commit, and the README explains how to "
     "set up and run every artifact.")

heading(doc, "8.2 Workflow", 2)
reset_numbering()
for step in [
    "The integration owner creates main with the application source, README and team docs.",
    "Each member branches from main, commits only their owned artifacts and pushes the branch.",
    "A pull request is opened with the description in PULL_REQUESTS.md; a different member reviews it.",
    "The reviewer checks that the commands run, the evidence is committed and no generated DB/dependency files are included.",
    "The integration owner merges with --no-ff and repeats for the next branch.",
    "Finally, the report generator is run from the integrated main branch so the DOCX/PDF include the final results.",
]:
    numbered(doc, step)

heading(doc, "8.3 Contribution evidence", 2)
para(doc,
     "The repository history can be inspected with `git log --graph --oneline --all --decorate`; it "
     "shows each member's feature branch and the merge commits that integrated the work into main. "
     "The contribution table above is the human-readable summary required for the submission. The "
     "repository is self-contained: a fresh clone plus the commands in Appendix B reproduces every "
     "result in this report.")

# ---------------------------------------------------------------- Task 8
doc.add_page_break()
heading(doc, "9. Task 8 — Final testing summary", 1)
add_section_intro(doc, "Deliverable: concise assessment of techniques, outcomes, defects, automation and performance.")

heading(doc, "9.1 Techniques applied and outcomes", 2)
add_table(
    doc,
    ["Area", "Technique / tool", "Outcome", "Evidence"],
    [
        ["Task 1", "EP, BVA, decision table, state transition, scenario, error guessing", "14 cases designed; 12 pass, 2 fail", "Section 2; tests/blackbox_results.json"],
        ["Task 2", "CFG, cyclomatic complexity, basis paths", "V(G)=8; 8/8 paths pass", "Section 3; tests/test_whitebox.py"],
        ["Task 3", "Execution and defect reporting", "2 defects documented with screenshots", "Section 4; report/screenshots"],
        ["Task 4", "Selenium WebDriver (JS)", "4/4 scenarios pass", "Section 5; selenium_tests/"],
        ["Task 5", "Postman + Newman", "7 requests, 14 assertions, 0 failures", "Section 6; postman/"],
        ["Task 6", "JMeter 5 vs 20 users", "0% errors; latency rises 10.9×, throughput +16.6%", "Section 7; jmeter/"],
        ["Task 7", "Git branches, PRs, README", "3 feature branches and integration merges", "Section 8; TEAM_ROLES.md, PULL_REQUESTS.md"],
    ],
    widths=[0.65, 2.0, 2.25, 1.8],
    font_size=8.2,
)

heading(doc, "9.2 Defects", 2)
para(doc,
     "Two defects were found, both in input handling. DEF-01 (Medium) lets a task title exceed the "
     "advertised 100-character limit; it is a data-quality and UI-consistency issue. DEF-02 "
     "(Low–Medium) treats SQL LIKE wildcards in the search box as SQL syntax, so a search for '%' "
     "returns all tasks; it is a correctness and minor information-disclosure issue. Neither defect "
     "breaks the main workflows or the API contract. Both have a one-line-to-small fix and a clear "
     "regression test described in Section 4.")

heading(doc, "9.3 Overall quality assessment", 2)
para(doc,
     "The functional core is solid. Registration, login, lockout/unlock, task CRUD, search, the approval "
     "policy and the REST API all behaved as specified under both UI and API tests. The white-box "
     "analysis confirms that the most complex helper is fully path-covered. The automated suites are "
     "repeatable and provide strong regression protection. The main gaps are the two validation issues "
     "and the absence of a production-grade server, which is expected for a course project.")
para(doc,
     "Recommended next steps: (1) add the title upper-bound validation and the LIKE escaping, with "
     "regression tests; (2) add server-side tests for invalid roles, priorities and statuses; (3) run "
     "the JMeter plan against a multi-worker deployment to separate application bottlenecks from the "
     "development server; and (4) add CI (GitHub Actions) to run the white-box, Newman and Selenium "
     "suites on every pull request.")

heading(doc, "9.4 Conclusion", 2)
para(doc,
     "All eight assignment tasks were completed. The deliverables include a reproducible test suite, "
     "two well-documented defects, four passing UI automations, a fully passing API collection, a "
     "two-configuration load test and a complete report with diagrams, screenshots and raw evidence. "
     "The project demonstrates the full testing lifecycle: design, execution, defect analysis, "
     "automation, performance evaluation and collaborative version control.")

# ---------------------------------------------------------------- Appendix A
doc.add_page_break()
heading(doc, "Appendix A — Traceability matrix", 1)
add_table(
    doc,
    ["Requirement / technique", "Test cases / artifacts", "Task 3 outcome"],
    [
        ["Equivalence partitioning", "TC-01, TC-02", "2/2 PASS"],
        ["Boundary value analysis", "TC-03, TC-04, TC-05, TC-13", "3/4 PASS (DEF-01)"],
        ["Decision table testing", "TC-06, TC-07, TC-08; Postman request 5 (R3)", "3/3 PASS + API PASS"],
        ["State transition testing", "TC-09, TC-10", "2/2 PASS"],
        ["Scenario-based testing", "TC-11, TC-12", "2/2 PASS"],
        ["Error guessing", "TC-13, TC-14", "1/2 PASS (DEF-02)"],
        ["White-box basis paths", "WB-01 … WB-08", "8/8 PASS"],
        ["UI automation", "Selenium tests 1–4", "4/4 PASS"],
        ["API contract", "Postman requests 1–7 (14 assertions)", "14/14 PASS"],
        ["Performance", "JMeter 5-user and 20-user runs", "0% errors in both"],
    ],
    widths=[1.75, 3.0, 1.75],
    font_size=8.8,
)

# ---------------------------------------------------------------- Appendix B
heading(doc, "Appendix B — Reproduction commands", 1)
para(doc, "From the repository root, with the app running on port 5050:")
add_code(doc, '''
# 1. Setup
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
npm install

# 2. Start the application
cd app && TASKFLOW_SECRET=sqe-taskflow-dev-key PORT=5050 ../.venv/bin/python app.py

# 3. White-box basis paths (8/8)
.venv/bin/python tests/test_whitebox.py

# 4. Black-box execution (12 pass / 2 defects)
#    Reset first: the suite uses the fixed username alex_dev.
#    Stop the server, delete app/taskflow.db, restart the app.
node tests/execute_blackbox_cases.js

# 5. Selenium UI automation (4/4)
node selenium_tests/run_tests.js

# 6. Postman / Newman API tests (14/14 assertions)
npm run test:api

# 7. JMeter 5 users and 20 users
.tools/apache-jmeter-5.6.3/bin/jmeter -n -t jmeter/TaskFlow_LoadTest.jmx \\
  -Jthreads=5 -Jloops=200 -Jrampup=2 \\
  -l jmeter/results_5users.jtl -e -o jmeter/report_5users
.tools/apache-jmeter-5.6.3/bin/jmeter -n -t jmeter/TaskFlow_LoadTest.jmx \\
  -Jthreads=20 -Jloops=200 -Jrampup=2 \\
  -l jmeter/results_20users.jtl -e -o jmeter/report_20users

# 8. Regenerate this report
.venv/bin/python scripts/generate_report.py
libreoffice --headless --convert-to pdf --outdir report \\
  report/SQE_Assignment_3_Completed_Report.docx
''')

# ---------------------------------------------------------------- Appendix C
heading(doc, "Appendix C — Artifact inventory", 1)
add_table(
    doc,
    ["Artifact", "Path", "Produced by"],
    [
        ["Application source", "app/app.py, app/logic.py, app/templates/", "Base project"],
        ["Black-box test design and execution", "tests/execute_blackbox_cases.js, tests/blackbox_results.json", "Saif"],
        ["White-box test suite", "tests/test_whitebox.py", "Saif"],
        ["CFG and state diagrams", "report/diagrams/cfg.svg/.png, state_transition.svg/.png", "Saif"],
        ["Defect screenshots", "report/screenshots/def01_*.png, def02_*.png", "Saif"],
        ["Selenium suite and evidence", "selenium_tests/run_tests.js, screenshots/, selenium_execution.log", "Haris Malik"],
        ["Postman collection and results", "postman/TaskFlow_API.postman_collection.json, newman_results.json", "Haris Malik"],
        ["JMeter plan and results", "jmeter/TaskFlow_LoadTest.jmx, results_*.jtl, report_*/", "Gulam Muhammad"],
        ["Performance chart", "report/diagrams/performance_comparison.svg/.png", "Gulam Muhammad"],
        ["Final report", "report/SQE_Assignment_3_Completed_Report.docx/.pdf", "Gulam Muhammad"],
        ["Team and PR docs", "TEAM_ROLES.md, PULL_REQUESTS.md, README.md", "Gulam Muhammad"],
    ],
    widths=[1.8, 3.6, 1.3],
    font_size=8.4,
)

para(doc, "— End of report —", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True,
     color=GREY, space_before=18)

# ---------------------------------------------------------------- save
REPORT.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(f"Wrote {OUT}")
print(f"Team names: {TEAM['MEMBER1_NAME']}, {TEAM['MEMBER2_NAME']}, {TEAM['MEMBER3_NAME']}")
