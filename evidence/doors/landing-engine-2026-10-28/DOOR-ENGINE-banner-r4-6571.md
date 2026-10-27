*Saved verbatim from the report of door 6571 on the landing engine; nothing below this line is added or removed.*

#6571 DOOR-ENGINE-banner (round 4): the signing door's reading of the landing engine's dry package at c03dbb02a against the record

PACKAGE a53c17fb50a68bc5

Door 6571, the banner door of round 4 (Opus 5.5, xhigh), stream L, under root 6319. I built none of the engine, none of its cures and none of the reports I read, and I judged no earlier round of it. Clock start 2026-10-27T18:36:22Z (my STARTED file); this report written from 2026-10-27T19:10Z, every time read from the system clock. I wrote nothing in the hand's checkout or in the engine landing folder: every script and screen output I made is kept beside this report in my own unit folder. Symbols below: HAND is the hand's checkout, OUT the dry's output folder; neither path is written here.

The final maker's report this door read: `M-LANDING-ENGINE-engine-r15-6566-report.md` (maker 6566, round 15), 31,536 bytes, sha256 `4296415ed65a10806f2362338aee358508cde1dd5b28f297c6935f7be868a1dc`, equal to the brief's pin, to DRY-STAMP's `final_maker` and to the makers README row (`4296415ed65a1080`, 31,536).

## 0. Subject, pinned and re-measured

