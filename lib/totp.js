import crypto from 'node:crypto';

const BASE32_ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';

/**
 * Encode a Buffer into an unpadded uppercase Base32 string (RFC 4648).
 */
export function base32Encode(buffer) {
  let bits = 0;
  let value = 0;
  let output = '';

  for (let i = 0; i < buffer.length; i++) {
    value = (value << 8) | buffer[i];
    bits += 8;

    while (bits >= 5) {
      output += BASE32_ALPHABET[(value >>> (bits - 5)) & 31];
      bits -= 5;
    }
  }

  if (bits > 0) {
    output += BASE32_ALPHABET[(value << (5 - bits)) & 31];
  }

  return output;
}

/**
 * Decode a Base32 string into a Buffer (RFC 4648). Ignores spaces and hyphens.
 */
export function base32Decode(input) {
  const cleaned = String(input || '')
    .toUpperCase()
    .replace(/[\s=-]+/g, '');

  let bits = 0;
  let value = 0;
  const bytes = [];

  for (let i = 0; i < cleaned.length; i++) {
    const idx = BASE32_ALPHABET.indexOf(cleaned[i]);
    if (idx === -1) {
      throw new Error('Invalid Base32 character in TOTP secret');
    }
    value = (value << 5) | idx;
    bits += 5;

    if (bits >= 8) {
      bytes.push((value >>> (bits - 8)) & 0xff);
      bits -= 8;
    }
  }

  return Buffer.from(bytes);
}

/**
 * Generate a fresh 160-bit Base32 TOTP secret (compatible with Google Authenticator, Authy, 1Password).
 */
export function generateTotpSecret() {
  return base32Encode(crypto.randomBytes(20));
}

/**
 * Format a Base32 secret in readable 4-character groups.
 */
export function formatSecretGrouped(secret) {
  return String(secret || '')
    .replace(/\s+/g, '')
    .replace(/(.{4})/g, '$1 ')
    .trim();
}

/**
 * Generate an otpauth:// URI for authenticator apps.
 */
export function buildOtpAuthUri({ secret, email, issuer = 'GreenLab' }) {
  const safeIssuer = encodeURIComponent(issuer);
  const safeEmail = encodeURIComponent(String(email || 'user@greenlab.example'));
  const safeSecret = encodeURIComponent(String(secret || '').replace(/\s+/g, ''));
  return `otpauth://totp/${safeIssuer}:${safeEmail}?secret=${safeSecret}&issuer=${safeIssuer}&algorithm=SHA1&digits=6&period=30`;
}

/**
 * Compute a 6-digit RFC 6238 TOTP code for the given counter step.
 */
export function computeTotpAtCounter(secret, counter, digits = 6) {
  const key = base32Decode(secret);
  const counterBuf = Buffer.alloc(8);
  let value = BigInt(counter);
  for (let i = 7; i >= 0; i--) {
    counterBuf[i] = Number(value & 0xffn);
    value >>= 8n;
  }

  const hmac = crypto.createHmac('sha1', key).update(counterBuf).digest();
  const offset = hmac[hmac.length - 1] & 0x0f;
  const binary =
    ((hmac[offset] & 0x7f) << 24) |
    ((hmac[offset + 1] & 0xff) << 16) |
    ((hmac[offset + 2] & 0xff) << 8) |
    (hmac[offset + 3] & 0xff);

  const otp = binary % Math.pow(10, digits);
  return String(otp).padStart(digits, '0');
}

/**
 * Verify a 6-digit TOTP code with constant-time comparison and configurable ±window step drift.
 */
export function verifyTotpCode(secret, token, { window = 1, stepSeconds = 30, digits = 6 } = {}) {
  const normalized = String(token || '').replace(/\s+/g, '');
  if (!/^\d{6}$/.test(normalized) || !secret) {
    return { valid: false, counter: null };
  }

  const currentCounter = Math.floor(Date.now() / 1000 / stepSeconds);
  const providedBuf = Buffer.from(normalized, 'utf8');

  for (let offset = -window; offset <= window; offset++) {
    const candidateCounter = currentCounter + offset;
    if (candidateCounter < 0) continue;
    const expected = computeTotpAtCounter(secret, candidateCounter, digits);
    const expectedBuf = Buffer.from(expected, 'utf8');
    if (providedBuf.length === expectedBuf.length && crypto.timingSafeEqual(providedBuf, expectedBuf)) {
      return { valid: true, counter: candidateCounter };
    }
  }

  return { valid: false, counter: null };
}

/**
 * Generate single-use backup recovery codes (e.g. "AB12-CD34").
 */
export function generateRecoveryCodes(count = 6) {
  const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  const codes = [];
  for (let i = 0; i < count; i++) {
    let raw = '';
    const bytes = crypto.randomBytes(8);
    for (let j = 0; j < 8; j++) {
      raw += chars[bytes[j] % chars.length];
    }
    codes.push(`${raw.slice(0, 4)}-${raw.slice(4, 8)}`);
  }
  return codes;
}

/**
 * Normalize recovery code input for consistent matching.
 */
export function normalizeRecoveryCode(code) {
  return String(code || '')
    .toUpperCase()
    .replace(/[^A-Z0-9]/g, '');
}
