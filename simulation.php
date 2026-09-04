<?php
// simulation.php — Interactive Scenario Simulator
require_once __DIR__ . '/includes/header.php';
?>

<div class="mb-4">
    <h2 class="fw-bold mb-0" style="font-size:1.35rem; letter-spacing:-0.02em;">Interactive Scenario Simulator</h2>
    <p class="text-secondary mb-0" style="font-size:0.8rem;">Test custom lab configurations, power ratings, and policy scenarios with instant projection</p>
</div>

<div class="row g-3 mb-4">
    <div class="col-lg-5">
        <div class="glass-card">
            <div class="section-title">Scenario Parameters</div>

            <div class="mb-3">
                <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);">Total Computers in Lab</label>
                <input type="number" id="simPCs" class="form-control bg-dark text-light border-secondary" style="font-size:0.85rem;" value="50" min="1" max="500" oninput="runScenario()">
            </div>

            <div class="mb-3">
                <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);">Active Power Rating (Watts)</label>
                <input type="number" id="simPower" class="form-control bg-dark text-light border-secondary" style="font-size:0.85rem;" value="180" min="50" max="400" oninput="runScenario()">
            </div>

            <div class="mb-3">
                <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);">Operating Hours per Day</label>
                <input type="number" id="simHours" class="form-control bg-dark text-light border-secondary" style="font-size:0.85rem;" value="12" min="1" max="24" oninput="runScenario()">
            </div>

            <div class="mb-3">
                <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);">Policy Mode</label>
                <select id="simPolicy" class="form-select bg-dark text-light border-secondary" style="font-size:0.85rem;" onchange="runScenario()">
                    <option value="0.20">Standard Policy (20% Savings)</option>
                    <option value="0.30">Aggressive Policy (30% Savings)</option>
                    <option value="0.35">Night + Weekend Shutdown (35% Savings)</option>
                    <option value="0.00">No Policy / Unoptimized (0%)</option>
                </select>
            </div>

            <button class="btn-eco w-100 justify-content-center py-2" onclick="runScenario()">
                <i class="fa-solid fa-play me-1"></i> Recalculate Scenario
            </button>
        </div>

        <!-- Web Image -->
        <div class="glass-card mt-3">
            <img src="https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=500&q=75" alt="Data Analytics" style="width:100%; border-radius:var(--radius-sm); filter:grayscale(50%);">
            <p class="text-muted mt-2 mb-0" style="font-size:0.72rem;">Scenario modeling enables stakeholders to evaluate energy policy effectiveness before deployment.</p>
        </div>
    </div>

    <div class="col-lg-7">
        <div class="glass-card h-100">
            <div class="section-title">Simulated Scenario Projection</div>

            <div class="row g-2 mb-3">
                <div class="col-6 col-md-3">
                    <div class="equation-box text-center">
                        <div class="eq-label">Baseline Energy</div>
                        <div class="eq-formula" style="color:var(--red-subtle);" id="resBaseKWh">108.00 kWh</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="equation-box text-center">
                        <div class="eq-label">Optimized Energy</div>
                        <div class="eq-formula" style="color:var(--green-subtle);" id="resOptKWh">86.40 kWh</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="equation-box text-center">
                        <div class="eq-label">Daily Cost Saved</div>
                        <div class="eq-formula" id="resCostSav">259.20 BDT</div>
                    </div>
                </div>
                <div class="col-6 col-md-3">
                    <div class="equation-box text-center">
                        <div class="eq-label">Annual CO₂ Saved</div>
                        <div class="eq-formula" id="resCO2Sav">4.33 Tons</div>
                    </div>
                </div>
            </div>

            <div class="section-title" style="margin-top:1rem;">Weekly Consumption Comparison</div>
            <canvas id="chartBeforeAfterArea" style="max-height:240px;"></canvas>
        </div>
    </div>
</div>

<script>
function runScenario() {
    const pcs = parseFloat(document.getElementById('simPCs').value) || 50;
    const power = parseFloat(document.getElementById('simPower').value) || 180;
    const hours = parseFloat(document.getElementById('simHours').value) || 12;
    const savingRatio = parseFloat(document.getElementById('simPolicy').value);

    const baseKWhDaily = (pcs * power * hours) / 1000;
    const optKWhDaily = baseKWhDaily * (1 - savingRatio);
    const dailyCostSavings = (baseKWhDaily - optKWhDaily) * 12.00;
    const annualCO2Tons = ((baseKWhDaily - optKWhDaily) * 0.55 * 365) / 1000;

    document.getElementById('resBaseKWh').innerText = baseKWhDaily.toFixed(2) + ' kWh';
    document.getElementById('resOptKWh').innerText = optKWhDaily.toFixed(2) + ' kWh';
    document.getElementById('resCostSav').innerText = dailyCostSavings.toFixed(2) + ' BDT';
    document.getElementById('resCO2Sav').innerText = annualCO2Tons.toFixed(2) + ' Tons';
}
</script>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
