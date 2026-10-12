*Saved verbatim by the orchestrating hand from worker 5061's round-2 SubagentHandback message (DOOR-TERM1-b round 2, the ruling-64(b) door over maker 5056's round-2 delta 6ce2bdd04..6fd610ac5; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:53 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5061, round 2: the ruling-64(b) bypass vantage over TERM-1. Branch `claude/term1-correction-hold-5056`, tip `6fd610ac5`, delta `6ce2bdd04..6fd610ac5`. I only checked. Nothing was written in W or in any repository, and there was no fetch, push or gate.

**Verdict: SAFE.** Round 1's block is cured: the close leg now holds, and its witness goes red when the cure is sabotaged. No pre-existing assertion moved. All four sabotages turn a witness red. One terminal path outside the organ still closes over an unconfessed harm: the human act `dispose_not_campus`. It is unchanged by the branch and is not a bypass of the new hold, so it is advisory A1, with a drive.

**Measured opening and close (times from `date`, IST).**
- Opened 01:29:24 on 2026-10-12. W HEAD `6fd610ac57ff82f7bf0670990d8bac6aba85a0b2`, porcelain 0 lines, containers matching 5061: 0, and my old scratch was absent. `git log 6ce2bdd04..HEAD` lists the eleven commits the maker names.
- Closed 01:51:22. W HEAD `6fd610ac5`, porcelain 0, containers 0.
- My export `/private/tmp/claude-501/5061/` is deleted. Before deleting it I confirmed with `cmp` that the three product files there were pristine.

