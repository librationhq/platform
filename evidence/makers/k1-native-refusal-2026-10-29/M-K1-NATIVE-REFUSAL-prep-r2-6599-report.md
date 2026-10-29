*Saved verbatim from the report of maker 6599 on K1-NATIVE-REFUSAL; nothing below this line is added or removed.*

#6599 — MAKER, landing prep of K1-NATIVE-REFUSAL, second pass: one new commit, `6a6ca565e0b83b1806337881b7499a62b57e0ef0`, on `claude/k1-prep-6591` over `443460a06`

**COMPLETE.** All six witnesses hold as measured below. The one new commit cures banner door 6595's B1, A1 and A3 and moves the records as the brief asks. It is not pushed to origin and nothing is landed.

Worker 6599 (Opus 5.5, xhigh), stream L, under root 6319. The brief's sha256 matched the value I was given before I read it. Clock: my first command wrote STARTED `2026-10-28T23:18:07.256400+00:00`, so the mandatory stop is 00:48:07Z and the hard stop 00:58:07Z. Every time below comes from `date -u` or a script's UTC clock.

Notation: H is the hand's checkout, `<T>` my worktree, `<S>` my scratch folder, and W the reviews folder. Paths such as `scripts/…`, `evidence/…`, `msgs/…` and `saves/…` are relative to this report's own folder. Another worker's report is named by its worker number.

## Status first

- **Built on:** `443460a06c575df9bab1fe8988b1a2e9d4460595`, the head of `claude/k1-prep-6591` on origin. `git -C H ls-remote origin refs/heads/claude/k1-prep-6591 refs/heads/main` printed `443460a06c575df9bab1fe8988b1a2e9d4460595	refs/heads/claude/k1-prep-6591` and `964299d78c11338a511fc40f236834f342b7ef0b	refs/heads/main`, both before my first edit and again at 23:38:12Z.
- **Worktree:** the branch is checked out in maker 6591's worktree, so the brief's first form (`worktree add … claude/k1-prep-6591`) could not be used. I took its second form: `git -C H worktree add --detach <T> 443460a06c575df9bab1fe8988b1a2e9d4460595` → `HEAD is now at 443460a06 tools: the landing manifest and register entry for K1-NATIVE-REFUSAL`. The branch is my target by name only. I did not move H's local ref `claude/k1-prep-6591`, because that would move 6591's checked-out worktree under it.
- **The one commit:** `6a6ca565e0b83b1806337881b7499a62b57e0ef0`. Its tree is `4377f75774aaf4983e900b5f4ba457760d069b4c` and its parent `443460a06c575df9bab1fe8988b1a2e9d4460595`; `git rev-list --count 443460a06..HEAD` → `1`. Subject: `tools: K1 prep, second pass: true dispositions and the filled entry`. It is a new commit on top of the head; nothing is amended.
- **Branch sha pushed:** to origin, **none**. To my stand-in only: `ls-remote` in the stand-in's clone → `6a6ca565e0b83b1806337881b7499a62b57e0ef0	refs/heads/claude/k1-prep-6591`. It is a fast-forward of origin's `443460a06`, so root can push it without force.
- **A trial commit, disclosed.** Before this commit I built `975ba84ab0fcdb36fb41114219e2c4666748012c`, with the same tree and parent, by `git commit-tree`, and pushed it only to my stand-in. Its message had one T1 run in range mode (message line 15, 27 characters, classed BRANCH-MESSAGE), and the brief asks for no T1 hit. So I re-worded that one bullet (`msgs/c1.txt` → `msgs/c3.txt`) and built the commit above on the same tree and parent. Before pushing it, I deleted the stand-in's branch ref with `update-ref -d` and then pushed fresh, so no push was forced. The trial object reached no branch outside my stand-in and stays dangling in the object store.

## What the commit changes

