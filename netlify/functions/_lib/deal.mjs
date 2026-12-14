// New-member deal code (Bekir, Dec 14, 2026): the deal only works with the account's own code from the email.
// The code is tied to one account (HMAC of the user id), so a shared code fails for anyone else.
import { createHmac } from "node:crypto";
// Falls back to the Stripe webhook secret (server-only, always set in prod) when RATE_LIMIT_SALT is missing.
const secret = () => process.env.RATE_LIMIT_SALT || process.env.STRIPESECRETWEBHOOKMNA || "";
export const dealCode = uid => "NEW" + createHmac("sha256", secret() + "|deal").update(String(uid)).digest("hex").slice(0, 6).toUpperCase();
export const codeOk = (uid, code) => !!secret() && typeof code === "string" && code.trim().toUpperCase() === dealCode(uid);
