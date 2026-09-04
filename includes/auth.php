<?php
// includes/auth.php — Authentication & Role Helper
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

/**
 * Check if user is logged in
 */
function isLoggedIn() {
    return isset($_SESSION['user']) && !empty($_SESSION['user']['email']);
}

/**
 * Get current user array or null
 */
function getCurrentUser() {
    return $_SESSION['user'] ?? null;
}

/**
 * Check if current user is admin
 */
function isAdmin() {
    return (getCurrentUser()['role'] ?? '') === 'admin';
}

/**
 * Check if current user is lab assistant or admin
 */
function isLabAssistant() {
    $role = getCurrentUser()['role'] ?? '';
    return $role === 'admin' || $role === 'lab_assistant';
}

/**
 * Check if current user is a student
 */
function isStudent() {
    return (getCurrentUser()['role'] ?? '') === 'student';
}

/**
 * Require login — redirect to login.php if not authenticated
 * Call this at the top of every protected page.
 */
function requireLogin() {
    if (!isLoggedIn()) {
        header('Location: login.php');
        exit;
    }
}

/**
 * Require a specific role (with admin override — admins can access everything)
 * @param string|array $roles  One role string or array of allowed roles
 */
function requireRole($roles) {
    requireLogin();
    $currentRole = getCurrentUser()['role'] ?? '';

    // Admin can access everything
    if ($currentRole === 'admin') return;

    // Check if current role is in the allowed list
    if (is_string($roles)) $roles = [$roles];
    if (!in_array($currentRole, $roles)) {
        http_response_code(403);
        echo '<div style="text-align:center;margin-top:100px;font-family:sans-serif;">';
        echo '<h1>403 — Access Denied</h1>';
        echo '<p>You do not have permission to access this page.</p>';
        echo '<a href="dashboard.php">← Back to Dashboard</a>';
        echo '</div>';
        exit;
    }
}

// ── Auto-redirect guest users to login ──────────────────────────────────────
// If not logged in AND not already on the login page, redirect
$currentPage = basename($_SERVER['PHP_SELF'] ?? '');
$publicPages = ['login.php', 'index.php']; // pages accessible without login

if (!isLoggedIn() && !in_array($currentPage, $publicPages)) {
    // Set a default guest session for public pages, redirect for protected pages
    if (!isset($_SESSION['user'])) {
        $_SESSION['user'] = [
            'id' => 0,
            'name' => 'Guest',
            'email' => '',
            'role' => 'guest'
        ];
    }
}
?>
