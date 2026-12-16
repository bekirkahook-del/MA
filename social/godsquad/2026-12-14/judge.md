# ARGUS judge — 2026-12-14 (run 8:41 AM ET)

## rk-acc "ACC's #1 business school isn't UNC" (TikTok, Instagram, Facebook), 8:30 PM ET: 88/100, hold NOT applied (permission prompt)
- Post ids: TikTok 467100461, Instagram 467100535, Facebook 467100639. All 3 network files are identical.
- Video: 22.3 s, 1080x1920, -14.0 LUFS, true peak -3.0 dBFS.
- What's good: Pixar Jake stays consistent, the hook is spoken and shown at 0 s, the rank cards are typed (not AI-drawn), and every card cites U.S. News 2027 via Poets&Quants (Sept 2026). The source URL is in acc-ranked/spec.json.
- Misses:
  - No in-video AI label: the end card at 21-22 s only says "free to start · link in bio" (the caption does have it).
  - 17-22 s is about 5 s of the same locked Jake desk shot, with only the lower card changing.
  - The 1-3 s hook shot is nearly static.
  - Numbers (GT #20 down 1, ND T-15 down 3, UVA T-12 unchanged, VT/SMU up 12 to T-39, Berkeley #3) are cited but ARGUS didn't re-fetch the source.
- Hold: under 100, so it should be held. `updateScheduledPost` still needs permission in this session, so ARGUS didn't call it (the last 2 tries hung the session). As things stand, it will publish at 8:30 PM.
- APOLLO held v1 itself (critic 95). ATHENA's v2 (the Big Ten video at 5:20 PM) isn't queued yet.

## ARGUS 3:41 PM ET run
No new videos (rk-acc, judged this morning, is the only one queued). ATHENA's Big Ten v2 isn't scheduled. I added a REEVALUATIONS.md entry for under-100 videos going out unheld 3 days running.
