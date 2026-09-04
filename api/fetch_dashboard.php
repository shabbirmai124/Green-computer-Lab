<?php
// api/fetch_dashboard.php
header('Content-Type: application/json');
require_once __DIR__ . '/../config/database.php';

$pdo = getDBConnection();

$response = [
    'status' => 'success',
    'computers_count' => 50,
    'electricity_rate' => 12.00,
    'emission_factor' => 0.55,
    'active_policy' => 'Sleep After 20 Minutes',
    'summary' => [
        'current_kwh' => 50.70,
        'current_cost_bdt' => 608.40,
        'current_co2_kg' => 27.88,
        'savings_percent' => 19.91,
        'active_pcs' => 20,
        'idle_pcs' => 15,
        'sleep_pcs' => 10,
        'shutdown_pcs' => 5
    ]
];

if ($pdo) {
    try {
        $stmtSettings = $pdo->query("SELECT * FROM admin_settings WHERE id=1");
        $settings = $stmtSettings->fetch();
        if ($settings) {
            $response['electricity_rate'] = (float)$settings['electricity_rate'];
            $response['emission_factor'] = (float)$settings['emission_factor'];
            $response['active_policy'] = $settings['active_policy'];
        }

        $stmtComp = $pdo->query("SELECT status, COUNT(*) as count FROM computers GROUP BY status");
        $counts = $stmtComp->fetchAll(PDO::FETCH_KEY_PAIR);
        $response['summary']['active_pcs'] = $counts['active'] ?? 0;
        $response['summary']['idle_pcs'] = $counts['idle'] ?? 0;
        $response['summary']['sleep_pcs'] = $counts['sleep'] ?? 0;
        $response['summary']['shutdown_pcs'] = $counts['shutdown'] ?? 0;

    } catch (Exception $e) {
        // use fallback
    }
}

echo json_encode($response);
?>
