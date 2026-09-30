*Saved by the orchestrator from door 4708's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4708: investigator 4705's landing plan

I am Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined and cannot observe which setting served.

The harness refused none of my commands. I landed, pushed, fetched and cured nothing. I used no network, no `gh` and no containers, and I ran no test suite. I wrote only under `S/4708/` and in one detached scratch worktree, which I have since removed.

Path shorthands: **W2**, **C**, **P** and **S** mean exactly what the brief defines. I do not spell them out, because each full path carries the build machine's account name. `#n` is the n-th commit of `git -C W2 rev-list --reverse ac26388c..8e9a12da`.

## Basis

**W2 as I found it**
- HEAD is `8e9a12daa1a1e827421a13e04ec698b807828b31`, tree `1599948af1900d9c85b0aeda25ccd8e89f6efd83`.
- Branch `codex/governed-handoff-root-r3`; `status --porcelain` printed 0 lines.
- It is 152 commits ahead of `origin/main`, with 0 merges.
- `origin/codex/governed-handoff-root-r3` reads `8e9a12da`. Its reflog says "update by push 2026-09-30 05:09:31 +0530". **So the four SMS picks are now pushed.** The plan's statement that they are not is out of date.

**`origin/main`**
- Reads `ac26388c7d8173a6d0942dbbfb351a58ace913b3` from the local tracking ref.
- That ref last moved on a fetch at 2026-09-26 16:20:01 +0530, and `FETCH_HEAD` is dated 2026-09-28 08:56. I did not fetch. What the remote's `main` is now is **not established**.

**C**
- C moved while I worked. It was at `4f2871b7` when I first read it. At my last read it was at `480e3246789c1eb0ec23e4e65b5e2e4722ab4927`, equal to its tracking ref (update by push, 05:32:03 +0530).
- I read C only for records. I read no product code from it.

**Ceremony files are the same blob at `ac26388c` and `8e9a12da`**
- `exchange/THE_HANDOFF.md` 127cf16e
- `scripts/land.sh` e0b3f24b
- `evals/check_landing.py` 4f6e7c30
- `START_HERE.md` 17fdb2b4
- `evals/run_evals.py` 0ee6f54f
- `evals/statespec_shards.py` 26c4e1e4
- `ai-code-gates.yml` 828ac163
- `tools/archmap.py` 4baebae2
- `exchange/STANDING_AUTHORITY.md` a2a047d3
- `exchange/CHECKER_CHANGES.md` 9aa06734

**Facts in the brief that I checked against the bytes**
- The 152-commit linear stack: **confirmed**.
- The tip oracle at `P/oracle-8e9a12da-20260930/` shows `== RESULT: GREEN ✅ ==`, `oracle exit: 0`, head-before and head-after both `8e9a12da…`, and 2026-09-29T23:16:33Z to 23:38:14Z. **Confirmed.**
- `exchange/RULINGS_2026-09-30.md` holds rulings 122–149 and two corrections: **confirmed**.
- C's `STANDING_AUTHORITY.md` diverges from main's at byte 1205: **confirmed**.
- The orchestrator's two later web runs, read from their logs:
  - `S/runs/web-0ae84714-20260930`: "Test Files 11 passed (11) / Tests 348 passed (348)"; build "✓ built in 411ms".
  - `S/runs/web-173274fc-20260930`: "11 passed / 369 passed"; build "✓ built in 415ms".
  - The logs name only their run directory, not the head sha (see Could not verify).

## Findings

**1. The enumeration: confirmed. Every commit is assigned exactly once.**
- I derived the list myself with `rev-list` and checked the plan's 57 table rows against it (`S/4708/enum_check.py`): 0 count mismatches and 0 short-sha mismatches.
- Every position from 1 to 152 is assigned once. Each landing is a contiguous range:

| Landing | Commits | Count |
|---|---|---|
| L1 | #1–#51 and #53 | 52 |
| not carried | #52 | 1 |
| L2 | #54–#55 | 2 |
| L3 | #56–#64 | 9 |
| L4 | #65–#78 | 14 |
| L5 | #79–#84 | 6 |
| L6 | #85–#86 | 2 |
| L7 | #87–#88 | 2 |
| L8 | #89–#152 | 64 |
| **Total** | | **152** |

