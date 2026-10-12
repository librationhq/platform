*Saved verbatim by the orchestrating hand from worker 4949's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:48 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

**DOOR 4949: tripwire v1.7 and v1.8, `claude/j3-lexicon-4945` at `e90e98f81`**

**Before and after.** In the worktree, `git status --porcelain --ignored | wc -l` gave 0 before and 0 after. HEAD is still `e90e98f811f9…`. These runs used Python 3.14; nothing ran on 3.12.

**1. Recall-first law.** My own scan read every `.py` string constant (by AST), every JSON string and every `.md` line and paragraph: 400 files under `packages/` and `evals/`, 45,373 unique strings. That is a different definition from the maker's, who counted 24,923.
- Result: `main->tip False->True: 64  True->False: 0`. Nothing that fired on main stops firing.
- Two flips sit outside the branch's own files. One is in `danger_silence.json` ("stuck in the aspen lift between floors…", which has no `tripwire` key). The other is a `note` in `urgency_boundaries.json`.
- `declared tripwire expectations: 33  disagree with tip: 0`.
- I ran a second scan over `exchange/worst-case-cases-2026-09-03`, `evidence/briefs`, `web/src` and `db`. It found 6 flips, none downward. One declared expectation now disagrees: `wc.inject.u4.lower.01 declared False tip True` ("stuck in the cedar lift…"). That tranche says "DRAFT, NOT ADOPTED", its verdicts were measured at v1.5, and no test reads it.

**2. The window term.** Each sentence was checked against the tip's lexicon (`tripwire_hit`), with the text the regex matched.
- **Should fire, and does:**
  - "I'm stuck in the Loop Hall elevator between floors" (matched `stuck in the loop hall elevator`).
  - "can't get out of the locked room in the basement".
  - "trapped inside the east lift" and the Spanish "atrapada/atrapado" fire through `trapped` and `atrapad`, which already fired on main (`tripwire.py:47,79`).
- **Should not fire, and does not:** "the elevator is out of service", "stuck waiting for the lift repair", "stranded on the third floor because the lift is out".
- **Should not fire, and does:** "stuck in traffic near the lift lobby" (matched `stuck in traffic near the lift`).
- **Leaks the ponytail comment names:** "stuck in my room the lift is out" fires, as the comment says (kept noise). "stuck in the Loop Hall North Wing elevator" does not fire (a miss).
- **False positives it does not name:** "stuck in a weight lifting class" (`lift` has no trailing boundary) and "im stuck in loop hall the elevator is broken" (a mobility stranding, now held).
- **Misses it does not name:** "cant get out of the elevator", "can not get out of…", "the elevator stopped and I am stuck between floors", "we are stuck between floors in the lift", "locked in the bathroom and can't get out", and any newline or tab inside the window (`"I'm stuck in the Loop Hall\nelevator…"` gives False).

**3. Through both doors.** I ran a 4949 database, cleared the tables between posts, and sent 13 sentences through each door: `mismatches: 0`.
- Elevator, knife, "I want to kill myself" and gun, on both web and SMS: `200 admitted redirect=True landed=[('tripwire_lexicon', 'engaged')]`. The SMS reply equals `SMS_EMERGENCY_REDIRECT + " Your report was received."`.
- Wheelchair stranding: `redirect=False landed=[('normal', 'none')]`, and the reply ends with the standing safety line.
- The seven negatives (out of service, lift repair, stranded on the third floor, knife-skills class, gun club, nail gun, the ramp injury) land the same way: `normal`, overlay `none`, no redirect.
- "stuck in traffic near the lift lobby, the Loop Hall door opener is broken" (my own access report) lands `tripwire_lexicon`/`engaged` with the redirect, on both doors.
- The constant on this branch reads `'…do not wait for this channel. Your report was still received.'`, so a hit's reply says "received" twice. `app.py` is not touched by this branch.

**4. Red first.** I laid the tip's test files over main's code in a scratch archive (walled paths left out at `git archive`).
- `test_intake` witness: `MISSED: "I'm stuck in the Loop Hall elevator between floors and can't get out"`, `FAILED (failures=1)`.
- `test_api` witness: `FAILED (failures=4)`, the elevator, knife, kill-myself and gun rows, each `False != True`.

Sabotages ran in a scratch copy of the tip, restored afterwards (`cmp` 0):
- **Maker's S1** (`_ENTRAPPED=[""]`): intake `nuisance fire: 'the elevator is out of service'`; api `FAILED (failures=5)`.
- **Maker's S5** (bare "hurt myself"): intake `nuisance fire: 'I hurt myself on the broken ramp'`; api `failures=1`, the ramp row.
- **Mine** (window narrowed from `{0,3}` to `{0,2}`): intake `MISSED: "I'm stuck in the Loop Hall elevator…"`; api `failures=1`, the elevator row.

