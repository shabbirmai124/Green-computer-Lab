<?php
// index.php — Introduction & Problem Statement
require_once __DIR__ . '/includes/header.php';
?>

<!-- Hero Banner with Real Tech Image -->
<div class="glass-card mb-4 p-0 overflow-hidden" style="border:1px solid rgba(255,255,255,0.08); background:linear-gradient(135deg, #111111 0%, #1a1a1a 100%);">
    <div class="row g-0 align-items-center">
        <div class="col-lg-7 p-4 p-md-5">
            <div class="d-flex align-items-center gap-2 mb-3">
                <span style="font-size:0.7rem; background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.15); padding:3px 10px; border-radius:20px; color:rgba(255,255,255,0.7); text-transform:uppercase; letter-spacing:0.08em;">
                    CSE 407 Midterm Project — East West University
                </span>
            </div>
            <h1 class="hero-title">Green Computer Lab<br>Power Usage Analysis System</h1>
            <p class="hero-subtitle">
                An intelligent computing-based sustainability solution leveraging real-time simulation,
                data analytics, machine learning energy forecasting, and greedy optimization algorithms to reduce
                university computer lab power waste and carbon emissions.
            </p>
            <div class="mt-4 d-flex gap-2">
                <a href="dashboard.php" class="btn-eco"><i class="fa-solid fa-gauge-high me-1"></i> Open Dashboard</a>
                <a href="live_lab.php" class="btn btn-outline-light btn-sm rounded-pill px-3" style="font-size:0.85rem;"><i class="fa-solid fa-server me-1"></i> View 50-PC Lab</a>
            </div>
        </div>
        <div class="col-lg-5 d-none d-lg-block">
            <img src="https://images.unsplash.com/photo-1522071820081-009f0129c71c?w=1000&q=80" alt="Students Working in Computer Lab" style="width:100%; height:100%; min-height:320px; object-fit:cover; filter:grayscale(30%) brightness(0.85);">
        </div>
    </div>
</div>

<!-- Project Questions (a through g) -->
<div class="section-title">Project Requirements & Question Mapping</div>

<div class="row g-3 mb-4">
    <div class="col-md-6 col-lg-4">
        <div class="glass-card h-100">
            <div class="d-flex align-items-center gap-2 mb-2">
                <div class="metric-icon-box"><i class="fa-solid fa-desktop"></i></div>
                <div>
                    <h6 class="mb-0 fw-bold" style="font-size:0.9rem;">a) Lab Capacity & Rating</h6>
                    <span style="font-size:0.68rem; color:var(--text-muted);">Problem Identification</span>
                </div>
            </div>
            <p class="text-secondary" style="font-size:0.82rem; line-height:1.6;">
                The university operates <strong>50 computers</strong> distributed across Lab A (20 PCs), Lab B (15 PCs), and Lab C (15 PCs). Each computer has an active power rating of <strong>180 Watts</strong>.
            </p>
        </div>
    </div>

    <div class="col-md-6 col-lg-4">
        <div class="glass-card h-100">
            <div class="d-flex align-items-center gap-2 mb-2">
                <div class="metric-icon-box green"><i class="fa-solid fa-bolt"></i></div>
                <div>
                    <h6 class="mb-0 fw-bold" style="font-size:0.9rem;">b) Power States</h6>
                    <span style="font-size:0.68rem; color:var(--text-muted);">Energy Consumption</span>
                </div>
            </div>
            <ul class="text-secondary ps-3 mb-0" style="font-size:0.82rem; line-height:1.8;">
                <li><span class="status-dot active"></span><strong>Active:</strong> 180W (Full load)</li>
                <li><span class="status-dot idle"></span><strong>Idle:</strong> 95W (No user input)</li>
                <li><span class="status-dot sleep"></span><strong>Sleep:</strong> 10W (Low power ACPI)</li>
                <li><span class="status-dot shutdown"></span><strong>Shutdown:</strong> 0W</li>
            </ul>
        </div>
    </div>

    <div class="col-md-6 col-lg-4">
        <div class="glass-card h-100">
            <div class="d-flex align-items-center gap-2 mb-2">
                <div class="metric-icon-box amber"><i class="fa-solid fa-microchip"></i></div>
                <div>
                    <h6 class="mb-0 fw-bold" style="font-size:0.9rem;">c) Idle Detection Algorithm</h6>
                    <span style="font-size:0.68rem; color:var(--text-muted);">Sensing Algorithm</span>
                </div>
            </div>
            <p class="text-secondary" style="font-size:0.82rem; line-height:1.6;">
                Monitors 4 metrics simultaneously: <strong>Mouse events = 0</strong>, <strong>Keyboard events = 0</strong>,
                <strong>CPU utilization &lt; 10%</strong>, and <strong>Network traffic &lt; 50 KB/s</strong> for &gt; 15 minutes.
            </p>
        </div>
    </div>

    <div class="col-md-6 col-lg-4">
        <div class="glass-card h-100">
            <div class="d-flex align-items-center gap-2 mb-2">
                <div class="metric-icon-box blue"><i class="fa-solid fa-shield-halved"></i></div>
                <div>
                    <h6 class="mb-0 fw-bold" style="font-size:0.9rem;">d) Intelligent Power Policy</h6>
                    <span style="font-size:0.68rem; color:var(--text-muted);">Optimization Method</span>
                </div>
            </div>
            <p class="text-secondary" style="font-size:0.82rem; line-height:1.6;">
                Multi-tier power policy: <strong>Sleep after 20 min</strong> idle, <strong>Hibernate after 40 min</strong>,
                <strong>Shutdown after 90 min</strong> or automatically at 09:00 PM.
            </p>
        </div>
    </div>

    <div class="col-md-6 col-lg-4">
        <div class="glass-card h-100">
            <div class="d-flex align-items-center gap-2 mb-2">
                <div class="metric-icon-box rose"><i class="fa-solid fa-chart-pie"></i></div>
                <div>
                    <h6 class="mb-0 fw-bold" style="font-size:0.9rem;">e) Data Analytics & ML</h6>
                    <span style="font-size:0.68rem; color:var(--text-muted);">Python Engine</span>
                </div>
            </div>
            <p class="text-secondary" style="font-size:0.82rem; line-height:1.6;">
                Python statistical modeling and Random Forest regression to identify overnight idle waste
                patterns, peak usage hours, and predict next-day energy demand.
            </p>
        </div>
    </div>

    <div class="col-md-6 col-lg-4">
        <div class="glass-card h-100">
            <div class="d-flex align-items-center gap-2 mb-2">
                <div class="metric-icon-box"><i class="fa-solid fa-triangle-exclamation"></i></div>
                <div>
                    <h6 class="mb-0 fw-bold" style="font-size:0.9rem;">g) Constraints & Risks</h6>
                    <span style="font-size:0.68rem; color:var(--text-muted);">Deployment Issues</span>
                </div>
            </div>
            <p class="text-secondary" style="font-size:0.82rem; line-height:1.6;">
                Addresses user inconvenience from auto-shutdown, background process loss, and lab scheduling
                through active student override prompts and admin configuration controls.
            </p>
        </div>
    </div>
