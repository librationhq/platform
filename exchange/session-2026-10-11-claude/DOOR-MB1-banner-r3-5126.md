*Saved verbatim by the orchestrating hand from door 5126's round-3 SubagentHandback message (the banner door on MB-1's landing package after MB-1 LAND round 7: REFUSED on one cell — the doors README's table names the run-time report's author 'a fresh banner door' while the README's line 5 and the banner say it is door 5126's; everything else this round changed is true; four advisories; the door discloses its round-2 miss of the same cell; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:19 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: the cell cured in MB-1 LAND round 8 with A1 (the round-2 basename in the collision list) and A2 (the banner names round 2's left advisories); then this door's round 4.*

# DOOR 5126, round 3: the banner door on MB-1's landing package after maker 5092's MB-1 LAND round 7 (`<S>/mb1-land/round9/`)

**Who and when.** Worker 5126, Opus 5.5 (`claude-opus-5-5`), report-only. I built none of MB-1 and none of its package, and I wrote no round of its cure. Clock (`TZ=Asia/Kolkata date`): opened Wed Oct 14 04:11:40 IST 2026, closed 04:15:40 IST.

**What rounds 1 and 2 read, and what each decided.**
- **Round 1** (`exchange/session-2026-10-11-claude/DOOR-MB1-banner-5126.md`, sha256 `94c8b05d064a0c2f374aa5c3644a553b3a03a2b292006877977f771df801ea7a`, ends REFUSED; now a fixed carried row).
  - **What it read:** the package as MB-1 LAND round 5 left it (SUMS `985f5caee8aa675b…`; window `9dbcbfef…`, message `e7aecd62…`, banner `070bace0…`, entry `43c3e239…`), the carry, the window and resolver whole, and the stand-in's merge.
  - **What it refused**, under its own headings, at `:183` and `:185`:
    - "**B1. The log entry commits a sentence about the message that the message does not make true.**"
    - "**B2. Two texts say the banner door reads, before the window, the merge on this landing's base, which cannot exist before the window.**"
  - It also gave ten advisories.
- **Round 2** (`exchange/session-2026-10-11-claude/DOOR-MB1-banner-r2-5126.md`, sha16 `8290b8459a06ff59`, ends SAFE; not carried, not on main).
  - **What it read:** MB-1 LAND round 6 (SUMS `fac1c5c85493d8c6…`; window `8cbe0646…`, message `7145e925…`, banner `b4b6e433…`, entry `50da2569…`, doors README `22a82dfe…`).
  - **What it signed:** both refusals cured and true, with no blocking finding. It ran `test_capability_ledger` green on that round's merged index.
  - It gave five advisories; this round's cut took A1 and A3.

**What I touched this round.** Nothing in H (porcelain 0 lines), nothing in W, nothing in the package or the stand-in (I only read them). I ran no fetch, pull or push and made no `gh` write. Reads only: `git ls-remote origin refs/heads/main` (`89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`) and `gh pr list --state open` (0). No module ran, and no walled path was read or written. Containers named 5126: 0. My writes went only under `<S>/5126/r3/`.

**Verdict: REFUSED, on one blocking finding.** The doors README's table names the report the window carries at run time as "a fresh banner door". The same README's line 5 and the banner say that report is door 5126's, and door 5126's round 1 sits in the row above. Everything else this round changed is true against the bytes, including the round-1 refusal named by its headings in the message, the banner and the entry; the carry of 12; the counts; A3; the re-pins; the fills; the dry run and the 15 controls.

## The charge, item by item

### (4) The bytes: 22 SUMS entries, four re-pins, the fills
- `shasum -a 256 SUMS-mb1.txt` gives `c6bb8aac6f433c08…`. I recomputed every entry (sha256, `wc -l`, `wc -c`), and all 22 match:
  - window `abda52f6624da2b9` (342 lines), message `1280632cb90c39da` (35), banner `643595ede688737f` (1), entry `db5ad9e1625c8bbc` (6);
  - doors README `cdd3f8a26b83ca91` (30), makers README `4c66908cd4581de3` (23, unchanged), table `afdd5e321de0027c` (43);
  - resolver `8c58b927…`, ledger `4029e04e…` and the three copies unchanged.
- **The `*.r6.*` files are the bytes round 2 signed:** `8cbe0646468ceaf6`, `7145e92518694090`, `b4b6e433d82ce029`, `50da256912d5349f`, `22a82dfef6503379`, `4c66908cd4581de3`, `e013ee96855a146d` and SUMS `fac1c5c85493d8c6`.
- **The window diff.** My own `diff free-tree-window-mb1.r6.sh free-tree-window-mb1.sh` gives:
  - `7c7`: "nine records" → "ten records";
  - `40,43c40,43`: the four pins, each equal to its SUMS line; the makers README's pin is unmoved;
  - `58a59`: the new `CARRY_FIXED` row `94c8b05d…f801ea7a H $X/DOOR-MB1-banner-5126.md $ED REFUSED`;
  - `78c79`: the collision list gains `DOOR-MB1-banner-5126.md`;
  - `247c248`: `!= 12` and "not 12 (ten records and two READMEs)";
  - `250c251`: "the 12 carried";
  - `252c253`: `(33, 10, 43)`;
  - `286c287`: "12 carried (33 added, 10 modified)";
  - `335c336`: "the 43 staged".
  - `bash -n` exits 0, and nothing else moved.
- **The fills.** I filled the message with `__BASE_SHA__`=`bea2abefc` (a stand-in) and `__BANNER_DOOR__`=`evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r3-5126.md`, then replayed the window's message check. Each fill occurs once, and the copy maps back to `PIN_MSG`: True. No placeholder is left.

### (1) A1: round 1 named, its headings verbatim, round 2 named SAFE
- **The headings.** `grep -n '^\*\*B[12]\.' DOOR-MB1-banner-5126.md` gives `:183` and `:185`, read with `sed -n`. Each text quotes both headings' words exactly, without the bold:
  - message line 19's list item: "blocking B1 “B1. The log entry commits …” and B2 “B2. Two texts say …”; REFUSED";
  - the banner's last sentence;
  - the entry's line 6.
- **Round 2 named.** Message line 19 says "Its round 2 (exchange/session-2026-10-11-claude/DOOR-MB1-banner-r2-5126.md, a file not on main) read the cure and signed it SAFE". That file ends SAFE, is in H at `680bf6f9b` and is not on main: true. The banner says "read the cure in its round two" and the entry says "read the cure in its round 2": true.
- **The banner's fill sentence** stays last: "Its report on the bytes that land is `__BANNER_DOOR__`."
- **The lesser-findings paragraph (message line 23), against my own Advisory sections and the hand's decision lines** (line 1 of each saved report):
  - Round 1's A1–A5 and A8 "applied in this package": true. Round 2 verified each.
  - Round 1's A6 is described as "door 5113's carried report cites two maker reports this landing does not carry and quotes rule 36's text, which is canon on main". That is my A6 in substance (mine said "already on main"). The disposition, "the hand reads as outside ruling 241's withholding", is the hand's decision line word for word in substance, and it answers the question my A6 put to the hand. The uncarried-citations half stands as I noted it; see A3.
  - Round 1's A7 "(two relayed maker figures, in no landing text) is noted": my words, and the hand's "A7 noted".
  - Round 1's A9 "(the appeals' register case) is handled by the appeals' round 15": the hand's line, and my A9 named that round.
  - Round 1's A10 is "noted, since every landing clone carries them by construction and none is opened or landed": the hand's reason, as its decision line gives it. A full clone does check out every tracked file.
  - Round 2's A1 and A3 "applied": true.
  - Round 2's A2 "left as named, for consistency with the other units' signed texts": the hand's decision. The appeals' message and banner each carry "put to the founder" with item 9, so the reason has a referent; EM-1's, AC-10's and STAGING-1's texts carry no item 9.
  - Round 2's A4 "restates round 1's A6, A7, A9 and A10": true; my A4 said exactly that.
  - Round 2's A5 "(the landing order) is noted, since STAGING-1's banner must sit directly under the Now anchor": that is the guard my A5 named.
  - **No disposition misstates what I wrote.**

