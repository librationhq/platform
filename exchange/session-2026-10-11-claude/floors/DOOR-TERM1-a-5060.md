*Saved verbatim by the orchestrating hand from worker 5060's SubagentHandback message (DOOR-TERM1-a, the ordinary door over TERM-1; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 00:45 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5060: ordinary door over TERM-1 ("a harm correction nobody has confessed holds its card at the terminal gate"), maker 5056, branch `claude/term1-correction-hold-5056`, `a2eed0dfb..6ce2bdd04`. Report-only: nothing pushed, no fetch, no gate. The harness refuses report files, so this message is the report.

**Verdict: REFUSED.** The cure works on the leg it names, and a reopened card keeps every hold it had on main. But the same organ's other closing move, `close_unverified`, still closes a card over a harm correction nobody confessed. I drove it on the tip (B1).

## Measured opening and close (times from `date`, IST)
- **Opening, 2026-10-11 20:43:22.** W HEAD was `6ce2bdd0421507f0b49d1dc9fab3d98bab3d4d1a`, porcelain empty, containers matching 5060: 0.
- **Resume, 2026-10-12 00:39:55,** after the coordinator's message. W HEAD unchanged, porcelain 0 lines, containers 0. My export `/private/tmp/claude-501/5060/tip` still equalled a fresh extract of the tip archive (`diff -rq` exit 0), and all captures were on disk.
- **The coordinator's premise does not match my measurement.** It said my run stopped at about 21:05 while I was reading `_terminal`. My capture files carry modification times up to 21:15:00 (`m-test_suite_integrity.txt`), and every item through module 15 of 16 had finished. After the resume I ran only what was left: test_fictional_register, archmap, the person-data scan, a close-leg control on main, and the closing measurements.
- **Close, 2026-10-12 00:42:03.** W HEAD unchanged, porcelain 0, containers 0.
- Captures are in `/private/tmp/claude-501/5060/runs/`. The drivers are in `/private/tmp/claude-501/5060/drv/` (`term1drv5060.py`, `term1cmp5060.py`, `term1race5060.py`).

## Item 1: commits, numstat, provenance
- **Five commits.** `git -C W log --oneline a2eed0dfb..6ce2bdd04` lists 6ce2bdd04, d1c9d67c5, 77c4a5d62, 857a176c6, cc777a3b3. `a2eed0dfb` is an ancestor of the tip.
- **The numstat matches the report's table exactly:**

| file | numstat |
|---|---|
| ARCHITECTURE_MAP.md | 3/1 |
| console/holds.py | 10/5 |
| notify/correction.py | 25/3 |
| test_ac15_worst_night.py | 1462/0 |
| test_terminal_correction_hold.py | 213/0 |
| worker.py | 25/0 |

- **The sha256 prefixes of all six files at the tip match the maker's table:** 7b443ba3b3c7aab6, d83cd9ec8389d6a3, 7d3eb63e7a3228ba, c7352e4f4a1f97f5, 164045a079e36caf, 7a2ef0d8ef4ac302.
- **The AC-15 module was copied byte-equal.** `git diff --stat 4204958e4 cc777a3b3 -- …test_ac15_worst_night.py` prints nothing. 5022's blob hashes to e97529884ab7f072, and `4204958e4` is on `claude/ac15-worst-night-5022`.
- **The tip differs from 5022's module by exactly one added docstring paragraph** (+9 lines, "THAT RED IS CURED (TERM-1, …)"), and 1453 + 9 = 1462. No assertion was touched.
- **No walled path and no `tools/stranger_sources.json` change.** A `grep -c` over the diff's names for `sheets/|founder-lane|sealed-lane|DOSSIER|crucible/ANSWERS|.env|stranger_sources` returns 0.

