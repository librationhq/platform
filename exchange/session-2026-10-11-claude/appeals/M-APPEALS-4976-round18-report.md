*Saved verbatim by the orchestrating hand from maker 4976's round-18 SubagentHandback message (records door 5137's refusal of #338 cured: the texts, one code commit dcfb9c51b on claude/appeals-recut-4976, the package re-pinned; the harness refuses sub-agent report writes); extracted by scratchpad/handback2.py (the hand's re-written extractor, the original having been found missing) at 00:26 IST, 2026-10-16. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 4976 — appeals round 18 (records door 5137's refusal of #338: B1, B2, A1, A3–A6)

Abbreviations: `<S>` = the session scratchpad, `<L>` = `<S>/4976/land`, `<W>` = the appeals worktree (`claude/appeals-recut-4976`), `<H>` = the hand's checkout (I only read it). Clocks are IST, read with `date`. I wrote nothing in `<H>`, `clone5` or any `land-capture-*.txt`. No PR was opened, nothing went to main, and nothing was fetched into `<H>`.

## STATE
- **Base:** the tip `c51a506d1f5706796eff6d10c181aad4f39e77d8`, porcelain 0, with 0 containers at the start.
- **Built:** one code commit, **`dcfb9c51b059cd984e7fe0838802819901866b54`**. It was pushed as a fast-forward: `c51a506d1..dcfb9c51b  claude/appeals-recut-4976 -> claude/appeals-recut-4976`, and `ls-remote` reads back `dcfb9c51b059cd984e7fe0838802819901866b54`.
- **At close:** `<W>` porcelain 0; containers named 4976: 0. The round-17c files are kept as `<L>/*.r17c.*`: the window, message, banner, entry, both READMEs, SUMS, `carry-fixed`, `control_resolver`, `wrapcheck` and `carry_4976`.

## Decisions the hand should check first
1. **The banner door's fourth read is now a fixed carried row, so 42 fixed rows become 43.** The brief says "the fourth read, carried", and its next banner round is the one that signs (A5). The texts quote round 3's runs from `DOOR-APPEALS-banner-r4-5123.md`, so that file must ride on its own.
   - New counts: `N_CARRIED` 45 → 46, with 31 under the doors directory; staged paths 72 → 73; a real commit would be 75 files.
   - The window now refuses round 4 as `BANNER_DOOR` (control c11c below). The signer must be a later report.
   - The doors README says that round 4's first line (the hand's) still calls it the `BANNER_DOOR` report, which it was until this round.
2. **The B2 scope is not "saved before the first gate".** Round 2's own first line says it was saved "at 03:36 IST, 2026-10-14", which is before the first gate of 2026-10-15. That phrase would therefore cover 29 files, not 28. I scoped by content instead: "the 27 door reports on the branch's rounds 1 to 13 that the hand saved there", plus the banner door's refused first read and its fourth read. Rounds 2 and 3 are named as SAFE, saved, and not carried.
3. **A3 re-binds journey 1, so ruling 123 now requires two doors on `8af2dbf8…` before landing:** an ordinary door's signature and a second door's written NO. The register's round-18 note names both as owed.
   - The texts say "the register's round-18 note names the two doors ruling 123 requires". They do not name who signed, because nobody has yet.
   - Once those doors sign, a text round is needed to name them. Under rule 38 their reports must also be carried if the texts state their verdicts.
4. **The window now reads the entry number from main, so the ruling-286 sentence ("carries the number its window reads … at the real run, 36") is true by mechanism.** The new 12-line read counts main's numbered entry headings after `## 31 · `, counting a lettered series once, and adds 32.
   - It reads 36 on SB2 and on real main `fafca3cf0`.
   - Control: one extra `## 32 (provisional)` heading reads 37, which the window refuses. A register without entry 31 is refused with "REFUSE: the register does not hold entry 31 once".
   - It carries a `ponytail:` comment: a heading count, which the engine's numbering replaces.
5. **SB2 now refuses by design, so the clean dry run is on a new stand-in, SB3.** The message cites rulings 286 and 287 (`RULINGS_2026-10-14.md:31`, `:33`), so the window's rule-36 list grew from 22 to 24. SB2 lacks that file, and its dry run refuses there.
   - SB3 is `b0eb6056e`: SB2 plus main `fafca3cf0`'s copy of the file (sha256 `15b93064f4453e35`). It has a local bare remote `<L>/sb3-remote.git`, its author is a fictional example.edu probe identity, and it was never pushed.
   - The rule-36 loop now refuses cleanly on a missing file. Before, it raised a traceback.
6. **One clause in the A5 sentence is a forward claim.** "…which the banner door's report that signs this landing, named above, read" is true only once the next banner read checks the sixteen substituted copies. Please brief that door to do so.

## The code commit (A3)
Before writing it I listed the ways it could fail:
- a quote left behind;
- the label altered;
- the map going stale;
- the contract digest not re-bound;
- the one-reader law triggered;
- person-data in the new lines.