### (2) The carry
- **The new row is at its pin.** `shasum -a 256` of H's `DOOR-MB1-banner-5126.md` gives `94c8b05d064a0c2f374aa5c3644a553b3a03a2b292006877977f771df801ea7a`, equal to the window's row; its last line is REFUSED. It is tracked and clean in H (added in `71309104c`). The guard gives raw `[]`, net `[]`, trailer count 0, 0 at-signs and 0 account-name strings.
- **The collision list** refuses that basename as `BANNER_DOOR`.
- **The counts, by `grep`:**
  - the window: "ten records" (lines 7 and 248), `!= 12` (248), "the 12 carried" (251), `(33, 10, 43)` (253), "12 carried (33 added, 10 modified)" (287), "the 43 staged" (336);
  - the message: "twelve files", "43 paths are staged, 33 added and 10 modified" (line 7), "ten records and two READMEs", "Seven are byte-equal" (line 11);
  - the banner: "ten records, seven byte for byte and three as labelled copies";
  - the entry: "three of the ten";
  - the doors README: "Six files are byte-equal" (line 6) and "Three refusals are carried as history" (line 25).
  - No stale 11, 42, 32, 44, "nine" or "six" remains in any of them. Each count matches the carry: 5 fixed H records, round 1 and the run-time report make 7 byte-equal; 3 copies make 10 records; 2 READMEs make 12; 30 + 1 + 12 = 43, 33 A / 10 M; residue 45.