- `git -C HAND ls-remote origin refs/heads/claude/landing-engine-5143 refs/heads/main` (exit 0): `c03dbb02a7707e48b633824ca0d12629c35be9cc refs/heads/claude/landing-engine-5143` and `7d9185acef112b0da5b3123350f9de6e9428066c refs/heads/main`. The tip has one parent, `ee8940cd3325c34de404a5fb12d2a9a2f0f3b905`; `git merge-base` of tip and main is `35ce008d87b58d68e6a5d44430c3bb081102fbbe`.
- The engine tree the dry ran: for each of the unit's 17 paths over `35ce008d8`, `git hash-object` of the tree's file equals the tip's blob: `unit paths 17 mismatches 0`.
- DRY-STAMP: sha256 `1c6841e0eb9b6fbcb266b345216930ea4520a9a55e8be7cfd788ae38de5412d7` (see A5 on the brief's fill-in). Its `tip`, `base` (main) and `package` fields are `c03dbb02a…`, `7d9185ace…` and `a53c17fb50a68bc5`; the sha256 of each of the eight texts equals its `texts` entry; the dry's own copy of the message is byte-equal to `land-msg.txt` (`cmp` exit 0).
- The manifest copy is byte-equal to the tip's `tools/landing/manifests/landing-engine.toml` (`git hash-object` `7fa2fce59425ab32dd3513a3b8de39f384295650`, `cmp` exit 0). The tip's own `manifest.digest(manifest.load(copy))`, run with `python3 -I -B`, prints `9b001e8961d7976c226aac3333bc13cf9ab911652f2531067071603772afefcc`: equal to DRY-STAMP's `manifest` field and to the digest line of both code-lane READMEs.
- Before each run: `ps -axo args= | awk …run_evals|statespec_shards…| wc -l` printed `0` at 18:46Z, and the gate marker was absent at 18:46Z and 19:09Z. I ran no suite, no test module and no Linux image; nothing waited.

## 1. The round-15 cure (mandate 5)

I read CI's records-door review of PR #343 first. Its one blocking ground: the engine's register entry, map row and gate comment gave, as the reason for having no load ceiling, a ruling that main does not hold, while the message said every ruling the unit is built to is on main. Its advisories numbered one to five: the docstring's universal, the refusal universal, rulings 282 and 241 missing from the law list, held refusals retold, and "no checker of the suite".

**(i) The diff `ee8940cd3..c03dbb02a`.** `git diff --stat`: 6 files, +54 −32 (the register entry at four paragraphs, the test module, the map, `__init__.py`, `gate.py`, the manifest). Each changed sentence against its source:
- Register "What it replaces", the docstring (lines 3–10, 18–23) and the manifest's `what_it_is`: the engine performs each check of the windows except those the map marks generated away or dropped. The map's 148 rows count `implemented` 116, `generated away` 31, `dropped` 1 (my count over the table rows); true by the map. The quoted docstring in the texts equals `tools/landing/__init__.py` lines 3–10 whitespace-joined (`True`).
- Register "What it checks", the docstring and `what_it_is`: each refusal the engine makes opens `REFUSE: `, and argparse refuses an unparseable command line with its own usage message on stderr, exit 2. `__main__.main` catches `Refused` and every other exception into one `REFUSE: ` line (`tools/landing/__main__.py:253-258`). Witness: calling the tip's `main` with an unknown command gave `exit 2 | stdout empty True | stderr starts usage: True`.
- Register "What it checks", the map's load-hold row (`tools/landing/CATALOGUE_MAP.md:236`), `tools/landing/gate.py:44` and `packages/spine/tests/test_landing_engine.py:1303`: the unlanded citation is struck; the reason now given is ruling 284, cited at `exchange/RULINGS_2026-10-14.md:23`. On main that line heads ruling 284 (the tip's `manifest.rulings_at` gives `exchange/RULINGS_2026-10-14.md:23`). It concerns session limits and pacing; the words load, ceiling, CPU and headroom do not occur on it (`grep -o -i` count: none). The windows' catalogue (`INV-LANDING-ENGINE-5141.md`, held) names ruling 284 for its load-hold class. True as worded; see A2 on the phrase "the windows' load hold".
- Register "Doors": each verdict it states equals the named report's last line, by my measurement over the hand's records folder. 6332, 6333, 6342, 6343, 6405, 6419, 6455 and 6476 end REFUSED; 6404, 6450, 6456, 6524, 6531, 6532, 6533, 6544 and 6557 end SAFE; 6534 and 6546 end REFUSED. Held 6405 and 6419 now carry only a verdict and a reason, with no grounds. 6419's reason holds: main's person-data guard returns the kind `phone` on its bytes. PR #343: `gh pr view 343` gives `"state":"CLOSED"`, `"mergedAt":null`, head `83cb377767148b0e7f89985f2c88fdaccbb1b501`, whose one parent is main `7d9185ace`. The review sits in the campaign's working folder and is not among the 54 saved files. The records lane holds exactly 6531, 6532, 6534, 6546 and 6557, and every other door the paragraph names is in the manifest's not-carried list. Each reason the paragraph does not give is a private path, NEW words or both, as the message's list says.
- Register "Reversal": `landing-engine.toml:212` is the `revert =` line (true).
- Test comment at :1303 and gate comment at :44: no code change (ii).
- Manifest: the comment counts hold (lane fourteen; 36 held in the later group plus the three earlier makes the 39 named; makers 6511 to 6551 are seven). `rulings` is `278 279 282 286 287 290 241 123 13`. Three new `[[basis.cites]]` rows: 282 at `exchange/RULINGS_2026-10-14.md:19`, 241 at `exchange/RULINGS_2026-10-11.md:29` and 13 at `exchange/RULINGS_2026-09-12.md:262`, each the heading line on main. The final maker is 6566's round-15 report, and the lane takes 6551 and 6557 with pins equal to their bytes (`pin-ok`). 6405's reason is re-worded without its grounds, and `what_does_not_change` now names the one test module.
- The delta screens NEW 0: the brief's instrument with `--frm ee8940cd3…` printed `T1 lines 32 messages 1  T2 added non-empty lines 51` and `FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 1` (exit 0).

**(ii) AST equality, by my own script** `ast_eq_6571.py` (it parses both sides of every changed `.py`, drops each module, class and function docstring, and compares `ast.dump`; a control mutates one `return`/`raise` line and must be seen). `python3 -I ast_eq_6571.py HAND ee8940cd3 c03dbb02a` (exit 0):
```
packages/spine/tests/test_landing_engine.py: AST-EQUAL
tools/landing/__init__.py: AST-EQUAL
tools/landing/gate.py: AST-EQUAL
control (one return/raise line of packages/spine/tests/test_landing_engine.py mutated): DETECTED
py files changed 3; AST differences 0
```
No code reads the package docstring at run time: the only `__doc__` read is `__main__.py`'s own first line (`tools/landing/__main__.py:225`), and that file did not change.

**(iii) The population of rulings, measured by me.** My script `rulings_pop_6571.py` reads the tip's blobs: every `tools/landing` file (the manifests counted separately), the test module and the unit's added register lines. It extracts every number after "ruling"/"rulings", every "rule N" and every ruling-and-date pair. `onmain_6571.py` places each number on main with the tip's own `manifest.rulings_at` (`rulings headed on 7d9185ace: 272`). In scope (`.py`, the map, the test module, the register entry) there are 16 distinct real rulings, plus rules 36 and 38 and four fixture numbers:

