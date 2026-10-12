*Saved verbatim by the orchestrating hand from worker 5061's round-3 SubagentHandback message (DOOR-TERM1-b round 3, the ruling-64(b) door over TERM-1's round-3 delta 6fd610ac5..a7664287d; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:20 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5061, round 3: the ruling-64(b) bypass vantage over TERM-1. Branch `claude/term1-correction-hold-5056`, tip `a7664287d`, delta `6fd610ac5..a7664287d`. I only checked. Nothing was written in W or in any repository, and there was no fetch, push or gate.

**Verdict: SAFE.**
- `dispose_not_campus` now refuses while a harm correction stands unconfessed, and it still admits every lawful disposition I drove.
- The two sabotages that let the harm through turn both witnesses red.
- No pre-existing assertion moved, and the round adds only refusals.
- One gap is advisory, not blocking: a sabotage that over-refuses passes every witness (A1).

**Measured opening and close (times from `date`, IST).**
- Opened 05:50:50 on 2026-10-12. My clock read 05:50:50, a little before the "past 05:52" in your message.
- At opening: W HEAD `a7664287d9a770bdfe05a15247d7d1202a4a6cff`, porcelain 0 lines, containers matching 5061: 0, scratch absent. `git log 6fd610ac5..HEAD` lists the eleven commits.
- Closed 06:16:16. W HEAD `a7664287d`, porcelain 0, containers 0. The export `/private/tmp/claude-501/5061/` is deleted. I confirmed the tip files there were pristine before deleting it.

