*Saved verbatim by the orchestrating hand from maker 5021's round-3 SubagentHandback message (M-AC10 round 3 on `claude/ac10-crash-5021`, `e4717859e..b53f41209`: door 5075's B1 — the staged-seal bypass — cured by a 0127-style guard, plus the loop, the two exact assertions, three small fixes and the record; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:10 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5021 — AC-10 round 3 report. Branch `claude/ac10-crash-5021`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/ac10-crash-5021`.

All six build items are done, one commit each, and every module, the apply harness and the web suite passed once at the new tip `b53f41209`. Door 5075's blocking finding (B1) is cured. Commits are local only: nothing pushed or fetched, no `gh`.

## State at start and close
- **Start.** I measured three times: 07:31:11, 11:42:17 and again after the second session cut-off. Each time HEAD was `e4717859eeee00cab91056e54fe09b6b28525ae9`, porcelain 0, 0 containers named 5021. No round-3 item had been started before either cut-off.
- **Close (12:07:38 IST).** HEAD `b53f412093b72166bf1264575226d4a9d9b214a5`, `status --porcelain --ignored` 0 lines, 0 containers named 5021. The `node_modules` written by `npm ci` is removed; no bytecode was written this round.

## Items, one commit each

**1. B1, the staged-seal bypass — `d8b770aaf`.**
- 0129 now guards the resend seal in 0127's style:
  - function `spine.a_resend_seal_is_kept`, behind trigger `resend_seal_immutable` (BEFORE UPDATE OR DELETE, per row) and `resend_seal_no_truncate` (BEFORE TRUNCATE, per statement), both ENABLE ALWAYS;
  - every refusal is by name (ERRCODE 23514, CONSTRAINT `resend_seal_immutable`): any DELETE, a TRUNCATE while such a seal is staged, and any UPDATE of a `delivery.resent_on_ambiguity` row except `folded` false → true.
- **One deviation from your spec:** there is no WHEN clause. Relabelling another staged row *into* the literal is the same tamper from the other side, and a DELETE trigger's WHEN cannot read NEW, so the function checks both sides itself.
- Red first, on `e4717859e`: `Ran 1 test in 18.630s` / `FAILED (failures=5)`. Each tamper read `ADMITTED (rowcount 1)`: the literal rewritten, the `delivery_id` rewritten and the seal deleted for the owner; the first two for `spine_app`.
- Green: the class gave `Ran 9 tests in 19.054s` / `OK`. I also added the owner's TRUNCATE to the chain, and it is refused.
- Sabotage: with the guard's row refusal switched off, the tampers are admitted again.
- Apply-harness probes added: the two rewrites refused `named="resend_seal_immutable"` as `spine_app` and as owner, the owner's DELETE refused by the same name, and the `folded` flip admitted.
- Anchor moved 107 → 109. Refusal recorded first: `AssertionError: 109 != 107`, `Ran 10 tests in 0.447s` / `FAILED (failures=1)`; after the move, `Ran 10 tests in 0.434s` / `OK`.
- The overstated claims are corrected append-only:
  - 0129's header, the allowlist comment, and entry 32's HELD/CEILINGS sentences say the `folded` flip is the one admitted write, and say "staged seal", not "unfolded" (5074's A7);
  - the `Digest:` line gets a dated correction after it.
- Remaining ceilings, named: a forged seal INSERTed by a writer can only block a lawful resend, never admit a second; and a superuser.

**2. A schema refusal no longer aborts the reconcile loop — `62a2cfdf9`.**
- `reconcile_ambiguous` now catches the trigger's `RaiseException` per row and counts it as `refused`.
- `restore_reach._EXHAUSTED` now keys on the seal (staged or folded, narrowed by the notice's card) as well as on the count.
- I chose this over making `attempt_count` forward-only for two reasons: the seal is the fact the once-bound already reads, and forward-only would change 0089's guard text, which the matrix pins.
- Red first: `psycopg.errors.RaiseException: delivery …: it was already resent on ambiguity once …`, `Ran 1 test in 16.994s` / `FAILED (errors=1)`.
- Green: the reset row counts `refused`, the second notice's rows are resent, and the exhausted person gets an `outcome_unknown` task. Class: `Ran 10 tests in 21.153s` / `OK`.
- Sabotages:
  - the per-row catch removed → the same `RaiseException`;
  - the seal leg removed → `Lists differ: [] != [('outcome_unknown', True)]`.

**3. The two loosened assertions are exact again — `0ba336ede`.**
- The shared campus did not force the loosening. Each witness now counts the campus's leftover rows at the same clock before its own notice exists, and asserts every count's difference exactly.
- The ended witness, before: `assertEqual(out["resent"], 0, out)`.
- The ended witness, after: `assertEqual({k: out[k] - base[k] for k in out}, {**dict.fromkeys(out, 0), "ended": 2}, (base, out))`.
- The bound, before: `assertEqual(again["resent"], 0, again)` and `assertGreaterEqual(again["exhausted"], 2, again)`. After: the same exact form with `"exhausted": 2`.
- Green: `Ran 10 tests in 18.638s` / `OK`.
- Bite:
  - the in-transaction ended check removed → `… 'ended': 0, 'refused': 2} != {… 'ended': 2, 'refused': 0}`;
  - the bound removed → `… 'exhausted': 0, … 'refused': 2} != {… 'exhausted': 2, … 'refused': 0}`.

**4. Three small fixes — `a87ec0add`.**
- The harness's `UNKNOWN` now reads `send_mod.SEND_UNKNOWN_SECONDS` (5074 A6). Smoke at one trial: `Ran 5 tests in 19.028s` / `OK`.
- 0129's header now says the seal the schema writes carries no `window_minutes`; the window lives in the paired `delivery.state_changed` detail (5074 A4).
- In the apply harness the lawful resend now runs before the `approved`-notice refusal, and the comment is re-worded to match (5075 A4).

**5. The record — `25056ee78`.**
- Entry 32 round-3 part 1:
  - the count now includes `ARCHITECTURE_MAP.md` (7 and 11), since `test_archmap.py` reads it;
  - which red shape belongs to which commit: counts at `f7b23a085`, the schema's refusal escaping the loop from `60f34bc55`, counts again from `62a2cfdf9`.
- 0129's header rename list gains a dated correction: journey 4 is bound, so a renumber forces two re-bindings; it also lists the other files that name 0129 and the hardener branch's sibling 0129.

**6. The round-3 note — `b53f41209`.**
- Entry 32 round-3 part 2:
  - both round-2 verdicts quoted with your saved paths (5075: re-bindings NO/NO, B1, REFUSED; 5074: "**Verdict: SAFE.**");
  - every changed checker assertion before and after, refusal first (anchor 107 → 109; harness probes added and one reorder);
  - the new module's changes, every red, where the `Digest:` correction sits, and the doors owed (5075 first, then 5074).
- The literal revert line covers everything through `25056ee78`. A commit cannot carry its own hash, so `b53f41209` is named in words there and appears at the head of the line below.

## Final runs
All at `b53f41209`, one per call, `SPINE_TEST_WORKER=5021`. Item 1's harness probes were first run here, not before their commit.

| Module | Result | Wall |
|---|---|---|
| `test_ac10_crash_replay` (full default; 1,000 rows, 0 FAILED) | `Ran 15 tests in 121.978s` / `OK` | 123 s |
| `test_send_worker` | `Ran 20 tests in 17.315s` / `OK` | 17 s |
| `test_cascade_wire` | `Ran 11 tests in 16.980s` / `OK` | 18 s |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 35.869s` / `OK` | 36 s |
| `test_restore_reach` | `Ran 16 tests in 17.085s` / `OK` | 17 s |
| `test_migrations` | `Ran 10 tests in 0.405s` / `OK` | 0 s |
| `test_schema_immutability` | `Ran 5 tests in 18.013s` / `OK` | 18 s |
| `test_tenancy_guard` | `Ran 11 tests in 17.939s` / `OK` | 18 s |
| `test_suite_integrity` | `Ran 6 tests in 39.214s` / `OK` | 39 s |
| `test_fictional_register` | `Ran 13 tests in 12.226s` / `OK` | 12 s |
| `test_stranger` | `Ran 34 tests in 4.649s` / `OK` | 5 s |

