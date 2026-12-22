# Green Computer Lab Power Usage Analysis System
> **Using Data Analytics, Machine Learning Energy Forecasting, and Intelligent Power Management**

![Hero Banner](assets/images/lab_hero_banner.png)

---

## 🏆 Project Overview
This project presents an intelligent Green Information System designed to analyze university computer lab power consumption, detect idle electricity waste, and optimize energy usage. Built for **XAMPP deployment** (PHP 8 + MySQL + HTML5/CSS3/JS + Python 3), the system incorporates a live 50-computer interactive lab simulation, machine learning energy predictions, multi-tier idle detection algorithms, Chart.js visualizations, automated reporting, and carbon impact evaluation.

---

## ⚙️ Technology Stack

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | HTML5, CSS3, JavaScript | Modern Glassmorphic Dark/Light Dashboard & Real-Time Simulation Engine |
| **UI Framework** | Bootstrap 5, FontAwesome 6 | Responsive grid layout, icon set, and modal components |
| **Charts & Visuals** | Chart.js | 8 Interactive chart types (Line, Bar, Pie, Scatter, Area, Heatmap) |
| **Backend API** | PHP 8 | API endpoints, authentication, database querying & Python bridge |
| **Database** | MySQL (PDO) | Relational database (`green_lab` schema with pre-seeded data) |
| **Analytics Engine** | Python 3 (`scikit-learn` / `numpy`) | Data analytics, Random Forest ML energy prediction & greedy optimization |
| **Local Hosting** | XAMPP (Apache + MySQL) | Full local stack web server environment |

---

## 📐 Overall System Architecture

```text
                     ┌────────────────────────┐
                     │     User Interface     │
                     │  (HTML5 / CSS3 / JS)   │
                     └───────────┬────────────┘
                                 │
                     ┌───────────▼────────────┐
                     │ Real-Time Simulation   │
                     │ Engine (simulator.js)  │
                     └───────────┬────────────┘
                                 │
                     ┌───────────▼────────────┐
                     │    PHP 8 API Bridge    │
                     │ (api/fetch_dashboard)  │
                     └─────┬────────────┬─────┘
                           │            │
            ┌──────────────▼──┐      ┌──▼──────────────┐
            │ MySQL Database  │      │ Python ML Engine│
            │  (green_lab)    │      │ (ml_model.py)   │
            └─────────────────┘      └─────────────────┘
```

---

## 📂 Project Folder Structure

```text
GreenLab/
├── index.php                 # Landing page & problem identification
├── dashboard.php             # Command Center telemetry dashboard
├── live_lab.php              # Interactive 50-PC lab grid simulation
├── energy.php                # Mathematical formula calculator (Eq. 1 - 4)
├── analytics.php             # Data analytics & Python ML predictions
├── recommendation.php        # AI policy recommendation engine
├── simulation.php            # Custom scenario simulator
├── environmental.php         # Environmental impact & carbon evaluation
├── reports.php               # One-click CSV export & PDF generator
├── settings.php              # Admin system configuration
├── login.php / logout.php    # Multi-role authentication (Admin, Assistant, Student)
│
├── config/
│   └── database.php          # MySQL PDO database connection
│
├── database/
│   └── green_lab.sql         # Schema & seed dataset (50 PCs, users, settings)
│
├── assets/
│   ├── css/
│   │   └── style.css         # Glassmorphic custom CSS design system
│   ├── js/
│   │   ├── simulator.js      # 50 PC state engine & live loop
│   │   ├── energy.js         # Math formula engine (Eq 1 - 4)
│   │   ├── policy.js         # Idle detection algorithm & policies
│   │   ├── charts.js         # Chart.js visualization manager
│   │   └── animation.js      # Theme switcher & digital clock
│   └── images/
│       ├── green_lab_logo.png
│       ├── lab_hero_banner.png
│       └── eco_badge.png
│
├── python/
│   ├── analytics.py          # Descriptive statistical analytics & waste patterns
│   ├── prediction.py         # Random Forest energy forecasting model
│   ├── optimizer.py          # Greedy threshold optimization algorithm
│   └── ml_model.py           # CLI JSON bridge for PHP integration
│
├── api/
│   ├── save_data.php         # Telemetry save endpoint
│   ├── fetch_dashboard.php   # Dashboard data endpoint
│   ├── recommendation.php    # AI recommendation endpoint
│   └── analytics_bridge.php  # PHP-Python execution bridge
│
├── includes/
│   ├── header.php            # Shared navigation header
│   ├── footer.php            # Shared footer & JS imports
│   └── auth.php              # Session & role helper
│
└── README.md                 # Project setup & documentation
```

