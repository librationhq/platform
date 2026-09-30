*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (L7)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 11 of 11 in that transcript.*

# MAKER 4715 — L7 landing report (r16 unit 34, #87–#88)

## Summary
- **PR:** L7 is pushed and open as https://github.com/librationhq/platform/pull/313, from branch `claude/land-l7-r16-unit-34-2026-09-30`, head `d5a066934739a7519a02920b41e64e980b1a19af`, base `main` = `76453f0d3d3800f9ebb782682e5162c4a59039e6`.
- **What it carries:** two cherry-picked commits (#87 `4523d409`, #88 `76ba356a`, the cut) and one records commit. The records commit holds 10 evidence copies, a register note (no entry) and one log line.
- **The invariant** holds against the cut outside `exchange/`, `evidence/`, the log and exactly the mark's two web files. It is measured, not assumed; see The carry.
- **Ruling 123 does not apply:** the bound-file intersection is `[]`.
- **Ruling 147 does not reach L7,** shown from the bytes.
- **The instrument question:** a behaviour witness by its bytes, so a note, not an entry.
- **The PR body and title were built by script** and verified byte-equal before and after `gh pr create`.
- **Checks:** read once at 14:17:34 IST; all were in progress or queued. I did not merge and did not wait.

## Basis
- **The pins:**
  - `origin/main` = `76453f0d…` after fetch, and again before the push.
  - Open PRs: `0`.
  - `main`'s push CI (read 14:11:21 IST): `success-condition (the oracle) | completed/success | 2026-09-30T08:40:18Z`; shards 1–6 success; `console witnesses (vitest) | completed/success`.
- **C pin:** `60b3d4fc921cf011de45e66747ef72e206c13576`, clean, equal to its remote. Inventory cmp=0; `copy-report.py` is blob `88cc30ac`.
- **Brief facts, verified:**
  - `git diff --stat 173274fc 76ba356a`: `3 files changed, 308 insertions(+), 4 deletions(-)`.
  - The cut's web tree is `2515eb0d`; no `web/` or `design/` path changes (count 0).
  - The R16 log reads "Exact source 76ba356a…" and "== RESULT: GREEN ✅ =="; the result reads `exit 0`, finished `2026-09-28T21:29:52.056858+00:00`.
  - Held-lane grep: `0`.
- **One fact in the brief is wrong.** It quotes `deflection-channel-BYPASS-DOOR-4651.md` as "SAFE final signature and no new source-cure request on this evidence".
  - The report actually reads "INCOMPLETE — final bypass signature withheld." and "I make no SAFE final signature and no new source-cure request on this evidence."
  - 4651's SAFE is in the C1-r2 supplement: "SAFE within the bounded independent product/instrument bypass scope at exact76ba356a."
  - The message states each of the four reports correctly.
- **Ruling 123:** `git diff --name-only 173274fc 76ba356a` names `ARCHITECTURE_MAP.md`, `packages/spine/api/app.py`, `packages/spine/tests/test_deflection_channel.py`. The intersection with the 15 bound paths is `[]`. `check_source()` passes with 14 files bound.

## The carry
- **The cherry-pick:** created 14:13:53 IST; `cherry-pick -x 173274fc..76ba356a` exited 0 at 14:13:54 IST with no conflict; `rev-list --count` = `2`.
  - Patch-ids: `2 EQ`.
  - Carried `7cb0113e`←`4523d409` and `81af246a`←`76ba356a`, one `-x` line each.
- **The invariant, measured:**
  - Plain `git diff --quiet 76ba356a HEAD` (excluding exchange/, evidence/, the log) gives `exit=1`.
  - `git diff --stat 76ba356a HEAD -- web/` gives exactly `web/src/console/Ledger.test.tsx | 17 +++…` and `web/src/console/Ledger.tsx | 9 +++…`, `2 files changed, 26 insertions(+)`: the mark's bytes.
  - With those two files also excluded: `exit=0`.
  - `git diff --quiet 274d9f34 HEAD -- web/`: `exit=0` (this landing's web/ is the mark tip's).
  - `HEAD:web` = `089811ec`; `76ba356a:web` = `2515eb0d`.
  - The message gives the reason: the mark landed with L6 from a branch off `173274fc`, not on this cut's line.
- **No double carry** (door 4716's A3): carried patch-ids `f0135c8cc449` and `fbba200bc635`; the mark's are `93b18b40fe94` and `ee83463bb2cd` (same as candidate `8e736a1b`/`5d5a58eb`).
- **Other checks:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`; `check_source PASS, files bound: 14`.
- **Ruling 147, from the bytes:**
  - No path under `web/` or `design/` changes.
  - The changed route's one caller, `web/src/ReportPage.tsx`'s `Deflection`, does `void fetch(`/api/reports/${reportId}/deflection-rendered`, {` and ignores the answer, so the new 409 sentence renders on no screen.
- **The SQL change:**
  - The edited SELECT keeps "WHERE r.tenant_id = %s AND r.report_id = %s " (read from `76ba356a:packages/spine/api/app.py`).
  - `test_tenancy_guard` and `test_suite_integrity` run inside the R16 oracle's spine-statespec gate, which passed at the cut.
  - I ran neither myself (see departures).

## The records commit
- **10 copies**, made by `S/4715/copy_l7.py`: each source byte-checked against C's blob, then passed through `copy-report.py`. All report 0 redactions and 0 transforms, and are byte-equal to their sources.
- **Where they go:**
  - `evidence/makers/deflection-channel-2026-09-30/`: `MAKER-HAND.md` (sha256 `82223035…`, the digest doors 4645 and 4651 record), `MAKER-HAND-final-validation.md`, `INSTRUMENT-DISPOSITION-PROPOSAL.md`.
  - `evidence/doors/deflection-channel-2026-09-30/`: `DOOR-4645.md` (ordinary, `91fa2710…`, the digest the maker's final validation records), `DESIGN-DOOR-4645.md` (`90745443…`, the digest the ordinary door records for it), `BYPASS-4651.md`, `BYPASS-4651-c1-source-supplement.md`, `BYPASS-4651-c1-r2-supplement.md`, `BYPASS-4651-source-phase.md`.
  - `evidence/makers/r16-part7-2026-09-30/R16-INTEGRATION-ROOT.md`: the root's own record of the R16 oracle at the exact cut. It is carried as a maker record, not a door, in the precedent of L1's `R7-INTEGRATION-MESSAGE.md`.
- **Hold-close scan of the sources:** only negations ("…sealed/vault/founder…holds remain", "No forbidden vault, secrets, sealed/founder lane…") and the oracle's waiver citation.
- **Register note** (appended after the L3 note; byte-prefix `register prefix cmp=0`; its 5 quotes checked, `quotes=5 found=5 missing=0`), verbatim:

*Note, 2026-09-30 (L7): the web-deflection callback unit (#87–#88; ordinary door 4645: "SAFE within the exact bounded ordinary implementation/copy/adequacy scope at `76ba356a48290a665aaa9a988f574b219e00e9ba`, tree `d33a53ad962cb03299bde25bab90d390abecf195`.") changes `packages/spine/api/app.py` (+10 −3) and adds the witness module `packages/spine/tests/test_deflection_channel.py` (12 `def test_`), and is NOT entered as a checker change. By its bytes the module is a behaviour witness of `app.py`'s render callback: it drives the real web and SMS intake routes and the callback over HTTP against its own `db_util` fixture and reads the committed rows; it parses, scans or counts no other code, and no gate, guard or census reads it except as one more `test*.py` module the `spine-statespec` shards sweep. That is the class the note after entry 16 left unentered (the delivery-receipt witness). The design door named it an instrument in the testing doctrine's sense ("The new test is an instrument."), and the maker's proposal calls itself "a proposed append for a later authorized CHECKER_CHANGES landing, not an entry in that register, E* admission, SIGNAL/S2 classification, capability/status promotion or permission to retry rejected walked-reach metadata."; this landing carries the proposal as evidence (`evidence/makers/deflection-channel-2026-09-30/INSTRUMENT-DISPOSITION-PROPOSAL.md`) and does not enact it. What the proposal names as owed is carried beside it: the ordinary door above; the distinct bypass door 4651, whose signature is its supplement, "SAFE within the bounded independent product/instrument bypass scope at exact76ba356a." (`evidence/doors/deflection-channel-2026-09-30/BYPASS-4651-c1-r2-supplement.md`); and the proposal's revert path, "an ordinary reviewed additive revert of the landed product commit, then witness/map commit newest first". If the landing door reads the module as an instrument under ruling 64, it says so, and the entry is written from the proposal.*

- **Log line** (clock 14:15 IST): `## 2026-09-30 14:15 IST — landing: r16 unit 34 (#87–#88 of codex/governed-handoff-root-r3); the ordinary and design doors, four bypass reports and the maker accounts, the instrument proposal and the R16 integration record under evidence/; a register note, no entry; no ledger row moves — cut from main 76453f0d3d3800f9ebb782682e5162c4a59039e6`. Byte-prefix check: `log prefix cmp=0`.
- **Every changed file** (numstat, lines, sha256 first 16 hex):
  - `ARCHITECTURE_MAP.md` +2 −1, 1542L, `5bc0214c20cb0f58`
  - `packages/spine/api/app.py` +10 −3, 1604L, `8eea063618e7bf36` (the doors' digest)
  - `packages/spine/tests/test_deflection_channel.py` +296, 296L, `94123a721ea22162` (the doors' digest)
  - `exchange/CHECKER_CHANGES.md` +2, 308L, `521c05719eac2f00`
  - `session/HANDOFF_LOG.md` +2, 1536L, `9f38e5b2602bea6e`
  - The evidence copies:
    - `…/BYPASS-4651-c1-r2-supplement.md` 62L `2a334e6d3513a6b0`
    - `…/BYPASS-4651-c1-source-supplement.md` 43L `6213a711d1d5898d`
    - `…/BYPASS-4651-source-phase.md` 42L `754aadb0195940ca`
    - `…/BYPASS-4651.md` 79L `69a15fd1f9812762`
    - `…/DESIGN-DOOR-4645.md` 92L `907454434a40cfb3`
    - `…/DOOR-4645.md` 94L `91fa2710259e8f3e`
    - `…/INSTRUMENT-DISPOSITION-PROPOSAL.md` 13L `fd445049950b4e90`
    - `…/MAKER-HAND-final-validation.md` 9L `ae1ef81f620bbd65`
    - `…/MAKER-HAND.md` 40L `82223035d774f80e`
    - `…/R16-INTEGRATION-ROOT.md` 13L `241925d44758ec44`

## The instrument decision (ruling 64)
- **Behaviour witness, not an instrument in the register's sense:**
  - `test_deflection_channel.py` imports `db_util`, `psycopg`, `TestClient` and the app.
  - Its 12 `def test_` drive HTTP routes and read committed rows.
  - It has no `ast`, file-walk or source-reading calls: my grep for `ast.|os.walk|glob|read_text|open(|inspect.` over the module printed nothing.
- **Precedent:** the note after entry 16 (L3's delivery-receipt witness) left the same class unentered.
- **Disclosed tension:** the design door says "The new test is an instrument.", and the proposal names the register entry as owed. The note carries everything the proposal lists (ordinary door, distinct bypass SAFE, revert path) and invites the landing door to say otherwise. If you or door 4716 read it as an instrument, the entry can be written from the proposal in the next records part.

## Checks (each command, with its result line verbatim)
- **Quote check** (message; corpus adds `ReportPage.tsx` and `app.py` at the cut): `quotes=28 found=28 missing=0`.
- **Manifest** (`manifest_l7.py`, slice `[33:34]`):
  - `files=3 identical=2 main=0 multi=0 generated=1 unexplained=0 sum=3`
  - `picks=2 carried=2 unmapped_picks=[]`
  - `per-commit hunk mismatches outside the map: 0 []`
- **Person-data:** `new files 10 with first-line Landed-copy disclosure 0 without 10`; `copies flagged: 0`; `account-name hits: 0`.
- **Tests:**
  - Command: `SPINE_TEST_WORKER=4715 … test_fictional_register test_pii` gave `Ran 27 tests in 30.122s` and `OK`.
  - Containers matching 4715: `0`.
- **`check_landing`**, first form (commit `9df134ba`, tree `c9f878b8`): `check_landing first exit=0`, `check_landing: base origin/main  head HEAD  3 commit(s)  15 path(s)`, `• trailers: ✓ 3 commit(s), parsed by git interpret-trailers --parse`, `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`, `• person-data: ✓ clean over 799 added line(s) in 15 file(s) …`, `check_landing: ✓ all five checks clean`.
- **Amend:** tree before and after is `c9f878b8015ab92c5c6c4998578797677cc99321`; `object message == final: True 13220`.
- **Before the push:** `invariant (mark excluded) exit=0`, `archmap … byte-equal`, `origin/main now 76453f0d…`, `open PRs 0`, `check_landing final/prepush exit=0`.
- **Push:** `* [new branch] claude/land-l7-r16-unit-34-2026-09-30 -> claude/land-l7-r16-unit-34-2026-09-30`, `push exit=0` (14:17:04–14:17:07 IST). `ls-remote`: `d5a066934739a7519a02920b41e64e980b1a19af`.
- **Body check before `gh pr create`:**
  - `subject == title: 'land: r16 unit 34 — the web-deflection callback constrained to a compatible report source (rulings 89, 122)'`
  - `body bytes 12628; stored message bytes 13220 = subject 109 + 2 + body 12628 + 1 + trailers 480`
  - `trailer paragraph == git interpret-trailers --parse: True; subject + blank + body + blank + trailers == commit object message: True`
- **After creation:** `open before: 0`; created `https://github.com/librationhq/platform/pull/313` at 14:17:17 IST. API: `stored body == built body: True 12580 12580`, `stored title == subject: True`, head `d5a06693…`, base `main 76453f0d`, state `open`.
- **The checks, read once** (14:17:34 IST):
  - shards 2, 3, 4, 6, vitest, deterministic checker, door: `in_progress/null`
  - shards 1 and 5: `queued/null`
  - `{"mergeStateStatus":"BLOCKED","mergeable":"MERGEABLE","reviews":[]}`

## The message and the body
- **Title** = the subject.
- **Body** = the message minus its subject line and the blank line after it, and minus the blank line and trailer paragraph at the end. No attribution line: the harness's attribution reminder yields to the founder's §4.7 (4) ceremony.
- **The complete message** is `S/4715/l7-msg-final.txt` (13,220 bytes, byte-equal to the commit object):

```
land: r16 unit 34 — the web-deflection callback constrained to a compatible report source (rulings 89, 122)

L7 of the product candidate (ruling 122: the candidate lands on green under ruling 89, in dependency order; investigator 4705's landing plan as door 4708's cures amended it, PR-149 and PR-154). Commits #87 and #88 of codex/governed-handoff-root-r3 (#n counted over git rev-list --reverse ac26388c..76ba356a, 88 commits) are cherry-picked with -x onto main at 76453f0d: 2 commits, no conflict; each carried commit's one `cherry picked from commit` line names its stack sha, 4523d409 and 76ba356a, both made on the stack itself and on origin/codex/governed-handoff-root-r3; the carried copies are on this landing branch only; each carried commit's `git patch-id --stable` equals its stack commit's. 3 product paths (git diff --name-only origin/main..HEAD before this commit: packages/spine/api/app.py, the new witness packages/spine/tests/test_deflection_channel.py and the derived map; 1 added, 2 modified; +308 −4 by numstat); no sealed path, no walled path; tools/archmap.py --check exit 0 at this landing's head; tools/stranger.py's check_source() PASS, 14 files bound. Ruling 123 does not apply: git diff --name-only 173274fc 76ba356a (from L6's unit cut, 173274fc, to this one) names these 3 paths, none of them one of the fourteen files tools/stranger_sources.json binds, nor that file. The carried diff names none of approved_identity, living_signed, signed_comparison or tenant_head.

The product invariant, measured: the landed tree equals the cut 76ba356a's outside exchange/, evidence/, session/HANDOFF_LOG.md and two web files (git diff --quiet 76ba356a HEAD with those excluded: exit 0; without the two web exclusions it exits 1). git diff --stat 76ba356a HEAD -- web/ is exactly web/src/console/Ledger.test.tsx +17 and web/src/console/Ledger.tsx +9, the ruling-147 mark, which landed with L6 from maker 4724's branch off 173274fc and is not on this cut's line; this landing's web/ is byte for byte the mark tip 274d9f34's (git diff --quiet 274d9f34 HEAD -- web/: exit 0). L7 changes no web/ path. The mark is not carried twice: the two carried commits' patch-ids (f0135c8cc449…, fbba200bc635…) differ from the mark's (93b18b40fe94…, ee83463bb2cd…), which the candidate also carries as 8e736a1b and 5d5a58eb (door 4716's A3).

The unit, requested-report-channel-compatibility-pr79 (exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json, unit 34; the records branch claude/checkpoint-continuation-20260923, read at 60b3d4fc), each review in its report's own words. The Codex root made it, and its maker account says so of itself: "Root is maker." The product change reads the requested report's stored source in the existing tenant-scoped lock query and refuses a non-web source with a fixed 409. Ordinary door 4645: "Verdict: SAFE within the exact bounded ordinary implementation/copy/adequacy scope at `76ba356a48290a665aaa9a988f574b219e00e9ba`, tree `d33a53ad962cb03299bde25bab90d390abecf195`.", "Root made the product and witnesses; I made neither.", "The tenant/report WHERE, tenant-and-card join, card `FOR UPDATE`, transaction, staging payloads, overlay CAS and response model remain intact.", and of the copy, "The exact new copy is: “This endpoint cannot confirm a web deflection for this report.”"; and its limit: "This is not the distinct instrument-bypass verdict, full-oracle result, E*/register admission, capability promotion, completed AC-4 or permission to retry a held action." Design door 4645, before the implementation: "Verdict: SAFE for the bounded design only." Bypass door 4651 across four reports: the source phase, "Final bypass signature PENDING."; the first account, "INCOMPLETE — final bypass signature withheld.", because its own harness broke the witness's role patch ("This is a defect in my mutant environment, not a frozen product failure"), with "I make no SAFE final signature and no new source-cure request on this evidence."; the source-only correction proposal, "runtime verification and final bypass signature remain pending"; and the signature, the C1-r2 supplement: "SAFE within the bounded independent product/instrument bypass scope at exact76ba356a.", "I am the nonbuilder of the product and committed witness. Root built them; I authored this scratch review harness.", "12 tests PASS in16.474s", and of its six deliberate faults, "Six deliberate faults each reached behavioral assertions". The unit has two reviewers that built none of it, door 4645 and door 4651, each saying so in its own words.

The instrument question (ruling 64): by its bytes test_deflection_channel.py is a behaviour witness of app.py's render callback — it drives the real web and SMS intake routes and the callback over HTTP against its own db_util fixture and reads committed rows, and it parses, scans or counts no other code — so it is not entered in exchange/CHECKER_CHANGES.md; a note after the last entry says why, in the precedent of the note after entry 16. The maker's proposal calls itself "a proposed append for a later authorized CHECKER_CHANGES landing, not an entry in that register, E* admission, SIGNAL/S2 classification, capability/status promotion or permission to retry rejected walked-reach metadata."; this landing carries it as evidence and does not enact it. The design door named the module an instrument in the doctrine's sense ("The new test is an instrument."), and what the proposal names as owed is carried beside it: the ordinary door, the distinct bypass door 4651's SAFE, and the proposal's revert path.

Ruling 147 does not reach L7: no path under web/ or design/ changes, and the one caller of the changed route, web/src/ReportPage.tsx's Deflection component, fires the callback and ignores its answer (`void fetch(`/api/reports/${reportId}/deflection-rendered`, {`), so the new refusal sentence renders on no screen, operator or member.

The edited SQL keeps its own tenant predicate (the SELECT still reads "WHERE r.tenant_id = %s AND r.report_id = %s "); test_tenancy_guard and test_suite_integrity run in the oracle's spine-statespec gate, which passed at the cut (below).

Intermediate tree: #87 commits the witnesses before the product change; the root maker records the predecessor at it: "One committed selector then received200 instead of expected409.", and door 4645 reproduced it: "1 expected FAIL:200 instead of409". No oracle was recorded at #87, and the merge by --rebase puts it on main as a commit (door 4708's A2); #88 is the cut.

Evidence, 10 new files, copied from the records branch at 60b3d4fc through copy-report.py (the same blob, 88cc30ac, as exchange/session-prepared-2026-09-25/scripts/copy-report.py there), each source first checked byte-equal to that branch's blob: evidence/makers/deflection-channel-2026-09-30/ MAKER-HAND.md (whose sha256 82223035d774… is the digest doors 4645 and 4651 record for the whole maker account), MAKER-HAND-final-validation.md and INSTRUMENT-DISPOSITION-PROPOSAL.md; evidence/doors/deflection-channel-2026-09-30/ DOOR-4645.md (the ordinary door, sha256 91fa2710259e…, the digest the maker's final validation records), DESIGN-DOOR-4645.md, BYPASS-4651.md, BYPASS-4651-c1-source-supplement.md, BYPASS-4651-c1-r2-supplement.md and BYPASS-4651-source-phase.md; and evidence/makers/r16-part7-2026-09-30/R16-INTEGRATION-ROOT.md, the integrating root's own record of the oracle at the cut, not a door ("This is fictional engineering integration evidence, not formal instrument/E*/status admission, whole AC4, examination readiness or real-use authorization."). copy-report.py redacted nothing in them; all 10 are byte-equal to their sources, and none carries a first-line disclosure or a `<64 hex digits>  <path>` line, so none is transformed. The repository's person-data guard over every line of the 10 copies and of the appended text: 0 flagged.

The cut's recorded oracle: exchange/session-prepared-2026-09-25/reviewed-local-integration-r16-oracle.log reads "Exact source 76ba356a48290a665aaa9a988f574b219e00e9ba" and "== RESULT: GREEN ✅ ==", with judgment-invariants and exit-drill WAIVED as on every run, and reviewed-local-integration-r16-invocation-result.json reads source 76ba356a48290a665aaa9a988f574b219e00e9ba, exit 0, finished 2026-09-28T21:29:52.056858+00:00; the carried root record reads "Full oracle GREEN on exact 76ba356a48290a665aaa9a988f574b219e00e9ba, tree d33a53ad962cb03299bde25bab90d390abecf195." Outside web/ the oracle's tree is this landing's (the invariant above). The oracle does not run the web tests; the web/ tree this landing carries is main's, 089811ec, unchanged by L7, and its vitest evidence is main's push CI at 76453f0d, "console witnesses (vitest)" read completed/success (by the raw API at 14:11 IST); this pull request's CI runs it again.

No register entry, for the reason above; a note is appended after the last entry of exchange/CHECKER_CHANGES.md, main's bytes a byte-prefix. No ledger row moves: exchange/CAPABILITY_LEDGER.md is untouched. session/HANDOFF_LOG.md gains one entry line after a blank line.

The backup refs: none pushed. 4523d409 and 76ba356a, and every product commit the carried reports name, are on origin/codex/governed-handoff-root-r3; this cut's branch was created from main at 14:13:53 IST and carried at 14:13:54 IST (the branch's reflog).

The carried commits keep their makers' trailers — each `Landing-Basis` there is the maker's own dated declaration at the time it was made (2 of 2 say `unattended under the door` and that independent reviews and landing are owed, counted with git interpret-trailers --parse), and each carried commit's `-x` line names the candidate's sha; this landing's own basis and review are on this records commit. Merged by --rebase, as L1 to L6 were (L6's five commits stand one by one on main from b18c0420 to 76453f0d), where exchange/THE_HANDOFF.md §4.6 and scripts/land.sh say --squash (PR-149 (5)), so that each carried commit keeps its own trailers and -x line; the landed shas are assigned by the rebase merge. Two statements depend on how the merge is made, and both are disclosed: "Merged by --rebase" holds only if the live turn merges with --rebase (a --squash would fold away the -x lines, and the intermediate tree above with them); and §4.6 (3)'s letter reads a libration-door COMMENT as a refusal, while this landing's merge conditions (PR-157 (4), in exchange/PRESUMED_RULINGS.md on the records branch at 4f71ecb5) rest on ruling 89, in which the CI door is advisory, and on ruling 28 (rule 28 of exchange/STANDING_AUTHORITY.md, lines 69–71 at main, line-wrapped there), under which "A checker that **cannot** judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed." — that divergence is disclosed here as the --squash one is.

The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for 2 of 2 compared files between the picked commits and this landing's head; 0 file(s) differ only by main's own movement in the file since the maker's base, and 0 file(s) only because several picked commits from separate branches touch the same file, the picked hunk lines (the + and − lines of git diff <commit>^ <commit> -- <path>) byte-identical to each maker's, compared per picked commit at the cut; 1 generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check.
- `ARCHITECTURE_MAP.md` — a generated file: the blob at the maker commit `4523d409` is not compared; it is regenerated at the landing head and checked byte-equal by tools/archmap.py --check
- `packages/spine/api/app.py` — blob `8cee2801dc26` at the maker commit `76ba356a` (the last of the picked commits touching it), `8cee2801dc26` at the landing head (identical)
- `packages/spine/tests/test_deflection_channel.py` — blob `04066e7f9067` at the maker commit `4523d409` (the last of the picked commits touching it), `04066e7f9067` at the landing head (identical)

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over the records commit as first made, whose tree is c9f878b8015ab92c5c6c4998578797677cc99321, this commit's own tree (3 commits, 15 paths; 0 digest claims added, 0 checkable; person-data clean over 799 added lines in 15 files); it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.

Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

## What I did not do, and where I departed
1. **I did not run `test_tenancy_guard` or `test_suite_integrity` myself,** though #88 edits a SQL statement.
   - The wall's rule binds the change's maker. My brief allows only the two person-data modules, and the tenancy module starts a database.
   - The edited SELECT keeps its tenant predicate. Both modules ran inside the R16 oracle at the cut (spine-statespec pass).
   - The ordinary door says the tenant predicates "remain intact", and the maker's final validation ran the tenancy census class.
   - If you want a fresh run by an independent hand, it is a separate dispatch.
2. **The instrument decision is a note, not an entry,** with the tension disclosed (above). Door 4716 may read it the other way.
3. **The R16 integration record** is carried under `evidence/makers/r16-part7-2026-09-30/`, because it is the root's own record, not a door.
4. **Pushed nothing but the landing branch.**
5. **No attribution line in the PR body,** per the ceremony.
6. **No slips this round.** No `cd`, no zsh-modifier slip, no file outside `S/4715/` and the worktree.
7. **Never-list:** no merge, wait, poll, force-push or push to main. No sealed file touched; W2 and C not edited; no agents spawned.
8. **The L7 worktree is left in place,** clean at `d5a06693`: `~/Work/.libration-platform-worktrees/land-l7-2026-09-30`.

## Could not verify
- **The cut's recorded oracle is the integrating root's record.** No carried door reviewed the R16 run itself; the root record is carried.
- **Whether door 4716 accepts the instrument reading.**
- **Intermediate #87** (witnesses before the product; the predecessor red, reproduced by door 4645) goes to `main` under a rebase merge. Disclosed, not cured.
- **CI and the door's verdict on #313:** in progress when read.

## Closure
- **Revert:**
  - Before merge: close #313 unmerged.
  - After a rebase merge: `git revert` the three landed commits newest first (the records commit, then #88, #87), then `python3 tools/archmap.py --check`. Per the proposal, reverting the product restores the demonstrated defect and needs that disclosed.
- **Branch sha pushed:** `d5a066934739a7519a02920b41e64e980b1a19af` (tip built on: `76453f0d3d3800f9ebb782682e5162c4a59039e6`).
- **Container:** none was created; the count matching 4715 is `0`. No background work remains.
- **Scratch:** everything is under `S/4715/`: `l7src/`, `C_PIN_L7`, `copy_l7.py`/`.log`, `manifest_l7.py`/`.txt`, `quotecheck_l7.py`, `register_note_l7.md`, `l7-reportpage.txt`, `l7-app.txt`, `l7-msg-head.txt`, `l7-msg-first.txt`, `l7-msg-final.txt`, `l7-trailers.txt`, `check_l7_first.txt`, `check_l7_final.txt`, `unittest_l7.txt`, `l7-cp.log`, `pr_body_l7.py`, `l7-pr-body.md`, `l7-pr-title.txt`.
