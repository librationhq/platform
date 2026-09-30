*Saved by the orchestrator from door 4767 (SMS-1 plan, re-check of Errata 1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4767, delta re-check: ERRATA 1 to the SMS-1 plan (investigator 4749), after my refusal (B1, B2; A1–A15)

## Basis
- **Who I am.** Door 4767, Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high; I ran as defined.
- **Independence.** I made none of the plan or the errata. I refused the plan in my first report and judge the cure now; I built none of it. No agent spawned, nothing pushed, no network, no `gh`.
- **What I judged.** C `exchange/session-prepared-2026-09-25/investigations/sms-accept-rung-INV-4749/SMS1-PLAN-ERRATA-1.md`: sha256 `dcd930f10e42f5067c91f3ef351982b7a5e1cb72b1fef5879b86ccfd23aa8b6d`, 339 lines by `wc -l`, untracked in C at HEAD `ac20fec60`.
- **Tips.** `main` `85434a0e…`; DL-1 `c3e62e5c…`; r17 `d3c31be4…`, all as before. C's rulings file carries rulings 175–179. From their headings, 178 (RA-1's guard per direction) and 179 (AU-2d's notice waits) do not touch SMS-1.
- **What I read.** The errata, whole, and each cite I rest on below, against the bytes.
- **What I ran.** All of it in my own scratch worktree (at `main`, recreated and removed) and my own container.
  - **Probe v2.** The errata's product design: `door=`, placed after the status word and before the complaint's suppression; `_STAMPS_THE_ACCEPT`; `_DELIVERED_RUNG`; the wire seal; `door="email"` at the route. It was never committed. Two forms were run:
    - the constant passed as written, a tuple (diff sha256 prefix `97c7fc416e2b09c5`);
    - the constant passed as a list (`cc8d22396cf704fa`).
  - **Scratch renderings of the errata's own legs:**
    - E-2's `FakeWire` `refs`/`report(…, door="sms", wire=self.wire)`;
    - J-5's line `reaching.report(self.conn, loop.T1, loop.EP[loop.OKAFOR])`;
    - `test_confession:1667`'s report before the final tally.
  - **The runs:**
    - those legs at the untouched product;
    - the same legs under probe v2;
    - W-7's four legs under v2, and again with the door check removed (σ-door);
    - the matrix, `test_cascade_cancel` and `test_send_worker` under v2;
    - `archmap --check` under v2.
- **Clock** (`date`): 02:27:13 → 02:36:11 IST, 2026-10-01.

## B1: cured as the hand decided
- **(a) Journey 5 is the fourth bound file (§4 table, contract line 21), with its report leg, first red, σ and digest.**
  - **First red at `main`, measured** (legs only, product untouched; `Ran 1 test in 18.773s`, `FAILED (errors=1)`): `test_journey_5_verifier_establishes.py`, the new line, `TypeError: record_dlr() got an unexpected keyword argument 'door'`. This is exactly as the errata predicts.
  - **Under probe v2 the whole journey passes:** `Ran 1 test in 21.743s`, `OK`. This settles what the errata (§5, §9) and my first report left open: no leg after `:199` moves.
  - Its σ (delete `("sms","delivered","dispatched")`) raises `ValueError` at the new line. CONFIRMED by reading `record_dlr`'s no-key branch.
- **(b) `test_confession:1667` plays the report and keeps `reached`.**
  - At `main`: `TypeError … 'door'` at the new call (`Ran 1 test`, `FAILED (errors=1)`).
  - Under v2: `Ran 1 test in 17.955s`, `OK`.
  - `confession.py:1511-1516` therefore stays true without edit.
- **(c) The 55-module done-condition.**
  - All 55 modules exist at `main` and at r17 (`git cat-file -e` over each: none missing).
  - Every module that went red under my first probe is in it.
  - My census had three modules the 55 lacks: `test_client`, `test_console`, `test_proof_chain`. They are grep false positives, not omissions:
    - `test_client`'s `adapter=` is the model client's (`adapter=ANTHROPIC`, `:466`);
    - `test_proof_chain` names `run_send` in comments only;
    - `test_console` matches none of the send-path patterns;
    - and all three were green under the probe.
  - The errata's grep (a) reproduces at 41 (`git grep -l -E … | wc -l` → `41`).

## B2: cured, with one trap in the wording
- **With `_STAMPS_THE_ACCEPT` passed as a list, no email behaviour changes.**
  - Under v2, main's `test_legacy_email_null_accept_anchor_fills_once_then_stays` gives `… ok`.
  - The module's remaining reds are the SMS cells and tests W-5 already plans for (`FAILED (failures=12)`).
  - `test_cascade_wire`'s accept-moment test reddens at `:585` (`['dispatched', 'dispatched'] != ['dispatched', 'gateway_accepted']`), W-8 group (i) as listed.
- **The `_move` docstring (`send.py:195-204`) is now in §4**, with the four things it must say.
- **The trap.** The errata spells the constant as a tuple and says `_move`'s `"accept"` parameter "reads that constant". Passed as written, it breaks every move:
  - `psycopg.errors.InvalidTextRepresentation: malformed array literal: "(dispatched,gateway_accepted)"`, psycopg 3.3.4, raised from `_move` at `send.py:218`;
  - psycopg adapts a tuple as a record, not an array.
  - It cannot land silently, because every send test reddens, and the fix is one token (A1).

## A1–A15, answered truthfully?
| item | answer in the errata | checked |
|---|---|---|
| A1 E-2's σ | narrowed to `_REACHED` gains `dispatched` | CONFIRMED (`confession.py:1606-1610`; `correction.py:434-471`) |
| A2 E-1's conditional | removed; SB-1 brings its own witness | CONFIRMED |
| A3 `door=` | keyword `door`, placed after the status word and before the complaint's suppression; two-field sentence; Bounce leg; `"door"` added to the node tuple | DRIVEN under v2 (below) |
| A4 r17 | corrected with its hunks; the second lander recomputes its digests | CONFIRMED against r17's `git diff -U0` |
| A5 rule 36 | decided: a records landing carrying the rulings file through 171 precedes SMS-1 (D-11); second option named | lawful |
| A6 readers | calm sentence, "unreached" after a late report, late-disposition wording (a DRAFT, not seated, to his queue), REHEARSAL docket line | CONFIRMED; nothing of his is edited |
| A7 words and buildability | added; W-4 built inline and notice-scoped; the rehearsal plays the report by SQL-read `receipt_ref` | CONFIRMED by reading |
| A8 D-1 (a) | presumed ruling, with its reversal cost and undo; option (b) his | CONFIRMED |
| A9 | named for U5/DM-1 | CONFIRMED |
| A10 register | paragraph replaces D-9; the moved assertions are treated as acceptance-rule changes authorized by 161, judged by the bypass door; entry 22 distinguished | lawful under ruling 64's narrowing (`STANDING_AUTHORITY.md:218-239`) |
| A11 W-5 | keyed by symbol and test name; each test's first red tabled | CONFIRMED against my DL-1 run (the sequences test's `:781` landing check first) |
| A12 | E-2 not in the named E\*; ruling 159 route named | CONFIRMED |
| A13 | cost cite corrected to my measurements | CONFIRMED |
| A14 | F-2 withdrawn; SB-1 keeps " delivered first" or moves its readers | CONFIRMED |
| A15 | W-8 split into literal (rung is the subject) and symbol (it is not) | CONFIRMED; E1's rule (`test_living_loop.py:2067-2070`) |