| ruling | named in | class | heading on main |
|---|---|---|---|
| 13 | gate, manifest, texts, map, test | L: the three landing conditions the gate and basis state | `RULINGS_2026-09-12.md:262` |
| 123 | texts | L: the numbers sentence states the bound files untouched | `RULINGS_2026-09-30.md:15` |
| 241 | manifest, texts | L: a typed quotation refused, rulings cited by number | `RULINGS_2026-10-11.md:29` |
| 278 | `__init__`, carry, write, test, register | L: the engine itself | `RULINGS_2026-10-14.md:7` |
| 279 | `__init__`, carry, manifest, texts, write, map, test | L: two lanes | `:9` |
| 282 | checks, manifest, write, map, test | L: `[deps]` read and checked | `:19` |
| 286 | facts, merge, texts, map, test | L: the register number generated | `:31` |
| 287 | `__init__`, carry, texts, map, test | L: the home-path redaction | `:33` |
| 290 | `__init__`, carry, texts, map, test | L: the records split | `:43` |
| 28 | gate (a printed line) | O: names the authority the hand merges under | `RULINGS_2026-09-03.md:51` |
| 64, 89 | checks, manifest, map, test | O: a condition on other units' cites (checker moves) | `RULINGS_2026-09-24.md:78`, `:989` |
| 262, 265 | test | O: strings in a wrap test and a fixture delegation | `RULINGS_2026-10-13.md:13`, `:21` |
| 284 | gate, map, test, register | O: why the engine carries no load hold | `RULINGS_2026-10-14.md:23` |
| 288 | gate (a refusal string) | O: points to the quiet-host practice the hand keeps (A4) | `RULINGS_2026-10-14.md:35` |
| 300, 997–999 | test | O: fictional fixture rulings of the test's own repository | not on main, by design |
| rule 36, rule 38 | checks, manifest, texts, `__main__`, carry, map, test | L | `exchange/STANDING_AUTHORITY.md:143`, `:158` |

