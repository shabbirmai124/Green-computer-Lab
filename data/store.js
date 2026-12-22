import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import bcrypt from 'bcryptjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');

// Demo credentials never use real domains or hardcoded passwords.
// Password login is only enabled if DEMO_PASSWORD is supplied via environment variable.
const configuredDemoPassword = process.env.DEMO_PASSWORD ? String(process.env.DEMO_PASSWORD) : '';
const demoPasswordHash = configuredDemoPassword ? bcrypt.hashSync(configuredDemoPassword, 10) : null;

export const demoPasswordLoginEnabled = Boolean(demoPasswordHash);
const adminClaimState = {
  claimed: false,
  claimedAt: null
};

export const users = [
  {
    id: 1,
    name: 'Demo Administrator',
    email: process.env.DEMO_ADMIN_EMAIL || 'admin@greenlab.example',
    passwordHash: demoPasswordHash,
    role: 'admin',
    isDemo: true,
    totpEnabled: false,
    totpSecret: null,
    lastTotpCounter: -1,
    recoveryCodeHashes: [],
    createdAt: new Date().toISOString(),
    lastLoginAt: null
  },
  {
    id: 2,
    name: 'Demo Lab Assistant',
    email: process.env.DEMO_ASSISTANT_EMAIL || 'assistant@greenlab.example',
    passwordHash: demoPasswordHash,
    role: 'lab_assistant',
    isDemo: true,
    totpEnabled: false,
    totpSecret: null,
    lastTotpCounter: -1,
    recoveryCodeHashes: [],
    createdAt: new Date().toISOString(),
    lastLoginAt: null
  },
  {
    id: 3,
    name: 'Demo Student Observer',
    email: process.env.DEMO_STUDENT_EMAIL || 'student@greenlab.example',
    passwordHash: demoPasswordHash,
    role: 'student',
    isDemo: true,
    totpEnabled: false,
    totpSecret: null,
    lastTotpCounter: -1,
    recoveryCodeHashes: [],
    createdAt: new Date().toISOString(),
    lastLoginAt: null
  }
];

export const authAuditLogs = [];

export function recordAuditEvent({ userId = 0, email = '', action, status = 'info', ip = 'local' }) {
  authAuditLogs.unshift({
    id: authAuditLogs.length + 1,
    userId,
    email: String(email || ''),
    action: String(action || ''),
    status,
    ip: String(ip || 'local'),
    timestamp: new Date().toISOString()
  });
  if (authAuditLogs.length > 60) {
    authAuditLogs.length = 60;
  }
}

export function isFirstRunAdminSetupAvailable() {
  if (demoPasswordLoginEnabled) return false;
  if (adminClaimState.claimed) return false;
  const adminUser = users.find((u) => u.role === 'admin');
  return Boolean(adminUser && !adminUser.passwordHash);
}

export function claimAdminPassword(plainPassword) {
  if (!isFirstRunAdminSetupAvailable()) {
    return null;
  }
  const adminUser = users.find((u) => u.role === 'admin');
  if (!adminUser) return null;
  adminUser.passwordHash = bcrypt.hashSync(String(plainPassword), 10);
  adminClaimState.claimed = true;
  adminClaimState.claimedAt = new Date().toISOString();
  return adminUser;
}

export function isPasswordLoginAvailable() {
  return demoPasswordLoginEnabled || users.some((u) => Boolean(u.passwordHash));
}

export function findUserByEmail(email) {
  const normalized = String(email || '').trim().toLowerCase();
  return users.find((u) => u.email.toLowerCase() === normalized) || null;
}

export function findUserById(id) {
  const num = Number(id);
  return users.find((u) => u.id === num) || null;
}

export function createStudentAccount({ name, email, password }) {
  const normalizedEmail = String(email || '').trim().toLowerCase();
  if (findUserByEmail(normalizedEmail)) {
    return { error: 'An account with this email already exists.' };
  }
  const maxId = users.reduce((max, u) => Math.max(max, u.id), 0);
  const newUser = {
    id: maxId + 1,
    name: String(name || '').trim().slice(0, 60),
    email: normalizedEmail,
    passwordHash: bcrypt.hashSync(String(password), 10),
    role: 'student',
    isDemo: false,
    totpEnabled: false,
    totpSecret: null,
    lastTotpCounter: -1,
    recoveryCodeHashes: [],
    createdAt: new Date().toISOString(),
    lastLoginAt: new Date().toISOString()
  };
  users.push(newUser);
  return { user: newUser };
}

export function verifyUserPassword(user, plainPassword) {
  if (!user || !user.passwordHash) return false;
  return bcrypt.compareSync(String(plainPassword || ''), user.passwordHash);
}

export function sanitizeSessionUser(user) {
  return {
    id: user.id,
    name: user.name,
    email: user.email,
    role: user.role,
    isDemo: Boolean(user.isDemo),
    totpEnabled: Boolean(user.totpEnabled),
    hasPassword: Boolean(user.passwordHash),
    lastLoginAt: user.lastLoginAt || null
  };
}

function seedComputers() {
  const list = [];
  for (let i = 1; i <= 50; i++) {
    let lab = 'Lab C';
    if (i <= 20) lab = 'Lab A';
    else if (i <= 35) lab = 'Lab B';

    let status = 'shutdown';
    if (i % 4 === 1) status = 'active';
    else if (i % 4 === 2) status = 'idle';
    else if (i % 4 === 3) status = 'sleep';

    list.push({
      computer_id: i,
      computer_name: `PC-${i}`,
      lab_number: lab,
      power_rating: 180,
      status,
      location: `${lab} Row ${Math.ceil(i / 5)}`,
      last_updated: new Date().toISOString()
    });
  }
  return list;
}

