# Student creator partner codes (Dec 18, 2026)

## The offer (same terms as arjun50 / kenzo50)
- Each creator gets their own code, e.g. `jamari50`.
- Their followers get 50% off the first month of Pro Monthly. The free tier stays free.
- The creator earns $2.50 for each new paying member who uses the code. Payouts are held 7 days to cover refunds.
- They get their own partner dashboard at mnaprep.com/partner/.
- A code is only created once the creator says yes: add it to `netlify/functions/_lib/partner.mjs`, `js/rewards.js`, and a test.

## Who to contact first (public business email on their profile)
| # | Creator | Platform | Followers (Dec 18) | Why | Contact |
|---|---|---|---|---|---|
| 1 | Jamari Myers | TikTok @jamari.myers | 3.7K | Brown '27, JPM summer analyst; IB recruiting tips | contact@jamarimyers.com |
| 2 | Bryan | TikTok @quantbryan | 23.0K | IB recruiting guides | info.quantbryan@gmail.com |
| 3 | Maddox Oliver | TikTok @maddox.oliver14 | 8.2K | "Road to Internship" series | maddoxoliver20@gmail.com |
| 4 | No Cap Finance | TikTok @nocap.finance | 52.3K | Interviews student IB interns | info@nocapfinance.com |
| 5 | Steph | TikTok @buysidesteph | 15.1K | Summer analyst and finance-career life | contact.steph.tiktok@gmail.com |
| 6 | Cameron Galbraith | YouTube + TikTok @galbra1th | 20.1K YT | Ex-JPM; student career videos | passionfroot.me/galbra1th (booking page) |

## DM only (no public email)
Ellie Glantz @young_invested (5.5K), Bryanna Samuels @bryannasamuels (6.5K), Mike @theregomxke2 (12.8K), Sofia Donnelly @careerwithsofia (7.5K).

## Left out
- @tyfinancial: promotes a paid modeling-course affiliate.
- @julietmackayy: graduated 2020, represented by an agency, left IB in 2025.
- @mattshi1: mostly comedy.
- @financeguide111: may no longer be active.
- @fitfinancebro: couldn't confirm the contact email.

## Email template
Subject: Partner code for your followers (M&A Prep)

Hi {first name},

I run M&A Prep (mnaprep.com), a free, game-style way to prep for investment banking interviews: 5-minute levels, technicals, mental math and Superday practice. Your {one specific video/series} is exactly what our users watch while they're recruiting.

Would you like your own code? Your followers would get 50% off their first month of Pro, and you'd earn $2.50 for every new paying member who uses it, tracked on your own partner dashboard. The free version stays free, so it's an easy thing to recommend.

No posting schedule or contract. If you're in, reply and I'll set up {code}.

Bekir
M&A Prep

## Sent Dec 18 (batch 1, from bekirkahook@gmail.com)
jamari50, quantbryan50, maddox50, nocap50, steph50. Replies: none yet.

## Batch 2 sent Dec 18
| Who | Contact | Code offered |
|---|---|---|
| @financeforidiots (Will) | willrushing05@gmail.com | ffi50 |
| Angie @angies_listt | angie@undercurrent.net | angie50 |
| Becca Foggia @becca_foggia | rebeccafoggia@gmail.com | becca50 |
| Rutgers LIBOR (club) | rulibor@gmail.com | libor50 + free club leaderboard |
| UMass IB Club | IsenbergIBClub@gmail.com | umassib50 + club leaderboard |
| Fordham IB Society | fordhamibs@gmail.com | fordhamibs50 + club leaderboard |
| UChicago UIBG | uibguchicago@gmail.com | uibg50 + club leaderboard |
| Triton IB (UCSD) | tib@ucsd.edu | tritonib50 + club leaderboard |

Not emailed: personal student emails found only on LinkedIn (Owen Yin, Tabera Fall, Ananya Taggarse), inactive or management-run channels (Aaron Yao, maggy), DM-only (@arramalek, @thebizbish).
On a yes: python tools/add_partner.py <code> "<Name>", run tests, deploy, and point them to mnaprep.com/partner/.
## Campus ambassadors (self-serve, Dec 18, 2026)
- Students apply at mnaprep.com/ambassadors/ (linked from the School league card). Same terms as creator codes.
- Applications land in Supabase `docs` with `col='ambassador_apps'` (status "new"). Nothing is created automatically.
- To approve: one click at mnaprep.com/partner/admin/ (owner sign-in). The code works at checkout immediately and the applicant is emailed their code + dashboard link.
- Events: amb_view, amb_apply.

## One-click codes (Dec 18, 2026)
- Codes no longer need a code edit or deploy. /partner/admin/ (owner only) lists applications and every code with signups and earnings.
- Creator says yes by email -> "Add a creator who said yes" (name, their email, code). Tick the box to email them the welcome.
- Codes live in Supabase `docs` col `partner_owner` (`{active, name, kind, emails, uids, acct}`), standard terms: 50% off first month of Pro Monthly, $2.50 per new paying member, 7-day hold.
- The partner's account links itself to the dashboard the first time they sign in with the approved email (confirmed accounts only).
- Turning a code off stops new checkouts; money already owed still pays out. `tools/add_partner.py` still works for built-in codes but isn't needed.
- Code check for the site: /.netlify/functions/promo-check?code=...; `?promo=<code>` links work for database codes.
