*Saved verbatim by the orchestrating hand from worker 5072's SubagentHandback message (M-EM1-RECUT, EM-1 re-cut onto main as claude/em1-recut-5072; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:49 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5072: EM-1 re-cut onto main (report)

Worker 5072. I committed to my own branch only. No push, no fetch, no `gh`. I edited nothing in another worktree and spawned no agents. Clock (`date`, IST): started Mon Oct 12 01:24:36 2026, closed Mon Oct 12 01:47:46 2026.

## Where things stood at start and at close

**At start (step 1):**
- Ran `git -C H worktree add /Users/deepankerseth/Work/.libration-platform-worktrees/em1-recut-5072 -b claude/em1-recut-5072 a2eed0dfb`. It printed `HEAD is now at a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)`.
- Porcelain 0 lines. Containers named 5072: 0 (`docker ps -a --filter name=5072`, run with no pipe, exit 0, printed nothing).

**At close:**
- HEAD `50385f18f6930cf3aa675e4ef4fc2fb2d9a2522a`.
- Porcelain 0 lines.
- Containers named 5072: 0. Volumes named 5072: 0.
- Not pushed.

## Commits, oldest first

| # | sha | subject | source |
|---|---|---|---|
| 1 | `34d02bc51` | test: EM-1's witnesses, red first — … (ruling 126) | cherry-pick -x b86fa69cc, clean |
| 2 | `a2e69f464` | test: EM-1's W-I1 runs its I4b probe last, … | cherry-pick -x d91918ece, clean |
| 3 | `cd6212c58` | feat: a texted emergency ends by a named human's own recorded attempt, then the confirmation (EM-1, ruling 126) | cherry-pick -x bb9a99dfe, clean |
| 4 | `9f2c936d0` | test: the human-act census answers EM-1's seating — … | cherry-pick -x cbc4e6f4d, clean |
| 5 | `7948eeae4` | test: journey 1's missing-half bullet is corrected for EM-1, … | cherry-pick -x 727674bb8, clean |
| 6 | `8f286dad4` | chore: ARCHITECTURE_MAP.md regenerated | cherry-pick -x 78bda7d2d, printed "Auto-merging ARCHITECTURE_MAP.md" with no conflict, so I did not regenerate |
| 7 | `e0dd37b80` | fix: EM-1's remaining words — … | cherry-pick -x df4ffa791, clean |
| 8 | `cb3d32905` | tools: the named replay re-binds journey 1 to EM-1's corrected words on main's bytes (ruling 123; ruling 235: the maker writes it) | mine (step 5) |
| 9 | `5b50b66f7` | evidence: EM-1's plan, makers' and doors' reports carried byte for byte (rule 38; door 4801's A8) | mine (step 7) |
| 10 | `50385f18f` | register: EM-1's three checker changes entered in the landing branch, numbered provisionally 32a, 32b and 32c (ruling 235) | mine (step 6) |

