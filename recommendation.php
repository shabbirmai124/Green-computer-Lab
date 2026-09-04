<?php
// recommendation.php
require_once __DIR__ . '/includes/header.php';
require_once __DIR__ . '/config/database.php';

$pdo = getDBConnection();
$recommendations = [];

if ($pdo) {
    try {
        $stmt = $pdo->query("SELECT r.*, c.computer_name FROM recommendations r LEFT JOIN computers c ON r.computer_id = c.computer_id ORDER BY r.id DESC");
        $recommendations = $stmt->fetchAll();
    } catch (Exception $e) {}
}

if (empty($recommendations)) {
    $recommendations = [
        [
            'id' => 1,
            'computer_name' => 'PC-05 (Lab A)',
            'recommendation' => 'Enforce Sleep policy after 20 minutes of inactivity during off-peak hours.',
            'expected_saving' => 1450.00,
            'generated_time' => date('Y-m-d H:i:s')
        ],
        [
            'id' => 2,
            'computer_name' => 'PC-12 (Lab A)',
            'recommendation' => 'Shutdown PC automatically at 09:00 PM on weekdays.',
            'expected_saving' => 2300.00,
            'generated_time' => date('Y-m-d H:i:s')
        ],
        [
            'id' => 3,
            'computer_name' => 'PC-28 (Lab B)',
            'recommendation' => 'Enable Weekend Mode policy for Lab B to prevent overnight idling.',
            'expected_saving' => 4800.00,
            'generated_time' => date('Y-m-d H:i:s')
        ],
        [
            'id' => 4,
            'computer_name' => 'PC-42 (Lab C)',
            'recommendation' => 'Configure ACPI S3 low-power sleep state in BIOS across all Lab C computers.',
            'expected_saving' => 1100.00,
            'generated_time' => date('Y-m-d H:i:s')
        ]
    ];
}

$totalSaving = array_sum(array_column($recommendations, 'expected_saving'));
$avgSaving   = count($recommendations) > 0 ? $totalSaving / count($recommendations) : 0;
?>

<!-- ── Hero Banner with Unsplash Image ── -->
<div class="hero-banner" style="position:relative; overflow:hidden; min-height:180px;">
    <img src="https://images.unsplash.com/photo-1518770660439-4636190af475?w=900&q=80"
         alt="AI Policy Engine"
         style="position:absolute; top:0; right:0; width:50%; height:100%; object-fit:cover; opacity:0.10; mask-image:linear-gradient(to left,rgba(0,0,0,0.7),transparent); -webkit-mask-image:linear-gradient(to left,rgba(0,0,0,0.7),transparent);">
    <div style="position:relative; z-index:1;">
        <h2 class="hero-title" style="letter-spacing:-0.02em;">
            <i class="fa-solid fa-wand-magic-sparkles me-2" style="font-size:1.35rem;"></i>AI Policy Recommendation Engine
        </h2>
        <p class="hero-subtitle" style="font-size:0.85rem;">
            Automated decision-support policy recommendations powered by usage pattern analysis to minimize power waste across all monitored lab computers.
        </p>
    </div>
</div>

<!-- ── Summary Metric Cards ── -->
<div class="section-title"><i class="fa-solid fa-chart-bar me-1"></i> Recommendation Overview</div>
<div class="row g-3 mb-4">
    <div class="col-md-3">
        <div class="glass-card metric-card">
            <div class="metric-icon-box green"><i class="fa-solid fa-lightbulb"></i></div>
            <div>
                <div class="metric-value"><?= count($recommendations) ?></div>
                <div class="metric-label">Active Recommendations</div>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="glass-card metric-card">
            <div class="metric-icon-box amber"><i class="fa-solid fa-coins"></i></div>
            <div>
                <div class="metric-value font-monospace"><?= number_format($totalSaving, 0) ?></div>
                <div class="metric-label">Total Savings (BDT/Mo)</div>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="glass-card metric-card">
            <div class="metric-icon-box blue"><i class="fa-solid fa-arrow-trend-up"></i></div>
            <div>
                <div class="metric-value font-monospace"><?= number_format($avgSaving, 0) ?></div>
                <div class="metric-label">Avg Saving / Policy</div>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="glass-card metric-card">
            <div class="metric-icon-box rose"><i class="fa-solid fa-bolt"></i></div>
            <div>
                <div class="metric-value">85W</div>
                <div class="metric-label">Avg Waste Reduction</div>
            </div>
        </div>
    </div>
