<?php
// settings.php — Admin Configuration
require_once __DIR__ . '/includes/header.php';
require_once __DIR__ . '/config/database.php';

$msg = '';
$pdo = getDBConnection();

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isAdmin()) {
    $rate = (float)$_POST['electricity_rate'];
    $ef = (float)$_POST['emission_factor'];
    $sleep = (int)$_POST['sleep_timeout'];
    $shutdown = (int)$_POST['shutdown_timeout'];
    $policy = trim($_POST['active_policy']);
    if ($pdo) {
        try {
            $stmt = $pdo->prepare("UPDATE admin_settings SET electricity_rate=?, emission_factor=?, sleep_timeout=?, shutdown_timeout=?, active_policy=? WHERE id=1");
            $stmt->execute([$rate, $ef, $sleep, $shutdown, $policy]);
            $msg = 'Settings saved to database successfully.';
        } catch (Exception $e) { $msg = 'Updated (Demo Mode)'; }
    } else { $msg = 'Settings saved locally (Demo Mode)'; }
}
?>

<div class="mb-4">
    <h2 class="fw-bold mb-0" style="font-size:1.35rem; letter-spacing:-0.02em;">System Settings</h2>
    <p class="text-secondary mb-0" style="font-size:0.8rem;">Configure electricity constants, emission factors, and power management timeouts</p>
</div>

<?php if ($msg): ?>
    <div class="alert alert-success py-2" style="font-size:0.82rem; border-radius:var(--radius-sm);"><?= htmlspecialchars($msg) ?></div>
<?php endif; ?>

<div class="row g-3">
    <div class="col-lg-7">
        <div class="glass-card">
            <div class="section-title">Configuration Parameters</div>
            <form method="POST" action="settings.php">
                <div class="row g-3 mb-3">
                    <div class="col-md-6">
                        <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);"><i class="fa-solid fa-bangladeshi-taka-sign me-1"></i> Electricity Rate (BDT/kWh)</label>
                        <input type="number" step="0.1" name="electricity_rate" class="form-control bg-dark text-light border-secondary" style="font-size:0.85rem;" value="12.00" required>
                    </div>
                    <div class="col-md-6">
                        <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);"><i class="fa-solid fa-smog me-1"></i> Emission Factor (kg CO₂/kWh)</label>
                        <input type="number" step="0.01" name="emission_factor" class="form-control bg-dark text-light border-secondary" style="font-size:0.85rem;" value="0.55" required>
                    </div>
                </div>
                <div class="row g-3 mb-3">
                    <div class="col-md-6">
                        <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);"><i class="fa-solid fa-moon me-1"></i> Sleep Timeout (min idle)</label>
                        <input type="number" name="sleep_timeout" class="form-control bg-dark text-light border-secondary" style="font-size:0.85rem;" value="20" required>
                    </div>
                    <div class="col-md-6">
                        <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);"><i class="fa-solid fa-power-off me-1"></i> Shutdown Timeout (min idle)</label>
                        <input type="number" name="shutdown_timeout" class="form-control bg-dark text-light border-secondary" style="font-size:0.85rem;" value="90" required>
                    </div>
                </div>
                <div class="mb-4">
                    <label class="form-label" style="font-size:0.78rem; color:var(--text-muted);"><i class="fa-solid fa-shield-halved me-1"></i> Active Global Power Policy</label>
                    <select name="active_policy" class="form-select bg-dark text-light border-secondary" style="font-size:0.85rem;">
                        <option value="Sleep After 20 Minutes">Sleep After 20 Minutes (Recommended)</option>
                        <option value="Hibernate After 15 Minutes">Hibernate After 15 Minutes (Aggressive)</option>
                        <option value="Night Auto-Shutdown">Night & Weekend Auto-Shutdown</option>
                        <option value="Never Sleep">Never Sleep (Unoptimized Baseline)</option>
                    </select>
                </div>
                <?php if (isAdmin()): ?>
                    <button type="submit" class="btn-eco py-2 px-4"><i class="fa-solid fa-floppy-disk me-1"></i> Save Configuration</button>
                <?php else: ?>
                    <div class="alert alert-warning py-2 mb-0" style="font-size:0.82rem;"><i class="fa-solid fa-lock me-1"></i> Admin privilege required. Log in as Admin to modify settings.</div>
                <?php endif; ?>
            </form>
        </div>
    </div>
    <div class="col-lg-5">
        <div class="glass-card h-100">
            <div class="section-title">Parameter Reference</div>
            <ul class="text-secondary ps-3" style="font-size:0.82rem; line-height:1.8;">
                <li><strong>Electricity Rate:</strong> Official commercial tariff per kWh in Bangladesh Taka (BDT).</li>
                <li><strong>Emission Factor:</strong> National grid carbon intensity (~0.55 kg CO₂/kWh for Bangladesh).</li>
                <li><strong>Sleep Timeout:</strong> Inactivity duration before ACPI S3 low-power transition.</li>
                <li><strong>Shutdown Timeout:</strong> Inactivity duration before soft ACPI shutdown dispatch.</li>
            </ul>
        </div>

        <div class="glass-card mt-3">
            <img src="https://images.unsplash.com/photo-1518770660439-4636190af475?w=500&q=75" alt="Technology" style="width:100%; border-radius:var(--radius-sm); filter:grayscale(60%);">
            <p class="text-muted mt-2 mb-0" style="font-size:0.72rem;">System configuration directly impacts energy policy enforcement across all monitored computer labs.</p>
        </div>
    </div>
</div>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
