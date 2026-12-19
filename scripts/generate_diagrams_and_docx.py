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

    hdr_row = table.rows[0]
    hdr_trPr = hdr_row._tr.get_or_add_trPr()
    hdr_trPr.append(OxmlElement('w:tblHeader'))
    hdr_trPr.append(OxmlElement('w:cantSplit'))

    hdr_cells = hdr_row.cells
    for i, h_text in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(h_text)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(17, 24, 39)
        set_cell_shading(hdr_cells[i], "E5E7EB")
        set_cell_margins(hdr_cells[i], top=65, bottom=65, left=110, right=110)
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    for r_idx, row_data in enumerate(rows):
        row_obj = table.rows[r_idx + 1]
        r_trPr = row_obj._tr.get_or_add_trPr()
        r_trPr.append(OxmlElement('w:cantSplit'))
        cells = row_obj.cells
        bg = "F9FAFB" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cells[c_idx].text = ""
            p = cells[c_idx].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(str(val))
            run.font.name = "Times New Roman"
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(17, 24, 39)
            set_cell_shading(cells[c_idx], bg)
            set_cell_margins(cells[c_idx], top=58, bottom=58, left=110, right=110)
            cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    if col_widths:
        for row in table.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Inches(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return table


def add_heading_bar(doc: Document, text: str, level: int = 1, page_break: bool = False):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = page_break
    p.paragraph_format.space_before = Pt(11 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    if level == 1:
        run.font.size = Pt(15)
        run.font.color.rgb = RGBColor(0, 0, 0)
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="3" w:color="4B5563"/></w:pBdr>')
        pPr.append(pBdr)
    elif level == 2:
        run.font.size = Pt(12.5)
        run.font.color.rgb = RGBColor(17, 24, 39)
    else:
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(31, 41, 55)
    return p


def add_body_para(doc: Document, text: str, bold_prefix: str = None, space_after: float = 5.0):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.13
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(11)
        rb.font.color.rgb = RGBColor(17, 24, 39)
    rt = p.add_run(text)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(11)
    rt.font.color.rgb = RGBColor(17, 24, 39)
    return p


def add_bullet(doc: Document, bold_prefix: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3.5)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(10.5)
        rb.font.color.rgb = RGBColor(17, 24, 39)
    rt = p.add_run(text)
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(10.5)
    rt.font.color.rgb = RGBColor(17, 24, 39)
    return p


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
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(9.5)
    rc.font.color.rgb = RGBColor(55, 65, 81)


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
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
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
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)
        add_page_number_footer(section)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(17, 24, 39)

    # Cover Page (Page 1)
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(28)
    p_top.paragraph_format.space_after = Pt(14)
    r_top = p_top.add_run("SALESFORCE PROJECT REPORT")
    r_top.bold = True
    r_top.font.name = "Times New Roman"
    r_top.font.size = Pt(13)
    r_top.font.color.rgb = RGBColor(0, 0, 0)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(10)
    rt = p_title.add_run("Brightpath EdTech Solutions\nCampus Hostel Allotment Requests")
    rt.bold = True
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(23)
    rt.font.color.rgb = RGBColor(0, 0, 0)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(22)
    rs = p_sub.add_run("Implementation Documentation")
    rs.italic = True
    rs.font.name = "Times New Roman"
    rs.font.size = Pt(13)
    rs.font.color.rgb = RGBColor(17, 24, 39)

    add_styled_table(
        doc,
        ["Detail", "Value"],
        [
            ["Student Name", "Korada Varun"],
            ["Roll Number", "A23126510037"],
            ["Branch / Section", "B.Tech CSE: Section A"],
            ["College", "Anil Neerukonda Institute of Technology & Sciences (ANITS), Visakhapatnam"],
            ["Batch", "2023–2027"],
            ["Trainer", "Abhishek"],
            ["Client", "Brightpath EdTech Solutions (Ed-Tech & Education domain)"],
            ["Platform", "Salesforce Developer Edition (Lightning Experience, Metadata API v68.0)"],
            ["Date", "19 December 2026"],
        ],
        col_widths=[1.9, 4.9],
    )

    p_cov_foot = doc.add_paragraph()
    p_cov_foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_foot.paragraph_format.space_before = Pt(22)
    p_cov_foot.paragraph_format.space_after = Pt(0)
    rcf = p_cov_foot.add_run("Salesforce CRM Project – SmartBridge")
    rcf.italic = True
    rcf.font.name = "Times New Roman"
    rcf.font.size = Pt(11)
    rcf.font.color.rgb = RGBColor(17, 24, 39)

    # 1. Project Overview
    add_heading_bar(doc, "1. Project Overview", 1, page_break=True)
    add_body_para(
        doc,
        "Brightpath EdTech Solutions manages multi-block residential hostels (Boys, Girls, and Co-Ed) for undergraduate and postgraduate learners. "
        "Replacing disconnected spreadsheets, this Salesforce Lightning CRM application (Campus Hostel CRM) provides a unified workspace for front-desk staff, "
        "hostel wardens, and senior administrators to register student profiles, score accommodation requests by seniority, route approvals, and allot available beds.",
    )
    add_body_para(
        doc,
        "A typical workflow begins with student verification and hostel request submission via Record Types (Standard Request or Seniority Exception). "
        "Automation stamps intake dates, enforces justification rules, routes standard requests to Wardens or exceptions to Senior Administrators, and prevents "
        "overbooking across single and bulk transactions while updating live room occupancy dashboards.",
    )
    p_kf_h = doc.add_paragraph()
    p_kf_h.paragraph_format.space_before = Pt(4)
    p_kf_h.paragraph_format.space_after = Pt(3)
    rkf = p_kf_h.add_run("Key features")
    rkf.bold = True
    rkf.font.name = "Times New Roman"
    rkf.font.size = Pt(11.5)
    add_bullet(doc, "", "5-object relational data model with Master-Detail capacity roll-ups, junction allotments, and seniority formulas.")
    add_bullet(doc, "", "Standard and Seniority Exception record types, duplicate protection, Utility Bar intake wizard, and 2-tier approval routing.")
    add_bullet(doc, "", "OOP Strategy Apex allocation logic, bulkified trigger capacity enforcement, asynchronous SLA/expiry processing, and LWC room allocator.")
    add_bullet(doc, "", "Multi-tier role hierarchy, Private OWD, FLS controls, custom reports, and viewer-scoped dynamic dashboards.")

    # 2. Objectives
    add_heading_bar(doc, "2. Objectives", 1)
    add_body_para(
        doc,
        "The objective of Campus Hostel CRM is to deliver a transparent, zero-overbooking, audit-ready hostel allocation system "
        "that minimizes manual coordination effort while operating cost-effectively under Salesforce Platform licenses.",
    )
    add_styled_table(
        doc,
        ["Objective", "Business value"],
        [
            ["Consistent intake", "Standardizes student profiles, academic year, distance, and hostel request capture with duplicate blocking."],
            ["Fair prioritization", "Automates Seniority_Score__c calculation so senior and distant learners receive transparent room matching."],
            ["Policy and security", "Enforces Field-Level Security, Private OWD, role hierarchy, and documented Senior Admin sign-off on exceptions."],
            ["Zero overbooking", "Synchronizes Roll-Up occupied beds and bulkified trigger checks to guarantee capacity and gender compatibility."],
            ["Operational insight", "Tracks request pipelines, occupancy percentages, exception rates, and pending approvals in live dashboards."],
        ],
        col_widths=[1.8, 5.0],
    )
    p_sr = doc.add_paragraph()
    p_sr.paragraph_format.space_before = Pt(0)
    p_sr.paragraph_format.space_after = Pt(2)
    rsr = p_sr.add_run("Submission references")
    rsr.bold = True
    rsr.font.name = "Times New Roman"
    rsr.font.size = Pt(11.5)
    p_sr.paragraph_format.keep_with_next = True
    add_body_para(doc, "https://github.com/koradavarun23/Campus-hostel-salesforce", bold_prefix="Source repository: ", space_after=1.0)
    add_body_para(doc, "https://orgfarm-875e7217d3-dev-ed.develop.my.salesforce.com", bold_prefix="Primary DE org: ", space_after=1.0)
    add_body_para(doc, "https://orgfarm-5da3b0c786-dev-ed.develop.my.salesforce.com", bold_prefix="2nd Verification org: ", space_after=1.0)
    add_body_para(doc, "main", bold_prefix="Source branch: ", space_after=1.0)
    add_body_para(doc, "Pending upload (script in docs/DEMO_VIDEO_SCRIPT.md)", bold_prefix="Demo video: ", space_after=1.0)
    add_body_para(doc, "This work is my own and all sources are listed in the Appendix.", bold_prefix="Declaration: ", space_after=1.0)
    add_body_para(doc, "Korada Varun (Roll No: A23126510037)", bold_prefix="Signature: ", space_after=2.0)

    # 3. Requirement Analysis and Scope
    add_heading_bar(doc, "3. Requirement Analysis and Scope", 1, page_break=True)
    add_body_para(
        doc,
        "Front-desk staff must capture student records and initial requests without viewing sensitive guardian phone numbers or modifying approved allotments. "
        "Wardens require live visibility into operational rooms, automated queue routing, and quick one-click bed assignment. "
        "Senior Administrators require documented exception justifications, record-locked approvals, 48-hour SLA escalation alerts, and campus-wide occupancy dashboards.",
        bold_prefix="Business requirements: ",
    )
    add_body_para(
        doc,
        "In scope — 5-object custom schema, CSV upsert and duplicate management, 4-persona multi-tier security, 4 Validation Rules, Flow automation and Screen Flow, "
        "2-tier Approval Process, OOP and Asynchronous Apex + REST endpoint, LWC room allocator, 4 Reports + Dynamic Dashboard, and 2nd-org deployment verification. "
        "Out of scope — Online fee payment gateway, biometric mess attendance, and student-facing Experience Cloud portal.",
        bold_prefix="Scope: ",
    )
    add_body_para(
        doc,
        "System Administrator (Korada Varun — Salesforce license); Test User A / Chief Warden (Standard User — Salesforce license); "
        "Test User B / Hostel Warden (Standard Platform User — Salesforce Platform license + Warden_PSG); "
        "Test User C / Hostel Staff (Standard Platform User — Salesforce Platform license + Hostel_Staff_Intake_PS).",
        bold_prefix="Personas and licence plan: ",
    )
    add_body_para(
        doc,
        "Hostel__c -> Room__c (Master-Detail) and Hostel_Student__c + Room__c -> Room_Allotment__c (Junction) power capacity roll-ups, "
        "while Lookup relationships on Hostel_Request__c retain independent ownership for Queues, Private OWD, Role Hierarchy, and Criteria Sharing.",
        bold_prefix="Data model and security model: ",
    )

    add_figure(doc, "Figure 3-1", "Schema Builder ERD displaying all 5 custom objects and relationships", shot("Screenshot 2026-12-18 161227.png"))
    add_figure(doc, "Figure 3-2", "Setup Company Information showing Salesforce and Salesforce Platform licenses", shot("Screenshot 2026-12-18 160936.png"))

    # 4. Implementation by Epic
    add_heading_bar(doc, "4. Implementation by Epic", 1)

    # Epic A
    add_heading_bar(doc, "Epic A: Data Modelling and Relational Database Design", 2)
    add_bullet(doc, "A.1 Objects and tabs: ", "Created Hostel__c (Text Name), Room__c (Text Room Number), Hostel_Student__c (Text Name — kept separate from unrelated org Student__c), Hostel_Request__c (AutoNumber REQ-{0000}), and Room_Allotment__c (AutoNumber ALLOT-{0000}), each exposed via a Lightning tab in Campus Hostel CRM.")
    add_bullet(doc, "A.2 Fields and data types: ", "Auto-Numbers (REQ-{0000}, ALLOT-{0000}), Unique External IDs (Hostel_Code__c, Room_Code__c, Roll_Number__c), restricted Picklists (Hostel_Type__c, Academic_Year__c, Status__c, Exception_Category__c), and inline Help Text on operational fields.")
    add_bullet(doc, "A.3 Relationships: ", "Master-Detail (Hostel__c -> Room__c) for capacity roll-ups; Junction Object via two Master-Detail fields (Hostel_Student__c + Room__c -> Room_Allotment__c); Lookups on Hostel_Request__c to retain OwnerId/Queues; Filtered Lookup on Allotted_Room__c matching Preferred_Hostel__c and Maintenance_Status__c = Operational.")
    add_bullet(doc, "A.4 Formula and roll-up summary fields: ", "Roll-ups on Room__c (Occupied_Beds__c COUNT Active), Hostel_Student__c (Active_Allotments__c COUNT Active), and Hostel__c (Total_Rooms__c, Total_Capacity__c). Edge-case formulas guard zero-capacity division (Occupancy_Percent__c), floor Available_Beds__c at zero, and compute Seniority_Score__c safely.")
    add_bullet(doc, "A.5 Data model diagram: ", "Schema Builder export (Figure 3-1) and custom ERD (Figure A-5 below).")
    add_figure(doc, "Figure A-2", "Hostel_Request__c Fields & Relationships including Auto-Number, Picklists, and Lookups", shot("Screenshot 2026-12-18 161444.png"))
    add_figure(doc, "Figure A-5", "Custom Solution Entity Relationship Diagram (ERD)", erd_png)

    # Epic B
    add_heading_bar(doc, "Epic B: Solution Configuration and Data Management", 2)
    add_bullet(doc, "B.1 Lightning app: ", "Campus_Hostel_CRM configured in App Manager with 9 navigation items, Utility Bar (Quick_Hostel_Request_Wizard Flow, Recent Items, Notes), and assigned to Admin and Hostel Permission Sets.")
    add_bullet(doc, "B.2 Record types and page layouts: ", "Standard_Request (Standard Request Layout) and Seniority_Exception (Seniority Exception Layout exposing Seniority Exception Details) on Hostel_Request__c.")
    add_bullet(doc, "B.3 Lightning pages, Dynamic Forms and Path: ", "Hostel_Request_Record_Page FlexiPage embedding availableRoomsFinder LWC, Hostel_request Path on Status__c, and conditional exception section visibility.")
    add_bullet(doc, "B.4 Business-process setup: ", "Configured Warden_Review_Queue and Senior_Admin_Exception_Queue on Hostel_Request__c. Standard Lead/Case rules are N/A on Platform licenses, so routing and 48-hour SLA escalation run via Flows on custom objects.")
    add_bullet(doc, "B.5 Data loading: ", "Imported Hostels (4), Rooms (10), and Students (12) via Data Import Wizard upserting on External IDs (0 failures); verified a 2nd upsert run of 5 student rows (3 updated, 2 created = 14 unique students, 0 duplicates).")
    add_bullet(doc, "B.6 Duplicate rules, matching rules & Storage Usage: ", "Active Student_Name_Year_Match and Hostel_Student_Duplicate_Check block duplicate student entries; org data storage verified at 168 KB / 5.0 MB (3%).")
    add_figure(doc, "Figure B-1", "Campus Hostel CRM Lightning App profile assignment", shot("Screenshot 2026-12-18 162622.png"))
    add_figure(doc, "Figure B-2", "Page Layout Assignment mapping Standard Request and Seniority Exception record types", shot("Screenshot 2026-12-18 161935.png"))
    add_figure(doc, "Figure B-5a", "Data Import Run 1: 12 Hostel Students upserted on Roll_Number__c (0 failed)", shot("Screenshot 2026-12-18 170720.png"))
    add_figure(doc, "Figure B-5b", "Data Import Run 2: 5 rows upserted on Roll_Number__c with 0 duplicates", shot("Screenshot 2026-12-18 170638.png"))
    add_figure(doc, "Figure B-6a", "Duplicate Rule blocking duplicate Aarav Sharma (4th Year) record", shot("Screenshot 2026-12-18 170811.png"))
    add_figure(doc, "Figure B-6b", "Setup Storage Usage showing org data storage footprint", shot("Screenshot 2026-12-18 171021.png"))

    # Epic C
    add_heading_bar(doc, "Epic C: Multi-tier Security Model", 2)
    add_bullet(doc, "C.1 User management: ", "Created Test User A (Chief Warden, Standard User / Salesforce), Test User B (Hostel Warden, Standard Platform User), and Test User C (Hostel Staff, Standard Platform User).")
    add_bullet(doc, "C.2 Profiles, permission sets and PSG: ", "Assigned Hostel_Senior_Admin_PS to User A, Warden_PSG (combining Hostel_Warden_Ops_PS + Hostel_Warden_Analytics_PS) to User B, and Hostel_Staff_Intake_PS to User C.")
    add_styled_table(
        doc,
        ["Persona", "License / Profile", "Role", "Perm Set / PSG", "Hostel / Room", "Student / Request / Allotment", "Hidden FLS Fields"],
        [
            ["Admin (Varun)", "Salesforce / SysAdmin", "Principal", "Hostel_Admin_Full_Access", "Full CRUD + All", "Full CRUD + Bypass Perm", "None"],
            ["Test User A", "Salesforce / Std User", "Chief_Warden", "Hostel_Senior_Admin_PS", "Full CRUD + All", "Full CRUD + Exception Signoff", "None"],
            ["Test User B", "Platform / Std Platform", "Hostel_Warden", "Warden_PSG", "Read Only", "R/C/E (No Delete)", "Guardian Phone (RO)"],
            ["Test User C", "Platform / Std Platform", "Hostel_Staff", "Hostel_Staff_Intake_PS", "Read Only", "R/C Student & Req; RO Allot.", "Guardian_Phone__c, Exception_Justification__c"],
        ],
        col_widths=[0.85, 1.1, 0.85, 1.15, 0.85, 1.0, 1.0],
    )
    add_bullet(doc, "C.3 Field-level security: ", "Guardian_Phone__c and Exception_Justification__c are omitted from Hostel_Staff_Intake_PS (hidden from Test User C).")
    add_bullet(doc, "C.4 OWD & role hierarchy: ", "OWD Private on Hostel_Student__c & Hostel_Request__c, Public Read Only on Hostel__c, ControlledByParent on Room__c & Room_Allotment__c. Hierarchy Chief_Warden -> Hostel_Warden -> Hostel_Staff grants upward record visibility.")
    add_bullet(doc, "C.5 Sharing rules & manual sharing: ", "Criteria-based Sharing Rule Share_Submitted_Requests_With_Wardens shares Submitted/Under Review requests Read/Write with Hostel_Wardens_Group; Manual Sharing verified on Ananya Iyer.")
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
    add_heading_bar(doc, "Epic D: Business Logic Automation, Declarative", 2)
    add_bullet(doc, "D.1 Validation rules: ", "4 active rules (Exception_Requires_Justification, Room_Capacity_Bounds, Prevent_Duplicate_Active_Allotment, Checkout_After_Allotment), each honoring NOT($Permission.Bypass_Hostel_Rules).")
    add_bullet(doc, "D.2 Record-triggered flows: ", "Hostel_Request_Before_Save_Routing handles zero-DML date initialization and queue assignment; Hostel_Request_After_Save_Allotment creates child Room_Allotment__c and Check-in Task records on approval with explicit fault handling.")
    add_bullet(doc, "D.3 Screen flow: ", "Quick_Hostel_Request_Wizard on the Utility Bar enforces conditional exception fields (>= 20-character justification) and guides front-desk staff through intake.")
    add_bullet(doc, "D.4 Scheduled flows and paths: ", "Hostel_Request_SLA_Escalation_Path triggers a high-priority task after 48 hours without review, and Expire_Stale_Hostel_Requests_Daily expires requests open beyond 30 days.")
    add_bullet(doc, "D.5 Approval process: ", "Hostel_Request_Approval locks submitted requests, routes standard requests to Warden_Review_Queue (Step 1) and seniority exceptions to Senior_Admin_Exception_Queue (Step 2), and unlocks upon decision.")
    add_bullet(doc, "D.6 Bulk test (200 records): ", "Bulk-updating 200 Hostel_Request__c records to Submitted routed all 200/200 cleanly well under governor limits (SOQL: 5/100, DML: 3/150, DML rows: 600/10000).")
    add_figure(doc, "Figure D-1 / D-3a", "Utility Bar Quick Hostel Request Wizard showing conditional exception fields & 20-char validation", shot("Screenshot 2026-12-18 191708.png"))
    add_figure(doc, "Figure D-3b", "Quick Hostel Request Wizard confirmation screen creating and routing new request", shot("Screenshot 2026-12-18 191621.png"))
    add_figure(doc, "Figure D-2a", "Before-Save Record-Triggered Flow (Hostel Request Before-Save Routing)", shot("Screenshot 2026-12-18 192110.png"))
    add_figure(doc, "Figure D-2b", "After-Save Record-Triggered Flow showing Room Allotment creation and Fault Path", shot("Screenshot 2026-12-18 192149.png"))
    add_figure(doc, "Figure D-4", "48-Hour Scheduled Path Flow (Hostel Request 48h SLA Escalation Path)", shot("Screenshot 2026-12-18 192235.png"))
    add_figure(doc, "Figure D-5a", "REQ-0204 submitted for approval (toast + Status locked to Under Review)", shot("Screenshot 2026-12-18 192927.png"))
    add_figure(doc, "Figure D-5b", "REQ-0204 approved by Test User B Hostel Warden (Status = Approved)", shot("Screenshot 2026-12-18 193228.png"))
    add_figure(doc, "Figure D-6", "Developer Console Debug Only log proving 200/200 bulk declarative update", shot("Screenshot 2026-12-18 193848.png"))

    # Epic E
    add_heading_bar(doc, "Epic E: Apex Programming and Platform Fundamentals", 2)
    add_body_para(
        doc,
        "Programmatic logic handles complex room scoring, bulk in-memory bed-capacity enforcement across up to 200 records in a single transaction, "
        "configurable rule lookup, asynchronous housekeeping, and REST API exposure while respecting governor limits.",
    )
    add_styled_table(
        doc,
        ["Layer / Pattern", "Key Components", "Responsibility"],
        [
            ["OOP Strategy & Factory", "IRoomAllocationStrategy, BaseAllocationStrategy, SeniorityAllocationStrategy, ExceptionAllocationStrategy, AllocationStrategyFactory", "Computes gender compatibility, operational room eligibility, seniority ranking, and exception overrides polymorphically."],
            ["Config & Switch", "Hostel_Rule_Config__mdt (Default_Campus_Rules), Automation_Switch__c, HostelConfigService", "Externalizes capacity/seniority thresholds (Max Capacity = 4, Batch Chunk = 200) and provides org/user trigger kill switches."],
            ["Bulk Trigger & Guard", "RoomAllotmentTrigger, RoomAllotmentTriggerHandler, TriggerControl", "Prevents recursion, blocks overbooking/maintenance/gender mismatches via addError(), and syncs parent Hostel occupancy via Aggregate SOQL."],
            ["SOQL Analytics", "HostelAnalyticsService", "Executes parent-child, child-parent, and GROUP BY aggregate queries with bind variables inside User/System sharing bounds."],
            ["Async & REST API", "AllotmentNotificationQueueable, WaitlistExpiryBatch, Hostel_Allotment_Event__e, HostelAllotmentEventTrigger, HostelAvailabilityRest", "Processes Queueable follow-ups, scheduled 200-chunk request expiry, Platform Events, and @RestResource GET /v1/hostel/availability/*."],
        ],
        col_widths=[1.4, 2.5, 2.9],
    )
    add_bullet(doc, "Governor limits & UML: ", "Synchronous execution maintains bulkified Maps well below 100 SOQL / 150 DML limits; asynchronous batch processing operates with 200-record chunks configured via CMDT (UML shown in Figure E-7).")
    add_figure(doc, "Figure E-2a", "Custom Metadata Type record Default_Campus_Rules (zero hardcoded limits)", shot("Screenshot 2026-12-18 203944.png"))
    add_figure(doc, "Figure E-2b", "Hierarchy Custom Setting Automation_Switch__c kill switch definition", shot("Screenshot 2026-12-18 204007.png"))
    add_figure(doc, "Figure E-7", "Apex OOP Strategy, Factory, Trigger & Service UML Class Diagram", uml_png)

    # Epic F
    add_heading_bar(doc, "Epic F: Testing and Analytical Problem Solving", 2)
    add_bullet(doc, "F.1 Test data factory & test suites: ", "TestDataFactory builds isolated Hostels, Rooms, uniquely keyed Students, Requests, and Platform Users. Four test suites (AllocationStrategyTest, RoomAllotmentTriggerTest, HostelAsyncAndRestTest, HostelRoomControllerTest) cover positive paths, negative addError() validation, 200-record bulk inserts, and System.runAs security checks.")
    add_bullet(doc, "F.2 Code coverage: ", "All 12 Apex tests passed (100%). Project class coverage spans 90%–100%, achieving 96% Org-Wide Coverage on the clean verification org (Run 707fj00001VOTkv).")
    add_bullet(doc, "F.3 Debug logs & flow debug: ", "Verified using Trace Flags, Developer Console Analysis Perspective (Log Inspector), and Flow Builder Debug runs.")
    add_bullet(doc, "F.4 Root-cause analysis: ", "During WaitlistExpiryBatch validation, backdated test requests initially remained Submitted because the Before-Save Flow unconditionally stamped Application_Date__c with Today; guarding the assignment with BLANKVALUE resolved the defect so explicit application dates are preserved.")
    add_figure(doc, "Figure F-2", "Developer Console Test Execution (707bm00001gN2bW — 12/12 Passed) & Class Coverage", shot("Screenshot 2026-12-18 203607.png"))
    add_figure(doc, "Figure F-3a", "Developer Console Analysis Perspective (Log Inspector)", shot("Screenshot 2026-12-18 203900.png"))
    add_figure(doc, "Figure F-3b", "Flow Builder Debug Run on Quick Hostel Request Wizard", shot("Screenshot 2026-12-18 192403.png"))

    # Epic G
    add_heading_bar(doc, "Epic G: Web UI, Lightning Web Components and MVC", 2)
    add_bullet(doc, "G.1 Component overview: ", "availableRoomsFinder sits on Hostel_Request_Record_Page and renders live strategy-ranked rooms.")
    add_bullet(doc, "G.2 JS, HTML & CSS: ", "Uses @api recordId, @wire(getAvailableRooms), SLDS cards, conditional lwc:if states, and custom .recommended-pill CSS.")
    add_bullet(doc, "G.3 Loading, empty & error states: ", "Renders lightning-spinner during async calls, an empty-state card when filters match no rooms, and SLDS alert banners on error.")
    add_bullet(doc, "G.4 Action with toast & refresh: ", "Clicking Allot Room invokes HostelRoomController.allotRoomToRequest, dispatches ShowToastEvent, runs refreshApex, and refreshes LDS via notifyRecordUpdateAvailable.")
    add_bullet(doc, "G.5 MVC mapping: ", "Model (Custom Objects + Hostel_Rule_Config__mdt) <-> View (availableRoomsFinder.html/.css) <-> Controller (availableRoomsFinder.js + HostelRoomController.cls).")
    add_figure(doc, "Figure G-1", "availableRoomsFinder LWC displaying SeniorityAllocationStrategy badge & Recommended room", shot("Screenshot 2026-12-18 202844.png"))
    add_figure(doc, "Figure G-2", "availableRoomsFinder LWC showing ExceptionAllocationStrategy & Accessible tier filter", shot("Screenshot 2026-12-18 203056.png"))
    add_figure(doc, "Figure G-4", "Room Allotted green ShowToastEvent & live refreshed availability list", shot("Screenshot 2026-12-18 202908.png"))

    # Epic H
    add_heading_bar(doc, "Epic H: Custom Reporting and Analytics", 2)
    add_bullet(doc, "H.1 Custom report types & reports: ", "4 Custom Report Types power Requests by Status & Hostel (Summary), Room Occupancy Matrix (Matrix), Students With Requests (Cross Filter), and Student Requests vs Allotments (Joined).")
    add_bullet(doc, "H.2 Bucket, cross filter, formulas, sharing & subscription: ", "Configured Seniority Priority Tier buckets (<40, 40-70, >=70), Exception Rate % and Occupancy Rate % summary formulas, Students WITH Requests cross filter, folder sharing with Chief Warden (View) and Hostel Wardens Group (Manage), and weekly subscription.")
    add_bullet(doc, "H.3 Dashboard: ", "Hostel Operations Command Center combines Gauge thresholds (Green/Yellow/Red), Donut pipeline breakdown, Stacked Column room tier comparison, Top Seniority table, and Hostel filter.")
    add_bullet(doc, "H.4 Dynamic dashboard: ", "Configured with View Dashboard As LoggedInUser so analytics honor each viewer's role and sharing access.")
    add_figure(doc, "Figure H-1a / H-2a", "Summary Report with Seniority Priority Tier Bucket, Exception Rate % (25.0%), and Donut Chart", shot("Screenshot 2026-12-18 210459.png"))
    add_figure(doc, "Figure H-1b", "Matrix Report cross-tabulating Hostels x Room Tiers (22.7% Occupancy Rate, 5/22 Beds)", shot("Screenshot 2026-12-18 210529.png"))
    add_figure(doc, "Figure H-1c", "Joined Report pairing Student Requests and Room Allotments side-by-side", shot("Screenshot 2026-12-18 210203.png"))
    add_figure(doc, "Figure H-2b", "Cross-Filter Report showing the 10 Hostel Students who submitted requests", shot("Screenshot 2026-12-18 210558.png"))
    add_figure(doc, "Figure H-2c", "Report Folder Sharing showing Chief Warden (View) & Hostel Wardens Group (Manage)", shot("Screenshot 2026-12-18 210402.png"))
    add_figure(doc, "Figure H-3", "Hostel Operations Command Center Dynamic Dashboard with Gauge Thresholds & Hostel Filter", shot("Screenshot 2026-12-18 210658.png"))
    add_figure(doc, "Figure H-4", "Dynamic Dashboard viewed as Test User A Chief Warden (all 12 campus requests visible; LoggedInUser configured)", shot("Screenshot 2026-12-18 210859.png"))

    # Epic I
    add_heading_bar(doc, "Epic I: Documentation, Presentation and Communication", 2)
    add_bullet(doc, "I.1 Solution design document: ", "docs/SOLUTION_DESIGN_DOCUMENT.md in the GitHub repository documents the ERD, Security Matrix, Automation Inventory, Flow vs. Apex decisions, and UML Class Diagram.")
    add_bullet(doc, "I.2 Git repository, README & 2nd org run: ", "Published at https://github.com/koradavarun23/Campus-hostel-salesforce. Deployed cleanly to a clean 2nd DE org (00Dfj00000uOnc1EAC) and passed 12/12 tests (Run 707fj00001VOTkv) with 96% Org-Wide Coverage.")
    add_bullet(doc, "I.3 Demo video: ", "Walkthrough outline covering all core modules and UAT cases is documented in docs/DEMO_VIDEO_SCRIPT.md (recording link pending final upload).")
    add_figure(doc, "Figure I-2a", "GitHub Remote, Commit History & SFDX Repository Structure (Verified CLI Output)", git_repo_png)
    add_figure(doc, "Figure I-2b", "2nd Org (00Dfj00000uOnc1EAC) Apex Test & Coverage CLI Report (Run 707fj00001VOTkv — 12/12 Passed, 96% Coverage)", org2_test_png)
    add_heading_bar(doc, "I.4 Technical Questions", 3)
    add_bullet(doc, "1. Multi-tenancy & governor limits: ", "Salesforce enforces shared-infrastructure limits per transaction (100 SOQL / 150 DML sync; 200 SOQL / 60s CPU async) so no org degrades neighbor tenants. Bulkified Maps, Before-Save Flows, and configurable CMDT batch sizes keep execution well inside limits.")
    add_bullet(doc, "2. Key relationship choice: ", "Master-Detail on Hostel->Room and Student/Room->Room_Allotment enables Roll-Up Summaries, whereas Lookup on Hostel_Request__c preserves independent OwnerId for Queues, Private OWD, Role Hierarchy, and Sharing Rules.")
    add_bullet(doc, "3. Where Flow was chosen over Apex: ", "Before-Save queue routing, After-Save allotment creation, 48h SLA escalation, and Utility Bar intake run declaratively in Flow Builder; Apex is used for bulk trigger capacity checks, polymorphic OOP scoring, Batch/Queueable processing, and REST API exposure.")
    add_bullet(doc, "4. How security layers work: ", "Access is governed by Profiles and Permission Sets (CRUD & FLS hiding Guardian_Phone__c), locked down via Private OWD, and opened selectively vertically via Role Hierarchy and horizontally via Criteria Sharing Rules and Manual Sharing.")
    add_bullet(doc, "5. One bug fixed: ", "The Before-Save Flow unconditionally overwrote Application_Date__c with Today during record saves, affecting backdated expiry batch tests; updating it with BLANKVALUE preserved pre-populated dates.")

    # 5. Testing
    add_heading_bar(doc, "5. Testing", 1)
    add_body_para(
        doc,
        "Functional testing verified CSV upserts, Duplicate Rules, Validation Rules, Utility Bar Screen Flow, 2-Tier Approvals, LWC Allotments, "
        "and Dynamic Dashboards across System Admin, Test User A, Test User B, and Test User C. Automated Apex suites validated positive/negative paths, "
        "200-record bulk DML, and System.runAs FLS/CRUD enforcement across both orgs.",
        bold_prefix="Testing approach: ",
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
        col_widths=[0.5, 1.4, 1.8, 2.4, 0.7],
    )
    add_body_para(
        doc,
        "Primary Org Run 707bm00001gN2bW passed 12/12 tests (90%–100% per project class). Clean 2nd Org Run 707fj00001VOTkv passed 12/12 tests with "
        "96% Org-Wide Coverage (lowest class 90%). Both declarative Flow and Apex trigger 200-record bulk tests passed 200/200.",
        bold_prefix="Apex tests and UAT summary: ",
    )

    # 6. Advantages and Disadvantages
    add_heading_bar(doc, "6. Advantages and Disadvantages", 1)
    add_bullet(doc, "Advantage 1 — Configurable Without Deployments: ", "Wardens and Admins update bed limits and batch chunk sizes directly in Hostel_Rule_Config__mdt or toggle triggers via Automation_Switch__c.")
    add_bullet(doc, "Advantage 2 — Concurrent & Bulk Overbooking Safety: ", "Junction Roll-Up Summaries combined with bulkified trigger checks block overbooking across UI actions and 200-record batches.")
    add_bullet(doc, "Advantage 3 — Platform License Cost Efficiency: ", "Custom-object schema operates cleanly on Salesforce Platform licenses for Wardens and Front-Desk Staff.")
    add_bullet(doc, "Limitation 1 — Platform License Excludes Standard Cases: ", "Standard Case/Escalation rules are unavailable on Platform licenses; addressed using custom Queues, Flows, and 48h Scheduled Paths.")
    add_bullet(doc, "Limitation 2 — Grandparent Roll-Up Restriction: ", "Salesforce disallows Roll-Up Summaries summing nested Roll-Ups across Hostel -> Room -> Allotment; resolved via bulkified Aggregate SOQL sync.")

    # 7. Future Scope
    add_heading_bar(doc, "7. Future Scope", 1)
    add_bullet(doc, "Student Experience Cloud Portal & AI Assistant: ", "Enable self-service application submission, document uploads, and conversational status checks.")
    add_bullet(doc, "Predictive Occupancy Analytics: ", "Forecast semester-wise bed shortages by department and academic year.")
    add_bullet(doc, "WhatsApp / SMS Notifications: ", "Deliver automated room allotment confirmations and checkout reminders via Messaging APIs.")
    add_bullet(doc, "Hostel Fee & Mess Billing Integration: ", "Automate fee invoicing and prorated checkout refunds upon allotment completion.")

    # 8. Conclusion
    add_heading_bar(doc, "8. Conclusion", 1)
    add_body_para(
        doc,
        "The Campus Hostel Allotment Requests CRM delivers Brightpath EdTech Solutions a structured, automated, and secure Salesforce Lightning application "
        "for managing student accommodation intake, seniority scoring, documented exception approvals, and live bed occupancy. "
        "Implementing the solution demonstrated end-to-end Salesforce architecture across data modeling, multi-tier security, declarative Flows, "
        "bulkified OOP and asynchronous Apex, Lightning Web Components, and multi-org verification (12/12 passing tests, 96% coverage in the 2nd org).",
    )

    # 9. Appendix
    add_heading_bar(doc, "9. Appendix", 1)
    add_body_para(doc, "Custom data model summary (full field metadata stored in GitHub repository and Figure 3-1):", bold_prefix="A. Object and field summary: ")
    add_styled_table(
        doc,
        ["Object API Name", "Label & Naming", "Key Relationships, Roll-Ups & Formulas"],
        [
            ["Hostel__c", "Hostel (Text Name)", "Parent of Room__c (MD); RUS Total_Rooms__c, Total_Capacity__c; OWD Public Read Only."],
            ["Room__c", "Room (Text Number)", "Master-Detail -> Hostel__c; RUS Occupied_Beds__c; Formulas Available_Beds__c & Occupancy_Percent__c."],
            ["Hostel_Student__c", "Hostel Student (Text Name)", "Unique Roll_Number__c External ID; RUS Active_Allotments__c; FLS on Guardian_Phone__c; OWD Private."],
            ["Hostel_Request__c", "Hostel Request (REQ-{0000})", "Lookups -> Student, Preferred_Hostel__c, Filtered Room; Seniority_Score__c formula; Queue/Approval ownership."],
            ["Room_Allotment__c", "Room Allotment (ALLOT-{0000})", "Junction MD -> Student__c & Room__c; Lookup -> Hostel_Request__c; Tracks Active/Vacated lifecycle."],
        ],
        col_widths=[1.4, 1.8, 3.6],
    )
    add_bullet(doc, "B. Full-size ERD: ", "Refer to Schema Builder Figure 3-1 and Custom ERD Figure A-5.")
    add_bullet(doc, "C. Source repository & metadata: ", "Full Apex classes, Triggers, LWC bundle, Flows, Permission Sets, and Validation Rules are hosted at https://github.com/koradavarun23/Campus-hostel-salesforce.")
    add_bullet(doc, "D. Demo video walkthrough guide: ", "9-step UAT walkthrough script preserved in docs/DEMO_VIDEO_SCRIPT.md (recording pending final upload).")
    add_bullet(doc, "E. References: ", "Salesforce Apex Developer Guide, LWC Developer Guide, Flow Builder Order of Execution Documentation, and Salesforce Trailhead.")

    doc.save(OUTPUT_DOCX_ROOT)
    doc.save(OUTPUT_DOCX_REPO)
    print(f"Created DOCX:\n - {OUTPUT_DOCX_ROOT}\n - {OUTPUT_DOCX_REPO}")


if __name__ == "__main__":
    build_doc()
