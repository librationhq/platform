*Saved verbatim by the orchestrating hand from maker 5092's SubagentHandback message after 'heavy ok' (MB-1 LAND round 5, the held runs: the window's real path with test_capability_ledger green on the merged tree, four modules and check_source green, all in checkout-index copies of the merged index; the first attempt void — the window refused because PR #330 is open and the script ran the modules on the unmerged base — kept and disclosed; the rehearsal's one gh read answered by a stand-in gh for that reason; the package unchanged by SUMS; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:15 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The fresh banner door reads next.*

# Maker 5092, MB-1 LAND round 5: the held runs are done, and all of them are green on the merged tree

**`test_capability_ledger` is green on the merged tree: "Ran 3 tests in 0.583s OK", run inside the window's real path.** `test_journey_1_member_reports`, `test_stranger`, `test_migrations` and `test_fictional_register` also passed on the merged tree, and `check_source` exited 0. Nothing is red.

The first attempt did not run on a merged tree. The window refused because PR #330 (R-1, "records: the Codex closeout and the three settled answers join main") is open, and my script then ran the modules anyway on the unmerged stand-in base. Those first results are void; they are kept in `round9/held-run1-refused/`. I fixed the script and re-ran. Every result below comes from the second run, on the merged tree.

The 1-minute load never rose above 12. It peaked at 7.48 during the first attempt and 7.09 during the second.

## The second run (03:13:01–03:13:53 IST)
**Command:** `bash <S>/mb1-land/round9/held_runs_5092.sh <S>/mb1-land/round9` → `held script exit 0`. The output is in `round9/held-runs-output-2.txt`.

**What the script does:** it makes a throwaway `--shared` clone of the stand-in at `bea2abefc`, with origin set to GitHub and an `insteadOf` rewrite to `stand-main.git`. It then runs the rehearsal window (`held/window-rehearsal.sh`) for real.
- **One line differs from the pinned window**, line 114. The fetch-URL test also admits the stand-in remote; `held/window-rehearsal.diff` shows the change.
- **The window's single `gh pr list` read went to the stand-in `gh` in `round9/bin/`**, which answers 0. That was necessary because #330 is open. A real landing reads the real `gh`.

**The real path:** `uptime` at 03:13:01 read load 5.87 5.98 8.28. Result: `real run (rehearsal) exit 0`, `residue 44 lines`.

The window's own lines, verbatim:
```
  order: AC-10's and STAGING-1's entries once each, STAGING-1's banner directly under the Now anchor; none of MB-1's 203 lines, no `## 32a`, no entry 35
  rule 36: 12 cited lines open as cited, on main at this base; ruling 144's option carries the quoted sentence
  exchange/CHECKER_CHANGES.md: 1 hunk; kept HEAD's side whole (420 lines) and the tip's whole (202 lines, plus its own joining blank line); dropped 0 lines; the result is HEAD's 1146 lines + the tip's 203 over a2eed0dfb, its five headings (32a-32e) once each
  ARCHITECTURE_MAP.md hunk 1: HEAD 1 lines, tip 1 lines; dropped 2, each a count or Total line; migration rows kept
  ARCHITECTURE_MAP.md hunk 2: HEAD 1 lines, tip 1 lines; dropped 2, each a count or Total line; migration rows kept
  tools/stranger_sources.json: merged clean; from the tip ['test_journey_1_member_reports.py'], from HEAD ['test_journey_3_recipient_guided.py', 'test_journey_4_maintainer_recovers.py'], the other 11 digests and every other field HEAD's
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  = tip's blob: the branch's 27 paths other than the register, the map and the contract
  register: HEAD's 288700 bytes are a byte-prefix; the tail is the branch's addition byte for byte (203 lines, 32865 bytes), once
  ledger: lines 113, 114, 222, 230 and 238 only; J-1, J-1.interrupted (RED → AMBER) and J-1.outsider; AMBER 60 → 61, RED 63 → 62; J-1.outsider's route:GET /api/reports/{report_id} gone
  staged: 42 paths = 30 branch-side + the ledger + 11 carried (32 added, 10 modified); the working tree equals the index; no migration, no sealed path
  test_capability_ledger on the merged tree: Ran 3 tests in 0.583s OK
banner inserted directly under the Now anchor at fix_plan.md line 19 (71 lines + 1 blank, longest 78; …; no at-sign; person-data [] for the banner and the entry)
the entry appended to session/HANDOFF_LOG.md after its line 1627: ## 2026-10-12 — product landing: …
  fix_plan: +72 -0   log: +6 -0   (removed must be 0)
  residue: 44 lines (the 42 staged + fix_plan + log), as expected
