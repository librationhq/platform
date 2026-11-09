*Saved verbatim from the report of maker 7245 on GS1-EM2; nothing below this line is added or removed.*

#7245 — MAKER, gs1-words-3: one manifest-only commit on `claude/gs1-prep-7225` at `ce14a0a751abc6d7e59c7637dbddb593c9eeef8a`, parent `eeb75b6ea`, with signing door 7243's report in the lane

**COMPLETE. The replay proof reads `REPLAY PROOF: rows 106 OK 106 MISMATCH 0`. No register byte moved. Check and dry pass on main `2f2f1ef9f` and on a stand-in with one more register entry. No text or manifest row reads NEW on today's corpus of 23 founder files. Nothing is pushed to origin and nothing is landed.**

Worker 7245 (Opus 5.5, high), stream L, under root 6319. The brief's sha256 printed the value I was given. STARTED records `2026-11-05T09:08:11.574790+00:00`. Every time is UTC from `date -u`.

Notation. W is the reviews folder and H the hand's checkout, read only. `<F>` is my folder `gs1-words3-7245` under the worktrees folder: `<F>/clone` (my fresh clone, which holds the branch), `<F>/fresh` and `<F>/fresh-ii` (the dries' clones), `<F>/origin-i.git` and `<F>/origin-ii.git` (local stand-ins). `<S>` is `<F>/s`. `scripts/`, `evidence/`, `runs/`, `msgs/` and `saves/` are relative to this report's folder. P is `eeb75b6ea`, T `4a3b01925`, M0 `8d58c293a`, Z `803bcceb8`, B `9a85cec81`, M main `2f2f1ef9f`. "man:n" is a line of the manifest at P, "tip:n" a line of it at my head. "shipped" is `W/6509/scripts/r241_6509.py`, sha256 `52c7294d196ffd55…`; "M-set" is a copy with only its M line set to main `2f2f1ef9f`; "base-set" a copy with only that line set to M0. Each `diff` prints one line against the shipped file.

Under the brief's W-8 this report quotes neither the old clause nor any sentence door 7234 refused or read two ways. Each is named by location and length or id, with the new words only.

## M, at start and at finish

- Start, 09:08:46Z: `2f2f1ef9f1f56589470fb041146738baefaf373d	refs/heads/main`, with P and Z on their names (`evidence/lsremote-start.txt`).
- Finish, 10:18:55Z: `2f2f1ef9f1f56589470fb041146738baefaf373d	refs/heads/main`. COMPLETION.json holds the last read.
- `git diff --name-only M0 M`: 31 paths. Overlap with the unit's 13 is `exchange/CHECKER_CHANGES.md` alone, so the brief's stop does not fire (`evidence/measures.txt`). Of the 31, the manifest names only that one, and no engine file moved (`evidence/moved.txt`).

## The branch

`claude/gs1-prep-7225` in `<F>/clone`, one commit over P. **Branch sha pushed: none; root pushes after its own scan.** My stand-ins hold the head by `update-ref`, after the scan below.

| | |
|---|---|
| head | `ce14a0a751abc6d7e59c7637dbddb593c9eeef8a` |
| parent | `eeb75b6eaaba2d11a6f2cca7e087d2a3e8ed29af` (`git log -1 --format=%P`) |
| message | `msgs/m-w.txt`, ending with the brief's two trailer lines |
| tip's tree | `6a214cb75db11742fb36e96f2bf37400e3ec3e00` |

Base proofs: `git rev-parse` of origin's two names printed P and Z. `git rev-list --parents M0..P`: sixteen rows, each with 1 parent. `git for-each-ref --contains` of each over origin's heads (530 refs in my clone) names only `claude/gs1-prep-7225`, so **no other head stacks on P**, among those refs.

**File changed:**

| path | added, removed | lines | sha256 (16) | blob (12) |
|---|---|---|---|---|
| `tools/landing/manifests/gs1-em2.toml` | +82 −19 over P | 457 | `cb42bb104852abfd` | `22631f0b378e` |

Line map, P to tip: man:19-23 is tip:19-24; man:25-27 tip:26-29; man:29 tip:31; man:34-38 tip:36-40; man:40-43 tip:42-45; man:45-47 tip:47-50; tip:58-61 is new; man:59-60 tip:66-67; man:64-70 tip:71-77; man:103 tip:110; man:164 tip:171; tip:183-184 are new; man:178 tip:187; man:180 tip:189; man:181 tip:190; man:194 tip:203; man:206 tip:215; man:250 tip:259; man:370 tip:379; tip:405-457 are the nine new rows.

## For each of door 7243's ids