After pick 7, `tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0). The tool finds its root from `__file__`, so it checked my worktree.

## Step 3: the numstat

`git diff --numstat a2eed0dfb..e0dd37b80` lists EM-1's 12 files, `12 files changed, 818 insertions(+), 38 deletions(-)`. That is identical, file by file, to `d3c31be4c..df4ffa791`: map 6/2, console_api 92/10, holds 12/1, fold 23/0, census 24/1, journey 1 21/10, overlay 388/8, handoff 20/0, release 106/4, EXPORT_FORMAT 7/0, Holds.test 54/0, Holds.tsx 65/2.

**There is no difference to explain:**
- The 11 non-map files are byte-equal to the old tip: `git diff --quiet df4ffa791 HEAD -- <11>` exit 0.
- The map's blob differs (`git diff --quiet` exit 1), because main's map differs from the old base's. But its changed lines are the same text on both bases (`diff` of the `+`/`-` lines exit 0): 495 → 498 symbols, 63 → 64 routes, router 44 → 45, and the one new `contact-attempted` row.

**The whole branch,** `a2eed0dfb..HEAD`: `27 files changed, 3968 insertions(+), 39 deletions(-)`. That is the 12, plus the contract, the register, and 13 evidence files. Each file with lines and sha256 (16 hex) at the head:

| + | − | sha256 | file |
|---|---|---|---|
| 6 | 2 | 0024ebdafece98c8 | ARCHITECTURE_MAP.md |
| 92 | 10 | 468101998c236828 | packages/spine/api/console_api.py |
| 12 | 1 | 73f1e8d11161e44f | packages/spine/console/holds.py |
| 23 | 0 | d6e0b2a906d52bcc | packages/spine/store/fold.py |
| 24 | 1 | 93683e992cbb7083 | packages/spine/tests/test_human_act_actor.py |
| 21 | 10 | c3284e34e4405d06 | packages/spine/tests/test_journey_1_member_reports.py |
| 388 | 8 | 65ad95a7ee0d9a22 | packages/spine/tests/test_overlay_release.py |
| 20 | 0 | f5805c52eb81947b | packages/spine/triage/handoff.py |
| 106 | 4 | 5f1341e2fb212703 | packages/spine/triage/release.py |
| 7 | 0 | c0c381eb42d66f49 | verifier/EXPORT_FORMAT.md |
| 54 | 0 | f1257fc26243832d | web/src/console/Holds.test.tsx |
| 65 | 2 | e38f4ff37b56546f | web/src/console/Holds.tsx |
| 1 | 1 | 49524e014ffa59ba | tools/stranger_sources.json |
| 82 | 0 | 9c7e7c85af943928 | exchange/CHECKER_CHANGES.md |
| 199 | 0 | 15bb3d01c5f81a34 | evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md |
| 332 | 0 | c7bfa0465486c4fa | evidence/doors/em1-texted-end-2026-10-01/DOOR-4801.md |
| 89 | 0 | e1144fc866e50753 | evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741-errata-1-recheck.md |
| 137 | 0 | d88800f347c13738 | evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741-v2-recheck.md |
| 220 | 0 | 6084beb43449d2e4 | evidence/doors/em1-texted-end-2026-10-01/PLAN-DOOR-4741.md |
| 23 | 0 | 7a92dd948d5e70a3 | evidence/doors/em1-texted-end-2026-10-01/README.md |
| 61 | 0 | 968523f761797783 | evidence/makers/em1-texted-end-2026-10-01/MAKER-4765-commit-B.md |
| 217 | 0 | a7bd464a88b04086 | evidence/makers/em1-texted-end-2026-10-01/MAKER-4765.md |
| 286 | 0 | dbe4bb6abb859e5a | evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md |
| 198 | 0 | 14854011f5858d83 | evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2-errata-1.md |
| 538 | 0 | a260d3c7ab39fc94 | evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728-v2.md |
| 746 | 0 | a6a2ae8a9752940c | evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md |
| 21 | 0 | 4c6dc8bb5a4d712f | evidence/makers/em1-texted-end-2026-10-01/README.md |

The product digests equal builder 4788's table for every file except the map (4788's map was `8249965c9ce8c8c4`).

## Step 4: I4b on main's pii.py — green

- Measured in the step-9 run of `test_overlay_release`, at the final head. I added `-v` to that one run so W-I1's line could be quoted.
- W-I1's line: `W-I1 — the act's refusals (plan v2 §5.2; Errata 1 E1; the hand's ... ok`. The run: `Ran 14 tests in 103.242s` / `OK`, exit 0. All 14 tests read "ok".
- I4b is W-I1's last statement, with no return before it. So "ok" means its three assertions passed.
- The imported modules are the worktree's: `pii.py` and `triage/release.py` resolve under `em1-recut-5072/` (Python 3.14.3).

## Step 5: the journey-1 re-binding

- **Digests:** `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d`, the file on main, becomes `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105`, the file at the head. The new digest equals the one doors 4801 and 4802 measured at `727674bb`.
- **Red, before the edit** (`tools/stranger.py::check_source` at `e0dd37b80`, 01:28:30): `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`
- **Green, after it** (01:28:48): `PASS: 14 files, required_ids 6 reviewed_base ac26388c`
- **Field check, old contract against new:** keys, `reviewed_base`, `required_ids` and the file order are all equal, and only journey 1's digest differs.
- **Main against the old base:** main's contract and all 14 bound files are byte-equal to `d3c31be4c`'s (`git diff --quiet` exit 0). `git diff a2eed0dfb HEAD -- journey1` equals E's old hunk (`diff` exit 0).
- **The edit was not refused.** The guard did not stop the `sed` edit of `tools/stranger_sources.json`.

## Step 6: register entries (appended, +82 −0, guard `[]`)

The entries are preceded by a dated note saying they were written under ruling 235 and that the numbers are provisional. That note lists the commit map and names three doors as owed over the re-cut head, none of them run: an ordinary door, a ruling-64(b)/123 door, and the ruling-147 design door over `Holds.tsx`'s texted branch (W-1 to W-8).

**The headings:**
- `## 32a (provisional) · 2026-10-12 — the human-act census answers EM-1's seating: triage/release.py seals two human acts, _HUMAN_ACT_PAYLOADS 24 → 25 (EM-1's commit C; rulings 64, 89 and 235; the founder's ruling 126)`
  - It quotes the census line before and after, with the old → new values: sites 18 → 18 keys, release.py (1, …) → (2, …), payloads 24 → 25, MIXED unchanged, fold 24 → 25.
  - It also carries the doors by id, quote and carried path, both revert directions as 4802 drove them, and 4802's three A1 ceilings.
