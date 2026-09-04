<?php
// reports.php — CSV & PDF Report Generator
require_once __DIR__ . '/includes/header.php';

// Handle CSV Export
if (isset($_GET['export']) && $_GET['export'] === 'csv') {
    header('Content-Type: text/csv');
    header('Content-Disposition: attachment; filename="GreenLab_Energy_Report_' . date('Y-m-d') . '.csv"');
    $out = fopen('php://output', 'w');
    fputcsv($out, ['Computer', 'Lab', 'Status', 'Power (W)', 'Energy (kWh)', 'Cost (BDT)', 'CO2 (kg)']);
    for ($i = 1; $i <= 50; $i++) {
        $lab = ($i <= 20) ? 'Lab A' : (($i <= 35) ? 'Lab B' : 'Lab C');
        $status = ($i % 4 === 1) ? 'active' : (($i % 4 === 2) ? 'idle' : (($i % 4 === 3) ? 'sleep' : 'shutdown'));
        $watt = ($status === 'active') ? 180 : (($status === 'idle') ? 95 : (($status === 'sleep') ? 10 : 0));
        $kwh = ($watt * 1) / 1000.0;
        fputcsv($out, ["PC-$i", $lab, strtoupper($status), $watt, number_format($kwh, 4), number_format($kwh * 12, 2), number_format($kwh * 0.55, 4)]);
    }
    fclose($out);
    exit;
}
?>

<div class="d-flex flex-wrap align-items-center justify-content-between gap-2 mb-4">
    <div>
        <h2 class="fw-bold mb-0" style="font-size:1.35rem; letter-spacing:-0.02em;">Reports & Export Center</h2>
        <p class="text-secondary mb-0" style="font-size:0.8rem;">Generate official sustainability audit reports for stakeholder review</p>
    </div>
    <div class="d-flex gap-2">
        <a href="reports.php?export=csv" class="btn-eco"><i class="fa-solid fa-file-csv me-1"></i> Export CSV</a>
        <button onclick="window.print()" class="btn btn-outline-light btn-sm rounded-pill px-3" style="font-size:0.82rem;"><i class="fa-solid fa-print me-1"></i> Print / PDF</button>
    </div>
</div>

<div class="glass-card mb-3">
    <div class="d-flex align-items-center justify-content-between mb-3">
        <div>
            <div class="section-title mb-0">Green Computer Lab — Sustainability Audit Report</div>
        </div>
        <span style="font-size:0.72rem; color:var(--text-muted);">Generated: <?= date('F d, Y — H:i:s') ?></span>
    </div>

    <div class="table-responsive">
        <table class="eco-table">
            <thead>
                <tr><th>#</th><th>Computer</th><th>Lab</th><th>Status</th><th>Power</th><th>Energy</th><th>Cost</th><th>CO₂</th></tr>
            </thead>
            <tbody>
                <?php for ($i = 1; $i <= 15; $i++):
                    $lab = ($i <= 20) ? 'Lab A' : (($i <= 35) ? 'Lab B' : 'Lab C');
                    $status = ($i % 4 === 1) ? 'active' : (($i % 4 === 2) ? 'idle' : (($i % 4 === 3) ? 'sleep' : 'shutdown'));
                    $watt = ($status === 'active') ? 180 : (($status === 'idle') ? 95 : (($status === 'sleep') ? 10 : 0));
                    $kwh = ($watt * 1) / 1000.0;
                ?>
                    <tr>
                        <td style="font-size:0.78rem;"><?= $i ?></td>
                        <td><strong style="font-size:0.82rem;">PC-<?= sprintf('%02d', $i) ?></strong></td>
                        <td style="font-size:0.82rem;"><?= $lab ?></td>
                        <td><span class="badge-state <?= $status ?>"><?= strtoupper($status) ?></span></td>
                        <td class="font-monospace" style="font-size:0.78rem;"><?= $watt ?> W</td>
                        <td class="font-monospace" style="font-size:0.78rem;"><?= number_format($kwh, 4) ?> kWh</td>
                        <td class="font-monospace" style="font-size:0.78rem;"><?= number_format($kwh * 12, 2) ?> BDT</td>
                        <td class="font-monospace" style="font-size:0.78rem;"><?= number_format($kwh * 0.55, 4) ?> kg</td>
                    </tr>
                <?php endfor; ?>
            </tbody>
        </table>
    </div>
    <p class="text-center mt-3 mb-0" style="font-size:0.72rem; color:var(--text-muted);">Showing 15 of 50 computers. Click "Export CSV" for the complete dataset.</p>
</div>

<!-- Web Image -->
<div class="glass-card">
    <div class="row align-items-center g-3">
        <div class="col-lg-4">
            <img src="https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=500&q=75" alt="Reports and Analytics" style="width:100%; border-radius:var(--radius-sm); filter:grayscale(50%);">
        </div>
        <div class="col-lg-8">
            <h6 class="fw-bold mb-2" style="font-size:0.9rem;">Report Generation & Audit Trail</h6>
            <p class="text-secondary mb-0" style="font-size:0.82rem; line-height:1.65;">
                Reports can be exported as CSV for further analysis in Excel or Google Sheets, or printed directly
                as PDF documents for stakeholder presentations and institutional compliance audits. The dataset
                includes per-computer power draw, hourly energy consumption, monetary cost, and carbon emission
                metrics calculated using standard environmental equations.
            </p>
        </div>
    </div>
</div>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
