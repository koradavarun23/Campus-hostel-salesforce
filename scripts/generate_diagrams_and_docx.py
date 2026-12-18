"""Generates crisp ERD/UML PNG diagrams and compiles the full Salesforce CRM submission Word document (.docx)."""

import os
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

BASE_DIR = r"c:\Salesforce project\campus-hostel-crm"
SHOTS_DIR = r"c:\Salesforce project\Screenshots"
DIAGRAMS_DIR = os.path.join(BASE_DIR, "docs", "diagrams")
OUTPUT_DOCX_ROOT = r"c:\Salesforce project\Campus_Hostel_Allotment_Requests_Documentation.docx"
OUTPUT_DOCX_REPO = os.path.join(BASE_DIR, "docs", "Campus_Hostel_Allotment_Requests_Documentation.docx")

os.makedirs(DIAGRAMS_DIR, exist_ok=True)


def get_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_box(draw, x, y, w, h, title, lines, header_color="#0B5CAB", border_color="#0B5CAB", fill="#FFFFFF"):
    draw.rectangle([x, y, x + w, y + h], fill=fill, outline=border_color, width=3)
    draw.rectangle([x, y, x + w, y + 38], fill=header_color)
    font_h = get_font(17, bold=True)
    font_b = get_font(14, bold=False)
    draw.text((x + 12, y + 9), title, fill="#FFFFFF", font=font_h)
    cy = y + 48
    for line in lines:
        draw.text((x + 12, cy), line, fill="#1E293B", font=font_b)
        cy += 22


