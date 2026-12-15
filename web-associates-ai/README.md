# Web Associates AI Receptionist

An AI chat assistant that Web Associates installs on client websites, plus a prospecting engine that **rebuilds a business's website for free with the assistant already on it** and writes a specific, personal pitch email for you to send.

## What's in the box

| Part | What it does |
|---|---|
| **Chat widget** (`public/widget.js`) | One `<script>` line on any site (WordPress, Wix, Squarespace, Shopify, custom). Streams answers instantly, shows the source page for each answer, captures leads, has Call / Book / Callback buttons, a proactive greeting, 👍/👎 ratings, dark mode, full-screen on phones, keyboard and screen-reader support. Isolated in a shadow DOM, so it never breaks the client's styles. |
| **Brain** (`src/ai.js`) | Claude answers **only from the client's own website** (crawled and indexed), stays on-brand, steers toward booking or a call, and saves a lead the moment a visitor shares a name plus phone or email. |
| **Prospect pipeline** | Paste a list of businesses. **No website → skipped.** Has a website → we read it, learn what they do, spot concrete problems (no mobile support, no online booking, 2019 copyright, missing Google description…), build a modern replacement site with the assistant installed, and draft a personal email with the preview link. **Nothing is ever emailed automatically**: you review, edit and send each one. |
| **Dashboard** (`/admin`) | Prospects (status, problems found, email draft, "preview opened 3×" tracking), client chatbots (settings, install snippet, re-learn site), every conversation, leads (with CSV export), and the offer. |

## Run it

Needs Node 22+.

```powershell
cd web-associates-ai
npm install
copy .env.example .env
npm start
```

Open http://localhost:8787/admin and sign in with `ADMIN_PASSWORD` from `.env` (default `change-me`: change it).

**Connect Claude** (without it the app runs in a basic demo mode): run `ant auth login` once on the machine (browser sign-in to a Claude Console account), **or** put `ANTHROPIC_API_KEY=sk-ant-...` in `.env`. Restart. The dashboard's sidebar shows "Claude connected".

> Claude Opus 5.5 is the default (`CLAUDE_MODEL` in `.env`). Chat runs at low effort for speed. Requests use the API's server-side refusal fallback (`fallbacks: "default"`), so a declined request is retried on a fallback model instead of failing.

## Installing on a client's website

1. Dashboard → **Client chatbots** → paste their URL → **Build chatbot** (about a minute: it reads the whole site and writes the greeting and buttons).
2. Click the client → **Copy snippet** → paste before `</body>`:
   - **WordPress**: plugin "WPCode" / "Insert Headers and Footers" → Footer
   - **Wix**: Settings → Custom Code → Body end, all pages
   - **Squarespace**: Settings → Advanced → Code Injection → Footer
   - **Shopify**: Online Store → Themes → Edit code → `theme.liquid`, before `</body>`
3. Open **Test it ↗** and ask a few real questions. Add owner rules under *Extra instructions* ("Never quote implant prices; offer the free consult").
4. Each chatbot is locked to the client's domain (*Allowed domains*), so nobody can copy the snippet onto another site.

When the client's site changes, click **Re-learn website**.

## The prospect playbook (free site → paid assistant)

1. **Prospects** → paste businesses, one per line: `Name, website, email, contact name`.
2. Each row moves through *Reading site → Building site → Ready*. Businesses without a website are skipped. Sites that turn away automated readers are flagged for you to look at by hand: we don't work around them.
3. Open a ready prospect: read the problems we found, open the free site, edit the email if needed, then **Open in my email app** (or copy). Mark it **sent**.
4. The table shows when they open the preview link. That's your cue to follow up.
5. When they say yes: **They said yes → make client**. The preview's assistant becomes a real client chatbot. Install the snippet on their live site (or put the new site live for them).

Prices and wording live in `src/offer.js` (currently free site + **AI Receptionist $149/mo** or **Growth $299/mo**; these are placeholders, set your own).

**Before sending cold email:** follow CAN-SPAM (US) and your local rules. Use your real name and business address, an honest subject line, and honor every "not interested" right away. Send personally and in small batches, not as a mass blast.

## Why this beats the off-the-shelf bots

| | Intercom Fin | Tidio Lyro | Chatbase | **Web Associates** |
|---|---|---|---|---|
| Pricing | Per resolution (~$0.99 each) plus seats | Tiers capped by AI-chat count | Tiers capped by message count | **Flat monthly**: busy months don't cost more |
| Setup | Client sets it up | Client sets it up | Client uploads content | **Done for them**: we read their site and install it |
| Answers | From their help center | From their FAQ | From uploaded docs | From their **whole website**, with a link to the source page |
| Leads | Add-ons / workflows | Separate flows | Basic | **Built into the conversation**, instant webhook alerts |
| Website | Not included | Not included | Not included | **A free modern website** to go with it |

## Deploying

Any Node host works (Render, Railway, Fly.io, a VPS). Set `PUBLIC_URL` to your real `https://` address, since install snippets and preview links use it, and set a strong `ADMIN_PASSWORD`. Data lives in `data/*.json`: put it on a persistent disk and back it up. Don't set `ALLOW_LOCAL_CRAWL` in production.

For lead alerts, set `LEAD_WEBHOOK_URL` to a Zapier/Make hook (text or email the client) or a Slack incoming webhook.

## Testing locally

With `ALLOW_LOCAL_CRAWL=1` in `.env`, a fictional old-style dentist site is served at `/sample-business/`. Add `Bright Smile Family Dentistry, http://localhost:8787/sample-business/` as a prospect to run the whole pipeline without touching anyone's real site.