**`git show --stat dcfb9c51b`:** "7 files changed, 33 insertions(+), 12 deletions(-)". Each changed file at the new tip:

| sha16 | lines | file |
|---|---|---|
| `54c9a849215b675a` | 1654 | ARCHITECTURE_MAP.md |
| `6db074bbdd13619e` | 1757 | exchange/CHECKER_CHANGES.md (+16, the round-18 note) |
| `0e3b63a41f27233c` | 1899 | packages/spine/api/app.py |
| `92d80233c26c1bf6` | 417 | packages/spine/api/receipt_door.py |
| `6c35096f4fe34fd8` | 1673 | packages/spine/tests/test_appeals.py |
| `8af2dbf8a955eff0` | 1207 | packages/spine/tests/test_journey_1_member_reports.py |
| `12a43b7132302978` | 27 | tools/stranger_sources.json |

The diff, without the 16 register lines:
```
app.py:618   -    """HER LINK MAY FILE ONE — the founder's ruling 261 of 2026-10-13, as
             -    selected: "the receipt proves the contest; her link may file one". Her
             +    """HER LINK MAY FILE ONE — the founder's ruling 261 of 2026-10-13
             +    (exchange/RULINGS_2026-10-13.md:11, "Yes to both"): the receipt proves
             +    the contest, and her link may file one. Her
receipt_door.py:40  -**HER LINK MAY FILE ONE** (the founder's ruling 261 of 2026-10-13, as
                    -selected: "the receipt proves the contest; her link may file one"). Her
                    +**HER LINK MAY FILE ONE** (the founder's ruling 261 of 2026-10-13,
                    +exchange/RULINGS_2026-10-13.md:11, "Yes to both"): the receipt proves the
                    +contest, and her link may file one. Her
test_appeals.py:456 -        """The founder's ruling 261 (2026-10-13), as selected: "the receipt
                    -        proves the contest; her link may file one". Her report's receipt
                    +        """The founder's ruling 261 (2026-10-13,
                    +        exchange/RULINGS_2026-10-13.md:11, "Yes to both"): the receipt
                    +        proves the contest, and her link may file one. Her report's receipt
journey1:243 -    #: 2026-10-13 (the appeals' round 7; the founder's ruling 261, "the
             -    #: receipt proves the contest; her link may file one"; re-bound under
             +    #: 2026-10-13 (the appeals' round 7; the founder's ruling 261,
             +    #: exchange/RULINGS_2026-10-13.md:11, "Yes to both": the receipt proves
             +    #: the contest, and her link may file one; re-bound under
journey1:349 -    # 2026-10-13 (the appeals' round 7; ruling 261, "her link may file
             -    # one"): her report's page carries the contest form right after D12,
             +    # 2026-10-13 (the appeals' round 7; ruling 261,
             +    # exchange/RULINGS_2026-10-13.md:11, "Yes to both": her link may file
             +    # one): her report's page carries the contest form right after D12,
map:51       - …the founder's ruling 261 of 2026-10-13, as   →   + …the founder's ruling 261 of 2026-10-13
contract:17  journey 1  754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d → 8af2dbf8a955eff0e6183926aad4319d85435b482d261e38715ca9397924364f
```
The register note is "### 33 · round-18 note — ruling 261 cited by its line, and journey 1 re-bound — 2026-10-15". It holds the cure, the digest move (71,173 bytes, +6 −4), the refusal recorded first, the doors owed and the revert.

**Checks run for the commit:**
- **The refusal first (23:53:59):** "packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py".
- **After the re-binding (23:54:05):** "source contract OK".
- **archmap:** before regenerating, exit 1 ("ARCHITECTURE_MAP.md differs from regeneration at line 51"); after, "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0.
- **Person-data guard** over the 33 added lines: joined `[]`, per line `[]`.
- **The one-reader law:** `t.body` / `SELECT body` occur 0 times in the diff.

**Test runs on probe18.** Probe18 is SB2 (`2cf4f9ee7`) merged with `dcfb9c51b` by the window's rule; it gave tree `ac23c2b96f05`, 27 staged files, archmap byte-equal and check_source OK.
- **test_appeals:**
  - Load before (23:56): 6.47. No oracle in `ps`; 0 captures changed in the last 3 minutes.
  - Ran 23:57:47–23:58:25: "Ran 42 tests in 36.903s" / "OK", exit 0.
- **journey 1:**
  - Load before (23:58): 5.04, with the same two conditions.
  - Ran 23:59:28–23:59:53: "Ran 1 test in 24.051s" / "OK", exit 0.
- No other module was run.

## Every changed sentence, before → after (ground)
The verbatim pairs are in `<S>/4976/r18/{msg,entry,banner,rdoors}_pairs.py` and `rmakers_edit.py`. Each was asserted to occur exactly once. `diff <L>/X.r17c.* <L>/X` reproduces every change.

