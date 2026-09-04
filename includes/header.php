<?php
// includes/header.php
require_once __DIR__ . '/auth.php';
$currentUser = getCurrentUser();
$currentPage = basename($_SERVER['PHP_SELF']);
?>
<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GreenLab — Computer Lab Power Usage Analysis System</title>
    <meta name="description" content="Intelligent Green Information System for university computer lab energy optimization using data analytics and machine learning.">

    <!-- Bootstrap 5 -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <!-- FontAwesome 6 Pro Icons -->
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css" rel="stylesheet">
    <!-- Custom CSS -->
    <link href="assets/css/style.css" rel="stylesheet">
    <!-- Chart.js -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body data-theme="dark">

<aside class="app-sidebar">
    <div class="sidebar-header">
        <img src="https://img.icons8.com/fluency/48/leaf.png" alt="GreenLab" class="sidebar-brand-logo">
        <div>
            <div class="brand-title">GreenLab</div>
            <div class="brand-sub">Power Analysis System</div>
        </div>
    </div>

    <ul class="nav-menu">
        <li class="nav-item <?= ($currentPage == 'index.php') ? 'active' : ''; ?>">
            <a href="index.php"><i class="fa-solid fa-house nav-icon"></i> Introduction</a>
        </li>
        <li class="nav-item <?= ($currentPage == 'dashboard.php') ? 'active' : ''; ?>">
            <a href="dashboard.php"><i class="fa-solid fa-gauge-high nav-icon"></i> Dashboard</a>
        </li>
        <li class="nav-item <?= ($currentPage == 'live_lab.php') ? 'active' : ''; ?>">
            <a href="live_lab.php"><i class="fa-solid fa-server nav-icon"></i> Live 50-PC Lab</a>
        </li>
        <li class="nav-item <?= ($currentPage == 'energy.php') ? 'active' : ''; ?>">
            <a href="energy.php"><i class="fa-solid fa-calculator nav-icon"></i> Energy Formulas</a>
        </li>
        <li class="nav-item <?= ($currentPage == 'analytics.php') ? 'active' : ''; ?>">
            <a href="analytics.php"><i class="fa-solid fa-brain nav-icon"></i> Analytics & ML</a>
        </li>
        <li class="nav-item <?= ($currentPage == 'recommendation.php') ? 'active' : ''; ?>">
            <a href="recommendation.php"><i class="fa-solid fa-wand-magic-sparkles nav-icon"></i> Policy Engine</a>
        </li>
        <li class="nav-item <?= ($currentPage == 'simulation.php') ? 'active' : ''; ?>">
            <a href="simulation.php"><i class="fa-solid fa-flask nav-icon"></i> Scenario Simulator</a>
        </li>
        <li class="nav-item <?= ($currentPage == 'environmental.php') ? 'active' : ''; ?>">
            <a href="environmental.php"><i class="fa-solid fa-leaf nav-icon"></i> Carbon Evaluation</a>
        </li>
        <li class="nav-item <?= ($currentPage == 'reports.php') ? 'active' : ''; ?>">
            <a href="reports.php"><i class="fa-solid fa-file-arrow-down nav-icon"></i> Export Reports</a>
        </li>
        <li class="nav-item <?= ($currentPage == 'settings.php') ? 'active' : ''; ?>">
            <a href="settings.php"><i class="fa-solid fa-gear nav-icon"></i> Settings</a>
        </li>
    </ul>

    <div class="sidebar-footer">
        <div class="d-flex align-items-center justify-content-between">
            <div>
                <strong style="color:var(--text-primary); display:block; font-size:0.8rem;"><?= htmlspecialchars($currentUser['name'] ?? 'Guest') ?></strong>
                <span style="font-size:0.65rem; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.05em;"><?= htmlspecialchars($currentUser['role'] ?? '') ?></span>
            </div>
            <?php if (isset($_SESSION['user']['id']) && $_SESSION['user']['name'] !== 'Guest Observer'): ?>
                <a href="logout.php" style="color:var(--red-subtle);" title="Logout"><i class="fa-solid fa-arrow-right-from-bracket"></i></a>
            <?php else: ?>
                <a href="login.php" style="color:var(--green-subtle);" title="Login"><i class="fa-solid fa-arrow-right-to-bracket"></i></a>
            <?php endif; ?>
        </div>
    </div>
</aside>

<main class="app-main">
    <header class="app-header">
        <div class="header-title">
            <i class="fa-solid fa-circle" style="font-size:6px; color:var(--green-subtle); vertical-align:middle; margin-right:6px;"></i>
            Green Computer Lab Power Usage Analysis System
        </div>
        <div class="header-actions">
            <div id="liveClockDisplay" class="live-clock">--:--:--</div>
            <button id="themeToggleBtn" class="theme-toggle-btn" title="Toggle Theme">
                <i class="fa-solid fa-circle-half-stroke"></i>
            </button>
        </div>
    </header>
    <div class="page-container">
