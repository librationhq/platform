*Saved verbatim by the orchestrating hand from door 5157's SubagentHandback message (a fresh door's test of the Codex handoff prompt, version 3: REFUSED on two blocking findings — the first hour contradicted the pins section's design; the signing banner door's brief dropped the read of the sixteen substituted copies — with nine advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback2.py at 02:27 IST, 2026-10-16. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR-HANDOFF-TEST-5157.md: door 5157 tests the Codex handoff prompt, version 3

## STATE

- **Clock (IST, read with `date`):** opened at 02:13:27 and closed at 02:25:17 on 2026-10-16.
- **What I tested:** `exchange/session-2026-10-11-claude/HANDOFF-TO-CODEX-2026-10-16.md` in H.
  - 94 lines, 42,103 bytes, sha256 beginning `124e62a740134d83`. That matches STATE:2017's sha16.
  - The file was last changed at `54c4279ab`. H's tip moved during my read: `0e35f8604` (chapter-close §9a/§8a), then `f1b388f19` at 02:13:34 (my launch row in STATE and the cost ledger). Neither commit touched the prompt.
  - H's porcelain was 0 at open and at close. I read the prompt whole, twice.
- **The diff:** `git diff --no-index --word-diff` of `<S>/engine/HANDOFF-v2.md` (91 lines, 38,666 bytes, sha256 beginning `61f6834a3467c57c`, the bytes door 5156 refused in round 2) against v3.
- **What I read beside it:**
  - At `f1b388f19`, with `git show`: CHAPTER-CLOSE-2026-10-16.md whole (148 lines), and STATE's last forty entries. The prompt's grep `grep -n '^- \*(' | tail -40` gives lines 1978–2017 of 2,017.
  - Both of door 5156's reports, whole.
  - THE_HANDOFF §8 and its index, and the §4 and §9–§10 headings.
- **My clone:** a fresh clone of GitHub main at `<S>/5157/clone`, tip `fafca3cf0`.
  - I fetched `claude/appeals-recut-4976` and `claude/landing-engine-5143` into that clone only. I fetched nothing into H.
  - I ran no test module. My only Python run was `pii.non_fictional_pii`, loaded by file path with `python3 -I`.
- **`gh` (reads only):** `pr list --state open` and `api …/branches/main`.
- **Cleanup:** I deleted all of `<S>/5157/` at 02:25. `ls` answers "No such file or directory".
- **My slips:**
  - One read-only loop ran `cd "<my clone>" && for …`. That is a `cd` in a command chain, the class E-3 names. It had no effect outside my clone.
  - Two `grep -o` calls hit ugrep's complexity limit and printed nothing. I re-ran them as fixed-string greps and a Python slice.
  - My tool outputs showed my own scratch paths, which hold the account name. No such path is in this report.

## THE EARLIER FINDINGS

Each finding from door 5156's two reports is marked taken, partly taken or not taken, with the v3 line where it was taken.

**Round 1 (`DOOR-HANDOFF-TEST-5156.md`):**
- **r1-B1 (four sentences stated as settled; no tip): the four sentences are taken; the tip is partly taken.**
  - Taken: `:47` now reads "at the handoff … measure it yourself". `:47` makes the MB-1 signature conditional on §9, and chapter-close §9 names `DOOR-CHAPTER-CLOSE-5155.md` (present, SAFE). `:48` says RUN-1 was TERMINATED with no report. The round-18 report is present (293 lines).
  - Partly: a tip is now pinned by §10's design (`:92`), but `:47`, `:83` and `:86` were not aligned with that design (B1).
