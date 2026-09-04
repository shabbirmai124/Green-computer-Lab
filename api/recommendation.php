<?php
// api/recommendation.php
header('Content-Type: application/json');
require_once __DIR__ . '/../config/database.php';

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
        ]
    ];
}

echo json_encode(['status' => 'success', 'data' => $recommendations]);
?>
