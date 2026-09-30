*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (L4)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 7 of 7 in that transcript.*

# MAKER 4715 — L4 landing report (r16 units 26–30, #65–#78)

## Summary
- **PR:** L4 is pushed and open as https://github.com/librationhq/platform/pull/309, from branch `claude/land-l4-r16-units-26-30-2026-09-30`, head `a4eb2209121e8e0f9da5af7632ecf0c56de78ab6`, base `main` = `f42d6527bc030108d23eadd544ad674e4a12fb11`.
- **What it carries:** fourteen cherry-picked commits (#65–#78, the two R11 map refreshes #72 and #75 included) and one records commit. The records commit holds 11 evidence copies and one log line. There is no register entry.
- **Ruling 123 does not apply:** no bound file is changed. The message says so.
- **The two RED intermediate oracles are disclosed in the message**, each with its cause and cure quoted from the logs:
  - R11 at #75 (`b7f67b8a`): the `.strip()` emptiness guard fails; #77 cures it.
  - R12 at #77 (`ee39139f`): the `start_db()` ownership guard fails; #78 cures it.
  - The cut's R13 oracle is GREEN.
- **The PR body and title were built by script** and verified byte-equal before and after `gh pr create`.
- **Checks:** I read them once, at 11:48:34 IST; all were still queued. I did not merge and did not wait.

## Basis
- **The pins:**
  - `git -C "<W2>" fetch origin`, then `rev-parse origin/main` gave `f42d6527bc030108d23eadd544ad674e4a12fb11`. I read it again before the push: unchanged.
  - Open PRs: `0`.
  - `main`'s push CI on `f42d6527` (read 11:38:48 IST):
    - `success-condition (the oracle) | completed/success | 2026-09-30T06:07:48Z`
    - shards 1–6 `completed/success`
    - `console witnesses (vitest) | completed/success`
    - `AI code review (advisory) | completed/skipped`
- **C pin:** `40dd1131a3507de60a0d9874fb36101b2007c3ef`, clean, equal to its remote.
  - The inventory at the pin is byte-equal to my saved copy (cmp=0).
  - `scripts/copy-report.py` at the pin is blob `88cc30ac`.
- **The brief checked against the bytes — every fact I checked is true:**
  - 14 commits; `7 files changed, 1961 insertions(+), 51 deletions(-)`.
  - `web/` is `b9aab38b` at the cut and at `main`.
  - `425afb52` is on `-r2` and on the rides branch.
  - Both RED logs read "== RESULT: RED ❌ ==" at line 40.
  - The R13 result reads `exit 0`, finished `2026-09-28T16:30:31.602344+00:00`.
  - The held-lane grep: path grep exit 1; one line hit, diff line 1711, the method `test_unresolvable_approved_identity_refuses_without_a_success_fact` in `packages/spine/tests/test_reassess_identity.py:264`.
- **Three things to know about the brief's list:**
  - `doors/records-pr74-76-DOOR-4645.md` reviews the records range `3a865a41..2958e3e0`. It names `88f9603a` only in "R13 fulloracle GREEN belongs to earlier88f9603a." It is not a review of these bytes, so it is not carried.
  - The fixture unit (#78) has no maker account of its own; its door says "root authored the fixture and correction".
  - No door reviewed the R13 run; only the integrating hand's record exists.
- **Ruling 123:** `git diff --name-only 25b48aef 88f9603a` names 7 paths. Their intersection with the fourteen bound files plus `tools/stranger_sources.json` is `[]`. `check_source()` passes with 14 files bound.

## The carry
- **Backup refs**, pushed from W2 (remote-tracking reflogs, "update by push", IST):

| Branch | Tip | Pushed | Covers |
|---|---|---|---|
| `codex/living-audience-diagnostic-root` | `9c875128` | 11:42:24 | signed; contains the refused `52e3e4b2`, `bb61cd08`, `a7c9fb04` — so `52e3e4b2` is retrievable |
| `codex/approved-reassess-identity-root-r2` | `425afb52` | 11:42:26 | signed; contains `e804439a`, `32a6a0c3` |
| `codex/reassess-rides-order-root` | `a074ff49` | 11:42:28 | signed; contains `9c84bd68` and `425afb52` |
| `codex/approved-reassess-identity-root` | `0f93cebe` | 11:42:31 | the first cut `18917ea8`, `cf4dba29`, `0f93cebe`; not in the brief — see departures |

  - `ls-remote` confirms all four.
  - Branch scans against `origin/main`: `pii_flagged=0 account_name_hits=0` on each, no walled path.
- **Branch timeline:** created 11:42:09 IST; carried at 11:42:47 IST, after all four pushes (branch reflog).
- **The cherry-pick:** `git cherry-pick -x 25b48aef..88f9603a` exited 0 with no conflict; `rev-list --count origin/main..HEAD` = `14`.
  - Patch-ids: `14 EQ`.
  - The last `-x` line of each carried commit names its stack sha: 14 of 14 `EQ`, in order `42dcb384` … `88f9603a`.
  - `-x` line counts: #65–#68 have 2; #69–#71 have 3 (the first cut, the re-cut, the stack); #72 has 1; #73–#74 have 2; #75–#78 have 1.
- **Carried shas:** `7b36e539`, `2c96d649`, `c305d7f8`, `db1aab3c`, `5b272ff3`, `022538d4`, `c8659699`, `b55fef81`, `66819369`, `cd10437e`, `b7b4f18c`, `b4ba2fe1`, `97c3503f`, `367f2b85`.
- **Checks on the carry:** `invariant exit=0`; `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`; `check_source PASS, files bound: 14`.
- **Intermediate states I measured in the bytes** (all disclosed in the message):
  - The `.strip()` lines the R11 guard names are in `reassess.py` at #71–#76: lines 132 and 157 through #73, then 141 and 166 from #74.
  - The `self.TENANT` the R12 guard reads is in the new visible test at #76–#77.
  - The map's counts are behind the tree's at #65, #69–#71, #73–#74 and #76.

## The records commit
- **11 evidence copies**, made by `S/4715/copy_l4.py`: each source checked byte-equal to C's blob, then passed through `copy-report.py`. Every copy reports 0 redactions and 0 transforms, and is byte-equal to its source. 6 of the 11 carry an earlier first-line disclosure.
- **Where they go:**
  - `evidence/doors/audience-diagnostic-2026-09-30/`: `DOOR-4645-refused.md`, `DOOR-4645-recheck.md`
  - `evidence/doors/approved-reassess-identity-2026-09-30/DOOR-4645.md`
  - `evidence/doors/reassess-rides-order-2026-09-30/DOOR-4651.md`
  - `evidence/doors/reassess-visible-2026-09-30/DOOR-4645.md`
  - `evidence/doors/reassess-visible-fixture-2026-09-30/DOOR-4645.md`
  - `evidence/doors/r16-part4-2026-09-30/R11-COMPOSITION-DOOR-4645.md`
  - `evidence/makers/{audience-diagnostic,approved-reassess-identity,reassess-rides-order,reassess-visible}-2026-09-30/MAKER-HAND.md`
- **Hold-close scan of the sources:** every hit is a negation ("…/vault/founder-lane act…", "no … vault …") or the oracle's waiver citation. No hold-close content.
- **Log line** (clock read 11:44 IST): `## 2026-09-30 11:44 IST — landing: r16 units 26–30 (#65–#78 of codex/governed-handoff-root-r3); five unit doors, one re-check and the R11 composition door under evidence/, with four maker accounts; no register entry; no ledger row moves — cut from main f42d6527bc030108d23eadd544ad674e4a12fb11`. Byte-prefix check: `log prefix cmp=0`.
- **Every changed file** (numstat, lines, sha256 first 16 hex):
  - `ARCHITECTURE_MAP.md` +14 −2, 1533L, `2f0d55f40f651b3a`
  - `packages/spine/notify/audience_delta.py` +709, 709L, `1e1b96d009bede2e`
  - `packages/spine/notify/reassess.py` +162 −49, 371L, `0009fb0aa6079a17`
  - `packages/spine/tests/test_audience_delta.py` +402, 402L, `185c1191938761d2`
  - `packages/spine/tests/test_reassess_identity.py` +392, 392L, `7fe2e133c5c18e75`
  - `packages/spine/tests/test_reassess_identity_visible.py` +73, 73L, `64378a2744bd9a93`
  - `packages/spine/tests/test_reassess_rides_order.py` +209, 209L, `96a9241857ff8075`
  - These match the doors' own digests: recheck, visible, fixture, approved and rides doors, and the visible door's map.
  - `session/HANDOFF_LOG.md` +2, 1530L, `bd387bee10f3b3a7`
  - The evidence copies, all +N −0:
    - `doors/approved…/DOOR-4645.md` 73L `f8beb7a8f84526ae`
    - `doors/audience…/DOOR-4645-recheck.md` 60L `1f0b1543c3c60a2f`
    - `doors/audience…/DOOR-4645-refused.md` 92L `c03b193e4a982930`
    - `doors/r16-part4…/R11-COMPOSITION-DOOR-4645.md` 101L `a0722c60c3b363ba`
    - `doors/reassess-rides-order…/DOOR-4651.md` 81L `3cf345421c5f0538`
    - `doors/reassess-visible…/DOOR-4645.md` 52L `7d77d4d4ec91fdf4`
    - `doors/reassess-visible-fixture…/DOOR-4645.md` 43L `ede46e2db28d53aa`
    - `makers/approved…/MAKER-HAND.md` 41L `1c8368b250c2cb92`
    - `makers/audience…/MAKER-HAND.md` 55L `09f49a5443d52620`
    - `makers/reassess-rides-order…/MAKER-HAND.md` 39L `bc101bfc1c04692e`
    - `makers/reassess-visible…/MAKER-HAND.md` 23L `d258bf496d892449`

## The register entry
None is owed, and none was written.
- The seven paths are two product modules, four test modules that witness them, and the derived map. None is a checker, gate, guard, workflow or `tools/` file.
- The R11 composition door: "No instrument is changed by the new units, so this composition creates no new instrument-bypass review requirement; earlier R10 instrument qualifications survive."
- The fixture door: "The correction neither adds `start_db()` to a pure test nor weakens the scanner with a skip/exemption."
- No bypass door is on record for these units. Ruling 64 owes none, because no instrument changes.
- `exchange/CHECKER_CHANGES.md` and `exchange/CAPABILITY_LEDGER.md` are untouched.

## Checks (each command, with its result line verbatim)
- **Quote check** (`quotecheck_l4.py` over the message): `quotes=51 found=51 missing=0`.
- **Manifest** (`manifest_l4.py`, slice `[25:30]`, base `25b48aef`):
  - `files=7 identical=6 main=0 multi=0 generated=1 unexplained=0 sum=7`
  - `picks=12 carried=14 unmapped_picks=[]`
  - `per-commit hunk mismatches outside the map: 0 []`
  - `touching packages/spine/notify/reassess.py: 3 pick(s) in 3 unit(s): 425afb52 (approved-reassess-identity-pr66), a074ff49 (reassess-rides-order-pr67), ee39139f (reassess-visible-identity-pr68)`
  - `carried commits mapping to no inventory pick: b55fef81 ['ARCHITECTURE_MAP.md'], b7b4f18c ['ARCHITECTURE_MAP.md']`
- **Person-data:** `new files 11 with first-line disclosure 6 without 5`; `copies flagged: 0`; `account-name hits: 0`.
- **Tests:**
  - Command: `SPINE_TEST_WORKER=4715 … test_fictional_register test_pii` gave `Ran 27 tests in 26.201s` and `OK`.
  - Containers matching 4715: `0`.
- **`check_landing`**, first form (commit `7b70311a`, tree `9e3fbc15`): `check_landing first exit=0`, `check_landing: base origin/main  head HEAD  15 commit(s)  19 path(s)`, `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`, `• person-data: ✓ clean over 2623 added line(s) in 19 file(s) …`, `check_landing: ✓ all five checks clean`.
- **Amend:** tree before and after is `9e3fbc1568cf391c07f847f992e090a98be49216`; `object message == final: True 18609`.
- **Before the push:** `invariant exit=0`, `archmap … byte-equal`, `origin/main now f42d6527…`, `check_landing final/prepush exit=0`.
- **Push:** `* [new branch] claude/land-l4-r16-units-26-30-2026-09-30 -> claude/land-l4-r16-units-26-30-2026-09-30`, `push exit=0` (11:48:08–11:48:11 IST). `ls-remote`: `a4eb2209121e8e0f9da5af7632ecf0c56de78ab6`.
- **Body check before `gh pr create`:**
  - `subject == title: 'land: r16 units 26–30 — the audience diagnostics, the approved reassessment, the rides order and the visible identity (rulings 89, 122)'`
  - `body bytes 17987; stored message bytes 18609 = subject 139 + 2 + body 17987 + 1 + trailers 480`
  - `trailer paragraph == git interpret-trailers --parse: True; subject + blank + body + blank + trailers == commit object message: True`
- **After creation:** `open before: 0`; created `https://github.com/librationhq/platform/pull/309` at 11:48:20 IST. API: `stored body == built body: True 17903 17903`, `stored title == subject: True`, head `a4eb2209…`, base `main f42d6527`, state `open`.
- **The checks, read once** (11:48:34 IST):
  - door, deterministic checker, vitest and shards 1–6: all `queued/null`
  - `{"mergeStateStatus":"BLOCKED","mergeable":"MERGEABLE","reviews":[]}`

## The message and the body
- **Title** = the subject.
- **Body** = the message minus its subject line and the blank line after it, and minus the blank line and trailer paragraph at the end; it ends "…gated on that exit status.\n". It carries no attribution line and no merge-conditions block. The harness's attribution reminder yields to the founder's §4.7 (4) ceremony, per the brief.
- **The complete message** is `S/4715/l4-msg-final.txt`, 18,609 bytes, byte-equal to the commit object. It is reproduced here.

```
land: r16 units 26–30 — the audience diagnostics, the approved reassessment, the rides order and the visible identity (rulings 89, 122)

L4 of the product candidate (ruling 122: the candidate lands on green under ruling 89, in dependency order; investigator 4705's landing plan as door 4708's cures amended it, PR-149 and PR-154). Commits #65 to #78 of codex/governed-handoff-root-r3 (#n counted over git rev-list --reverse ac26388c..88f9603a, 78 commits) are cherry-picked with -x onto main at f42d6527: 14 commits, no conflict; each carried commit's last `cherry picked from commit` line names its stack sha; for #65–#71 and #73–#74 the lines before it name the maker's originals, which the stack commits already carried (two each for #69–#71: the first cut and its re-cut), and #72 and #75–#78 were made on the stack itself and carry only that line; the stack commits 42dcb384 to 88f9603a are on origin/codex/governed-handoff-root-r3, and the carried copies are on this landing branch only; each carried commit's `git patch-id --stable` equals its stack commit's, the two map-refresh commits #72 and #75 included. The landed product tree is the cut 88f9603a's exactly outside exchange/, evidence/ and session/HANDOFF_LOG.md (git diff --quiet 88f9603a HEAD with those three excluded: exit 0). 7 product paths (git diff --name-only origin/main..HEAD before this commit: 2 product modules, packages/spine/notify/audience_delta.py, new, and packages/spine/notify/reassess.py; 4 new test modules under packages/spine/tests/; and the derived map; 5 added, 2 modified; +1961 −51 by numstat); no sealed path, no walled path; tools/archmap.py --check exit 0 at this landing's head; tools/stranger.py's check_source() PASS, 14 files bound. Ruling 123 does not apply: git diff --name-only 25b48aef 88f9603a (L3's cut to this one) names 7 paths, none of them one of the fourteen files tools/stranger_sources.json binds, nor that file. The held lanes: the carried diff names none of approved_identity, living_signed, signed_comparison or tenant_head in any path, and in its lines only inside one test method's name, packages/spine/tests/test_reassess_identity.py's test_unresolvable_approved_identity_refuses_without_a_success_fact.

All five units were made by the Codex root, and each maker account says so of itself: "Root is the maker, never its checker." (the audience diagnostics); "Maker account, not an independent verdict." (the approved reassessment); "This is a maker claim, not independent acceptance." (the rides order); "Root authored this unit and does not sign its review." (the visible identity); the fixture rename has no maker account of its own, and its door says "root authored the fixture and correction." Each door below says, in its own words, that it built none of what it signs, so each is the non-builder review ruling 89 asks for. No bypass door is on record for these units, and ruling 64 owes none, because no instrument changes (below).

The five units of exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json (units 26–30; the records branch claude/checkpoint-continuation-20260923, read at 40dd1131), each review in its report's own words. audience-diagnostic-pr64-65, #65–#68 (the originals bb61cd08, 52e3e4b2, a7c9fb04 and 9c875128; #68 carries the signed 9c875128): ordinary door 4645 refused the first form, "REFUSED at frozen `52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a`.", "Two bounded contract defects remain: incomplete H can yield a Known complete-history binding, and ordinary deletion can destroy either immutable result type.", "This is an independent ordinary review of root's unused pure diagnostic, not a review of my own implementation. I wrote neither the product nor its committed witnesses."; its re-check: "SAFE for the stated unused pure diagnostic candidate at `9c875128be99377346803c818cdd4c4a1a7d999d`, within this source/pure-witness scope.", "This is not a full platform, E*, SIGNAL, caller, capability, landing or admission verdict.", "Root authored the correction and new committed witnesses; I authored neither." approved-reassess-identity-pr66, #69–#71 (the re-cut e804439a, 32a6a0c3 and 425afb52; #71 carries the signed 425afb52): door 4645, "Verdict: SAFE within the bounded approved-reassessment identity correction reviewed here. No blocking finding remains.", "This signs exact head `425afb52904cb20c3d80e78440d21ded4b5e44f3`, tree `5ad86502f6ebd325a9faca77f497d3349ab66177`, against R10 `25b48aef2bdf9ff39e5f97ef9dab211c354ff136`.", "I am the different-hand ordinary reviewer, Codex 4645, GPT-6 Astra high; root authored the implementation and witnesses."; on the first cut, whose tests commit lacked trailers: "For originals `18917ea8…`, `cf4dba29…`, `0f93cebe…` versus re-cut `e804439a…`, `32a6a0c3…`, `425afb52…`, I verified each corresponding complete tree AND full parent-relative diff equal, not merely equal numstats."; and its limit, which the next unit cures: "The unchanged `rides` branch still lacks the retouch branch's final approval CAS. I neither measured nor cured its race, and this verdict makes no latest-under-all-concurrency claim." reassess-rides-order-pr67, #73–#74 (the originals 9c84bd68 and a074ff49; #74 carries the signed a074ff49): door 4651, "SAFE within the recording-order scope and transaction profiles below.", "I authored the earlier read-only feasibility, but none of this product change or its six witness methods.", "Two rides against the same unchanged approval can still both record; deduplication remains outside scope." reassess-visible-identity-pr68, #76–#77 (made on the stack; #77 is the signed ee39139f): door 4645, "SAFE within the pure reassessment identity boundary. No blocking finding.", "This verdict signs frozen head `ee39139f7518002d002ef31a820c6a086024d850`, tree `719949f61991a02f72b0c6af1fcc4f42a99d6527`, over failed R11 `b7f67b8a6a5f91b23826306ae8e1ca43da71e095`. It does not turn R11's full-oracle RED into GREEN or supply a new oracle result.", "root authored this product and witnesses. I authored neither." pure-visible-fixture-pr71, #78 (the cut 88f9603a, made on the stack): door 4645, "SAFE for this mechanical fixture rename. No blocking finding.", "Exact head `88f9603a54e100d2bef1a866c34fa8f033d4a50b`, tree `a9f2f41a022f32e90dd8f3da91fdd419df127b35`, is one child of failed R12 `ee39139f7518002d002ef31a820c6a086024d850`.", "The correction neither adds `start_db()` to a pure test nor weakens the scanner with a skip/exemption." The R11 composition door 4645 signed #75: "Verdict: bounded SAFE for the final local source composition only.", "Exact head `b7f67b8a6a5f91b23826306ae8e1ca43da71e095`, tree `d76500fad3874c3e38be1287d1ba7665f84d6b32`", "No R11 runtime result is supplied; a fresh exact-head full oracle remains owed.", "Root made this composition and the three new source units; I built none of them."; it is also L1's #41's maker and says so: "My earlier accessibility-matrix maker role supplies no substantive signature for that inherited unit". No composition door signed the cut 88f9603a: #76–#78 are signed one by one by the visible-identity and fixture doors above, each over its exact parent. Each unit has one unit reviewer that built none of it — door 4645 for units 26, 27, 29 and 30, door 4651 for unit 28 — and door 4645 also signed the R11 composition.

Two intermediate trees of this landing carry a recorded RED oracle, and the merge by --rebase puts them on main as commits (door 4708's A2). At #75 (b7f67b8a, R11), line 40 of exchange/session-prepared-2026-09-25/reviewed-local-integration-r11-oracle.log reads "== RESULT: RED ❌ ==", the spine-statespec gate failing one guard: "AssertionError: Lists differ: ['notify/reassess.py:141', 'notify/reassess.py:166'] != []", "AN EMPTINESS GATE IS SPELLED `.strip()` AGAIN."; #77 cures it, "fix: reject invisible-only reassessment identities", replacing those two `.strip()` checks with the shared has_visible_character. At #77 (ee39139f, R12), line 40 of reviewed-local-integration-r12-oracle.log reads "== RESULT: RED ❌ ==", the same gate failing one guard: "AssertionError: Lists differ: ['test_reassess_identity_visible.py::ReassessIdentityVisible'] != []", "a TestCase reads the database but never calls `start_db()`"; #78 cures it, "test: distinguish pure tenant fixture from database marker", renaming the pure fixture's TENANT to TENANT_UUID; the fixture door: "This is a genuine gate failure even though source review diagnoses its fixture classification as false." No oracle was recorded at the other intermediate commits. By their bytes, the two `.strip()` lines the R11 guard names are in reassess.py at the carried #71 through #76 (lines 132 and 157 until #73, 141 and 166 from #74), and the `self.TENANT` the R12 guard reads is in test_reassess_identity_visible.py at #76 and #77. The generated map's direct-file counts are behind the tree's at #65, #69–#71, #73–#74 and #76, and current at #66–#68, #72, #75 and #77–#78; the R11 composition door found the two it names: "Additive map-only commit `69b6e390e62955d9500fd3d55197332845122f68` corrected that combined census." and "Final map-only commit `b7f67b8a6a5f91b23826306ae8e1ca43da71e095` corrected it." The cut's own oracle is GREEN, below.

Evidence, 11 new files, copied from the records branch at 40dd1131 through copy-report.py (the same blob, 88cc30ac, as exchange/session-prepared-2026-09-25/scripts/copy-report.py there), each source first checked byte-equal to that branch's blob: evidence/doors/audience-diagnostic-2026-09-30/ DOOR-4645-refused.md and DOOR-4645-recheck.md; evidence/doors/approved-reassess-identity-2026-09-30/DOOR-4645.md; evidence/doors/reassess-rides-order-2026-09-30/DOOR-4651.md; evidence/doors/reassess-visible-2026-09-30/DOOR-4645.md; evidence/doors/reassess-visible-fixture-2026-09-30/DOOR-4645.md; evidence/doors/r16-part4-2026-09-30/R11-COMPOSITION-DOOR-4645.md; and the four maker accounts as MAKER-HAND.md under evidence/makers/ audience-diagnostic-2026-09-30/, approved-reassess-identity-2026-09-30/, reassess-rides-order-2026-09-30/ and reassess-visible-2026-09-30/. copy-report.py redacted nothing in them; all 11 are byte-equal to their sources: 6 of the 11 sources carry a first-line disclosure of an earlier redaction, kept unchanged, and the other 5 are unredacted, for which copy-report.py writes none. None carries a `<64 hex digits>  <path>` line, so none is transformed. The repository's person-data guard over every line of the 11 copies and of the appended text: 0 flagged. Not carried: doors/records-pr74-76-DOOR-4645.md, which reviews the records branch's range 3a865a41..2958e3e0 and names this cut only in "R13 fulloracle GREEN belongs to earlier88f9603a."; it is not a review of these bytes.

The cut's recorded oracle: exchange/session-prepared-2026-09-25/reviewed-local-integration-r13-oracle.log reads "Exact source 88f9603a54e100d2bef1a866c34fa8f033d4a50b" and "== RESULT: GREEN ✅ ==", with judgment-invariants and exit-drill WAIVED as on every run, and reviewed-local-integration-r13-invocation-result.json reads source 88f9603a54e100d2bef1a866c34fa8f033d4a50b, exit 0, finished 2026-09-28T16:30:31.602344+00:00; it is the integrating Codex hand's record, and none of the doors carried here reviewed that run. L4 changes no path under web/: the web/ tree is b9aab38b at the cut 88f9603a, at main's f42d6527 and at this landing's head. Vitest's evidence for that tree: "console witnesses (vitest)" read completed/success on main's push CI at f42d6527 (read by the raw API at 11:38 IST); this pull request's CI runs it again.

No register entry. The seven paths are two product modules, four test modules that witness them and the derived map; none is a checker, gate, guard, workflow or tools/ file. The R11 composition door: "No instrument is changed by the new units, so this composition creates no new instrument-bypass review requirement; earlier R10 instrument qualifications survive."; the visible-identity door, of #77: "This is a semantic repair of two new guards, not a weakening or exemption of the incumbent AST scanner." No ledger row moves: exchange/CAPABILITY_LEDGER.md and exchange/CHECKER_CHANGES.md are untouched. session/HANDOFF_LOG.md gains one entry line after a blank line.

The backup refs: the signed tips 9c875128, 425afb52 and a074ff49 and the first forms were on no remote ref; the local branches holding them were pushed from the product checkout's object store (their remote-tracking refs' reflogs, "update by push"): codex/living-audience-diagnostic-root (9c875128, which contains the refused 52e3e4b2, bb61cd08 and a7c9fb04) at 11:42:24 IST, codex/approved-reassess-identity-root-r2 (425afb52, which contains e804439a and 32a6a0c3) at 11:42:26, codex/reassess-rides-order-root (a074ff49, which contains 9c84bd68 and 425afb52) at 11:42:28, and codex/approved-reassess-identity-root (0f93cebe, the first cut 18917ea8, cf4dba29 and 0f93cebe that the carried #69–#71 name) at 11:42:31; this cut's branch was created from main at 11:42:09 IST and carried at 11:42:47 IST, after all four (the branch's reflog). d6538121, ee39139f and 88f9603a are themselves stack commits.

The carried commits keep their makers' trailers — each `Landing-Basis` there is the maker's own dated declaration at the time it was made (14 of 14 say `unattended`; 12 of 14 say a review is owed or pending and the other 2, #72 and #75, say "reviewed local composition only", counted with git interpret-trailers --parse), and each carried commit's `-x` lines name the maker's originals where there are any and the candidate's sha; this landing's own basis and review are on this records commit. Merged by --rebase, as L1, L2 and L3 were (L3's ten commits stand one by one on main from a53fc6a8 to f42d6527), where exchange/THE_HANDOFF.md §4.6 and scripts/land.sh say --squash (PR-149 (5)), so that each carried commit keeps its own trailers and -x lines; the landed shas are assigned by the rebase merge. Two statements depend on how the merge is made, and both are disclosed: "Merged by --rebase" holds only if the live turn merges with --rebase (a --squash would fold away the -x lines, and the RED intermediate trees above with them); and §4.6 (3)'s letter reads a libration-door COMMENT as a refusal, while this landing's merge conditions (PR-157 (4), in exchange/PRESUMED_RULINGS.md on the records branch at 4f71ecb5) rest on ruling 89, in which the CI door is advisory, and on ruling 28 (rule 28 of exchange/STANDING_AUTHORITY.md, lines 69–71 at main, line-wrapped there), under which "A checker that **cannot** judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed." — that divergence is disclosed here as the --squash one is.

packages/spine/notify/reassess.py is touched by three picks in three units (425afb52, a074ff49, ee39139f); packages/spine/notify/audience_delta.py, packages/spine/tests/test_audience_delta.py and packages/spine/tests/test_reassess_identity.py by two picks each within one unit; packages/spine/tests/test_reassess_identity_visible.py by two picks in two units (d6538121, 88f9603a); the blob compared below is the last pick's, and every picked commit's hunk lines are byte-identical to its carried commit's (0 mismatches outside the map, compared per picked commit at the cut). The two map-refresh commits #72 and #75 map to no inventory pick and touch only the map.

The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for 6 of 6 compared files between the picked commits and this landing's head; 0 file(s) differ only by main's own movement in the file since the maker's base, and 0 file(s) only because several picked commits from separate branches touch the same file, the picked hunk lines (the + and − lines of git diff <commit>^ <commit> -- <path>) byte-identical to each maker's, compared per picked commit at the cut; 1 generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check.
- `ARCHITECTURE_MAP.md` — a generated file: the blob at the maker commit `ee39139f` is not compared; it is regenerated at the landing head and checked byte-equal by tools/archmap.py --check
- `packages/spine/notify/audience_delta.py` — blob `23f70ff70904` at the maker commit `9c875128` (the last of the picked commits touching it), `23f70ff70904` at the landing head (identical)
- `packages/spine/notify/reassess.py` — blob `6d39399cf53c` at the maker commit `ee39139f` (the last of the picked commits touching it), `6d39399cf53c` at the landing head (identical)
- `packages/spine/tests/test_audience_delta.py` — blob `873c9c920364` at the maker commit `a7c9fb04` (the last of the picked commits touching it), `873c9c920364` at the landing head (identical)
- `packages/spine/tests/test_reassess_identity.py` — blob `58b9f2a289e5` at the maker commit `32a6a0c3` (the last of the picked commits touching it), `58b9f2a289e5` at the landing head (identical)
- `packages/spine/tests/test_reassess_identity_visible.py` — blob `531a4b462d34` at the maker commit `88f9603a` (the last of the picked commits touching it), `531a4b462d34` at the landing head (identical)
- `packages/spine/tests/test_reassess_rides_order.py` — blob `8f8552d623b5` at the maker commit `9c84bd68` (the last of the picked commits touching it), `8f8552d623b5` at the landing head (identical)

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over the records commit as first made, whose tree is 9e3fbc1568cf391c07f847f992e090a98be49216, this commit's own tree (15 commits, 19 paths; 0 digest claims added, 0 checkable; person-data clean over 2623 added lines in 19 files); it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.

Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

## What I did not do, and where I departed
1. **I pushed a fourth backup branch the brief did not list:** `codex/approved-reassess-identity-root` (`0f93cebe`), at 11:42:31 IST.
   - It holds the first cut, `18917ea8`, `cf4dba29` and `0f93cebe`. The landing checker refused that range on trailer metadata.
   - The carried #69–#71 commit messages name those shas in their `-x` lines, and door 4645 names them. Without this push they would be unretrievable from the remote.
   - This is the same judgement as L3's `e676fb82`. Your call whether it stays.
2. **`doors/records-pr74-76-DOOR-4645.md` is not carried.** It reviews a records-branch range, not these bytes. The message says so, with its own words.
3. **Evidence naming:** the unit directories use the P-report prefixes. The fixture door gets its own directory, `reassess-visible-fixture-2026-09-30`, because it is inventory unit 30. The four root maker accounts are `MAKER-HAND.md`, following main's precedent for root-made units.
4. **Disclosed beyond the brief's list,** measured in the bytes (not by any oracle):
   - the `.strip()` lines at #71–#76;
   - the `self.TENANT` fixture at #76–#77;
   - map staleness at #65, #69–#71, #73–#74 and #76.
5. **No attribution line in the PR body,** per the ceremony.
6. **Slips, disclosed:**
   - One read-only context grep failed with a `ugrep` pattern-complexity error and was redone in Python.
   - One read-only display used an off-by-one `cut` column; the mapping was re-derived by full sha, 14 of 14 `EQ`.
   - There was no `cd`, no zsh-modifier slip and no file written outside `S/4715/` and the worktree.
7. **Never-list:** no merge, wait, poll, force-push or push to main. No sealed file touched; W2 and C not edited; no agents spawned.
8. **The L4 worktree is left in place,** clean at `a4eb2209`: `~/Work/.libration-platform-worktrees/land-l4-2026-09-30`.

## Could not verify
- **No independent review of the R13 GREEN run exists in the records.** L2 and L3 each carried a runtime-evidence door for their cut's oracle (R9, R10); L4 has only the integrating hand's own record (`reviewed-local-integration-r13-*`, plus the parent's closure audit JSON). The message says "none of the doors carried here reviewed that run". Whether a runtime-evidence door is owed before merge is your call.
- **One reviewer per unit.** Each unit has one unit reviewer that built none of it: door 4645, or door 4651 for the rides order. Door 4645 also signed the R11 composition. Ruling 28's two-checker proviso governs only a could-not-judge; the message states the counts and claims no more.
- **The merge will put these on `main`, and I did not cure them:** two trees with a recorded RED (#75, #77), and further intermediate trees whose bytes carry the guard failures (#71–#77) or a stale map. Curing them would change doored bytes.
- **The CI door's verdict on #309 and the CI outcome:** queued when read.

## Closure
- **Revert:**
  - Before merge: close #309 unmerged.
  - After a rebase merge: `git revert` the fifteen landed commits newest first (the records commit, then #78 … #65); reverting all of them restores the map with no regeneration needed. The four backup refs are additive; delete none.
- **Branch sha pushed:** `a4eb2209121e8e0f9da5af7632ecf0c56de78ab6` (tip built on: `f42d6527bc030108d23eadd544ad674e4a12fb11`).
- **Container:** none was created; the count matching 4715 is `0`. No background work remains.
- **Scratch:** everything is under `S/4715/`: `l4src/`, `C_PIN_L4`, `copy_l4.py`/`.log`, `scan_branches_l4.py`, `manifest_l4.py`/`.txt`, `quotecheck_l4.py`, `l4-extra-corpus.txt`, `l4-msg-head.txt`, `l4-msg-first.txt`, `l4-msg-final.txt`, `l4-trailers.txt`, `check_l4_first.txt`, `check_l4_final.txt`, `unittest_l4.txt`, `l4-cp.log`, `pr_body_l4.py`, `l4-pr-body.md`, `l4-pr-title.txt`.
