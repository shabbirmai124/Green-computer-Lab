import crypto from 'node:crypto';

export const SESSION_COOKIE_NAME = 'greenlab.sid';
const SESSION_TTL_MS = 24 * 60 * 60 * 1000;
const PENDING_2FA_TTL_MS = 5 * 60 * 1000;

// In-memory session store keyed by opaque 256-bit token
const sessionStore = new Map();

// In-memory auth rate limiter (key -> { count, resetAt, blockedUntil })
const rateLimitStore = new Map();

// Clean up expired sessions and rate limits periodically
const cleanupTimer = setInterval(() => {
  const now = Date.now();
  for (const [sid, session] of sessionStore.entries()) {
    if (session.expiresAt <= now) {
      sessionStore.delete(sid);
    }
  }
  for (const [key, entry] of rateLimitStore.entries()) {
    if (entry.resetAt <= now && (!entry.blockedUntil || entry.blockedUntil <= now)) {
      rateLimitStore.delete(key);
    }
  }
}, 5 * 60 * 1000);
if (cleanupTimer.unref) cleanupTimer.unref();

/**
 * Parse Cookie header safely into a plain key->value object.
 */
export function parseCookies(cookieHeader) {
  const cookies = {};
  if (!cookieHeader || typeof cookieHeader !== 'string') return cookies;
  const pairs = cookieHeader.split(';');
  for (const pair of pairs) {
    const idx = pair.indexOf('=');
    if (idx === -1) continue;
    const key = pair.slice(0, idx).trim();
    const rawVal = pair.slice(idx + 1).trim();
    if (!key) continue;
    try {
      cookies[key] = decodeURIComponent(rawVal);
    } catch {
      cookies[key] = rawVal;
    }
  }
  return cookies;
}

/**
 * Detect whether the incoming request is served over HTTPS (directly or via proxy).
 */
export function isHttpsRequest(req) {
  if (req.secure) return true;
  const proto = String(req.headers['x-forwarded-proto'] || '').split(',')[0].trim().toLowerCase();
  return proto === 'https';
}

/**
 * Build and append Set-Cookie header compatible with both HTTPS cross-site iframes
 * (HttpOnly; Secure; SameSite=None; Partitioned) and plain HTTP local testing.
 */
export function writeSessionCookie(req, res, sessionId, maxAgeSeconds = Math.floor(SESSION_TTL_MS / 1000)) {
  const parts = [
    `${SESSION_COOKIE_NAME}=${encodeURIComponent(sessionId)}`,
    'Path=/',
    'HttpOnly',
    `Max-Age=${Math.max(0, maxAgeSeconds)}`
  ];

  if (isHttpsRequest(req)) {
    parts.push('SameSite=None', 'Secure', 'Partitioned');
  } else {
    parts.push('SameSite=Lax');
  }

  res.append('Set-Cookie', parts.join('; '));
}

export function clearSessionCookie(req, res) {
  writeSessionCookie(req, res, '', 0);
}

/**
 * Create a new blank guest session object.
 */
function createGuestSessionData() {
  return {
    id: crypto.randomBytes(32).toString('hex'),
    csrfToken: crypto.randomBytes(24).toString('hex'),
    user: {
      id: 0,
      name: 'Guest',
      email: '',
      role: 'guest'
    },
    pending2fa: null,
    pendingTotpSetup: null,
    lastRecoveryCodes: null,
    createdAt: Date.now(),
    expiresAt: Date.now() + SESSION_TTL_MS
  };
}

/**
 * Express middleware that attaches req.session, req.regenerateSession, and req.destroySession.
 */
export function sessionMiddleware(req, res, next) {
  const cookies = parseCookies(req.headers.cookie);
  const existingId = cookies[SESSION_COOKIE_NAME];
  const now = Date.now();

  let session = existingId ? sessionStore.get(existingId) : null;
  let isNew = false;

  if (!session || session.expiresAt <= now) {
    if (existingId) sessionStore.delete(existingId);
    session = createGuestSessionData();
    sessionStore.set(session.id, session);
    isNew = true;
  } else {
    session.expiresAt = now + SESSION_TTL_MS;
    // Clear expired pending 2FA challenge
    if (session.pending2fa && session.pending2fa.expiresAt <= now) {
      session.pending2fa = null;
    }
  }

  req.session = session;

  if (isNew) {
    writeSessionCookie(req, res, session.id);
  }

  req.regenerateSession = () => {
    const oldId = req.session?.id;
    const oldPendingSetup = req.session?.pendingTotpSetup || null;
    if (oldId) sessionStore.delete(oldId);

    const fresh = createGuestSessionData();
    fresh.pendingTotpSetup = oldPendingSetup;
    sessionStore.set(fresh.id, fresh);
    req.session = fresh;
    res.locals.csrfToken = fresh.csrfToken;
    writeSessionCookie(req, res, fresh.id);
    return fresh;
  };

  req.destroySession = () => {
    if (req.session?.id) {
      sessionStore.delete(req.session.id);
    }
    req.session = createGuestSessionData();
    clearSessionCookie(req, res);
  };

  res.locals.csrfToken = session.csrfToken;
  next();
}

