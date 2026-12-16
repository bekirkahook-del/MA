# 2026-12-15 ATHENA v2: "Jake said Harvard beats Wharton" (gs-ivy-ranked): POSTED (bar now 80)

- **Made:** 25.8 s vertical, Liam voice, 10 library stills + 1 new (frozen-finger-raised), our own typed cards (#1 Wharton, T-6 Cornell, HARVARD MBA-only, 2 OF 8 IVIES, PRINCETON · BROWN).
- **Facts checked (U.S. News 2027 UG business via P&Q):** Penn (Wharton) #1; Cornell (Dyson) T-6; only Penn + Cornell of 8 Ivies ranked; Harvard MBA-only; Princeton/Brown no business school. All on-screen numbers matched.
- **QA:** first build 22.5 s failed qa.py E2 (<25 s) after voice tightening -> tighten {max_gap 0.55, keep 0.42}, tail 0.8 -> 25.8 s, vstudio + qa.py ALL PASS. Audio -14.0 LUFS, -2.4 dBTP.
- **Critic:** round 1 = 90, round 2 (after fix round) = **82** -> held at the old 100 bar; Bekir set the bar to 80 the same evening -> scheduled.
- **Round-2 defects:** "2 OF 8 IVIES have an undergrad business program" overstates (fact = 2 are *ranked*); hoodie colour + room change across library stills (navy vs slate, 3 sets); clips reused (shocked-on-bed x3, squint x2, smug x2, laugh = end card); asleep on "That's the list", laughing on CTA after being wrong; IVY LEAGUE card over face at 7 s; end card static ~2.9 s; boxed vs plain caption style.
- **Credits:** voice 193 + still 229 = 422.
- **Post ids:** TikTok 470452615 (9:20 PM ET), IG REEL 470454769 + FB REEL 470454796 (9:30 PM ET). Hosted on Higgsfield cloudfront. Caption line changed to "no undergrad business school" (critic flagged "program" as overstated).
- **Improve:** library stills are not one consistent set (outfit + room drift) and reuse is forced because the lib is thin per emotion -> every round a fresh critic flags C3/reuse. See REEVALUATIONS 2026-12-15 ATHENA.
