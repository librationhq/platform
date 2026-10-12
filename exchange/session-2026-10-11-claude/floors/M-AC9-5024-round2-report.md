*Saved verbatim by the orchestrating hand from worker 5024's round-2 SubagentHandback message (M-AC9 round 2 on door 5059's A1, A7 and A9; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:19 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5024, ROUND 2 (door 5059's A1, A7, A9). Report.

All three cures are made, each in its own commit: comment and docstring words, one digest re-bound. No assertion changed and no product code changed. Every module the brief named is green, and nothing was pushed.

**Branch** `claude/ac9-bitemporal-5024`, built on `e386bd203`. Worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/ac9-bitemporal-5024`. Clock (`date`): 01:08:09 IST at the start, 01:17:16 IST at the end.

## State measured at the start
- HEAD was `e386bd20365f1cf6b8f81af625b7a526f24621d4`, and `status --porcelain` was 0 lines. Containers named 5024: 0.
- **The ignored `.pyc` files number 70, not 65.** By modification time:
  - 65 are from 2026-10-11 20:55: door 5059's journey-4 run, as it disclosed.
  - **5 are mine**, from 19:21 in round 1. I ran `python3 tools/archmap.py > ARCHITECTURE_MAP.md` without `PYTHONDONTWRITEBYTECODE`. The files are `packages/__pycache__/__init__`, `packages/spine/__pycache__/__init__`, and `statespec/__pycache__/{__init__,explore,model}.cpython-314.pyc`.
  - I left all 70 in place, as you asked. They are ignored, porcelain stays 0, and this round wrote none (still 70 at the end).

## Commits
1. `1c2c3cecb`: A1, the comment in migration 0129's header.
2. `ce4a181fa`: A7, the docstring of `test_ac9_bitemporal.py`.
3. `ac0ad9b36`: A9, journey 5's words, the second re-binding, and entry 32 extended.

Each commit ends with `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

`git diff --numstat e386bd203..HEAD`:

| file | numstat | lines | sha256/16 |
|---|---|---|---|
| db/migrations/0129_one_live_window_per_membership.sql | +7 −2 | 75 | 129168e0a003f12c |
| exchange/CHECKER_CHANGES.md | +1 −0 | 743 | d27895fa913d659d |
| packages/spine/tests/test_ac9_bitemporal.py | +6 −0 | 510 | 389bd3ee7d6b8fc4 |
| packages/spine/tests/test_journey_5_verifier_establishes.py | +10 −6 | 368 | c2b50bc12b4767aa |
| tools/stranger_sources.json | +1 −1 | 27 | 19e0107c14c1999b |

## A1: the three facts, reproduced
- **`git show "e884b36e9:exchange/session-prepared-2026-09-25/doors/as-of-valid-time-PLAN-DOOR-4701/RECHECK-4-REPORT.md"`** opens: "*Saved by the orchestrator from door 4701 (the as-of plan v5, round 5)'s own hand-back call …*". Its last line is `SAFE`.
- **`RECHECK-3-REPORT.md` at the same commit** opens "door 4701 (the as-of plan v4, round 4)". Its last line is `REFUSED`.
  - `PRESUMED_RULINGS.md:1872` (PR-183) records that round's cure, "**The door's cure, exactly:**". Its evidence line is that RECHECK-3 report.
- **`git merge-base --is-ancestor e884b36e9 main`** exits 1.
  - The merge-base is `eb18e296d`; main is `a2eed0dfb`.
  - `git ls-tree -r --name-only main` has 0 paths matching `PLAN-DOOR-4701`.

The header now says:
- door 4701 refused plan v4 in its round 4 and named the cure plan v5 carries (`exchange/PRESUMED_RULINGS.md`, PR-183);
- it signed v5 SAFE in its round 5 (`…/as-of-valid-time-PLAN-DOOR-4701/RECHECK-4-REPORT.md`, at records commit e884b36e9, which also holds PLAN-V5);
- that commit is not an ancestor of main at a2eed0dfb.

No SQL changed.

**Correction to my round-1 report** (append-only; this note points back to it): I wrote that door 4701 "signed SAFE in round 4 (PR-183; on `e884b36e9`)". Round 4 refused. The SAFE is round 5 (RECHECK-4), and PR-183 records the round-4 refusal and its cure.

## A7: who derived the 24 probes
One dated paragraph now follows the probe table:
- maker 5024 derived the table;
- the hand re-derived all 24 from `FIXED` and the as-of rules, found 24 of 24 agree, and owns them (`exchange/session-2026-10-11-claude/STATE-2026-10-11.md`, the section stamped 01:06 IST 2026-10-12, "A7 — the 24 probes are now the hand's");
- the sealed lane's fixed 24 are still SEALED — PENDING.

The original label is unchanged.

## A9: journey 5's two phrases, before and after
- **First phrase.** Before: **"the first sentence above is no longer true of the tree."** After: **"the first sentence above was already inexact on main at `a2eed0dfb`** — `console/ledger.py`'s `read_ledger_as_recorded` lists a card's sealed entries by stored time, though it reconstructs no state — **and is false from this landing:**".
- **Second phrase.** Before: **"each answer carrying its release and event ids"**. After: **"each answer carrying its event ids and its release when the fact carries one (a manual override carries none)"**.
  - I checked the bytes: `route/apply.py`'s `override` payload is `{owner_ref, override_reason, overrides, _actor}`, with no `graph_release`.
- The heading now reads "DATED 2026-10-11, CORRECTED 2026-10-12 (… door 5059's A9)". The bullet's original four lines are byte-identical.
- **The guard, red first (01:11:26 IST):** `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_5_verifier_establishes.py`, exit 1.
- **The digest moved:** `fe490f7efb88faadbcb83b649075594cb4fe307c70341a20cc7c47fba906e93a` → `c2b50bc12b4767aaa63e4373c061238fa6f6f5e7cfb5d8139a317872a3264860`.
- **The guard, green after (01:11:34 IST):** `check_source: the contract holds`, exit 0.
- **Entry 32** (heading at `CHECKER_CHANGES.md:727`) gained one appended bullet. It carries the two phrases, the reason, the second digest, the refusal and holds pair, and the revert. It marks **both doors OWED** for these bytes:
  - an ordinary door on the corrected lines, because door 5059 judged the first digest's bytes, not these;
  - the ruling-123 bypass door.

## Anchors, re-counted with `test_migrations`' own expression
`strip_comments` plus the test's two regexes give: 129 migrations, the last `0129_one_live_window_per_membership.sql`. **ALWAYS 106, RLS 64**, and 0129 adds 0 to each.

## Modules (worker 5024, one module per call, at tip `ac0ad9b36`)

| module | result | wall time |
|---|---|---|
| test_ac9_bitemporal | `AC-9 seed 20261011: 5024 exact matches of 5024 (1000 histories, 20134 events; answers {'fact': 4285, 'retracted': 19, 'none': 720}); sealed in 74.1s, 80.0s in all` / `Ran 7 tests in 115.459s` / `OK` | real 115.69 |
| test_journey_5_verifier_establishes | `Ran 1 test in 33.698s` / `OK` | real 34.46 |
| test_migrations | `Ran 10 tests in 0.514s` / `OK` | real 0.62 |
| test_suite_integrity | `Ran 6 tests in 42.990s` / `OK` | real 43.25 |
| test_capability_ledger | `Ran 3 tests in 0.690s` / `OK` | real 2.34 |
| test_tenancy_guard | `Ran 11 tests in 28.115s` / `OK` | real 28.35 |

Sealing took 74.1 s this time against about 30 s in round 1, on the same 20,134 events. I take that as machine load; it is not established, and it is still far under six minutes.

## The rest
- **Architecture map:** `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Person-data guard** (`packages.spine.pii.non_fictional_pii`):
  - this round's 25 added lines: whole-text `[]`, 0 hits line by line;
  - the branch's 781 added lines since `a2eed0dfb`: `[]`, 0.
- **Containers** named 5024 at the end: 0 (`docker ps -a` exit 0).
- **Tree:** porcelain 0. No push, no fetch, no `cd` in a chain, no variable named `path`.

## Not done, and why
- **Owed by others, not by me:**
  - an ordinary door on round 2's new bytes;
  - the ruling-123 bypass door on both journey-5 digests;
  - the moves of the capability-ledger rows at landing (door 5059's A7 second half and item 8).
- **Advisories A2–A6, A8, A10 and A11** were outside this round's mandate, so nothing was built for them.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac9-bitemporal-5024 revert --no-edit ac0ad9b36 ce4a181fa 1c2c3cecb`. `ac0ad9b36` reverts on its own, and restores the first digest and the six lines together.

ac0ad9b360e3463061ed840da6facce329066112
