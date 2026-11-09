*Saved verbatim from the report of door 8000 on 2026-11-10; nothing below this line is added or removed.*

#8000 — DOOR (banner, the signing door): GS1-EM2's dry package on main 2f2f1ef9f, tip b097408f0 — SAFE

PACKAGE b92fcce42e2061b3

Worker 8000, a banner-vantage door in stream L under root 6319. I built none of this unit and judged no earlier round of it. `shasum -a 256` of the brief printed the value I was given before I read it. STARTED records 2026-11-09T19:09:17Z, so my mandatory stop is 23:09:17Z. Times are UTC from the system clock. The final maker's save this package pins, and which I read, is `M-GS1-EM2-prep-r5-7296-report.md` (46,143 bytes, sha256 `121574ca6897231714c9c4edd2c1991ab928dba7a4982329a0561f534aaba9d6`, equal to DRY-STAMP.json's `final_maker` and to the check line), its body byte-equal to W/7296/FINAL.md.

**Verdict in one line.** The four earlier signing grounds are cured and none of their classes recurs: the installed bridge is the file door 7290 signed, its paragraph reads NEW 0 and no sentence of it is false for this unit; the manifest's comment on the signing door now states its naming rule and names no round, and that rule gives this door's save its name. The replay holds (106 of 106), every text in the package, the manifest, every lane and final-maker save in carried form and the bridged message read no NEW row under any of the three copies, the person-data guard refuses only the held 7113, every commit the texts name is on origin, and all eight module runs and the map check are green. I found no false sentence in a text entering main, and no behaviour or security finding. Nine advisories, none blocking.

Notation. W is the reviews folder, E root's folder `landing-gs1-6319`, H the hand's checkout, `<S>` my scratch folder `scratchpad/8000`, `<C>` my fresh clone of origin there. M is main `2f2f1ef9f`, M0 the unit's base `8d58c293a`, B the doored base `9a85cec81`, Z the doored head `803bcceb8`, T `4a3b01925`, P `ab851b19a`, TIP `b097408f0`. now:n is a line of the manifest at TIP (639 lines), msg:n a line of `land-msg.txt` (140 lines), bmsg:n a line of my bridged form of it. Scripts and captures are under this report's folder (`scripts/`, `evidence/`, `runs/`). Most scripts are door 7292's, copied with only the worker, my scratch paths, the save name and the tip changed, and each copy says so in its first line; the module list and every capture are mine. Under ruling 241 I name a run by location and length, never by its words.

## 0. The package is root's, and the base I read against

