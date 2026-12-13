/* Video mini-lessons (Investment Banking, Private Equity, Public Markets).
   Before each level: optional "Watch the lesson" card (~1.5-2 min), then the normal lesson + questions.
   After the last level of the track: a short congrats video. Videos listed in data/lesson-videos.json; a level with no entry is unchanged.
   Wraps window.showBrief (outermost), never edits lessons.js. Watched state is per-browser (localStorage). */
(function () {
  "use strict";
  var MAN = null, TRACK = null, cur = null, LAST = -1, TRACKS = { ib: 1, pe: 1, pm: 1 };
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
  var st = document.createElement("style");
  st.textContent = ".vl-wrap{max-width:360px;margin:10px auto 6px}.vl-wrap video{width:100%;aspect-ratio:9/16;max-height:62vh;border-radius:14px;background:#0b1020;display:block}" +
    ".vl-kind{font-size:11.5px;letter-spacing:.1em;font-weight:700;text-transform:uppercase;color:var(--cobalt,#2448D8);margin-bottom:4px}" +
    ".vl-note{font-size:13px;opacity:.75;margin:8px 0 0}.vl-congrats{margin:14px 0 4px;padding:12px;border:1px solid var(--rule,#d9dde6);border-radius:12px}";
  document.head.appendChild(st);

  function card(kind, title, url, poster, goLabel, goFn, skipLabel) {
    var html = '<div class="vl-kind">' + esc(kind) + '</div><h2>' + esc(title) + '</h2>' +
      '<div class="vl-wrap"><video id="vlVid" controls playsinline preload="metadata" ' + (poster ? 'poster="' + esc(poster) + '" ' : '') + 'src="' + esc(url) + '"></video></div>' +
      '<p class="vl-note">About 2 minutes. Optional, you can skip it.</p>' +
      '<div class="actions"><button class="btn" id="vlGo" type="button">' + esc(goLabel) + '</button>' +
      (skipLabel ? ' <button class="ghost outline" id="vlSkip" type="button">' + esc(skipLabel) + '</button>' : "") + '</div>';
    openPanel(html);
    var v = document.getElementById("vlVid"), go = document.getElementById("vlGo"), sk = document.getElementById("vlSkip");
    if (v) { v.addEventListener("play", function () { evt("vlesson_play"); }, { once: true });
      v.addEventListener("ended", function () { evt("vlesson_done"); }); }
    if (go) go.onclick = function () { try { v && v.pause(); } catch (e) {} goFn(); };
    if (sk) sk.onclick = function () { try { v && v.pause(); } catch (e) {} goFn(true); };
  }

  var prev = window.showBrief;
  if (typeof prev !== "function") return;
  window.showBrief = function (tr, i) {
    var self = this, args = arguments;
    if (!tr || !TRACKS[tr.id]) { cur = null; TRACK = null; return prev.apply(self, args); }
    TRACK = tr.id; cur = i; LAST = tr.levels ? tr.levels.length - 1 : -1;
    var k = TRACK + ":" + i;
    var TR = TRACK;
    load(function (m) {
      var url = m[TR] && m[TR][String(i + 1)];
      if (!url || seen()[k]) return prev.apply(self, args);
      evt("vlesson_open");
      var lv = tr.levels && tr.levels[i];
      card("Mini lesson · Level " + (i + 1), (lv && lv.n) || "Watch the lesson", url, null, "Start the lesson", function () {
        mark(k); prev.apply(self, args);
      }, "Skip the video");
    });
  };

  /* Congrats video: after the finish screen of IB level 10. */
  var pn = document.getElementById("panel");
  if (pn && window.MutationObserver) {
    new MutationObserver(function () {
      if (!TRACK || cur === null || cur !== LAST || !pn.querySelector(".result") || pn.querySelector(".vl-congrats")) return;
      var TR = TRACK;
      load(function (m) {
        var url = m[TR] && m[TR].done; if (!url || !pn.querySelector(".result") || pn.querySelector(".vl-congrats")) return;
        var box = document.createElement("div"); box.className = "vl-congrats";
        box.innerHTML = '<div class="vl-kind">Track complete</div><div class="vl-wrap"><video controls playsinline preload="metadata" src="' + esc(url) + '"></video></div>';
        pn.querySelector(".result").appendChild(box); mark(TR + ":done"); evt("vlesson_congrats");
      });
    }).observe(pn, { childList: true });
  }
})();