**(a) B1, the appended form.** With (c) applied, the entry differs from the doored draft in three places: its heading's number, its heading's date, and the one sentence under the heading that named them. "Except the heading's number and date" alone would therefore be false of the filled entry. Every sentence that describes the appended form now names all three:
- door 6431's round-2 A5 (manifest :206) → `accepted by the door as written; the entry is appended as its doors read it, except its heading's number and date and the one sentence under the heading that names them, and its number is generated at the merge`;
- door 6436's round-3 A4 (manifest :290) → `left as the doors read it: the entry is appended unchanged but for its heading's number and date and the one sentence under the heading that names them, so a narrower wording waits for a later entry`;
- `[substance].checker_moves`, third bullet (manifest :111): its list of differences gains `and the one sentence under the heading that names them, re-worded to say that both are filled in`;
- my commit message states all three as well.

The sweep read every manifest line that names the entry, the draft or the appended form (`grep -n -i 'entry\|draft\|as its doors read\|as the doors read\|appended'` → lines 51, 111, 114, 158, 170, 188, 194, 206, 224, 230, 254, 290). Only :111, :206 and :290 describe the appended form as a whole. The others speak of one part of the entry (its collision note, its squash-commit form, its recorded durations) or of the draft before the prep, and stay true.

**(b) A1, ruling 16's gloss** (manifest :65) → `what = 'the deterministic landing checker, which "makers 6429 and 6433" ran over their branches'`.
- Measured: `grep -c check_landing` on the FINAL.md files gives 6415 → 0, 6429 → 6, 6433 → 6 and 6591 → 0.
- 6429's report records `check_landing.py --base 7d9185ace… --head 6e4e99602…` (its branch head), and 6433's records the same at `e8747f4fd…` (its branch head).
- The field rule refuses a digit-run outside a quotation, so the two numbers stand inside a quoted span. The span is verbatim in door 6595's carried report.
- My first wording, `the deterministic checker that "makers …"`, screened NEW (a 27-character run against a rulings file). The wording above screens clean.

**(c) A3, the entry's line 3.** Its second sentence, `The entry number NN, its date and migration 0133's key are the hand's to assign at integration.`, now reads `The entry number 39 and its date were filled in by the hand when it wrote the entry into the branch, the number provisional until the landing note numbers it; migration 0133's key is the hand's to assign at integration.`. The number placeholder is filled, the sentence is true of the filled entry, and no other byte of the entry changes (witness 2).

