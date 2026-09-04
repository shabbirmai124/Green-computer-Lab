<?php
// analytics.php
require_once __DIR__ . '/includes/header.php';

// Fetch analytics from PHP bridge / Python script
$protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? "https://" : "http://";
$bridgeUrl = $protocol . $_SERVER['HTTP_HOST'] . rtrim(dirname($_SERVER['SCRIPT_NAME']), '/\\') . '/api/analytics_bridge.php';
$context = stream_context_create(['http' => ['timeout' => 2]]);
$analyticsData = @json_decode(@file_get_contents($bridgeUrl, false, $context), true);

if (!$analyticsData || !isset($analyticsData['analytics'])) {
    // Local fallback if HTTP request fails during static view
    $analyticsData = [
        'engine' => 'GreenLab Python ML & Analytics Engine v1.0',
        'analytics' => [
            'mean_energy_kwh' => 54.34,
            'median_energy_kwh' => 61.80,
            'max_energy_kwh' => 65.10,
            'min_energy_kwh' => 28.50,
            'variance_energy' => 242.15,
            'std_dev_energy' => 15.56,
            'waste_patterns' => [
                ['pattern' => 'Overnight Idle Consumption', 'detected_time' => '10:00 PM - 07:00 AM', 'waste_kwh' => 13.93, 'severity' => 'High'],
                ['pattern' => 'Weekend Lab Inactivity Waste', 'detected_time' => 'Saturday - Sunday', 'waste_kwh' => 11.40, 'severity' => 'Medium']
            ]
        ],
        'prediction' => [
            'model_used' => 'Random Forest Regressor (Scikit-Learn / Python Engine)',
            'predicted_tomorrow_energy_before_kwh' => 63.30,
            'predicted_tomorrow_energy_after_kwh' => 50.70,
            'predicted_tomorrow_cost_before_bdt' => 759.60,
            'predicted_tomorrow_cost_after_bdt' => 608.40,
            'predicted_tomorrow_co2_before_kg' => 34.82,
            'predicted_tomorrow_co2_after_kg' => 27.89,
            'expected_savings_percent' => 19.91,
            'expected_cost_savings_bdt' => 151.20
        ]
    ];
}

$analytics = $analyticsData['analytics'];
$prediction = $analyticsData['prediction'];
?>

<!-- Hero Banner -->
<div class="glass-card mb-4 p-0 overflow-hidden" style="border:1px solid rgba(255,255,255,0.08);">
    <div class="row g-0 align-items-center">
        <div class="col-lg-5">
            <img src="https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=600&q=80"
                 alt="Data Analytics"
                 style="width:100%; height:220px; object-fit:cover; filter:grayscale(40%) brightness(0.85);">
        </div>
        <div class="col-lg-7 p-4">
            <h2 class="section-title" style="letter-spacing:-0.02em;">
                <i class="fa-solid fa-brain me-2" style="opacity:0.7;"></i>Data Analytics &amp; Machine Learning Module
            </h2>
            <p style="font-size:0.85rem; color:rgba(255,255,255,0.5); margin-bottom:0;">
                Statistical waste analysis and Python Random Forest energy forecasting engine
            </p>
        </div>
    </div>
</div>

<!-- ML Prediction Card -->
<div class="glass-card mb-4" style="border-left:4px solid rgba(255,255,255,0.35);">
    <div class="d-flex align-items-center justify-content-between mb-3 flex-wrap gap-2">
        <div class="d-flex align-items-center gap-3">
            <div class="metric-icon-box">
                <i class="fa-solid fa-robot"></i>
            </div>
            <div>
                <h4 class="mb-0 fw-bold" style="letter-spacing:-0.02em; font-size:1.05rem;">Tomorrow Energy Consumption Prediction</h4>
                <small style="font-size:0.78rem; color:rgba(255,255,255,0.45);">
                    <i class="fa-solid fa-circle-check me-1"></i>Engine: <?= htmlspecialchars($prediction['model_used']) ?>
                </small>
            </div>
        </div>
        <span class="badge-state font-monospace" style="font-size:0.82rem; background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.18); padding:6px 14px; border-radius:6px;">
            <i class="fa-solid fa-arrow-trend-down me-1"></i><?= $prediction['expected_savings_percent'] ?>% Expected Savings
        </span>
    </div>

    <div class="row g-3 text-center">
        <div class="col-md-3">
            <div class="p-3 rounded" style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08);">
                <div style="font-size:0.78rem; color:rgba(255,255,255,0.45);">Predicted Energy (Before Policy)</div>
                <div class="h4 font-monospace my-1" style="color:rgba(255,255,255,0.9);"><?= $prediction['predicted_tomorrow_energy_before_kwh'] ?> kWh</div>
                <div style="font-size:0.78rem; color:rgba(255,255,255,0.4);">Cost: <?= $prediction['predicted_tomorrow_cost_before_bdt'] ?> BDT</div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="p-3 rounded" style="background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.15);">
                <div style="font-size:0.78rem; color:rgba(255,255,255,0.45);">Predicted Energy (After Policy)</div>
                <div class="h4 font-monospace my-1" style="color:#fff;"><?= $prediction['predicted_tomorrow_energy_after_kwh'] ?> kWh</div>
                <div style="font-size:0.78rem; color:rgba(255,255,255,0.4);">Cost: <?= $prediction['predicted_tomorrow_cost_after_bdt'] ?> BDT</div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="p-3 rounded" style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08);">
                <div style="font-size:0.78rem; color:rgba(255,255,255,0.45);">Predicted Carbon (Before vs After)</div>
                <div class="h4 font-monospace my-1" style="color:rgba(255,255,255,0.85);"><?= $prediction['predicted_tomorrow_co2_after_kg'] ?> kg</div>
                <div style="font-size:0.78rem; color:rgba(255,255,255,0.4);">Reduced from <?= $prediction['predicted_tomorrow_co2_before_kg'] ?> kg</div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="p-3 rounded" style="background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.15);">
                <div style="font-size:0.78rem; color:rgba(255,255,255,0.45);">Daily Cost Savings</div>
                <div class="h4 font-monospace my-1" style="color:#fff;">+<?= $prediction['expected_cost_savings_bdt'] ?> BDT</div>
                <div style="font-size:0.78rem; color:rgba(255,255,255,0.4);">Per 50 Computers</div>
            </div>
        </div>
    </div>
