<?php
// login.php
require_once __DIR__ . '/includes/auth.php';
require_once __DIR__ . '/config/database.php';

$message = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $email = trim($_POST['email'] ?? '');
    $password = trim($_POST['password'] ?? '');

    $pdo = getDBConnection();
    $loginSuccess = false;

    if ($pdo) {
        try {
            $stmt = $pdo->prepare("SELECT * FROM users WHERE email = ?");
            $stmt->execute([$email]);
            $user = $stmt->fetch();

            if ($user && password_verify($password, $user['password'])) {
                $_SESSION['user'] = [
                    'id' => $user['id'],
                    'name' => $user['name'],
                    'email' => $user['email'],
                    'role' => $user['role']
                ];
                $loginSuccess = true;
            }
        } catch (PDOException $e) {
            // Table might not exist yet, allow fallback to proceed
        }
    }

    if (!$loginSuccess) {
        // Fallback demo logins if user not found in DB or DB offline/table missing
        if ($password === 'password123') {
            if ($email === 'admin@ewu.edu.bd') {
                $_SESSION['user'] = ['id' => 1, 'name' => 'System Administrator', 'email' => $email, 'role' => 'admin'];
                $loginSuccess = true;
            } else if ($email === 'assistant@ewu.edu.bd') {
                $_SESSION['user'] = ['id' => 2, 'name' => 'Lab Assistant John', 'email' => $email, 'role' => 'lab_assistant'];
                $loginSuccess = true;
            } else if ($email === 'student@ewu.edu.bd') {
                $_SESSION['user'] = ['id' => 3, 'name' => 'Student Observer', 'email' => $email, 'role' => 'student'];
                $loginSuccess = true;
            }
        }
    }

    if ($loginSuccess) {
        header('Location: dashboard.php');
        exit;
    } else {
        $message = 'Invalid email or password!';
    }
}

require_once __DIR__ . '/includes/header.php';
?>

<div class="row justify-content-center my-5">
    <div class="col-md-6 col-lg-5">
        <div class="glass-card" style="padding: 2.5rem 2rem;">

            <!-- Logo & Title -->
            <div class="text-center mb-4">
                <img src="https://img.icons8.com/fluency/48/leaf.png" alt="GreenLab Logo" style="height: 52px; margin-bottom: 0.75rem;">
                <h3 style="font-weight: 700; letter-spacing: -0.02em; font-size: 1.25rem; color: var(--text-primary); margin-bottom: 0.25rem;">
                    <i class="fa-solid fa-lock" style="font-size: 0.85rem; opacity: 0.5; margin-right: 6px;"></i>System Login
                </h3>
                <p style="font-size: 0.78rem; color: var(--text-muted); margin: 0;">
                    Access Green Computer Lab Management System
                </p>
            </div>

            <!-- Error Alert -->
            <?php if ($message): ?>
                <div class="alert alert-danger py-2 d-flex align-items-center" style="font-size: 0.8rem; border-radius: 6px; background: rgba(220,53,69,0.1); border: 1px solid rgba(220,53,69,0.25); color: #f87171;">
                    <i class="fa-solid fa-triangle-exclamation me-2" style="font-size: 0.85rem;"></i>
                    <?= htmlspecialchars($message) ?>
                </div>
            <?php endif; ?>

            <!-- Login Form -->
            <form method="POST" action="login.php">
                <div class="mb-3">
                    <label class="form-label" style="font-size: 0.78rem; color: var(--text-muted); font-weight: 500; letter-spacing: 0.02em;">
                        <i class="fa-solid fa-envelope" style="font-size: 0.7rem; opacity: 0.5; margin-right: 4px;"></i>Email Address
                    </label>
                    <input type="email" name="email" class="form-control bg-dark text-light border-secondary" required
                           placeholder="admin@ewu.edu.bd" value="admin@ewu.edu.bd"
                           style="font-size: 0.85rem; padding: 0.6rem 0.85rem; border-radius: 6px;">
                </div>
                <div class="mb-3">
                    <label class="form-label" style="font-size: 0.78rem; color: var(--text-muted); font-weight: 500; letter-spacing: 0.02em;">
                        <i class="fa-solid fa-key" style="font-size: 0.7rem; opacity: 0.5; margin-right: 4px;"></i>Password
                    </label>
                    <input type="password" name="password" class="form-control bg-dark text-light border-secondary" required
                           placeholder="••••••••" value="password123"
                           style="font-size: 0.85rem; padding: 0.6rem 0.85rem; border-radius: 6px;">
                </div>
                <button type="submit" class="btn-eco w-100 justify-content-center py-2 mb-3" style="font-size: 0.85rem; font-weight: 600; border-radius: 6px;">
                    <i class="fa-solid fa-right-to-bracket me-2"></i>Log In
                </button>
            </form>

            <!-- Demo Credentials -->
            <div style="background: rgba(255,255,255,0.03); border: 1px solid var(--border-color); border-radius: 8px; padding: 1rem 1.15rem;">
                <div style="font-size: 0.78rem; font-weight: 600; color: var(--text-secondary); margin-bottom: 0.5rem;">
                    <i class="fa-solid fa-circle-info" style="font-size: 0.7rem; opacity: 0.6; margin-right: 5px;"></i>Demo Accounts
                    <span style="font-weight: 400; opacity: 0.6; margin-left: 4px;">(Password: <span class="font-monospace">password123</span>)</span>
                </div>
                <ul class="mb-0 ps-3" style="font-size: 0.78rem; color: var(--text-muted); line-height: 1.85;">
                    <li>
                        <span class="font-monospace" style="color: var(--text-primary);">admin@ewu.edu.bd</span>
                        <span style="opacity: 0.5; margin-left: 4px;">
                            <i class="fa-solid fa-shield-halved" style="font-size: 0.65rem; margin-right: 2px;"></i>Full Admin Control
                        </span>
                    </li>
                    <li>
                        <span class="font-monospace" style="color: var(--text-primary);">assistant@ewu.edu.bd</span>
                        <span style="opacity: 0.5; margin-left: 4px;">
                            <i class="fa-solid fa-flask" style="font-size: 0.65rem; margin-right: 2px;"></i>Lab Assistant View
                        </span>
                    </li>
                    <li>
                        <span class="font-monospace" style="color: var(--text-primary);">student@ewu.edu.bd</span>
                        <span style="opacity: 0.5; margin-left: 4px;">
                            <i class="fa-solid fa-eye" style="font-size: 0.65rem; margin-right: 2px;"></i>Student Read-Only View
                        </span>
                    </li>
                </ul>
            </div>

            <!-- Footer Note -->
            <div class="text-center mt-3" style="font-size: 0.7rem; color: var(--text-muted); opacity: 0.5;">
                <i class="fa-solid fa-bolt" style="font-size: 0.6rem; margin-right: 3px;"></i>GreenLab Power Analysis System
            </div>

        </div>
    </div>
</div>

<?php require_once __DIR__ . '/includes/footer.php'; ?>
