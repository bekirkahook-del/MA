import test from "node:test";
import assert from "node:assert/strict";
import { parseApp, codeOk } from "../netlify/functions/ambassador-apply.mjs";

const good = { name: "Alex Kim", email: "Alex@School.edu", school: "Ohio State", grad: "2028", plan: "I run our investment club GroupMe", code: "Alex50" };

test("ambassador: a complete application is accepted and cleaned", () => {
  const { app, error } = parseApp(good);
  assert.equal(error, undefined);
  assert.equal(app.email, "alex@school.edu");
  assert.equal(app.code, "alex50");
});

test("ambassador: missing or bad fields are refused", () => {
  assert.ok(parseApp({ ...good, email: "nope" }).error);
  assert.ok(parseApp({ ...good, grad: "28" }).error);
  assert.ok(parseApp({ ...good, plan: "share" }).error);
  assert.ok(parseApp({ ...good, name: "" }).error);
  assert.ok(parseApp({ ...good, code: "9lives" }).error);
});

test("ambassador: codes are 3-14 lowercase letters/numbers starting with a letter", () => {
  assert.equal(codeOk("alex50"), true);
  assert.equal(codeOk("a1"), false);
  assert.equal(codeOk("50alex"), false);
  assert.equal(codeOk("averyveryverylongcode"), false);
});
