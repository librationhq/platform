*Saved verbatim by the orchestrating hand from maker 5021's round-4 SubagentHandback message (M-AC10 round 4 on `claude/ac10-crash-5021`, `b53f41209..f2ae64dbd`: the record corrections from doors 5075 r3 and 5074 r3, the narrowed per-row catch with its WARNING line, the exact refused-row witness; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:00 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5021 — AC-10 round 4, `claude/ac10-crash-5021`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/ac10-crash-5021`

All eight items are done, one commit each, stacked on top of `b53f41209`. Nothing was rewritten, pushed or fetched, and no `gh` was used. The new tip is `f2ae64dbd3e8944b452fb335c018a80812cad00d`. Every run listed below is green, and the floor table again shows 1,000 rows with 0 FAILED.

## State
- **Start:** 12:42:33 IST. HEAD `b53f412093b72166bf1264575226d4a9d9b214a5`, `status --porcelain --ignored` 0 lines, 0 containers named 5021.
- **Close:** 12:59:44 IST. HEAD `f2ae64dbd`, porcelain 0, 0 containers named 5021. My scratch export of `e4717859e` is removed.

## Items (one commit each)
Items 1–5 change records only. Each correction is a dated line placed directly after the sentence it corrects. Over the round, 0 lines were removed from `exchange/CHECKER_CHANGES.md` (24/0) and from 0129 (24/0).

1. **`45357fc1b` — 5075 A1.** After 0129's "A folded seal is also in `spine.events`", and mirrored as one line in entry 32: the sentence is true when the fold made the flip and false when a writer did. The fold selects only `folded = false` rows, so a seal a writer flipped is never sealed into `spine.events`. The once-bound still holds, because the trigger reads the staged row (door 5075 measured the second resend REFUSED). The general gap is docketed as STAGING-1, outside AC-10.
2. **`42ccc270f` — 5075 A2.** The ceiling now reads "the table owner or a superuser", in 0129 and in entry 32's CEILINGS. In this tree the owner is the superuser. I measured it myself on worker 5021's fresh test database: `spine.event_staging owner, rolsuper, rolbypassrls: ('postgres', True, True)`.
3. **`e2e4acb2d` — 5075 A3.** I reproduced both missing reds from an export of `e4717859e` (0 walled names in its listing) and recorded each beside its round-3 claim:
   - (a) The round-3 tip's schema witness over the `e4717859e` tree: `Ran 1 test in 17.119s` / `FAILED (failures=6)`. The sixth is `AssertionError: -1 is not an instance of <class 'str'> : owner: the staging table truncated ADMITTED (rowcount -1)`.
   - (b) The round-3 tip's `apply_harness.py` over the `e4717859e` schema (`python3 -I -B`, `spine-scratch-pg-5021`): exit 1 after 39 s, first line `✗ expected refusal but succeeded (as spine_app):`, at the first tamper probe.
4. **`fb29b002e` — 5075 A4 = 5074 A-new-1.** Corrections after the 0129 authorization comment in `test_migrations.py` and after entry 32's matching sentence now say what is witnessed where:
   - Live in the harness: the two rewrites refused `named="resend_seal_immutable"` as both roles, and the owner's DELETE refused by the same name.
   - TRUNCATE is witnessed only in `test_the_SCHEMA…`, for the owner.
   - `spine_app`'s DELETE is refused by privilege (42501), not by the guard.
   - The comment stays inside the 0129 block that `_authorization_comments()` reads. No assertion moved.
