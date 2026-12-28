# Act 2 episodes 12-20, pre-written + pre-voiced Dec 27, 2026 (Bekir: "Voice series episodes").
# Beats from ../STORYLINE.md; tone from ../../godsquad/VOICE.md. Narration <= 300 chars (BIBLE).
import json, os, sys
V = {"narr": "CJlEMfhTiz6ruIfdcWB8", "jake": "TX3LPaxmHKxFdv7VOQHJ", "chloe": "3T3dPoABJjGZZAI1eif7",
     "tyler": "rPMkKgdwgIwqv4fXgR6N", "priya": "dmWfLQZJq7wNPv9WmtiM", "maya": "WQfV3AbwBvtoJeK7QJz3",
     "dad": "8vYCG1Q6bAbJWXdRuCIr", "grandma": "5u41aNhyCU6hXOcjPPv0"}
EPS = [
 (12, "on-cycle", "POV: your whole analyst class has a dentist appointment.",
  "Monday, eight a.m. Every phone in the bullpen lights up. Private equity season. The memo: take a job before eighteen months, you're fired. So nobody is looking. Barely settled in its habitat, the herd is already scouting the next one.",
  [("jake", "Chloe. That's your third dentist appointment this week."), ("chloe", "I have a lot of teeth.")],
  "what's the most obvious excuse you've used to skip class?"),
 (13, "details", "POV: you find out why you're not on the deal.",
  "A new pitch kicks off. His name isn't on the email. Some moments in the wild are observed in silence. Six oh two a.m. A thumbs-up from Dad. He almost calls.",
  [("tyler", "People remember page forty-seven. Details, man."), ("jake", "Cool. Cool cool cool.")],
  "what's one mistake you still think about?"),
 (14, "tyler", "POV: your boss's bonus hits at six a.m.",
  "Nobody quits before the bonus hits. This one waited exactly four minutes. The MD asks for the deck first. He sends it. Then he leaves. Occasionally, a member of the herd simply... walks away.",
  [("tyler", "This has been great. I'm going to go stand in the sun now."), ("jake", "Is he... allowed to do that?")],
  "how fast would you quit after your bonus hit?"),
 (15, "two-jobs", "POV: you're doing two jobs now.",
  "Five twelve. Four forty-seven. Three thirty. Alarm not set. The eighty-hour cap has an exception for live deals. All deals are live. Version eighty-one, final final. Sunday with Maya, missed. Then the next. The analyst has adapted. He no longer requires sleep. Or, it seems, joy.",
  [("chloe", "You look like a ghost."), ("jake", "A ghost with two jobs.")],
  "what's the least sleep you've survived on?"),
 (16, "live-deal", "POV: your mom calls on a Wednesday.",
  "She never calls on a Wednesday. He runs, the markup still in his hand. The E R. The model is still open. Maya drove two hours off a night shift, still in scrubs. When the nest is threatened, the young return. Some faster than others.",
  [("grandma", "Doctor, do you know anything about printers?"), ("jake", "Nothing! It's nothing. Hi, doctor."), ("maya", "Hey. I've got her.")],
  "what's the worst moment work ever interrupted?"),
 (17, "the-silence", "His dad asked him one question. He couldn't answer.",
  "Three a.m. A hospital tray. A comps table. The elder wakes up and watches. The elder asks the question the young one has been avoiding.",
  [("jake", "It's comps. You value a company by looking at its neighbors."), ("dad", "Like houses on a street. Got it."), ("dad", "I drove twenty-five years so you wouldn't have to do something you don't love. Do you love it?")],
  "would you do your major if it paid nothing?"),
 (18, "covered", "POV: you think you're getting fired.",
  "Behind the frosted glass, a thunderstorm moves across the savanna. The bullpen pretends to type. He braces to be fired. Nothing happens. File history: every comment turned. Every deck sent. By Priya. The pack, it turns out, protects its own. Quietly.",
  [("jake", "Priya, I don't know how to thank..."), ("priya", "Don't make me regret it."), ("jake", "Noted. Forever.")],
  "who's covered for you when you messed up?"),
 (19, "lock-in", "POV: you built the best model of your life.",
  "Every page market-refreshed. Every logo aligned to the pixel. Pizza count: twenty-three. Mastery, in this species, looks a lot like not blinking. One broken link. Chloe fixes it. Says nothing.",
  [("jake", "Tab three is my favorite. Don't tell tab four."), ("chloe", "You owe me one.")],
  "who's the friend who quietly saves you?"),
 (20, "face-time", "POV: you run Valentine's like a deal.",
  "Every comment turned by five forty-seven. At six, he stands up before the VP. The herd witnesses an extinct behavior. Dinner is a little burnt. The smoke alarm applauds. For one night, the analyst returns to his natural habitat: her. Midnight. The buzz.",
  [("jake", "Dessert is on the timeline. Slide four."), ("maya", "Go.")],
  "rate my Valentine's 1-10"),
]
bad = [(n, len(nar)) for n, _, _, nar, _, _ in EPS if len(nar) > 300]
if bad: sys.exit(f'narration over 300 chars: {bad}')
if '--write' in sys.argv:
    for n, slug, hook, nar, lines, q in EPS:
        d = f'ep{n}-{slug}'; os.makedirs(d, exist_ok=True)
        json.dump({"ep": n, "slug": slug, "hook_card": hook, "narration": nar,
                   "lines": [{"who": w, "voice_id": V[w], "text": t} for w, t in lines],
                   "narrator_voice_id": V["narr"], "caption_question": q,
                   "status": "pre-written + pre-voiced Dec 27 by HERMES (Bekir ask). KUBRICK: shot list, stills, build, ratchet as usual; rewrite freely if a better joke lands (then record again)."},
                  open(f'{d}/script.json', 'w'), indent=1)
print('ok', len(EPS), 'episodes; narration chars', [len(e[3]) for e in EPS])
