// Pure security helpers (no network, no secrets) so they can be unit-tested. See tests/security.test.mjs.
// Webhook signature checks, constant-time compare and input cleaning live in the shared package
// (github.com/bekirkahook-del/shared) so MA and DueBack run the same tested code. Re-exported here so
// existing imports keep working.
export { verifyStripeSignature, safeEqual, cleanText, isEmail } from "@bekirkahook/shared";

export const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

// A Supabase user whose email address has been confirmed (or an OAuth identity, which arrives confirmed).
export const isConfirmed = (u) => !!(u && (u.email_confirmed_at || u.confirmed_at));

// Best-effort client IP behind Netlify's proxy.
export function clientIp(req, context) {
  const h = (n) => (req.headers.get(n) || "").trim();
  return (context && context.ip) || h("x-nf-client-connection-ip") || h("x-forwarded-for").split(",")[0].trim() || "unknown";
}

// Per-instance best-effort limiter for very hot endpoints (page-view counter). Not shared across instances,
// but it caps what one client can push through a warm function without spending a database call.
const mem = new Map();
export function memLimit(key, max, windowMs, now = Date.now()) {
  const e = mem.get(key);
  if (!e || now - e.t > windowMs) {
    if (mem.size > 5000) for (const [k, v] of mem) if (now - v.t > windowMs) mem.delete(k);
    mem.set(key, { t: now, n: 1 }); return true;
  }
  return ++e.n <= max;
}
export const _memReset = () => mem.clear();
