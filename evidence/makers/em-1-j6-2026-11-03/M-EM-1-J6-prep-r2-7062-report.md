*Saved verbatim from the report of maker 7062 on EM-1-J6; nothing below this line is added or removed.*

# 7062 MAKER EM-1-J6: the manifest-only cure of signing door 7059's B1, B2 and B3; B4 not made, by the brief's own condition (INCOMPLETE)

Worker 7062 (maker, stream L, root 6319). One commit on `claude/em1-j6-prep-7023` over root's tip `86e19764e54b576631bb93563c4521d0449cab94`: `b716065f07761baa29e8b28e5ebdbfd8ea256092`. It changes only `tools/landing/manifests/em-1-j6.toml`. Not pushed (the brief says root pushes after its scan).

**Status in one paragraph.** B1, B2 and B3 are cured where they stand, and so are two advisories that were falsehoods a wording change could cure (A5 and A3). The sweep found no other sentence made false by root's `86e19764e` or by my commit. B4 is NOT cured. The brief made B4 conditional: root's ruling is option (a) unless the earlier-record ruling requires each earlier report to be named by file. I read that ruling, and it does (section 2). Two Done items are also not met as worded. The lead screen over my commit gives `FAILING HITS: 1`, not 0; the 6509 instrument classes that row PRIOR (section 4). And the brief's one-commit cure is not complete, because B4 remains.

Notation. `<H>` is the hand's checkout, `<P>` my worktree (the prep worktree the brief names), `<S>` my scratch folder, `W` the reviews folder. `<E>`, root's ceremony folder, I never opened. Every time is UTC from the system clock unless it says IST. My start file records 2026-11-02T22:02:23Z.

## 0. The tip I built on, and the commit

| item | value | command, then result |
|---|---|---|
| brief | sha256 `303ee549829eb2e4…` as the caller gave | `shasum -a 256 W/7062/BRIEF.md` printed the expected digest |
| tip before my commit | `86e19764e54b576631bb93563c4521d0449cab94`, worktree clean | `git -C <P> rev-parse HEAD`; `git status --porcelain \| wc -l` gave `0` |
| my commit | `b716065f07761baa29e8b28e5ebdbfd8ea256092`, parent `86e19764e` | `git log --format='%h %p %s' -3 HEAD` |
| changed paths | the manifest only | `git diff --stat 86e19764e HEAD` gave `1 file changed, 16 insertions(+), 13 deletions(-)`; `git diff --name-only ce5dbacc9 HEAD` (the doored head, rule R1) gave only `tools/landing/manifests/em-1-j6.toml` |
| trailers | the last two lines of the message are the two the brief names | `git log -1 --format=%B HEAD \| sed '/^$/d' \| tail -2` printed the Co-Authored-By line naming Claude Opus 5.5 and the Claude-Session line naming this session |
| hooks | none would run on commit | `git config --get core.hooksPath` exit 1; the hooks folder holds only samples |
| the manifest, before | 753 lines, 35,223 bytes, sha256 `dc46c6e445b3aabe` | `git show 86e19764e:<manifest> \| wc -lc` |
| the manifest, after | 756 lines, 35,575 bytes, sha256 `73650ea2c7048a2d` (blob `ce80b58f6`) | `git show b716065f0:<manifest> \| wc -lc`; `cmp` against my screened copy `W/7062/evidence/em-1-j6.toml` gave `cmp=0` |
| commits over the base | 14, 0 merges | `git rev-list --count 7d9185ace..HEAD` gave `14` |

## 1. The findings: each cure, its lines, and the source that makes the words true