## Item 2: the gate, `worker.py::_terminal` at the tip
- **The new read comes first in the loop over the selected rows** (`worker.py:1533–1550`). It calls `correction_holds(...)`; if holds come back, the card goes into `held` as `{"layer": "correction", "detail": "<reason> <id>; …"}` and the loop does `continue`.
- **It is placed before everything that moves or seals the card:**
  - the `active` branch (`:1551`);
  - that branch's `rest_holds` read (`:1561`);
  - its `commit_action(... "resolve_pending_proof" ...)` (`:1569`);
  - `pending.append` (`:1577`), which is the only thing that feeds the `seal_proof` moves (`:1597–1600`).
- **Traced for both bases.** An `active` card with holds never reaches `rest_holds` or `commit_action`. A `resolved_pending_proof` card with holds never enters `pending`, so it gets no `seal_proof` move. If nothing else is pending, the organ returns early with only `held`.
- **Driven:** P1 (pending, sealed harm) stayed `resolved_pending_proof`, and A3 (active, sealed harm) stayed `active`. Both were held at `correction`.
- **The docstring paragraph is at `:1477–1483`** ("AND NOTHING CLOSES OVER A KNOWN HARM"). The `ponytail:` race comment is at `:1538–1542`.
- **The hold does not cover the `closing` set** (`ride_back.closable`, `:1531`, moved at `:1612–1615`). See B1.

## Item 3: `notify/correction.py::correction_holds`
- **The new code.**
  - One new SELECT with its own `tenant_id = %s` (`:349–352`) sets `reopen`.
  - `reopen_not_sealed` now fires only `if reopen and reopened is None` (`:357`).
  - `since` filters on `reopen and …` (`:432`).
  - The id-less `awaiting_confession` fires only `if reopen and not since and not holds` (`:433`).
  - `returns_to_triage` is unchanged and already required `base = 'reopened_for_correction'` (`:341–346`).
- **By reading, the reopened path is unchanged.** With `reopen=True`, each altered condition reduces to main's.
- **Driven the same way over main's three product files and over the tip's** (`term1cmp5060`, one fresh database each). `cmpdiff5060.py` reports SAME on all three reads — `correction_holds`, the console read, and the base after the gate beat — for each of these reopened shapes:
  - R1, reopened from `closed_not_campus` with nothing dispatched: `returns_to_triage`;
  - R2, the reopen staged and not yet folded: `reopen_not_sealed` (read before the fold);
  - R3, reopened with no confession since: `(None, awaiting_confession, 0)`;
  - R4, confessed and reached: `[]`, and the card returned to `resolved`;
  - R5, a correction sealed before the reopen and never confessed: `awaiting_confession` with its id;
  - R6, a failed delivery: `last_inch_open`;
  - R7, no delivery row: `no_last_inch`.
- **Never-reopened cards on the tip** (main gives every one of them `reopen_not_sealed`):
  - A1, a clean active card: `([], [])`, and it resolved;
  - A2, a staged harm correction: `correction_not_sealed`;
  - A3, a sealed, unconfessed one: `awaiting_confession` with its id;
  - A4, a quarantined one: `correction_unreadable`;
  - A5, an ended confession with a failed delivery: `last_inch_open`;
  - A7, an ended confession with a revoked declaration: `no_last_inch`;
  - A6, an ended confession, reached: `[]`, and it resolved.
- **The gate beat:** the tip held A2, A3, A4, A5, A7 and P1 at `correction` (`resolved: 2, returned: 2`). Main resolved all eight gate cards (`resolved: 8, returned: 2`).
- **`reopen_not_sealed` has no test.** `git grep` finds the word only in `correction.py`. My R2 drive is its only witness here (A5 below).

## Item 4: the console read and the web
- **`console/holds.py:312–317`:** the condition is dropped, and correction holds are read on any base. The console read in my driver matched `correction_holds` on every card above.
- **`console/disposition_read.py:100`** carries `read_holds` whole into `DispositionFacts.holds`.
- **`web/src/console/LateDisposition.tsx:51`** only checks that `correction_holds` is an array. Line 96 renders counts of unserved, in_flight and open_tasks, and never mentions correction holds.
- **`web/src/console/Holds.tsx`:** the `clear` predicate at `:643–650` requires `correction_holds.length === 0`. A non-empty list therefore suppresses the calm line at `:670` and renders nothing in its place, as the type comment at `:145–147` says. The maker's "silence, not the calm line" is confirmed by reading. I ran no web test.