- **The doors README's new row,** "`DOOR-MB1-banner-5126.md` | banner door 5126, round 1 | this package as its round 5 left it | REFUSED | `94c8b05d064a0c2f`": true.
- **"Three refusals are carried as history"** (5088 round 1, 5113, 5126 round 1): true.
- **The table's last row is not true; see B1.**

### (3) A3
The banner now reads "refused round 1 under its B1 heading "Ruling 123 / …" and its B2 "Ruling 64(b) / …"". Both labels are true, and both spans are verbatim from door 5088's round-1 `:151` and `:153`.

### (4, continued) The dry run, the controls, the wrap
- **The dry run.** `dry-run-stand-r7.txt` matches round 6's `dry-run-stand-r6.txt` (sixteen-hex digests masked) except in these lines:
  - the added line "carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5126.md  94c8b05d064a0c2f  pii []  ends REFUSED", for 12 `carried:` lines in all;
  - "staged: 43 paths = 30 branch-side + the ledger + 12 carried (33 added, 10 modified)";
  - the banner at "83 lines + 1 blank, longest 78";
  - "fix_plan: +84 -0" and "residue: 45 lines (the 43 staged + fix_plan + log)".
  - The log entry's inserted bytes are `db5ad9e1625c8bbc`, equal to `PIN_LOGENTRY`. Every line is a print statement of the window or the resolver.