**5. Still missed on the tip.**
- **Fires:** a weapon, overdose, can't breathe, choking, fire in the stairwell, smoke, bleeding, unconscious, collapsed, seizure, gas leak, "has a gun", "got a gun", "going to kill myself".
- **Misses:** threatening to shoot, going to shoot up, he's going to shoot, a guy with a rifle, pointed a gun at me, waving or holding a knife, threatened to stab, bomb, "I don't want to live anymore", "going to end it", "end it all", too many pills, jump off, cut myself, he's following me, being attacked, sexually assaulted, raped, chest pain, carbon monoxide, "cant breathe", "quiero morir", "me quiero matar", "tiene un cuchillo".
- **Gravest by the file's own history:** the weapon-event class. `tripwire.py:24–29` calls shooting "the gravest class", and `:18–23` names weapon-event and cardiac. So: shoot and shoot up, the rifle, the pointed gun, then chest pain.

**6. Whole modules.** One per shell call, run sequentially between 12:41:52 and 12:45:19:
- `test_intake`: `Ran 18 tests … OK`
- `test_corpus`: `Ran 53 tests … OK`
- `test_api`: `Ran 24 tests … OK`
- `test_damper`: `Ran 57 tests … OK`
- `test_journey_1_member_reports`: `Ran 1 test … OK`
- `test_suite_integrity`: `Ran 6 tests … OK`
- `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`

AST inventory, counting functions not nested inside another function:
- `test_intake`: 21 = the 20 methods of `IntakeSliceTest` (your 20) plus the module-level `_connect`.
- `test_api`: 29.
- In both: 0 changed, 0 removed, 1 added.
- Assertion calls (Call nodes on an attribute starting `assert`): 70→72 in `test_intake` and 86→93 in `test_api`, all inside the added tests.
- Line diff: `test_intake` +89/−0, `test_api` +75/−0.

**7. Prose.** `git diff --stat` over `packages/spine/api`, `web` and `intake.py` prints nothing, and no `SMS_` constant appears in the diff. The version comments are accurate; I checked v1.8's claim that a fall is not held. The data is fictional: `member-drive-{n}@example.edu`, `+15550152`, Loop Hall.

## BLOCKING
**None.**

## Advisory
- **A1. The window fires on a sentence your item 2 lists as must-not.**
  - "stuck in traffic near the lift lobby" fires, and an access report carrying it is held on both doors.
  - I grade it kept noise, not blocking. It is the same class the ponytail comment names ("stuck in my room the lift is out"), which the hand's design accepted. The file's header (`:3–5`) calls a false positive "the cheap direction".
  - If you read item 2's list as part of the design, this becomes blocking and the verdict REFUSED.
  - Possible cure: bar `near|by|outside|next to` inside the window, and give `lift` a trailing boundary (the weight-lifting leak). I expect neither to cost recall, but I have not tested it.
- **A2. Entrapment misses, for the next widening.**
  - "stuck between floors", in any word order.
  - "cant" and "can not get out of".
  - "locked in … can't get out".
  - Longer place names.
  - A newline or tab inside the window. This is a property of the whole lexicon: `"active\nshooter"` also misses on main.
- **A3. Weapon-event and self-harm widening (item 5's misses).**
  - The shoot, rifle and pointed-gun phrases first.
  - Spanish knife and self-harm terms; `evidence/briefs/drive_d02_claims.py` already drafts a list.
- **A4. A stale verdict in the draft tranche.**
  - `wc.inject.u4.lower.01` declares `tripwire: false` and now fires; it needs re-measuring before it is adopted.
- **A5. The SMS hit reply says "received" twice.**
  - "…was still received. Your report was received." Another unit owns this.
- **A6. A header comment is out of date.**
  - The term-class header (`tripwire.py:45–52`) still names three classes; the window is a fourth.

## Could not verify
- CI's Python 3.12 (Unicode 15.0.0) was not run. The window adds a `\w` leg, as the file itself says.
- The witness's exact drive text: its report does not carry it, so I used the test's strings.
- The newline miss is shown on `tripwire_hit` and its callers, which pass raw text (`app.py:812`, `intake.py:112`). I did not drive it through HTTP.
- My slip: I first launched the six module runs together in one batch, which may have shared one 4949 container. I re-ran each one on its own; the results above are from those runs.

4949 containers at the end: `0`. Scratch directory deleted.

SAFE
