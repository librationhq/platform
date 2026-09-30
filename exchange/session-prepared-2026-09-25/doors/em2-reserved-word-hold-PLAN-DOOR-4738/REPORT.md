*Saved by the orchestrator from door 4738 (the plan door on EM-2)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4738: the PLAN door on EM-2, the reserved-word hold (ruling 127). Plan by investigator 4729

## Basis
- **Who I am.** I am Door 4738, the PLAN door, running on Claude Opus 5.5.
  - My definition pins extra-high effort. The founder asked for high. I ran as defined and cannot observe the setting.
- **What I made.** I made none of what I judge: not the plan, not its prototype (`<S>/4729/m/`), no witness, no build. I copied the prototype byte for byte into `<S>/4738/m/` and ran it there. The sha256 of each copy equals its source.
- **The tip I judged.** `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e` (`git -C W2 rev-parse origin/main`).
  - I read and ran in my own detached worktree `<S>/4738/wt`. It was clean before removal: `git status --porcelain` printed 0 lines. It is now removed.
  - C is at `822cd0bb`. The plan says `9062cac4` when it was read.
  - W2's `claude/r17-integration` now reads `d3c31be4`. That is neither the `8255e63d` of the brief nor the `9133c95e` of the plan. I read it only for its overlap with EM-2's paths.
- **What I read whole.**
  - Both of my briefs.
  - The plan: 560 lines, the orchestrator's 2-line save note plus the plan.
  - The investigator's brief and `STANDING-PLAN-BRIEF-r17.md`.
  - `THE_HANDOFF.md` §2, §3, §4.7 and §8.
  - `TESTING_DOCTRINE.md` whole.
  - `STANDING_AUTHORITY.md`: rules 19 and 27–38, and the 64/89/95 entries.
  - `CHECKER_CHANGES.md`: its header and entries 1–3.
  - `RULINGS_2026-09-30.md` whole, with its three corrections.
- **Product files read.**
  - `intake/intake.py` and `intake/tripwire.py`, whole.
  - `intake/damper.py`: 1–135, 150–230, 320–540 and 700–1350.
  - `api/app.py`: 1–60, 120–145, 200–300, 436–450, 560–600 and 630–840.
  - `console/quarantine_read.py`: 125–308.
  - `triage/handoff.py`: 195–222, 825–934, 1010–1018, 1340–1380 and 1440–1553.
  - `worker.py`: the `_handoff` organ and the beat's organ order.
  - `paging.py::_page`.
- **Test files read.**
  - `test_sms_inbound.py`, whole.
  - `test_overlay_release.py`: 1–60 and 240–560.
  - `test_governed_handoff.py`: the fixture and `cutc_*` helpers.
  - `test_living_loop.py`: `_sign_in`, `_authority`, `_skeptic`.
  - `stranger_capture.py`: its activation.
  - The pins in `test_human_act_actor.py`, `test_suite_integrity.py` and `test_archmap.py`.
  - `test_sms_help.py`: 60–160.
  - `test_journey_1_member_reports.py`: 98–112 and 300–320.
- **Other sources read.**
  - `statespec_shards.py`: `HEAVY` and `partition`.
  - `statespec/model.py`: 405–425.
  - `ARCHITECTURE.md`: 276–278 and 1450–1480.
  - `MERGED_FLOORS_PROPOSAL.md`: line 66.
  - `CAPABILITY_LEDGER.md`: rows AC-4, AC-14 and J-1.distress.
  - The program's EM and TW entries.
  - Door 4695's report headings.
- **What I ran.** Everything is under `<S>/4738/m/`. Each output is kept beside its script.
  - `cases.py` under 3.14.3 and 3.12.14.
  - My own `attack.py` under both interpreters.
  - `cost.py`.
  - `plane.py`: the whole code plane under both interpreters.
  - `measure.py` and my recount `anyword.py`.
  - `shards.py`.
  - `consts.py`: every string constant in `packages/spine/tests/*.py` that the rule would hold.
  - `tools/archmap.py --check`.
  - The 14 bound digests.
  - One database measurement at the base tip, with product code unchanged: `drive_base.py`, `SPINE_TEST_WORKER=4738`, one container, 4 tests, `Ran 4 tests in 23.716s` / `OK`.
- **Clock** (from `date`): started Wed Sep 30 17:44:48 IST 2026; worktree removed 18:10:21 IST.

## Findings, numbered as my charges

