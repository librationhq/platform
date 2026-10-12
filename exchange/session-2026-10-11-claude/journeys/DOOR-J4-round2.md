*Saved verbatim by the orchestrating hand from worker 4952's SubagentHandback message (round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 14:18 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 4952, round 2: SAFE.** B1 and A1–A3 are cured and drive true on `ad342710` over `651ff8e8`. A4 refuses ghost desks as designed; whether that refusal should be 409 instead of 422 is the one advisory worth acting on.

The worktree showed 0 porcelain lines before and after, and HEAD is still `ad342710…`. `apply.py` hashes `5f9821b7…` and `escalation.py` `1fae7571…`, both matching the maker's report. Containers for 4952 at the end: `0` (I removed my own leaked one with `docker rm -f -v`). Scratch is deleted.

**B1, the routed clock**
- **X1/X2.** Both cards are routed with a deadline already due, then X2 is re-routed. The sweep now escalates both: `{'routed_tasks': 2}`, and each card has `[('card_waiting_owner_assigned', True)]`.
- **A not-yet-due 5-minute clock, re-routed.** Card N was routed on the wall clock at `08:27:31Z`, sealing a deadline of `08:32:31Z`, then re-routed. I evaluated the sweep's own predicate with `now()` stepped forward:
  - with the cure: not due at +4 minutes, due at +6 minutes. It keeps its 5-minute clock.
  - without the predicate (round 1's behaviour): not due until +241 minutes.
  - A real sweep right after the re-route opened nothing (`routed_tasks: 0`), which is correct because nothing was due yet.
- **A hand-placed card** (exception, then placement) is still not due at +6 or +239 minutes and is due at +241. That is ruling 74's 240-minute row, kept.
- **No other reader changes meaning.** The only code that reads a sealed `ack_deadline` is `escalation.py:286–290`. The three modules you named, which the maker did not run, are all green: test_living_loop 20, test_paging 12, test_console_dispatch 23.
- **The corrected docstring is true.**
- **Sabotage.** Removing the predicate turns the new witness red: `AssertionError: 1 != 2 : {… 'routed_tasks': 1}`.

**A1.** The comment now says the reassign edge's refusal is one "which the record calls UNRULED" and names "item 16 of the founder's batch of 2026-10-11". Item 16 exists in `FOUNDER-BATCH-2026-10-11.md`.

**A2.** My `NOT harm_correction` sabotage now goes red: `Lists differ: [(False, 'seat-loop-annex-desk'), (True, 'seat-loop-annex-desk')] != [(False, 'seat-loop-annex-desk'), (True, 'dean-rivera')]`.

**A3.** An acknowledged card gets the same 409 with and without `override: true`: "this card's work has been acknowledged (resolve 'acknowledged'): … Nothing was written".

**A4, desk validation**
- **Ghost seat** → `422 "that owner is not a duty seat in the graph release in force: … Nothing was written"`, and nothing was written.
- **Real seat** (`seat-loop-annex-desk`, added as a duty seat) → 200, notice owner moved, one seal added.
- **My judgment: the 409 precedent should win.** `console_api.py:2990–2991` says "a shape-lawful ghost ref is a CONFLICT with the directory, not a malformed body, so it rides the 409 mold". The web console also treats a 422 as a list (`Dispatch.tsx:220`: "A validation 422's detail is a LIST"). This is not blocking: the act is refused, nothing is written, and the web has no caller of `/route`.

**5. Test module assertions (AST).** All 33 base assertions are present at the tip, which has 52: 19 added by count, 15 of them distinct texts. One expected value changed, as A3 requires:
- before, line 215: `(worked, ACKNOWLEDGED, ALREADY_ROUTED)):`
- after, line 234: `(worked, ACKNOWLEDGED, ACKNOWLEDGED)):`

**6. Modules, all exit 0**
- governed_handoff `Ran 91 tests in 627.298s OK`. It ran first, in the background, and nothing else touched the database until it exited.
- route_override 3 · route 29 · triage_exits 36 · workorder 76 · journey_2 1 · stale_clock 21 · tenancy_guard 11 · access_matrix 6 · console_route_guard 9 · human_act_actor 10 · suite_integrity 6
- archmap: "byte-equal to regeneration"
- The fourteen stranger pins all match, and no pinned file changed.

## BLOCKING
**None.**

## Advisory
- **A1.** Answer an unknown desk with 409, not 422, following the precedent at `console_api.py:2990–2991`. The hand instructed 422, so this is the hand's call.
- **A2.** `escalation.py:253–259` still says "An OVERRIDE-routed card carries no sealed deadline … falls to … 240". After the cure that is true only of a hand-placed card. Reword it to "a hand-PLACED card".
- **A3.** A placement out of `routing_exception` still accepts free text as the owner: I drove `seat-loop-anywhere` and got 200. The maker disclosed this. Consider applying the same duty-seat check there.
- **A4.** `test_stale_clock`'s `tearDownClass` (line 74) never calls `stop_db`, so it leaves its container running. This is outside this unit.

## Could not verify
- Migration 0032's emergency policy row. The living campus has no policy node, so the 5-minute clock I drove is the ungoverned default (`_UNGOVERNED_ACK`). It uses the same sealed key and the same five minutes.
- The clock step used a mirrored copy of the sweep's predicate, not real waiting.
- CI runs Python 3.12; every run here was 3.14.3.
- The fork on acknowledged work (item 16) is still the founder's to decide.

SAFE
