# RECORDS DOOR 4537 — the seventh records landing of 2026-09-25 (#227 at `c24edb3f`; its split part 7a, #228 at `351dba98`)

*Written 2026-09-25 08:18 IST (02:48Z, from `date`). Door 4537 made none of this landing and spawned no agents. Worktree `~/Work/.libration-platform-worktrees/door-4537`, detached at `c24edb3f491640be6a3bc8985d0e192b8421eb7c`; base `origin/main` = merge-base = `d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8`; `git status --porcelain` → 0 lines at the end. I wrote only under `…/scratchpad/door-4537/` and this file. Model: Opus 5.5 (the harness's id `claude-opus-5-5[1m]`); the effort the run asked for is not visible to me. Every search excluded the walled paths; no walled path was opened. Person-data and the build machine's account name are named by class and count, never by value.*

Range: 2 commits — `8a09d130` (M-1, cherry-picked from `336bd8cc`) and `c24edb3f` (the landing); 39 paths, +14,565 / −16.

## The mandate, item by item

**(1) The five deterministic checks** — `python3 evals/check_landing.py --base origin/main --head HEAD` in the worktree; exit status read directly, not through a pipe: `EXIT=0`.
```
check_landing: base origin/main  head HEAD  2 commit(s)  39 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 3 path(s) checked; 2 standing, 1 declared by this landing's landing-append-only trailer
  · exchange/THE_HANDOFF.md +186 -0
  · fix_plan.md +2 -0
  · session/HANDOFF_LOG.md +2 -0
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · c24edb3 declares: unattended · rulings 89 99 100–118 · exchange/RULINGS_2026-09-25.md (r
  · 8a09d13 declares: unattended · ruling 89 · rulings 100–113 · exchange/RULINGS_2026-09-25
• digests: ✓ 1 claim(s) added, 0 checkable against the tree
  · 2d503190e8ffac5b  - — NOT CHECKABLE (no such path at head)
• person-data: ✓ clean over 14565 added line(s) in 39 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

**(2) Append-only.** For every path that exists on main and changes here: `git show origin/main:$f | cmp -s - <(git show HEAD:$f | head -c $n)` with `n` = main's byte size:
```
PREFIX main=15770 head=19090 +3320 evidence/NEXT_FREE.md
PREFIX main=53160 head=53447 +287 evidence/doors/m3-archmap-2026-09-25/BYPASS-4532.md
PREFIX main=39858 head=40145 +287 evidence/doors/m3-archmap-2026-09-25/DOOR-4531.md
PREFIX main=47739 head=48026 +287 evidence/makers/m3-archmap-2026-09-25/MAKER-4529.md
NOT-PREFIX main=77899 head=79625 +1726 exchange/CAPABILITY_LEDGER.md
PREFIX main=124118 head=133686 +9568 exchange/DOCKET-2026-09-24.md
PREFIX main=24234 head=36513 +12279 exchange/PRESUMED_RULINGS.md
NOT-PREFIX main=131424 head=148407 +16983 exchange/THE_HANDOFF.md
PREFIX main=16169 head=21235 +5066 exchange/digests/cost-ledger-2026-09-24.md
NOT-PREFIX main=805 head=1057 +252 exchange/enacting-testing-doctrine-2026-09-24/COMMIT-MESSAGE-DRAFT.txt
PREFIX main=1263 head=1965 +702 exchange/enacting-testing-doctrine-2026-09-24/README.md
NOT-PREFIX main=2471 head=3481 +1010 exchange/enacting-testing-doctrine-2026-09-24/apply_pointer.py
PREFIX main=1531895 head=1532809 +914 fix_plan.md
PREFIX main=108494 head=109010 +516 session/HANDOFF_LOG.md
```
Every append-only record the brief names is a byte-prefix extension. The four NOT-PREFIX files are the expected ones: `THE_HANDOFF.md` is +186 −0 by `git diff --numstat` (insertions inside the file, no line removed — the checker's append-only test and M-1's declared trailer); `CAPABILITY_LEDGER.md` is +12 −8 (the counts block regenerated, G-J1-b's state cell moved — the ledger's own law, item 7); the pointer package's draft (+6 −4) and script (+11 −4) are rewritten proposals, the exception the brief names (advisory A3). **`exchange/RULINGS_2026-09-24.md`, `exchange/TESTING_DOCTRINE.md` and `exchange/CHECKER_CHANGES.md` are not changed at all** — their blob ids are equal on main and head (`c53313fe…`, `5745f358…`, `54368b70…`) and on the evidence branch's tip; see B1.

**(3) The banner facts.** Re-derived and correct: the nine presumed rulings (nine `## PR-1x` headings added, PR-11…PR-19); rulings 100–118 (`## 100` … `## 118`); ruling 103's "Monday 09:30 IST"; ruling 105's two quotations (elisions only); "two went against the hand's recommendation" (115 and 116 carry "(the hand had recommended …)"); #224 and #226 MERGED (22:07:01Z, 22:47:31Z), #225 CLOSED with the CI door's CHANGES_REQUESTED at 22:30:51Z and #226 APPROVED at 22:47:09Z, #202 CLOSED 2026-09-24T20:20:13Z (IST 2026-09-25), #206 MERGED 12:09:58Z; main's M-2 counts (200 rows; 14/69/20/19/61/17; GREEN 54 · AMBER 58 · RED 58 · WAITS-FOUNDER 13 · SCOPE 12+2+3); the door accounts copied in the docket against the reports on main or in this landing — 4525 advisories 5 / could-not-verify 6, 4531 8/4, 4532 8/6, 4533 12/5, 4531 SAFE ×3, 4532 NO/YES/NO, 4515's four verdicts and 13/8/5/4 advisories, and the quotations of 4515's re-checks and of the CI door's #225 grounds found verbatim; the investigators' counts against their own tables — the map's §3.3 (3 · 49 with the per-AC split · 5 · 6 · 4; F-gated 6/1/4/2), G0 (171/171, 16 KEEP, 47 σ, 0/0/0), G8 (281: 278/1/2; 62: 50/11/1; 54 of 432), G7 (529; 292+5+214; FOLD 0; DELETE 18; 432/315/117), G4b (227; 173/8/2/3/7/34; 71 σ not run), G5 (100 = 65+35; 64+2+32; 1/1; 24 unnamed E\*), G3a (137; 23+90+4; 10+5; FOLD 5; D26, D3); the parked-package verdicts (digest lines 38–42 equal 4530's §3 lines 249–253 after the list numbers, by a Python comparison: 5 EQUAL); M-1's T-1 windows (`gh run list …` → 61 runs / 4 extra attempts before, 23 / 0 after). **Not correct, or not derivable:** the 2026-09-24 register's total and the rows under it (B2); six further digest figures (B3); two send-time or disagreeing figures (A4).

**(4) The hedge never promoted.** The OpenSSL could-not-verify of doors 4506/4510 stays AMBER in the digest and the ledger; 4531's "narrowed, not closed" and 4533's could-not-verify list are carried; the new ledger rows L-S4 and G-J1-b2 carry `unsettled: … not established`; the two promise questions stay the founder's. I found no could-not-verify restated as a measurement. Two relays drop or shorten a door's words without strengthening them (A8 Linux byte-equality stated bare beside the doors that could not verify it, with its CI source on main; A9 the CI door's carried hedge on its #225 ground 4.1).

**(5) Nothing of his.** No sealed path and no never-open lane (check 1; `git diff --name-only … | grep -E '^(sheets/|exchange/founder-lane/|exchange/sealed-lane/|crucible/ANSWERS)|DOSSIER|\.env'` → no match). No removed line carries ⌁ or ⚑ (0); the 14 added lines that carry one are quotations inside door and maker reports, not filled blanks. The repository's own patterns (`packages/spine/pii.py` `EMAIL`, `PHONE`, `DIALLING_URI`) over every added line: one email class only, the disclosed role address, on 6 added lines in **5** files (DOOR-4515.md 1, DOOR-4525.md 2, MAKER-4503/4505/4508 1 each); no phone; one `DIALLING_URI` hit in the map, which is the prose "SMS: `POST /webhooks/sms/inbound`" (a shape false positive). **Another class is present that pii.py does not check:** the build machine's account name in home-directory and scratchpad paths — 25 occurrences in 16 new files (B4).

**(6) The re-emitted reports.** All eight files touched by the loss say so at their head: G0, G3a, G4b, G5, G7, G8 and the testing inventory ("RE-EMITTED FROM CONTEXT …"; the inventory's "Re-emitted from the investigator's context …"), and the map ("Restored from the investigator's transcript …"). That is seven re-emissions, not six (B1(v)). Their headline counts equal the docket's first-hand-back figures, item by item as in (3). The map's body is byte-faithful: lines 3–770 hash to `2483f33da7a73bfb…`, the sha the ledger pins (A7). DOOR-4525's first report is byte-faithful: its first 372 lines hash to `45eaf23f9b768928…`, the docket's pin (D25:7). The parked-packages report carries no replay note (A15).

**(7) The ledger rows.** `PYTHONPATH=. python3 -m unittest packages.spine.tests.test_capability_ledger` → `Ran 3 tests … OK`, exit 0. `PYTHONPATH=. python3 -m packages.spine.tests.test_capability_ledger` → exit 0 and the counts; the `## Counts` block extracted from the ledger `cmp`s equal to that output (`COUNTS-BLOCK-EQUALS-MODULE-OUTPUT`): 204 rows; loop 16, ac 69, journey 22, integration 19, refusal 61, scope 17; GREEN 54, AMBER 60, RED 60, WAITS-FOUNDER 12, SCOPE-PHASE-2 12, -4 2, -5 3, SUPERSEDED 1. The four new rows: L-S4.machine-done AMBER (mechanism `—`, admitted by `unsettled:`; its cited D24:22 says the store accepts a machine `done`), L-S7.zero-audience RED, G-J1-b2 AMBER (mechanism `render_body`, `unsettled:`), J-1.outsider RED — two AMBER, two RED, as the digest says; G-J1-b `SUPERSEDED→G-J1-b2`. Evidence paths are tracked in this landing. Two readings are advisory (A6).

**(8) The log line and the subject.** At `c24edb3f` the log line and the message disagree with the hunk (B1). The subject's other clauses are carried by the hunk; the PR title is shorter than the subject (A1).

## The split

- **7a** = `origin/claude/land-records-7a-2026-09-25` at `351dba98` (#228, OPEN), merge-base `d68cc7ad` = main. #227 is CLOSED (02:32:58Z).
- `git diff --stat 7a tip` → the nine files under `exchange/investigations/` (+10,521 lines, absent from 7a) and `session/HANDOFF_LOG.md | 2 +-` (the log line reworded). Nothing else differs.
- `comm -3` of the two path sets against main → exactly the nine investigation files.
- The M-1 picks are the same bytes: `git rev-parse <tip>~1^{tree} <7a>~1^{tree}` → `2fab13aa7d2335b7ba488f6281d40de89b00dc44` twice.
- The hand's announced parts — 7b G7; 7c the inventory, the map, G0, G3a, the parked packages; 7d G5, G4b, G8 — are 1 + 5 + 3 = 9 paths, the same nine as a set.
- **7b, 7c and 7d do not exist yet.** `git branch -r --list 'origin/claude/land-records-7*'` lists only `-7-` and `-7a-`. Their byte-identity to the tip is not verified.
- What I reviewed is 7a plus the nine investigation files, with one difference, the log line. B1 applies to 7a's message and log line as quoted there. B2 and B3 apply to 7a's content. B4 applies to 7a's seven evidence files and to all three later parts.

## BLOCKING

**B1. The landing message and the log line mis-describe the hunk — the ground on which the CI records door refused #225 ("the landing message undercounts the doctrine appends it carries").** (i) The message says the landing carries "exchange/RULINGS_2026-09-24.md, … exchange/TESTING_DOCTRINE.md, exchange/CHECKER_CHANGES.md … as byte-prefix extensions of main's copies". `git diff --name-status origin/main HEAD` lists none of the three. Their blobs are identical on main and head. The doctrine's §8.4–§8.7 reached main with `d68cc7ad` (#226), and register entry 3 with `7cebfb2d` (#224). So the subject's "the doctrine's appends" names bytes already on main. 7a's message repeats the three-file sentence verbatim, 7a's log line says "the doctrine's appends", and the three files are unchanged on 7a too. (ii) The log line at `c24edb3f` reads "rulings 100–113 …, the presumed rulings PR-11…PR-16, …, the doctrine's §8.5". The hunk carries rulings 100–118 and PR-11…PR-19, and no doctrine change. 7a's log line cures the two ranges and keeps "the doctrine's appends". (iii) "DOOR-4525.md (its first report, REFUSED; the unit's re-checks follow with the unit)" is wrong: the file carries the first report (lines 1–372) and its first re-check, `## Re-check (99bdd4c5)` at line 374 with B3, A6–A10 and a closing "REFUSED". 7a says "(its first report, REFUSED)". (iv) "found one class in six evidence files": the role address is on 6 added lines in 5 files. (v) "the dispositions of G0, G3a, G4b, G5, G7, G8 — six of them re-emitted …". Seven files are re-emitted and say so at their head, the testing inventory among them (D25:148). Read as six of the nine, the count is false. Read as the six dispositions, the message leaves the inventory's re-emission out. Cure (the orchestrator dispatches it; I commission nothing): reword the message and the log line of each part to name only what its hunk carries — no "doctrine's appends", no three unchanged files, the re-check inside DOOR-4525.md, five files, seven re-emissions. Nothing append-only needs rewriting: the log line is new in this range.

**B2. The rebuilt 2026-09-24 register carries 22 of main's rows a second time. The digest's cost figure counts 14 of them twice, and a measured figure M-1 relies on is lost.** Main's copy is 112 lines and the landed copy 142, a byte-prefix. Of the 30 appended lines, 22 (lines 114–135) re-state rows already in main's copy under the same worker id and task. The pairs are 4469 61↔114, 4476 67↔115, 4480 71↔116, 4484 73↔117, 4483 74↔118, 4486 78↔119, 4489 83↔120, 4494 87↔121, 4493 88↔122, 4495 91↔123, 4492 92↔124, 4500 95↔125, 4501 96↔126, 4502 97↔127, 4504 99↔128, 4505 100↔129, 4506 101↔130, 4508 102↔131, 4510 103↔132, 4514 106↔133, 4512 107↔134 and 4515 109↔135. Some copies keep the same tokens, tool uses and wall time but have lost the verdict word: line 88 reads "door: U11e-c — SAFE | … | 307,961 | 71 | 25.5 min", and line 122 reads "door: U11e-c —  | … | 307,961 | 71 | 25.5 min". Others are stale forms, such as "(usage pending)" or "~400,000 (its own account …)", where main's row has the measured figure. D25:140 says the register was rebuilt "as main's copy plus the night's rows (exact duplicates dropped)"; these copies are not exact, so they stayed. The digest §6 gives "128 rows, 37,149,440 tokens (sub-agent tokens; increments, never cumulatives)". That figure reproduces over the landed file only under a rule the record never states: rows whose worker cell starts with a digit and whose tokens cell starts with a plain number (awk → `rows 128 sum 37149440`). Under the same rule, lines 114–135 contribute 14 rows and 3,290,692 tokens that are already counted in main's rows; without them the figure is 33,858,748 over 114 rows. The digest says it copied its figures "by the commands in the docket", but the docket prints no command for them: D25:141 gives the results only. The rebuild also lost a measured figure. THE_HANDOFF §12 (line 2522) and D25:34 give "9 maker rows … 548,960 (4513, R-1)", read from the 119-line register `26204fb5…`. That version is in no tracked commit I searched. The landed 4513 row (line 137) reads "~520,000 (its own account; the notification's figure pending)". §12's own printed awk over the landed file prints `door: 28 rows, 121,821 (4514) – 487,494 (4492)` and `maker: 7 rows, 148,834 (4496) – 443,229 (4505)`. That is not §12's 16 and 9 rows, although §12 says main's ranges "differ until" this landing. Why it blocks: this is a figure presented to the founder as copied, overstated by a register this landing rebuilt wrongly. The register is the measurement record that §3.18 and the worker-register rule rest on. Cure: append a dated correction line to the register naming lines 114–135 as re-statements of main's rows (never summed) and giving 4513's measured figure. Add a dated correction, pointing back to the digest, with the corrected total and its counting rule printed. Give §12 a dated line saying its source file is not in the tree, or re-pin it to a tracked one.

**B3. Six further figures in the digest are presented as copied ("Every figure below is copied from its source by a command"). Each is false or has no source.** (a) §0: "24 agents ran through the night; each is in the register with its cost". 24 is the register's row count at send time (rows 1–24 sum to §6's 6,387,037). Those rows name 15 distinct agents: 4517, 4519, 4520, 4521, 4523, 4524, 4525 and 4527–4534. G3b's investigator 4518 ran through the night (D25:3, D25:147) and has no row in either register. (b) §1: "Landed since the last digest (main moved from `2a52b6a9` to `d68cc7ad` …)". The last digest, `exchange/digests/2026-09-24.md:6`, records "`main` = `b3c9bc5a`". gh lists 33 pull requests merged after 09:00 IST on 2026-09-24 (#180 … #223). `2a52b6a9` is main after #223 (D24:188). (c) §1: "the third re-check is running". DOOR-4525.md carries one re-check, and the review dispatched at 07:42 IST on `7a0c070a` (D25:140) is its second. (d) §3: "the ten can-it-fail controls stay", with PR-17's "the ten controls" and "nine guard tests and W-1b's". G8's own §6 table flags eight tests §7c-2: P18, P19, P36, P47, P48, P49, P53 and W-1b's scanner control (`… | grep -c '| §7c-2 |'` → 8). Its prose says "nine". The 13 deletions by the letter minus the five the hand sends to the batch (V044, P22, P24, P50, P58) leave 8. No source gives ten. (e) §3: "it keeps nineteen tests the letter would delete". "nineteen" occurs nowhere else: `git grep -n -i nineteen` over the dockets, the presumed rulings, the doctrine and the handoff finds only digest line 33. G8's 8 plus G7's 14 controls is 22, and 15 of G7's 18 stay (D25:120). (f) §7: "carry the build machine's home-directory path (your account name) eight times". The three M-3 files carry it 1, 1 and 2 times on main, 4 in all. This landing's own appended notes say the same ("1 time(s)", "1 time(s)", "2 time(s)"), and D25:129's "8" is the same slip. Why it blocks: these are false counts presented as copied (§3.3, §3.18; #96, #218). Cure: a dated correction pointing back to the digest that gives each figure with its source and command, and a dated note under PR-17.

**B4. A person-data class beyond the disclosed one is present, and two appended sentences say it is not.** The landing message says the pre-scan "found one class … nothing else". The build machine's account name, inside home-directory and scratchpad paths, occurs 25 times on 23 added lines in 16 new files. Seven are evidence files: DOOR-4525.md 1; MAKER-4509, 4503, 4505, 4508 and 4513 1 each; MAKER-4511 2. The other nine are all the investigation reports: the map 2, G0 2, G3a 2, G4b 1, G5 1, G7 4, G8 2, the parked packages 1 and the inventory 3. I counted with `grep -o` on the two path forms, compared against `$HOME`'s component without printing it. The one other `/Users/…/` match is the fictional `/Users/example/`. This landing's own record treats that string as person-data. The CI records door on #225 reported it as "a person-data FACT, value withheld … a personal-looking name". D25:129 calls it "his name, his machine, his private repository" and sets the cure: "evidence copies land with the home path written as `~`". Yet the digest §7 says "every evidence copy landed after #225 writes it as `~`", and the note this landing appends to each M-3 file says "every copy landed after #225 writes it as `~`". Both are false in the landing that adds them. Check 5 is clean because pii.py does not check names ("NOT CHECKED … names"), and 327 files on main already carry this class. Why it blocks: it is the charter's ground "a person-data class beyond the disclosed one", and the three appended notes are false statements of record. Cure, the hand's choice: write `~` in the sixteen new files with a first-line disclosure, as #226 did; or disclose the class in each part's message and correct the two sentences by dated notes.

## Advisory

- **A1. #227's title is not its landing commit's subject** (§4.7 item 4). The title ends "…the measuring system's design, M-1, the registers, NEXT_FREE retired"; the subject continues "…the doctrine's appends, …, fix_plan's final banner, the ledger rows for rulings 115–118, the night's reports, the reboot's recovery". #228's title equals 7a's subject.
- **A2. The unattended basis and the named checker** (§4.7 item 8). #227's message names no checker. 7a's names "records door 4537 … its report is cited on every part" before the report existed. Cite the verdict, not the dispatch.
- **A3. The pointer package's draft and script are rewritten, not "extended".** `COMMIT-MESSAGE-DRAFT.txt` is +6 −4 and `apply_pointer.py` +11 −4. The README's appended note of 2026-09-25 discloses what changed; the landing message's word "extended" does not.
- **A4. The 2026-09-25 register has three flaws.**
  - It has no header row; line 1 is a data row.
  - The digest's "24 rows, 6,387,037 tokens" is rows 1–24 only. The landed file has 32 rows, 30 of them measured, summing to 6,705,707. The digest was sent before rows 25–32; say "at send time".
  - Two re-emission rows give first-emission sizes that disagree with the reports' own heads:
    - G4b: "the first had 1,577", against the head's "626 lines".
    - G7: "the first had 6,338" (and D25:120's "6,338 lines"), against the head's "6,326 lines as first written".
- **A5. NEXT_FREE's retirement line states a false rule.** It says "every dispatched worker has a row there from its dispatch". At this tip, 4535 and 4536 (spent by NEXT_FREE's own 07:42 line), 4537 and 4518 have no row in either register. The rule as written, the largest id plus one, yields 4535, a collision.
- **A6. Two ledger readings.**
  - G-J1-b's superseded row names the rulings file and D25 as evidence. The law asks for "the landing that superseded it", and D25 never mentions G-J1-b.
  - G-J1-b2 is AMBER on `packages.spine.notify.templates::render_body`, but render_body has no opt-out logic (read at `templates.py:500-560`). Its own evidence says whether the first email carries an opt-out is "not established". Ruling 116's asked text says "no production route lets a member opt out of email before a first email".
  - "At least partly built" (AMBER) against RED is the hand's reading; the test admits it.
- **A7. The map's pinned sha no longer matches the landed file.** The ledger header on main pins `capability-map-INV-4526.md` at sha256 `2483f33da7a73bfb…`. The landed file hashes `f70824a4b17de7f4…` because of its two restoration notes. Its lines 3–770 hash `2483f33da7a73bfb…`, which shows the restoration is byte-faithful. State the span, or re-pin.
- **A8. Linux byte-equality is stated bare beside doors that could not verify it.** The digest §1 says "byte-equal to regeneration on Linux and this Mac" in the M-3 line. Doors 4531 and 4532 list Linux byte-equality under could-not-verify in every round. Its source is CI: register entry 3 on main says "Linux byte-equality is established by CI's shard job at the landing", and #224's six shards are `success`. Cite CI (§3.17).
- **A9. D25:129 drops the CI door's carried hedge on its #225 ground 4.1.** The hedge reads: "I judged the PR body exactly as supplied to me; if it was truncated in transit, that is a defect of the evidence handed me and not a finding against the maker". The relay is not stronger than the door, but §3.5 carries hedges verbatim.
- **A10. D25:81 closes a sentence the door did not close.** It quotes 4532 as "…It is a weakening against the `eb58d6f3` base." The door's sentence continues "…base the coordinator named." (BYPASS-4532.md:249).
- **A11. D25:7 names the wrong filing path for 4525's report.** It says `evidence/doors/u11i-2026-09-24/DOOR-4525.md`; the report lands under `u11i-reterminalize-2026-09-24/`, as D25:32 says.
- **A12. D24:177's date list omits one of its eight entries.** It says "The 8 entries that follow, dated 20:55–21:36 and 22:18 IST". The eight include the 22:11 IST entry (line 184), which the list leaves out.
- **A13. The digest §3 has unfilled time labels.** It reads "(4521, handed back )", "(4524, read by the hand )", and three times "read by the hand see the docket for the clock".
- **A14. A docket quotation no longer matches the landed G0 report.** D24:186 quotes G0 "from its own text": "…Every disposition is KEEP, so no deletion or fold batch follows from this group." The landed re-emission reads "Every disposition is KEEP." (line 212). The counts are equal and the re-emission is disclosed, but the quotation now points to text the tree does not hold.
- **A15. Two smaller report points.**
  - The parked-packages report is a transcript replay (D25:140) with no note at its head, unlike the map.
  - G8's §6 prose ("the nine §7c-2 controls") disagrees with its own table (eight); this feeds B3(d).
- **A16. My own slips, disclosed.**
  - My first capture of the checker's output went to a file at the scratchpad root. I moved it into `…/scratchpad/door-4537/` at once.
  - My scratch directory is named `door-4537`, not the bare worker id.
  - My read-only check commands began with `cd <worktree> &&`. I wrote no record and nothing in any worktree.

## Could not verify

- **The later split parts.** Whether 7b, 7c and 7d, once cut, are byte-identical to the tip's nine investigation files. They do not exist on origin yet.
- **The re-emissions against their first emissions.** Whether each re-emitted report's text, beyond the headline counts the docket copied at first hand-back, equals its first emission; those are lost. This includes the first emissions' true line counts (G7 6,338 or 6,326; G4b 1,577 or 626).
- **The register version `26204fb5…`.** It is not in the last 40 evidence-branch commits touching the file. I did not search further, so I cannot say what its lines 113–119 held.
- **Replay fidelity of the other reports.** Whether the door and maker reports replayed from transcripts are byte-identical to their originals. Only DOOR-4525's first report (prefix sha = the docket's pin) and the map's body (= the ledger's pin) have a pin I could test.
- **M-1's rows, beyond my spot checks.** I checked the cited lines of E-1, E-4, E-5, E-6, E-9 and E-11 and the T-1 query. I did not re-count each row's CI cycles.
- **Two digest items.** The digest §5 "Still yours" items (ruling 67's missing numbered entry; F-8.2(d)).
- **CI on #227 and #228.** CI is not in my mandate. The CI door's could-not-judge on #227 is the coordinator's report to me; I did not read it.
- **This door's cost.** No token counter is visible to me.

REFUSED

## Re-check (6ccd6c75)

*Appended 2026-09-25 08:34 IST (03:04Z, from `date`). The report above stands unedited. Door 4537 again made none of it and spawned no agents. The worktree was moved to `6ccd6c7549b4ab7bbfafdfa8d61e7411fba15fd3` (`claude/land-records-7v2-2026-09-25`) with `git -C … fetch -q origin && git -C … checkout -q 6ccd6c75`; merge-base with `origin/main` is `d68cc7ad`; `git status --porcelain` → 0 lines at the end.*

### R0. What was run

- **The checker:** `python3 evals/check_landing.py --base origin/main --head HEAD` → `EXIT=0`, "✓ all five checks clean" (40 paths; append-only checked on `THE_HANDOFF.md` +188 −0, `fix_plan.md` +2 −0 and `session/HANDOFF_LOG.md` +2 −0 only; person-data clean over 14,876 added lines).
- **The byte-prefix test of (2), repeated for every path that exists on main:**
  - PREFIX: `DOCKET-2026-09-24.md`, `PRESUMED_RULINGS.md`, `TESTING_DOCTRINE.md` (+1 line, new in v2), `cost-ledger-2026-09-24.md`, the pointer README, `fix_plan.md`, `HANDOFF_LOG.md`.
  - NOT-PREFIX: `evidence/NEXT_FREE.md` (+30 −1), the three M-3 evidence files (+5 −1, +5 −1, +6 −2), `CAPABILITY_LEDGER.md` (+14 −8), `THE_HANDOFF.md` (+188 −0), the pointer draft and script.
- **The ledger:** `python3 -m unittest packages.spine.tests.test_capability_ledger` → `Ran 3 tests … OK`. The `__main__` counts `cmp` equal to the ledger's block (`COUNTS-EQUAL`): 204 rows; GREEN 54 · AMBER 59 · RED 61 · WAITS-FOUNDER 12 · SCOPE 12/2/3 · SUPERSEDED 1.
- **The M-1 pick:** `3cc56535` adds the same lines as the maker's `336bd8cc` (sha of the added lines `21109a51b1081481…` both). The landing adds one dated note under §12.

### R1. The first round's grounds, their state at 6ccd6c75

| Ground | State | Evidence |
|---|---|---|
| B1 (i) three unchanged files named as carried | CURED in `6ccd6c75`'s message; **OPEN in #229's**, the part that lands | #229's commit `7cc2c166` still says "exchange/RULINGS_2026-09-24.md, DOCKET-2026-09-24.md, TESTING_DOCTRINE.md, CHECKER_CHANGES.md, evidence/NEXT_FREE.md and … cost-ledger-2026-09-24.md as byte-prefix extensions of main's copies"; RULINGS_2026-09-24 and CHECKER_CHANGES are identical to main (B5) |
| B1 (ii) the log line's ranges and "the doctrine's §8.5" | **OPEN, regressed** | `6ccd6c75`'s log line is the first cut's text again: "rulings 100–113 …, the presumed rulings PR-11…PR-16, …, the doctrine's §8.5". #229's log line has the right ranges and "the doctrine's appends" (one correction line under §8.6) |
| B1 (iii) DOOR-4525.md called "its first report" | **OPEN, wider** | The file now carries the first report (REFUSED, line 374), the re-check at `99bdd4c5` (REFUSED, line 660) and a second re-check at `7a0c070a` (B4, REFUSED, line 877). Both messages still say "(its first report, REFUSED…)" |
| B1 (iv) "six evidence files" | CURED in `6ccd6c75`; OPEN in #229 | #229 still says "one class in six evidence files" |
| B1 (v) six vs seven re-emissions | CURED | "the other seven re-emitted from context, each disclosed at its head" |
| B2 the register's 22 repeated rows | CURED | 120 lines = main's 112 + 8; `awk` over worker ids finds no repeated id; M-1's printed awk gives door 16 rows 121,821–487,494, re-check 3 rows 23,332–79,084, maker 7 rows 148,834–443,229, exactly as the new note under §12 says |
| B2 the digest's total | **PARTLY** | "114 measured rows, 33,858,748 tokens" reproduces only under an unprinted rule: worker id starting with a digit and tokens a plain number (`awk` → `rows 114 sum 33858748`). The file has 115 rows with a measured figure (the `guide` row, 48,504, is excluded), 33,907,252 in all. §6's heading still says "copied from the two registers by the commands in the docket", and the docket prints none (`grep -F 33,858,748` finds it only in the digest) (B8) |
| B3 (a) agents | CURED | 27 distinct worker ids in the 2026-09-25 register's rows (`awk … sort -u`), as stated |
| B3 (b) since the last digest | CURED | `b3c9bc5a` is #179's merge (00:33:25Z), the last digest's main; 33 merged 03:30Z–18:30Z on 09-24, plus #224 and #226, makes 35 |
| B3 (c) U11i's refusals | **OPEN, reworded** | "door 4525 refused twice (B1, B2; then B3 …)": the landed report carries three REFUSED verdicts, and the same sentence reports the second re-check's new edge (B7) |
| B3 (d) "the ten controls" | **PARTLY** | PR-17's dated note and the doctrine's correction say eight; the digest's G8 line (§3, line 27) still says "the ten can-it-fail controls stay" (B7) |
| B3 (e) nineteen | CURED | "eight controls in G8 and fourteen in G7 …, twenty-two in all, plus one fixture guard" is derivable (D25:120; G8 §6 table) |
| B3 (f) eight times | CURED | "on 1, 1 and 2 lines" |
| B4 the account name in new files | CURED for the 16 new files | 0 occurrences of the account string on added lines; each new file's first line discloses; each change from the first cut removes only lines that carried the name. **But the cure was also applied to four files already on main (B6)** |

### R2. The advisories, their state

- **Cured:**
  - A1: #229's title equals its subject.
  - A2: #229's trailer cites "the review: records door 4537's re-check of 6ccd6c75".
  - A4: header row; the re-emission rows quote the heads' sizes, 6,326 and 626; rows for 4518, 4535, 4536 and 4537.
  - A5: the rule now reads "every dispatch writes its row there before the agent starts"; its own command gives `| 4542`, and no dispatched id in the record lacks a row.
  - A6: D25 names G-J1-b's supersession; G-J1-b2 is RED with `—`.
  - A7: the pin note in the ledger header.
  - A9–A12 and A14: dated D25 lines, each pointing back.
  - A13: time labels 02:42, 03:47, 04:00, 04:52 and 05:08 IST, equal to D25:78, 120, 121, 135 and 137.
  - A15: the parked report's head note.
- **A3:** cured in `6ccd6c75` ("REWRITTEN (prepared proposals, not records)"); open in #229 ("the pointer package extended").
- **A8: not applied.** Digest line 17 still reads "byte-equal to regeneration on Linux and this Mac", with no CI citation.
- **A16:** mine; nothing to cure.

### R3. The split (v2)

- `git diff --stat 7cc2c166 6ccd6c75` shows two things. The nine files under `exchange/investigations/` are absent from #229 (+10,541). `session/HANDOFF_LOG.md` differs by one line, #229's own log line.
- `comm -3` of the two path sets → exactly the nine investigation files.
- The M-1 trees are equal: `2fab13aa…` for both picks.
- So #229's content is the tip minus `exchange/investigations/`, apart from the log line.
- 7b–7d are not cut yet, so their bytes are not verified.

### BLOCKING at 6ccd6c75

**B5. B1 is not cured in the landing that merges, and is only partly cured in the full branch's message.** #229's landing commit `7cc2c166` carries every B1 sub-point I refused, word for word:
- the three-file sentence;
- "DOOR-4525.md (its first report, REFUSED)";
- "one class in six evidence files";
- "the pointer package extended";
- "a dated note appended to the three M-3 evidence files".

The last is false in a new way (B6). `6ccd6c75`'s message has four defects:
- It says "nothing else is touched; files identical to main are not named", yet it does not name `exchange/TESTING_DOCTRINE.md`, which this tip changes (+1 line, the correction under §8.6).
- It files `THE_HANDOFF.md`, `evidence/NEXT_FREE.md` and the three M-3 files under "APPENDED (byte-prefix extensions of main's copies)". `cmp` says none of the five is a byte-prefix of main's copy.
- It says the account name "occurred in 20 of the new files". Only 16 are new; the other four already live on main.
- It keeps "(its first report, REFUSED; the unit's re-checks follow with the unit)" for a file that carries two re-checks.

The full branch's log line is the first cut's text again: "rulings 100–113 …, PR-11…PR-16, …, the doctrine's §8.5". D25:190's account of my refusal describes B1 as the three-file point alone and drops sub-points (ii)–(v). That is the relay error of §8 ("a ground dropped from another door's list"), and the log-line ground is the one left uncured. Cure (the orchestrator dispatches it; I commission nothing):
- Regenerate #229's message, and each later part's, from the file list of its own hunk.
- Name TESTING_DOCTRINE.
- Call THE_HANDOFF "lines added, none removed", not a byte-prefix extension.
- Describe DOOR-4525.md as the first report and two re-checks.
- Replace the full branch's log line with one that names what it carries.
- Append a dated D25 line carrying my B1's five sub-points in my words.

**B6. The re-cut rewrites four files that are already on main, while notes appended in the same commit say they are not rewritten.** The four files and their `git diff --numstat` against main:
- `evidence/NEXT_FREE.md`: +30 −1. One of main's lines, a `grep -rho … briefs/` command carrying the account path, is replaced, and a new first line is inserted.
- `evidence/doors/m3-archmap-2026-09-25/DOOR-4531.md`: +5 −1.
- `evidence/doors/m3-archmap-2026-09-25/BYPASS-4532.md`: +5 −1.
- `evidence/makers/m3-archmap-2026-09-25/MAKER-4529.md`: +6 −2.

In each M-3 file, main's line or lines with the account path are replaced by `~` forms, and a "Landed copy: … written as `~` / `<user>` in this copy" line is prepended. At the bottom of the same file, this commit appends: "this landed copy carries the build machine's home-directory path on 1 line(s); … The lines above are not rewritten (append-only)." That note is false in the file that carries it, and it contradicts the file's own first line. The brief lists NEXT_FREE and the three M-3 evidence files among the append-only records, and the law is "never edit evidence". My B4 cure named the sixteen new files only. Why it blocks: the charter's ground "an append-only file rewritten", plus a false statement of record. Cure:
- Restore main's bytes in those four files and keep only appended notes that say truthfully that the landed lines carry the path.
- If the founder wants landed evidence redacted — it is his name, and the same class sits in 327 files on main — that is its own act. It needs its own basis and must be disclosed as a rewrite, never as an append.

**B7. Three figures in the digest are false at this tip, one of them new.**
1. §1, line 19: "door 4525 refused twice (B1, B2; then B3 …)". DOOR-4525.md, landed here, carries three REFUSED verdicts (lines 374, 660, 877), and D25's 08:08 line records the third, B4, before the digest's "Sent 08:26 IST".
2. §3, line 27: "the ten can-it-fail controls stay as the guards' own teeth". This contradicts the digest's own PR-17 line ("eight controls in G8"), PR-17's dated note and the doctrine's correction, all of which say eight.
3. §2, line 23: "four rows for your rulings 115–118 (two AMBER with the witness owed, two RED)". The A6 cure moved G-J1-b2 to RED, so at this tip the rows are L-S4.machine-done AMBER, L-S7.zero-audience RED, G-J1-b2 RED and J-1.outsider RED: one AMBER and three RED. The ledger's own counts (AMBER 59, RED 61) show the move.

Why it blocks: counts presented as copied that their sources contradict (§3.18). Cure: correct the three lines. The digest has not landed, so a correction in place is lawful, as the hand did for §7.

**B8. The digest's 2026-09-24 cost figure still carries no definition.** "114 measured rows, 33,858,748 tokens" is true only for rows whose worker id starts with a digit and whose tokens cell is a plain number. The record prints that rule nowhere. By its own words it is false: the register has 115 rows with a measured figure, because the `guide` row's 48,504 is measured and left out, and they sum to 33,907,252. §6's heading still says "copied from the two registers by the commands in the docket", and the docket prints no command for either total. This is the part of B2's cure ("the corrected total and its counting rule printed") that was not done. Cure, one line: print the rule and the command beside the figure, or give 115 rows and 33,907,252 tokens.

### Advisory at 6ccd6c75

- **A17. The new 4522 row in the 2026-09-24 register has lost its verdict word.** It reads "door: R-1 the engine unit — ; 5 advisories …"; DOOR-4522.md ends "SAFE". This is the same stripping as B2's repeated rows, on a row that is genuinely new.
- **A18. #229's log line says "the doctrine's appends" for one appended line.** The line is the correction under §8.6. Name it.

### Could not verify at 6ccd6c75

- **The later split parts.** Whether 7b–7d, once cut, equal this tip's nine investigation files.
- **DOOR-4525's second re-check.** Whether its appended text (lines 662–877) is the door's own bytes. It carries no pin I could test.
- **The redactions against the agents' originals.** Whether each "nothing else differs from what the agent wrote" holds. I checked only that each change since the first cut removes lines that carried the account name. The originals of the re-emitted and replayed files are not in any tree.
- **The first round's items.** They stand as written above.

REFUSED

## Third re-check (85b84eeb)

*Appended 2026-09-25 08:42 IST (03:12Z, from `date`). The two sections above stand unedited. Door 4537 again made none of it and spawned no agents. The worktree was moved to `85b84eeb11b9b8681aaf70489e04ca7f3bf9652c` (= `origin/claude/land-records-7v3-2026-09-25`) with `git -C … fetch -q origin && git -C … checkout -q 85b84eeb`; merge-base with `origin/main` is `d68cc7ad`; `git status --porcelain` → 0 lines at the end.*

### T0. What was run

- **The checker:** `python3 evals/check_landing.py --base origin/main --head HEAD` → `EXIT=0`, "✓ all five checks clean" (40 paths; person-data clean over 14,868 added lines).
- **The categories, re-derived from the bytes by my own loop over `git diff --numstat origin/main HEAD`.** NEW if the path is absent on main; PREFIX-EXTENSION if `git show origin/main:$f | cmp -s - <(git show HEAD:$f | head -c $n)`; LINES-ADDED-NONE-REMOVED if not a prefix and 0 deletions; REWRITTEN otherwise.
  - Result: NEW 25 · PREFIX-EXTENSION 11 · LINES-ADDED-NONE-REMOVED 1 (`THE_HANDOFF.md` +188 −0) · REWRITTEN 3 (`CAPABILITY_LEDGER.md` +14 −8, `apply_pointer.py` +11 −4, `COMMIT-MESSAGE-DRAFT.txt` +6 −4).
  - The message's four lists, parsed, `diff` equal to mine: `MESSAGE CATEGORIES EQUAL MEASURED (40 paths)`.
  - Every stated "+N lines" matches numstat: NEXT_FREE +27; the M-3 files +2, +2, +2; DOCKET-24 +14; PRESUMED +112; TESTING_DOCTRINE +1; cost-ledger-24 +8; README +2; fix_plan +2; the log +2.
- **The ledger:** `python3 -m unittest packages.spine.tests.test_capability_ledger` → `OK`. The ledger is unchanged since v2 (`git diff --quiet 6ccd6c75 HEAD -- exchange/CAPABILITY_LEDGER.md`), and its counts block still `cmp`s equal to the module's output.
- **Person-data, by pii.py's patterns over every added line:** the role address only, in 5 files (DOOR-4515 1, DOOR-4525 3, MAKER-4503/4505/4508 1 each). No phone.
  - The account string occurs 0 times on added lines.
  - 16 new files open with the "Landed copy" disclosure; 0 files already on main do.
- **Nothing of his:** no removed line carries ⌁ or ⚑; no walled path is in the diff.

### T1. The grounds, their state at 85b84eeb

| Ground | State | Evidence |
|---|---|---|
| B1 / B5 the messages and the log lines | **CURED** | Both messages are lists measured from the hunk (T0; T3 for #230). The full log line names "rulings 100–118", "PR-11…PR-19", "the doctrine's §8.6 correction line" and "door 4525's report on U11i with its three REFUSED verdicts". DOOR-4525.md carries REFUSED at lines 374, 660 and 877, described as "its first report and its two re-checks". D25's 08:37 line carries B1's five sub-points (A21) |
| B2 the register | CURED (since v2) | 120 lines, no repeated worker id; §12's note reproduces |
| B6 landed files rewritten | **CURED** | NEXT_FREE and the three M-3 files are PREFIX-EXTENSION (+27, +2, +2, +2). Their notes now say "those lines are not rewritten (a landed record is append-only); every NEW file … writes the path as `~` / `<user>`", true against the bytes. The message says "no file already on main is rewritten for it" |
| B7 the digest's three figures | **CURED** | "door 4525 REFUSED three times (B1, B2; then B3 …; then B4 …)" matches the report's three verdicts. The G8 line says "the eight §7c-2 can-it-fail controls (by G8's own §6 table)". §2 says "one AMBER … and three RED … (GREEN 54 · AMBER 59 · RED 61)", matching the ledger (L-S4 AMBER; L-S7, G-J1-b2, J-1.outsider RED) |
| B8 the cost rule | **CURED** | The rule is printed beside each total. My awk of that rule ("tokens cell begins with a number, the first figure") → `cost-ledger-2026-09-24.md: rows 115 sum 33907252` and `cost-ledger-2026-09-25.md: rows 35 sum 7765437`, equal to the digest |
| B3 (a), (b), (e), (f); B4 | CURED (since v2), unchanged | as in R1 |

### T2. The advisories, their state

- **Cured:**
  - A17: the register's line 116 reads "door: R-1 the engine unit — SAFE; 5 advisories …", matching DOOR-4522's "SAFE".
  - A18: the log line names "the doctrine's §8.6 correction line".
  - A5 still holds at this tip: NEXT_FREE's own command → `| 4542`.
- **Open — A8:** digest line 17 still reads "byte-equal to regeneration on Linux and this Mac", with no CI citation. Both M-3 doors list Linux under could-not-verify; register entry 3 and #224's six green shards are the source to cite.
- **A19. #230's basis trailer names the review that refused.** It reads "(records only; the review: records door 4537's re-check of 6ccd6c75)". That re-check REFUSED (its section above). The review this landing lands on is the present re-check of `85b84eeb`. Under the charter's letter this is advisory, because it describes the review, not the hunk. But if #230 merges as it stands, main's permanent record names a refusal as its review (§4.7 item 8). **Cure before the merge:** re-cut #230's landing commit with the trailer naming "records door 4537's third re-check of 85b84eeb". It is a message-only change; the tree stays `021511fb`'s.
- **A20. D25's 08:29 line describes v2 without a correction pointing back to it.** It says "the account name written as `~` / `<user>` in 20 new files" and "2026-09-24: 114 measured rows". In v2, four of the twenty were files already on main (my B6), and 114 was the unprinted rule (my B8). The 08:37 relay of those grounds implies both corrections, but no dated line points back to 08:29.
- **A21. D25's 08:37 line claims my wording for all five sub-points.** It introduces them with "In its words:", but only (i) is my text. Sub-points (ii)–(v) are the hand's paraphrases. They are accurate, but they are not quotations.

### T3. The split (v3)

- **#230** is `origin/claude/land-records-7a-2026-09-25` at `021511fb` (OPEN; title equals subject); merge-base `d68cc7ad`.
- `git diff --stat 021511fb 85b84eeb`: the nine files under `exchange/investigations/` (+10,541) are absent from #230, and `session/HANDOFF_LOG.md` differs by one line, #230's own log line.
- `comm -3` of the two path sets gives exactly those nine files.
- The M-1 trees are equal: `2fab13aa…` for both picks.
- #230's content therefore equals the tip minus `exchange/investigations/`, apart from its log line.
- **#230's message list equals its own hunk.** Measured the same way as T0, 31 paths: `PR-230 MESSAGE LIST EQUALS ITS HUNK`. Its "+N lines" figures match numstat.
- #230's log line names what the part carries, and says the investigations follow in 7b–7d.
- **7b–7d are not cut yet.** Their byte-identity to this tip's nine investigation files is not verified. The hand must show `cmp` equality for each part when it is cut.

### BLOCKING at 85b84eeb

**None.** I found no false count or figure presented as copied, no hedge promoted, no append-only file rewritten (every file on main is a byte-prefix extension except the three the message names as REWRITTEN under their own law or as proposals, and THE_HANDOFF with lines added and none removed), no sealed or walled path, no person-data class beyond the disclosed ones (the role address; the account name only where written as `~` / `<user>` and disclosed), and no message that mis-describes its hunk. A19 must still be cured before #230 merges.

### Could not verify at 85b84eeb

- Parts 7b–7d, not yet cut.
- Whether DOOR-4525's second re-check (lines 662–877) is the door's own bytes; it carries no pin I could test.
- Whether each redacted new file is otherwise exactly what its agent wrote; the originals are in no tree.
- CI on #230; it is outside my mandate.
- The first two rounds' could-not-verify items stand as written.

SAFE
