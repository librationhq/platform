*Saved verbatim by the orchestrating hand from door 5074's round-5 SubagentHandback message (DOOR-AC10-a round 5: the ordinary door over AC-10's round-5 delta `f2ae64dbd..b999170f4`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 14:05 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5074, round 5: the ordinary door's re-read of AC-10's round-5 delta `f2ae64dbd..b999170f4` on `claude/ac10-crash-5021` (3 commits, 6 files, +238/−35). It covers the record and the delta only; my round-4 SAFE on `f2ae64dbd` stands. Report-only: nothing edited, committed, pushed or fetched; no `gh`.

**Verdict: SAFE.** Both of my round-4 advisories are cured, and I measured each cure through whole beats.
- A foreign refusal is now counted `refused_other` on its own row and logged at ERROR, and the loop goes on, so the ambiguous person after it is reached.
- `spine_app`'s DELETE of a staged resend seal is now a live harness probe, refused by privilege.
- Every module is green, and the apply harness prints `db-apply: GREEN`.
- One residue remains, graded advisory (P2) below: a row refused by a foreign trigger never counts as a closed channel.

**Opening (measured).**
- Clock (`date`): 13:51:48 IST at start, 14:04:27 IST at close.
- W's HEAD: `b999170f4f766ccdf8e695259e7e35e113ec29af` at start and close. `status --porcelain --ignored`: 0 lines both times.
- Containers named 5074: 0 at start and 0 at close.
- Read first, in full: the maker's round-5 report, my round 4, and door 5075's round 4.
- Export: `git archive b999170f4 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. Walled names in its listing: **0**.
- Every test ran with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5074 python3 -P`, one module per call. Where I filtered output with `grep`, I read unittest's own result lines.

## 1. A-r4-1, cured: both shapes through whole `worker.beat`s

I ran `probes/probe_r5.py` on a fresh database, with the send logger formatted as `%(levelname)s %(message)s`.

**Beat 2, the "fills once" shape.** The oldest notice D has a receipt a writer forged on its sms row, while the provider's list holds the real one. Notice C is ambiguous, past the window, and comes after D in the loop. Notice A is left over from beat 1.
- `dispatch.reconcile: {'reconciled': 1, 'resent': 2, 'waiting': 0, 'exhausted': 0, 'raced': 0, 'ended': 0, 'refused': 2, 'refused_other': 1}`; `errors: {}`.
- The ERROR line, verbatim: `ERROR reconcile: a trigger not 0129's refused delivery 6afaffdc-4528-497d-8b05-44b268cf32d1, and the loop went on: delivery 6afaffdc-4528-497d-8b05-44b268cf32d1: the provider receipt is what a carrier answer is matched against — it fills once and never moves`.
  - It carries a delivery id and the sentence, and no name, number or address.
  - The `CONTEXT:` line is not part of `message_primary`, so it does not appear.
- **The later person is reached.** C ends at `('dispatched', 2)` and `('gateway_accepted', 2)`: resent, then driven.
- D: email `('dispatched', 1)` (reconciled); sms `('outcome_ambiguous', 1)`, its forged receipt still there (`True`).
- The INFO beat line: `"reconcile": {"reconciled": 1, "resent": 2, "waiting": 0, "exhausted": 0, "raced": 0, "ended": 0, "refused": 2, "refused_other": 1}`.

**Beat 1, the reset shape** (as in round 4).
- `dispatch.reconcile: {…, 'resent': 2, …, 'refused': 2, 'refused_other': 0}`; `last_inch: {'opened': 1, …}`; `errors: {}`.
- A's task: `['outcome_unknown']`. B ends at `('dispatched', 2)` and `('gateway_accepted', 2)`.
- Two WARNING lines, verbatim. Beat 2 repeats them for A's rows.
  - `WARNING reconcile: the schema refused the resend of delivery e4d1ee1a-9824-401a-a7dd-9cb0e7f3bb23: delivery e4d1ee1a-…: it was already resent on ambiguity once — the bound is one resend, and the first one's seal is on the record`
  - The same line for `89c07d59-1686-48cc-afda-cbcb4179f907`.

**What an operator sees, round 4 against round 5.** The console carries none of this, in either round: it serves only `last_beat_at`. Everything below is the worker log.

| Refusal | Round 4 | Round 5 |
|---|---|---|
| 0129's own (`delivery_resend_is_once` or `delivery_resend_is_live`) | Matched by phrase. One WARNING per row with the id and sentence, plus `refused: N` in the INFO beat line. | Matched by **constraint name**. The same WARNING, plus `refused: N`. |
| A foreign trigger's (P0001 or 23514) | It propagated. It showed only as `dispatch.reconcile.error` inside the INFO beat line, not in `errors`, with no WARNING. **The loop stopped at that row on every beat**, and C was never reached. | One **ERROR** per row with the id and sentence, plus `refused_other: N` in the INFO beat line. **The loop goes on**, and C is reached. |
| A phrase-bearing foreign one (door 5075's A1) | Miscounted as `refused` and logged as a resend refusal | `refused_other` at ERROR (the maker's new witness, green) |

## 2. The residue, graded