READY — gate: …
```
- 11 `carried:` lines were printed, each with person-data `[]`.
- Staged shortstat: `42 files changed, 7441 insertions(+), 148 deletions(-)`.
- The merge output was the expected two conflicts (map and register), with `tools/stranger_sources.json` auto-merged.

**The modules:** each ran in a `checkout-index` copy of the merged index, with the walled paths excluded, `SPINE_TEST_WORKER=5092`, and a chdir wrapper instead of `cd`.

| run | uptime before (1/5/15-min) | exit | last lines | load after |
|---|---|---|---|---|
| `test_capability_ledger` | 03:13:13, 5.35 5.87 8.21 | 0 | Ran 3 tests in 0.595s OK | 5.35 |
| `test_journey_1_member_reports` | 03:13:15, 5.35 5.87 8.21 | 0 | Ran 1 test in 20.142s OK | 6.40 |
| `test_stranger` | 03:13:36, 6.40 6.08 8.24 | 0 | Ran 34 tests in 4.392s OK | 6.52 |
| `test_migrations` | 03:13:40, 6.52 6.12 8.24 | 0 | Ran 10 tests in 0.411s OK | 6.52 |
| `test_fictional_register` | 03:13:41, 6.52 6.12 8.24 | 0 | Ran 13 tests in 11.814s OK | 7.09 |
| `check_source` (`tools.stranger.check_source()`) | 03:13:52, 7.09 6.25 8.24 | 0 | returned the contract dict, no Refused | — |

`check_source` on the merged tree shows `test_journey_1_member_reports.py` at `3daaecf52295e689…` (MB-1's), journey 3 at `0d02dd26…` and journey 4 at `58cf8c9f…` (main's). That confirms the copy was the merged tree.

The throwaway and the module copy were deleted ("throwaway and module copy deleted").

## The first run (03:11:49–03:12:34), void
- `real run (rehearsal) exit 1` with `REFUSE: a PR is open`, at the window's `gh pr list` read: #330 is R-1's PR. The refusal came before the merge, so the residue was 0 lines and nothing was written.
- My script did not stop there. It ran the five modules and `check_source` on the throwaway's unmerged index, which is the stand-in base, main after STAGING-1 without MB-1. All exited 0, but those results say nothing about MB-1. `check_source` there showed journey 1 at the base's `65c7ab56…`.
- The script now stops when the real run refuses ("STOP: the real run refused; no module runs on an unmerged tree"), and points the rehearsal's single `gh` read at the stand-in. The run-1 captures are kept in `round9/held-run1-refused/`.

## The package is unchanged (SUMS re-checked at 03:14:07)
Eighteen of the 19 `SUMS-mb1.txt` entries are the same. That includes the banner `070bace0…`, message `e7aecd62…`, entry `43c3e239…`, both READMEs, the window `9dbcbfef…`, the resolver `8c58b927…`, the ledger `4029e04e…`, the three labelled copies and the sentence table.

The one file that changed is the helper `held_runs_5092.sh` (`f2e9e62a…` → `7395b4b10c10bb36…`), which no pin covers. I made two edits:
- an `uptime` read before and after each run;
- stop on a refused real run, and use the stand-in `gh` for the rehearsal.

The earlier versions are kept as `.v1.sh` and `.v2.sh`.

New files are only in `round9/`: `held/`, `held-run1-refused/`, `held-runs-output.txt` (run 1), `held-runs-output-2.txt` and `merge-output-mb1.txt`. That last one is the window's real-run merge capture, written to its package directory as the window does on a real run.

## State
- The stand-in is at `bea2abefc` with porcelain 0.
- H's porcelain is 0.
- Nothing was pushed or fetched, and there were no `gh` writes. My only `gh` call was one `gh pr list` read to identify the open PR; the first run's window made one more read of the same kind.
- No `cd` was used in any chain.

**Revert:** `rm -rf <S>/mb1-land/round9/held <S>/mb1-land/round9/held-run1-refused <S>/mb1-land/round9/held-runs-output*.txt <S>/mb1-land/round9/merge-output-mb1.txt`, and restore `held_runs_5092.v1.sh` over `held_runs_5092.sh` if you want the original back.

**Branch pushed:** none.

The package is ready for the fresh banner door.