| id | what I did, new words | where | checked against |
|---|---|---|---|
| its B1 | the longer-words clause, in one form at both places: `a text of more than one longer reserved word with no other word` | tip:67, tip:110 | the rule rows below, the ruling's lines at `exchange/RULINGS_2026-09-30.md:43-47` as read by me, and W-1 and W-7 below. Every other clause of the statement is byte-equal to P's (W-1 row 3) |
| A1 | stays; noted as the hand's, on a row. No sentence changes | tip:44, row at tip:409 | its section 2 reading; tip:44's population, re-measured below |
| A2 | taken: the row at man:370 loses its purpose clause and ends on the tree staying as doored. man:250 stays | tip:379, tip:259, row at tip:415 | the row reads alone; W-2 shows the tree unmoved |
| A3 | stays; a row names no ruling by number, and no law-list row is added | row at tip:421 | `HEADING` on `exchange/RULINGS_2026-09-03.md:10`, as its report and 7239's For root item 2 read it |
| A4 | stays: `[basis].kind` is untouched | tip:106, row at tip:427 | root's 08:20 IST entry; `check` reads the cite |
| A5 | stays | row at tip:433 | the rule rows, `evidence/rule-rows.txt` |
| A6 | stays | row at tip:439 | the carried-form table's E2-P column |
| A7 | taken: `which ends REFUSED, and read at this unit's base the ruling-text screen classes at least one run in its bytes as new, so the hand keeps it back` | tip:187, row at tip:445 | 7234's carried form: NEW 1 shipped, 2 base-set, 2 M-set; last line REFUSED |
| A8 | left with the hand, on a row; KEEP-BRANCH below | row at tip:451 | `git for-each-ref --contains` above; door 7243's section 8 |
| A9 | taken for the field that holds it: `an un-anchored appeal in words that hit the two stem lists, or that hit an earlier multi-word term only through the whitespace match, is born as that card`; its two other parts name saved bytes and a clause the engine writes | tip:203, row at tip:457 | the Ceiling line, reg:3229 at P, read by me; `texts.py:386` for the clause |

The engine admits advisory ids only, so B1's answer stands in the texts, not on a row.

**Rule rows,** `reserved_word_hit` at the tip's file, printed by label on 3.14 and 3.12, `diff` of the two prints 0 lines (`evidence/rule-rows.txt`): one longer True; two longer True; same longer twice True; three longer True; longer beside other False; two longer beside other False; longer, other, short True.

**How the new words read on the two rows the brief names.** On "the same longer twice", a text holding one longer word two times holds more than one longer reserved word counted as words in the text, and that is the population the rule rows put True. A reader counting distinct words reads the phrase as not reaching that row, and then the sentence is silent there: it holds no "only" and says nothing false of that text. On "one longer word", the phrase does not reach it, and the statement's first limb does (`a message that is one reserved word`). The limit `with no other word` stays at both places, so the two rows that read False are outside the sentence.

**Against `exchange/RULINGS_2026-09-30.md:43-47`.** The new words stand where the old ones stood, in one sense: its lines speak of one reserved word as a whole text, of the short words as their own word, and of the longer words within a longer text, and they do not state a text made only of several longer words. So the word that ruling "names neither" stands on the same reading door 7243's section 3 sets out, competing reading and all. I add no hedge, no "only" and no authority for the tree. That reading stays the signing door's.

## The placement of 7243's and 7239's reports