## W-7, driven under the errata's placement
Probe v2, list form, 02:33:11, `Ran 1 test in 19.014s`, `OK`. All four legs are on SMS rows seated at `dispatched`.
- **Delivery:** `200 {'disposition': 'accepted'} | row dispatched | seals +0 | tasks opened [] | sms suppression []`
- **Bounce:** `200 {'disposition': 'accepted'} | row dispatched | seals +0 | tasks opened [] | sms suppression []`
- **Complaint:** `200 {'disposition': 'accepted'} | row dispatched | seals +0 | tasks opened [] | sms suppression []`
- **Each log line is the two-field sentence**, for example: `email webhook: failed event refused — a 'sms' delivery answered through the 'email' door is refused, never absorbed`. Each is followed by `carries ref: False | carries endpoint: False | carries member: False`.
- **The carrier's half:** `row gateway_accepted | payload {'from': 'dispatched', 'to': 'gateway_accepted', 'detail': 'dlr:delivered', 'wire': 'fake', 'channel': 'sms'}`.
- **The library through the wrong door:** `refused: a 'sms' delivery answered through the 'email' door is refused, never absorbed`.
- **σ-door on v2** (only the check removed; 02:33:42, `OK`):
  - Delivery: `row gateway_accepted | seals +1`;
  - Bounce: `row failed | seals +1 | tasks opened [True]`;
  - the library through the wrong door: `NOT refused`.

  The errata's σ-door claim ("Bounce → `failed` plus a task, both silent") is now measured, the task included.