**Message** (`diff`: 5c5 7c7 21c21 24c24 39,40c39,40 52c52 54c54 57c57 59c59 62c62 69c69):
- **:5, re-pinned to the new tip (A3).**
  - "at c51a506d1f57… is 106 commits … the appeals' own 83 by maker 4976 (db89321a7..c51a506d1) … adds two commits" → "at dcfb9c51b059… is 107 commits … own 84 … (db89321a7..dcfb9c51b) … adds three commits".
  - "as the signing banner door's report, carried, quotes it … which that report turns red … on its own merge" → "as banner door 5123's fourth read (DOOR-APPEALS-banner-r4-5123.md), carried, quotes it … which that report records its third read turning red … on that door's own merge". Ground: round 4's `:68–69` and `:73` say round 3's strings are recorded there.
  - "The signing banner door read and ran the cure, and its report is carried; no other door read c51a506d1. The branch is on origin at c51a506d1." → "banner door 5123 read and ran it in its third read, which its fourth read, carried, records. dcfb9c51b is round 18's attribution cure: … [the cure, the re-binding with the refusal first (+16), the map line; +33 −12 over seven files]. The branch is on origin at dcfb9c51b." I dropped "no other door read c51a506d1": records door 5137 has since read the landing commit, whose blobs equal it.
  - "+9,949 −221 … git diff 051965c62 c51a506d1 is +88 −1: … notes (77 and 8 lines) and the cure (+3 −1)" → "+9,970 −221 … git diff 051965c62 dcfb9c51b is +121 −13: the register's round-12, round-13 and round-18 notes (77, 8 and 16 lines), the round-16 cure (+3 −1) and round 18's other six files (+17 −12)".
  - "+4,344 −102 … app.py (+247 −5); receipt_door.py (+122 −12) … test_appeals.py (added, +1672); journey 1 (+231 −21) … CHECKER_CHANGES.md (+813)" → "+4,365 −102 … (+248 −5); (+123 −12) … (+1673); (+233 −21) … (+829)".
- **:7.**
  - The two "the signing banner door's report, carried" become "banner door 5123's fourth read, carried". Ground: round 4's `:98` and `:99` measure "8 conflicted" and "0 bytes after them" on real main.
  - "(813 lines:" → "(829 lines:".
  - "HEAD c51a506d1" → "HEAD dcfb9c51b".
- **:21 (A1a).** "the number is the hand's reading by landing order, put to the founder as batch item 9 at …:1729, a line main's copy … predates)" → "…, which it put to the founder as batch item 9 at …:1729, a line main's copy of that file predates; his ruling 286 (exchange/RULINGS_2026-10-14.md:31) answered item 9 for the engine's landings, the number assigned from main's register at the real run and never typed, and this landing, cut before the engine, carries the number its window reads from main's register at the real run, 36, under the hand's transition rule for the four packages doored before the engine, at the same file's :1933, which main's copy also predates)". Ground: `RULINGS_2026-10-14.md:31` on `fafca3cf0`, and `STATE:1933`.
- **:24.** Added "; round 18 re-binds journey 1 at 8af2dbf8a955… for its two comments, the refusal recorded first, and its note names the two doors ruling 123 requires on those bytes".
- **:39.** "read every round that moved the stranger-source contract (…)" → "read every round up to 13 that moved … (…); round 18 moves it again, and the register's round-18 note names the two doors ruling 123 requires on journey 1's new bytes". Without this, the universal would be false after round 18.
- **:40 (B1).** "REFUSED on four blocking findings, its B1" → "REFUSED, its B1". Ground: door 5011's report has no such words; its last line is `REFUSED`.
- **:52 (B2).** "every door report on this unit that the hand saved there, 28 files, the eight … (banner door 5123's first read among them) … README.md (30 files);" → "the 27 door reports on the branch's rounds 1 to 13 that the hand saved there, the banner door's refused first read (DOOR-APPEALS-banner-5123.md) and its fourth read (DOOR-APPEALS-banner-r4-5123.md), which records its third read's runs, 29 files with the eight that end REFUSED and the two restorations among them, then the banner door's report named above, and README.md (31 files); the banner door's second and third reads (DOOR-APPEALS-banner-r2-5123.md, DOOR-APPEALS-banner-r3-5123.md), SAFE on maker 4976's round-15 and round-16 texts, are saved there and are not carried;".
- **:54.**
  - "45 files: 43 reports" → "46 files: 44 reports"; "these 45 records" → "these 46 records".
  - **Added (A5):** "Two edits in these records are the hand's, each read by the banner door's next round: on 2026-10-15 it re-worded one cell of the doors README, in the signing banner door's row, which banner door 5123's fourth read diffed; and on 2026-10-15 it applied ruling 287's one substitution (exchange/RULINGS_2026-10-14.md:33) to the sixteen carried copies that held the account's home path, door 5013's and door 5051's reports and the fourteen maker reports, 21 occurrences, each file's first line ending with a sentence that says so, which the banner door's report that signs this landing, named above, read." Ground: round 4 `:60` diffed `45c45`. The last clause is forward (decision 6).