| item | command, then result |
|---|---|
| refs on origin | `git ls-remote https://github.com/librationhq/platform.git` at 19:09:42Z: `main` `2f2f1ef9f1f56589470fb041146738baefaf373d`, `claude/gs1-prep-7225` `b097408f0c44169b35dea08a3f9f36819ea30457` (the brief's TIP), `claude/gs1-em2-recut-7113` `803bcceb8dce6bc8ea5d565e1f603851f5ef37dc`, `claude/keep-gs1-pr367` and `refs/pull/367/head` both `54a806cb5ea4e08e81a994b38bc82f1cfaad819b`; no branch named as land.sh derives this landing's (section 2) |
| my clones | two fresh `git clone`s of origin into `<S>` (19:10-19:12Z), then a fetch of `refs/pull/367/head` |
| the base | `git merge-base M TIP` printed M0; `git rev-list --count M0..TIP` 19, `--merges` 0 |
| the manifest copy | `git show TIP:tools/landing/manifests/gs1-em2.toml`, `cmp` against `E/gs1-em2.toml`: `cmp-manifest=0` (639 lines) |
| my `check`, main's engine, the real origin | exit 0: `CHECK: every pre-merge refusal passed for GS1-EM2 on main at 2f2f1ef9f; register entry 45 is next; nothing written` (`evidence/check.txt`) |
| my `dry`, main's engine | exit 0, the PACKAGE line above; 128 banner lines plus 1 blank at fix_plan.md line 19 (longest 78); the entry after the log's line 1795; the code PR 242,875 bytes; `The records lane: 17 reports in 2 part(s).`; clone porcelain 0 (`evidence/dry.txt`) |
| against root's | `files mine 12 root's 12 lists-equal yes`, then twelve `cmp=0` lines, DRY-STAMP.json among them (`evidence/cmp-out.txt`): root's E/out and mine are one, its date 2026-11-10 |

**The base I read the hand's sentences against is main 2f2f1ef9f**, the main doors 7243, 7250, 7275 and 7292 read; it has not moved. None of the hand's sentences asserts main's state since the base: `grep -nwE 'main|landed|today|currently|now|already|next'` over the manifest gives 17 lines (`evidence/mainstate-grep.txt`: now:68, 77, 79, 84, 87, 90, 232, 239, 240, 248, 333, 363, 399, 423, 459, 501, 597), and I read each: they speak of a door's rule, of the manifest's own words, of what the unit does, or of a hold; none says what main holds after the base. The merge note says it says nothing of the other side.

## 1. The replay (mandate 1)

- **Over main only the unit's paths move.** Main's own `merge.merge` at entry 45 (`scripts/merged_8000.py`, `evidence/merged.txt`): merged commit `9c3f02e52` (tree `1e55b5830b36`, the same tree maker 7296's stand-in read), one parent M, porcelain 0, `archmap --check exit 0`. `git diff --name-status M <merged>` gives 13 rows: 12 `M` and `A tools/landing/manifests/gs1-em2.toml`.
- **7225's 106 rows, 7239's proof.** `scripts/prove_8000.py <C> B Z M0 a1e36dc73`, full shas: `REPLAY PROOF: rows 106 OK 106 MISMATCH 0`; its rows' first three columns equal door 7292's capture by `diff` (0 lines) (`evidence/replay-proof.txt`).
- **Every doored path's blob** (`evidence/replay-more.txt`): ten rows read `tipeqZ=y mergedeqtip=y` (the five product files, the four test files, `tools/stranger_sources.json`). The map: Z `b7805581c7bd`, TIP and merged `89a7cc3e870d`, the three-way rule's result, which the proof checks by regeneration. The manifest: absent at Z, `224d1901e89f` at TIP and merged.
- **The register entry is byte-identical, and numbering moves none of its bytes** (`scripts/entry.py`, `evidence/entry.txt`): `B a byte prefix of Z True M0 a byte prefix of TIP True addition equal True bytes 5119`; on the merged tree `M a byte prefix of merged True`, `addition follows M whole True`, and the only line beyond is the generated landing note giving entry 45. The register blob at T and at TIP is `4111efd73349` both.
- **No Python test module is added.** `git diff --name-status --diff-filter=A` over M0..TIP and over M..TIP gives the manifest alone.
- **Over T only the manifest moves.** `git diff --name-status T TIP`: `M tools/landing/manifests/gs1-em2.toml`; the four commits after T (`eeb75b6ea`, `ce14a0a75`, P, TIP) each change that file alone, one parent each, and T itself adds it alone.

## 2. The bridge paragraph first; then the earlier grounds and the makers' sweeps (mandate 2)

**I read the bridge paragraph, and no sentence of it would be false for this unit.** `shasum -a 256 W/6319/tools/bridge_a44.py` prints `27b94fe59ce5eeda60b54622f03ec8246908efbcfba6e46b9fc92449d6b3468c`, the sha the brief names; `cmp` shows it equal to `bridge_a44.py.r6-door7290`, and W/7280/bridge_a44.py has the same sha. Against `bridge_a44.py.pre-7275` (which `cmp` shows equal to `r5-door7146`), `diff` prints one hunk `168,170c168,170`, 6 rows, inside the `disclosure` expression at `:163-170`; `push_scan.py` beside it has sha256 16 hex `9e80d041a1f4b4c9` (`evidence/bridge-sha.txt`). Lines `:171-176` put the paragraph after the message's last paragraph and before the trailer block: for this message it stands after msg:136 (Reversal) and before msg:138 (Landing-Basis), as bmsg:138, and every msg:n up to 136 holds.

Its fields and their sources, read in the file: the tree is RUN-STAMP's `tree`, bound by `:138` to the clone's `write-tree`, by `read_capture` (`:53-55`) to the tree land.sh verified, and by `:221-222` to the commit's tree; the digest is the one capture file's own (`:119-123`, `:169`); the web line is the capture's own `Tests N passed (N)` match, refused unless both numbers agree and the build line is present (`:89-91`). The paragraph is written only when `read_capture` admits exactly one red leg, gate `spine-statespec` `✗ TIMEOUT` (`:82-84`), with the four named legs present (`:86-88`), and only when `evals/run_evals.py` and `evals/statespec_shards.py` at the base and the tree equal `029dfb7f1`'s (`:154-158`). On M and at TIP those two blobs equal `029dfb7f1`'s (`0ee6f54f5d8e`, `26c4e1e4bdca`), and `git diff --name-only M TIP -- evals scripts .github` prints nothing.

Sentence by sentence, for this unit:
- First and second (the bridge, not land.sh's green path, and its date): true whenever the paragraph exists; the bridge alone writes it, and the founder file of A44 carries that date.
- Third (this exact tree; every leg passed or was waived as on main, except statespec at the sealed 1800 s timeout in `evals/run_evals.py`): `read_capture` enforces the legs before the paragraph is written; the waivers live in `evals/run_evals.py` (its waiver table, comment at `:86`), whose blob the bridge requires equal to main's; the timeout is `timeout=1800` at `run_evals.py:267` on M; both oracle files are rows of `tools/session.py`'s SEALED list (`:111-112` on M), and the unit touches neither.
- Fourth (CI's green run of statespec in six shards takes the place of the local leg): `.github/workflows/ai-code-gates.yml:46` on M is the shard matrix 1 to 6, and green CI is a condition of the merge, so a message that lands carries it true.
- Fifth (the doors, the records door and green CI still required before the merge): a rule, true; the bridge merges nothing (`:224-230`).
- Sixth and seventh (the capture's name and digest; the web figures): measured fields, none typed.
- Eighth (nothing runs statespec on Python 3.14 before merge; CI runs 3.12): true; `ai-code-gates.yml:53` pins 3.12.

The bridge also refuses when origin carries the branch name it derives (`:152-153`). Its derivation (`:97-98`), run on `out/land-msg.txt`'s first line, prints `land-a-text-made-only-of-reserved-words-is-held-and-paged-tw`, and origin carries no branch of that name at 19:09Z (count 0 in my ls-remote); `54a806cb5` stands on `claude/keep-gs1-pr367` and `refs/pull/367/head` instead (DECISIONS 2026-11-09 23:30 IST). Door 7292's A2 no longer bites.

**The bridged message, screened as doors 7275 and 7292 screened it** (`scripts/bridged_8000.py`, which takes the `disclosure` expression out of the installed file by `ast` and evaluates it, nothing retyped; `evidence/bridged.txt`): `disclosure chars 803 sentences 8 bridged lines 142 trailer lines 3 paragraph at line 138`. Fidelity: the same evaluation of the pre-7275 template with the earlier gate's real fields (tree `3645337c9…`, capture `land-capture-gs1-em2.txt`, digest `be490afa13a3f10d`, the web line) is byte-equal to the paragraph `E/bridge-dry.txt` printed (`evidence/bridged-fidelity.txt`: `cmp=0`). `scripts/screens_bridged_8000.py` (`evidence/screens-bridged.txt`), shipped, M-set and base-set copies, 23 founder files:

| text | each of shipped, M-set, base-set |
|---|---|
| the bridged message, stand-in fields (my merged tree, a zero digest) | `FAILING HITS: 8 \| by class: {'PRIOR': 8}` |
| its paragraph alone | `FAILING HITS: 0 \| by class: {}` |
| the bridged message with the earlier gate's real fields | `{'PRIOR': 8}` |
| that paragraph alone | `{}` |
| red control: the pre-7275 template's message | `9 \| {'NEW': 1, 'PRIOR': 8}`, the NEW row at line 138, length 45, corpus file A44's |
| red control: its paragraph alone | `{'NEW': 1}`, line 1, length 45, the same file |
| the unbridged land-msg.txt | `{'PRIOR': 8}` |

So the paragraph adds no row, and the red control shows the copies still bite on the run door 7275 refused. Door 7083's B1 measure over the package (`evidence/b1.txt`): `own-words rulings-file cites 43, outside the law list 0`; `named outside the list []`. Main's `carry.guard` passes the bridged message (`evidence/priv.txt`: it is not among the refusals).

**7243's B1.** The basis statement at now:148, msg:138 and the log entry reads no NEW row under any copy (section 7: manifest PRIOR 7, land-msg PRIOR 8, log entry PRIOR 4). Cured, as doors 7250, 7275 and 7292 read it.

**The CI review's ground (G1).** Cured by a read: this section is an independent read of the exact template and its field sources, by a door that built none of the unit and none of the bridge. Its A1 (the save line) is taken at now:42-45, which I measured true over all 23 saves (`head-pattern True blank True body==FINAL True` each, section 7; three saves name the writer and a date, the rest the writer and the unit, and the sentence asks only that the line name the writer). Its A2 is advisory A4 here; its A3 and A4 stand as now:98-101 says.

**7275's B1.** Cured: the paragraph reads NEW 0, and the control above shows the old run.

**7292's B1.** Cured: now:33-37 states the naming rule and names no door's round. Over REC's banner saves in signing order the rule fits each: 7243 none, 7250 `-r2-`, 7275 `-r3-`, 7292 `-r4-`; the brief names my save `DOOR-GS1-EM2-banner-r5-8000.md`, which fits it too. A further signing door would hold `-r6-` by the same rule, and no sentence of the comment names a round, so the class door 7292 refused does not recur.

**7234's four, at TIP.** B1, the old phrase on the two short words: `grep -ci` prints 0 over the manifest, land-msg, banner, log entry and the bridged message; now:148 says "either short reserved word". B2: its old phrase prints 0; the lead-in now:61-64 says the doored bytes stay, true by section 1. B3: its old phrase prints 0; msg:71 gives the answer to door 7148's question as the founder's ratified answer. B4: ruling 181 heads msg:35 at `exchange/RULINGS_2026-09-30.md:410` on M (`evidence/b1.txt`). Its A1-A10 as taken: rows msg:94-95 dispose of them. I grepped the old phrases of its four grounds myself; the old forms its advisories name I did not grep again, and door 7292 reports that door 7275 grepped them and found 0.

**The makers' tables, re-derived where my verdict rests.** I read 7239's sweep table and For root, 7245's section list and 7296's whole report after my first measures (a slip below):

| location | what I measured | result |
|---|---|---|
| now:13-31 | `git log` M0..TIP: 14 replayed, then T, `eeb75b6ea`, `ce14a0a75`, P, TIP, one parent each; first and last lines of W/7234 (T, REFUSED), W/7239 (`eeb75b6ea`, COMPLETE), W/7243 (`eeb75b6ea`, REFUSED), W/7245 (`ce14a0a75`), W/7250 (`ce14a0a75`, SAFE), W/7264 (P), W/7275 and W/7292 (each P, REFUSED), W/7296 (TIP); `gh pr view 367`: `CLOSED`, `mergedAt` null, closed 10:43:39Z, head `54a806cb5`; ten paths `tipeqZ=y` | true |
| now:26-28 | the two refusals' grounds: W/7275's B1 on the bridge paragraph, no unit byte; W/7292's B1 on a manifest comment, no byte of the unit's code or tests | true |
| now:33-37 | the naming rule, above | true, and stays true at a further signing |
| now:42-45 | 23 saves, `head-pattern True`, blank, body equal | true |
| now:47-53 | 23 names: tag, vantage, `-rN-`, worker; `prep` to `prep-r5`; the CI review named outside the glob (`saves.py`: `named outside the glob ['DOOR-CI-367-libration-door.md']`, `glob - rows []`) | true |
| now:55-56 | the 17 lane saves' carried forms: NEW 0 under each copy, private-reference 0, guard passes | true today; A8 |
| now:57 | held: 7234, 7147, 7178 and the review on a screen row, 7113 on a guard line; carried and ending REFUSED: 7148, 7179, 7243, 7275, 7292 | true; A5 |
| now:57-59 | lane order: unit's nine, 7225, 7239, 7243, 7245, 7250, 7264, 7275, 7292 against heads T, `eeb75b6ea`, `ce14a0a75`, P | true |
| now:61-102 | each door's For root list against that door's report (7275's at its line 211, 7292's at its line 206) and the review's grounds and advisories | true; A1 on two words |
| now:109-115 | `facts.py`: 16 FINAL.md present (five makers, five prechecks, six doors); the seven four-digit tokens named; REC's 2,527 names hold none of the 23 numbers | true |
| now:211-234 | `saves.py`: 17 pins equal; the 5 held reasons re-screened today (section 7) | true today; A8 |
| now:538-639 | `coverage_8000.py`: each door `missing [] extra []`, 7275 `ids 9 rows 9`, 7292 `ids 8 rows 8`, `ids in reports 96 ids in rows 96 rows 63`; each new row's disposition read against W/7275/FINAL.md's and W/7292/FINAL.md's Advisory sections | true |

**No other universal the sweep missed is falsified, on my reading.** I tried each refused model's class against the package: a title wider than its act (7220), against the rule rows (section 3); a door named that did not run (7214), since every door the texts name has a FINAL.md and a save, and the signing door is named only by placeholder; each count over its population (7232), section 6; a cite on a moved main (7156), `cites.py` reads 14 cites, none in a file moved since B outside the unit, none missing; a comment's claim (7162), every comment line of the manifest read; a ruling outside the law list (7083), above; a phrase a founder file repeats (7243, 7275), section 7; a number the next signing falsifies (7292), the naming rule above.

**now:57, my own reading** (the brief's tip:42). A report is kept back for what its bytes hold, never for its verdict. Root's entry of 2026-11-05 11:17 IST held 7234 for the screen's row in its carried bytes, the least new text, and no refused sentence quoted into main. The first and third concern what the report's bytes hold, the second the route; none is its verdict. True, and narrower than root's weighing: A5.

**The law list's total as to ruling 5.** `scripts/rulings_added.py` (equal to door 7292's capture by `diff`): the unit's added lines name ruling 5 at `test_intake.py:645`, `:700`, `:856` and `test_sms_inbound.py:1137`, and no text's own words name it (`named outside the list []`). Not false: A6.

## 3. The word on ruling 127 (mandate 3)

I judge the sentence at now:148 (and its gloss at now:104-105), not root's reading, against `exchange/RULINGS_2026-09-30.md:43-47` on M. Its first limb restates the ruling's two cases, and `reserved_word_hit` does both (`scripts/rule_rows.py` on the merged tree, `evidence/rule-rows.txt`, equal to door 7292's capture: one longer, two longer, the same longer twice and three longer True; a longer word beside another word False; each short word alone and inside a text True; an emoji alone and each split form False). "names neither a text of more than one longer reserved word with no other word … nor the whitespace match" is true as words: the ruling's lines do not mention a text made only of several longer words, nor whitespace. "which this unit also holds and pages" is true of the tree and discloses it. The competing reading, carried as doors 7243, 7250, 7275 and 7292 carried it, is that the ruling's line on the longer words inside a longer text reaches a text of two of them, in the direction opposite to the tree; I do not read it so, since "names" is the sentence's own measure: A7.

## 4. What is carried, not a ground (mandate 4)

7212's A1 and 7213's A1 (root's dated correction after landing), 7147's A4 (the same correction), 7213's A2 (main's shape, on PENDING), `tripwire.py:188`'s known SEALED row, and Q-012 section 1.1's fixed words in the register entry's Revert and Ceiling lines. I read Q-012 section 1 whole and widen none of them. `facts.py`: lines 98 and 132 of `tripwire.py` share one string, length 10, so 7212's A1 is located as its row says.

## 5. Run (mandate 5)

GATE-ACTIVE was absent and the oracle count 0 before the runs (`ls` and the brief's `awk` line at 19:15:38Z, which printed `0`; test-agent count 3, under 12) and through each run: the runner (door 7292's, worker changed, `scripts/run1_8000.py`) polls both and never wrote `evidence/gate-waits.txt`, so the total wait is 0 s. Worker 8000, serially, macOS, `PYTHONDONTWRITEBYTECODE=1`, on my merged tree `9c3f02e52` (`scripts/modules_8000.sh`, `runs/`). The module list is maker 7239's (`test_pii`, `test_fictional_register`, then the map check) with `test_intake` and `test_sms_inbound` added. Load is the 1-minute average at each start (`runs/loads.txt`); the host was heavily loaded.

| module | interpreter | start | load | result |
|---|---|---|---|---|
| test_intake | Python 3.14.3 | 19:15:54Z | 39.56 | `Ran 24 tests in 83.467s` `OK` |
| test_sms_inbound | Python 3.14.3 | 19:17:23Z | 57.37 | `Ran 23 tests in 684.486s` `OK` |
| test_fictional_register | Python 3.14.3 | 19:28:59Z | 284.75 | `Ran 13 tests in 164.274s` `OK` |
| test_pii | Python 3.14.3 | 19:31:47Z | 327.15 | `Ran 18 tests in 149.167s` `OK` |
| test_intake | venv Python 3.12.14 | 19:34:23Z | 343.21 | `Ran 24 tests in 176.641s` `OK` |
| test_sms_inbound | venv Python 3.12.14 | 19:37:25Z | 374.83 | `Ran 23 tests in 672.056s` `OK` |
| test_fictional_register | venv Python 3.12.14 | 19:49:01Z | 401.62 | `Ran 13 tests in 108.905s` `OK` |
| test_pii | venv Python 3.12.14 | 19:50:52Z | 363.03 | `Ran 18 tests in 105.767s` `OK` |
| `tools/archmap.py --check` | system | 19:52:50Z | not read | rc 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

No red, so no re-run and no run at main was owed. `git status --porcelain --untracked-files=no` on the merged tree after the runs: 0 lines (`runs/modules.txt`). `docker ps -a` names holding my number after the runs: 0.

No new member-facing string enters, by 7225's measure: confirmed. `W/7225/scripts/memberwords_7225.py <C> M TIP` (sha256 16 hex `8902c9d9505908da`), its text column masked in the pipe (`evidence/memberwords.txt`), equals door 7292's capture by `cmp`: `app.py` added 0, removed 4; `quarantine_read.py` and `damper.py` added 0; `intake.py` added 1, the sealed key; `tripwire.py` added 9, the rule's tokens and versions; `app.py routes equal True 15`. This report drafts no member word.

## 6. Each generated text's truth (mandate 6)

`scripts/facts.py`, `evidence/facts.txt`:
- **What changes (msg:21):** `commits 19 merges 0`; `co-author naming the model 19`; `files 13 + 2587 - 41`; `per-file figures 13 bad 0`; the manifest `(added, +639)`.
- **The merge (msg:23-26):** 11 files at the tip's blob (`replay-more.txt`) plus the register and the map by their rules.
- **The numbers (msg:31):** entry 45 by `check`; landing notes on M read 37 to 44; last migration `0133_native_refusal_reaches_triage.sql`, `sql in unit []`; 14 bound files, one differing (journey 1); `def test_` by AST 17 to 24, 33 to 34, 13 to 23, so 7, 1 and 10 added; `SEALED` 12 rows, `unit paths in it []`.
- **The law list (msg:33-49):** door 7083's B1 measure, `outside the law list 0`, `named outside the list []`; the law list's 14 rulings equal the rulings the texts name.
- **The doors (msg:51-63):** 12 carried = 11 lane door saves + the signer; 16 = those 12 + 4 held door reports (7234, 7147, 7178, the review); of the carried, REFUSED 5 (7148, 7179, 7243, 7275, 7292, each `last` by `carry.report`) and SAFE 7 (7139, 7170, 7204, 7212, 7213, 7250 and the signer); the "as of this commit" scope keeps the count true of any report written after it.
- **The records (msg:65, the log entry, the READMEs):** lane 17 (11 door, 6 maker), held 5, `22 other` = 17 + 5; part 1, 8 files, 350,720 bytes in the hand; part 2, 9 files, 357,641 bytes; `README row mismatches 0`; the signer's row is a placeholder whose round cell the engine fills from the save name, so it will read 5.
- **The advisories (msg:67-130):** 54 rows quoted and 9 by id make 63, the manifest's `[[decisions]]` count; `heldwords.py`: the longest run of words any held door's row shares with its report is 4 (equal to door 7292's capture).
- **The revert line is in the reviewed-reversal form:** msg:136 and the register entry's Revert line (a reviewed reversal pull request); `grep -c 'git revert'` prints 0 over the message, its bridged form, the banner, the log entry, the manifest and the register addition.

## 7. The saves and the screens (mandate 7)

`scripts/saves.py` (`evidence/saves.txt`): `glob matches 22 names 23 lane 17 held 5 final M-GS1-EM2-prep-r5-7296-report.md`; `glob - rows []`, `rows - glob ['DOOR-CI-367-libration-door.md']` (named by path, as now:51-53 says); all 23 `head-pattern True blank True body==FINAL True` (the review's body equals root's copy less its one final empty line, as now:44-45 says); 17 lane rows `pin True`; every typed `last` equals `carry.report`'s; `guard passes` on 22, and 7113, held, `REFUSED digest-claim`. The final maker's sha256 equals DRY-STAMP.json's.

**Ruling 241, `--textfile`** (`scripts/screens_8000.py`, `evidence/screens.txt`). Instruments: `W/6509/scripts/r241_6509.py`, sha256 16 hex `52c7294d196ffd55` (shipped), and two copies made by me with only its M line set, to M (`61a8c0b275d584e2`) and to M0 (`a4123e7aaba66f2f`), each digest equal to door 7292's copies. Founder files: 23 at 19:15Z before the screens, the newest A52's (`evidence/founder-files-start.txt`). `DONE rows 193 19:54:51Z`; every row `exit=0` on 23 founder files:

| item | each of shipped, M-set, base-set |
|---|---|
| land-msg.txt, dry/land-msg.txt | PRIOR 8 |
| log-entry.txt | PRIOR 4 |
| the manifest | PRIOR 7 |
| banner.txt and the joined wrapped banner | PRIOR 5 |
| banner-wrapped.txt; README-doors.md | PRIOR 3 |
| each other README; DRY-STAMP.json | PRIOR 1; none |
| carried forms of the 17 lane saves and the final maker's | no NEW |
| 7147, held | NEW 1 shipped, 0 M-set, 0 base-set (length 26, a founder file) |
| 7178, held | NEW 2, 1, 1 |
| 7234, held | NEW 1, 2, 2 (one row against a founder file, one against a rulings file on main) |
| the review, held | NEW 1, 1, 1 (its line 125, length 24, a rulings file) |
| the 22 saves raw and the 19 commit messages (shipped, M-set) | NEW only in the raw forms of 7147 and 7178 and 7234 (5 rows); messages none |
| the bridged message (section 2) | PRIOR 8, NEW 0 |

**No text in E/out, no manifest row, no lane or final-maker save and no bridged form reads NEW.** The held rows match the reasons the manifest states (now:230-234): 7234 and the review at least one run at the base, 7147 one under the older tree and none at the base, 7178 one at the base, 7113 on the guard.

**Person data and private references** (`scripts/priv.py`, `privref.py`, `privlook.py`). Main's `carry.guard` over 78 items (the texts, the manifest, each save raw and carried, the 19 messages, the bridged message) refuses only the raw and carried forms of the held 7113. The texts and the manifest have 0 private-reference lines; `email total 0`; the ten-digit shape in 7204 and the seven-digit shape in 7225 are the span and the worker-number shape doors 7250, 7275 and 7292 named, neither a telephone number. The lane saves' private-reference pattern lines (7170, 7204) are folder words counted in a table, and the founder-file names in 7148's and 7275's carried forms are file names, not hold-close text; door 7243's A6 class. Fictional data only: the unit's fixtures are `555-01xx`, `example.edu` and fictional ids.

## 8. KEEP-BRANCH (mandate 8)

`scripts/hexids.py` (`evidence/hexids.txt`): `resolving 105`, `NO ORIGIN HEAD in a text, manifest or unit file: []`, `NO ORIGIN HEAD, saves only: []`. TIP, P, `ce14a0a75`, `eeb75b6ea`, T, `a1e36dc73` and the other replayed commits stand on `claude/gs1-prep-7225` alone; Z, `adfd12f64`, `a882f4ac7` and the unit's original commits on `claude/gs1-em2-recut-7113` alone; `54a806cb5`, which the carried saves of 7264, 7275 and 7292 name, on `claude/keep-gs1-pr367` (and, by ls-remote, `refs/pull/367/head`). Each is on origin today.

## 9. The clock and this report's screen

At finish, 19:55:42Z, `git ls-remote` read the five refs of section 0 as at start (`cmp` of the two selections: equal; `evidence/lsremote-finish.txt`), so the base above stands. The founder files numbered 23 at 19:15Z, before my first screen, and 23 at 19:55Z, the newest still A52's, so the screens' corpus did not move. GATE-ACTIVE was absent at every read; total gate wait 0 s. DECISIONS records at 2026-11-10 01:10 IST (19:40Z) a founder-ordered drain with a hard cut at 01:55 IST; my module runs had ended at 19:52:50Z, before I read it, and I started no test after. I screened this file in its saved form with `scripts/selfscreen.sh`: the header line naming door 8000, a blank line, then these bytes, under all three copies, with main's `carry.guard` under the save name `DOOR-GS1-EM2-banner-r5-8000.md` and counts of private-path classes (`evidence/self-screen.txt`). The final form reads PRIOR rows only under each copy, with no NEW row; `guard passes`; every private-path count is 0.

## BLOCKING

**None.**

## Advisory

- **A1. "this commit" in two new comment sentences changes its referent at the squash.**
  - now:83 and now:89 each say what "this commit" does for doors 7275's and 7292's refusals. On the branch the phrase means maker 7296's commit `b097408f0`; in main's tree, beside a landing message whose own "this commit" means the landing commit, a reader may take it as the landing. Both sentences are true under either reading: neither commit moves a unit byte for door 7275's ground, and each makes door 7292's cure in the manifest's words alone. The phrase is new at TIP (`grep -c` prints 0 in the manifest at `ce14a0a75` and at P). The class of door 7212's A5.
- **A2. A54, recorded after my brief was registered, bears on hand text of this kind.**
  - DECISIONS 2026-11-10 00:41 IST records A54 (in no founder file, so the screens' corpus did not move). Its third item, as root records it, concerns whether the hand's own account of which door read what, in which round, may stand in text that enters main; the manifest's comments at now:13-31 and now:61-102 are such an account. Its fourth item fixes ruling 241's corpus per landing at its dry, which is how I screened.
  - My brief was registered at 00:39 IST, two minutes earlier, and its charter blocks only on behaviour, security or a false sentence; none of those comment sentences is false (section 2). Root's rule for in-flight units in that entry speaks of counts. Whether A54.3 reaches a unit already in signing is root's to say, before the run.
- **A3. Two carried headings now describe a head this landing does not land.**
  - msg:61-62 and the banner quote the B headings of doors 7275 and 7292, each about P; door 7292's speaks of a manifest sentence that TIP no longer holds and of the round its own save holds. Both are attributed quotations whose opening headings name tip `ab851b19a`, and now:25-29 says what each was on. Maker 7264's carried For root item 6 likewise names a next signing round the record later passed, as maker 7296's For root item 2 says; msg:65 says a maker's report is a claim. Not the hand's sentences; recorded so a reader of main is not surprised.
- **A4. The Landing-Basis's ruling-13 limb and the log entry's cited-rulings sentence on the bridged path.** Door 7275's A1 and A2 and door 7292's A7 stand unchanged (rows at msg:114-115 and msg:129): read with the paragraph, the message discloses the RED capture and CI's stand-in, and the paragraph names the founder's bridge by date alone, with nothing outside the law list by door 7083's measure.
- **A5. now:57 and root's reason.** True over its population; root's entry of 11:17 IST weighed more than the sentence says (doors 7243 A1, 7250 A2, 7275 A4, 7292 A3).
- **A6. The law list and ruling 5.** Not false, as section 2 reads it (doors 7243 A3, 7250 A3, 7275 A5, 7292 A4).
- **A7. The word on ruling 127.** now:148 stands, with the competing reading in section 3 (doors 7243 A2, 7250 A1, 7275 A3, 7292 A6).
- **A8. Counts on a live corpus, and the date.**
  - now:55-56's lane universal and now:230-234's reasons are measured on 23 founder files, the newest A52's; a later founder file can move them with no byte of the unit moving, until A54.4's pin is installed.
  - The texts carry 2026-11-10, which moves at the host's midnight, IST (18:30Z on 2026-11-10). `run` refuses a package whose date has moved (`tools/landing/__main__.py:117` on M, as door 7292 read it), and the bridge refuses the same (`bridge_a44.py:126-127`).
- **A9. KEEP-BRANCH, for root.** `claude/gs1-prep-7225`, `claude/gs1-em2-recut-7113` and `claude/keep-gs1-pr367` must outlive the squash: the texts and carried saves name commits held on them alone (section 8).

## Could not verify

- The bridged paragraph's real fields at the coming gate: its tree, capture name, digest and web line. I used my merged tree, a zero digest and the earlier gate's fields as stand-ins; only fixed words carried door 7275's run, and every rendering read NEW 0.
- CI's verdict, and Linux Python 3.12: my 3.12 rows are a macOS venv.
- The doors' walks at Z and the route behaviour: read, not re-run. I rest on the blobs being equal and on the modules' witnesses. W-RW-END and `test_overlay_release` I did not run, since the brief names no such run.
- `check_landing` on this head and the range-mode screen: not named by the brief.
- Any module beyond the four, and the full suite, over the merged tree: the gate and CI read them.
- That no close paraphrase of a ruling stands in the texts: the screens see shared runs, not meaning.
- The manifest digest the READMEs print (`99305c4e…`) is the engine's digest with the signing door aside, not the file's plain sha256 (`f4aabb81…`); I did not re-derive the engine's form.
- Whose session the link in the trailer is: the same link stands in the earlier landed manifests, which is all I can read.

## Slips, disclosed

1. One line of `evidence/replay-more.txt` was mangled by zsh's `:e` modifier on an unbraced `$X:exchange…`; the file says so, and the braced re-run below it reads `4111efd73349 4111efd73349`. The same class hit one `grep` for "this commit" over the earlier manifests (`:t`); the braced re-run printed 0 for each.
2. The member-words command ran in a pipe into `sed`, so the exit status I printed was `sed`'s; the capture equals door 7292's by `cmp`, so the script ran to its end.
3. I read the makers' tables (7239's, 7245's headings, 7296's whole report) after my first measures, against the brief's "first".
4. I started three wait loops on the same screen file (two of them moved to the background by the tool); they only read the file.
5. Words on my terminal: ruling 127's lines on M, Q-012 section 1 whole, DECISIONS entries of 2026-11-05 09:28 and 11:17 IST and 2026-11-09 13:38 IST to 2026-11-10 00:41 IST, 7234's BLOCKING section, the CI review's G1 and advisories, door 7275's Advisory section, door 7292's and maker 7296's reports whole, the bridge file whole and its paragraph in both forms, and the landing texts. None is copied here beyond engine lines quoted as results.
6. Models read: doors 7292's report whole, 7275's Advisory section, the first and last lines of 7234, 7239, 7243, 7245, 7250, 7264, 7275, 7292 and 7296, and 7239's For root. The other named models and their briefs I did not open; door 7292 read them, and its scripts are the ones I ran.
7. My clones hold whole trees, walled names included. I opened none; tree-wide reads were `git grep` on named paths or named paths alone.
8. No write in E or in H. My clones and merged tree stand in `<S>`, never pushed.
9. The first saved-form screen of this report read NEW on one run of my own words, length 25, in my line on the bridge's fourth sentence, against a founder file. I re-worded that line, and the next screen read PRIOR only (`evidence/self-screen-draft1.txt`, `-draft2.txt`).

## For root

- **Save and place this report** as `DOOR-GS1-EM2-banner-r5-8000.md`; the naming rule at now:35-36 gives that name.
- Nothing here moves a byte of the unit or a count. The drain DECISIONS records at 01:10 IST stops your run until his CONTINUE; if that comes after 18:30Z on 2026-11-10, the texts' date has moved and `run` refuses: dry again, screen again (the bridged form included) and sign again.
- Weigh A2 (A54.3 and a unit already in signing) before the run; it is not a ground under my brief.

SAFE
