// Twilio helpers: send a text, check webhook signatures, build TwiML. No SDK needed.
import crypto from "node:crypto";

export function makeSender({ accountSid, authToken, from, fetchImpl = fetch }) {
  return async function sendSms(to, body) {
    if (!accountSid || !authToken) {
      console.log(`[dry-run sms] to=${to} body=${body}`);
      return { dryRun: true };
    }
    const url = `https://api.twilio.com/2010-04-01/Accounts/${accountSid}/Messages.json`;
    const res = await fetchImpl(url, {
      method: "POST",
      headers: {
        Authorization: "Basic " + Buffer.from(`${accountSid}:${authToken}`).toString("base64"),
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: new URLSearchParams({ To: to, From: from, Body: body }),
    });
    if (!res.ok) throw new Error(`Twilio send failed: ${res.status} ${await res.text()}`);
    return res.json();
  };
}

// https://www.twilio.com/docs/usage/security#validating-requests
export function validSignature(authToken, url, params, signature) {
  const data = url + Object.keys(params).sort().map((k) => k + params[k]).join("");
  const expected = crypto.createHmac("sha1", authToken).update(data).digest("base64");
  const a = Buffer.from(expected);
  const b = Buffer.from(signature || "");
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

const esc = (s) => String(s).replace(/[<>&"']/g, (c) => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;", "'": "&apos;" })[c]);

export const twiml = {
  empty: () => '<?xml version="1.0" encoding="UTF-8"?><Response/>',
  message: (text) => `<?xml version="1.0" encoding="UTF-8"?><Response><Message>${esc(text)}</Message></Response>`,
  dial: (number, seconds, action) =>
    `<?xml version="1.0" encoding="UTF-8"?><Response><Dial timeout="${seconds}" action="${esc(action)}">${esc(number)}</Dial></Response>`,
  sayHangup: (text) => `<?xml version="1.0" encoding="UTF-8"?><Response><Say>${esc(text)}</Say><Hangup/></Response>`,
  hangup: () => '<?xml version="1.0" encoding="UTF-8"?><Response><Hangup/></Response>',
};
