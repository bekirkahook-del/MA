"""Add a creator partner code in one step (same terms as arjun50/kenzo50).
Usage: python tools/add_partner.py <code> "<Name>"      e.g. python tools/add_partner.py jamari50 "Jamari"
Edits netlify/functions/_lib/partner.mjs (server: 50% off first month of Pro Monthly, $2.50 per new buyer, 7-day hold;
the Stripe coupon MNA_<CODE> is created on first use by checkout.mjs), js/rewards.js and join/index.html (client lists).
Then: node --test tests/partner.test.mjs, commit, deploy. The partner signs in at mnaprep.com/partner/ to connect payouts.
Optional: set Netlify env <NAME>_EMAILS to the partner's own emails so they can't use their own code."""
import re, sys, pathlib
code, name = sys.argv[1].strip().lower(), sys.argv[2].strip()
assert re.fullmatch(r"[a-z0-9]{4,16}", code), "code: 4-16 lowercase letters/digits"
root = pathlib.Path(__file__).resolve().parents[1]
env = re.sub(r"[^A-Z0-9]", "", name.upper()) + "_EMAILS"
p = root / "netlify/functions/_lib/partner.mjs"; t = p.read_text(encoding="utf-8")
if f"  {code}: {{" not in t:
    line = f'  {code}: {{ name: "{name}", plans: ["monthly"], percent: 50, coupon: "MNA_{code.upper()}", payCents: 250, holdDays: 7, ownerEnv: "{env}" }},\n'
    t = t.replace("};\nexport const partnerOf", line + "};\nexport const partnerOf", 1); p.write_text(t, encoding="utf-8", newline="\n")
for rel in ("js/rewards.js", "join/index.html"):  # client lists: Pro checkout + the /join/<code> landing page
    r = root / rel; t = r.read_text(encoding="utf-8")
    m = re.search(r'(?:const|var) PARTNER_CODES=\[([^\]]*)\]', t); assert m, f"PARTNER_CODES list not found in {rel}"
    if f'"{code}"' not in m.group(1):
        t = t.replace(m.group(0), m.group(0)[:-1] + f',"{code}"]', 1); r.write_text(t, encoding="utf-8", newline="")
print(f"added {code} ({name}); owner env {env}")
