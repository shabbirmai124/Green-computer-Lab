# Green Computer Lab Power Usage Analysis System

<div align="center">

![Green Computer Lab Hero Banner](assets/images/lab_hero_banner.png)

<p>
  <img src="assets/images/green_lab_logo.png" alt="Green Computer Lab Logo" width="120" />
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="assets/images/eco_badge.png" alt="Green Information System Energy Efficiency Badge" width="120" />
</p>

**An intelligent Green Information System for monitoring university computer labs, detecting idle electricity waste, applying automated power-saving policies, forecasting next-day energy usage with Machine Learning, and evaluating cost & CO₂ reductions.**

*CSE 407 Midterm Project — Green Information Systems (East West University)*

**Author:** Md Shabbir Mia &nbsp;|&nbsp; **Email:** [shabbirmia520@gmail.com](mailto:shabbirmia520@gmail.com)

</div>

---

## Table of Contents

1. [Project Purpose & Problem Statement](#1-project-purpose--problem-statement)
2. [How the System Runs (Current Runtime Architecture)](#2-how-the-system-runs-current-runtime-architecture)
3. [Languages, Frameworks & Libraries Used (and Why)](#3-languages-frameworks--libraries-used-and-why)
4. [Complete Project Structure & File-by-File Purpose](#4-complete-project-structure--file-by-file-purpose)
5. [All Web Pages & Routes](#5-all-web-pages--routes)
6. [Backend API Endpoints](#6-backend-api-endpoints)
7. [10 Website Visuals & Page Gallery](#7-10-website-visuals--page-gallery)
8. [Machine Learning Plots & Analytical Screenshots (10+ Charts)](#8-machine-learning-plots--analytical-screenshots-10-charts)
9. [Core Algorithms & Power States](#9-core-algorithms--power-states)
10. [Standard Mathematical Equations](#10-standard-mathematical-equations)
11. [Demo Sandbox Login & Security Notes](#11-demo-sandbox-login--security-notes)
12. [Environment Variables (`.env.example`)](#12-environment-variables-envexample)
13. [How to Run Locally](#13-how-to-run-locally)
14. [Note on Live Browser Screenshots](#14-note-on-live-browser-screenshots)
15. [Academic Requirement Mapping (Questions a–g)](#15-academic-requirement-mapping-questions-ag)

---

## 1. Project Purpose & Problem Statement

University computer labs often leave dozens of desktop computers powered on or sitting **idle** between classes, during lunch breaks, overnight, and on weekends. Even without active student input, an idle desktop PC still draws substantial power (~95 W vs ~10 W in sleep or 0 W off).

This system models **50 desktop computers** across **3 university labs**:

| Lab Name | Computer Range | Number of PCs | Active Rating |
| :--- | :--- | :---: | :---: |
| **Lab A** | PC-1 to PC-20 | 20 | 180 W / PC |
| **Lab B** | PC-21 to PC-35 | 15 | 180 W / PC |
| **Lab C** | PC-36 to PC-50 | 15 | 180 W / PC |
| **Total** | **PC-1 to PC-50** | **50** | **9,000 W max load** |

**What the application solves:**
- Tracks simulated live power states (`active`, `idle`, `sleep`, `shutdown`) for all 50 workstations.
- Detects wasted energy using a multi-signal idle detection algorithm (mouse, keyboard, CPU, network).
- Applies non-disruptive automated power policies (`Sleep After 20 Min`, `Hibernate After 15 Min`, `Night / Weekend Shutdown`, or `Never Sleep`).
- Displays descriptive statistics, detected waste patterns, and **pre-computed Machine Learning predictions** (stored in `api/ml_output.json` and visualized across `ml_plots/`).
- Calculates electricity bills in **BDT** (Bangladesh Taka) and carbon footprint in **kg CO₂** using standard equations.
- Exports sustainability audit data as **CSV** or print-ready **PDF**.

---

## 2. How the System Runs (Current Runtime Architecture)

This repository originally started as a **PHP 8 + MySQL (XAMPP) + Python ML** project. It has been **migrated to run directly on Node.js (Express 5 + EJS)** with an in-memory data store and pre-generated ML analytics JSON so it runs cleanly without needing Apache, PHP, MySQL, or Python installed at runtime.

```text
┌────────────────────────────────────────────────────────────────┐
│                        Browser (Client)                        │
│  EJS-rendered HTML  •  Bootstrap 5  •  Chart.js  •  FontAwesome│
│  assets/js/: simulator.js, energy.js, policy.js, charts.js,    │
│              animation.js  •  assets/css/style.css             │
└───────────────────────────────┬────────────────────────────────┘
                                │ HTTP (Port 3000, 0.0.0.0)
┌───────────────────────────────▼────────────────────────────────┐
│                 Express 5 Web Server (server.js)               │
│  • Serves all 11 EJS pages (clean URLs + legacy .php aliases)  │
│  • Session auth via express-session (demo roles + optional pw) │
│  • JSON API endpoints (/api/fetch_dashboard, /api/save_data,   │
│    /api/analytics_bridge, /api/recommendation, /api/ml_output) │
│  • Static files: /assets/* and /ml_plots/*                     │
│  • CSV report download (/reports.php?export=csv)               │
└───────────────┬────────────────────────────────┬───────────────┘
                │                                │
┌───────────────▼───────────────┐ ┌──────────────▼───────────────┐
│   In-Memory Data Store        │ │   Pre-Computed ML Output     │
│   (data/store.js)             │ │   (api/ml_output.json)       │
│  • 50 seeded computers        │ │  • Random Forest prediction  │
│  • Demo users (admin/assist/  │ │  • 30-day savings summary    │
│    student)                   │ │  • Descriptive statistics    │
│  • Energy logs, policies,     │ │  • Waste patterns            │
│    simulation history,        │ │  • + Fallback payload in     │
│    admin settings             │ │    data/store.js if missing  │
└───────────────────────────────┘ └──────────────────────────────┘
```

---

## 3. Languages, Frameworks & Libraries Used (and Why)

| Language / Tool | Where Used | Purpose in This Project |
| :--- | :--- | :--- |
| **JavaScript (ES Modules, Node.js ≥ 20)** | `server.js`, `data/store.js` | Runs the web server, routes, session authentication, CSV export, and REST API endpoints. |
| **JavaScript (Browser / Client-Side)** | `assets/js/*.js` & inline scripts in `views/*.ejs` | Powers the live 50-PC simulation loop, energy equation calculator, idle detection engine, Chart.js charts, theme switcher, digital clock, and toast notifications. |
| **EJS (Embedded JavaScript Templates `^7.0.2`)** | `views/*.ejs`, `views/partials/*.ejs` | Server-side HTML templating that injects dynamic telemetry, ML metrics, settings, recommendations, and user session state into web pages. |
| **HTML5** | Rendered from `views/*.ejs` | Defines page structure, semantic layout, forms, tables, sliders, and canvas elements for charts. |
| **CSS3** | `assets/css/style.css` | Implements the custom dark/light glassmorphic monochrome design system, sidebar navigation, PC grid styling, equation cards, and status badges. |
| **Express (`^5.3.0`)** | `server.js` | HTTP web framework handling routing (both clean paths like `/dashboard` and legacy `.php` paths like `/dashboard.php`), middleware, static assets, and API responses. |
| **Custom Session Manager (`lib/auth.js`)** | `lib/auth.js`, `server.js` | Manages opaque server-side sessions (`guest`, `student`, `lab_assistant`, `admin`), CSRF tokens, rate limiting, and iframe-safe cookies (`express-session` remains in `package.json` from the initial import). |
| **bcryptjs (`^3.0.3`)** | `data/store.js`, `server.js` | Securely hashes and verifies passwords and single-use 2FA backup recovery codes on the server. |
| **qrcode** | `server.js` | Generates private, local PNG data-URL QR codes for TOTP authenticator app enrollment (secrets never leave the server to third-party QR APIs). |
| **Node.js `node:crypto` (Built-in)** | `lib/auth.js`, `lib/totp.js` | Implements RFC 6238 TOTP 6-digit verification, Base32 encoding, opaque session tokens, CSRF tokens, and timing-safe comparisons. |
| **Bootstrap 5.3.2 (CDN)** | `views/partials/header.ejs`, `footer.ejs` | Responsive grid system, tables, buttons, form controls, and toast notifications. |
| **Chart.js (CDN)** | `assets/js/charts.js` | Interactive browser charts (doughnut, line, bar, area comparison, scatter plot). |
| **Font Awesome 6.4.2 (CDN)** | `views/partials/header.ejs` | UI icons for navigation, status indicators, equations, and metrics. |
| **JSON** | `api/ml_output.json`, `package.json` | Stores pre-computed Python ML analytics output and Node.js project manifest/scripts. |
| **Python (Origin / Offline ML Artifacts)** | Generated `api/ml_output.json` & `ml_plots/*.png` | Originally trained Random Forest, Gradient Boosting, and Linear Regression models offline to produce the saved metrics and 20 PNG charts shipped in this repository. *(Runtime Python is no longer required.)* |
| **Markdown** | `README.md` | Project documentation. |

---

## 4. Complete Project Structure & File-by-File Purpose

```text
Green-computer-Lab/
├── server.js                      # Main Express 5 server (all page routes, APIs, CSV export, auth)
├── package.json                   # Node.js dependencies and scripts (dev, start, build, lint)
├── .env.example                   # Template list of optional environment variables (no secrets)
├── README.md                      # This full documentation file
├── LICENSE                        # Project license
│
├── data/
│   └── store.js                   # In-memory seed store (50 PCs, demo users, logs, recommendations,
│                                  # admin settings, simulation history, auth audit logs, ML loader)
│
├── lib/
│   ├── auth.js                    # Server-side sessions, HTTPS iframe cookie config, CSRF, rate limit
│   └── totp.js                    # RFC 6238 TOTP 2FA generator/verifier, Base32 & recovery codes
│
├── api/
│   └── ml_output.json             # Pre-computed ML engine output (stats, RF prediction, 30d summary)
│
├── assets/
│   ├── css/
│   │   └── style.css              # Dark/light theme variables, glass cards, sidebar, PC grid, badges
│   ├── js/
│   │   ├── energy.js              # EnergyEngine: Equations (1)-(4) & full telemetry aggregator
│   │   ├── policy.js              # PolicyEngine: 4-signal idle detector & policy presets/recommendations
│   │   ├── simulator.js           # LabSimulator: live 50-PC simulation loop, filters, speed, toast details
│   │   ├── charts.js              # LabCharts: initializes & updates all 5 Chart.js visualizations
│   │   └── animation.js           # Live clock, dark/light theme toggle, card fade-ins, toast helper
│   └── images/
│       ├── lab_hero_banner.png    # Project hero banner illustration
│       ├── green_lab_logo.png     # Project circular brand logo
│       └── eco_badge.png          # Energy efficiency badge artwork
│
├── ml_plots/                      # 20 saved PNG analytical & ML diagnostic plots
│   ├── 1_daily_energy_comparison.png
│   ├── 2_hourly_energy_profile.png
│   ├── 2_hourly_profile.png
│   ├── 3_correlation_heatmap.png
│   ├── 3_feature_importance.png
│   ├── 4_actual_vs_predicted.png
│   ├── 4_energy_by_day_boxplot.png
│   ├── 5_actual_vs_predicted.png
│   ├── 5_model_comparison.png
│   ├── 6_co2_pie.png
│   ├── 6_feature_importance.png
│   ├── 7_model_comparison_rmse.png
│   ├── 8_environmental_impact.png
│   ├── 9_pc_usage_heatmap.png
│   ├── 10_residual_plot.png
│   ├── 11_waste_pattern_analysis.png
│   ├── 12_cumulative_savings.png
│   ├── nb_eda_overview.png
│   ├── nb_environmental_impact.png
│   └── nb_model_diagnostics.png
│
└── views/
    ├── partials/
    │   ├── header.ejs             # Shared HTML <head>, sidebar nav, top header bar, clock & theme toggle
    │   └── footer.ejs             # Shared Bootstrap toast container & JS module script imports
    ├── index.ejs                  # Introduction, problem statement, Questions (a)-(g), Equations (1)-(4)
    ├── dashboard.ejs              # Telemetry Command Center with KPIs, state counts, 3 charts & lab table
    ├── live_lab.ejs               # Interactive 50-PC grid with lab filters, speed, pause, policy dropdown
    ├── energy.ejs                 # Interactive slider-based calculator for Equations (1)-(3)
    ├── analytics.ejs              # ML forecast cards, descriptive statistics, waste patterns & scatter plot
    ├── recommendation.ejs         # AI Policy Recommendation table & cards with instant apply toast
    ├── simulation.ejs             # Custom scenario simulator (PC count, wattage, hours, policy ratio)
    ├── environmental.ejs          # Carbon evaluation, tree offset equivalence, Before vs After matrix
    ├── reports.ejs                # Audit table preview, CSV download button, Print/PDF button
    ├── settings.ejs               # Admin-protected tariff, emission factor, timeouts & global policy form
    ├── account.ejs                # Account & Security Center (local QR 2FA setup, recovery codes, password, logs)
    └── login.ejs                  # GreenLab Authenticator (Sign In, Create Account, 6-digit 2FA, Demo Access)
```

---

## 5. All Web Pages & Routes

Every page supports **both** clean URLs and original `.php` URL aliases for full backward compatibility:

| Clean Route | Legacy Alias | Template | Purpose |
| :--- | :--- | :--- | :--- |
| `/` | `/index.php` | `views/index.ejs` | Landing page, hero banner, project questions (a)–(g), standard equations, lab visuals. |
| `/dashboard` | `/dashboard.php` | `views/dashboard.ejs` | KPI summary cards, state distribution counts, hourly timeline, pie & bar charts, lab table. |
| `/live_lab` | `/live_lab.php` | `views/live_lab.ejs` | Live 50-PC interactive grid across Labs A, B, and C with pause, 1x/5x/10x speed, and policy switching. |
| `/energy` | `/energy.php` | `views/energy.ejs` | Interactive calculator where sliders adjust `N`, `P`, `T`, rate, and emission factor in real time. |
| `/analytics` | `/analytics.php` | `views/analytics.ejs` | Random Forest forecast, statistical summary, detected waste patterns, and idle-vs-waste scatter chart. |
| `/recommendation` | `/recommendation.php` | `views/recommendation.ejs` | Active policy status, recommendation table, detailed policy cards, and estimated BDT/month savings. |
| `/simulation` | `/simulation.php` | `views/simulation.ejs` | Custom scenario modeling (`0%` to `35%` savings policy modes) with weekly comparison chart. |
| `/environmental` | `/environmental.php` | `views/environmental.ejs` | Carbon footprint equations, Before vs After comparison matrix, annual CO₂ and tree offset equivalence. |
| `/reports` | `/reports.php` | `views/reports.ejs` | Sustainability audit preview table (first 15 of 50 PCs), full CSV download (`?export=csv`), and Print/PDF. |
| `/settings` | `/settings.php` | `views/settings.ejs` | Admin-only form (CSRF-protected) to update electricity rate, emission factor, sleep/shutdown timeouts, and global policy. |
| `/account` | `/account.php` | `views/account.ejs` | Authenticated Account & Security Center: local QR 2FA setup/disable, backup recovery codes, password change, and security log. |
| `/login` | `/login.php` | `views/login.ejs` | GreenLab Authenticator: Email/Password Sign In, Student Account Registration, First-Run Admin Setup, 6-digit 2FA check, and Quick Demo Access. |
| `/logout` | `/logout.php` | *(redirect)* | Destroys the server session, clears cookie, logs audit event, and redirects to `/login.php`. |

---

## 6. Backend API Endpoints

| Method | Endpoint (+ `.php` alias) | Description |
| :--- | :--- | :--- |
| `GET` | `/api/fetch_dashboard` (`/api/fetch_dashboard.php`) | Returns JSON summary: PC count, electricity rate, emission factor, active policy, and state counts. |
| `GET` | `/api/analytics_bridge` (`/api/analytics_bridge.php`) | Returns the loaded `api/ml_output.json` payload (or the in-memory fallback payload). |
| `GET` | `/api/recommendation` (`/api/recommendation.php`) | Returns all policy recommendations sorted newest-first. |
| `GET` | `/api/ml_output.json` | Serves the raw pre-computed ML output JSON file directly. |
| `POST` | `/api/save_data` (`/api/save_data.php`) | Accepts `{ computers: [...] }`, computes wattage/kWh/cost/CO₂, logs to in-memory `energyLogs`, and updates PC states. |
| `GET` | `/reports.php?export=csv` | Generates and downloads `GreenLab_Energy_Report_YYYY-MM-DD.csv` containing all 50 workstations. |

---

## 7. 10 Website Visuals & Page Gallery

Below are the **10 real reference images** embedded directly across the pages of this live web application (`views/*.ejs`):

| # | Website Page | Preview | Description |
| :---: | :--- | :---: | :--- |
| **1** | **Introduction Hero** (`/`) | <img src="https://images.unsplash.com/photo-1522071820081-009f0129c71c?w=600&q=80" alt="Students working in computer lab" width="280" /> | Hero illustration on `views/index.ejs` representing collaborative university computer lab usage. |
| **2** | **Computer Lab Infrastructure** (`/`) | <img src="https://images.unsplash.com/photo-1517694712202-14dd9538aa97?w=600&q=80" alt="Computer lab workstation setup" width="280" /> | Workstation reference card illustrating the 50 monitored 180 W lab computers. |
| **3** | **Power Grid & Sensing** (`/`, `/simulation`) | <img src="https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=600&q=80" alt="Global grid network visualization" width="280" /> | Represents connected telemetry sensing, predictive modeling, and scenario simulation. |
| **4** | **Telemetry Dashboard** (`/dashboard`) | <img src="https://images.unsplash.com/photo-1497366216548-37526070297c?w=600&q=80" alt="Modern university lab interior" width="280" /> | Featured in the "About This System" card on the Telemetry Command Center dashboard. |
| **5** | **Live 50-PC Lab** (`/live_lab`) | <img src="https://images.unsplash.com/photo-1524178232363-1fb2b075b655?w=600&q=80" alt="Classroom lab environment" width="280" /> | Reference image explaining the Active → Idle → Sleep → Shutdown simulation transitions. |
| **6** | **Energy Formulas** (`/energy`) | <img src="https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?w=600&q=80" alt="Electrical power infrastructure" width="280" /> | Full-width banner above the interactive Equations (1)–(3) calculator. |
| **7** | **Analytics & ML** (`/analytics`) | <img src="https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=600&q=80" alt="Data analytics charts screen" width="280" /> | Hero visual on the Data Analytics & Machine Learning forecast module. |
| **8** | **Policy Engine & Settings** (`/recommendation`, `/settings`) | <img src="https://images.unsplash.com/photo-1518770660439-4636190af475?w=600&q=80" alt="Circuit board hardware technology" width="280" /> | Hardware/automation visual backing the AI Policy Engine and System Settings pages. |
| **9** | **Carbon Evaluation** (`/environmental`) | <img src="https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=600&q=80" alt="Green forest canopy" width="280" /> | Sustainability banner paired with the 2.53 Tons/year CO₂ reduction and 126-tree offset calculation. |
| **10** | **Export Reports** (`/reports`) | <img src="https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=600&q=80" alt="Sustainability audit reports" width="280" /> | Audit & reporting visual beside the one-click CSV export and print-ready PDF tools. |

---

## 8. Machine Learning Plots & Analytical Screenshots (10+ Charts)

These **actual PNG charts** are stored inside `ml_plots/` and served statically by Express at `/ml_plots/<filename>`:

### 1. Daily Energy Consumption: Before vs After Green Policy
![Daily Energy Comparison](ml_plots/1_daily_energy_comparison.png)
Compares 30 days of baseline vs optimized energy consumption. Weekday usage drops visibly while weekends stay low — achieving an **average daily saving of 19.6 kWh**.

### 2. Average Hourly Energy Profile (Lab Usage Pattern)
![Hourly Energy Profile](ml_plots/2_hourly_energy_profile.png)
Highlights peak lab energy demand between **08:00–11:00** (peaking at **6.7 kWh at 10:00**) and **14:00–17:00** (~6.3–6.5 kWh), a lunch dip at 12:00–13:00 (~4.1–4.2 kWh), and low overnight draw (1.2–1.5 kWh).

### 3. Feature Correlation Matrix — GreenLab Telemetry
![Correlation Heatmap](ml_plots/3_correlation_heatmap.png)
Shows strong positive correlation between **Active PCs** and energy/cost/CO₂ (`+0.99`), and strong negative correlation between **Shutdown PCs** and energy/cost/CO₂ (`-0.98`).

### 4. Energy Distribution by Day of Week
![Energy by Day Boxplot](ml_plots/4_energy_by_day_boxplot.png)
Box plots show high energy variance across weekdays (Monday–Friday, mean ~4.3 kWh/hour) compared to consistently low consumption on Saturday and Sunday.

### 5. Actual vs Predicted Energy Consumption
![Actual vs Predicted](ml_plots/5_actual_vs_predicted.png)
Plots predicted vs actual hourly kWh values tightly along the ideal diagonal fit line (`slope = 1.000`).

### 6. Random Forest Feature Importance Ranking
![Feature Importance](ml_plots/6_feature_importance.png)
Ranks input features driving predictions: **Active PCs (96.5%)**, **Shutdown PCs (2.9%)**, **Idle PCs (0.5%)**, and **Sleep PCs (0.1%)**.

### 7. Model Performance Comparison (RMSE, MAE, R²)
![Model Comparison](ml_plots/7_model_comparison_rmse.png)
Compares **Random Forest**, **Gradient Boosting**, and **Linear Regression**:
- Random Forest: RMSE `0.0871`, MAE `0.0502`, R² `0.9991`
- Gradient Boosting: RMSE `0.0848`, MAE `0.0401`, R² `0.9991`
- Linear Regression: RMSE `0.0000`, MAE `0.0000`, R² `1.0000` (exact linear relationship from synthetic wattage formula)

### 8. Environmental Impact — Before vs After Green Policy (30 Days)
![Environmental Impact Pie Charts](ml_plots/8_environmental_impact.png)
30-day totals from `api/ml_output.json`:
- **Energy:** `2,595 kWh` total → `588 kWh` saved (`22.6%`)
- **Cost:** `31,140 BDT` total → `7,051 BDT` saved (`22.6%`)
- **CO₂:** `1,427 kg` total → `323 kg` saved (`22.6%`)

### 9. Active PC Usage Heatmap (Hour × Day of Week)
![PC Usage Heatmap](ml_plots/9_pc_usage_heatmap.png)
Visualizes average active computers by hour and weekday. Peak occupancy reaches **44–48 active PCs** during morning classes (08:00–11:00) and **38–45 active PCs** in the afternoon (14:00–17:00), dropping to **1–4 PCs** overnight and on weekends.

### 10. Energy Waste Pattern Analysis by Time Period
![Waste Pattern Analysis](ml_plots/11_waste_pattern_analysis.png)
Compares average kWh before vs after policy across five time windows (`Night 0–5`, `Morning 6–8`, `Working 9–17`, `Evening 18–21`, `Late Night 22–23`) alongside average wasted idle and sleep PCs (up to **15 wasted PCs** during night and evening periods).

### 11. Cumulative Savings Over 30 Days (Energy & Cost)
![Cumulative Savings](ml_plots/12_cumulative_savings.png)
Tracks steady 30-day savings reaching **588 kWh**, **7,051 BDT**, and **323.2 kg CO₂** prevented.

---

## 9. Core Algorithms & Power States

### Power Rating Constants (`assets/js/energy.js` & `data/store.js`)

| State | Power Draw | Description |
| :--- | :---: | :--- |
| **Active** | `180 W` | Student actively using mouse/keyboard, CPU ≥ 10%, or network ≥ 50 KB/s |
| **Idle** | `95 W` | Powered on with no input for 5+ minutes |
| **Sleep** | `10 W` | Low-power ACPI sleep state after policy timeout |
| **Shutdown** | `0 W` | Powered off completely |

### 4-Signal Idle Detection Algorithm (`assets/js/policy.js`)

A workstation is considered **active** if any of the following are true:
- `mouseEvents > 0` OR `keyEvents > 0`
- `cpuPercent >= 10` OR `netKbps >= 50`

Otherwise, its `idleMinutes` determines its target state using the selected policy:

| Policy Key | Display Name | Sleep Timeout | Shutdown Timeout |
| :--- | :--- | :---: | :---: |
| `NONE` | Never Sleep | ∞ | ∞ |
| `BALANCED` | Sleep After 20 Minutes | 20 min | 90 min |
| `AGGRESSIVE` | Hibernate After 15 Minutes | 15 min | 45 min |
| `NIGHT` | Night / Weekend Mode | 5 min | 15 min |

---

## 10. Standard Mathematical Equations

| Equation | Formula | Units / Meaning |
| :--- | :--- | :--- |
| **Eq (1) — Energy** | `E = (N × P × T) / 1000` | Energy in kilowatt-hours (`kWh`) for `N` PCs, `P` Watts, `T` hours |
| **Eq (2) — Cost** | `Cost = E × R` | Electricity cost in `BDT` (`R` default = `12.00 BDT/kWh`) |
| **Eq (3) — Carbon** | `CO₂ = E × EF` | Emissions in `kg CO₂` (`EF` default = `0.55 kg CO₂/kWh` grid factor) |
| **Eq (4) — Saving %** | `Saving (%) = ((Before − After) / Before) × 100` | Percentage reduction from baseline |
| **Tree Offset** | `Trees = CO₂_saved_annual / 20` | Approximate annual trees equivalent (20 kg CO₂ / tree / year) |

---

## 11. Authenticator, 2FA & Security Notes

This application includes a full **GreenLab Authenticator** and **Account & Security Center** built with zero hardcoded passwords:

- **Sign In (`/login`)**: Email & password login with show/hide password toggles, per-IP+email rate limiting, and session rotation after sign-in.
- **Create Account (`/login` → Create Account)**: Register new `student` accounts with live password-strength validation (`8+ chars`, letters, and numbers) and bcrypt hashing.
- **First-Run Admin Setup**: When `DEMO_PASSWORD` is unset and no admin password exists yet, a one-time setup tab lets you claim the admin password; it locks permanently once saved.
- **Quick Demo Access**: One-click demo role buttons (`admin@greenlab.example`, `assistant@greenlab.example`, `student@greenlab.example`) using reserved `.example` addresses.
- **Two-Factor Authenticator (`/account`)**: RFC 6238 TOTP setup using a **locally generated QR code** (secrets never leave the server) plus manual Base32 key, replay protection, and 6 single-use bcrypt-hashed backup recovery codes.
- **CSRF & Cookie Protection**: All state-changing forms verify per-session CSRF tokens, and cookies use `HttpOnly; Secure; SameSite=None; Partitioned` over HTTPS (and `HttpOnly; SameSite=Lax` on local HTTP).
- Data resets when the server restarts because `data/store.js` stores mutations in memory.

---

## 12. Environment Variables (`.env.example`)

| Variable | Required? | Purpose |
| :--- | :---: | :--- |
| `PORT` | No | Server port (defaults to `3000`). |
| `SESSION_SECRET` | No | Express session signing secret (auto-generated securely if omitted). |
| `DEMO_PASSWORD` | No | Enables password form login on `/login` when set. |
| `DEMO_ADMIN_EMAIL` | No | Overrides default `admin@greenlab.example`. |
| `DEMO_ASSISTANT_EMAIL` | No | Overrides default `assistant@greenlab.example`. |
| `DEMO_STUDENT_EMAIL` | No | Overrides default `student@greenlab.example`. |
| `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASS` | No | Legacy placeholder variables from the original MySQL schema (unused in the current in-memory Node.js build). |

---

## 13. How to Run Locally

```bash
# 1. Install dependencies (Node.js >= 20 required)
npm install

# 2. Verify syntax & build checks
npm run build
npm run lint

# 3. Start the server (listens on http://0.0.0.0:3000)
npm run dev
```

Then open **`http://localhost:3000`** in your browser.

---

## 14. Note on Live Browser Screenshots

Automated live browser screenshot capture (Chromium/Playwright/Puppeteer) is **not available** in this headless container runtime, so this README documents:
1. **All 10 real website images** currently rendered inside the live application pages (Section 7).
2. **All 11 verified ML visualization charts** from `ml_plots/` (Section 8).
3. **All 3 local brand assets** from `assets/images/`.

To capture full-page screenshots of the live UI yourself locally, start the server (`npm run dev`), open each route (`/`, `/dashboard.php`, `/live_lab.php`, `/energy.php`, `/analytics.php`, `/recommendation.php`, `/simulation.php`, `/environmental.php`, `/reports.php`, `/settings.php`), and save screenshots with your browser's built-in DevTools (`Ctrl+Shift+P` → *Capture full size screenshot*).

---

## 15. Academic Requirement Mapping (Questions a–g)

| Requirement / Question | Implementation Location |
| :--- | :--- |
| **Problem & Motivation** | `views/index.ejs` (`/`) |
| **a) How many PCs & Power Rating?** | 50 PCs across Lab A (20), Lab B (15), Lab C (15) at 180 W active (`data/store.js`, `views/live_lab.ejs`) |
| **b) Power in Active, Idle, Sleep, Off?** | Active `180 W`, Idle `95 W`, Sleep `10 W`, Shutdown `0 W` (`assets/js/energy.js`) |
| **c) Idle Detection Sensing Algorithm?** | Mouse = 0, Keyboard = 0, CPU < 10%, Network < 50 KB/s (`assets/js/policy.js`) |
| **d) Non-Disturbing Power Policy?** | Balanced (20m/90m), Aggressive (15m/45m), Night (5m/15m) (`assets/js/policy.js`, `views/recommendation.ejs`) |
| **e) Data Analytics & Waste Patterns?** | Pre-computed stats, overnight/weekend waste patterns & plots (`api/ml_output.json`, `views/analytics.ejs`, `ml_plots/`) |
| **f) Visualizations (Peak, Idle, Savings)?** | 5 live Chart.js charts (`assets/js/charts.js`) + 20 static ML PNG plots (`ml_plots/`) |
| **g) Risks of Auto-Shutdown/Sleep?** | Work-loss prevention & student override notes (`views/index.ejs`, `views/settings.ejs`) |
| **Environmental Evaluation** | Before vs After benchmarks, CO₂ saved, tree equivalence (`views/environmental.ejs`) |
| **Reports Export** | Full 50-PC CSV download & print-ready PDF (`server.js`, `views/reports.ejs`) |

---

## Author & Contact

- **Name:** Md Shabbir Mia
- **Email:** [shabbirmia520@gmail.com](mailto:shabbirmia520@gmail.com)
- **Project:** Green Computer Lab Power Usage Analysis System (CSE 407 — East West University)