## Item 5: red and green, reproduced
- **Export.** `git archive 6ce2bdd04` with the walled pathspecs excluded, extracted to `/private/tmp/claude-501/5060/tip`. None of the walled directories exists there.
- **Main's three product files** were written from `git show a2eed0dfb:…`, with sha prefixes 8402f79f3c37fbe1, 0e9bb4dda6c46518 and db0571f46fd9b59c.
- **AC-15 on main's files:** `Ran 3 tests in 173.533s` / `FAILED (failures=4)`. All four failures are `invariant='no lost obligation'`, at AT and BEFORE, each at "late guidance harm" and at "… — the confession and the return". BEFORE, verbatim: `AssertionError: no lost obligation: card 10b50f77-… sealed card.proof_finalized at seq 50 over the harm correction 5e6430e7-…, sealed before it and confessed by nothing — the terminal closed the card on people the record already said were harmed (the card now reads base 'resolved', correction_holds [], open_tasks [])`.
- **The maker's witness on main's files:** `Ran 2 tests in 35.628s` / `FAILED (failures=2)`, both `{'resolved': 2, 'returned': 0, 'held': []} != {'resolved': 1, …}`.
- **Restored from `6ce2bdd04`:** `cmp ok` for all three files against W, and `diff -rq` of the export against a fresh extract exits 0. I did this twice: after the red runs, and after the close-leg control at 00:41.
- **AC-15 on the tip:** `Ran 3 tests in 155.346s` / `OK`, with `[AC-15] 48 named assertions: 27 measured, 21 not-applicable by citation (interleavings run: AFTER, AT, BEFORE)`.
- **The witness on the tip:** `Ran 2 tests in 43.067s` / `OK`.

## Item 6: the four uncured findings
- **(a) The race, driven** (`term1race5060`, tip). `worker.commit_action` was wrapped so that `issue_correction` runs on the card just before its `seal_proof`. Result: `terminal: {'resolved': 1, …, 'held': []}`, base `resolved`, order `[(2, 'correction.issued'), (3, 'card.proof_finalized')]`. The holds read afterwards gives `awaiting_confession`. The race is real and exactly as the `ponytail:` comment says; it is graded in A1.
- **(b), (c), (d)** are graded in A2, A3 and A4.

