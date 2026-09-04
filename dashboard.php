<?php
// dashboard.php — Command Center Telemetry Dashboard
require_once __DIR__ . '/includes/header.php';
?>

<div class="d-flex flex-wrap align-items-center justify-content-between gap-2 mb-4">
    <div>
        <h2 class="fw-bold mb-0" style="font-size:1.35rem; letter-spacing:-0.02em;">Telemetry Command Center</h2>
        <p class="text-secondary mb-0" style="font-size:0.8rem;">Real-time power monitoring, analytics overview, and policy effectiveness</p>
    </div>
    <a href="live_lab.php" class="btn-eco"><i class="fa-solid fa-server me-1"></i> View 50-PC Grid</a>
</div>

<!-- KPI Metric Cards -->
<div class="row g-3 mb-4">
    <div class="col-md-6 col-lg-3">
        <div class="glass-card metric-card">
            <div class="metric-icon-box green"><i class="fa-solid fa-bolt"></i></div>
            <div>
                <div class="metric-value" id="valEnergyKWh">50.70 kWh</div>
                <div class="metric-label">Current Hourly Energy</div>
            </div>
        </div>
    </div>
    <div class="col-md-6 col-lg-3">
        <div class="glass-card metric-card">
            <div class="metric-icon-box blue"><i class="fa-solid fa-bangladeshi-taka-sign"></i></div>
            <div>
                <div class="metric-value" id="valCostBDT">608.40 BDT</div>
                <div class="metric-label">Hourly Electricity Cost</div>
            </div>
        </div>
    </div>
    <div class="col-md-6 col-lg-3">
        <div class="glass-card metric-card">
            <div class="metric-icon-box amber"><i class="fa-solid fa-smog"></i></div>
            <div>
                <div class="metric-value" id="valCO2Kg">27.88 kg</div>
                <div class="metric-label">Carbon Footprint (CO₂)</div>
            </div>
        </div>
    </div>
    <div class="col-md-6 col-lg-3">
        <div class="glass-card metric-card">
            <div class="metric-icon-box rose"><i class="fa-solid fa-arrow-trend-down"></i></div>
            <div>
                <div class="metric-value" style="color:var(--green-subtle);" id="valSavingsPercent">19.9%</div>
                <div class="metric-label">Policy Energy Saving</div>
            </div>
        </div>
    </div>
</div>

<!-- State Counts -->
<div class="row g-3 mb-4">
    <div class="col-6 col-md-3">
        <div class="glass-card text-center py-3">
            <div class="h4 font-monospace mb-0" style="color:var(--green-subtle);" id="valActiveCount">20</div>
            <div class="d-flex align-items-center justify-content-center gap-1" style="font-size:0.75rem; color:var(--text-muted);">
                <span class="status-dot active"></span> Active PCs
            </div>
        </div>
    </div>
    <div class="col-6 col-md-3">
        <div class="glass-card text-center py-3">
            <div class="h4 font-monospace mb-0" style="color:var(--amber-subtle);" id="valIdleCount">15</div>
            <div class="d-flex align-items-center justify-content-center gap-1" style="font-size:0.75rem; color:var(--text-muted);">
                <span class="status-dot idle"></span> Idle PCs
            </div>
        </div>
    </div>
    <div class="col-6 col-md-3">
        <div class="glass-card text-center py-3">
            <div class="h4 font-monospace mb-0" style="color:var(--blue-subtle);" id="valSleepCount">10</div>
            <div class="d-flex align-items-center justify-content-center gap-1" style="font-size:0.75rem; color:var(--text-muted);">
                <span class="status-dot sleep"></span> Sleep PCs
            </div>
        </div>
    </div>
    <div class="col-6 col-md-3">
        <div class="glass-card text-center py-3">
            <div class="h4 font-monospace mb-0" style="color:var(--text-muted);" id="valShutdownCount">5</div>
            <div class="d-flex align-items-center justify-content-center gap-1" style="font-size:0.75rem; color:var(--text-muted);">
                <span class="status-dot shutdown"></span> Shutdown PCs
            </div>
        </div>
    </div>
</div>

<!-- Charts -->
<div class="row g-3 mb-4">
    <div class="col-lg-8">
        <div class="glass-card h-100">
            <div class="section-title">Hourly Power Consumption Timeline</div>
            <canvas id="chartEnergyTimeline" style="max-height:300px;"></canvas>
        </div>
    </div>
    <div class="col-lg-4">
        <div class="glass-card h-100">
            <div class="section-title">Computer State Distribution</div>
            <canvas id="chartPCStatePie" style="max-height:260px;"></canvas>
        </div>
    </div>
</div>

<div class="row g-3 mb-4">
    <div class="col-lg-6">
        <div class="glass-card h-100">
            <div class="section-title">Highest Energy Consuming PCs</div>
            <canvas id="chartTopEnergyBar" style="max-height:260px;"></canvas>
        </div>
    </div>
    <div class="col-lg-6">
        <div class="glass-card h-100">
            <div class="section-title">Lab Status Summary</div>
            <div class="table-responsive">
                <table class="eco-table">
                    <thead>
                        <tr><th>Lab</th><th>PCs</th><th>Active</th><th>Idle Waste</th><th>Power</th></tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>Lab A</strong></td>
                            <td>20</td>
                            <td><span class="badge-state active">8 Active</span></td>
                            <td><span class="badge-state idle">6 Idle</span></td>
                            <td class="font-monospace" style="font-size:0.8rem;">2,010 W</td>
                        </tr>
                        <tr>
                            <td><strong>Lab B</strong></td>
                            <td>15</td>
                            <td><span class="badge-state active">7 Active</span></td>
                            <td><span class="badge-state idle">5 Idle</span></td>
                            <td class="font-monospace" style="font-size:0.8rem;">1,735 W</td>
                        </tr>
                        <tr>
                            <td><strong>Lab C</strong></td>
                            <td>15</td>
                            <td><span class="badge-state active">5 Active</span></td>
                            <td><span class="badge-state idle">4 Idle</span></td>
                            <td class="font-monospace" style="font-size:0.8rem;">1,280 W</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>

<!-- Web Image Section -->
<div class="glass-card">
    <div class="section-title">About This System</div>
    <div class="row align-items-center g-3">
        <div class="col-lg-4">
            <img src="https://images.unsplash.com/photo-1497366216548-37526070297c?w=500&q=75" alt="University Computer Lab" style="width:100%; border-radius:var(--radius-md); filter:grayscale(40%);">
        </div>
        <div class="col-lg-8">
            <p class="text-secondary" style="font-size:0.88rem; line-height:1.7;">
                This Green Computer Lab Power Usage Analysis System is a comprehensive sustainability solution
                developed for the CSE 407 (Green Information Systems) midterm project at East West University.
                The system monitors 50 university computer workstations in real-time, identifies idle power
                waste through an intelligent sensing algorithm, applies automated energy-saving policies, and
                uses Python-based Random Forest machine learning to predict future energy consumption patterns.
                The environmental impact evaluation demonstrates a <strong>19.91% energy reduction</strong>,
                preventing <strong>2.53 tons of CO₂ annually</strong> and saving over <strong>55,000 BDT per year</strong>.
            </p>
        </div>
    </div>
</div>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