- **:57.** "merges the tip itself, c51a506d1" → "dcfb9c51b".
- **:59.** "A4 (the account-name class, which each README discloses, counted and never printed)" → "A4 (the account-name class, which each README now discloses as removed by ruling 287's substitution)".
- **:62 (A6).** "stands until MB-1 lands;" → "is answered by MB-1's landing: MB-1 is on main, and on main fafca3cf0 the window's real run read "conflicted: ARCHITECTURE_MAP.md tools/stranger_sources.json", the map and the contract alone, as banner door 5123's fourth read, carried, measures too;". Ground: `<L>/realrun-r17c-fafca3cf0.txt` (1 hit) and round 4 `:97`.
- **:69.**
  - "by the signing banner door, in its report carried here," → "by banner door 5123 in its third read, as its fourth read, carried here, records them,".
  - "maker 4976's round-16 runs are the same results on a stand-in of this base, and its report is not carried." → "…, its round-18 runs of test_appeals and journey 1 with dcfb9c51b on that stand-in are green, and neither report is carried."
- **:49 stays (A8).** "maker 4976's round 15 cured both" is supported by the carried round-4 report, `:20–22`: "**Round 2** ran 03:26–03:34 on 2026-10-14, on maker 4976's round-15 package. **The verdict:** SAFE. Both sentences were cured clause by clause".

**Entry** (`diff` 4c4 6c6; still 6 lines):
- `c51a506d1` → `dcfb9c51b`; 106/83 → 107/84; +4,344 → +4,365; "813 lines" → "829 lines".
- "the hand's numbering by landing order, put to the founder as batch item 9;" → the ruling-286 clause, as in message `:21`.
- "every round that moved" → "every round up to 13 that moved".
- "the branch's last commit, `c51a506d1`, cures …" → "`c51a506d1` cures … (…), and the branch's last commit, `dcfb9c51b`, cites ruling 261 by its line, quoting only his selected option's words, and re-binds journey 1 under ruling 123, its register note naming the two doors ruling 123 requires on those bytes."
- "every door report on this unit (28, …) and the banner door's signing report are carried …," → "the 27 door reports on the branch's rounds 1 to 13 (the refusals and the two restored first reads of round 3 among them), the banner door's refused first read, its fourth read, which records its third read's runs, and its signing report are carried under …, its second and third reads, SAFE on maker 4976's round-15 and round-16 texts, are saved under the session directory and not carried,".

**Banner** (one paragraph; wrap 78; now 92 lines + 1 blank, was 84 + 1):
- "which is put to the founder as batch item 9;" → "; his ruling 286 answered that item for the engine's landings, the number assigned from main's register at the real run and never typed, and this landing, cut before the engine, carries the number its window reads there, 36;".
- "+4,344 −102" → "+4,365 −102"; `c51a506d1` → `dcfb9c51b`.
- "every round that moved … to seven;" → "every round up to thirteen that moved … to seven, and round eighteen moves it again, its register note naming the two ruling-123 doors the journey's new bytes require;". The first wording put "> 123 requires" at a line start, which the wrap check refused; this rewording fixed it.
- The tip-history parenthesis gains ", and round eighteen's cure, which cites ruling 261 by its line and quotes only his selected option's words".
- **B2:** "Under rule 38 every door report on this unit, twenty-eight with the refusals, …, is carried … `__BANNER_DOOR__`;" → "Under rule 38 the twenty-seven door reports on the branch's rounds one to thirteen, with the refusals and the two restored first reads of round three, the banner door's refused first read and its fourth read, which records its third read's runs, are carried in that directory with the banner door's signing report, `__BANNER_DOOR__`, and its second and third reads, SAFE on the maker's round-fifteen and round-sixteen texts, are saved under the session directory and not carried;".

**Doors README** (`diff` 3c3 5c5 11,13c11,13 19c19 22c22 44a45 48c49 51,53c52,54 58a60,61 61c64 64c67 67c70 71c74 73c76):
- **:3 (A4 + B2):** "Written by maker 4976 on 2026-10-14, …; here that is every door report on this unit." → "Written by maker 4976 on 2026-10-14, …; re-pinned by maker 4976 in rounds 16 and 18, on 2026-10-15 and 2026-10-16; one cell, in the signing banner door's row, re-worded by the orchestrating hand on 2026-10-15. … thirty reports … Here that is the twenty-seven door reports on the branch's rounds 1 to 13 that the orchestrating hand saved at `exchange/session-2026-10-11-claude/appeals/`, the banner door's refused first read, its fourth read, which records its third read's runs, and its report that signed the package as it lands. Its second and third reads, SAFE on maker 4976's round-15 and round-16 texts, are saved there too and are not carried."
  - This is not the brief's "rounds 16 to 18 on 2026-10-15". `diff` of the kept copies shows rounds 17 and 17b never touched this file (r15→r17b: 5c5 64c64; r17b→r17c: 45c45). Round 18 ran after midnight, so its date is 2026-10-16. "Row 45" became "the signing banner door's row", because the inserted round-4 row moved it to line 46.