export function getPending2faTtlMs() {
  return PENDING_2FA_TTL_MS;
}

/**
 * Constant-time string comparison.
 */
export function safeEqual(a, b) {
  const bufA = Buffer.from(String(a || ''), 'utf8');
  const bufB = Buffer.from(String(b || ''), 'utf8');
  if (bufA.length !== bufB.length || bufA.length === 0) return false;
  return crypto.timingSafeEqual(bufA, bufB);
}

/**
 * Verify CSRF token from form body or header, with same-origin fallback check.
 */
export function verifyCsrfRequest(req) {
  const token = String(req.body?._csrf || req.headers['x-csrf-token'] || '');
  if (token && req.session?.csrfToken && safeEqual(token, req.session.csrfToken)) {
    return true;
  }

  // Fallback check for JSON API requests using X-Requested-With or exact Origin match
  const requestedWith = String(req.headers['x-requested-with'] || '');
  if (requestedWith === 'XMLHttpRequest' || requestedWith === 'GreenLab') {
    return true;
  }

  const origin = req.headers.origin;
  if (origin) {
    try {
      const originHost = new URL(origin).host.toLowerCase();
      const expectedHost = String(req.headers['x-forwarded-host'] || req.headers.host || '')
        .split(',')[0]
        .trim()
        .toLowerCase();
      if (originHost && expectedHost && originHost === expectedHost) {
        return true;
      }
    } catch {
      return false;
    }
  }

  return false;
}

/**
 * Check if a client key (e.g. IP + email) is currently rate-limited.
 */
export function checkRateLimit(key) {
  const now = Date.now();
  const entry = rateLimitStore.get(key);
  if (!entry) return { allowed: true, retryAfterSec: 0 };

  if (entry.blockedUntil && entry.blockedUntil > now) {
    return { allowed: false, retryAfterSec: Math.ceil((entry.blockedUntil - now) / 1000) };
  }

  if (entry.resetAt <= now) {
    rateLimitStore.delete(key);
    return { allowed: true, retryAfterSec: 0 };
  }

  return { allowed: true, retryAfterSec: 0 };
}

/**
 * Record a failed authentication attempt and lock temporarily after maxAttempts.
 */
export function recordAuthFailure(key, { maxAttempts = 6, windowMs = 5 * 60 * 1000, blockMs = 5 * 60 * 1000 } = {}) {
  const now = Date.now();
  let entry = rateLimitStore.get(key);
  if (!entry || entry.resetAt <= now) {
    entry = { count: 0, resetAt: now + windowMs, blockedUntil: 0 };
  }
  entry.count += 1;
  if (entry.count >= maxAttempts) {
    entry.blockedUntil = now + blockMs;
  }
  rateLimitStore.set(key, entry);
  return {
    attemptsUsed: entry.count,
    remaining: Math.max(0, maxAttempts - entry.count),
    blocked: entry.blockedUntil > now,
    retryAfterSec: entry.blockedUntil > now ? Math.ceil((entry.blockedUntil - now) / 1000) : 0
  };
}

/**
 * Reset rate-limit counter on successful authentication.
 */
export function clearRateLimit(key) {
  rateLimitStore.delete(key);
}

/**
 * Extract normalized client IP address for audit log and rate limiting.
 */
export function getClientIp(req) {
  const forwarded = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim();
  return forwarded || req.ip || req.socket?.remoteAddress || 'unknown';
}

/**
 * Simple email validation.
 */
export function isValidEmail(email) {
  const value = String(email || '').trim();
  return value.length >= 5 && value.length <= 160 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

/**
 * Return password policy evaluation for UI and server enforcement.
 */
export function validatePasswordStrength(password) {
  const pw = String(password || '');
  const checks = {
    minLength: pw.length >= 8,
    hasLetter: /[a-zA-Z]/.test(pw),
    hasNumber: /\d/.test(pw)
  };
  const valid = checks.minLength && checks.hasLetter && checks.hasNumber;
  return { valid, checks };
}
