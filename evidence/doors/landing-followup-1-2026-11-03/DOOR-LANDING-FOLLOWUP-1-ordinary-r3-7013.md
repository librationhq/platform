*Saved verbatim from the report of door 7013 on LANDING-FOLLOWUP-1; nothing below this line is added or removed.*

#7013 — DOOR (ordinary vantage): the landing engine's follow-up, all three rounds, at `7390939a7` over main `964299d78` (item engine-followup)

Worker 7013, a door of the ordinary vantage (Opus 5.5, extra-high), stream L under root 6319. I built none of this unit and judged no round of it or of the engine; I am none of the makers, prechecks or doors the brief names. Names as in the brief: H = the hand's checkout (git objects only; never written, never fetched), M = `964299d78c11338a511fc40f236834f342b7ef0b`, the head = `7390939a7698ccd4c2f719c4c12e6a4bfcc38256`, R2H = `a3a81404f11ceed7da4e1c6f7b91e3df4800ed75`, MT = the maker's worktree, T, S1 and S2 = my detached worktrees at the head (GATE-ACTIVE stood when I queued the sabotages, so all twelve ran in S1; S2 was made at 04:39:57Z, once it was gone, for the two probe-under-sabotage runs; S3 and S4 were never made). Times are UTC from the system clock.