## Item 7: modules
Each was run once, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5060 PYTHONPATH=W python3 -P -m unittest packages.spine.tests.<m>`, one per shell call.

| module | result |
|---|---|
| test_ac15_worst_night | `Ran 3 tests in 151.870s` / `OK` (48 named assertions: 27 measured, 21 not-applicable) |
| test_terminal_correction_hold | `Ran 2 tests in 37.410s` / `OK` |
| test_terminal_organ | `Ran 28 tests in 55.213s` / `OK` |
| test_living_loop | `Ran 20 tests in 88.004s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 32.762s` / `OK` |
| test_journey_2_operator_accepts | `Ran 1 test in 28.714s` / `OK` |
| test_journey_3_recipient_guided | `Ran 1 test in 36.286s` / `OK` |
| test_journey_4_maintainer_recovers | `Ran 1 test in 34.681s` / `OK` |
| test_journey_5_verifier_establishes | `Ran 1 test in 30.388s` / `OK` |
| test_console_holds | `Ran 25 tests in 30.477s` / `OK` |
| test_confession | `Ran 53 tests in 28.662s` / `OK` |
| test_correction | `Ran 7 tests in 21.277s` / `OK` |
| test_verification | `Ran 47 tests in 202.442s` / `OK` |
| test_store_terminal_holds | `Ran 21 tests in 22.187s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 41.929s` / `OK` |
| test_fictional_register | `Ran 13 tests in 12.987s` / `OK` |

- **Archmap:** `python3 -P W/tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- **Person-data:** `packages.spine.pii.non_fictional_pii` over every added line of `a2eed0dfb..6ce2bdd04`: `added lines scanned: 1738 | lines with kinds: 0 | whole-text kinds: []`.
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5060` returns `0` at the end.

## BLOCKING
**B1. The terminal organ's close leg still closes a card over a harm correction nobody confessed. TERM-1's own heading, "AND NOTHING CLOSES OVER A KNOWN HARM" (`worker.py:1477`), is false for the sibling move in the same function.** `_terminal` selects a second set, `closing = ride_back.closable(cur, tenant_id)` (`worker.py:1531`). These are cards at `(active, work_done, protect_complete)` whose newest ride-back ask is `lapsed`, and the organ moves them through `close_unverified` (`:1612–1615`) to the §5.9 terminal `closed_unverified`. The new `correction_holds` read guards only `rows` (`:1533–1550`); `closing` never meets it. I drove it on the tip with `term1drv5060`, which builds on `test_verification.RideBackWindowsEnd`'s apparatus on its fictional campus:
- a real walk to `work_done`, and an ask born past its window, ended `lapsed` by the real LAPSE pass;
- `issue_correction(... harmed_recipients=["rb-c1"])` returned `True`, so it is a harm correction;
- before the proof beat, the gate's own read said `awaiting_confession` with the correction's id;
- the proof beat returned `terminal: {"resolved": 0, "returned": 0, "held": [], "closed": 1}`;
- the tuple afterwards was `('closed_unverified', 'closed_unverified', 'protect_complete')`;
- the chain reads `[(26, 'correction.issued'), (27, 'verification.unobtainable')]`, and the holds read still says `awaiting_confession`.

The control on main's three files gives the same close and the same seqs 26 and 27. So TERM-1 did not introduce this; it left it uncured. The consequence is the one AC-15 refused for `resolved`: the card is closed over people the record says were harmed, and from then on only a named human's reopen can carry the confession (`confession.py::_refuse_off_span`). This meets the brief's blocking line, "a card that still closes over an unconfessed harm".

Reach today: the only production writer of a ride-back ask is `ride_back.approve` (`ride_back.py:551`), and it refuses any tenant that is not synthetic (`:520–521`, `_fictional`). So in production the leg is enclosed to fictional campuses until the ride-back is enabled on a real one.

What a cure needs (for the orchestrator to dispatch; I commission nothing):
- the same `correction_holds` check applied to `closing` before `moves` is built, with the card held at `correction`;
- a witness leg that closes a lapsed-ask card with a control beside it, red first.

`term1drv5060.py` is a shape for that leg.

## Advisory
- **A1. The read-before-lock race is real, and I grade it P2, as the maker did.**
  - Driven above: a correction staged between the gate's read and `seal_proof` folds at seq 2, ahead of `card.proof_finalized` at seq 3, on a card that ends `resolved`.
  - Afterwards the card is in canon's AFTER position (reopen, then confess), and since TERM-1 its holds read shows the correction.
  - The window lasts from the read until that card's seal — the whole-tenant export and verify sit inside it — and a human's correction POST must land inside it.
  - `_corrected` and `rest_holds` carry the same accepted ceiling. As `correction.py`'s docstring itself says, re-reading under the card lock is not enough unless `issue_correction` also takes the card lock; the `ponytail:` comment names both.
- **A2. The open-ended holds now bind `active` and pending cards at the terminal.** I find this consistent with the reading already adopted for the reopened return, and not a new meaning of "confessed".
  - Canon's return row (ARCHITECTURE.md:1482) reads "every correction-notice terminal + confession-ordering guard satisfied". The guard's terminal (`#### Corrections / confession`, bound (2)) is: reached, or a named human accepts the last inch.
  - `never_sent`, `no_last_inch` and `correction_unreadable` have no performer, so a card holds until an owed act or the founder's ruling. That is exactly the reading `correction.py` already records for reopened cards as a presumed engineering reading. Driven: A7 (`no_last_inch`) and A4 (`correction_unreadable`) held.
  - Canon's bound (3) — a bounded timer forcing a named-human decision — is founder-flagged (D-031) and not built. So the hold has no clock and no escalation, only the beat's `held` line.
  - Holding the system's own terminal longer narrows no promise to a person, so in my reading ruling 101 is not engaged. It is the hand's to confirm.