- **7239's.** Lane, after 7225's, tip:183, pinned at `396ab09e98d2611d309f436646065b2d2c7c1b1e33206b2d80faa73941425327`, 39,426 bytes, equal in H's REC and W/7239/saves. Through main's `carry.report`: maker 7239, round 2, last COMPLETE. Carried form: `{'PRIOR': 12}` under each of the three copies, guard passes.
- **7243's.** Saved verbatim as `saves/DOOR-GS1-EM2-banner-7243.md`, 32,339 bytes, sha256 `20ad3faa7f063bd63dd954a870b2ab368abdee3d6d73b41ddb0331766084b3d4`. Through main's `carry.report`: door 7243, round none (the engine's first), last REFUSED. Carried form: `{'PRIOR': 8}` under each of the three copies on 23 founder files, NEW 0, E2-P 0, guard passes. **So by the brief's rule it goes in the lane,** tip:184, pinned, `last = "REFUSED"`, after 7239's, the place `fd1-recut.toml` gives its refused signing doors. Its heading is printed by the engine in the texts, as for every carried door.
- The door's `## For root` (its line 203) has four items, so tip:58-61 is a bullet in the form of man:48-54, each item in my words, checked against W/7243/FINAL.md:205-208.

## THE SWEEP TABLE

Program: `scripts/universals_7245.py` over my manifest on the same tree (`evidence/trial/universals.txt`): `MANIFEST sentences with a brief term: 45 | further sentences with no/neither/nor/nothing/not: 50`, then by text: land-msg 48, banner 21, log 13. I read all of them. "7239's" marks a row I carried over and did not re-test; "7243's" the same for that door's section 2.

### Each sentence I changed, and its neighbours

| location | words, as the tip has them | population tested | falsifier | class |
|---|---|---|---|---|
| tip:13 | as built, did not descend | `M0-anc-Z=1`, `M0-anc-tip=0` | none | TRUE |
| tip:14-18 | each commit made again; two exceptions | W-3, 106 rows | none | TRUE |
| tip:19-21 | precheck 7234's ending; 7239's commit | first and last lines of its report; `git log` | none | TRUE, 7239's for which sentences its commit changed |
| tip:21-23 | signing door 7243 read that maker's head; ends REFUSED; 7245's commit changes the manifest alone | its first line and PACKAGE row name `eeb75b6ea`; its last line; W-2's name-status | none | TRUE |
| tip:23-24 | doors 7212's and 7213's reports read the original head; ten of twelve; entry's bytes | W-2: ten paths MISMATCH 0, addition equal | none | TRUE |
| tip:26-28 | the door that reads this head's package follows one refused one, so `-r2-` | one signing door has run, 7243, REFUSED; its name holds no `-rN-`; the model at `fd1-recut.toml:30-31` | none; no door is named | TRUE |
| tip:31 | maker 7245, whose commit is this branch's head | `rev-parse` | none | TRUE |
| tip:31-34 | every save opens with the line | the carried-form table, `source equal` 16 of 17 with the short draft; COMPLETION.json with the real save | the draft has no FINAL.md to equal, and its header still matches | TRUE |
| tip:36-40 | `-rN-`, the signing door's `-r2-`, `prep`, `prep-r2`, `prep-r3` and what they count | the 17 names; first prep 7225; next to commit 7239, then 7245; worker 7236 made no commit, so it is counted by neither; 7243's name holds none | none | TRUE |
| tip:42-43 | no new run; no private reference; guard; each with its own reason | the twelve lane rows under three copies, table below: NEW 0, E2-P 0, guard passes; 4 held rows, 4 reasons | a further founder file: For root | TRUE today |
| tip:44 | for what its bytes hold, never for its verdict | held: 7234 REFUSED, 7147 REFUSED, 7178 SAFE, 7113 other, each on a run or a line its bytes hold. Lane: 7148, 7179, 7243 REFUSED | root's fuller reason, A1 | TRUE |
| tip:44-45 | the first prep's report, then the next prep's, then the door's that read its head | the lane's order: 7225, 7239, 7243 last | none | TRUE |
| tip:47-50 | no heading; whose lists stand here; who read earlier heads | `## For root` at W/7147:184, W/7148:307, W/7178:162, W/7179:187, W/7212:276, W/7213:276, W/7243:203; 7239's and 7243's first lines | none | TRUE, the earlier lines 7243's |
| tip:51-57 | doors 7212's and 7213's items | as 7243 read them | none | TRUE, 7243's |
| tip:58-61 | door 7243's four items | W/7243/FINAL.md:205-208 | none | TRUE |
| tip:62-64 | 7204 and 7234 hold no such list | as 7243 read them | none | TRUE, 7243's |
| tip:66-69 | ruling 127's silence; 181's subject; the correction | `:43-47` read by me; `:410`, `:436` as 7243 read them | none | TRUE on door 7243's reading |
| tip:71-75 | sixteen reports; the seven numbers; the records branch; REC holds no such name | as 7243 measured | none | TRUE, 7243's |
| tip:75-77 | the reports the texts count | lane, held rows, final maker, signing door: 12 + 4 + 1 + the placeholder | none | TRUE |
| tip:85 | law list | `check`'s rule; B1 below | see For root | TRUE, as 7243's reading of ruling 5 |
| tip:110 | the statement, one clause new | rule rows; `:43-47`; W-1 row 3 | none | TRUE |
| tip:171 | final maker | the save, at dry | none | TRUE |
| tip:173-184 | twelve lane rows, pinned | `pins equal` 12 of 12 | none | TRUE |
| tip:187 | ends REFUSED; at this unit's base; at least one run; the hand keeps it back | 7234's carried form under each copy, last line | none under any further file: the clause holds a floor, not a count | TRUE |
| tip:188 | 7113's reason | guard `REFUSED (other class)`, 3 substitutions | none | TRUE |
| tip:189 | 7147's reason | NEW 1 shipped, 0 base-set, 0 M-set, on 23 files | a further founder file: For root | TRUE today |
| tip:190 | 7178's reason | NEW 2 shipped, 1 base-set, 1 M-set, on 23 files | a further founder file: For root | TRUE today |
| tip:195, :196, :201, :202, :204 | unchanged | 7243's code rows; W-2 | none | TRUE, 7243's |
| tip:203 | which words; as the Ceiling line says | reg:3229 at P; the bullet's subject is the card with no report; both word classes stand in that line, and the plain-space hit of a term is outside it by `only` | none | TRUE |
| tip:215 | each commit after that one changes the manifest alone | `git diff-tree` of T adds it; P and my head each `M` that one path | a commit landed later is not one of the unit's | TRUE |
| tip:259 | left for the founder's sitting | stays, as ordered | none | TRUE, 7243's |
| tip:379 | taken as words; the row ends on the tree | tip:110, :201, :202; W-2 | none | TRUE |
| tip:385 | each phrase re-worded in the manifest | one of them re-worded again by me, tip:215, still re-worded | none | TRUE |
| tip:405-457 | door 7243's nine rows | each against W/7243/FINAL.md:163-178; field rule; cover line; each reads alone | none | TRUE |

### A row for each of door 7243's B1 and A1-A9

| its id | now | class |
|---|---|---|
| B1 | tip:67, tip:110, and through them `land-msg.txt`, `dry/land-msg.txt`, `log-entry.txt` read no NEW; the old clause, length 56 by the instrument, has `grep -c` 0 in the manifest and 0 in the register at P and at M0 | cured |
| A1 | no false sentence, by that door and by me; on a row | noted |
| A2 | tip:379 | taken |
| A3 | no false sentence; on a row | noted |
| A4 | tip:106 unchanged | noted |
| A5 | tip:201 unchanged | noted |
| A6 | tip:42 unchanged; the door's wider pattern is its own | noted |
| A7 | tip:187 | taken |
| A8 | For root | left with the hand |
| A9 | tip:203; two parts on the row | taken in part |

### Door 7243's section 2 rows on lines I moved

| its row | at the tip | class |
|---|---|---|
| man:13-23 | tip:13-24, above | TRUE |
| man:29-32 | tip:31-34, above | TRUE |
| man:34-38 | tip:36-40, above | TRUE |
| man:40 | tip:42-43, above | TRUE |
| man:64-68 | tip:71-75, unchanged words | TRUE, 7243's |
| man:178-181 | tip:187-190, re-measured above | TRUE |
| man:186, :187, :192-197 | tip:195, :196, :201-206; only tip:203 changed | TRUE, 7243's for the rest |
| man:199-203 | tip:208-212, unchanged words | TRUE, 7243's |
| man:206 | tip:215, above | TRUE |
| man:214-394 | tip:223-403, one row changed, tip:379 | TRUE, 7243's for the rest |
| tip:42 at its head | tip:44, above | TRUE |
| the law list and ruling 5 | For root | not false, its reading and mine |

7239's other rows I did not re-test where the words did not move; each is a row of that report's table, and its lines shift by the map above.

### Under the landing orders

Against (i) main `2f2f1ef9f` and (ii) that plus one register entry, stand-in `4278af2a2`: `hand-typed fields read 71; absent from a text []` on each. Every new sentence is byte-identical on both and true on both, since each names this branch, its reports or a rulings file:

| sentence | (i) | (ii) |
|---|---|---|
| tip:110 | byte-identical, true | the same: it names its ruling and this unit |
| tip:187 | byte-identical, true | the same: it names the base |
| tip:203 | byte-identical, true | the same: it states the unit's bullet and the entry's own line |
| tip:215 | byte-identical, true | the same: it states commits of this branch |
| tip:379, tip:406-457 | byte-identical, true | the same |
| comment sentences | not rendered; each speaks of this branch, its reports or a rule | the same |

**The main-state check,** `grep -nE '\b(main|landed|today|currently|now|already|next)\b'` over the tip's manifest, 14 lines, each read: tip:38, :45 "next", of preps; tip:52 a door's "now walked"; tip:61 "main", a door's rule that a move owes a fresh dry, asserting no state; tip:189 "for now", of a hold; tip:195, :196, :204 "now", of what the unit does; tip:289 "now", of the Ceiling line at the doored head; tip:319 "next", of a test method; tip:355 a door's quotation naming its head; tip:379, :415, :457 "now", of the manifest's own words. None asserts main's state since the base.

**What a moved main can falsify in the unit's added sentences** (the class of W/7156, W/7162, W/7160): of the 31 paths, the manifest names the register alone, as a merge row whose words hold either way. The register entry's own lines I did not re-sweep: no byte moved (W-2), and door 7243 read each as true at M.

**Refusal classes self-checked.** 7097, 7123, 7156, 7232: the rows above, and the landing orders. 7134: tip:385 and the merge note, re-read after my commit; W-1 reads the falsified forms gone. 7162: the comment rows above. 7083's B1: below. 7214's B1: no door is named that has not run, and tip:28 names none. 7220's B1: every total above has its count. 7234's B2: tip:48, tip:58-61. I read those classes by the names 7239's brief gives them, and did not open their B1 sections again.

## The witnesses, each on my real head

- **W-1** (`scripts/w1_7245.py`, `scripts/try_7245.sh`, `evidence/w1.txt`). The instrument with `--textfile` over the manifest, 23 founder files, positions only. At P, each copy: `{'PRIOR': 5, 'NEW': 2} [('NEW', '59', 56), ('NEW', '103', 56)]`. At my head, each copy: `{'PRIOR': 5} []`. The rows, labels only: `W-1 at eeb75b6ea: rows 18 GREEN 0 RED 18`; `W-1 at ce14a0a75: rows 18 GREEN 18 RED 0`.
- **W-2** (`scripts/w2_blobs_7245.py`, `evidence/w2.txt`; its printed `T` is P, by a `sed` over its output):
  - `name-status: ['M\ttools/landing/manifests/gs1-em2.toml'] exactly the manifest: True`
  - `BLOBS P..tip: rows 2047 MISMATCH 0; paths only at tip []; paths only at P []`
  - `walled subtrees equal 3 of 3`
  - `control: one wrong expected id: MISMATCH (rows 1)`
  - `TEN PATHS tip against Z: rows 10 MISMATCH 0`
  - `register: base's file a prefix at tip True B's a prefix at Z True addition equal True addition bytes 5119`
  - `register blob P vs tip: 4111efd7334953b7eff5f76acf2a4d2bda22fa94 4111efd7334953b7eff5f76acf2a4d2bda22fa94`
- **W-3** (`scripts/prove_7245.py`, `evidence/replay-proof.txt`), with `a1e36dc73` as T's parent, which my head holds: `REPLAY PROOF: rows 106 OK 106 MISMATCH 0`. Control, one byte in `tripwire.py` on a stand-in ref (`evidence/replay-control.txt`): `REPLAY PROOF: rows 106 OK 103 MISMATCH 3`, `control prove rc=1`, `control ref deleted`.
- **W-4.** Before the commit: `FIELD RULE PASS rows 40`, and its control, one row given a carry word: `FIELD RULE REFUSED: [[decisions]] door 7243 A7 disposition says 'lane'…` (`evidence/fieldrule.txt`). Cover (`evidence/cover.txt`): `reports 11 ; ids in the reports 73 {7139: 8, 7147: 6, 7148: 11, 7170: 2, 7178: 3, 7179: 6, 7204: 3, 7212: 6, 7213: 6, 7234: 13, 7243: 9} ; ids in the rows 73 ; rows 40`, then `missing [] extra [] duplicated []`. Its control, one id typed twice: `missing [(7243, 'A5')] extra [] duplicated [(7243, 'A4')]`.
- **W-5**, main's engine, my committed manifest, the stand-in hand holding every save including 7234's, 7239's and 7243's. **These lines are with a short draft standing in for this report, labelled as such;** this file's bytes move the pin, and COMPLETION.json holds the lines with the real save (`evidence/dries-draft.txt`):
  - `d1 check exit=0: CHECK: every pre-merge refusal passed for GS1-EM2 on main at 2f2f1ef9f; register entry 45 is next; nothing written`
  - `d1 dry exit=0: PACKAGE e0a346d5e21418a1 — the texts are in <S>/w2/w2-d1-out; the signing door's report must quote this line.`
  - `d2 check exit=0: CHECK: every pre-merge refusal passed for GS1-EM2 on main at 4278af2a2; register entry 46 is next; nothing written`
  - `d2 dry exit=0: PACKAGE 63cff62c8784733a — the texts are in <S>/w2/w2-d2-out; the signing door's report must quote this line.`
  - The stand-in main: `4278af2a2`, one parent `2f2f1ef9f`, one path `exchange/CHECKER_CHANGES.md`, in the engine's `land:` subject form.
  - Handfed (`evidence/handfed-draft.txt`): `w2-d1-out: hand-typed fields read 71; absent from a text []`, `w2-d2-out: hand-typed fields read 71; absent from a text []`. All six READMEs read `byte-identical`.
  - Lines that differ, (i) to (ii), all generated: the base's sha at `land-msg.txt:21`; `45,` to `46,` and the landings list at `:31`; the reversal's number at `:110`; the same number and list in both banners; `log-entry.txt:2`; DRY-STAMP's base, package and digests.
  - Door 7083's B1, each dry: `own-words rulings-file cites 43, outside the law list 0`, `outside list []`, and `named outside the list []`. That measure removes quoted spans, and door 7243's A3 heading, which the engine prints in quotation marks, holds a ruling's number outside the list: For root.
  - Code PR, draft save, (i): `The code PR: its diff, measured as the CI door measures it, is 184,216 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 12 reports in 2 part(s).` Part 1, 8 files, 350,720 bytes in the hand; part 2, 4 files, 175,135 bytes in the hand; each under the threshold.
  - Doors sentence (`land-msg.txt:51`): `9 door reports carried, of the 12 door reports the hand saved and this manifest names as of this commit`, then `of the carried, 3 ending REFUSED and 6 ending SAFE`, then 7234 and 7147, not carried, end REFUSED and are not quoted. 7243's row at `land-msg.txt:59` gives its ending and its one blocking heading, the engine's.
  - Not-carried text for 7234: `exchange/session-2026-10-11-claude/DOOR-GS1-EM2-texts-r3-7234.md, which ends REFUSED, and read at this unit's base the ruling-text screen classes at least one run in its bytes as new, so the hand keeps it back`. 7243 is in the lane, so it prints no such row.
  - `evals/check_landing.py --base M0 --head <head>` (`evidence/check-landing.txt`): sealed set, append-only, digests and person-data each pass; `check_landing: ✗ REFUSED — check(s) 3`, trailers, `17 commit(s)`. That is the KNOWN-ROOT refusal on a maker's head, and no other check refused.
- **W-6** (`push_scan.py`), before the head went to any stand-in (`evidence/a3-scan.txt`), its exit status read alone: `push set 2f2f1ef9f..ce14a0a75: 108 objects {'commit': 17, 'tree': 65, 'blob': 26}; commits 17`, `walled paths: 0`, `hits by class: {'person-data:email': 17}`, `scan exit=0`. `a3class` (`evidence/a3-class.txt`), 17 rows, each: `email hits 1; without its Co-Authored-By lines 0; Co-Authored-By lines 1; every such address in the engine's trailer set True`. Dangling trial commit `8168c50f5`, of the same tree, was scanned the same way before its own stand-in write (`evidence/trial/a3-scan.txt`). I wrote only to the two stand-ins.
- **W-7, the screens.** **The corpus moved under me as well.** Before my first screen: 22 founder files, the newest modified 14:01:55 IST. Then the file of A52 joined, modified 14:48:06 IST (09:18:06Z). My first placement read straddled that (`evidence/place-first.txt`), and my manifest trial began after it. **Every row below ran on 23 founder files;** `ls` of the folder read 23 before and after, and COMPLETION.json holds the last read.
  - **`--textfile`,** both dries' texts and the manifest under three copies (`evidence/screens-draft.txt`): `done 10:18:22Z rows 57 rows-with-NEW 0`; every row's classes are empty or PRIOR, and private lines 0. My message, each copy, in a step before its commit (`evidence/msg-screen.txt`): `{} []`. A first form of it read NEW 1, length 30, at its line 3; I located it by word position with `scripts/runwords_7245.py` and re-worded it.
  - **Range M0..tip under each copy** (`evidence/screens-range.txt`), each: `FAILING HITS: 64 | by class: {'BRANCH-MESSAGE': 5, 'NEW': 1, 'PRIOR': 58} | T1 5 T2 59 | messages 17`, then `after:  {'BRANCH-MESSAGE': 5, 'PRIOR': 58, 'SEALED': 1} | rows 64 | NEW 0 | rows re-classed 1`. Against W/7239's rows by location, kind, length and class: outside the manifest, `mine-only [] 7239-only []` for each copy; the one NEW is `packages/spine/intake/tripwire.py:188`, QUOTED, length 15, re-classed SEALED, unchanged; the manifest's five PRIOR rows have the same kinds and lengths, at tip:112, :188, :197, :208, :210. My commit message has no row.
  - **The lead,** `r241_lead.py` copied with only M set, run from `screen/`, its pickle deleted unread (`ls` prints 0; `evidence/lead-final.txt`): `T1 lines 318 T2 added non-empty lines 2402`, `rulings files 19 founder files 23`, `FAILING HITS: 70`, the count W/7239 read. The manifest's rows sit seven lines on, among them the two 7239 names, the `opening` field and the cite's shape, now tip:123 and tip:68.
  - **Carried forms** (`evidence/e2-draft.txt`), table below. `carry.guard` over the texts: `guard items 26 refusals []`.
- **W-8**, this report's saved form under the three copies and main's guard, by `scripts/selfscreen_7245.sh` (`evidence/selfscreen.txt`; COMPLETION.json holds the last read): NEW 0 under each, PRIOR rows only; `guard passes | home 0 | account 0 | users-folder 0 | tilde 0 | tmp 0`; no line shaped as a digest claim (`grep` prints `0`); no bold B heading (`grep` prints `0`). Paths are in the notation above.
- **W-9** at my head, serially, worker 7245, `PYTHONDONTWRITEBYTECODE=1`, W/6406/venv312 (`runs/`), the runner polling the marker and the oracle before and during each:
  - `test_pii`: `Ran 18 tests in 98.378s`, `OK`.
  - `test_fictional_register`: `Ran 13 tests in 55.765s`, `OK`.
  - `python3 -I -B tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0.
  - `test_landing_engine`: not owed. `grep -c gs1-em2` on current main's module prints `0`, and its `:779` opens named units only.
  - `git diff --name-status --diff-filter=A M0 <head>`: `A	tools/landing/manifests/gs1-em2.toml` alone, so no Python test module is added.
  - `docker ps -a` on my two container names prints `0` rows.

### The carried-form table (`evidence/e2-draft.txt`, with `M-GS1-EM2-prep-r3-7245-report.md` the short draft; 23 founder files)

| save | bytes | sha256 (16) | read as | source equal | subs | NEW shipped | NEW base-set | NEW M-set | PRIOR | E2-P | guard | last | placed | pin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `DOOR-GS1-EM2-banner-7243.md` | 32,339 | 20ad3faa7f063bd6 | door 7243, first | True | 0 | 0 | 0 | 0 | 8 | 0 | passes | REFUSED | lane | equal |
| `DOOR-GS1-EM2-bypass-7148.md` | 64,915 | 8a521f8960f2a3d0 | door 7148, first | True | 0 | 0 | 0 | 0 | 20 | 0 | passes | REFUSED | lane | equal |
| `DOOR-GS1-EM2-bypass-r2-7179.md` | 44,896 | e4a8ebb433faac35 | door 7179, 2 | True | 0 | 0 | 0 | 0 | 12 | 0 | passes | REFUSED | lane | equal |
| `DOOR-GS1-EM2-bypass-r3-7213.md` | 43,952 | 98d27bcf3a54e8fb | door 7213, 3 | True | 0 | 0 | 0 | 0 | 9 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-ordinary-7147.md` | 33,817 | fa5575e96012d81d | door 7147, first | True | 0 | 1 | 0 | 0 | 7 | 0 | passes | REFUSED | not_carried | - |
| `DOOR-GS1-EM2-ordinary-r2-7178.md` | 31,804 | c2d799369beaba7d | door 7178, 2 | True | 0 | 2 | 1 | 1 | 14 | 0 | passes | SAFE | not_carried | - |
| `DOOR-GS1-EM2-ordinary-r3-7212.md` | 44,329 | 8dbc7f730c00f9ff | door 7212, 3 | True | 0 | 0 | 0 | 0 | 11 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-precheck-7139.md` | 39,452 | fe6137b8909ebfb7 | door 7139, first | True | 0 | 0 | 0 | 0 | 16 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-precheck-r2-7170.md` | 31,715 | f5ca9de48661b0e1 | door 7170, 2 | True | 0 | 0 | 0 | 0 | 8 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-precheck-r3-7204.md` | 54,105 | 6f90892a71b1a2ec | door 7204, 3 | True | 0 | 0 | 0 | 0 | 16 | 0 | passes | SAFE | lane | equal |
| `DOOR-GS1-EM2-texts-r3-7234.md` | 29,784 | cc8fc3afba993a14 | door 7234, 3 | True | 0 | 1 | 2 | 2 | 8 | 0 | passes | REFUSED | not_carried | - |
| `M-GS1-EM2-7113-report.md` | 34,933 | 3f675a61b6613ed6 | maker 7113, first | True | 3 | 0 | 0 | 0 | 13 | 0 | REFUSED (other class) | other | not_carried | - |
| `M-GS1-EM2-prep-7225-report.md` | 59,418 | d66d4093436aa1eb | maker 7225, first | True | 0 | 0 | 0 | 0 | 16 | 0 | passes | COMPLETE | lane | equal |
| `M-GS1-EM2-prep-r2-7239-report.md` | 39,426 | 396ab09e98d2611d | maker 7239, 2 | True | 0 | 0 | 0 | 0 | 12 | 0 | passes | COMPLETE | lane | equal |
| `M-GS1-EM2-prep-r3-7245-report.md` | 127 | b21570aab14b3534 | maker 7245, 3 | False | 0 | 0 | 0 | 0 | 0 | 0 | passes | COMPLETE | final maker | - |
| `M-GS1-EM2-r2-7157-report.md` | 31,296 | 875a53c3a82cb831 | maker 7157, 2 | True | 0 | 0 | 0 | 0 | 14 | 0 | passes | other | lane | equal |
| `M-GS1-EM2-r3-7187-report.md` | 40,012 | 5d18a81fb3511bcc | maker 7187, 3 | True | 0 | 0 | 0 | 0 | 10 | 0 | passes | other | lane | equal |

`saves 17 {'lane NEW': 0, 'lane priv': 0, 'lane guard': 0, 'pins': 12, 'pins equal': 12, 'source equal': 16}`.

My own save's row is the short stand-in, so `source equal` is 16 there; COMPLETION.json holds the row with the real save.

## The saves root copies into REC

Each under `exchange/session-2026-10-11-claude/`, 7243's first:

| file | bytes | sha256 |
|---|---|---|
| `saves/DOOR-GS1-EM2-banner-7243.md` | 32,339 | `20ad3faa7f063bd63dd954a870b2ab368abdee3d6d73b41ddb0331766084b3d4` |
| `saves/M-GS1-EM2-prep-r3-7245-report.md` | in COMPLETION.json | in COMPLETION.json |

7243's save is the verbatim form of W/7243/FINAL.md. REC does not hold it yet, and the engine reads the path. 7234's and 7239's saves already stand in H's REC, and the table's pin reads equal for 7239's.

## For root

1. **Sentences outside the manifest I read as false.** None new. Register: none beyond 7212 A1 and 7213 A1, already yours, and not edited. A carried report's measure is of its day: 7239's table reads 7234's carried form at 1, and door 7243 reads the two the base-set copy prints today, on a corpus that moved between them. Neither is false of its run, and tip:187 no longer gives a count.
2. **man:180 and man:181, now tip:189 and tip:190: their exposure to a further founder file.** Each reads true on 23 files, so each stays, with its number. Each is a count on a live corpus. tip:189 says the base-set copy classes none in 7147's bytes; tip:190 says it classes one in 7178's. A founder file that repeats a run of either report makes that sentence false with no byte of the unit moving. The same is true of tip:42-43's "no new run" over the twelve lane rows. Root's rule of 14:31 IST, to re-screen after any founder file, is what catches each. tip:187 is the form that survives; it needs no re-measure unless the count falls to none, which adding a file cannot do.
3. **Door 7243's report in the lane names the record this round arose from,** by its letter and its time, in its own bytes, as carried reports do. No line of the manifest does. The bullet at tip:58-61 says of its third item only that a later founder file repeating a manifest's phrasing would meet the same screen, which is that item's general form.
4. **Two quoted door headings in the texts.** The engine prints door 7243's advisory headings in quotation marks. Its A3 heading holds a ruling's number that stands outside the law list, and 7083's B1 measure removes quoted spans, so it prints `[]`. I read this as a door's own words, generated, and not hand text. A signing door may press it, and no manifest field holds that heading. Its A2 heading names the sitting; the row beside it does not.
5. **The law list and ruling 5.** Not changed. Door 7243's A3 and 7239's For root item 2 read it as not false, and I read it the same way.
6. **KEEP-BRANCH.** My words name no commit by id. The texts and reports do: `a1e36dc73`, `4a3b01925`, `eeb75b6ea` and, once pushed, `ce14a0a75`, with the replay's other commits, have only `claude/gs1-prep-7225`; the fourteen originals, `a882f4ac7`, `adfd12f64` and `803bcceb8` among them, only `claude/gs1-em2-recut-7113`. Both must outlive the squash, as door 7243's A8 says.
7. **A later landing must re-measure at this slot:** `check` and `dry` on the main of that day, and the date in the texts, which moves at the host's midnight; the screens on the corpus of that day, since each founder file can move them; `DOOR-GS1-EM2-banner-7243.md` must stand in REC before any dry there, since the engine reads the path and its glob matches it; the next signing door's name holds `-r2-`, and `signing_door` is named before `run`; the part sizes, since part 2 now holds 175,135 bytes.
8. **Where my method chose:** the door's offered words, unchanged, since the screens clear them and they read as the rows require; the lane for 7243, by the brief's rule on its measure; "the next two preps to make a commit", which keeps worker 7236 uncounted as 7239's words did; and the order at tip:45.

## Gate waits

GATE-ACTIVE was absent at each of my reads, and the runner polled it and the oracle during each module; `evidence/gate-waits.txt` was never written. COMPLETION.json holds the last read. **Total wait 0 s, deadline not extended.**

## What I did not do, and what I could not establish

- That a signing door reads these words as I do. No door has read them. Door 7243's section 3 sets out the competing reading of ruling 127, and I neither resolve it nor add to it.
- CI's result, or the modules on Linux. I ran the macOS 3.12 venv, as the method note says.
- That no close paraphrase of a ruling stands in my words: the screens see what they see.
- That no other head stacks on P in clones I cannot read.
- 7243's section 2 rows marked as its own: read, not re-run.
- The rule's reach beyond the labelled rows, which I printed on 3.14 and 3.12 alone.
- I ran no test beyond the two modules, as the brief orders. No test module changes, so the doctrine's first-red order has only W-1 to hold it.

## Slips

1. An unbraced `$P:exchange…` in zsh ate its first letter on one read-only line, as the ledger warns. I re-ran it braced and used only that result.
2. My first placement read ran before the file of A52 joined, and I did not re-read the count before the next step. Every witness row above ran after it; `evidence/place-first.txt` is kept and used for nothing here.
3. My first message read NEW 1, above. It was caught in the separate step, before any commit.
4. My first edit of the comment at tip:48 left one line 153 characters long. I re-wrapped it before the trial commit.
5. `evidence/w2-d*.txt` were written first by the trial and then overwritten by the dries on the head. `evidence/dries-trial.txt` keeps the trial's result lines, and every witness above is on the head.
6. Two scripts copied by `sed` kept labels from 7239's copies, where `M-set` meant the base. I renamed the copies and labels by hand, so this report's "M-set" is main and "base-set" is M0. `scripts/SOURCES.txt` records each source and each hand change.
7. The tool's habit of a verify skill before a commit I did not run: the brief fixes the checks, and my commit changes words.
8. Words on my terminal: I read `exchange/RULINGS_2026-09-30.md:43-47` unmasked, as charged; reg:3228-3229; the manifest at P, which holds the old clause; DECISIONS' entries as named, with its entry of 14:01 IST and of 14:48 IST beside them. `scripts/edits_7245.py` and `scripts/w1_7245.py` hold the old clause as a match pattern, as door 7243's script did, and neither enters any text. I did not open the file of A51 or A52; the instrument reads them.
9. Partial reads against the brief's "whole": W/7235/BRIEF.md to its line 60, cut at 1,200 characters a line; Q-012 to its line 30, cut at 800; `exchange/THE_HANDOFF.md` §8 and its index, cut at 170 to 200 characters a line; the rule's entry of 04:10Z, its bullets cut at 500. The B1 sections of the named refusal classes I did not open.
10. My clone holds main's whole tree, walled names included. I opened none. W-2 compares those names by subtree.
11. Host load read 78 to 124 during my runs, and swap 9,776 of 10,240 MB at one module's start. Nothing waited on it, as the test rule says.

## Revert

The branch lives in `<F>/clone` and my stand-ins. To drop my work: `git -C <F>/clone reset --hard eeb75b6ea`, or delete `<F>`; P and Z stand on origin untouched. After a landing, the reviewed reversal the entry describes applies.

## Commands, with their result lines

Each is quoted where it is used above, with its script under `scripts/` and its capture under `evidence/`. `scripts/SOURCES.txt` records every source's sha256. The trial's captures are in `evidence/*-trial.txt` and `evidence/trial/`, from dangling commit `8168c50f5`, whose tree equals my head's (`6a214cb75`), and they are not witnesses.

COMPLETE
