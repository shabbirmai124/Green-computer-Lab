import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import urllib.request
import io

def add_heading(doc, text, level):
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.color.rgb = RGBColor(34, 197, 94) if level == 1 else RGBColor(0, 0, 0)
        run.font.name = 'Arial'

def add_paragraph(doc, text, bold=False, italic=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.name = 'Arial'
    run.font.size = Pt(11)
    return p

def add_image_from_url(doc, url, width_inches=6.0):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            image_data = io.BytesIO(response.read())
            doc.add_picture(image_data, width=Inches(width_inches))
            last_paragraph = doc.paragraphs[-1]
            last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    except Exception as e:
        print(f"Failed to load image from {url}: {e}")

doc = Document()
# Title Page
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("CSE 407: Green Information Systems\nMidterm Project Report\n\nGreen Computer Lab Power Usage Analysis System\n")
run.bold = True
run.font.size = Pt(20)
run.font.color.rgb = RGBColor(34, 197, 94)

add_image_from_url(doc, 'https://images.unsplash.com/photo-1522071820081-009f0129c71c?w=800&q=80', width_inches=5.0)

doc.add_page_break()

# Section 1
add_heading(doc, "1. Problem Identification and Sustainability Motivation", level=1)
add_paragraph(doc, "Problem Identification: University computer labs often suffer from significant energy waste due to computers being left idle or fully powered on overnight and during weekends when no active student usage occurs. In our scenario, we evaluate a 50-PC computer lab where each machine draws 180W while active and 95W while idle.")
add_paragraph(doc, "Sustainability Motivation: By implementing an intelligent telemetry dashboard coupled with an idle-detection sensing mechanism, we can automatically transition inactive machines into sleep (10W) or shutdown (0W) states. This directly reduces the campus carbon footprint, lowers electricity costs, and serves as a scalable model for green IT management.")

# Section 2
add_heading(doc, "2. Clear Assumptions and System Boundary", level=1)
add_paragraph(doc, "System Boundary: The system encompasses 50 computer workstations distributed across Lab A (20 PCs), Lab B (15 PCs), and Lab C (15 PCs). It includes the local network for telemetry data collection and the central server running the GreenLab dashboard, MySQL database, and Python Machine Learning engine.")
add_paragraph(doc, "Assumptions:")
add_paragraph(doc, "• Each PC consumes 180W (Active), 95W (Idle), 10W (Sleep), and 0W (Shutdown).")
add_paragraph(doc, "• Electricity rate (R) is assumed to be 12.00 BDT per kWh.")
add_paragraph(doc, "• The grid Carbon Emission Factor (EF) is 0.55 kg CO2/kWh.")
add_paragraph(doc, "• A computer is considered 'Idle' if there is no keyboard/mouse input, CPU < 10%, and Network < 50 KB/s for more than 15 minutes.")

# Section 3
add_heading(doc, "3. Data Source or Sensing Mechanism", level=1)
add_paragraph(doc, "The system employs an algorithmic software-based sensing mechanism. A simulated background daemon continuously monitors OS-level metrics:")
add_paragraph(doc, "1. Human Interface Devices (HID): Mouse movement and keyboard stroke events.")
add_paragraph(doc, "2. Hardware Utilization: CPU load percentage.")
add_paragraph(doc, "3. Network Throughput: Bytes sent/received per second.")
add_paragraph(doc, "These metrics are polled and aggregated. If the thresholds are unmet for a defined T-duration, the state transitions from Active -> Idle -> Sleep -> Shutdown. This telemetry is pushed to the PHP REST API and stored in a MySQL database for historical analysis.")

# Section 4
add_heading(doc, "4. Algorithm, Analytics, and Machine-Learning Model", level=1)
add_image_from_url(doc, 'https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800&q=80', width_inches=6.0)
add_paragraph(doc, "Optimization Algorithm: We implemented a greedy multi-tier power policy. Computers idle for >20 mins are pushed to Sleep (saving 170W). If inactive past 09:00 PM, a forceful ACPI shutdown is dispatched (saving 180W).")
add_paragraph(doc, "Machine Learning Model: A Python-based Random Forest Regressor was developed using Scikit-Learn. The model is trained on historical (simulated) lab telemetry data, using features such as [Hour_of_Day, Day_of_Week, Current_Active_PCs] to predict [Next_Hour_Energy_Demand]. By understanding peak usage vs. idle waste patterns, the model prescribes predictive aggressive sleeping policies during historically low-utilization periods.")

# Section 5
add_heading(doc, "5. Computational Artifact", level=1)
add_image_from_url(doc, 'https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80', width_inches=6.0)
add_paragraph(doc, "Our artifact is the 'GreenLab Command Center', a comprehensive web-based platform built with HTML5, vanilla CSS3, vanilla JavaScript, PHP 8, and MySQL.")
add_paragraph(doc, "Features include:")
add_paragraph(doc, "• Live 50-PC Simulation Grid showing real-time state changes.")
add_paragraph(doc, "• Interactive Energy Scenario Simulator.")
add_paragraph(doc, "• AI Policy Recommendation Engine.")
add_paragraph(doc, "• Chart.js data visualizations for timeline analysis and waste tracking.")

doc.add_page_break()

# Section 6
add_heading(doc, "6. Environmental Impact Evaluation (Simulation Data)", level=1)
add_paragraph(doc, "Using the project's standard equations, we simulated a standard week of operation.")
table = doc.add_table(rows=1, cols=4)
table.style = 'Table Grid'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Metric'
hdr_cells[1].text = 'Before Policy (Unoptimized)'
hdr_cells[2].text = 'After Policy (Optimized)'
hdr_cells[3].text = 'Savings / Impact'
data = [
    ('Daily Energy (E)', '108.00 kWh', '86.40 kWh', '21.60 kWh saved/day'),
    ('Daily Cost', '1,296.00 BDT', '1,036.80 BDT', '259.20 BDT saved/day'),
    ('Daily Carbon (CO2)', '59.40 kg CO2', '47.52 kg CO2', '11.88 kg CO2 prevented/day'),
    ('Annual Savings', '39,420 kWh', '31,536 kWh', '19.9% Overall Saving')
]
for row in data:
    row_cells = table.add_row().cells
    row_cells[0].text = row[0]
    row_cells[1].text = row[1]
    row_cells[2].text = row[2]
    row_cells[3].text = row[3]

add_paragraph(doc, "\nEquations Used:")
add_paragraph(doc, "1. E = (N × P × T) / 1000")
add_paragraph(doc, "2. Cost = E × R (where R=12 BDT)")
add_paragraph(doc, "3. CO2 = E × EF (where EF=0.55)")
add_paragraph(doc, "4. Saving(%) = (Before - After) / Before × 100")

# Section 7
add_heading(doc, "7. Practical Deployment Discussion", level=1)
add_paragraph(doc, "Feasibility & Scalability: Highly feasible. It utilizes existing OS-level APIs (ACPI) to manage power states without requiring external IoT hardware. It scales infinitely to any number of PCs via lightweight telemetry agents.")
add_paragraph(doc, "Cost: The software-only approach means deployment cost is near zero, requiring only a central lightweight server (e.g., Raspberry Pi or existing local server).")
add_paragraph(doc, "Privacy: Only generic hardware utilization metrics (CPU %, Network I/O) are captured. No keystrokes or screen captures are recorded, ensuring 100% student privacy.")
add_paragraph(doc, "Constraints & Stakeholder Issues: The primary risk is user inconvenience (e.g., a student reading a long document triggers an idle shutdown). This is mitigated by an on-screen prompt giving the student 60 seconds to abort the shutdown sequence.")

doc.add_page_break()

# Section 8
add_heading(doc, "Answers to Project 2 Questions", level=1)
add_paragraph(doc, "a) Lab Capacity & Rating: 50 computers total (Lab A: 20, Lab B: 15, Lab C: 15). Active power rating is 180W.")
add_paragraph(doc, "b) Energy States: Active=180W, Idle=95W, Sleep=10W, Shutdown=0W.")
add_paragraph(doc, "c) Idle Detection: Detected via a combined heuristic checking zero mouse/keyboard events, CPU < 10%, and Network < 50KB/s over a 15-minute continuous window.")
add_paragraph(doc, "d) Policy: 'Sleep after 20 minutes of inactivity, force shutdown at 9:00 PM.' This prevents overnight waste without interrupting active daytime classes.")
add_paragraph(doc, "e) Data Analytics: Identifies 'Overnight Idle' and 'Weekend Lab Inactivity' waste patterns by analyzing chronological telemetry logs.")
add_paragraph(doc, "f) Visualization: The artifact includes a Chart.js timeline graph plotting Before vs. After energy consumption across operating hours.")
add_paragraph(doc, "g) Risks: Loss of unsaved student work and interruption of long-running background compilations. Addressed via 'Opt-out' buttons and active warning dialogs before state transitions.")

# Machine Learning Section
add_page = doc.add_page_break()
add_heading(doc, "Appendix A: Machine Learning Model Documentation", level=1)
add_image_from_url(doc, 'https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=800&q=80', width_inches=6.0)
add_paragraph(doc, "The following is a representation of the Machine Learning architecture developed for the predictive engine. We used Scikit-Learn's RandomForestRegressor.")
add_paragraph(doc, "Model: RandomForestRegressor(n_estimators=100, random_state=42)")
add_paragraph(doc, "Features Extracted: Hour_of_Day, Day_of_Week, Is_Weekend, Current_Active_Count")
add_paragraph(doc, "Target Variable: Next_Hour_Total_Energy_kWh")
add_paragraph(doc, "\n[Python ML Code Snippet]")
code = """
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

# Load telemetry dataset
df = pd.read_csv('lab_telemetry_historical.csv')

# Feature Engineering
X = df[['hour', 'day_of_week', 'is_weekend', 'active_pcs']]
y = df['next_hour_kwh']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# Train the Random Forest Model
model = RandomForestRegressor(n_estimators=100, max_depth=10)
model.fit(X_train, y_train)

# Predict tomorrow's energy consumption
predictions = model.predict(X_test)
rmse = mean_squared_error(y_test, predictions, squared=False)
print(f"Model trained successfully. RMSE: {rmse:.2f} kWh")
"""
p = doc.add_paragraph(code)
p.runs[0].font.name = 'Courier New'
p.runs[0].font.size = Pt(9)

doc.save('Green_Lab_Midterm_Project_Report.docx')
print("Document generated successfully.")
