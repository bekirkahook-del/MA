# Web Associates AI Receptionist

An AI chat assistant that Web Associates installs on client websites, plus a prospecting engine that **rebuilds a business's website for free with the assistant already on it** and writes a specific, personal pitch email for you to send.

## What's in the box

| Part | What it does |
|---|---|
| **Chat widget** (`public/widget.js`) | One `<script>` line on any site (WordPress, Wix, Squarespace, Shopify, custom). Streams answers instantly, shows the source page for each answer, captures leads, has Call / Book / Callback buttons, a proactive greeting, 👍/👎 ratings, dark mode, full-screen on phones, keyboard and screen-reader support. Isolated in a shadow DOM, so it never breaks the client's styles. |
| **Brain** (`src/ai.js`) | Claude answers **only from the client's own website** (crawled and indexed), stays on-brand, steers toward booking or a call, and saves a lead the moment a visitor shares a name plus phone or email. |
| **Shopping assistant** (`src/catalog.js`) | For online stores, the assistant knows every product: name, price, sale price, sizes/colors and stock. Visitors describe what they need ("rain boots under $160", "a gift for my dad who camps") and get 1-4 picks as **product cards with photo, price and an Add to cart button**. On Shopify and WooCommerce sites the item goes **straight into the visitor's real cart without leaving the chat**, followed by a Checkout button. It knows which product page the visitor is on and what's already in their cart, suggests one genuinely useful add-on (boots → socks, not more boots), and is honest about sold-out sizes and things the store doesn't sell. Catalogs come from Shopify's product feed, WooCommerce's store API, or the product data on the store's own pages (Squarespace, Wix, BigCommerce, custom). |
| **Prospect pipeline** | Paste a list of businesses. **No website → skipped.** Has a website → we read it, learn what they do, spot concrete problems (no mobile support, no online booking, 2019 copyright, missing Google description…), build a modern replacement site with the assistant installed, and draft a personal email with the preview link. **Nothing is ever emailed automatically**: you review, edit and send each one. |
| **Dashboard** (`/admin`) | Prospects (status, problems found, email draft, "preview opened 3×" tracking), client chatbots (settings, install snippet, re-learn site, store catalog with which products get shown and added), every conversation with its shopping activity, leads (with CSV export), **sales from chat** (products recommended, product clicks, add-to-carts and their value, checkout clicks), and the offer. |

## Run it

Needs Node 22+.

```powershell
cd web-associates-ai
npm install
copy .env.example .env
npm start
```

Open http://localhost:8787/admin and sign in with `ADMIN_PASSWORD` from `.env`. While it's still the default (`change-me`), the dashboard only opens from the computer running the server, and the server refuses to start if `PUBLIC_URL` is a public address.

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
   The **Pre-send check** under the draft re-runs as you type. It sends nothing. It flags what got earlier outreach blocked:
   - recipient domains that don't exist or can't receive mail, school addresses, and no-reply addresses
   - links copied out of Gmail/Outlook (Google redirect links), with a one-click **Fix copied links**
   - localhost or `http` links, and link shorteners
   - numbers, caps or spam phrases in the subject, unfilled placeholders, and a missing opt-out line or postal address
   - sending pace: more than `DAILY_SEND_LIMIT` (default 25) marked sent today from one address, or bursts of 3 or more in 10 minutes
   - near-identical copies of emails already sent today
   The **SEO** card scores their current site (0-100) the way we audit our own sites: HTTPS, title and meta description, H1, mobile tag, canonical, social cards, business structured data, FAQ data, sitemap.xml, robots.txt (including whether it blocks AI search), llms.txt, alt text, thin pages, speed. The pitch email mentions the biggest gap in plain words.
   The new site ships with the same SEO kit as ours: a "Name | Service in City" title, a meta description under 160 characters, canonical URL, social cards, structured data (the specific business type like `Dentist` or `Store`, with address, hours, services, FAQ and products), plus downloadable `robots.txt` (welcomes Google and AI search), `sitemap.xml`, `llms.txt` and the finished `index.html`. Preview pages are `noindex` so they never compete with the client's real site.
4. The table shows when they open the preview link. That's your cue to follow up.
   **Follow-ups** are drafted for you: the first 3 days after the pitch, the last 4 days after that, then we stop. The first one changes depending on whether they opened the preview; the last names their biggest SEO gap. The **Overview** lists who's due, people who opened the preview first. Send it yourself and press **I sent it** (it counts toward the daily limit).
5. Every preview ends with a **"Keep this site. It's free."** section: the prospect picks the free site, AI Receptionist or Growth and leaves their name, email or phone. You get a 🎉 card on the prospect, a "Do these today" item on the Overview, and a message on `AGENCY_WEBHOOK_URL` (or `LEAD_WEBHOOK_URL`). Set `PAY_LINK_RECEPTIONIST` / `PAY_LINK_GROWTH` to a Stripe Payment Link and they can start paying on the spot. The site you hand over (the downloaded `index.html`) never includes this section.
6. When they say yes: **They said yes → make client**. The preview's assistant becomes a real client chatbot, with the plan, contact name and email from their claim. Install the snippet on their live site (or put the new site live for them).

