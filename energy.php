<?php
// energy.php
require_once __DIR__ . '/includes/header.php';
?>

<!-- Page Header -->
<div class="d-flex align-items-center justify-content-between mb-4">
    <div>
        <h2 class="section-title mb-1" style="letter-spacing:-0.02em;">Energy Calculation Engine</h2>
        <p style="font-size:0.85rem; color:var(--text-muted); margin:0;">Mathematical implementation of Equations (1) to (4) specified in the Midterm Project brief</p>
    </div>
    <div class="metric-icon-box">
        <i class="fa-solid fa-calculator" style="font-size:1.3rem;"></i>
    </div>
</div>

<!-- Hero Image Banner -->
<div class="glass-card mb-4 p-0 overflow-hidden" style="max-height:220px;">
    <img src="https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?w=1200&h=400&fit=crop&q=80"
         alt="Power Infrastructure"
         style="width:100%; height:220px; object-fit:cover; filter:grayscale(80%) contrast(1.1); opacity:0.7;">
</div>

<!-- Equation Reference Cards -->
<div class="row g-3 mb-4">
    <div class="col-md-4">
        <div class="equation-box">
            <div class="d-flex align-items-center gap-2 mb-2">
                <div class="metric-icon-box" style="width:32px; height:32px; font-size:0.75rem;">
                    <i class="fa-solid fa-bolt"></i>
                </div>
                <span style="font-size:0.78rem; font-weight:600; color:var(--text-primary);">Eq (1) &mdash; Energy</span>
            </div>
            <div class="font-monospace" style="font-size:0.85rem; color:var(--text-secondary);">
                E = (N &times; P &times; T) / 1000
            </div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="equation-box">
            <div class="d-flex align-items-center gap-2 mb-2">
                <div class="metric-icon-box" style="width:32px; height:32px; font-size:0.75rem;">
                    <i class="fa-solid fa-money-bill-wave"></i>
                </div>
                <span style="font-size:0.78rem; font-weight:600; color:var(--text-primary);">Eq (2) &mdash; Cost</span>
            </div>
            <div class="font-monospace" style="font-size:0.85rem; color:var(--text-secondary);">
                Cost = E &times; Rate
            </div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="equation-box">
            <div class="d-flex align-items-center gap-2 mb-2">
                <div class="metric-icon-box" style="width:32px; height:32px; font-size:0.75rem;">
                    <i class="fa-solid fa-smog"></i>
                </div>
                <span style="font-size:0.78rem; font-weight:600; color:var(--text-primary);">Eq (3) &mdash; Carbon</span>
            </div>
            <div class="font-monospace" style="font-size:0.85rem; color:var(--text-secondary);">
                CO<sub>2</sub> = E &times; EF
            </div>
        </div>
    </div>
</div>