- **The 15 controls.** Controls 1–14 in `controls-run-r7.txt` are character for character round 6's strings (probe shas masked), each exit 1. Control 15 reads "REFUSE: the carried files are 13, not 12 (ten records and two READMEs): […]", which is window line 248's refusal, on a copy of the window with exactly one added `CARRY_FIXED` row ("control 15 window: 1 added row"), exit 1. The stand-in's porcelain was 0 after.
- **The wrap** (the window's `textwrap.fill(width=78, "> ")`):
  - every basename from 5 to 42 characters gives 82 or 83 lines, none over 78, and none opening with a digit, a list marker, a heading, a quote mark, a fence, a table bar or a setext rule;
  - my fill gives 83 lines, longest 78, no at-sign, the fill once.
  - The banner's head and its one placeholder pass the window's asserts.

### (5) What did not change
- **The unchanged sentences.** The changed lines are exactly:
  - message 7 and 11, and the new lines 19, 22 (blank) and 23;
  - the banner's A3 label, the carry sentence's counts and "two reports", and THE BANNER DOOR sentence;
  - entry 6;
  - doors README 5, 6, 17 (new), 25.
  - Every other line is byte-identical to round 6's, and my round-2 reading of it stands. One exception is that reading's miss, B1 below.
- **The 12 cites.** Main is still `89416c7b7`, and the window's `CITES` list is unchanged, so they open as round 1 measured.
- **Ruling 241.** The new quoted spans are a door's words (my two headings) and the texts' own phrase "put to the founder". None is his.
- **The guard over the changed texts and the new row:**
  - the message filled `['email'] [] 1`, the trailer only;
  - the banner, the entry, the doors README and `DOOR-MB1-banner-5126.md` `[] [] 0`;
  - 0 at-signs in all four.
- **Line openings.** No line of the message, entry or doors README opens with a digit. The entry is six lines and opens `\n## `.
- **`check_landing.py`** (main's) `--message` on the filled copy exits 0 with 0 bytes on stderr.
- **`git interpret-trailers --parse`** gives `Landing-Basis`, `Claude-Session` and `Co-Authored-By`; the last blank line is 32 of 35.
- **No ledger run is owed.** Round 7's merged tree differs from round 6's only in texts, the doors README and one added carried record. That record is the file my round-2 run already carried as its banner-door stand-in, at the same path, and the run was green. The ledger names none of these files, and the real window runs the test and refuses a red.
- **The order.** 0 PRs are open; the window's other guards are unchanged.

## BLOCKING
**B1. The doors README's table names the run-time report's author as "a fresh banner door", while the same README and the banner say it is door 5126's.** Line 18 of `README-doors-mb1.md` (`cdd3f8a26b83ca91`) reads "| the banner door's report, named in the banner | a fresh banner door | this package | SAFE | measured by the window when it copies it |". Line 5 of the same file reads "two reports of this package's banner door, door 5126: its round-1 refusal and the report the window copies at run time". The row directly above line 18 (line 17) is "banner door 5126, round 1 … REFUSED". The banner's last sentence makes the run-time report door 5126's ("Door 5126 refused … Its report on the bytes that land is `__BANNER_DOOR__`"). The report the window will copy is this door's round 3 or a later round, not a fresh door's. In this campaign "fresh" names a newly dispatched door, as the hand's own records use it; §4.8b sends a cure back to the same door because it holds the context. Read as a table, the carried record shows a refusal by door 5126 and a signature by a different, fresh door. That is an attribution of review the README's own line 5 contradicts, the class door 5123 refused on and the class my round-1 B2 refused on. The row has stood since round 5, when it was true of a first, fresh report. It was already loose at round 6, and my round-2 reading missed it; I disclose that here. A cure, the hand's to word: line 18's door cell "banner door 5126, round 3" (or a round-free "banner door 5126, the round the banner names"), and optionally its judged cell "this package as its round 7 left it". That re-pins `PIN_README_DOORS` and nothing else. If the cut changes only that cell, a short re-read of the README, its pin and one dry run closes it.

## Advisory
- **A1. The window takes `BANNER_DOOR` unpinned.** My round-2 report (`DOOR-MB1-banner-r2-5126.md`, ends SAFE, guard-clean) is not in the collision list.
  - Given as the input by mistake, it would pass every check: the message names it only by its `exchange/` path, so the `evidence/` fill still occurs once. The banner's "Its report on the bytes that land" would then be false, because round 2 read round 6's bytes.
  - Adding that basename to the refusal list, or pinning the run-time report's sha once it is saved (as AC-10's sixth cut pinned its inputs), would close it.
- **A2. The banner names only round 1's four left advisories.** It sends the reasons to the message, but round 2's A2 (left), A4 and A5 appear only in the message. §4.8b asks the banner to say which lesser findings were not applied; this meets it for round 1 and not for round 2. The message carries all seven dispositions.
- **A3. Round 1's A6 had two halves.** The disposition answers the ruling-241 half, which was the question it put to the hand. The other half, that door 5113's carried report cites two maker reports a reader cannot retrieve, stands as noted and is not disposed. That is not a misstatement.
- **A4. Carried forward unchanged:** round 2's A2 (the texts' "put to the founder" against the source's "Added to his next batch"; left by the hand for consistency with the appeals' signed texts) and A5 (R-1's #330 closed unmerged; the guard on STAGING-1's banner binds the order).

## Could not verify
- **The real base of MB-1's turn** (after AC-10 and STAGING-1). The merge's shape and the order guards on it remain reasoning from the stand-in, as in rounds 1 and 2.
- **`archmap --check`, the module runs and `check_source`.** None was re-run this round (none is in this brief); rounds 1 and 2 and the maker's captures stand. No ledger run was made, for the reason in (5).
- **This report as saved.** I checked my text before hand-back: person-data `[]` raw and net, no at-sign, no account name, no home path, last line alone. Its saved bytes are the hand's to read. A report ending REFUSED is refused by the window as `BANNER_DOOR`, by design.
- **The founder's word beyond the dated rulings on main; the gate, CI, the records door and the real run.**

## Disclosures
- My round-2 reading missed the "a fresh banner door" cell (B1). It was loose then as now: round 2 would have been the run-time report.
- I spawned no agent and touched no container.

REFUSED