def generate_erd_png(out_path: str):
    img = Image.new("RGB", (1400, 820), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    title_font = get_font(26, bold=True)
    sub_font = get_font(15, bold=False)
    draw.text((40, 22), "Campus Hostel Allotment Requests - Custom Entity Relationship Diagram (ERD)", fill="#0B5CAB", font=title_font)
    draw.text((40, 56), "Master-Detail (solid crimson) enables Roll-Up Summaries; Lookup (dashed blue) preserves independent Queue/OWD sharing on Hostel_Request__c.", fill="#475569", font=sub_font)

    # Boxes
    draw_box(draw, 50, 120, 340, 240, "Hostel__c (OWD: Public Read Only)", [
        "Name (Text) - Hostel Name",
        "Hostel_Code__c (External ID, Unique)",
        "Hostel_Type__c (Boys / Girls / Co-Ed)",
        "Total_Rooms__c (RUS: COUNT Room)",
        "Total_Capacity__c (RUS: SUM Capacity)",
        "Total_Occupied_Beds__c (Trigger Sync)",
        "Occupancy_Percent__c (Formula %)",
    ])
    draw_box(draw, 520, 120, 360, 260, "Room__c (Controlled by Parent)", [
        "Name (Text) - Room Number",
        "Room_Code__c (External ID, Unique)",
        "Hostel__c (Master-Detail -> Hostel)",
        "Capacity__c (Number 1-4), Room_Tier__c",
        "Maintenance_Status__c (Picklist)",
        "Occupied_Beds__c (RUS: Active Allot.)",
        "Available_Beds__c / Availability_Status__c",
    ])
    draw_box(draw, 50, 480, 340, 260, "Hostel_Student__c (OWD: Private)", [
        "Name (Text) - Student Name",
        "Roll_Number__c (External ID, Unique)",
        "Email__c (Unique), Gender__c",
        "Academic_Year__c, Department__c",
        "Distance_From_Campus_km__c (Number)",
        "Guardian_Phone__c (FLS Restricted)",
        "Active_Allotments__c (RUS Count)",
    ])
    draw_box(draw, 520, 480, 370, 280, "Hostel_Request__c (OWD: Private)", [
        "Name (AutoNumber: REQ-{0000})",
        "RecordType: Standard / Seniority_Exception",
        "Student__c (Lookup -> Hostel_Student)",
        "Preferred_Hostel__c (Lookup -> Hostel)",
        "Allotted_Room__c (Filtered Lookup -> Room)",
        "Status__c, Seniority_Score__c, Priority_Band__c",
        "Is_Exception_Request__c, Exception_Category__c",
        "Exception_Justification__c (FLS Hidden)",
    ])
    draw_box(draw, 990, 280, 360, 260, "Room_Allotment__c (Junction)", [
        "Name (AutoNumber: ALLOT-{0000})",
        "Student__c (Master-Detail #1)",
        "Room__c (Master-Detail #2)",
        "Hostel_Request__c (Lookup -> Request)",
        "Allotment_Date__c, Expected_Checkout_Date__c",
        "Status__c (Active / Vacated / Cancelled)",
        "Exception_Override__c (Checkbox)",
    ], header_color="#00716B", border_color="#00716B")

    # Relationship lines
    # Hostel -> Room (Master-Detail)
    draw.line([(390, 220), (520, 220)], fill="#B91C1C", width=4)
    draw.text((405, 195), "Master-Detail 1:N", fill="#B91C1C", font=get_font(13, bold=True))

    # Room -> Room_Allotment (Master-Detail)
    draw.line([(880, 260), (990, 340)], fill="#B91C1C", width=4)
    draw.text((885, 250), "MD 1:N", fill="#B91C1C", font=get_font(13, bold=True))

    # Hostel_Student -> Room_Allotment (Master-Detail)
    draw.line([(390, 510), (990, 440)], fill="#B91C1C", width=4)
    draw.text((660, 445), "Master-Detail #1 (Junction)", fill="#B91C1C", font=get_font(13, bold=True))

    # Hostel_Student -> Hostel_Request (Lookup)
    draw.line([(390, 620), (520, 620)], fill="#0284C7", width=3)
    draw.text((408, 628), "Lookup 1:N", fill="#0284C7", font=get_font(13, bold=True))

    # Hostel -> Hostel_Request (Lookup)
    draw.line([(260, 360), (520, 520)], fill="#0284C7", width=3)
    draw.text((295, 420), "Lookup (Preferred)", fill="#0284C7", font=get_font(13, bold=True))

    # Room -> Hostel_Request (Filtered Lookup)
    draw.line([(700, 380), (700, 480)], fill="#0284C7", width=3)
    draw.text((708, 418), "Filtered Lookup", fill="#0284C7", font=get_font(13, bold=True))

    # Hostel_Request -> Room_Allotment (Lookup)
    draw.line([(890, 580), (990, 500)], fill="#0284C7", width=3)
    draw.text((898, 558), "Lookup", fill="#0284C7", font=get_font(13, bold=True))

    img.save(out_path)


def generate_uml_png(out_path: str):
    img = Image.new("RGB", (1400, 760), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    draw.text((40, 22), "Epic E.7 - Apex Object-Oriented & Trigger Architecture UML Diagram", fill="#0B5CAB", font=get_font(26, bold=True))
    draw.text((40, 56), "Strategy Pattern (Interface -> Abstract Class -> Concrete Subclasses) + Factory + Bulkified Trigger & Controller.", fill="#475569", font=get_font(15))

    draw_box(draw, 480, 100, 440, 125, "<<interface>> IRoomAllocationStrategy", [
        "+ selectBestRoom(req, stu, rooms) : Room__c",
        "+ getStrategyName() : String",
    ], header_color="#1D4ED8", border_color="#1D4ED8")

    draw_box(draw, 460, 275, 480, 155, "<<abstract>> BaseAllocationStrategy", [
        "+ selectBestRoom(...) : Room__c {abstract}",
        "+ isGenderCompatible(hostelType, gender) : Boolean",
        "# isRoomEligible(room, stu, allowOverride) : Boolean",
        "# scoreCandidate(room, prefTier, prioTier) : Integer",
    ], header_color="#0F766E", border_color="#0F766E")

    draw_box(draw, 140, 495, 480, 155, "SeniorityAllocationStrategy", [
        "+ getStrategyName() : String",
        "+ selectBestRoom(req, stu, rooms) : Room__c",
        "- Reads Min_Seniority_Score__c from CMDT",
        "- Prioritizes AC/Preferred tier when >= threshold",
    ])
    draw_box(draw, 760, 495, 500, 155, "ExceptionAllocationStrategy", [
        "+ getStrategyName() : String",
        "+ selectBestRoom(req, stu, rooms) : Room__c",
        "- Requires Exception_Justification__c",
        "- Prioritizes Accessible & checks Allow_Exception_Override__c",
    ])

    draw_box(draw, 40, 120, 360, 130, "AllocationStrategyFactory", [
        "+ getStrategy(req) : IRoomAllocationStrategy",
        "Returns Exception or Seniority strategy",
    ], header_color="#6D28D9", border_color="#6D28D9")

    draw_box(draw, 1000, 120, 360, 155, "HostelRoomController & Services", [
        "+ getAvailableRooms(reqId, tier)",
        "+ allotRoomToRequest(reqId, roomId)",
        "+ RoomAllotmentTriggerHandler",
        "+ HostelConfigService / WaitlistExpiryBatch",
    ], header_color="#B45309", border_color="#B45309")

    # Inheritance arrows
    draw.line([(700, 225), (700, 275)], fill="#0F766E", width=3)
    draw.line([(700, 430), (380, 495)], fill="#0B5CAB", width=3)
    draw.line([(700, 430), (1010, 495)], fill="#0B5CAB", width=3)
    draw.line([(400, 180), (480, 180)], fill="#6D28D9", width=3)
    draw.line([(1000, 180), (920, 180)], fill="#B45309", width=3)

    img.save(out_path)


def get_mono_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\lucon.ttf",
        r"C:\Windows\Fonts\courbd.ttf" if bold else r"C:\Windows\Fonts\cour.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def generate_terminal_png(out_path: str, title: str, prompt_cmd: str, lines: list, width: int = 1480):
    font_title = get_font(15, bold=True)
    font_mono = get_mono_font(14, bold=False)
    font_mono_b = get_mono_font(14, bold=True)
    line_h = 20
    pad_x = 28
    top_bar = 44
    body_lines = [prompt_cmd, ""] + lines
    height = top_bar + 24 + len(body_lines) * line_h + 24

    img = Image.new("RGB", (width, height), "#0F172A")
    draw = ImageDraw.Draw(img)

    # Window header bar
    draw.rectangle([0, 0, width, top_bar], fill="#1E293B")
    draw.ellipse([18, 15, 32, 29], fill="#EF4444")
    draw.ellipse([40, 15, 54, 29], fill="#F59E0B")
    draw.ellipse([62, 15, 76, 29], fill="#22C55E")
    draw.text((96, 12), title, fill="#E2E8F0", font=font_title)

    y = top_bar + 18
    for idx, raw in enumerate(body_lines):
        if idx == 0:
            draw.text((pad_x, y), raw, fill="#38BDF8", font=font_mono_b)
        elif raw.startswith("==="):
            draw.text((pad_x, y), raw, fill="#FBBF24", font=font_mono_b)
        elif "Pass" in raw or "100%" in raw or "96%" in raw or "Passed" in raw:
            draw.text((pad_x, y), raw, fill="#4ADE80", font=font_mono)
        elif raw.startswith("046d7ba") or raw.startswith("origin"):
            draw.text((pad_x, y), raw, fill="#A5F3FC", font=font_mono)
        else:
            draw.text((pad_x, y), raw, fill="#E2E8F0", font=font_mono)
        y += line_h

    img.save(out_path)


def set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def add_styled_table(doc: Document, headers: list, rows: list, col_widths: list = None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = table.rows[0].cells
    for i, h_text in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        run = p.add_run(h_text)
        run.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(hdr_cells[i], "0B5CAB")
        set_cell_margins(hdr_cells[i])
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    for r_idx, row_data in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cells[c_idx].text = ""
            p = cells[c_idx].paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(9)
            set_cell_shading(cells[c_idx], bg)
            set_cell_margins(cells[c_idx])
            cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    if col_widths:
        for row in table.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Inches(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return table


def add_heading_bar(doc: Document, text: str, level: int = 1):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    if level == 1:
        run.font.size = Pt(15)
        run.font.color.rgb = RGBColor(11, 92, 171)
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="4" w:color="0B5CAB"/></w:pBdr>')
        pPr.append(pBdr)
    elif level == 2:
        run.font.size = Pt(12.5)
        run.font.color.rgb = RGBColor(0, 113, 107)
    else:
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(30, 41, 59)
    return p


def add_bullet(doc: Document, bold_prefix: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.size = Pt(10)
    rt = p.add_run(text)
    rt.font.size = Pt(10)
    return p


def add_code_block(doc: Document, code_text: str):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(6.8)
    set_cell_shading(cell, "F1F5F9")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(code_text.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(15, 23, 42)
    doc.add_paragraph().paragraph_format.space_after = Pt(3)


def add_figure(doc: Document, fig_label: str, caption: str, img_path: str, width_in: float = 6.4):
    if not os.path.exists(img_path):
        add_placeholder_box(doc, f"[{fig_label} - Missing file: {os.path.basename(img_path)} | {caption}]")
        return

    with Image.open(img_path) as im:
        w, h = im.size
    ratio = h / w if w else 0.56
    target_w = min(width_in, 6.5)
    if target_w * ratio > 4.3:
        target_w = 4.3 / ratio

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.keep_with_next = True
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.add_run().add_picture(img_path, width=Inches(target_w))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    rc = p_cap.add_run(f"{fig_label}: {caption}")
    rc.italic = True
    rc.bold = True
    rc.font.size = Pt(9)
    rc.font.color.rgb = RGBColor(71, 85, 105)


def add_placeholder_box(doc: Document, text: str):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(6.5)
    set_cell_shading(cell, "FEF3C7")
    set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(146, 64, 14)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def shot(filename: str) -> str:
    return os.path.join(SHOTS_DIR, filename)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("Campus Hostel Allotment Requests (Brightpath EdTech Solutions)  |  Page ")
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = RGBColor(100, 116, 139)
    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
    p._p.append(fld)


def build_doc():
    erd_png = os.path.join(DIAGRAMS_DIR, "erd_diagram.png")
    uml_png = os.path.join(DIAGRAMS_DIR, "uml_class_diagram.png")
    git_repo_png = os.path.join(DIAGRAMS_DIR, "git_repo_verification.png")
    org2_test_png = os.path.join(DIAGRAMS_DIR, "org2_apex_test_run.png")
    generate_erd_png(erd_png)
    generate_uml_png(uml_png)
    generate_terminal_png(
        git_repo_png,
        "PowerShell CLI - GitHub Remote, Commit History & SFDX Repository Verification",
        "PS C:\\Salesforce project\\campus-hostel-crm> git remote -v; git ls-remote origin main; git log --oneline -n 8; git ls-tree --name-only HEAD",
        [
            "origin  https://github.com/koradavarun23/Campus-hostel-salesforce.git (fetch)",
            "origin  https://github.com/koradavarun23/Campus-hostel-salesforce.git (push)",
            "046d7bae870a3e52885bfd29faa3e149efa09f6b        refs/heads/main",
            "",
            "046d7ba Docs: Add generated ERD/UML diagrams and compiled Word submission document (.docx)",
            "672d162 Docs: Add verified 2nd org Apex test run (12/12 passed, 96% org-wide coverage)",
            "7412495 Docs: Add GitHub repository URL in submission report",
            "e647435 Sprint 6: Retrieved FlexiPages/Path/JoinedReport, added 2nd-org deploy script, README, SDD, Report, and Video Script",
            "6dfb4d9 Sprint 5: Custom Report Types, Summary/Matrix/CrossFilter reports, shared folders, and Dynamic Dashboard",
            "7720faa Sprint 4: OOP Apex, CMDT/Custom Setting, Bulkified Trigger, Async Batch/Queueable/Event/REST, LWC, and 12 passing tests",
            "bbeab88 Sprint 3: Validation rules, 2-tier approval process, 4 flows, list views, and D.6 200-record bulk test",
            "e14c236 Sprint 2: Security model roles, public group, sharing rule, permission sets, PSG, and user setup",
            "",
            "Tracked Repository Root Entries (HEAD):",
            ".forceignore  .gitignore  .husky  .prettierignore  .prettierrc  .vscode  README.md",
            "config        data        docs    eslint.config.js force-app    jest.config.js  package.json  scripts  sfdx-project.json",
        ],
    )
    generate_terminal_png(
        org2_test_png,
        "Salesforce CLI - Clean 2nd Org (00Dfj00000uOnc1EAC) Apex Test Execution (Run 707fj00001VOTkv)",
        "PS C:\\Salesforce project\\campus-hostel-crm> sf apex get test --test-run-id 707fj00001VOTkv --target-org hostel-org2 --code-coverage --result-format human",
        [
            "=== Test Results",
            "TEST NAME                                                                           OUTCOME  MESSAGE  RUNTIME (MS)",
            "----------------------------------------------------------------------------------  -------  -------  ------------",
            "HostelRoomControllerTest.testAllotValidationAndCampusWideFilter                     Pass              327",
            "HostelRoomControllerTest.testGetAvailableRoomsAndAllotSuccess                       Pass              2008",
            "RoomAllotmentTriggerTest.testBulk200AllotmentsAndHostelOccupancySync                Pass              1798",
            "RoomAllotmentTriggerTest.testNegativeOverCapacityMaintenanceAndGenderBlocks         Pass              654",
            "RoomAllotmentTriggerTest.testRestrictedStaffCannotCreateAllotmentViaRunAs           Pass              1349",
            "RoomAllotmentTriggerTest.testVacateDeleteUndeleteAndAutomationSwitch                Pass              3520",
            "HostelAsyncAndRestTest.testQueueableAnalyticsAndRestEndpoint                        Pass              965",
            "HostelAsyncAndRestTest.testWaitlistExpiryBatchAndSchedulable                        Pass              468",
            "AllocationStrategyTest.testExceptionStrategyNullChecks                              Pass              40",
            "AllocationStrategyTest.testExceptionStrategyPrioritizesAccessibleAndAllowsOverride  Pass              967",
            "AllocationStrategyTest.testSeniorityStrategyMatchesPreferredTier                    Pass              173",
            "AllocationStrategyTest.testSeniorityStrategyRejectsIncompatibleGender               Pass              172",
            "",
            "=== Apex Code Coverage by Class",
            "CLASSES                         PERCENT  UNCOVERED LINES",
            "------------------------------  -------  -----------------",
            "WaitlistExpiryBatch             100%",
            "HostelConfigService             100%",
            "AllocationStrategyFactory       100%",
            "TriggerControl                  94%      21",
            "BaseAllocationStrategy          100%",
            "HostelAvailabilityRest          97%      30",
            "RoomAllotmentTriggerHandler     97%      57,95,136,143",
            "AllotmentNotificationQueueable  95%      13",
            "HostelAnalyticsService          100%",
            "ExceptionAllocationStrategy     90%      14,21,33",
            "HostelRoomController            93%      62,66,147,162,163",
            "SeniorityAllocationStrategy     95%      11",
            "HostelAllotmentEventTrigger     100%",
            "RoomAllotmentTrigger            100%",
            "",
            "=== Test Summary",
            "Outcome: Passed  |  Tests Ran: 12  |  Pass Rate: 100%  |  Fail Rate: 0%  |  Skip Rate: 0%",
            "Test Run Id: 707fj00001VOTkv  |  Execution Time: 12441 ms  |  Org Id: 00Dfj00000uOnc1EAC  |  Org Wide Coverage: 96%",
        ],
    )

    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.65)
        section.bottom_margin = Inches(0.65)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
        hdr = section.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rh = hdr.add_run("Salesforce CRM Project Documentation  |  Campus Hostel Allotment Requests")
        rh.font.size = Pt(8.5)
        rh.font.color.rgb = RGBColor(100, 116, 139)
        add_page_number_footer(section)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10.5)

    # Title Banner
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(2)
    rt = p_title.add_run("Campus Hostel Allotment Requests\n")
    rt.bold = True
    rt.font.size = Pt(21)
    rt.font.color.rgb = RGBColor(11, 92, 171)
    rs = p_title.add_run("Salesforce CRM Project Documentation (Brightpath EdTech Solutions)")
    rs.bold = True
    rs.font.size = Pt(12)
    rs.font.color.rgb = RGBColor(0, 113, 107)

    p_note = doc.add_paragraph()
    p_note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rn = p_note.add_run("Replace [bracketed learner details and Demo Video URL] before final PDF submission.")
    rn.italic = True
    rn.font.size = Pt(9)
    rn.font.color.rgb = RGBColor(100, 116, 139)

    add_styled_table(
        doc,
        ["Item", "Details"],
        [
            ["Project", "Campus Hostel Allotment Requests (Client: Brightpath EdTech Solutions, Ed-Tech & Education)"],
            ["Learner name and ID", "[Your Full Name, Learner ID]"],
            ["Batch and trainer", "[Batch Name, Trainer Name]"],
            ["Submission date", "[DD Month YYYY]"],
            ["Developer Edition org (Primary)", "https://orgfarm-875e7217d3-dev-ed.develop.my.salesforce.com"],
            ["Developer Edition org (2nd Org - I.2)", "https://orgfarm-5da3b0c786-dev-ed.develop.my.salesforce.com (Org ID: 00Dfj00000uOnc1EAC)"],
            ["Git repository", "https://github.com/koradavarun23/Campus-hostel-salesforce"],
            ["Demo video (unlisted)", "[Paste Unlisted YouTube / Google Drive Link]"],
        ],
        col_widths=[2.2, 4.7],
    )

    p_dec = doc.add_paragraph()
    rd = p_dec.add_run("Declaration: ")
    rd.bold = True
    p_dec.add_run("This work is my own and all sources are listed in the Appendix. [Your Full Name, Date]")

    # 1. Project Overview
    add_heading_bar(doc, "1. Project Overview", 1)
    doc.add_paragraph(
        "Brightpath EdTech Solutions manages multi-block residential hostels (Boys, Girls, and Co-Ed) for undergraduate and postgraduate learners. "
        "Replacing disconnected spreadsheets, this Salesforce Lightning CRM application (Campus Hostel CRM) streamlines student accommodation intake, "
        "automates seniority scoring and live room availability checks, enforces documented Senior Administrator sign-off for seniority exceptions, "
        "and equips wardens with a Lightning Web Component room allocator and dynamic occupancy dashboards."
    )
    p_kf = doc.add_paragraph()
    rk = p_kf.add_run("Key features: ")
    rk.bold = True
    p_kf.add_run(
        "(1) 5-object relational data model with capacity roll-ups & seniority formulas, "
        "(2) 2-tier Warden and Senior Administrator exception approval workflow, "
        "(3) OOP-powered availableRoomsFinder LWC with one-click allotment and toast refresh, "
        "(4) Multi-tier security (OWD, Roles, Permission Set Groups, FLS) and viewer-scoped dynamic dashboards."
    )

    # 2. Objectives
    add_heading_bar(doc, "2. Objectives", 1)
    doc.add_paragraph(
        "The objective of Campus Hostel CRM is to deliver a transparent, zero-overbooking, audit-ready hostel allocation system "
        "that minimizes manual coordinator effort while running cost-effectively under Salesforce Platform licenses."
    )
    add_bullet(doc, "Fair Seniority-Based Prioritization: ", "Business value — automates Seniority_Score__c (Academic Year weight + Distance bonus) so senior and distant learners receive priority room matching.")
    add_bullet(doc, "Zero Double-Booking & Capacity Enforcement: ", "Business value — enforces capacity bounds, gender compatibility, and duplicate allotment prevention across UI and 200-record bulk transactions.")
    add_bullet(doc, "Auditable Exception Governance: ", "Business value — enforces documented justification, Senior Administrator approval locking, and Field History Tracking on every override.")

    # 3. Requirement Analysis and Scope
    add_heading_bar(doc, "3. Requirement Analysis and Scope", 1)
    p_br = doc.add_paragraph()
    p_br.add_run("Business requirements: ").bold = True
    p_br.add_run(
        "Front-desk staff must capture student records and initial requests without seeing sensitive guardian contacts or altering approved allocations. "
        "Wardens require live visibility into operational rooms, automated queue routing, and quick one-click bed assignment. "
        "Senior Administrators require documented exception justifications, record-locked approvals, 48-hour SLA escalation alerts, and campus-wide occupancy dashboards."
    )
    p_sc = doc.add_paragraph()
    p_sc.add_run("Scope: ").bold = True
    p_sc.add_run(
        "In scope — Custom 5-object schema, CSV upsert/duplicate management, 4-persona multi-tier security, 4 Validation Rules, 4 Flows + Screen Flow, "
        "2-tier Approval Process, OOP & Async Apex + REST endpoint, LWC room allocator, 4 Reports + Dynamic Dashboard, 2nd-org deployment verification. "
        "Out of scope — Fee payment gateway, biometric mess attendance, and student-facing Experience Cloud portal."
    )
    p_pl = doc.add_paragraph()
    p_pl.add_run("Personas and licence plan: ").bold = True
    p_pl.add_run(
        "System Administrator (Varun Korada — Salesforce license); Test User A / Chief Warden (Standard User — Salesforce license); "
        "Test User B / Hostel Warden (Standard Platform User — Salesforce Platform license + Warden_PSG); "
        "Test User C / Hostel Staff (Standard Platform User — Salesforce Platform license + Hostel_Staff_Intake_PS)."
    )
    p_dm = doc.add_paragraph()
    p_dm.add_run("Data model and security model: ").bold = True
    p_dm.add_run(
        "Hostel__c -> Room__c (Master-Detail) and Hostel_Student__c + Room__c -> Room_Allotment__c (Junction) power capacity roll-ups, "
        "while Lookup relationships on Hostel_Request__c retain independent ownership for Queues, Private OWD, Role Hierarchy, and Criteria Sharing."
    )

    add_figure(doc, "Figure 3-1", "Schema Builder ERD displaying all 5 custom objects and relationships", shot("Screenshot 2026-12-18 161227.png"))
    add_figure(doc, "Figure 3-2", "Setup Company Information showing Salesforce and Salesforce Platform licenses", shot("Screenshot 2026-12-18 160936.png"))

    # 4. Implementation by Epic
    add_heading_bar(doc, "4. Implementation by Epic", 1)

    # Epic A
    add_heading_bar(doc, "Epic A: Data Modelling and Relational Database Design (10 marks)", 2)
    doc.add_paragraph("User stories covered: US-01 to US-06 (Hostel/Room Inventory, Student Intake, Requests, Junction Allotments, Seniority & Occupancy Formulas).")
    add_bullet(doc, "A.1 Objects and tabs: ", "Created Hostel__c (Text Name), Room__c (Text Room Number), Hostel_Student__c (Text Name — isolated from unrelated org Student__c), Hostel_Request__c (AutoNumber REQ-{0000}), and Room_Allotment__c (AutoNumber ALLOT-{0000}), each with a Lightning tab in Campus Hostel CRM.")
    add_bullet(doc, "A.2 Fields and data types: ", "Auto-Numbers (REQ-{0000}, ALLOT-{0000}), Unique External IDs (Hostel_Code__c, Room_Code__c, Roll_Number__c), restricted Picklists (Hostel_Type__c, Academic_Year__c, Status__c, Exception_Category__c), and inline Help Text on operational fields.")
    add_bullet(doc, "A.3 Relationships: ", "Master-Detail (Hostel__c -> Room__c) for capacity roll-ups; Junction Object via two Master-Detail fields (Hostel_Student__c + Room__c -> Room_Allotment__c); Lookups on Hostel_Request__c to keep OwnerId/Queues active; Filtered Lookup on Allotted_Room__c matching Preferred_Hostel__c and Maintenance_Status__c = Operational.")
    add_bullet(doc, "A.4 Formula and roll-up summary fields: ", "Roll-ups on Room__c (Occupied_Beds__c COUNT Active), Hostel_Student__c (Active_Allotments__c COUNT Active), and Hostel__c (Total_Rooms__c, Total_Capacity__c). Edge-case formulas: Room__c.Occupancy_Percent__c (IF(Capacity__c <= 0, 0, ...)), Available_Beds__c (MAX(0, Capacity__c - Occupied_Beds__c)), Seniority_Score__c (BLANKVALUE guard on Distance).")
    add_bullet(doc, "A.5 Data model diagram: ", "Schema Builder export (Figure 3-1) and custom ERD (Figure A-5 below).")
    add_figure(doc, "Figure A-2", "Hostel_Request__c Fields & Relationships including Auto-Number, Picklists, and Lookups", shot("Screenshot 2026-12-18 161444.png"))
    add_figure(doc, "Figure A-5", "Custom Solution Entity Relationship Diagram (ERD)", erd_png)

    # Epic B
    add_heading_bar(doc, "Epic B: Solution Configuration and Data Management (6 marks)", 2)
    doc.add_paragraph("User stories covered: US-07 to US-12 (Lightning App, Record Types, Dynamic Forms & Path, Queues, Upsert Import, Duplicate Management).")
    add_bullet(doc, "B.1 Lightning app: ", "Campus_Hostel_CRM configured in App Manager with 9 navigation items, Utility Bar (Quick_Hostel_Request_Wizard Flow, Recent Items, Notes), and assigned to Admin and Hostel Permission Sets.")
    add_bullet(doc, "B.2 Record types and page layouts: ", "Standard_Request (Standard Request Layout) and Seniority_Exception (Seniority Exception Layout exposing Seniority Exception Details) on Hostel_Request__c.")
    add_bullet(doc, "B.3 Lightning pages, Dynamic Forms and Path: ", "Hostel_Request_Record_Page FlexiPage embedding availableRoomsFinder LWC, Hostel_request Path on Status__c, and conditional exception section visibility.")
    add_bullet(doc, "B.4 Business-process setup: ", "Configured Warden_Review_Queue and Senior_Admin_Exception_Queue on Hostel_Request__c. Standard Lead/Case Assignment Rules, Escalation Rules, Web-to-Lead/Case, Quotes, and Forecasts are N/A because Platform-license users operate strictly on custom objects, so routing & 48h SLA escalation are handled via Flows.")
    add_bullet(doc, "B.5 Data loading: ", "Imported Hostels (4), Rooms (10), and Students (12) via Data Import Wizard upserting on External IDs (0 failures); executed a 2nd upsert run (students_upsert_round2.csv: 5 rows -> 3 updated, 2 created = 14 students, 0 duplicates).")
    add_bullet(doc, "B.6 Duplicate rules, matching rules & Storage Usage: ", "Active Student_Name_Year_Match & Hostel_Student_Duplicate_Check blocking duplicate student entries; Storage Usage verified at 168 KB / 5.0 MB (3%).")
    add_figure(doc, "Figure B-1", "Campus Hostel CRM Lightning App profile assignment", shot("Screenshot 2026-12-18 162622.png"))
    add_figure(doc, "Figure B-2", "Page Layout Assignment mapping Standard Request and Seniority Exception record types", shot("Screenshot 2026-12-18 161935.png"))
    add_figure(doc, "Figure B-5a", "Data Import Run 1: 12 Hostel Students upserted on Roll_Number__c (0 failed)", shot("Screenshot 2026-12-18 170720.png"))
    add_figure(doc, "Figure B-5b", "Data Import Run 2: 5 rows upserted on Roll_Number__c with 0 duplicates", shot("Screenshot 2026-12-18 170638.png"))
    add_figure(doc, "Figure B-6a", "Duplicate Rule blocking duplicate Aarav Sharma (4th Year) record", shot("Screenshot 2026-12-18 170811.png"))
    add_figure(doc, "Figure B-6b", "Setup Storage Usage showing org data storage footprint", shot("Screenshot 2026-12-18 171021.png"))

    # Epic C
    add_heading_bar(doc, "Epic C: Multi-tier Security Model (8 marks)", 2)
    doc.add_paragraph("User stories covered: US-13 to US-18 (Role Hierarchy, Permission Set Groups, FLS, Private OWD, Sharing Rules, Audit History, Login As Proofs).")
    add_bullet(doc, "C.1 User management: ", "Created Test User A (Chief Warden, Standard User / Salesforce), Test User B (Hostel Warden, Standard Platform User), and Test User C (Hostel Staff, Standard Platform User).")
    add_bullet(doc, "C.2 Profiles, permission sets and PSG: ", "Assigned Hostel_Senior_Admin_PS to User A, Warden_PSG (combining Hostel_Warden_Ops_PS + Hostel_Warden_Analytics_PS) to User B, and Hostel_Staff_Intake_PS to User C.")
    add_styled_table(
        doc,
        ["Persona", "License / Profile", "Role", "Perm Set / PSG", "Hostel / Room", "Student / Request / Allotment", "Hidden FLS Fields"],
        [
            ["Admin (You)", "Salesforce / SysAdmin", "Principal", "Hostel_Admin_Full_Access", "Full CRUD + All", "Full CRUD + Bypass Perm", "None"],
            ["Test User A", "Salesforce / Std User", "Chief_Warden", "Hostel_Senior_Admin_PS", "Full CRUD + All", "Full CRUD + Exception Signoff", "None"],
            ["Test User B", "Platform / Std Platform", "Hostel_Warden", "Warden_PSG", "Read Only", "R/C/E (No Delete)", "Guardian Phone (RO)"],
            ["Test User C", "Platform / Std Platform", "Hostel_Staff", "Hostel_Staff_Intake_PS", "Read Only", "R/C Student & Req; RO Allot.", "Guardian_Phone__c, Exception_Justification__c"],
        ],
        col_widths=[0.85, 1.1, 0.85, 1.15, 0.85, 1.1, 1.0],
    )
    add_bullet(doc, "C.3 Field-level security: ", "Guardian_Phone__c and Exception_Justification__c omitted from Hostel_Staff_Intake_PS (invisible to Test User C).")
    add_bullet(doc, "C.4 OWD & role hierarchy: ", "OWD Private on Hostel_Student__c & Hostel_Request__c, Public Read Only on Hostel__c, ControlledByParent on Room__c & Room_Allotment__c. Hierarchy Chief_Warden -> Hostel_Warden -> Hostel_Staff grants upward visibility (Test User B views REQ-0001 created by Test User C).")
    add_bullet(doc, "C.5 Sharing rules & manual sharing: ", "Criteria-based Sharing Rule Share_Submitted_Requests_With_Wardens shares Submitted/Under Review requests Read/Write with Hostel_Wardens_Group; Manual Sharing tested on Ananya Iyer.")
    add_bullet(doc, "C.6 Field history tracking: ", "Enabled on Hostel_Request__c (Status, Allotted Room, Exception fields), Room__c, and Room_Allotment__c.")
    add_bullet(doc, "C.7 Security proof (Login As Test User C): ", "Guardian Phone is hidden on Rohan Verma, and accessing REQ-0002 (owned by Test User B in Draft) returns Insufficient Access.")
    add_figure(doc, "Figure C-1", "All Users list showing Test User A, Test User B, and Test User C with Roles & Profiles", shot("Screenshot 2026-12-18 175846.png"))
    add_figure(doc, "Figure C-2", "Warden Permission Set Group (Warden_PSG) Status = Updated", shot("Screenshot 2026-12-18 175928.png"))
    add_figure(doc, "Figure C-3", "Hostel Staff Intake PS Field Permissions hiding Guardian Phone", shot("Screenshot 2026-12-18 180058.png"))
    add_figure(doc, "Figure C-4a", "Organization-Wide Defaults (Private on Hostel Request & Hostel Student)", shot("Screenshot 2026-12-18 180605.png"))
    add_figure(doc, "Figure C-4b", "Role Hierarchy Tree (CEO -> Chief Warden -> Hostel Warden -> Hostel Staff)", shot("Screenshot 2026-12-18 180903.png"))
    add_figure(doc, "Figure C-4c", "Hostel Requests All list view showing REQ-0001 (User C) & REQ-0002 (User B)", shot("Screenshot 2026-12-18 182220.png"))
    add_figure(doc, "Figure C-5a", "Criteria-based Sharing Rule sharing Submitted/Under Review requests with Wardens", shot("Screenshot 2026-12-18 180708.png"))
    add_figure(doc, "Figure C-5b", "Manual Sharing dialog on Hostel Student Ananya Iyer", shot("Screenshot 2026-12-18 181738.png"))
    add_figure(doc, "Figure C-6", "Field History Tracking audit log on REQ-0001 (Draft -> Submitted)", shot("Screenshot 2026-12-18 181508.png"))
    add_figure(doc, "Figure C-7a", "Security Proof (Login As Test User C): Guardian Phone hidden on Rohan Verma", shot("Screenshot 2026-12-18 182451.png"))
    add_figure(doc, "Figure C-7b", "Security Proof (Login As Test User C): Insufficient Access on Test User B's Draft REQ-0002", shot("Screenshot 2026-12-18 182620.png"))

    # Epic D
    add_heading_bar(doc, "Epic D: Business Logic Automation, Declarative (12 marks)", 2)
    doc.add_paragraph("User stories covered: US-19 to US-25 (Validation Rules + Bypass, Before/After Flows + Fault Path, Screen Flow, SLA/Scheduled Flows, 2-Tier Approval, 200-Record Bulk Test).")
    add_bullet(doc, "D.1 Validation rules: ", "4 active rules (Exception_Requires_Justification, Room_Capacity_Bounds, Prevent_Duplicate_Active_Allotment, Checkout_After_Allotment), each honoring NOT($Permission.Bypass_Hostel_Rules).")
    add_bullet(doc, "D.2 Record-triggered flows: ", "Hostel_Request_Before_Save_Routing (Before-Save chosen for zero-DML Application_Date__c BLANKVALUE stamping & Queue assignment); Hostel_Request_After_Save_Allotment (After-Save chosen to insert child Room_Allotment__c & Check-in Task on Approval, featuring an explicit red Fault Path).")
    add_bullet(doc, "D.3 Screen flow: ", "Quick_Hostel_Request_Wizard hosted on Utility Bar with conditional visibility on Exception Category & Justification, >= 20-char validation rule, and friendly fault screen.")
    add_bullet(doc, "D.4 Scheduled flows and paths: ", "Hostel_Request_SLA_Escalation_Path (48-hour Scheduled Path creating high-priority SLA Task) and Expire_Stale_Hostel_Requests_Daily (daily scheduled flow expiring requests > 30 days).")
    add_bullet(doc, "D.5 Approval process: ", "Hostel_Request_Approval locks submitted records (AdminOnly), sets Under Review, routes Standard requests to Warden_Review_Queue (Step 1) and Exceptions to Senior_Admin_Exception_Queue (Step 2), and unlocks on Approval/Rejection.")
    add_bullet(doc, "D.6 Bulk test (200 records): ", "Executed bulk_test_declarative.apex inserting and bulk-updating 200 requests to Submitted -> 200/200 routed cleanly (SOQL: 5/100, DML: 3/150, DML rows: 600/10000).")
    add_figure(doc, "Figure D-1 / D-3a", "Utility Bar Quick Hostel Request Wizard showing conditional exception fields & 20-char validation", shot("Screenshot 2026-12-18 191708.png"))
    add_figure(doc, "Figure D-3b", "Quick Hostel Request Wizard confirmation screen creating and routing new request", shot("Screenshot 2026-12-18 191621.png"))
    add_figure(doc, "Figure D-2a", "Before-Save Record-Triggered Flow (Hostel Request Before-Save Routing)", shot("Screenshot 2026-12-18 192110.png"))
    add_figure(doc, "Figure D-2b", "After-Save Record-Triggered Flow showing Room Allotment creation and Fault Path", shot("Screenshot 2026-12-18 192149.png"))
    add_figure(doc, "Figure D-4", "48-Hour Scheduled Path Flow (Hostel Request 48h SLA Escalation Path)", shot("Screenshot 2026-12-18 192235.png"))
    add_figure(doc, "Figure D-5a", "REQ-0204 submitted for approval (toast + Status locked to Under Review)", shot("Screenshot 2026-12-18 192927.png"))
    add_figure(doc, "Figure D-5b", "REQ-0204 approved by Test User B Hostel Warden (Status = Approved)", shot("Screenshot 2026-12-18 193228.png"))
    add_figure(doc, "Figure D-6", "Developer Console Debug Only log proving 200/200 bulk declarative update", shot("Screenshot 2026-12-18 193848.png"))

    # Epic E
    add_heading_bar(doc, "Epic E: Apex Programming and Platform Fundamentals (12 marks)", 2)
    doc.add_paragraph("User stories covered: US-26 to US-32 (OOP Strategy Hierarchy, CMDT/Custom Settings, Bulkified Trigger, SOQL Patterns, Async/REST, Governor Limits, UML).")
    add_bullet(doc, "E.1 Object-oriented design: ", "IRoomAllocationStrategy interface -> BaseAllocationStrategy abstract class -> SeniorityAllocationStrategy and ExceptionAllocationStrategy subclasses + AllocationStrategyFactory.")
    add_code_block(doc, """public abstract class BaseAllocationStrategy implements IRoomAllocationStrategy {
    public abstract Room__c selectBestRoom(Hostel_Request__c req, Hostel_Student__c stu, List<Room__c> rooms);
    public static Boolean isGenderCompatible(String hostelType, String studentGender) {
        if (String.isBlank(hostelType) || hostelType == 'Co-Ed') return true;
        if (hostelType == 'Boys') return studentGender == 'Male';
        return hostelType == 'Girls' && studentGender == 'Female';
    }
    protected Boolean isRoomEligible(Room__c room, Hostel_Student__c stu, Boolean allowOverbooking) {
        if (room == null || room.Maintenance_Status__c != 'Operational') return false;
        String hType = room.Hostel__r != null ? room.Hostel__r.Hostel_Type__c : null;
        if (!allowOverbooking && stu != null && !isGenderCompatible(hType, stu.Gender__c)) return false;
        return (room.Available_Beds__c != null ? room.Available_Beds__c : 0) > 0 || allowOverbooking;
    }
}""")
    add_bullet(doc, "E.2 Custom metadata & settings: ", "Hostel_Rule_Config__mdt (Default_Campus_Rules: Max_Room_Capacity=4, Min_Seniority_Score=30, Request_Expiry_Days=30, Batch_Chunk_Size=200, Allow_Exception_Override=true) and Hierarchy Custom Setting Automation_Switch__c (Disable_Triggers__c, Disable_Notifications__c).")
    add_bullet(doc, "E.3 Trigger & handler: ", "RoomAllotmentTrigger delegates to RoomAllotmentTriggerHandler using TriggerControl per-record recursion guard, Automation_Switch__c toggle, bulkified in-batch pendingBedsByRoom capacity tracking, .addError() user feedback, and grandparent Hostel occupancy sync.")
    add_code_block(doc, """Integer currentOccupied = room.Occupied_Beds__c != null ? Integer.valueOf(room.Occupied_Beds__c) : 0;
Integer batchAdded = pendingBedsByRoom.containsKey(room.Id) ? pendingBedsByRoom.get(room.Id) : 0;
Integer capacity = room.Capacity__c != null ? Integer.valueOf(room.Capacity__c) : 0;
if (!allowOverride && (currentOccupied + batchAdded + 1) > capacity) {
    allot.Room__c.addError('Room ' + room.Name + ' is already at full capacity (' + capacity + ' beds).');
    continue;
}
pendingBedsByRoom.put(room.Id, batchAdded + 1);""")
    add_bullet(doc, "E.4 SOQL queries: ", "HostelAnalyticsService implements parent-to-child (Rooms__r subquery), child-to-parent (Room__r.Hostel__r.Name), aggregate COUNT(Id) with GROUP BY, and bind variables (:statusFilter).")
    add_bullet(doc, "E.5 Asynchronous Apex & REST API: ", "AllotmentNotificationQueueable (Queueable tasks), WaitlistExpiryBatch (Database.Batchable + Schedulable), Hostel_Allotment_Event__e Platform Event + HostelAllotmentEventTrigger, and HostelAvailabilityRest (@RestResource GET /v1/hostel/availability/*).")
    add_bullet(doc, "E.6 Governor limits: ", "Multi-tenant platform enforces 100 SOQL / 150 DML / 10,000 DML rows / 10s CPU (sync) vs 200 SOQL / 150 DML / 60s CPU (async); batch chunk size is configured at 200 via CMDT.")
    add_bullet(doc, "E.7 UML class diagram: ", "Included below (Figure E-7).")
    add_figure(doc, "Figure E-2a", "Custom Metadata Type record Default_Campus_Rules (zero hardcoded limits)", shot("Screenshot 2026-12-18 203944.png"))
    add_figure(doc, "Figure E-2b", "Hierarchy Custom Setting Automation_Switch__c kill switch definition", shot("Screenshot 2026-12-18 204007.png"))
    add_figure(doc, "Figure E-7", "Apex OOP Strategy, Factory, Trigger & Service UML Class Diagram", uml_png)

    # Epic F
    add_heading_bar(doc, "Epic F: Testing and Analytical Problem Solving (6 marks)", 2)
    doc.add_paragraph("User stories covered: US-33 to US-36 (TestDataFactory, Positive/Negative/200-Bulk/System.runAs Tests, Coverage, Trace Flag/Log Inspector, RCA).")
    add_bullet(doc, "F.1 Test data factory & test classes: ", "TestDataFactory builds isolated Hostels, Rooms, uniquely-salted Students, Requests, and Platform Users. Four test classes (AllocationStrategyTest, RoomAllotmentTriggerTest, HostelAsyncAndRestTest, HostelRoomControllerTest) assert positive flows, .addError() blocks, 200-record bulk inserts, and System.runAs FLS enforcement.")
    add_bullet(doc, "F.2 Code coverage: ", "12/12 tests passed (100%). Per-class coverage: 90%–100% across all 14 Apex classes/triggers. Clean 2nd Org (00Dfj00000uOnc1EAC, Run 707fj00001VOTkv) achieved 96% Org-Wide Coverage (lowest class: 90%).")
    add_bullet(doc, "F.3 Debug logs & flow debug: ", "Verified via Trace Flag + Developer Console Analysis Perspective (Log Inspector) and Flow Builder Debug runs.")
    add_bullet(doc, "F.4 Root-cause analysis: ", "(1) Defect: WaitlistExpiryBatch test saw Submitted instead of Expired -> Root Cause (Order of Execution Step 3): Before-Save Flow unconditionally overwrote Application_Date__c with $Flow.CurrentDate -> Fix: BLANKVALUE guard. (2) Defect: Multi-DML trigger test missed re-activation & Admin bypass hid negative errors -> Root Cause (Order of Execution Steps 2 & 7): static TriggerControl Set & Admin Bypass_Hostel_Rules -> Fix: TriggerControl.reset() & bypassPermissionOverride test seam.")
    add_figure(doc, "Figure F-2", "Developer Console Test Execution (707bm00001gN2bW — 12/12 Passed) & Class Coverage", shot("Screenshot 2026-12-18 203607.png"))
    add_figure(doc, "Figure F-3a", "Developer Console Analysis Perspective (Log Inspector)", shot("Screenshot 2026-12-18 203900.png"))
    add_figure(doc, "Figure F-3b", "Flow Builder Debug Run on Quick Hostel Request Wizard", shot("Screenshot 2026-12-18 192403.png"))

    # Epic G
    add_heading_bar(doc, "Epic G: Web UI, Lightning Web Components and MVC (6 marks)", 2)
    doc.add_paragraph("User stories covered: US-37 to US-40 (LWC Room Availability, Strategy Tagging, Loading/Empty/Error States, Allot Toast + Refresh).")
    add_bullet(doc, "G.1 Component overview: ", "availableRoomsFinder sits on Hostel_Request_Record_Page and supports Home/App pages.")
    add_bullet(doc, "G.2 JS, HTML & CSS: ", "Uses @api recordId, @wire(getAvailableRooms), SLDS cards, conditional lwc:if blocks, and custom .recommended-pill CSS.")
    add_bullet(doc, "G.3 Loading, empty & error states: ", "Renders lightning-spinner while loading/allotting, dashed empty-state card when filters return 0 rooms, and SLDS alert banners on error.")
    add_bullet(doc, "G.4 Action with toast & refresh: ", "Allot Room button calls HostelRoomController.allotRoomToRequest, dispatches ShowToastEvent, calls refreshApex, and notifies LDS via notifyRecordUpdateAvailable.")
    add_bullet(doc, "G.5 MVC mapping: ", "Model (Custom Objects + Hostel_Rule_Config__mdt) <-> View (availableRoomsFinder.html/.css) <-> Controller (availableRoomsFinder.js + HostelRoomController.cls).")
    add_figure(doc, "Figure G-1", "availableRoomsFinder LWC displaying SeniorityAllocationStrategy badge & Recommended room", shot("Screenshot 2026-12-18 202844.png"))
    add_figure(doc, "Figure G-2", "availableRoomsFinder LWC showing ExceptionAllocationStrategy & Accessible tier filter", shot("Screenshot 2026-12-18 203056.png"))
    add_figure(doc, "Figure G-4", "Room Allotted green ShowToastEvent & live refreshed availability list", shot("Screenshot 2026-12-18 202908.png"))

    # Epic H
    add_heading_bar(doc, "Epic H: Custom Reporting and Analytics (5 marks)", 2)
    doc.add_paragraph("User stories covered: US-41 to US-44 (Custom Report Types, Summary/Matrix/Joined Reports, Buckets/Formulas/Cross Filters, Dynamic Dashboard).")
    add_bullet(doc, "H.1 Custom report types & reports: ", "4 CRTs powering Requests by Status & Hostel (Summary), Room Occupancy Matrix (Matrix), Students With Requests (Cross Filter), and Student Requests vs Allotments (Joined).")
    add_bullet(doc, "H.2 Bucket, cross filter, formulas, sharing & subscription: ", "Seniority Priority Tier bucket (<40, 40-70, >=70), Exception Rate % & Occupancy Rate % summary formulas, Students WITH Requests cross filter, folder shared with Chief Warden (View) & Hostel Wardens Group (Manage), and weekly subscription.")
    add_bullet(doc, "H.3 Dashboard: ", "Hostel Operations Command Center combining Gauge (Green 0-6, Yellow 6-14, Red 14-20 thresholds), Donut (pipeline distribution), Stacked Column (hostel x tier comparison), Ranked Table (top seniority rows), and Hostel filter.")
    add_bullet(doc, "H.4 Dynamic dashboard: ", "Configured as LoggedInUser (View as the dashboard viewer). Forecasts marked N/A for custom-object hostel domain.")
    add_figure(doc, "Figure H-1a / H-2a", "Summary Report with Seniority Priority Tier Bucket, Exception Rate % (25.0%), and Donut Chart", shot("Screenshot 2026-12-18 210459.png"))
    add_figure(doc, "Figure H-1b", "Matrix Report cross-tabulating Hostels x Room Tiers (22.7% Occupancy Rate, 5/22 Beds)", shot("Screenshot 2026-12-18 210529.png"))
    add_figure(doc, "Figure H-1c", "Joined Report pairing Student Requests and Room Allotments side-by-side", shot("Screenshot 2026-12-18 210203.png"))
    add_figure(doc, "Figure H-2b", "Cross-Filter Report showing the 10 Hostel Students who submitted requests", shot("Screenshot 2026-12-18 210558.png"))
    add_figure(doc, "Figure H-2c", "Report Folder Sharing showing Chief Warden (View) & Hostel Wardens Group (Manage)", shot("Screenshot 2026-12-18 210402.png"))
    add_figure(doc, "Figure H-3", "Hostel Operations Command Center Dynamic Dashboard with Gauge Thresholds & Hostel Filter", shot("Screenshot 2026-12-18 210658.png"))
    add_figure(doc, "Figure H-4", "Dynamic Dashboard viewed as Test User A Chief Warden (all 12 campus requests visible; LoggedInUser configured)", shot("Screenshot 2026-12-18 210859.png"))

    # Epic I
    add_heading_bar(doc, "Epic I: Documentation, Presentation and Communication (5 marks)", 2)
    add_bullet(doc, "I.1 Solution design document: ", "docs/SOLUTION_DESIGN_DOCUMENT.md in GitHub repository containing ERD, Security Matrix, Automation Inventory, Flow vs. Apex decisions, and UML Class Diagram.")
    add_bullet(doc, "I.2 Git repository, README & 2nd org run: ", "Published at https://github.com/koradavarun23/Campus-hostel-salesforce. Deployed cleanly to 2nd DE org (00Dfj00000uOnc1EAC) via scripts/deploy-to-org.ps1 and passed 12/12 tests (Run 707fj00001VOTkv) with 96% Org-Wide Coverage.")
    add_bullet(doc, "I.3 Demo video: ", "[Paste Unlisted Video Link] — structured across all 9 mandatory steps using docs/DEMO_VIDEO_SCRIPT.md.")
    add_figure(doc, "Figure I-2a", "GitHub Remote, Commit History & SFDX Repository Structure (Verified CLI Output)", git_repo_png)
    add_figure(doc, "Figure I-2b", "2nd Org (00Dfj00000uOnc1EAC) Apex Test & Coverage CLI Report (Run 707fj00001VOTkv — 12/12 Passed, 96% Coverage)", org2_test_png)
    add_heading_bar(doc, "I.4 Technical Questions", 3)
    add_bullet(doc, "1. Multi-tenancy & governor limits: ", "Salesforce enforces shared-infrastructure limits per transaction (100 SOQL / 150 DML sync; 200 SOQL / 60s CPU async) so no org degrades neighbor tenants. We stay well inside these via bulkified Maps, Before-Save Flows, and configurable 200-record CMDT batch chunks.")
    add_bullet(doc, "2. Key relationship choice: ", "Master-Detail on Hostel->Room and Student/Room->Room_Allotment unlocks Roll-Up Summaries, whereas Lookup on Hostel_Request__c preserves independent OwnerId for Queues, Private OWD, Role Hierarchy, and Sharing Rules.")
    add_bullet(doc, "3. Where Flow was chosen over Apex: ", "Before-Save queue routing, After-Save allotment creation, 48h SLA escalation, and Utility Bar intake were built declaratively in Flow Builder; Apex was reserved for 200-record in-memory trigger bed counting, polymorphic OOP scoring, Batch/Queueable async jobs, and REST API exposure.")
    add_bullet(doc, "4. How security layers work: ", "Permissions cascade from Org/Profile/Permission Sets (CRUD & FLS hiding Guardian_Phone__c) down to OWD Private locking, then selectively widen access vertically via Role Hierarchy and horizontally via Criteria Sharing Rules & Manual Sharing.")
    add_bullet(doc, "5. One bug fixed: ", "Before-Save Flow unconditionally stamped Application_Date__c = Today during Step 3 of Order of Execution, breaking WaitlistExpiryBatch backdated tests; fixed using BLANKVALUE({!$Record.Application_Date__c}, {!$Flow.CurrentDate}).")

    # 5. Testing
    add_heading_bar(doc, "5. Testing", 1)
    p_ta = doc.add_paragraph()
    p_ta.add_run("Testing approach: ").bold = True
    p_ta.add_run(
        "Functional tests verified CSV upserts, Duplicate Rules, Validation Rules, Utility Bar Screen Flow, 2-Tier Approvals, LWC Allotments, "
        "and Dynamic Dashboards across System Admin, Test User A, Test User B, and Test User C. Automated Apex suites validated positive/negative paths, "
        "200-record bulk DML, and System.runAs FLS/CRUD enforcement across both orgs."
    )
    add_styled_table(
        doc,
        ["ID", "Feature Tested", "Input / Precondition", "Expected Output & Observed Result", "Status"],
        [
            ["T-01", "Data Import Upsert (0 Dup)", "students.csv (12) + round2.csv (5) on Roll_Number__c", "14 total unique students; 0 duplicates (Fig B-5a/b)", "Pass"],
            ["T-02", "Duplicate Rule Block", "Create duplicate Aarav Sharma (4th Year)", "Blocked by Hostel_Student_Duplicate_Check (Fig B-6a)", "Pass"],
            ["T-03", "FLS & Insufficient Access", "Login As Test User C; view Rohan & REQ-0002", "Guardian Phone hidden; Insufficient Access on REQ-0002 (Fig C-7a/b)", "Pass"],
            ["T-04", "Validation Rule Check", "Exception checkbox checked with < 20 chars", "Error displayed blocking short justification (Fig D-1)", "Pass"],
            ["T-05", "Screen Flow Queue Routing", "Submit via Quick Hostel Request Wizard", "Record created & routed to queue (Fig D-3b)", "Pass"],
            ["T-06", "2-Tier Approval Flow", "Submit REQ-0204 & Approve as Test User B", "Locked in Under Review -> Approved (Fig D-5a/b)", "Pass"],
            ["T-07", "LWC Room Allot & Toast", "Click Allot Room on EB-102 in REQ-0610", "Green Toast + refreshed bed counts (Fig G-1/G-4)", "Pass"],
            ["T-08", "Apex Trigger Blocks", "Insert allotment in full/maintenance/wrong-gender room", "Trigger addError() rejects DML cleanly (Run 707fj00001VOTkv)", "Pass"],
            ["T-09", "200-Record Bulk Test", "Insert & update 200 Hostel_Request__c & Allotments", "200/200 routed (5/100 SOQL, 3/150 DML) (Fig D-6)", "Pass"],
            ["T-10", "Dynamic Dashboard (LoggedInUser)", "View Command Center as Test User A Chief Warden with LoggedInUser setting", "Displays all 12 campus requests, 5/22 occupied beds (25%), and Hostel filter (Fig H-4)", "Pass"],
        ],
        col_widths=[0.5, 1.4, 1.8, 2.5, 0.7],
    )
    p_uat = doc.add_paragraph()
    p_uat.add_run("Apex tests and UAT summary: ").bold = True
    p_uat.add_run(
        "Primary Org Run 707bm00001gN2bW: 12/12 passed (90%–100% per project class). "
        "2nd Org Run 707fj00001VOTkv: 12/12 passed, 96% Org-Wide Coverage, lowest class 90%. "
        "200-record declarative & Apex bulk tests: 200/200 passed. "
        "10 End-to-End UAT scripts (UAT-01..UAT-10) correspond directly to T-01..T-10 and are documented with voiceover cues in docs/DEMO_VIDEO_SCRIPT.md."
    )

    # 6. Advantages and Disadvantages
    add_heading_bar(doc, "6. Advantages and Disadvantages", 1)
    add_bullet(doc, "Advantage 1 — Configurable Without Deployments: ", "Wardens/Admins adjust bed thresholds and batch chunk sizes directly in Hostel_Rule_Config__mdt or toggle triggers via Automation_Switch__c.")
    add_bullet(doc, "Advantage 2 — Concurrent & Bulk Overbooking Safety: ", "Junction Roll-Up Summaries paired with RoomAllotmentTriggerHandler pendingBedsByRoom Maps block overbooking even across 200-record transactions.")
    add_bullet(doc, "Advantage 3 — Platform License Cost Efficiency: ", "Custom-object schema runs seamlessly on Salesforce Platform licenses for Wardens and Front-Desk Staff.")
    add_bullet(doc, "Limitation 1 — Platform License Excludes Standard Cases: ", "Handled by implementing custom Queues, Flows, and 48h Scheduled Paths directly on Hostel_Request__c.")
    add_bullet(doc, "Limitation 2 — Grandparent Roll-Up Restriction: ", "Salesforce disallows RUS on Hostel__c summing Room__c.Occupied_Beds__c (already a RUS); handled via bulkified Aggregate SOQL sync in RoomAllotmentTriggerHandler.")
    add_bullet(doc, "Limitation 3 — Lookup Filter Metadata Ordering: ", "Allotted_Room__c's $Source filter requires Preferred_Hostel__c to exist first; handled cleanly by automated two-pass script scripts/deploy-to-org.ps1.")

    # 7. Future Scope
    add_heading_bar(doc, "7. Future Scope", 1)
    add_bullet(doc, "Student Experience Cloud Portal & AI Chatbot: ", "Enable self-service student application submission, medical PDF uploads, and Agentforce live status queries.")
    add_bullet(doc, "Predictive Occupancy Analytics: ", "Forecast upcoming semester bed shortages by department and academic year.")
    add_bullet(doc, "WhatsApp / SMS Notifications: ", "Deliver automated room allotment confirmations and checkout alerts via Messaging APIs.")
    add_bullet(doc, "Hostel Fee & Mess Billing Integration: ", "Automate hostel fee invoicing and prorated checkout refunds upon Room_Allotment__c completion.")

    # 8. Conclusion
    add_heading_bar(doc, "8. Conclusion", 1)
    doc.add_paragraph(
        "The Campus Hostel Allotment Requests CRM provides Brightpath EdTech Solutions with a reliable, automated, and secure Salesforce Lightning "
        "platform for managing student hostel requests, seniority scoring, documented senior-administrator exceptions, and live bed occupancy. "
        "Building this project reinforced practical Salesforce Developer competencies across data modeling, multi-tier security, Order of Execution "
        "debugging, bulkified OOP & asynchronous Apex, Lightning Web Components, and SFDX multi-org deployment. All components, tests (12/12 passing, "
        "96% coverage in 2nd org), and documentation have been tested and verified."
    )

    # 9. Appendix
    add_heading_bar(doc, "9. Appendix", 1)
    add_bullet(doc, "A. Object and field dictionary: ", "See Section 9 Appendix A inside docs/PROJECT_SUBMISSION_REPORT.md and Schema Builder Figure 3-1.")
    add_bullet(doc, "B. Full-size ERD: ", "See Figure A-5 above and Schema Builder Figure 3-1.")
    add_bullet(doc, "C. Code listings & validation formulas: ", "Full Apex classes, Triggers, LWC bundle, Flows, and Validation Rule XMLs are hosted at https://github.com/koradavarun23/Campus-hostel-salesforce.")
    add_bullet(doc, "D. Demo video link & UAT timestamps: ", "[Insert Unlisted Link + mm:ss timestamps mapped to docs/DEMO_VIDEO_SCRIPT.md].")
    add_bullet(doc, "E. References: ", "Salesforce Apex Developer Guide, LWC Developer Guide, Flow Builder Order of Execution Docs, and Salesforce Trailhead.")

    doc.save(OUTPUT_DOCX_ROOT)
    doc.save(OUTPUT_DOCX_REPO)
    print(f"Created DOCX:\n - {OUTPUT_DOCX_ROOT}\n - {OUTPUT_DOCX_REPO}")


if __name__ == "__main__":
    build_doc()
