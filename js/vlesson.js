/* Video mini-lessons, on all 9 tracks (TRACKS below).
   Before each level: an optional video card (player left, what the level covers right), then the normal brief + drill.
   Once watched or skipped, the brief shows a "Video lesson" row so it can be rewatched any time.
   After the last level of the track: a short congrats video under the results.
   Videos listed in data/lesson-videos.json; a level with no entry is unchanged.
   Wraps window.showBrief (outermost), never edits lessons.js. Watched state is per-browser (localStorage). */
(function () {
  "use strict";
  var MAN = null, TRACK = null, cur = null, LAST = -1, TRACKS = { f: 1, b: 1, t: 1, x: 1, ib: 1, pe: 1, pm: 1, rx: 1, mc: 1 };
  var KEY = "ma-vlesson";
  function seen() { try { return JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { return {}; } }
  function mark(k) { try { var s = seen(); s[k] = Date.now(); localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  function evt(n) { try { window.maEv && window.maEv(n); } catch (e) {} }
  function load(cb) {
    if (MAN) return cb(MAN);
    fetch("data/lesson-videos.json", { cache: "no-cache" }).then(function (r) { return r.json(); })
      .then(function (j) { MAN = j || {}; cb(MAN); }).catch(function () { MAN = {}; cb(MAN); });
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function plain(h) { var t = document.createElement("textarea"); t.innerHTML = h; return t.value; } /* level names can hold &amp; */
  function fmt(sec) { sec = Math.round(sec); return Math.floor(sec / 60) + ":" + ("0" + (sec % 60)).slice(-2); }
  var DUR = {}; /* url -> seconds, filled as videos load */

  /* ---------- styles ---------- */
  var st = document.createElement("style");
  st.textContent = [
    "#panel.vl-panel{max-width:800px;padding:30px}",
    ".vl-card{display:grid;grid-template-columns:268px minmax(0,1fr);gap:32px;align-items:stretch}",
    ".vl-info{display:flex;flex-direction:column;min-width:0}",
    "#panel .vl-info h2{margin:8px 40px 4px 0;line-height:1.15}",
    "#panel .vl-info .sub{margin:0 0 20px}",
    /* player */
    ".vl-frame{position:relative;border-radius:12px;overflow:hidden;background:#0b1020;box-shadow:0 1px 2px rgba(11,16,32,.10),0 14px 36px rgba(11,16,32,.20);isolation:isolate}",
    ".vl-frame video{display:block;width:100%;aspect-ratio:9/16;max-height:70vh;object-fit:contain;background:#0b1020}",
    ".vl-cover{position:absolute;inset:0;display:grid;place-items:center;border:0;padding:0;margin:0;cursor:pointer;background:linear-gradient(180deg,rgba(11,16,32,0) 45%,rgba(11,16,32,.55) 100%);transition:background .2s ease}",
    ".vl-cover:hover{background:linear-gradient(180deg,rgba(11,16,32,.08) 0%,rgba(11,16,32,.62) 100%)}",
    ".vl-cover:focus-visible{outline:3px solid #fff;outline-offset:-6px}",
    ".vl-play{width:64px;height:64px;border-radius:50%;background:rgba(255,255,255,.96);display:grid;place-items:center;box-shadow:0 6px 24px rgba(0,0,0,.35);transition:transform .18s ease}",
    ".vl-cover:hover .vl-play{transform:scale(1.06)}",
    ".vl-play svg{width:22px;height:22px;margin-left:3px;color:#0b1020}",
    ".vl-badge{position:absolute;bottom:12px;right:12px;display:flex;align-items:center;color:#fff;font-family:var(--mono,ui-monospace,monospace);font-size:11px;letter-spacing:.08em;text-transform:uppercase;pointer-events:none}",
    ".vl-badge span:empty{display:none}.vl-badge span{background:rgba(11,16,32,.72);padding:4px 8px;border-radius:4px;backdrop-filter:blur(4px)}",
    ".vl-frame.vl-on .vl-cover,.vl-frame.vl-on .vl-badge{display:none}",
    ".vl-frame.vl-end .vl-cover{display:grid;background:rgba(11,16,32,.72)}",
    ".vl-frame.vl-end .vl-play svg{margin-left:0}",
    ".vl-spin{position:absolute;top:50%;left:50%;width:34px;height:34px;margin:-17px 0 0 -17px;border:3px solid rgba(255,255,255,.25);border-top-color:#fff;border-radius:50%;animation:vlspin .8s linear infinite;display:none;pointer-events:none}",
    ".vl-frame.vl-wait .vl-spin{display:block}",
    "@keyframes vlspin{to{transform:rotate(360deg)}}",
    ".vl-err{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:24px;text-align:center;color:#dfe4f2;font-size:14px;line-height:1.45}",
    ".vl-err b{color:#fff;font-size:15px}",
    ".vl-frame.vl-bad .vl-err{display:flex}.vl-frame.vl-bad .vl-cover,.vl-frame.vl-bad .vl-badge,.vl-frame.vl-bad video{visibility:hidden}",
    /* right column */
    ".vl-cover-list{list-style:none;margin:0;padding:18px 0 0;border-top:1px solid var(--rule,#d9dde6);display:flex;flex-direction:column;gap:11px}",
    ".vl-cover-list li{position:relative;padding-left:18px;font-size:14.5px;line-height:1.45;color:var(--ink,#141a2b)}",
    ".vl-cover-list li::before{content:\"\";position:absolute;left:0;top:.6em;width:7px;height:7px;background:var(--cobalt,#2448D8);border-radius:1px}",
    ".vl-facts{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 0}",
    ".vl-fact{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--rule,#d9dde6);border-radius:999px;padding:5px 11px;font-size:12.5px;color:var(--ink-2,#4a5266);white-space:nowrap}",
    ".vl-fact svg{width:13px;height:13px;color:var(--cobalt,#2448D8)}",
    ".vl-fact.vl-done{border-color:var(--good,#1f8a4c);color:var(--good,#1f8a4c)}.vl-fact.vl-done svg{color:inherit}",
    ".vl-acts{margin-top:auto;padding-top:26px;display:flex;gap:14px;align-items:center}",
    ".vl-acts .btn{flex:1 1 auto;padding:12px 18px;font-size:15px}",
    ".vl-skip{background:none;border:0;padding:10px 4px;font:inherit;font-size:14px;color:var(--ink-2,#4a5266);cursor:pointer;white-space:nowrap}",
    ".vl-skip:hover{color:var(--ink,#141a2b);text-decoration:underline;text-underline-offset:3px}",
    /* rewatch row inside the normal brief */
    ".vl-row{display:flex;align-items:center;gap:12px;width:100%;margin:0 0 20px;padding:10px 14px 10px 10px;border:1px solid var(--rule,#d9dde6);border-radius:10px;background:var(--sheet,#fff);font:inherit;color:inherit;text-align:left;cursor:pointer;transition:border-color .15s ease,background .15s ease}",
    ".vl-row:hover{border-color:var(--cobalt,#2448D8)}",
    ".vl-row i{flex:none;width:34px;height:34px;border-radius:8px;background:#0b1020;display:grid;place-items:center}",
    ".vl-row i svg{width:13px;height:13px;margin-left:2px;color:#fff}",
    ".vl-row b{display:block;font-size:14px;font-weight:600}.vl-row span{display:block;font-size:12.5px;color:var(--ink-2,#4a5266)}",
    ".vl-row em{margin-left:auto;font-style:normal;font-size:13px;color:var(--cobalt,#2448D8);font-weight:600;white-space:nowrap}",
    /* congrats under results */
    ".vl-congrats{display:grid;grid-template-columns:150px minmax(0,1fr);gap:20px;align-items:center;margin:22px 0 4px;padding:16px;border:1px solid var(--rule,#d9dde6);border-radius:12px;text-align:left}",
    ".vl-congrats .vl-play{width:44px;height:44px}.vl-congrats .vl-play svg{width:16px;height:16px}",
    ".vl-congrats h3{margin:6px 0 4px;font-size:18px;font-weight:600}.vl-congrats p{margin:0;font-size:14px;color:var(--ink-2,#4a5266)}",
    /* phones */
    "@media (max-width:640px){#panel.vl-panel{padding:20px}",
    ".vl-card{display:flex;flex-direction:column;gap:0}.vl-info{display:contents}",
    ".vl-card>.vl-frame{order:1;width:100%;max-width:270px;margin:4px auto 0}.vl-frame video{max-height:54vh}",
    "#panel .vl-info .sub{margin-bottom:12px}.vl-cover-list{display:none}",
    /* Dec 28, 2026: on a 390x664 in-app screen "Start the lesson" sat at y=617, under the cookie banner, and "Skip video"
       was below the fold (Dec 27: 8 auto-opened Level 1, 0 plays). Buttons now come right after the video, and the video
       is capped lower on short screens so they stay in view. */
    ".vl-facts{order:3;justify-content:center;margin-top:10px}",
    ".vl-acts{order:2;padding-top:14px;flex-direction:column;align-items:stretch;gap:2px}.vl-acts .btn{width:100%}",
    "@media (max-height:760px){.vl-frame video{max-height:44vh}}",
    ".vl-congrats{grid-template-columns:1fr;text-align:center}.vl-congrats .vl-frame{max-width:200px;margin:0 auto}}",
    "@media (prefers-reduced-motion:reduce){.vl-spin{animation:none}.vl-play,.vl-cover{transition:none}}"
  ].join("");
  document.head.appendChild(st);

  var IC_PLAY = '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M4.5 2.6v10.8a.7.7 0 0 0 1.07.6l8.3-5.4a.7.7 0 0 0 0-1.2l-8.3-5.4a.7.7 0 0 0-1.07.6z"/></svg>';
  var IC_REPLAY = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.8 8a5.2 5.2 0 1 0 1.6-3.75"/><path d="M2.6 2.2v2.6h2.6"/></svg>';
  var IC_CLOCK = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><circle cx="8" cy="8" r="6"/><path d="M8 4.8V8l2.2 1.4"/></svg>';
  var IC_Q = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><rect x="2.5" y="2.5" width="11" height="11" rx="2"/><path d="M5.5 6.5h5M5.5 9.5h3"/></svg>';
  var IC_CHECK = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 8.5l3 3 6-7"/></svg>';

  /* Short "what this level covers" lines, taken from the level's own briefing. */
  function topics(lv) {
    if (!lv || !lv.brief || !lv.brief.length) return [];
    return lv.brief.slice(0, 3).map(function (h) {
      var d = document.createElement("div"); d.innerHTML = h;
      var t = (d.textContent || "").replace(/\s+/g, " ").trim();
      var m = t.match(/^.+?[.!?](?=\s|$)/); if (m) t = m[0];
      if (t.length > 96) { var p = t.indexOf(" ("); if (p > 24 && p < 96) t = t.slice(0, p); }
      if (t.length > 96) t = t.slice(0, t.lastIndexOf(" ", 92)) + "…";
      return t.replace(/[.:;,]$/, "");
    }).filter(Boolean);
  }
  function drillN(tr) { try { if (typeof lvlN === "function") return lvlN(tr); } catch (e) {} return 0; }
  function passOf(tr) { try { if (typeof passN === "function") return passN(tr); } catch (e) {} return 0; }

  /* Player: custom cover with a play button; native controls appear once it plays. */
  function player(url, label) {
    return '<div class="vl-frame">' +
      '<video playsinline preload="metadata" src="' + esc(url) + '#t=0.1"></video>' +
      '<button class="vl-cover" type="button" aria-label="Play ' + esc(label) + '"><span class="vl-play">' + IC_PLAY + '</span></button>' +
      '<div class="vl-badge"><span class="vl-dur">' + (DUR[url] ? fmt(DUR[url]) : "") + '</span></div>' +
      '<div class="vl-spin"></div>' +
      '<div class="vl-err"><b>Video unavailable</b>It did not load this time. Try again later.</div></div>';
  }
  function wire(fr, url, on) {
    var v = fr.querySelector("video"), cov = fr.querySelector(".vl-cover"), du = fr.querySelector(".vl-dur");
    on = on || {};
    function setDur() { if (isFinite(v.duration) && v.duration > 0) { DUR[url] = v.duration; if (du) du.textContent = fmt(v.duration); if (on.dur) on.dur(v.duration); } }
    if (v.readyState >= 1) setDur();
    v.addEventListener("loadedmetadata", setDur);
    cov.onclick = function () {
      fr.classList.remove("vl-end"); fr.classList.add("vl-on"); v.controls = true;
      if (v.ended) v.currentTime = 0;
      var p = v.play(); if (p && p.catch) p.catch(function () {});
    };
    v.addEventListener("play", function () { fr.classList.add("vl-on"); v.controls = true; if (on.play) on.play(); }, { once: true });
    v.addEventListener("waiting", function () { fr.classList.add("vl-wait"); });
    ["playing", "pause", "canplay"].forEach(function (n) { v.addEventListener(n, function () { fr.classList.remove("vl-wait"); }); });
    v.addEventListener("ended", function () {
      fr.classList.remove("vl-on", "vl-wait"); fr.classList.add("vl-end"); v.controls = false;
      cov.setAttribute("aria-label", "Replay video"); cov.querySelector(".vl-play").innerHTML = IC_REPLAY;
      if (on.end) on.end();
    });
    v.addEventListener("error", function () { fr.classList.remove("vl-wait"); fr.classList.add("vl-bad"); if (on.err) on.err(); });
    return v;
  }

  function unwide() { var pn = document.getElementById("panel"); if (pn) pn.classList.remove("vl-panel"); }

  /* The pre-level video card. o: {tr, i, url, go(skipped)} */
  function card(o) {
    var tr = o.tr, i = o.i, lv = (tr.levels && tr.levels[i]) || {}, n = tr.levels ? tr.levels.length : 0;
    var title = plain(lv.n || "Video lesson"), sub = plain(lv.sub || ""), tps = topics(lv), dn = drillN(tr), pn = passOf(tr);
    var html = '<div class="vl-card">' + player(o.url, title) +
      '<div class="vl-info">' +
        '<div class="label">' + esc((tr.name || "Lesson") + " · Level " + (i + 1) + (n ? " of " + n : "")) + '</div>' +
        '<h2>' + esc(title) + '</h2>' + (sub ? '<p class="sub">' + esc(sub) + '</p>' : '') +
        (tps.length ? '<ul class="vl-cover-list">' + tps.map(function (t) { return "<li>" + esc(t) + "</li>"; }).join("") + '</ul>' : '') +
        '<div class="vl-facts"><span class="vl-fact" id="vlFactV">' + IC_CLOCK + '<span>Video' + (DUR[o.url] ? " · " + fmt(DUR[o.url]) : "") + '</span></span>' +
          (dn ? '<span class="vl-fact">' + IC_Q + '<span>' + dn + ' questions' + (pn ? " · " + pn + " to clear" : "") + '</span></span>' : '') + '</div>' +
        '<div class="vl-acts"><button class="btn" id="vlGo" type="button">Start the lesson</button>' +
          '<button class="vl-skip" id="vlSkip" type="button">Skip video</button></div>' +
      '</div></div>';
    openPanel(html);
    var panel = document.getElementById("panel"); panel.classList.add("vl-panel");
    if (typeof lvChrome === "function") lvChrome(tr, function () { try { v.pause(); } catch (e) {} if (o.back) o.back(); else backToTrack(tr); }, o.back ? "Level " + (i + 1) + " briefing" : tr.name);
    var fr = panel.querySelector(".vl-frame"), go = document.getElementById("vlGo"), sk = document.getElementById("vlSkip"), fv = document.getElementById("vlFactV");
    var v = wire(fr, o.url, {
      dur: function (d) { if (fv) fv.lastChild.textContent = "Video · " + fmt(d); },
      play: function () { evt("vlesson_play"); },
      end: function () {
        evt("vlesson_done");
        if (fv) { fv.classList.add("vl-done"); fv.innerHTML = IC_CHECK + "<span>Video watched</span>"; }
        if (sk) sk.hidden = true; if (go) go.focus();
      },
      err: function () { if (sk) sk.hidden = true; }
    });
    fr.querySelector(".vl-cover").focus();
    function leave(skip) { if (skip) evt("vlesson_skip"); try { v.pause(); } catch (e) {} unwide(); o.go(skip); }
    if (go) go.onclick = function () { leave(false); };
    if (sk) sk.onclick = function () { leave(true); };
  }

  /* Rewatch row at the top of the normal brief. */
  function addRow(tr, i, url, reopen) {
    var pn = document.getElementById("panel"); if (!pn || pn.querySelector(".vl-row")) return;
    var h = pn.querySelector("p.sub") || pn.querySelector("h2"); if (!h) return;
    var b = document.createElement("button"); b.type = "button"; b.className = "vl-row";
    b.innerHTML = "<i>" + IC_PLAY + "</i><div><b>Video lesson</b><span>A short walkthrough of this level" + (DUR[url] ? " · " + fmt(DUR[url]) : "") + "</span></div><em>Watch</em>";
    b.onclick = function () { evt("vlesson_rewatch"); reopen(); };
    h.parentNode.insertBefore(b, h.nextSibling);
  }

  var prev = window.showBrief;
  if (typeof prev !== "function") return;
  window.showBrief = function (tr, i) {
    var self = this, args = arguments;
    window.MAVlRow = null;
    if (!tr || !TRACKS[tr.id]) { cur = null; TRACK = null; return prev.apply(self, args); }
    TRACK = tr.id; cur = i; LAST = tr.levels ? tr.levels.length - 1 : -1;
    var k = TRACK + ":" + i, TR = TRACK;
    load(function (m) {
      var url = m[TR] && m[TR][String(i + 1)];
      if (!url) return prev.apply(self, args);
      function row() { if (TRACK === TR && cur === i) addRow(tr, i, url, function () { show(brief); }); }
      function brief() { prev.apply(self, args); row(); window.MAVlRow = row; } /* js/lessons.js calls this when Back lands on step 1 again */
      function show(back) { card({ tr: tr, i: i, url: url, back: back, go: function () { mark(k); brief(); } }); }
      if (seen()[k]) return brief();
      evt("vlesson_open"); show();
    });
  };

  /* Congrats video: under the results of the track's last level; also drop the wide panel when something else opens. */
  var pnl = document.getElementById("panel");
  if (pnl && window.MutationObserver) {
    new MutationObserver(function () {
      if (!pnl.querySelector(".vl-card")) pnl.classList.remove("vl-panel");
      if (!TRACK || cur === null || cur !== LAST || !pnl.querySelector(".result") || pnl.querySelector(".vl-congrats")) return;
      var TR = TRACK;
      load(function (m) {
        var url = m[TR] && m[TR].done, res = pnl.querySelector(".result");
        if (!url || !res || pnl.querySelector(".vl-congrats")) return;
        var box = document.createElement("div"); box.className = "vl-congrats";
        box.innerHTML = player(url, "track complete video") +
          '<div><div class="label">Track complete</div><h3>One last video</h3><p>A short message to close out the track.</p></div>';
        res.appendChild(box); wire(box.querySelector(".vl-frame"), url, { play: function () { evt("vlesson_congrats_play"); } });
        mark(TR + ":done"); evt("vlesson_congrats");
      });
    }).observe(pnl, { childList: true });
  }
})();
