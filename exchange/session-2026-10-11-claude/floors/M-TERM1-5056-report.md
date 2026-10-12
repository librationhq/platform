*Saved verbatim by the orchestrating hand from worker 5056's SubagentHandback message (M-TERM1, the terminal gate holds on an unconfessed harm correction; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:43 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5056, unit TERM-1: a harm correction nobody has confessed now holds its card at the terminal gate. Committed locally only. Nothing pushed or fetched, no pull request, no landing.

**Opening (times from `date`, IST).** Started 20:00:46, ended 20:40:56, 2026-10-11. Built on main `a2eed0dfb`. Worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/term1-correction-hold-5056`, branch `claude/term1-correction-hold-5056`, created with `git -C H worktree add -b … a2eed0dfb` ("HEAD is now at a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)").

Before building I read:
- THE_HANDOFF §2, §3, §8 and its index;
- ARCHITECTURE.md's corrections/confession section (`#### Corrections / confession`) and the reopen rows with Guard note G-4;
- ruling 235 (RULINGS_2026-10-11.md:5), ruling 64 (RULINGS_2026-09-24.md:78) and ruling 89 (RULINGS_2026-09-24.md:989);
- `notify/correction.py` in full, `confession.py::_refuse_off_span` and its span rules, the terminal section of `worker.py`, and `console/holds.py`;
- maker 5022's report and witness.

## What I built (`git diff --numstat a2eed0dfb HEAD`; sha256 first 16 hex, of the files at the tip)
| file | numstat | sha256/16 |
|---|---|---|
| packages/spine/worker.py | +25 −0 | 7b443ba3b3c7aab6 |
| packages/spine/notify/correction.py | +25 −3 | d83cd9ec8389d6a3 |
| packages/spine/console/holds.py | +10 −5 | 7d3eb63e7a3228ba |
| packages/spine/tests/test_ac15_worst_night.py | +1462 −0 | c7352e4f4a1f97f5 |
| packages/spine/tests/test_terminal_correction_hold.py | +213 −0 | 164045a079e36caf |
| ARCHITECTURE_MAP.md | +3 −1 | 7a2ef0d8ef4ac302 |

- **`worker.py::_terminal`.** Every card the gate selects (`active` or `resolved_pending_proof`) is first asked `correction_holds(conn, tenant_id=…, card_id=…)`. If it returns holds, the card neither moves to pending nor seals. It goes into `held` as `{"layer": "correction", "detail": "<reason> <correction_event_id>; …"}`.
  - A staged hold has no event id yet, so its detail reads `correction_not_sealed None`.
  - The docstring gains a paragraph on this ("AND NOTHING CLOSES OVER A KNOWN HARM"), and the race below is marked with a `ponytail:` comment.
