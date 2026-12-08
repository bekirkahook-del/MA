/* Small in-guide calculators. Markup is static HTML (works for crawlers);
   this script wires the inputs. <form class="calc" data-calc="irr"> ... */
(function () {
  var pct = function (x, d) { return isFinite(x) ? (x * 100).toFixed(d == null ? 1 : d) + "%" : "–"; };
  var num = function (x, d) { return isFinite(x) ? x.toLocaleString("en-US", { maximumFractionDigits: d == null ? 1 : d, minimumFractionDigits: d == null ? 0 : 0 }) : "–"; };
  var fix = function (x, d) { return isFinite(x) ? x.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }) : "–"; };
  var usd = function (x, d) { return isFinite(x) ? (x < 0 ? "−$" : "$") + fix(Math.abs(x), d == null ? 2 : d) : "–"; };
  var F = {
    irr: function (v) {
      var moic = v.exit / v.entry, irr = Math.pow(moic, 1 / v.years) - 1;
      return { moic: isFinite(moic) ? moic.toFixed(2) + "x" : "–", irr: pct(irr) };
    },
    tv: function (v) {
      var r = v.wacc / 100, g = v.g / 100, df = 1 / Math.pow(1 + r, v.years);
      var tvg = r > g ? v.fcf * (1 + g) / (r - g) : NaN, tvm = v.ebitda * v.mult;
      var ig = (tvm * r - v.fcf) / (tvm + v.fcf);
      return { tvg: usd(tvg, 0) + "M", pvg: usd(tvg * df, 0) + "M", tvm: usd(tvm, 0) + "M", pvm: usd(tvm * df, 0) + "M",
        im: isFinite(tvg) ? (tvg / v.ebitda).toFixed(1) + "x" : "–", ig: pct(ig) };
    },
    wacc: function (v) {
      var e = v.eq / 100, w = e * v.ke / 100 + (1 - e) * v.kd / 100 * (1 - v.tax / 100);
      return { atkd: pct(v.kd / 100 * (1 - v.tax / 100), 2), wacc: pct(w, 2) };
    },
    buyback: function (v) {
      var bought = v.cash / v.price, lost = v.cash * v.rate / 100 * (1 - v.tax / 100);
      var eps0 = v.ni / v.shares, eps1 = (v.ni - lost) / (v.shares - bought);
      return { bought: fix(bought, 1) + "M", eps0: usd(eps0), eps1: usd(eps1), chg: pct(eps1 / eps0 - 1, 1),
        ey: pct(v.ni / v.shares / v.price, 1), cost: pct(v.rate / 100 * (1 - v.tax / 100), 1) };
    },
    ddm: function (v) {
      var r = v.r / 100, g = v.g / 100, d1 = v.d0 * (1 + g);
      return { d1: usd(d1), price: r > g ? usd(d1 / (r - g)) : "r must be above g" };
    },
    ebitda: function (v) {
      var ebit = v.ni + v.int + v.tax, e = ebit + v.da;
      return { ebit: usd(ebit, 0) + "M", ebitda: usd(e, 0) + "M", margin: v.rev > 0 ? pct(e / v.rev) : "–" };
    }
  };
  function run(f) {
    var fn = F[f.getAttribute("data-calc")]; if (!fn) return;
    var v = {};
    f.querySelectorAll("input[name]").forEach(function (i) { v[i.name] = parseFloat(i.value); });
    var out = fn(v);
    Object.keys(out).forEach(function (k) { var el = f.querySelector('[data-out="' + k + '"]'); if (el) el.textContent = out[k]; });
  }
  function init() {
    document.querySelectorAll("form.calc[data-calc]").forEach(function (f) {
      f.addEventListener("input", function () { run(f); });
      f.addEventListener("submit", function (e) { e.preventDefault(); run(f); });
      run(f);
      var used = false;
      f.addEventListener("input", function () { if (!used && window.maEv) { used = true; maEv("calc_" + f.getAttribute("data-calc")); } });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