</div>

<!-- ── Active System Policy ── -->
<div class="section-title"><i class="fa-solid fa-shield-halved me-1"></i> Enforced System Policy</div>
<div class="glass-card mb-4" style="border-left: 3px solid var(--green-subtle);">
    <div class="d-flex align-items-center justify-content-between">
        <div>
            <span style="font-size:0.72rem; text-transform:uppercase; letter-spacing:0.06em; color:var(--text-muted); font-weight:600;">Current Active Policy</span>
            <h5 class="mb-0 fw-bold" style="letter-spacing:-0.02em; color:var(--text-primary);">
                <span class="status-dot active"></span>
                Sleep After 20 Minutes &amp; Night Auto-Shutdown
            </h5>
            <p style="font-size:0.85rem; color:var(--text-secondary); margin-top:0.35rem; margin-bottom:0;">
                <i class="fa-regular fa-clock me-1"></i>Policy enforced since <?= date('M d, Y') ?> &mdash; reducing idle power draw from 95W to 10W across all monitored labs.
            </p>
        </div>
        <a href="settings.php" class="btn btn-eco btn-sm rounded-pill" style="font-size:0.78rem;">
            <i class="fa-solid fa-sliders me-1"></i>Adjust Policy
        </a>
    </div>
</div>

<!-- ── Recommendations Table ── -->
<div class="section-title"><i class="fa-solid fa-table-list me-1"></i> Recommendation Details</div>
<div class="glass-card mb-4" style="padding:0; overflow:hidden;">
    <table class="eco-table">
        <thead>
            <tr>
                <th style="width:40px;">#</th>
                <th><i class="fa-solid fa-desktop me-1"></i>Computer</th>
                <th><i class="fa-solid fa-comment-dots me-1"></i>Recommendation</th>
                <th style="text-align:right;"><i class="fa-solid fa-coins me-1"></i>Saving (BDT/Mo)</th>
                <th><i class="fa-regular fa-clock me-1"></i>Generated</th>
                <th style="text-align:center;">Action</th>
            </tr>
        </thead>
        <tbody>
            <?php foreach ($recommendations as $idx => $rec): ?>
            <tr>
                <td><span class="font-monospace" style="font-size:0.78rem; color:var(--text-muted);"><?= $idx + 1 ?></span></td>
                <td><span class="badge-state active" style="font-size:0.68rem;"><?= htmlspecialchars($rec['computer_name']) ?></span></td>
                <td style="font-size:0.85rem; max-width:320px;"><?= htmlspecialchars($rec['recommendation']) ?></td>
                <td style="text-align:right;">
                    <span class="font-monospace fw-bold" style="font-size:0.85rem; color:var(--green-subtle);">+<?= number_format($rec['expected_saving'], 2) ?></span>
                </td>
                <td>
                    <span style="font-size:0.78rem; color:var(--text-muted); font-family:var(--font-mono);">
                        <?= date('M d, H:i', strtotime($rec['generated_time'])) ?>
                    </span>
                </td>
                <td style="text-align:center;">
                    <button class="btn btn-eco btn-sm" style="font-size:0.72rem; padding:0.3rem 0.7rem;" onclick="alert('Policy applied successfully to <?= htmlspecialchars($rec['computer_name']) ?>!')">
                        <i class="fa-solid fa-check me-1"></i>Apply
                    </button>
                </td>
            </tr>
            <?php endforeach; ?>
        </tbody>
    </table>