**Method.**
- Fresh `git archive` exports of `6fd610ac5` and `a2eed0dfb`, with the walled pathspecs excluded. `sheets/`, `founder-lane/` and `sealed-lane/` were confirmed absent.
- The product-file sha prefixes at the tip match the maker's table: worker `135eb066a57d9e5f`, correction `edcd0c3436c90312`, holds `4daaf601aa1a92ad`.
- Unit runs used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5061 PYTHONPATH=<export> python3 -P -m unittest …`, one module per call. My drivers ran as `python3 -P -E -B` from a separate scripts directory.

## 1 — The claim of no checker change: true

`git diff --name-status a2eed0dfb..6fd610ac5 -- packages/spine/tests web/src evals tools` lists four files:
- `A test_ac15_worst_night.py`
- `A test_terminal_correction_hold.py`
- `M web/src/console/Holds.test.tsx`
- `M web/src/console/Holds.tsx` (product, not a test)

Nothing changed under `evals` or `tools`. The whole-branch numstat is `Holds.test.tsx 35/0` and `worker.py 54/0`.

Assertion multisets by AST (assert*/fail* calls and bare `assert`), and by text for the vitest file:

| file | before → after | removed | added |
|---|---|---|---|
| `test_terminal_correction_hold.py`, main → tip | 0 → 39 | 0 | 39 |
| `test_terminal_correction_hold.py`, round 1 → tip | 16 → 39 | 0 | 23 |
| `test_ac15_worst_night.py`, main → tip | 0 → 82 | 0 | 82 |
| `test_ac15_worst_night.py`, round 1 → tip | 82 → 82 | 0 | 0 |
| `Holds.test.tsx`, `expect(…)` chains, main → tip | 73 → 80 | 0 | 7 |

- Every line of main's `Holds.test.tsx` is still present at the tip.
- No pre-existing assertion moved, so no register entry is owed on that ground.

## 2 — The gate's new read, sabotaged in my export

After each sabotage I restored the files and checked them with `cmp`; each printed "restored: cmp equal x3". The witness is `test_terminal_correction_hold` (6 tests).

Baseline on the unmodified tip: `Ran 6 tests in 73.226s` / `OK`.

| id | form | result |
|---|---|---|
| (a) | close-leg filter removed (`worker.py:1605–1606` deleted) | **RED** `TheCloseLegHoldsOnAHarmCorrection…is_HELD_never_CLOSED`: `Tuples differ: ('closed_unverified', 'closed_unverified', 'protect_complete') != ('active', 'work_done', 'protect_complete')` (`Ran 6 tests in 89.118s` / `FAILED (failures=1)`) |
| (b) | `_correction_held` drops `correction_unreadable` (round 1's S11) | **RED** `…UNREADABLE_and_an_UNTIED_harm_HOLD…`: `{'resolved': 2, …} != {'resolved': 1, …}` (`81.166s`, failures=1) |
| (c) | `reopen = reopen or reopened is not None` (round 1's S7) | **RED** `…REOPENED_ONCE_and_now_OFF_the_reopen_base_reads_CLEAR…`: `Tuples differ: ([], [(None, 'awaiting_confession', 0)]) != ([], [])` (`74.052s`, failures=1) |
| (d) | the close-leg filter moved to after `moves` is built | **RED**, the close-leg test, same tuple message as (a) (`67.795s`, failures=1) |

Each sabotage has a witness that bites. Round 1's survivors S7 and S11 are now caught.

## 3 — Every path that writes a terminal base on a card

The brief's grep (`git grep -n "closed_\|resolved" -- packages/spine | grep -v tests`) returns 293 lines, nearly all reads. I narrowed it two ways:
- the statespec actions whose effect is a terminal base (`statespec/model.py:278, 285, 294, 308, 318, 339`): `early_not_campus`, `late_not_campus`, `merge`, `seal_proof`, `close_unverified` and `reterminalize`;
- every raw card write and every engine call site (`UPDATE spine.cards` and `commit_action(` outside `tests/`, and the migrations).

| writer | target | does it read correction holds? |
|---|---|---|
| `worker.py` `seal_proof` | `resolved` | yes, `_correction_held` over the gate's selection |
| `worker.py` `close_unverified` | `closed_unverified` | yes, since `40d581adc`; (a) and (d) bite |
| `worker.py` `reterminalize` | the prior terminal | yes, `_corrected` is `correction_holds` |
| `worker.py` `reopen_verdict_error` | `triaged` (not a terminal) | no: `BACK_TO_TRIAGE` returns early, so the card leaves carrying its correction |
| **`triage/ratify.py:435` `dispose_not_campus` (`early_not_campus`, a named human's act)** | `closed_not_campus` | **no** |
| `late_not_campus`, `merge` | — | no production caller (only comments at `holds.py:43` and `fold.py:98–102`) |
| `understand/pipeline.py:1515/1963/2059`, `walk.py:218` | `triage_review`, `understanding`, `triaged` | not terminal |
| migrations | — | no base writer (`0123` is a comment; `0126` writes `protect`) |
| every other `commit_action` call | resolve, protect and routing axes | never a terminal base |

**The drive** (`dispose_not_campus` on the tip, two fictional campuses):

*V1, the verdict-error corner.* A card reopened from `closed_not_campus`, nothing dispatched on it.
1. `issue_correction(… harmed_recipients=[one resident])` returned `True`.
2. The organ beat returned `{"resolved": 0, "returned": 1, "held": []}`. The card went to `triaged`, and its read is `[('awaiting_confession', True, 1)]` (reason, has a correction id, people).
3. `dispose_not_campus` moved it to `closed_not_campus`. The chain reads `(3, 'correction.issued'), (4, 'card.reterminalized'), (5, 'report.dispositioned')`, and its read still says `awaiting_confession`.

*V2, a triaged card that never left triage.* Same steps, same result. The chain reads `(2, 'correction.issued'), (3, 'report.dispositioned')`.

`ratify.py` is unchanged on the branch (`git diff --quiet a2eed0dfb 6fd610ac5 -- packages/spine/triage/ratify.py` exits 0). This path cannot close a gate card: its lawful bases are `received`, `understanding`, `triage_review` and `triaged`. So it is not a bypass of TERM-1's hold. It is graded as A1.

## 4 — The three named ceilings

**(1) The read-before-lock race.** Stated truly. It is still P2 and now covers the close leg as well.
- The window runs from `_correction_held`'s read to the commit, with the whole-tenant export and verify inside it.
- I drove it in round 1 and door 5060 drove it. The card ends `resolved`, its read shows the correction, and canon's reopen path stays open.
- No test witnesses it. The upgrade, re-reading under the lock and taking the card lock in `issue_correction`, agrees with `correction.py`'s own A6 note.

**(2) The open-ended holds** (`never_sent`, `no_last_inch`, `correction_unreadable`, `reach_unreadable`). Stated truly in kind, but they reach more cards than the reopened reading did.
- They now bind every never-reopened gate card (`active` or pending) and every lapsed-ask close-leg card. Round 1's G5 measured a `never_sent` card held on two beats running; main resolved it.
- By reading, an `active` card held this way has no lawful exit in the tree:
  - `active` is not in `REOPENABLE` (`model.py:57–60`);
  - the double-arm guard (`confession.py`, the `prior` SELECT and `confessed = […armed or s != "approved"]`) refuses a second confession of the same correction once the first has left `approved`;
  - nothing tasks these people.
- A pending card can be reopened, but once reopened the same hold holds its return.
- This bears on founder batch item 42 (A2).

**(3) "A pending card held here clears only by a named human's reopen."** True for `awaiting_confession`, imprecise for the rest. A reopen does not clear an open-ended hold; it only moves the card to where a confession can run (A3).

## 5 — Modules on the tip, each run once

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 6 tests in 73.226s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 130.938s` / `OK`, `[AC-15] 48 named assertions: 27 measured, 21 not-applicable by citation (interleavings run: AFTER, AT, BEFORE)` |
| test_terminal_organ | `Ran 28 tests in 51.245s` / `OK` |
| test_living_loop | `Ran 20 tests in 80.925s` / `OK` |
| test_confession | `Ran 53 tests in 56.584s` / `OK` |
| test_correction | `Ran 7 tests in 30.409s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 45.492s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 26.954s` / `OK` |

- `python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- The person-data guard (`packages.spine.pii.non_fictional_pii`) over every added line of `a2eed0dfb..6fd610ac5`: `added lines scanned: 2083 | lines with kinds: 0 | kinds: {} | whole-text kinds: []`.
- Containers: 0. Export: deleted.

## BLOCKING

**None.**

## Advisory

- **A1. `dispose_not_campus` closes a card over an unconfessed harm correction.** Driven as V1 and V2 above.
  - It is a named human's act and outside the organ TERM-1 covers. It is unchanged by the branch, and it cannot close a gate card, so it is no bypass of the new hold.
  - V1 is the corner `worker.py::_verdict_errors` already refers to the founder: "ask him if such a card ever appears". V2 shows the act reads no corrections at all.
  - AC-15's invariant counts `report.dispositioned` as a terminal over a known harm, but AC-15 does not drive this path.
  - Whether `dispose_not_campus` should refuse while `correction_holds` is non-empty is a product decision outside TERM-1, for the hand. It could be a small unit of its own, or a fork if canon is silent.
- **A2. Founder batch item 42's option (1) does not describe a lawful path for an `active` card.** It reads "the hold stands until a named human reopens and confesses, as built", but `active` is not reopenable and a second confession of the same correction is refused (item 4(2)). The hand should correct the option before he answers.
- **A3. Ceiling (3)'s wording.** "Clears only by a named human's reopen" should say that the reopen lets a confession run, and that it clears nothing for an open-ended hold.
- **A4. The new DRAFT console line is inaccurate for some holds.** "A correction on this card waits for its confession." (`Holds.tsx`) is shown for every hold except `returns_to_triage`.
  - For `last_inch_open`, `never_sent`, `no_last_inch`, `reach_unreadable` and `correction_unreadable` the confession has already ended, or no confession clears the hold, so the line is not true there.
  - The calm-line predicate is unchanged and still requires an empty list, so the calm line cannot come back over a hold.
  - Ruling 147 also has a design door check derived operator screens. Whether one is owed for this line is the hand's call.
- **A5. The race (item 4(1)) remains unwitnessed.** The maker named it as P2 and I agree with the grade.

## Could not verify

- I did not run `test_console_panel_sentences`, `test_console_lexicon`, `test_readability_floor`, `test_console_design` or the vitest suite: they are not on the brief's list. These scanners read `Holds.tsx`, and the maker says they are owed before the gate.
- "No lawful exit for an `active` card held by an open-ended hold" (item 4(2), A2) comes from reading `REOPENABLE` and the double-arm guard. I did not drive a second confession attempt.
- I drove `dispose_not_campus` on the tip only. Main's behaviour is inferred from `ratify.py` being unchanged.
- V1 and V2 issue the correction against `card.reopened` and `understand.pipeline_completed` events. These are lawful targets for `issue_correction`, but I did not establish whether a real harm correction would ever name a never-dispatched card's events; this is the corner canon does not draw.
- Token cost was not measured.

SAFE
