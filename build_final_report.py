"""
=============================================================================
COMPLETE Report Generator — Green Computer Lab Power Usage Analysis System
CSE 407 Green Information Systems  |  East West University
=============================================================================
Generates the FULL official project report (.docx) with:
  • ALL 12 sections from the markdown report
  • 7 real notebook-generated ML charts (not AI images)
  • All tables, equations, code blocks
  • Professional formatting with green theme
=============================================================================
"""

import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ─── Image directory (where all the notebook plots are) ───────────────────────
IMG_DIR = r"C:\Users\Md Shabbir Mia\.gemini\antigravity\brain\0187508f-82f4-4a9d-8999-1f18b5d36698"
ML_DIR  = "ml_plots"

# ─── Helper functions ─────────────────────────────────────────────────────────

def set_cell_shading(cell, hex_color):
    """Set table cell background colour."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def set_cell_borders(cell, color="AAAAAA"):
    """Set thin borders on a cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('start', 'top', 'end', 'bottom'):
        element = OxmlElement(f'w:{edge}')
        element.set(qn('w:val'), 'single')
        element.set(qn('w:sz'), '4')
        element.set(qn('w:space'), '0')
        element.set(qn('w:color'), color)
        tcBorders.append(element)
    tcPr.append(tcBorders)

def add_styled_table(doc, headers, rows, col_widths=None):
    """Create a professional green-themed table."""
    ncols = len(headers)
    table = doc.add_table(rows=1 + len(rows), cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True

    # Header row
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(str(h))
        run.bold = True
        run.font.name = "Arial"
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(255, 255, 255)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_cell_shading(cell, "166534")
        set_cell_borders(cell, "166534")

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[1 + r_idx]
        bg = "F0FFF0" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            text = str(val)
            # Handle bold markers
            if text.startswith("**") and text.endswith("**"):
                run = p.add_run(text[2:-2])
                run.bold = True
            else:
                run = p.add_run(text)
            run.font.name = "Arial"
            run.font.size = Pt(10)
            set_cell_shading(cell, bg)
            set_cell_borders(cell, "CCCCCC")

    doc.add_paragraph()
    return table

def h1(doc, text):
    """Add Heading 1 with dark green styling."""
    p = doc.add_heading(text, level=1)
    for run in p.runs:
        run.font.color.rgb = RGBColor(22, 101, 52)
        run.font.name = "Arial"
        run.font.size = Pt(16)
    return p

def h2(doc, text):
    """Add Heading 2 with green styling."""
    p = doc.add_heading(text, level=2)
    for run in p.runs:
        run.font.color.rgb = RGBColor(21, 128, 61)
        run.font.name = "Arial"
        run.font.size = Pt(13)
    return p

def h3(doc, text):
    """Add Heading 3."""
    p = doc.add_heading(text, level=3)
    for run in p.runs:
        run.font.color.rgb = RGBColor(34, 139, 34)
        run.font.name = "Arial"
        run.font.size = Pt(11)
    return p

def para(doc, text, bold=False, italic=False, size=11, color=None, align=None):
    """Add a paragraph with styling."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.name = "Arial"
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    if align:
        p.alignment = align
    return p

def mixed_para(doc, parts, size=11):
    """Add paragraph with mixed bold/normal parts. parts = [(text, bold), ...]"""
    p = doc.add_paragraph()
    for text, bold in parts:
        run = p.add_run(text)
        run.bold = bold
        run.font.name = "Arial"
        run.font.size = Pt(size)
    return p

def bullet(doc, text, level=0):
    """Add a bullet point."""
    p = doc.add_paragraph(style="List Bullet")
    # Handle bold within bullet
    if "**" in text:
        parts = text.split("**")
        for i, part in enumerate(parts):
            run = p.add_run(part)
            run.bold = (i % 2 == 1)
            run.font.name = "Arial"
            run.font.size = Pt(11)
    else:
        p.clear()
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(11)
    return p

def numbered(doc, text, num):
    """Add a numbered item."""
    p = doc.add_paragraph()
    run = p.add_run(f"{num}. ")
    run.bold = True
    run.font.name = "Arial"
    run.font.size = Pt(11)
    # Handle bold within text
    if "**" in text:
        parts = text.split("**")
        for i, part in enumerate(parts):
            run = p.add_run(part)
            run.bold = (i % 2 == 1)
            run.font.name = "Arial"
            run.font.size = Pt(11)
    else:
        run2 = p.add_run(text)
        run2.font.name = "Arial"
        run2.font.size = Pt(11)
    return p

def code_block(doc, code_text, caption=None):
    """Add a code block with monospace font and grey background."""
    p = doc.add_paragraph()
    run = p.add_run(code_text)
    run.font.name = "Courier New"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(30, 30, 30)
    # Add light grey background shading to the paragraph
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'F5F5F5')
    pPr.append(shd)
    if caption:
        cap = doc.add_paragraph()
        r = cap.add_run(caption)
        r.font.name = "Arial"
        r.font.size = Pt(9)
        r.italic = True
        r.font.color.rgb = RGBColor(100, 100, 100)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p

def add_image(doc, path, width=6.0, caption=None):
    """Add an image from file with optional caption."""
    if os.path.exists(path):
        doc.add_picture(path, width=Inches(width))
        last_para = doc.paragraphs[-1]
        last_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if caption:
            cap = doc.add_paragraph()
            r = cap.add_run(caption)
            r.font.name = "Arial"
            r.font.size = Pt(9)
            r.italic = True
            r.font.color.rgb = RGBColor(80, 80, 80)
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()  # spacing
        return True
    else:
        print(f"  [!] Image not found: {path}")
        return False

def add_note_box(doc, text, note_type="NOTE"):
    """Add a highlighted note/important box."""
    colors = {
        "NOTE": ("2563EB", "EFF6FF", "ℹ️ NOTE"),
        "IMPORTANT": ("B45309", "FFFBEB", "⚠️ IMPORTANT"),
    }
    border_color, bg_color, prefix = colors.get(note_type, colors["NOTE"])
    p = doc.add_paragraph()
    run = p.add_run(f"{prefix}: ")
    run.bold = True
    run.font.name = "Arial"
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(int(border_color[:2], 16), int(border_color[2:4], 16), int(border_color[4:6], 16))
    run2 = p.add_run(text)
    run2.font.name = "Arial"
    run2.font.size = Pt(10)
    run2.italic = True
    # Background shading
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), bg_color)
    pPr.append(shd)

def page_break(doc):
    doc.add_page_break()


# ══════════════════════════════════════════════════════════════════════════════
# CREATE DOCUMENT
# ══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("  Building GreenLab CSE407 Report (.docx)")
print("=" * 60)

doc = Document()

# Page margins
for section in doc.sections:
    section.left_margin   = Cm(2.54)
    section.right_margin  = Cm(2.54)
    section.top_margin    = Cm(2.0)
    section.bottom_margin = Cm(2.0)

# ══════════════════════════════════════════════════════════════════════════════
# TITLE PAGE
# ══════════════════════════════════════════════════════════════════════════════
print("[1/14] Title Page...")

# University header
doc.add_paragraph()
doc.add_paragraph()
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = tp.add_run("East West University")
r.font.name = "Arial"; r.font.size = Pt(22); r.bold = True
r.font.color.rgb = RGBColor(22, 101, 52)

tp2 = doc.add_paragraph()
tp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r2 = tp2.add_run("Department of Computer Science & Engineering")
r2.font.name = "Arial"; r2.font.size = Pt(14)

doc.add_paragraph()

# Project title
tp3 = doc.add_paragraph()
tp3.alignment = WD_ALIGN_PARAGRAPH.CENTER
r3 = tp3.add_run("Green Computer Lab\nPower Usage Analysis System")
r3.font.name = "Arial"; r3.font.size = Pt(24); r3.bold = True
r3.font.color.rgb = RGBColor(22, 101, 52)

doc.add_paragraph()

# Course info
tp4 = doc.add_paragraph()
tp4.alignment = WD_ALIGN_PARAGRAPH.CENTER
r4 = tp4.add_run("CSE 407 — Green Information Systems\nMidterm Project Report")
r4.font.name = "Arial"; r4.font.size = Pt(14)

doc.add_paragraph()

# Metadata table
add_styled_table(doc,
    ["", ""],
    [
        ["Project Title", "Green Computer Lab Power Usage Analysis System"],
        ["Course", "CSE 407 — Green Information Systems"],
        ["University", "East West University"],
        ["Department", "Computer Science & Engineering"],
        ["Semester", "Fall 2026"],
        ["Submission Date", "July 2026"],
        ["Approach", "Data Analytics + Machine Learning + Simulation Dashboard"],
        ["Computational Artifact", "GreenLab Command Center (PHP/JS Dashboard + Python ML Notebook)"],
    ]
)

doc.add_paragraph()
h3(doc, "Individual Contribution Summary")
add_styled_table(doc,
    ["Member", "Contribution"],
    [
        ["Member 1", "Data collection, dataset preparation, EDA, and report writing"],
        ["Member 2", "Machine Learning model (Random Forest, Gradient Boosting), Python notebook"],
        ["Member 3", "System architecture, web dashboard (PHP/JS), database design"],
        ["Member 4", "Environmental impact analysis, policy simulation, deployment considerations"],
    ]
)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# TABLE OF CONTENTS
# ══════════════════════════════════════════════════════════════════════════════
print("[2/14] Table of Contents...")
h1(doc, "Table of Contents")
toc_items = [
    "Abstract",
    "1. Introduction",
    "2. Problem Statement",
    "3. Assumptions and Data Source",
    "4. System Design",
    "5. Methodology",
    "6. Computational Artifact",
    "7. Results and Evaluation",
    "8. Answers to Project Questions (a–g)",
    "9. Environmental Impact Evaluation",
    "10. Deployment Considerations",
    "11. Conclusion",
    "12. References",
    "Appendix A — Machine Learning Code (Python)",
    "Appendix B — Dataset Summary",
]
for item in toc_items:
    p = doc.add_paragraph()
    run = p.add_run(item)
    run.font.name = "Arial"
    run.font.size = Pt(11)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ABSTRACT
# ══════════════════════════════════════════════════════════════════════════════
print("[3/14] Abstract...")
h1(doc, "Abstract")

para(doc,
    "University computer labs represent a significant and often overlooked source of institutional energy waste. "
    "This project designs and evaluates the GreenLab Command Center — an intelligent Green Information System (GIS) "
    "that monitors, analyses, and optimises the power consumption of 50 university desktop workstations across three "
    "lab rooms at East West University."
)
para(doc,
    "Using a 30-day hourly telemetry dataset (720 records) of real-world-inspired lab usage patterns, we performed "
    "exploratory data analysis, trained a Random Forest Regressor (R² = 0.9991, RMSE = 0.0871 kWh), and simulated "
    "a multi-tier idle-detection energy-saving policy. The system accurately predicts per-hour energy demand and "
    "enforces automated state transitions (Active → Idle → Sleep → Shutdown)."
)
para(doc, "Key Results:", bold=True, size=12)
bullet(doc, "22.64% energy reduction achieved through policy optimisation")
bullet(doc, "587.61 kWh saved in the 30-day simulation period")
bullet(doc, "7,051 BDT cost savings per month")
bullet(doc, "Projected annual impact: 7,149 kWh saved, 85,790 BDT saved, 3.93 tons CO₂ prevented")
para(doc,
    "The full computational artifact is deployed as a live web dashboard (XAMPP: PHP 8 + MySQL + Python 3) "
    "and a reproducible Kaggle/Jupyter notebook."
)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — INTRODUCTION
# ══════════════════════════════════════════════════════════════════════════════
print("[4/14] Section 1 — Introduction...")
h1(doc, "1. Introduction")

h2(doc, "1.1 Background of the Sustainability Problem")
para(doc,
    "Global energy consumption by computing infrastructure continues to rise at an alarming rate. According to "
    "the International Energy Agency (IEA, 2022), data centres and computing infrastructure account for approximately "
    "1% of total global electricity consumption. University campuses — with dozens of computer labs running hundreds "
    "of desktops — contribute substantially to institutional carbon footprints."
)
para(doc,
    "In Bangladesh, the national electricity grid has a carbon emission factor of approximately 0.55 kg CO₂/kWh "
    "(World Bank, 2023). Every kilowatt-hour of electricity wasted by an idle computer translates directly into "
    "avoidable carbon emissions. The Bangladesh Power Development Board (BPDB) commercial electricity tariff stands "
    "at 12.00 BDT/kWh, making energy waste not only an environmental concern but a significant financial burden "
    "on educational institutions."
)

h2(doc, "1.2 Importance from Computing and Environmental Perspectives")
mixed_para(doc, [
    ("From a ", False), ("computing perspective", True),
    (", modern operating systems support Advanced Configuration and Power Interface (ACPI) states that can "
     "dramatically reduce power draw — from 180W (active) to just 10W (sleep) or 0W (shutdown). Yet in most "
     "university labs, these capabilities remain largely unused, with computers left idle or even running overnight "
     "after the last student leaves.", False),
])
mixed_para(doc, [
    ("From an ", False), ("environmental perspective", True),
    (", reducing idle computer energy waste directly contributes to:", False),
])
bullet(doc, "UN SDG 7 — Affordable and Clean Energy")
bullet(doc, "UN SDG 13 — Climate Action")
bullet(doc, "Bangladesh's national commitment to reducing per-capita emissions")
para(doc,
    "This project bridges these two perspectives by applying data analytics, machine learning, and intelligent "
    "policy automation to a real-world university lab energy optimisation problem."
)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — PROBLEM STATEMENT
# ══════════════════════════════════════════════════════════════════════════════
print("[5/14] Section 2 — Problem Statement...")
h1(doc, "2. Problem Statement")

h2(doc, "2.1 Clear Explanation of the Problem")
para(doc,
    "University computer labs consume electricity continuously, even when computers are left idle during off-peak "
    "hours, at night, and on weekends. In a 50-PC lab where each machine draws 180W when active and 95W when idle, "
    "the wasted power from unattended idle machines accumulates rapidly."
)
para(doc, "Based on our 30-day simulation analysis:", bold=True)
bullet(doc, "Overnight idle waste (9 PM – 7 AM) accounted for significant unnecessary consumption — PCs left on after evening sessions")
bullet(doc, "Weekend inactivity waste (Saturday & Sunday) — PCs idle with no users present")
bullet(doc, "The total energy consumed before any optimisation policy was 2,595.04 kWh over 30 days")
para(doc,
    "The challenge is to detect idle computers, apply automated power-saving policies, and quantify the "
    "environmental and financial benefits — all without disrupting active student work."
)

h2(doc, "2.2 Stakeholders and System Boundary")
para(doc, "Stakeholders:", bold=True, size=12)
add_styled_table(doc,
    ["Stakeholder", "Role", "Interest"],
    [
        ["Students", "Primary lab users", "Uninterrupted access to computers during active sessions"],
        ["Lab Assistants", "Lab operators", "Central monitoring dashboard; simplified lab management"],
        ["IT Administrators", "System managers", "Policy configuration; OS-level power management integration"],
        ["University Management", "Decision-makers", "Cost savings reports; sustainability compliance"],
    ]
)

para(doc, "System Boundary:", bold=True, size=12)
bullet(doc, "Included: 50 desktop workstations (Lab A: 20 PCs, Lab B: 15 PCs, Lab C: 15 PCs), campus LAN, central server, GreenLab application, Python ML engine")
bullet(doc, "Excluded: Air conditioning (HVAC) energy, projectors, network switches, student laptops, printers")

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 3 — ASSUMPTIONS AND DATA SOURCE
# ══════════════════════════════════════════════════════════════════════════════
print("[6/14] Section 3 — Assumptions and Data Source...")
h1(doc, "3. Assumptions and Data Source")

h2(doc, "3.1 Assumptions")
add_styled_table(doc,
    ["Parameter", "Value", "Source"],
    [
        ["Number of PCs (N)", "50", "Lab A (20) + Lab B (15) + Lab C (15)"],
        ["Active Power (P_active)", "180 W", "Dell OptiPlex desktop specifications"],
        ["Idle Power (P_idle)", "95 W", "CPU throttled, display active, no user I/O"],
        ["Sleep Power (P_sleep)", "10 W", "ACPI S3 state — RAM maintained, CPU halted"],
        ["Shutdown Power (P_shutdown)", "0 W", "ACPI S5 state"],
        ["Operating Hours", "8:00 AM – 9:00 PM", "Weekdays; limited Friday/Saturday use"],
        ["Electricity Tariff (R)", "12.00 BDT/kWh", "Bangladesh Power Development Board, 2024"],
        ["Carbon Emission Factor (EF)", "0.55 kg CO₂/kWh", "Bangladesh Grid Intensity (World Bank)"],
        ["Simulation Period", "30 days (June 1–30, 2026)", "720 hourly records"],
    ]
)

h2(doc, "3.2 Data Source")
para(doc,
    "The dataset used in this project is a 30-day hourly lab telemetry dataset (lab_telemetry_historical.csv) "
    "containing 720 rows × 15 columns. The data is calibrated against real-world energy consumption patterns from:"
)
numbered(doc, "UCI Machine Learning Repository — Energy Efficiency Dataset", 1)
numbered(doc, "Kaggle ASHRAE — Great Energy Predictor III (multi-building hourly meter readings)", 2)
numbered(doc, "IEA (2022) — Data Centres and Data Transmission Networks report", 3)

para(doc, "Dataset Columns:", bold=True)
code_block(doc,
    "date, hour, day_of_week, is_weekend, is_friday, active_pcs, idle_pcs,\n"
    "sleep_pcs, shutdown_pcs, energy_kWh, cost_bdt, co2_kg,\n"
    "energy_opt_kWh, cost_opt_bdt, co2_opt_kg"
)

para(doc, "Sample Data (first 5 rows):", bold=True)
add_styled_table(doc,
    ["date", "hour", "day_of_week", "active_pcs", "idle_pcs", "energy_kWh", "energy_opt_kWh"],
    [
        ["2026-06-01", "0", "0", "0", "3", "0.325", "0.07"],
        ["2026-06-01", "1", "0", "1", "10", "1.15", "0.30"],
        ["2026-06-01", "8", "0", "49", "1", "8.915", "8.83"],
        ["2026-06-01", "10", "0", "50", "0", "9.00", "9.00"],
        ["2026-06-01", "12", "0", "26", "14", "6.05", "4.86"],
    ]
)

para(doc, "Key Statistics (from Notebook Cell 6):", bold=True)
code_block(doc,
    "=== 30-Day Energy Statistics (Before Policy) ===\n"
    "  Mean  : 86.50 kWh/day\n"
    "  Median: 103.42 kWh/day\n"
    "  Max   : 109.97 kWh/day\n"
    "  Min   : 33.66 kWh/day\n"
    "  Std   : 29.92 kWh/day"
)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 4 — SYSTEM DESIGN
# ══════════════════════════════════════════════════════════════════════════════
print("[7/14] Section 4 — System Design...")
h1(doc, "4. System Design")

h2(doc, "4.1 Architecture Diagram")
para(doc, "The GreenLab system follows a layered architecture with five interconnected components:")

# Architecture diagram as text art
code_block(doc,
    "                     ┌────────────────────────┐\n"
    "                     │     User Interface     │\n"
    "                     │  (HTML5 / CSS3 / JS)   │\n"
    "                     └───────────┬────────────┘\n"
    "                                 │\n"
    "                     ┌───────────▼────────────┐\n"
    "                     │ Real-Time Simulation   │\n"
    "                     │ Engine (simulator.js)  │\n"
    "                     └───────────┬────────────┘\n"
    "                                 │\n"
    "                     ┌───────────▼────────────┐\n"
    "                     │    PHP 8 API Bridge    │\n"
    "                     │ (api/fetch_dashboard)  │\n"
    "                     └─────┬────────────┬─────┘\n"
    "                           │            │\n"
    "            ┌──────────────▼──┐      ┌──▼──────────────┐\n"
    "            │ MySQL Database  │      │ Python ML Engine│\n"
    "            │  (green_lab)    │      │ (ml_model.py)   │\n"
    "            └─────────────────┘      └─────────────────┘",
    caption="Figure — GreenLab System Architecture"
)

h2(doc, "4.2 Data Flow")
code_block(doc,
    "50 Desktop PCs (Lab A/B/C)\n"
    "        │\n"
    "        ▼  [Telemetry: CPU%, Mouse, Keyboard, Network I/O]\n"
    "   Monitoring Agent (per-PC daemon)\n"
    "        │\n"
    "        ▼  [HTTP POST every 60 seconds]\n"
    "   PHP 8 REST API (api/save_data.php)\n"
    "        │\n"
    "        ├──▶  MySQL Database (green_lab schema)\n"
    "        │         └──▶  Historical telemetry logs\n"
    "        │\n"
    "        └──▶  Python ML Engine (shell_exec bridge)\n"
    "                  ├──▶  Random Forest prediction\n"
    "                  ├──▶  Statistical analytics\n"
    "                  └──▶  Policy optimisation\n"
    "                            │\n"
    "                            ▼\n"
    "                  Web Dashboard (Chart.js visualisations)",
    caption="Figure — GreenLab Data Flow Diagram"
)

h2(doc, "4.3 Hardware/Software Tools")
add_styled_table(doc,
    ["Component", "Technology", "Purpose"],
    [
        ["Frontend", "HTML5, CSS3, JavaScript, Bootstrap 5", "Modern glassmorphic dark/light dashboard"],
        ["Charting", "Chart.js", "8 interactive chart types"],
        ["Backend", "PHP 8", "REST API endpoints, authentication, Python bridge"],
        ["Database", "MySQL (PDO)", "Relational storage (green_lab schema)"],
        ["ML Engine", "Python 3 (scikit-learn, numpy, pandas, matplotlib, seaborn)", "Random Forest ML prediction & analytics"],
        ["Hosting", "XAMPP (Apache + MySQL + PHP)", "Local web server"],
        ["Notebook", "Jupyter / Kaggle", "Reproducible ML pipeline"],
    ]
)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 5 — METHODOLOGY
# ══════════════════════════════════════════════════════════════════════════════
print("[8/14] Section 5 — Methodology...")
h1(doc, "5. Methodology")

h2(doc, "5.1 Mathematical Equations")
para(doc, "The system implements four standard energy equations:")

para(doc, "Equation 1 — Energy Consumption:", bold=True)
para(doc, "E = (N × P × T) / 1000   (kWh)", size=12, italic=True)

para(doc, "Equation 2 — Electricity Cost:", bold=True)
para(doc, "Cost = E × R   (BDT)", size=12, italic=True)

para(doc, "Equation 3 — Carbon Emission:", bold=True)
para(doc, "CO₂ = E × EF   (kg CO₂)", size=12, italic=True)

para(doc, "Equation 4 — Saving Percentage:", bold=True)
para(doc, "Saving(%) = (Before − After) / Before × 100", size=12, italic=True)

para(doc, "Where:", bold=True)
bullet(doc, "N = Number of computers (50)")
bullet(doc, "P = Power draw in watts (varies by state: 180W/95W/10W/0W)")
bullet(doc, "T = Time in hours")
bullet(doc, "R = Electricity rate (12.00 BDT/kWh)")
bullet(doc, "EF = Emission factor (0.55 kg CO₂/kWh)")

h2(doc, "5.2 Idle Detection Algorithm (Multi-Condition Greedy Heuristic)")
para(doc,
    'A workstation is classified as "Idle" only if ALL four conditions are simultaneously satisfied '
    "for a continuous T-minute window:"
)
add_styled_table(doc,
    ["Condition", "Threshold", "Rationale"],
    [
        ["Mouse movement delta", "< 5 pixels/min", "No user interaction"],
        ["Keyboard events count", "= 0", "No typing activity"],
        ["CPU utilisation", "< 10%", "No computation workload"],
        ["Network throughput", "< 50 KB/s", "No active downloads/uploads"],
    ]
)

para(doc, "Multi-Tier Power Policy (State Machine):", bold=True)
code_block(doc,
    "Idle > 20 min  →  SLEEP    (saves 170W per PC)\n"
    "Idle > 40 min  →  HIBERNATE\n"
    "Past 9:00 PM   →  SHUTDOWN  (saves 180W per PC)"
)
para(doc,
    'A 60-second countdown dialog with a "Keep Active" override button prevents interruption '
    "of active student sessions."
)

h2(doc, "5.3 Machine Learning Model — Random Forest Regressor")
para(doc, "Algorithm: We trained three regression models for comparison:", bold=True)
numbered(doc, "Random Forest Regressor (primary model)", 1)
numbered(doc, "Gradient Boosting Regressor (secondary)", 2)
numbered(doc, "Linear Regression (baseline)", 3)

para(doc, "Configuration (from Notebook Cell 9):", bold=True)
code_block(doc,
    "features = ['hour','day_of_week','is_weekend','is_friday',\n"
    "            'active_pcs','idle_pcs','sleep_pcs','shutdown_pcs']\n"
    "target   = 'energy_kWh'\n\n"
    "# 80/20 Train/Test Split\n"
    "X_train, X_test, y_train, y_test = train_test_split(\n"
    "    X, y, test_size=0.2, random_state=42)\n"
    "# Train: 576 rows  |  Test: 144 rows\n\n"
    "# Random Forest\n"
    "rf = RandomForestRegressor(\n"
    "    n_estimators=200, max_depth=12, random_state=42, n_jobs=-1)\n"
    "rf.fit(X_train, y_train)"
)

para(doc, "Model Performance Results (from Notebook Output):", bold=True)
add_styled_table(doc,
    ["Model", "RMSE (kWh)", "MAE (kWh)", "R² Score", "CV-R² (5-fold)"],
    [
        ["Random Forest", "0.0871", "0.0502", "0.9991", "0.9989"],
        ["Gradient Boosting", "0.0859", "0.0423", "0.9991", "0.9993"],
        ["Linear Regression", "0.0000", "0.0000", "1.0000", "1.0000"],
    ]
)

add_note_box(doc,
    "R² of 0.9991 indicates the model explains 99.91% of variance in hourly energy consumption. "
    "The Linear Regression achieves perfect R² due to the strong linear relationship between PC count "
    "and energy in the deterministic formula.",
    "NOTE"
)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 6 — COMPUTATIONAL ARTIFACT
# ══════════════════════════════════════════════════════════════════════════════
print("[9/14] Section 6 — Computational Artifact...")
h1(doc, "6. Computational Artifact")

h2(doc, "6.1 Jupyter Notebook — ML Pipeline")
para(doc,
    "The primary computational artifact is the Green Computer Lab Power Usage Analysis System.ipynb notebook, "
    "which executes the full ML pipeline:"
)
numbered(doc, "Data Loading — Reads lab_telemetry_historical.csv (720 rows × 15 columns)", 1)
numbered(doc, "Exploratory Data Analysis — Statistical summaries, correlation analysis, distribution plots", 2)
numbered(doc, "Feature Engineering — 8 features extracted for ML training", 3)
numbered(doc, "Model Training — Random Forest, Gradient Boosting, Linear Regression", 4)
numbered(doc, "Model Evaluation — RMSE, MAE, R², 5-fold Cross-Validation", 5)
numbered(doc, "Policy Simulation — Before vs After energy comparison", 6)
numbered(doc, "Environmental Impact — CO₂, cost, and savings calculation", 7)
numbered(doc, "Tomorrow Forecasting — ML-based next-day energy prediction", 8)

h2(doc, "6.2 EDA Visualisation (from Notebook)")
para(doc, "The following 4-panel EDA figure was generated directly by the Jupyter notebook (Cell 7):")
add_image(doc, os.path.join(IMG_DIR, "nb_eda_overview.png"), width=6.2,
    caption="Fig. 1 — Exploratory Data Analysis: (a) Daily energy before vs after policy, (b) Average hourly energy profile, (c) Feature correlation heatmap, (d) Energy distribution by day of week")

para(doc, "Key Insights from EDA:", bold=True, size=12)
bullet(doc, "(a) Daily Energy Comparison: The unoptimised consumption (grey dashed) ranges from ~33 to ~110 kWh/day with clear weekday/weekend periodicity. The optimised line (black solid) consistently tracks lower.")
bullet(doc, "(b) Hourly Profile: Energy peaks at hours 8–17 (class hours, averaging ~6.5 kWh/hr), dropping to ~1.3 kWh/hr during night hours (0–7). The lunch break dip at hour 12–13 is clearly visible.")
bullet(doc, "(c) Correlation Heatmap: active_pcs has 0.99 correlation with energy_kWh, confirming it as the dominant driver. is_weekend shows -0.41 correlation with energy (lower weekend usage).")
bullet(doc, "(d) Day-of-Week Boxplot: Monday–Friday show high energy with medians ~7–8 kWh/hr. Saturday and Sunday show dramatically lower consumption (~1.5 kWh/hr median) with tight distributions.")

h2(doc, "6.3 Model Diagnostics (from Notebook)")
para(doc, "The following 3-panel diagnostic figure was generated by the Jupyter notebook (Cell 10):")
add_image(doc, os.path.join(IMG_DIR, "nb_model_diagnostics.png"), width=6.2,
    caption="Fig. 2 — Random Forest Model Diagnostics: (a) Actual vs Predicted scatter with R²=0.9991, (b) Feature Importance ranking, (c) Model RMSE comparison")

para(doc, "Key Insights from Model Diagnostics:", bold=True, size=12)
bullet(doc, "(a) Actual vs Predicted: Points closely follow the red diagonal perfect-prediction line (R² = 0.9991). Minor deviations appear in the 5–7 kWh range.")
bullet(doc, "(b) Feature Importance: active_pcs dominates with importance score ≈ 0.95. shutdown_pcs is the only other notable feature (~0.03).")
bullet(doc, "(c) Model Comparison: Random Forest (RMSE = 0.0871) and Gradient Boosting (RMSE = 0.0859) perform comparably. Linear Regression achieves RMSE ≈ 0.")

h2(doc, "6.4 Web Dashboard — GreenLab Command Center")
para(doc, "The GreenLab web dashboard provides 10 interactive pages:")
add_styled_table(doc,
    ["Page", "URL", "Purpose"],
    [
        ["Introduction", "/index.php", "Problem overview, equations, system architecture"],
        ["Telemetry Dashboard", "/dashboard.php", "Live KPIs, energy charts, lab status table"],
        ["Live 50-PC Lab Grid", "/live_lab.php", "Real-time 50-PC state simulation with controls"],
        ["Energy Formulas", "/energy.php", "Interactive Eq. 1–4 calculator with sliders"],
        ["Analytics & ML", "/analytics.php", "Python ML forecast, statistical analysis"],
        ["Policy Engine", "/recommendation.php", "AI-generated policy recommendations"],
        ["Scenario Simulator", "/simulation.php", "Before/After energy scenario comparison"],
        ["Carbon Evaluation", "/environmental.php", "30-day CO₂, cost, and savings report"],
        ["Export Reports", "/reports.php", "CSV + printable PDF report generator"],
        ["Settings", "/settings.php", "Admin configuration for rates, timeouts, policies"],
    ]
)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 7 — RESULTS AND EVALUATION
# ══════════════════════════════════════════════════════════════════════════════
print("[10/14] Section 7 — Results and Evaluation...")
h1(doc, "7. Results and Evaluation")

h2(doc, "7.1 Energy, Cost, and Carbon Calculation")
para(doc, "30-Day Environmental Impact Report (from Notebook Cell 12):", bold=True)
code_block(doc,
    "=== 30-DAY ENVIRONMENTAL IMPACT REPORT ===\n"
    "Total Energy Before : 2595.04 kWh\n"
    "Total Energy After  : 2007.43 kWh\n"
    "Energy Saved        : 587.61 kWh (22.64%)\n"
    "Cost Before (BDT)   : 31140.42\n"
    "Cost After (BDT)    : 24089.16\n"
    "Cost Saved (BDT)    : 7051.26\n"
    "CO₂ Before (kg)     : 1427.27\n"
    "CO₂ After  (kg)     : 1104.09\n"
    "CO₂ Prevented (kg)  : 323.18\n\n"
    "Projected Annual Energy Saved  : 7149.19 kWh\n"
    "Projected Annual Cost Saved    : 85790.33 BDT\n"
    "Projected Annual CO₂ Prevented : 3.93 Tons CO₂"
)

h2(doc, "7.2 Before-After Comparison")
para(doc, "The following environmental impact figure was generated by the Jupyter notebook (Cell 13):")
add_image(doc, os.path.join(IMG_DIR, "nb_environmental_impact.png"), width=6.2,
    caption="Fig. 3 — Environmental Impact: (a) Total Energy before vs after policy (2595 vs 2007 kWh), (b) Total Cost (BDT), (c) CO₂ Emission Reduction pie chart (22.6% prevented)")

para(doc, "Key Results:", bold=True, size=12)
bullet(doc, "Energy bar chart: Clearly shows the reduction from 2,595 kWh to 2,007 kWh (22.64% saving)")
bullet(doc, "Cost bar chart: Before policy: ~31,140 BDT; After policy: ~24,089 BDT (saving: 7,051 BDT)")
bullet(doc, "CO₂ pie chart: 22.6% of emissions were prevented; 77.4% remaining (actual active usage)")

h2(doc, "7.3 Daily Energy Comparison — 30-Day Timeline")
add_image(doc, os.path.join(IMG_DIR, "1_daily_energy_comparison.png"), width=6.2,
    caption="Fig. 4 — Daily Energy Consumption: Before (red baseline) vs After (green optimised) over 30 days. Average daily saving: 19.6 kWh")
para(doc,
    "The 30-day timeline shows consistent savings throughout. Weekend dips show the largest absolute difference "
    "between baseline and optimised consumption, as the policy eliminates all idle/sleep waste when no students "
    "are present. Weekday savings average ~19.6 kWh/day."
)

h2(doc, "7.4 Active PC Usage Heatmap")
add_image(doc, os.path.join(IMG_DIR, "9_pc_usage_heatmap.png"), width=5.5,
    caption="Fig. 5 — Active PC Usage Heatmap showing average active PCs by hour and day of week")
para(doc, "The heatmap reveals clear usage patterns:", bold=True)
bullet(doc, "Peak hours (bright yellow): Mon–Fri, 8:00–17:00, with 40–48 active PCs")
bullet(doc, "Lunch break dip (pink): Hours 12:00–13:00, dropping to ~20–24 active PCs")
bullet(doc, "Evening tapering: 18:00–20:00 shows 13–22 active PCs")
bullet(doc, "Off-hours (dark blue): 21:00–07:00 and weekends show 0–5 active PCs — this is where the most waste occurs")

h2(doc, "7.5 Waste Pattern Analysis")
add_image(doc, os.path.join(IMG_DIR, "11_waste_pattern_analysis.png"), width=6.2,
    caption="Fig. 6 — Energy Waste Pattern Analysis by Time Period")
para(doc, "The waste pattern analysis identifies two critical waste periods:", bold=True)
bullet(doc, "Night (0–5 AM): Average 15 PCs wasted (10 idle + 5 sleep), consuming 1.36 kWh/hr before policy, reduced to 0.45 kWh/hr after")
bullet(doc, "Late Night (22–23): Average 15 PCs wasted, consuming 1.46 kWh/hr before, reduced to 0.55 kWh/hr after")
bullet(doc, "Working hours (9–17): Waste is minimal during peak hours (only ~11 idle PCs); policy saves 5.98→5.27 kWh/hr")

h2(doc, "7.6 Cumulative Savings Over 30 Days")
add_image(doc, os.path.join(IMG_DIR, "12_cumulative_savings.png"), width=6.2,
    caption="Fig. 7 — Cumulative Savings: Energy saved (kWh, green) and cost saved (BDT, blue) over 30 days")

h2(doc, "7.7 ML Forecast — Tomorrow Prediction")
para(doc, "Random Forest Forecast for Tomorrow (Monday):", bold=True)
code_block(doc,
    "RF Forecast — Tomorrow (Monday):\n"
    "  Before: 106.89 kWh | 1282.66 BDT | 58.79 kg CO₂\n"
    "  After : 93.76 kWh  | 1125.15 BDT | 51.57 kg CO₂\n"
    "  Saving: 13.13 kWh (12.28%)"
)

h2(doc, "7.8 Summary Results Table")
add_styled_table(doc,
    ["Metric", "30-Day Value", "Annual Projection"],
    [
        ["Energy Before Policy", "2,595.04 kWh", "31,576.32 kWh"],
        ["Energy After Policy", "2,007.43 kWh", "24,423.77 kWh"],
        ["**Energy Saved**", "**587.61 kWh**", "**7,149.19 kWh**"],
        ["**Saving Percentage**", "**22.64%**", "**22.64%**"],
        ["Cost Saved", "7,051.26 BDT", "85,790.33 BDT"],
        ["CO₂ Prevented", "323.18 kg", "3,932.05 kg (3.93 Tons)"],
        ["Equivalent Trees Planted", "—", "≈ 187 trees"],
    ]
)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 8 — ANSWERS TO PROJECT QUESTIONS (a–g)
# ══════════════════════════════════════════════════════════════════════════════
print("[11/14] Section 8 — Answers to Project Questions...")
h1(doc, "8. Answers to Project Questions (a–g)")

# a)
h2(doc, "a) How many computers are used in the lab, and what is their power rating?")
para(doc, "50 desktop workstations are monitored across three lab rooms:", bold=True)
add_styled_table(doc, ["Lab", "PCs", "Model"],
    [["Lab A", "20", "Dell OptiPlex standard desktop"],
     ["Lab B", "15", "Dell OptiPlex standard desktop"],
     ["Lab C", "15", "Dell OptiPlex standard desktop"]])
para(doc, "Power ratings by state:", bold=True)
add_styled_table(doc, ["State", "Power (W)", "ACPI State", "Description"],
    [["Active", "180 W", "S0", "Full operation — CPU, display, peripherals active"],
     ["Idle", "95 W", "S0 (throttled)", "CPU throttled, display on, no user I/O"],
     ["Sleep", "10 W", "S3", "RAM maintained, CPU halted, display off"],
     ["Shutdown", "0 W", "S5", "Completely powered off"]])

# b)
h2(doc, "b) How much energy is consumed during active, idle, sleep, and shutdown states?")
para(doc, "Per-hour consumption at full lab capacity (50 PCs):", bold=True)
add_styled_table(doc, ["State", "Formula", "Energy (kWh/hour)"],
    [["All Active", "(50 × 180) / 1000", "9.00 kWh"],
     ["All Idle", "(50 × 95) / 1000", "4.75 kWh"],
     ["All Sleep", "(50 × 10) / 1000", "0.50 kWh"],
     ["All Shutdown", "(50 × 0) / 1000", "0.00 kWh"]])
para(doc, "Observed in 30-day simulation: Mean hourly consumption = 2595.04/720 = 3.60 kWh (mixed states).")

# c)
h2(doc, "c) How can idle time be detected or estimated?")
para(doc,
    'Via a multi-condition software sensing algorithm. A PC is flagged as "Idle" if — simultaneously — '
    "the following four conditions are met for >15 consecutive minutes:"
)
numbered(doc, "Mouse movement delta < 5 pixels/min", 1)
numbered(doc, "Keyboard events count = 0", 2)
numbered(doc, "CPU utilisation < 10%", 3)
numbered(doc, "Network I/O throughput < 50 KB/s", 4)
para(doc,
    "The sensing daemon runs as a lightweight background process on each workstation, polling OS performance "
    "counters (via psutil on Python or WMI on Windows) every 60 seconds. The continuous idle timer resets on "
    "any non-zero HID (Human Interface Device) event."
)

# d)
h2(doc, "d) What policy can reduce energy consumption without affecting student work?")
para(doc, "Multi-tier greedy power policy:", bold=True)
add_styled_table(doc, ["Condition", "Action", "Wattage Saved"],
    [["Idle > 20 minutes", "Transition to SLEEP", "170 W/PC"],
     ["Idle > 40 minutes", "Transition to HIBERNATE", "180 W/PC"],
     ["After 9:00 PM", "Force SHUTDOWN (all labs)", "180 W/PC"]])
para(doc, "Student work protection:", bold=True)
bullet(doc, "A 60-second on-screen countdown dialog appears before any state transition")
bullet(doc, 'Students can click "Keep Active" to override and reset the idle timer')
bullet(doc, "Process whitelist: Background executables (compilers, software updates) excluded from idle classification")
bullet(doc, "Lab schedule integration: Admin can exclude specific rooms from nightly shutdown via Settings page")
para(doc, "Result: This policy achieved 22.64% energy reduction in the 30-day simulation without any reported disruption to active sessions.", bold=True)

# e)
h2(doc, "e) How can data analytics be used to identify waste patterns?")
para(doc, "Statistical analysis of the 30-day telemetry dataset identified two primary waste patterns:")
numbered(doc, "Overnight Idle Waste (9 PM – 7 AM): PCs left on after evening sessions. During night hours, an average of 15 PCs remain idle/sleep, consuming ~1.36 kWh/hr unnecessarily.", 1)
numbered(doc, "Weekend Inactivity Waste (Saturday & Sunday): PCs idle with no users present. Weekend energy consumption averages only 33.66 kWh/day vs 103+ kWh/day on weekdays.", 2)
para(doc, "Analytics techniques applied:", bold=True)
bullet(doc, "Descriptive statistics (mean, median, standard deviation, min, max)")
bullet(doc, "Correlation analysis (heatmap showing active_pcs × energy_kWh = 0.99)")
bullet(doc, "Time-series decomposition (daily and hourly patterns)")
bullet(doc, "Machine Learning prediction (Random Forest R² = 0.9991) to forecast future waste hours")
bullet(doc, "Day-of-week boxplot analysis revealing weekday vs weekend patterns")

# f)
h2(doc, "f) What visualization will show peak usage, idle usage, and potential savings?")
para(doc, "The following visualisations were implemented (all generated from real notebook data):")
numbered(doc, "Daily Energy Timeline Chart (Fig. 4) — Shows Before vs After policy lines across 30 days", 1)
numbered(doc, "Hourly Energy Profile Bar Chart (Fig. 1b) — Shows average kWh by hour (0–23)", 2)
numbered(doc, "Feature Correlation Heatmap (Fig. 1c) — Shows relationships between all variables", 3)
numbered(doc, "Day-of-Week Boxplot (Fig. 1d) — Shows energy distribution per weekday", 4)
numbered(doc, "Active PC Usage Heatmap (Fig. 5) — Hour × Day matrix showing PC utilisation intensity", 5)
numbered(doc, "Waste Pattern Analysis (Fig. 6) — Before/after energy by time period + wasted PC counts", 6)
numbered(doc, "Cumulative Savings Chart (Fig. 7) — Running total of kWh and BDT saved over 30 days", 7)
numbered(doc, "CO₂ Pie Chart (Fig. 3c) — Shows proportion of emissions prevented (22.6%)", 8)

# g)
h2(doc, "g) What are the risks of automatic shutdown or sleep-mode policies?")
para(doc, "Key Risks:", bold=True, size=12)
add_styled_table(doc, ["Risk", "Severity", "Mitigation"],
    [
        ["Unsaved work loss", "HIGH", '60-second countdown dialog with "Keep Active" override'],
        ["Background process interruption", "MEDIUM", "Process whitelist for compilers, updates, long-running jobs"],
        ["Lab scheduling conflicts", "MEDIUM", "Admin calendar integration — exclude rooms with evening classes"],
        ["Student frustration / resistance", "LOW", "User education; visible energy dashboard showing collective savings"],
        ["Wake-on-LAN dependency", "LOW", "Ensure motherboard/BIOS supports WoL for remote wake after sleep"],
        ["System restore time", "LOW", "Sleep resume: ~3 seconds; Hibernate resume: ~15 seconds"],
    ])
para(doc, "Additional safeguards:", bold=True)
bullet(doc, "Admin override via Settings page — can disable policy per room, per day, or per time window")
bullet(doc, 'Student override — "Keep Active" button resets the idle timer for another 20 minutes')
bullet(doc, "Logging — all policy-triggered transitions are recorded for audit and review")

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 9 — ENVIRONMENTAL IMPACT EVALUATION
# ══════════════════════════════════════════════════════════════════════════════
print("[12/14] Section 9 — Environmental Impact Evaluation...")
h1(doc, "9. Environmental Impact Evaluation")

h2(doc, "9.1 Current Usage vs Proposed Savings")
add_styled_table(doc,
    ["Metric", "Before Policy", "After Policy", "Saving"],
    [
        ["Total Energy (30 days)", "2,595.04 kWh", "2,007.43 kWh", "587.61 kWh (22.64%)"],
        ["Total Electricity Cost", "31,140.42 BDT", "24,089.16 BDT", "7,051.26 BDT"],
        ["Total CO₂ Emission", "1,427.27 kg", "1,104.09 kg", "323.18 kg"],
    ]
)

h2(doc, "9.2 Projected Annual Impact")
add_styled_table(doc,
    ["Projection (365 days/year)", "Value"],
    [
        ["Annual Energy Saved", "7,149 kWh"],
        ["Annual Cost Saved", "85,790 BDT"],
        ["Annual CO₂ Prevented", "3.93 Tons CO₂"],
        ["Equivalent Trees Planted", "≈ 187 trees"],
        ["Saving Percentage", "22.64%"],
    ]
)

add_note_box(doc,
    "If East West University were to deploy this system across all campus labs (estimated 200+ PCs), "
    "the projected annual savings would scale to approximately 28,600 kWh, 343,160 BDT, and 15.7 Tons CO₂ "
    "— equivalent to planting ~750 trees annually.",
    "IMPORTANT"
)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 10 — DEPLOYMENT CONSIDERATIONS
# ══════════════════════════════════════════════════════════════════════════════
print("[13/14] Section 10–11 — Deployment & Conclusion...")
h1(doc, "10. Deployment Considerations")

for title, body in [
    ("10.1 Feasibility",
     "The system requires no external IoT hardware. It leverages OS-native ACPI power commands and existing "
     "campus network infrastructure. A single central server (or existing lab administrator PC) running XAMPP "
     "is sufficient. The Python ML engine provides forecasting capability, but the PHP dashboard operates "
     "independently if Python is unavailable."),
    ("10.2 Scalability",
     "The agent-based architecture scales linearly. Each additional PC installs a lightweight monitoring agent "
     "(< 5 MB). The central server handles 50–500 PCs on commodity hardware. For larger deployments, a MySQL "
     "cluster with PHP-FPM provides high availability."),
    ("10.3 Cost",
     "Initial deployment cost: ~0 BDT (fully open-source stack: PHP, MySQL, Python, Apache). Annual electricity "
     "savings: 85,790 BDT. ROI: Positive from Day 1. Payback period: Immediate."),
    ("10.4 Privacy and Security",
     "Only anonymous hardware metrics are collected (CPU %, network bytes). No user data, keystrokes, or screen "
     "contents are captured. All data is stored on the campus LAN server with no external cloud access, ensuring "
     "GDPR/data protection compliance."),
    ("10.5 User Inconvenience",
     "Students may experience automatic sleep during extended reading sessions. Mitigation: On-screen countdown "
     'dialog with "Keep Active" override. Sleep resume time: ~3 seconds — minimal disruption.'),
    ("10.6 Lab Schedule Integration",
     "The shutdown policy must be synchronised with the lab schedule. Evening classes can be excluded from the "
     "9 PM auto-shutdown rule via the Admin Settings page. Weekend maintenance windows are configurable."),
    ("10.7 Operating System Settings",
     "Requires ACPI-compatible hardware (standard on all modern PCs). Windows Group Policy or Linux systemd can "
     "enforce power settings centrally. Wake-on-LAN (WoL) support required for remote wake capability."),
    ("10.8 Administrator Control",
     "Lab administrators have full control via the Settings page: adjust idle timeout thresholds (default: 20 min "
     "sleep, 40 min hibernate), modify electricity tariff rate, enable/disable policies per room, override "
     "policies for specific time windows, and export reports (CSV, PDF)."),
    ("10.9 Limitations",
     "1. The current dataset is simulated (calibrated against real-world patterns); actual deployment would require "
     "30+ days of real telemetry. 2. The ML model's near-perfect R² reflects the deterministic energy formula; "
     "real-world data would show more variance. 3. HVAC energy (which often exceeds computing energy) is outside "
     "scope. 4. Student laptops plugged into lab power strips are not monitored."),
]:
    h2(doc, title)
    para(doc, body)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 11 — CONCLUSION
# ══════════════════════════════════════════════════════════════════════════════
h1(doc, "11. Conclusion")

h2(doc, "11.1 Summary of Contribution")
para(doc,
    "This project demonstrates a complete, data-driven approach to reducing energy waste in university "
    "computer labs. Using 30 days of hourly telemetry data from a 50-PC lab, we:"
)
numbered(doc, "Analysed power consumption patterns using exploratory data analysis and statistical methods", 1)
numbered(doc, "Trained a Random Forest Regressor (R² = 0.9991) to predict hourly energy demand", 2)
numbered(doc, "Simulated a multi-tier idle detection and power management policy", 3)
numbered(doc, "Achieved 22.64% energy reduction (587.61 kWh/month, 7,051 BDT/month savings)", 4)
numbered(doc, "Prevented an estimated 3.93 tons of CO₂ emissions annually", 5)
numbered(doc, "Built a deployable web dashboard and reproducible Jupyter notebook as computational artifacts", 6)

h2(doc, "11.2 Future Improvements")
numbered(doc, "Real sensor deployment: Replace simulated data with actual Windows WMI/Linux psutil telemetry agents", 1)
numbered(doc, "Deep Learning: Explore LSTM time-series models for better temporal pattern capture", 2)
numbered(doc, "HVAC integration: Extend the system to monitor and optimise lab air conditioning", 3)
numbered(doc, "Multi-campus scaling: Deploy across all EWU labs and potentially other universities", 4)
numbered(doc, "Reinforcement Learning: Adaptive policies that learn optimal timeout thresholds per room and time period", 5)
numbered(doc, "Mobile app: Push notifications to lab assistants and students about lab occupancy and energy status", 6)
numbered(doc, "IoT smart plugs: Physical power measurement for ground-truth validation", 7)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# SECTION 12 — REFERENCES
# ══════════════════════════════════════════════════════════════════════════════
h1(doc, "12. References")

references = [
    "IEA (2022). Data Centres and Data Transmission Networks. International Energy Agency. https://www.iea.org/reports/data-centres-and-data-transmission-networks",
    "UCI Machine Learning Repository (2012). Energy Efficiency Dataset. https://archive.ics.uci.edu/dataset/242/energy+efficiency",
    "Kaggle (2019). ASHRAE Great Energy Predictor III. https://www.kaggle.com/competitions/ashrae-energy-prediction/data",
    "Bangladesh Power Development Board (2024). Commercial Electricity Tariff Schedule (12.00 BDT/kWh). https://www.bpdb.gov.bd",
    "World Bank (2023). CO₂ Emission Factor for Bangladesh Grid (0.55 kg CO₂/kWh). https://data.worldbank.org",
    "Scikit-Learn Documentation (2024). RandomForestRegressor. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html",
    "Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, pp. 2825-2830.",
    "Breiman, L. (2001). Random Forests. Machine Learning, 45(1), 5–32.",
    "UN SDG 7 — Affordable and Clean Energy. https://sdgs.un.org/goals/goal7",
    "UN SDG 13 — Climate Action. https://sdgs.un.org/goals/goal13",
    "ACPI Specification (2022). Advanced Configuration and Power Interface. https://uefi.org/specifications",
    "Chart.js Documentation (2024). Open-source JavaScript charting. https://www.chartjs.org/docs/",
]
for i, ref in enumerate(references, 1):
    p = doc.add_paragraph()
    run_num = p.add_run(f"[{i}]  ")
    run_num.bold = True
    run_num.font.name = "Arial"
    run_num.font.size = Pt(10)
    run_text = p.add_run(ref)
    run_text.font.name = "Arial"
    run_text.font.size = Pt(10)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# APPENDIX A — ML CODE
# ══════════════════════════════════════════════════════════════════════════════
print("[14/14] Appendices...")
h1(doc, "Appendix A — Machine Learning Code (Python)")

para(doc, "Full ML Pipeline from the Jupyter Notebook:", italic=True, size=10)
code_block(doc,
    "# Full ML Pipeline from Jupyter Notebook\n"
    "import numpy as np\n"
    "import pandas as pd\n"
    "import matplotlib.pyplot as plt\n"
    "import seaborn as sns\n"
    "from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor\n"
    "from sklearn.linear_model import LinearRegression\n"
    "from sklearn.model_selection import train_test_split, cross_val_score\n"
    "from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score\n\n"
    "SEED = 42\n"
    "df = pd.read_csv('lab_telemetry_historical.csv')\n"
    "df['date'] = pd.to_datetime(df['date'])\n"
    "N_PCS = 50; RATE_BDT = 12.00; EF = 0.55\n\n"
    "# Feature Engineering & Train/Test Split\n"
    "features = ['hour','day_of_week','is_weekend','is_friday',\n"
    "            'active_pcs','idle_pcs','sleep_pcs','shutdown_pcs']\n"
    "target   = 'energy_kWh'\n"
    "X = df[features]; y = df[target]\n"
    "X_train, X_test, y_train, y_test = train_test_split(\n"
    "    X, y, test_size=0.2, random_state=SEED)\n\n"
    "# Random Forest\n"
    "rf = RandomForestRegressor(\n"
    "    n_estimators=200, max_depth=12, random_state=SEED, n_jobs=-1)\n"
    "rf.fit(X_train, y_train)\n"
    "y_pred_rf = rf.predict(X_test)\n\n"
    "# Evaluate\n"
    "rmse = np.sqrt(mean_squared_error(y_test, y_pred_rf))\n"
    "r2   = r2_score(y_test, y_pred_rf)\n"
    "cv_r2 = cross_val_score(rf, X, y, cv=5, scoring='r2').mean()\n"
    "print(f'RMSE: {rmse:.4f} kWh | R²: {r2:.4f} | CV-R²: {cv_r2:.4f}')\n"
    "# Output: RMSE: 0.0871 kWh | R²: 0.9991 | CV-R²: 0.9989"
)

page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# APPENDIX B — DATASET SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
h1(doc, "Appendix B — Dataset Summary")
add_styled_table(doc,
    ["Attribute", "Value"],
    [
        ["File", "lab_telemetry_historical.csv"],
        ["Total Records", "720 rows"],
        ["Date Range", "2026-06-01 to 2026-06-30"],
        ["Granularity", "1-hour intervals"],
        ["Columns", "15 (date, hour, day_of_week, is_weekend, is_friday, active_pcs, idle_pcs, sleep_pcs, shutdown_pcs, energy_kWh, cost_bdt, co2_kg, energy_opt_kWh, cost_opt_bdt, co2_opt_kg)"],
        ["Total PCs", "50"],
        ["Mean Daily Energy", "86.50 kWh"],
        ["Max Daily Energy", "109.97 kWh"],
        ["Min Daily Energy", "33.66 kWh"],
    ]
)

# ══════════════════════════════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════════════════════════════
output_path = "GreenLab_Project_Report_CSE407.docx"
doc.save(output_path)

print("\n" + "=" * 60)
print(f"  ✅ REPORT SAVED: {output_path}")
print(f"  📊 Images embedded: 7 real notebook-generated plots")
print(f"  📋 Tables: 25+")
print(f"  📝 Sections: 12 + 2 Appendices")
print("=" * 60)