- The named cuts sit at the positions the plan gives: #53 `0ae84714`, #55 `66325fbb`, #64 `25b48aef`, #78 `88f9603a`, #84 `fe19e2b5`, #86 `173274fc`, #88 `76ba356a`, #152 `8e9a12da`.
- `ac26388c..9ccac87b` is 51 commits.

**2. Green at every cut: a recorded full-oracle GREEN exists on each exact sha for L1–L7.**

Oracle logs are under P. For each cut I also ran `python3 -B tools/archmap.py --check` and `tools/stranger.py::check_source()` in my scratch worktree at that sha.

| Cut | Tree | Log | Log says | `-closure.json` | archmap | check_source |
|---|---|---|---|---|---|---|
| L1 `0ae84714` | b69a60f8 | r8-oracle.log | "Exact source 0ae84714…", "RESULT: GREEN" | source = sha, oracle_exit 0, source_clean true, finished 07:47:12Z | rc 0, byte-equal | PASS, 14 files |
| L2 `66325fbb` | 260bdbaf | r9 | same shape | exit 0, 08:54:43Z | 0 | PASS |
| L3 `25b48aef` | 15bb061c | r10 | same | exit 0, 11:34:54Z | 0 | PASS |
| L4 `88f9603a` | a9f2f41a | r13 | same | exit 0; invocation-result: source 88f9603a, exit 0, 757.96 s | 0 | PASS |
| L5 `fe19e2b5` | 3ba028e1 | r14 | same | exit 0; 785.19 s | 0 | PASS |
| L6 `173274fc` | cb007564 | r15 | same | exit 0; 923.19 s | 0 | PASS |
| L7 `76ba356a` | d33a53ad | r16 | same | exit 0; 787.92 s | 0 | PASS |

- **Where the exit and head live.** No log prints its own exit line. The exit is in each `-closure.json` (`oracle_exit`). The head the run used is the wrapper's "Exact source" line, plus `source` and `source_clean` in that file. The r10 invocation-result has `exit 0` but no source field.
- **Who made these records.** They are the Codex integrating hand's own records, not measurements a door made. r9 and r10 have runtime-evidence doors, and r14/r15 have a records door. r8, r13 and r16 have none that I found. CI on each pull request is the independent oracle.
- archmap and check_source also pass at `8e9a12da` and on my carried L1 head (item 7).
- **Web trees.**
  - The `web/` tree id is b9aab38b at the L1–L5 cuts, 2515eb0d at L6–L7, and dc9b67f4 at `8e9a12da`.
  - `web/package-lock.json` is blob 51c3e4eb at every cut and at main.
  - No web source or config refers outside `web/` (search of `web/src`, `web/*.ts`, `web/*.json`). So the two runs cover every web tree of L1–L7.
- **Python 3.12 syntax (outside the brief's named checks; disclosed).** I parsed, in memory with `/opt/homebrew/bin/python3.12` (3.12.14), every `.py` file added or modified at each cut: 45–62 files per cut, 73 at the tip. Syntax errors: 0. Runtime behaviour on 3.12 is not measured.

**3. Do the reviews cover the landed bytes? Yes for every file of L1–L7, with named exceptions.**

*Per commit* (`S/4708/units.py`, `S/4708/percommit.py`):
- I mapped all 34 units and 85 picks of `P/local-integration-inventory-r16.json` onto #1–#88. The three integration-only commits (#52, #72, #75) are excluded; #72 and #75 change only `ARCHITECTURE_MAP.md`.
- Six stack commits carry the pick's own sha (#53, #54, #76–#78, #79–#88 partly; see the plan's table).
- 13 commits differ from their pick. In every one of them, the removed and added lines differ **only in `ARCHITECTURE_MAP.md`**, which is derived and byte-equal to regeneration at every cut: #11, #19, #25, #34, #43, #46, #49, #50, #56, #59, #62, #71, #74.
- Every other pick is `git patch-id --stable` equal to its stack commit.

*Per file, at each cut* (`S/4708/compose.py`). I 3-way-composed, with `git merge-file`, each unit's door-signed tip over its own base, in stack order. I then compared the result with the cut's blob for every file the landing changes, the map and the log excepted:

| Landing | Files equal to the composition of door-signed bytes |
|---|---|
| L1 | 59 of 59 |
| L2 | 6 of 6 |
| L3 | 9 of 9 |
| L4 | 6 of 6 |
| L5 | 2 of 2 |
| L6 | 3 of 3 |
| L7 | 2 of 2 |