- **A3. A pending card held at `correction` can be cleared only by a named human's reopen.**
  - `OFF_SPAN` includes `resolved_pending_proof` (`compose.py:118–119`), `_refuse_off_span` names the reopen route, and `REOPENABLE` contains the base. The docstring says so, and nothing automates or pages it.
  - The only signals are the beat's `held` entry and a console panel that renders silence (A4).
- **A4. The web stays silent on correction holds, now on every base.**
  - `Holds.tsx` suppresses the calm line and renders nothing (`:643–650`). `LateDisposition.tsx:96` lists the other three counts and omits correction holds entirely, though it adds "Clearing these is not readiness".
  - Behaviour change: a `resolved` or closed card carrying a correction found after its terminal used to read the calm "Nothing holds this card open" (main's read returned `[]` off-base; AC-15's red shows `correction_holds []` on such a card). It now reads silence. That is the safer direction, but no web test covers it; the maker ran none and so did I.
  - Wording: the `CorrectionHold` docstring (`holds.py:166–168`) says "any card from the terminal gate", but the list now also carries terminal cards that are not at the gate.
  - The sentences are his to seat (§2.2).
- **A5. Gaps in the witnesses.**
  - The maker discloses that his witness was written after the cure. It has no close-leg case (B1) and no reopened-path regression case.
  - `reopen_not_sealed` is asserted by no test in the tree, and that is the branch TERM-1's `if reopen and reopened is None` changed. My comparison drive (R2 SAME on main and tip) is its only witness so far.
  - A named witness for the reopened path's equivalence would earn its place under the doctrine if a sabotage of `reopen` turns it red.

## Could not verify
- **No web test was run** (`npm --prefix web test` is outside the brief). The rendering in item 4 and A4 is from reading the source only.
- **How long the race window lasts in production** was not measured. My drive forced the interleaving by mock; it did not observe the race happening naturally.
- **What the reporter-facing surfaces show for a card held at `correction`** was not examined.
- **The hand's brief to maker 5056** was not read. I read the 20:02 state note and the maker's report, which quotes the brief's phrase "clears exactly when canon says a correction is confessed".
- **Door 5061's (64(b)) findings** were not seen; its vantage is separate.
- **Token cost** was not measured.

## Slips, disclosed
- **About 66 bytecode files were written into W.** All 66 `.pyc` files in W's gitignored `__pycache__` directories, timestamped 21:07, came from my `test_journey_4_maintainer_recovers` run: its subprocess passes `env={"PATH": …}` only (`test_journey_4_maintainer_recovers.py:208–211`), which drops `PYTHONDONTWRITEBYTECODE`. They are ignored by `.gitignore:5` (porcelain stays 0), and I left them untouched rather than write in W a second time. The maker's runs had already left `__pycache__` there at 20:36. To list them: `find W -name '*.pyc' -newer /private/tmp/claude-501/5060/tip.tar`.
- **One read-only command at 00:39 used `cd /private/tmp/claude-501/5060/runs && for …`**, a `cd` in a chain, against §8's rule. It only summarised captures.
- **More runs than once each,** on the export and by design of items 5 and 6:
  - AC-15 and the witness, red and green;
  - the comparison driver on main and on the tip;
  - the close leg on the tip and on main;
  - the race once.

  Each W module ran once. No `&`, no other worker's container, no walled path opened.

REFUSED