- **Incumbents under v2:** `test_cascade_cancel` `Ran 20 tests`, `FAILED (errors=1)` — only `test_a_FAILED_primary…`, which W-6 re-seats. `test_send_worker` `FAILED (failures=5)` — the W-8 lines. `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

## What a person sees
Unchanged from my first report. The errata edits no seated word. The late-disposition redraft goes to the hand's queue marked "DRAFT — not seated". The calm sentence and D-1 (b) go to him as observations.

## BLOCKING
**None.**

## Advisory
- **A1. Spell `_STAMPS_THE_ACCEPT` as a list, or have `_move` pass `list(_STAMPS_THE_ACCEPT)`.**
  - As written (a tuple read directly), every `_move` fails with `malformed array literal: "(dispatched,gateway_accepted)"` (measured above).
  - It is loud, not silent, but it is the errata's own words that lead there.
- **A2. §8's list of reds at W still says "E-3's literal lines".**
  - After A15, journey 4's and the loop's first-test lines become symbol conversions, which are green at W.
  - So E-3's only red at W is the rehearsal's `:953` report call (`TypeError … 'door'`, by the same mechanism measured for J-5).
  - Name it so, or the W-maker will look for reds that do not come.
- **A3. The done-condition's cost.**
  - 42 of the 55 modules summed to 2009.8 s under load in my first probe (`join` of my measured walls with the errata's list); `test_governed_handoff` alone took 642.5 s.
  - Expect roughly 35–45 minutes per run, twice (W and B). Plan the budget; this is not a defect.
- **A4. Close the database after `test_send_worker`.**
  - That module's class leaves its database running: after my d3 run, `spine-intake-test-pg-4767` was still up on 10268, and I removed it (Closure).
  - A W or B maker running the 55 sequentially should expect to remove its own container at the end, as the standing brief requires.

## Could not verify
- The builder's bytes. Probe v2 is my rendering of the errata's design, not SMS-1.
- I ran only journey 5's and `test_confession:1667`'s new legs, plus W-7's legs. I did not write or run W-4, W-5, W-6, E-1, E-2 or E-3 as the errata specifies them, nor the 55-module run.
- `test_stranger`'s refusal naming four files (§8 "At B") was not run.
- r17 and CI (Linux, Python 3.12) were not run.
- Idle seconds: load1 ran 6.9–18.3 during these runs.

## Closure
- **Container.** `spine-intake-test-pg-4767` was left up by `test_send_worker`'s class. I removed it with `docker rm -f -v` (the db_util command), 02:36:11.
  - `docker ps -a --filter name=spine-intake-test-pg-4767` gives 0 lines, and port 10268 has no listener.
  - The newest dangling volume dates from 2026-09-15; none is mine.
- **Worktree.** Porcelain 0 after restore; `git worktree remove` rc 0; `worktree list | grep -c scratchpad/4767` gives 0.
- **Processes.** No process of mine is running.
- **Scratch.** Writes only under `<S>/4767/delta/`: the probe script, the witness-leg script, the drive, and the runs and diffs.
- **Harness.** It refused nothing this round.
- **Walls.** No walled path, no `cd`, no `&` chain. Fictional data only; no number was printed.

SAFE