| finding | old lines | new lines | the cure | the source |
|---|---|---|---|---|
| B1, the final maker | 17-18 | 17-20 | The comment now names maker 7023 as the landing-prep maker whose commit added this manifest, saved by the hand after that commit and pinned at dry. It then says that the hand's commit that followed it and cure maker 7062's commit after that each changed only this manifest, and that the final maker stays 7023's report. It names no sha and makes no count of later commits, so a further commit does not falsify it. | `git diff --name-status 64e476e8f~1 64e476e8f` gives `A` for the manifest. The parent chain is `b716065f0` then `86e19764e` then `64e476e8f`. `git diff --name-only 64e476e8f 86e19764e` and `86e19764e b716065f0` each list only the manifest. `[records].final_maker` is still `M-EM-1-J6-prep-7023-report.md` with `at-dry`. |
| B2, the basis comment | 32-33 | 34-35 | The basis is now the founder's ruling that EM-1 implements, as the basis line of the unit's own register entry 32a (the human-act census) declares it. The words about every EM-1 commit's own trailer are gone. | At the tip, `exchange/CHECKER_CHANGES.md` line 2218 is the basis line of the entry headed at 2204, `32a (provisional)`, on the human-act census. It lies inside the unit's appended lines, since the base's register has 2,200 lines (`git show 7d9185ace:… \| wc -l`). That basis line names ruling 126 with 144 and 147. My commit does not touch the register. |
| B2, ruling 144's cite | 211 | 213 | `what` now reads: named beside the founder's EM-1 ruling in the basis line of the unit's own register entry on the human-act census. The words use no digits, because the field rule refuses a two-digit run. | That same line 2218. Of the unit's appended register lines, it is the only one that names 144: `git show b716065f0:exchange/CHECKER_CHANGES.md \| awk 'NR>2200' \| grep -n -w 144`, offset by 2,200, printed `2218` alone. |
| B3, split_bytes | 261-266 | 263-269 | D is now dated: "was" 402,876 and 402,840 bytes, both measured by maker 7023 on 2026-10-31 with this manifest as that maker's commit wrote it. A's two figures are dated too: the largest banner door report in REC when that maker measured, and the largest maker report on this unit then. I re-measured nothing. | 7023's `evidence/diff-bytes-final.txt` (W/7023) gives both figures. Its merged commits `w3-merged-ii.txt` and `w3-merged-i.txt` have parents `8c808552a`/`029dfb7f1` and `64e476e8f`, so the manifest measured is that commit's. The files are dated 2026-10-31 21:43 IST, which is 16:13Z, the same date in both zones. 7023's report gives 41 banner saves, the largest at 56,365 bytes, and 6491's report at 114,238. Today, `ls -l` of REC shows the larger banner saves dated after that measurement: 7033 at 58,503 bytes (2026-11-01 00:13 IST), 7038 at 70,669 and 7055 at 81,314. I re-checked the arithmetic: `python3 -c` gave `432876 170603 603479 650000`. |
| B4, the population qualifier | 51-86 | 53-88, unchanged | **Not cured.** See section 2. | |

The new words of B1, B2 and B3 stand in comments, so the field rule does not read them. The new cite `what` and the new 6487 reason are fields, and main's engine field rule passes the whole manifest (section 4).

## 2. Why B4 is not cured: the condition the brief set

Before writing B4, the brief told me to read root's earlier ruling on how EM-1's earlier record is kept (W/7023/BRIEF.md and the DECISIONS entries it cites). If that ruling requires each earlier report to be named by file in the manifest, I was not to cure B4, and to return INCOMPLETE with the ruling's location. Root's entry recording this unit says the same: option (a) unless the earlier-record ruling requires names by file. That entry is `W/STREAMS/DECISIONS.md`, the entry stamped 2026-11-03 03:32 IST, line 12 when I read it.

The ruling's locations:
- **`W/7023/BRIEF.md:85`**: root's placement of EM-1's and J6's earlier lineage. It sets the form by root's ruling (3), and has the one manifest comment name each earlier report by its worker and, where a save exists, by that save's name in REC.
- **`W/STREAMS/DECISIONS.md:346`**: root's ruling (3), within the entry stamped 2026-10-28T22:18Z, which begins at line 338. It was made for K1's earlier candidate. As applied on main, `tools/landing/manifests/k1-native-refusal.toml` lines 18-20 name those three earlier reports by worker and by their REC file names.

My reading: a REC name is a save's file name, so this form names each saved earlier report by file. Option (a) replaces the by-file list with counts, kinds, locations and a naming pattern, so it would drop the names the form requires. The condition is met, and I made no B4 change. I found no later DECISIONS entry in which root reads 7023's own "For root" item 3 (the earlier-lineage placement) differently. A search of DECISIONS for `lineage`, `placement`, `REC name`, `by file`, `earlier candidate`, `one true clause` and `names them` hit lines 12, 26, 346, 731 and 784. Of those, only 12 and 346 bear on this unit's earlier record: 26 is a gate's shard note, 731 another unit's lane placement and 784 the engine's manifest cure of 2026-10-27. 7023's root entry (2026-10-31 22:03 IST, line 49) rules on its A3 ground only.

What remains for root on B4: (a) under a ruling that releases the by-file form; (b), the engine follow-up 7059 named; or another form. Lines 53-88 are byte-equal to root's tip (the diff has no hunk there).

