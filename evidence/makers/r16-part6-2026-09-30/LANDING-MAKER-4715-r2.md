*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4715 (L6, second cut)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 10 of 10 in that transcript.*

# MAKER 4715 — L6 re-cut report (r16 unit 33 plus its ruling-147 mark)

## Summary
- **PR:** L6 is re-cut and open as https://github.com/librationhq/platform/pull/312, from branch `claude/land-l6-r16-unit-33-2026-09-30-r2`, head `f8b8bb871127176b9a8ab710c65276f32eaa9149`, base `main` = `b18c04203c89c0691a776ba8ec917772dd365236`.
- **What it carries:** four cherry-picked commits (#85, #86, `f3456576`, `274d9f34`) and one records commit. The cut is `274d9f34` (tree `99ac6fa2`). The records commit holds 5 evidence copies and one log line. There is no register entry.
- **The design question is now resolved in the bytes:** the new control carries the "DRAFT, not locked" mark, witnessed, and design door 4723 checked it against `DESIGN.md`: SAFE, with eight advisories that PR-178 routes to the founder.
- **The PR body and title were built by script** and verified byte-equal before and after `gh pr create`.
- **Checks:** read once at 13:41:07 IST; all were in progress or queued. I did not merge and did not wait.

## What changed from #311
- **Why #311 closed:** under ruling 147, before any door (PR-177: "pull request 311 closed before any door; the mark is made and witnessed, a design door checks the screen, and L6 is re-cut carrying both"). GitHub reads #311 as `CLOSED 2026-09-30T07:32:52Z`. The message says nothing in #311's bytes is withdrawn as false.
- **Carry:**
  - #311: `fe19e2b5..173274fc`, 2 commits.
  - Now: `fe19e2b5..274d9f34` on the mark branch, 4 commits. `rev-list` confirms exactly `f50ff788 173274fc f3456576 274d9f34`.
  - The cut moves from `173274fc` to `274d9f34`. The `web/` tree moves to `089811ec`; #311's was `2515eb0d`.
- **Product paths:** the same 3 files, now +483 −33 (was +457 −33). `Ledger.tsx` gains +9 and `Ledger.test.tsx` gains +17.
- **Evidence:** 5 copies, up from 3.
  - Added: `evidence/makers/ledger-cutoff-draft-mark-2026-09-30/MAKER-4724.md`, redacted by `copy-report.py` (3 account-name occurrences in paths, first-line disclosure).
  - Added: `evidence/doors/ledger-cutoff-draft-mark-2026-09-30/DESIGN-DOOR-4723.md`, byte-equal.
  - #311's three copies are unchanged: the sources at the new pin `a0f41846` equal L6's (cmp 0 each).
- **Message changes:**
  - A re-cut paragraph.
  - The mark unit's review chain: maker 4724's witness red first and its σ; design door 4723's SAFE and its eight advisories A1–A8, named and quoted as the founder's weekly strike items, per PR-178.
  - The ruling-147 paragraph is rewritten: the control is marked and design-doored, and the mark's scope ("this control, not Screen 4's locked grammar") is disclosed as the door's reading.
  - The oracle paragraph now shows the R15 oracle's Python tree is the cut's: `git diff --quiet 173274fc 274d9f34 -- . ':(exclude)web'` exits 0.
  - Vitest at the cut is maker 4724's 370 plus build, and the design door's Ledger 43. The orchestrator's 369 run is named as #311's tree.
  - The manifest now covers 4 picks: the two mark commits are their own maker commits.
- **Subject:** `land: r16 unit 33 — the console's bounded recorded-time Ledger reads, marked "DRAFT, not locked" (rulings 89, 122, 147)`.
- **Basis trailer:** `Landing-Basis: founder 2026-09-30 · rulings 122 and 147 (…), ruling 124 (…), rulings 89 64 (…) · the review: landing door 4716 (…); the design door under ruling 147: design door 4723 (its report is carried in this records commit)`.

## Basis
- **The pins:**
  - `origin/main` = `b18c04203c89c0691a776ba8ec917772dd365236` after fetch, and again before the push.
  - Open PRs: `0`.
  - `main`'s oracle: `success-condition (the oracle) | completed/success | 2026-09-30T07:23:47Z` (read 13:35:01 IST).
  - The mark branch `origin/claude/gh-ledger-cutoff-draft-mark-4724` = `274d9f34…`.
  - The candidate `origin/codex/governed-handoff-root-r3` = `5d5a58eb`. It carries the mark commits as `8e736a1b` and `5d5a58eb`, other shas.
- **C pin:** `a0f418464887a5147c3e6fd87d102335bfabeb1e`, clean, equal to its remote.
  - C moved while I read it: `907453ea` did not yet contain the design door's report, and `a0f41846` does ("records: design door 4723 SAFE (ruling 147); PR-178; …").
  - The inventory at the pin is byte-equal to my saved copy (cmp=0).
  - `scripts/copy-report.py` is blob `88cc30ac`.
- **Found different from your message:**
  - PR-177 is the presumed ruling that closed #311 and ordered the re-cut. The door's SAFE, the advisories as weekly strike items, the scope disclosure and the candidate cherry-pick are recorded as **PR-178** (`exchange/PRESUMED_RULINGS.md:1832` at the pin). The message cites both.
  - Everything else in your message checked true against the bytes.
- **Ruling 123:** `git diff --name-only fe19e2b5 274d9f34` names the three `web/` paths. The intersection with the 15 bound paths is `[]`. `check_source()` passes with 14 files bound.
- **Held-lane grep** over `173274fc..274d9f34`: `0`.
- **Hold-close scan** of the two new reports: no hit.

## The carry
- **The cherry-pick:** created 13:36:11 IST; `cherry-pick -x fe19e2b5..274d9f34` exited 0 at 13:36:12 IST with no conflict; `rev-list --count` = `4`.
  - Patch-ids: `4 EQ`.
  - Carried: `dfe05135`←`f50ff788`, `5fbffeed`←`173274fc`, `e0210994`←`f3456576`, `7173db44`←`274d9f34`, one `-x` line each.
- **Checks on the carry:**
  - `invariant vs 274d9f34 exit=0`
  - `173274fc..274d9f34 outside web/ unchanged exit=0`
  - `git diff --name-only 173274fc 274d9f34` gives `web/src/console/Ledger.test.tsx` and `web/src/console/Ledger.tsx`
  - `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`
  - `map unchanged exit=0`
  - `check_source PASS, files bound: 14`
- **Digests at the head:** `Ledger.tsx` `271e5e27…` and `Ledger.test.tsx` `521e10a1…` equal maker 4724's reported digests. `console-shell.css` `d3c2ea60…` equals both unit doors'.

## The records commit
- **Every changed file** (numstat, lines, sha256 first 16 hex):
  - `web/src/console/Ledger.test.tsx` +267, 910L, `521e10a1ed47cb08`
  - `web/src/console/Ledger.tsx` +187 −33, 489L, `271e5e27d8ad3fcc`
  - `web/src/console/console-shell.css` +29, 833L, `d3c2ea606d940f11`
  - `session/HANDOFF_LOG.md` +2, 1534L, `2a51181a1e33c280`
  - `evidence/doors/as-recorded-console-2026-09-30/DOOR-4645.md` 74L `6fd2de589f4eeffa`
  - `…/DOOR-4651.md` 103L `41741f8dca9006ed`
  - `evidence/makers/as-recorded-console-2026-09-30/MAKER-HAND.md` 39L `17f51db08b2e0130`
  - `evidence/makers/ledger-cutoff-draft-mark-2026-09-30/MAKER-4724.md` 112L `c24287008e5d311e`
  - `evidence/doors/ledger-cutoff-draft-mark-2026-09-30/DESIGN-DOOR-4723.md` 264L `026dd0438f2e2dc3`
- **Log line** (clock 13:37 IST): `## 2026-09-30 13:37 IST — landing: r16 unit 33 and its ruling-147 mark (#85–#86 of codex/governed-handoff-root-r3, and f3456576 and 274d9f34 of claude/gh-ledger-cutoff-draft-mark-4724); two unit doors, the mark maker 4724 and design door 4723 under evidence/, with the unit maker account; no register entry; no ledger row moves — cut from main b18c04203c89c0691a776ba8ec917772dd365236 (re-cut of #311)`. Byte-prefix check: `log prefix cmp=0`.
- **No register entry.** The mark is product chrome and a witness of it. Its maker: "The lexicon rule applied: the mark is chrome, not a wire word, so nothing may register it, and DESIGN.md is untouched." No checker, gate, guard, workflow or `tools/` file changes.

## Checks (each command, with its result line verbatim)
- **Quote check** (`quotecheck_l6r2.py`; its corpus adds main's rulings, the PRESUMED_RULINGS at the pin, the web run, the R15 log and FRONTIER): `quotes=60 found=60 missing=0`.
  - Two quotes first failed because the source wraps or bolds them: "PR-177 is the presumed ruling…" wraps in the commit body, and the door's scope sentence is bolded.
  - I replaced each with contiguous source text before committing. One nested-quote construction was restructured.
- **Manifest** (`manifest_l6r2.py`, which appends the two mark picks to unit 33's):
  - `files=3 identical=3 main=0 multi=0 generated=0 unexplained=0 sum=3`
  - `picks=4 carried=4 unmapped_picks=[]`
  - `per-commit hunk mismatches outside the map: 0 []`
- **Person-data:** `new files 5 with first-line Landed-copy disclosure 2 without 3`; `copies flagged: 0`; `account-name hits: 0`. Four copies are byte-equal to their sources; `MAKER-4724.md` carries 3 redactions.
- **Tests:**
  - Command: `SPINE_TEST_WORKER=4715 … test_fictional_register test_pii` gave `Ran 27 tests in 26.956s` and `OK`.
  - Containers matching 4715: `0`.
- **`check_landing`**, first form (commit `01aa3620`, tree `64009675`): `check_landing first exit=0`, `check_landing: base origin/main  head HEAD  5 commit(s)  9 path(s)`, `• trailers: ✓ 5 commit(s), parsed by git interpret-trailers --parse`, `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`, `• person-data: ✓ clean over 1077 added line(s) in 9 file(s) …`, `check_landing: ✓ all five checks clean`.
- **Amend:** tree before and after is `640096750d9aa37340f0f220e2913a2ea4acddb0`; `object message == final: True 17264`.
- **Before the push:** `invariant exit=0`, `archmap … byte-equal`, `origin/main now b18c0420…`, `open PRs 0`, `check_landing final/prepush exit=0`.
- **Push:** `* [new branch] claude/land-l6-r16-unit-33-2026-09-30-r2 -> claude/land-l6-r16-unit-33-2026-09-30-r2`, `push exit=0` (13:40:36–13:40:39 IST). `ls-remote`: `f8b8bb871127176b9a8ab710c65276f32eaa9149`.
- **Body check before `gh pr create`:**
  - `subject == title: 'land: r16 unit 33 — the console\'s bounded recorded-time Ledger reads, marked "DRAFT, not locked" (rulings 89, 122, 147)'`
  - `body bytes 16552; stored message bytes 17264 = subject 121 + 2 + body 16552 + 1 + trailers 588`
  - `trailer paragraph == git interpret-trailers --parse: True; subject + blank + body + blank + trailers == commit object message: True`
- **After creation:** `open before: 0`; created `https://github.com/librationhq/platform/pull/312` at 13:40:50 IST. API: `stored body == built body: True 16507 16507`, `stored title == subject: True`, head `f8b8bb87…`, base `main b18c0420`, state `open`.
- **The checks, read once** (13:41:07 IST):
  - deterministic checker, door, and shards 3, 5, 6: `in_progress/null`
  - shards 1, 2, 4 and vitest: `queued/null`
  - `{"mergeStateStatus":"BLOCKED","mergeable":"MERGEABLE","reviews":[]}`

## The message and the body
- **Title** = the subject.
- **Body** = the message minus its subject line and the blank line after it, and minus the blank line and trailer paragraph at the end; it ends "…gated on that exit status.\n". No attribution line: the harness's attribution reminder yields to the founder's §4.7 (4) ceremony.
- **The complete message** is `S/4715/l6r2-msg-final.txt` (17,264 bytes, byte-equal to the commit object):

```
land: r16 unit 33 — the console's bounded recorded-time Ledger reads, marked "DRAFT, not locked" (rulings 89, 122, 147)

L6 of the product candidate (ruling 122: the candidate lands on green under ruling 89, in dependency order; investigator 4705's landing plan as door 4708's cures amended it, PR-149 and PR-154), cut a second time. Pull request 311 carried #85 and #86 alone and was closed unmerged under the founder's ruling 147, before any door, PR-177 recording why: "ruling 147 reaches L6's new operator control: pull request 311 closed before any door; the mark is made and witnessed, a design door checks the screen, and L6 is re-cut carrying both" (exchange/PRESUMED_RULINGS.md on the records branch claude/checkpoint-continuation-20260923 at a0f41846). Nothing in #311's bytes is withdrawn as false: this cut carries #85 and #86 unchanged, adds maker 4724's two mark commits, and carries design door 4723's review of the marked screen.

Commits #85 and #86 of codex/governed-handoff-root-r3 (#n counted over git rev-list --reverse ac26388c..173274fc, 86 commits) and maker 4724's f3456576 and 274d9f34 on origin/claude/gh-ledger-cutoff-draft-mark-4724 (git rev-list --reverse fe19e2b5..274d9f34 is exactly f50ff788, 173274fc, f3456576, 274d9f34) are cherry-picked with -x onto main at b18c0420: 4 commits, no conflict; each carried commit's one `cherry picked from commit` line names its source sha; the carried copies are on this landing branch only; each carried commit's `git patch-id --stable` equals its source's. The cut is 274d9f34, tree 99ac6fa2: the landed product tree is 274d9f34's exactly outside exchange/, evidence/ and session/HANDOFF_LOG.md (git diff --quiet 274d9f34 HEAD with those three excluded: exit 0). 3 product paths, all under web/ (git diff --name-only origin/main..HEAD before this commit: web/src/console/Ledger.tsx, its witness web/src/console/Ledger.test.tsx and web/src/console/console-shell.css; 3 modified; +483 −33 by numstat); no sealed path, no walled path; ARCHITECTURE_MAP.md is unchanged by L6 and tools/archmap.py --check exits 0 at this landing's head; tools/stranger.py's check_source() PASS, 14 files bound. Ruling 123 does not apply: git diff --name-only fe19e2b5 274d9f34 names these 3 paths, none of them one of the fourteen files tools/stranger_sources.json binds, nor that file. The web/ tree moves from b9aab38b (main's b18c0420) to 089811ec, the cut 274d9f34's and this landing's head's.

The unit, #85–#86. The Codex root made it, and its maker account says so of itself: "Ruling100 bounded ordinary engineering under recorded PR77; root authored this unit." The inventory's unit 33, bounded-as-recorded-console-pr77 (exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json; the records branch, read at a0f41846), each review in its report's own words. Door 4645: "SAFE for the exact bounded frontend feature and builder-authored routine copy on `173274fc65f5319a55b01d853965445498bf4ca2`, tree `cb00756453f7c64a6d90bb2c7605bd3a204a0906`.", "This is an independent nonbuilder judgment, not concurrence with4651 or a borrowed runtime signature. Root authored the product/witnesses."; its copy disposition: "All new final fragments and the conditional reuse below are justified ordinary engineering under ruling100, changing no promise."; and what it did not run: "My lane was source/evidence-only; no new test, import, browser/server or resource run occurred." Door 4651: "SAFE within the bounded stored-recorded_at UI specification", "at final `173274fc65f5319a55b01d853965445498bf4ca2`, tree `cb00756453f7c64a6d90bb2c7605bd3a204a0906`", "I investigated prior feasibility but authored neither product nor committed witnesses. Root is this unit's maker.", and its own runs: "42/42 PASS,1.44s; exit0." on the exact final Ledger.test.tsx and "19/19 PASS,1.05s; exit0." on its own independent probe. The signature is that final report: its "Append-only case-count correction — 2026-09-29 IST" corrects one count ("The earlier sentence “The committed42 retain the19 incumbent cases” misstates runtime case counts.") and says "All verdicts, hedges, resource-release statements and holds remain unchanged."; its predecessor, as-recorded-console-DOOR-4651.before-case-count-correction.md, is byte for byte the first 19,410 bytes of the carried final and is not carried separately. Each door says it built none of the unit. No bypass door is on record, and none is owed, because no instrument changes (below).

The mark, f3456576 and 274d9f34, on no inventory unit, made on 173274fc by maker 4724 ("Maker 4724 (Claude Opus 5.5)." in both bodies). Its account: the mark, `<p className="exportnote">DRAFT, not locked</p>` in Ledger.tsx, is "a paragraph of text, not a control. It has no `aria-hidden` and no `hidden`."; "The lexicon rule applied: the mark is chrome, not a wire word, so nothing may register it, and DESIGN.md is untouched."; the witness red first at f3456576: "The result line is `Tests  1 failed | 42 passed (43)`, with `AssertionError: expected [] to have a length of 1 but got +0` at `Ledger.test.tsx:906:19`"; its sabotage of the mark at 274d9f34: "The same command then exits 1: `Tests  1 failed | 42 passed (43)`, with the same `AssertionError` at `906:19`.", "nothing else refuses this sabotage. The full suite was green before the witness existed." f3456576's body names the closed pull request as PR177; 274d9f34's body corrects it, pointing back: "The closed pull request is 311", PR-177 being the presumed ruling that closed it. Design door 4723 checked the marked screen at 274d9f34 against design/console/DESIGN.md, which it read whole ("`design/console/DESIGN.md` at the tip: 1,111 lines, §1–§12, every row of §11 including the long ones from A35 to A45, read in chunks;"): its verdict line is "SAFE", blocking "None.", and "Every token, size, colour and voice the control uses exists in the law. Nothing is minted." and "It is built from his tokens and carries his mark."; its own runs include the design guard, "`Ran 20 tests in 0.134s`", and the Ledger vitest, "`Tests  43 passed (43)`"; of the maker's evidence: "Red-first and the sabotage run are maker 4724's record. I did not reproduce them." Door 4723 does not itself state, in its report, that it built none of the change; it is a different agent id from maker 4724 and from the Codex root. Its eight advisories are the founder's weekly strike items, as PR-178 records them ("its eight advisories are the founder's weekly strike items and go to him by the digest"): A1 "The control sits above the ledger's header; this is his most likely strike."; A2 "The `who` class does nothing outside `.lentry`"; A3 "§2.4: the empty input's only visible boundary is its hairline."; A4 "Three clocks in two frames."; A5 "Words he may strike or seat."; A6 "The mark borrows `.exportnote`."; A7 "Compositions that depart from the nearest drawn or house precedent without minting anything."; A8 "Announcements, for a later real-browser and assistive-technology pass."

Ruling 147 (exchange/RULINGS_2026-09-30.md, on main), its selected option: "Operator screens are derived from your locked law, checked by a design door that did not build them, land marked 'DRAFT, not locked', and you lock or strike them weekly from screenshots." The new cutoff control now carries the mark, witnessed, and has been checked against DESIGN.md by design door 4723; doors 4645 and 4651, which signed before the ruling, did not check it against DESIGN.md. The mark's scope is the door's reading, disclosed here as PR-178 asks: "It is the quietest text in the form and does not name its scope: this control, not Screen 4's locked grammar." and, of the founder's intended scope for the mark, "(the control or the whole screen) cannot be determined from the ruling's text."; PR-178: "The mark's scope reading (this control, not the whole screen) is disclosed in the landing; the founder may rule the mark whole-screen." Other surfaces on the same page are unmarked and were not judged by the door ("`Holds.tsx`, `LateDisposition.tsx`, both present at the base before ruling 147, neither marked"). No path under design/ changes here.

Intermediate trees: #85 commits the unit's witnesses before its product change, its message saying "Runtime is not yet performed and no missing-import RED is claimed."; the root maker's selected run at it records "three selected tests reached successful current rows, then failed because label 'Recorded on or before' is absent. Actual3failed/39skipped/42collected,4.23s."; f3456576's own witness fails at it by design ("Tests  1 failed | 42 passed (43)", above), cured by 274d9f34. No oracle or full vitest run was recorded at those two intermediate commits, and the merge by --rebase puts them on main as commits (door 4708's A2); 274d9f34 is the cut.

Evidence, 5 new files, copied from the records branch at a0f41846 through copy-report.py (the same blob, 88cc30ac, as exchange/session-prepared-2026-09-25/scripts/copy-report.py there), each source first checked byte-equal to that branch's blob: #311's three, evidence/doors/as-recorded-console-2026-09-30/ DOOR-4645.md and DOOR-4651.md and evidence/makers/as-recorded-console-2026-09-30/MAKER-HAND.md (whose sha256 17f51db08b2e… is the digest both unit doors record for the maker account); and evidence/makers/ledger-cutoff-draft-mark-2026-09-30/MAKER-4724.md and evidence/doors/ledger-cutoff-draft-mark-2026-09-30/DESIGN-DOOR-4723.md, each source headed by the orchestrator's note that it was saved byte for byte from the agent's hand-back. copy-report.py redacted 3 occurrences of the build machine's account name in MAKER-4724.md, in paths, and wrote its first-line disclosure there; the other 4 copies are byte-equal to their sources (1 of them, DOOR-4651.md, carries its own earlier first-line disclosure). None carries a `<64 hex digits>  <path>` line, so none is transformed. The repository's person-data guard over every line of the 5 copies and of the appended text: 0 flagged.

The recorded oracle: exchange/session-prepared-2026-09-25/reviewed-local-integration-r15-oracle.log reads "Exact source 173274fc65f5319a55b01d853965445498bf4ca2" and "== RESULT: GREEN ✅ ==", with judgment-invariants and exit-drill WAIVED as on every run, and reviewed-local-integration-r15-invocation-result.json reads source 173274fc65f5319a55b01d853965445498bf4ca2, exit 0, finished 2026-09-28T18:51:12.410279+00:00; it is the integrating Codex hand's record (L5's carried records door 4651 checked its R15 row against its originals). The oracle ran 173274fc, not the cut: the two mark commits touch only web/src/console/Ledger.tsx and web/src/console/Ledger.test.tsx (git diff --name-only 173274fc 274d9f34), and git diff --quiet 173274fc 274d9f34 -- . ':(exclude)web' exits 0, so every path outside web/ the oracle ran is the cut's. The oracle does not run the web tests. Vitest at the cut is maker 4724's run at 274d9f34, "Test Files  11 passed (11)", "Tests  370 passed (370)", and the build "✓ built in 406ms", and design door 4723's Ledger run above, 43 of 43; the orchestrator's earlier run at 173274fc (exchange/session-prepared-2026-09-25/web-173274fc-20260930/, "Tests  369 passed (369)") is of #311's web tree, 2515eb0d, not the cut's. This pull request's CI runs vitest on the cut's web tree, 089811ec.

No register entry. The three paths are a console component, its witness and its stylesheet; none is a checker, gate, guard, workflow or tools/ file (Ledger.test.tsx witnesses the Ledger component and checks no other code). The mark is product chrome and a witness of it: its maker: "The lexicon rule applied: the mark is chrome, not a wire word, so nothing may register it, and DESIGN.md is untouched."; door 4645: "No backend, authentication, export, event lexicon, guard, design canon or sealed path is edited."; door 4651: "No auth, lexicon, payload projection, export/verifier, schema, sealed path or guard implementation changes occur." No ledger row moves: exchange/CAPABILITY_LEDGER.md and exchange/CHECKER_CHANGES.md are untouched. session/HANDOFF_LOG.md gains one entry line after a blank line.

The backup refs: none pushed. f50ff788, 173274fc and every product commit the unit reports name are on origin/codex/governed-handoff-root-r3, except 7ef5c855, the earlier backend unit door 4645 names, which is on origin/codex/as-recorded-ledger-4650 (pushed with L2); f3456576 and 274d9f34 are on origin/claude/gh-ledger-cutoff-draft-mark-4724, and the orchestrator also cherry-picked them onto the candidate (PR-178: "The mark commits are on the candidate (`5d5a58eb`, pushed) by the orchestrator's cherry-pick, so the candidate stays the superset."), where they have other shas; this cut's branch was created from main at 13:36:11 IST and carried at 13:36:12 IST (the branch's reflog).

The carried commits keep their makers' trailers — each `Landing-Basis` there is the maker's own dated declaration at the time it was made (2 of 4, #85 and #86, say `unattended under the door` and that a nonbuilder review or signature is owed; 2 of 4, the mark commits, say `founder 2026-09-30 · ruling 147`, counted with git interpret-trailers --parse), and each carried commit's `-x` line names its source sha; this landing's own basis and review are on this records commit. Merged by --rebase, as L1 to L5 were (L5's seven commits stand one by one on main from 6efd8538 to b18c0420), where exchange/THE_HANDOFF.md §4.6 and scripts/land.sh say --squash (PR-149 (5)), so that each carried commit keeps its own trailers and -x line; the landed shas are assigned by the rebase merge. Two statements depend on how the merge is made, and both are disclosed: "Merged by --rebase" holds only if the live turn merges with --rebase (a --squash would fold away the -x lines, and the intermediate trees above with them); and §4.6 (3)'s letter reads a libration-door COMMENT as a refusal, while this landing's merge conditions (PR-157 (4), in exchange/PRESUMED_RULINGS.md on the records branch at 4f71ecb5) rest on ruling 89, in which the CI door is advisory, and on ruling 28 (rule 28 of exchange/STANDING_AUTHORITY.md, lines 69–71 at main, line-wrapped there), under which "A checker that **cannot** judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed." — that divergence is disclosed here as the --squash one is.

web/src/console/Ledger.test.tsx is touched by two picks (f50ff788 of the unit, f3456576 of the mark) and web/src/console/Ledger.tsx by two (173274fc, 274d9f34); the mark's maker commits are the mark commits themselves, on no inventory unit; the blob compared below is the last pick's, and every picked commit's hunk lines are byte-identical to its carried commit's (0 mismatches outside the map, compared per picked commit at the cut).

The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for 3 of 3 compared files between the picked commits and this landing's head; 0 file(s) differ only by main's own movement in the file since the maker's base, and 0 file(s) only because several picked commits from separate branches touch the same file, the picked hunk lines (the + and − lines of git diff <commit>^ <commit> -- <path>) byte-identical to each maker's, compared per picked commit at the cut; 0 generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check.
- `web/src/console/Ledger.test.tsx` — blob `b8979065184e` at the maker commit `f3456576` (the last of the picked commits touching it), `b8979065184e` at the landing head (identical)
- `web/src/console/Ledger.tsx` — blob `5902f67f30a7` at the maker commit `274d9f34` (the last of the picked commits touching it), `5902f67f30a7` at the landing head (identical)
- `web/src/console/console-shell.css` — blob `f06a62e63929` at the maker commit `173274fc` (the last of the picked commits touching it), `f06a62e63929` at the landing head (identical)

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over the records commit as first made, whose tree is 640096750d9aa37340f0f220e2913a2ea4acddb0, this commit's own tree (5 commits, 9 paths; 0 digest claims added, 0 checkable; person-data clean over 1077 added lines in 9 files); it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status.

Landing-Basis: founder 2026-09-30 · rulings 122 and 147 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part); the design door under ruling 147: design door 4723 (its report is carried in this records commit)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

## What I did not do, and where I departed
1. **Design door 4723 does not state in its own words that it built none of the change.** The message says so plainly, and names the separation it does state ("maker 4724's record. I did not reproduce them.") and the different agent ids. I did not invent an independence sentence for it.
2. **I cite PR-178 as well as PR-177**, because PR-178 is where the SAFE, the advisories-as-strike-items, the scope disclosure and the candidate cherry-pick are recorded.
3. **Pushed nothing but the landing branch.** The mark branch was already on the remote; the old #311 branch is untouched.
4. **I ran no vitest myself.** The evidence at the cut is maker 4724's 370 and the design door's Ledger 43, both quoted from their reports; this PR's CI runs vitest on `089811ec`.
5. **No attribution line in the PR body,** per the ceremony.
6. **No slips this round.** No `cd`, no zsh-modifier slip, no file outside `S/4715/` and the worktree.
7. **Never-list:** no merge, wait, poll, force-push or push to main. No sealed file touched; W2 and C not edited; no agents spawned.
8. **Worktrees:** the r2 worktree is left clean at `f8b8bb87`: `~/Work/.libration-platform-worktrees/land-l6-r2-2026-09-30`. The #311 worktree (`land-l6-2026-09-30`, clean at `528f8020`) is also still in place, since you did not say to remove it.

## Could not verify
- **The design door's non-building is not in its own words** (item 1 above).
- **No oracle ran the cut itself.** The R15 oracle ran `173274fc`; the cut differs only under `web/` (exit 0, pasted in the message).
- **No full vitest run at the cut by an independent hand:** the design door ran the Ledger file only (43). CI will run all of it.
- **Intermediate trees are disclosed, not cured:** #85 has the witnesses before the product, and `f3456576` has its witness red by design. The rebase merge puts both on `main`.
- **CI and the door's verdict on #312:** in progress when read.

## Closure
- **Revert:**
  - Before merge: close #312 unmerged.
  - After a rebase merge: `git revert` the five landed commits newest first (the records commit, then the mark's feat and test, then #86 and #85). Reverting only the two mark commits would leave the control unmarked, against ruling 147.
- **Branch sha pushed:** `f8b8bb871127176b9a8ab710c65276f32eaa9149` (tip built on: `b18c04203c89c0691a776ba8ec917772dd365236`).
- **Container:** none was created; the count matching 4715 is `0`. No background work remains.
- **Scratch:** everything is under `S/4715/`: `l6r2src/`, `C_PIN_L6R2`, `copy_l6r2.py`/`.log`, `manifest_l6r2.py`/`.txt`, `quotecheck_l6r2.py`, `l6r2-presumed.txt`, `l6r2-msg-head.txt`, `l6r2-msg-first.txt`, `l6r2-msg-final.txt`, `l6r2-trailers.txt`, `check_l6r2_first.txt`, `check_l6r2_final.txt`, `unittest_l6r2.txt`, `l6r2-cp.log`, `pr_body_l6r2.py`, `l6r2-pr-body.md`, `l6r2-pr-title.txt`.