**(d) The records.**
- `final_maker` → `exchange/session-2026-10-11-claude/M-K1-NATIVE-REFUSAL-prep-r2-6599-report.md`, `sha256 = "at-dry"`, as the brief sets it.
- Maker 6591's re-saved report and banner door 6595's report both join the lane, each pinned by its sha256 (6595's also by `last = "REFUSED"`). The E2 and E2-P screen puts each there: NEW 0, 0 private-reference lines, guard passes (next section).
- The manifest comment on the final maker now names the maker whose commit holds the manifest as it now stands.
- No `not_carried` row changes.

## Files changed (the whole commit)

| path | numstat over `443460a06` | lines | bytes | sha256 (16) | blob |
|---|---|---|---|---|---|
| `exchange/CHECKER_CHANGES.md` | `1 1` | 2,217 | 426,746 | `f959d6b7dc25ad85` | `593a0ba7b1c9022dcc84792394b54dd3d681ce9d` |
| `tools/landing/manifests/k1-native-refusal.toml` | `9 7` | 296 | 14,261 | `edbf193f7665e51b` | `aad15232acdde856b37f14de894fa18d84db01f5` |

Measured with `git show HEAD:<path>` piped to `wc -l`, `wc -c` and `shasum -a 256`, plus `git rev-parse HEAD:<path>` (`evidence/w1-w2.txt`). Over the merge base: `git diff --shortstat 7d9185ace HEAD` → `10 files changed, 1112 insertions(+), 128 deletions(-)`.

## The manifest, field by field, with each source

| field | value (quoted when short) | source |
|---|---|---|
| `[unit].id`, `title`, `tip`, `base`, `rulings` | unchanged: `K1-NATIVE-REFUSAL`; the title; `self`; `7d9185ace…`; `64 16 241` | 6591's report (its field table); door 6595 found each true; `check` accepts them at my head |
| `[unit].branch` | `claude/k1-prep-6591`, unchanged | the brief: the cure goes on this branch |
| `[deps]`, `[merge]` | unchanged: no deps; `register-append` with `hunks = 1`; `regenerate-map` with `clean_ok = true` | 6591's measurement; at my head, the dry resolves both rows (witness 3), and my merged tree conflicts in exactly the register (witness 5) |
| `[basis]` | unchanged: founder, ruling 64 at `exchange/RULINGS_2026-09-24.md:78`, the statement, the session, the co-author | 6591's report; door 6595 found the statement a faithful summary |
| `[[basis.cites]]` 64 and 241 | unchanged | door 6595 found both true as worded |
| `[[basis.cites]]` 16 `what` | **changed**, (b) above | root's ruling on A1 (decisions log, 23:14Z); the four makers' reports, measured |
| `[records].door_tag`, `globs` | unchanged | 6591's report |
| `[records].final_maker` | **changed**, (d) above | the brief, exactly |
| `[records].lane` | 6433, **6591**, 6430, 6436, **6595**, each with its save's sha256; the three doors also pin `last` | the E2 and E2-P screen (next section) |
| `[records].not_carried` | unchanged: 6415, 6429, 6423, 6424, 6425, 6431, 6432, 6434 and 6435, each with its reason | the same screen, re-run (next section): each still fails E2 for the reason its row names |
| comments | the final maker's comment **re-worded**, (d) above; the others unchanged | the brief |
| `[substance].checker_moves` | **changed** third bullet, (a) above | root's rulings on B1 and A3; witness 2 |
| `[substance]`, other fields | unchanged | door 6595 found each true |
| `[[decisions]]` | 30 rows; **two dispositions changed**, (a) above | root's ruling on B1 |

## The saves, the screen and the placement

Instrument (named, as E2-P asks): `scripts/e2_6599.py`, a copy of 6591's `e2_6591.py` with only its first line changed. For each save it runs `carry.report` and `carry.carried_bytes` at main's own engine code (`git archive 964299d78 tools/landing`). On the carried bytes it then runs worker 6509's `r241_6509.py --textfile`, the 09:19Z file-mode screen with R241-CITE (instrument sha256 `cf5c550abe2d8ae7…`). It counts E2-P's private-reference lines and runs `carry.guard` against my stand-in clone of main. All fourteen saves were re-run at 23:36Z (`evidence/e2-all.txt`). Bytes and sha256 are from `wc -c` and `shasum -a 256` on the hand's REC files (`evidence/saves-bytes.txt`).

| save | bytes | sha256 (16) | NEW | PRIOR | private-ref lines | guard | last line | placed |
|---|---|---|---|---|---|---|---|---|
| `M-K1-NATIVE-REFUSAL-6415-report.md` | 35,612 | `a24d3561fff10e64` | 1 | 5 | 0 | passes | other | not_carried |
| `M-K1-NATIVE-REFUSAL-r2-6429-report.md` | 48,066 | `2a2dec2f5ae29073` | 1 | 16 | 0 | passes | other | not_carried |
| `M-K1-NATIVE-REFUSAL-r3-6433-report.md` | 57,517 | `e99ff29796553977` | 0 | 16 | 0 | passes | other | lane |
| `M-K1-NATIVE-REFUSAL-prep-6591-report.md` | 36,259 | `41b9f791a4c4604b` | 0 | 12 | 0 | passes | other | **lane** |
| `DOOR-K1-NATIVE-REFUSAL-precheck-6423.md` | 20,611 | `c9f164fd80a25abc` | 1 | 5 | 0 | passes | SAFE | not_carried |
| `DOOR-K1-NATIVE-REFUSAL-ordinary-6424.md` | 29,263 | `53394565c043d800` | 0 | 7 | 0 | `['phone']` | REFUSED | not_carried |
| `DOOR-K1-NATIVE-REFUSAL-bypass-6425.md` | 30,512 | `211bdf4129b1fcb4` | 1 | 6 | 0 | passes | SAFE | not_carried |
| `DOOR-K1-NATIVE-REFUSAL-precheck-r2-6430.md` | 20,424 | `060e0a79768ecec2` | 0 | 4 | 0 | passes | SAFE | lane |
| `DOOR-K1-NATIVE-REFUSAL-ordinary-r2-6431.md` | 27,925 | `4e5fbd3cd1ecfbfc` | 1 | 3 | 0 | passes | REFUSED | not_carried |
| `DOOR-K1-NATIVE-REFUSAL-bypass-r2-6432.md` | 23,595 | `9d103b43b6487914` | 2 | 6 | 1 | `['phone']` | SAFE | not_carried |
| `DOOR-K1-NATIVE-REFUSAL-precheck-r3-6434.md` | 23,048 | `03bcc5b32b2b389d` | 1 | 7 | 0 | passes | SAFE | not_carried |
| `DOOR-K1-NATIVE-REFUSAL-ordinary-r3-6435.md` | 36,857 | `eb85b57687caf66a` | 0 | 9 | 3 | passes | SAFE | not_carried |
| `DOOR-K1-NATIVE-REFUSAL-bypass-r3-6436.md` | 28,841 | `999b0b3238545d68` | 0 | 8 | 0 | passes | SAFE | lane |
| `DOOR-K1-NATIVE-REFUSAL-banner-6595.md` | 31,908 | `95dba68c85139f51` | 0 | 18 | 0 | passes | REFUSED | **lane** |

- The two new rows' full sha256 values: 6591's save `41b9f791a4c4604be0336fdb573c863dc8abbc3fcbd41d714f6afdb0c7a3f88d`, the value the brief gives for root's re-save, and 6595's save `95dba68c85139f51fb4ae609fd6ae9f83f4d8d3ea4136f023f3251130ac3403a`.
- Neither new save had a substitution (`redactions 0`), so each carries at its saved bytes.
- Their result lines, verbatim: 6591 `FAILING HITS: 12 | by class: {'PRIOR': 12} | T1 0 T2 12 | messages 0`; 6595 `FAILING HITS: 18 | by class: {'PRIOR': 18} | T1 0 T2 18 | messages 0`.
- The wider private-reference count of `scripts/texts_6599.py`, which also counts any mention of the reviews or worktrees folders, gives 0 lines for each (`evidence/e2-broad.txt`).
- Every other row equals 6591's table, and the table's placements are exactly the manifest's rows.
- The final maker's save (this report under its header) is written only after this file is final. Its sha256, its guard result and its screen are in COMPLETION.json.

**The population, and the counts the texts print.**
- On this unit, by subject (the first line of each brief that names K1): makers 6415, 6429, 6433 and 6591, and this report; prechecks 6423, 6430 and 6434; doors 6424, 6425, 6431, 6432, 6435 and 6436; and banner door 6595.
- 6590 was registered and never started, so it holds no report. 6596 (the engine follow-up) names K1 only as a mention.
- With the signing door still to come, that is 16 reports: 15 written and 1 to come.
- The dry's texts say `4 door reports carried, of the 11 door reports on this unit, 1 ending REFUSED and 3 ending SAFE`. The 11 are the ten written doors and prechecks plus the signing door. The 3 ending SAFE include the signing door's placeholder, so that count holds only for a signing door that ends SAFE.
- They also say `The records lane … carries 5 reports, 3 door and 2 maker or investigator, of the unit's other 14`. The 14 are the 16 less the signing door and the final maker: 5 in the lane and 9 held.
- `1 carried record had the account's home path replaced … (2 substitutions in all` is 6433's, unchanged.
- I found no other count or universal about the unit's reports in the texts that the two moves make false.

## Witnesses, each with its verbatim result line

**1.** `git -C <T> diff --name-only 443460a06 HEAD` → `exchange/CHECKER_CHANGES.md`, `tools/landing/manifests/k1-native-refusal.toml`; `--numstat` → `1	1	exchange/CHECKER_CHANGES.md`, `9	7	tools/landing/manifests/k1-native-refusal.toml`. `scripts/w2_entry_6599.py <T> HEAD` (`evidence/w1-w2.txt`) gives these result lines:
- `append-only over 7d9185ace: True | added bytes 5225 lines 17`;
- `addition = one empty line then the entry: True | entry bytes 5224 lines 16`;
- `vs 443460a06: lines 2218 -> 2218 | changed line numbers [2204] | first changed line inside the entry: True`.

The script counts lines by splitting on newlines, so a file that ends in a newline counts one more than `wc -l`'s 2,217. `python3 -I -B <T>/tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap exit=0`. `status --porcelain` → 0 lines.

**2.** The entry against 6433's `REGISTER-ENTRY-DRAFT.md` (5,110 bytes; sha256 `0b610b9b0f7edbbc…`): `differing entry lines [1, 3] | final newline both True`. The unified diff (in `evidence/w1-w2.txt`) has two hunks, `@@ -1 +1 @@` (the heading: `NN (provisional) · YYYY-MM-DD (the landing date)` → `39 (provisional; the landing note numbers it) · 2026-10-29`) and `@@ -3 +3 @@` (line 3's sentence, (c) above), and no other line. The second diff, this commit on the register (`git diff 443460a06 HEAD -- exchange/CHECKER_CHANGES.md`, 13 lines, `evidence/w2-register-commit-diff.txt`), is one hunk, `@@ -2204 +2204 @@`, replacing line 3 of the entry and nothing else.

