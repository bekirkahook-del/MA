/* How Learn teaches: the study methods with the best evidence, built into every level (Dec 2026). Nothing here changes scoring, XP or stars.

   1) Warm-up        Before a new level: 2 or 3 questions from levels already cleared, mixed across tracks. Past misses come first,
                     spaced 1, 3, 7, 14 and 30 days apart (BOX_DAYS in js/app.js). It replaces a review queue: there is no pile to clear.
                     Spaced practice + practice testing are the two "high utility" methods in Dunlosky et al. 2013
                     (https://www.aft.org/ae/fall2013/dunlosky). Mixing topics: Brunmair & Richter 2019, g = 0.42, smaller for math
                     (https://pubmed.ncbi.nlm.nih.gov/31556629/).
   2) First guess    One question from the level before it is taught. It shows up again in the drill. Guessing first helps even when
                     the guess is wrong: 2024 meta-analysis, g = 0.54 (https://doi.org/10.3758/s13423-023-02353-8).
   3) Sure / guessing  Pick an answer, then lock it in as one or the other. Confident mistakes are the ones feedback fixes best, if you notice them
                     (hypercorrection, https://pmc.ncbi.nlm.nih.gov/articles/PMC3079415). A lucky guess comes back in a later warm-up.
   4) Fix misses     After the score: every miss is asked again until it is right. Relearning to that bar over several days raised exam scores
                     about a letter grade in Rawson, Dunlosky & Sciartelli 2013 (https://journals.sagepub.com/doi/full/10.1177/09637214221100484).
   5) Say it out loud  One question with no choices, answered like an interview, then checked against a strong answer.
                     Explaining in your own words: Bisra et al. 2018, g = 0.55 (https://doi.org/10.1007/s10648-018-9434-x).
                     Kept off the worked examples on purpose: there it lowered the benefit (Barbieri et al. 2023,
                     https://doi.org/10.1007/s10648-023-09745-1). Typed answers do not clearly beat multiple choice for memory; the point is that interviews are spoken.
   Already in Learn before this file: questions between lessons, worked examples then "Your turn" (js/practice.js), an explanation after every answer,
   and 3 new levels a day per specialized track.

   A student's very first level stays plain (nothing to review yet, and less to take in).
   Hooks: wraps showBrief, runLevel, pickQs and quiz. js/app.js and js/lessons.js call opts.teach.sure / opts.teach.after on each question.
   Must load after every other file that wraps showBrief. */
