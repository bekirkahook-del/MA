// Checks the pre-send checker against the kinds of emails that were actually blocked.
// Sends nothing; does DNS lookups for the recipient domains.
// Run: node test/deliverability-check.mjs
import { checkDraft, unwrapLinks, similarity } from "../src/deliverability.js";

let failed = 0;
const ids = (r, level) => r.checks.filter((c) => c.level === level).map((c) => c.id);
function expect(name, cond, detail = "") {
  console.log(`${cond ? "PASS" : "FAIL"}  ${name}${cond ? "" : `  ${detail}`}`);
  if (!cond) failed++;
}

const GOOD_BODY = `Hi Maria,

I noticed your booking page on smiledental.com only works on desktop, and your cleaning prices aren't listed anywhere.

So I rebuilt the site with both fixed. It's yours to keep:
https://preview.webassociates.co/preview/pr_abc123

It also has an optional AI assistant that answers patients at night, from $149/mo.

Want me to put it live for you?

Bekir
Web Associates
80 W 11th Ave, Columbus, OH 43210
Not interested? Reply "no" and I won't email again.`;

// 1. The blocked DueBack email: Google redirect links, numbers in subject.
const dueback = `Hi Kait,

I'm Bekir, I run DueBack. Here's what your Monday screen would look like: https://www.google.com/url?q=https://cdn.shopify.com/s/files/1/0725/0906/3302/files/dueback-ig-3.png?v%3D1797292855&source=gmail&ust=1797466417285000&sa=E

Bekir
DueBack · https://www.google.com/url?q=http://trydueback.com&source=gmail&ust=1797466417285000&sa=E
80 W 11th Ave, Columbus, OH 43210
Not interested? Reply "no" and I won't email again.`;
let r = await checkDraft({ to: "thenatural.ohio@gmail.com", subject: "The Natural: about 525 clients overdue?", body: dueback }, { sender: "Bekir" });
expect("google redirect links are blocked", ids(r, "block").includes("link-redirect"), JSON.stringify(r.checks));
expect("numbers in subject warned", ids(r, "warn").includes("subject-numbers"));
expect("verdict is block", r.verdict === "block");
const fixed = unwrapLinks(dueback);
expect("unwrap restores real links", fixed.includes("http://trydueback.com") && fixed.includes("https://cdn.shopify.com/s/files/1/0725/0906/3302/files/dueback-ig-3.png?v=1797292855") && !fixed.includes("google.com/url"), fixed);

// 2. Nonexistent domain (fmacalpoly.com bounced "domain couldn't be found").
r = await checkDraft({ to: "president@fmacalpoly.com", subject: "a recruiting guide for your members", body: GOOD_BODY }, {});
expect("dead domain is blocked", ids(r, "block").includes("to-no-domain"), JSON.stringify(r.checks.slice(0, 3)));

// 3. School address warned.
r = await checkDraft({ to: "eermolov@villanova.edu", subject: "quick idea for your club", body: GOOD_BODY }, {});
expect("school address warned", ids(r, "warn").includes("to-school"));

// 4. Localhost preview link blocked.
r = await checkDraft({ to: "hello@gmail.com", subject: "a new website for you", body: GOOD_BODY.replace("https://preview.webassociates.co", "http://localhost:8787") }, { publicUrl: "http://localhost:8787" });
expect("localhost link blocked", ids(r, "block").includes("link-local"));

// 5. A clean draft passes with no blocks.
r = await checkDraft({ to: "someone@gmail.com", subject: "a new website for smile dental", body: GOOD_BODY }, { sender: "Bekir" });
expect("clean draft has no blocks", r.verdict !== "block", JSON.stringify(r.checks.filter((c) => c.level !== "ok")));
expect("clean draft has no warnings", r.verdict === "ok", JSON.stringify(r.checks.filter((c) => c.level !== "ok")));

// 6. Burst + daily limit.
const now = Date.now();
const burst = Array.from({ length: 30 }, (_, i) => now - i * 2000);
r = await checkDraft({ to: "someone@gmail.com", subject: "a new website for smile dental", body: GOOD_BODY }, { sentTimes: burst, now });
expect("daily limit blocks", ids(r, "block").includes("volume-day"));
expect("burst warned", ids(r, "warn").includes("volume-burst"));

// 7. Near-identical copies warned.
const twin = GOOD_BODY.replace("Maria", "Jen");
r = await checkDraft({ to: "someone@gmail.com", subject: "a new website", body: GOOD_BODY }, { otherBodies: [twin, twin.replace("Jen", "Sam")] });
expect("duplicate bodies warned", ids(r, "warn").includes("body-duplicate"));
expect("similarity of near copies is high", similarity(GOOD_BODY, twin) > 0.8);

// 8. Missing footer, placeholder, no-reply.
r = await checkDraft({ to: "noreply@gmail.com", subject: "hello", body: "Hi [Your Name], see https://example.com" }, {});
expect("placeholder blocked", ids(r, "block").includes("body-placeholder"));
expect("no-reply blocked", ids(r, "block").includes("to-noreply"));
expect("missing opt-out warned", ids(r, "warn").includes("body-optout"));
expect("missing address warned", ids(r, "warn").includes("body-address"));

console.log(failed ? `\n${failed} failed` : "\nAll passed");
process.exit(failed ? 1 : 0);
