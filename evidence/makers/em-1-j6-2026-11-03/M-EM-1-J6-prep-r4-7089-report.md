*Saved verbatim from the report of maker 7089 on EM-1-J6; nothing below this line is added or removed.*

# 7089 — FINAL: EM-1-J6 landing prep round 4, the cure folded into one commit and the manifest refreshed for it

Worker 7089 (Opus 5.5), maker, stream L, under root 6319. I made neither the cure nor any report I place here.

Notation: W is the reviews folder, H the hand's checkout, `<T>` my worktree `<HOME>/Work/libration-worktrees/prep-7089`, `<F>` my fresh GitHub clone of main `<HOME>/Work/libration-worktrees/fresh-main-7089`, `<S>` my scratch folder under the session scratchpad (`<S>/i/origin.git` the stand-in origin, `<S>/hand` the stand-in hand, `<S>/merged` the scratch merged tree). Paths such as `scripts/…`, `evidence/…`, `msgs/…` and `saves/…` are relative to this report's folder. Every time is UTC, from `date -u` or a script's UTC clock.

## Status first

- **Brief:** sha256 checked with `shasum -a 256` before reading: `1e34082ace2058c9692f20422018a2ddcbaeb101e6e7a44e7dd65146872b9afc`, the pinned value.
- **Clock:** STARTED records `2026-11-03T07:06:20.810524+00:00` (the file did not exist before); mandatory stop 09:36:20Z.
- **Tip built on:** `78f7dd27355ef71a6930180f6fc58a168906f57f` (maker 7063's head of `claude/em1-j6-prep-7023`), by the brief's own `worktree add --detach` (it printed `HEAD is now at 78f7dd273 landing prep: the EM-1-J6 manifest places door 7059's report and makers 7023's and 7062's in its lane`), then `git switch -c claude/em1-j6-prep-7089`.
- **Main for every measurement:** `39432d8cf3698e2c5c53c455cf8a6389da70b460` (`git ls-remote` of GitHub's main printed it; `git clone --branch main --single-branch` into `<F>`, `clone exit=0`, `rev-parse HEAD` printed it, porcelain `0`).
- **Commit 0, the fold:** `4b2492754f8220754f4a5047191413532da1eaee`, parent `78f7dd273`, tree `2389e3c49692cb4dd3d4437711b3a648553b874e`, equal to `83cbf9c7b^{tree}`.
- **Commit 1, the manifest:** `a5e8894dbf08c617af22eb7427ac5cd122adc3f4`, parent `4b2492754`, made with `git commit -F msgs/m2.txt` (the raw body equals the file: `raw body equals m2.txt: True`).
- **Branch:** `claude/em1-j6-prep-7089`, head **`a5e8894dbf08c617af22eb7427ac5cd122adc3f4`**. **Pushed to origin: nothing.** The head went only to my stand-in, as `refs/heads/claude/em1-j6-prep-7023`.
- **For root, the branch name.** My two commits fast-forward `claude/em1-j6-prep-7023`, which GitHub holds at `78f7dd273` (`git ls-remote … 'refs/heads/claude/em1-j6-prep-*'` printed only that ref, at that sha). `[unit].branch` still names it, because the engine checks `--tip` against that branch's head on origin. Root's push would be `a5e8894db:refs/heads/claude/em1-j6-prep-7023`. Pushed under `claude/em1-j6-prep-7089` instead, `[unit].branch` must change in a new commit or `check` refuses. Pushing maker 7076's own branch head (`83cbf9c7b`) instead would publish `3148d5dda`'s tree, which the fold exists to keep out.
- **Main moved while I worked.** My run was interrupted (a dropped API connection; root's message after it, read at 08:45Z). Root said main is now `ead2fdcb2834b9a1c63dd420805f5d1e0e2daef9` (the RULINGS-RECORD-A42 landing) and told me to rehearse check and dry over a fresh clone at that commit instead of `39432d8cf`. I did (`<F2>` = `<HOME>/Work/libration-worktrees/fresh-main-7089-ead`, `clone exit=0`, `rev-parse HEAD` printed `ead2fdcb2…`, porcelain `0`). Between the two commits main's `tools/landing` gains one file, the other unit's manifest (`git diff --stat 39432d8cf ead2fdcb2 -- tools/landing`: `1 file changed, 406 insertions(+)`), so the engine's code is the same. The rehearsal at `ead2fdcb2` is the result of record (section 3). The measurements at `39432d8cf` stay as dated evidence: the size paragraph's figure, the tests and the first screens.
- **Tests:** both modules green on macOS, worker 7089, run on the scratch merged tree over `39432d8cf`. They started only after the gate marker STREAMS/GATE-ACTIVE (root's, for another unit's gate) was removed: the runner waited from 07:29:48Z to 08:15:59Z, checking every 60 s (section 3).

## 0. The fold (item 0)

`git commit-tree '83cbf9c7b^{tree}' -p 78f7dd27355ef71a6930180f6fc58a168906f57f -F <S>/msg-fold.txt` printed `fold=4b2492754f8220754f4a5047191413532da1eaee`; `git reset -q --keep 4b2492754…` moved my new branch from its parent to it (a fast-forward of a branch nothing else holds; no commit was discarded). Then:
- `git rev-parse HEAD^{tree}` and `git rev-parse 83cbf9c7b^{tree}` both printed `2389e3c49692cb4dd3d4437711b3a648553b874e`; `git diff --quiet 83cbf9c7b 4b2492754` exited `0`.
- The message is in my own words: it says it is maker 7076's two commits folded unchanged, why (the first commit's own tree held a comment line later re-worded), what the change does, and it ends with the two trailers. It names no pull request, no CI run and no ruling.
- The lead, copied as `r241_lead_fold.py` with M = `78f7dd273` (`diff` shows that one line; sha256 `3eebe418af9d78c4`, the same bytes as maker 7076's copy), over the fold alone (`evidence/r241-lead-fold.txt`): `T1 lines 27 T2 added non-empty lines 145`, `rulings files 18 founder files 15`, T1 one run, `run PASS … class=session URL`, T2 `window>=24 runs 0`, seven quoted spans skipped for having no letter or digit (`:1287`–`:1293`), **`FAILING HITS: 0`**.

This is rule R1's identical-tree rebuild; no code door is owed for it. The fold commit's tree is `83cbf9c7b`'s, which doors 7081 and 7082 read.

## 1. Files changed

| commit | path | change (`git diff --numstat`) | lines | bytes | sha256 (16) | blob |
|---|---|---|---|---|---|---|
| `4b2492754` (fold) | `packages/spine/tests/test_overlay_release.py` | +156 −15 over `78f7dd273` | 2,382 | 136,929 | `89f60525bc0e141c` | (that of `83cbf9c7b`) |
| `a5e8894db` (manifest) | `tools/landing/manifests/em-1-j6.toml` | +226 −15 over `4b2492754` | 1,038 | 46,854 | `3285a251d0978cb3` | `a04308734ac22b674f1c93eec3a56f2e18ced4f0` |

- `git diff --stat 83cbf9c7b HEAD` printed ` tools/landing/manifests/em-1-j6.toml | 241 ++++++++++++++++++++++++++++++++---` and ` 1 file changed, 226 insertions(+), 15 deletions(-)`.
- `git log --oneline 78f7dd273..HEAD` printed exactly two lines: `a5e8894db landing prep: the EM-1-J6 manifest places the reports on the test-only cure and the earlier banner door` and `4b2492754 test_overlay_release: the eight claimed-owner clock witnesses wait together`.
- Worktree porcelain `0` after the commit. No SQL is added or edited, so the tenancy guard is not owed. No member-facing words were written.

## 2. The manifest, item by item (old lines at `78f7dd273`, new lines at `a5e8894db`)

**Item 1, the lines maker 7076's §8 lists:**

| 7076 §8 | old | new | cure |
|---|---|---|---|
| final maker paragraph | 18-23 | 21-28 | The final maker is now this prep's report; the paragraph lists what this commit places, and the earlier prep commits now include 7063's (which placed door 7059's report). |
| prep commits account | 22-23 | 26-28, and 29-36 (new) | The earlier prep commits each changed only the manifest; a new paragraph says the prep stage also holds one commit that changes a test module (item 3). |
| `final_maker` | 253 | 277 | `M-EM-1-J6-prep-r4-7089-report.md`, sha256 `at-dry`. |
| `split_bytes` comment | 238-251 | 254-275 | The dated 2026-10-31 measurement is kept word for word. A dated 2026-11-03 re-measurement is added (264-271): D taken as 446,054 bytes, the code PR's diff as my trial dry printed it with placeholders for the two reports (the landing's own writes inside it); A 195,891 = 81,653 (largest banner door report in REC that day, door 7066's) + 114,238 (largest maker report on this unit, still 6491's); D + A = 641,945, so 650,000 stays (line 276 unchanged). |
| the three dated dispositions | 527, 611, 725 | 558, 642, 756 | Now: left with the hand, answered in part since; the hosted run timed the shard out, the prep stage's test-only cure has the waiting witnesses wait together, and the hosted run measures the shard again before any merge. |

How the size figures were measured: the trial dry (`evidence/w2-i-t1-dry.txt`, PACKAGE `5e6cde05a8ed1bc8`, over a manifest equal to the final one except for the new split paragraph and four comment re-wraps) printed `The code PR: its diff, measured as the CI door measures it, is 446,054 bytes`. The dry at the final head printed **446,861 bytes** (the 807-byte difference is the added comment text). The largest-report figures came from `ls -l` of H's REC filtered by name: `81653 DOOR-EM-1-J6-banner-r2-7066.md` the largest `DOOR-*-banner*`, `114238 M-EM-1-J6-j6-r3-6491-report.md` the largest `M-EM-1-J6-*`. Counting from the final dry: 446,861 + 195,891 = 642,752, also under 650,000. Not established: the real signing door's report size (the allowance assumes it is no larger than 81,653 bytes).

**Item 2, the population (rule E2 with E2-P).** The saves are in decision H's form (`scripts/saves_7089.py`, `evidence/saves-check.txt`, `equal True` four times): the header line naming role, number and EM-1-J6, one empty line, then the FINAL.md bytes. Door 7066's save was already in H's REC as `DOOR-EM-1-J6-banner-r2-7066.md`; I reused its exact bytes, after checking that they are decision H's form over W/7066/FINAL.md (`decision H form over W/7066/FINAL.md True`).

`scripts/e2_7089.py` (7084's with its first line and glob changed) runs main's `carry.report`, `carried_bytes` and `guard` from `<F>`, then `r241_6509.py --textfile` on the carried bytes, then counts E2-P lines (`evidence/e2-run1.txt`, all 35 saves of the stand-in hand):

| save | bytes | sha256 (16) | carry reads (kind, agent, round) | NEW | E2-P lines | guard (main's code) | last | placed |
|---|---|---|---|---|---|---|---|---|
| `DOOR-EM-1-J6-banner-r2-7066.md` (REC, reused) | 81,653 | `efa5fa4c437e97ac` | door, 7066, 2 | 0 | 0 | passes | SAFE | lane |
| `M-EM-1-J6-prep-r3-7063-report.md` (REC) | — | `b263a804d72a9353` | maker, 7063, 3 | 0 | 0 | passes | other | lane (moved from final maker) |
| `M-EM-1-J6-wait-7076-report.md` (new) | 43,801 | `59cf4106e9e016f8` | maker, 7076, first | 0 | 0 | passes | other | lane |
| `INV-EM-1-J6-wait-7072-report.md` (new) | 33,942 | `905ab9fa700c5cef` | investigator, 7072, first | 1 | 1 | refuses: 1 receipt-shaped string | other | not_carried |
| `DOOR-EM-1-J6-wait-ordinary-7081.md` (new) | 42,658 | `826c10cc58fecb52` | door, 7081, first | 0 | 1 | passes | SAFE | not_carried |
| `DOOR-EM-1-J6-wait-bypass-7082.md` (new) | 34,903 | `6983d91ae602a9c5` | door, 7082, first | 0 | 0 | refuses: 3 receipt-shaped strings | SAFE | not_carried |
| `M-EM-1-J6-prep-r4-7089-report.md` (this report) | at-dry | in COMPLETION.json | maker, 7089, 4 | COMPLETION.json | | | | final maker |

Full sha256: 7066 `efa5fa4c437e97ac1a9f9d7d1467f1c691426d3d9201507e3de2a30a186a32f0`; 7063 `b263a804d72a9353183f6ac65e66c5e7957066c9a11eccaff001d8efa25433ea` (H's REC copy equals W/7063/saves' and its body equals W/7063/FINAL.md); 7076 `59cf4106e9e016f8ec0838bfd72899b6abcadde1929cfafa13e8211eefad0177`; 7072 `905ab9fa700c5cef4482acad2f55f73a59b29840c4f274df3de0dd1fd6bbd26f`; 7081 `826c10cc58fecb52d6e97956a38f9b1b856aff54046c193ec07d4e6d499d0394`; 7082 `6983d91ae602a9c5fd8257a11167f602cac98a3b5776349cfc6a00f9893b5c21`. Report bodies: 7072 33,830 bytes, sha256 `fd41a210d0350798…` (newer than the `c8ce5012…` draft maker 7076 was admitted on; its top line now says COMPLETE); 7076, 7081 and 7082 equal to my admission record's digests.

What each hold rests on, by kind only (I read each flagged line and print none):
- 7081, E2-P line 7: the absolute path of its own scratch folder in the session scratchpad, a private reference under E2-P.
- 7072, E2-P line 220: a home location with a leading tilde; plus one NEW run and one receipt-shaped string.
- 7082: the receipt-shaped strings alone. **For root:** over the scratch merged tree the same guard passes for both 7082 and 7072 (`evidence/guard-merged.txt`): the strings name identifiers this unit adds. I followed E2 as the scripts before me measure it (main's engine over main's code), as the hand did for 6487, and the reason says "over the code without this unit". If root reads E2's guard as the dry's own (over the merged tree), 7082 moves to the lane by moving one row; its decision rows stay valid either way.
- My E2-P regex also flags 7062's lines 63 and 171 (a bare temporary-folder mention). That report stays in the lane as placed before me: door 7066's A9 found those lines no private reference under E2-P, and I agree.

**The names.** The cure gets its own layer, `wait`, described in the save-name comment, because the brief fixes this prep as `prep-r4` and the prep layer's rounds count the prep makers. `carry.report` reads every new name as intended (table above): `-r(\d+)-` gives 7066 round 2 and me round 4; the four `wait` names carry no round (first reads); the agent comes from the name, since no heading carries `DOOR`, `MAKER`, `INVESTIGATOR` or `WORKER` followed by a four-digit number. Glob witness (`scripts/globs_7089.py`, `evidence/w5-globs.txt`): `my names 36; matched by my glob 36; unmatched []`; every glob on main and on the five other prep branches in H prints `my names matched []`. H's REC today holds the 31 earlier names; **root must add the four new saves in `saves/` and this report's save before its dry.**

**Decisions** (new lines 859-1038): one row per advisory id, 30 rows. Door 7066 round 2, A1-A14; door 7081 round 1, A1-A9; door 7082 round 1, A1-A7. 7072 and 7076 have no advisory ids (`ids []` by the engine's heading form), and neither is a door. Coverage (`scripts/coverage_7089.py`, `evidence/decisions-coverage.txt`): `reports 23; ids in the reports 138; ids in the rows 138; rows 116`, `missing []`, `extra []`, `duplicates []`.
- 7082 A1 is disposed as the brief directs: a property the five bodies already had before the cure, by the door's syntax-tree equality; the older-than strengthening is left with the unit's makers and not claimed as done.
- 7081 A6 and 7082 A6 (the first commit's tree): answered by the fold.
- 7081 A9 (the manifest goes stale): answered by this commit.
- 7066 A3 (6487's reason called the receipt check the tree's person-data guard): answered; line 304's reason now names the engine's receipt-shape check.
- 7066 A4: routed by the hand to the next records landing, as the 7059 A2 row says.
- The other rows are noted or left with the unit's makers or the hand, each with its reason in its row.

**Item 3.** The prep-stage cure is stated in the hand's own words in two places, with no PR number, no CI run id, no quotation and no ruling citation: the header (29-36) and a new last paragraph of `[substance].what_it_is` (line 323), which enters the landing texts. The B1 measure is in the witnesses section below.

**Item 4, the sweep** (every comment, field and row read again at `a5e8894db`; each line below is true at this head):

| line(s) at head | what was checked | why it is true now |
|---|---|---|
| 13-16 | signing door paragraph | unchanged; 7059's report still in the lane |
| 17-19 (new) | a banner door that signed an earlier package | 7066 ended SAFE on the package before the cure; it is a lane row (291) and signs nothing here |
| 21-28 | final maker and earlier prep commits | matches `git log` over `7d9185ace..HEAD` (64e476e8f 7023's; 86e19764e the hand's; b716065f0 and ac84fe8ec 7062's; 78f7dd273 7063's), each changing only the manifest |
| 29-36 (new) | the prep-stage cure | the fold changes only the test module (`--numstat`), its tree is 7076's second commit's; 7072 measured, 7081 and 7082 judged |
| 37-38 | save header form | the new saves use it (`equal True`) |
| 40-45 | save names | `wait` and the three prefixes added; carry reads each as intended |
| 47-53 | lane and held reports | the two clock-expired doors (6580, 6581) and 6575 still held for those reasons; the general rule covers the new holds |
| 54-56 (new) | the four reports on the cure | 7076 lane; 7072, 7081, 7082 held, each for the kind its row gives |
| 57-58, 60-63 | basis, settings row | the cure adds no ruling, setting or migration |
| 66-83 | the earlier record | unaffected; the closing sentence (records table = lane, not_carried, final maker, signing door) still holds |
| 94-95 | `[deps]` | no migration is added |
| `[unit]` | id, title, branch, tip, base, rulings | unchanged and still true; branch: see Status |
| 254-263 | dated 2026-10-31 measurement | kept unchanged as history |
| 264-271 (new) | dated 2026-11-03 re-measurement | figures above, each from a command |
| 272-275 | cap and whole-unit sentences | 650,000 stays under 761,123 and the 800,000 cap |
| 277 | final maker | this report's name |
| 290-292, 313-315 | new rows | E2 table above |
| 304 | 6487's reason | now names the engine's receipt-shape check (7066 A3) |
| 320-322 | `what_it_is`, first three paragraphs | the overlay module still gains the witnesses of both acts |
| 323 (new) | the cure in `what_it_is` | as the fold's diff and 7076's map show: 65 assertions and 15 waits unchanged |
| `what_it_does_not_do` | three bullets | the cure adds no migration, setting or witness of a tenant predicate |
| `checker_moves` | witness moves on main | the eight restructured witnesses are new in this unit, not moves of main's |
| `merge_note`, `revert` | merge files and revert | the dry merged as declared, three files on both sides; the squash revert unchanged |
| 558, 642, 756 | the three A3 dispositions | re-worded, item 1 |
| 786 | 7059 A3 row: "the guard reads that string" | the receipt-shape check is part of the engine's guard (`carry.guard`'s docstring), so the row stays true beside 304's new words |
| 792, 858 | 7059 A4 and A15 rows | 6575 still held for its one path; the records table still names 7059 as no signing door |
| 859-1038 | new decisions | coverage `missing []` |

## 3. Witnesses, each with its verbatim result line

**check and dry at main `ead2fdcb2` (root's instruction; the rehearsal of record)** in `<F2>`, with that clone's own tools/landing on PYTHONPATH, a new stand-in `<S>/j` and the same stand-in hand (`scripts/standin_7089_ead.sh`, `scripts/w2_7089_ead.sh`: the scripts below with the clone, main and stand-in folder changed; `evidence/standin-ead.txt`, `evidence/w2-j-e1-check.txt`, `evidence/w2-j-e1-dry.txt`):
- stand-in: `j standin main ead2fdcb2834b9a1c63dd420805f5d1e0e2daef9 clone HEAD ead2fdcb2834b9a1c63dd420805f5d1e0e2daef9 origin-url <S>/j/origin.git ls-remote ead2fdcb2834 porcelain 0`
- `j e1 check exit=0: CHECK: every pre-merge refusal passed for EM-1-J6 on main at ead2fdcb2; register entry 41 is next; nothing written`
- `j e1 dry exit=0: PACKAGE 6ae398b809e94cd9 — the texts are in <S>/j/w2-j-e1-out; the signing door's report must quote this line.`
- Code PR against split_bytes: `The code PR: its diff, measured as the CI door measures it, is 450,311 bytes, against the hand's 650,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it.` With the manifest's allowance A (195,891) this gives 646,202, still under 650,000 but closer than the dated 39432d8cf figure in the manifest's paragraph. The 3,450-byte rise comes from main's newer files in the merge's texts. I did not re-word the dated paragraph: the brief allows one manifest commit, and the paragraph is true as dated.
- Records lane: `The records lane: 14 reports in 2 part(s).`
- `CHECKER_CHANGES.md: main's file whole, then the unit's 862 lines over 7d9185ace whole, no line dropped`; `would append the six-line entry after the log's line 1729`; `j clone porcelain after: 0`.
- The texts screen over this dry (`evidence/w4-texts-e1.txt`) printed exactly the same eleven result lines as the 39432d8cf dry below, NEW 0 and `private-reference lines 0` in each. The B1 measure (`evidence/proof-b1-e1.txt`) printed `set aside (file not on main at the base): []` and **`outside law list not in it []`**.
- The hand held this report's placeholder. The check and dry with its saved form, at `ead2fdcb2`, are in COMPLETION.json (`witness_6_*`).

**check and dry at `39432d8cf`, the brief's pin, before main moved** (dated evidence), in `<F>`, with main's own tools/landing on PYTHONPATH and the stand-in hand (`scripts/standin_7089.sh`, `scripts/w2_7089.sh`, copies of 7084's; `evidence/standin.txt`, `evidence/w2-i-h1-check.txt`, `evidence/w2-i-h1-dry.txt`):
- stand-in: `i standin main 39432d8cf3698e2c5c53c455cf8a6389da70b460 clone HEAD 39432d8cf3698e2c5c53c455cf8a6389da70b460 origin-url <S>/i/origin.git ls-remote 39432d8cf369 porcelain 0`
- `i h1 check exit=0: CHECK: every pre-merge refusal passed for EM-1-J6 on main at 39432d8cf; register entry 41 is next; nothing written`
- `i h1 dry exit=0: PACKAGE d098892a81f3ea31 — the texts are in <S>/i/w2-i-h1-out; the signing door's report must quote this line.`
- Code PR against split_bytes: `The code PR: its diff, measured as the CI door measures it, is 446,861 bytes, against the hand's 650,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it.`
- Records lane: `The records lane: 14 reports in 2 part(s).` (14 = the eleven lane rows before me plus 7063, 7066 and 7076.)
- The hand held the 31 REC saves, my four new saves and a placeholder of this report (a header, a heading and one line; never saved in W or REC), so this PACKAGE is that run's only. The check and dry with this report's saved form are in COMPLETION.json (`witness_6_*`).
- Console: `Would insert 136 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1723.`; `i clone porcelain after: 0`.

**Ruling 241, the dried texts and the manifest** (`r241_6509.py`, sha256 `52c7294d196ffd55`, head `a5e8894db`; `scripts/texts_7089.sh`, `evidence/w4-texts-h1.txt`, `evidence/r241-manifest.txt`): `corpus: rulings blobs 18 founder files 15 normalized chars 1390940 distinct windows 1315717`.
- `land-msg.txt exit=0: FAILING HITS: 16 | by class: {'PRIOR': 16} | T1 0 T2 16 | messages 0 | private-reference lines 0`
- `banner.txt exit=0: FAILING HITS: 10 | by class: {'PRIOR': 10} | …`; `banner-wrapped.txt … FAILING HITS: 8 | by class: {'PRIOR': 8}`; `banner-wrapped-joined.txt … FAILING HITS: 10 | by class: {'PRIOR': 10}`; `log-entry.txt … FAILING HITS: 7 | by class: {'PRIOR': 7}`; `README-doors.md … FAILING HITS: 4 | by class: {'PRIOR': 4}`; `README-makers.md`, `README-records-1-doors.md`, `README-records-1-makers.md`, `README-records-2-doors.md`, `README-records-2-makers.md` each `FAILING HITS: 1 | by class: {'PRIOR': 1}`; all `private-reference lines 0`.
- `manifest at a5e8894db exit=0: FAILING HITS: 19 | by class: {'PRIOR': 19} | T1 0 T2 19 | messages 0`
- **NEW 0 in every text and in the manifest.**

**The lead** (`W/STREAMS/tools/r241_lead.py`, sha256 `48d8afe66d6d886f`, copied to `r241_lead_7089.py` with M = `83cbf9c7b916e92daedb0944a4563f634ed50259`; `diff` shows that one line; sha256 `840a0dacdadcce4c`), over `a5e8894db` (`evidence/r241-lead.txt`): `T1 lines 45 T2 added non-empty lines 196`, `rulings files 18 founder files 15`, T1 two runs, both `class=session URL`, T2 eight runs, all `class=path`, **`FAILING HITS: 0`**. The co_author PRIOR row did not show: that line is not among my added lines.

**Door 7083's B1 measure** (`scripts/proof_b1_7089.py`, 7084's script with its first line changed; `evidence/proof-b1-h1.txt`), over the head's dried texts: the law list holds 25 `path:line` cites; `rulings-file cites in own words, outside the law-list block: 7`; `set aside (file not on main at the base): []`; **`outside law list not in it []`**.

**Module tests** on the scratch merged tree `<S>/merged`: a shared clone of `<F>`. Running `git merge --no-ff --no-commit a5e8894db` left one conflict, in `exchange/CHECKER_CHANGES.md`. I resolved it by the engine's register-append rule (main's file whole, then the unit's 862 lines over `7d9185ace`; the base file is a prefix of the unit's, `True`), without the generated landing note the engine adds. Scratch commit `caf424ecf65bc83ae8acbd36595c20ad7d7a5a8b`, parents `39432d8cf` and `a5e8894db`, never pushed. Runner `scripts/w3_7089.sh` (7084's, with my worker id and a container listing filtered by docker to my own names), SPINE_TEST_WORKER=7089, macOS Python 3.14. It waits while STREAMS/GATE-ACTIVE exists or the oracle count is not 0, checking every 60 s. Its log (`evidence/w3-log.txt`; the run outputs are `evidence/mac314-*.txt`):
- `07:29:48Z wait: gate-active yes oracle 0`, then one line a minute, 46 in all; the oracle count read 2 during part of that window. The last is `08:14:58Z wait: gate-active yes oracle 0`. The gate marker read `root 6319: RULINGS-RECORD-A42 gate, set 2026-11-03T07:11:17Z`.
- `08:15:59Z mac314-test_landing_engine start; gate-active no; oracle 0; test agents 5`
- `08:30:53Z mac314-test_landing_engine: Python 3.14.3 Ran 117 tests in 890.451s OK  skip-lines 0 mac314-test_landing_engine exit=0`
- `08:32:43Z mac314-test_fictional_register: Python 3.14.3 Ran 13 tests in 107.718s OK  skip-lines 0 mac314-test_fictional_register exit=0`
- `my containers before removal: []`, then `my containers after: [] merged porcelain 0`.
- **Not run:** a re-run on a merged tree over `ead2fdcb2`. Root asked for the check and dry at the new main, not the tests, and my clock had about 45 minutes left.

## 4. Commands and their result lines (beyond those above)

| # | command | result line(s) |
|---|---|---|
| 1 | `shasum -a 256 W/7089/BRIEF.md` | `1e34082ace2058c9692f20422018a2ddcbaeb101e6e7a44e7dd65146872b9afc` |
| 2 | the brief's first command, then `cat W/7089/STARTED` | `2026-11-03T07:06:20.810524+00:00` |
| 3 | `git -C <H> cat-file -t` of 78f7dd273, 83cbf9c7b, 39432d8cf | `commit` ×3 |
| 4 | `git switch -c claude/em1-j6-prep-7089`; `rev-parse HEAD`; porcelain | `Switched to a new branch 'claude/em1-j6-prep-7089'`; `78f7dd27355ef71a6930180f6fc58a168906f57f`; `0` |
| 5 | `git ls-remote <GitHub> refs/heads/main` | `39432d8cf3698e2c5c53c455cf8a6389da70b460	refs/heads/main` |
| 6 | the fold, the tree proof, the lead over it | section 0 |
| 7 | `python3 -I -B scripts/saves_7089.py` | `equal True` ×4; `decision H form over W/7066/FINAL.md True`; `copied from H's REC: 31 names`; `hand holds 35 names` |
| 8 | `python3 -I -B scripts/e2_7089.py <S> <F> <F> 4b2492754… 1` | `evidence/e2-run1.txt` (section 2's table) |
| 9 | guard kinds over main's code, then over `<S>/merged` | `holds 3 receipt-shaped string(s)` (7082), `holds 1 receipt-shaped string(s)` (7072), 7081 and 7076 `passes`; over the merged tree both `passes` |
| 10 | trial dry 1 (`scripts/w2_7089.sh b35b109c6… t1`) | `i t1 check exit=0: CHECK: …`; `i t1 dry exit=0: PACKAGE 5e6cde05a8ed1bc8 …`; code PR `446,054 bytes` |
| 11 | lead and manifest screen over trial 2 (`802ee8810…`, the final tree with the final message) | `FAILING HITS: 0`; `FAILING HITS: 19 | by class: {'PRIOR': 19}` |
| 12 | trial dry 2 | `i t2 check exit=0: CHECK: …`; `i t2 dry exit=0: PACKAGE d51cb3c12eb3008c …`; code PR `446,861 bytes` |
| 13 | `git add …; git commit -q -F msgs/m2.txt`; `rev-parse HEAD`, `HEAD^{tree}` | `a5e8894dbf08c617af22eb7427ac5cd122adc3f4`; `b5a4c780456b77077845c75802930998c8831649` (trial 2's tree) |
| 14 | `ps -axo args= | awk …` (the oracle count) before each step | `0` |

## 5. What the brief asked that I did not do, or did differently

- **The rehearsal at `39432d8cf`.** The brief named that main, so I ran check and dry there first. Root's later message moved the rehearsal to `ead2fdcb2`, and I re-ran check, dry, the texts screen and the B1 measure there. The tests and the E2 table were not re-run at `ead2fdcb2`.
- **Pushing** to origin: the brief forbids it; nothing went past my stand-in.
- **7082 held rather than in the lane**: E2 as measured (section 2); root may read it otherwise.
- **The witness-6 check and dry with this report's saved form** cannot be in this report, since its save is these bytes; they are in COMPLETION.json.
- A Linux 3.12 run: the brief names macOS for the two modules; none was run.

## 6. Slips and disclosures

1. **Two throwaway trial commits**, `b35b109c64525cdcbc8de386ae3a78eeef8e1d6f` (trial 1) and `802ee88109c3904f5cb29a78c72cca67f94317d0` (trial 2), made with `git commit-tree` from a separate index file and never on any branch. Each went only to my stand-in as the dry's tip and was replaced there by a forced update of the stand-in ref. They exist as unreferenced objects in H's object store, which my worktree shares. I made them because the dry reads the manifest from a commit, and the size paragraph needed the dry's own figure before the one branch commit.
2. **A waiter that could not end.** I first waited on the E2 run with an `until … ! pgrep -f e2_7089` loop. Its own command line matched the pattern, so it could never end. I stopped it with the task tool after a few seconds and waited on the output file instead. Nothing else was affected.
3. The lead writes `fails.pkl` into its working folder. I ran it from W/7089, so the file lies there, outside every tree.
4. `evidence/standin.txt` first held the raw scratch path; I masked it to `<S>` in place.
5. The scratch merge resolved the register by hand, by the engine's rule, without the engine's generated landing note (section 3).
6. **My run was interrupted** by a dropped API connection, between the test run's end (08:32:43Z) and 08:45Z. On resuming, I checked the worktree (both commits present, porcelain `0`), GitHub (`claude/em1-j6-prep-7023` still at `78f7dd273`, main at `ead2fdcb2`) and the gate marker (absent) before going on. I also stacked several redundant background waiters on the test log, and stopped each of them with the task tool. None ran a test or touched a container.

## 7. Revert

Nothing is on origin. Locally: `git -C <T> switch --detach && git -C "<H>" worktree remove <T> && git -C "<H>" branch -D claude/em1-j6-prep-7089`. If root has pushed `a5e8894db` to `claude/em1-j6-prep-7023`, the way back is `git revert --no-edit a5e8894dbf08c617af22eb7427ac5cd122adc3f4 4b2492754f8220754f4a5047191413532da1eaee` on that branch, a new commit, never a force-push. After it, `git diff --quiet 78f7dd273 HEAD` exits 0.

## 8. Artefacts

W/7089: `FINAL.md` (this report); `STARTED`; `saves/` (the four new saves and, after this report, `M-EM-1-J6-prep-r4-7089-report.md`); `scripts/` (`saves_7089.py`, `e2_7089.py`, `standin_7089.sh`, `w2_7089.sh`, `texts_7089.sh`, `proof_b1_7089.py`, `coverage_7089.py`, `globs_7089.py`, `w3_7089.sh`); `evidence/`; `msgs/m2.txt`; `r241_lead_fold.py`, `r241_lead_7089.py`, `r241-fold-out.txt`, `fails.pkl`; `clone.log`; COMPLETION.json. Outside W: the worktree `<T>`, the branch `claude/em1-j6-prep-7089` in H's repository (made by the brief's `worktree add`), the fresh clones `<F>` and `<F2>`, and `<S>` (stand-in, hand, merged tree, captures).

COMPLETE