<!-- Interactive Mathematical Calculator -->
<div class="row g-4 mb-4">
    <div class="col-lg-6">
        <div class="glass-card h-100">
            <h5 class="fw-bold mb-3" style="font-size:0.95rem; letter-spacing:-0.02em; color:var(--text-primary);">
                <i class="fa-solid fa-sliders me-2" style="color:var(--text-muted);"></i> Custom Calculation Inputs
            </h5>

            <div class="mb-3">
                <label class="form-label d-flex justify-content-between" style="font-size:0.78rem; color:var(--text-muted);">
                    <span><i class="fa-solid fa-desktop me-1"></i> Number of Devices (N)</span>
                    <span id="sliderNVal" class="font-monospace fw-bold" style="color:var(--text-primary);">50 PCs</span>
                </label>
                <input type="range" class="form-range" id="inputN" min="1" max="200" value="50" oninput="calcMath()">
            </div>

            <div class="mb-3">
                <label class="form-label d-flex justify-content-between" style="font-size:0.78rem; color:var(--text-muted);">
                    <span><i class="fa-solid fa-plug me-1"></i> Active Power Rating per Device (P)</span>
                    <span id="sliderPVal" class="font-monospace fw-bold" style="color:var(--text-primary);">180 W</span>
                </label>
                <input type="range" class="form-range" id="inputP" min="50" max="500" value="180" oninput="calcMath()">
            </div>

            <div class="mb-3">
                <label class="form-label d-flex justify-content-between" style="font-size:0.78rem; color:var(--text-muted);">
                    <span><i class="fa-solid fa-clock me-1"></i> Operating Time in Hours (T)</span>
                    <span id="sliderTVal" class="font-monospace fw-bold" style="color:var(--text-primary);">10 Hours</span>
                </label>
                <input type="range" class="form-range" id="inputT" min="1" max="24" value="10" oninput="calcMath()">
            </div>

            <div class="row g-2">
                <div class="col-6">
                    <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);">
                        <i class="fa-solid fa-bangladeshi-taka-sign me-1"></i> Electricity Rate (BDT/kWh)
                    </label>
                    <input type="number" id="inputRate" class="form-control" value="12.00" step="0.5" oninput="calcMath()"
                           style="background:var(--bg-card); color:var(--text-primary); border:1px solid var(--border-color); font-size:0.85rem;">
                </div>
                <div class="col-6">
                    <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);">
                        <i class="fa-solid fa-cloud me-1"></i> Emission Factor (kg CO<sub>2</sub>/kWh)
                    </label>
                    <input type="number" id="inputEF" class="form-control" value="0.55" step="0.05" oninput="calcMath()"
                           style="background:var(--bg-card); color:var(--text-primary); border:1px solid var(--border-color); font-size:0.85rem;">
                </div>
            </div>
        </div>
    </div>

    <div class="col-lg-6">
        <div class="glass-card h-100">
            <h5 class="fw-bold mb-3" style="font-size:0.95rem; letter-spacing:-0.02em; color:var(--text-primary);">
                <i class="fa-solid fa-square-poll-vertical me-2" style="color:var(--text-muted);"></i> Real-Time Equation Output
            </h5>

            <!-- Eq (1): Energy -->
            <div class="equation-box mb-3">
                <div class="d-flex align-items-center gap-2 mb-1">
                    <div class="metric-icon-box" style="width:28px; height:28px; font-size:0.7rem;">
                        <i class="fa-solid fa-bolt"></i>
                    </div>
                    <span style="font-size:0.78rem; color:var(--text-muted);">Eq (1): Energy Consumption (E)</span>
                </div>
                <div class="font-monospace fw-bold my-1" id="outEnergy" style="font-size:1.5rem; color:var(--text-primary);">90.00 kWh</div>
                <div class="font-monospace" id="outEnergyFormula" style="font-size:0.75rem; color:var(--text-muted);">E = (50 &times; 180W &times; 10h) / 1000</div>
            </div>

            <!-- Eq (2): Cost -->
            <div class="equation-box mb-3">
                <div class="d-flex align-items-center gap-2 mb-1">
                    <div class="metric-icon-box" style="width:28px; height:28px; font-size:0.7rem;">
                        <i class="fa-solid fa-money-bill-wave"></i>
                    </div>
                    <span style="font-size:0.78rem; color:var(--text-muted);">Eq (2): Electricity Cost (Cost)</span>
                </div>
                <div class="font-monospace fw-bold my-1" id="outCost" style="font-size:1.5rem; color:var(--text-primary);">1,080.00 BDT</div>
                <div class="font-monospace" id="outCostFormula" style="font-size:0.75rem; color:var(--text-muted);">Cost = 90.00 kWh &times; 12.00 BDT/kWh</div>
            </div>

            <!-- Eq (3): Carbon -->
            <div class="equation-box">
                <div class="d-flex align-items-center gap-2 mb-1">
                    <div class="metric-icon-box" style="width:28px; height:28px; font-size:0.7rem;">
                        <i class="fa-solid fa-smog"></i>
                    </div>
                    <span style="font-size:0.78rem; color:var(--text-muted);">Eq (3): Carbon Emission (CO<sub>2</sub>)</span>
                </div>
                <div class="font-monospace fw-bold my-1" id="outCO2" style="font-size:1.5rem; color:var(--text-primary);">49.50 kg CO<sub>2</sub></div>
                <div class="font-monospace" id="outCO2Formula" style="font-size:0.75rem; color:var(--text-muted);">CO&#8322; = 90.00 kWh &times; 0.55 kg CO&#8322;/kWh</div>
            </div>
        </div>
    </div>
</div>

<!-- Summary Note -->
<div class="glass-card" style="font-size:0.85rem;">
    <div class="d-flex align-items-start gap-3">
        <div class="metric-icon-box" style="min-width:40px; height:40px;">
            <i class="fa-solid fa-info"></i>
        </div>
        <div>
            <strong style="color:var(--text-primary);">How It Works</strong>
            <p style="font-size:0.85rem; color:var(--text-secondary); margin:0.3rem 0 0 0;">
                Adjust the sliders and input fields above to recalculate energy consumption, electricity cost, and carbon emissions in real time.
                All equations follow the mathematical model defined in the CSE 407 Midterm Project specification.
                Values update instantly as parameters change &mdash; no page reload required.
            </p>
        </div>
    </div>
</div>

<script>
function calcMath() {
    const n = parseFloat(document.getElementById('inputN').value);
    const p = parseFloat(document.getElementById('inputP').value);
    const t = parseFloat(document.getElementById('inputT').value);
    const rate = parseFloat(document.getElementById('inputRate').value);
    const ef = parseFloat(document.getElementById('inputEF').value);

    document.getElementById('sliderNVal').innerText = n + ' PCs';
    document.getElementById('sliderPVal').innerText = p + ' W';
    document.getElementById('sliderTVal').innerText = t + ' Hours';

    const e = (n * p * t) / 1000;
    const cost = e * rate;
    const co2 = e * ef;

    document.getElementById('outEnergy').innerText = e.toFixed(2) + ' kWh';
    document.getElementById('outCost').innerText = cost.toLocaleString('en-US', {minimumFractionDigits:2, maximumFractionDigits:2}) + ' BDT';
    document.getElementById('outCO2').innerHTML = co2.toFixed(2) + ' kg CO<sub>2</sub>';

    // Update formula breakdowns
    document.getElementById('outEnergyFormula').innerHTML = 'E = (' + n + ' &times; ' + p + 'W &times; ' + t + 'h) / 1000';
    document.getElementById('outCostFormula').innerHTML = 'Cost = ' + e.toFixed(2) + ' kWh &times; ' + rate.toFixed(2) + ' BDT/kWh';
    document.getElementById('outCO2Formula').innerHTML = 'CO&#8322; = ' + e.toFixed(2) + ' kWh &times; ' + ef.toFixed(2) + ' kg CO&#8322;/kWh';
}
</script>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
