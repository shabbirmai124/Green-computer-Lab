<?php
// live_lab.php — Interactive 50-PC Grid
require_once __DIR__ . '/includes/header.php';
?>

<div class="d-flex flex-wrap align-items-center justify-content-between gap-3 mb-4">
    <div>
        <h2 class="fw-bold mb-0" style="font-size:1.35rem; letter-spacing:-0.02em;">Live Computer Lab Simulation</h2>
        <p class="text-secondary mb-0" style="font-size:0.8rem;">50 workstations across Lab A, Lab B, and Lab C — real-time state management</p>
    </div>

    <div class="d-flex flex-wrap align-items-center gap-2">
        <button id="btnPauseSim" onclick="simulator.togglePause()" class="btn btn-outline-light btn-sm rounded-pill px-3" style="font-size:0.8rem;">
            <i class="fa-solid fa-pause me-1"></i> Pause
        </button>
        <div class="btn-group btn-group-sm">
            <button onclick="simulator.setSpeed(1)" class="btn btn-outline-secondary" style="font-size:0.78rem;">1x</button>
            <button onclick="simulator.setSpeed(5)" class="btn btn-outline-secondary" style="font-size:0.78rem;">5x</button>
            <button onclick="simulator.setSpeed(10)" class="btn btn-outline-secondary" style="font-size:0.78rem;">10x</button>
        </div>
        <select class="form-select form-select-sm bg-dark text-light border-secondary w-auto" style="font-size:0.78rem;" onchange="simulator.applyPolicyToAll(this.value)">
            <option value="BALANCED">Sleep After 20 Min</option>
            <option value="AGGRESSIVE">Hibernate After 15 Min</option>
            <option value="NIGHT">Night / Weekend Shutdown</option>
            <option value="NONE">No Policy (Baseline)</option>
        </select>
    </div>
</div>

<!-- Lab Filters & Legend -->
<div class="glass-card mb-3">
    <div class="d-flex flex-wrap align-items-center justify-content-between gap-3">
        <div class="d-flex flex-wrap gap-2">
            <button class="btn btn-sm btn-eco" onclick="simulator.filterLab('ALL')">All Labs (50)</button>
            <button class="btn btn-sm btn-outline-secondary text-light" style="font-size:0.78rem;" onclick="simulator.filterLab('Lab A')">Lab A (1–20)</button>
            <button class="btn btn-sm btn-outline-secondary text-light" style="font-size:0.78rem;" onclick="simulator.filterLab('Lab B')">Lab B (21–35)</button>
            <button class="btn btn-sm btn-outline-secondary text-light" style="font-size:0.78rem;" onclick="simulator.filterLab('Lab C')">Lab C (36–50)</button>
        </div>
        <div class="d-flex align-items-center gap-3" style="font-size:0.78rem; color:var(--text-muted);">
            <span><span class="status-dot active"></span> Active (180W)</span>
            <span><span class="status-dot idle"></span> Idle (95W)</span>
            <span><span class="status-dot sleep"></span> Sleep (10W)</span>
            <span><span class="status-dot shutdown"></span> Off (0W)</span>
        </div>
    </div>
</div>

<!-- Simulation Grid -->
<div class="glass-card">
    <div id="pcGridContainer" class="pc-grid">
        <!-- Rendered dynamically by simulator.js -->
    </div>
</div>

<!-- Web Image: Real Lab Reference -->
<div class="glass-card mt-3">
    <div class="row align-items-center g-3">
        <div class="col-lg-5">
            <img src="https://images.unsplash.com/photo-1524178232363-1fb2b075b655?w=500&q=75" alt="Computer Lab" style="width:100%; border-radius:var(--radius-sm); filter:grayscale(50%);">
        </div>
        <div class="col-lg-7">
            <h6 class="fw-bold mb-2" style="font-size:0.9rem;">Real-World Lab Simulation Reference</h6>
            <p class="text-secondary mb-0" style="font-size:0.82rem; line-height:1.65;">
                The simulation above models a realistic university computer lab environment. Each PC node tracks
                simulated CPU usage, keyboard and mouse activity, and network throughput. The idle detection
                algorithm continuously evaluates these metrics to transition computers through power states:
                Active → Idle → Sleep → Shutdown, while the policy engine ensures student work is never interrupted.
            </p>
        </div>
    </div>
</div>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
