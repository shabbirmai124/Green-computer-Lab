import crypto from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import express from 'express';
import session from 'express-session';
import bcrypt from 'bcryptjs';
import {
  users,
  computers,
  energyLogs,
  recommendations,
  adminSettings,
  simulationHistory,
  loadAnalyticsPayload,
  demoPasswordLoginEnabled
} from './data/store.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = Number(process.env.PORT) || 3000;
const HOST = '0.0.0.0';

// View engine setup
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

// Middleware
app.set('trust proxy', 1);
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

app.use(
  session({
    name: 'greenlab.sid',
    secret: process.env.SESSION_SECRET || crypto.randomBytes(32).toString('hex'),
    resave: false,
    saveUninitialized: false,
    cookie: {
      httpOnly: true,
      sameSite: 'lax',
      maxAge: 24 * 60 * 60 * 1000
    }
  })
);

// Populate guest user & template helpers (mirrors includes/auth.php)
app.use((req, res, next) => {
  if (!req.session.user) {
    req.session.user = {
      id: 0,
      name: 'Guest',
      email: '',
      role: 'guest'
    };
  }
  const user = req.session.user;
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

// ── Page Routes (both clean URLs and original .php paths supported) ──────────

app.get(['/', '/index.php'], (_req, res) => {
  res.locals.currentPage = 'index.php';
  res.render('index');
});

app.get(['/login', '/login.php'], (_req, res) => {
  res.locals.currentPage = 'login.php';
  res.render('login', {
    message: '',
    demoPasswordLoginEnabled,
    demoUsers: users.map((u) => ({ name: u.name, email: u.email, role: u.role }))
  });
});

app.post(['/login/demo', '/login/demo.php'], (req, res) => {
  const requestedRole = String(req.body?.role ?? '').trim();
  const user = users.find((u) => u.role === requestedRole);
  if (!user) {
    return res.redirect('/login.php');
  }
  req.session.user = {
    id: user.id,
    name: user.name,
    email: user.email,
    role: user.role
  };
  return res.redirect('/dashboard.php');
});

app.post(['/login', '/login.php'], (req, res) => {
  res.locals.currentPage = 'login.php';

  if (!demoPasswordLoginEnabled) {
    return res.render('login', {
      message: 'Password login is disabled in sandbox mode (no hardcoded passwords). Use the Demo Role buttons below.',
      demoPasswordLoginEnabled,
      demoUsers: users.map((u) => ({ name: u.name, email: u.email, role: u.role }))
    });
  }

  const email = String(req.body?.email ?? '').trim().toLowerCase();
  const password = String(req.body?.password ?? '').trim();

  const user = users.find((u) => u.email.toLowerCase() === email);
  if (user && user.passwordHash && bcrypt.compareSync(password, user.passwordHash)) {
    req.session.user = {
      id: user.id,
      name: user.name,
      email: user.email,
      role: user.role
    };
    return res.redirect('/dashboard.php');
  }

  return res.render('login', {
    message: 'Invalid email or password!',
    demoPasswordLoginEnabled,
    demoUsers: users.map((u) => ({ name: u.name, email: u.email, role: u.role }))
  });
});

app.get(['/logout', '/logout.php'], (req, res) => {
  req.session.destroy(() => {
    res.clearCookie('greenlab.sid');
    res.redirect('/login.php');
  });
});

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

app.post(['/settings', '/settings.php'], (req, res) => {
  res.locals.currentPage = 'settings.php';
  if (req.session.user?.role !== 'admin') {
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

  if (Number.isFinite(rate) && rate >= 0) adminSettings.electricity_rate = rate;
  if (Number.isFinite(ef) && ef >= 0) adminSettings.emission_factor = ef;
  if (Number.isFinite(sleep) && sleep >= 1) adminSettings.sleep_timeout = sleep;
  if (Number.isFinite(shutdown) && shutdown >= 1) adminSettings.shutdown_timeout = shutdown;
  if (policy) adminSettings.active_policy = policy;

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
  const payload = req.body;
  if (!payload || !Array.isArray(payload.computers)) {
    return res.status(400).json({ status: 'error', message: 'Invalid JSON input' });
  }

  const nowDate = new Date();
  const logDate = nowDate.toISOString().slice(0, 10);
  const logTime = nowDate.toISOString().slice(11, 19);

  for (const pc of payload.computers) {
    const status = pc.status || 'shutdown';
    const watt = wattForStatus(status, Number(pc.power_rating) || 180);
    const kwh = watt / 1000.0;
    const cost = kwh * adminSettings.electricity_rate;
    const co2 = kwh * adminSettings.emission_factor;

    energyLogs.push({
      id: energyLogs.length + 1,
      computer_id: pc.id,
      state: status,
      power: watt,
      energy: kwh,
      cost,
      co2,
      log_date: logDate,
      log_time: logTime,
      created_at: nowDate.toISOString()
    });

    const target = computers.find((c) => c.computer_id === Number(pc.id));
    if (target) {
      target.status = status;
      target.last_updated = nowDate.toISOString();
    }
  }

  return res.json({ status: 'success', message: 'Logged successfully (In-Memory Demo Mode)', count: payload.computers.length });
});

// 404 fallback
app.use((_req, res) => {
  res.status(404).render('index');
});

app.listen(PORT, HOST, () => {
  console.log(`GreenLab server listening on http://${HOST}:${PORT}`);
});