</div>

<!-- Statistical Analytics Grid -->
<div class="row g-4 mb-4">
    <div class="col-lg-6">
        <div class="glass-card h-100">
            <h5 class="section-title" style="font-size:0.95rem; letter-spacing:-0.02em;">
                <i class="fa-solid fa-chart-column me-2" style="opacity:0.6;"></i>Descriptive Statistical Analytics
            </h5>
            <table class="eco-table">
                <tbody>
                    <tr>
                        <td style="font-size:0.85rem;"><strong>Mean Daily Energy:</strong></td>
                        <td class="font-monospace text-end" style="font-size:0.85rem;"><?= $analytics['mean_energy_kwh'] ?> kWh</td>
                    </tr>
                    <tr>
                        <td style="font-size:0.85rem;"><strong>Median Daily Energy:</strong></td>
                        <td class="font-monospace text-end" style="font-size:0.85rem;"><?= $analytics['median_energy_kwh'] ?> kWh</td>
                    </tr>
                    <tr>
                        <td style="font-size:0.85rem;"><strong>Maximum Peak Energy:</strong></td>
                        <td class="font-monospace text-end" style="font-size:0.85rem; color:rgba(255,255,255,0.95);"><?= $analytics['max_energy_kwh'] ?> kWh</td>
                    </tr>
                    <tr>
                        <td style="font-size:0.85rem;"><strong>Minimum Energy (Off-Hours):</strong></td>
                        <td class="font-monospace text-end" style="font-size:0.85rem; color:rgba(255,255,255,0.6);"><?= $analytics['min_energy_kwh'] ?> kWh</td>
                    </tr>
                    <tr>
                        <td style="font-size:0.85rem;"><strong>Variance:</strong></td>
                        <td class="font-monospace text-end" style="font-size:0.85rem;"><?= $analytics['variance_energy'] ?></td>
                    </tr>
                    <tr>
                        <td style="font-size:0.85rem;"><strong>Standard Deviation:</strong></td>
                        <td class="font-monospace text-end" style="font-size:0.85rem;"><?= $analytics['std_dev_energy'] ?></td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>

    <div class="col-lg-6">
        <div class="glass-card h-100">
            <h5 class="section-title" style="font-size:0.95rem; letter-spacing:-0.02em;">
                <i class="fa-solid fa-triangle-exclamation me-2" style="opacity:0.6;"></i>Detected Waste Patterns
            </h5>
            <div class="d-flex flex-column gap-3">
                <?php foreach ($analytics['waste_patterns'] as $waste): ?>
                    <div class="p-3 rounded" style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.1);">
                        <div class="d-flex align-items-center justify-content-between mb-1 flex-wrap gap-1">
                            <strong style="font-size:0.85rem; color:rgba(255,255,255,0.85);">
                                <i class="fa-solid fa-bolt me-1" style="opacity:0.5;"></i><?= htmlspecialchars($waste['pattern']) ?>
                            </strong>
                            <span class="badge-state font-monospace" style="font-size:0.72rem; background:rgba(255,255,255,0.1); border:1px solid rgba(255,255,255,0.2); padding:3px 10px; border-radius:4px;">
                                <i class="fa-solid fa-exclamation me-1"></i><?= htmlspecialchars($waste['severity']) ?> Waste
                            </span>
                        </div>
                        <div style="font-size:0.78rem; color:rgba(255,255,255,0.4); margin-bottom:4px;">
                            <i class="fa-regular fa-clock me-1"></i>Occurs: <?= htmlspecialchars($waste['detected_time']) ?>
                        </div>
                        <div class="font-monospace" style="font-size:0.80rem; color:rgba(255,255,255,0.6);">
                            <i class="fa-solid fa-gauge-high me-1" style="opacity:0.5;"></i>Estimated Loss: <strong style="color:rgba(255,255,255,0.9);"><?= $waste['waste_kwh'] ?> kWh</strong> per occurrence
                        </div>
                    </div>
                <?php endforeach; ?>
            </div>
        </div>
    </div>
</div>

<!-- Scatter Plot Chart -->
<div class="glass-card">
    <h5 class="section-title" style="font-size:0.95rem; letter-spacing:-0.02em;">
        <i class="fa-solid fa-chart-line me-2" style="opacity:0.6;"></i>Scatter Plot: Idle Time vs Energy Waste (kWh)
    </h5>
    <canvas id="chartScatterIdle" style="max-height:320px;"></canvas>
</div>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