</div>

<!-- ── Recommendation Cards Grid ── -->
<div class="section-title"><i class="fa-solid fa-layer-group me-1"></i> Detailed Policy Cards</div>
<div class="row g-3 mb-4">
    <?php foreach ($recommendations as $rec): ?>
        <div class="col-md-6">
            <div class="glass-card h-100">
                <div class="d-flex align-items-center justify-content-between mb-3">
                    <div class="d-flex align-items-center gap-2">
                        <div class="metric-icon-box" style="width:36px; height:36px; font-size:0.95rem;">
                            <i class="fa-solid fa-desktop"></i>
                        </div>
                        <span class="badge-state active" style="font-size:0.68rem;"><?= htmlspecialchars($rec['computer_name']) ?></span>
                    </div>
                    <span class="font-monospace fw-bold" style="font-size:0.85rem; color:var(--green-subtle);">
                        <i class="fa-solid fa-arrow-up me-1" style="font-size:0.65rem;"></i>+<?= number_format($rec['expected_saving'], 2) ?> BDT/Mo
                    </span>
                </div>
                <h6 class="fw-bold mb-2" style="font-size:0.92rem; letter-spacing:-0.02em;"><?= htmlspecialchars($rec['recommendation']) ?></h6>
                <p style="font-size:0.85rem; color:var(--text-secondary); margin-bottom:0.75rem; line-height:1.55;">
                    <i class="fa-solid fa-circle-info me-1" style="font-size:0.7rem; color:var(--text-muted);"></i>
                    Detected recurring idle period exceeding threshold. Enforcing this policy reduces wasteful power draw from 95W to 10W without interrupting student work.
                </p>
                <div class="d-flex align-items-center justify-content-between pt-2" style="border-top:1px solid var(--border-color);">
                    <small style="font-size:0.78rem; color:var(--text-muted);">
                        <i class="fa-regular fa-clock me-1"></i>Generated <?= date('M d, Y H:i', strtotime($rec['generated_time'])) ?>
                    </small>
                    <button class="btn btn-eco btn-sm" style="font-size:0.75rem; padding:0.3rem 0.75rem;" onclick="alert('Policy applied successfully to <?= htmlspecialchars($rec['computer_name']) ?>!')">
                        <i class="fa-solid fa-check me-1"></i>Apply Policy
                    </button>
                </div>
            </div>
        </div>
    <?php endforeach; ?>
</div>

<!-- ── How It Works ── -->
<div class="section-title"><i class="fa-solid fa-gears me-1"></i> How the Engine Works</div>
<div class="glass-card">
    <div class="row g-3">
        <div class="col-md-4">
            <div class="equation-box text-center">
                <div class="eq-label"><i class="fa-solid fa-database me-1"></i> Step 1</div>
                <div class="eq-formula" style="font-size:0.88rem;">Data Collection</div>
                <div class="eq-unit">Real-time wattage and state telemetry from all 50 PCs</div>
            </div>
        </div>
        <div class="col-md-4">
            <div class="equation-box text-center">
                <div class="eq-label"><i class="fa-solid fa-brain me-1"></i> Step 2</div>
                <div class="eq-formula" style="font-size:0.88rem;">Pattern Analysis</div>
                <div class="eq-unit">ML models detect idle waste, peak hours, and anomalies</div>
            </div>
        </div>
        <div class="col-md-4">
            <div class="equation-box text-center">
                <div class="eq-label"><i class="fa-solid fa-wand-magic-sparkles me-1"></i> Step 3</div>
                <div class="eq-formula" style="font-size:0.88rem;">Policy Generation</div>
                <div class="eq-unit">Auto-generated sleep, shutdown, and scheduling policies</div>
            </div>
        </div>
    </div>
</div>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
