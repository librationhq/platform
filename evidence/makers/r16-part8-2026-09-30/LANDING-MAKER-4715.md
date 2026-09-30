*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (L8, pull request 314)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 12 of 12 in that transcript.*

# MAKER 4715: L8 of the product candidate is landed as pull request 314, and it is not merged

## Summary
- **Pull request:** https://github.com/librationhq/platform/pull/314
  - Title: `land: r16 units 35–46 — the governed fictional emergency handoff (0127 whole, final form) and the candidate's remainder (rulings 89, 122, 123)`.
  - Base `main`. Created 2026-09-30T10:05:04Z (15:35 IST).
- **Branch:** `claude/land-l8-r16-units-35-46-2026-09-30`. **Pushed sha: `1c9705fc6743a36392ef0b011fae776026e2b975`**, tree `84ba9316e41334aea0c1b994e88d40e68713c7b0`.
- **Worktree:** `~/Work/.libration-platform-worktrees/land-l8-2026-09-30`. It is clean, with no ignored files.
- **What the branch holds:** the 69 commits `76ba356a..e07a3e9b` of `codex/governed-handoff-root-r3`, carried with `-x`, plus one records commit.
- **What I did not do:** I did not merge, wait, poll, push to `main` or force-push. I spawned no agents and started no container.
- **The checks, read once at 15:35:26 IST:** all nine were `in_progress`. They are:
  - the deterministic checker;
  - the door (libration-door);
  - shards 1–6;
  - console witnesses (vitest).

## Basis
- **The tip I built on:** `main` = `fba1b16222028d82775f5ca0db7b975a9ee79918`.
  - `git fetch` then `rev-parse origin/main` printed exactly that at 15:04 IST, and again just before the push.
- **Open pull requests:** `gh pr list --state open` printed `[]`.
- **Main's push CI on `fba1b162`:** `success-condition (the oracle)	completed	success	2026-09-30T09:19:28Z`. Shards 1–6 were success, `console witnesses (vitest)` was success, and `AI code review (advisory)` was skipped.
- **The candidate:** `origin/codex/governed-handoff-root-r3` = `5d5a58eb67cd1eb641eaf392bc9394c57ee19d3a`, the same as the local branch. `rev-list --count 76ba356a..e07a3e9b` printed `69`.
- **The records checkout C:** pinned at `70a15a61a19489750b81cdf3bfcad58011b3462c`, which is on `origin/claude/checkpoint-continuation-20260923`.
  - Its one untracked file is `briefs/l8-LANDING-DOOR-4716.md`, which is not mine and was not read.
- **The brief:** `S/briefs/l8-LANDING-MAKER-4715.md`, 38 lines, sha256 `e6cbbf502472e5d3`. I read it whole before the first command, re-read it after the context compaction, and read `exchange/THE_HANDOFF.md` §8.

## What was done
1. **The worktree.** Created with `git -C W2 worktree add -b claude/land-l8-r16-units-35-46-2026-09-30 <WT> origin/main`, which printed `HEAD is now at fba1b1622`. I then ran `branch --unset-upstream`.
2. **The carry, in three steps.**
   - `cherry-pick -x 76ba356a..0425c9f9` carried 59 commits, exit 0.
   - `cherry-pick -x 99b3b45b` carried the re-binding #148, exit 0.
   - `cherry-pick -x 99b3b45b..e07a3e9b` carried 9 commits, exit 0.
   - No conflicts. The branch was cut at 15:05:16 IST and the carry finished at 15:06:24 IST (reflog).
3. **The one amend: #148's message only.**
   - Its last paragraph gains `Landing-Basis: founder 2026-09-30 · ruling 123 (…) · the ordinary doors 4678 and 4679 SAFE on 276fde73 (the bytes bound); the bypass door 4704 NO on 99b3b45b · these three trailers added to this landing's copy by maker 4715 (PR-149 (7)); …`, then `Claude-Session: 1aea38f1-…` and `Co-Authored-By: Claude Opus 5.5`.
   - There is no blank line, and the `-x` line stays last.
   - `interpret-trailers --parse` lists four trailers. Its patch-id equals 99b3b45b's: `b5feb3f91b5742e1…` on both.
   - The message's third paragraph discloses the amend.
4. **The web run.** I copied `web/node_modules` from the `gh-ride-back-windows-end-4721` worktree after checking that the lock digest matched, ran the tests and the build, saved the evidence, then removed my copy and the build output. The 4721 worktree was only read; it is clean at `5e1e4c4f`.
5. **The evidence copies.** 120 files under `evidence/` and 1 under `exchange/`, made by `S/4715/copy_l8.py` through `copy-report.py` (blob 88cc30ac).
   - Each of the 109 records-branch sources was first checked byte-equal to C's blob at `70a15a61`.
6. **The register.** Entries 17–24 and one note appended to `exchange/CHECKER_CHANGES.md`. Main's 96,958 bytes are kept as a byte-prefix, and 36,026 bytes are appended.
7. **The log.** One entry, `## 2026-09-30 15:31 IST — landing: r16 units 35–46 …`, appended to `session/HANDOFF_LOG.md` (byte-prefix True, 643 bytes appended).
8. **The records commit.** 123 files, +15,952. Its message was verified by quote check (110 of 110 double-quoted spans found in the sources) and by byte comparison with the commit object. I then amended it to add the checker sentence; the tree did not change.
9. **Push and pull request.**
   - The push was gated on the second checker exit.
   - The PR body was built by `S/4715/pr_body_l8.py` (§4.7 (4)) and checked: the subject equals the title, and the trailer paragraph equals `interpret-trailers --parse`.
   - Subject, blank line, body, blank line and trailers reassemble the commit's message exactly.
   - The stored PR body, read back as JSON, equals the file byte for byte: `body==file True`, `title==subject True`.