- **:5:** "The twenty-seven door reports on the appeals (ruling 252)" → "on the appeals' rounds 1 to 13 (ruling 252)", adding "its fourth read". "tip, `c51a506d1`" → "`dcfb9c51b`".
- **:11:** "every round that moved …" → "every round up to 13 that moved …", adding "Round 18 moves it again, and the register's round-18 note names the two doors ruling 123 requires on journey 1's new bytes."
- **:12–13:** "twenty-eight fixed files" → "twenty-nine". "Nothing in them is changed. …" → "Nothing in them is changed by the carry. … two carry the hand's one substitution under ruling 287, named below."
- **Table:** rows 5013 and 5051 move their sha16 (below), and the round-4 row is added: "| `DOOR-APPEALS-banner-r4-5123.md` | 5123, the banner door | 4 | the landing package at window `01a46c2963b73352` and the tip `c51a506d1` | the message, banner, entry and both READMEs, with its round 3's runs recorded | SAFE | `48ae8c36bceeac8e` |". The table equals `carry_4976.py doors` output: True.
- **Refusals (B1):**
  - "door 5011 on round 1, on four blocking findings;" → "door 5011 on round 1, REFUSED;".
  - "doors 5063 and 5064 on round 3, each on two blocking findings;" → "each "**Verdict: REFUSED, on two blocking findings.**"" (restored `:7` in both).
  - "doors 5063 and 5064 on round 7, each on one;" → "door 5063 on round 7, "**Verdict: REFUSED, on one blocking finding.**", and door 5064 on round 7, "**Verdict: REFUSED, on one blocking finding (B1); RULING 123: NO.**"" (a-r6 `:7`, b-r6 `:7`).
  - "door 5123 … on two blocking findings." → "…, "**8. Verdict:** two blocking findings, both sentences in the landing texts."" (banner-5123 `:217`).
- **New paragraph:** "**The banner door's fourth read is carried as a fixed row.** … Its first line, the hand's, calls it the report the window carries as `BANNER_DOOR`; so it was until round 18 made it a fixed row. The window's `BANNER_DOOR` is now a later read, the one in the table's last row."
- **:61:** heading "Door 5064 signed the re-bindings under ruling 123." → "…the re-bindings of rounds 5b to 7…". Added: "Round 18 moves journey 1 to `8af2dbf8…` after that signature; the register's round-18 note records the refusal first and names the two doors ruling 123 requires on those bytes."
- **:64:** "The tip, `c51a506d1`, adds after it the cure …" → "The branch adds after it `c51a506d1`, the cure … (…), and the tip, `dcfb9c51b`, round 18's cure: ruling 261 cited by its line with only his selected option's words quoted, and journey 1 re-bound under ruling 123."
- **:67:** "is … "a guarded prediction, not yet a measurement" until MB-1 lands." → "was … until MB-1 landed. MB-1 is on main, and on main `fafca3cf0` the window's merge conflicts in the map and the contract alone, as the banner door's fourth read measures." This is the same stale tense as message `:62`.
- **:71 (A1b), rewritten to the truth:** "…held this machine's account name once each, inside a path. The founder's ruling 287 (`exchange/RULINGS_2026-10-14.md:33`) answered batch item 11: redact it mechanically at carry. On 2026-10-15 the orchestrating hand applied that one substitution to both: the account's home path is replaced by `<HOME>`, and each file's first line now ends with a sentence that says so. It did the same to the fourteen maker reports carried beside these, so sixteen carried files and 21 occurrences in all. The pre-substitution bytes are kept in the hand's session scratchpad, not in this repository. Counted and never printed, the name occurs 0 times in the carried files. The person-data guard returned `[]` for both files before the substitution and after it."
- **:73:** "twenty-eight fixed door files" → "twenty-nine".

**Makers README** (`diff` 3c3 12c12 16,29c16,29 17 19 38c38 40c40):
- **:3:** adds "; re-pinned by maker 4976 in rounds 16 and 18, on 2026-10-15 and 2026-10-16". Not asked; it is the same inexactness as A4.
- **:12:** "Nothing in them is changed. …" → "…changed by the carry. … each now ends with the sentence that discloses the hand's one substitution under ruling 287 (below)."
- **Table:** 14 sha16 values move. Two cells were cured by the B1 sweep:
  - round 2: "the four blocking cures on doors 5011, 5012 and 5013" → "after round 1's doors: 5011, REFUSED; 5012, REFUSED; 5013, SAFE";
  - round 4: "…, refused: B1 and B2" → "after doors 5063's and 5064's first reads, of round 3, each "**Verdict: REFUSED, on two blocking findings.**"".
  - The table equals `carry_4976.py makers` output: True.