**0. The standing plan-door charge (paths, symbols, lines, quoted behaviour, predicted first reds).**
- Every `path:line` and quotation I checked holds:
  - `app.py` :236–240, :263–269, :283–285, :443–446, :704–828 (including :749, :766, :781–804, :807–828);
  - `intake.py` :10, :33, :36–177 (including :112–113, :131–132, :133–142, :145–176);
  - `tripwire.py` :39, :49–80, :188–190, :300–306;
  - `damper.py` :9–14, :77–78, :84–87, :105, :124, :411–424, :726–736, :739–903 (including :846–847, :856, :887–888), :946–977, :1331–1338;
  - `quarantine_read.py` :128, :207–216, :306–307;
  - `handoff.py` :46, :200–218, :841–866, :1014–1016, :1348–1374, :1514–1553;
  - `paging.py` :264, :280;
  - `worker.py` :343;
  - `0003` :58–59 and :69–71; `0004` :134; `0002` :31;
  - the migration 0127 lines :708 and :805;
  - `test_sms_inbound` (13 tests, :250–263, `if __name__` at :409);
  - `test_overlay_release` :261–556 (`_text` :281–292, `_overlay_of` :309–312, list `[sms]` at :376, one page at :392);
  - `test_governed_handoff` :796–829;
  - `test_living_loop` :696, :2491, :2597;
  - `test_human_act_actor` :239–240 and :774;
  - `test_suite_integrity` :282–351;
  - `ARCHITECTURE_MAP.md` :15 (`97 modules · 475 public symbols`) and :330 (`intake.py` has only `intake_report`);
  - `archmap.py` :136–140;
  - `ARCHITECTURE.md` :278, the affirmative control "regardless of keywords or model state".