**Method.**
- Fresh `git archive` exports of `a7664287d` and `a2eed0dfb`, with the walled pathspecs excluded. `sheets/`, `founder-lane/` and `sealed-lane/` were confirmed absent.
- Round-2 copies of the six touched files came from `git show 6fd610ac5:…`.
- Tip sha prefixes match the maker's table: ratify `0d6adb2784c33cb5`, worker `78290c2591336e0c`.
- Unit runs used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5061 PYTHONPATH=<export> python3 -P -m unittest …`, one module per call. My drivers ran as `python3 -P -E -B` from a separate scripts directory.

## 1 — The claim of no checker change: true

**The checker-area files.** `git diff --name-status a2eed0dfb..a7664287d -- packages/spine/tests web/src evals tools` lists `A test_ac15_worst_night.py`, `A test_terminal_correction_hold.py`, `M Holds.test.tsx` and `M Holds.tsx`. Nothing changed under `evals` or `tools`.

**Assertion multisets** (by AST for Python; by `expect(…)` chain text for vitest):

| file | comparison | before → after | removed | added |
|---|---|---|---|---|
| `test_terminal_correction_hold.py` | main → tip | 0 → 49 | 0 | 49 |
| `test_terminal_correction_hold.py` | round 2 → tip | 39 → 49 | 0 | 10 |
| `test_ac15_worst_night.py` | main → tip | 0 → 86 | 0 | 86 |
| `test_ac15_worst_night.py` | round 2 → tip | 82 → 86 | 0 | 4 |
| `Holds.test.tsx` | main → tip | 73 → 90 | 0 | 17 |
| `Holds.test.tsx` | round 2 → tip | 80 → 90 | 0 | 10 |

**The removed lines, named.**
- `test_terminal_correction_hold.py` −3: three docstring lines (the old §42 cite and the old ceiling-3 wording). No assertion.
- `Holds.test.tsx` −2:
  - (a) the title `'4613 A1) — the panel stays silent'`, which is pre-existing on main at line 156. It now reads `'… — no calm line, whatever else the panel says'`. The test body after its title line is byte-identical (947 characters on both sides).
  - (b) the round-2 fixture line `correction_holds: [{ reason: 'awaiting_confession' }] }))`, which is not on main. It is replaced by the same entry plus `correction_event_id: CORRECTION`, and its `expect`s are unchanged.

**Product files.**
- `ratify.py` (+22 −0) adds one import, one read and one refusal.
- `worker.py` (+12 −3) changes only the docstring.
- Neither admits anything that was refused before. The only change in behaviour is a new refusal.
- The new read's session-tenant assertion adds no new way to fail: `commit_action` already asserts the same tenant (`route/apply.py:306`).

## 2 — My round-2 A1 as built

**V1 and V2 re-driven,** with a control set beside them.
- Driver: one fictional campus, five triaged cards, the organ beat with the authority, then `dispose_not_campus` on each card.
- Round 2's `ratify.py` is byte-equal to main's (`cmp`).

| card | on round 2's `ratify.py` (copied into the tip export) | on the tip's `ratify.py` |
|---|---|---|
| V1 (reopened from `closed_not_campus`, harm issued, sent back to `triaged`; holds `['awaiting_confession']`) | disposed → `closed_not_campus`, `report.dispositioned=1` | **REFUSED**: `DRAFT, not locked: a harm correction on this card is not yet made right (awaiting_confession), and 'not ours' would close the card over the people it names…`; stays `triaged`, `report.dispositioned=0` |
| V2 (never left triage, harm issued) | disposed → `closed_not_campus` | **REFUSED**, the same; stays `triaged`, 0 |
| CLEAN (no correction) | disposed | disposed → `closed_not_campus`, 1 |
| NONHARM (correction with `harmed_recipients` []) | disposed | disposed, 1 |
| CONFESSED (harm correction confessed and ended, the harmed resident gateway-accepted) | disposed | disposed, 1 |

**The cure sabotaged.** After each one I restored the file and ran `cmp` ("restored: cmp equal x2").
- W1 = `test_terminal_correction_hold` (7 tests). W2 = `test_ac15_worst_night` (3 tests).
- Baselines on the pristine tip: W1 `Ran 7 tests in 48.697s` / `OK`; W2 `Ran 3 tests in 108.530s` / `OK`.

| id | form | witness | result |
|---|---|---|---|
| (i) | the read dropped (`owed = []`) | W1 / W2 | **RED** V1 and V2: `ValueError not raised : 'not ours' closed a card over a harm correction nobody confessed` (`Ran 7 tests in 92.055s` / `FAILED (failures=2)`) / **RED** `FAILED (failures=9)`, three per interleaving: `no lost obligation: card … sealed report.dispositioned at seq 65 [70 at AFTER] over the harm correction …`, `no false-green proof: … is terminal unsealed`, and `200 != 409` |
| (ii) | the refusal downgraded to `warnings.warn` | W1 / W2 | **RED**, the same two (failures=2) / **RED** (failures=9; the same three per interleaving) |
| (iii) | the check moved before the base check | W1 / `test_triage_exits` / `test_human_act_actor` / my driver | GREEN (7 tests, 61.692s) / GREEN (36 tests) / GREEN (10 tests) / CLEAN, NONHARM and CONFESSED still disposed; V1 and V2 still refused |
| (iv), mine | over-refusal: any `correction.issued` on the card refuses | W1 / W2 / my driver | **GREEN / GREEN** / NONHARM and CONFESSED now **REFUSED** (`any_correction`) |

What these mean:
- (iii) is equivalent on lawful paths. Moving the check earlier refuses no clean card (measured). The only difference is which refusal sentence a card on an unlawful base that also carries a correction hold receives. The brief's premise for (iii), that a lawful disposition on a clean card would be refused, does not hold.
- (iv) is the over-refusal direction: a lawful disposition after a non-harm correction, or after a confession that ended with the person reached. No witness pins that it is admitted (A1).

**The census.** The maker's census matches my round-2 table.
- The content of every production `commit_action(` / `UPDATE spine.cards` / `INSERT INTO spine.cards` line, with line numbers stripped, hashes `39575e7b6e1e870e` at both `6fd610ac5` and `a7664287d` (33 lines each). Only the line numbers moved, for example `ratify.py:457` and `worker.py:1604/1667`.
- `dispose_not_campus` is the only terminal writer driven by a named human. `late_not_campus` and `merge` still have no production caller.

## 3 — AC-15's new step (`1021bdcff`, `a7664287d`)

**What the step exercises.** The stray card enters the invariants through `_report` (`self.cards.append`, line 401).
- On the cure it stays at `triage_review`.
- `no lost obligation` is exercised: its non-terminal branch admits the card as held at `TRIAGE_REVIEW` (`:1045`), and its terminal-seal loop finds no `report.dispositioned`.
- `no false-green proof` (`:1135–1153`) skips every non-terminal card, so on the green path the step steps around it, as the maker says.
- Under sabotages (i) and (ii) the step bites through three assertions per interleaving (both invariants and the 409 check), measured above.

**The two points docketed as AC15-1, from the bypass vantage.**
- **(a)** `no false-green proof` requires `card.proof_finalized` or `card.reterminalized` of every terminal card (`:1151–1153`).
  - A lawful `closed_not_campus` card (`report.dispositioned`) or `closed_unverified` card (`verification.unobtainable`) would fail it.
  - It lets nothing through, because it is stricter than canon.
  - Today it refuses nothing lawful: AC-15's trace produces no such terminal on the cure, and the module is green.
  - It is a latent false red. It also keeps AC-15 from carrying a lawful-disposition step, which is why (iv) has no AC-15 witness.
- **(b)** `TERMINAL_SEALS` (`:268`) counts `card.reterminalized`, so `no lost obligation` would treat a verdict-error return to `triaged` (V1's organ beat) as a terminal over the harm.
  - This too lets nothing through: it is a false red.
  - Today the trace has no verdict-error return, so it refuses nothing.
  - Since this round, the card such a return carries can no longer be closed by "not ours" (V1 above).
- Changing either invariant is a checker change, with a register entry.

## 4 — My round-2 A3 as built (`6286dcfec`): true as written

The tip's `_terminal` docstring now says an `active` card held by an open-ended hold "has NO exit in this tree (door 5061 round 2, item 4(2), by reading, not driven)". I re-read each premise:
- `active` is not in `REOPENABLE` (`model.py:57–60`).
- The confession wiring's double-arm guard refuses a second confession of the same correction when any prior notice for it is armed or has left `approved` (`confessed = […armed or s != "approved"]`). That covers the case stated.
- `never_sent` and `no_last_inch` are never tasked by the sweep. A quarantined correction has no event id to confess, and the only writer of `reconciled_at` is `readmit_quarantined` (`damper.py:1272`), whose refusal of event-shaped rows `correction.py`'s A11 note records. `reach_unreadable` has no snapshot.
- `late_not_campus` has no producer, and the close leg now holds too.

Ceiling (3) in both docstrings now says that a reopen lets a confession run, clears `awaiting_confession` only once that confession ends, and clears nothing for an open-ended hold. That is true. All of this is still by reading; nothing is driven.

## 5 — The shape guard (`1f10107f3`): no hole

- `Holds.tsx` admits the read only if every `correction_holds` item is a non-null object with a string `reason`. Anything else falls into the existing amber branch ("the read answered with no record"), which is never the calm line.
- The `clear` predicate is unchanged and still requires an empty list.
- The stage lines are display-only. `!!h.correction_event_id` only decides which DRAFT line shows; it cannot make a held card read clear.

## 6 — Modules on the pristine tip, each run once

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 7 tests in 48.697s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 108.530s` / `OK`, `[AC-15] 48 named assertions: 27 measured, 21 not-applicable by citation (interleavings run: AFTER, AT, BEFORE)` |
| test_terminal_organ | `Ran 28 tests in 39.875s` / `OK` |
| test_triage_exits | `Ran 36 tests in 24.212s` / `OK` |
| test_human_act_actor | `Ran 10 tests in 23.788s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 42.674s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 22.776s` / `OK` |

- `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- The person-data guard (`packages.spine.pii.non_fictional_pii`) over `git diff --unified=0 6fd610ac5 a7664287d`: `added lines scanned: 283 | lines with kinds: 0 | kinds: {} | whole-text kinds: []`.
- Containers: 0. Export: deleted.

## BLOCKING

**None.**

## Advisory

- **A1. Over-refusal by "not ours" is unwitnessed (sabotage iv).** A cure that refused any card carrying any correction passes W1 and W2. Built as it is, the cure admits a non-harm correction and a confessed, reached one (my driver), but nothing pins that.
  - It is the deadlock direction, not a bypass.
  - A W1 leg with a confessed, reached harm correction beside the clean control would pin it.
  - AC-15 cannot carry it until AC15-1(a) is settled.
- **A2. AC15-1(a) and (b) are false reds, not bypasses.**
  - `no false-green proof` would fail any lawful `closed_not_campus` or `closed_unverified` card.
  - `TERMINAL_SEALS` counts a verdict-error return to `triaged` as a terminal.
  - Neither fires in today's trace. Both are checker changes, for the hand's docket.
- **A3. The read-before-lock race now also sits in `dispose_not_campus`.** The maker named it with a `ponytail:` comment. It is P2 and unwitnessed, the same ceiling as the organ's.
- **A4. One DRAFT line is still not literally true for one hold.** `correction_unreadable` is in `CONFESSION_STAGE`, so a quarantined correction reads "A correction on this card waits for its confession." It has no correction id and cannot be confessed. The line is DRAFT under ruling 147 and his to lock; the fresh design door the maker names is owed on both lines.
- **A5. Still standing from earlier rounds.** Founder batch item 42's option (1) wording (my round-2 A2) is the hand's to correct, and `LateDisposition.tsx:96`'s omission is a separate pinned-strings item.

## Could not verify

- I did not run the web tests (`npm test`) or `tsc`: they are not on the brief's list. Item 5 is from reading `Holds.tsx` and its diff.
- Item 4 (an `active` card has no exit) is by reading. I did not drive a second confession attempt or a quarantine re-admission.
- Under (iii), I did not establish whether any test anywhere asserts the base-check sentence for an unlawful-base card that carries a correction hold. W1, `test_triage_exits` and `test_human_act_actor` stayed green.
- My CONFESSED fixture writes the confession's rows directly, as the organ's own fixtures do. I did not compose that confession through the console route on a triage card.
- Token cost was not measured.

SAFE
