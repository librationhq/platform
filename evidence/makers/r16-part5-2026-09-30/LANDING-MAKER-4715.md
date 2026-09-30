*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (L5)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 8 of 8 in that transcript.*

# MAKER 4715 — L5 landing report (r16 units 31–32, #79–#84)

## Summary
- **PR:** L5 is pushed and open as https://github.com/librationhq/platform/pull/310, from branch `claude/land-l5-r16-units-31-32-2026-09-30`, head `7cfa8c36c9b576f58dd0ae929e22df08b89251da`, base `main` = `6efd8538fbca90342e08558a0ba822fe4ace3283`.
- **What it carries:** six cherry-picked commits (#79–#84) and one records commit. The records commit holds 6 evidence copies and one log line. There is no register entry.
- **No backup ref was pushed:** both signed shas are stack commits already on `origin/codex/governed-handoff-root-r3`.
- **Ruling 123 does not apply:** the bound-file intersection is `[]`.
- **The held-lane grep has zero hits.** The candidate module's imports are clean of `proof/verify.py`.
- **The PR body and title were built by script** and verified byte-equal before and after `gh pr create`.
- **Checks:** read once at 12:24:11 IST — no check runs were registered yet (empty list; mergeability `UNKNOWN`). I did not merge and did not wait.

## Basis
- **The pins:**
  - `rev-parse origin/main` after fetch gave `6efd8538fbca90342e08558a0ba822fe4ace3283`. I read it again before the push: unchanged.
  - Open PRs: `0`.
  - `main`'s push CI on `6efd8538` (read 12:17:51 IST):
    - `success-condition (the oracle) | completed/success | 2026-09-30T06:47:09Z`
    - shards 1–6 `completed/success`
    - `console witnesses (vitest) | completed/success`
    - `AI code review (advisory) | completed/skipped`
- **C pin:** `f61846499777e6cc954b83f56830fec01a9f26fd`, clean, equal to its remote.
  - The inventory at the pin is byte-equal to my saved copy (cmp=0).
  - `scripts/copy-report.py` at the pin is blob `88cc30ac`.
- **Brief facts, verified — all true:**
  - 6 commits; `3 files changed, 1150 insertions(+), 2 deletions(-)`.
  - `web/` is `b9aab38b`.
  - Both units were made by the root.
  - The CONDITIONAL is at `6f079594` and the re-check SAFE at exactly `fe19e2b5`.
  - The R14 log reads "Exact source fe19e2b5…" and "== RESULT: GREEN ✅ ==".
  - The R14 result reads `exit 0`, finished `2026-09-28T17:27:57.937677+00:00`.
  - Both signed shas are on `origin/codex/governed-handoff-root-r3`.
- **Ruling 123:** `git diff --name-only 88f9603a fe19e2b5` names `['ARCHITECTURE_MAP.md', 'packages/spine/notify/living_candidate.py', 'packages/spine/tests/test_living_candidate.py']`. The intersection with the 15 bound paths is `[]`. `check_source()` passes with 14 files bound.
- **Holds:**
  - `git diff 88f9603a fe19e2b5 | grep -nE 'approved_identity|living_signed|signed_comparison|tenant_head'` exits 1: zero hits.
  - Door 4708's one test-method name is not here; it landed with L4.
  - The candidate module imports only the standard library, `psycopg`, `packages.spine.criteria.expand`, `packages.spine.criteria.people`, `packages.spine.reasons` and `packages.spine.tenancy`. Grepping it for `proof|verify` finds nothing.
  - The witness imports `db_util` (a bound file, imported unchanged) and names no `proof/verify.py`.

## The carry
- **The cherry-pick:** created 12:19:35 IST (branch reflog); `git cherry-pick -x 88f9603a..fe19e2b5` exited 0 at 12:19:36 IST with no conflict; `rev-list --count` = `6`.
  - Patch-ids: `6 EQ`.
  - Last `-x` line per carried commit, all `EQ` to the stack: `f9a76bc2`←`6898cf51`, `adfcbb57`←`aff71b0a`, `347b6c7d`←`747d4ba5`, `f84ba524`←`6f079594`, `b6a64761`←`3bde7fb1`, `db62e721`←`fe19e2b5`.
  - #79 and #80 carry two `-x` lines; #81–#84 carry one.
- **Checks on the carry:** `invariant exit=0`; `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`; `check_source PASS, files bound: 14`.
- **Intermediate trees, by the bytes (disclosed in the message):**
  - #79–#80 carry the witness while the product module is absent; the map reads 158/149 against the tree's 159/150.
  - The map is current from #81 on.
  - The makers' own accounts record the red at #81 (one setup ERROR) and at #83 (3 FAIL, witness-first), cured by #82 and #84.

## The records commit
- **6 copies**, made by `S/4715/copy_l5.py`: each source byte-checked against C's blob, then passed through `copy-report.py`. Every copy reports 0 redactions and 0 transforms, and is byte-equal to its source; none carries a disclosure line. The four unit reports' sha256 equal the digests the doors themselves recorded.
- **Where they go:**
  - `evidence/doors/living-candidate-2026-09-30/`: `DOOR-4651-conditional.md`, `DOOR-4651-recheck.md`
  - `evidence/makers/living-candidate-2026-09-30/`: `MAKER-HAND.md` (the acquisition), `MAKER-HAND-consistency.md`
  - `evidence/doors/r16-part5-2026-09-30/`: `RECORDS-PR74-76-DOOR-4645.md`, `RECORDS-R14-R15-DOOR-4651.md`
- **Hold-close scan of the sources:** only negations ("…vault/founder/external…", "no vault, environment secret, sheet, founder/sealed lane…") and the oracle's waiver citation.
- **Log line** (clock 12:20 IST): `## 2026-09-30 12:20 IST — landing: r16 units 31–32 (#79–#84 of codex/governed-handoff-root-r3); the conditional unit door and its re-check and two records doors under evidence/, with two maker accounts; no register entry; no ledger row moves — cut from main 6efd8538fbca90342e08558a0ba822fe4ace3283`. Byte-prefix check: `log prefix cmp=0`.
- **Every changed file** (numstat, lines, sha256 first 16 hex):
  - `ARCHITECTURE_MAP.md` +10 −2, 1541L, `0d7c04957ef6568a`
  - `packages/spine/notify/living_candidate.py` +518, 518L, `9395fdc8c099a2c2`
  - `packages/spine/tests/test_living_candidate.py` +622, 622L, `eba4554dcfd60417`
  - `session/HANDOFF_LOG.md` +2, 1532L, `5600bbf7086cff84`
  - `evidence/doors/living-candidate-2026-09-30/DOOR-4651-conditional.md` +81, 81L, `3709f987d773032a`
  - `…/DOOR-4651-recheck.md` +56, 56L, `e4c8afad0f263338`
  - `evidence/doors/r16-part5-2026-09-30/RECORDS-PR74-76-DOOR-4645.md` +77, 77L, `dd95cc7a47f72905`
  - `…/RECORDS-R14-R15-DOOR-4651.md` +99, 99L, `b92eeaa9aedaf25c`
  - `evidence/makers/living-candidate-2026-09-30/MAKER-HAND-consistency.md` +26, 26L, `289201713cb1824a`
  - `…/MAKER-HAND.md` +44, 44L, `c2a247759d6bb57f`

## The register entry
None is owed, and none was written.
- The three paths are a product module, its witness module and the derived map. None is a checker, gate, guard, workflow or `tools/` file.
- The re-check door, comparing the whole witness module across the cure: "Nothing was skipped, removed, hollowed or changed to make the correction pass."
- No bypass door is on record for these units.
- `exchange/CHECKER_CHANGES.md` and `exchange/CAPABILITY_LEDGER.md` are untouched.

## Checks (each command, with its result line verbatim)
- **Quote check** (`quotecheck_l5.py`): `quotes=26 found=26 missing=0`.
  - The first run reported `missing=1`: a clause I had attributed to the module, "The only permitted profile is fictional internal engineering." I replaced it with the door's exact words before committing.
  - I also corrected two over-broad sentences before committing: "every commit the carried reports name" became "every product commit the four unit reports name", adding that the records doors' commits are on the records branch (all five checked ancestors of the pin, exit 0).
- **Manifest** (`manifest_l5.py`, slice `[30:32]`, base `88f9603a`):
  - `files=3 identical=2 main=0 multi=0 generated=1 unexplained=0 sum=3`
  - `picks=6 carried=6 unmapped_picks=[]`
  - `per-commit hunk mismatches outside the map: 0 []`
- **Person-data:** `new files 6 with first-line disclosure 0 without 6`; `copies flagged: 0`; `account-name hits: 0`.
- **Trailers:** `total 6 unattended 6 owed-or-pending 4`.
- **Tests:**
  - Command: `SPINE_TEST_WORKER=4715 … test_fictional_register test_pii` gave `Ran 27 tests in 25.469s` and `OK`.
  - Containers matching 4715: `0`.
- **`check_landing`**, first form (commit `8bd0b547`, tree `d342bcf8`): `check_landing first exit=0`, `check_landing: base origin/main  head HEAD  7 commit(s)  10 path(s)`, `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`, `• person-data: ✓ clean over 1535 added line(s) in 10 file(s) …`, `check_landing: ✓ all five checks clean`.
- **Amend:** tree before and after is `d342bcf8788ec47a350c3716bffb70132b4da7cc`; `object message == final: True 13629`.
- **Before the push:** `invariant exit=0`, `archmap … byte-equal`, `origin/main now 6efd8538…`, `check_landing final/prepush exit=0`.
- **Push:** `* [new branch] claude/land-l5-r16-units-31-32-2026-09-30 -> claude/land-l5-r16-units-31-32-2026-09-30`, `push exit=0` (12:23:47–12:23:49 IST). `ls-remote`: `7cfa8c36c9b576f58dd0ae929e22df08b89251da`.
- **Body check before `gh pr create`:**
  - `subject == title: 'land: r16 units 31–32 — the isolated fictional living-audience candidate and its evidence conserved across primitive stages (rulings 89, 122)'`
  - `body bytes 13001; stored message bytes 13629 = subject 145 + 2 + body 13001 + 1 + trailers 480`
  - `trailer paragraph == git interpret-trailers --parse: True; subject + blank + body + blank + trailers == commit object message: True`
- **After creation:** `open before: 0`; created `https://github.com/librationhq/platform/pull/310` at 12:23:57 IST. API: `stored body == built body: True 12961 12961`, `stored title == subject: True`, head `7cfa8c36…`, base `main 6efd8538`, state `open`.
- **Checks, read once** (12:24:11 IST): the check-runs list was empty; `{"mergeStateStatus":"UNKNOWN","mergeable":"UNKNOWN","reviews":[]}`.

## The message and the body
- **Title** = the subject.
- **Body** = the message minus its subject line and the blank line after it, and minus the blank line and trailer paragraph at the end; it ends "…gated on that exit status.\n". No attribution line: the harness's attribution reminder yields to the founder's §4.7 (4) ceremony, per the brief.
- **The complete message** is `S/4715/l5-msg-final.txt` (13,629 bytes, byte-equal to the commit object):

```
land: r16 units 31–32 — the isolated fictional living-audience candidate and its evidence conserved across primitive stages (rulings 89, 122)

L5 of the product candidate (ruling 122: the candidate lands on green under ruling 89, in dependency order; investigator 4705's landing plan as door 4708's cures amended it, PR-149 and PR-154). Commits #79 to #84 of codex/governed-handoff-root-r3 (#n counted over git rev-list --reverse ac26388c..fe19e2b5, 84 commits) are cherry-picked with -x onto main at 6efd8538: 6 commits, no conflict; each carried commit's last `cherry picked from commit` line names its stack sha; in #79 and #80 the line before it names the maker's first local commit, which no carried report names and this landing does not push; #81–#84 were made on the stack itself and carry only that line; the stack commits 6898cf51 to fe19e2b5 are on origin/codex/governed-handoff-root-r3, and the carried copies are on this landing branch only; each carried commit's `git patch-id --stable` equals its stack commit's. The landed product tree is the cut fe19e2b5's exactly outside exchange/, evidence/ and session/HANDOFF_LOG.md (git diff --quiet fe19e2b5 HEAD with those three excluded: exit 0). 3 product paths (git diff --name-only origin/main..HEAD before this commit: the new product module packages/spine/notify/living_candidate.py, its new witness module packages/spine/tests/test_living_candidate.py, and the derived map; 2 added, 1 modified; +1150 −2 by numstat); no sealed path, no walled path; tools/archmap.py --check exit 0 at this landing's head; tools/stranger.py's check_source() PASS, 14 files bound. Ruling 123 does not apply: git diff --name-only 88f9603a fe19e2b5 (L4's cut to this one) names 3 paths, none of them one of the fourteen files tools/stranger_sources.json binds, nor that file. The held lanes: the carried diff names none of approved_identity, living_signed, signed_comparison or tenant_head, in any path or line (the one test method name door 4708's item 4 found landed with L4, not here); the new module imports only the standard library, psycopg, packages.spine.criteria.expand, packages.spine.criteria.people, packages.spine.reasons and packages.spine.tenancy, and neither it nor its witness names proof/verify.py.

Both units were made by the Codex root, and each maker account says so of itself: "Maker account only; independent source/runtime review remains owed." (the acquisition) and "Independent recheck remains owed." (the stage conservation); both are headed as the "root maker account". The one reviewer of both, door 4651, says of itself on the first: "I authored the earlier design review, not product or witness source.", and on the re-check: "No implementation or witness source was authored by this checker."

The two units of exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json (units 31 and 32; the records branch claude/checkpoint-continuation-20260923, read at f6184649), each review in its report's own words. fictional-candidate-acquisition-pr70-73, #79–#82 (6898cf51, aff71b0a, 747d4ba5 and 6f079594, the four exact commits the door names): door 4651, "CONDITIONAL against the reviewed C3 inconsistent-primitive-output refusal contract.", "The finite ordinary reader path passed all20 source witnesses, and no stock-primitive or production failure is demonstrated. Three independent deliberate primitive-result corruptions remain accepted despite locally checkable contradictions/lost evidence.", its condition "narrow inter-stage conservation/aggregate consistency, not a demand for a second criteria engine or protection against arbitrary privileged Python code."; and its limit, in the door's words: "The new module's only permitted profile is fictional internal engineering. It expressly says production purpose/access-audit custody is unresolved and lack of product wiring is not authorization." candidate-stage-consistency-pr74, #83–#84 (3bde7fb1 and fe19e2b5, the cut): door 4651's re-check, "SAFE within the existing fictional engineering acquisition profile. The three bounded C3 conditions are closed on exact `fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56`, tree `3ba028e1e47e7ee9a82049ae30d3f0d9cbe86cee`.", "This is a cure recheck, not a production/audit grant or unlimited malformed-output guarantee. The original CONDITIONAL review and all failures remain unchanged.", "The three formerly failing probes now receive computation-unavailable; their assertions were not edited.", "No complete history/generation, baseline adapter, accepted revision, B2/B5, purpose/access-audit mechanism or real-use readiness follows." Each unit has one reviewer that built none of it, door 4651, the same for both; no composition door and no bypass door is on record for these units.

Intermediate trees, by the makers' own accounts and by their bytes (no oracle was recorded at them): #79 and #80 add the witness module while the product module it imports is absent (the product arrives at #81), and the map's direct-file counts are behind the tree's there (158/149 against 159/150), current from #81; at #81 the acquisition maker records "First acquisition attempt at747d4ba5:20methods16.328s,19PASS/one setupERROR before the reader.", cured by #82; #83 commits three witnesses before their cure, the consistency maker recording "Root independently reproduced3FAIL in3newmethods15.334s", cured by #84. The merge by --rebase puts these trees on main as commits (door 4708's A2); the cut's oracle is GREEN, below.

Evidence, 6 new files, copied from the records branch at f6184649 through copy-report.py (the same blob, 88cc30ac, as exchange/session-prepared-2026-09-25/scripts/copy-report.py there), each source first checked byte-equal to that branch's blob: evidence/doors/living-candidate-2026-09-30/ DOOR-4651-conditional.md and DOOR-4651-recheck.md; evidence/makers/living-candidate-2026-09-30/ MAKER-HAND.md (the acquisition) and MAKER-HAND-consistency.md; and two records doors, evidence/doors/r16-part5-2026-09-30/ RECORDS-PR74-76-DOOR-4645.md and RECORDS-R14-R15-DOOR-4651.md. copy-report.py redacted nothing in them; all 6 are byte-equal to their sources, and none carries a first-line disclosure or a `<64 hex digits>  <path>` line, so none is transformed. The four unit reports' sha256 equal the digests the reviewing doors themselves recorded for them (the acquisition maker account c2a247759d6b…, the CONDITIONAL 3709f987d773…, the consistency maker account 289201713cb1…, the re-check e4c8afad0f26…). The repository's person-data guard over every line of the 6 copies and of the appended text: 0 flagged. The two records doors review records, not these product bytes, each saying so: records door 4645, "SAFE for preservation and factual qualification of this exact local checkpoint delta only.", over the records range whose copies include the CONDITIONAL, the consistency maker account and the re-check, "This is T0 report-only, no cliff act, and not a formal records landing, source implementation signature, new oracle verdict, admission or authorization to resume PR76."; records door 4651, "SAFE for the bounded transport and continuity-checkpoint cut reviewed here.", whose table checks this cut's recorded oracle (exact source fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56, child exit 0) against its originals, "this is records fidelity only, not another feature signature or new authority", and which says of itself "I did not author these checkpoint commits. I did author one transported PR77 Ledger feature review."

The cut's recorded oracle: exchange/session-prepared-2026-09-25/reviewed-local-integration-r14-oracle.log reads "Exact source fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56" and "== RESULT: GREEN ✅ ==", with judgment-invariants and exit-drill WAIVED as on every run, and reviewed-local-integration-r14-invocation-result.json reads source fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56, exit 0, finished 2026-09-28T17:27:57.937677+00:00; it is the integrating Codex hand's record, and records door 4651 checked it against its originals as above. L5 changes no path under web/: the web/ tree is b9aab38b at the cut fe19e2b5, at main's 6efd8538 and at this landing's head. Vitest's evidence for that tree: "console witnesses (vitest)" read completed/success on main's push CI at 6efd8538 (read by the raw API at 12:17 IST); this pull request's CI runs it again.

No register entry. The three paths are a product module, its witness module and the derived map; none is a checker, gate, guard, workflow or tools/ file, and the re-check door, comparing the whole witness module across the cure: "Nothing was skipped, removed, hollowed or changed to make the correction pass." No ledger row moves: exchange/CAPABILITY_LEDGER.md and exchange/CHECKER_CHANGES.md are untouched. session/HANDOFF_LOG.md gains one entry line after a blank line.

The backup refs: none pushed. The two signed shas, 6f079594 (the CONDITIONAL's head) and fe19e2b5 (the re-check's), and every product commit the four unit reports name, are stack commits on origin/codex/governed-handoff-root-r3, and the records commits the two records doors name are on the records branch at f6184649; this cut's branch was created from main at 12:19:35 IST and carried at 12:19:36 IST (the branch's reflog).

The carried commits keep their makers' trailers — each `Landing-Basis` there is the maker's own dated declaration at the time it was made (6 of 6 say `unattended`; 4 of 6 say an independent review or recheck is owed, and #79 and #80 say witness-first scope, counted with git interpret-trailers --parse), and each carried commit's `-x` lines name the maker's original where there is one and the candidate's sha; this landing's own basis and review are on this records commit. Merged by --rebase, as L1 to L4 were (L4's fifteen commits stand one by one on main from f42d6527 to 6efd8538), where exchange/THE_HANDOFF.md §4.6 and scripts/land.sh say --squash (PR-149 (5)), so that each carried commit keeps its own trailers and -x lines; the landed shas are assigned by the rebase merge. Two statements depend on how the merge is made, and both are disclosed: "Merged by --rebase" holds only if the live turn merges with --rebase (a --squash would fold away the -x lines, and the intermediate trees above with them); and §4.6 (3)'s letter reads a libration-door COMMENT as a refusal, while this landing's merge conditions (PR-157 (4), in exchange/PRESUMED_RULINGS.md on the records branch at 4f71ecb5) rest on ruling 89, in which the CI door is advisory, and on ruling 28 (rule 28 of exchange/STANDING_AUTHORITY.md, lines 69–71 at main, line-wrapped there), under which "A checker that **cannot** judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed." — that divergence is disclosed here as the --squash one is.

packages/spine/notify/living_candidate.py is touched by two picks in two units (747d4ba5, fe19e2b5), and packages/spine/tests/test_living_candidate.py by four picks in two units (6898cf51, aff71b0a, 6f079594, 3bde7fb1); the blob compared below is the last pick's, and every picked commit's hunk lines are byte-identical to its carried commit's (0 mismatches outside the map, compared per picked commit at the cut).

The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for 2 of 2 compared files between the picked commits and this landing's head; 0 file(s) differ only by main's own movement in the file since the maker's base, and 0 file(s) only because several picked commits from separate branches touch the same file, the picked hunk lines (the + and − lines of git diff <commit>^ <commit> -- <path>) byte-identical to each maker's, compared per picked commit at the cut; 1 generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check.
- `ARCHITECTURE_MAP.md` — a generated file: the blob at the maker commit `747d4ba5` is not compared; it is regenerated at the landing head and checked byte-equal by tools/archmap.py --check
- `packages/spine/notify/living_candidate.py` — blob `27af47d41d73` at the maker commit `fe19e2b5` (the last of the picked commits touching it), `27af47d41d73` at the landing head (identical)
- `packages/spine/tests/test_living_candidate.py` — blob `2f63593207f7` at the maker commit `3bde7fb1` (the last of the picked commits touching it), `2f63593207f7` at the landing head (identical)

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over the records commit as first made, whose tree is d342bcf8788ec47a350c3716bffb70132b4da7cc, this commit's own tree (7 commits, 10 paths; 0 digest claims added, 0 checkable; person-data clean over 1535 added lines in 10 files); it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.

Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

## What I did not do, and where I departed
1. **I carried both records doors,** though neither reviews the product bytes. Each says so in its own words, quoted in the message:
   - records door 4651 is the only independent read of this cut's recorded R14 oracle, against its originals ("records fidelity only");
   - records door 4645 verified the preservation of copies of this landing's three reports.

   The brief said "carry whichever reviews these bytes". I read that as including the records this landing rests on. If you read it strictly, both can be dropped by the next records part; nothing else depends on them. I carried the final `records-r14-r15-DOOR-4651.md` only: its own text says it keeps the earlier `.before-pair-clarification.md` bytes as an exact prefix.
2. **I did not push the maker's first local commits** `4379743d` and `3d067a46` (on local `codex/living-candidate-acquisition-root` only). The carried #79 and #80 `-x` lines name them, but no carried report does, and the brief says to push nothing new unless a report names an off-stack sha. The message says they are not pushed, without naming them. This differs from L4, where I pushed the approved-reassess first cut because door 4645 named it. Your call.
3. **No attribution line in the PR body,** per the ceremony.
4. **Slips, disclosed:**
   - One read-only hashing command began with a pointless `cd …; ` — a `cd` in a command chain, the errors-ledger item, again.
   - The draft message had one misattributed quote and two over-broad sentences, all caught by my own check and corrected before the first commit (listed under Checks).
5. **Never-list:** no merge, wait, poll, force-push or push to main. No sealed file touched; W2 and C not edited; no agents spawned.
6. **The L5 worktree is left in place,** clean at `7cfa8c36`: `~/Work/.libration-platform-worktrees/land-l5-2026-09-30`.

## Could not verify
- **One reviewer for both units:** door 4651. There is no composition door for R14, and no bypass door.
- **The makers' accounts and the bytes show red intermediate trees:** #79–#80 (product absent, stale map), #81 (setup error) and #83 (3 red witnesses). No oracle was recorded at them, and they go to `main` under a rebase merge. They are disclosed, not cured.
- **CI and the door's verdict:** not yet registered when read.

## Closure
- **Revert:**
  - Before merge: close #310 unmerged.
  - After a rebase merge: `git revert` the seven landed commits newest first (the records commit, then #84 … #79); reverting all of them restores the map.
- **Branch sha pushed:** `7cfa8c36c9b576f58dd0ae929e22df08b89251da` (tip built on: `6efd8538fbca90342e08558a0ba822fe4ace3283`).
- **Container:** none was created; the count matching 4715 is `0`. No background work remains.
- **Scratch:** everything is under `S/4715/`: `l5src/`, `C_PIN_L5`, `copy_l5.py`/`.log`, `manifest_l5.py`/`.txt`, `quotecheck_l5.py`, `l5-msg-head.txt`, `l5-msg-first.txt`, `l5-msg-final.txt`, `l5-trailers.txt`, `check_l5_first.txt`, `check_l5_final.txt`, `unittest_l5.txt`, `l5-cp.log`, `pr_body_l5.py`, `l5-pr-body.md`, `l5-pr-title.txt`.
