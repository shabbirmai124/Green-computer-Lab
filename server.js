import path from 'node:path';
import { fileURLToPath } from 'node:url';
import express from 'express';
import bcrypt from 'bcryptjs';
import QRCode from 'qrcode';
import {
  users,
  computers,
  energyLogs,
  recommendations,
  adminSettings,
  simulationHistory,
  authAuditLogs,
  recordAuditEvent,
  loadAnalyticsPayload,
  demoPasswordLoginEnabled,
  isFirstRunAdminSetupAvailable,
  claimAdminPassword,
  isPasswordLoginAvailable,
  findUserByEmail,
  findUserById,
  createStudentAccount,
  verifyUserPassword,
  sanitizeSessionUser
} from './data/store.js';
import {
  sessionMiddleware,
  verifyCsrfRequest,
  checkRateLimit,
  recordAuthFailure,
  clearRateLimit,
  getClientIp,
  isValidEmail,
  validatePasswordStrength,
  getPending2faTtlMs
} from './lib/auth.js';
import {
  generateTotpSecret,
  formatSecretGrouped,
  buildOtpAuthUri,
  verifyTotpCode,
  generateRecoveryCodes,
  normalizeRecoveryCode
} from './lib/totp.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = Number(process.env.PORT) || 3000;
const HOST = '0.0.0.0';

const ALLOWED_PC_STATES = new Set(['active', 'idle', 'sleep', 'shutdown']);
const ALLOWED_DEMO_ROLES = new Set(['admin', 'lab_assistant', 'student']);
const ALLOWED_POLICIES = new Set([
  'Sleep After 20 Minutes',
  'Hibernate After 15 Minutes',
  'Night Auto-Shutdown',
  'Never Sleep'
]);

// View engine setup
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

// Security & proxy setup (do NOT set X-Frame-Options so iframe preview works)
app.set('trust proxy', 1);
app.disable('x-powered-by');
app.use((_req, res, next) => {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
  next();
});

// Body parsers
app.use(express.json({ limit: '256kb' }));
app.use(express.urlencoded({ extended: true, limit: '64kb' }));

// Hardened server-side session middleware
app.use(sessionMiddleware);

// Populate current user & template helpers
app.use((req, res, next) => {
  const sessionUser = req.session?.user || { id: 0, name: 'Guest', email: '', role: 'guest' };
  const liveUser = sessionUser.id ? findUserById(sessionUser.id) : null;
  const user = liveUser ? sanitizeSessionUser(liveUser) : sessionUser;

  req.currentUser = user;
  res.locals.currentUser = user;
  res.locals.isLoggedIn = Boolean(user && user.email);
  res.locals.isAdmin = user.role === 'admin';
  res.locals.isLabAssistant = user.role === 'admin' || user.role === 'lab_assistant';
  res.locals.currentPage = 'index.php';
  res.locals.adminSettings = adminSettings;
  next();
});

// Static assets preserved from original repository
app.use('/assets', express.static(path.join(__dirname, 'assets')));
app.use('/ml_plots', express.static(path.join(__dirname, 'ml_plots')));
app.get('/api/ml_output.json', (_req, res) => {
  res.sendFile(path.join(__dirname, 'api', 'ml_output.json'));
});

// Formatting helpers
function formatDateShort(isoString) {
  const d = new Date(isoString);
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const hh = String(d.getHours()).padStart(2, '0');
  const mm = String(d.getMinutes()).padStart(2, '0');
  return `${months[d.getMonth()]} ${String(d.getDate()).padStart(2, '0')}, ${hh}:${mm}`;
}

function formatDateFull(isoString) {
  const d = new Date(isoString);
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const hh = String(d.getHours()).padStart(2, '0');
  const mm = String(d.getMinutes()).padStart(2, '0');
  return `${months[d.getMonth()]} ${String(d.getDate()).padStart(2, '0')}, ${d.getFullYear()} ${hh}:${mm}`;
}

function formatAuditDate(date = new Date()) {
  const months = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
  ];
  const dd = String(date.getDate()).padStart(2, '0');
  const hh = String(date.getHours()).padStart(2, '0');
  const mm = String(date.getMinutes()).padStart(2, '0');
  const ss = String(date.getSeconds()).padStart(2, '0');
  return `${months[date.getMonth()]} ${dd}, ${date.getFullYear()} — ${hh}:${mm}:${ss}`;
}

function formatMonthDayYear(date = new Date()) {
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  return `${months[date.getMonth()]} ${String(date.getDate()).padStart(2, '0')}, ${date.getFullYear()}`;
}