5. **`4bccfe221` — 5075 A6.** Round 3 touched three existing checker-relevant files: `test_migrations.py` (+26/−1), `apply_harness.py` (+49/−10) and `ARCHITECTURE_MAP.md` (+2/−2).
6. **`3b84cbc87` — 5074 A-new-2, a code change.**
   - The per-row catch now counts only 0129's own two sentences ("already resent on ambiguity once", "may still be served"), matched in `exc.diag.message_primary`. A plpgsql RAISE carries no constraint name, so I matched on the text.
   - Each counted refusal logs one WARNING with the delivery id and the trigger's sentence: records, never people.
   - Any other `RaiseException` propagates as before.
   - Red first: `AssertionError: no logs of level WARNING or higher triggered on packages.spine.notify.send` (`Ran 1 test in 18.093s` / `FAILED (failures=1)`).
   - Green: the class gave `Ran 11 tests in 19.021s` / `OK`.
   - Sabotages: with the log line removed, the same red; with the narrowing removed, `AssertionError: RaiseException not raised` (0089's "fills once" was swallowed).
   - Registered in entry 32, round 4 part 1, before and after.
7. **`acd983eb5` — 5074 A-new-3 = 5075 A5.**
   - Before: `assertGreaterEqual(out.get("refused", 0), 2, out)`. After: a residue baseline taken at the same clock, then `assertEqual({k: out[k] - base[k] for k in out}, {**dict.fromkeys(out, 0), "refused": 2, "resent": 2}, (base, out))`.
   - Red first, showing the hole: with the refused count doubled, the old form passed (`Ran 1 test in 17.632s` / `OK`) and the exact form fails (`… 'refused': 4} != {… 'refused': 2}`, `FAILED (failures=1)`).
   - Green: the class gave `Ran 11 tests in 19.175s` / `OK`. Registered in part 1.
8. **`f2ae64dbd` — the round-4 note** in entry 32, part 2:
   - both round-3 verdicts quoted with your saved paths (5075: "**Verdict: SAFE.**", "RULING 123: not engaged (measured)"; 5074: "**Verdict: SAFE.**");
   - what each commit changed; no assertion of an existing checker moved; round 4's count is one existing file (`test_migrations.py`, comments only);
   - every red listed;
   - the literal revert line through `acd983eb5`, with the note's own commit named in words because a commit cannot carry its own hash;
   - doors owed: 5075, then 5074, record and delta only.

## Runs at the tip
One per shell call, `SPINE_TEST_WORKER=5021`.

| Run | Result |
|---|---|
| `test_ac10_crash_replay` (full default) | `Ran 16 tests in 139.312s` / `OK`, 140 s |
| `test_send_worker` | `Ran 20 tests in 17.397s` / `OK` |
| `test_restore_reach` | `Ran 16 tests in 17.408s` / `OK` |
| `test_migrations` | `Ran 10 tests in 0.452s` / `OK` |
| `test_schema_immutability` | `Ran 5 tests in 17.689s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 35.728s` / `OK` |
| `test_fictional_register` | `Ran 13 tests in 12.174s` / `OK` |
| `test_stranger` | `Ran 34 tests in 4.772s` / `OK` |
| Apply harness (`python3 -I -B`, `spine-scratch-pg-5021`) | exit 0, 59 s; `• the resend's seal is kept (0129 round 3): …` and `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL` |
| `archmap --check` | byte-equal to regeneration, exit 0 |
| Person-data guard over `b53f41209..HEAD` | `✓ clean over 137 added line(s) in 5 file(s)` |

The floor table read `SEED 20261011, 100 trials per point per channel, 1000 rows`, 0 FAILED: 400 driven once, 301 resent once, 151 reconciled, 148 resent with the duplicate visible and linked.

## Files (round 4, `b53f41209..f2ae64dbd`)

| File | +/− | sha256/16 at tip |
|---|---|---|
| `db/migrations/0129_an_ambiguous_send_reconciles_or_resends.sql` | 24/0 | cf061089552f75c6 |
| `exchange/CHECKER_CHANGES.md` | 24/0 | abec8b704b1521db |
| `packages/spine/notify/send.py` | 21/1 | 324e70a650d911a4 |
| `packages/spine/tests/test_ac10_crash_replay.py` | 58/2 | a13a8094ff8a55ba |
| `packages/spine/tests/test_migrations.py` | 10/0 | 6dcc4a75528f017b |

## What I did not do, and why
- **No re-measurement of 5075's two items.** I did not re-measure the writer's `folded` flip keeping a seal out of `spine.events` (item 1), or the non-superuser-owner TRUNCATE (item 2). Both corrections cite door 5075's measurement. The only thing I measured for them was this tree's owner being the superuser.
- **Not run:** `test_cascade_wire`, `test_delivery_receipt_matrix`, `test_tenancy_guard`, the journeys, `test_workorder`, `test_console_lexicon`, `test_governed_handoff_races` and the web suite. They are not on round 4's list, and round 4 adds no SQL statement: the code change is a Python catch and a log line.
- **The STAGING-1 gap** is named and docketed, not cured. It is outside AC-10 and older than this unit.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac10-crash-5021 revert --no-edit f2ae64dbd acd983eb5 3b84cbc87 4bccfe221 fb29b002e e2e4acb2d 42ccc270f 45357fc1b b53f41209 25056ee78 a87ec0add 0ba336ede 62a2cfdf9 d8b770aaf e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`

Branch tip (local only; not pushed):

f2ae64dbd3e8944b452fb335c018a80812cad00d