- `## 32b (provisional) · 2026-10-12 — the named replay re-binds journey 1 to EM-1's corrected words, on main's bytes (EM-1's commit E and its re-binding; rulings 64, 89, 123 and 235)`
  - It carries both digests, the refusal and the pass, and ruling 123's five conditions. Conditions 1 and 2 were met on the old base for these exact bytes and are owed on this one.
  - It also says the digest is valid on this base only, carries door 4704's ceilings, and says test_stranger was not run.
- `## 32c (provisional) · 2026-10-12 — the SMS distress witness's leg 12 trades its no-send assertion for a positive control on the same campus (EM-1's commit A; door 4695's A4; rulings 64, 89 and 235; TESTING_DOCTRINE §6; on the precedent of entries 24, 29 and 32)`
  - It quotes the struck `self.assertEqual(gh.cutc_store(path, other), ([], {}))` (main `:459`) and the three replacements verbatim (head `:474-475`, `:478-479`, `:480`).
  - The reason is door 4695's A4 (`:290`).
  - The doors: 4801 is silent (grep exit 1), 4802's A4 read it in passing, and 5041 judged it from J6's vantage.

## Step 7: the evidence carry

- **Source:** C at `e884b36e9`. Each disk file equaled its HEAD blob.
- **Destination:** two new directories, `evidence/doors/em1-texted-end-2026-10-01/` and `evidence/makers/em1-texted-end-2026-10-01/`, each with a README.
- **`cmp` exit 0 for all eleven:**
  - In doors: PLAN-DOOR-4741.md, PLAN-DOOR-4741-v2-recheck.md, PLAN-DOOR-4741-errata-1-recheck.md, DOOR-4801.md, BYPASS-4802.md.
  - In makers: PLAN-INV-4728.md, PLAN-INV-4728-v2.md, PLAN-INV-4728-v2-errata-1.md, MAKER-4765.md, MAKER-4765-commit-B.md, MAKER-4788.md.
- **Person-data guard:** `non_fictional_pii` returned `[]` for all eleven sources and for all 13 files after the copy. Nothing was withheld.
- **Walls:** a grep found walled paths in these records only as path citations (`sheets/`, at PLAN.md:738, PLAN-DOOR-4741.md:207, DOOR-4801.md:227 and :305).

## Step 8: web

`npm --prefix web test -- src/console/Holds.test.tsx` (exit 0) printed `Test Files  1 passed (1)` and `Tests  33 passed (33)`, Duration 12.19s.

