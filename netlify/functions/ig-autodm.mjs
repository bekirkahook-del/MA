// Instagram comment -> auto DM ("comment DCF and I'll send it").
// Meta webhook for the M&A Prep IG professional account. When a comment's text is one of the
// keywords in data/autodm.json, we send that commenter ONE private reply (Instagram's Private
// Replies API: one DM per comment, within 7 days) with the matching mnaprep.com link.
//
// Env vars (set in Netlify, never in code):
//   IG_VERIFY_TOKEN  any random string; paste the same one in the Meta app webhook settings
//   IG_APP_SECRET    Meta app secret, used to check the X-Hub-Signature-256 header
//   IG_ACCESS_TOKEN  long-lived Instagram user token with instagram_business_manage_messages
//                    + instagram_business_manage_comments
//   IG_USER_ID       the IG professional account id (the token's "me" id)
// Until all four exist the function answers 200 and does nothing.
import crypto from "node:crypto";
import cfg from "../../data/autodm.json" with { type: "json" };

const API = "https://graph.instagram.com/v21.0";
const KEYS = Object.fromEntries(Object.entries(cfg.keywords).map(([k, v]) => [k.toUpperCase(), v]));

const ok = (body = "ok") => new Response(body, { status: 200, headers: { "content-type": "text/plain" } });

function sigOk(raw, header, secret) {
  if (!header || !header.startsWith("sha256=")) return false;
  const want = crypto.createHmac("sha256", secret).update(raw).digest("hex");
  const got = header.slice(7);
  return got.length === want.length && crypto.timingSafeEqual(Buffer.from(got), Buffer.from(want));
}

// "dcf", "DCF!", "  Dcf 🙏" -> "DCF". Only a comment that is just the keyword counts,
// so normal comments that happen to contain the word don't trigger a DM.
export function matchKeyword(text) {
  const w = String(text || "").toUpperCase().replace(/[^A-Z&]/g, " ").trim().split(/\s+/);
  if (w.length !== 1) return null;
  return KEYS[w[0]] ? w[0] : null;
}

async function privateReply(commentId, item, token, userId) {
  const r = await fetch(`${API}/${userId}/messages`, {
    method: "POST",
    headers: { "content-type": "application/json", authorization: `Bearer ${token}` },
    body: JSON.stringify({ recipient: { comment_id: commentId }, message: { text: `${item.text}\n${item.url}` } }),
  });
  if (!r.ok) console.log("ig-autodm send failed", r.status, (await r.text()).slice(0, 300));
  return r.ok;
}

export default async (req) => {
  const env = process.env;
  const url = new URL(req.url);

  if (req.method === "GET") {
    // Meta's one-time webhook check.
    if (url.searchParams.get("hub.mode") === "subscribe" && env.IG_VERIFY_TOKEN &&
        url.searchParams.get("hub.verify_token") === env.IG_VERIFY_TOKEN) {
      return ok(url.searchParams.get("hub.challenge") || "");
    }
    return new Response("forbidden", { status: 403 });
  }
  if (req.method !== "POST") return new Response("method", { status: 405 });

  const { IG_APP_SECRET: secret, IG_ACCESS_TOKEN: token, IG_USER_ID: userId } = env;
  if (!secret || !token || !userId) return ok("not configured");

  const raw = await req.text();
  if (!sigOk(raw, req.headers.get("x-hub-signature-256"), secret)) return new Response("bad sig", { status: 401 });

  let body;
  try { body = JSON.parse(raw); } catch { return ok(); }

  const jobs = [];
  for (const entry of body.entry || []) {
    for (const ch of entry.changes || []) {
      if (ch.field !== "comments" || !ch.value) continue;
      const v = ch.value;
      if (v.from?.id === userId) continue; // our own replies
      if (v.parent_id) continue;           // replies to comments, not top-level
      const key = matchKeyword(v.text);
      if (key && v.id) jobs.push(privateReply(v.id, KEYS[key], token, userId));
    }
  }
  await Promise.allSettled(jobs);
  return ok();
};

export const config = { path: "/api/ig-autodm" };