## Commands and their verbatim result lines
- **Patch-ids and `-x` lines** (script over the 69 pairs): `patch-id equal 69 of 69 bad []` and `carried commits whose -x line names their stack sha 69`.
- **The two commits not carried:**
  - `8e736a1b 93b18b40fe94e125c560d2e1203b92c2c476400d` and `d18d023a 93b18b40fe94e125c560d2e1203b92c2c476400d`.
  - `5d5a58eb ee83463bb2cdfae77c68cdfe563851177a63fb3a` and `e935b0d0 ee83463bb2cdfae77c68cdfe563851177a63fb3a`.
- **The invariant:** `git diff --quiet 5d5a58eb HEAD -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` gave `invariant exit=0`, at the product head `6c56a347` and again at the records head.
- **The web tree:** `git diff --quiet 5d5a58eb HEAD -- web/` gave `web-eq=0`.
- **The map:** `python3 -B <WT>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, with `archmap exit=0` at both heads.
- **The source contract:** `check_source()` printed `PASS 14 files bound`.
- **The REFUSED control** (`S/4715/l8-control.py`, run on a planted root under `S/4715`, since removed; nothing in the worktree was touched):
  - `main's contract over the head's files: REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py`
  - `the head's contract over the same files: PASS, 14 files bound`
- **The digest:** `shasum -a 256 test_living_loop.py` printed `2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6`.
- **The contract compared with main's:** `reviewed_base unchanged`, `required_ids unchanged`, `file count head 14 main 14 names equal True`, `changed digests ['packages/spine/tests/test_living_loop.py']`.
- **0127's blob:** `rev-parse <r>:db/migrations/0127_…sql` printed `cb848e24739896aba2e6962ca1c6a32a285fa12d` for HEAD, `e07a3e9b`, `5d5a58eb` and `d1af7320`.
- **The card_scope proof:** `0120 statement 641 bytes; 0127 statement 788 bytes; 0127 minus its one new arm equals 0120: True`.
- **The ruling-124 search** over the product diff (12,547 lines): 0 hits on added or removed lines for each of the nine terms.
  - The case-insensitive search found 2 hits, both on unchanged context lines (DESIGN.md row A21, and the verify_libration_export digest line in `stranger_sources.json`).
- **The web tests:** `npm --prefix <WT>/web test` printed `npm test exit=0`, `Test Files  11 passed (11)`, `Tests  370 passed (370)`, `Start at  15:08:48`.
- **The web build:** `npm --prefix <WT>/web run build` printed `npm build exit=0` and `✓ built in 409ms`.
- **The person-data walk** (`pii.non_fictional_pii` over every new and appended line): `new files 121 lines walked 15952 flagged 2`.
  - Both flags are the commit message's own `Co-Authored-By` lines (class `email`, the vendor no-reply address). They are not in any file; check 5 reads files, and the PR body excludes the trailers.
- **The two person-data test modules:** `SPINE_TEST_WORKER=4715 … test_fictional_register test_pii` printed `Ran 27 tests in 26.710s` / `OK` (`unittest exit=0`).
- **`check_landing`, first run:** `check_landing exit=0`, printing `check_landing: base origin/main  head HEAD  70 commit(s)  145 path(s)` and `check_landing: ✓ all five checks clean`.
- **`check_landing`, final run** (the amended commit): `check_landing exit=0` and `check_landing: ✓ all five checks clean`. Person-data was `✓ clean over 27886 added line(s) in 143 file(s)`.
- **The push:** printed `* [new branch] claude/land-l8-r16-units-35-46-2026-09-30 -> claude/land-l8-r16-units-35-46-2026-09-30`. `HEAD` and `origin/…` both read `1c9705fc6743a36392ef0b011fae776026e2b975`.
- **The pull request:** `gh pr create …` printed `https://github.com/librationhq/platform/pull/314`.

## What the message carries
Every item the brief lists is in the message:
- the carry, and the two commits not carried and why;
- #148's amend;
- the 22 paths;
- the invariant;
- each unit's review chain, quoted;
- 0127's chain of doors, from `git blame`: 1,900 lines from #104, 16 from #105–#109, 42 from #111–#113, 35 from #121–#123, 2 from #154 and 16 from #156, together with the claim for the landing door;
- 0127's activation notes, quoted from its lines 1870–1872;
- ruling 123's five conditions and both controls;
- ruling 124's search;
- ruling 147's claim, quoting the three `null` lines, door 4669 and door 4678;
- the manifest of 22 rows produced by script;
- the oracle, with its db-apply lines (A5);
- the web run;
- A6;
- the register entries by name;
- the contract's path;
- the A2 statement;
- the merge disclosure, with rule 28 quoted whole from lines 68–73;
- the items named for the landing door;
- the checker sentence, by tree;
- the trailer paragraph, naming landing door 4716.

Three of those items carry figures you may want without opening the message:
- **The manifest:** 20 of 21 compared files are identical, and 1 is generated.
  - The one that differs is `test_governed_handoff_races.py`, because #157 `e07a3e9b` has no door.
  - 3 of the 20 are compared at #104's own sha, because no door names a sha for them.