- **:38 (A5):** "rounds 14 to 16 … the cure at `c51a506d1`" → "rounds 14 to 18 … the cures at `c51a506d1` and `dcfb9c51b`".
- **:40 (A1b):** rewritten in parallel with the doors paragraph: nineteen occurrences across fourteen files; sixteen files and 21 occurrences with the two door reports; the guard's answer did not move.

## The B1 grep and the A1b verification
- **Counts or summaries beside a refusal, over the five texts** (pattern: blocking finding, findings, each on, on one/two/four, four, one sentence, two sentences, retold, refused on, REFUSED on): **0 in the hand's or maker's words.** Every remaining hit is one of:
  - a door's verbatim verdict line in quotation marks (message `:42`, `:44`; doors README `:52–54`; makers `:19`);
  - "the four packages doored before the engine" (message `:21`, entry `:4`), which is not about a refusal;
  - "record their blocking findings as "**None.**"" (a quotation);
  - banner door 5123's advisory label "A7 (four wordings)" at message `:59`. That is an advisory, not a refusal, and I left it.
- **Outside the five texts:** the branch's register heading "## 33 · … door 5011's four blocking findings cured" is append-only code, and I did not edit it.
- **The ruling-287 substitution, verified with nothing printed.**
  - Each of the 16 files in `<L>/r18-pre287/`: occurrences before 1,1,1,2,3,2,1,1,1,1,1,1,1,1,1,2 = 21; after 0 each; line counts unchanged.
  - Every changed line is classified: 21 replacements (18 `/Users/<NAME>` → `<HOME>`, 3 `-Users-<NAME>` → `<HOME>`) and 16 first-line appended disclosures. Nothing is unexplained, and all 16 first lines carry "ruling 287's one substitution, applied by the hand on 2026-10-15".
  - Over the 43 fixed files: the name 0 times, the disclosure on 16 first lines.
  - Over all appeals reports in `<A>`: the name remains only in maker rounds 14 (1) and 15 (2), which are not carried.
  - Guard before and after the substitution: `[]` for all 16, except the round-13 report, which reads `['email']` both before and after (the attribution address; net `[]`).
  - Over the 29 fixed door files: raw `[]` for all.
  - The five texts: the name 0 times; "@" only on message line 76. Guard: message raw `['email']` net `[]`; the other four `[]`.