- Brief: `shasum -a 256 W/7013/BRIEF.md` → `891f2ca8cab44cf2c37dd49f8f34c7a24324e908d5765de9ae0cef953acd3500` (equal to the workflow's value). Read whole.
- Clock: W/7013/STARTED reads `2026-10-29T04:09:15.386529+00:00` (written by my first command; it did not exist). Mandatory stop 05:39:15Z.
- Subject: `git -C "$H" rev-parse refs/heads/claude/engine-followup-7008` → `7390939a7698ccd4c2f719c4c12e6a4bfcc38256` (04:09:17Z). `git -C MT rev-parse HEAD` → the same; `git -C MT status --porcelain | wc -l` → `0`.
- Main at the start: `git -C "$H" ls-remote origin refs/heads/main` → `964299d78c11338a511fc40f236834f342b7ef0b	refs/heads/main` (04:09:17Z). At the end: see item 7(d).
- The Test rule's event checks: `STREAMS/GATE-ACTIVE` existed at 04:09:17Z and at every read until 04:35:51Z (N9's log), and was gone at 04:36:58Z; the oracle check printed `2` before my runs until 04:28Z, then `1`, then `0` (root's oracle on main), recorded by my runner and driver in each log. Every run of mine was a targeted run of one module or one probe module, which proceeds under both; I began no heavy step (no Linux run, no group run), so I waited on neither.
- Evidence: W/7013/evidence/ (probe/ with its two probe modules and the texts they rendered under probe/out/, sab/, entry-2e.txt, probe-under-*.txt), W/7013/logs/ (each run's log, runs.tsv), W/7013/screen/, W/7013/scripts/.

## Verdict in one paragraph

B1 is **CURED** at its root over every population I could build: through the real `record_facts` and the real `dry`, 93 carried-report rows across nine variants (every kind the engine classes, every last line, both lanes) and five held reports of every kind were named, retold or quoted exactly where each text says, with the doors counted as doors only and no held word in any text (item 1). Every sentence round 3 changed is true over its whole population (item 2); G guards every message the engine writes, and passes the three real engine-generated code messages in H's objects (item 3); the documented flow runs end to end on the fixture with a typed tip and with `tip = "self"` (item 5); every earlier blocking class stays closed (item 8). I found no supported behaviour or security defect. Three of my twelve whole-module sabotages found witness gaps (N5: the writer's kind; N6: "one line break at most"; N10: `unquoted` over a non-door heading), each with the code at the head right, and the sweep found three misleading but true wordings; each is advisory under the door rule, with the cure I would accept. V.6 is not established (owed to root).

## Item 1 — B1, cured at its root, over every population

Probe: W/7013/evidence/probe/probe_b1_7013.py (new; its fixture use follows W/7008's probe), nine tests, each a fresh fixture, each running the real `dry` with `texts.generate` wrapped (never mocked), so every text comes from the real `record_facts`. Run (the probe's final form, its kind words from its own table): `python3 -I W/7013/scripts/run_7013.py probe-b1-r3 T python3 -P -m unittest probe_b1_7013.Probe.test_vB_dot … test_vH_held` (cwd T, `PYTHONPATH=T:W/7013/evidence/probe`, 04:36:58Z) → `probe-b1-r3 exit 0 wall 16.1s oracle 0 agents 2 gate-active False`, `Ran 9 tests in 15.946s`, `OK`; every variant printed `ALL ROWS OK: True`; `grep -c "=NO"` over the log → `0`, rows `93` (the same at 04:15:57Z, probe-b1-r2, with the kind words read from `texts.WRITER`). Again under `/opt/homebrew/bin/python3.12` for vO, vH and vL (04:25:33Z, `probe-b1-py312 exit 0 wall 6.7s`): `Ran 3 tests in 6.497s`, `OK`, each `ALL ROWS OK: True`.

(a) The variants. vB: a door, a `REVIEW-` report meeting the reviewer rule (carry.py:80-82), an investigator's and a maker's, each REFUSED with a `**B1.` heading; vC: the same four with a CI-form `**B1 — <words>.` heading wrapped after its full stop; vN: the same four REFUSED with no B heading; vX: the same four ending `REPORT-ONLY` (holding a bold B run), four ending `REFUSED.`, four ending SAFE; vO: a lane whose only refusals are non-door (the fixture's REFUSED door rewritten SAFE and re-pinned; a review with no B, an investigator with a CI-form B, a maker with a dot-form B); vL: a review's and a maker's heading each over 240 characters holding the fixture's home path; vK and vK2: the code lane's final maker ending REFUSED with and without a B heading; vH: held under `not_carried` a review, an investigator, a maker and a door, each REFUSED with markers in heading and body, plus the decision's own door report (door 5001 round 2) held, beside a carried non-door refusal and a carried CI-form door refusal. The fixture's own lane rides along in each (a door REFUSED with a wrapped dot-form B, two SAFE doors, a maker's ending neither word, an investigator's `REPORT-ONLY` with a heading over 240 characters).

(b) The assertions, per carried report, for the message, the banner, the wrapped banner (`banner-wrapped.txt`, joined) and the log entry. A report ending exactly REFUSED: in the message its line stands in the doors list if it is a door's and in the others paragraph otherwise, naming its writer's kind (`WRITER`), with every B heading quoted or, holding none, its heading (cut as `door_line` cuts) and `: REFUSED` and `NO_B`; in each banner form it is named, retold or quoted, and a non-door one stands after the label `THE OTHER CARRIED REPORTS THAT END REFUSED.` with its kind word; in the entry it is named in a clause that says "own words" if it has a B heading and "retold by heading and last line" if not (the entry speaks of the message). A report not ending exactly REFUSED: never in the others paragraph, the banner or the entry's refusal sentence. For every report: no line or banner retelling calls a non-door report a door's; no QZ marker of its heading or B headings in any README. Per variant: the message's and the banner's door count equal to the carried door reports; every held marker absent from all nine texts.

| kind | last line | place | B form | variants | reports | rows not ok |
|---|---|---|---|---|---|---|
| door | `REFUSED` | records | CI | vC, vH | 2 | 0 |
| door | `REFUSED` | records | dot | vB, vC, vH, vK, vK2, vL, vN, vX | 9 | 0 |
| door | `REFUSED` | records | none | vN | 1 | 0 |
| door | `REFUSED.` | records | none | vX | 1 | 0 |
| door | `REPORT-ONLY` | records | dot | vX | 1 | 0 |
| door | `SAFE` | code (signing door) | none | all nine | 9 | 0 |
| door | `SAFE` | records | none | all nine | 19 | 0 |
| reviewer | `REFUSED` | records | CI / dot / none | vC / vB / vH, vL, vN, vO | 1 / 1 / 4 | 0 |
| reviewer | `REFUSED.` / `REPORT-ONLY` / `SAFE` | records | none / dot / none | vX | 1 / 1 / 1 | 0 |
| investigator | `REFUSED` | records | CI / dot / none | vC, vO / vB / vN | 2 / 1 / 1 | 0 |
| investigator | `REFUSED.` / `SAFE` | records | none | vX | 1 / 1 | 0 |
| investigator | `REPORT-ONLY` | records | dot / none | vX / all nine | 1 / 9 | 0 |
| maker | `REFUSED` | code (final maker) | dot / none | vK / vK2 | 1 / 1 | 0 |
| maker | `REFUSED` | records | CI / dot / none | vC / vB, vO / vL, vN | 1 / 2 / 2 | 0 |
| maker | `REFUSED.` / `REPORT-ONLY` / `SAFE` | records | none / dot / none | vX | 1 / 1 / 1 | 0 |
| maker | neither word (`Tip, not pushed: …`) | code / records | none | 7 / 9 variants | 7 / 9 | 0 |
| held (vH): one REFUSED report of each kind, plus the decision's door report | — | `not_carried` | dot / none / CI / dot / — | vH | 5 | 0 (`held markers 9 absent from all 9 texts: True`; each held REFUSED `named not quoted: True` in message, banner and entry) |

Door counts (message / banner / carried door reports), e.g. `vO … door count: carried door reports 4 | message says 4 | banner says 4`, `vX … 7 | 7 | 7`; every variant equal. vL: `home path in any text: False | <HOME> in message others lines: 2 | cut with …: 2`.

The probe judges something: W/7013/evidence/probe-under-N5.txt and probe-under-R2H-texts.txt (below, after item 4) run the same probe with every kind named "door" and with R2H's texts.py in place.

Sentence by sentence, does the wording state the population the code acts on:
- `door_count` (texts.py:181-200, both forms): counts `fx["doors"]` (kind door, both lanes) against those plus held `DOOR-` names; its bare clause now names `bare`, carried door reports only (:168-169), "retold by heading and last line", which the doors list (:503) and the banner (:588-597) do. Its docstring's "A carried report that is not a door's is not in this count (`others`)" is true. TRUE. One placement is misleading (A3): its held clause (:194-195) names held REFUSED reports of every kind inside "The doors." sentence.
- The message's doors label and others label (:501-507): "cut at 240 characters" matches `door_line` :138 (cut at the last space within 240, marked " …"); "a home path in any of them written `<HOME>`" matches the redaction of heading, last line and B headings (carry.py:91-92). TRUE (vL).
- The banner's `refused` list (:573) and others block (:589-597): doors ending REFUSED, then `others`, the label before the first of them. TRUE.
- `refusal_sentence` (:203-225): `told` = carried doors ending REFUSED + `others`; quoted = those with B, bare = those without, each named. TRUE (vO's entry: the investigator and maker named as quoted, the review as retold).
- `record_facts`' docstring (:154-161): each population named as the code builds it. TRUE.
- `door_line` with `WRITER` (:129-144): a kind outside `WRITER` would print "maker" (`WRITER.get(rp["kind"], "maker")`, :135), but `carry.report` makes only the four kinds (carry.py:79-80) and the placeholder is a door, so the default is never reached. TRUE; wording of "its first read" for a non-door writer is A4.
- `lane_counts`' reviewer branch (:240-245): it counts N door, M maker or investigator and K independent review, taking `dd` and `dr` by `group` and `dm` as the rest. TRUE (F3: `7 reports, 4 door, 2 maker or investigator and 1 independent review, of the 9 other reports`, my tally 7 / 4 / 2 / 1 / 9).
- CATALOGUE_MAP.md:257: each clause matches the above and names the B witness first. TRUE.

(c) The sweep. I re-read every generated sentence in texts.py and carry.py that says what the texts do with a population of reports (counted, carried, held, quoted, retold, named, given an ending) against W/7008/evidence/universals.tsv's 85 rows. Missed or marked true over too narrow a reading:
- row 52 (`texts.py:195`, "the words make no door claim"): literally true, but the clause sits in the doors sentence, so held review, investigator and maker reports are listed among door figures (vH: `the doors count sentence names held non-door reports: ['REVIEW-FX1-vH-5130.md', 'INV-FX1-vH-5131.md', 'M-FX1-vH-5132-report.md']`). A3.
- row 48 (`door_line`): "its first read" now also labels a maker's or investigator's report whose name carries no round (A4).
- `NO_B` (:151) as the others line uses it: a CI-form heading whose words wrap twice before the full stop is not matched, and the line then says the report holds no such heading (my P5 edge: `B headings quoted: 0 [] | NO_B in its line: True`). A5.
No other miss; no sentence false.

(d) The end-to-end shape. H's REC folder (`exchange/session-2026-10-11-claude/`, names only, none read): `REC .md files 1290 {'maker': 847, 'door': 332, 'investigator': 47, 'reviewer': 64}` by the engine's own name rule; the head's manifests name `56 DOOR`, `8 INV`, `42 M`, `2 REVIEW` and `1 STATE` paths (`git grep -h -o` over `tools/landing/manifests/*.toml` at the head). `carry.report` (carry.py:70-93) classes them and `GROUPS` (carry.py:107) files the non-door ones under the reviewer and maker directories of the records lane, so a records lane holding non-door reports is the ordinary shape (F3 and vH carried one review, one investigator and one maker in the records lane through `dry`, `run` and `records`). Whether any real one ends exactly REFUSED was not read.

**B1: CURED.** Evidence: the matrix above (0 of 93 carried rows and 0 of 5 held rows not ok), N1-N3 below (each sabotage of the cure's three actions turns the B witness red), and probe-under-R2H-texts (B1's state reproduced by the same probe at R2H's texts.py).

## Item 2 — every generated sentence and every changed text states only measured facts

Round 3's sentences re-judged; rounds 1-2's spot-checked against 7003's item 1 table (W/7003/FINAL.md :18-71): the rows it marked true that round 3 did not touch (`SAVED`, `not_carried`, the redaction sentence, the README count, the law-list label) still read the same code at the head (`git diff a3a81404f 7390939a7` leaves those lines alone). "Blocks" applies the door rule (a false text into append-only history).

| site (head) | the sentence | its population | judgment | blocks |
|---|---|---|---|---|
| texts.py:177-178 `SAVED`, `LATER` | counted: the reports the hand saved and the manifest names as of the commit; "a report written after this commit, such as the CI door's review of this pull request, is not counted" | every report on the unit; a carried `DOOR-CI-<pr>-libration-door.md` of an earlier PR is kind door (carry.py:79) and counted among the carried doors, which `LATER` no longer seems to deny (7003's A1 cured) | true | no |
| texts.py:181-200 `door_count`, message form | "N door reports carried, of the M door reports …; of the carried, …" | carried doors both lanes (signing door included) + held `DOOR-` names | true (F3: `5 door reports carried, of the 6 door reports`; my tally 5 + 1 held) | no |
| texts.py:191 banner form | "N carried door reports read it, of the M …" | the same | true (F3: `5 carried door reports read it, of the 6 door reports`) | no |
| texts.py:194-195 held clause | "`x`, not carried, ends REFUSED and is not quoted" | held reports of any kind | true; placement inside the doors sentence misleading (A3) | no |
| texts.py:196-197 held-door clause | a held door report's ending is given only where it is REFUSED | held `DOOR-` reports | true | no |
| texts.py:198-199 bare clause | "`x` ends REFUSED with no … heading, retold by heading and last line" | carried door reports ending REFUSED with no B (`bare`) | true (vN: the bare door's line holds its heading and `NO_B`) | no |
| texts.py:213-225 `refusal_sentence` | law list claim; "no carried report ends REFUSED"; quoted, named; retold, named; held, named | every carried REFUSED of any kind, both lanes; held REFUSED | true (item 1; vO; vH) | no |
| texts.py:242-245, :262-263 `lane_counts` kinds | "N door, M maker or investigator and K independent review, of the T other reports …" | the records lane by `group`; T = lane + held | true (F3 7 / 4 / 2 / 1 / 9; vH 6 / 3 / 2 / 1 / 11) | no |
| texts.py:265-266 the threshold clause | each part under the threshold unless one file over it alone | every part | true (`carry.lanes` splits, carry.py:131; `size_line` refuses a failed split) | no |
| texts.py:501-502 doors label | "(cut at 240 characters) …, a home path in any of them written `<HOME>`" | every carried door report | true (vL) | no |
| texts.py:504-507 others label and lines | each carried non-door report ending REFUSED, by its writer's kind, heading (cut at 240) and last line, its B headings | `others` | true (item 1); "its first read" for a maker (A4); `NO_B` after a twice-wrapped CI heading (A5) | no |
| texts.py:576-606 five banner labels | "…, IN THE HAND'S WORDS." (and ", THEN AS MEASURED." only where `invariants(f)` follows) | the substance fields the hand typed; `invariants` the engine's | true; no reader outside texts.py (below) | no |
| texts.py:591 `THE OTHER CARRIED REPORTS THAT END REFUSED.` | introduces the others block | `others` | true | no |
| texts.py:600-604 banner lane sentence | "the records lane carries N reports of the T other reports …, and `x` … not carried" | lane + held | true (F3 `7 reports of the 9 other reports`) | no |
| texts.py:295 `RECORDS_STATEMENT` | the records basis, main's words (E) | what ruling 279 decides | true: ruling 279's line at M (`exchange/RULINGS_2026-10-14.md:9`, read, not quoted) selects the two-lane option, which the statement restates in the engine's words | no |
| texts.py:387-389 id refusal | "(a capital A or R and a number from 1 to 99 with no leading zero)" | `ADVISORY_ID` = `[AR][1-9][0-9]?` fullmatch (:365) | exact | no (operator line) |
| texts.py:379, :387, register :2246 | "before the decision's route reads its report" | per decision, the id test (:386-389) precedes `show`/the hand read (:391-393) and the held route (:407-415) | true of the order kept; earlier reads (input checks, `record_facts`) are not the decision's route | no |
| carry.py:367-383 `size_line` | under the threshold ", under it"; over it with one file and within the cap "…, which no split makes smaller, and within that cap"; over the cap the remainder clause | every records part (one file); the code PR refuses over the threshold | true on all three sides; ruling 290's line at M (`:43`, read, not quoted) makes the remainder the over-cap case | no |
| `__init__.py:5-7`, carry.py:1-3, :20-22 | one file over the threshold is let through, ruling 290's remainder only over the cap | `size_line` | true | no (docstrings) |
| texts.py:311 records basis, the records message (:689-700) and the records entry (:669-677) | the basis (ruling 279); "N reports the hand saved for this unit"; "N reports on X, after its code landing" | E9(c): the basis line states the ruling; the part's own sentences name what this part carries | true; the records PR's texts carry no pointer to held reports (A8) | no |
| `carry.readme` (carry.py:224-235) | code README "Of the T other reports …, R follow … and H named in the landing message are not carried"; records README "N reports on X …" | lane + held; the part | true (vH: `Of the 11 other reports …, 6 follow in the records lane and 5 named in the landing message are not carried`; 6 + 5 = 11) | no |

(a) The counts, over every branch `every_text` renders: 7012 check 10 rendered 133 texts at this head (W/7012/evidence/rendered/head/); the branches that carry the new code (`others`, `others-bare`, `no-refusal`, `message-one-file`, `message-remainder`) render through the real `record_facts` (7012 check 12(d)). My own tallies (F3, vH, every item 1 variant's door count) equal every count sentence. `not_carried` with nothing held says "Every report … is carried, in one lane or the other", true because a saved report matching the manifest's globs that is neither carried nor named refuses (`test_a_report_saved_and_neither_carried_nor_named_refuses`).

(b) The entry's law-list claim (must (c)). `named_rulings` (texts.py:472-481) reads `unquoted` text, and `unquoted` (:628-634) takes out every carried report's heading, its 240-cut form and its B headings, of any kind, so the others paragraph and the banner's others block add no ruling the law list must carry and none the claim hides; the others label, `NO_B`, `B_HEAD` and the kind words cite no ruling. WG1's witness (:2554) reads every cited ruling in every rendered message with its own pattern, `(rulings N M …)` whole. True of every generated form W/6596/FINAL.md A6 names that I re-read; N3's and S2's reds (7012 check 11) show the witnesses bite.

(c) E. The statement restates ruling 279's decision (above). E9(c) (W/STREAMS/launch-20261026b/engine-rulings.txt, read) leaves "what was carried" to the records paragraph and the Not carried list; those are in the code landing's message and entry (F3; vH), and the records message's own words name only the files of its part, so no records text claims every report was carried. E's witness (:2424) pins main's literal and renders it under both size lines: since the settled decision is "main's statement, kept", pinning main's bytes is the right witness; SE (7012 check 11) turns it red.

(d) X. Each change against its code: the table above. The five banner labels: `git -C "$H" grep -n -E "UNIT'S OWN WORDS|AS THE CODE NAMES IT|THE CHECKER MOVES|WHAT IT IS,|WHAT IT DOES NOT DO|WHAT DOES NOT CHANGE|IN THE HAND'S WORDS|THE OTHER CARRIED REPORTS|THE MERGE," 7390939a7 -- evals tools scripts .github` printed only texts.py:576, :577, :579, :587, :591, :606 and the unrelated docstring `tools/door.py:121` (`rc=0`); `write.py`'s only banner check is the head line (`write.py:90-91`). CATALOGUE_MAP.md:11 (fourteen rows listed, the banner named; 7012's recount `implemented 116: witnessed 91, none 25`), :232 (the id refusal and its test named) and :257 (item 1): true.

(e) The register entry (`exchange/CHECKER_CHANGES.md:2240-2260` at the head), read whole. W/7013/scripts/entry_7013.py (W/7013/evidence/entry-2e.txt): `tests head 117 M 94 R2H 111 | new over M 23 removed over M 0 | new over R2H 6 removed over R2H 0`; `entry names added 23 distinct 23 | each at head True | each absent at M True | equal to head-M True`; of the five tests it names as strengthened, four stand at M and `test_the_citation_class_passes_a_cited_ruling_and_no_sentence_around_one` is new in this unit and strengthened in round 3 (named under both, correctly). The five whole-word verdict words are all `REFUSED`, each after "ends" or "where it is" in a sentence describing what the engine does with a report that ends so ("when no carried report ends", "names every carried report that ends", "each not-carried report that ends", "every carried report that ends", "given only where it is"): none names a door's verdict. It names no door and no count of reports. Every `path:line` it gives (`exchange/RULINGS_2026-10-11.md:29`) is ruling 241's line (7012 check 5). Each bullet is true of the three rounds as I measured them (items 1-5); the provisional heading and its R1f date are not findings.

(f) Comments and docstrings round 3 added or changed. `__main__.py:87-88` and `:216` name door 7004's advisory: main's engine names doors and findings in its comments throughout (`6459 R6`, `6476 B3`, `door 5146's B5`), and neither names a campaign location, so this is main's form, not 6571's A3 or 7003's A8 class; both are true of the code beside them. carry.py's module docstring (:1-3) and the reserve comment (:20-22): true (above). carry.py:85-87's comment: true of the match (item 6(b)). The corpus witness's docstring (module :2536-2542): names the four shapes it does not check and says the instrument stays the screen of record; no `W/` location (`git grep -n -E '(^|[^A-Za-z0-9])W/[0-9]{4}'` over the module: the maker printed nothing; my read of :2535-2553 agrees). The network witness's `allow` reason for `("gate.py", "gate")` (module :747-748): true, gate.py:163 runs the merged tree's `scripts/land.sh`. `WRITER`'s comment (:128), `door_line`'s, `record_facts`', `door_count`'s, `refusal_sentence`'s and `banner_text`'s docstrings: true (item 1).

## Item 3 — G, the guard over every generated message

(a) Every route. `one_pass` guards the code message (`__main__.py:89`) before writing it (:91) and before `basis_reads` (:92); `land` runs `one_pass` once for `dry` and twice for `run` (the temporary pass at :139, then the real one in the clone at :162), and `run` stamps `sha256(res["real"]["land-msg.txt"])`, the text the real pass guarded (:168-169). `gate` refuses unless the message file's sha256 equals that stamp (gate.py:145-146) before land.sh (:163). `records` guards each records message (:216) before writing it (:218-219), on both of its passes (the loop at :205). The banner and the code entry reach `pii` in `write.write` (write.py:102-104); the carried files and every README pass `carry.guard` in `put` (carry.py:285). One generated text has neither: the records log entry, appended by `write.append_entry` (write.py:132-134) from `__main__.py:212`, with only `guard_name` (texts.py:676); that route is unchanged since M (`write.append_entry` AST-equal at M and the head), though round 1 re-worded the entry's fixed words; its variable words (title, id) pass `pii` in the code landing's banner; A7.

(b) A lawful message is not refused. In T, W/7013/scripts/guard_final_7013.py (copied from guard_final_7012.py, with an optional key) over each message written to W/7013/scratch/ from `git -C "$H" log -1 --format=%B <c>` (never printed), key `land-msg.txt`, `PYTHONPATH=T`:
- `e8f0f0e6b bytes 25254: carry.guard: passes` (#345, LANDING-ENGINE);
- `964299d78 bytes 12825: carry.guard: passes` (#346, LIVING-LOOP-CLOCK);
- `48cb64c56 bytes 20521: carry.guard: passes` (#347's head, K1-NATIVE-REFUSAL).
This is not V.6 and settles nothing about the records renders.

(c) The witness (:2385). The marker sits in a SAFE door's CI-form B heading wrapped after its full stop, so the carried file holds it split and only the joined quote in the message holds the flagged form; the spy delegates to the tree's real module. A guard over the raw carried bytes, or over another text key that holds no quote of a SAFE door's B heading (the banner retells refusals only), would not refuse, and the test's `refuses("dry", "… for land-msg.txt")` would fail; the refusal fragment also names the key. `assertNotIn("QZWRAP", line)` shows the line prints no value. N7 below turns it red.

## Item 4 — the witnesses bite at whole-module scope: the sabotages 7012 did not run

Driver: W/7013/scripts/sab_whole_7013.py (copied from W/7012's, re-pointed to 7013; no other change), batch W/7013/scripts/sab_batch_7013.sh, spec W/7013/scripts/sab_spec_7013.json written by W/7013/scripts/mkspec_7013.py, which first confirmed each anchor occurs once at the head (`all once`). No sabotage text was ever a process argument. GATE-ACTIVE stood when I queued them, so all twelve ran one after another in S1 only (`nohup …/sab_batch_7013.sh S1 N1 … N12 &`, 04:11:21Z); it was gone by 04:36:58Z and the last runs stayed in S1 as queued. Every run: the whole module under `python3` 3.14.3, GATE-ACTIVE and the oracle count recorded in its first line, then `restored …: … equal True` and `porcelain empty True`. Evidence: W/7013/evidence/sab/sab-N<k>.txt.

| label | site | every test that went red | `Ran` / result | end-to-end red | restore | signal or gap |
|---|---|---|---|---|---|---|
| N1 | texts.py:507 | `test_every_carried_refusal_the_texts_name_is_retold_or_quoted_where_they_say_so` | `Ran 117 tests in 196.567s` / `FAILED (failures=1)` | no | equal True; porcelain empty True | signal |
| N2 | texts.py:573 | `test_every_carried_refusal_the_texts_name_is_retold_or_quoted_where_they_say_so` | `Ran 117 tests in 186.987s` / `FAILED (failures=1)` | no | equal True; porcelain empty True | signal |
| N3 | texts.py:211 | `test_every_carried_refusal_the_texts_name_is_retold_or_quoted_where_they_say_so` | `Ran 117 tests in 159.191s` / `FAILED (failures=1)` | no | equal True; porcelain empty True | signal |
| N4 | texts.py:244-245 | `test_every_generated_text_copies_no_ruling_in_its_own_words` | `Ran 117 tests in 161.609s` / `FAILED (failures=1)` | no | equal True; porcelain empty True | signal |
| N5 | texts.py:129 | none | `Ran 117 tests in 160.487s` / `OK` | no | equal True; porcelain empty True | **gap** |
| N6 | carry.py:88 | none | `Ran 117 tests in 156.362s` / `OK` | no | equal True; porcelain empty True | **gap** |
| N7 | `__main__.py:89` | `test_the_code_message_passes_the_trees_person_data_guard_before_it_is_written` | `Ran 117 tests in 150.750s` / `FAILED (failures=1)` | no | equal True; porcelain empty True | signal |
| N8 | `__main__.py:216` | `test_dry_then_run_then_records_lands_the_fixture_staged_and_every_text_generated` (case="the tree's person-data guard reads the records message before it is written"); `test_dry_then_run_then_records_lands_the_fixture_staged_and_every_text_generated` (case="the run's manifest, naming its signing door, with no copy on main (a typed tip)") | `Ran 117 tests in 145.821s` / `FAILED (failures=2)` | yes | equal True; porcelain empty True | signal |
| N9 | carry.py:380-381 | `test_an_oversized_records_lane_splits_under_the_threshold_and_a_failed_split_refuses` | `Ran 117 tests in 146.575s` / `FAILED (failures=1)` | no | equal True; porcelain empty True | signal |
| N10 | texts.py:630 | none | `Ran 117 tests in 156.071s` / `OK` | no | equal True; porcelain empty True | **gap** |
| N11 | module :747-748 | `test_every_network_read_the_engine_makes_is_named_in_its_manifest` | `Ran 117 tests in 161.251s` / `FAILED (failures=1)` | no | equal True; porcelain empty True | signal |
| N12 | texts.py:576 | `test_each_banner_label_that_opens_the_hands_words_says_so` | `Ran 117 tests in 152.392s` / `FAILED (failures=1)` | no | equal True; porcelain empty True | signal |

Each sabotage's one-line diff (described here, never passed to a process):
- N1 texts.py:507: `if fx["others"]` → `if False`.
- N2 texts.py:573: `+ fx["others"]` dropped from `refused`.
- N3 texts.py:211: `+ fx["others"]` dropped from `told`.
- N4 texts.py:244-245: `kinds` put back to R2H's form, `{fmt(dd)} door{rv(dr)} and {fmt(dm)} maker or investigator`.
- N5 texts.py:129: every value of `WRITER` made "door".
- N6 carry.py:88: the CI form's `(?:\n[^*\n]+?)?` made `(?:\n[^*\n]+?)*`.
- N7 `__main__.py:89`: the code-message guard replaced by `pass` (the records guard kept).
- N8 `__main__.py:216`: the records-message guard replaced by `pass` (the code guard kept).
- N9 carry.py:380-381: the under-cap branch removed, so a one-file part under the cap is called the remainder (R2H's words).
- N10 texts.py:630: `unquoted` loops over door reports only, leaving a non-door report's heading in.
- N11 module :747-748: the `("gate.py", "gate")` entry removed from `allow`.
- N12 texts.py:576: the first banner label put back to R2H's `WHAT IT IS, IN THE UNIT'S OWN WORDS.`

Classed under the door rule: nine have signal; N5, N6 and N10 are gaps in the module's witnesses, each over code that is right at the head (my probes show it for N5, and item 6(b) and item 2(b) for the behaviour N6 and N10 would change), so each is advisory (A1, A2, A9), as door 7003 classed S2. N4 is caught by the corpus witness, not by the B witness: R2H's reviewer form puts a 24-character run that a rulings file holds back into generated words, which is why the maker re-worded it.

The probe judges something (item 1): W/7013/scripts/probe_sab_7013.py (new) ran the item-1 probe's vO and vH in S1 under N5 and with R2H's texts.py in place, then restored and proved the restore.
GATE-ACTIVE was gone (04:39:57Z), so these ran in S2 (made then, detached at the head), the S1 batch still running:
- under N5 (every kind "door"), vO and vH: each non-door refusal row `msg=NO ban=NO wrap=NO ent=ok notdoor=NO readme=ok` (e.g. `| reviewer, 'REFUSED', records, none | … | REVIEW-FX1-vO-5102.md`); `vO … ALL ROWS OK: False`, `vH … ALL ROWS OK: False`; `restored tools/landing/texts.py: equal True`, `porcelain empty True` (W/7013/evidence/probe-under-N5.txt). The module stayed green under the same sabotage (N5), so the probe sees what the module does not (A1).
- with R2H's texts.py in place, vO and vN: every non-door refusal row `msg=NO ban=NO wrap=NO` (B1's state: named in the entry as retold, retold nowhere), e.g. `| reviewer, 'REFUSED', records, none | msg=NO ban=NO wrap=NO ent=ok notdoor=ok readme=ok | REVIEW-FX1-vN-5102.md`; `ALL ROWS OK: False` in both; restore `equal True`, `porcelain empty True` (W/7013/evidence/probe-under-R2H-texts.txt).

## Item 5 — the documented flow, end to end, executed for real on the fixture

(a) Probe W/7013/evidence/probe/probe_flow_7013.py (new; `flow` copied from W/7008's probe): `python3 -I W/7013/scripts/run_7013.py probe-flow T python3 -P -m unittest probe_flow_7013.Probe.test_F1_typed_tip … test_P5_wrapped_twice` (04:22:44Z) → `probe-flow exit 0 wall 29.7s oracle 2 agents 7 gate-active True`, `Ran 8 tests in 29.526s`, `OK`. Success lines, verbatim (root paths masked by the probe):
- F1, typed tip: `CHECK: every pre-merge refusal passed for FX-1 on main at b7ca57742; register entry 5 is next; nothing written`; `DRY RUN — nothing written in <clone>. Would insert 38 banner lines + 1 blank at fix_plan.md line 5, …`; `READY — FX-1 staged …; its diff, measured as the CI door measures it, is 14,848 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it`; `READY — records part 1 of 1 staged …; … is 10,126 bytes, … under it`.
- F2, `tip = "self"`, with a carried review ending REFUSED, a carried CI-form door refusal, a carried bare door refusal, a held investigator's refusal and the decision's door report held: the module's own self-tip test body (`test_a_self_tip_unit_lands_by_its_own_route_its_signing_door_named_only_before_run`, :1283), its `passes` wrapped to print: `DRY RUN — nothing written in <clone>. Would insert 51 banner lines …`; `READY — FX-1 staged …; … is 19,315 bytes, … under it`; `READY — records part 1 of 1 staged …; … is 13,939 bytes, … under it`; then `texts 19 | held words in any: False | QZFRHQZ (carried non-door refusal) in message and banner: True True`.
- F3, typed tip, the same mixed population: the three success lines (`READY … 16,406 bytes …`, `READY — records part 1 of 1 … 13,938 bytes …`); `my tally: lane 7 | held 2 | doors carried 5 | doors held 1 | records-lane doors 4 | reviews 1 | makers or investigators 2`; `message doors count: 5 door reports carried, of the 6 door reports`; `banner doors count: 5 carried door reports read it, of the 6 door reports`; `message records count: 7 reports, 4 door, 2 maker or investigator and 1 independent review, of the 9 other reports`; `banner lane count: 7 reports of the 9 other reports`; `records message count: 7 reports`; `held words in any of 19 texts: False | any carried heading marker in a README: False`; `run texts equal dry's (message, banner, entry): True`. Every count equals my tally.

(b) The records message parses where it must. `basis_reads` (`__main__.py:58-66`) runs the clone's own `evals/check_landing.py --message` on every message; F1-F3's READY lines mean it read exactly the one basis each time. At M, `check_landing.py` reads trailers only through `git interpret-trailers --parse` (`trailers`, :407-419; `normalise`, :422-436), i.e. from the message's last paragraph, and `read_basis` (:466-492) applies `BASIS_FORMS` (:241) to the `landing-basis` values found there. No line round 3 added can be read as a second basis: the others paragraph's lines open "Each carried report …" or "- `"; the banner labels are in the banner, not the message; the size line is a clause inside the records message's redaction paragraph; and `trailers(c, f)` stays the last paragraph (texts.py:539, :700). None can meet the digest-claim shape `carry.guard` refuses (carry.py:308, a line of 64 hex, two spaces and a path), since each opens with a letter, a dash or a backtick.

(c) The real flow on the real main: not established (V.6, the real-origin rule). I cloned nothing and ran no engine mode against a real origin.

## Item 6 — the routed advisories and the not-done list, driven

(a) 7003's A1-A12 and 7004's A1-A7, each against the head:

| advisory | disposition at the head | true? |
|---|---|---|
| 7003 A1 (`LATER`'s example) | cured at its one constant, texts.py:178, used by both doors-count forms | yes |
| 7003 A2 (PRIOR rows) | no change by design; 7012 check 10's 17 grouped rows are README table rule lines and the Landing-Basis prefix, both PRIOR | yes |
| 7003 A3 (must (c) unwitnessed) | WG1's witness; S2 red (7012 check 11) | yes |
| 7003 A4 (doors label) | texts.py:501-502 and the others label | yes |
| 7003 A5 (size line) | carry.py:380-381; witness the oversized-records test; N9 below | yes |
| 7003 A6 (id refusal words) | texts.py:388-389 | yes |
| 7003 A7 (map :11, :232, :257) | rewritten; true (item 2(d)) | yes |
| 7003 A8 (campaign locations in `r241_runs`' docstring) | re-worded; module :496-512 hold no `W/` (`grep -c "W/"` → `0`) | yes |
| 7003 A9 / should (f) | routed outside stream L; premise unchanged (item 6(c)) | yes |
| 7003 A10 (Z) | deferred by root | — |
| 7003 A11 (K1's manifest) | root's to bring up to date; no engine change needed | yes |
| 7003 A12 (fourth route) | WG2: `main-copy` subTests; SWG2 red (7012 check 11) | yes |
| 7004 A1 (records statement) | E: main's bytes restored (7012 check 2) | yes |
| 7004 A2 (message unguarded) | G (item 3) | yes |
| 7004 A3 (CI words wrapped before the full stop) | P: one line break; twice-wrapped still retold with `NO_B` (A5 below) | partly; advisory |
| 7004 A4 (corpus witness) | docstring names the four shapes and the instrument as the screen of record; renders the no-refusal clause and the carried-file header | yes |
| 7004 A5 ("before a report is read") | "before the decision's route reads its report" (item 2) | yes |
| 7004 A6 (computed program unread) | WG3; SWG3 red (7012 check 11); N11 below | yes |
| 7004 A7 (a disposition's words) | no change by design; no check reads a disposition; equal at M | yes |

6596's "No change by design" list: not re-read item by item (W/6596/FINAL.md not read whole; see Could not verify).

(b) P (carry.py:85-88), edges through `dry` (probe_flow_7013's P tests): `a spaces-only line inside the CI words | B headings quoted: 0 [] | NO_B in its line: True`; `a list marker, then a blank line inside the run | B headings quoted: 0 [] | NO_B in its line: True`; `CRLF line ends, the CI words wrapped once | B headings quoted: 1 [26] | NO_B in its line: False`; `a dash with no words | B headings quoted: 0 [] | NO_B in its line: True`; `the CI words wrapped twice before the full stop | B headings quoted: 0 [] | NO_B in its line: True`. The comment's "one line break at most … never across a blank one" is true (a spaces-only line counts as blank, as `(?!\n\s*\n)` treats it). `B_HEAD` stays true of what is matched; `NO_B` is true of the first four edges and misleading for the fifth (A5).

(c) Should (f). `carry.guard`, `carry.tree_pii_module` and `carry.identifiers` are AST-equal at M and the head (my check: `carry.guard AST equal M/head: True`, and the same for the other two), so round 3 changes nothing in the premise 7003 found true. G raises its weight: the guard now reads every generated message, so a hex-run false phone match in a message would refuse the landing. On the three real engine-generated code messages it refused none (item 3(b)).

(d) 7012's advisories. A1-A3 are answered in items 1-3 (A2: the differing definitions are those 7012 lists; I judged texts.py's whole round-3 diff, not only `__main__.py` and carry.py). A4 (round 3's commit messages name doors and labels): BRANCH-MESSAGE; on the engine route only the landing commit's message enters main, and the engine generates that message from the manifest and the carried reports, never from the branch's commit messages (`texts.message`, :484-540, reads none), so no generated text carries them. Not a finding. A5-A11: facts; none bears on a finding.

(e) The maker's "could not establish": V.6 stays open (owed to root). Whether a real CI door wraps its B heading's words before the full stop stays open; the two CI door reviews admitted to me (W/6319/ci-records-door-pr345-review.md, -pr346-review.md) hold no bold B run (`bold B runs 0` each, measured without printing text). "The sabotages ran at `dc4bee571`, not the final head": settled by 7012 check 11, which re-ran all fifteen at the head.

## Item 7 — the whole unit, read in full; compatibility; a moved main

(a) I read `git diff a3a81404f 7390939a7` for texts.py, carry.py, `__main__.py`, `__init__.py` hunk by hunk, the module's round-3 hunks (every removed line and the six new tests), the map's and the register's round-3 lines, and the head's texts.py :120-720, carry.py :1-130, :206-384, `__main__.py` :55-226 and gate.py :130-166 whole. Callers of each changed function at the head (`git grep -n -w`): `record_facts` (texts.py:196, :210, :257, :486, :571, :621; carry.py:224-225), `door_line` (:503, :507, :597, :643 — the last two in comments), `WRITER` (:135, :592; and `tools/landing/manifests/staging-1.toml:155`, a word in that manifest's prose), `refusal_sentence` (:624), `lane_counts` (:508, :624), `size_line` (`__main__.py:86`, :214), `door_count` (:501, :588), `banner_text` (:646). Every caller passes what the changed function now expects. No supported defect. I did not read rounds 1-2's hunks line by line; for those I rely on 7003's item 5 and 7012's checks.

(b) No assertion weakened. Round 3's removed module lines that held an assertion or an asserted literal, each with where the head asserts the same elements:
- the end-to-end records basis (`{texts.RECORDS_STATEMENT}`, R2H :881) → `{MAINS_RECORDS_STATEMENT}`, a literal of main's words (head :938): stronger (it no longer asserts the constant against itself);
- the id refusal's fragment (R2H :1429) → the full refusal line with "from 1 to 99 with no leading zero" (head :1492-1493), over four routes where R2H had three;
- `assertIn("ruling 290's remainder", carry.size_line(9_501, …))` (R2H :1537) → under the cap the new words asserted and `remainder`/`inability to judge` asserted absent, over the cap (800,001) the remainder clause and the inability sentence asserted (head :1608-1617): the behaviour moved by X, and both sides are now pinned;
- the five `LATER` literals and the two label literals (R2H :2180, :2205, :2208, :2292-2294, :2296) → the same literals with the new words (head :2260, :2285, :2288, :2493-2495, :2497);
- the entry's quoted clause (R2H :2233-2234) → the new clause naming `DOOR-FX1-a-5001.md` (head :2313-2314);
- `every_text`'s removed lines (R2H :373, :393) → the same dict plus `others`, and the size cases plus `one-file` (head :391, :439).
None removed; none weakened.

(c) The new tests are true witnesses. Each asserts its own check's words and goes red when that check alone is sabotaged: the B witness (N1, N2, N3; SB), the E witness (SE), the G witness (N7; SG), the P witness (SP), WG1's (S2), the banner-label test (N12); gaps N5, N6 and N10 (A1, A2, A9); strengthened: the decision-id test (SWG2), the network witness (SWG3, S7, N11), the oversized-records test (N9), the end-to-end test (SG, SE, N8), the corpus witness (SWG4, N4), the citation-class test (S8, S9). None passes vacuously: each asserts a non-empty rendered set or a refusal line (`refuses` asserts exit 1 and exactly one REFUSE line holding the fragment).

(d) Main at the end: `git -C "$H" ls-remote origin refs/heads/main` at 04:44:30Z → `964299d78c11338a511fc40f236834f342b7ef0b	refs/heads/main`, the value it read at my start: main did not move while I worked, so there is no merge-base, merge-tree or register-number fact to record for root (K1's PR #347 was still unmerged).

(e) Read whole: W/7013/BRIEF.md; W/7008/FINAL.md; W/7012/FINAL.md (in three parts: lines 1-75, 76-149, 150-398); the register entry; the round-3 engine diff; the parts of the head's engine files named in (a). Not read whole: W/7003/FINAL.md (read its headings, its B1 and its advisories A1-A12), W/7004/FINAL.md (headings and advisories A1-A7), W/7002/FINAL.md, W/6596/FINAL.md, W/6593/FINAL.md, W/7008/BRIEF.md, DECISIONS.md, the engine-rulings file beyond E9 (read in the brief's words and the lines I cite), and rounds 1-2's hunks.

## Item 8 — the earlier blocking classes, re-tested at this head

| class | re-test here | verbatim result |
|---|---|---|
| 6332 B1 (a false text into history) | item 1's matrix; item 2's table | `ALL ROWS OK: True` in all nine variants; no sentence false |
| 6342 B1, 6343 B2 (the documented flow broken or unreachable) | F1 (typed tip), F2 (`tip = "self"`), F3 | `READY — records part 1 of 1 staged …` in each |
| 6343 B1 (a carried report dropped) | F3's records message against the lane; vH's README | `records message count: 7 reports` (lane 7); `6 follow in the records lane and 5 named … not carried` (6 + 5 = 11) |
| 6455 B1 (the network sentence false) | 7012 check 9 (the network witness green on three interpreters); N11 | N11: `FAIL: test_every_network_read_the_engine_makes_is_named_in_its_manifest`, `Ran 117 tests in 161.251s` / `FAILED (failures=1)` |
| 6546 B1 (map rows misname their witness) | 7012 check 10's recount; map :257 names the B witness, which N1-N3 turn red | `implemented 116: witnessed 91, none 25` (7012); N1-N3 `FAILED (failures=1)` on the B witness |
| 6595 B1 (sentences not swept after a change) | my sweep (item 1(c)) | three misleading wordings (A3, A4, A5), none false |
| the count class (6571 A1, 6587 A1-A2, 6588 A1-A2) | F3 tallies; vH | `5 door reports carried, of the 6 door reports` = tally 5 + 1; `7 reports, 4 door, 2 maker or investigator and 1 independent review, of the 9 other reports` = tally |
| ruling 241 NEW in a generated text | 7012 checks 7 and 10 stand (133 renders `totals {'PRIOR': 72}`, branch `FAILING HITS: 17 | by class: {'PRIOR': 17}`); N4 (R2H's reviewer form) turns the corpus witness red | N4 `FAIL: test_every_generated_text_copies_no_ruling_in_its_own_words` |
| 7003 B1 (stated population ≠ acted population) | item 1 | **CURED** |

## Item 9 — runs

The sabotage runs are whole-module runs under 3.14.3 (item 4). The item-1 probe, whose result could depend on string handling, ran once more under `/opt/homebrew/bin/python3.12` (vO, vH, vL: `Ran 3 tests in 6.497s`, `OK`). A Linux-image run: NOT RUN: gate (GATE-ACTIVE stood throughout); I rely on 7012 check 9 (`Ran 117 tests in 484.471s`, `OK` on 3.12.15).

## OWED AND DEFERRED

- **V.6: not established.** READY, NEW 0 under the instrument and G's guard over both real part-1 renders (LANDING-ENGINE and LIVING-LOOP-CLOCK) were not measured: PR #347 is open, the engine refuses on an open PR (`checks.origin`, checks.py:233-234; main's engine makes the same refusal), and the real-origin rule forbids routing around it. Owed to root, not waived; a red there reopens the item. Item 3(b)'s guard over three real code messages is not V.6.
- **Z** (7003's A10): deferred by root's ruling (a should). Neither is a finding.
- check_landing's trailer refusal on the 28 branch commits (7012 check 6) is KNOWN-ROOT, neither blocking nor advisory.

## BLOCKING

**None.**

## Advisory

- **A1. The writer's kind is unwitnessed (N5).** With every value of `WRITER` (texts.py:129) made "door", the whole module stays green (`Ran 117 tests` / `OK`), so a change that calls an independent review's, an investigator's or a maker's report a door's in the message's others line and the banner's others block would land unwitnessed. The code at the head is right (item 1: every row `notdoor=ok`, and probe-under-N5 shows my probe catching it). Cure I would accept: in `test_every_carried_refusal_the_texts_name_is_retold_or_quoted_where_they_say_so`, assert the kind word for each non-door report, e.g. that the message line of `REVIEW-FX1-5014.md` opens "(independent review 5014," and that the banner holds "Independent review 5014," after `THE OTHER CARRIED REPORTS THAT END REFUSED.`; red under N5, green at the head.
- **A2. "One line break at most" is unwitnessed (N6).** With P's words group widened to any number of line breaks (carry.py:88), the whole module stays green (`Ran 117 tests` / `OK`). The comment at carry.py:85-87 and the register entry both say "one line break at most". Cure I would accept: a third case in the P witness, a CI-form heading whose words wrap twice before the full stop, asserting the engine's chosen behaviour (today: retold with `NO_B`; or, if A5 is taken, quoted).
- **A3. Held reports of any kind are named inside the doors sentence.** `door_count`'s held clause (texts.py:194-195, in the message's "The doors." paragraph and the banner's THE DOORS) names every held report ending REFUSED, of any kind, right after the door figures. Measured (vH): `4 door reports carried, of the 6 door reports …; of the carried, 2 ending REFUSED and 2 ending SAFE; ` then four names (a review's, an investigator's, a maker's and a door's), `not carried, end REFUSED and are not quoted`. Each clause is true and none is counted as a door (6 = 4 + 2 held `DOOR-` names), so this is not false text; but a reader can take the four as door reports, which the maker's sweep (universals.tsv row 52, "the words make no door claim") did not weigh. The clause is unchanged since M (M's texts.py:170). Cure I would accept: say "held report", or move the held REFUSED names into their own sentence after the doors list, in both forms.
- **A4. "its first read" now labels a non-door writer.** `door_line` (texts.py:136-137) and the banner (:593-594) print "its first read" when a report's name carries no round; for a maker or an investigator this reads oddly (item 1: "(maker 5104, its first read)"). Wording only. Cure: "no round named" for a non-door writer, or for all.
- **A5. `NO_B` after a CI-form heading whose words wrap twice.** P edge (item 6(b)): `the CI words wrapped twice before the full stop | B headings quoted: 0 [] | NO_B in its line: True`, so the line says the report holds no `**B<n> — <words>.` heading, although it holds one whose words cross two line breaks. It fails toward retelling (named REFUSED, heading and last line given), and whether a real CI door wraps at all is not established. Cure: let the words cross any number of single line breaks (never a blank line), or make `NO_B` say "no such heading the engine can quote".
- **A6. Kind is by file name only, and round 3 now prints it in the others line.** `carry.report` classes a report by its name's prefix (carry.py:79-80, equal at M); H's REC folder holds names outside the four prefixes whose prefix suggests a checker's report (5 `BYPASS-…` among the 847 the engine would class as a maker's; none read). Carried and ending REFUSED, such a report would be named "maker NNNN" in the others line. No manifest at the head or the three prep manifests (K1 `6a6ca565e`, NA-1 `38c805b1a`, RP-1 `c9ef0568b`) names such a file (`git grep` over their manifests: only `DOOR`, `INV`, `M`, `REVIEW`, `STATE` names), so it is not reachable today. Cure: refuse a carried name outside the four prefixes, as the reviewer rule refuses a bad `REVIEW-` heading.
- **A7. The records log entry passes neither the tree's `pii` nor `carry.guard`.** `write.append_entry` (write.py:132-134), called at `__main__.py:212`, appends it to session/HANDOFF_LOG.md with only `guard_name` (texts.py:676); every other generated text passes one of the two (item 3(a)). Its variable words are the unit's title and id, which pass `pii` in the code landing's banner, and CI's check_landing reads it as an added line; the route is unchanged since M. Cure: `carry.guard(c, ww, [], {"session/HANDOFF_LOG.md": ent})` beside :216.
- **A8. A records pull request's own texts point to no held report.** Under E9(c) the records Landing-Basis states the basis (settled), and the Not carried list stands in the code landing's message and entry; the records message and entry name only their part's files. A reader of a records PR alone is not told that some reports were held. Not a finding (E9(c)); a clause "the reports named not carried in the code landing's message are not in any part" where `held` is non-empty would close it.
- **A9. `unquoted` over a non-door report is unwitnessed (N10).** With `texts.unquoted` (texts.py:630) made to take out door reports' headings only, the whole module stays green (`Ran 117 tests` / `OK`). Round 3 put non-door headings into the message and the banner, so a ruling named inside such a heading would then count as the engine's own citation: listed in the law list, against the entry's words ("one named only inside a quotation or a pasted heading is not listed"), or refused if main heads no such ruling. The code at the head takes out every carried report's heading, of any kind. Cure I would accept: in `test_a_ruling_named_only_in_a_quoted_heading_is_not_claimed_as_listed`, or the B witness, a non-door report ending REFUSED whose heading names a ruling no engine word cites, asserting that ruling has no law-list row; red under N10.


## Could not verify

- V.6 (owed to root); CI's own run on a pull request for this head (none exists).
- A real unit's code-landing texts rendered by the head (the real-origin rule); I fed real landed messages to `carry.guard` only.
- Whether any real CI door report wraps its B heading's words before its full stop (the two admitted CI reviews hold no bold B run).
- Whether any report in H's REC folder ends exactly REFUSED (names only, none read).
- The sabotages under 3.12 or Linux; a Linux-image run of anything (NOT RUN: gate).
- Admitted reports relied on without reading whole: W/7003/FINAL.md (headings, B1, A1-A12), W/7004/FINAL.md (headings, A1-A7), W/7002/FINAL.md, W/6596/FINAL.md, W/6593/FINAL.md (not read), W/7008/BRIEF.md, W/7012/BRIEF.md and the doors' evidence folders beyond the files I cite; 6596's "No change by design" list was not re-judged item by item. Where I cite 7012, it is as "7012 check N", a measurement, not my verdict.

## Commands, with their verbatim result lines (each also in W/7013/logs/ or W/7013/evidence/)

| time | command | result |
|---|---|---|
| 04:09:15Z | write W/7013/STARTED (`open(…, 'x')`) | `2026-10-29T04:09:15.386529+00:00` |
| 04:09:17Z | `git -C "$H" rev-parse refs/heads/claude/engine-followup-7008` | `7390939a7698ccd4c2f719c4c12e6a4bfcc38256` |
| 04:09:17Z | `git -C "$H" ls-remote origin refs/heads/main` | `964299d78c11338a511fc40f236834f342b7ef0b	refs/heads/main` |
| between 04:09:17Z and 04:11:21Z | `git -C "$H" worktree add --detach <T> 7390939a7…` and the same for S1 | `HEAD is now at 7390939a7 landing engine test: two added lines re-worded in the module's own words` (each) |
| before 04:11:21Z | `python3 -I W/7013/scripts/mkspec_7013.py` | `all once` |
| 04:11:21Z | `nohup W/7013/scripts/sab_batch_7013.sh S1 N1 … N12 &` | twelve evidence files, item 4 |
| 04:15:57Z | the item-1 probe (run_7013.py probe-b1-r2) | `probe-b1-r2 exit 0 wall 19.9s oracle 2 agents 9 gate-active True`; `Ran 9 tests in 19.673s`; `OK` |
| between 04:16:37Z and 04:18:19Z (the clock reads on either side) | `guard_final_7013.py T <msg> land-msg.txt` ×3 | `carry.guard: passes` ×3 (item 3(b)) |
| 04:22:44Z | the flow probe (run_7013.py probe-flow) | `probe-flow exit 0 wall 29.7s oracle 2 agents 7 gate-active True`; `Ran 8 tests in 29.526s`; `OK` |
| 04:25:33Z | the item-1 probe under 3.12 | `probe-b1-py312 exit 0 wall 6.7s`; `Ran 3 tests in 6.497s`; `OK` |
| between 04:18:59Z and 04:20:07Z | `python3 -I W/7013/scripts/entry_7013.py` | `entry names added 23 distinct 23 | each at head True | each absent at M True | equal to head-M True` |
| 04:11:22Z-04:43:42Z | the twelve whole-module sabotages in S1 (sab_whole_7013.py, one label per run) | item 4's table; every restore `equal True`, `porcelain empty True` |
| 04:36:58Z | the item-1 probe, final form (run_7013.py probe-b1-r3) | `probe-b1-r3 exit 0 wall 16.1s oracle 0 agents 2 gate-active False`; `Ran 9 tests in 15.946s`; `OK` |
| 04:38:06Z | the instrument in file mode over my draft | `FAILING HITS: 11 | by class: {'NEW': 2, 'PRIOR': 9}`; the two NEW runs (draft lines 42 and 55, lengths 27 and 25, my own words) re-worded |
| 04:39:57Z | `git -C "$H" worktree add --detach <S2> 7390939a7…` (GATE-ACTIVE gone) | `HEAD is now at 7390939a7 landing engine test: two added lines re-worded in the module's own words` |
| 04:39:57Z-04:40:08Z | `probe_sab_7013.py S2 sab_spec_7013.json N5 …` and `… R2H-texts …` | `Ran 2 tests in 5.010s` `OK` and `Ran 2 tests in 4.824s` `OK`, each with `ALL ROWS OK: False` rows and restore `equal True`, `porcelain empty True` |
| 04:41Z | S2: `git -C <S2> status --porcelain --untracked-files=no`, then `git -C "$H" worktree remove --force <S2>` | `porcelain-lines: 0`; `remove s2 exit=0` |
| 04:42:01Z | `git -C "$H" ls-remote origin refs/heads/main` | `964299d78c11338a511fc40f236834f342b7ef0b	refs/heads/main` |

## Slips, disclosed

1. I read `exchange/THE_HANDOFF.md` §8 (at M) only at about 04:35Z, after my first records and command chains, and then only its opening entries (the counting and relay errors). Every count in this report was taken from a command afterwards re-checked against its source (the item-1 row total was first typed as 101 in my draft and corrected to 93 from `grep -c` over the log before this report was written).
2. The sabotage batch was launched in the brief's `nohup … &` form, followed in the same command line by `echo pid $!`: a chained `&`, which my standing instructions forbid and the brief prescribes for long runs. It started one process of mine (pid 84892), which ran to its end.
3. While that batch ran I rewrote W/7013/scripts/sab_spec_7013.json (adding the `R2H-texts` label) with a direct write instead of a temporary file and `os.replace`. The driver reads the spec once at each run's start; every later run logged `1 occurrence(s) replaced` and its restore proof (item 4), so no run read a partial file.
4. My first item-1 probe run (W/7013/logs/probe-b1.txt) printed `=NO` on 16 rows, a bug in my probe: for a SAFE code-lane report it looked for the name in the whole entry, where `lane_counts` names the signing door and the final maker by right. I narrowed the test to the entry's refusal sentence and re-ran (probe-b1-r2, 0 rows not ok). Both logs are kept.
5. One read-only zsh loop over unsplit variables failed (`awk: can't open file …`, exit 2); I re-ran it in Python. Several display commands piped into `grep`, `cut` or `tail`; every exit status I rely on is the runner's or driver's own `exit` line.
6. The oracle check printed `2`, later `1`, then `0`, before my runs (root's oracle on main). Each run was one module or one probe module, a targeted run the Test rule lets proceed; I began no heavy step.
7. After its green run at 04:15:57Z I changed the item-1 probe once: its kind words came from `texts.WRITER`, which a sabotage of `WRITER` would also change, so I gave it its own table and re-ran it at the head (04:36:58Z, the same 93 rows, 0 not ok). The 3.12 run (04:25:33Z) used the earlier form; at the head the two read the same words.
8. Three times my draft's figures or line numbers were wrong before this file was written (the item-1 total, four line references, and a pending gate state); each was re-measured and corrected in the draft. The bracketing clock reads in the Commands table stand where I did not stamp a command alone.

## Scripts (W/7013/scripts/, stdlib only), and every change from the copied originals

- `run_7013.py`: copy of W/7012/scripts/run_7012.py; worker id and paths re-pointed to 7013; `PYTHONPATH` may be extended by `EXTRA_PATH` (the probe folder).
- `sab_whole_7013.py`, `sab_batch_7013.sh`: copies of W/7012's; worker id, scratch, evidence path, driver and spec re-pointed; no other change.
- `guard_final_7013.py`: copy of W/7012's guard_final; record name re-pointed; an optional third argument names the key (item 3(b) passes `land-msg.txt`).
- New: `mkspec_7013.py` (the spec, anchors checked once each), `entry_7013.py` (item 2(e)), `probe_sab_7013.py` (the probe under a sabotage), `completion_7013.py`, `index_7013.py`. Probe modules (new): W/7013/evidence/probe/probe_b1_7013.py, probe_flow_7013.py.

## This report's screen and guard
- The instrument in file mode, on these bytes: `python3 -I -B W/6509/scripts/r241_6509.py "$H" 7390939a7698ccd4c2f719c4c12e6a4bfcc38256 --textfile W/7013/FINAL.md --json W/7013/screen/final.json` (exit 0) → `FAILING HITS: 10 | by class: {'PRIOR': 10} | T1 0 T2 10 | messages 0`. NEW rows: 0. The first screen of my draft found two NEW runs in my own words (draft lines 42 and 55); I re-worded both.
- Lines of this file holding a users-folder prefix, a tilde-slash or a private-folder prefix (rule E2-P): 0, by `grep -c` over the three tokens.
- `carry.guard`, while T stands: `PYTHONPATH=T python3 -B W/7013/scripts/guard_final_7013.py T W/7013/FINAL.md` → `carry.guard: passes`.
- The last line of this file is the verdict.

SAFE
