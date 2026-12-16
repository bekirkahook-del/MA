// Web Associates AI dashboard (vanilla JS, no build step).
(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  // Links built from crawled or stored data: only http(s), anything else (javascript:, data:...) becomes "#".
  const href = (u) => {
    try {
      const x = new URL(String(u || ""), location.href);
      return esc(x.protocol === "https:" || x.protocol === "http:" ? x.href : "#");
    } catch {
      return "#";
    }
  };
  const view = $("#view");
  let status = null;
  let pollTimer = null;

  async function api(path, opts = {}) {
    const res = await fetch(`/admin/api${path}`, {
      method: opts.method || "GET",
      headers: opts.body ? { "content-type": "application/json" } : {},
      body: opts.body ? JSON.stringify(opts.body) : undefined,
    });
    if (res.status === 401 && path !== "/login") {
      showLogin();
      throw new Error("Login required");
    }
    const ct = res.headers.get("content-type") || "";
    const data = ct.includes("json") ? await res.json() : await res.text();
    if (!res.ok) throw new Error(data.error || `Error ${res.status}`);
    return data;
  }

  function toast(msg) {
    const t = $("#toast");
    t.textContent = msg;
    t.classList.add("show");
    clearTimeout(t._t);
    t._t = setTimeout(() => t.classList.remove("show"), 2200);
  }
  async function copy(text, what = "Copied") {
    try {
      await navigator.clipboard.writeText(text);
      toast(`${what} ✓`);
    } catch {
      prompt("Copy this:", text);
    }
  }
  const ago = (iso) => {
    if (!iso) return "";
    const s = (Date.now() - Date.parse(iso)) / 1000;
    if (s < 60) return "just now";
    if (s < 3600) return `${Math.floor(s / 60)}m ago`;
    if (s < 86400) return `${Math.floor(s / 3600)}h ago`;
    return `${Math.floor(s / 86400)}d ago`;
  };

  // ------------------------------------------------------------ auth
  function showLogin() {
    $("#app").classList.add("hidden");
    $("#login").classList.remove("hidden");
    $("#login input").focus();
  }
  $("#login form").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api("/login", { method: "POST", body: { password: e.target.password.value } });
      $("#login").classList.add("hidden");
      start();
    } catch (err) {
      $("#login .err").textContent = err.message;
    }
  });
  $("#logout").addEventListener("click", async () => {
    await api("/logout", { method: "POST" });
    showLogin();
  });

  // ------------------------------------------------------------ drawer
  function openDrawer(html) {
    $("#drawer-body").innerHTML = html;
    $("#drawer").classList.remove("hidden");
    return $("#drawer-body");
  }
  function closeDrawer() {
    $("#drawer").classList.add("hidden");
    $("#drawer-body").innerHTML = "";
  }
  $("#drawer").addEventListener("click", (e) => { if (e.target.closest("[data-close]")) closeDrawer(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDrawer(); });

  // ------------------------------------------------------------ routing
  const tabs = { overview, prospects, clients, conversations, leads, offer };
  async function route() {
    clearInterval(pollTimer);
    const tab = (location.hash.slice(1) || "overview").split("/")[0];
    document.querySelectorAll("aside nav a").forEach((a) => a.classList.toggle("on", a.dataset.tab === tab));
    view.innerHTML = `<div class="empty">Loading…</div>`;
    try {
      await (tabs[tab] || overview)();
    } catch (err) {
      if (err.message !== "Login required") view.innerHTML = `<div class="banner">${esc(err.message)}</div>`;
    }
  }
  window.addEventListener("hashchange", route);

  async function refreshStatus() {
    status = await api("/status");
    const ai = status.ai;
    $("#ai-status").innerHTML = ai.enabled
      ? `<span class="dot" style="background:var(--ok)"></span><b>Claude connected</b><br>${esc(ai.model)}`
      : `<span class="dot" style="background:var(--warn)"></span><b>Demo mode</b><br>Claude isn't connected. Answers are basic. See “Offer &amp; setup”.`;
    $("#n-prospects").textContent = status.stats.prospects || "";
    $("#n-leads").textContent = status.stats.leads || "";
  }

  async function start() {
    await refreshStatus();
    $("#app").classList.remove("hidden");
    route();
  }

  // ------------------------------------------------------------ overview
  async function overview() {
    await refreshStatus();
    const s = status.stats;
    view.innerHTML = `
      <div class="page-head"><div><h1>Overview</h1><p>How your chatbots and outreach are doing.</p></div>
        <div class="row"><a class="btn" href="#prospects">+ Add prospects</a><a class="btn primary" href="#clients">+ New client chatbot</a></div></div>
      ${status.passwordIsDefault ? `<div class="banner">You're using the default admin password. Set <b>ADMIN_PASSWORD</b> in <code>.env</code> before putting this online.</div>` : ""}
      ${!status.ai.enabled ? `<div class="banner blue"><b>Demo mode.</b> ${esc(status.ai.reason || "")} Everything works, but answers and pitches are basic until Claude is connected.</div>` : ""}
      ${revenueBlock(status.revenue)}
      <div class="stats">
        <div class="stat"><span>Conversations</span><b>${s.conversations}</b><small>${s.conversations7d} this week</small></div>
        <div class="stat"><span>Leads captured</span><b>${s.leads}</b><small>${s.leads7d} this week</small></div>
        <div class="stat"><span>Chat → lead rate</span><b>${s.conversionRate}%</b></div>
        <div class="stat"><span>Answers rated helpful</span><b>${s.helpfulRate == null ? "–" : s.helpfulRate + "%"}</b></div>
        <div class="stat"><span>Client chatbots</span><b>${s.bots}</b></div>
        <div class="stat"><span>Pitches ready</span><b>${s.prospectsReady}</b><small>of ${s.prospects} prospects</small></div>
      </div>
      ${s.productsRecommended ? `<h2 style="margin:6px 0 10px;font-size:15px">Sales from chat</h2><div class="stats">
        <div class="stat"><span>Shopping conversations</span><b>${s.shoppingConversations}</b></div>
        <div class="stat"><span>Products recommended</span><b>${s.productsRecommended}</b></div>
        <div class="stat"><span>Product clicks</span><b>${s.productClicks}</b></div>
        <div class="stat"><span>Added to cart from chat</span><b>${s.addToCarts}</b><small>${esc(s.cartValueText)} in carts</small></div>
        <div class="stat"><span>Went to checkout</span><b>${s.checkoutClicks}</b></div>
      </div>` : ""}
      <div class="grid2">
        <div class="card"><h2>What visitors ask most</h2>${status.topQuestions.length ? `<div class="qs">${status.topQuestions.map((q) => `<div><span>${esc(q.q)}</span><b>${q.count}</b></div>`).join("")}</div>` : `<div class="empty">No conversations yet.</div>`}</div>
        <div class="card"><h2>How the pipeline works</h2>
          <ol style="margin:0;padding-left:18px;color:var(--muted);display:grid;gap:6px">
            <li><b style="color:var(--ink)">Add prospects</b>: paste businesses (name, website, email).</li>
            <li>No website? We <b style="color:var(--ink)">skip</b> it automatically.</li>
            <li>Has a website: we read it, learn the business, and <b style="color:var(--ink)">rebuild it for free</b> with the AI chat installed.</li>
            <li>You get a <b style="color:var(--ink)">specific, personal email draft</b> with the preview link. Review it and send it yourself.</li>
            <li>They say yes → <b style="color:var(--ink)">convert</b> to a client and upsell the AI Receptionist.</li>
          </ol></div>
      </div>`;
  }

  const usd = (n) => "$" + Math.round(n || 0).toLocaleString("en-US");
  // Money first: what's coming in, what's about to, and the next things to do about it.
  function revenueBlock(r) {
    if (!r) return "";
    const pl = r.pipeline;
    const todo = [
      ...r.openClaims.map((c) => `<li><a href="#prospects" data-open-prospect="${esc(c.id)}"><b>${esc(c.businessName)}</b> claimed their site (${esc(c.plan)})</a>: call ${esc(c.name)} and put it live.</li>`),
      ...r.followupsDue.map((f) => `<li><a href="#prospects" data-open-prospect="${esc(f.id)}"><b>${esc(f.businessName)}</b>: follow-up ${f.n} is due</a>${f.views ? ` · opened the preview ${f.views}×` : ""}</li>`),
    ];
    return `<div class="stats">
        <div class="stat money"><span>Monthly revenue</span><b>${usd(r.mrr)}</b><small>${r.payingClients} paying client${r.payingClients === 1 ? "" : "s"} · ${usd(r.arr)}/yr</small></div>
        <div class="stat"><span>Claimed, not live yet</span><b>${r.openClaims.length}</b><small>${r.claimMrr ? `+${usd(r.claimMrr)}/mo if they all pay` : "free sites"}</small></div>
        <div class="stat"><span>Pitches sent</span><b>${pl.sent}</b><small>${pl.drafts} drafts ready</small></div>
        <div class="stat"><span>Preview opened</span><b>${pl.openRate == null ? "–" : pl.openRate + "%"}</b><small>${pl.opened} of ${pl.sent} sent</small></div>
        <div class="stat"><span>Claimed or won</span><b>${pl.claimRate == null ? "–" : pl.claimRate + "%"}</b><small>${pl.claimed} claimed · ${pl.won} won</small></div>
      </div>
      ${todo.length ? `<div class="card" style="margin-bottom:18px"><h2>Do these today</h2><ul class="todo">${todo.join("")}</ul></div>` : ""}`;
  }
  document.addEventListener("click", (e) => {
    const a = e.target.closest("[data-open-prospect]");
    if (!a) return;
    e.preventDefault();
    location.hash = "#prospects";
    setTimeout(() => prospectDrawer(a.dataset.openProspect), 50);
  });

  // ------------------------------------------------------------ prospects
  const STATUS = {
    queued: ["", "Queued"],
    crawling: ["blue", "Reading site"],
    analyzing: ["blue", "Building site"],
    ready: ["ok", "Ready"],
    skipped: ["", "Skipped"],
    error: ["bad", "Error"],
  };
  const EMAIL_STATUS = { draft: "", sent: "blue", replied: "warn", claimed: "ok", won: "ok", lost: "bad" };

  async function prospects() {
    const [rows, st] = await Promise.all([api("/prospects"), api("/status")]);
    const working = rows.some((r) => ["queued", "crawling", "analyzing"].includes(r.status));
    const sentToday = st.stats.sentToday || 0;
    const limit = st.stats.dailySendLimit || 25;
    const paceCls = sentToday >= limit ? "bad" : sentToday >= Math.ceil(limit * 0.8) ? "warn" : "ok";
    view.innerHTML = `
      <div class="page-head"><div><h1>Prospects</h1><p>Free website + AI chat pitches. Nothing is emailed automatically: you review and send each one.</p></div>
        <span class="pill ${paceCls}" title="Emails marked sent today. Sending more than this from one address gets it blocked.">Sent today: ${sentToday} / ${limit}</span></div>
      ${/^http:\/\/(localhost|127\.|\[::1\])/.test(st.publicUrl) ? `<div class="card" style="margin-bottom:18px;border-color:#fecaca;background:#fef2f2"><b style="color:#991b1b">Preview links won't open for prospects yet.</b> They point to ${esc(st.publicUrl)}, which is this computer. Put the app online and set <code>PUBLIC_URL</code> to its https address before sending pitches.</div>` : ""}
      <div class="card" style="margin-bottom:18px">
        <h2>Add businesses</h2>
        <form id="add-prospects">
          <textarea name="lines" rows="4" placeholder="One per line: Business name, website, email, contact name&#10;Smile Dental, smiledental.com, hello@smiledental.com, Dr. Lee&#10;Joe's Plumbing, joesplumbing.net&#10;Corner Bakery (no website → skipped)"></textarea>
          <div class="row" style="margin-top:10px;justify-content:space-between"><span class="sub" style="color:var(--muted);font-size:13px">Paste from a spreadsheet works too. Up to 500 at a time.</span><button class="btn primary">Build pitches</button></div>
        </form>
      </div>
      ${rows.length ? `<div class="table"><table>
        <thead><tr><th>Business</th><th>Status</th><th>What we found</th><th>Email</th><th></th></tr></thead>
        <tbody>${rows.map((r) => {
          const [cls, label] = STATUS[r.status] || ["", r.status];
          const busy = ["crawling", "analyzing"].includes(r.status);
          return `<tr class="click" data-id="${r.id}">
            <td><b>${esc(r.businessName || "(unnamed)")}</b><div class="sub">${r.url ? esc(r.url.replace(/^https?:\/\//, "").replace(/\/$/, "")) : "no website"}</div></td>
            <td><span class="pill ${cls}">${busy ? `<span class="spin"></span>` : ""}${label}</span><div class="sub">${esc(r.note || "")}</div></td>
            <td>${r.status === "ready" ? `<div class="sub">${esc(r.industry)}</div>${r.siteIssues?.[0] ? `<div style="font-size:13px">⚠ ${esc(r.siteIssues[0])}</div>` : ""}` : ""}</td>
            <td>${r.status === "ready" ? `<span class="pill ${EMAIL_STATUS[r.emailStatus] || ""}">${esc(r.emailStatus)}</span>${r.views ? `<div class="sub">👀 preview opened ${r.views}×</div>` : ""}` : ""}</td>
            <td style="text-align:right">${r.status === "ready" ? `<a class="btn small" href="${href(r.previewUrl)}" target="_blank" onclick="event.stopPropagation()">Preview ↗</a>` : ""}</td>
          </tr>`;
        }).join("")}</tbody></table></div>` : `<div class="card empty">No prospects yet. Paste a few businesses above.</div>`}`;

    $("#add-prospects").addEventListener("submit", async (e) => {
      e.preventDefault();
      const lines = e.target.lines.value.trim();
      if (!lines) return;
      const btn = e.target.querySelector("button");
      btn.disabled = true;
      try {
        const r = await api("/prospects", { method: "POST", body: { lines } });
        toast(`${r.created} added`);
        route();
      } catch (err) {
        toast(err.message);
        btn.disabled = false;
      }
    });
    view.querySelectorAll("tr[data-id]").forEach((tr) => tr.addEventListener("click", () => prospectDrawer(tr.dataset.id)));
    if (working) pollTimer = setInterval(async () => {
      if (!$("#drawer").classList.contains("hidden")) return;
      const fresh = await api("/prospects");
      if (JSON.stringify(fresh.map((x) => [x.status, x.note])) !== JSON.stringify(rows.map((x) => [x.status, x.note]))) route();
    }, 3000);
  }

  // ---- SEO card (prospects: their old site vs the new one; clients: their live site)
  async function seoCard(box, kind, id) {
    if (!box) return;
    let d;
    try {
      d = await api(`/${kind}/${id}/seo`);
    } catch (err) {
      box.innerHTML = `<h2>SEO</h2><p class="sub" style="color:var(--muted);margin:0">${esc(err.message)}</p>`;
      return;
    }
    const a = d.audit;
    const cls = !a ? "" : a.score >= 85 ? "ok" : a.score >= 65 ? "warn" : "bad";
    const L = { bad: "bad", warn: "warn", ok: "ok" };
    const I = { bad: "✕", warn: "!", ok: "✓" };
    const isProspect = kind === "prospects";
    box.innerHTML = `
      <div class="row" style="justify-content:space-between"><h2 style="margin:0">SEO</h2>${a ? `<span class="pill ${cls}">${isProspect ? "Current site" : "Live site"}: ${a.score}/100 · ${esc(a.grade)}</span>` : ""}</div>
      ${a ? `<p class="sub" style="color:var(--muted);margin:6px 0 0">Checked ${a.pagesChecked} pages of ${esc(d.siteUrl)}${isProspect ? ". The new site fixes all of these." : "."}</p>
      <ul class="checks">${a.issues.map((c) => `<li class="${L[c.level]}"><b>${I[c.level]}</b><span>${esc(c.message)}</span></li>`).join("") || `<li class="ok"><b>✓</b><span>No problems found.</span></li>`}</ul>
      ${a.passed.length ? `<details style="margin-top:8px"><summary class="sub" style="color:var(--muted);cursor:pointer">${a.passed.length} passed</summary><ul class="checks">${a.passed.map((c) => `<li class="ok"><b>✓</b><span>${esc(c.message)}</span></li>`).join("")}</ul></details>` : ""}` : ""}
      <h2 style="margin-top:16px">${isProspect ? "What the new site ships with" : "SEO kit for their site"}</h2>
      <div class="seo-serp"><div class="u">${esc(d.siteUrl)}</div><div class="t">${esc(d.title)}</div><div class="d">${esc(d.description)}</div></div>
      <p class="sub" style="color:var(--muted);margin:8px 0 0">Structured data: <b>${esc(d.schemaType)}</b>${isProspect ? " + FAQ" : ""}, canonical URL, social cards, a robots.txt that welcomes Google and AI search, sitemap.xml and llms.txt.${isProspect ? "" : " Paste the tags into the &lt;head&gt; of their homepage and upload the three files to their site root."}</p>
      <div class="row" style="margin-top:10px">
        ${isProspect ? "" : `<button class="btn" data-seo="copy-tags">Copy head tags</button>`}
        ${d.files.map((f) => `<a class="btn" href="/admin/api/${kind}/${id}/seo/${f}" download="${f}">${f === "index.html" ? "Download site (index.html)" : f === "schema.html" ? "Download head tags" : esc(f)}</a>`).join("")}
      </div>
      <p class="sub" style="color:var(--muted);margin:8px 0 0">After it's live: submit ${esc(d.siteUrl)}sitemap.xml in Google Search Console and Bing Webmaster Tools, and make sure their Google Business Profile matches the name, address and phone.</p>`;
    box.querySelector("[data-seo=copy-tags]")?.addEventListener("click", () => copy(`${d.headTags}\n${d.schemaTag}`, "Head tags copied"));
  }

  async function prospectDrawer(id) {
    const p = await api(`/prospects/${id}`);
    const a = p.analysis;
    const au = p.audit;
    const body = openDrawer(`
      <h2>${esc(p.businessName || "(unnamed)")}</h2>
      <div class="sub" style="color:var(--muted)">${p.url ? `<a href="${href(p.url)}" target="_blank" rel="noopener">${esc(p.url)}</a>` : "No website"} · ${esc(p.note || "")}</div>
      ${p.status !== "ready" ? `<div class="row" style="margin-top:16px">${p.url ? `<button class="btn" data-act="retry">Try again</button>` : ""}<button class="btn danger" data-act="delete">Delete</button></div>` : `
      <div class="row" style="margin:16px 0">
        <a class="btn primary" href="${href(p.previewUrl)}" target="_blank">Open free website ↗</a>
        <button class="btn" data-act="copy-link">Copy preview link</button>
        <button class="btn" data-act="convert">They said yes → make client</button>
        <button class="btn danger" data-act="delete">Delete</button>
      </div>
      ${p.claim ? `<div class="card claim-card" style="margin-bottom:14px">
        <h2>🎉 They claimed the site</h2>
        <p style="margin:0"><b>${esc(p.claim.name)}</b> picked <b>${esc(p.claim.planName)}</b> ${ago(p.claim.at)}.</p>
        <p style="margin:6px 0 0">${p.claim.phone ? `📞 <a href="tel:${esc(p.claim.phone)}">${esc(p.claim.phone)}</a> ` : ""}${p.claim.email ? `✉️ <a href="mailto:${esc(p.claim.email)}">${esc(p.claim.email)}</a>` : ""}</p>
        ${p.claim.note ? `<p style="margin:8px 0 0;color:var(--muted)">“${esc(p.claim.note)}”</p>` : ""}
        <p class="sub" style="color:var(--muted);margin:10px 0 0">Call them today while it's fresh. When it's live, press “They said yes → make client” and their plan carries over.</p>
      </div>` : ""}
      <div class="card" id="followup" style="margin-bottom:14px;display:none"></div>
      <div class="card" style="margin-bottom:14px">
        <h2>The business</h2>
        <p style="margin:0">${esc(a.oneLiner)}</p>
        <p class="sub" style="color:var(--muted);margin:6px 0 0">${esc(a.industry)}${a.location ? ` · ${esc(a.location)}` : ""}</p>
        ${a.siteIssues?.length ? `<h2 style="margin-top:14px">Problems with their current site</h2><ul class="issues">${a.siteIssues.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>` : ""}
        <p style="font-size:12.5px;color:var(--muted);margin:12px 0 0">Audit: ${au.pagesFound} pages · ${au.https ? "HTTPS" : "no HTTPS"} · ${au.mobileViewportTag ? "mobile tag" : "no mobile tag"} · ${au.homepageLoadMs} ms · ${esc(au.platform)} · chat: ${au.hasLiveChat ? "yes" : "no"} · booking: ${au.hasOnlineBooking ? "yes" : "no"}</p>
      </div>
      <div class="card" id="seo-card" style="margin-bottom:14px"><h2>SEO</h2><p class="sub" style="color:var(--muted);margin:0">Loading…</p></div>
      <div class="card">
        <div class="row" style="justify-content:space-between"><h2 style="margin:0">Email draft</h2>
          <select data-act="status" style="width:auto">${Object.keys(EMAIL_STATUS).map((s) => `<option ${s === p.emailStatus ? "selected" : ""}>${s}</option>`).join("")}</select></div>
        <label>To</label><input data-f="to" value="${esc(p.email?.to || "")}" placeholder="Their email address">
        <label>Subject</label><input data-f="subject" value="${esc(p.email?.subject || "")}">
        <label>Message</label><textarea data-f="body" rows="14">${esc(p.email?.body || "")}</textarea>
        <div class="row" style="margin-top:12px">
          <button class="btn" data-act="save">Save edits</button>
          <button class="btn" data-act="copy-email">Copy email</button>
          <a class="btn primary" data-act="mailto" href="#">Open in my email app ↗</a>
        </div>
        <p style="font-size:12.5px;color:var(--muted);margin:10px 0 0">Read it over before sending. When you've sent it, set the status to “sent” so the daily limit and duplicate checks stay accurate.</p>
      </div>
      <div class="card" id="deliv" style="margin-top:14px">
        <div class="row" style="justify-content:space-between"><h2 style="margin:0">Pre-send check</h2><span class="pill" data-verdict>Checking…</span></div>
        <p style="font-size:12.5px;color:var(--muted);margin:6px 0 0">Checks the address, links, wording and your sending pace before you send. It sends nothing.</p>
        <div data-results></div>
      </div>`}`);

    if (p.status === "ready") seoCard(body.querySelector("#seo-card"), "prospects", id);
    if (p.status === "ready") followupCard(body.querySelector("#followup"), id);
    const fields = () => ({
      to: body.querySelector("[data-f=to]")?.value || "",
      subject: body.querySelector("[data-f=subject]")?.value || "",
      body: body.querySelector("[data-f=body]")?.value || "",
    });
    // ---- pre-send deliverability check
    let lastCheck = null;
    let checkSeq = 0;
    const ICON = { block: "✕", warn: "!", ok: "✓" };
    const CLS = { block: "bad", warn: "warn", ok: "ok" };
    async function runCheck() {
      const box = body.querySelector("#deliv");
      if (!box) return null;
      const seq = ++checkSeq;
      let r;
      try {
        r = await api(`/prospects/${id}/check`, { method: "POST", body: fields() });
      } catch (err) {
        box.querySelector("[data-verdict]").textContent = "Check failed";
        return null;
      }
      if (seq !== checkSeq) return lastCheck; // a newer check is on its way
      lastCheck = r;
      const v = box.querySelector("[data-verdict]");
      v.className = `pill ${CLS[r.verdict]}`;
      v.textContent = r.summary;
      const problems = r.checks.filter((c) => c.level !== "ok");
      const good = r.checks.filter((c) => c.level === "ok");
      box.querySelector("[data-results]").innerHTML = `
        ${r.fixedBody ? `<div class="row" style="margin-top:12px"><button class="btn primary" data-act="fix-links">Fix copied links</button><span class="sub" style="color:var(--muted)">Swaps Google/Outlook redirect links for the real addresses.</span></div>` : ""}
        <ul class="checks">${problems.map((c) => `<li class="${CLS[c.level]}"><b>${ICON[c.level]}</b><span>${esc(c.message)}</span></li>`).join("")}</ul>
        ${good.length ? `<details style="margin-top:8px"><summary class="sub" style="color:var(--muted);cursor:pointer">${good.length} passed</summary><ul class="checks">${good.map((c) => `<li class="ok"><b>✓</b><span>${esc(c.message)}</span></li>`).join("")}</ul></details>` : ""}`;
      return r;
    }
    let checkTimer;
    body.querySelectorAll("[data-f]").forEach((el) => el.addEventListener("input", () => {
      clearTimeout(checkTimer);
      checkTimer = setTimeout(runCheck, 600);
    }));
    runCheck();
    // Before handing the draft to the email app, make sure the check is current and say so if it would get blocked.
    async function okToSend() {
      clearTimeout(checkTimer);
      const r = await runCheck();
      // Fail closed: if the check couldn't run, say so instead of quietly letting the draft through.
      if (!r) return confirm("The pre-send check couldn't run, so this email hasn't been checked for problems that get it blocked.\n\nOpen it anyway?");
      if (r.verdict !== "block") return true;
      const first = r.checks.find((c) => c.level === "block");
      return confirm(`This email will likely be blocked or bounce:\n\n${first.message}\n\nOpen it anyway?`);
    }

    body.addEventListener("click", async (e) => {
      const act = e.target.closest("[data-act]")?.dataset.act;
      if (!act) return;
      if (act === "copy-link") copy(p.previewUrl, "Preview link copied");
      if (act === "copy-email") {
        if (!(await okToSend())) return;
        const f = fields();
        copy(`Subject: ${f.subject}\n\n${f.body}`, "Email copied");
      }
      if (act === "mailto") {
        e.preventDefault();
        if (!(await okToSend())) return;
        const f = fields();
        location.href = `mailto:${encodeURIComponent(f.to)}?subject=${encodeURIComponent(f.subject)}&body=${encodeURIComponent(f.body)}`;
      }
      if (act === "fix-links" && lastCheck?.fixedBody) {
        body.querySelector("[data-f=body]").value = lastCheck.fixedBody;
        await api(`/prospects/${id}`, { method: "PUT", body: { email: fields() } });
        toast("Links fixed and saved");
        runCheck();
      }
      if (act === "save") { await api(`/prospects/${id}`, { method: "PUT", body: { email: fields() } }); toast("Saved"); }
      if (act === "convert") {
        await api(`/prospects/${id}/convert`, { method: "POST" });
        toast("Now a client chatbot");
        closeDrawer();
        location.hash = "#clients";
      }
      if (act === "retry") { await api(`/prospects/${id}/retry`, { method: "POST" }); closeDrawer(); route(); }
      if (act === "delete" && confirm("Delete this prospect and its preview site?")) {
        await api(`/prospects/${id}`, { method: "DELETE" });
        closeDrawer();
        route();
      }
    });
    body.querySelector("[data-act=status]")?.addEventListener("change", async (e) => {
      await api(`/prospects/${id}`, { method: "PUT", body: { emailStatus: e.target.value, email: fields() } });
      toast(`Marked ${e.target.value}`);
      runCheck(); // updates the sent-today count
    });
  }

  // The next nudge for someone who got the pitch and went quiet. Drafted here, sent by you.
  async function followupCard(box, id) {
    if (!box) return;
    let f;
    try { f = await api(`/prospects/${id}/followup`); } catch { return; }
    const sent = f.sent || [];
    if (!f.due) {
      if (!sent.length && !f.dueAt) return;
      box.style.display = "";
      box.innerHTML = `<h2>Follow-ups</h2>${sent.map((x) => `<p class="sub" style="margin:0;color:var(--muted)">Follow-up ${x.n} sent ${ago(x.sentAt)}</p>`).join("")}
        ${f.dueAt ? `<p class="sub" style="margin:6px 0 0;color:var(--muted)">Follow-up ${f.n} is due ${new Date(f.dueAt).toLocaleDateString()}.</p>` : ""}`;
      return;
    }
    box.style.display = "";
    box.innerHTML = `<div class="row" style="justify-content:space-between"><h2 style="margin:0">Follow-up ${f.n} is due</h2><span class="pill blue">${f.n === 1 ? "Gentle nudge" : "Last note"}</span></div>
      <label>Subject</label><input data-ff="subject" value="${esc(f.subject)}">
      <label>Message</label><textarea data-ff="body" rows="9">${esc(f.body)}</textarea>
      <div class="row" style="margin-top:12px">
        <button class="btn" data-fa="copy">Copy</button>
        <a class="btn primary" data-fa="mailto" href="#">Open in my email app ↗</a>
        <button class="btn" data-fa="sent">I sent it</button>
      </div>
      <p class="sub" style="color:var(--muted);margin:10px 0 0">Reply in the same thread as your first email if you can, so it lands with the pitch. Two follow-ups max, then we stop.</p>`;
    const v = (k) => box.querySelector(`[data-ff=${k}]`).value;
    box.addEventListener("click", async (e) => {
      const act = e.target.closest("[data-fa]")?.dataset.fa;
      if (!act) return;
      if (act === "copy") copy(`Subject: ${v("subject")}\n\n${v("body")}`, "Follow-up copied");
      if (act === "mailto") {
        e.preventDefault();
        location.href = `mailto:${encodeURIComponent(f.to)}?subject=${encodeURIComponent(v("subject"))}&body=${encodeURIComponent(v("body"))}`;
      }
      if (act === "sent") {
        await api(`/prospects/${id}/followup`, { method: "POST", body: { subject: v("subject") } });
        toast(`Follow-up ${f.n} marked sent`);
        followupCard(box, id);
      }
    });
  }

  // ------------------------------------------------------------ clients
  async function clients() {
    const bots = await api("/bots?kind=client");
    view.innerHTML = `
      <div class="page-head"><div><h1>Client chatbots</h1><p>Chatbots installed on paying clients' websites.</p></div></div>
      <div class="card" style="margin-bottom:18px"><h2>New client chatbot</h2>
        <form id="new-bot" class="row">
          <input name="url" placeholder="Client website, e.g. smiledental.com" style="flex:2;min-width:220px" required>
          <input name="name" placeholder="Business name (optional)" style="flex:1;min-width:160px">
          <button class="btn primary">Build chatbot</button>
        </form>
        <p class="sub" style="color:var(--muted);font-size:13px;margin:8px 0 0">We read their whole site, train the assistant on it and write the greeting and buttons. Takes about a minute.</p>
      </div>
      ${bots.length ? `<div class="table"><table><thead><tr><th>Client</th><th>Plan</th><th>Knowledge</th><th>Conversations</th><th>Leads</th><th></th></tr></thead><tbody>
        ${bots.map((b) => `<tr class="click" data-id="${b.id}">
          <td><div class="row" style="gap:10px"><span style="width:14px;height:14px;border-radius:4px;background:${esc(b.color)}"></span><div><b>${esc(b.businessName)}</b><div class="sub">${esc(b.siteUrl)}</div></div></div></td>
          <td>${b.planName ? `${esc(b.planName)}<div class="sub">${b.billing === "paused" ? "paused" : b.billing === "trial" ? "trial" : usd(b.monthly) + "/mo"}</div>` : `<span class="sub">Not set</span>`}</td>
          <td>${b.pagesIndexed} pages${b.products ? ` · ${b.products} products` : ""}<div class="sub">${ago(b.lastCrawledAt)}</div></td>
          <td>${b.conversations}</td><td>${b.leads}</td>
          <td style="text-align:right"><a class="btn small" href="/demo/${b.id}" target="_blank" onclick="event.stopPropagation()">Test ↗</a></td></tr>`).join("")}
      </tbody></table></div>` : `<div class="card empty">No client chatbots yet.</div>`}`;

    $("#new-bot").addEventListener("submit", async (e) => {
      e.preventDefault();
      const btn = e.target.querySelector("button");
      btn.disabled = true;
      btn.textContent = "Reading their site…";
      try {
        const bot = await api("/bots", { method: "POST", body: { url: e.target.url.value, name: e.target.name.value } });
        toast("Chatbot ready");
        await route();
        botDrawer(bot.id);
      } catch (err) {
        toast(err.message);
        btn.disabled = false;
        btn.textContent = "Build chatbot";
      }
    });
    view.querySelectorAll("tr[data-id]").forEach((tr) => tr.addEventListener("click", () => botDrawer(tr.dataset.id)));
  }

  async function botDrawer(id) {
    if (!status) await refreshStatus(); // plan list comes from the offer
    const b = await api(`/bots/${id}`);
    const c = b.contact || {};
    const body = openDrawer(`
      <h2>${esc(b.businessName)}</h2>
      <div class="sub" style="color:var(--muted)">${esc(b.siteUrl)} · ${b.pagesIndexed} pages${b.catalog ? ` and ${b.catalog.count} products` : ""} learned ${ago(b.lastCrawledAt)}</div>
      <div class="stats" style="margin-top:16px">
        <div class="stat"><span>Conversations</span><b>${b.stats.conversations}</b></div>
        <div class="stat"><span>Leads</span><b>${b.stats.leads}</b></div>
        <div class="stat"><span>Lead rate</span><b>${b.stats.conversionRate}%</b></div>
        ${b.catalog ? `<div class="stat"><span>Added to cart</span><b>${b.stats.addToCarts}</b><small>${esc(b.stats.cartValueText)}</small></div>` : ""}
      </div>
      ${b.catalog ? `<div class="card" style="margin-bottom:14px">
        <h2>Store catalog</h2>
        <p style="margin:0 0 10px;color:var(--muted)">${esc(b.catalog.summary)} Source: ${esc({ "shopify-feed": "Shopify product feed", "woocommerce-api": "WooCommerce store", "page-data": "product data on their pages" }[b.catalog.source] || b.catalog.source)}, updated ${ago(b.catalog.updatedAt)}. Visitors can add to cart from the chat${b.catalog.source === "page-data" ? " page (opens the product)" : ""}.</p>
        <div class="table"><table><thead><tr><th>Product</th><th>Price</th><th>Stock</th><th>Shown</th><th>Added</th></tr></thead><tbody>
        ${b.catalog.topProducts.map((p) => `<tr><td><a href="${href(p.url)}" target="_blank" rel="noopener">${esc(p.name)}</a></td><td>${esc(p.price)}${p.was ? ` <s style="color:var(--muted)">${esc(p.was)}</s>` : ""}</td><td>${p.in_stock === false ? '<span class="pill">Sold out</span>' : p.in_stock === true ? "In stock" : "–"}</td><td>${p.shown}</td><td>${p.added}</td></tr>`).join("")}
        </tbody></table></div>
      </div>` : ""}
      ${b.kind === "client" ? `<form class="card" id="billing-form" style="margin-bottom:14px">
        <h2>Plan and billing</h2>
        <div class="grid2">
          <div><label>Plan</label><select name="plan">${(status?.offer?.tiers || []).map((t) => `<option value="${esc(t.id)}" ${t.id === (b.plan || "receptionist") ? "selected" : ""}>${esc(t.name)} (${esc(t.price)})</option>`).join("")}</select></div>
          <div><label>Custom price/mo <small>blank = plan price</small></label><input name="monthly" type="number" min="0" step="1" value="${b.monthly || ""}"></div>
          <div><label>Status</label><select name="billing">${["active", "trial", "paused"].map((x) => `<option ${x === (b.billing || "active") ? "selected" : ""}>${x}</option>`).join("")}</select></div>
          <div><label>Client since</label><input name="clientSince" type="date" value="${esc(b.clientSince || "")}"></div>
          <div><label>Contact name</label><input name="contactName" value="${esc(b.contactName || "")}"></div>
          <div><label>Lead alerts and reports go to</label><input name="notifyEmail" type="email" value="${esc(b.notifyEmail || "")}"></div>
        </div>
        <div class="row" style="margin-top:12px"><button class="btn primary">Save plan</button></div>
      </form>
      <div class="card" id="report-card" style="margin-bottom:14px">
        <div class="row" style="justify-content:space-between"><h2 style="margin:0">Monthly report</h2><input type="month" data-r="month" style="width:auto"></div>
        <p class="sub" style="color:var(--muted);margin:6px 0 0">The email that shows them what they're paying for: chats, leads, after-hours help, top questions. Send it on the 1st; clients who see results keep paying.</p>
        <div data-r="out"></div>
      </div>` : ""}
      <div class="card" style="margin-bottom:14px">
        <h2>Install on their website</h2>
        <p style="margin:0 0 10px;color:var(--muted)">Paste this one line before <code>&lt;/body&gt;</code> (WordPress: “Insert Headers and Footers” plugin; Wix: Settings → Custom Code; Squarespace: Code Injection → Footer; Shopify: theme.liquid).</p>
        <div class="code">${esc(b.snippet)}</div>
        <div class="row" style="margin-top:10px"><button class="btn" data-act="copy-snippet">Copy snippet</button><a class="btn" href="${href(b.demoUrl)}" target="_blank">Test it ↗</a><button class="btn" data-act="recrawl">Re-learn website</button></div>
      </div>
      <form class="card" id="bot-form">
        <h2>Settings</h2>
        <div class="grid2">
          <div><label>Business name</label><input name="businessName" value="${esc(b.businessName)}"></div>
          <div><label>Assistant name</label><input name="botName" value="${esc(b.botName)}"></div>
        </div>
        <label>Greeting</label><input name="greeting" value="${esc(b.greeting)}">
        <label>Quick-reply buttons <small>one per line</small></label><textarea name="quickReplies" rows="3">${esc((b.quickReplies || []).join("\n"))}</textarea>
        <label>What the assistant knows about the business <small>(auto-written; edit freely)</small></label><textarea name="summary" rows="5">${esc(b.summary)}</textarea>
        <label>Extra instructions <small>e.g. “Always offer the free consultation.” “Never quote prices.”</small></label><textarea name="instructions" rows="3">${esc(b.instructions)}</textarea>
        <div class="grid2">
          <div><label>Phone</label><input name="phone" value="${esc(c.phone)}"></div>
          <div><label>Email</label><input name="email" value="${esc(c.email)}"></div>
          <div><label>Address</label><input name="address" value="${esc(c.address)}"></div>
          <div><label>Hours</label><input name="hours" value="${esc(c.hours)}"></div>
          <div><label>Booking link</label><input name="bookingUrl" value="${esc(c.bookingUrl)}"></div>
          <div><label>Brand color</label><input name="color" type="color" value="${esc(b.color)}" style="height:42px;padding:4px"></div>
          <div><label>Position</label><select name="position"><option ${b.position === "right" ? "selected" : ""}>right</option><option ${b.position === "left" ? "selected" : ""}>left</option></select></div>
          <div><label>Allowed domains <small>comma separated; blank = any</small></label><input name="allowedOrigins" value="${esc((b.allowedOrigins || []).join(", "))}"></div>
        </div>
        <label><input type="checkbox" name="teaser" ${b.teaser ? "checked" : ""} style="width:auto"> Pop up a greeting after 6 seconds</label>
        <label><input type="checkbox" name="leadCapture" ${b.leadCapture ? "checked" : ""} style="width:auto"> Capture leads (name, phone, email)</label>
        <label><input type="checkbox" name="branding" ${b.branding ? "checked" : ""} style="width:auto"> Show “Powered by Web Associates”</label>
        <div class="row" style="margin-top:16px;justify-content:space-between"><button class="btn primary">Save</button><button type="button" class="btn danger" data-act="delete">Delete chatbot</button></div>
      </form>
      ${b.siteUrl ? `<div class="card" id="seo-card" style="margin-top:14px"><h2>SEO</h2><p class="sub" style="color:var(--muted);margin:0">Loading…</p></div>` : ""}
      ${b.topQuestions.length ? `<div class="card" style="margin-top:14px"><h2>Top questions</h2><div class="qs">${b.topQuestions.map((q) => `<div><span>${esc(q.q)}</span><b>${q.count}</b></div>`).join("")}</div></div>` : ""}
      <div class="card" style="margin-top:14px"><h2>Pages it learned from</h2><div style="max-height:220px;overflow:auto;font-size:13px">${b.indexedPages.map((p) => `<div><a href="${href(p.url)}" target="_blank" rel="noopener">${esc(p.title || p.url)}</a></div>`).join("") || "None"}</div></div>`);

    seoCard(body.querySelector("#seo-card"), "bots", id);
    if (b.kind === "client") {
      body.querySelector("#billing-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        const f = e.target;
        await api(`/bots/${id}`, { method: "PUT", body: {
          plan: f.plan.value, monthly: f.monthly.value ? Number(f.monthly.value) : 0, billing: f.billing.value,
          clientSince: f.clientSince.value, contactName: f.contactName.value, notifyEmail: f.notifyEmail.value,
        } });
        toast("Plan saved");
      });
      const rc = body.querySelector("#report-card");
      const monthIn = rc.querySelector("[data-r=month]");
      const last = new Date(new Date().getFullYear(), new Date().getMonth() - 1, 1);
      monthIn.value = `${last.getFullYear()}-${String(last.getMonth() + 1).padStart(2, "0")}`;
      const loadReport = async () => {
        const r = await api(`/bots/${id}/report?month=${encodeURIComponent(monthIn.value)}`);
        const n = r.numbers;
        rc.querySelector("[data-r=out]").innerHTML = `
          ${n.conversations ? "" : `<div class="banner" style="margin:12px 0 0">No chats this month. Before sending, open their site and check the chat bubble shows up (the snippet may be missing).</div>`}
          <div class="stats" style="margin-top:12px"><div class="stat"><span>Chats</span><b>${n.conversations}</b></div><div class="stat"><span>Leads</span><b>${n.leads}</b></div><div class="stat"><span>After hours</span><b>${n.afterHours}</b></div></div>
          <label>To</label><input data-rf="to" value="${esc(r.to)}">
          <label>Subject</label><input data-rf="subject" value="${esc(r.subject)}">
          <label>Message</label><textarea data-rf="body" rows="12">${esc(r.body)}</textarea>
          <div class="row" style="margin-top:12px"><button class="btn" data-ra="copy">Copy</button><a class="btn primary" data-ra="mailto" href="#">Open in my email app ↗</a></div>`;
      };
      monthIn.addEventListener("change", loadReport);
      rc.addEventListener("click", (e) => {
        const act = e.target.closest("[data-ra]")?.dataset.ra;
        if (!act) return;
        const v = (k) => rc.querySelector(`[data-rf=${k}]`).value;
        if (act === "copy") copy(`Subject: ${v("subject")}\n\n${v("body")}`, "Report copied");
        if (act === "mailto") { e.preventDefault(); location.href = `mailto:${encodeURIComponent(v("to"))}?subject=${encodeURIComponent(v("subject"))}&body=${encodeURIComponent(v("body"))}`; }
      });
      loadReport();
    }
    body.addEventListener("click", async (e) => {
      const act = e.target.closest("[data-act]")?.dataset.act;
      if (act === "copy-snippet") copy(b.snippet, "Snippet copied");
      if (act === "recrawl") {
        e.target.disabled = true;
        e.target.textContent = "Reading…";
        try {
          const r = await api(`/bots/${id}/recrawl`, { method: "POST" });
          toast(`Learned ${r.pagesIndexed} pages`);
          seoCard(body.querySelector("#seo-card"), "bots", id);
        } catch (err) { toast(err.message); }
        e.target.disabled = false;
        e.target.textContent = "Re-learn website";
      }
      if (act === "delete" && confirm(`Delete the ${b.businessName} chatbot and all its conversations?`)) {
        await api(`/bots/${id}`, { method: "DELETE" });
        closeDrawer();
        route();
      }
    });
    $("#bot-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target;
      await api(`/bots/${id}`, {
        method: "PUT",
        body: {
          businessName: f.businessName.value,
          botName: f.botName.value,
          greeting: f.greeting.value,
          quickReplies: f.quickReplies.value.split("\n").map((s) => s.trim()).filter(Boolean),
          summary: f.summary.value,
          instructions: f.instructions.value,
          contact: { phone: f.phone.value, email: f.email.value, address: f.address.value, hours: f.hours.value, bookingUrl: f.bookingUrl.value },
          color: f.color.value,
          position: f.position.value,
          allowedOrigins: f.allowedOrigins.value.split(",").map((s) => s.trim()).filter(Boolean),
          teaser: f.teaser.checked,
          leadCapture: f.leadCapture.checked,
          branding: f.branding.checked,
        },
      });
      toast("Saved. Live on their site now");
    });
  }

  // ------------------------------------------------------------ conversations
  async function conversations() {
    const rows = await api("/conversations");
    view.innerHTML = `
      <div class="page-head"><div><h1>Conversations</h1><p>Every chat across all websites (latest 200).</p></div></div>
      ${rows.length ? `<div class="table"><table><thead><tr><th>Website</th><th>First message</th><th>Messages</th><th>Lead</th><th>When</th></tr></thead><tbody>
      ${rows.map((c, i) => `<tr class="click" data-i="${i}"><td><b>${esc(c.businessName)}</b><div class="sub">${esc((c.page?.url || "").replace(/^https?:\/\//, "").slice(0, 50))}</div></td>
        <td>${esc(c.messages.find((m) => m.role === "user")?.text?.slice(0, 90) || "")}</td><td>${c.messages.length}</td>
        <td>${c.leadId ? `<span class="pill ok">Lead</span>` : ""}</td><td>${ago(c.updatedAt)}</td></tr>`).join("")}
      </tbody></table></div>` : `<div class="card empty">No conversations yet. Open a test page and say hi.</div>`}`;
    view.querySelectorAll("tr[data-i]").forEach((tr) => tr.addEventListener("click", () => {
      const c = rows[tr.dataset.i];
      openDrawer(`<h2>${esc(c.businessName)}</h2><div class="sub" style="color:var(--muted)">${esc(c.page?.url || "")} · ${new Date(c.createdAt).toLocaleString()}</div>
        <div class="chat">${c.messages.map((m) => `<div class="msg ${m.role}">${esc(m.text)}${m.products?.length ? `<div style="margin-top:6px;font-size:12.5px;opacity:.8">🛍 Showed: ${m.products.map((p) => esc(p.name)).join(", ")}</div>` : ""}${m.rating ? ` ${m.rating === "up" ? "👍" : "👎"}` : ""}</div>`).join("")}</div>${(c.events || []).length ? `<div style="margin-top:12px;color:var(--muted);font-size:13px"><b>Shopping activity:</b> ${c.events.map((e) => esc(e.text)).join(" · ")}</div>` : ""}`);
    }));
  }

  // ------------------------------------------------------------ leads
  async function leads() {
    const rows = await api("/leads");
    view.innerHTML = `
      <div class="page-head"><div><h1>Leads</h1><p>People who left their details through a chatbot.</p></div>
        <a class="btn" href="/admin/api/leads?format=csv">Download CSV</a></div>
      ${rows.length ? `<div class="table"><table><thead><tr><th>Who</th><th>For</th><th>Needs</th><th>Status</th><th>When</th></tr></thead><tbody>
      ${rows.map((l) => `<tr><td><b>${esc(l.name)}</b><div class="sub">${l.phone ? `<a href="tel:${esc(l.phone)}">${esc(l.phone)}</a> ` : ""}${l.email ? `<a href="mailto:${esc(l.email)}">${esc(l.email)}</a>` : ""}</div></td>
        <td>${esc(l.businessName)}<div class="sub">via ${esc(l.source)}</div></td><td>${esc(l.need)}</td>
        <td><select data-lead="${l.id}" style="width:auto">${["new", "contacted", "won", "lost"].map((s) => `<option ${s === l.status ? "selected" : ""}>${s}</option>`).join("")}</select></td>
        <td>${ago(l.createdAt)}</td></tr>`).join("")}
      </tbody></table></div>` : `<div class="card empty">No leads yet.</div>`}`;
    view.querySelectorAll("select[data-lead]").forEach((s) => s.addEventListener("change", async () => {
      await api(`/leads/${s.dataset.lead}`, { method: "PUT", body: { status: s.value } });
      toast("Updated");
    }));
  }

  // ------------------------------------------------------------ offer
  async function offer() {
    await refreshStatus();
    const o = status.offer;
    view.innerHTML = `
      <div class="page-head"><div><h1>Offer &amp; setup</h1><p>What every pitch offers. Edit prices in <code>src/offer.js</code>.</p></div></div>
      <div class="offer" style="margin-bottom:18px">
        <div class="card"><div class="sub" style="color:var(--muted)">The hook</div><h2 style="margin:4px 0">${esc(o.free.name)}</h2><div class="price">${esc(o.free.price)}</div><ul>${o.free.includes.map((i) => `<li>${esc(i)}</li>`).join("")}</ul></div>
        ${o.tiers.map((t) => `<div class="card"><div class="sub" style="color:var(--muted)">Upsell</div><h2 style="margin:4px 0">${esc(t.name)}</h2><div class="price">${esc(t.price)}</div><ul>${t.includes.map((i) => `<li>${esc(i)}</li>`).join("")}</ul></div>`).join("")}
      </div>
      <div class="card">
        <h2>Setup</h2>
        <p><b>Claude:</b> ${status.ai.enabled ? `connected (${esc(status.ai.model)})` : `not connected. Run <code>ant auth login</code> on this machine or set <code>ANTHROPIC_API_KEY</code> in <code>.env</code>, then restart.`}</p>
        <p><b>Public address:</b> <code>${esc(status.publicUrl)}</code>. Install snippets and preview links use this; set <code>PUBLIC_URL</code> to your real domain when you deploy.</p>
        <p><b>Lead alerts:</b> set <code>LEAD_WEBHOOK_URL</code> (Zapier, Make, or a Slack webhook) to get every lead instantly.</p>
        <p style="margin-bottom:0"><b>Agency name in emails:</b> ${esc(status.agency.name)}${status.agency.sender ? `, signed by ${esc(status.agency.sender)}` : `. Set <code>AGENCY_SENDER_NAME</code> so drafts are signed with your name.`}</p>
      </div>`;
  }

  // ------------------------------------------------------------ boot
  api("/status").then(start).catch(() => showLogin());
})();
