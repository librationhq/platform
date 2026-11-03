*Saved verbatim from the report of door 7060 on RULINGS-RECORD-A42; nothing below this line is added or removed.*

#7060 — DOOR (ordinary, full scope): rulings-record-a42 round 2, head 0425d0385 judged against M 029dfb7f1 — SAFE

Worker 7060, a fresh door of the ordinary vantage (Opus 5.5, extra-high). I built none of this unit and judged no earlier round of it. Names follow the brief: H the hand's checkout (shown `<H>`), W the campaign folder, M = `029dfb7f175f6b45dd6539b794fff385b06fb052`, MN = `9a23214bf92080d00cc8b82f12d960c43ad2950f`, the head = `0425d03853b0f0472635645d559519f746e45e30` (branch `claude/rulings-record-a42-7028`), R1 = `8fad0ab40c0a7f0fccfce195d4624b4468fdb66d`, V the verbatim questions file, D root's A42 directive, the record = exchange/RULINGS_2026-10-29.md at the head. Every time is UTC from the system clock. This report copies no line of V, D, the commit message, any rulings file, the record's quoted spans, or the brief's walls or test rule; a quoted span is named by record line, byte length and sha256 prefix, and every limit below is put in my own words.

Clock: W/7060/STARTED holds `2026-11-03T00:53:11.922200+00:00` (my first command after the brief's digest check). Mandatory stop 03:53:11Z; no gate wait occurred, so no extension.

**Main, reported first:** at my start origin's main read `39432d8cf3698e2c5c53c455cf8a6389da70b460`, neither M nor MN. It is three commits on M and two on MN; no rulings file changed, the record's path does not exist there, and no heading numbered 315 or more appears (item 6). Every judgment below is against M, as the brief directs.

## Verdict in brief

SAFE. The quotation audit finds all 15 typographic spans and the blockquote byte-equal to V, each a selected label, one admitted clause or the proposal, with one clause in each of 315 and 324 only; every digit token traces, the headings run 315 to 324 in A42's order with the round V gives each; the five instrument rows lie wholly inside admitted quotations and name only D; the message screens clean. Door 7024's two refusals are cured at the head, and a sweep of every self-describing sentence and of every limiting word finds no remaining supported defect. Seven advisories follow, none blocking.

B1 cured: YES
B2 cured: YES

## BLOCKING

**None.**

## Advisory

- **A1. :3's clause on how a landing re-checks the numbering describes root's step; no code performs it.**
  - At M, tools/landing holds no numbering or duplicate check for a rulings file: a `git grep` at M over tools/landing, evals/check_landing.py and scripts/ for numbering, duplicate, highest and next-free forms finds only an unrelated catalogue row and a re-key helper (tools/landing/merge.py:226, migrations); `rulings_at` (tools/landing/manifest.py:181-190) keeps the first file's line for a number through `setdefault` and refuses nothing. The same search at origin's current main (39432d8cf) finds nothing (`git grep` exit 1).
  - The step exists as root's practice: this brief's item 6 and its MN line call such facts root's re-dry at landing, the round-2 maker brief makes numbering root's to re-derive, and the house shape uses the same kind of clause (exchange/RULINGS_2026-10-16.md:3, exchange/RULINGS_2026-10-17.md:3). So I read the clause as a true description of a step root performs, not a promise of a mechanical check, and do not block. For root: perform the re-check at this record's landing and record it, so that the clause stays true of this file on main.
- **A2. Unquoted runs of V's wording outside the quotations (a measurement no earlier unit took).** With the typographic spans and the blockquote blanked, my audit finds 20 runs of 24 to 72 characters on 13 record lines (:19, :23, :27, :37, :53, :61, :75-77, :86, :97-99) that also occur, whitespace-normalized, in V. Each lies in a question's frame (V:13, :20, :43, :68, :80, echoed by the answer lines V:33, :88) or in a selected option's description (V:39, :45, :58, :59, :60, :76); none lies in his own answer text (the proposal or the selected values). The longest is 72 characters at :37 from the spend-cap question's frame. V is not in the ruling-241 instrument's corpus, so no screen sees these.
  - Not blocking: they are short technical phrases a restatement of the same limits naturally shares, none comes from his own answer text, and the preamble's statement that the rest is in the record's own words holds if the orchestrator's question and option wording counts as the record's own. If root reads ruling 241's frame (exchange/RULINGS_2026-10-11.md:29, which counts selected option texts among the quoted spans) more strictly, the runs from selected options (the longest 58 characters at :86, from V:76) are the ones to re-word.
- **A3. 323's page is described by state, at D:20's breadth; equal in effect, and 7028's sweep names the wrong source.** :86 lists every member-read sentence still marked DRAFT; the option chosen (V:76, framed by V:74) offered a page of a counted, named set from three units. D:20 gives the state-based breadth the record uses. At the time of the choice the two sets were the same sentences (root's re-read of 2026-10-29 07:35Z found the ledger's count stale by one, 25 live rows, and 08:25Z records 25 seated), the count was the orchestrator's description rather than a limit he set, and nothing reserved turns on it (seating stays his at :88). Not blocking. 7028's sweep row for this limit says the record follows V:74's definition; by my reading it follows D:20's breadth, which the round-1 lead's D2 (state no count) produced.
- **A4. 7028's numbers table (W/7028/FINAL.md §9) leaves out one reference line.** Its row for 315-324 lists reference lines that omit :9, where ruling 317 is named (my trace: 317 at :9, :17, :31, :33, :107, :111), and it lists :23, which is 316's heading, as a reference. Every other token and line in §9 matches my trace. 7024's A4 is cured there (the hyphenated form at :53 alone).
- **A5. The maker's commit message, two loose phrases (it does not enter main on the engine route).** It speaks of ten answers given across the three rounds, but V's three answer lines hold eleven question-and-value pairs (4, 4 and 3, counted by my audit; one value is the proposal); the record itself says ten decisions, which is right. And it says each ruling gives what stays his, which 320 and 321 give only as what is not granted (:61, :67), with the global list at :107. The engine squashes a unit into one landing commit (tools/landing/__main__.py:8 at M), and the screen rule classes a branch-only message as BRANCH-MESSAGE, so neither phrase reaches main's history. No cure needed for the record; if the message is ever reused, say ten decisions.
- **A6. :115 and the A44.1 bridge.** If root lands this record under A44.1's bridge (its local run passing every leg but a timed-out statespec one, with CI's sharded run on the PR taking that leg's place), read the status line's whole gate as including the substituted leg; on that reading the line stays true on main. No cure; a note for root's landing message.
- **A7. Main moved past MN during the drain (facts for root's re-dry, never refusing).** Start reading 39432d8cf: MN is its ancestor, M..39432d8cf is 3 commits touching 30 paths, the only exchange/ path is exchange/CHECKER_CHANGES.md (none between MN and it), the record's path is absent, 17 rulings files, highest heading-like number 314; evals/check_landing.py's blob is M's, while tools/landing/checks.py and manifest.py carry MN's new blobs (`7f7e2bfabbcf`, `2a4e6dfd84cd`).

7024's advisories, each with a measurement: A1 (numbering called provisional) cured, the word is gone and the base and highest number are right (item 3), with the residue in A1 above; A2 (:55 incomplete) cured (item 4, 319); A3 (D18-D21 missing) cured, W/7028/FINAL.md §7 lists each with both line numbers and each reads as V says; A4 cured (A4 above); A5 (corpus line) moot: every instrument run of mine prints `corpus: rulings blobs 18 founder files 14 normalized chars 1389738 distinct windows 1314544`, the brief's figure.

## Could not verify

- The exact bytes of the framing message: they exist only in the session's transcript (D:30 says so); L4 was measured on D:6 and on D:5-7 after the normalization D:30's list of changes makes harmless.
- Whether root re-checks the numbering at this record's landing (A1): a future act.
- CI's run, check_landing, archmap and the repository's modules at the head: not run by me (the brief requires none); I rely on 7052 checks 5, 7 and 10 as measurements, not as my verdict.
- 7052 checks 0-4, 8, 9 and 11 were carried forward; I re-measured only what my items needed: the record's bytes and sha, the R1 delta (to read the four lines), the message's bytes, the citations, the highest heading, the screens and the moved main, because those carry my judgment.
- Not read whole, and not relied on: W/7025/FINAL.md, W/7020/FINAL.md, W/7037/FINAL.md, W/7032/BRIEF.md, the A43 and A44 founder files (A44.1 known from DECISIONS 2026-11-01 12:30 IST, which the brief names), and DECISIONS.md's 2026-10-29 10:23Z and 10:40Z entries (read to their first line only; the brief says never to judge the record against root's later adaptations). W/7017/FINAL.md was read in §3, §4 (its L3 table), §5 and §8 only, as the brief asks. Every other admitted report I cite (W/7024, W/7028 brief and report, W/7032 report, W/7052 report) was read whole.

## Item 1 — what I read, and where the framing message sits

Read whole: the record at the head; R1's record; V; D; the spec; W/7024/FINAL.md; W/7028/BRIEF.md; W/7028/FINAL.md; W/7032/FINAL.md; W/7052/FINAL.md; exchange/RULINGS_2026-10-16.md and exchange/RULINGS_2026-10-17.md at M; root's notes; the screen rule. At M also: exchange/RULINGS_2026-10-11.md:29, exchange/RULINGS_2026-10-13.md:45-61, exchange/RULINGS_2026-10-14.md:33, exchange/RULINGS_2026-09-08.md:378-384, and tools/landing/manifest.py and checks.py in the parts that read rulings files.

The framing message: V holds none of it (V holds the three rounds' questions, options and returned answers only). Its one copy among the sources is D:6, a single line; D:5 is root's heading over it and D:7 is blank, so 7028's check (c), which takes D:5-7, takes a harmless superset. My L4 measure uses both.

## Item 2 — the quotation audit (my own script, W/7060/scripts/audit_7060.py; output W/7060/screen/audit.txt)

`python3 -I -B W/7060/scripts/audit_7060.py "<H>" > W/7060/screen/audit.txt` at 01:01:43Z → exit 0, last result `ITEM2 FAILS 0`. The audit is mine: I did not use W/7024's audit script or any maker's checker.

(a) Census of the record: U+201C 15, U+201D 15, ASCII double quote 0, U+2018 0, U+2019 0, backtick 0, U+00AB 0, U+00BB 0, U+02BC 0; no line with unbalanced typographic marks; blockquote lines 13, 14 and 15. So 15 typographic spans and one blockquote, nothing else, each on a line the R1 delta did not touch (span lines 7, 9, 13-15, 25, 35, 43, 51, 59, 65, 71, 84, 92, 98; changed lines 3, 55, 96, 115).

(b)-(d) Table (V lines: every V line holding the span byte for byte; M files: the 17 rulings files at M holding it; class by my own reading of V):

| span | bytes | sha256 prefix | V line(s) | M files | class (my reading) | verdict |
|---|---|---|---|---|---|---|
| :7 | 46 | 334bd5272da30afe | 39, 64 | 0 | (i) label selected for 315 (question V:37) | PASS |
| :9 | 55 | b3333e35643f1dc0 | 39 | 0 | (ii) clause of 315's selected option V:39 | PASS |
| :13-15 blockquote | 526 decoded | ec5472e4552c5558 | 33 | 0 | (iii) the proposal | PASS, equal |
| :25 | 34 | d31aea7b9bafb11c | 45, 64 | 0 | (i) 316 (V:43) | PASS |
| :35 | 14 | 20f8c58e9eb4e762 | 84, 88 | 0 | (i) 317 (V:80) | PASS |
| :43 | 28 | cf916b1e5cf90bcb | 52, 64 | 0 | (i) 318 (V:49) | PASS |
| :51 | 49 | bd9f5fb8488ff051 | 15, 33 | 0 | (i) 319 (V:13) | PASS |
| :59 | 36 | 0c25619174d458d9 | 22, 33 | 0 | (i) 320 (V:20) | PASS |
| :65 | 16 | b9daf7b2a5ccb1c8 | 29, 33 | 0 | (i) 321 (V:26) | PASS |
| :71 | 33 | 4091dff51083594f | 70, 88 | 0 | (i) 322 (V:68) | PASS |
| :84 | 29 | 7437314b928d44e1 | 76, 88 | 0 | (i) 323 (V:74) | PASS |
| :92 (col 58) | 38 | 9cfceea9acee78f6 | 57, 64 | 0 | (i) 324 (V:55), option V:57 | PASS |
| :92 (col 100) | 39 | 46f4bef9d11b232f | 58, 64 | 0 | (i) 324, option V:58 | PASS |
| :92 (col 143) | 31 | 4f2b9583d4cf3170 | 59, 64 | 0 | (i) 324, option V:59 | PASS |
| :92 (col 181) | 34 | 080c3ab52d3314dd | 60, 64 | 0 | (i) 324, option V:60 | PASS |
| :98 | 41 | a70d592dc671d386 | 59 | 0 | (ii) clause of 324's selected option V:59 | PASS |

No span occurs in D at all (so none is D's text where V differs), none lies in a question line, none equals an unselected or another question's label, none lies in the framing message, and none occurs in any rulings file at M. Clause quotations per ruling: `{315: 1, 324: 1} max 1`. My table equals 7028's §9 quotation table row for row (lines, lengths, prefixes).

The proposal, by L2's rule: the round-1 door question's value on V:33 is free text of 531 bytes as my parser cuts it; S inside it is 528 raw bytes with 2 newline escapes, 526 decoded, sha256 prefix `ec5472e4552c5558`. The blockquote (each line's leading marker and one space, or the lone marker, stripped; joined with LF) is 526 bytes with the same prefix: `equal to S decoded True`. Paragraph break kept (one blank-line break in each). Closing question kept (ends with a question mark; final sentence equal, 18 bytes). Apostrophes, S and blockquote: ASCII 0/0, U+2019 0/0, U+2018 0/0, U+02BC 0/0, so the spec's apostrophe clause is met by adding none. Left outside as serialization: two ASCII double quotes before S, then one space and two ASCII double quotes after it. D's line holding the proposal (D:9) is not equal to S (it lacks the break and the closing question, as D:30 says).

Selection, by my own reading of each answer line (each value cut between its question's key and the next key; the program confirmed each value against the option labels):
- Round 1, answer V:33 (4 pairs): V:7 has a free-text value (the proposal) and selects none of V:9-11; V:13 selects V:15; V:20 selects V:22; V:26 selects V:29.
- Round 2, answer V:64 (4 pairs): V:37 selects V:39; V:43 selects V:45; V:49 selects V:52; V:55 selects all four, V:57-60 (the third carried in quote marks because it holds commas).
- Round 3, answer V:88 (3 pairs): V:68 selects V:70; V:74 selects V:76; V:80 selects V:84.

This equals the maker's map (W/7017/FINAL.md §3, and W/7028/screen/map.txt read directly: eleven rows, the round-1 door row included) in every question, option, selection and answer line; no difference. The only figure that differs is the length of the round-1 door value (535 in the maker's cut, which keeps the quote marks and the trailing separator; 531 in mine). 324: all four options selected, confirmed. 315: the label is round 2's (V:39) because round 1's door question was answered with the proposal, confirmed.

The two clause quotations, judged on 7017's L3 reasons (W/7017/FINAL.md §4):
- :9 (315): the door-credential-fallback unit rests on the exact trigger; the unselected round-1 option (V:10) named a looser trigger tied to the token being limited, so a paraphrase could widen when the paid fallback opens; the clause carries the cap condition and the exit code together. A paraphrase would have endangered a binding limit. PASS.
- :98 (324(c)): D:24 drops the tree-identity condition, so a paraphrase drawn from D would lose it, and a rebase landing under 324(c) rests on that precise term. PASS.

(e) L4, measured (counts only): D:6 normalized (marks folded, whitespace collapsed) 798 characters, 775 distinct 24-character windows, `present in record 0 case-folded 0`, longest run found in the record 22; D:5-7: 832 characters, 809 windows, present 0, case-folded 0, longest 22.

Extra (A2): the scan for V runs outside quotations gave the 20 rows A2 lists (location, length and V line only, in audit.txt).

## Item 3 — every number (my own script, W/7060/scripts/numbers_7060.py; output W/7060/screen/numbers.txt)

`python3 -I -B W/7060/scripts/numbers_7060.py "<H>" > W/7060/screen/numbers.txt` at 01:02:50Z → exit 0, `distinct digit tokens 47 occurrences 97`.

| token | record lines | source |
|---|---|---|
| 2026-10-29 | 1, 3 (three times), 73 | V:1 (session), V:5, V:35, V:66 (round dates); at :73 the day of his round-3 answer, which V:70 calls today |
| 1 (round 1); round-1 | 3, 11, 51, 59, 65; round-1 at 11 | V:5 (round 1 spans V:7-33) |
| 2 (round 2); round-2 | 7, 25, 43, 92; round-2 at 11, 47 | V:35 (V:37-64) |
| 3 (round 3); round-3 | 35, 71, 84; round-3 at 27 | V:66 (V:68-88) |
| 241; ruling-241 | 241 at 3 and 61; the hyphenated form at 53 only | M: exchange/RULINGS_2026-10-11.md:29 opens with 241 |
| exchange/RULINGS_2026-10-11.md:29 | 3 | M, read by program: 241, equal |
| 275 with exchange/RULINGS_2026-10-13.md:49 | 3 | M: 275, equal |
| 298 with exchange/RULINGS_2026-10-16.md:21 | 3 | M: 298, equal |
| 10 with exchange/RULINGS_2026-09-08.md:380 | 10 at 17, 19 (twice), 29 (twice), 111; the cite at 19 and 29 | M: 10, equal (V:37 and D:12 call it ruling 10) |
| 287 with exchange/RULINGS_2026-10-14.md:33 | 61 | M: 287, equal (V:22 names ruling 287) |
| 314 | 3 | M, my measure over every heading form (below): highest 314, at exchange/RULINGS_2026-10-17.md:5 |
| 029dfb7f1 | 3 | a prefix of M, which is the head's parent (`True`, `True`) |
| 315 | 3 (twice), 5, 17 (twice), 29, 37, 107, 111 (twice) | spec (a); D:12 (A42.1) |
| 316 | 3, 17 (twice), 19, 23, 37, 111 | spec (a); D:13 |
| 317 | 9, 17, 31, 33, 107, 111 | spec (a); D:14 |
| 318-323 | headings 41, 49, 57, 63, 69, 82 | spec (a); D:15-20 |
| 324; 324(a) | 3, 90; 324(a) at 107 | spec (a); D:21; 324(a) is the record's :96 |
| 4 (exit code) | 9, inside the clause | V:39 |
| $200 | 13 (inside the blockquote), 33, 35 (inside the label), 37 | V:33, V:80, V:84 |
| 555-01xx | 27 | V:45 |
| 80% | 27, 37 | V:45, V:80, V:84 |
| $160 | 37 | V:84 (80% of $200) |
| sha256 | 61 | V:22 |
| 5.5 | 63, 65 (label), 67 (twice) | V:26, V:29 |
| 5.1 | 67 | V:26 |
| 2026-09-24 | 67 | V:26 |
| 2026-10-25 | 73 | V:68 (D silent on the date) |
| Q-001 to Q-004 | 75-78 | V:68 |
| EM-2 | 78 | V:68 (D silent) |
| 7 (days) | 92 (inside a label), 97 | V:58 |

Highest heading at M, every form a rulings file at M uses (17 files): `## N — ` max 314 (exchange/RULINGS_2026-10-17.md:5); `## Ruling N ` max 313 (a supplement heading at exchange/RULINGS_2026-10-16.md:108); `**N — ` max 293; `**Ruling N — ` max 256; `## N · ` max 233; `**N. ` max 30; `## N. ` max 26; `N. ` max 22; a broad heading-like pattern max 314 at the same line; lines in any heading-like form numbered 315 to 999: none; paths at M mentioning a ruling numbered 315 to 324: none. (The engine's own heading pattern sees only up to 293 at M, as 7052 check 9 found; the record's figure speaks of the highest ruling number on main, which is 314.)

Order and rounds: the headings read 315 to 324 in file order (consecutive `True`); ruling N's heading records D's item A42.(N−314) at D:(N−303), 315↔D:12 through 324↔D:21; each choice line names the round V places the mapped question in (`match True` for all ten: 315 r2 V:37, 316 r2 V:43, 317 r3 V:80, 318 r2 V:49, 319 r1 V:13, 320 r1 V:20, 321 r1 V:26, 322 r3 V:68, 323 r3 V:74, 324 r2 V:55). The caps ($200), the stop (80%, $160), the days (7), the model versions (5.5, 5.1) and the dates (2026-10-29, 2026-10-25, 2026-09-24) each equal V.

Spelled counts, traced by reading: ten decisions (:3, :111): V holds eleven questions, one answered with the proposal, so ten option choices, and D:12-21 hold ten items; three rounds (:3): V:5, :35, :66; two clauses (:3): :9 and :98, the only clause quotations; two accounts (:9; :13 inside the blockquote): V:33, V:37; two keys and two caps (:33, :37, :39): V:80; one usage pool (:9): V:37's frame of one shared pool; one key (:27): V:45; one purpose (:37): V:80; one structural rule (:53): V:13, V:15; four conditions (:55): the four at :53, from V:15; four forks and these four (:69, :73, :80): V:68; four delegations, all four options (:90, :92): V:55, V:57-60 and V:64; thirteenth (:78): V:68; one rule keyed on the card (:77): V:68; one bounded agent (:78): V:68.

Comparison with 7028 §9: every digit token of mine is in its table and traced to the same source, except the omission and the heading-as-reference listed in A4. 7028 counts 52 distinct tokens and 103 occurrences because it splits file names and cited line numbers into tokens of their own; the populations agree. 7028 lists no spelled counts (its brief asked for digit runs).

## Item 4 — truth and completeness, ruling by ruling (limits in my own words)

- **Preamble (:3).** Seven sentences. What it records and from which sitting: true (three rounds, ten choices). The framing message cited by reference in the spec's own phrase, resting nothing: true (L4 measured 0). Which of his words appear and why: true, by item 2 (thirteen labels, two clauses, the proposal), with A2's note on the sentence after it. The numbering sentence: 314 at 029dfb7f1 is right (item 3) and stays a true past fact on main; the re-check clause is root's step (A1). The landing basis: ruling 275 (exchange/RULINGS_2026-10-13.md:49) decides that a file of his rulings reaches main first by a separate landing on his dated word and a prior ruling, never on a ruling inside it, and ruling 298 (exchange/RULINGS_2026-10-16.md:21) makes that route standing; the preamble says what each says and grants itself nothing. Dependants cite only after the record is on main: a rule, true before and after. Ruling 241 (exchange/RULINGS_2026-10-11.md:29) governs which of his words a public record may hold, as cited.
- **315.** Limits of V:39 with V:37's frame, each kept (:9, :19, :21): the token is minted by him; from the account outside the fleet; pools kept apart; a doored change; the fallback opens only on the usage-cap signal with its exit code; a capped key; from that same account; ruling 10 set aside narrowly, for the fallback alone, recorded as a new ruling (this record); the cap is 317's. The sentence that nothing else opens the fallback restates the option's restrictive word. The option's day of minting (today) is timing of his own act, not a limit on a grant. :11 is right about round 1. :17 grants the proposal nothing beyond 315-317. :21 states what the ruling does not grant the orchestrator, true of V:39. Overruled: ruling 10, narrowly (:19). Reserved: minting and the cap (:21). Nothing wider or narrower.
- **316.** All limits of V:45, at :27: one key, the fleet account's (assigned by the round-3 frame V:80, as the record says); a dedicated vendor workspace; a monthly spend limit he sets in the console; Keychain custody; no file, no log, never printed; opt-in; off by default; never in ordinary CI; fictional data only; tokens and cost of each run to a ledger; a stop at 80% of the cap; doors review it as any unit. The run-halt wording at :27, read with :37's per-key stop, carries the option's stop (7024's A3, 7028's D20). Overruled: ruling 10 for this guarded suite alone (:29), from V:43's frame. Reserved: raising the cap or buying capacity (:31); no real data, no real use.
- **317.** V:84 with V:80's frame: $200 per key as a workspace monthly limit he sets in the console; each key one purpose (non-fleet for 315, fleet for 316); the orchestrator stops at 80%, $160; no headroom left for anything else. Nothing overruled. Reserved (:39): raising a cap, buying credit or capacity, spending past the caps.
- **318.** V:52 with V:49's frame: top throughput until the week's limit stops the fleet, then word to him (the label's notice); work waits until he moves the session to his other account, when he is able. :47: the capacity option (V:53) was not chosen, and switching accounts is his (V:49 says the orchestrator cannot log in elsewhere). Nothing overruled. Complete.
- **319.** V:15 with V:13: one rule now (a span only of path and diff-count tokens is a path, not new text); a future class only if structural so no prose fits, shown against controls with known new-text hits still classed new, logged in the decision log, reversible; he stops gating instrument tuning; the screen's purpose is unchanged. All four conditions at :53. :55 at the head names the failure of each of the four, joined by any one, and sends such a class to him: the exact complement of :53, neither wider nor narrower, and true (7024's A2 cured). Nothing overruled.
- **320.** :61's scope is V:20's frame (reports on the ready units and on the engine, held for a ruling-241 span or a false guard); the mechanism is V:22's (each failing span swapped by machine for a visible marker on ruling 287's home-path model, exchange/RULINGS_2026-10-14.md:33; the README keeps each original's sha256). The sentence granting no other change states the option's grant truly. Leaving the later-held reading open (D10) is faithful: V:20 asks about the reports held then and is silent on later ones. Reserved: given as what is not granted. Nothing overruled.
- **321.** V:29 with V:26: the orchestrator stays on Opus 5.5 rather than moving to Fable 5.1 at its top setting; the 2026-09-24 principle's fallback clause turns into a lasting exception that he chose and that is on record. The sentence on the build-and-check agents is put as what the principle already provides (V:26's frame), not as part of the chosen option, which is right (D11: D:18 takes it from the unselected V:28). Nothing overruled.
- **322.** Against V:68: Q-001 (every inbound text but a consent word or INFO, HELP included, owned from arrival; danger paged at once, any hour); Q-002 (the two paging event names, system act and human act); Q-003 (the web door takes the text door's owner and bound, one rule keyed on the card, not the channel); Q-004 (one bounded thirteenth test agent for the EM-2 re-cut, which V:70 says has run its course). Each true and complete in substance. :73's dates and :80's limit to four are right; no real use. No overrule named, rightly.
- **323.** V:76 with V:74: a private page; per sentence its place, what the member is doing then and the recommended wording; he places, changes or turns down every sentence; the page holds what he decided; his decisions are put into effect through doors; seating stays his and no real member reads an unseated sentence (:88). No overrule named, rightly. Breadth of the page's population: A3.
- **324.** :92's four labels equal V:57-60. :94 carries V:55's frame (each use written to the decision log, undoable, and told to him in the digests; the orchestrator decides alone). (a): B2 below. (b) equals V:58: final after 7 days without his objection, and no substitute decides money, real data, real use or seating. (c) equals V:59: re-sequencing, re-cuts onto a moved main, and only tree-identical rebases (quoted), with a tree-changing rebase outside. (d) equals V:60: which deeper follow-ups wait, scheduled into the plan, told in the digest. :103 equals V:55's reserved list (five matters: money, real data, real use, seating, erasing history), and none of the four options takes one, so the closing claim that none does is true. No overrule named (:101), rightly.
- **Reserved to the founder (:107)** against D:27 (D16): all seven of D:27's matters are present (any real use, the real-campus and real-person-data cases nested in it; money or real-account acts beyond 315-317; seating of member words; covenant changes; publication outside the ceremony; history deleted or rewritten; canon re-seals, including the one owed after a 324(a) correction, consistent with the later re-seal V:57 names). It reserves more than V:55 and narrows no selected option.
- **What this record does not decide (:111).** True: ten choices, nothing further read in; the proposal grants nothing past 315-317; only ruling 10 is named as overruled, narrowly, by 315 and 316 (the other eight sections each say no ruling is named). Silent on ruling 305 (L5).
- **House shape.** Preamble; one section per ruling, each the selected label in typographic marks then the decision in the record's words; closing sections on reservation (:105), scope (:109) and status (:113). Met.

**Door 7024's B1 and its class.** :115 at the head denies only that preparation claims the file is on main, names the steps as required before it could land (past-safe), and keeps the sentence that preparation proves no implementation, qualification or acceptance. That is the manner of exchange/RULINGS_2026-10-17.md:20-22 and exchange/RULINGS_2026-10-16.md:126-128 (each denies only that preparation puts the file on main). True at the head and true on main. It is still the file's last line (line 115, then the final LF), so ruling 325 can follow it. My sweep of every sentence that speaks of the record, its numbering, its landing, its state or its authority: :3 s1-s7; :11's attribution of the label to round 2; :17 s1; :29 s2 (the only exception to ruling 10 it makes); :61 s4 (leaves the later-held reading open); the eight sentences naming no overrule (:37, :45, :53, :61, :67, :80, :86, :101); :107; :111 s1-s3; :115 s1-s2. Each is true at the head and on main, with A1 and A2 as notes. 7028's §4 table agrees with mine on every row it lists. **B1 cured: YES.**

**:3's numbering sentence (7024's A1).** True now and on main as to the base and the figure (item 3). As to the re-check: tools/landing at M performs none mechanically (A1, with the grep and manifest.py:181-190); the clause is a description of root's step, evidenced by the briefs and by the house shape's identical practice, not false. Advisory only.

**Door 7024's B2 and its class.** V:57 (selected on V:64) qualifies the comments by provability and gives a measured contradiction only as an example. :96 at the head conditions the correction on the comment being provably false, gives a contradicting measurement only after an example marker, and keeps every other limit of V:57: comment text only, no behaviour change, through doors, the later re-seal recorded, and the re-seal his. It names no other method of proof and adds no quotation (324's one clause stays at :98; item 2's count). Neither wider nor narrower. **B2 cured: YES.**

7028's D17-D21 (W/7028/FINAL.md §7), by my own reading: D17 (V:57 against D:22) right, resolved for V at :96; D18 (D:12's capitals against V:39) right, :9 quotes V; D19 (D:16's engine qualifier and rule name against V:13) right, :53 follows V; D20 (D:13 makes the runs stop, V:45 the suite) right, carried by :27 with :37; D21 (D:15's weekly limit against V:52's the limit inside V:49's weekly frame) right, :45 follows the frame. Its sweep table: every row reads V rightly except the follows column of the 323 population row (A3); no other limit is taken from D's breadth where V differs.

## Item 5 — the screens (location, length, class and corpus files only; no span text)

GATE-ACTIVE was absent before every run (checked at 01:05:04Z before the control, again in the call that ran the branch, again in the call that ran SCREEN LEFT at about 01:06:50Z, and before each screen of this report).

(a) The instrument, run in place (sha256 `52c7294d…3ee2`, equal to the pin):
- Control at M, `python3 -I -B W/6509/scripts/r241_6509.py "<H>" 029dfb7f175f6b45dd6539b794fff385b06fb052 --textfile W/6593/evidence/rendered/base/records-1__message-under.txt --json W/7060/screen/control-under.json` (finished 01:05:24Z) → exit 0, `FAILING HITS: 5 | by class: {'NEW': 1, 'PRIOR': 4} | T1 0 T2 5 | messages 0 | peak RSS bytes 480559104 | seconds 11.1`. The known NEW row reproduced: `records-1__message-under.txt:3 len 24 (stripped 23)`, one corpus file (a main rulings file). PRIOR rows at :12 (25), :14 (29), :14 (29), :14 (32).
- The branch, `… "<H>" claude/rulings-record-a42-7028 --frm 029dfb7f175f6b45dd6539b794fff385b06fb052 --json W/7060/screen/branch.json` (finished 01:05:49Z) → exit 0, `T1 lines 27 messages 1  T2 added non-empty lines 62`, `FAILING HITS: 5 | by class: {'NEW': 5} | T1 0 T2 5 | messages 1 | peak RSS bytes 486965248 | seconds 10.2`, `pass-class hits 7`. Rows, each NEW, RUN, T2, one row spanned, 0 M files, corpus files 1 (D only): record :7 len 31 (31); :9 len 51 (50); :13 len 301 (300); :15 len 206 (205); :43 len 27 (27). The same five as 7052 check 6(c).
- Containment by my own code (W/7060/scripts/contain_7060.py → W/7060/screen/contain.txt, exit 0): on each of the five lines the D-matching runs, trimmed of edge whitespace, lie wholly inside an item-2 quotation: :7 [24,56) inside the label's marks [23,71); :9 [333,388) inside [332,389); :13 [2,302) and :15 [2,207) inside their blockquote lines; :43 [24,52) inside [23,53) (`wholly inside True` for all five; my folding is case-insensitive, so two run lengths differ by a few characters from the instrument's). Item 5(a): PASS.

(b) SCREEN LEFT: my copy W/7060/scripts/r241_lead_7060.py has sha256 `9f5cafa54b6f3124609c7748a3850bf7d367467f33cf8ea168e2650afd179d6f` (the pin); `diff` against W/STREAMS/tools/r241_lead.py → exit 1, exactly the M line replaced and one comment line added (W/7060/screen/diff-r241_lead.txt). Run by W/7060/scripts/run_lead_7060.py with working directory W/7060/scratch at 01:06:52Z → `exit 0 fails.pkl existed True exists now False` (deleted unopened by the runner). Output W/7060/screen/lead-screen.txt, sha256 `fdf1766e9aeea8b501be732265a2a9fd8c58449f44714dff9a6a05d503e08132`, byte-equal to the lead's file (`cmp` exit 0); its corpus line reads 18 rulings files and 14 founder files.
- Message (T1): one run, PASS (session URL, len 34); quoted spans 0. **Message FAILING HITS: 0.**
- Record (T2): 15 quoted spans of 12 or more characters; 11 runs; six PASS as citations (:3 three times, :19, :29, :61); five failing at :7 len 31, :9 len 51, :13 len 301, :15 len 206, :43 len 27. **Record FAILING HITS: 5**, each one of the five and wholly inside a quotation item 2 admits (spec clause (d)). Item 5(b): PASS.

(c) The commit message, written by Python to W/7060/scratch (1,445 bytes, sha256 `c706b68511c35f290cbaab0628f996b7a49d3ddf097588316ab1209817f449da`, 26 newline characters: 25 lines plus the one the format adds): in the maker's own words; true of the change (one new rulings file; ten sections under engine-visible headings, each with the chosen label and an own-words decision; the proposal set out once; ruling 10 narrowly overruled by 315 and 316 only; the framing message only referred to; closing sections whose status wording holds before and after landing); it says it corrects an earlier prepared draft without naming units; its account of the status section and of 324(a) matches :115 and :96 at the head. Two loose phrases, neither reaching main: A5. It carries the two session trailers and no landing-basis trailer (7052 check 3).

## Item 6 — main

- Start, 00:53:20Z: `git -C "<H>" ls-remote origin refs/heads/main` → `39432d8cf3698e2c5c53c455cf8a6389da70b460	refs/heads/main` (exit 0), neither M nor MN.
- Objects already in H (`git -C "<H>" cat-file -e` exit 0; no fetch), by W/7060/scripts/moved_main_7060.py → W/7060/screen/moved-main-start.txt (exit 0): `rev-list --count M..X exit 0 3`; `rev-list --count MN..X exit 0 2`; `MN is ancestor of X exit 0`; merge-base with the head M; 30 paths changed over M; `exchange/ paths changed M..X exit 0 ['exchange/CHECKER_CHANGES.md']`, none over MN; `record path exists at X False`; `rulings files at X 17 highest heading-like number 314 headings numbered 315 or more []`.
- End, 01:14:53Z: `git -C "<H>" ls-remote origin refs/heads/main` → `39432d8cf3698e2c5c53c455cf8a6389da70b460	refs/heads/main` (exit 0): unchanged since my start, so the facts above hold at my end. At the same time the branch still pointed at the head and WT7028 had 0 porcelain lines.

## Gate waits

None. GATE-ACTIVE was absent at every check (listed in item 5 and in the commands table); total wait 0 s; stops unchanged.

## Commands (result lines verbatim; home paths as `<H>`, W/ and WT7028)

| UTC | command | result |
|---|---|---|
| 00:53 | `shasum -a 256 W/7060/BRIEF.md` | `8376b85c6c8f5bfafa5949b0685908a7aa37d3d1ae73b45d5806c4d82d07f989` (equal to the task's pin) |
| 00:53:11 | write W/7060/STARTED (the brief's command) | `exit=0`; `2026-11-03T00:53:11.922200+00:00` |
| 00:53:20 | `git -C "<H>" rev-parse refs/heads/claude/rulings-record-a42-7028` | `0425d03853b0f0472635645d559519f746e45e30` (exit 0) |
| 00:53:20 | `git -C "<H>" ls-remote origin refs/heads/main` | `39432d8cf3698e2c5c53c455cf8a6389da70b460	refs/heads/main` (exit 0) |
| about 00:54 | `shasum -a 256` V, D, spec, instrument, the lead's copy, r241_lead.py, W/7024, W/7025, W/7028, W/7032, W/7052 FINAL.md, W/7028/BRIEF.md, W/7017 FINAL.md and BRIEF.md | each equal to the brief's figure (`9d1f0a2f…84ce`, `95e2e0f9…a274`, `6d3f1c77…89b2`, `52c7294d…3ee2`, `9f5cafa5…9d6f`, `48d8afe6…11eb`, `f626ff0c…50ea`, `274a367d…178b`, `17808528…442d`, `9315c3fc…5ae6`, `b658ee79…92d0`, `d89b5520…6e44`, `15bb4160…`, `6d9602b7…`) |
| about 00:54 | `ls` STREAMS/GATE-ACTIVE | `No such file or directory` (exit 1) |
| about 00:55 | record, R1's record and `%B` message written by Python to W/7060/scratch; `rev-parse` of parent, tree and blob; `diff --name-status` and `--numstat` M head | `record 12389 115 5387fb28…4d51`; `r1 12195 115 cfd9abc0…c37c`; `msg 1445 26 c706b685…49da`; `029dfb7f1…`, `d62478d99c2f64dd2697b0b18d15592f2d0cac21`, `af2e7c0e8a920bda38d05987df8f975678947e1b`; `A	exchange/RULINGS_2026-10-29.md`; `115	0	exchange/RULINGS_2026-10-29.md` |
| about 00:58 | the 17 rulings files and tools/landing/manifest.py and checks.py at M written to W/7060/scratch/m | `17` rulings files |
| about 01:00 | `git -C "<H>" grep` at M over tools/landing, evals/check_landing.py and scripts for numbering forms | no numbering or duplicate check for rulings files (A1) |
| 01:01:43 | audit_7060.py | exit 0; `ITEM2 FAILS 0` |
| 01:02:50 | numbers_7060.py | exit 0; `distinct digit tokens 47 occurrences 97`; six citations `equal True`; highest heading 314 |
| 01:05:24 | instrument, control | `FAILING HITS: 5 \| by class: {'NEW': 1, 'PRIOR': 4} \| T1 0 T2 5 \| messages 0 \| peak RSS bytes 480559104 \| seconds 11.1` |
| 01:05:49 | instrument, branch | `FAILING HITS: 5 \| by class: {'NEW': 5} \| T1 0 T2 5 \| messages 1 \| peak RSS bytes 486965248 \| seconds 10.2` |
| about 01:06 | contain_7060.py 7 9 13 15 43 (re-run after slip 4) | exit 0; five rows `wholly inside True` |
| about 01:06 | `cp` the lead's copy; `shasum`; `diff` | `cp=0`; `9f5cafa5…`; `diff_exit=1` (M line plus one comment line) |
| 01:06:52 | run_lead_7060.py | `exit 0 fails.pkl existed True exists now False` |
| about 01:07 | `shasum` and `cmp` against the lead's lead-screen-branch.txt | both `fdf1766e…8132`; `cmp=0` |
| about 01:08 | `git -C "<H>" cat-file -e 39432d8cf…`; `cat-file -t` MN | `cat_file_exit=0`; `commit` |
| about 01:08 | moved_main_7060.py 39432d8cf… | exit 0; item 6 |
| about 01:08 | `git -C "<H>" grep` at 39432d8cf over tools/landing for numbering forms | no output, `pipestatus=1 0` |
| about 01:09 | difflib over R1's and the head's record (in memory) | `lines 115 115`; four one-line replaces at 3, 55, 96, 115 (1131→1154, 85→214, 197→238, 278→279) |
| 01:09:52 | `git -C WT7028 rev-parse HEAD`; `status --porcelain` counted | `0425d03853b0f0472635645d559519f746e45e30`; `porcelain lines 0` |

End rows:

| UTC | command | result |
|---|---|---|
| 01:12:50 | instrument on this report's first draft (`--textfile W/7060/FINAL.md --json W/7060/screen/final-draft1.json`) | `FAILING HITS: 9 \| by class: {'NEW': 6, 'PRIOR': 3} \| T1 0 T2 9 \| messages 0 \| peak RSS bytes 396066816 \| seconds 4.5`; each NEW row re-worded in my own words |
| 01:14:10 | the same on the re-worded draft (`final-draft2.json`) | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0 \| peak RSS bytes 433520640 \| seconds 4.1` |
| 01:14:53 | `git -C "<H>" ls-remote origin refs/heads/main`; branch `rev-parse`; WT7028 `rev-parse HEAD` and porcelain count; GATE-ACTIVE | `39432d8cf3698e2c5c53c455cf8a6389da70b460`; `0425d03853b0f0472635645d559519f746e45e30`; `0425d03853b0f0472635645d559519f746e45e30`, `porcelain lines 0`; absent |
| 01:15:07 | `rm -r W/7060/scratch`; `ls W/7060`; search for fails.pkl and caches under W/7060 | `rm=0`; no scratch listed; `fails.pkl under W/7060 []`, `pycache dirs []` |

## Slips, disclosed

1. Every script and file I wrote outside git was written by a Python program that the shell fed to `python3 -I -` through a here-document; my first extraction call also carried an empty here-document to /dev/null by mistake. The brief asks that files be written with Python and never with shell here-documents: the files were written by Python, but the programs reached Python through here-documents. My first extraction program was run that way without being saved under W/7060/scripts/ (it only wrote the three scratch files named in the commands table).
2. A search of DECISIONS.md by entry time printed the first 140 characters of twelve matching lines to my terminal; one of them holds a real person's address-shaped string (the class only; not copied anywhere, and not a fictional-range value). My later reads of DECISIONS.md lines 18-20, 46-54 and 120-169 also showed entries the brief does not name (2026-11-01 12:55 IST; 2026-10-31 22:21, 22:03 and 20:45 IST; 2026-10-29 08:25Z and 07:42Z). Nothing rests on them except A3's figure of 25 rows seated, taken from the 08:25Z entry; A3 is advisory and holds on the 07:35Z entry (named in the brief) alone.
3. To judge A2 I printed, to my terminal only, the 20 short runs of the record that also occur in V, and R1's four changed lines; none is copied into any file.
4. contain_7060.py's first run counted a leading space as part of the two blockquote runs and printed `wholly inside False` for :13 and :15; I added whitespace trimming and re-ran; the corrected run overwrote W/7060/screen/contain.txt (my own output).
5. I read exchange/THE_HANDOFF.md §8 through H at M (a repository object outside the brief's admitted list) at about 00:55Z, as my standing instruction asks, after my first commands rather than before them.
6. Some read-only display calls joined commands with `;`; no exit status was taken through a pipe without `pipestatus`, and none wrote anything outside W/7060.

## Screen of this report

`python3 -I -B W/6509/scripts/r241_6509.py "<H>" 0425d03853b0f0472635645d559519f746e45e30 --textfile W/7060/FINAL.md --json W/7060/screen/final-draft3.json`, on this file with every section filled except this paragraph's result: `FAILING HITS: 2 | by class: {'PRIOR': 2} | T1 0 T2 2 | messages 0 | peak RSS bytes 397656064 | seconds 13.9` (01:15:47Z), so **NEW 0**; the two PRIOR rows are `FINAL.md:57` len 25 (25), a Markdown table header over two rows, one main rulings file, and `FINAL.md:153` len 33 (32), a phrase of my reserved-list bullet that also stands in two main rulings files. The first draft gave NEW 6 (W/7060/screen/final-draft1.txt): runs in my item-4 bullets for 321, 323, 324 and the reserved list, each naming D, and one in A6 naming the A44 file; I located them by column offsets only (W/7060/scripts/locate_7060.py, which prints offsets, never text) and re-worded each in my own words. PRIOR rows are text already on main, never blocking.

The closed file is screened once more into W/7060/screen/final.json, and that result line is recorded in W/7060/COMPLETION.json as `final_screen`. Lines of this file holding any of the three home or temporary prefixes the brief names: 0 (counted by Python on the closed file; also in COMPLETION.json).

SAFE
