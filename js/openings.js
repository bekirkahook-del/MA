/* Live openings tables on the internship guides. The table is already in the HTML (built by guides/_src/careerkit.py);
   this redraws it from the live data/wire.json on GitHub, so guides stay current without a deploy.
   Same filters as openings() in careerkit.py: data-cats, data-firm, data-text, data-limit. Fails silently. */
(function () {
  var boxes = [].slice.call(document.querySelectorAll("[data-openings]"));
  if (!boxes.length || !window.fetch) return;
  var SRC = "https://raw.githubusercontent.com/bekirkahook-del/MA/main/data/wire.json";
  var M = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
  var d = new Date(), today = d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2);
  var nice = function (iso) { var x = iso.split("-"); return M[+x[1] - 1] + " " + +x[2] + ", " + x[0]; };
  var stat = function (r) { // "Opened Dec 1" and "Opens Jan 2" already say it; only add the word when the label doesn't
    var w = r[3] === "open" ? "Open" : "Expected", l = String(r[5] || "").replace(/ ?– ?/g, " to ");
    return !l ? w : /^Open/.test(l) ? l : w + ": " + l;
  };
  var rx = function (s) { return s ? new RegExp(s, "i") : null; };
  function draw(box, data) {
    var cats = (box.getAttribute("data-cats") || "").split(",").filter(Boolean), firm = rx(box.getAttribute("data-firm")), text = rx(box.getAttribute("data-text"));
    var rows = data.APP_OPEN.filter(function (r) {
      return (!cats.length || cats.indexOf(r[2]) > -1) && (!firm || firm.test(r[0])) && (!text || text.test(r[0] + " " + r[1])) && !(r[6] && r[6] < today);
    }).map(function (r) { return { k: [r[3] === "open" ? 0 : 1, r[6] || "9999", r[4] || "9999", r[0]].join("|"), r: r }; })
      .sort(function (x, y) { return x.k < y.k ? -1 : x.k > y.k ? 1 : 0; }).slice(0, +box.getAttribute("data-limit") || 12);
    if (!rows.length) return;
    var tb = document.createElement("tbody");
    rows.forEach(function (o) {
      var r = o.r, tr = document.createElement("tr");
      [r[0], String(r[1]).replace(/ ?– ?/g, " to "), stat(r), r[6] ? nice(r[6]) : "Not listed"].forEach(function (t) {
        var td = document.createElement("td"); td.textContent = t; tr.appendChild(td);
      });
      tb.appendChild(tr);
    });
    var old = box.querySelector("tbody"); old.parentNode.replaceChild(tb, old);
    var note = box.nextElementSibling;
    if (note && note.hasAttribute("data-openings-note") && data.APP_OPEN_DATE) note.innerHTML = note.innerHTML.replace(/Last full check [A-Z][a-z]+ \d+, \d{4}/, "Last full check " + data.APP_OPEN_DATE.replace(/[<>&]/g, ""));
  }
  fetch(SRC, { cache: "no-cache" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (j && Array.isArray(j.APP_OPEN)) boxes.forEach(function (b) { try { draw(b, j); } catch (e) {} });
  }).catch(function () {});
})();