**What I measured.**
- D's sms row is refused on every beat. Its lookup answers, so it takes the reconcile path, never the resend.
- It stays `outcome_ambiguous` with attempt 1 and no resend seal, so `restore_reach._EXHAUSTED` (`attempt_count > 1` or a seal) is false.
- No task opened for D (`D tasks: []`).
- Had D's other channel also been closed, no task would open either: the refused row never counts as a closed channel.

**Grade: advisory, P2** (THE LAWS' bar: it weakens quality).
- It needs a writer to put a receipt on an ambiguous row, and no product path does that.
- It is not silent: an ERROR line names the row on every beat, and `refused_other` sits in the beat line.
- It is not P1, because no committed verdict changes and the build is not blocked.

**The smallest cure, if the hand takes it.**
- Persist the refusal on the row. A same-state UPDATE of `detail` is lawful under 0089's identity clause. Then let `restore_reach._CLOSED` treat an `outcome_ambiguous` row carrying that mark as closed.
- That is the maker's `ponytail:` upgrade ("the refused row counts as a closed channel"), made readable to the predicate.
- Keying on `receipt_ref IS NOT NULL` alone would be wrong: 0089 admits `dispatched → outcome_ambiguous`, which would legitimately carry a receipt.

## 3. A-r4-2, cured

- **The probe** at `db/apply_harness.py:1924–1925`: `psql(resent + "DELETE FROM " + seal + "; ROLLBACK;", tenant=TENANT, user="spine_app", expect_fail=True, named="permission denied")`.
  - It sits beside the owner's DELETE at `:1919–1920`.
  - It sits inside the same `resent` transaction, so a seal exists to be deleted.
- **The comment** at `test_migrations.py:1377–1380`: a dated correction placed directly after "spine_app's DELETE, which is refused by privilege (42501 — 0116 grants spine_app no DELETE), not by this guard", saying the refusal is now live in the harness, `named="permission denied"`.
- **The harness, run once** with `python3 -I -B` through a wrapper that changes only `CONTAINER` to `spine-scratch-pg-5074`: exit 0.
  - `• applied 0129_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled eb309bde5e31…`
  - **The probe's line:** `• the resend's seal is kept (0129 round 3): its literal and its delivery_id rewritten refused BY NAME for spine_app and the owner, the owner's DELETE refused BY NAME, spine_app's refused by privilege (42501), and the fold's `folded` flip admitted`
  - `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`
  - Containers named 5074 afterwards: 0.
- My probe also measured the refusal directly: `[priv] spine_app DELETE refused: InsufficientPrivilege 42501 permission denied for table event_staging`.

## 4. The product change `b55087eff`, read whole

**The catch** (`send.py:1946–1983`).
- `except (CheckViolation, RaiseException) as exc:`
- If `exc.diag.constraint_name in _RESEND_GUARDS`, it logs `_LOG.warning(…)` and counts `refused`.
- Otherwise it logs `_LOG.error("reconcile: a trigger not 0129's refused delivery %s, and the loop went on: %s", …)` and counts `refused_other`.
- `_RESEND_GUARDS = ("delivery_resend_is_live", "delivery_resend_is_once")` (`:1992`), and the two RAISEs in 0129 carry those names (`0129:269–270`, `:282–283`).
- The loop continues either way. `refused_other` is a new key in the counts dict.

**Is any refusal a person is owed now counted rather than raised? No.**
- On this path the guards are integrity guards: 0071/0089's "fills once", the accept anchor, the history columns, and the honest-state edge list at `0129:236`. Counting does not admit the write, because the move's transaction rolls back and the row is left as it was. The forged row is unchanged, as measured.
- The honest-state "no such edge" refusal is not reachable from the reconcile: the compare-and-swap pins `OLD.state = 'outcome_ambiguous'`, and `_ACCEPT_STATE[channel]` lands exactly on 0129's channel-checked edges.
- Freeze and consent are not asked here. They are asked at the drive, which this catch does not touch.
- Every custom SQLSTATE raised anywhere in the migrations is 23514 (`grep`: 27 occurrences, no other code), and a plain RAISE is P0001. So "any other trigger's" refusal in the docstring is exactly what the catch covers in this tree.
- Errors outside those two classes still propagate: unique, foreign-key, privilege, `KeyError`. One small wording point: a plain table CHECK violation would be logged as "a trigger not 0129's", but none is reachable on this path.

**The words.**
- The docstring ("A refusal by the schema itself (0129's trigger) is COUNTED `refused` … so is any other trigger's, COUNTED `refused_other` and said at ERROR") is true to the bytes.
- The `ponytail:` comment ("a `refused_other` row is said, never closed … The upgrade … the refused row counts as a closed channel") is true to what I measured in item 2.

## 5. The record (`b999170f4`) and 0129

- **Append-only.** Over the round, `exchange/CHECKER_CHANGES.md` is `69 0`.
- **0129 is `13 2`.** Its two removed lines are exactly these, and both the note and 0129's new paragraph (d) (`0129:69–77`) name them plainly ("each `;` moved below its new USING clause"):
  - `            coalesce(notice.state, 'not visible to this writer');`
  - `            'record', NEW.delivery_id;`
  - 0129 has never landed (`git ls-tree … a2eed0dfb … | grep -c 0129` = 0, the maker's check), so editing it does not rewrite landed history.
- **The dated correction** to round 4's phrase-match line sits directly under round 4's item-6 line. It says "a plpgsql RAISE carries no constraint name" was true of those two RAISEs as written, never of plpgsql.
- **The quotations,** checked against the saved reports:
  - Door 5075: "**Verdict: SAFE.**" (`DOOR-AC10-b-r4-5075.md:5`), BLOCKING "**None.**" (`:105`), "RULING 123: not engaged (measured)" (`:122`), advisory A1.
  - Mine: "**Verdict: SAFE.**" (`DOOR-AC10-a-r4-5074.md:5`), "**None.**" (`:127`), A-r4-1 and A-r4-2, and A5 unchanged.
  - All accurate, line numbers included.
- **Every changed assertion is quoted before and after, with its refusal first.** `test_a_REFUSAL…` part (2) moves from `assertRaises(RaiseException)` + "fills once" to reach, an exact count, the ERROR line and the forged row left as it was. The two helper catches widen to `(CheckViolation, RaiseException)` with their sentence assertions unchanged. The new witness, the harness probe and `test_migrations` (comment only) are listed too.
- **The revert line.** The literal `git revert 9da80df3b … 1e2ff22ea` (32 commits) equals `git log --format=%h a2eed0dfb..9da80df3b` (`diff` empty). `b999170f4` is named in words.

## 6. Runs

| Module | Result | Exit |
|---|---|---|
| `test_ac10_crash_replay` (full default) | `Ran 17 tests in 160.311s` / `OK` | 0 |
| `test_send_worker` | `Ran 20 tests in 20.303s` / `OK` | 0 |
| `test_restore_reach` | `Ran 16 tests in 17.180s` / `OK` | 0 |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 43.548s` / `OK` | 0 |
| `test_migrations` | `Ran 10 tests in 0.451s` / `OK` | 0 |
| `test_schema_immutability` | `Ran 5 tests in 21.200s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 40.121s` / `OK` | 0 |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 12.879s` / `OK` | 0 |
| `test_stranger` (indexed copy) | `Ran 34 tests in 5.274s` / `OK` | 0 |
| `test_tenancy_guard` | `Ran 11 tests in 20.083s` / `OK` | 0 |
| `test_cascade_wire` | `Ran 11 tests in 19.440s` / `OK` | 0 |
| `test_journey_3_recipient_guided` | `Ran 1 test in 31.181s` / `OK` | 0 |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 30.941s` / `OK` | 0 |
| `test_workorder` | `Ran 76 tests in 22.945s` / `OK` | 0 |
| `test_console_lexicon` | `Ran 17 tests in 0.461s` / `OK` | 0 |

- **The floor table** (from `test_ac10_crash_replay`): `SEED 20261011, 100 trials per point per channel, 1000 rows`. Outcomes: 400 driven once / 301 resent once / 151 reconciled / 148 resent with the duplicate visible and linked. 0 rows read FAILED.
- **The indexed copy:** `git init` + `add -A`; 1,757 files, equal to the tip's tracked files outside the walls.
- **Map:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Web suite, not run, as the brief says.** `git diff --name-only f2ae64dbd b999170f4` lists six files: `db/apply_harness.py`, 0129, the register, `send.py`, `test_ac10_crash_replay.py` and `test_migrations.py`. Files under `web/`: 0.
- **Person-data guard** over `f2ae64dbd..b999170f4`: `• person-data: ✓ clean over 238 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`. 238 is the sum of the numstat additions.

**Close.**
- W's HEAD is unchanged and its porcelain empty. Containers named 5074: **0**. H's porcelain is still 5 entries.
- The export, the indexed copy and the tar are deleted.
- Kept in `…/scratchpad/5074/r5/`: the logs, `apply.txt`, `probe_r5.txt` and `revert_line.txt`. The probe script `probe_r5.py` is in `…/scratchpad/5074/probes/`.

## BLOCKING

**None.**

## Advisory

- **A-r5-1 (P2). A row refused by a foreign trigger is said but never closed** (item 2).
  - Measured: no task opens for D, and if D's other channels all closed, D's person would wait with no human.
  - It is tamper-only, and an ERROR line names the row on every beat.
  - Smallest cure: mark the refused row with a same-state `detail` UPDATE and let `restore_reach._CLOSED` read the mark.
- **A5 (round 2), unchanged:** PS-104's 60 s is below PS-9's 300 s. It is the founder's, batch item 50.

## Could not verify

- **I re-ran none of the maker's round-5 sabotages** (the phrase match restored; the name removed; the foreign catch removed; the ERROR line removed; the GRANT-DELETE red). The behaviour they guard is measured above through whole beats.
- **`test_governed_handoff_races`** was not on my list.
- **Tests that delete staged rows** (`test_console`, `test_console_quarantine`, `test_human_act_actor`, `test_damper`) were not run.
- **Multi-process workers, real adapters with a real `lookup`, CI's Python 3.12, and the full oracle.**

SAFE