- **r1-A1 (worker ids): taken, at `:37`.** One residue: "5157 at the handoff" is false at the tip. The register's largest id is 5157, and that id is me (`grep -o '^\| *[0-9]{4}'` over the cost ledger at `f1b388f19` gives 5157 as the maximum). See A3.
- **r1-A2 (the appeals' road): taken, at `:54` (a)–(e).** One residue: what the signing report must cover (B2).
- **r1-A3 (the founder's quoted text): taken.** `:3` carries the never-carry mark, `:11` says "he confirms them verbatim", and chapter-close §8a corrects §8.
- **r1-A4 (the successor's branch): taken in form, at `:86`.** The base it names is the wrong commit (B1).
- **r1-A5 (trailers): taken, at `:21` and `:41`.** The basis form, the session line and the co-author are now one fork.
- **r1-A6 (THE_HANDOFF's superseded passages): taken, at `:88`.** All named subsections exist on main: §0.1:38, §4.1, §4.6, §4.8b, §4.10, §9.2:2139, §9.4:2291, §10.3:2377, §10.4:2407. The adapter's no-scheduler fact is at `:71`.
- **r1-A7 (merge discipline): taken, at `:41`.** `tools/door.py:113-115` reads "Exit 2 … posts it as a COMMENT: never an APPROVE, and never a REQUEST_CHANGES".
- **r1-A8 (twelve small corrections): all taken.**
  - Hours 09:00 and 21:00, and the ledger-move lines: `:71`.
  - `--out` and `--part`: `:43`. A nit: `__main__.py:223` gives `--part` a default of 1; it is not required.
  - Rulings 257 and 258: `:25`.
  - No agents directory: `:37`.
  - "Count them": `:34`.
  - The engine's round-5 report already saved: `:56`.
  - The REFUSALS path: chapter-close §8a.
  - `SELECT body`: `:76`.
  - `uptime` and the capture directories: `:68`.
  - The grep for the last forty entries: `:32` and `:83`.
  - Door 5137's two headings verbatim: `:48`.
- **r1-A9 (`<S>`'s urgency and the codex/* branches): taken, at `:5` and `:36`.** `ls-remote --heads` gives 209 `claude`, 50 `codex`, 3 `checkpoint`, 2 `archive`, 1 `founder`, 2 records branches and `main`.

**Round 2 (`DOOR-HANDOFF-TEST-r2-5156.md`):**
- **r2-B1 (the signing order): taken.** `:54` orders (a) through (e), `:67` adds "the doored digests are the digests that land", and `:86` dispatches "ONLY the appeals' two ruling-123 doors".
- **r2-A1 (the basis form): taken, at `:21` and `:41`.** This is consistent with THE_HANDOFF §4.7 item 8.
- **r2-A2 (the ruling-123 pointer): taken, at `:25` and `:54`.**
  - Every precedent resolves: `appeals/DOOR-APPEALS-a-r2…r10-5063.md` and `-b-r2…r9-5064.md` on the session branch, and `evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md` and `-b-r2-5088.md` on main.
  - The cited lines open their rulings on main: ruling 123 at RULINGS_2026-09-30.md:15 and ruling 64 at RULINGS_2026-09-24.md:78.
- **r2-A3 (the disclosure review and the digests): partly taken.**
  - Taken: chapter-close §8a corrects §8 and adds this file as a reason the branch cannot be pushed.
  - Pending: the final review is deferred to "§8b, written with the pins". The final digest and his word are promised in STATE and §8 by `:92`. Neither exists yet, by design.
- **r2-A4 (§10): partly taken.**
  - Taken: the tip is pinned as the parent of the pins commit, with the commit's subject and its three files named (`:92`).
  - Not taken: the prompt's final sha256 is put in chapter-close and STATE, not in §10.
  - Not taken: no SUMS fingerprint for `<S>`.
  - Dropped: main's sha, every unit head and the 5155 report. v2's §10 listed them; v3's does not.
  - Not taken: the copy's size and file count. `:5` and `:32` promise them (and the commit count) "in §10", but §10's own design note does not list them.
  - Not cured: the trap r2 named, that step 4's equality "fails by construction". It still stands at `:83` and `:47` (B1).
- **r2-A5 (the `<S>` fallback): taken, at `:5`.**
- **r2-A6 (RUN-1): taken, at `:48` and `:58`.** The Docker image is left for his word in chapter-close §2a.
- **r2-A7 (the HANDOFF_LOG append): taken, at `:86`.** The branch's copy has 1,680 lines against main's 1,651 (`wc -l`).
- **r2-A8 (small fixes): taken except the Spotlight warning.**
  - Taken: the could-not-judge shape (`:41`); the awk replaced by the grep (`:83`); the REFUSALS path (chapter-close §8a); the figures moved to §10 (`:5`, `:32`); the banner report's name with its reason (`:54`).
  - Not taken: the load warning about Spotlight. `grep -F` for "Spotlight" and for "mds" each returns nothing.

**Verdict on the claim.** Chapter-close §9a and STATE:2016 say version 3 "takes it and all eight advisories". That is partly true: r2-A4 is partly taken, the Spotlight item is not taken, and r2's step-4 trap is not cured.

## THE FIRST HOUR

I walked §9 literally as the successor.
1. **The clock:** `TZ=Asia/Kolkata date` printed `Fri Oct 16 02:15:19 IST 2026`. As expected.
2. **The clone:** `git log --oneline -4` gave `fafca3cf` #337, `f3ed1644` #336, `35ce008d` #334, `4de20a16` #332. As expected. One aside: the command itself chains `&& cd <your clone> &&`.
3. **The pins:**
   - `grep CARD_SHA256 3_Engineering.md` prints `CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"`, plus two other matching lines from the file.
   - `shasum -a 256 1_Vision.md` gives `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`.
   - No drift.
4. **The branch and the record:**
   - `git branch --list` printed `+ claude/libration-phase-1-784211`, and `rev-parse` gave `f1b388f19…`. `rev-list --count fafca3cf0..branch` gives 394, and `fafca3cf0` is not an ancestor of the branch.
   - The equality with §10's sha cannot be run, because §10 is a placeholder.
   - **Once §10 is filled, this step's literal expectation fails by construction.** §10 pins the PARENT of the pins commit, while step 4 and `:47` expect the tip to equal it (B1).
   - The chapter-close record I read whole. The grep for STATE's last forty gives lines 1978–2017. As expected.
5. **`ls <S>/…`: not run.** My brief walls `<S>` and does not name this step. `:5` names the durable copy, and STATE:2014 records his word on it at 00:20, so the "ask him" branch of step 5 is moot.
6. **GitHub:** `gh pr list --state open` printed nothing (exit 0). The API gives main as `fafca3cf05ba1b347f7acb46300c9fe9c4bc96e5`, equal to the clone's tip. As expected.
7. **Step 7, described and not done.**
   - A literal successor runs something like `git worktree add -b <its branch> <path> <the §10 sha>`. That cuts its record from the parent of the pins commit, without §10's fill, without chapter-close §8b, and without STATE's entry holding the final digest and his word on the paste.
   - It then appends RESUME at a STATE tail that the pins commit has already appended past. That is two appends to one file's end, E-7's conflict class (B1).
   - Its first message is clear: the three-line trailers fork, the copy's presence, and any differing head.
   - The two ruling-123 doors would take ids 5158 and 5159 by the rule. The prompt's parenthetical would give 5157 (A3).

**Does §10's stated design detect drift?** Partly. Its core is sound: the pinned parent, then exactly one commit with a named subject and three named files. That detects any commit after the pins commit, and any rewrite that removes the parent from the branch's ancestry, but only if the successor runs something like `git log --name-only --format='%h %s' <§10 sha>..claude/libration-phase-1-784211`. No step gives that command. It does not detect:
- (a) A pins commit that edits lines of the prompt other than §10. "Touching only this file" does not confine the edit to §10. v3's doored digest (`124e62a7…`) is pinned nowhere, so the pasted bytes cannot be shown to be the doored bytes plus §10.
- (b) Uncommitted edits in the previous hand's worktree, which `:32` offers as a read path.
- (c) Drift on nine of the twelve unit branches. `:47` says "the heads … equal the ones named here", but only the appeals (`dcfb9c51b`), EM-1 (`dc0adf8ee`) and the engine (`4ef7625d4`) carry a sha. All twelve match `ls-remote` today.
- (d) Drift in `<S>`. Only a size and a count are promised, not the packages' SUMS.

## THE FIRST BRIEFS

Ruling 123's two doors on the appeals' journey-1 re-binding can be briefed without guessing at any material fact. Each fact and its source:
- **The branch and tip:** `claude/appeals-recut-4976` at `dcfb9c51b` (prompt `:36`; `ls-remote` agrees).
- **The rule:**
  - Ruling 123 at RULINGS_2026-09-30.md:15–19 (prompt `:25`). Its offered text gives both charges: "signed by an ordinary door AND a second door, charged only with 'does this bind unreviewed bytes or weaken the instrument?', answers NO in writing; one digest per changed file, the refusal recorded first, a register entry, a revert path".
  - Ruling 64 at RULINGS_2026-09-24.md:78 (`:25`).
- **What moved: the register's round-18 note.** The prompt `:54` points to it. I read it with `git show origin/claude/appeals-recut-4976:exchange/CHECKER_CHANGES.md`: `### 33 · round-18 note …` at :1743. It gives:
  - the digest move `754072608c3c…` → `8af2dbf8a955…` (71,173 bytes, +6 −4, two comments);
  - the refusal at 23:53:59, then "source contract OK" at 23:54:05;
  - journey 5 unmoved;
  - "Doors owed on this re-binding: ruling 123's two";
  - door 5063's earlier signature at `75407260…`;
  - the revert.

  I re-measured journey 1 at `dcfb9c51b`: sha256 `8af2dbf8a955eff0…`, 71,173 bytes. They match.
- **The file names:** `packages/spine/tests/test_journey_1_member_reports.py` comes from the note's refusal line. The binding file `tools/stranger_sources.json` is named neither by the prompt nor by the note. It is derivable from `git show --stat dcfb9c51b` (7 files, +33 −12, the contract file among them) and from ruling 123's reading at :19.
- **The shape:** the precedents at `:54` (above).
  - Derivable from those precedents: the second door's charge combines ruling 64(b) and 123 (door 5064 round 9's own title reads "rulings 64(b)/89/235 and 123"). A successor reading only `:25`'s "a third door" next to `:54`'s "two doors" could count three (A6).
  - Not given: the report file names, beyond the precedents' convention (`appeals/DOOR-APPEALS-a-<id>.md`).
- **Pacing and the walls:** `:54` "at most two agents running modules at once"; `:68` the load rule; `:69` `SPINE_TEST_WORKER` an integer; `:27` the walls; `:37` the last-line verdict.
- **The worker ids:** the rule is at `:37`. The figure next to it is stale (A3).
- **Where the reports are saved:** implied by `:34` and `:86` (the same session directory, continuing STATE), not stated (A7).

## COULD NOT FIND

Everything the prompt names on main, on the session branch, on the engine branch and on origin resolves:
- **On main:** 20 paths checked with `cat-file -e`, including `evals/check_landing.py`, `evidence/NEXT_FREE.md`, `exchange/CHECKER_CHANGES.md`, the cost ledger, `session/harness/codex.md`, `tools/door.py` and `packages/spine/tests/db_util.py`.
- **Line checks on main:** `test_fictional_register.py:221` is the exemption line.
- **Rulings on main:** every cited line opens its ruling (13 :262; rules 28 :68, 36 :143 and 38 :158; 125 :27; 152 :232; 159 :277; 199 :466; 241 :29; 252 :73; 275 :49; 278–293 at RULINGS_2026-10-14.md:7–49).
- **Session branch only:** rulings 257 and 258 (:95, :99; main's file is 91 lines), and `exchange/FLOOR-ENUMERATIONS.md`.
- **On the engine branch:** the four `tools/landing` files and `landing-engine.toml`. Its `final_maker` is `sha256 = "at-dry"` at :84, and its trailers are at :42–43.
- **Branches:** all twelve named branches and main, by `ls-remote`. The session branch is not on origin, as `:32` says.
- **Saved reports:** every report named.
- **Figures I re-measured:**
  - The ledger's split: 59 GREEN, 61 AMBER, 62 RED, 12 WAITS-FOUNDER, 12 SCOPE-PHASE-2, 3 SCOPE-PHASE-5, 2 SCOPE-PHASE-4 and 1 SUPERSEDED, 212 rows in all (awk on column 8 after line 124).
  - Main's STATE is 427 lines.
  - The SEALED list has 12 paths.

The misses:
- **`<S>/handback.py`** (`:35`). STATE:2014 (00:29) records it gone before the copy at 00:20 and re-written as `handback2.py`. I took that from the record, not from a measurement.
- **`:47`'s "the sha stated in §9 of this document".** §9 states no sha; §10 is meant.
- **The "line 121" of the window and `wrapcheck_4976.py`** (`:54`). These are in `<S>`, which my brief walls; I could not check them.

## WOULD GO WRONG

1. **The successor's record would fork by construction** (B1).
   - Step 7 cuts from the §10 parent.
   - Step 4 and `:47` raise a false "record moved" on every arrival.
2. **The signing banner door would be briefed short** (B2). The prompt's (d) has it record the OnlyReader runs. After round 18 the texts attribute those runs to banner door 5123's carried fourth read. The prompt drops the one forward clause the texts attribute to the signing report, which v2 named: that it read the hand's ruling-287 substitution in the sixteen carried copies.
3. **It would reuse id 5157**, which is this door's, if it took the parenthetical over the rule (A3).
4. **It would try to resume doors 5146 and 5147.** `:56` says "doors 5146 and 5147 round 4 … both must sign", but Claude's agents cannot be resumed (chapter-close §2b). The fresh doors and new ids are said for the appeals and not for the engine (A4).
5. **It would follow chapter-close §3's next task.** That text names door 5123's round 5 and `DOOR-APPEALS-banner-r5-5123.md`, against `:54`, and no correction points back from §3 (A5).
6. **It would take the appeals' ~975 KB code pull request as settled practice** (`:54` e). It is the hand's transition rule (FOUNDER-BATCH:431, "rulings 278, 282"), against ruling 279's selected text, "always under the CI door's cap" (A8).
7. **What is newly wrong in v3 by the diff:**
   - It dropped v2's "the brief must say the door reads the hand's ruling-287 substitution on the sixteen carried copies" (B2).
   - It dropped v2's pointer to the banner brief's shape (door 5123's round-4 report and STATE 22:3x).
   - It dropped v2's §10 list (main's sha, the unit heads, the 5155 report).
   - Chapter-close §9a announces none of these removals.

## CARRIES WHAT IT MUST NOT

- **The guard:** main's `packages/spine/pii.py` `non_fictional_pii` over the prompt returns `[]`.
- **Greps (`grep -c -i -E`), each 0:** the account name; the given name; `/Users/`; `/private/`; `/home/`; `claude-501`; any email shape; `ghp_|gho_|github_pat_|sk-…|xox[bp]-|AKIA…|PRIVATE KEY`; `session_` followed by four or more alphanumerics; a phone shape; mail-provider names.
- **Paths:** only `~/Work/…` forms (lines 5, 9, 27, 32, 58, 83). The session URL appears only truncated (`session_…`).
- **Hold-close:** the four folder names, the vault path and the walls appear on line 27 only, as names (as in the public CLAUDE.md). No hold-close content appears.
- **His quoted words:**
  - `:11` marks them as not in the repository and as his to confirm verbatim before he pastes. `:3` marks the file never-carry under ruling 241.
  - The mark is a sentence only; no instrument enforces it (as r2 noted).
  - "Not in the repository" means "nowhere else in the repository": the words do sit in this file.
  - One sentence inside "in his words" on `:15` carries no quotation marks ("Keep private evidence private; never reconstruct missing observations").

## BLOCKING

**B1. Steps 4 and 7 and `:47` were not brought into line with §10's own design, so a literal successor forks the record from the wrong commit.** §10 (`:92`) pins "the PARENT of the commit that fills this section; exactly one commit follows it … touching only this file, `STATE-2026-10-11.md` and `CHAPTER-CLOSE-2026-10-16.md`". The other three places contradict it:
- Step 4 (`:83`) still expects "its tip is the sha in §10 below (`git rev-parse …`)".
- `:47` still says "the session branch's tip is the sha stated in §9 of this document (a different tip means the record moved after the paste …)", pointing at the wrong section and expecting equality.
- Step 7 (`:86`) says "cut your session branch FROM `claude/libration-phase-1-784211` at the sha in §10".

The consequences:
- The equality fails on every arrival by construction. This is the trap r2's new finding 4 named, and §9a claims it is cured.
- The literal cut omits the pins commit: §10's fill, chapter-close §8b (the final disclosure review, per §8a) and STATE's entry carrying the final digest and his word on the paste.
- The successor's RESUME is then appended at a STATE tail the pins commit has already appended past. That is two appends at one file's end, E-7's conflict class, and the fork of the record that step 7 itself forbids.

**The cure:**
- Step 4 and `:47`: give the check, `git log --name-only --format='%h %s' <§10 sha>..claude/libration-phase-1-784211` prints exactly one commit with that subject and those three files; and fix "§9" to "§10".
- Step 7: cut from the pins commit, meaning the branch tip once that check holds, never from the §10 sha itself.

**B2. The road's step (d) charges the signing banner door with runs the texts no longer attribute to it, and drops the one read they do.** `:54` (d) says the fresh banner door's report must record "the runs the texts attribute to the signing report (the OnlyReader pair red at `9d049f2f6` and green at the tip, and the appeals' modules green …)". The round-18 report, which `:54` (a) sends the successor to verify, records otherwise (I read it at `f1b388f19`, `appeals/M-APPEALS-4976-round18-report.md`):
- Round 18 re-attributed those runs to "banner door 5123's fourth read (DOOR-APPEALS-banner-r4-5123.md), carried" (:105, :110, :125), now a fixed carried row.
- It added to the message, at `:54`, the clause "…applied ruling 287's one substitution … to the sixteen carried copies … which the banner door's report that signs this landing, named above, read" (:120).
- Its decision 6 (:28) says: "true only once the next banner read checks the sixteen substituted copies. Please brief that door to do so."

v2 carried exactly that duty ("the brief must say the door reads the hand's ruling-287 substitution on the sixteen carried copies", v2:54). v3 dropped it, and chapter-close §9a does not say so.

The consequence: a successor briefing from (d) leaves the hand's own 21-occurrence edit unread by the signer, and leaves a carried text claiming a read that never happened. That is a records-door refusal on the #338 B2 class, or a false sentence on main.

I could not read the five texts themselves; they are in `<S>`. This finding rests on the round-18 report's own before-and-after record and on the measured v2→v3 diff.

**The cure:** (d) charges the signing door with every clause the final texts attribute to the signing report. At round 18 that is the read of the sixteen substituted copies (21 occurrences, each file's first-line disclosure). (d) should state that the runs rest on 5123's carried fourth read, and restore the brief's shape pointer.

## Advisory

- **A1. Pin the doored bytes of the prompt itself.** §10 should carry v3's sha256 (`124e62a740134d83…`, or that of whichever version a door signs). It should also say that `git diff <§10 sha> <pins commit> -- <this file>` touches only §10's lines, so that the doored digest is the digest pasted.
- **A2. List what §10 will carry, and restore the dropped pins.**
  - Promised elsewhere: `:5` promises the copy's size and file count in §10, and `:32` the commit count; §10's note lists neither.
  - Restore the dropped items: main's sha, the nine unit heads with no sha in the prompt (j6 `07cbe0da2`, reg1 `74ecb4351`, login1 `3fe1f0ee3`, ac5 `742552a29`/`ffa1b9009`/`f49fc4b61`, ac16 `002fd26e9`, term1 `f9948b286`, r1 `64b004d74`, all equal to `ls-remote` today) and the 5155 report.
  - Add the packages' SUMS digests as `<S>`'s fingerprint.
  - Say that STATE and chapter-close are read from the committed branch, not from the worktree.
- **A3. The worker-id figure.** "5157 at the handoff" (`:37`) is this door's id; the ledger's maximum is 5157 at `f1b388f19`. Drop the figure and keep the rule, or move the figure into §10 at the pins.
- **A4. The engine's doors are fresh doors.** `:56`'s "doors 5146 and 5147 round 4 … both must sign" should say "fresh code and package doors with new ids, reading rounds 1–3's reports and the round-5 delta". `:48` notes door 5146 refused three rounds, so ruling 237 already asks for a fresh door.
- **A5. Chapter-close §3 is stale against the prompt.**
  - §3's next task names door 5123's round 5, `DOOR-APPEALS-banner-r5-5123.md` and its `fill_4976.py` call, and puts the banner before the ruling-123 doors.
  - Append a §3a pointing back, or have `:88` say that where the chapter-close record and this prompt differ, §6.1 governs.
  - Chapter-close §2a's "records every run and merge fact the texts attribute to 'banner door 5123's fourth read'" carries the same misreading as B2.
- **A6. Count the doors on a re-binding.** `:25`'s "ruling 64 … under a third door" next to `:54`'s "ruling 123's two doors" invites three agents. Say that the second door carries ruling 64(b)'s charge, as door 5064 round 9's title shows. Also name `tools/stranger_sources.json`.
- **A7. Say where the successor saves reports.** Name `exchange/session-2026-10-11-claude/` (and `appeals/`) explicitly. Say whether the appeals window's "exists in H" check reads the successor's checkout; STATE:2001 records its lines 117–121 checking "exists in H".
- **A8. Name the cap reading as a reading.** `:54` (e) should say the over-cap code pull request is the hand's transition rule (FOUNDER-BATCH:431, rulings 278 and 282), against ruling 279's selected "always under the CI door's cap".
- **A9. Small fixes.**
  - The Spotlight load warning (STATE:2015) is still absent.
  - `--part` defaults to 1 (`__main__.py:223`).
  - `<S>/handback.py` is gone; `handback2.py` replaces it.
  - Step 2's `&& cd <clone> &&` chain is the E-3 class.
  - On `:11`, write "nowhere else in the repository".

## Could not verify

- **Everything under `<S>`, by my brief's wall:** the window's line 121 and its "exists in H" check; `wrapcheck_4976.py`; the five texts' current wording, so B2 rests on the round-18 report's record; SUMS; whether the durable copy is complete; step 5's `ls`.
- **What §10 and chapter-close §8b will contain, and his word on the paste.** Both are placeholders by design.
- **Whether the goal text and constraint sentences are his words verbatim.** They are not in the repository.
- **The engine's "73 tests green" and the round-4 reads.** I ran no module.
- **Whether `check_landing.py` accepts `unattended` in the shape `:21` describes.** I did not read its parser.

REFUSED