`web/node_modules` was copied from the old EM-1 worktree. Its lock-file sha256 (`b30a76703eeea7bf`) and package.json sha256 (`76a5b902b93edc8d`) equal mine. The copy stays in my worktree, where git ignores it.

## Step 9: modules, one per call, at the head

Every call was `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5072 PYTHONPATH=<worktree> python3 -P -m unittest …`, and every one exited 0.
- test_overlay_release: `Ran 14 tests in 103.242s` / `OK` (run with -v)
- test_human_act_actor: `Ran 10 tests in 37.785s` / `OK`
- test_journey_1_member_reports: `Ran 1 test in 47.972s` / `OK`
- test_migrations: `Ran 10 tests in 0.473s` / `OK`
- test_suite_integrity: `Ran 6 tests in 46.833s` / `OK`
- test_capability_ledger: `Ran 3 tests in 0.836s` / `OK`
- test_tenancy_guard: `Ran 11 tests in 36.945s` / `OK`
- test_fictional_register: `Ran 13 tests in 16.408s` / `OK`. It scans the tracked tree, so it covers the new evidence and register text.
- test_stranger_capture: **does not exist.** `stranger_capture.py` is a helper, not a test module.
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

## Revert, newest first

`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/em1-recut-5072 revert 50385f18f 5b50b66f7 cb3d32905 e0dd37b80 8f286dad4 7948eeae4 9f2c936d0 cd6212c58 a2e69f464 34d02bc51`

Since nothing was pushed, removing the worktree and running `git -C H branch -D claude/em1-recut-5072` also undoes everything.

## What I did not do, and departures, plainly

1. **Order.** I did steps 1, 2, 3, 5, 7, 6, 8, 9.
   - Step 4's measurement is step 9's single run of test_overlay_release, so each module ran once and on the final head.
   - Step 7 went before step 6 so the entries could cite carried paths.
2. **My three commits carry no `Landing-Basis` trailer.** They carry only the brief's two trailers, like J6's maker commits. `evals/check_landing.py`'s trailer check reads every commit in the range and will refuse them as they stand, so the landing must supply the basis. The seven cherry-picks keep their original trailers, and they parse.
3. **`Claude-Session` uses the brief's value,** `libration-phase-1-784211`, not the harness's URL form.
4. **Not run: `packages.spine.tests.test_stranger`.** It replays over the contract, and it was not on the brief's list. The doors should run it.
5. **Not done: re-deriving the partition.** The brief did not ask. EM-1 adds no test module, but I did not measure it.
6. **Not addressed: door 4801's open advisories** (A2: the `FOR UPDATE` lock is witnessed by nothing; A3; A4; A6; A7) **and door 4802's A1 cures.** Neither was in the brief. The ceilings are named in 32a.
7. **Two loose phrases in my own commit bodies, not amended (append-only):**
   - `cb3d32905` says the refusal ran "over this branch's tree at 7948eeae4..e0dd37b80". It ran at head `e0dd37b80`.
   - `5b50b66f7` says "nothing reads these files". test_fictional_register scans them, and the register cites them.
8. **One read on H's index, a slip.** I ran `git -C H status --porcelain -- exchange/session-2026-10-11-claude/journeys/DOOR-J6-b-r2-5041.md`, which can refresh H's index stat cache. It printed that the file is untracked (`??`), and it was not needed. Every other command against H was the brief's worktree add or a read (`rev-parse`, `branch --list`, `log`).
9. **Not established:**
   - Any door on this re-cut. Every SAFE quoted was given on the old base.
   - The reverse direction for leg 12, with main's assertion restored beside the web control. It is unmeasured.
   - Whether EM-2 and MB-1 must precede this landing. That is the hand's call.
10. **Ordering risks for the hand:** J6 (and appeals) must be re-cut onto whatever this lands as. Any later change to journey 1 moves `c3284e34…` again.

Scratch, only under `<scratchpad>/5072/`: the check_source logs, the scan and AST scripts, the commit messages and the module logs.