**3.** My stand-in:
- a bare `<S>/origin.git` that borrows H's object store read-only (alternates), with its `main` set to real main `964299d78c11338a511fc40f236834f342b7ef0b`;
- `<S>/clone`, a shared clone on main, whose origin URL is the GitHub remote, rewritten to the stand-in by a `url.<S>/origin.git.insteadOf` rule;
- main's own `tools/landing` (`git archive 964299d78 tools/landing`) on PYTHONPATH;
- `--hand <S>/hand`: the fourteen REC saves copied byte for byte, plus a provisional 198-byte final-maker save;
- the manifest copied from my head's tree.

Runner: `scripts/w3_6599.sh 6a6ca565e0b83b1806337881b7499a62b57e0ef0 prov2`; captures, masked, in `evidence/w3-prov2-check.txt` and `evidence/w3-prov2-dry.txt`.
- `ls-remote` in the clone: `6a6ca565e0b83b1806337881b7499a62b57e0ef0 refs/heads/claude/k1-prep-6591 964299d78c11338a511fc40f236834f342b7ef0b refs/heads/main`.
- check, exit 0: `CHECK: every pre-merge refusal passed for K1-NATIVE-REFUSAL on main at 964299d78; register entry 39 is next; nothing written`.
- dry, exit 0. Its two merge lines are `exchange/CHECKER_CHANGES.md: main's file whole, then the unit's 17 lines over `7d9185ace` whole, no line dropped; a generated landing note numbers the entry` and `ARCHITECTURE_MAP.md: main's side, then regenerated by the tree's own `tools/archmap.py`; 2 row(s) the unit added kept`.
- The dry's summary: `Would insert 88 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1699. The code PR: its diff, measured as the CI door measures it, is 100,267 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 5 reports in 1 part(s).`
- Then `PACKAGE ce92282784bd0aac — the texts are in <S>/w3-prov2-out; the signing door's report must quote this line.`
- DRY-STAMP: `manifest` `076209f0873dd72f6452343709dcdce3980594377d2f5614b6aaa884b2c40d77`, `final_maker` the provisional file's `79cb7eac47a057ec…`, `date` `2026-10-29`.
- This package binds only the provisional final maker. The check and dry with this report's real save are in COMPLETION.json, and root's own dry is the one the signing door reads.