## The sixteen CARRY_FIXED rows, before → after
Every last line is unchanged.
- `DOOR-APPEALS-c-ruling123.md`: `8758ff873b520767` → `2c088200ae0e3659` | SAFE
- `DOOR-APPEALS-c-r2-ruling123-5051.md`: `f076aec2877d8e12` → `db04e5d26f28acf2` | SAFE
- `M-APPEALS-report.md`: `2027a8acb86da337` → `9d3bbb3404a8aa4c` | 758fafd42c06f07db4e6181b4b9064e9a455e859
- `M-APPEALS-4976-round2-report.md`: `3727bed052d8bf83` → `83921bdcb56a8e2f` | 8a8d15817fa7097dc44b6273b21ddbf5d9c959b2
- `M-APPEALS-4976-round3-report.md`: `2b248decfeacc11e` → `601f07e46cfbee90` | d099d4a21dcdbfdd0aeeda8a5f2f16fd2dc42c14
- `M-APPEALS-4976-round4-report.md`: `336481b6aa9a572a` → `d14ae77854bf5ccf` | 127cf5edfa2507702eb727ee0ca843d04b5ed1bd
- `M-APPEALS-4976-round5a-report.md`: `71eebfafb9278eb8` → `f6fd720b107f7d37` | f18b868ee4e967118ba8455dd352a064e2c164a5
- `M-APPEALS-4976-round5b-report.md`: `683521504cd6f3f4` → `a61d71ef3c5f75b8` | 3a45ca946df4d8a251a0fc5c7f22ca3f5be668c1
- `M-APPEALS-4976-round6-report.md`: `ceb3a4379f61438e` → `c222e696e78c2564` | 39f4e7ac6ecae99ede298b459f1b709c9d3cd8f5
- `M-APPEALS-4976-round7-report.md`: `46546e46b132cc42` → `b0a98a91ab2eb37b` | 82fb510fad456d3328b6b7ebb9b5008cd68efd02
- `M-APPEALS-4976-round8-report.md`: `e17dde229d0596f1` → `f0da2e6b2ad9deac` | f96b803518c8f537255e6c7faa03723453ac3af2
- `M-APPEALS-4976-round9-report.md`: `c5ba4943c520324a` → `73bd90a4ae178326` | 3ccfd87c57c1a5c38475c85ae5f15911a440f864
- `M-APPEALS-4976-round10-report.md`: `0723eee1b82f34e1` → `055deec7d32c711a` | 1f069b85a080808301b4207b03e9107bf7c38cce
- `M-APPEALS-4976-round11-report.md`: `04272474a79008e4` → `0d8cdd638849c0eb` | 051965c628f62bc7ee2b21c47865b6577d8bf846
- `M-APPEALS-4976-round12-report.md`: `9e266ca96abcd47d` → `46bef13f62a3a3a7` | edc2b102a94e9041dbf7a6d5182f474402f7fb09
- `M-APPEALS-4976-round13-report.md`: `5af3231f58d8484e` → `c14a3fbe5f4322d4` | - **Origin backup:** remains `edc2b102a` (W's local remote-tracking ref).
- **Added:** `DOOR-APPEALS-banner-r4-5123.md` `48ae8c36bceeac8e` | SAFE.
- The other 26 rows are unchanged.
- Rows were regenerated with `python3 -I <L>/carry_4976.py carry` (now "# 29 doors, 14 makers").

## Re-pinned figures, before → after (command)
- **TIP:** `c51a506d1f57…` → `dcfb9c51b059…`.
- **Commit counts:**
  - `rev-list --count a2eed0dfb..` 106 → **107**, merges 0;
  - `db89321a7..` 83 → **84**;
  - "two commits" → "three" after `edc2b102a`.
- **Numstat sums** (`git diff --numstat --no-renames`):
  - `a2eed0dfb`: 48 files, A=26 M=22, +9,949 −221 → **+9,970 −221**;
  - `db89321a7`: 27 files, A=5 M=22, +4,344 −102 → **+4,365 −102**;
  - `051965c62..`: +88 −1 → **+121 −13**;
  - `c51a506d1..dcfb9c51b`: 7 files, +33 −12.
- **Per-file pairs over `db89321a7` that moved:** app.py +247 → +248; receipt_door.py +122 → +123; test_appeals.py +1672 → +1673; journey 1 +231 → +233; register +813 → +829. The map stays +28 −4 and the contract +2 −2.
- **Register addition** (dry run): 813 lines / 93,613 bytes → **829 lines / 95,437 bytes**.
- **Window figures:** staged 72 → **73**; carried 45 → **46** (31 + 15); fixed rows 42 → **43**; rule-36 cites 22 → **24**; banner 85 → **93** lines (92 + 1).
- **The "what the tip holds" sentences:** message `:5`, banner (tip parenthesis), entry `:6`, doors README `:64`, as quoted above.

## Pins and digests
New pin lines (`python3 -I <L>/pin_4976.py <L>`):
```
PIN_BANNER=eab346ae5a66b32e56ff21a3210c3558ac97b3198383abb65fa48e232188b566        (was 15cb454f77a15e5b)
PIN_LOGENTRY=1912112d16cc8e5fdf240a2861f72931a2e9aa6436d19b0b2a61f2e27423de6b      (was 3371a0e1501595dd)
PIN_MSG=4eb361879f3c3606265da60dbe6e8139e6ea4e10566003540877b3f2155e7938           (was d483177778fa5b40)
PIN_README_DOORS=c94c5651b20b693a80d33f89b2a96ab1ba83399d9aca9f525f72422d42c3b293  (was e92f2ecdd450ce76)
PIN_README_MAKERS=3523995f06a0a2a6242eb94962a4a143b82245b630758c9abb8c16b9fc42400c (was bba34d2207eeb462)
PIN_RESOLVER=d843ed4f1028971e… (unchanged)   N_CARRIED=46
```

Files, sha16 and lines:

| sha16 | lines | file |
|---|---|---|
| `bce53709aa6c5a58` | 463 | window (was `01a46c2963b73352`, 444) |
| `4eb361879f3c3606` | 76 | message |
| `eab346ae5a66b32e` | 1 | banner |
| `1912112d16cc8e5f` | 6 | entry |
| `c94c5651b20b693a` | 76 | doors README |
| `3523995f06a0a2a6` | 42 | makers README |
| `d843ed4f1028971e` | 179 | resolver |
| `be580091a8b5fc6a` | 71 | `carry_4976.py` |
| `5a91be4532839648` | 17 | `wrapcheck_4976.py` (three names added: banner r5/r6 and the stand-in) |
| `f8a7dd8135d6a9a4` | 42 | `controls/control_resolver.py` (TIP moved) |
| **`9c4e6ac7f34cb86a`** | 23 | **SUMS** (was `e30387604850f841`) |

- `derive_4976.py <L>` printed "derived both / … three carry controls / … last-line control / … register-marker control".
- **Window diff against `.r17c.sh`:** 17,19c 21c 42c 49,53c 58,59c 66c 69c 92,105c 107,109c 187a (the entry-number read) 214a (two cites) 219c (the clean rule-36 refusal) 327c (31 under ED).

## Dry runs and controls (`BANNER_DOOR`=`exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r5-5115.md`, SAFE)
Before each run I read the load and checked that no oracle was in `ps`. The capture count excludes my own new `sb3` checkout's 87 tracked copies, which were the only hits.

- **SB2** (`2cf4f9ee7`, `sb2-remote.git`); loads 4.20 before the first run and 7.58 before the final one. Exit 1, as designed: "REFUSE: exchange/RULINGS_2026-10-14.md is not on main at this base (rule 36)", just after "the entry's number, read from main's register (ruling 286): 36, the texts' 36".
- **SB3** (`b0eb6056e`), final run at load 6.88, 00:17:57–00:18:17, **exit 0**:
  - "the entry's number, read from main's register (ruling 286): 36, the texts' 36"
  - "rule 36: 24 cited lines open as cited, on main at this base"
  - "merge: git merge-tree --merge-base=db89321a7 HEAD dcfb9c51b -> tree 5d5c67a8912d, conflicted: ARCHITECTURE_MAP.md tools/stranger_sources.json"
  - "register: HEAD's 321565 bytes are a byte-prefix; the tail is the tip's addition over db89321a7 byte for byte (829 lines, 95437 bytes); MB-1's 203 lines once, its five headings once each"
  - "check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c"
  - "staged: 73 paths = 27 branch-side + 46 carried records; no sealed path; the working tree equals the index"
  - "test_capability_ledger on the merged tree: Ran 3 tests in 0.704s OK"
  - "Would insert 92 banner lines + 1 blank (+93 -0) at fix_plan.md line 19, directly under the Now anchor"; "longest line 78 chars; no line opens with a number, …; no @; person-data [] for the banner and the entry"
  - "Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1633"
  - "DRY RUN — every refusal passed and the merge, the carry, the ledger run and their checks held in a temporary clone (deleted); <clone> was not written"
- **One-word control** (2 diff lines; "a merged state" → "one merged state"): exit 1, "REFUSE: the message differs from the pinned bytes beyond its two fills".
- **c11c** (round 4 as `BANNER_DOOR`), load 6.55: exit 1, "REFUSE: DOOR-APPEALS-banner-r4-5123.md would overwrite a carried file".
- **Carry controls on SB3**, run at load **8.98: a slip against the load-8 rule**. None reached a module.
  - count: "REFUSE: the carried records are 47 files, not 46 (31 under …, 15 under …)"
  - missing: "REFUSE: a carried record is missing … DOOR-APPEALS-a-r2-5049-MISSING.md"
  - tamper: "REFUSE: the carried DOOR-APPEALS-a-r6-5063.md is not byte-equal to the hand's"
  - lastline: "REFUSE: … DOOR-APPEALS-a-ordinary.md does not end with its pinned last line"
- **Resolver controls** at the new tip, load 7.90, exit 0: the baseline and the SB2 baseline exit 0; c12a, c12b, c13, c14, c15, c20 and c19 each exit 1 with their REFUSE.
- **Wrap check:** all 10 names (including `DOOR-APPEALS-banner-r5-5123.md`) give 92 lines, longest 78, `bad []`; exit 0.
- **Landing checker:** main's `evals/check_landing.py`, read from `fafca3cf0`, over the SB3 fill exits 0. `interpret-trailers` parses Landing-Basis, Claude-Session and Co-Authored-By.

## Not done, and why
- **A2** (the sealed oracle's waiver) is the founder's. **A7** (the 2026-10-13 dates) is left, as the brief directs.
- **Not re-run:** the damper and register-marker window controls, and the c0–c8 origin and PR controls. The window logic they cover did not move.
- **Doors on the new bytes:** no door has read `dcfb9c51b`. Ruling 123's two doors are owed on journey 1 (decision 3), and the next banner read is owed on the whole package.
- **The register note in the code cites "records door 5137's A3, on #338".** That report is not carried. It sits in the register, not in the five texts, and the register is append-only, so I left it.

## Revert
- **Code:** `git revert dcfb9c51b` on `claude/appeals-recut-4976`. No revert has been run.
- **Package:** copy each `<L>/*.r17c.*` back over its file, `carry_4976.r17c.py` and `wrapcheck_4976.r17c.py` included. Then run `python3 -I <L>/derive_4976.py <L>` and `python3 -I <L>/sums_4976.py <L>`.
- **Scratch I made:** `<L>/r18/` (probe18, outputs), `<L>/sb3` and `<L>/sb3-remote.git`, `<S>/4976/r18/` (scripts and pairs), `<L>/filled/msg-r18-*.txt` and `<L>/controls/msg-r18-one-word-*.txt`.

**Branch sha pushed: `dcfb9c51b059cd984e7fe0838802819901866b54`** (built on `c51a506d1f5706796eff6d10c181aad4f39e77d8`).
