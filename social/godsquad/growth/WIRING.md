# Growth division wiring

Scheduled tasks made from a cloud session can't carry connectors, so each run fires into a persistent home session that holds the account's connectors (Gmail, Supabase, Exa).

| Run | Home session | Scheduled task | When (America/New_York) | Who runs |
|---|---|---|---|---|
| Outreach | (filled below) | (filled below) | Mon-Fri 12:03 PM | PROMETHEUS -> PEITHO (replies, bumps, sends) + ARTEMIS (refill) |
| Site | (filled below) | (filled below) | daily 1:17 AM | PROMETHEUS -> HELIOS every night, NIKE Tue/Fri, DEMETER Mon/Thu |

The site run lands before the 4:00 AM batched deploy, so a staged fix ships the same night.
Every run: read `LAW.md`, top of `LOG.md`, write a LOG entry, append one line to `../runs.log`. Silent: nothing to Bekir.