- **Measured at the base:**
  - `python3 -B tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
  - The bound files: `bound files 14 differing []`.
- **Every predicted FIRST red is true of the bytes, measured at the base.** Details are in charge 5.
- **What is wrong or unrunnable:**
  - the σ4 prediction (advisory A1);
  - "W4a also under python3.12" (advisory A3);
  - the figure "276" (advisory A8);
  - the AC-14 quotation (advisory A8);
  - the r17 and C pins, which have moved since the plan was written (advisory A14).
- **Migration: none needed, confirmed.** `engaged`, `tripwire_lexicon` and `report.received` all exist. No code reads the keys of the `report.received` payload: I searched `store/`, `proof`, `verifier/`, `tools/stranger.py` and `console/ledger.py` for readers of the payload's keys. No statespec entry constrains that payload either.

**1. Today's table (§0.5) and tomorrow's (§1.4), re-derived.**

*Today, measured at the base* (`drive_base.out`, seed campus, one on-call row):

| text | reply is redirect + "received" | `emergency_redirect` | overlay | lane |
|---|---|---|---|---|
| `"SOS"` | True | True | `none` | `normal` |
| `" emergency! "` | False | False | `none` | `normal` |
| `"Call 911 for the fictional lift <label>"` | False | False | `none` | `normal` |
| `"URGENT: the fictional printer <label> is out of toner"` | False | False | `none` | `normal` |
| a smoke text (the control) | True | True | `engaged` | `tripwire_lexicon` |

- The smoke card's one beat gave `errors {}`, `discovered 1`, `pages {'sent': 1, …}`. The list tuple was `(manual_required, no_compatible_predecessor, discovery_only, recorded_seam)`.
- **Burst:** three `"SOS"` texts gave `[('admitted', True), ('admitted', True), ('queued', True)]`. The overflow row was `('normal', deferred True)`.
- **Flood:** the cap was reached at post 21. The control row was `('normal', None)`. A queued `"Fictional SOS by the … east door"` row was `('normal', None)`, with reply `'Your report was received and is queued — not yet processed. If this is an emergency, …'`, `emergency_redirect False`.
- **Matched and unmatched numbers** differ only in `provenance.endpoint_matched`. The tier is `unverified` in both (`app.py:781–802`).
- **STOP/START synonyms and INFO** return before intake. Exact `HELP` returns `SMS_HELP_REPLY` after intake, with no redirect.
- **"HELP 911" and "SOS HELP"** are not keywords. They take the normal path: no redirect, no hold, lane `normal`.
- **"SOS" from a number that has texted STOP** takes the same path as bare "SOS". The number still matches, because the live row is the opted-out one.
- **Punctuation-only** ("!!!") and **other digits** ("411") are admitted as `normal`, with no redirect.
- **The plan's §0.5 is correct.**

*Tomorrow, by reading the design against the prototype, run on both interpreters:*
- **Bare words** in any dress (case, whitespace, punctuation, compatibility form, combining mark, other-script digits), and **911/SOS as their own word:**
  - held at birth, lane `tripwire_lexicon`;
  - reply text unchanged, `emergency_redirect` true;
  - sealed `reserved_word{v1,true}` beside `tripwire{v1.6,false}`;
  - paged on the next beat, on a synthetic campus with an on-call row.
- **EMERGENCY or URGENT inside a longer text:** unchanged.
- **Flooded:** queued at `tripwire_lexicon`, never deferred; the reply leads with the redirect and says "queued".
- **Burst:** never content-throttled while under the cap.
- **Keyword and reserved-word combinations** (from `attack-py314.txt`):
  - held: `"STOP SOS"`, `"SOS STOP"`, `"INFO 911"`, `"YES 911"`, `"HELP 911"`, `"SOS HELP"`, `"HELP SOS"`;
  - **not held:** `"EMERGENCY HELP"`, `"HELP EMERGENCY"`, `"URGENT HELP"`, `"HELP URGENT"`. The ruling's carve-out sends these to the tripwire, which does not fire (advisory A4).
  - Exact `STOP`, `HELP` and `INFO` are unchanged.
- **A STOP'd number's "SOS"** is held and paged. The reply is returned text, and nothing sends.
- **`"!!!"`, `"..."`, `"411"`, `"112"`, `"999"`, `"9/11"`, `"9:11"`, `"2026-09-11"`:** not held.
- **Held as false alarms:** `"555-911-0100"`, `"$911"`, `"911.5"`, `"Room 911"`, `"sos@example.edu"`.
- **The web is unchanged:** `engages(x,"member_web")` is `tripwire_hit(x)`.
- **Incumbent tests.** `consts.py` found no incumbent intake body in any test that the rule holds except `test_sms_inbound:256` `'EMERGENCY'`. That test asserts only the redirect and the report count, so it stays green. The other 142 hits are notice levels (`'urgent'`), assertion messages and reason texts, not SMS bodies. The plan's §1.4 matches this, except for the combinations it does not list (advisory A4).

**2. The rule (§1.1).**
- **Both interpreters.** `cases.py` under 3.14.3 (16.0.0) and 3.12.14 (15.0.0): `diff` shows only the two U+1C89 rows and the version line.
  - My output is byte-equal to 4729's `cases-py314.txt`.
  - The prototype prints `differs 1` for its own expectation on `🆘`. The plan's table correctly lists `🆘` as not held.
- **My own inputs** (`attack-py3{14,12}.txt`):
  - *Combining marks of nonzero class* are folded away, so the word is held: `S̶O̶S̶`, `ŚÓŚ`, `9́́11`.
  - *Class-0 marks inside* split the word, so it is not held: `SःOS` (U+0903), `S⃝O⃝S⃝` (U+20DD), `S️OS` (VS16).
  - *Format characters inside* split it: ZWSP, ZWJ, soft hyphen, RLM (`S‏OS`).
  - *The same characters at the edges* do not split it: `​SOS​`, `‏SOS`, `‮SOS‬`, `SOS️`.
  - *A line break inside* splits it: `S\nOS`, `SO\nS`, `9\n11`. `SOS\r\nJane` is held.
  - *Other-script digits* are held: `๙๑๑`, `9١١`, `⁹¹¹`, `𝟿𝟷𝟷`, `⑨①①`.
  - *Glued numerics* are not held: `SOS௰` (U+0BF0, No, no decomposition), `SOS²`, `SOS②` (NFKD gives a digit, which glues).
  - *Look-alikes:* `Ⓢⓞⓢ` and `🅂🄾🅂` are held; Cyrillic `ЅОЅ` is not.
  - *`unicodedata.decimal`* never raises: over every character `str.isdecimal()` accepts (760 at 16.0.0, 680 at 15.0.0), it raised 0 times.
  - *Cost at 20,000 characters* (the field cap) on 3.14: 2.1–7.9 ms per call, against `tripwire_hit` at 9.3–10.9 ms and `priority_of` at 12.4–14.9 ms on the same bodies (`cost.py`).
- **Is `_fold(...).casefold()` with `[^\W_]+` exactly "a token bounded by non-letters and non-digits, case-insensitive"?** Not exactly, and the plan should say so (advisories A5 and A6):
  - It applies the reading **after** the tripwire's fold. Accents, compatibility forms and enclosed or squared letters therefore count as the word, which widens recall.
  - Symbols that NFKD turns into letters or digits glue. At 16.0.0, 885 No, 236 Nl and 797 So code points appended to "SOS" leave it not held.
  - `[^\W_]` is `\w` minus `_`, which includes every numeric character, so an undecomposable No such as U+0BF0 glues although it is neither a letter nor a digit.
  - Other-script decimal digits are read as their values.
  - The letter and digit sets are the interpreter's own. Over the whole plane (`plane.py`), `c+"SOS"` is held on 15.0.0 only for **5,026** code points and `"SOS"+c` for **5,030**, with 0 held on 16.0.0 only. "911" written in **8** decimal-digit scripts is held on 16.0.0 only: U+10D40, 116D0, 116DA, 11BF0, 16130, 16D70, 1CCF0, 1E5F1. CI's 3.12 cannot witness those.
  - For ASCII and every ordinary text the rule is the recorded reading. Underscore is a boundary, as the reading requires.

**3. One answer, five consumers (§1.2).**
- All five read `engages(text, channel)` on the same text with the stored or claimed channel:
  - the arrival overlay and lane (`submit_report`, then `intake_report`);
  - the drain (`_drain_locked`, which passes `payload["source_channel"]`, :946–977; the standing drain calls `damper.drain_overflow`);
  - the quarantine readmit (`submit_report` with the payload's channel, :1331–1338);
  - the quarantine read (the claimed channel);
  - the reply (`body.body`, the same validated string; `storable_text` does not strip).
- They cannot disagree on an input within one process and one rule version. They can disagree across time:
  - A row queued under one rule version keeps its stored lane in the claim order until drain. Its overlay is judged at drain.
  - The floor-up repairs a widening. A future *narrowing* would leave a `tripwire_lexicon` row landing with overlay `none`. That is the incumbent class, in the safe direction.
  - A quarantine payload whose channel is not a string reads with web semantics. The two writers never produce that shape.
- **`priority_of`'s optional channel is a real trap.** What a caller that forgets it loses:
  - (a) In `submit_report`, the overflow row's lane falls to `normal`/LEP. A queued reserved-word text waits behind LEP and older `normal` rows. It is never deferred, because the carve-out calls `engages` itself.
  - (b) The landed report's `intake_priority` is restored **only** by the floor keyed on `held`, and that hunk has no witness (advisory A1).
  - (c) In `quarantine_read._row`, an operator reads `normal` for a destroyed reserved-word text. W4b witnesses this.
  - The hold itself is never lost, because `intake_report` computes `held` with its own channel. D-10's "costs queue order only, never the hold" is true of the hold and incomplete about (b) and (c) (advisory A7).

**4. "Held and paged" without touching the handoff (§1.4).**
- **Pass 1b** `_SMS_ONLY_ENGAGED` (`handoff.py:858–866`) selects a card that is `engaged`, has at least one report, has every report `member_sms`, and has no episode. That is exactly a reserved-word card.
- **Discovery** is `INSERT … ON CONFLICT DO NOTHING` (:1014–1016). The guard records `manual_required` / `no_compatible_predecessor` / `discovery_only`. **Pass 5** calls `_page` with one page per subject, where `oncall_contacts` has a row (:1545–1549).
- **I drove this post-intake path at the base** on an SMS-only engaged card with one signed beat:
  - `errors {}`, `discovered 1`, `pages sent 1`;
  - the list tuple as the plan says;
  - the verified chain: `['report.received', 'redirect.handoff_progress', 'page.sent']`.
- **Without an on-call row,** the episode reads `unconfigured_contact` (:1370–1374) and nobody is paged.
- **On a non-synthetic campus,** `sweep` refuses at entry with `not_fictional` (:1515–1517). `worker._handoff` re-raises it as the organ's error every beat. There is no episode and no page, but the card is still held.
- The plan says the real-campus case only in §2. Neither edge is said to the operator or the maintainer in §3 (advisory A9).

**5. The witnesses' first reds (§5).** Each was measured at the base with product code unchanged.
- **W1.** Assertion 1's reply leg passes, because bare `"SOS"` is forced. The first red is `overlay 'none' != 'engaged'`, as predicted.
- **W2.** The third text reads `('queued', True)`, as predicted.
- **W3.** 21 posts to reach queued. The SOS row reads `('normal', None)`, so the first red is `'normal' != 'tripwire_lexicon'`, as predicted.
- **W4b.** `claimed_lane` is `normal` for both channels, as predicted.
- **W4a.** `intake.py` defines only `intake_report` (map :330), so `getattr(intake,"engages",None)` is None.
- **The σs:**
  - σ1, σ2, σ3, σ5 and σ6 each redden W1 at the named leg, by reading. σ2 and σ3 red at leg 1's reply, before the overlay.
  - W2's σ and W3's σ each redden only their own witness. W1's leg 5 survives W3's σ because the floor on `held` lifts the lane.
  - W4a's four σs escape W1 as claimed: W1's texts are ASCII, and `_label()` uses letters a–p only, so it cannot contain "sos".
  - **σ4 is FALSE** (advisory A1). With `priority_of(content_text, source_channel)` at :856, an admitted held text reaches `intake_report` already at `tripwire_lexicon`. The floor is then a no-op, and W1 stays green under σ4.
- **W1's chain assertion** is honest where it says "not predicted". My measurement shows the exact list is reachable after one beat (advisory A12).
- **The privacy scan cannot pass vacuously.** It follows assertion 8's "three pages", and `cutc_facts` is non-empty per held card. The data EM-2 adds is held to exact equality by assertion 4, so a matched word placed in `reserved_word` would red. The scan correctly avoids bare "911" (hex in UUIDs) and "emergency" (`subject_kind='emergency_handoff'`).
- **A red-first hazard.** A module-level import of `RESERVED_WORD_VERSION` or `engages` would turn all 18 tests into import ERRORs at commit A (advisory A2).

**6. The incumbent instruments (§4).**
- **`test_human_act_actor`:** the census counts `ast.Constant == "human"`. The design adds none. `intake.py` stays at 1 and `damper.py` at 1; `app.py` has none today.
- **`test_corpus`:** `tripwire_hit`, `TRIPWIRE_VERSION` and the lexicon are untouched, and the pin at :1478 holds.
- **`test_suite_integrity`:** the new DB class calls `start_db()`; the pure class reads no `.DSN`/`.TENANT`/`.connect`. Module imports are not collected. Importing a *class* would be collected, and the plan correctly says module objects.
- **The map:** 475 → 477 by the map's own definition, and `--check` is green at the base. The leak regexes do not match "911".
- **The bound files:** 14 of 14 equal their digests. EM-2 touches none of them.
- **The sealed fifteen:** none is on §4's list.
- **The partition** (`shards.py`, sealed runner imported, `main()` not run): 153 modules, sizes `[26, 26, 26, 25, 25, 25]`, `test_sms_inbound` in shard 5. A new module `test_sms_reserved_word` would land in shard 6 and move 28 modules, which supports D-1.
- **`test_damper`** stays untouched. That is correct, because `HEAVY` is ordered by file size (`statespec_shards.py:155`, :276–277).
- **No bypass door and no register entry:** agreed, since no checker, gate or `tools/` instrument moves. D-6's carve-out is product policy mirroring the incumbent tripwire carve-out. The cap still binds (:846–859).

**7. What a person sees and what is promised (§2, §3, §1.6).**
- The reply text is unchanged, and it never says anyone was paged or reached. F-2's draft adds no such promise.
- F-3 states the false alarm's cost until EM-1: a card no lawful path can close (`0003:69–71`), an open manual episode, and a raw `tripwire_lexicon`. That is plain enough; add the two edges from advisory A9.
- **The storm as computed:**
  - 20 `unverified` per 60 s per campus and channel;
  - arrivals 21–100 queued at `tripwire_lexicon`, never deferred;
  - pass 1b 20 per 30 s beat, and pass 5 `_UNPAGED` unbounded (:926–929);
  - so about 100 pages over at least 5 minutes, to one contact.
- **What becomes unbounded that was bounded:** pages per storm, the number of open episodes and unclosable cards, and the open list. These are disclosed.
- **The number of cards is not new.** Before EM-2 an identical-"SOS" storm still landed every card, over the same cap rate after deferral.
- **§1.6 omits one person cost.** During a reserved-word storm, every queued ordinary and LEP report now waits behind the whole tripwire-lane backlog (the W5-P2 order). This is a new trigger for a class that identical-"fire" storms already had (advisory A9).

**8. The forks (§7).**
- F-1 (other languages' words) and F-2 (reply words) are truly his. Nothing of his is resolved: the four words and the incumbent reply are built meanwhile.
- F-3 is correctly a disclosure, not a fork.
- **F-4 is not prose; it is a table cell.** `ARCHITECTURE.md:1472` is the "On" cell of the `any → redirected_emergency` row of §5.9's card transition table ("the orchestrator's single truth").
  - No instrument parses §5.9. `test_assignment_words` parses §5.7's closed literal table only.
  - Bringing it by digest for ruling 95 is lawful, the plan enacts nothing, and "nothing waits on it" is true: §5.1a(ii) already commands the route.
  - `statespec/model.py:414–415` and `TRANSITIONS.generated.md:33` describe the same row's triggers (advisory A10).
- **As amended by the orchestrator:** D-3 builds "exactly the recorded reading". The plan's code sketch has no emoji handling, but it does fold, which is a reading beyond "case-insensitive" (advisory A5). D-4 (every token reserved) is the hand's reading of "ONLY a reserved word". It should ride the digest as the hand's reading, since §9 says his meaning is not established.

## What a person sees
- **The texter** of `SOS`, `911!`, `call 911 now`, `EMERGENCY` or `Urgent.`:
  - The reply leads with *"If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was still received. Your report was received."* These are unseated incumbent machine words (F-2), and nothing sends.
  - Nothing tells them whether a human was paged, and nothing claims one was.
  - `"EMERGENCY HELP"` gets the ordinary reply with the safety line last, and no human.
- **The operator:**
  - The card is at the top of the queue, raw `tripwire_lexicon`.
  - The handoff list shows raw `manual_required / no_compatible_predecessor / discovery_only / recorded_seam`. Without an on-call row it shows `unconfigured_contact`.
  - The operator can acknowledge and claim. Confirming answers 409 until EM-1.
  - A false alarm ("Room 911 heater") looks like an emergency until read, and its facilities work cannot reach `resolved`.
- **The maintainer:** `emergency_handoff.discovered` and `pages.sent` each rise by one per held text. On a non-synthetic campus they see a `not_fictional` error every beat.
- **The verifier:** `report.received` with `reserved_word{v1,true}` beside `tripwire{v1.6,false}`, then `redirect.handoff_progress{discovered}`, then `page.sent`. I measured this sequence at the base on the analogous SMS card.

## BLOCKING
**None.**

## Advisory
- **A1. σ4's predicted red is false, and the floor-on-`held` hunk has no witness.**
  - With `:856` passing the channel, an admitted held text reaches `intake_report` already at `tripwire_lexicon`. Keying the floor on `hit` then changes nothing that W1–W4 read.
  - The hunk matters only for a row that reaches `intake_report` held but at `normal`/LEP: one queued before EM-2 lands, or one from a caller that forgets the channel. That is the contradiction `intake.py:114–126` records ("position 21 of 21").
  - Cure (either):
    - Add W5 to the DB class. Write one `member_sms` `"SOS"` overflow row at `priority='normal'` directly, as a fixture standing for a pre-EM-2 queue (the `_engaged_card` precedent). Drain it through the real drain, and assert the landed report is at `tripwire_lexicon` and `engaged`. σ4 turns W5 red.
    - Or drop σ4 and name the floor as defensive and unwitnessed, with its reason, in §1.3 and D-10.
- **A2. Name how the red witnesses reach symbols that do not yet exist.**
  - At commit A, `RESERVED_WORD_VERSION` (W1 leg 4) and `engages` (W4a) are absent. A module-level import turns all 18 tests into import ERRORs, including the incumbent 13, and §8's "`FAILED (failures=5)` … 0 errors" becomes unreachable.
  - Cure: specify the lazy reference inside the test after leg 1: `getattr(tripwire, "RESERVED_WORD_VERSION", None)`, or the literal `"v1"` with a pin. This is W4a's own `getattr` pattern.
- **A3. §8's "W4a also under python3.12" cannot run on this machine.**
  - `python3.12 -c "import psycopg"` and `python3.12 -c "import fastapi"` both fail with `ModuleNotFoundError`.
  - `test_sms_inbound` imports `psycopg` at :46, plus the handoff and living test modules.
  - `packages.spine.intake.intake` itself imports cleanly under 3.12 (measured).
  - Cure: a stdlib-only 3.12 script over `engages` and `reserved_word_hit` on W4a's table, with its output kept; name CI's 3.12 shard as the module-level witness.
- **A4. Add the missing cases to §1.1's table and to the orchestrator's D-3 fork**, since they change what a person gets. All were measured on the prototype.
  - Not held: `"EMERGENCY HELP"`, `"HELP EMERGENCY"`, `"URGENT HELP"`, `"HELP URGENT"`. This is a miss the carve-out makes by his words, and it belongs beside the fork's forms.
  - Held: `"STOP SOS"`, `"SOS STOP"`, `"INFO 911"`, `"YES 911"`. Also held: a STOP'd number's `"SOS"`, with nothing sent.
  - Not held: format or class-0 characters inside the word (ZWSP, ZWJ, soft hyphen, RLM, U+0903, U+20DD, VS16), a line break inside, and Cyrillic `ЅОЅ`.
  - Held as false alarms: `"555-911-0100"`, `"$911"`, `"911.5"`, `"Room 911"`, `"sos@example.edu"`.
- **A5. The fold is a reading beyond "case-insensitive", and "exactly the recorded reading" does not say whether it is inside.**
  - What the fold holds: NFKD compatibility forms (`ＳＯＳ`, `Ⓢⓞⓢ`, `🅂🄾🅂`, `⁹¹¹`, `⑨①①`), removed combining marks (`ŚOS`, `S̶O̶S̶`) and other-script decimal digits (`٩١١`, `९११`, `๙๑๑`).
  - What the fold glues:
    - symbols that NFKD turns into letters or digits: 885 No, 236 Nl and 797 So code points leave `"SOS"+c` not held at 16.0.0;
    - U+0BF0-class numerics, which are neither letters nor digits.
  - Cure: the orchestrator states whether the fold and the digit mapping are part of the built reading. The folded family then rides the fork's case list, by the same "widens his recorded words" test applied to `🆘`. Building it meanwhile is the safe direction and is reversible.
- **A6. The interpreter-table scope is understated, and two in-code headers go stale.**
  - The plan's claim that the outputs "differ only on U+1C89" is true of its case list only. Over the whole plane the rule diverges on 5,026 leading and 5,030 trailing code points (held on 15.0.0 only), and on 8 decimal-digit scripts whose 911 is held on 16.0.0 only (listed in charge 2). CI cannot witness those.
  - Two headers enumerate the table-reading legs of the emergency lane: `damper.py:333–379` ("EIGHT LEGS: THREE CLEAN, FOUR NOT, ONE CONTINGENT") and `tripwire.py:83–99` (four legs).
  - EM-2 adds `[^\W_]` (`\w`), `isdecimal`/`unicodedata.decimal` and `casefold` to `priority_of`'s first branch.
  - Cure: §1.3 directs a dated appended note in both headers with these counts (kept, with `plane.py` as the command). §1.1's disclosure row carries the counts.
- **A7. D-10 should name what a forgotten channel costs.**
  - (a) The queue lane.
  - (b) The landed lane, which is protected only by the unwitnessed floor of advisory A1.
  - (c) The quarantine's displayed lane, which W4b witnesses.
  - Consider a keyword-only `*, source_channel=None`. It keeps `test_damper`'s one-argument calls, and a positional mix-up becomes a `TypeError`.
- **A8. Figures and quotations** (§3.18).
  - "5 of the 276 A+B texts": the population is 277. `anyword.py` over `measure.py`'s own rows printed `A 180 B 97 A+B 277` and `any reserved token anywhere: 5 ground truth: [None, None, None, None, True]`.
  - The AC-14 quotation "≤10% benign false-redirect PER LANE" compresses the file's "the ≤10% benign-false-redirect ceiling PER LANE" (`MERGED_FLOORS_PROPOSAL.md:66`).
  - D-11's "the SMS lane" is not an AC-14 lane. AC-14's lanes are the 12 language/script lanes (TW-1: "the 12 lanes"). Write "per AC-14 language/script lane, the SMS channel's decision `engages(·, "member_sms")`".
- **A9. Say in §3, and in F-3's digest line, what the edges and the storm look like.**
  - No on-call row: the operator sees raw `unconfigured_contact` and nobody is paged.
  - Non-synthetic campus: the card is held, and the maintainer sees `not_fictional` in `errors.emergency_handoff` every beat, with no episode and no page.
  - §1.6 also omits that ordinary and LEP queued reports wait behind a whole reserved-word backlog. That is a new trigger for an existing class.
- **A10. F-4 is a canon table cell, and the statespec model mirrors that row.**
  - `ARCHITECTURE.md:1472` is the §5.9 transition table's `any` row.
  - `statespec/model.py:414–415` and `TRANSITIONS.generated.md:33` describe that row's triggers as "tripwire, U1, or the X-6 danger-class declared dependency". After EM-2 they omit the reserved word.
  - Note beside F-4 that the statespec description follows the cell if he ratifies it, by `test_statespec`'s own regeneration. Until then it is incomplete by omission.
- **A11. Lean, and the cost inside the lock.**
  - `intake_report` would compute `tripwire_hit` twice (`hit`, then inside `engages`) and `reserved_word_hit` twice (`engages`, then the payload). Compute each once, e.g. `rw = source_channel == RESERVED_WORD_CHANNEL and reserved_word_hit(content_text)` and `held = hit or rw`.
  - §1.5's "no new lock" should also name the added compute inside the damper's advisory lock. Measured on 3.14 at 20,000 characters: 2.1–7.9 ms per rule call and about 11 ms per `tripwire_hit` call. The field cap bounds it.
- **A12. W1 can assert the chain exactly.**
  - After one signed beat at the base, the analogous SMS-only engaged card's verified chain was exactly `['report.received', 'redirect.handoff_progress', 'page.sent']`, with `errors {}`.
  - The hedge "not predicted" can become an exact assertion. This is the maker's choice; the post-intake path is identical.
- **A13. D-8, as amended by the orchestrator, leaves a false docstring in a bound E\* file on `main`.**
  - `test_journey_1_member_reports.py:105–108` says "…and no hold — the map's 'reply-only'".
  - EM-2's landing message should itself name that sentence as false from this landing, cite the later words-only re-binding unit, and add the statespec description (advisory A10). The landing should not rest on the digest alone.
- **A14. Refresh the pins in §8.**
  - `claude/r17-integration` now reads `d3c31be4`, and C is at `822cd0bb`.
  - r17's `app.py` hunks start at :31 (import), :1072 and :1317. EM-2's are at :36, :263–269 and :704–828, separated by unchanged lines 32–35. A clean merge is likely and not established.
  - r17 also touches `ARCHITECTURE_MAP.md` (expected conflict, regenerate), journey 1 and `tools/stranger_sources.json`. EM-2 touches none of those.

## Could not verify
- The build does not exist. Every "after" row is by reading the plan's design and running its prototype, not by driving the routes after the change.
- σ4's green is by reading the admitted path (:856 → `intake_report` → the floor), not driven.
- The runtime of the plan's own DB class. My analogous 4-test class measured `Ran 4 tests in 23.716s` locally; the CI factor is unknown.
- Whether r17 rebases onto EM-2's `app.py` cleanly.
- The rule's real false-alarm rate against AC-14's floor. The fixtures carry no literal-trigger-benign negatives, and `measure.py` reproduced 0 of 53 and 0 of 59 byte for byte, which says nothing about precision.
- Whether the founder means one token by "ONLY a reserved word" (D-4), and whether the orchestrator's "exactly the recorded reading" includes the fold (advisory A5).
- The stale seal with `cascade: none_configured`, which the plan and door 4695 read and did not drive.
- My own effort setting.

## Closure
- **Container.** `spine-intake-test-pg-4738` was removed with its volume by `db_util.stop_db` (`docker rm -f -v`). `docker ps -a --filter name=spine-intake-test-pg-4738 -q | wc -l` returned 0. I started no other container, and no process of mine is running.
- **Worktree.** `git -C W2 worktree remove --force <S>/4738/wt` exited 0. `worktree list | grep -c scratchpad/4738` returned 0.
- **What I wrote.** Only under `<S>/4738/m/`:
  - the prototype copies (`rule.py`, `cases.py`, `measure.py`, `shards.py`);
  - my scripts: `attack.py`, `cost.py`, `plane.py`, `anyword.py`, `consts.py`, `drive_base.py`;
  - their outputs: `cases-py312.txt`, `cases-py314.txt`, `attack-py312.txt`, `attack-py314.txt`, `measure-py314.txt`, `plane-312.txt`, `plane-314.txt`, `drive_base.out`.
  - Every run used `-B`, so no bytecode was written into any tree. No repository tree was edited or committed.
- **Refusals.** The harness refused nothing.

SAFE