## Keeping clients (and the money coming in)

- **Overview** opens with monthly revenue (MRR and per year), claims waiting to go live, and the pipeline: pitches sent, preview opened, claimed or won.
- Each client has **Plan and billing**: plan, an optional custom price, active / trial / paused, client since, and where lead alerts and reports go. Paused and trial clients don't count toward revenue.
- Each client has a **Monthly report** draft: chats, questions answered, how many came in after hours, the leads by name, cart adds, top questions, questions the assistant is getting better at, and their SEO score. Clients on the base plan get a one-line Growth upsell. If a month had no chats, it warns you to check the snippet before sending. Send it on the 1st: clients who see what they're paying for keep paying.

Prices and wording live in `src/offer.js` (currently free site + **AI Receptionist $149/mo** or **Growth $299/mo**; these are placeholders, set your own).

**Before sending cold email:** follow CAN-SPAM (US) and your local rules. Use your real name and business address, an honest subject line, and honor every "not interested" right away. Send personally and in small batches, not as a mass blast.

**Clients get SEO too.** Each client chatbot has an SEO card: an audit of their live site (refreshed on **Re-learn website**) and a kit to install: head tags and structured data to paste into their homepage, plus `robots.txt`, `sitemap.xml` and `llms.txt` for their site root.

## Why this beats the off-the-shelf bots

| | Intercom Fin | Tidio Lyro | Chatbase | **Web Associates** |
|---|---|---|---|---|
| Pricing | Per resolution (~$0.99 each) plus seats | Tiers capped by AI-chat count | Tiers capped by message count | **Flat monthly**: busy months don't cost more |
| Setup | Client sets it up | Client sets it up | Client uploads content | **Done for them**: we read their site and install it |
| Answers | From their help center | From their FAQ | From uploaded docs | From their **whole website**, with a link to the source page |
| Leads | Add-ons / workflows | Separate flows | Basic | **Built into the conversation**, instant webhook alerts |
| Selling | Separate product | Separate product | Basic | **Finds products, shows cards, adds to the real cart in the chat**, and reports the cart value it drove |
| Website | Not included | Not included | Not included | **A free modern website** to go with it |

## Deploying

**Render (set up for you):** `render.yaml` is a Render Blueprint on the **free plan**. In Render choose **New → Blueprint**, pick this repo and branch, set the Blueprint file path to `web-associates-ai/render.yaml`, and fill in what it asks for (`PUBLIC_URL`, `ADMIN_PASSWORD`, `ANTHROPIC_API_KEY`, `DATABASE_URL`, your name and address). Free servers sleep after 15 minutes without visitors; the first visit after that takes 30-60 seconds.

**Data:** set `DATABASE_URL` and everything is saved in Postgres (Supabase) instead of `data/*.json`, in a private `web_associates.records` table that only the `wa_app` login can read. Without it, data is saved in local files (fine on your own computer, lost on free hosts that restart).

Any other Node host works too (Railway, Fly.io, a VPS). Set `PUBLIC_URL` to your real `https://` address, since install snippets and preview links use it, and set a strong `ADMIN_PASSWORD`. Data lives in `data/*.json`: put it on a persistent disk and back it up. Don't set `ALLOW_LOCAL_CRAWL` in production.

If the server sits behind a reverse proxy or load balancer, set `TRUST_PROXY=1` so rate limits see visitors' real addresses (leave it unset otherwise). `CHAT_EFFORT` (default `low`) trades reply speed for depth.

For lead alerts, set `LEAD_WEBHOOK_URL` to a Zapier/Make hook (text or email the client) or a Slack incoming webhook.

## Testing locally

With `ALLOW_LOCAL_CRAWL=1` in `.env`, three fictional sites are served so you can test without touching any real business:

- `/sample-business/`: an old-style dentist site (service business). Add `Bright Smile Family Dentistry, http://localhost:8787/sample-business/` as a prospect.
- `/sample-shop/`: "Trailhead Outfitters", a Shopify-style store with a product feed, sizes, sale prices, sold-out items and a working cart.
- `/sample-store/`: "Copper Kettle Coffee", a store that only has product data on its pages.

Checks (server running in dev mode):

```
ALLOW_LOCAL_CRAWL=1 node test/catalog-check.mjs   # crawl both stores, 24 product-search checks
node test/ssrf-check.mjs                          # private network addresses are refused
node test/deliverability-check.mjs                # pre-send check flags the patterns that got emails blocked
ALLOW_LOCAL_CRAWL=1 node test/seo-check.mjs       # SEO audit and kit (server running)
node test/review-fixes-check.mjs                  # regressions from the PR review (password, links, crawl crashes, lead save)
node test/sales-check.mjs                         # follow-up timing and wording, monthly reports, revenue, claim offer
node test/chat-check.mjs                          # real shopping conversation (uses Claude credits)
```
