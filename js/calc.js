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
    dcf: function (v) {
      var r = v.wacc / 100, gr = v.gr / 100, g = v.g / 100, pv = 0, f = 0;
      for (var t = 1; t <= v.years; t++) { f = v.fcf * Math.pow(1 + gr, t - 1); pv += f / Math.pow(1 + r, t); }
      var pvtv = r > g ? f * (1 + g) / (r - g) / Math.pow(1 + r, v.years) : NaN, ev = pv + pvtv, eq = ev - v.nd;
      return { pv: usd(pv, 0) + "M", pvtv: usd(pvtv, 0) + "M", ev: usd(ev, 0) + "M", eq: usd(eq, 0) + "M",
        ps: v.sh > 0 ? usd(eq / v.sh) : "–", tvpct: pct(pvtv / ev, 0) };
    },
    lbo: function (v) {
      var ev0 = v.e0 * v.m0, eq0 = ev0 * (1 - v.debt / 100), ev1 = v.e1 * v.m1, eq1 = ev1 - v.d1, moic = eq1 / eq0;
      return { ev0: usd(ev0, 0), eq0: usd(eq0, 0), ev1: usd(ev1, 0), eq1: usd(eq1, 0),
        moic: isFinite(moic) ? moic.toFixed(2) + "x" : "–", irr: moic > 0 ? pct(Math.pow(moic, 1 / v.years) - 1) : "–" };
    },
    search: function (v) { // searcher equity: a third at close, a third over 4 years, a third on a 20% to 35% IRR ladder
      var first = Math.min(v.exit, v.basis * Math.pow(1 + v.pref / 100, v.years)), com = v.exit - first, cap = v.cap / 100, sh = cap, inv, irr;
      for (var i = 0; i < 200; i++) {
        irr = Math.pow((first + com * (1 - sh)) / v.basis, 1 / v.years) - 1;
        sh = 0.5 * sh + 0.5 * cap / 3 * (1 + Math.min(v.years / 4, 1) + Math.min(Math.max((irr - 0.2) / 0.15, 0), 1));
      }
      inv = first + com * (1 - sh);
      return { first: usd(first) + "M", com: usd(com) + "M", sh: pct(sh), you: usd(com * sh) + "M", moic: (inv / v.basis).toFixed(2) + "x",
        irr: pct(Math.pow(inv / v.basis, 1 / v.years) - 1) };
    },
    ad: function (v) {
      var t = 1 - v.tax / 100, newsh = v.pp * v.stock / 100 / v.ap, cost = v.pp * (1 - v.stock / 100) * v.rate / 100 * t;
      var base = v.ani + v.tni - cost, e0 = v.ani / v.ash, sh = v.ash + newsh, e1 = (base + v.syn * t) / sh;
      return { newsh: fix(newsh, 1) + "M", eps0: usd(e0), eps1: usd(e1), chg: pct(e1 / e0 - 1, 1),
        be: usd(Math.max(0, (e0 * sh - base) / t), 0) + "M" };
    },
    walk: function (v) {
      var sg = function (x) { return (x > 0 ? "+" : "") + usd(x, 1); };
      var pti = v.rev - v.cexp - v.dep, ni = pti * (1 - v.tax / 100), cash = ni + v.dep;
      return { pti: sg(pti), ni: sg(ni), cash: sg(cash), ppe: sg(-v.dep), assets: sg(cash - v.dep), eq: sg(ni) };
    },
    ev: function (v) {
      var eq = v.price * v.sh, ev = eq + v.debt + v.pref + v.nci - v.cash;
      return { eq: usd(eq, 0) + "M", ev: usd(ev, 0) + "M", nd: usd(v.debt - v.cash, 0) + "M" };
    },
    comps: function (v) {
      var ps = function (m) { return usd((v.ebitda * m - v.nd) / v.sh); };
      return { evm: usd(v.ebitda * v.mid, 0) + "M", eqm: usd(v.ebitda * v.mid - v.nd, 0) + "M",
        lo: ps(v.lo), mid: ps(v.mid), hi: ps(v.hi) };
    },
    fcf: function (v) {
      var t = v.tax / 100, u = v.ebit * (1 - t) + v.da - v.capex - v.nwc;
      return { ufcf: usd(u, 0), lfcf: usd((v.ebit - v.int) * (1 - t) + v.da - v.capex - v.nwc - v.rep, 0),
        ati: usd(v.int * (1 - t), 0) };
    },
    nwc: function (v) {
      var dso = v.ar / v.rev * 365, dio = v.inv / v.cogs * 365, dpo = v.ap / v.cogs * 365;
      var d = function (x) { return isFinite(x) ? Math.round(x) + " days" : "–"; };
      return { nwc: usd(v.ar + v.inv - v.ap, 0) + "M", dso: d(dso), dio: d(dio), dpo: d(dpo), ccc: d(dso + dio - dpo) };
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