function wattForStatus(status, activeRating = adminSettings.active_power_rating) {
  if (status === 'active') return activeRating;
  if (status === 'idle') return adminSettings.idle_power_rating;
  if (status === 'sleep') return adminSettings.sleep_power_rating;
  return adminSettings.shutdown_power_rating;
}

function csvEscape(val) {
  const str = String(val ?? '');
  if (/[",\n\r]/.test(str)) {
    return `"${str.replace(/"/g, '""')}"`;
  }
  return str;
}

function getDemoUsersList() {
  return users
    .filter((u) => u.isDemo)
    .map((u) => ({
      name: u.name,
      email: u.email,
      role: u.role,
      totpEnabled: Boolean(u.totpEnabled)
    }));
}

function renderLoginView(res, overrides = {}) {
  res.locals.currentPage = 'login.php';
  return res.render('login', {
    message: '',
    error: '',
    success: '',
    activeTab: 'signin',
    emailValue: '',
    nameValue: '',
    demoPasswordLoginEnabled,
    passwordLoginAvailable: isPasswordLoginAvailable(),
    firstRunAdminAvailable: isFirstRunAdminSetupAvailable(),
    demoUsers: getDemoUsersList(),
    pending2faEmail: '',
    ...overrides
  });
}

function completeUserLogin(req, user, methodLabel = 'password') {
  user.lastLoginAt = new Date().toISOString();
  const freshSession = req.regenerateSession();
  freshSession.user = sanitizeSessionUser(user);
  freshSession.pending2fa = null;

  recordAuditEvent({
    userId: user.id,
    email: user.email,
    action: `Signed in (${methodLabel})`,
    status: 'success',
    ip: getClientIp(req)
  });
}

function verifyAndConsumeRecoveryCode(user, rawCode) {
  if (!user || !Array.isArray(user.recoveryCodeHashes) || user.recoveryCodeHashes.length === 0) {
    return false;
  }
  const normalized = normalizeRecoveryCode(rawCode);
  if (normalized.length < 6) return false;

  for (let i = 0; i < user.recoveryCodeHashes.length; i++) {
    if (bcrypt.compareSync(normalized, user.recoveryCodeHashes[i])) {
      user.recoveryCodeHashes.splice(i, 1);
      return true;
    }
  }
  return false;
}

async function renderAccountView(req, res, overrides = {}) {
  res.locals.currentPage = 'account.php';
  const liveUser = req.currentUser?.id ? findUserById(req.currentUser.id) : null;
  if (!liveUser) {
    return res.redirect('/login.php');
  }

  let setupData = null;
  if (req.session.pendingTotpSetup && req.session.pendingTotpSetup.userId === liveUser.id) {
    const secret = req.session.pendingTotpSetup.secret;
    const otpauthUri = buildOtpAuthUri({ secret, email: liveUser.email, issuer: 'GreenLab' });
    const qrDataUrl = await QRCode.toDataURL(otpauthUri, {
      errorCorrectionLevel: 'M',
      margin: 2,
      width: 210,
      color: { dark: '#0a0a0a', light: '#ffffff' }
    });
    setupData = {
      secretGrouped: formatSecretGrouped(secret),
      secretRaw: secret,
      otpauthUri,
      qrDataUrl
    };
  }

  const recoveryCodes = req.session.lastRecoveryCodes || null;
  const userAuditLogs =
    liveUser.role === 'admin'
      ? authAuditLogs.slice(0, 15)
      : authAuditLogs.filter((entry) => entry.userId === liveUser.id).slice(0, 12);

  return res.render('account', {
    account: sanitizeSessionUser(liveUser),
    remainingRecoveryCodes: liveUser.recoveryCodeHashes?.length || 0,
    setupData,
    recoveryCodes,
    auditLogs: userAuditLogs,
    formatDateFull,
    msg: '',
    error: '',
    ...overrides
  });
}

function requireAuth(req, res, next) {
  if (!req.currentUser || !req.currentUser.email) {
    return res.redirect('/login.php');
  }
  next();
}

function requireCsrf(req, res, next) {
  if (!verifyCsrfRequest(req)) {
    return res.status(403).render('login', {
      message: '',
      error: 'Security check failed (invalid or expired form token). Please try again.',
      success: '',
      activeTab: 'signin',
      emailValue: '',
      nameValue: '',
      demoPasswordLoginEnabled,
      passwordLoginAvailable: isPasswordLoginAvailable(),
      firstRunAdminAvailable: isFirstRunAdminSetupAvailable(),
      demoUsers: getDemoUsersList(),
      pending2faEmail: ''
    });
  }
  next();
}

// ── Page Routes (both clean URLs and original .php paths supported) ──────────

app.get(['/', '/index.php'], (_req, res) => {
  res.locals.currentPage = 'index.php';
  res.render('index');
});

app.get(['/login', '/login.php'], (req, res) => {
  const pending = req.session?.pending2fa;
  if (pending && pending.expiresAt > Date.now()) {
    return renderLoginView(res, {
      activeTab: '2fa',
      pending2faEmail: pending.email
    });
  }
  const tab = String(req.query.tab || 'signin');
  const allowedTabs = new Set(['signin', 'register', 'setup']);
  return renderLoginView(res, {
    activeTab: allowedTabs.has(tab) ? tab : 'signin'
  });
});

// Quick demo session login (always safe, reserved .example accounts, role allowlist)
app.post(['/login/demo', '/login/demo.php'], requireCsrf, (req, res) => {
  const requestedRole = String(req.body?.role ?? '').trim();
  if (!ALLOWED_DEMO_ROLES.has(requestedRole)) {
    return res.redirect('/login.php');
  }
  const user = users.find((u) => u.isDemo && u.role === requestedRole);
  if (!user) {
    return res.redirect('/login.php');
  }

  // If the demo account has 2FA enabled during this session, enforce 2FA challenge too
  if (user.totpEnabled && user.totpSecret) {
    const fresh = req.regenerateSession();
    fresh.pending2fa = {
      userId: user.id,
      email: user.email,
      method: 'demo-role',
      expiresAt: Date.now() + getPending2faTtlMs()
    };
    return renderLoginView(res, {
      activeTab: '2fa',
      pending2faEmail: user.email,
      message: 'Enter the 6-digit code from your Authenticator app to complete sign-in.'
    });
  }

  completeUserLogin(req, user, 'demo-role');
  return res.redirect('/dashboard.php');
});

// Email & Password sign-in (with bcrypt verification, rate limiting, and optional TOTP challenge)
app.post(['/login', '/login.php'], requireCsrf, (req, res) => {
  const email = String(req.body?.email ?? '').trim().toLowerCase();
  const password = String(req.body?.password ?? '');
  const ip = getClientIp(req);
  const limitKey = `login:${ip}:${email || 'unknown'}`;

  const limit = checkRateLimit(limitKey);
  if (!limit.allowed) {
    return res.status(429).render('login', {
      message: '',
      error: `Too many failed sign-in attempts. Please wait ${limit.retryAfterSec} seconds and try again.`,
      success: '',
      activeTab: 'signin',
      emailValue: email,
      nameValue: '',
      demoPasswordLoginEnabled,
      passwordLoginAvailable: isPasswordLoginAvailable(),
      firstRunAdminAvailable: isFirstRunAdminSetupAvailable(),
      demoUsers: getDemoUsersList(),
      pending2faEmail: ''
    });
  }

  if (!isValidEmail(email) || !password) {
    return renderLoginView(res, {
      activeTab: 'signin',
      emailValue: email,
      error: 'Please enter both a valid email address and password.'
    });
  }

  const user = findUserByEmail(email);
  if (!user || !user.passwordHash) {
    recordAuthFailure(limitKey);
    recordAuditEvent({
      userId: user?.id || 0,
      email,
      action: 'Failed password sign-in',
      status: 'warning',
      ip
    });
    return renderLoginView(res, {
      activeTab: 'signin',
      emailValue: email,
      error: !isPasswordLoginAvailable()
        ? 'No password accounts exist yet. Use Create Account, First-Run Admin Setup, or Quick Demo Access.'
        : 'Invalid email address or password.'
    });
  }

  if (!verifyUserPassword(user, password)) {
    const failure = recordAuthFailure(limitKey);
    recordAuditEvent({
      userId: user.id,
      email: user.email,
      action: 'Failed password sign-in (wrong password)',
      status: 'warning',
      ip
    });
    const suffix = failure.blocked
      ? ` Account temporarily locked for ${failure.retryAfterSec}s.`
      : ` ${failure.remaining} attempt(s) remaining.`;
    return renderLoginView(res, {
      activeTab: 'signin',
      emailValue: email,
      error: `Invalid email address or password.${suffix}`
    });
  }

  clearRateLimit(limitKey);

  // Enforce TOTP 2FA challenge if enabled on the account
  if (user.totpEnabled && user.totpSecret) {
    const fresh = req.regenerateSession();
    fresh.pending2fa = {
      userId: user.id,
      email: user.email,
      method: 'password+2fa',
      expiresAt: Date.now() + getPending2faTtlMs()
    };
    recordAuditEvent({
      userId: user.id,
      email: user.email,
      action: 'Password verified — awaiting 2FA authenticator code',
      status: 'info',
      ip
    });
    return renderLoginView(res, {
      activeTab: '2fa',
      pending2faEmail: user.email
    });
  }

  completeUserLogin(req, user, 'password');
  return res.redirect('/dashboard.php');
});

// Create new student observer account
app.post(['/login/register', '/login/register.php'], requireCsrf, (req, res) => {
  const name = String(req.body?.name ?? '').trim();
  const email = String(req.body?.email ?? '').trim().toLowerCase();
  const password = String(req.body?.password ?? '');
  const confirmPassword = String(req.body?.confirm_password ?? '');

  if (name.length < 2 || name.length > 60) {
    return renderLoginView(res, {
      activeTab: 'register',
      nameValue: name,
      emailValue: email,
      error: 'Full name must be between 2 and 60 characters.'
    });
  }

  if (!isValidEmail(email)) {
    return renderLoginView(res, {
      activeTab: 'register',
      nameValue: name,
      emailValue: email,
      error: 'Please enter a valid email address.'
    });
  }

  const strength = validatePasswordStrength(password);
  if (!strength.valid) {
    return renderLoginView(res, {
      activeTab: 'register',
      nameValue: name,
      emailValue: email,
      error: 'Password must be at least 8 characters and include both letters and numbers.'
    });
  }

  if (password !== confirmPassword) {
    return renderLoginView(res, {
      activeTab: 'register',
      nameValue: name,
      emailValue: email,
      error: 'Passwords do not match.'
    });
  }

  const result = createStudentAccount({ name, email, password });
  if (result.error) {
    return renderLoginView(res, {
      activeTab: 'register',
      nameValue: name,
      emailValue: email,
      error: result.error
    });
  }

  completeUserLogin(req, result.user, 'register');
  return res.redirect('/account.php?welcome=1');
});

// One-time First-Run Admin password claim (only works when DEMO_PASSWORD is unset & admin unclaimed)
app.post(['/account/setup-admin', '/account/setup-admin.php'], requireCsrf, (req, res) => {
  if (!isFirstRunAdminSetupAvailable()) {
    return renderLoginView(res, {
      activeTab: 'signin',
      error: 'Admin password setup is already locked or managed by server configuration.'
    });
  }

  const password = String(req.body?.password ?? '');
  const confirmPassword = String(req.body?.confirm_password ?? '');

  const strength = validatePasswordStrength(password);
  if (!strength.valid) {
    return renderLoginView(res, {
      activeTab: 'setup',
      error: 'Admin password must be at least 8 characters and include both letters and numbers.'
    });
  }

  if (password !== confirmPassword) {
    return renderLoginView(res, {
      activeTab: 'setup',
      error: 'Admin passwords do not match.'
    });
  }

  const adminUser = claimAdminPassword(password);
  if (!adminUser) {
    return renderLoginView(res, {
      activeTab: 'signin',
      error: 'Admin password could not be initialized.'
    });
  }

  completeUserLogin(req, adminUser, 'first-run-admin-claim');
  return res.redirect('/account.php?claimed=1');
});

// Verify 2FA TOTP Authenticator code (or single-use backup recovery code)
app.post(['/login/verify-2fa', '/login/verify-2fa.php'], requireCsrf, (req, res) => {
  const pending = req.session?.pending2fa;
  if (!pending || pending.expiresAt <= Date.now()) {
    if (req.session) req.session.pending2fa = null;
    return renderLoginView(res, {
      activeTab: 'signin',
      error: 'Your 2FA verification step expired. Please sign in again.'
    });
  }

  const user = findUserById(pending.userId);
  if (!user || !user.totpEnabled || !user.totpSecret) {
    req.session.pending2fa = null;
    return renderLoginView(res, {
      activeTab: 'signin',
      error: 'Two-factor configuration is no longer active. Please sign in again.'
    });
  }

  const ip = getClientIp(req);
  const limitKey = `2fa:${ip}:${user.id}`;
  const limit = checkRateLimit(limitKey);
  if (!limit.allowed) {
    return res.status(429).render('login', {
      message: '',
      error: `Too many invalid authenticator attempts. Please wait ${limit.retryAfterSec}s.`,
      success: '',
      activeTab: '2fa',
      emailValue: '',
      nameValue: '',
      demoPasswordLoginEnabled,
      passwordLoginAvailable: isPasswordLoginAvailable(),
      firstRunAdminAvailable: isFirstRunAdminSetupAvailable(),
      demoUsers: getDemoUsersList(),
      pending2faEmail: user.email
    });
  }

  const mode = String(req.body?.mode || 'totp');
  const code = String(req.body?.code || '').trim();

  if (mode === 'recovery') {
    const ok = verifyAndConsumeRecoveryCode(user, code);
    if (!ok) {
      const failure = recordAuthFailure(limitKey);
      recordAuditEvent({
        userId: user.id,
        email: user.email,
        action: 'Failed 2FA recovery code check',
        status: 'warning',
        ip
      });
      return renderLoginView(res, {
        activeTab: '2fa',
        pending2faEmail: user.email,
        error: `Invalid or already used recovery code.${failure.blocked ? ` Locked for ${failure.retryAfterSec}s.` : ` ${failure.remaining} attempt(s) left.`}`
      });
    }
    clearRateLimit(limitKey);
    completeUserLogin(req, user, '2fa-recovery-code');
    return res.redirect('/dashboard.php');
  }

  const verification = verifyTotpCode(user.totpSecret, code, { window: 1 });
  if (!verification.valid) {
    const failure = recordAuthFailure(limitKey);
    recordAuditEvent({
      userId: user.id,
      email: user.email,
      action: 'Failed 2FA authenticator code',
      status: 'warning',
      ip
    });
    return renderLoginView(res, {
      activeTab: '2fa',
      pending2faEmail: user.email,
      error: `Invalid 6-digit authenticator code.${failure.blocked ? ` Locked for ${failure.retryAfterSec}s.` : ` ${failure.remaining} attempt(s) left.`}`
    });
  }

  // Replay protection: reject reusing the exact same 30-second OTP counter
  if (verification.counter <= (user.lastTotpCounter ?? -1)) {
    return renderLoginView(res, {
      activeTab: '2fa',
      pending2faEmail: user.email,
      error: 'This 6-digit code was already used. Please wait for the next code from your Authenticator app.'
    });
  }

  user.lastTotpCounter = verification.counter;
  clearRateLimit(limitKey);
  completeUserLogin(req, user, '2fa-totp');
  return res.redirect('/dashboard.php');
});

app.post(['/login/cancel-2fa', '/login/cancel-2fa.php'], requireCsrf, (req, res) => {
  if (req.session) req.session.pending2fa = null;
  return res.redirect('/login.php');
});

app.get(['/logout', '/logout.php'], (req, res) => {
  if (req.currentUser?.id) {
    recordAuditEvent({
      userId: req.currentUser.id,
      email: req.currentUser.email,
      action: 'Signed out',
      status: 'info',
      ip: getClientIp(req)
    });
  }
  req.destroySession();
  return res.redirect('/login.php');
});

// ── Account & Two-Factor Authenticator Security Center ───────────────────────

app.get(['/account', '/account.php'], requireAuth, async (req, res) => {
  const msg = req.query.welcome
    ? 'Account created and signed in! You can optionally enable Two-Factor Authenticator below.'
    : req.query.claimed
      ? 'Admin password claimed and locked safely. Consider enabling Two-Factor Authenticator below.'
      : '';
  return renderAccountView(req, res, { msg });
});

app.post(['/account/2fa/setup', '/account/2fa/setup.php'], requireAuth, requireCsrf, async (req, res) => {
  const user = findUserById(req.currentUser.id);
  if (!user) return res.redirect('/login.php');
  if (user.totpEnabled) {
    return renderAccountView(req, res, {
      error: 'Two-Factor Authenticator is already enabled for your account.'
    });
  }

  req.session.pendingTotpSetup = {
    userId: user.id,
    secret: generateTotpSecret(),
    createdAt: Date.now()
  };
  req.session.lastRecoveryCodes = null;

  return renderAccountView(req, res, {
    msg: 'Scan the QR code below with Google Authenticator, Authy, or Microsoft Authenticator, then enter the 6-digit code to activate.'
  });
});

app.post(['/account/2fa/cancel', '/account/2fa/cancel.php'], requireAuth, requireCsrf, async (req, res) => {
  req.session.pendingTotpSetup = null;
  return renderAccountView(req, res, { msg: 'Two-Factor setup canceled.' });
});

app.post(['/account/2fa/enable', '/account/2fa/enable.php'], requireAuth, requireCsrf, async (req, res) => {
  const user = findUserById(req.currentUser.id);
  const setup = req.session.pendingTotpSetup;
  if (!user || !setup || setup.userId !== user.id) {
    return renderAccountView(req, res, {
      error: 'No active 2FA setup found. Click "Set Up Authenticator" to start.'
    });
  }

  const code = String(req.body?.code || '').trim();
  const verification = verifyTotpCode(setup.secret, code, { window: 1 });
  if (!verification.valid) {
    return renderAccountView(req, res, {
      error: 'That 6-digit code did not match. Double-check your device clock and enter the current code.'
    });
  }

  const plaintextCodes = generateRecoveryCodes(6);
  user.totpSecret = setup.secret;
  user.totpEnabled = true;
  user.lastTotpCounter = verification.counter;
  user.recoveryCodeHashes = plaintextCodes.map((c) => bcrypt.hashSync(normalizeRecoveryCode(c), 10));

  req.session.pendingTotpSetup = null;
  req.session.lastRecoveryCodes = plaintextCodes;
  req.session.user = sanitizeSessionUser(user);

  recordAuditEvent({
    userId: user.id,
    email: user.email,
    action: 'Enabled Two-Factor Authenticator (TOTP)',
    status: 'success',
    ip: getClientIp(req)
  });

  return renderAccountView(req, res, {
    msg: 'Two-Factor Authenticator is now active! Save your backup recovery codes below — they will only be shown once.'
  });
});

app.post(['/account/2fa/disable', '/account/2fa/disable.php'], requireAuth, requireCsrf, async (req, res) => {
  const user = findUserById(req.currentUser.id);
  if (!user || !user.totpEnabled) {
    return renderAccountView(req, res, { error: 'Two-Factor Authenticator is not currently enabled.' });
  }

  const code = String(req.body?.code || '').trim();
  const password = String(req.body?.current_password || '');
  const totpOk = verifyTotpCode(user.totpSecret, code, { window: 1 }).valid;
  const recoveryOk = !totpOk && verifyAndConsumeRecoveryCode(user, code);
  const passwordOk = user.passwordHash ? verifyUserPassword(user, password) : true;

  if ((!totpOk && !recoveryOk) || !passwordOk) {
    return renderAccountView(req, res, {
      error: 'Enter a valid 6-digit authenticator code (or recovery code) and your password to disable 2FA.'
    });
  }

  user.totpEnabled = false;
  user.totpSecret = null;
  user.lastTotpCounter = -1;
  user.recoveryCodeHashes = [];
  req.session.lastRecoveryCodes = null;
  req.session.user = sanitizeSessionUser(user);

  recordAuditEvent({
    userId: user.id,
    email: user.email,
    action: 'Disabled Two-Factor Authenticator (TOTP)',
    status: 'warning',
    ip: getClientIp(req)
  });

  return renderAccountView(req, res, { msg: 'Two-Factor Authenticator has been disabled.' });
});

app.post(['/account/2fa/dismiss-codes', '/account/2fa/dismiss-codes.php'], requireAuth, requireCsrf, async (req, res) => {
  req.session.lastRecoveryCodes = null;
  return renderAccountView(req, res, { msg: 'Backup recovery codes cleared from view.' });
});

app.post(['/account/password', '/account/password.php'], requireAuth, requireCsrf, async (req, res) => {
  const user = findUserById(req.currentUser.id);
  if (!user) return res.redirect('/login.php');

  const currentPassword = String(req.body?.current_password || '');
  const newPassword = String(req.body?.new_password || '');
  const confirmPassword = String(req.body?.confirm_password || '');

  if (user.passwordHash && !verifyUserPassword(user, currentPassword)) {
    return renderAccountView(req, res, { error: 'Current password is incorrect.' });
  }

  const strength = validatePasswordStrength(newPassword);
  if (!strength.valid) {
    return renderAccountView(req, res, {
      error: 'New password must be at least 8 characters and include both letters and numbers.'
    });
  }

  if (newPassword !== confirmPassword) {
    return renderAccountView(req, res, { error: 'New passwords do not match.' });
  }

  user.passwordHash = bcrypt.hashSync(newPassword, 10);
  req.session.user = sanitizeSessionUser(user);

  recordAuditEvent({
    userId: user.id,
    email: user.email,
    action: 'Updated account password',
    status: 'success',
    ip: getClientIp(req)
  });

  return renderAccountView(req, res, { msg: 'Password updated successfully.' });
});

// ── Existing Application Pages ───────────────────────────────────────────────

app.get(['/dashboard', '/dashboard.php'], (_req, res) => {
  res.locals.currentPage = 'dashboard.php';
  res.render('dashboard');
});

app.get(['/live_lab', '/live_lab.php'], (_req, res) => {
  res.locals.currentPage = 'live_lab.php';
  res.render('live_lab');
});

app.get(['/energy', '/energy.php'], (_req, res) => {
  res.locals.currentPage = 'energy.php';
  res.render('energy', { settings: adminSettings });
});

app.get(['/analytics', '/analytics.php'], (_req, res) => {
  res.locals.currentPage = 'analytics.php';
  const payload = loadAnalyticsPayload();
  res.render('analytics', {
    engine: payload.engine,
    analytics: payload.analytics,
    prediction: payload.prediction,
    optimization: payload.optimization
  });
});

app.get(['/recommendation', '/recommendation.php'], (_req, res) => {
  res.locals.currentPage = 'recommendation.php';
  const list = [...recommendations].sort((a, b) => b.id - a.id);
  const totalSaving = list.reduce((sum, r) => sum + Number(r.expected_saving || 0), 0);
  const avgSaving = list.length > 0 ? totalSaving / list.length : 0;

  res.render('recommendation', {
    recommendations: list,
    totalSaving,
    avgSaving,
    activePolicy: adminSettings.active_policy,
    enforcedSince: formatMonthDayYear(),
    formatDateShort,
    formatDateFull
  });
});

app.get(['/simulation', '/simulation.php'], (_req, res) => {
  res.locals.currentPage = 'simulation.php';
  res.render('simulation', { history: simulationHistory, settings: adminSettings });
});

app.get(['/environmental', '/environmental.php'], (_req, res) => {
  res.locals.currentPage = 'environmental.php';
  res.render('environmental');
});

app.get(['/reports', '/reports.php'], (req, res) => {
  res.locals.currentPage = 'reports.php';

  const rows = computers.map((pc, idx) => {
    const watt = wattForStatus(pc.status, pc.power_rating);
    const kwh = watt / 1000.0;
    const cost = kwh * adminSettings.electricity_rate;
    const co2 = kwh * adminSettings.emission_factor;
    return {
      index: idx + 1,
      name: `PC-${String(pc.computer_id).padStart(2, '0')}`,
      rawName: pc.computer_name,
      lab: pc.lab_number,
      status: pc.status,
      watt,
      kwh: kwh.toFixed(4),
      cost: cost.toFixed(2),
      co2: co2.toFixed(4)
    };
  });

  if (req.query.export === 'csv') {
    const dateStr = new Date().toISOString().slice(0, 10);
    const header = ['Computer', 'Lab', 'Status', 'Power (W)', 'Energy (kWh)', 'Cost (BDT)', 'CO2 (kg)'];
    const lines = [
      header.map(csvEscape).join(','),
      ...rows.map((r) =>
        [r.rawName, r.lab, r.status.toUpperCase(), r.watt, r.kwh, r.cost, r.co2].map(csvEscape).join(',')
      )
    ];
    res.setHeader('Content-Type', 'text/csv; charset=utf-8');
    res.setHeader('Content-Disposition', `attachment; filename="GreenLab_Energy_Report_${dateStr}.csv"`);
    return res.send(lines.join('\r\n'));
  }

  res.render('reports', {
    rows: rows.slice(0, 15),
    totalCount: rows.length,
    generatedAt: formatAuditDate()
  });
});

app.get(['/settings', '/settings.php'], (_req, res) => {
  res.locals.currentPage = 'settings.php';
  res.render('settings', { msg: '', settings: adminSettings });
});

app.post(['/settings', '/settings.php'], requireCsrf, (req, res) => {
  res.locals.currentPage = 'settings.php';
  if (req.currentUser?.role !== 'admin') {
    return res.status(403).render('settings', {
      msg: '',
      error: 'Admin privilege required. Log in as Admin to modify settings.',
      settings: adminSettings
    });
  }

  const rate = Number.parseFloat(req.body?.electricity_rate);
  const ef = Number.parseFloat(req.body?.emission_factor);
  const sleep = Number.parseInt(req.body?.sleep_timeout, 10);
  const shutdown = Number.parseInt(req.body?.shutdown_timeout, 10);
  const policy = String(req.body?.active_policy ?? '').trim();

  if (Number.isFinite(rate) && rate >= 0 && rate <= 500) adminSettings.electricity_rate = rate;
  if (Number.isFinite(ef) && ef >= 0 && ef <= 10) adminSettings.emission_factor = ef;
  if (Number.isFinite(sleep) && sleep >= 1 && sleep <= 1440) adminSettings.sleep_timeout = sleep;
  if (Number.isFinite(shutdown) && shutdown >= 1 && shutdown <= 1440) adminSettings.shutdown_timeout = shutdown;
  if (ALLOWED_POLICIES.has(policy)) adminSettings.active_policy = policy;

  recordAuditEvent({
    userId: req.currentUser.id,
    email: req.currentUser.email,
    action: 'Updated system power settings',
    status: 'success',
    ip: getClientIp(req)
  });

  return res.render('settings', {
    msg: 'Settings saved locally (In-Memory Demo Mode).',
    settings: adminSettings
  });
});

// ── API Endpoints (both clean URLs and .php aliases) ─────────────────────────

app.get(['/api/fetch_dashboard', '/api/fetch_dashboard.php'], (_req, res) => {
  const counts = { active: 0, idle: 0, sleep: 0, shutdown: 0 };
  for (const pc of computers) {
    counts[pc.status] = (counts[pc.status] || 0) + 1;
  }

  res.json({
    status: 'success',
    computers_count: computers.length,
    electricity_rate: adminSettings.electricity_rate,
    emission_factor: adminSettings.emission_factor,
    active_policy: adminSettings.active_policy,
    summary: {
      current_kwh: 50.7,
      current_cost_bdt: Number((50.7 * adminSettings.electricity_rate).toFixed(2)),
      current_co2_kg: Number((50.7 * adminSettings.emission_factor).toFixed(2)),
      savings_percent: 19.91,
      active_pcs: counts.active,
      idle_pcs: counts.idle,
      sleep_pcs: counts.sleep,
      shutdown_pcs: counts.shutdown
    }
  });
});

app.get(['/api/analytics_bridge', '/api/analytics_bridge.php'], (_req, res) => {
  res.json(loadAnalyticsPayload());
});

app.get(['/api/recommendation', '/api/recommendation.php'], (_req, res) => {
  const data = [...recommendations].sort((a, b) => b.id - a.id);
  res.json({ status: 'success', data });
});

app.post(['/api/save_data', '/api/save_data.php'], (req, res) => {
  if (!verifyCsrfRequest(req)) {
    return res.status(403).json({ status: 'error', message: 'Request origin verification failed' });
  }

  const payload = req.body;
  if (!payload || !Array.isArray(payload.computers) || payload.computers.length > 100) {
    return res.status(400).json({ status: 'error', message: 'Invalid JSON input' });
  }

  const nowDate = new Date();
  const logDate = nowDate.toISOString().slice(0, 10);
  const logTime = nowDate.toISOString().slice(11, 19);

  let savedCount = 0;
  for (const pc of payload.computers) {
    const pcId = Number.parseInt(pc?.id, 10);
    if (!Number.isFinite(pcId) || pcId < 1 || pcId > 50) continue;

    const status = ALLOWED_PC_STATES.has(pc?.status) ? pc.status : 'shutdown';
    const rawRating = Number(pc?.power_rating);
    const powerRating = Number.isFinite(rawRating) && rawRating >= 0 && rawRating <= 1000 ? rawRating : 180;
    const watt = wattForStatus(status, powerRating);
    const kwh = watt / 1000.0;
    const cost = kwh * adminSettings.electricity_rate;
    const co2 = kwh * adminSettings.emission_factor;

    energyLogs.push({
      id: energyLogs.length + 1,
      computer_id: pcId,
      state: status,
      power: watt,
      energy: kwh,
      cost,
      co2,
      log_date: logDate,
      log_time: logTime,
      created_at: nowDate.toISOString()
    });
    if (energyLogs.length > 5000) {
      energyLogs.splice(0, energyLogs.length - 5000);
    }

    const target = computers.find((c) => c.computer_id === pcId);
    if (target) {
      target.status = status;
      target.last_updated = nowDate.toISOString();
    }
    savedCount++;
  }

  return res.json({ status: 'success', message: 'Logged successfully (In-Memory Demo Mode)', count: savedCount });
});

// 404 fallback
app.use((_req, res) => {
  res.status(404).render('index');
});

app.listen(PORT, HOST, () => {
  console.log(`GreenLab server listening on http://${HOST}:${PORT}`);
});