L1 has one qualification. observed_console_session_reads (#38–39) was signed SAFE by door 4650 at the standalone `b2abf8b4`. With that tip, `web/src/console/ConsoleShell.tsx` conflicts, giving 58 of 59. The 59 of 59 uses the picked chain `ae19132e → 10c831b2`. Door 4650's appended section covers exactly that chain ("original 4305a4e6→10c on ae19132e carries the same reviewed PR-34 read-lifetime correction", with ordered added and removed line equality). I found the same removed and added lines, differing only in the order of one removed line within a hunk.

*Refusals and conditionals, and the SAFE that closed each*
- late_disposition: REFUSED at `cb37bcd2`, re-check SAFE at `ae19132e`.
- stopped_beat: REFUSED at `e956e6be`, re-check SAFE at `1296b7a7`; bypass 4645 SAFE at `1296b7a7`.
- stranger stage 1:
  - ordinary door 4645 REFUSED at `3a1c4021`, then cure SAFE at `cc50e961`;
  - root bypass REFUSED at `3a1c4021`, then root "Bounded SAFE" at `543f302c`, re-driving its ten cases;
  - door 4650 SAFE at `543f302c`, excluding its own writer unit.
- writer_order: root refused `dc2c34fe`, then SAFE at `4189f050`.
- audience diagnostic: REFUSED at `52e3e4b2`, re-check SAFE at `9c875128`.
- acquisition: CONDITIONAL at `6f079594`, re-check SAFE at exactly `fe19e2b5`.
- deflection bypass: incomplete source phase, then "SAFE … at exact 76ba356a" (c1-r2 supplement).

*The cut sha itself is doored at L2–L7*
- L2: R9 composition SAFE at `66325fbb`.
- L3: R10 composition SAFE at `25b48aef`.
- L4: door SAFE at `88f9603a`.
- L5: re-check at `fe19e2b5`.
- L6: two doors at `173274fc`.
- L7: ordinary door and bypass door at `76ba356a`.
- L1: the R7 composition door is at `dedb9b23` (#52), and the PR48 door and root bypass are at `0ae84714`.

*Units whose only unit-level review is by the integrating Codex hand ("root")*
- **accessibility_matrix (#41).** Maker 4645. The only review is `accessibility-matrix-DOOR-HAND.md` ("Reviewer: Codex hand, not maker4645"). The R7 composition door is also 4645, its maker.
- **writer_order_prerequisite (#43–44).** Maker 4650. The only unit review is `store-writer-order-DOOR-HAND.md` ("No new child used"). The R7 composition door 4645 did not build it.
- For both, ruling 89's letter is met: root built none of either unit's bytes. The picks are patch-equal or differ only in the map.
- What would meet it beyond the letter: one ordinary door on each unit's delta at the cut, by an agent that is neither root nor the maker. For #41 this is a docs-only review.

*A reviewer that also made part of the work*
- stored_terminal_holds (#50–51): ordinary door 4645 also wrote the unit's plan (`makers/store-terminal-holds-PLAN-4645.md`). Root's bypass is the other review, so the letter is met.
- The ids 4645, 4650 and 4651 recur as maker, planner and door across units, so independence rests on each report's own statement.
- In L8, #110 has a root-only review (not judged here).

**4. The holds: none is in the stack.**
- **Paths.** The 152 commits touch 100 distinct paths. None is sealed (the brief's 15 names or the 12 in `tools/session.py`'s `SEALED`), and none is walled. The only path outside the product is `session/HANDOFF_LOG.md`, touched by #52. No commit touches `exchange/` or `evidence/`.
- **Per-card verifier.** `4b28f9a3` is not an ancestor of the tip. Its six paths are `proof/export.py`, `proof/verify.py`, `test_proof_verify.py`, `test_third_party_verifier.py`, `verifier/EXPORT_FORMAT.md` and `verifier/verify_libration_export.py`. The stack touches only `EXPORT_FORMAT.md`, at #104 in L8. That change is 21 added lines of a governed-handoff payload section, not the per-card sort.
- **PR-63 and PR-76.**
  - `codex/tenant-head-proof-4650` is at `25b48aef`; `codex/living-signed-comparison-4650` is at `fe19e2b5`.
  - Both are ancestors of the tip. `rev-list --count 8e9a12da..<branch>` is 0 for each, and each reflog holds only "Created from <sha>".
  - Their worktrees are clean (`--no-optional-locks status --porcelain --untracked-files=all` printed 0 lines each).
  - No commit on any ref adds a file named `tenant_head`, `signed_comparison` or `living_signed`, apart from one `exchange/…2026-09-15…/review-one/` file.
  - **So both branches carry zero commits of their own, and the rejected writes were never made: confirmed.**
- **Legacy token and database-wide maintenance.**
  - `eee9ff1d` and `43d673d4` are not ancestors, and neither is patch-equal to any stack commit. Their only path, `test_send_type_authority.py`, is untouched.
  - No added line in `db/` carries `ACCESS EXCLUSIVE`, `IN EXCLUSIVE MODE`, `ALTER DATABASE` or a legacy-token term.
  - 0126 takes `SHARE ROW EXCLUSIVE` on three tables inside its own migration transaction.
- **Walked-reach ledger and E\*.** The ledger is `exchange/CAPABILITY_LEDGER.md` (`test_capability_ledger.py`'s `LEDGER`). The stack does not touch it.

**5. Instrument and checker changes (ruling 64).**

Commits touching `tools/`, `db/apply_harness.py` or guard tests, with their bypass doors. Each bypass door made none of the change.

| Landing | Commit | Change | Bypass door | Maker |
|---|---|---|---|---|
| L1 | #23 | `test_readability_floor` | 4644 SAFE at `5a89646f` | root |
| L1 | #29 | `test_console_panel_sentences` | 4645 SAFE at `43456879` | root |
| L1 | #30–37 | beat-watch instrument | 4645 SAFE at `1296b7a7` | 4650 |
| L1 | #45–49 | `tools/stranger*` | root, SAFE at `543f302c` | 4651 |
| L1 | **#53** | **`db/apply_harness.py`, the oracle's db-apply gate** (adds `tenant=T2` to a setup insert) and `test_migrations.py` (ALWAYS anchor 62→67) | root bypass "Bounded SAFE … and its narrow instrument changes", naming `0ae84714` | 4650 |
| L2 | #54 | stranger re-bind | root SAFE at `77475881` | 4651 |
| L3 | #56–58 | stranger ceremony | root SAFE at `b9a4a9ef` | 4650 |
| L3 | #59–61 | stranger namespace | root SAFE at `452bc9c7` | 4651 |
| L7 | #87–88 | deflection witness | 4651 SAFE at `76ba356a` | root |

- **#53 is missing from the plan's L1 register list** (see B2). Neither change weakens its check:
  - The apply_harness line still expects the cross-tenant insert that follows it to fail.
  - The anchor counts ENABLE ALWAYS TRIGGER strengthenings, and 0126 adds five.
- Register drafts exist only for stage 1 and for two L8 items.
- **L8 (judged only as far as the brief asks, because L8 is deferred):**
  - #97 adds `spine.emergency_handoff_settings` to the gate's `GLOBALS` exemption. It has a bypass door: 4645 CONDITIONAL, then CB-BF1 cure SAFE at `d60e87e8`. It is absent from the plan's list, as are the anchor moves in #111 and #116.
  - The five re-pins and their siblings:
    - #110, #111 and #116 move the ALWAYS anchor 67→103→104 and the RLS anchor 56→63.
    - #114 moves governed FKs 35→50 and RI triggers 348→440, each with an enumerated derivation.
    - #118 moves the surface count 76→84; #126 changes message text only.
    - #125 is +180/−3 and adds arms; I did not read it whole.
    - #119 changes the product lexicon and the design file, not a guard.
  - **As far as I read, no re-pin removes a pattern, an assertion or a negative. Each moves a pinned integer in step with 0127.** A bypass door is still owed (B3).

**6. #52 is not carried; L1's tree is green as recorded.**
- The carried L1 tree differs from `0ae84714` only in `session/HANDOFF_LOG.md`: 2 deletions, the #52 line (`diff --stat` on my carried head).
- Nothing in `run_evals.py`, `statespec_shards.py`, `apply_harness.py`, `check_pins.py`, `archmap.py` or `stranger.py` reads the log.
- Tests read the log only inside fixture repositories:
  - `test_check_landing.py` builders;
  - `test_session_tool.py` `make_repo`/tmp.
- The one real-repository call, `counts_at`, does not read it.
- Whole-tree scanners cannot turn red from two removed lines.
- `check_landing` reads the real log only for append-only against base, and L1 appends.

**7. The ceremony for L1, run as commands in my scratch worktree up to and excluding the push.**
- The committer was set to a fictional identity (`door-4708@example.edu`) for these local objects.
- Commands and results:
  1. `checkout --detach origin/main` → `ac26388c`.
  2. `cherry-pick -x ac26388c..9ccac87b` → rc 0.
  3. `cherry-pick -x 0ae84714` → rc 0.
  4. `rev-list --count origin/main..HEAD` → **52**.
  5. `diff --quiet 0ae84714 HEAD -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` → **rc 0**.
  6. `archmap --check` → rc 0; `check_source` → PASS, 14 files.
  7. `python3 -B evals/check_landing.py --base origin/main --head HEAD` → **rc 0**. It printed: "52 commit(s) 60 path(s)"; sealed ✓; append-only ✓ (both untouched); trailers ✓ 52; digests ✓ 0 claims; person-data ✓ over 7,800 added lines in 60 files; "✓ all five checks clean".
- The head was `c25953a8`, local and never pushed.
- **The trailers still parse after the second `-x`:** `interpret-trailers --parse` on #53's carried copy lists Landing-Basis, Codex-Session and Co-Authored-By.
- The records commit, push, pull request, CI and merge were not simulated.
- **The `-x` lines.**
  - Each of the 52 stack shas is named exactly once by the new line.
  - In total, 103 distinct shas are named.
  - The 52 stack shas are contained in `origin/codex/governed-handoff-root-r3` (local tracking ref).
  - **The 51 inner, maker-era shas are contained in no remote-tracking ref.** Neither are the door-signed maker tips I checked: all 25, including `989a8d42`, `37b4be3a`, `8ea5a6f8`, `6fffab7b`, `3314aa48`, `ae19132e`, `1296b7a7`, `b2abf8b4`, `4189f050`, `cc50e961`, `543f302c`, `95f65585` and `7ef5c855`. See A1.
- Of the carried messages' own claims, all 88 of #1–#88 declare `unattended`. 49 contain "pending" (reviews or oracle pending), and one says the commit is "not SAFE or ready". See A2.

**8. The five transformed reports and the docket's two hazards.**
- I re-ran `S/4705/digestscan.py` read-only at all seven cuts. It found 90 check-4-shaped lines in 35 files. At every cut, exactly five files would refuse, all L1 evidence:
  - `doors/walked-reach-DOOR-4645.md`
  - `makers/walked-reach-MAKER-4643.md`
  - `makers/intake-outage-MAKER-4640.md`
  - `makers/migration-fixture-INVESTIGATE-4646.md`
  - `makers/tripwire-anchor-MAKER-4647.md`
- Check 4 (`DIGEST_CLAIM`) reads every added `+<64hex>  <path>` line of the whole diff against the landing head.
- The originals are retrievable from the pushed records branch at `480e3246` (blobs 2abdb55f, d4e0b4d0, 8e9b5bfd, a165c0ab, 018d7cae).
- **Is a transformed copy still evidence under rule 38?** Yes, on the precedent of `copy-report.py`: first-line "*Landed copy: …*" redaction disclosures that records doors 4537, 4562 and 4578 accepted. It holds if the copy's own first line states:
  1. the exact transform and how many lines it touched;
  2. the original's retrievable location: branch, commit and path;
  3. the original's sha256.

  Then a reader can verify that the transform is the only difference.
- The plan's first recommendation names only point 1 (A4).
- **The less invasive cure is the plan's second:** carry nothing and pin by digest (SR-2(iii) precedent). It changes no evidence byte, but it moves five L1 reports off `main`.
- **The docket hazards,** found with the repository's own guard; values not printed:
  - `exchange/DOCKET-2026-09-26.md:284` is an account-name path.
  - `…:843` is class `email`. By shape it is a vendor no-reply attribution address, not a person.
  - Both lines lie in the extension (main's docket ends at line 281).
  - PRESUMED_RULINGS and the five new files: 0 flagged.

**9. R1, the records landing.**
- **Candidates**, measured against C at `4f2871b7` with a byte-prefix test in Python (`S/4708/prefix.py`):

| File | Relation to main | Change |
|---|---|---|
| `DOCKET-2026-09-26.md` | main is a byte-prefix of C | +499,890 bytes |
| `PRESUMED_RULINGS.md` | main is a byte-prefix of C | +386,310 bytes |
| `RULINGS_2026-09-30.md` | new | 38,479 bytes |
| `CONTINUE-LIBRATION-2026-09-29.md` | new | 4,990 bytes |
| three `HANDOFF-2026-09-29-*` notes | new | 24,239 / 38,561 / 22,416 bytes |

  C moved after the plan, so these counts exceed the plan's.
- **Must not travel:**
  - `STANDING_AUTHORITY.md` diverges at byte 1205.
  - `CHECKER_CHANGES.md` and `TESTING_DOCTRINE.md`: C's copies are stale prefixes, with main ahead by 49,673 and 4,951 bytes.
  - `session/HANDOFF_LOG.md` diverges at byte 65,841, `fix_plan.md` at 978, and `THE_HANDOFF.md` at 50,611.
  - `CAPABILITY_LEDGER*` and `RULINGS_2026-09-26.md` are absent in C and present on main. A wholesale copy would delete them.
- The plan excludes all of these. R1 adds no check-4 claims (0 in the candidate additions).
- R1 records rulings 122–149 and cites only earlier rulings (rule 36). Nothing in the plan's R1 deletes or modifies a path of main's; R1 is not built, so this is a statement about the plan.

**10. Protection and the never-line: nothing in steps 0–9 crosses it.**
- No step needs a force-push, a push to `main`, `--admin`, `--auto`, a protection change or a sealed-file edit.
- The only amend is #148's, on a new, unpushed landing commit (L8).
- Closing and re-cutting under a new name satisfies strict and linear protection. It is sufficient only if the re-cut rebuilds the records commit from the new `main` (E-7), re-runs `check_landing`, and has the new head re-doored (A8).

**11. What the plan leaves unmeasured.**
- These can stop a landing **after** its pull request is open, with no harm to `main`:
  - CI's Linux/Python 3.12 runtime;
  - vitest on Linux (CI runs `npx vitest run`);
  - runner speed against `timeout=1800` (`evals/run_evals.py:267`, per gate command).
- The doored-bytes manifests stop nothing mechanically. A landing door will ask for them; item 3 is their content for L1–L7.
- Recorded per-shard times exist only for red runs: R11 max 634.3 s, **R12 max 734.7 s**, R7 638.0 s, and L8's `1be34465` 1,188.2 s.
- CI cannot be measured before a pull request exists: the workflow triggers only on `pull_request` and on push to `main`.
- Before the first landing, measure: main's last CI per-shard durations by the raw API, for a CI-to-local ratio; and the local interpreter's package versions against the CI pins (psycopg 3.3.4, fastapi 0.141.1, uvicorn 0.52.0, procrastinate 3.9.0, httpx 0.28.1).

## BLOCKING

**B1. The ceremony as written has no review of the landing it merges. This blocks R1 and L1–L7.**
- Steps 6–8 go from push and pull request, through "CI by the raw API", to `gh pr merge --rebase`. No step sends a door to the pushed head or waits for its SAFE.
- Ruling 114 (RULINGS_2026-09-25) says the scheduled prompt "only cuts, checks, pushes, opens the pull request and dispatches its door … the merge is an act of that live turn, after SAFE and green CI". Ruling 122's selected option repeats "each merge an act of a live turn after SAFE and green CI (ruling 114)". Ruling 89 requires, for "a product or records landing", "one review by an agent that built none of it".
- R1 is a pure records landing, and the plan names no review for it.
- The records commit of each L-landing holds bytes that no unit door read: register entries under ruling 64, the five transformed reports, the log line, and the message's factual claims. All are made by the landing hand.
- §4.6 condition 1, a records door SAFE, is dropped without disclosure. The plan discloses only the `--squash` divergence.
- **Cure (mechanical):** after step 6, send a door that made none of it to the pushed head, covering the product range, the records commit and the message. Merge only after its SAFE and green CI. Part 13's "the review: records door 4629" is the precedent.

**B2. The plan omits #53's register entry. This blocks L1 only.**
- #53 changes `db/apply_harness.py`, the oracle's db-apply gate, and the `test_migrations.py` anchor.
- Its bypass door exists. It is root's `store-r7-integration-BYPASS-HAND.md`, "Bounded SAFE … for this candidate and its narrow instrument changes", which itself adds "prepared register/revert entry … remain required".
- The plan's L1 list ("#23, #29, #30–#37 …; #45–#49") does not include #53. Executed as written, L1 would land a gate change without the register entry, revert path and digest that rulings 64 and 89 require.
- **Cure:** add #53's entry (what changed, why, the two doors, the revert command) to L1's records commit.

**B3. Guard re-pins in L8 have no written bypass NO, and the plan's L8 register list is incomplete. This blocks L8 only**, which decision 2 has deferred.
- Ruling 64 (with 89) needs a different-vantage door's written NO for every guard change. That covers #110, #111, #114, #116, #118, #125 and #126's message change.
- Presumed rulings PR-107/111/116/118/120 cannot supply it. SR-7 applies to a filed collision and its 72-hour digest clock, and SR-10's digest resumes only now.
- The plan's L8 list also omits #97 (whose bypass does exist), #111 and #116.
- From the diffs I read, none weakens its guard (item 5). The door must still say so in writing on L8's final cut.

## Advisory

- **A1. The door-signed maker commits are not retrievable from the remote.**
  - All 25 door-signed tips I checked are in no remote-tracking ref, and neither are the 51 inner `-x` shas. So a reader of `main` cannot redo item 3's proof that the doored bytes are the landed bytes.
  - Composition doors at retrievable stack shas cover the combinations (R7 `dedb9b23`, and the L2–L7 cut shas).
  - Before L1's pull request, push one non-main ref per door-signed tip (ruling 122 already allows backups on non-main refs). Land the per-file composition result (item 3) with each landing.
- **A2. `--rebase` lands every carried commit on `main` as its own commit.**
  - Each keeps its maker-era `Landing-Basis` and statements. Of #1–#88, all 88 declare `unattended`, 49 say "pending", and one says "not SAFE or ready".
  - Red intermediate commits also enter `main`'s history: archmap fails at 52 of 147 commits, and `check_source` at #46–48.
  - Each landing message should state that the carried trailers are the makers' dated declarations, and that the landing's own basis and review are on its records commit.
- **A3. Independence rests on the reports' own statements.**
  - #41 and #43–44 have only the Codex root's unit review; #50–51's ordinary door also planned the unit; ids 4645/4650/4651 recur across roles.
  - Consider one fresh ordinary door for #41 and one for #43–44.
- **A4. The five transformed L1 copies need a fuller first line.** Name the transform, the count of lines prefixed, the original's branch, commit (`480e3246`) and path, and its sha256. Make the transform by script. This keeps each copy evidence under rule 38 (item 8).
- **A5. R1's person-data hazards and the next records landing.**
  - `copy-report.py` will redact both docket lines and insert a mid-file "appended section" disclosure.
  - Its next extension of the same file then fails `copy-report`'s prefix and alignment test: it re-aligns only home-path redactions, not addresses or the inserted paragraph.
  - Fix this before R2. The account-name path is already on the pushed records branch; that is pre-existing and not this plan's doing.
- **A6. Measure CI before the first landing.** Record the CI/local speed ratio and the package versions against the CI pins (item 11). L8's 1,188.2 s shard is the real cap risk.
- **A7. Merge conditions need stating in advance.**
  - §4.5 names ten check runs; the plan requires "the two required checks". State which runs must be `completed|success`.
  - Decide in advance what a refusal by the CI door (libration-door) means. Ruling 89 makes the CI door advisory; ruling 28 says a checker that judges and refuses blocks.
- **A8. Re-cuts and branch shas after merge.**
  - On a re-cut, rebuild the records commit from the new `main` (E-7) and re-door the new head.
  - `--rebase` gives the commits new shas on `main`, and `--delete-branch` removes the branch. Records that name landing-branch shas should cite `refs/pull/<n>/head` or `main`'s shas.
- **A9. Plan facts now out of date.**
  - The SMS picks are pushed.
  - C is at `480e3246`.
  - The R1 byte counts have grown.
  - Vitest is measured at the three web trees.
  - The plan's `unattended` example conflicts with decision 6.
- **A10. L8's re-cut, under decision 2, owes:**
  - a full oracle and a web run at the new cut;
  - an ordinary door on 0127's final bytes, because the doors on the earlier 0127 amendments sign bytes that change;
  - a composition door on the L8 head;
  - B3's bypass door;
  - the #148 re-binding re-derived if any bound file moves;
  - a `check_source` PASS at the cut.

## On the orchestrator's decisions

1. **The shape (R1, then L1–L7): accepted,** once B1 and B2 are cured. The enumeration, the cuts, green on the exact shas, archmap, `check_source` and review coverage all hold (items 1–3).
2. **L8 not cut at `8e9a12da`: accepted.**
   - Every commit that touches 0127 (#104–#124) is inside L8.
   - No lawful green cut falls between them, because the walking RED spans #95–#138.
   - Holding L8 lets 0127 enter `main` once.
   - What the new cut owes is in A10.
3. **The contract lands under `exchange/` with L8: accepted.**
   - The docket itself records FF-4 as "founder batch, not blocking" (line 869). It is a records placement, and no ruling collides with it. Rule 38 supports it.
   - The original is on the pushed records branch (blob 65dfff89).
   - It must go through `copy-report` and L8's landing door (B1), and the founder must be told in the digest.
4. **The walked-reach row is not moved: accepted.** It is the conservative reading of ruling 124's specific hold against ruling 125, and nothing in the stack moves the ledger.
5. **`--rebase`: accepted, with the disclosure.**
   - Rule 27's RULED content is *who* merges ("I merge, except checker changes"). `--squash` is the hand's own wording, and ruling 89 narrows 27.
   - `main`'s history is consistent with multi-commit landings (for example the paired `5f149842`/`d867c4f0`).
   - `--rebase` keeps each commit's `-x` line and attribution. Its costs are A2 and A8.
6. **`Landing-Basis: founder 2026-09-30 · ruling 122 …` for L1–L8: accepted, on conditions.**
   - `evals/check_landing.py` accepts both forms (`BASIS_FORMS`).
   - §4.7 fact 8 verifies `founder <date>` against "his own review, comment or dated ruling". Ruling 122 is his dated ruling that selects exactly these landings, and after R1 it is retrievable (rule 36).
   - `unattended` means the hand acting under ruling 19, whose standing authority covers "corrections, cures, and small mechanical fixes", which new product units are not.
   - Conditions:
     - R1 is on `main` before each landing's base;
     - the trailer names where the ruling is retrieved (§4.9: "his word, and where to retrieve it");
     - each landing still names its door (B1), because ruling 122 incorporates 89 and 114.
   - The plan's `unattended` example is also lawful mechanically. It is the weaker reading here.

## Could not verify

- **Anything on GitHub:** the current remote `main`; protection, and whether rebase merges are allowed; which check runs are required; CI durations; whether maker commits sit on refs this clone does not track.
- **Runtime behaviour** of Linux, Python 3.12 and vitest on Linux; `node_modules` built by `npm ci`.
- **That the two web logs ran at the shas their directories name.** The logs print only the directory path.
- **Whole door reports.** I read verdict lines, the shas they name, and the sections cited above. I did not read #125's diff whole.
- **R1 as it will be built** (not built yet): its hold-close content, and the full 500 KB docket and 386 KB presumed-rulings extensions. I scanned them only for person-data class and digest claims.
- **Whether each reused id is one agent.**
- **The register entries and landing messages,** which are not yet written.
- **L8 at any future cut.**

**Slips, disclosed**
- zsh read `$c:web` and `$r:exchange` as modifiers. I saw the garbage output and re-ran with braces.
- One `======` separator failed under zsh.
- One ugrep pattern exceeded ugrep's complexity limit. I redid it in Python.
- None changed anything.
- The Python 3.12 parse and the `merge-file` composition are my own read-only measurements. They go beyond the brief's list of named runnable checks.

## Closure

- My scratch worktree (`S/4708/wt`) was removed: `git -C W2 worktree remove` → rc 0, and `worktree list` shows 0 entries for 4708.
- W2 is unmoved: at `8e9a12da`, 0 status lines.
- The only trace I leave outside `S/4708/` is the unreferenced objects from my local cherry-pick simulation in the shared object store. I created no ref and pushed nothing.
- My scripts and outputs are only under `S/4708/`. I opened no walled path and no vault path.

REFUSED