- **`notify/correction.py::correction_holds` — a file the brief did not name, and it had to change.** On main, a card that was never reopened always gets `reopen_not_sealed` (main `:335–336`). Calling the read unchanged on gate cards would hold every `active` card forever.
  - The three reopen-only holds (`returns_to_triage`, `reopen_not_sealed`, and F1b's id-less `awaiting_confession`) now apply only when `base = 'reopened_for_correction'`. This is decided by one new SELECT with its own `tenant_id = %s`.
  - Off that base, the first returned list is empty.
  - Every other rule is the same single read: a harm correction that is staged, quarantined, or has no ended confession holds the card, and so does any harmed person of any ended confession who is neither reached nor had their last-inch task resolved by a named human.
  - The reopened path is byte-for-byte the same logic. The confession module is untouched.
- **`console/holds.py`.** The condition `if card[1] == "reopened_for_correction"` is **dropped, not widened**, and the code says which. Correction holds now show on ANY base. Three announcing docstring/comment lines were updated to match.
- **`test_ac15_worst_night.py`.** Maker 5022's module, copied byte-equal: e97529884ab7f072… on both sides at copy time. It was committed alone (cc777a3b3) with its origin named. A later words-only commit (6ce2bdd04) adds one docstring paragraph saying its red is cured; 5022's original paragraph is kept, and no assertion was touched.
- **`test_terminal_correction_hold.py`** (my witness). Each leg has a control card on the same campus that seals in the same beat:
  - an `active` gate card with an unconfessed harm correction holds at `correction`, stays `active` with no `card.proof_finalized`, and its holds read shows `[(id, "awaiting_confession", 1)]`;
  - after the confession ends and the harmed resident is gateway-accepted, the same card resolves and its read is `[]`;
  - a `resolved_pending_proof` card with a late correction holds and seals nothing.
- **`ARCHITECTURE_MAP.md`.** Regenerated: 163 → 165 files, the two new test modules and nothing else.

## Each red, then its green
1. **AC-15 on main's code** (cc777a3b3): `Ran 3 tests in 88.796s` / `FAILED (failures=4)`. All four failures are `no lost obligation`, at BEFORE and AT, each at "late guidance harm" and at "… — the confession and the return". BEFORE, verbatim: `AssertionError: no lost obligation: card 464a2f87-08a0-40c5-8266-5db63cb7141e sealed card.proof_finalized at seq 50 over the harm correction 4e2ce48e-4ef6-44e8-b630-44993854d64f, sealed before it and confessed by nothing — the terminal closed the card on people the record already said were harmed (the card now reads base 'resolved', correction_holds [], open_tasks [])`. AT is the same with ids 1c48ffa7…/7eace063….
   - Green on the cure: `Ran 3 tests in 117.561s` / `OK`, and `[AC-15] 48 named assertions: 27 measured, 21 not-applicable by citation (interleavings run: AFTER, AT, BEFORE)`.
   - Green again at the tip 6ce2bdd04: `Ran 3 tests in 97.835s` / `OK`.
2. **My witness on main's three product files** (restored with `git checkout HEAD --`): `Ran 2 tests in 53.521s` / `FAILED (failures=2)`.
   - Active leg: `AssertionError: {'resolved': 2, 'returned': 0, 'held': []} != {'resolved': 1, 'returned': 0, 'held': [{'card_id': '6[127 chars]4'}]} … : the gate moved a card over a harm correction nobody confessed`.
   - Pending leg: the same shape, `: the gate sealed a pending card's proof over a late harm correction`.
   - Green on the cure: `Ran 2 tests in 59.776s` / `OK`.
3. **Sabotage of the console read only** (`holds.py` put back to main, worker and correction cure kept): `Ran 2 tests in 50.087s` / `FAILED (failures=2)`, with `AssertionError: Lists differ: [] != [('9e0d23b7-…', 'awaiting_confession', 1)]` in both legs. Restored; sha 7d3eb63e7a3228ba re-verified.
   - The console-read assertions carry signal of their own: AC-15 prints that read in its failure message but never asserts it.

## Modules (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5056 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.<m>`, one per shell call)
The modules below ran on 77c4a5d62. Its product bytes equal the tip's; later commits touch only the map and one test docstring.

| module | result |
|---|---|
| test_terminal_organ | `Ran 28 tests in 92.910s` / `OK` |
| test_living_loop | `Ran 20 tests in 120.239s` / `OK` |
| test_journey_5_verifier_establishes | `Ran 1 test in 57.928s` / `OK` |
| test_journey_2_operator_accepts (the only journey_2 module) | `Ran 1 test in 79.135s` / `OK` |
| test_journey_3_recipient_guided (the only journey_3 module) | `Ran 1 test in 70.813s` / `OK` |
| test_console_holds | `Ran 25 tests in 61.010s` / `OK` |
| test_confession | `Ran 53 tests in 80.051s` / `OK` |
| test_correction | `Ran 7 tests in 47.054s` / `OK` |
| test_verification | `Ran 47 tests in 265.479s` / `OK` |
| test_store_terminal_holds (matched the brief's `terminal\|holds` grep) | `Ran 21 tests in 28.743s` / `OK` |
| test_tenancy_guard (SQL added) | `Ran 11 tests in 25.850s` / `OK` |
| test_fictional_register | `Ran 13 tests in 14.337s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 41.221s` / `OK` (d1c9d67c5); `Ran 6 tests in 42.946s` / `OK` (tip 6ce2bdd04) |
| test_ac15_worst_night / test_terminal_correction_hold | as above |

- `python3 -P tools/archmap.py --check`: first `archmap: ARCHITECTURE_MAP.md differs from regeneration at line 989`; after regenerating, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, and the same again at the tip.
- Person-data scan with `packages.spine.pii.non_fictional_pii` over every added line of `a2eed0dfb..HEAD`: `added lines scanned: 1738 | lines with kinds: 0 | whole-text kinds: []`.
- `docker ps -a --format '{{.Names}}' | grep -c 5056` → `0`. `git status --porcelain | wc -l` → `0`.

**No existing assertion changed, so no checker change and no CHECKER_CHANGES entry.** Every pre-existing module above passed with no edit. No `tools/stranger_sources.json` re-binding is owed.

## Findings I did not cure
1. **The read-before-lock race (P2 candidate).** The gate's `correction_holds` read happens before the engine's lock, and `issue_correction` takes no card lock. A correction staged between that read and the seal folds into the chain ahead of `card.proof_finalized`. `_corrected` and `rest_holds` already carry the same ceiling. The upgrade path is in the `ponytail:` comment: re-read under the lock (`belt=`) and lock the card in `issue_correction`.
2. **The reopened return's open-ended holds now bind the gate too.** `never_sent`, `no_last_inch` and `correction_unreadable` can only be cleared by an owed act or by the founder's ruling 100. Through the shared read they now hold `active` and pending cards at the terminal indefinitely, exactly as they already held a reopened card's return. The same goes for the reach rule: an `active` card whose confession ended with someone unreached waits until a named human resolves their last inch. I judge this consistent with the brief's "clears exactly when canon says a correction is confessed". I name it so a door can check it.
3. **A pending card held at `correction` cannot be confessed in place.** `resolved_pending_proof` is in `notify/compose.py::OFF_SPAN`, so the lawful path is a named human's reopen (the base is in `REOPENABLE`). The worker docstring says so; nothing automates it.
4. **The disposition read now carries these holds too.** `console/disposition_read.py` passes `read_holds` through, so correction holds on any base reach LateDisposition. No test references that read. The web console renders a non-empty `correction_holds` as silence, never as the calm "Nothing holds this card open" line. No web code changed and no web test was run.

## What I did not do, and why
- I did not push, fetch, land or open a pull request: the brief forbids it.
- I did not run the web tests or the full oracle: outside the brief's module list.
- I did not touch the reopen path or the confession's progress rules: the brief says to leave them alone.
- I did not build a full HTTP end-to-end leg in my own witness: AC-15 drives the console routes end to end and ends in the verifier artifact. My witness uses `read_holds`, the function behind `GET /cards/{id}/holds`.
- Token cost was not measured.

## Slips, disclosed
- **Order of work.** My own witness (`test_terminal_correction_hold.py`), with its failure-mode list, was written AFTER the cure edits, not before. To show its red I copied the cure to `<scratchpad>/5056/cure/`, put main's three files back with `git checkout HEAD --`, ran it red, and restored the cure with sha256 verified. In the commit history it sits before the cure (857a176c6, then 77c4a5d62). Authorship order was cure first. The AC-15 witness was red first, as the brief ordered.
- **Changed a file the brief did not list** (`notify/correction.py`), for the reason given above.
- **More runs than "once each".** test_ac15_worst_night ran three times (red, green, then green at the tip after the docstring commit) and test_suite_integrity twice. I did this to bind the green to the committed bytes.
- **Two read-only commands exited 1** on a zsh `echo =====` (`=word` expansion), both reads only.
- No `cd` in any chain, no `&`, no other worker's container touched, no walled path opened.

## Doors owed on the tip
One ordinary door and one ruling-64(b) door, as the brief names. No register entry was written, because no checker changed.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/term1-correction-hold-5056 revert --no-edit 6ce2bdd0421507f0b49d1dc9fab3d98bab3d4d1a d1c9d67c5ad08e4a74348947b2bb0c1ed6bec1aa 77c4a5d627ee5c6948f3ae4b2a3159266e5f1fe7 857a176c69964807516367ca031ca55acb4c2f77 cc777a3b344e3a9c4cfdc0e312346fff9ee209b7`

The same as a range: `git -C <worktree> revert --no-edit a2eed0dfb..6ce2bdd04`.

## Branch tip (local, not pushed)
`claude/term1-correction-hold-5056` at `6ce2bdd0421507f0b49d1dc9fab3d98bab3d4d1a`:
- 6ce2bdd04 test: AC-15 docstring records that its red is cured by TERM-1
- d1c9d67c5 map: regenerate ARCHITECTURE_MAP.md for the two new test modules
- 77c4a5d62 fix: TERM-1, a harm correction unconfessed holds its card at the terminal gate
- 857a176c6 test: TERM-1's own witness, the gate holds on an unconfessed harm correction
- cc777a3b3 test: AC-15 worst-night witness, copied from maker 5022 as TERM-1's red

The run captures are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5056/`, for example `red-ac15.txt`, `red-term1.txt`, `sab-holds.txt` and `m-*.txt`.