**4.** `scripts/texts_6599.py`, 6591's `texts_6591.py` with only its first line and the instrument's unused head argument changed, ran over the eight rendered texts of that dry, the committed manifest and the committed message (`evidence/w4-texts-screen-prov2.txt`):
- `banner-wrapped.txt: FAILING HITS: 3 | by class: {'PRIOR': 3} | T1 0 T2 3 | messages 0 | private-reference lines 0 []`
- `banner.txt: FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0 | private-reference lines 0 []`
- `land-msg.txt: FAILING HITS: 15 | by class: {'PRIOR': 15} | T1 0 T2 15 | messages 0 | private-reference lines 0 []`
- `log-entry.txt: FAILING HITS: 6 | by class: {'PRIOR': 6} | T1 0 T2 6 | messages 0 | private-reference lines 0 []`
- `README-doors.md: FAILING HITS: 6 | by class: {'PRIOR': 6} | T1 0 T2 6 | messages 0 | private-reference lines 0 []`
- `README-makers.md: FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0 | private-reference lines 0 []`
- `README-records-1-doors.md: FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0 | private-reference lines 0 []`
- `README-records-1-makers.md: FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0 | private-reference lines 0 []`
- `k1-native-refusal.toml: FAILING HITS: 7 | by class: {'PRIOR': 7} | T1 0 T2 7 | messages 0 | private-reference lines 0 []`
- `c3.txt: FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0 | private-reference lines 0 []`
- `TOTAL files 10 NEW 0 private-reference lines 0`

