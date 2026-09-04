<?php
// api/save_data.php
header('Content-Type: application/json');
require_once __DIR__ . '/../config/database.php';

$pdo = getDBConnection();
$input = json_decode(file_get_contents('php://input'), true);

if (!$input) {
    echo json_encode(['status' => 'error', 'message' => 'Invalid JSON input']);
    exit;
}

if ($pdo) {
    try {
        $stmt = $pdo->prepare("INSERT INTO energy_logs (computer_id, state, power, energy, cost, co2, log_date, log_time) VALUES (?, ?, ?, ?, ?, ?, CURDATE(), CURTIME())");
        foreach ($input['computers'] as $pc) {
            $status = $pc['status'] ?? 'shutdown';
            $watt = $pc['power_rating'] ?? 180;
            if ($status === 'shutdown') $watt = 0;
            else if ($status === 'sleep') $watt = 10;
            else if ($status === 'idle') $watt = 95;

            $kwh = ($watt * 1) / 1000.0;
            $cost = $kwh * 12.00;
            $co2 = $kwh * 0.55;

            $stmt->execute([$pc['id'], $status, $watt, $kwh, $cost, $co2]);
        }
        echo json_encode(['status' => 'success', 'message' => 'Logged successfully']);
        exit;
    } catch (Exception $e) {
        echo json_encode(['status' => 'error', 'message' => $e->getMessage()]);
        exit;
    }
}

// Fallback response for offline demo mode
echo json_encode(['status' => 'success', 'message' => 'Saved (Demo Mode)']);
?>