---

## 🚀 Step-by-Step XAMPP Setup Guide

### Step 1: Copy Project to XAMPP `htdocs`
Copy the folder `Midterm Project` (or rename to `GreenLab`) into your XAMPP installation directory:
```
C:\xampp\htdocs\GreenLab\
```

### Step 2: Start XAMPP Control Panel
Open **XAMPP Control Panel** and click **Start** for both **Apache** and **MySQL**.

### Step 3: Import Database (`green_lab.sql`)
1. Open your browser and go to `http://localhost/phpmyadmin/`.
2. Click on **New** to create a database named `green_lab` (or skip, as the SQL file includes `CREATE DATABASE IF NOT EXISTS green_lab`).
3. Click the **Import** tab at the top.
4. Choose the file `database/green_lab.sql` from your project folder and click **Import**.

### Step 4: Python Setup (Optional / Recommended)
To run the Python Random Forest ML prediction model:
Ensure Python 3 is installed and added to PATH. Optionally install dependencies:
```bash
pip install scikit-learn numpy
```
*(Note: If Python is not installed, the PHP API automatically uses the built-in fallback analytics engine without crashing).*

### Step 5: Open Application
Launch your web browser and navigate to:
```
http://localhost/GreenLab/
```
or if directly in root:
```
http://localhost/
```

---

## 🔐 Demo Mode & Sandbox Access

This application runs in an **isolated in-memory sandbox** with synthetic workstation data (`PC-1` through `PC-50`). No external services, real databases, or real university accounts are connected.

- **Hardcoded demo passwords have been disabled** so no credential can be reused on any real service or expose real data.
- Use the one-click **Demo Role** buttons on `/login` (`admin`, `lab_assistant`, or `student`) to explore the interface safely with simulated data.
- Optionally, to enable form-based login locally, set `DEMO_PASSWORD` (and optional `DEMO_*_EMAIL` using reserved `.example` addresses) in your local environment. Do **not** use real personal or institutional credentials.

---

## 🧮 Implemented Standard Equations

$$\text{Energy Consumption } (E) = \frac{N \times P \times T}{1000} \text{ kWh}$$

$$\text{Electricity Cost } (\text{Cost}) = E \times R \text{ (BDT)}$$

$$\text{Carbon Emission } (\text{CO}_2) = E \times EF \text{ (kg CO}_2)$$

$$\text{Saving Percentage } (\%) = \left( \frac{\text{Before} - \text{After}}{\text{Before}} \right) \times 100$$

---

## 📋 Midterm Project Requirements & Question Mapping

| Requirement / Question | Implementation Details & Location |
| :--- | :--- |
| **Problem & Motivation** | Detailed on `index.php` landing page |
| **a) How many PCs & Power Rating?** | 50 Computers across 3 Labs, 180W Active Power rating (`live_lab.php`, `database/green_lab.sql`) |
| **b) Power in Active, Idle, Sleep, Off?** | Active: 180W, Idle: 95W, Sleep: 10W, Shutdown: 0W (`assets/js/energy.js`) |
| **c) Idle Detection Sensing Algorithm?** | Monitors Mouse=0, Keyboard=0, CPU<10%, Net<50KB/s for >15 mins (`assets/js/policy.js`) |
| **d) Non-Disturbing Power Policy?** | Sleep after 20 mins, Hibernate after 40 mins, Auto-Shutdown at 09:00 PM (`recommendation.php`) |
| **e) Data Analytics & Waste Patterns?** | Statistical analytics (Mean, Median, Variance) & waste pattern detection (`python/analytics.py`, `analytics.php`) |
| **f) Visualizations (Peak, Idle, Savings)?** | 8 Chart.js charts including Bar, Pie, Line, Scatter, Area (`assets/js/charts.js`) |
| **g) Risks of Auto-Shutdown/Sleep?** | Active work loss prevention & student override prompts (`index.php`, `settings.php`) |
| **Machine Learning Requirement** | Python Random Forest Regressor predicting next-day energy/cost (`python/prediction.py`) |
| **Optimization Requirement** | Greedy Threshold Energy Minimization algorithm (`python/optimizer.py`) |
| **Environmental Evaluation** | Before vs After benchmark: 20% savings, 2.53 Tons CO₂/yr, 55,000+ BDT/yr (`environmental.php`) |
| **Reports Export** | One-click CSV export and print-ready PDF generation (`reports.php`) |