The committed body equals `msgs/c3.txt` (`cmp` of `git cat-file commit HEAD` less its header → `committed body equals c3.txt`). The message has 22 lines, the longest 71 characters, and ends with the two trailers exactly. Range mode over the commit (`r241_6509.py H 6a6ca565e… --frm 443460a06…`, `evidence/r241-range-commit.txt`) screens the commit's added lines and its message as T1: `FAILING HITS: 1 | by class: {'PRIOR': 1} | T1 0 T2 1 | messages 1`. The one PRIOR row is manifest :111, a 29-character run that is already on main.

**5.** `scripts/merged_6599.py` (6591's `merged2_6591.py` re-pointed) built the merged tree in `<S>/merged`, never pushed (`evidence/w5-merged.txt`):
- `merge exit=1 conflicted ['exchange/CHECKER_CHANGES.md']`;
- `register: landing note entry 39; main's file is a prefix True; addition lines 17`;
- `archmap regen exit=0 differs-from-clean-merge True`;
- `merged commit 82f11da3fea70bc3bcf45df77667c8a42bef6f42 tree bc3c934cecb6eb63341f4049f4f642aba44d8811 parents 964299d78c11338a511fc40f236834f342b7ef0b 6a6ca565e0b83b1806337881b7499a62b57e0ef0 porcelain 0`;
- `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration merged archmap --check exit=0`;
- `last migration: db/migrations/0133_native_refusal_reaches_triage.sql`.

Then `scripts/w5_6599.sh` ran (`evidence/w5-log.txt`, `evidence/w5-engine-mac314.txt`):
- `23:34:19Z oracle 0 gate-active no test-agents 1 before w5-engine-mac314`;
- `packages.spine.tests.test_landing_engine` on the merged tree, macOS, with the test-worker variable set to my unit number: `23:35:47Z w5-engine-mac314: Python 3.14.3 Ran 94 tests in 87.719s OK  w5-engine-mac314 exit=0 skip-lines 0`;
- afterwards, `porcelain-lines 0`.

STREAMS/GATE-ACTIVE did not exist at this check, and the oracle count read 0, so no wait was needed or logged. The engine's tests load every real manifest of the tree, this one included. I ran no other module, no Linux run and no full oracle. This run created no container.

**6.** This report is written for the code lane. It names no home path, no absolute path into the reviews folder, the worktrees folder, root's ceremony folder or the session scratchpad, and no account name. Its screen, the screen of its saved form, the guard on its saved form, and a check and dry with that saved form in place of the provisional file are recorded in COMPLETION.json and `evidence/final-screen.txt`. The REC save in decision H's form is `saves/M-K1-NATIVE-REFUSAL-prep-r2-6599-report.md`, for root to copy. Its line 1 is `*Saved verbatim from the report of maker 6599 on K1-NATIVE-REFUSAL; nothing below this line is added or removed.*`, then one empty line, then this file unchanged.

## What the real landing must re-measure

- The `[[merge.file]]` rows and the merge note's two claims: true over main `964299d78` only.
- The register entry's number: 39 here, in the check, the landing note and now also in line 3. If any unit lands an entry first, the landing note gives the real number, and the heading's and line 3's 39 stay provisional as written.
- The log line (1699), the fix_plan line (19) and the banner's length (88 lines).
- The base, the code PR's bytes (100,267 here, with a 198-byte provisional final maker), the final maker's pinned sha256, the PACKAGE id and the evidence directory's date.
- The eight texts' screen, with the real final maker and the real signing door named.
- `ls-remote` of origin's `claude/k1-prep-6591` after root pushes `6a6ca565e` (the `--tip` the engine checks).
- The heading's date stays 2026-10-29, the day 6591 wrote the entry into the branch, as root's extension of R1f rules. My commit leaves it as it was.

## What the brief asked that I did not do, and what I could not establish

- I did not push to origin, run `run`, `gate` or `records`, save into REC, or write in H's working tree; the brief reserves each to root. I did not move H's local branch ref (see Status).
- I wrote no `[[decisions]]` rows for door 6595's advisories. The brief does not ask for them, and root's ruling keeps A2, A4 and A6 advisory and sends A5 to the engine follow-up. Since 6595's report is carried, its advisories stand in that report.
- I did not change the prep commit `443460a06`'s message. It says the entry differs from the draft only in its heading, which stays true of that commit but not of the new tip. It is a branch message, which does not enter main, and changing it would rewrite a published commit.
- The brief's wording for (a) names the heading's number and date. After (c) that alone is no longer true, so each sentence also names the one sentence under the heading (see (a)). Root decides whether that reading is right.
- **Not established:**
  - that root's own dry, with this report's real save, prints the same counts (the counts do not depend on the final maker's bytes);
  - whether a signing door reads the carried REFUSED banner report as root intends (its B1 heading is pasted into the landing message and the banner, as the engine does for a carried refusal);
  - whether the two guard returns on 6424 and 6432 are false matches. I did not open the matched strings.
- I read the brief's admitted sources as needed: 6591's and 6595's reports whole; the advisories of 6431, 6435 and 6436 named above; 6433's draft; the plan, the engine rulings, the 09:19Z rule and the decisions log's entries from 22:18Z to 23:17Z with E2-P; main's `carry.py`, `checks.py` (inputs, base, origin, substance), `manifest.py` (records, field rule), `facts.py` (register number), `merge.py` (register append) and `texts.py` (counts, advisories, banner, laws); and the errors ledger's §8 opening and curated index.

## Slips, disclosed

1. One read-only command began with `cd` into my own report folder followed by `&&`, which is a `cd` in a command chain. It changed nothing; the E2 run after it took absolute paths.
2. The trial commit's push to my stand-in was piped through `tail`, which hid the push's exit status. I confirmed the ref by `ls-remote` straight after. One merged-tree build was piped through `sed`, and its last result line confirms it completed.
3. In zsh, `$C:refs/…` was read as a history modifier, so the first push of the real commit failed (`src refspec … does not match any`). I re-ran it with the sha spelled out, and it printed `push exit=0`.
4. One early screen run (`evidence/e2-broad.txt`) wrote its two JSON files to the system's temporary directory, outside my scratch folder, and removed them in the same run. From then on I pointed TMPDIR at my scratch folder.
5. The trial commit object `975ba84ab…` (Status). It never reached a branch outside my stand-in.
6. My worktree, my stand-in's clone and my merged tree check out main's whole tree, which includes names under walled directories. I opened none of them, and every search I ran named only code or record paths.

## Revert

The commit sits on a branch that only my stand-in holds. To undo it there: `git -C <T> revert 6a6ca565e0b83b1806337881b7499a62b57e0ef0`. To drop it entirely: `git -C H worktree remove <T>`, and do not push `6a6ca565e`, so origin's branch stays at `443460a06`. After a landing, the landing commit's own revert applies.

## Self-screen of this report

Instrument: `scripts/texts_6599.py`, which runs 6509's `r241_6509.py --textfile` and counts private-reference lines (E2-P's class, plus any mention of the reviews or worktrees folders or a home-token path). The pass over the final bytes, the final file's sha256, and its saved form's screen and guard result are in COMPLETION.json and `evidence/final-screen.txt`.
