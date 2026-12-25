// Small security helpers shared by the server and dashboard tests.

const DEFAULT_PASSWORDS = new Set(["", "change-me", "changeme", "password", "admin"]);

// True when the admin password is missing or a well-known default.
export function isDefaultPassword(pw) {
  return DEFAULT_PASSWORDS.has(String(pw ?? "").trim().toLowerCase());
}

function isLocalHostname(host) {
  const h = String(host || "").toLowerCase().replace(/^\[|\]$/g, "");
  return h === "localhost" || h.endsWith(".localhost") || h === "::1" || /^127\./.test(h);
}

// A server whose public address is this machine only (development).
export function isLocalPublicUrl(publicUrl) {
  try {
    return isLocalHostname(new URL(publicUrl).hostname);
  } catch {
    return false;
  }
}

// A request that really comes from this machine: loopback socket and no proxy in between.
// Proxy headers are rejected outright because a reverse proxy on the same machine would
// also connect over loopback while relaying remote visitors.
export function isLoopbackRequest(req) {
  const ip = String(req.socket?.remoteAddress || "").replace(/^::ffff:/, "");
  if (!(ip === "::1" || /^127\./.test(ip))) return false;
  const h = req.headers || {};
  return !(h["x-forwarded-for"] || h["x-real-ip"] || h.forwarded || h["cf-connecting-ip"]);
}

// With a default password, the dashboard only works from the machine the server runs on.
export function adminAllowed({ password, req }) {
  return !isDefaultPassword(password) || isLoopbackRequest(req);
}

// Startup check: a default password is only acceptable for a server that isn't public.
export function startupProblem({ password, publicUrl }) {
  if (isDefaultPassword(password) && !isLocalPublicUrl(publicUrl)) {
    return `ADMIN_PASSWORD is unset or a default ("change-me") but PUBLIC_URL is ${publicUrl}. Set a strong ADMIN_PASSWORD in .env before running this on a public address.`;
  }
  return null;
}

// Only plain web links are allowed into href attributes we render from crawled or stored data.
export function safeWebUrl(u) {
  try {
    const x = new URL(String(u || ""));
    return x.protocol === "https:" || x.protocol === "http:" ? x.toString() : "";
  } catch {
    return "";
  }
}