## 3. The advisories of 7059

Cured, as falsehoods in a text entering main that a manifest-only change can cure:
- **A5** (lane paragraph, old 28, new 30). Old: both clock-out doors' clocks ran out before they read the unit. New: before either finished its review. Source: 6581's save heads its item 1(a) DONE in part and lists items 1(b) to 9 NOT DONE. 6580's save marks each item NOT DONE (`grep -c 'NOT DONE'` gives 12 for each). Neither not_carried row changes.
- **A3** (held report 6487's reason, old 293, new 296). Old: the guard reads one string as a receipt that names nothing in the code. New: run over the code without this unit, the person-data guard reads one string in it as a receipt that names nothing in that code. Source: `W/7062/scripts/receipt_6487.py` applies the receipt rule of main's `carry.guard` (43-character runs, not all hex or lower-case, contained in no `.py` identifier of 43 or more characters; walled paths excluded by pathspec and by the engine's `WALLED`) to the save, against four trees (exit 0, `W/7062/evidence/receipt_6487.txt`). It printed these result lines verbatim:
  - `receipt-shaped runs before the identifier test: 1`
  - `7d9185ace: py files 299; identifiers >=43 2703; runs naming nothing 1`
  - `9a23214bf: py files 312; identifiers >=43 2806; runs naming nothing 1`
  - `7849c9f91: py files 312; identifiers >=43 2806; runs naming nothing 1`
  - `b716065f0: py files 299; identifiers >=43 2725; runs naming nothing 0`

  An earlier run over `86e19764e` also gave 0. So the string names nothing in the code without the unit and names an identifier the unit adds. The reason's first clause (a NEW run) is unchanged, so the hold stands. I printed no word of the report.

Left, each with its reason:
- **A4** (6575's reason, line 302, "a private location"). The path is a placeholder in the system's temporary folder. A shape scan of the save, which printed no text, gives one `/tmp/` line, with no session scratchpad and no home path. Under rule E2-P that is no private reference. But the lane paragraph (lines 28-32) says the lane names every clean report with no private reference and a passing guard, and that two door reports are held for another reason. Re-wording 6575's reason alone would make that paragraph false, because 6575 would then be a third report held for another reason. The true cure is a placement decision: carry 6575, or name a third reason in the paragraph. That is root's call, and E2-P's note already allows such a report to be carried in a later records part.
- **A1** (the title compresses). True as a summary, per 7059; not a falsehood.
- **A2** (the register entry 32a basis line says every EM-1 commit's trailer). The register is not the manifest. A dated correction after the entry is the hand's, at a later round that touches the register.
- **A6** (a fifth 2026-10-01 blob). It belongs to root's A3 record, not to a manifest sentence.
- **A7, A8 and A9** (engine phrasing and README cell). These are engine wording, not curable in the manifest.
- **A10** (the claims rest on others' work). Not a falsehood.
- **A11** (investigator 5116's lock bundle). A completeness note inside the B4 comment, which I did not touch.
- **A12** (a brief's console placement). The brief does not enter main.
- **A13** (the lead tool lacks root's classes). It still does (section 4).
- **A14** (the bridge disclosure goes to the PR body). Not a manifest text.
- **A15** (for root). See section 6.

## 4. The screens and the engine, each with its result line

The gate marker `W/STREAMS/GATE-ACTIVE` existed throughout, held since 21:59:18Z for another unit's records part, and the oracle count (the test rule's `ps … awk` line) printed `2` at 22:16:25Z and again at 22:17Z. I ran no test, module or container at any time. The screens and the engine import are read-only scripts, run one at a time. The 6509 runs report 4.9 to 13.1 seconds each; the lead tool prints no time and I did not record one. That is the class 7059 also ran under the marker. Root may judge whether they should have waited.

| what | command (abridged; `<P>` my worktree, `<H>` the hand's checkout) | verbatim result line |
|---|---|---|
| tool copies | `W/STREAMS/tools/r241_lead.py` (sha256 `48d8afe66d6d886f`) copied as `W/7062/r241_lead.py` with M set to `86e19764e54b…` (sha256 `6640f974339100e7`); `W/6509/scripts/r241_6509.py` (sha256 `52c7294d196ffd55`) copied as `W/7062/r241_6509_M9a23214bf.py` with M set to `9a23214bf920…` (sha256 `4f78d078b433405f`, the same digest as door 7059's M-set copy) | `diff` of each pair shows one changed line, the M assignment (line 9 and line 13) |
| ruling-241 screen, the whole manifest, 6509 instrument M-set | `python3 -I -u W/7062/r241_6509_M9a23214bf.py <H> 86e19764e… --textfile W/7062/evidence/em-1-j6.toml --json …` (exit 0) | `FAILING HITS: 20 \| by class: {'PRIOR': 20} \| T1 0 T2 20 \| messages 0` (peak-RSS and seconds fields cut). **NEW 0.** The 20 rows sit at 7059's 20 line positions, shifted by my inserted lines: +2 from old line 19 on, +3 from old line 267 on. I compared positions; of the lengths I compared only the 6487 line's, now 24 characters where root's tip gave 25. |
| the same, my commit in range mode | `… r241_6509_M9a23214bf.py <H> b716065f0… --frm 86e19764e…` (exit 0) | `FAILING HITS: 1 \| by class: {'PRIOR': 1} \| T1 0 T2 1 \| messages 1`. The one row is `em-1-j6.toml:296 len 24 (stripped 23)`, PRIOR, `M files containing it 6`. |
| lead screen over my commit | `python3 -I -u -c "<chdir to <S>, run_path>" W/7062/r241_lead.py <H> b716065f0…` (exit 0) | `FAILING HITS: 1`. T1: one run passes as `session URL`. T2: one passes as `path`, and one `RUN FAIL … em-1-j6.toml:296 len 24`. **Not the brief's 0.** The row is the PRIOR run above. The brief's named exception, at the co_author line, does not appear, since my commit does not touch that line. |
| why the row appears | `… --textfile <root's tip manifest>` | root's tip already held a PRIOR row on the old 6487 line: `:293 len 25 (stripped 24) … M files containing it 75`. My A3 edit changed that line, so the lead tool counts the line as added and finds a PRIOR run of the same guard phrase. |
| a tested wording that removes it | `… --textfile W/7062/evidence/alt-6487-line.txt` | `FAILING HITS: 0 \| by class: {} \| T1 0 T2 0 \| messages 0`. The tested reason keeps the same claim: over the code without this unit the tree's person-data guard reads one string in it as a receipt that names nothing in that code. I did not commit it, because a second commit or an amend would break the brief's one commit or the append-only law (section 6). |
| TOML | `python3 -c "import tomllib; tomllib.load(open('<P>/tools/landing/manifests/em-1-j6.toml','rb')); print('tomllib: parsed')"` (exit 0) | `tomllib: parsed` |
| main's engine `load` and field rule | A sparse, shared, fresh clone of main at `7849c9f919081552296af1bccaf2abe4dd27a43c` (only `tools/landing/` checked out, clean, no `__pycache__`), imported with `PYTHONDONTWRITEBYTECODE=1 python3 -I -B W/7062/scripts/fieldcheck.py …` (exit 0). The corpus is built as `checks.substance` builds it: the 18 changed files at the tip, plus the lane's and the final maker's reports after `carry.redact`. Rulings come from main's `rulings_at`. | `load: ok; digest 54a96ccd32a170a8fe2157a61b0751aa09502b89ef6b1b9886941b6048e87a0f`; `rows: lane 8 not_carried 18 decisions 71 cites 20`; `check_fields: ok` |
| control | the same `load` over root's tip manifest | `control digest ff2614a97604dc795ff3337dd4abbea13cd5c96a7fea702d996d444ff3945689`, equal to the stamp's manifest digest that 7059 reports |

The manifest digest moves (`ff2614a9…` to `54a96ccd…`), so the dry stamp no longer admits `run`. Check and dry must run again, as the brief expects.

## 5. The sweep: every comment, field and row, at the new line numbers

What 86e19764e changed (the title, `session`, `co_author`) is named nowhere else in the manifest (`grep -n -i` for session, Opus, Fable, model, title, co-author). The sentences it made false were the two 7059 found: the old 17-18 (B1) and the old 262 "as it stands" (B3). What my commit could make false is any sentence about the prep, the commits, the sizes, the counts, or what the manifest names. Each block:

- **:1**, the engine and ruling 278. Unchanged; true.
- **:3-8**, the unit, the id, the tag and the glob. Unchanged. The glob still matches only this unit's 27 saves (`ls <H>/exchange/session-2026-10-11-claude \| grep -c -- -EM-1-J6-` gives `27`). My commit adds no save.
- **:10-11**, `tip = "self"`. Unchanged; true.
- **:13-15**, the signing door. Unchanged; no `signing_door` is typed.
- **:17-20**, the final maker. Cured (B1).
- **:21-22**, the save form. Unchanged; 7059 found it true of 27 of 27, and no save is added.
- **:24-26**, the save names and layers. Unchanged; true of the 27 (7059). See section 6 on naming my save.
- **:28-32**, the lane. Line 30 is cured (A5). "Two door reports are held for another reason" is still true: the 18 not_carried rows are unchanged in membership.
- **:34-35**, the basis. Cured (B2).
- **:37-40**, the settings row. Unchanged; true (7059).
- **:42-88**, the earlier record. Unchanged; B4 stands (section 2). Its sentence that nothing typed below counts the earlier record stays true: no typed field names an earlier-lineage file.
- **:99-100**, `[deps]`. Unchanged; true (7059).
- **:121-123**, the map. Unchanged. My commit touches no map path.
- **:260-273**, `split_bytes`. Cured (B3). "The same value splits the records lane" stays true, since the value 650,000 is unchanged.
- **Fields.**
  - `[unit]` (`id`, `title`, `branch`, `tip`, `base`, `rulings`): unchanged; the branch is the one my commit is on.
  - `[merge]`, its four rows: unchanged.
  - `[basis]` `kind`, `date`, `ruling`, `cite`, `statement`: unchanged.
  - `[basis].session` and `co_author`: unchanged, and my commit's trailers name the same session and model (`git interpret-trailers --parse`).
  - The twenty cites: one cured (144, :213); the other nineteen unchanged.
  - `door_tag`, `globs`, `split_bytes`, `final_maker` and the eight lane pins: unchanged.
  - The 18 not_carried rows: one cured (6487, :296), one left (6575, :302, A4); the rest unchanged.
  - `[substance]`, all six fields: unchanged. None speaks of the prep, the commits, the session or the model. `revert` still holds, since my commit adds no register revert line.
  - The 71 decisions rows: unchanged. The one that names this prep (:726, 6583 A10 and A11) says the dated corrections fall beyond it, and my commit makes none.

No other sentence was found false.

## 6. For root

1. **B4** (section 2). It needs root's ruling against W/7023/BRIEF.md:85 and DECISIONS.md:346 before any B4 change.
2. **The lead row.** The lead screen gives `FAILING HITS: 1` over my commit, a PRIOR run, NEW 0. The tested wording in `W/7062/evidence/alt-6487-line.txt` screens 0 rows, and its words make the same claim. It can go into the next manifest commit, which B4 requires in any case unless option (b) is chosen. Or root may accept the PRIOR row as it stands.
3. **The population after this commit**, which the brief did not ask me to change:
   - 7059's report is not yet in REC (the glob matches 27 files). Once saved under the glob, `checks.inputs` refuses until it is named in the lane or not_carried rows. If named, each of its advisory ids A1 to A15 needs a decisions row (7059's own A15 and its section 6).
   - My report is a maker report on this unit. Rule R1's last sentence (`W/STREAMS/LANDING-TRAIN-PLAN.md`, rule R1) makes a prep maker's report the final maker. The engine precedent of 2026-10-27T05:40Z in DECISIONS did that, moving the earlier final maker to the lane. The brief asked me only to make the comment true, so `final_maker` stays 7023's.
   - If root follows R1, `final_maker` becomes my save and 7023's report joins the lane (pin `bea52fae71e3412f44ae357105264d7f8e047c5c5cdbc3c0ba12e0d74b22c3f1`, which 7059 measured NEW 0 with a passing guard). Lines 17-20 then change again.
   - If root keeps 7023, my save, once in REC, must be named in the lane or not_carried rows.
   - A `prep` save name with `-r2-` would keep lines 24-26 true. This report is well under 114,238 bytes.
4. **A4** (section 3): carrying 6575, or naming a third reason in the lane paragraph, is root's placement call.
5. **A2**: the register's entry 32a basis line still says every EM-1 commit's trailer declares the basis. My measurement, all from `git interpret-trailers --parse` per commit, follows. None of the unit's 13 commits has a trailer of that key, nor has mine. Of the 28 commits on `a2eed0dfb..dc0adf8ee` (0 merges), 7 carry one naming 126, and 5 of those (`cd6212c58`, `9f2c936d0`, `7948eeae4`, `8f286dad4`, `e0dd37b80`) also name 144 and 147. A raw count of commits whose message mentions the trailer gives 7. This is the same population 7059 measured.

## 7. Files I wrote

- In the repository, one file, in one commit:
  - `tools/landing/manifests/em-1-j6.toml`, +16 −13, now 756 lines and 35,575 bytes, sha256 `73650ea2c7048a2d`.
- In my unit folder (W/7062):

| file | role |
|---|---|
| `STARTED` | the start file |
| `r241_lead.py` | the lead tool, M set |
| `r241_6509_M9a23214bf.py` | the 6509 instrument, M set |
| `scripts/fieldcheck.py` | the engine load and field-rule check |
| `scripts/receipt_6487.py` | the receipt-rule test of 6487's save |
| `evidence/em-1-j6.toml` | the screened copy of the manifest, byte-equal to the committed blob |
| `evidence/commit-msg.txt` | the commit message |
| `evidence/alt-6487-line.txt` | the tested alternative reason |
| `evidence/engine-load.txt` | the engine output |
| `evidence/receipt_6487.txt` | the receipt-rule output |
| `evidence/r241_*` | the screen outputs |
| `FINAL.md` | this report |

- In `<S>`: a sparse shared clone of main, two scratch copies of the manifest, and the lead tool's working folder with its `fails.pkl`.
- This report's own checks, run on its bytes at the first hand-back (section C5 gives the result on the whole report with the continuation):
  - the M-set 6509 instrument in `--textfile` mode, 8 rows, all PRIOR, NEW 0; an earlier draft showed one NEW run, in my own sentence on the unit's trailers, which I re-worded;
  - main's person-data guard with the trailer address removed, `[]`;
  - receipt-shaped runs 0, digest-claim lines 0;
  - lines with a home path, a tilde path, the account name, an at-sign or the scratchpad's path, 0 each.
- Nothing in `<H>` or `<E>`.

## 8. Slips, disclosed

- **A `cd` in a command chain, twice.** The first was a read-only `cd <P> && git status …` at the start. The second ran my first engine import inside a `cd` into the system's temporary folder, joined by `&&`. Neither changed anything. Later commands used `git -C` and absolute paths, and the lead tool's working folder was set inside its Python wrapper.
- **Script errors.** My receipt test failed twice before it ran: `git ls-tree` refused the exclude pathspecs, and `subprocess` needed bytes. Each error printed nothing of any file. I fixed the script, and its copy in W/7062/scripts is the version that ran.
- **The tomllib command** ran without `-I`, in the brief's own form, from a working folder outside the repository.
- **Held reports on my terminal.** For A5, I printed the status lines of 6580 and 6581, which give item numbers and NOT DONE marks. For A4, I printed a shape of 6575's one `/tmp/` token, its letters masked, and for A3 a count for 6487. To place the lead row, I printed 55 characters of my own manifest line. None is quoted here.
- **Writes outside my folders.** Only the commit in `<P>`, which wrote objects and moved the branch ref in the shared repository. `<P>` is clean after it.

## 9. Revert

`git -C <P> revert --no-edit b716065f07761baa29e8b28e5ebdbfd8ea256092` (a new commit; the branch is unpushed, and nothing is rewritten).

INCOMPLETE

## Continuation (B4 under the amended ruling)

Root's message after my hand-back said that my stop on B4 was correct under the brief. It said root has amended the form of its ruling (3) for landings under the follow-up engine, and it asked for one more commit over `b716065f0`, with no amend and no push. Before acting I read the amendment: `W/STREAMS/DECISIONS.md`, the entry stamped 2026-11-03 03:57 IST, line 12 when I read it at 22:27Z. I quote none of it. It cures B4 in the form option (a) described, and it names this maker to finish. My clock is unchanged (start 22:02:23Z); this section was written at 22:31Z.

### C0. The second commit

| item | value | command, then result |
|---|---|---|
| commit | `ac84fe8ecdedd10f9eff105a302ca595814edad1`, parent `b716065f0` | `git log --format='%h %p' -3` gave `ac84fe8ec b716065f0`, `b716065f0 86e19764e`, `86e19764e 64e476e8f` |
| changed paths | the manifest only | `git diff --stat b716065f0 HEAD` gave `1 file changed, 21 insertions(+), 50 deletions(-)`; `git diff --stat 86e19764e HEAD` gave `1 file changed, 35 insertions(+), 61 deletions(-)`; `git diff --name-only ce5dbacc9 HEAD` (the doored head, rule R1) gave only the manifest |
| trailers | the two lines the brief names, last | `git log -1 --format=%B HEAD \| sed '/^$/d' \| tail -2` printed the Co-Authored-By line naming Claude Opus 5.5 and the Claude-Session line naming this session |
| the manifest now | 727 lines, 32,567 bytes, sha256 `9a6b2de7230c9297` (blob `1c303dd84`) | `git show HEAD:<manifest> \| wc -lc`; `cmp` against my screened copy `W/7062/evidence/em-1-j6.c2.toml` gave `cmp=0` |
| commits over the base | 15, both of mine with one parent | `git rev-list --count 7d9185ace..HEAD` gave `15` |
| worktree | clean | `git status --porcelain \| wc -l` gave `0` |

### C1. B4: what replaced the by-file list, and where each figure comes from

The earlier-record comment was lines 42-88 at `b716065f0` (47 lines) and is lines 42-59 now (18 lines). Its first two sentences are kept as they were. The new comment:
- describes the record in the hand's amended form and cites that form by its record's stamp;
- keeps the worker lists (worker numbers are not file names);
- replaces the 131 REC file names with counts, folders, name patterns and prefixes;
- replaces the 13 file names of the 2026-10-01 folders with their two folder paths, their counts and their name prefixes;
- keeps the register-workers sentence;
- ends by saying that the reports the landing texts count, as saved by the hand and named by this manifest, are those in its records table (the lane, the not_carried rows, the final maker and the signing door).

Each figure is from `W/7062/scripts/rec_earlier.py`, run read-only over the hand's REC folder (exit 0, `W/7062/evidence/rec_earlier.txt`). Its result lines, verbatim:
- `selected 131 {'<top>': 7, 'journeys': 124}`: the files at REC's top level and in its `journeys/` folder whose names hold `-EM1-` or `-J6-` and not `-EM-1-J6-`.
- `-EM1- 74 -J6- 57 both 0 top -EM1- 7`
- `prefix {'M': 51, 'ROOT': 1, 'DOOR': 75, 'INV': 3, 'QUAL': 1} json 1`
- `EM1 workers 30 J6 workers 6 no worker 5`: the 30 and 6 are the worker lists the comment keeps.
- `equal to the by-file list at b716065f0 lines 54-88: True`: the pattern finds exactly the files the old list named.
- `REC files 2245 names with EM1/EM-1/J6 in any case outside the unit form 155 of which the selected 131 other folders {'lock-bundle-5116/frames': 18, 'renders-5096/shots': 6} case-sensitive -EM1-/-J6- elsewhere 0`. The other 24 are lower-case image names, which the stated pattern does not find and the old list did not name.
- `4695 in an EM1/J6 REC name: False`, and the same for 4721, 4976, 4992 and 4993: the register-workers sentence holds.

The 2026-10-01 folders, by name prefix only: `git ls-tree -r --name-only feeac099a -- <the two folders>`, counted by prefix, gave doors: BYPASS 1, DOOR 1, PLAN(-DOOR) 3, README 1; makers: MAKER 3, PLAN(-INV) 3, README 1. The same `ls-tree` at `HEAD` gives 0 files. The deleting commit is `50be947fb` (`git log --diff-filter=D`).

### C2. The re-sweep after B4

- **:7-8**, the glob paragraph. Its parenthetical said the older names' reports are named in the last comment of this header, which became false. It now says the last comment of this header describes their record.
- **:17-20**, the final maker. "cure maker 7062's commit" became "commits", since there are two. Each changes only the manifest (C0).
- **:14**, the signing door's report names the final maker's report by its file name. This is about the signing report's own text, not about this comment; true and unchanged.
- **:42-59**, the earlier record. "Nothing typed below counts it" still holds: no typed field names an earlier-lineage file. The comment cites the amended form by its record's stamp.
- No other line speaks of naming reports by file or of the header's list. `grep -n -i -E 'last comment|by REC name|by file|named in|names (them|each|every)|header'` before the edit found lines 7, 8, 53 and 100. Line 53 was inside the replaced block. Line 100 (the `[deps]` comment, now :71) refers only to the settings reason. Every other comment, field and row is as section 5 swept it, at line numbers 29 lower from old line 89 on.

### C3. The PRIOR row at the 6487 line

The reason is now the wording I tested (`W/7062/evidence/alt-6487-line.txt`): over the code without this unit, the tree's person-data guard reads one string in it as a receipt that names nothing in that code. It is line 267 now. It makes the same claim A3's measurement supports (section 3).

### C4. The screens and the engine, on the committed bytes

| what | command (abridged) | verbatim result line |
|---|---|---|
| lead screen, M = root's tip, over both commits | `python3 -I -u -c "<chdir to <S>, run_path>" W/7062/r241_lead.py <H> ac84fe8ec…` (exit 0) | `FAILING HITS: 0`. T1: two runs pass as `session URL`, one per message. T2: one passes as `path` at :267. The brief's co_author exception does not arise, because neither commit touches that line. |
| 6509 instrument M-set, range mode, the same population | `… r241_6509_M9a23214bf.py <H> ac84fe8ec… --frm 86e19764e…` (exit 0) | `FAILING HITS: 0 \| by class: {} \| T1 0 T2 0 \| messages 2` |
| 6509 instrument M-set, the whole manifest | `… --textfile W/7062/evidence/em-1-j6.c2.toml` (exit 0) | `FAILING HITS: 19 \| by class: {'PRIOR': 19} \| T1 0 T2 19 \| messages 0`. **NEW 0.** The 19 are the earlier 20 less the 6487 line's row, at the earlier positions moved up 29 after line 41. The new comment holds no row. |
| TOML | `python3 -c "import tomllib; …"` (exit 0) | `tomllib: parsed` |
| main's engine at `7849c9f91`, `load` and the field rule | `PYTHONDONTWRITEBYTECODE=1 python3 -I -B W/7062/scripts/fieldcheck.py …` (exit 0; `evidence/engine-load-c2.txt`) | `load: ok; digest 6cbeb5357d45f27843c05dee8c0e6644944dce34574d90972e05c12e7c95bf9a`; `rows: lane 8 not_carried 18 decisions 71 cites 20`; `check_fields: ok` |

The gate marker still existed, and the oracle count printed `2` at about 22:30Z. I ran no test, module or container.

### C5. Files written in this continuation

| file | role |
|---|---|
| the manifest | one commit, +21 −50 |
| `evidence/em-1-j6.c1.toml` | the manifest at `b716065f0`, the input of the REC measurement |
| `evidence/em-1-j6.c2.toml` | the screened copy, byte-equal to the committed blob |
| `evidence/commit-msg-c2.txt` | the commit message |
| `evidence/r241_lead_c2.txt` | the lead screen output |
| `evidence/r241_6509_range_c2.*` | the range-mode screen outputs |
| `evidence/r241_6509_textfile_manifest_c2.*` | the textfile screen outputs |
| `evidence/engine-load-c2.txt` | the engine output |
| `evidence/rec_earlier.txt` | the REC measurement output |
| `scripts/rec_earlier.py` | the REC measurement script |
| this section | |

This whole report, the continuation included, was checked on its final bytes:
- the M-set 6509 instrument in `--textfile` mode (`evidence/r241_6509_textfile_FINAL.txt`), all PRIOR, NEW 0;
- main's person-data guard with the trailer address removed, `[]`;
- receipt-shaped runs 0, digest-claim lines 0;
- lines with a home path, a tilde path, the account name, an at-sign or the scratchpad's path, 0 each.

### C6. Still for root (unchanged by this continuation)

- **The population.** 7059's report, and mine once saved, must be named in the records table before `check`, or `checks.inputs` refuses once they are under the glob (section 6, item 3). The new header sentence makes the records table the population the texts count, so naming them there is what keeps those counts whole.
- **The final maker.** Rule R1's sentence on the prep maker's report, set against the comment that keeps 7023 (section 6, item 3).
- **A4**, 6575's reason, which awaits a placement call, and **A2**, the register's dated correction.
- **Check and dry.** The manifest digest moved again, to `6cbeb535…`, so both must run again.

### C7. Slips in this continuation

- One read-only command used an unset shell variable. It ran `git -C <unset>/main-clone status` against a path that does not exist, and git printed an error to a discarded stream. I cite none of its output, and nothing was written.
- I wrote the new block through a Python script that read the file and replaced lines 42-88 by index after asserting their first and last lines, then wrote a temporary file and moved it into place. The diff (C0) shows only the intended hunks.

### C8. Revert

`git -C <P> revert --no-edit ac84fe8ecdedd10f9eff105a302ca595814edad1 b716065f07761baa29e8b28e5ebdbfd8ea256092` (new commits; nothing pushed, nothing rewritten).

COMPLETE
