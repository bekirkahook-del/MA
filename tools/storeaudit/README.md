# Store Auditor + outreach (Dec 8, 2026)

1. Put store URLs in a text file, one per line.
2. `node tools/storeaudit/audit.mjs stores.txt` → `out/audit.csv`, worst stores first.
3. Email only stores with score >= 3, using their real issues (issue_1..3). Never invent problems.

## Sending rules (same law as the mnaprep bots)
- Send from a **separate** Gmail that Bekir creates himself (Claude does not create accounts).
- Real name, real offer, no fake "Shopify Expert" title, no implying you work for Shopify.
- Every email needs the opt-out line and a mailing address (US CAN-SPAM).
- New inbox: 10/day for week 1, 20/day week 2, never over 40/day. One email + at most one bump per store.
- Mon-Fri, 9am-4pm ET only.
- Anyone who says stop goes on `suppressed.txt` forever.

## Template
Subject: {{store_name}}: {{issue_count}} quick fixes I noticed

Hi {{store_name}} team,

I took a look at {{store}} and noticed a few things that are probably costing you sales:

- {{issue_1}}
- {{issue_2}}
- {{issue_3}}

I fix exactly this kind of thing for small Shopify stores. {{offer_one_line}}.
Want me to send a free 1-page write-up of the fixes?

{{your_name}}

---
Not interested? Reply "stop" and I won't email again.
{{mailing_address}}