- **The A2 statement:** 0 of the 69 carried commits say `unattended`; 57 say `founder 2026-09-29` and 12 say `founder 2026-09-30` (one of the 12 is the trailer added to #148).
- **The PR body:** it omits the "Generated with Claude Code" attribution line. §4.7 (4) requires the body to equal the message minus its subject and trailers byte for byte, and #306 was refused by the CI door on exactly that rule.

## The register entries
- **17** — The oracle's db-apply gate exempts 0127's one-row settings table and probes 0127's two weakenings by named opposites; the migration corpus declares them (L8 #97).
  - It carries the card_scope byte proof, reproduced here.
  - Doors: 4651 ordinary; 4645 source bypass, CONDITIONAL then CB-BF1 SAFE at `d60e87e8`; 4725 NO.
- **18** — The migration corpus's ALWAYS anchor moves 67 → 103 → 104 and its RLS anchor 56 → 63 (#110, #111, #116).
  - #110 has the root's review only (PR-107, PR-108); door 4655 and door 4725 re-derived its values.
- **19** — The tenant-coherence census: governed foreign keys 35 → 50, internal RI triggers 348 → 440 (#114; door 4658).
- **20** — The access matrix goes 76 → 84 and canon's literal table 89 → 92 (#118, #126; doors 4665 and 4675).
- **21** — The human-act census (#125; door 4674), with the module's three `ponytail:` ceilings quoted (A7).
- **22** — The living loop's stopped-before list names the emergency-handoff organ (#141; doors 4678 and 4679, re-checks at `276fde73`).
- **23** — The re-binding (#148), in entry 14's shape, with ruling 123's five conditions and bypass door 4704's NO.
- **24** — The second 0127 amendment (#153–#154), from maker 4706's draft.
  - Door 4711's finding 7, items 1–6, and door 4712's A1–A3 are applied.
  - The `CUTC_NOT_FICTIONAL` whitespace hunk is disclosed.
  - Door 4711's A4 sentence (ruling 129) is added to the ceilings.
- **Note** — Explains why these are not entries: E-27 (#155–#157), #119, #117, #120, the new witness modules, and the SMS, path, words, Cut C, fake, Cut A and Cut B units.
  - `e07a3e9b` and #110 are named for the landing door.
- **Other instruments in the range, by the register's precedent:** none beyond these. Door 4725's comparison of the syntax trees of every incumbent instrument file found no other changed item.

## The evidence carried
Destinations are abbreviated `d/` = `evidence/doors/` and `m/` = `evidence/makers/`. Sources are under `P` = `exchange/session-prepared-2026-09-25/` at `70a15a61` unless marked `S/`.

**The design of the unit**
- `d/governed-handoff-design-2026-09-30/`: `DOOR-4645-design.md`, `DOOR-4645-contract.md`, `DOOR-4645-instrument-scope.md`, `DOOR-4651-guard-design.md`, `DOOR-4651-transition.md`, `DOOR-4651-R1-supplement.md`. Sources are `doors/governed-handoff-{DESIGN-DOOR-4645,CONTRACT-DOOR-4645,INSTRUMENT-SCOPE-DOOR-4645,GUARD-DESIGN-4651,TRANSITION-DOOR-4651,R1-SUPPLEMENT-4651}.md`.
- `m/governed-handoff-design-2026-09-30/MAKER-4650-frontier.md` ← `makers/governed-handoff-frontier-4650.md`.

**Cut A and the durable fake**
- `d/governed-handoff-cut-a-2026-09-30/DOOR-4651-source.md` ← `doors/governed-handoff-CUT-A-SOURCE-4651.md`.
- `d/governed-handoff-fake-2026-09-30/`:
  - `DOOR-4651.md` ← `governed-fake-ORDINARY-4651.md`
  - `DOOR-4651-correction.md` ← `governed-fake-CORRECTION-4651.md`
  - `DOOR-4651-receipt-witness.md` ← `governed-fake-WITNESS-ORDINARY-4651.md`
  - `BYPASS-4645.md` ← `governed-fake-BYPASS-4645.md`
  - `BYPASS-4645-cure.md` ← `governed-fake-BYPASS-CURE-4645.md`
- `m/governed-handoff-fake-2026-09-30/MAKER-HAND.md` ← `makers/governed-handoff-fake-ROOT.md`.

**Cut B**
- `d/governed-handoff-cut-b-2026-09-30/`, from the `doors/governed-cut-b-*` file of the same name:
  - `DOOR-4651-first-witness.md`, `DOOR-4651-W1-supplement.md`, `DOOR-4651-later-witness.md`, `DOOR-4651-source-edge-witness.md`
  - `PLAN-4651-remaining-witness-before-clarification.md`, `PLAN-4651-remaining-witness.md`
  - `DOOR-4651-remaining-witness.md`, `DOOR-4651-rw1-cure.md`, `DOOR-4651-final-cases.md`, `DOOR-4651-CB-BF1.md`
  - `BYPASS-4645-instrument-source.md`, `BYPASS-4645-CB-BF1-cure.md`
  - `DOOR-4645-frozen-sql.md`, `DOOR-4651-frozen-producer.md`, `DOOR-4645-r4-sql-cure.md`, `DOOR-4651-r4-producer-cure.md`
  - `DOOR-4645-sql-syntax-cure.md`, `DOOR-4645-second-case.md`, `DOOR-4645-json-precedence.md`, `DOOR-4645-record-field.md`, `DOOR-4645-alias.md`
- `m/governed-handoff-cut-b-2026-09-30/`:
  - from `governed-handoff-cut-b-4650*`: `MAKER-4650-r1-HANDOFF.md`, `-r2-GUARD-DESIGN.md`, `-r2-TRANSITION-CORRECTION.md`, `-r3-HANDOFF.md`, `-r3-INVARIANTS-AND-REMAINING.md`, `-r3-STATIC-ATTEMPTS.md`, `-r3-WORK-STATUS.md`, `-r3-EXPORT_FORMAT-candidate.md`, `-r4-HANDOFF.md`
  - from `governed-handoff-cut-b-witnesses-4650-r2`: `-witnesses-r2-HANDOFF.md`, `-witnesses-r2-COVERAGE-AND-SCHEDULES.md`, `-witnesses-r2-SOURCE-INTERFACES.md`, `-witnesses-r2-producer-walking-FROZEN.md`, `-witnesses-r2-producer-walking-corrected-FROZEN.md`
  - `-remaining-witnesses-r1.md`, `-final-cases-r1.md`
  - `-sql-alias-r1.md` ← `governed-handoff-sql-alias-4650-r1/HANDOFF.md`

**The census**
- `m/governed-handoff-census-2026-09-30/MAKER-4651.md` ← `makers/governed-handoff-census-4651-r1/HANDOFF.md`. There is no door report for this unit.

**#111–#126, one directory per unit**
- Each gets `d/<unit>-2026-09-30/DOOR-<id>.md` ← `doors/<unit>-DOOR-<id>/REPORT.md` and `m/<unit>-2026-09-30/MAKER-<id>.md` ← `makers/<unit>-<id>/REPORT.md`:
  - `governed-cancel-mirror` (4655, 4653)
  - `governed-refusal-names` (4654, 4652)
  - `governed-tenant-census` (4658, 4657)
  - `governed-replay-format` (4661, 4660)
  - `governed-instruments` (4665, 4662)
  - `governed-console-lexicon` (4669, 4666)
  - `governed-reader-scan` (4671, 4667)
  - `governed-0127-amendments` (4670, 4664)
  - `governed-human-act-census` (4674, 4668)
  - `governed-canon-lag` (4675, 4673)

**Cut C**
- `d/governed-cut-c-plan-2026-09-30/`: `PLAN-DOOR-4659.md`, `PLAN-DOOR-4659-v2.md`.
- `d/governed-cut-c-witnesses-2026-09-30/DOOR-4672.md` (door 4672's re-check is inside this file).
- `m/governed-cut-c-witnesses-2026-09-30/`: `MAKER-4663.md`, `MAKER-4676-cure.md`.
- `d/governed-cut-c-performer-2026-09-30/`: `DOOR-4678.md`, `DOOR-4678-recheck.md`, `BYPASS-4679.md`, `BYPASS-4679-recheck.md`.
- `m/governed-cut-c-performer-2026-09-30/`: `MAKER-4677.md`, `MAKER-4680-cure.md`, `REGISTER-ENTRY-prepared.md` ← `living-loop-element-register-entry-prepared.md`.
- `d/governed-cut-c-paths-2026-09-30/DOOR-4690.md` and `m/…/MAKER-4686.md`.
- `d/governed-cut-c-witness-words-2026-09-30/DOOR-4700.md` and `m/…/MAKER-4694.md`, `MAKER-4694-2.md`.

**The re-binding, the SMS card, the amendment and E-27**
- `d/stranger-binding-2026-09-30/BYPASS-4704.md` and `m/stranger-binding-2026-09-30/REGISTER-ENTRY-prepared.md` ← `stranger-rebinding-register-entry-prepared.md`.
- `d/sms-distress-2026-09-30/`: `PLAN-DOOR-4687.md`, `PLAN-DOOR-4687-recheck.md`, `DOOR-4695.md`.
- `m/sms-distress-2026-09-30/`: `MAKER-4691.md`, `MAKER-4691-2.md`, `MAKER-4691-3.md`.
- `d/governed-0127-amendment-2-2026-09-30/`: `PLAN-DOOR-4699.md`, `PLAN-DOOR-4699-recheck.md`, `DOOR-4711.md`, `BYPASS-4712.md`.
- `m/governed-0127-amendment-2-2026-09-30/MAKER-4706.md`.
- `d/governed-E27-cure-2026-09-30/`: `PLAN-DOOR-4699.md`, `PLAN-DOOR-4699-v2.md`, `DOOR-4719.md`.
- `m/governed-E27-cure-2026-09-30/`: `MAKER-4717.md`, `MAKER-4717-r2-words.md`.

**L8 as a whole, the oracle and the web run**
- `d/r16-part8-2026-09-30/BYPASS-4725.md` ← `doors/l8-GUARD-REPINS-BYPASS-DOOR-4725/REPORT.md`.
- `m/r16-part8-2026-09-30/oracle-5d5a58eb/`: `capture.txt`, `started.txt`, `completed.txt`, `head-before.txt`, `head-after.txt`, `status-before.txt`, `status-after.txt`, `python.txt`, `run.sh`, from `S/runs/oracle-5d5a58eb-20260930/`.
  - All nine went through copy-report.py. The only redaction was in `run.sh` (8 occurrences of the account name, disclosed in its first line).
- `m/r16-part8-2026-09-30/web/`: `vitest-summary.txt`, `build-last-lines.txt`, from `S/4715/l8-web/`.

**The contract**
- `exchange/GOVERNED_HANDOFF_CONTRACT_4650.md` ← `makers/governed-handoff-CONTRACT-4650.md`, blob `65dfff898af1c3847ab8309b93d6f181bb841f58`.
- The same blob is on `origin/claude/checkpoint-continuation-20260923`.
- Its prepended disclosure names that origin, and measures that the text cut before its "Additive attribution correction" section is the 57,425-byte contract door 4645 signed (sha256 `b60ad90db5da4966…`).

**Redactions and exclusions**
- copy-report.py redacted the account name 10 times across 3 copies and 43 address-shaped tokens across 22 copies. None of the carried sources contains a `<64 hex>  <path>` line, so none was transformed.
- No `.json`, `.py` or `.artifacts` file was carried. Nothing was read or carried from any walled path.

**Named by the brief but not found:** none. The one path that did not resolve as written, `makers/sms-distress-MAKER-4691.md`, is a directory holding `REPORT.md`, `REPORT-2.md` and `REPORT-3.md`; all three are carried.

**Carried although the brief does not name them:** the Cut C plan doors 4659 (v1 and v2), `governed-handoff-sql-alias-4650-r1/HANDOFF.md`, and the two plan re-check reports of doors 4687 and 4699.

## Facts of the brief found wrong or imprecise against the bytes
1. **"PR-153 (7)" and "PR-153 (3)".** The decisions are PR-149 (7) and PR-149 (3). PR-153 is the as-of plan v4.
2. **"as L1 did for its re-binding … disclose the amend as L1 did".** L1 amended no carried commit, so there was no precedent to follow. The amend is disclosed in this message's third paragraph.
3. **"units 35–46".** The r16 inventory lists 34 units, and the L8 range falls into about 22 groups by its doors. I could not derive "35–46". I used the subject verbatim because the brief fixes it.
4. **Door 4725's report is "231 lines".** The copy in P is 233 lines; the orchestrator's saved copy adds a two-line header.
5. **"PR-164 (1)".** PR-164 has no numbered items. Its words are "L8's landing door reads the final bytes", and that is what the message quotes.
6. **"The Cut A/B/C doors on the migration as built (#95–#124 …)".** No Cut A or Cut C commit touches 0127. The doors that last signed its lines are:
   - the r4 SQL door (#104);
   - the five SQL cure doors (#105–#109);
   - 4655 and 4654 (#111–#113);
   - 4670 (#121–#123);
   - 4711 (#154);
   - 4719 (#156).
7. **Item 3 lists #117 among the re-pins.** Door 4725's register table lists #117 under "Not entries" (a bound in a module new to `main`), and its A2 names five entries without #117. I followed the door: #117 is in the note, and the message says so.
8. **"#119: three new wire words mapped to `null`".** Correct but incomplete. `lexicon.ts` is +46 −12: three entries, comments, and header recounts (114 → 117 keys, 88 → 91 `null`).
9. **"the A2 statement with the `unattended` count".** The count is 0 of 69.
10. **"the census/…/canon-lag doors (4654 …)".** The census unit #110 has no door report, only the root's review (PR-107 and PR-108 on `main`).
11. **Ruling 147 and door 4679.** The brief asks for doors 4678/4679's words on #139. Door 4679's reports do not speak to DESIGN.md. The message quotes door 4678 on it and records that door 4679 signed the same cure SAFE.
12. **Records-branch rulings.** PR-155 onward (PR-158, PR-164, PR-165) are only on the records branch; `main`'s PRESUMED_RULINGS runs to PR-154. The message and register say where each cited ruling lives.

## What the brief asked that I did not do, and why
- **Door-signed maker tips are not pushed.** The tips of the picked units (the `claude/gh-*` branches of makers 4652, 4653, 4657, 4660, 4662, 4663, 4664, 4666, 4667, 4668, 4673, 4676 and 4691) are on no remote ref as fetched at 15:04 IST. The brief names one branch, and pushing others is outside it. A reader of `main` therefore cannot redo the manifest's maker-side comparison. The message says so; pushing them is the orchestrator's choice.
- **Door 4708's report is not carried as evidence.** The brief does not name it; the message cites it by its records-branch path.
- **No full oracle, `land.sh` or `test_stranger` run.** These are on the never-line or outside the allowed modules. The oracle at the tip was run by the orchestrator, and I copied its record.
- **No merge, and no waiting on checks** (brief).

## Slips, disclosed; none changed a result or a file outside my scratch space
1. **Before compaction:** I wrote a stray `/tmp/claude-501/x` through a redirect outside `S/4715`, and removed it at once.
2. **Two `cd` commands inside command chains, against the wall:**
   - `cd $S/l8src 2>/dev/null;` in a read-only grep loop. It succeeded; every path used was absolute.
   - `(cd /dev/null 2>/dev/null; xargs …)` in a subshell. It failed, with no effect.
3. **zsh expanded `$PIN:exchange/…` as a modifier.** git printed `fatal: ambiguous argument 'xchange/…'`. The command was read-only, and I re-ran it with `${PIN}`.
4. **An unquoted heredoc let zsh treat a backticked `requests.get` in a replacement string as command substitution** (`command not found: requests.get`). The word dropped out of the message draft; I restored it before committing. Nothing else ran.
5. **The first web build evidence file was read in text mode,** which turned a carriage return into a blank line. I rewrote it from the raw bytes before copying.
6. **The first register draft misquoted door 4725 on `a18365b0`** (bold markers). The quote check caught it before the append.
7. **`cat -A` is not a macOS option** and printed an error. Harmless.
8. **`git -C C fetch origin claude/checkpoint-continuation-20260923`** updated a remote-tracking ref in C's repository. It was a read-only fetch; C's working tree and HEAD are untouched.

## Files changed
The list below uses the same `d/` and `m/` abbreviations. Line counts are at the head.

### The product: 22 paths, carried in 69 commits
- `ARCHITECTURE.md` +57 −1 · 2081 lines · sha256 64da2743e645e21a
- `ARCHITECTURE_MAP.md` +66 −19 · 1589 · 0ec5d2ddd1226cf0
- `db/apply_harness.py` +101 −2 · 2598 · 53676b2300bf5963
- `db/migrations/0127_governed_emergency_handoff.sql` +2011 −0 · 2011 · 1820b88539a73468
- `design/console/DESIGN.md` +2 −2 · 1111 · f1bf114216464b07
- `packages/spine/api/console_api.py` +121 −0 · 3572 · cec1a7800c183d2a
- `packages/spine/statespec/model.py` +3 −0 · 857 · 6ec03578e9dd84d9
- `packages/spine/store/fold.py` +2 −0 · 504 · 3985c1f1ffc0c2d0
- `packages/spine/tests/test_access_matrix.py` +20 −2 · 486 · a273c052f11c90a2
- `packages/spine/tests/test_governed_handoff.py` +3898 −0 · 3898 · df73eb1fb13faf82
- `packages/spine/tests/test_governed_handoff_races.py` +3050 −0 · 3050 · 2d19be188b81fd3d
- `packages/spine/tests/test_human_act_actor.py` +180 −3 · 1029 · bf949250b5791ab7
- `packages/spine/tests/test_living_loop.py` +1 −1 · 2945 · 2ad86c75ef65a5f5
- `packages/spine/tests/test_migrations.py` +48 −2 · 1953 · 490ee8de35256fca
- `packages/spine/tests/test_overlay_release.py` +332 −0 · 560 · 11ee9d7ab9b76e98
- `packages/spine/tests/test_tenant_coherence.py` +32 −4 · 532 · c645baabf36a9e06
- `packages/spine/triage/handoff.py` +1553 −0 · 1553 · 892399c1790a16d1
- `packages/spine/triage/handoff_fake.py` +351 −0 · 351 · 3d1ecd30d9db5bcc
- `packages/spine/worker.py` +38 −2 · 2419 · d915e2da58f0114f
- `tools/stranger_sources.json` +1 −1 · 27 · c11193524e013f9d
- `verifier/EXPORT_FORMAT.md` +21 −0 · 586 · c8affda1884036b8
- `web/src/console/lexicon.ts` +46 −12 · 424 · 1600cef3acf415ac

### The records commit `1c9705fc`: 123 paths
Every new file below is added whole (+N −0, N lines).

**Doors (65 files)**
- `d/governed-0127-amendment-2-2026-09-30/`
  - BYPASS-4712.md 205 · 996544631073b14e
  - DOOR-4711.md 215 · c181d5aa62a395d6
  - PLAN-DOOR-4699-recheck.md 241 · 8d0d4ae3669aa3e5
  - PLAN-DOOR-4699.md 408 · de0f0eb5f10c56d3
- `d/governed-0127-amendments-2026-09-30/DOOR-4670.md` 309 · cb11c3437cdfb52a
- `d/governed-E27-cure-2026-09-30/`
  - DOOR-4719.md 360 · 0fc193c84929ee25
  - PLAN-DOOR-4699-v2.md 146 · 4d5ce04516eb5b79
  - PLAN-DOOR-4699.md 197 · dbd374f995985a3e
- `d/governed-cancel-mirror-2026-09-30/DOOR-4655.md` 159 · fda921fdee500d9c
- `d/governed-canon-lag-2026-09-30/DOOR-4675.md` 206 · ffc8f114c5db5220
- `d/governed-console-lexicon-2026-09-30/DOOR-4669.md` 212 · b1d8f99ba1f016de
- `d/governed-cut-c-paths-2026-09-30/DOOR-4690.md` 214 · 49b4316f6792ef86
- `d/governed-cut-c-performer-2026-09-30/`
  - BYPASS-4679-recheck.md 202 · b256972296be742f
  - BYPASS-4679.md 201 · 85a9df226859f3d1
  - DOOR-4678-recheck.md 287 · 00f21fc50b52ca86
  - DOOR-4678.md 363 · 14de1a9e3aa75249
- `d/governed-cut-c-plan-2026-09-30/`
  - PLAN-DOOR-4659-v2.md 174 · f1d4d0c831a49669
  - PLAN-DOOR-4659.md 279 · 413fe4eb35e0c603
- `d/governed-cut-c-witness-words-2026-09-30/DOOR-4700.md` 224 · 05523e7b3fc0850e
- `d/governed-cut-c-witnesses-2026-09-30/DOOR-4672.md` 499 · 1100dea1c1deaaa6
- `d/governed-handoff-cut-a-2026-09-30/DOOR-4651-source.md` 41 · 9c5f4f82174b196d
- `d/governed-handoff-cut-b-2026-09-30/`
  - BYPASS-4645-CB-BF1-cure.md 52 · c5cc470ae86a725c
  - BYPASS-4645-instrument-source.md 80 · d2c2b98fe85a92a9
  - DOOR-4645-alias.md 13 · 849bf0ed577b079b
  - DOOR-4645-frozen-sql.md 74 · 11cf1d9e4f7f9dd5
  - DOOR-4645-json-precedence.md 21 · 54d7f0f3a88e72c5
  - DOOR-4645-r4-sql-cure.md 68 · 910146f8d14300bd
  - DOOR-4645-record-field.md 34 · ba02d530aad0446f
  - DOOR-4645-second-case.md 29 · 8ce4af2157a09cd4
  - DOOR-4645-sql-syntax-cure.md 21 · 768bd34ea3492475
  - DOOR-4651-CB-BF1.md 44 · 0e269c02fe5b20cc
  - DOOR-4651-W1-supplement.md 17 · 66fdb4af6f6c8252
  - DOOR-4651-final-cases.md 49 · f62d5e4610ebfa8a
  - DOOR-4651-first-witness.md 47 · 025fd6905973d724
  - DOOR-4651-frozen-producer.md 55 · 5b007fe1d54a800c
  - DOOR-4651-later-witness.md 55 · 54ea040dfb1391d6
  - DOOR-4651-r4-producer-cure.md 33 · 3f584fd6925a0d89
  - DOOR-4651-remaining-witness.md 59 · a0f4fb0177328ba0
  - DOOR-4651-rw1-cure.md 19 · 51737e32871e320a
  - DOOR-4651-source-edge-witness.md 39 · d3e99ea91bd7fafb
  - PLAN-4651-remaining-witness-before-clarification.md 99 · 21bc742b841a3015
  - PLAN-4651-remaining-witness.md 107 · a45538ebbe9de6e3
- `d/governed-handoff-design-2026-09-30/`
  - DOOR-4645-contract.md 88 · 7e4903d5b3fae6f2
  - DOOR-4645-design.md 87 · 6c6cb7e20bb0f839
  - DOOR-4645-instrument-scope.md 71 · 421fcfdfdc9c0c3f
  - DOOR-4651-R1-supplement.md 43 · e3869175e85b4eb4
  - DOOR-4651-guard-design.md 65 · d078504469e98396
  - DOOR-4651-transition.md 59 · 6a225d63e707f5df
- `d/governed-handoff-fake-2026-09-30/`
  - BYPASS-4645-cure.md 61 · caad0aa72f523fe9
  - BYPASS-4645.md 75 · 783803bcfb46a1c3
  - DOOR-4651-correction.md 32 · cc85b9596261a4b1
  - DOOR-4651-receipt-witness.md 48 · 750251d50eedc353
  - DOOR-4651.md 57 · 9b43858fd9f661c2
- `d/governed-human-act-census-2026-09-30/DOOR-4674.md` 267 · 848bc9918f9fa09d
- `d/governed-instruments-2026-09-30/DOOR-4665.md` 216 · 54b8c779b3f26121
- `d/governed-reader-scan-2026-09-30/DOOR-4671.md` 197 · f76858fc0739796f
- `d/governed-refusal-names-2026-09-30/DOOR-4654.md` 220 · 5658b073ab7c6902
- `d/governed-replay-format-2026-09-30/DOOR-4661.md` 229 · 731189209575d3e9
- `d/governed-tenant-census-2026-09-30/DOOR-4658.md` 280 · 8dc97ecaf3041f62
- `d/r16-part8-2026-09-30/BYPASS-4725.md` 233 · 82f76dbf57c7f20d
- `d/sms-distress-2026-09-30/`
  - DOOR-4695.md 331 · 8a2a83274d07e932
  - PLAN-DOOR-4687-recheck.md 104 · 25f3d0af76f7a40d
  - PLAN-DOOR-4687.md 196 · 5707b3bbf5dfe49b
- `d/stranger-binding-2026-09-30/BYPASS-4704.md` 126 · c3c06d274cd1e073

**Maker accounts (44 files)**
- `m/governed-0127-amendment-2-2026-09-30/MAKER-4706.md` 254 · 46c9b4185f4a5689
- `m/governed-0127-amendments-2026-09-30/MAKER-4664.md` 256 · e43e9ba4fa6c6527
- `m/governed-E27-cure-2026-09-30/`
  - MAKER-4717-r2-words.md 94 · 848b6dcef94fadb9
  - MAKER-4717.md 212 · 4975ea37791f1b77
- `m/governed-cancel-mirror-2026-09-30/MAKER-4653.md` 271 · 923a01eefb7f1aad
- `m/governed-canon-lag-2026-09-30/MAKER-4673.md` 238 · 65f35daf8b34d77a
- `m/governed-console-lexicon-2026-09-30/MAKER-4666.md` 202 · 12ee4c1636807a7d
- `m/governed-cut-c-paths-2026-09-30/MAKER-4686.md` 214 · 0a103ce7de59e19e
- `m/governed-cut-c-performer-2026-09-30/`
  - MAKER-4677.md 267 · 637b7b8e0af8b3ae
  - MAKER-4680-cure.md 192 · 4b2b21a27c9cdee7
  - REGISTER-ENTRY-prepared.md 17 · 4e48c5f67cf60e4a
- `m/governed-cut-c-witness-words-2026-09-30/`
  - MAKER-4694-2.md 89 · 253abe146ca8ca21
  - MAKER-4694.md 131 · c11a97a5077a586c
- `m/governed-cut-c-witnesses-2026-09-30/`
  - MAKER-4663.md 256 · 14f74ed1672c5f45
  - MAKER-4676-cure.md 191 · 9fb2c738e94863ef
- `m/governed-handoff-census-2026-09-30/MAKER-4651.md` 39 · 113614d4e565aec2
- `m/governed-handoff-cut-b-2026-09-30/`
  - MAKER-4650-final-cases-r1.md 38 · 3fcb8ab4ff09bf67
  - MAKER-4650-r1-HANDOFF.md 94 · 1f2eb2a99f016a43
  - MAKER-4650-r2-GUARD-DESIGN.md 116 · ae8a38bf68566bcd
  - MAKER-4650-r2-TRANSITION-CORRECTION.md 161 · 2fdab1e0f5820dff
  - MAKER-4650-r3-EXPORT_FORMAT-candidate.md 586 · c8affda1884036b8
  - MAKER-4650-r3-HANDOFF.md 35 · dcd9a929d7210be7
  - MAKER-4650-r3-INVARIANTS-AND-REMAINING.md 36 · 61f7fb6f0b870a3e
  - MAKER-4650-r3-STATIC-ATTEMPTS.md 16 · a9a0bf99603fe612
  - MAKER-4650-r3-WORK-STATUS.md 1 · 40765cdfcd490f79
  - MAKER-4650-r4-HANDOFF.md 79 · e3d81dced45d8b0c
  - MAKER-4650-remaining-witnesses-r1.md 70 · 2e5dbcd5c3c6d621
  - MAKER-4650-sql-alias-r1.md 25 · e7ca42e5861a9d94
  - MAKER-4650-witnesses-r2-COVERAGE-AND-SCHEDULES.md 63 · 152e26da7a91217a
  - MAKER-4650-witnesses-r2-HANDOFF.md 68 · 621d1a4b64de0c58
  - MAKER-4650-witnesses-r2-SOURCE-INTERFACES.md 57 · 6da52fda5fefe6ee
  - MAKER-4650-witnesses-r2-producer-walking-FROZEN.md 15 · 3b332bd3d29f1396
  - MAKER-4650-witnesses-r2-producer-walking-corrected-FROZEN.md 7 · 5ef070b632bb70c2
- `m/governed-handoff-design-2026-09-30/MAKER-4650-frontier.md` 112 · b992c316724158c4
- `m/governed-handoff-fake-2026-09-30/MAKER-HAND.md` 31 · e029bafefaf6e54d
- `m/governed-human-act-census-2026-09-30/MAKER-4668.md` 391 · 3cbbc52dd15a0343
- `m/governed-instruments-2026-09-30/MAKER-4662.md` 185 · 6288b962196e6c8e
- `m/governed-reader-scan-2026-09-30/MAKER-4667.md` 197 · 38b9477090550a23
- `m/governed-refusal-names-2026-09-30/MAKER-4652.md` 120 · 42cbedf0dd459364
- `m/governed-replay-format-2026-09-30/MAKER-4660.md` 210 · 17b3bcbe78d215e7
- `m/governed-tenant-census-2026-09-30/MAKER-4657.md` 222 · 6d1c113917f1710c
- `m/sms-distress-2026-09-30/`
  - MAKER-4691-2.md 81 · 681437ee98d6a072
  - MAKER-4691-3.md 66 · b5db8e883f9f687e
  - MAKER-4691.md 225 · aba1b9296391007d
- `m/stranger-binding-2026-09-30/REGISTER-ENTRY-prepared.md` 18 · 76d25df780fb249d

**The oracle and web run (11 files)**
- `m/r16-part8-2026-09-30/oracle-5d5a58eb/`
  - capture.txt 25 · 6e78b19369653d7a
  - completed.txt 1 · cf328a7379b493ec
  - head-after.txt 1 · 8f09f474032a05f4
  - head-before.txt 1 · 8f09f474032a05f4
  - python.txt 1 · 25c3049ed7f825e0
  - run.sh 9 · a2fd29f2dd2d6461
  - started.txt 1 · 019ed263a90a1c70
  - status-after.txt 0 · e3b0c44298fc1c14
  - status-before.txt 0 · e3b0c44298fc1c14
- `m/r16-part8-2026-09-30/web/`
  - build-last-lines.txt 17 · 3dd6f17426f23ef0
  - vitest-summary.txt 31 · c3b7d74f0b0edc8a

**Under `exchange/` and `session/` (3 files)**
- `exchange/CHECKER_CHANGES.md` +150 −0 · 458 lines · c632573e71529595
- `exchange/GOVERNED_HANDOFF_CONTRACT_4650.md` +223 −0 · 223 · 5c5fb5fd06e0d695
- `session/HANDOFF_LOG.md` +2 −0 · 1538 · 817c6a99d184f62b

## Revert
- **Before any merge:** close pull request 314 and delete the branch `claude/land-l8-r16-units-35-46-2026-09-30`. That is the orchestrator's act, not mine.
- **After a rebase merge:** `git revert --no-edit fba1b16222028d82775f5ca0db7b975a9ee79918..<main's sha after the merge>`. git reverts a range newest first. Then run `python3 tools/archmap.py > ARCHITECTURE_MAP.md` if the map differs.
  - The register entries' own reverse orders apply: the anchor entries revert only with 0127; #148 reverts with or after #141; #154 and #153 revert after #157, #156 and #155.
  - No revert has been run.

## Closure
- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4715` printed nothing, before and after. I touched no other container.
- **Worktree:** `git status --porcelain --ignored` has 0 lines. The copied `node_modules`, `web/dist` and `tsconfig.tsbuildinfo`, all mine, were removed.
- **W2:** at `5d5a58eb`, 0 porcelain lines, never run from. The 4721 worktree is at `5e1e4c4f` with 0 porcelain lines, and was only read.
- **Scratch:** everything is under `S/4715/`. The main pieces:
  - scripts: `copy_l8.py`, `l8-manifest.py`, `l8-picks.py`, `l8-control.py`, `l8-cardscope.py`, `quotecheck_l8.py`, `pr_body_l8.py`, `l8-scan-doors.py`;
  - messages: `l8-msg-first.txt`, `l8-msg-final.txt`;
  - PR: `l8-pr-body.md`, `l8-pr-title.txt`, `l8-pr-314.json`;
  - logs and records: `check_l8_first.txt`, `check_l8_final.txt`, `unittest_l8.txt`, `copy_l8.log`, `l8-web*`, `l8-register.md`, `l8-files.md`.
- **Walled paths and the vault:** none opened.
- **Clock:** the final records were written by 15:37 IST (`date`).
- **Cost:** the harness figure is not visible to me.
