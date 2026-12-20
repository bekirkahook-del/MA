import test from "node:test";
import assert from "node:assert/strict";
import { partnerOf, isPartnerSelf, newCustomer, PARTNERS } from "../netlify/functions/_lib/partner.mjs";

test("partner: arjun50 is 50% off, $2.50 to the partner, Pro Monthly only", () => {
  const p = partnerOf(" ARJUN50 ");
  assert.equal(p.code, "arjun50");
  assert.equal(p.percent, 50);
  assert.equal(p.payCents, 250);
  assert.deepEqual(p.plans, ["monthly"]);
  assert.equal(partnerOf("arjun51"), null);
  assert.equal(partnerOf("constructor"), null);
  assert.equal(PARTNERS.arjun50.coupon, "MNA_ARJUN50");
});

test("partner: the partner's own emails are blocked (Gmail dots and +tags folded)", async () => {
  process.env.ARJUN_EMAILS = "arjun.test@gmail.com, second@example.com";
  const p = partnerOf("arjun50");
  assert.equal(await isPartnerSelf(p, { email: "arjuntest@gmail.com" }), true);
  assert.equal(await isPartnerSelf(p, { email: "arjun.test+promo@gmail.com" }), true);
  assert.equal(await isPartnerSelf(p, { email: "second@example.com" }), true);
  assert.equal(await isPartnerSelf(p, { email: "someone@else.com" }), false);
  assert.equal(await isPartnerSelf(p, { email: "" }), false);
  delete process.env.ARJUN_EMAILS;
  assert.equal(await isPartnerSelf(p, { email: "arjuntest@gmail.com" }), false);
});

test("partner: only brand-new customers qualify", () => {
  assert.equal(newCustomer(null), true);
  assert.equal(newCustomer({}), true);
  assert.equal(newCustomer({ sub: "sub_1" }), false);
  assert.equal(newCustomer({ customer: "cus_1" }), false);
  assert.equal(newCustomer({ paid: true }), false);
  assert.equal(newCustomer({ offerUsed: true }), false);
});

test("kenzo50: 50% off monthly, $2.50 payout, own coupon", async () => {
  const { partnerOf } = await import("../netlify/functions/_lib/partner.mjs");
  const p = partnerOf(" KENZO50 ");
  const a = partnerOf("arjun50");
  assert.equal(p.percent, 50);
  assert.equal(p.payCents, 250);
  assert.equal(p.coupon, "MNA_KENZO50");
  assert.deepEqual(p.plans, ["monthly"]);
  assert.notEqual(p.coupon, a.coupon);
});

test("naram50: 50% off monthly, $2.50 payout, own coupon", () => {
  const p = partnerOf(" NARAM50 ");
  assert.equal(p.percent, 50);
  assert.equal(p.payCents, 250);
  assert.equal(p.coupon, "MNA_NARAM50");
  assert.deepEqual(p.plans, ["monthly"]);
  const others = ["arjun50", "kenzo50"].map(c => partnerOf(c).coupon);
  assert.ok(!others.includes(p.coupon));
});

test("jamari50: 50% off monthly, $2.50 payout, own coupon", async () => {
  const { PARTNERS } = await import("../netlify/functions/_lib/partner.mjs");
  const p = PARTNERS.jamari50;
  assert.equal(p.percent, 50); assert.equal(p.payCents, 250); assert.equal(p.coupon, "MNA_JAMARI50"); assert.deepEqual(p.plans, ["monthly"]);
});