The L set {13, 123, 241, 278, 279, 282, 286, 287, 290; rules 36, 38} equals the message's law list, and every list line cites the heading line above. I read each cited line on main, and each list statement is true of the ruling it cites; no ruling text is reproduced here. Every ruling in the population, L or O, heads a line on main at the base, so the message's universal holds of the whole population (the door's B1 shape). The only date-named rule the code cites outside this list is root's working rule of 2026-10-26, in three comments; it is not a ruling (A3). Maker 6566's table classes the same numbers the same way. I used it only as a comparison after my own count.

**(iv) No landing text cites a ruling not on main.** Every "ruling(s) N" and "rule N" in the eight texts and the unit's register lines: `rulings ['13', '64', '123', '241', '278', '279', '282', '284', '286', '287', '290']`, `rules ['36', '38']`. 64 enters only inside door 6532's quoted heading. All of them head a line on main at `7d9185ace` (table above). The register heading's date 2026-10-25 is the entry's own date, not a citation (root's ruling of 17:50Z), and no line names a ruling of that date (my dated-ruling search: none).

**(v) The five advisories.** The CI door's first, on the docstring's universal: cured (the docstring, `what_it_is` and the register now except the generated-away and dropped rows; true of the map's 116/31/1). Its second, on the refusal universal: cured and witnessed (exit 2 above). Its third, on rulings 282 and 241: cured (both in the list with their lines, and 13 added; (iii)). Its fourth, on retold held refusals: cured. The register's Doors paragraph gives 6405 and 6419 a verdict and a holding reason only, and 6405's not-carried reason is re-worded without its grounds. Separately, decision row 3 keeps the hand's typed reading of held door 5146's round-2 advisory, as root's E8 orders. I measured no run of 32 or more prose characters shared between that row and the held report. Its fifth, on "no checker of the suite": cured. Over `35ce008d8` the unit adds one test file and changes no other test, and `what_does_not_change` now says so.

## 2. Every text against its source (mandate 1)

Sources: the hand's records folder `exchange/session-2026-10-11-claude/`, the manifest, main's rulings files, the tip's code. My `records_6571.py` measured all 54 `*ENGINE*` files the manifest's glob finds. It prints role, bytes, digest, last-line class, home and private-path counts and the person-data kinds main's guard returns, and never a line. Result: `REC files by globs 54; manifest names 54 (lane 14, not_carried 39, final maker 1); REC minus named []; named minus REC []` and `{'lane': 419698, 'lane_door': 5, 'lane_mk': 9, 'nc_door': 21, 'nc_other': 18, 'nc_refused': 13}`.

- **Subject line and title.** The subject's ruling numbers equal `[unit].rulings`; the title is the manifest's.
- **What it is / does not do.** The docstring quote and the commands are as in (i) (`choices` at `__main__.py:226`). The network reads are as stated: `ls-remote` and `gh pr list` (`checks.py:54`, `:62`), `gh pr view` and `gh api …/check-runs` (`gate.py:101`, `:104`), polled with `poll=60, timeout=3600` (`gate.py:127`). There is no `git commit` or `git push` call; the merge is `--no-ff --no-commit` then `merge --quit` (`merge.py:255`, `:286`).
- **The numbers.** `rev-list --count 35ce008d8..tip` gives `commits 67 merges 0`. Trailers parsed by `git interpret-trailers --parse`: `Opus 5.5 co-author trailers: 67`. `git diff --numstat --no-renames` gives `total +5743 -1`; `--name-status` gives `15 A`, `2 M`. Each per-file count in the message equals its numstat row, in descending order. `tools/stranger_sources.json` on main binds `files 14`, and its intersection with the unit's paths is `0`. The test module holds 94 class-level `def test_` (`grep -c "^    def test_"`: `94`). The 4 further textual matches are a nested function and string fixtures, which the engine's parse rightly does not count. Main's last migration is `db/migrations/0132_the_appeal_count_has_an_index.sql`, and the appeal's landing commit `f97e1c88b` carries `#339`. The register heading the branch carries is the one quoted, at `exchange/CHECKER_CHANGES.md:1170` of the tip.
- **The merge.** `git log --first-parent 35ce008d8..7d9185ace` shows six commits: MB-1 (#336), RULINGS-2 (#337), the appeal, and three Codex records commits. The files both sides changed (`comm` of the two name lists) are exactly `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md`. The other 15 unit files therefore land at the tip's blob.
- **The doors paragraph.** Carried: 6531, 6532 and 6557 end SAFE; 6534 and 6546 end REFUSED; the signing door is SAFE at run. That makes 6 carried, 2 REFUSED and 4 SAFE. Each quoted opening equals the carried file's first heading line, with `#` removed (`opening equals a heading line True; heading index 0`, five of five). Each carried REFUSED holds one `**B<n>.` heading (`grep -c`: 1 and 1), and its quoted B1 is that heading, in the message and in the banner. The 21 held door reports are named, and the 13 the texts say end REFUSED are exactly the 13 held door reports whose last line is REFUSED. 6 + 21 = 27 door reports in the record (A1).
- **The records.** The lane carries 5 door and 9 maker or investigator reports, 419,698 bytes in one part, under the 550,000 threshold. 14 + 39 = 53 others. Every README row's bytes and 16-hex digest equals my measurement of the file. Each lane pin equals the file's sha256, and no carried file or the final maker holds a home path (`home 0` on all 15). Each verdict cell is SAFE or REFUSED only for a door whose last line is that word; the nine maker rows and the final maker read "in the report" (last line `OTHER`).
- **Not carried, with reasons.** 39 named, each with the manifest's reason; no word of a held report is quoted (heldwords, below). The person-data reasons hold: main's guard returns `['phone']` for 6401 and for 6419. The NEW reasons hold under the brief's instrument for 22 of the 23 that claim them; the exception, `INV-ENGINE-REVERSAL-5165.md` (`FAILING HITS: 4 | by class: {'PRIOR': 4}`), is earlier doors' routed item (A7). Every carried report and the final maker screen NEW 0 (each `by class` holds only PRIOR; `M-ENGINE-REGISTER-5169-preparation.md` has 0 hits), so E2 holds.
- **Held words.** My `heldwords_6571.py` compares, for each held report, the texts and the unit's added register and manifest lines. It finds maximal shared prose runs of 32 or more characters with at least five words: `prose runs >= 32 chars shared with held reports: 575`. Of the 193 runs shared with held door reports, 148 occur verbatim in the tip's `tools/landing` files or register. I read the other 45. Each is an engine sentence with a filled count, main's reversal wording, or a carried door's own heading, which those held doors had quoted when they judged earlier packages. None is text that only a held report holds, and none is a held report's finding or last line. In the decisions paragraph the only shared runs are with held maker reports that reproduce the manifest's dispositions.
- **Decisions.** The 3 rows print door, round, id and the hand's disposition, each closed by the engine's held-report words (E8). Row 1's cite `exchange/RULINGS_2026-10-14.md:9` and row 2's `:33` head rulings 279 and 287.
- **What does not change, the Reversal, the basis.** Each was checked against the numstat and the manifest (`revert` at `:212`; the basis statement, ruling 278 at `:7` and ruling 13 at `:262`). The only person-data kind main's guard finds in any text is the `Co-Authored-By` trailer line of the message (`lines with a kind: [63] | those lines are Co-Authored-By trailers: True`); the other seven texts return none.
- **Banner and wrapped banner.** They carry the same 1,022 words, except that the wrapped form spells one numeral (`94` as `ninety-four`, the engine's line-opening rule). There are 119 lines, all opening `> `, the longest 78 characters, as the dry console states.
- **Log entry and READMEs.** Their sentences repeat facts already checked above. The four READMEs copy no report words (every "its line 1 says" cell is `—`), so E1 holds.
- **Private references.** A search of the eight texts for a home path, temporary or scratch directories, worktree or campaign-folder names, any shorthand for the campaign folder, the engine landing folder or the hand's checkout, or the account name counts 0 lines in each.
- **Root's rulings E1–E9.** E1, E2, E3 (the final maker's report: PRIOR 8, NEW 0, home 0), E6 (`staging-1.toml` is untouched by round 15), E8 and E9(a) hold as measured above. E4, E5 and E7 bind other rounds' steps and are not engaged by this package.

## 3. The typed manifest fields (mandate 3)

`[unit].title` and `[basis].statement` are true of the unit, within the wording earlier doors routed (A7). Each `[[basis.cites]]` `what` is true of its cited line (iii). The three `[[decisions]]` dispositions are as typed under E8 and E9(b): row 1 states the two-lane rule with the held exception, row 2 the redaction rule, and row 3 the hand's reading. The 39 `not_carried` reasons were measured above. In `[substance]`, `what_it_is`, `what_it_does_not_do`, `what_does_not_change`, `checker_moves` (none: the only test file the unit touches is its own), `merge_note` and `revert` are checked in section 2.

## 4. Ruling-241 screen of the texts (mandate 2)

`python3 -I r241_6509.py HAND c03dbb02a7707e48b633824ca0d12629c35be9cc --textfile OUT/<file> --json …`, once per file, each exit 0. The corpus line was `corpus: rulings blobs 18 founder files 11 normalized chars 1366929 distinct windows 1293038`. Result lines, with the run-dependent memory and seconds removed:
```
land-msg.txt: FAILING HITS: 13 | by class: {'PRIOR': 13} | T1 0 T2 13 | messages 0
banner.txt: FAILING HITS: 7 | by class: {'PRIOR': 7} | T1 0 T2 7 | messages 0
banner-wrapped.txt: FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0
log-entry.txt: FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0
README-doors.md: FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0
README-makers.md: FAILING HITS: 5 | by class: {'PRIOR': 5} | T1 0 T2 5 | messages 0
README-records-1-doors.md: FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0
README-records-1-makers.md: FAILING HITS: 4 | by class: {'PRIOR': 4} | T1 0 T2 4 | messages 0
```
Totals: NEW 0, PRIOR 47, SEALED 0, ATTRIBUTION 0, BASE 0, BRANCH-MESSAGE 0.

## 5. This report's own screen (mandate 4)

Before finishing I screened this file's final bytes with the brief's instrument, `python3 -I r241_6509.py HAND c03dbb02a7707e48b633824ca0d12629c35be9cc --textfile FINAL.md --json …` (exit 0). Result line, with the run-dependent memory and seconds removed:
```
T1 lines 0 messages 0  T2 added non-empty lines 115
FAILING HITS: 11 | by class: {'PRIOR': 11} | T1 0 T2 11 | messages 0
```
NEW 0. On the same bytes, a search for a home path, a temporary or scratch directory, a worktree or campaign-folder name, any shorthand for the campaign folder, the engine landing folder or the hand's checkout, or the account name counts 0 lines. The engine's carry checks, applied to the same bytes, find guard kinds `[]`, receipt-shaped runs 0 and digest-claim lines 0, and `carry.guard_name` passes. The file quotes no ruling text, no line of the brief's walls or test rule, and no span the screen fails.

## BLOCKING

**None.**

## Advisory

- **A1. The door count is true of the hand's record, and a plain reader may take it for every door on the unit.** The message says "6 door reports carried, of the 27 door reports on this unit", and the banner says the same with "read it". Over the record the brief names as the texts' source, the hand's 54 saved files plus the signing door, 6 + 21 = 27 is exact.
  - The engine counts carried plus manifest-held door reports (`texts.door_count`, `tools/landing/texts.py:157-167`).
  - Two further door reports on this unit exist in the campaign's working folder, never saved to the record: disclosure doors 6556 (the push of `ee8940cd3`) and 6569 (the push of `c03dbb02a`). Both end SAFE and are of the kind the count includes when saved (6533 and 6544). Root kept them out of the saved set on purpose (DECISIONS, the round-15 entry), and records the same residue for each round's own doors.
  - The same holds for "the unit's other 53 reports": investigator 6459's report on the engine's own ceremony is in the working folder only.
  - No refusal is hidden: both doors are SAFE, and CI's REFUSED review is told in the register. I do not take this as blocking, because the texts' counts are exact over the record they describe. A follow-up could have the generator say "saved", which would end the question for every unit.
- **A2. "The windows' load hold rested on ruling 284" names a catalogue class, not a check any window ran.** The windows' catalogue (held, so not quoted here) places the load hold among the classes that no window checked, and ties it to ruling 284's pacing. The sentence is supported by that row and by ruling 284's line, and root's cure decision rests on the same reading. Still, the history differs: an earlier engine had a load hold, which maker 6439 removed in round 4, and the reason the register gave for that until round 14 was struck with its citation. The landed texts now give only ruling 284's silence on load, by root's choice to strike rather than land.
- **A3. Three code comments cite "root's rule of 2026-10-26" (`tools/landing/checks.py:275`, `tools/landing/manifest.py:120`, `tools/landing/texts.py:253`).** It is the hand's working rule under ruling 241, held in the campaign's decisions record and not on main. It is not a ruling, and ruling 241 is on main and in the list, so the message's universal holds. A follow-up could cite ruling 241 alone.
- **A4. Ruling 288 could be classed L.** `gate.hold` refuses while another gate's oracle runs, and its refusal string says ruling 288 names that quiet-host rule (`tools/landing/gate.py:45-47`). I class it O, as maker 6566 does: the rule is the hand's, and 288 names it. Either way, 288 heads `RULINGS_2026-10-14.md:35` on main, so no universal fails.
- **A5. The brief's DRY-STAMP fill-in has 65 hex characters.** The measured sha256 is `1c6841e0eb9b6fbcb266b345216930ea4520a9a55e8be7cfd788ae38de5412d7`, which is the brief's string without its leading `5`. Nothing that lands carries it.
- **A6. A manifest comment's figure is not re-derivable now.** The `split_bytes` comment says the largest saved maker report is 56,966 bytes. The largest in the record today is `M-LANDING-ENGINE-engine-r6-6481-report.md` at 56,949 bytes. The line predates round 15 and is a comment.
- **A7. Re-measured, routed earlier, not re-raised (no new measurement).**
  - `INV-ENGINE-REVERSAL-5165.md` screens NEW 0 against its NEW reason (6534's A3, 6546's A3).
  - Main's guard returns `email` for held `DOOR-ENGINE-code-5146.md`, `-precheck-r4-6450.md`, `-precheck-r5-6476.md` and `-precheck-r10-6524.md`, which their reasons do not name (6557's A2).
  - My narrow path search finds no path in several reports held for "a private working path" (6546's A2; the hand's own pattern was not re-run).
  - The title and basis wording (6534's A5).

## Could not verify

- I ran no test: not the module, not CI's Linux 3.12. Behaviour at the tip equals `ee8940cd3` by (ii); root's and the maker's runs are their claims.
- Register entries 32 to 36 by landing order, the anchors 112 and 64, and the landing number 37: I re-derived only #327 (in main's register), the last migration 0132 and #339. The rest is the engine's own measurement at the dry, as the CI door found it.
- The signing placeholders (`__SIGNING_NAME__`, agent, round, heading, bytes, digest) fill at `run`. The texts' "4 ending SAFE" and the README's SAFE cell depend on this report's last line, which the run re-reads.
- The code PR's diff size (the dry console's 471,233 bytes) appears in no text; I did not re-measure it. The run re-measures it with this report in place.
- Whether the founder is weighing the three held reports, as 6405's reason says: no record I could read states his act.

SAFE