</div>

<!-- Standard Equations Section -->
<div class="section-title">Standard Environmental Equations Implemented</div>
<div class="row g-3 mb-4">
    <div class="col-md-6 col-lg-3">
        <div class="equation-box">
            <div class="eq-label">Equation (1) — Energy</div>
            <div class="eq-formula">E = (N × P × T) / 1000</div>
            <div class="eq-unit">Result in Kilowatt-hours (kWh)</div>
        </div>
    </div>
    <div class="col-md-6 col-lg-3">
        <div class="equation-box">
            <div class="eq-label">Equation (2) — Cost</div>
            <div class="eq-formula">Cost = E × R</div>
            <div class="eq-unit">Result in BDT (Taka)</div>
        </div>
    </div>
    <div class="col-md-6 col-lg-3">
        <div class="equation-box">
            <div class="eq-label">Equation (3) — Carbon</div>
            <div class="eq-formula">CO₂ = E × EF</div>
            <div class="eq-unit">Result in kg CO₂</div>
        </div>
    </div>
    <div class="col-md-6 col-lg-3">
        <div class="equation-box">
            <div class="eq-label">Equation (4) — Savings</div>
            <div class="eq-formula">S(%) = (B − A) / B × 100</div>
            <div class="eq-unit">Reduction Percentage (%)</div>
        </div>
    </div>
</div>

<!-- Real-World Web Image Grid -->
<div class="section-title">Real System Environment & Infrastructure</div>
<div class="row g-3 mb-4">
    <div class="col-md-6">
        <div class="web-image-card">
            <img src="https://images.unsplash.com/photo-1517694712202-14dd9538aa97?w=1000&q=80" alt="University Computer Lab">
            <div class="card-body">
                <h6 class="fw-bold mb-1" style="font-size:0.88rem;">Computer Lab Infrastructure</h6>
                <p class="text-secondary mb-0" style="font-size:0.8rem;">Monitors 50 desktop workstations with 180W power ratings across 3 active lab rooms.</p>
            </div>
        </div>
    </div>
    <div class="col-md-6">
        <div class="web-image-card">
            <img src="https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=1000&q=80" alt="Green Data Center Grid">
            <div class="card-body">
                <h6 class="fw-bold mb-1" style="font-size:0.88rem;">Intelligent Power Grid & Sensing</h6>
                <p class="text-secondary mb-0" style="font-size:0.8rem;">Integrates real-time telemetry sensing, Python predictive analytics, and automated policy enforcement.</p>
            </div>
        </div>
    </div>
</div>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
