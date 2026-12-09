# Growth division wiring

Scheduled tasks made from a cloud session can't carry connectors, so each run fires into a persistent home session that holds the account's connectors (Gmail, Supabase, Exa).

| Run | Home session | Scheduled task | When (America/New_York) | Who runs |
|---|---|---|---|---|
| Outreach | session_018SnaHv174f49tp1fNqr7TS | trig_01QkMxfKhVYPXfhM8WUTJSV5 | Mon-Fri 12:03 PM | PROMETHEUS -> PEITHO (replies, bumps, sends) + ARTEMIS (refill) |
| Site | session_018SnaHx8NRc9Ggbu6zv5iJq | trig_013xKyStqhWSkQjdh9KmkSYY | daily 1:17 AM | PROMETHEUS -> HELIOS every night, NIKE Tue/Fri, DEMETER Mon/Thu |

The site run lands before the 4:00 AM batched deploy, so a staged fix ships the same night.
Every run: read `LAW.md`, top of `LOG.md`, write a LOG entry, append one line to `../runs.log`. Silent: nothing to Bekir.

Run #1 of both homes started Dec 9, 6:20 PM ET (outreach: target list + reply sweep, no sends; site: wall leak fix staged before the 4 AM deploy). First scheduled fires: site Dec 10 1:17 AM ET, outreach Thu Dec 10 12:03 PM ET.