(function () {
  "use strict";
  if (typeof showBrief !== "function" || typeof runLevel !== "function" || typeof quiz !== "function" || typeof pickQs !== "function") return;
  var KEY = "ma-teach", cur = null, guess = null;
  function E(s) { return typeof esc === "function" ? esc(s) : String(s); }
  function ev(n) { try { window.maEv && window.maEv(n); } catch (e) {} }
  function store() { try { return JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { return {}; } }
  function put(k, v) { try { var s = store(); s[k] = v; localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  function kOf(tr, i) { return tr.id + ":" + i; }
  function $q(s) { return panel.querySelector(s); }
  function anyCleared() { return TRACKS.some(function (t) { return t.levels.some(function (_, i) { return cleared(t.id, i); }); }); }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = rint(i + 1), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  /* ---------- what comes back, and when (shares S.review with the weak-spot drill) ---------- */
  function later(q, box) { S.review = S.review || {}; var r = S.review[q[0]]; if (r && r.box <= box) return; S.review[q[0]] = { q: q, box: box, due: addDaysKey(BOX_DAYS[box]), u: 1 }; save(); }
  function graded(q, ok) { logAnswer(q, ok); if (ok && (S.review || {})[q[0]]) advanceReview(q[0], true); save(); }

  /* Up to 2 past misses that are due, then questions from cleared levels, longest-ago level first, one per level. */
  function warmQs(tr, n) {
    var out = [], used = {}, t = today(), rv = S.review || {}, last = store().last || {}, lv = [];
    function add(q, k) { if (q && q[1] && out.length < n && !used[k] && !out.some(function (o) { return o[0] === q[0]; })) { used[k] = 1; out.push(q); } }
    Object.keys(rv).map(function (k) { return { r: rv[k], at: QIDX.get(k) }; })
      .filter(function (x) { return x.at && x.r.due <= t && x.at.i < x.at.tr.levels.length && cleared(x.at.tr.id, x.at.i); })
      .sort(function (a, b) { return (a.r.u || 0) - (b.r.u || 0) || (a.r.due < b.r.due ? -1 : 1); })
      .slice(0, Math.min(2, n)).forEach(function (x) { add(x.at.q, kOf(x.at.tr, x.at.i)); });
    TRACKS.forEach(function (T0) { T0.levels.forEach(function (L, i) { if (cleared(T0.id, i) && L.q && L.q.length) lv.push({ k: kOf(T0, i), L: L, d: last[kOf(T0, i)] || (S.clearDates || {})[lid(T0.id, i)] || "", r: Math.random() }); }); });
    lv.sort(function (a, b) { return a.d < b.d ? -1 : a.d > b.d ? 1 : a.r - b.r; });
    lv.forEach(function (x) { add(x.L.q[rint(x.L.q.length)], x.k); });
    Object.keys(used).forEach(function (k) { last[k] = t; }); put("last", last);
    return out;
  }

  /* ---------- shared screen ---------- */
  function frame(tr, i, o) {
    openPanel('<div class="label">' + E(tr.name) + " · Level " + (i + 1) + " · " + tr.levels[i].n + '</div>' +
      '<div class="ls-bar" aria-hidden="true"><i style="width:' + Math.round((o.at - 1) / o.of * 100) + '%"></i></div>' +
      '<div class="ls-step"><div class="ls-kind">' + o.kind + '</div>' + (o.lead ? '<p class="tc-lead">' + o.lead + '</p>' : "") + o.body + '</div>');
    lvChrome(tr, o.back, o.backLabel);
    requestAnimationFrame(function () { var b = $q(".ls-bar i"); if (b) b.style.width = Math.round(o.at / o.of * 100) + "%"; });
  }
  function choices(Q) {
    return '<div class="q">' + Q.q + '</div><div class="opts">' + Q.o.map(function (o, k) {
      return '<button class="opt" data-k="' + k + '"><span class="k">' + "ABCD"[k] + '</span><span>' + o + '</span></button>'; }).join("") + '</div><div id="tcFb"></div>';
  }
  function reveal(Q, pick) {
    panel.querySelectorAll(".opt").forEach(function (x) { x.disabled = true; if (+x.dataset.k === Q.a) x.classList.add("right"); else if (+x.dataset.k === pick) x.classList.add("wrong"); });
  }
  function feedback(ok, html, label, go) {
    var fb = document.getElementById("tcFb");
    fb.innerHTML = '<div class="why"><b>' + (ok ? "Correct." : "Not quite.") + "</b> " + html + '</div><div class="actions"><button class="btn" id="tcNx" type="button">' + label + "</button></div>";
    var b = document.getElementById("tcNx"); b.onclick = go; b.focus({ preventScroll: true });
    try { fb.scrollIntoView({ behavior: fxCalm() ? "auto" : "smooth", block: "nearest" }); } catch (e) {}
  }

  /* ---------- 1 + 2: before a new level ---------- */
  function before(tr, i, go) {
    var key = kOf(tr, i), W = warmQs(tr, lvlN(tr) > 3 ? 3 : 2).map(function (q) { return { raw: q, Q: shuffleOpts(q) }; });
    var G = null, set = basePick(tr, i, lvlN(tr)); if (set && set.length) { var g = set[rint(set.length)]; G = { raw: g, Q: shuffleOpts(g) }; }
    var n = W.length + (G ? 1 : 0), s = 0;
    if (!n) return go();
    ev("teach_warm");
    function leave() { put("w:" + key, today()); go(); }
    function back() { if (s > 0) { s--; draw(); } else backToTrack(tr); }
    function next() { s++; if (s < n) draw(); else leave(); }
    function draw() {
      var warm = s < W.length, st = warm ? W[s] : G;
      frame(tr, i, { at: s + 1, of: n, back: back, backLabel: s ? "Previous step" : tr.name,
        kind: warm ? "Warm-up " + (s + 1) + " of " + W.length : "Take a guess first",
        lead: warm ? (s ? "" : "From levels you've already cleared. A quick look back is what keeps it in your head.") : "You haven't learned this yet, and that's the point. Even a wrong guess helps the answer stick.",
        body: choices(st.Q) + '<div class="tc-skip"><button class="flink" id="tcSkip" type="button">' + (warm ? "Skip the warm-up" : "Skip to the lesson") + "</button></div>" });
      document.getElementById("tcSkip").onclick = function () { ev("teach_warm_skip"); if (warm && G) { s = W.length; draw(); } else leave(); };
      function answered(pick, first) {
        st.pick = pick;
        if (warm) { var ok = pick === st.Q.a; if (first) { graded(st.raw, ok); sfx(ok ? "ok" : "no"); } reveal(st.Q, pick);
          feedback(ok, st.Q.w, s === n - 1 ? "Start the lesson" : "Next", next); return; }
        guess = { key: key, raw: st.raw, pick: st.Q.o[pick], ok: pick === st.Q.a };
        panel.querySelectorAll(".opt").forEach(function (x) { x.disabled = true; x.classList.toggle("tc-pick", +x.dataset.k === pick); });
        document.getElementById("tcFb").innerHTML = '<div class="why"><b>Guess saved.</b> The answer is in this lesson. This question comes back in the drill.</div><div class="actions"><button class="btn" id="tcNx" type="button">Start the lesson</button></div>';
        var b = document.getElementById("tcNx"); b.onclick = next; b.focus({ preventScroll: true }); if (first) ev("teach_guess");
      }
      if (st.pick != null) answered(st.pick, false);
      else panel.querySelectorAll(".opt").forEach(function (b) { b.onclick = function () { answered(+b.dataset.k, true); }; });
    }
    draw();
  }

  /* the guessed question is always part of the drill that follows */
  var basePick = pickQs;
  window.pickQs = function (tr, i, NQ) {
    var qs = basePick.apply(this, arguments);
    if (!guess || guess.key !== kOf(tr, i) || !qs.length || qs.some(function (q) { return q[0] === guess.raw[0]; })) return qs;
    qs = qs.slice(); qs[qs.length - 1] = guess.raw; return qs;
  };

  var prevBrief = window.showBrief;
  window.showBrief = function (tr, i) {
    var self = this, a = arguments, k = tr && kOf(tr, i), L = tr && tr.levels && tr.levels[i], read = {};
    try { read = JSON.parse(localStorage.getItem("ma-lessons") || "{}"); } catch (e) {}
    if (!L || !L.q || !L.q.length || (S.settings || {}).warm === false || !levelOpen(tr, i) || cleared(tr.id, i) || read[k] || store()["w:" + k] || !anyCleared()) return prevBrief.apply(self, a);
    before(tr, i, function () { prevBrief.apply(self, a); });
  };

  /* ---------- 3: sure or guessing, on every drill question ---------- */
  function session(tr, i, opts) {
    var T1 = { sure: 0, sureOk: 0, luck: 0, miss: [], n: 0 }, on = (S.settings || {}).sure !== false && anyCleared(), how = null;
    return {
      t: T1,
      sure: function (b, lock) {
        if (!on || (S.settings || {}).sure === false) { how = null; return lock(); }
        panel.querySelectorAll(".opt").forEach(function (x) { x.classList.toggle("tc-pick", x === b); });
        var fb = panel.querySelector("#fb,#lsFb");
        fb.innerHTML = '<div class="tc-sure" role="group" aria-label="How sure are you?"><button class="btn" data-h="1" type="button">I\'m sure</button><button class="ghost outline" data-h="0" type="button">Just guessing</button><button class="flink" id="tcOff" type="button">Stop asking</button></div>';
        function go(h) { how = h; panel.querySelectorAll(".opt").forEach(function (x) { x.classList.remove("tc-pick"); }); lock(); }
        fb.querySelectorAll("[data-h]").forEach(function (x) { x.onclick = function () { go(+x.dataset.h); }; });
        fb.querySelector("#tcOff").onclick = function () { S.settings.sure = false; save(); toast("Off. Turn it back on in Settings."); go(null); };
        fb.querySelector("[data-h]").focus({ preventScroll: true });
        try { fb.scrollIntoView({ behavior: fxCalm() ? "auto" : "smooth", block: "nearest" }); } catch (e) {}
      },
      after: function (fb, raw, ok) {
        var h = how, w = fb && fb.querySelector(".why"), add = ""; how = null; T1.n++;
        if (h === 1) { T1.sure++; if (ok) T1.sureOk++; }
        if (!ok) T1.miss.push({ q: raw, s: h === 1 ? 1 : 0 });
        if (ok && h === 0) { T1.luck++; later(raw, 1); }
        if (guess && guess.key === kOf(tr, i) && guess.raw[0] === raw[0]) { add = guess.ok ? "You guessed this right before the lesson." : "Your guess before the lesson was \u201c" + guess.pick + "\u201d."; guess = null; }
        else if (!ok && h === 1) add = "You were sure about this one, so give the explanation a second read.";
        else if (ok && h === 0) add = "You were guessing, so it will come back in a warm-up.";
        if (w && add) w.insertAdjacentHTML("beforeend", '<div class="tc-note">' + add + "</div>");
      }
    };
  }

  var prevRun = window.runLevel;
  window.runLevel = function (tr, i) { cur = { tr: tr, i: i }; return prevRun.apply(this, arguments); };
  var prevQuiz = window.quiz;
  window.quiz = function (opts) {
    if (!cur || !opts || !opts.tr || opts.tr !== cur.tr) return prevQuiz.apply(this, arguments);
    var tr = cur.tr, i = cur.i, ses = session(tr, i, opts), fin = opts.finish; cur = null;
    return prevQuiz.call(this, Object.assign({}, opts, { teach: ses, finish: function (c) {
      var html = fin(c); setTimeout(function () { try { lockCard(tr, i, ses.t, opts.qs); } catch (e) { console.warn(e); } }, 0); return html; } }));
  };

  /* ---------- 4 + 5: after the score ---------- */
  /* A question that still makes sense with the choices taken away. */
  function open_(q) { var t = String(q[0]).replace(/<[^>]+>/g, ""); return /^(what|why|how|when|who|walk|explain)\b/i.test(t) && /\?\s*$/.test(t) && t.length < 170 && !/\b(which|following|best|true|false|these|except|not|most likely|closest|about how)\b/i.test(t); }
  function sayQ(tr, i, qs, miss) {
    var bad = miss.map(function (m) { return m.q[0]; }), ok = function (q) { return open_(q) && bad.indexOf(q[0]) < 0; };
    var a = qs.filter(ok); if (!a.length) a = tr.levels[i].q.filter(ok); return a.length ? a[rint(a.length)] : null;
  }
  function plural(n, a, b) { return n + " " + (n === 1 ? a : b); }
  function lockCard(tr, i, t, qs) {
    var fix = (S.settings || {}).retest === false ? [] : t.miss; /* Settings > Retry misses */
    var res = $q(".result"); if (!res || res.querySelector(".tc-lock")) return;
    var old = res.querySelector(".retest"); if (old) old.remove();
    var say = anyCleared() ? sayQ(tr, i, qs, t.miss) : null, m = fix.length; if (!m && !say) return;
    var conf = fix.filter(function (x) { return x.s; }).length, line = "";
    if (conf) line = "You were sure about " + plural(conf, "answer", "answers") + " and missed. Start there: a confident mistake is the kind that hurts in an interview.";
    else if (t.luck) line = "You guessed " + plural(t.luck, "answer", "answers") + " right. " + (t.luck === 1 ? "It" : "They") + " will come back in a warm-up, so it isn't luck next time.";
    else if (t.sure > 1 && t.sureOk === t.sure) line = "You were right every time you felt sure. That's a good sign you know it.";
    var box = document.createElement("div"); box.className = "tc-lock";
    box.innerHTML = "<div><b>" + (m ? "Fix " + (m === 1 ? "the 1 you missed" : "the " + m + " you missed") + (say ? ", then say one out loud" : "") : "Now say one out loud") + "</b><span>" +
      (line || (m ? "Answer " + (m === 1 ? "it" : "each one") + " again until it's right." : "No choices, just like the interview.")) + '</span></div><button class="btn sm" id="tcLock" type="button">Lock it in</button>';
    var acts = res.querySelector(".actions"); res.insertBefore(box, acts || null);
    document.getElementById("tcLock").onclick = function () { lockIn(tr, i, fix, say, box); };
  }

  function lockIn(tr, i, miss, say, box) {
    ev("teach_lock");
    var hold = Array.prototype.slice.call(panel.childNodes); /* the real results screen, put back at the end with its buttons still working */
    function results(done) {
      panel.replaceChildren.apply(panel, hold); panel.dataset.tk = tr.id;
      if (done) { box.classList.add("done"); box.innerHTML = "<div><b>Locked in</b><span>" + (miss.length ? "You'll see " + (miss.length === 1 ? "it" : "them") + " again in a warm-up in a day or so." : "That's how it should sound in the interview.") + "</span></div>"; ev("teach_locked"); }
      var f = $q(".result .actions .btn") || $q(".close"); if (f) f.focus();
    }
    var line = miss.slice().sort(function (a, b) { return b.s - a.s; }).map(function (m) { return m.q; }), total = line.length + (say ? 1 : 0), fixed = 0;
    function ask() {
      if (!line.length) return say ? speak() : results(true);
      var raw = line[0], Q = shuffleOpts(raw);
      frame(tr, i, { at: fixed + 1, of: total, kind: "Fix your misses · " + line.length + " left", back: function () { results(false); }, backLabel: "Results", body: choices(Q) });
      panel.querySelectorAll(".opt").forEach(function (b) { b.onclick = function () {
        var p = +b.dataset.k, ok = p === Q.a; line.shift(); if (ok) fixed++; else line.push(raw); sfx(ok ? "ok" : "no"); reveal(Q, p);
        feedback(ok, Q.w, !ok ? "Try again" : line.length ? "Next" : say ? "Last step" : "Done", ask); }; });
    }
    function speak() {
      frame(tr, i, { at: total, of: total, kind: "Say it out loud", back: function () { results(!miss.length ? false : true); }, backLabel: "Results",
        lead: "No choices this time. Answer like you're in the interview, in one or two sentences.",
        body: '<div class="q">' + say[0] + '</div><label class="tc-lab" for="tcTxt">Can\'t talk right now? Type it.</label><textarea id="tcTxt" rows="3" maxlength="600"></textarea><div id="tcFb"></div><div class="actions" id="tcA"><button class="btn" id="tcShow" type="button">Show a strong answer</button></div>' });
      var b = document.getElementById("tcShow"); b.focus({ preventScroll: true });
      b.onclick = function () {
        document.getElementById("tcFb").innerHTML = '<div class="why"><b>' + say[1][say[2]] + (/[.!?]$/.test(say[1][say[2]]) ? "" : ".") + "</b> " + (say[3] || "") + "</div>";
        document.getElementById("tcA").innerHTML = '<span class="tc-lab" style="flex-basis:100%">How close were you?</span><button class="ghost outline" data-r="2" type="button">Nailed it</button><button class="ghost outline" data-r="1" type="button">Partly</button><button class="ghost outline" data-r="0" type="button">Missed it</button>';
        panel.querySelectorAll("#tcA [data-r]").forEach(function (x) { x.onclick = function () { var r = +x.dataset.r; if (r < 2) later(say, r); ev("teach_say_" + r); results(true); }; });
        panel.querySelector("#tcA [data-r]").focus({ preventScroll: true });
      };
    }
    ask();
  }

  var st = document.createElement("style");
  st.textContent = ".tc-lead{margin:0 0 14px;color:var(--ink-2);font-size:15px;line-height:1.5}" +
    ".opt.tc-pick{border-color:var(--cobalt);background:var(--cobalt-soft,color-mix(in srgb,var(--cobalt) 10%,var(--sheet)))}" +
    ".tc-sure{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:14px}.tc-sure .flink{margin-left:auto;font-size:13px;color:var(--ink-2);min-height:44px}" +
    ".tc-skip{margin-top:12px}.tc-skip .flink{color:var(--ink-2);font-size:14px;min-height:44px}#tcFb:not(:empty)~.tc-skip{display:none}" +
    ".tc-note{margin-top:8px;font-size:14px;color:var(--ink-2)}" +
    ".tc-lock{display:flex;align-items:center;justify-content:space-between;gap:16px;margin:18px 0 4px;padding:14px 16px;border:1.5px solid var(--cobalt);border-radius:8px;text-align:left}" +
    ".tc-lock b{display:block;font-size:16px}.tc-lock span{display:block;margin-top:3px;font-size:14px;line-height:1.45;color:var(--ink-2)}.tc-lock .btn{flex:none}.tc-lock.done{border-color:var(--good)}.tc-lock.done b{color:var(--good)}" +
    ".tc-lab{display:block;margin:14px 0 6px;font-size:14px;color:var(--ink-2)}#tcTxt{width:100%;box-sizing:border-box;padding:10px 12px;border:1.5px solid var(--rule);border-radius:6px;background:var(--sheet);color:var(--ink);font:inherit;resize:vertical}" +
    "#tcTxt:focus{outline:2px solid var(--cobalt);outline-offset:1px}" +
    "@media (max-width:520px){.tc-lock{flex-direction:column;align-items:stretch}.tc-sure .btn,.tc-sure .ghost{flex:1 1 40%}.tc-sure .flink{margin:0 auto}}";
  document.head.appendChild(st);
  window.MATeach = { warmQs: warmQs, open: open_ };
})();