export const computers = seedComputers();

export const energyLogs = [];

export const idleLogs = [];

export const recommendations = [
  {
    id: 1,
    computer_id: 5,
    computer_name: 'PC-5',
    recommendation: 'Enforce Sleep policy after 20 minutes of inactivity during off-peak hours.',
    expected_saving: 1450.0,
    generated_time: new Date().toISOString()
  },
  {
    id: 2,
    computer_id: 12,
    computer_name: 'PC-12',
    recommendation: 'Shutdown PC automatically at 09:00 PM on weekdays.',
    expected_saving: 2300.0,
    generated_time: new Date().toISOString()
  },
  {
    id: 3,
    computer_id: 28,
    computer_name: 'PC-28',
    recommendation: 'Enable Weekend Mode policy for Lab B to prevent overnight idling.',
    expected_saving: 4800.0,
    generated_time: new Date().toISOString()
  },
  {
    id: 4,
    computer_id: 42,
    computer_name: 'PC-42',
    recommendation: 'Upgrade power management BIOS settings to low-power ACPI sleep state.',
    expected_saving: 1100.0,
    generated_time: new Date().toISOString()
  }
];

const now = Date.now();
const dayMs = 24 * 60 * 60 * 1000;

export const simulationHistory = [
  { id: 1, simulation_date: new Date(now - 5 * dayMs).toISOString(), before_energy: 63.3, after_energy: 50.7, saving: 19.91, co2_before: 34.8, co2_after: 27.88 },
  { id: 2, simulation_date: new Date(now - 4 * dayMs).toISOString(), before_energy: 65.1, after_energy: 51.2, saving: 21.35, co2_before: 35.8, co2_after: 28.16 },
  { id: 3, simulation_date: new Date(now - 3 * dayMs).toISOString(), before_energy: 61.8, after_energy: 48.9, saving: 20.87, co2_before: 33.99, co2_after: 26.89 },
  { id: 4, simulation_date: new Date(now - 2 * dayMs).toISOString(), before_energy: 64.0, after_energy: 50.1, saving: 21.72, co2_before: 35.2, co2_after: 27.55 },
  { id: 5, simulation_date: new Date(now - 1 * dayMs).toISOString(), before_energy: 62.5, after_energy: 49.5, saving: 20.8, co2_before: 34.37, co2_after: 27.22 }
];

export const adminSettings = {
  id: 1,
  electricity_rate: 12.0,
  emission_factor: 0.55,
  sleep_timeout: 20,
  shutdown_timeout: 90,
  active_power_rating: 180,
  idle_power_rating: 95,
  sleep_power_rating: 10,
  shutdown_power_rating: 0,
  active_policy: 'Sleep After 20 Minutes'
};

export function loadAnalyticsPayload() {
  const defaultOptimization = {
    optimization_algorithm: 'Greedy Multi-Constraint Threshold Optimizer',
    constraints_applied: ['Non-disturbance of active students', 'Class schedule priority'],
    optimized_pc_count: 18,
    total_watts_saved_hourly: 2340,
    daily_kwh_savings: 23.4
  };

  try {
    const mlPath = path.join(ROOT_DIR, 'api', 'ml_output.json');
    if (fs.existsSync(mlPath)) {
      const parsed = JSON.parse(fs.readFileSync(mlPath, 'utf-8'));
      return {
        status: 'success',
        engine: parsed.engine || 'GreenLab Python ML Engine v2.0',
        analytics: parsed.analytics,
        prediction: parsed.prediction,
        summary_30d: parsed.summary_30d,
        optimization: parsed.optimization || defaultOptimization
      };
    }
  } catch (err) {
    console.warn('Could not read api/ml_output.json, using fallback analytics:', err.message);
  }

  return {
    status: 'success',
    engine: 'GreenLab Node.js Fallback Engine (Python Compatible)',
    analytics: {
      mean_energy_kwh: 54.34,
      median_energy_kwh: 61.8,
      max_energy_kwh: 65.1,
      min_energy_kwh: 28.5,
      variance_energy: 242.15,
      std_dev_energy: 15.56,
      waste_patterns: [
        { pattern: 'Overnight Idle Consumption', detected_time: '10:00 PM - 07:00 AM', waste_kwh: 13.93, severity: 'High' },
        { pattern: 'Weekend Lab Inactivity Waste', detected_time: 'Saturday - Sunday', waste_kwh: 11.4, severity: 'Medium' }
      ]
    },
    prediction: {
      model_used: 'Random Forest Regressor / Trend Predictor',
      predicted_tomorrow_energy_before_kwh: 63.3,
      predicted_tomorrow_energy_after_kwh: 50.7,
      predicted_tomorrow_cost_before_bdt: 759.6,
      predicted_tomorrow_cost_after_bdt: 608.4,
      predicted_tomorrow_co2_before_kg: 34.815,
      predicted_tomorrow_co2_after_kg: 27.885,
      expected_savings_percent: 19.91,
      expected_cost_savings_bdt: 151.2
    },
    optimization: defaultOptimization
  };
}