- **Floor table:** 400 driven once, 301 resent once, 151 reconciled, 148 resent with the duplicate visible and linked.
- **Apply harness** (`CONTAINER='spine-scratch-pg-5021'`, run with `python3 -I -B`): exit 0 in 56 s. It printed `• the resend's seal is kept (0129 round 3): its literal and its delivery_id rewritten refused BY NAME for spine_app and the owner, the owner's DELETE refused BY NAME, and the fold's \`folded\` flip admitted` and `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- **Web:** `npm --prefix web ci` exit 0, then `npm --prefix web test` gave `Test Files  11 passed (11)` and `Tests  371 passed (371)`, exit 0.
- **Map:** `archmap --check` reported byte-equal, exit 0.
- **Person-data guard:**
  - unit `a2eed0dfb..HEAD`: `✓ clean over 2359 added line(s) in 19 file(s)`;
  - round 3 `e4717859e..HEAD`: `✓ clean over 352 added line(s) in 8 file(s)`.

## Files
Numstat is `a2eed0dfb..b53f41209`, then round 3 alone (`e4717859e..b53f41209`); sha256/16 at the tip.

| File | Unit +/− | Round 3 +/− | sha256/16 |
|---|---|---|---|
| `ARCHITECTURE_MAP.md` | 7/4 | 2/2 | c22241fddb54a345 |
| `db/apply_harness.py` | 121/0 | 49/10 | 86362cf31326755c |
| `db/migrations/0129_an_ambiguous_send_reconciles_or_resends.sql` | 362/0 | 85/0 | aa8dc0ba722d7359 |
| `design/console/DESIGN.md` | 2/2 | — | 2a59ad097c3163ba |
| `exchange/CHECKER_CHANGES.md` | 63/0 | 25/0 | 6996fcc98ad6d54c |
| `exchange/PROVISIONAL_SETTINGS.md` | 9/0 | — | b39f65cfeda3777d |
| `packages/spine/notify/restore_reach.py` | 68/7 | 33/1 | 7d3ff00d3698221e |
| `packages/spine/notify/send.py` | 237/12 | 14/3 | b52db77af50a0f90 |
| `packages/spine/tests/delivery_receipt_model.py` | 19/2 | — | 5669370cc6517b05 |
| `packages/spine/tests/test_ac10_crash_replay.py` | 1177/0 | 118/12 | ab450a08547137fd |
| `packages/spine/tests/test_delivery_receipt_matrix.py` | 7/1 | — | 181ad03e6666d295 |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | 55/9 | — | b16876069b4119d7 |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | 10/0 | — | 32dd9a5c376c0f24 |
| `packages/spine/tests/test_migrations.py` | 92/1 | 26/1 | 52b5a2c30adfe7ff |
| `packages/spine/tests/test_send_worker.py` | 3/1 | — | a14d23078ec54158 |
| `packages/spine/tests/test_workorder.py` | 19/0 | — | c14af304daf9de1f |
| `packages/spine/worker.py` | 97/2 | — | 095bd17a47bd7e4a |
| `tools/stranger_sources.json` | 2/2 | — | 799bc98c9ed5cc5d |
| `web/src/console/lexicon.ts` | 9/0 | — | 205828ab70dbcce5 |

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac10-crash-5021 revert --no-edit b53f41209 25056ee78 a87ec0add 0ba336ede 62a2cfdf9 d8b770aaf e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`

## What I did not do, and why
- **Doors owed on `b53f41209`:** 5075's vantage first (the staged-seal guard, the tamper chain, the allowlist correction, the anchor 107 → 109), then 5074's. No file bound in `tools/stranger_sources.json` moved in round 3, so no re-binding is owed.
- **The harness has no TRUNCATE probe.** 0127's `eh_staging_no_truncate` fires first in alphabetical order and refuses under its own name whenever its rows exist, so a probe by `resend_seal_immutable`'s name would test the wrong guard. The truncate guard is witnessed in `test_the_SCHEMA…` for the owner instead.
- **Not run:** journeys 3 and 4, `test_console_lexicon`, `test_workorder` and `test_governed_handoff_races`. They are not on round 3's list, and round 3 changed none of the files they bind or pin. Their last green runs are from round 2's tip.
- **Landing work left to whoever integrates:** renumbering 0129 and PS-104/105, the hardener's sibling 0129, and the anchor re-measured to 110 or more (5075 item 3 / A1).

Branch sha, local only (not pushed):

b53f412093b72166bf1264575226d4a9d9b214a5
