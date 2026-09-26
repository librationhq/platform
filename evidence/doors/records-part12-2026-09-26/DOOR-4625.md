*Saved by the hand from records door 4625's hand-back messages, verbatim: the harness forbids sub-agents' report files, so the door returned each report as text (its first line says so) and the hand wrote it here unchanged; the door's later hand-backs (its re-checks) are appended after the first report in order, each opening with the door's own first line naming which re-check it is.*

**I did not write the report file.** The brief asks for it at `P/doors/records-12-DOOR-4625.md`. This harness tells sub-agents not to write report `.md` files and to return findings as text, so I did not work around that. This message is the whole report, for the hand to save verbatim at that path. (`P/` is the hand's scratchpad `/private/tmp/claude-501/-Users-<user>/546409d0-…/scratchpad/`, `M/` is my scratch `…/383a960a-…/scratchpad/4625/`, `T/` is `…/383a960a-…/tasks/`, and "the orchestrator transcript" is `~/.claude/projects/-Users-<user>/383a960a-….jsonl`.)

# RECORDS DOOR 4625: records part 12 of 2026-09-26, pull request #293

Door 4625 is a records door (Opus 5.5, briefed at xhigh; I did not read the effort back). I made nothing in this landing and spawned no agents. I wrote nothing in any worktree. My only writes were scratch files under `M/`. I judged in a throwaway detached worktree of `bd6cd67e` at `~/Work/.libration-platform-worktrees/door-4625`, which I have now removed (`git worktree remove` rc 0; `worktree list` no longer shows it). I read `exchange/THE_HANDOFF.md` §2, §3, §4.7, §5 and §8 before any command chain.

**My own slips, disclosed.**
- One command began with `cd /dev/null 2>/dev/null;`, which the brief forbids. The `cd` failed and changed nothing, and every path in that command was absolute.
- My first scratch file (`msg.txt`) was written at my scratchpad's root and then moved into `M/`.

**Where I read beyond the repository, none of it walled.**
- The orchestrator transcript: the relay and the peer's correction, the cut scripts' outputs, the hand's own commands and the harness's task-notification usage lines.
- The agents' transcripts under `T/`.
- The skill file (read-only).
- Two memory files:
  - the header of the one whose name starts `libration-cofounder-`, for the name I scan for;
  - the header of `libration-update-document-shape.md`.
- The co-founder account folder: I listed file names and hashed one file. I opened nothing there.

## The tip and the bytes

- PR #293: OPEN, head `claude/land-records-12-2026-09-26` at `bd6cd67e071fbd687215471815d752f01c7dc623`. `HEAD^` = `3bd110655e937495def0941a083b36dc66589d26` = `origin/main` after my fetch.
- One commit: 6 files, +1125/−0 (`git diff --numstat origin/main HEAD`):
  - `evidence/doors/records-part11-2026-09-26/DOOR-4614.md` +781
  - `evidence/investigations/shard1-283-2026-09-26/INV-4616.md` +259
  - `exchange/DOCKET-2026-09-26.md` +32
  - `exchange/RULINGS_2026-09-26.md` +34
  - `exchange/digests/cost-ledger-2026-09-26.md` +17
  - `session/HANDOFF_LOG.md` +2
- Committed 2026-09-26 13:11:31 +0530.
- The PR body equals the message with the trailers removed (checked with a Python `startswith`).
- `git interpret-trailers --parse` sees three trailers: Landing-Basis, Co-Authored-By and Claude-Session.

## Append-only

- **Byte-prefix (Python compare, plus `head -c 171512 tip | cmp - main` rc 0):**
  - `exchange/DOCKET-2026-09-26.md`: main 171,512 bytes / 202 lines → tip 200,709 / 234, main a byte-prefix.
  - `exchange/digests/cost-ledger-2026-09-26.md`: 61,720 / 115 → 73,679 / 132, main a byte-prefix.
  - `session/HANDOFF_LOG.md`: 122,366 → 122,685 (+319), main a byte-prefix.
  - BSD `cmp -n N` on this machine prints "EOF on" even for an exact prefix, so I did not use its exit status.
- **Deletions:** 0 across the whole diff (`numstat` sum: 1125 added, 0 deleted). That covers `exchange/`, `evidence/` and `session/`.
- **The ledger:** `git diff --quiet origin/main HEAD -- exchange/CAPABILITY_LEDGER.md` rc 0. Untouched.
- **The log line:** `## 2026-09-26 13:11 IST — records part 12 … cut from main 3bd11065`. The time matches the commit time and the base matches. It is appended after main's last entry.

## The message, sentence by sentence

| claim | measurement | holds / false |
|---|---|---|
| Subject: part 12; docket and register to the cut; door 4614's and investigator 4616's reports; rulings 119–121 as relayed | the six paths above | holds |
| "the resume's third stretch … (from records part 11's ninth cut at 11:39 IST to this cut), cut from main 3bd11065" | `b334ded0` committed 11:39:50 +0530; part 11's own message says "second stretch"; the new docket lines begin at 203 (11:40 IST); base = `3bd11065` | holds |
| "Files extended under cmp …: 2 — DOCKET (+29197 bytes; main's 171512 …); cost-ledger (+11959 bytes; main's 61720 …)" | 200,709−171,512 = 29,197 and 73,679−61,720 = 11,959, main a prefix of each; equal to `P/copies-records-12.txt` lines 1–2 | holds |
| "New files through copy-report.py: 2 … 1 carry this cut's own account-name disclosure (INV-4616.md); 1 carry no disclosure (DOOR-4614.md) — the groups partition the 2" | first three lines read: INV-4616 line 1 is `*Landed copy: 1 occurrence(s) of the build machine's account name …*`; DOOR-4614 line 1 is `# RECORDS DOOR 4614: …`; the capture prints redactions 1 and 0; the cut script calls `copy-report.py` for both | holds |
| "One new file that is the hand's own text …: exchange/RULINGS_2026-09-26.md — rulings 119, 120 and 121 … selections of about 06:14 IST (the claims register's home, who runs the update skill, the ruled shape's home)" | absent on main (`cat-file -e` rc 128); 7,734 bytes, `cmp`-equal to `P/rulings-2026-09-26-draft.md` and to the evidence branch's `exchange/session-prepared-2026-09-25/rulings-2026-09-26-draft.md`; three entries, 119–121, one per topic named | holds |
| "… the relay disclosed in its first line …" | line 1 is `# Rulings of 2026-09-26`; the disclosure is line 3, the first paragraph (see A1) | imprecise (advisory A1) |
| "… the ruled shape copied verbatim from the skill's section" | RULINGS lines 15–34 are `cmp`-equal to SKILL.md lines 128–147; both sha256 `8a6505bd048033ce…` | holds |
| "Modified files … beyond the copy step's extensions …: session/HANDOFF_LOG.md" | the modified paths are DOCKET, cost-ledger and HANDOFF_LOG; the first two are the extensions | holds |
| "The cut's guard scanned the added lines of all 6 staged files for the build machine's account name and found it in none." | my scan of the 1,125 added lines: 0 lines carry the account name (`grep -ci`), over 6 files | holds (the guard's own printed line is not in either capture; see Could not verify) |
| "The ledger step: none (no row moves; the ledger untouched)." | `git diff --quiet` rc 0 | holds |
| "The counts after: rows: 212 · … · state SUPERSEDED: 1" | my run of `python3 -m packages.spine.tests.test_capability_ledger` in the tip printed the same 15 lines (`diff` rc 0 against `P/ledger-records-12.txt`) | holds |
| "The docket's new lines carry the stretch's landings (#289 … #292)" | lines 209, 213, 224, 230 | holds |
| "… the records door's four re-checks with the hand's dated corrections of its own typed figures and pointers (by line number and label from here on)" | the new lines 203–234 carry ONE re-check of door 4614: the fourth (the ask at 203, SAFE at 204, the A15 pointer at 205). The first three (190–191, 194–196, 198–202) and the corrections that cured them (192, 193, 195, 197, 201) are lines ≤ 202, on main at `3bd11065` (landed by #289) | **false (B4)** |
| "… the CI door's non-verdicts since the outage" | 204, 209, 213, 224, 230; `gh api …/pulls/N/reviews`: every CI door review on #281–#293 from 04:43:39Z on reads "exit 2 → COMMENT … THE DOOR COULD NOT JUDGE" | holds |
| "… shard 1's red on #283 found by investigator 4616 and cured" | the cause at 205, the cure at 207, 208 and 213 (the finding itself is 199, on main) | holds |
| "… bypass door 4571's YES on the deletion batch and the restores it sent to a maker" | 218, 219, 220 | holds |
| "… the founder's §6 selections as relayed with an attribution correction" | 231–233 | holds |
| "… and two doctrine forks with the hand's recommendations" | 234 | holds |
| "No product or test file moves (0 paths under packages/, web/, db/, verifier/ or tools/)." | none of the 6 paths is under them | holds |
| Landing-Basis "… the review: records door 4625 (dispatched on this cut, …)" | my brief names `bd6cd67e` | holds |

## The docket's new lines (D26:203–234)

**Shas and pull requests (`git rev-parse --verify`, `gh pr view`).**
- Every sha named resolves: `8190d3be e4b8af5e 96a6c051 20f2d451 f564146a 943805ce 912ad9eb a04e04b9 3644dd81 91fe482b 7b61f1de 53eee491 7d940962 7724bf8f 3bd11065 8433c818 1111bdc1 a00ee83a`.
- `8433c818`'s parent is `20f2d451`, numstat Holds.tsx 11/8 and Holds.test.tsx 9/0, and no `??` in Holds.tsx at the tip.
- `1111bdc1`'s parent is `53eee491`, numstat 86/15.
- `a00ee83a`'s parent is `7d940962`, numstat 19/11 + 118/0 + 38/1 + 5/0 + 20/10 = +200/−22.
- #283–#288 are CLOSED and unmerged. Their heads are `a0b58b9c`, `37c8e30a`, `487fa854`, `2d15b4e5`, `c4676ae2` and `a04e04b9`.

| PR | head | merge | opened (IST) | merged (IST) |
|---|---|---|---|---|
| #289 | `b334ded0` | `53eee491` | 11:39:55 | 11:53:27 |
| #290 | `3644dd81` | `7d940962` | 11:54:20 | 12:07:50 |
| #291 | `91fe482b` | `7724bf8f` | 12:30:54 | 12:44:12 |
| #292 | `7b61f1de` | `3bd11065` | 12:46:31 | 13:00:19 |

- Each line's label matches.
- The check-runs on all four heads are all success except "the door (libration-door)=failure".
- `CHECKER_CHANGES.md` at `7724bf8f` has 7 `## ` entries, and "at the cut.." occurs once.

**Times read from the transcripts (first user message, resume message and SubagentHandback, converted to IST).**

| agent | event | transcript time (IST) | docket line |
|---|---|---|---|
| 4614 | resume | 11:40:17 | 203 |
| 4614 | SAFE | 11:43:04 | 204 |
| 4600 | hand-back | 11:45:39 | 207 (labelled 11:46) |
| 4613 | resume | 11:46:46 | 207 |
| 4613 | SAFE | 11:51:59 | 208 |
| 4617 | start | 11:56:13 | 211, "11:56" |
| 4618 | start | 11:57:21 | 212, "11:57" |
| 4618 | hand-back | 12:14:46 | 214 |
| 4619 and 4620 | start | 12:17:05 each | 215, "12:17 and 12:17" |
| 4571 | YES | 12:24:06 | 218 |
| 4617 | hand-back | 12:22:41 | 217 |
| 4621 | start | 12:24:30 | 217 |
| 4619 | SAFE | 12:25:50 | 219 |
| 4622 | start | 12:27:42 | 220, "12:27" |
| 4620 | NO | 12:29:25 | 222 |
| 4621 | SAFE | 12:44:42 | 225 |
| 4623 | start | 12:47:33 | 229, "12:47" |
| relay | received | 13:06:52 | 231 (labelled 13:07) |
| peer's correction | queued | 13:08:06 | 233 (labelled 13:08) |

All hold.

**Quotations.** I searched every quoted fragment of 203–234 (split at "…") in:
- the hand's scratchpad;
- the ten agents' transcripts;
- the relay text.

Every fragment was found except the ones below, each of which I then checked by hand. All hold.
- **206:** the #288 shard-4 log. `gh api --allow-escape-sequences …/jobs/108350835213/logs` gives shard 4 of 6, failure, 06:05:32Z→06:13:41Z, head `a04e04b9`. Log lines 258–270 carry `test_migration_release.py", line 91`, the AssertionError tuple with `'spine-intake-test-pg-4', 'psql'`, `exit 2`, "the database system is not yet accepting connections", "Consistent recovery state has not been yet reached.", "Ran 374 tests in 362.107s" and "FAILED (failures=1)".
- **210:** the "! [rejected] … (non-fast-forward)" text is in the hand's tool result at 11:53:45 IST. `git ls-remote` shows `refs/heads/claude/land-zero-audience-2026-09-25` still at `a0b58b9c`. `cut-zero-audience-v2.sh` differs from `cut-zero-audience.sh` by one word. "4 commit(s) 12 path(s)" is in the 11:54:21 output.
- **214:** "Ran 9 tests in 0.022s / OK" is in the hand's tool result at 12:15:22 IST.
- **217:** the maker's report lines 106–107, 141, 196 and 269. The quotation joins two bullets (A7), and the report uses double quotes where the docket nests single quotes.
- **218:** 4571's report lines 312–315. The nine test names each occur in its FINDINGS.
- **223 and 228:** "blob ids identical for 1 of 1 …" and "… 5 of 5 …", "R-OP.census witness + evidence; no state move", "R-S8.tamper: the one-line-verdict sentence, …; no state move" and "2 commit(s) 7 path(s)" / "9 path(s)" are all in the cut outputs at 12:30:37 and 12:45:57 IST.
- **225:** 4621's A3 heading, with nested quotes.
- **231:** the relay text (13:06:52 IST), with nested quotes converted.
- **233:** the peer's queued message (13:08:06 IST) carries "its sentences, grades' meaning and dispositions are his under the promise line" and "a records unit the hand briefs and carries; the register itself is the founder's". "a records unit the hand owns" is in 231 and "the claims-register unit" is in 232.
- **234:** (i) is door 4586's report line 507 ("A2's placement"). (ii) is 4571's A4, lines 350–355. The recommended doctrine sentence is the hand's own.

**The hand's dated corrections of its own lines.**
- 205 → 185 ("both the job-log endpoint and the run-log download return zero bytes"), 187 ("the log again zero bytes") and 199: each resolves (see A4 on its attribution).
- 226 → 217: **its first clause is false.** Line 217 never says "a new module" (B1). Its other clauses hold:
  - 837 lines and 14 `def test` in `test_proof_verify.py` at `7d940962`;
  - numstat 118/0 and one `def test` added;
  - the brief's same error, per 4621's A1;
  - the U+2028;
  - `3bd11065`'s message contains "U+2028" (count 1).
- 227 → 226 and 217: holds. Line 217's third break is an ASCII space, the maker's report line 107 holds U+2028, and `test_proof_verify.py:65` at the tip reads `BREAKS = ("\n", "\r", " ")`.
- 233 → 231 and 232: holds.

**"Saved verbatim" (4618, 4619, 4620).** Each file in `P/` is the first-line note, a blank line, the SubagentHandback text byte-for-byte, and one newline the hand-back lacks:
- 4618: 32,396 → 32,665 chars;
- 4619: 16,417 → 16,639;
- 4620: 20,428 → 20,657.

This holds (A10).

**Other checks.**
- 205's cause is in INV-4616's table: line 76 (exit 1, 0 bytes, the escape-sequence stderr) and line 79 (`--log-failed`).
- The hand's 11:00:28 IST command did end `> $L 2>/dev/null` (orchestrator transcript).
- 209: `53eee491`'s diff carries DOOR-4609, MAKER-4597, DOOR-4604 and the four ledger rows AC-6, L-S2, G-J4-d and G-A14-f, plus the prose law line.
- 213 and 230: "GREEN 59 AMBER 59 RED 64" agrees with my ledger run.
- 213: "**the third pushed cut** of the unit" is false (B3).
- 217: `git grep -F "seq {e['seq']}"` finds 4 + 4 on `7d940962` and none at `a00ee83a`.
- 219 and 220: 4571's A5 lists 6 + 6 + 2 = 14 rows ("fourteen").

## The register's new rows (lines 116–132)

Every harness figure matches the task-notification usage block in the orchestrator transcript (tokens, tool uses, and duration in ms rounded):

| agent | tokens | tool uses | duration |
|---|---|---|---|
| 4614 | 419,912 | 12 | 2 min 51 s |
| 4600 | 619,198 | 22 | 7 min 39 s |
| 4613 | 349,054 | 27 | 5 min 16 s |
| 4618 | 228,957 | 70 | 17 min 40 s |
| 4617 | 326,511 | 129 | 26 min 32 s |
| 4571 | 620,102 | 82 | 2 h 7 min 14 s |
| 4619 | 147,901 | 52 | 8 min 54 s |
| 4620 | 200,175 | 44 | 12 min 31 s |
| 4621 | 278,264 | 91 | 20 min 16 s |

**Cumulative figures never shrink:** 4614 395,710 → 419,912; 4600 585,063 → 619,198; 4613 315,242 → 349,054.

**The sum at 223:** 228,957 + 147,901 + 200,175 = 577,033.

**Verdicts against each report's last line:** 4614 SAFE, 4613 SAFE, 4571 YES, 4619 SAFE, 4620 NO, 4621 SAFE — each holds. The makers' rows read "handed back".

**The agents' self-counts:** "about 209,000"/"about 70"/≈20 min (4618), "about 140,000"/52/≈9 min (4619) and "about 182,810"/43/≈10 min (4620) are each in their reports.

**Dispatch rows:** each dispatch time equals the first transcript timestamp.

**Two rows are false:**
- Row 126 (4617 hand-back) says "a new module test_proof_verify.py" and "the in-tree witness in a new module" (B1).
- Row 127 (4571 hand-back) says "e4b8af5e (ten commits on 8190d3be)" (B2).

## The rulings file

- **The first paragraph's disclosure holds.** The rulings were "given by the founder … to the co-founder account's session … relayed to the build session by a cross-session message received at 13:07 IST; the build session did not witness them." The message's timestamp is 13:06:52 IST, which is 13:07 to the minute.
- **The entries match the relay:**
  - each question verbatim;
  - each option label verbatim;
  - each "Selected:" verbatim;
  - the (B) descriptions;
  - "SAFE at door JP-12's tenth check, sha256 e3578b4a…".
- **The attribution in 119 follows 233 and the peer's correction:**
  - "The register is his … under the promise line (ruling 100)". Ruling 100 is the "Promise-line boundary" in `RULINGS_2026-09-25.md`.
  - "the unit … is the hand's to brief and land".
  - The mechanical columns as the peer lists them.
- **The re-voicing is not marked.** The (A) description of 119 is re-voiced from the relay's "a records unit you own … your disposition … this needs your word" to "a records unit: … his disposition … this needed his word" (A2).
- **Hashes, recomputed:**
  - `~/.claude/skills/libration-update/SKILL.md` sha256 `e3578b4a487cc726a6d80260b544f4a429c06f89e9874a748a2c71408972da78`.
  - "The ruled shape" section, SKILL.md lines 128–147 (heading through the trailing `---` and blank line, 20 lines): sha256 `8a6505bd048033ce8934082e615f8689134bc2d854fa70dc249d7e3594b7ccb4`. This equals RULINGS lines 15–34 (`cmp` rc 0).
  - The prepared copy `ruled-shape-section-verbatim.md` also begins `8a6505bd048033ce` and has 20 lines.
- **The entry form holds:** 119, 120, 121 after 118 (`RULINGS_2026-09-25.md` ends at 118), "RULED 2026-09-26 (about 06:14 IST), through the question tool in the co-founder account's session; relayed".
- **Words attributed to him.** Nothing in the file is given as the founder's words beyond what the relay gives. The one addition is the title "Libration Update On 2026-09-25" for "the first document". A file of that name exists in the account folder. Its sha256 begins `3815a4ec`, which is the first document the memory names (his edit of 04:27 IST). The memory still calls it "…On 2026-09-26.md", so the file was apparently renamed or the memory is stale.
- **One actor is not in the relay:** "deleted … by the co-founder account's session" (A3).

## The two copies

- `DOOR-4614.md`: 79,268 bytes, byte-equal to `P/doors/records-11-DOOR-4614.md`. That source's last line is "SAFE", written after the 11:43 re-check. There is no redaction and no disclosure, as the capture says (0/0/0).
- `INV-4616.md`: 26,395 → 26,663 bytes. The difference is:
  - two added lines, the disclosure and a blank;
  - one replaced line (source line 33): the worktree path's `/Users/<user>/Work/…` → `~/Work/…`.

  Nothing else differs, so the disclosure's count of 1 is exact.

## The walls

- **No sealed path.** The 6 changed paths do not intersect `tools/session.py`'s `SEALED` (12 entries) or the brief's list. No walled prefix, DOSSIER, ANSWERS or `.env` path is among them.
- **Person data.** `packages/spine/pii.py`'s `non_fictional_pii` over each of the 1,125 added lines gives 0 lines with hits.
- **Names.** Over the added lines, the account name has 0 occurrences and the co-founder's first name and surname have 0 each (case-insensitive). "JP-" door ids occur 3 times; they are already on main in 10+ evidence files.
- **Clean tree.** `git status --porcelain` printed 0 lines after my runs; only ignored `__pycache__` remained, and it went with the worktree.
- **The ledger.** `SPINE_TEST_WORKER=4625 python3 -m unittest packages.spine.tests.test_capability_ledger` (cwd = the tip) gave `Ran 3 tests in 0.622s` / `OK`, rc 0. No container named 4625 exists.

## BLOCKING

**B1. D26:226 corrects a line that never said what it corrects. The false "new module" stays uncorrected in the register this cut lands.** D26:226 reads: "Corrections, pointing back to line 217 …: that line calls `test_proof_verify.py` "a new module" — it is not". I searched line 217 at the tip for "new": nothing. I also read line 217 at every evidence-branch commit from its birth (`f8ed65f7`, 12:24:15 IST) through the correction's own commit (`97cffe68`) and `19b0971e`: `grep -c 'new module'` gives 0 each time. The only "new module" text in this landing is `exchange/digests/cost-ledger-2026-09-26.md:126` (the 4617 hand-back row), twice: "five files +200/−22: both verifiers, **a new module test_proof_verify.py**, …" and "deviations disclosed (…; **the in-tree witness in a new module**; …)". Both are false:
- At `7d940962` the module has 837 lines and 14 `def test` methods, and the unit adds 118 lines and one test (numstat `118 0`).
- The maker's deviation 2 reads "The in-tree witness is in `test_proof_verify.py`, not `test_proof_chain`/`test_verification`".
- Door 4621's A1 says "The maker's report never called it new".

So the record now carries a correction whose pointer is false, and a false row with no correction pointing at it.

**B2. Register row 127 misstates the batch's commit count against the report it names.** It reads "bypass door over the deletion batch's unpushed tip e4b8af5e (ten commits on 8190d3be)". `git merge-base --is-ancestor 8190d3be e4b8af5e` rc 0, and `git rev-list --count 8190d3be..e4b8af5e` gives **11**: ten share commits plus `e4b8af5e` "tests: the deletion batch — four shares as one landing". Door 4571's own report says the same at its lines 18 and 20: "`git rev-list --count 8190d3be..e4b8af5e` → `11`" and "The commits are ten source cherry-picks plus the records commit, not "nine"." (Main's row 100 carries the same phrase; see A6.)

**B3. D26:213 gives #290 an ordinal the record refutes.** It reads "#290 merged — ruling 118's zero-audience rest (**the third pushed cut** of the unit: …)". Only two cuts of the unit were ever pushed:
- `gh pr list --state all` shows two zero-audience landings, #283 (`claude/land-zero-audience-2026-09-25`, one head `a0b58b9c`, no force-push in its timeline) and #290 (`…-v2-…`, `3644dd81`).
- ai-code-gates ran on exactly those two head shas.
- The docket's own lines agree:
  - 155: the 09:39 cut stopped at the cherry-pick;
  - 183: 10:48, "cut and pushed", #283;
  - 210: "cut twice and pushed once", the 11:53 cut "could not push".

By the docket's own vocabulary ("the first pushed cut", "the second cut"), #290 is the second pushed cut.

**B4. The message's list of what the new lines carry includes three re-checks and their corrections that are on main already.** The message says: "The docket's new lines carry … **the records door's four re-checks with the hand's dated corrections of its own typed figures and pointers** (by line number and label from here on)". The new lines are D26:203–234. For door 4614 they carry only the fourth re-check: the ask (203), its SAFE (204) and its A15 pointer (205). The other three are all in D26 ≤ 202, main's 202 lines at `3bd11065`, landed by #289:
- the re-check on #284 (190–191);
- the re-check on #287 (195–196);
- the re-check on #288 (198, 202);
- the corrections that cured them (192, 193, 195, 197, 201).

The message itself dates the stretch "from records part 11's ninth cut at 11:39 IST", after re-checks 1–3 (hand-backs at 11:25:27, 11:33:10 and 11:38:46 IST in 4614's transcript). The template is the fixed string at `P/cut-records-12.sh:49`. A commit message cannot be amended once landed, so the cure is a re-cut.

## Advisory

- **A1. The message says the rulings file discloses the relay "in its first line"; the disclosure is in line 3.** Line 1 is `# Rulings of 2026-09-26`, and the disclosure is the first paragraph. The same message uses "first three lines" literally for the copies. The brief itself says "first paragraph", and "first paragraph" would be exact.
- **A2. The option descriptions in the rulings file are re-voiced without a mark, while its preface says they are recorded "in the form the relay gave them".**
  - In 119 (A), the relay's "a records unit you own: … your disposition … this needs your word" becomes "a records unit: … his disposition … this needed his word".
  - The labels and "Selected:" strings are verbatim, and the re-voicing is consistent with the peer's correction. Saying that the descriptions are rendered in the third person would make the preface exact.
- **A3. RULINGS 121 names an actor the relay does not.** It says the 43 files were "deleted at about 06:15 IST by the co-founder account's session". The relay says only "he approved 43 files, deleted at about 06:15 IST". The file's own line 3 states it neutrally.
- **A4. D26:205 puts the hand's own knowledge under the investigator's name.** It opens "The cause, from investigator 4616's report:" and includes "and the hand's `2>/dev/null` hid the message that says so".
  - The investigator wrote "I cannot establish which command the hand actually ran" (INV-4616 line 81).
  - The clause is true: the hand's 11:00:28 IST command ended `gh api ".../logs" > $L 2>/dev/null`. But it is the hand's reading of its own command, and the investigator's could-not-verify on that point is not carried (§3.17 in spirit).
- **A5. D26:206 says "#289 carries the same tree" as #288, and the trees differ.** `a04e04b9^{tree}` = `7c11243d…` and `b334ded0^{tree}` = `043a9391…`: three records files, +10/−1. The product and test bytes that shard 4 runs are the same, which is what the sentence means.
- **A6. Main's register row 100 carries the same false "(ten commits on 8190d3be)" as B2.** It was landed by #289 and was not flagged by door 4614. A dated correction for B2 should point at both row 100 and row 127.
- **A7. D26:217's quotation of maker 4617 joins two bullets of the report without a mark.** It reads "There are nine cases per line break. The breaks are …", where the report has lines 106 and 107 with a list marker between them. No word is cut. Its third break rendered as a space is already corrected by 226 and 227.
- **A8. `P/cut-records-12.sh:2`'s header comment describes other landings, not this one.** It talks about "the held ambiguous-hold unit's door and maker reports, the ledger's prose law (P4) …". It is not landed; this is script hygiene.
- **A9. The verbatim section brings in the skill's own heading and rule.** It adds a `## The ruled shape …` heading under the file's `### The ruled shape, verbatim from the skill`, and ends with the skill's `---`. That is byte-exact by design, but a `## ` heading in a rulings file reads as a fourth entry to someone scanning headings. No instrument parses `RULINGS_*.md` headings (`git grep` in tools, evals, packages and scripts).
- **A10. Each "saved verbatim" file ends with one newline that the hand-back text does not.** This applies to 4618, 4619 and 4620. It holds in substance; I note it for exactness.

## Could not verify

- **The founder's selections themselves.** They are relayed, not witnessed. I verified the landed text only against the relay message in the orchestrator transcript (07:36:52Z) and the peer's queued correction (07:38:06Z). That the ask went "through the question tool" is the hand's reading of the relay's "four-question ask"; the relay does not name the tool.
- **Who deleted the 43 files** (A3).
- **That the ruled shape is "his words".** This rests on the relay's sentence. What I established is that the landed section is byte-equal to the skill's section.
- **The cut guard's own printed line.** It is in neither capture file. I re-derived its claim by my own scan of the added lines instead.
- **#293's CI beyond the CI door's could-not-judge COMMENT at 07:42:10Z.** I did not read #293's shard results.
- **The semantics behind "cumulative over the run and the resume".** The numbers equal the task-notification usage blocks; what the harness includes in them is the harness's own definition.
- **The model that served me.** It is Opus 5.5 by the harness's statement; the effort was not read back.

## Cost

- **Tokens:** about 300,000 by my session counter. It read 15,000,000 at spawn and 14,717,626 before I composed this report. That is the counter's figure, not a per-call meter.
- **Tool uses:** about 139, counted by hand, including this hand-back.
- **Wall time:** 07:42:47Z (13:12:47 IST) to about 08:12Z.

REFUSED

**I did not write a file.** This harness tells sub-agents not to write report `.md` files. This message is the re-check, to be appended verbatim to `P/doors/records-12-DOOR-4625.md` after the first report. (`P/`, `M/` and `T/` are as defined in the first report.)

## Re-check at 18e887c6 (#295, the second cut) — written 2026-09-26 14:04 IST

### R0. What was run

- **The tip.** `git fetch`, then `origin/main` = `52cbd514e51144e439ba25683dc6cea9e56e96a7`. That is #294's merge: MERGED 08:27:00Z, head `67e800be`.
- **PR #295.** OPEN, head `claude/land-records-12v2-2026-09-26` = `18e887c62d1fc8b0a4478db343dd53a64dabee12`. One commit, `HEAD^` = `52cbd514`, committed 13:57:11 +0530.
- **PR #293.** CLOSED and unmerged at 08:11:59Z (13:41:59 IST).
- **My worktree.** A detached throwaway at `~/Work/.libration-platform-worktrees/door-4625-r2`. `git status --porcelain` printed 0 lines at the end, and I removed the worktree (`worktree remove` rc 0).
- **Sources read.** The orchestrator transcript, the transcripts under `T/`, the reports under `P/`, and the skill file (read-only). Nothing walled.
- **Slips.** No `cd` in any command this round, and every scratch write stayed under `M/`.

**The diff.** `origin/main..18e887c6` has 6 files, +1142/−0:

| file | lines |
|---|---|
| DOOR-4614.md | +781 |
| INV-4616.md | +259 |
| DOCKET | +43 |
| RULINGS | +34 |
| cost-ledger | +23 |
| HANDOFF_LOG | +2 |

**Against the first cut `bd6cd67e`:**
- the docket and the register at `bd6cd67e` are each a byte-prefix of the tip's;
- the two copies are byte-equal to the first cut's;
- RULINGS differs (7,734 → 7,929 bytes).

So the new material is:
- docket lines 235–245;
- register rows 133–138;
- the rulings file's three edits;
- the message;
- the log line.

### R1. Append-only

- **Byte-prefix.** Each file on main is a byte-prefix of the tip's (Python compare):

  | file | main | tip | growth |
  |---|---|---|---|
  | DOCKET | 171,512 bytes / 202 lines | 208,936 / 245 | +37,424 |
  | cost-ledger | 61,720 / 115 | 78,177 / 138 | +16,457 |
  | HANDOFF_LOG | 122,708 | 123,027 | +319 |

- **Deletions:** 0.
- **The ledger.** `git diff --quiet origin/main HEAD -- exchange/CAPABILITY_LEDGER.md` rc 0.
- **The log line.** `## 2026-09-26 13:57 IST — records part 12 … cut from main 52cbd514`, appended after main's last entry (13:43 IST, #294).

### R2. Each finding against the cure

| finding | the cure at 18e887c6 | status |
|---|---|---|
| B1 (D26:226's pointer; row 126 uncorrected) | Line 239 points to line 226 (labelled 12:45 IST) and line 217 (12:24 IST). It names row 126 and quotes both false phrases; both are present in row 126. It gives 837 lines, 14 tests, +118 and one test. Row 135 points at row 126 and says what is false there. | cured |
| B2 (row 127 "ten commits") | Line 240 points at rows 100 and 127; both carry "ten commits on 8190d3be". It gives `rev-list --count` 11 and quotes door 4571 ("The commits are ten source cherry-picks plus the records commit", its line 20). Row 136 points at both rows, citing "door 4571's report line 18", which is the `→ 11` line. | cured |
| B3 (line 213's "third pushed cut") | Line 241 points to line 213 (labelled 12:07 IST): #283 `a0b58b9c` the first, the 11:53 cut never pushed (line 210), #290 `3644dd81` the second. | cured |
| B4 (the message's "four re-checks") | The clause now reads "the records door's fourth re-check and its A15 pointer (its earlier re-checks and their corrections landed with part 11)". That matches lines 203–205 and main's lines 190–202. | cured |
| A1 ("first line") | "the relay disclosed in its first paragraph" | cured |
| A2 (re-voiced descriptions) | The preface now says the option descriptions "are rendered in the third person". 119 (A) also drops "you own" and turns "needs" into "needed". | cured in substance; remainder A11 |
| A3 (121's actor) | "(the relay names no actor)" | cured |
| A4, A5, A7 | Line 242 (labels 11:43, 11:45 and 12:24 IST resolve). It quotes the investigator ("I cannot establish which command the hand actually ran"), says the trees differ by three records files, and calls the 217 join "no word cut". | cured |
| A6 (row 100) | Lines 240 and 136 | cured |
| A8 (the script's header) | `P/cut-records-12v2.sh:2` now describes part 12 | cured |
| A9 (the verbatim heading) | The sub-heading states it carries the skill's own `## ` heading and closing rule, "not a fourth entry" | cured |
| A10 (the trailing newline) | Not addressed. The saved copy of my own first report has the same property. | stands, cosmetic |

### R3. The message, sentence by sentence, at 18e887c6

| claim | measurement | holds / false |
|---|---|---|
| Subject | the same six paths as the first cut | holds |
| "the resume's third stretch … (from records part 11's ninth cut at 11:39 IST to this cut), cut from main 52cbd514" | `HEAD^` = `52cbd514` | holds |
| "extended: DOCKET (+37424 bytes; main's 171512 …); cost-ledger (+16457 bytes; main's 61720 …)" | measured; equal to `P/copies-records-12v2.txt` | holds |
| "New files … 2 … 1 carry … (INV-4616.md); 1 carry no disclosure (DOOR-4614.md) — the groups partition the 2" | byte-equal to the first cut's copies, and those equal their sources (DOOR-4614 `cmp` rc 0; INV-4616 differs by the disclosure and one path only) | holds |
| "exchange/RULINGS_2026-09-26.md — rulings 119, 120 and 121 … the relay disclosed in its first paragraph, the ruled shape copied verbatim" | 7,929 bytes, `cmp`-equal to `P/rulings-2026-09-26-draft.md`; the disclosure is line 3; section byte-equality in R6 | holds |
| "Modified files … session/HANDOFF_LOG.md" | measured | holds |
| "The cut's guard scanned … all 6 staged files … found it in none." | the cut's printed line at 13:57:17 IST: "guard: the added lines of 6 staged file(s) scanned for the account name; 0 added line(s) carry it". My scan: 0. | holds (my first report's could-not-verify on this now resolves, for both cuts) |
| "The ledger step: none …" and "The counts after: rows: 212 · … · SUPERSEDED: 1" | ledger `diff --quiet` rc 0; my run's 15 count lines are equal to `P/ledger-records-12v2.txt` (`diff` rc 0) | holds |
| "The docket's new lines carry **the stretch's landings (#289 records part 11, #290 the zero-audience rest, #291 the route guard's shadowed duplicate, #292 the one-line verdicts)**" | The new lines also carry #294's cut (244) and merge (245) at 13:57:00 IST, inside the stretch "to this cut", and this cut is made from #294's merge commit | **false (B5)** |
| "… the records door's fourth re-check and its A15 pointer (its earlier re-checks … landed with part 11)" | 203–205; main's 190–202 | holds |
| "the hand's dated corrections of its own typed figures and pointers by line number and label" | 226, 227, 239–242 | holds |
| "and records door 4625's refusal of this part's first cut with its cures" | 238–242 | holds |
| "the CI door's non-verdicts since the outage" | Lines 204, 209, 213, 224, 230, 245. `gh api …/reviews` shows "exit 2 → COMMENT … COULD NOT JUDGE" on #294 (08:13:43Z) and #295 (08:27:51Z) too. | holds |
| investigator 4616 and the cure; bypass door 4571's YES and the restores; the §6 selections with the attribution correction; the two doctrine forks | as at the first cut | holds |
| "No product or test file moves (0 paths …)" | measured | holds |
| Landing-Basis "records door 4625 (dispatched on this cut, …)" | I was dispatched on #293's cut (13:12:40 IST) and resumed by message on this one (13:57:51 IST) | advisory A12 (door 4614's A8 precedent) |

**Commit = PR.** The title equals the subject, and the body equals the message less its trailers. `git interpret-trailers --parse` reads Landing-Basis, Co-Authored-By and Claude-Session.

### R4. The docket's new lines (D26:235–245)

**Times read from the transcripts (IST):**

| event | transcript | docket |
|---|---|---|
| #293 opened | 07:41:36Z = 13:11:36 | 235 (13:12) |
| 4625 dispatched | 13:12:40 | 236, "13:12" |
| 4623 hand-back | 13:17:59 | 237 (13:19) |
| 4624 dispatched | 13:19:29 | 237 |
| 4625 hand-back | 13:40:16 | 238 (13:41) |
| #293 closed | 13:41:59 | 244, "13:4x" |
| 4624 SAFE | 13:41:25 | 243 (13:43) |
| #294 opened | 08:13:16Z = 13:43:16 | 244 (13:43) |
| #294 merged | 13:57:00 | 245 (13:57) |

All hold.

**Shas and PRs:**
- `43fe2bcf`'s parent is `3bd11065`; six files, +338/−81 by numstat; its subject equals 237's quotation.
- `67e800be` is #294's head, 2 commits on `3bd11065`.
- `52cbd514` is #294's merge.
- `bd6cd67e` is #293's head.
- The local branch and worktree of the first cut are gone. Its remote branch remains, which is not claimed otherwise.

**Quotations.** Every quoted fragment of 235–245 was found in its source. I excluded my own transcript and any file that already carries the docket line. The ones my search missed were checked by hand:
- **235:** the cut's printed lines in the hand's tool result at 13:11:37 IST (the guard line; "1 commit(s) 6 path(s)"; "✓ all five checks clean"; "pushed … tip bd6cd67e").
- **237:** `P/makers/verdict-shapes-MAKER-4623.md` lines 112–113 ("Ran 3 tests in 32.618s" / "FAILED (failures=3)") and 166 ("Ran 41 tests in 50.858s"); its deviations and its slip, found.
- **238:** my first report's four headings, with nested quotes converted.
- **243:** door 4624's A3 (lines 367–368), A1 ("Under 3.12.14 (CI's interpreter …), any file nested deeper than 9,997 …", line 359) and A2's README clause. Its BLOCKING section is "**None.**" (lines 350–352). Its last line is "SAFE". The owed list follows A1, A2, A4, A5 and A6.
- **244:** the cut's printed lines at 13:43:18 IST ("blob ids identical for 6 of 6 compared files"; the R-S8.tamper/R-S8.truncation ledger step, verbatim; "module: OK"; "2 commit(s) 10 path(s)").
- **245:** #294's check-runs are all success but the door (failure); its review is a COMMENT "COULD NOT JUDGE". Between `3bd11065` and `52cbd514`, R-S8.tamper and R-S8.truncation change their capability, witness and evidence cells, and their state stays AMBER. My ledger run at the tip gives GREEN 59, AMBER 59, RED 64.

**Pointers.** Every pointer in 239–242 resolves to the line or row it names, by number and by label:
- 226 is 12:45 IST and 217 is 12:24 IST;
- 217 does not contain "new module";
- row 126 contains both phrases;
- rows 100 and 127 contain "ten commits on 8190d3be";
- 213 is 12:07 IST and contains "the third pushed cut of the unit";
- 210 contains "could not push";
- 205, 206 and 217 carry the quoted clauses.

**Saved verbatim.** `P/doors/records-12-DOOR-4625.md` is the hand's first-line note, a blank line, my 27,839-character hand-back byte-for-byte, and one newline.

### R5. The register's new rows (133–138)

**Harness figures.** Each equals the task-notification usage block in the orchestrator transcript:

| agent | tokens | tool uses | duration |
|---|---|---|---|
| 4623 | 373,835 | 106 | 1,829,119 ms = 30 min 29 s |
| 4625 | 304,964 | 141 | 1,667,454 ms = 27 min 47 s |
| 4624 | 325,146 | 81 | 1,319,208 ms = 21 min 59 s |

**Row by row:**
- **Row 133** (the 4625 dispatch) says "dispatched 13:12 IST". Holds.
- **Row 134** (4623 hand-back): each clause I checked is in the maker's report (base, commit, the standalone run, archmap and check_landing, the two proposed deltas, the deviations).
- **Row 135** points at row 126 and says what is false there. The maker's report calls the helper new (line 105), never the module. Holds.
- **Row 136** points at rows 100 and 127 and says what is false there. Holds.
- **Row 137** (my hand-back): its four grounds and ten advisories are my report's. My own counts are copied: "about 300,000", "about 139", ≈29 min. The verdict is REFUSED. Holds.
- **Row 138** (4624 hand-back): SAFE, and A1–A7 match its advisory headings. Holds.

### R6. The rulings file

- **The edits.** At `bd6cd67e` → `18e887c6` the diff is exactly three edits: the preface (third person), 121 ("the relay names no actor") and the sub-heading.
- **The relay.** 119–121 were re-read against the relay (07:36:52Z) and the peer's correction (07:38:06Z). Labels and selections are verbatim, and 120's and 121's descriptions are verbatim.
- **Hashes, recomputed:**
  - SKILL.md sha256 `e3578b4a487cc726a6d80260b544f4a429c06f89e9874a748a2c71408972da78` (unchanged, mtime 06:11).
  - SKILL.md lines 128–147 sha256 `8a6505bd048033ce…`, `cmp`-equal to RULINGS lines 15–34.

### R7. The walls

- **Paths.** No sealed path (`SEALED` ∩ the 6 paths is empty), and no walled path.
- **Person-data.** `pii.non_fictional_pii` over all 1,142 added lines: 0 hits.
- **Names.** The account name and the co-founder's first name and surname each occur 0 times.
- **The ledger module.** `SPINE_TEST_WORKER=4625 python3 -m unittest packages.spine.tests.test_capability_ledger` in the tip gave `Ran 3 tests in 0.574s` / `OK`.
- **Clean tree.** `git status --porcelain` printed 0 lines.

### BLOCKING at 18e887c6

**B5. The message names four of the stretch's landings as the whole list and omits #294, which the new lines carry.** It reads: "The docket's new lines carry the stretch's landings (#289 records part 11, #290 the zero-audience rest, #291 the route guard's shadowed duplicate, #292 the one-line verdicts)". The stretch, in the message's own words, runs "from records part 11's ninth cut at 11:39 IST to this cut". The cut is made "from main 52cbd514", which is #294's merge commit. The new docket lines carry #294's cut and push (244, 13:43 IST) and its merge (245, 13:57 IST, "main `52cbd514`"). So the stretch has five landings and the list names four. The whole verdict-shapes unit is absent from the message's inventory: maker 4623's hand-back (237), door 4624's SAFE (243) and the cut (244).

This is §3.15's shape. The enumeration was true of the first cut's population (base `3bd11065`, before #294) and was carried unchanged onto a cut whose population grew. It is the same sentence B4 was about. A commit message cannot be amended once landed, so the cure is a re-cut.

### Advisory at 18e887c6

- **A11. 119 (A)'s description departs from the relay beyond the preface's "rendered in the third person".**
  - The relay reads "a records unit **you own**: … and your disposition; … so this **needs** your word".
  - The file reads "a records unit: … and his disposition; … so this **needed** his word". "you own" is dropped rather than rendered, and the tense changes.
  - The labels and selections are verbatim. A true preface would say the descriptions are rendered in the third person and past tense, with "you own" omitted. Alternatively, keep "he owns", which the hand's correction at 233 already qualifies.
- **A12. The Landing-Basis says "records door 4625 (dispatched on this cut, …)", as does `P/cut-records-12v2.sh:2`'s header ("the records door dispatched on the cut").**
  - I was dispatched on #293's cut (13:12:40 IST) and resumed by message on this one (13:57:51 IST).
  - The door named is the one reviewing this cut, so the substance holds. This is door 4614's A8 on part 11, taken the same way.
  - The cure there became a false universal (B6). A true form is "dispatched on the first cut and resumed by message on this one".
- **A13. The register has no dispatch row for door 4624.**
  - Its header says "a new worker's row is written at dispatch with 'in flight' cells". Line 237 records the dispatch at 13:19 IST and claims only 4623's hand-back row, which is true.
  - The evidence branch's commit `01a02046` is subjected "maker 4623's hand-back; door 4624 dispatched", and neither register copy (`P/cost-ledger-2026-09-26.md`, the evidence branch's) carries a 4624 dispatch row.
- **A14. For the next landing: the first-line note on the saved copy of my report says "the harness refused the door's write of this file".** I made no write attempt. My first line says the harness tells sub-agents not to write report files. "The harness forbids sub-agents' report files" would be exact.
- **A10 stands.**

### Could not verify at 18e887c6

- **The founder's selections themselves.** They are relayed, as before.
- **#295's CI beyond the CI door's COMMENT at 08:27:51Z.** I did not read its shard results.
- **My own token figure for this re-check.** The session counter did not move during it (14,698,533 at every reading), so I have no count of my own. The harness's notification is the figure to use.

### Cost of this re-check

- **Tokens:** not measured by me (the counter did not move; see above).
- **Tool uses:** 34, counted by hand, including this hand-back.
- **Wall time:** 08:28:00Z (13:58:00 IST) to about 08:35Z.
- **Worktree:** `door-4625-r2` at `18e887c6`, removed.

REFUSED

**I did not write a file.** This harness forbids sub-agents' report files. This message is the second re-check, to be appended verbatim to `P/doors/records-12-DOOR-4625.md` after the first re-check. (`P/`, `M/` and `T/` are as defined in the first report.)

## Re-check at 39af6e98 (#296, the third cut) — written 2026-09-26 14:10 IST

### S0. What was run

- **The tip.** `git fetch`, then `origin/main` = `52cbd514` (#294's merge). PR #296 is OPEN, head `claude/land-records-12v3-2026-09-26` = `39af6e98ec318b01d439517a0af8e3cf2eae1390`, one commit, `HEAD^` = `52cbd514`, committed 14:07:06 +0530.
- **#295.** CLOSED and unmerged at 08:36:40Z (14:06:40 IST).
- **Worktree.** A detached throwaway at `~/Work/.libration-platform-worktrees/door-4625-r3`. `git status --porcelain` printed 0 lines, and the worktree is removed (rc 0).
- **Commands.** No `cd`, and no scratch file outside `M/`.

**The diff.** `origin/main..39af6e98` has 6 files, +1149/−0: DOOR-4614 +781, INV-4616 +259, DOCKET +46, RULINGS +34, cost-ledger +27, HANDOFF_LOG +2.

**Against `18e887c6`.**
- The docket and the register there are each a byte-prefix of the tip's. The new material is docket lines 246–248 and register rows 139–142.
- The two copies are byte-equal to the earlier cut's.
- RULINGS differs, 7,929 → 7,973 bytes, by exactly three edits (a word diff): the preface's "("you", "your")" and "with no other change", and 119's "he owns" and "needs".

### S1. Append-only

- **Byte-prefix.** Each file on main is a byte-prefix of the tip's (Python compare):

  | file | main | tip | growth |
  |---|---|---|---|
  | DOCKET | 171,512 bytes / 202 lines | 211,315 / 248 | +39,803 |
  | cost-ledger | 61,720 / 115 | 80,281 / 142 | +18,561 |
  | HANDOFF_LOG | 122,708 | 123,027 | +319 |

- **Deletions:** 0.
- **The ledger:** `git diff --quiet … -- exchange/CAPABILITY_LEDGER.md` rc 0.
- **The log line.** `## 2026-09-26 14:07 IST — records part 12 … cut from main 52cbd514`. Its time matches the commit and its base matches.

### S2. Each finding against the cure

| finding | the cure at 39af6e98 | status |
|---|---|---|
| B5 (the typed landings list) | The list is now generated by `P/cut-records-12v3.sh`, which matches `\*\*#(\d+) merged — ([^*(]+)` over the docket lines after main's last. It reads #289 (records part 11), #290, #291, #292 and #294. My independent reading agrees with it, on all three counts below. | cured |
| A11 (119 beyond the third person) | Each relayed question, label, selection and description, with "you own"→"he owns" and "your"→"his", is a substring of the file. That holds for all three entries, 12 of 12 checks. The preface says "("you", "your") … with no other change". | cured |
| A12 (the trailer) | "records door 4625 (dispatched on the part's first cut and resumed by message on each later cut it reviewed, …)". My transcript's inbound messages: 13:12:40 IST (the dispatch, #293), 13:57:51 IST (#295) and 14:07:40 IST (#296). The part's cuts are #293, #295 and #296 only (`gh pr list`, head `land-records-12*`). No cut went unreviewed. | cured |
| A13 (no 4624 dispatch row) | Row 141, marked "written late"; "dispatched 13:19 IST" matches 4624's first transcript line (13:19:29). But see B6. | cured, with a new defect in the row (B6) |
| A14 (the saved note) | The saved copy's first line: "the harness forbids sub-agents' report files … the re-check is appended after the first report". Both of my hand-backs sit in it byte-for-byte (27,839 and 16,569 characters), in order, separated by `\n\n`, with one trailing newline. | cured |
| B1–B4, A1–A9 | unchanged since `18e887c6` (the docket and register are prefix-extended; the message's clauses carry over) | stay cured |
| A10 | not addressed | stands, cosmetic |

**My independent reading of the landings list:**
- `gh pr list --state merged` since 06:09Z gives #289, #290, #291, #292 and #294, and nothing else.
- Every `#NNN merged` in D26:203–248 is on lines 209, 213, 224, 230 and 245, and nothing else.
- The titles are the docket lines' bold titles. #289's is cut at "(" by the regex, which is faithful.
- None is missed, none is invented.

### S3. The message, sentence by sentence

| claim | measurement | holds / false |
|---|---|---|
| Subject; "third stretch … cut from main 52cbd514" | the six paths; `HEAD^` | holds |
| "extended: DOCKET (+39803 …; main's 171512 …); cost-ledger (+18561 …; main's 61720 …)" | measured; equal to `P/copies-records-12v3.txt` | holds |
| the two copies and their classification (1 disclosure, INV-4616; 1 none, DOOR-4614) | byte-equal to the earlier cuts', which equal their sources but for the one disclosed path | holds |
| RULINGS … "the relay disclosed in its first paragraph, the ruled shape copied verbatim" | 7,973 bytes, `cmp`-equal to `P/rulings-2026-09-26-draft.md`; hashes in S6 | holds |
| "Modified files … session/HANDOFF_LOG.md" | measured | holds |
| the guard: "all 6 staged files … found it in none" | printed line at 14:07:12 IST: "guard: the added lines of 6 staged file(s) … 0 added line(s) carry it"; my scan: 0 | holds |
| "The ledger step: none"; the 15 counts | `diff --quiet` rc 0; my run's counts equal `P/ledger-records-12v3.txt` (`diff` rc 0) | holds |
| the generated landings list | S2 | holds |
| "the records door's fourth re-check and its A15 pointer …", "the hand's dated corrections …" | 203–205; 226, 227, 239–242 | holds |
| "and records door 4625's refusal of this part's first cut with its cures" | 238–242. It is true, but the new lines also carry my refusal of the second cut and its cures (248); see A15. | holds |
| the CI door's non-verdicts; 4616; 4571; the §6 selections; the doctrine forks | as before; #296's CI door review at 08:38:24Z is again "exit 2 → COMMENT" | holds |
| "No product or test file moves (0 paths …)" | measured | holds |

**Commit = PR.** The title equals the subject, the body equals the message less its trailers, and three trailers parse. `P/msg-records-12v3.txt` equals the commit message.

### S4. The docket's new lines (D26:246–248)

**Line 246 (13:57 IST).** The second cut pushed.
- The printed lines are in the hand's tool result at 13:57:17 IST: the 7,929 bytes, the ledger step, "module: OK", the guard, "1 commit(s) 6 path(s)", "✓ all five checks clean" and "tip 18e887c6".
- #295 was created at 08:27:17Z.
- "door 4625 asked by message" is 13:57:51 IST in my transcript.
- Holds.

**Line 247 (13:59 IST).** "Maker 4626 dispatched at 13:59 IST". Its first transcript line is 13:59:08. The brief `verifier-nesting-MAKER-4626.md` exists. "In flight: maker 4622 …" holds, since 4622's transcript has no hand-back. Holds.

**Line 248 (14:06 IST).**
- My re-check's hand-back is at 14:05:36 IST, and #295 was closed at 14:06:40 IST.
- My B5 heading is copied verbatim, and "The enumeration was true of the first cut's population … It is the same sentence B4 was about." is my text with a marked cut.
- The cures listed are the ones in S2.
- **But: "Every earlier ground and advisory it found cured (its R2 table)" is false (B7).**

### S5. The register's new rows (139–142)

- **Row 139 (4625 · re-check):** "dispatched 13:57 IST", matching 13:57:51. Holds.
- **Row 140 (4626):** "dispatched 13:59 IST", matching 13:59:08. Holds.
- **Row 141 (4624 · dispatch, written late):**
  - "dispatched 13:19 IST (read from its transcript's first line)" holds (13:19:29).
  - "this row is written after its hand-back row" holds.
  - **"see the hand-back row below it" is false (B6).**
- **Row 142 (4625 · re-check hand-back):**
  - 309,510 tokens (cumulative), 34 tool uses and 7 min 58 s all match the task notification at 14:05:49 IST (`<subagent_tokens>309510</subagent_tokens><tool_uses>34</tool_uses><duration_ms>477773</duration_ms>`).
  - 309,510 ≥ 304,964, my earlier row.
  - The B5 wording, the "same sentence B4 was about" quotation, the four advisories and "the counter did not move" are all mine.
  - **"every earlier ground and advisory cured (its R2 table)" is false (B7).**

### S6. The rulings file

- **Against the relay** (07:36:52Z) **and the peer's correction** (07:38:06Z): every question, option label, selection and description of 119–121 is present, in the third person as the preface now states (S2, A11).
- **The attribution in 119** follows 233 and the peer.
- **Hashes, recomputed.** SKILL.md sha256 is `e3578b4a487cc726a6d80260b544f4a429c06f89e9874a748a2c71408972da78`. Its lines 128–147 and the file's lines 15–34 both hash to `8a6505bd048033ce…`, and `cmp` rc 0.

### S7. The walls

- **Paths.** No sealed path, and no walled path.
- **Person-data.** `pii.non_fictional_pii` over all 1,149 added lines: 0 hits.
- **Names.** The account name and the co-founder's first name and surname occur 0 times each.
- **The ledger module.** `SPINE_TEST_WORKER=4625 python3 -m unittest packages.spine.tests.test_capability_ledger` gave `Ran 3 tests in 0.618s` / `OK`.
- **Clean tree.** `git status --porcelain` printed 0 lines.

### BLOCKING at 39af6e98

**B6. Register row 141 sends the reader to a row that is not there.** Its outcome cell reads "see the hand-back row below it". Door 4624's hand-back row is row 138, three rows above row 141 (`awk -F'|' 'NR==138 || NR==141'`: "138: 4624 (hand-back) | SAFE", "141: 4624 · dispatch (written late) | see the hand-back row below it"). Below row 141 is only row 142, my own re-check. The row's own middle cell says it "is written after its hand-back row", which is the truth the pointer contradicts. "above it (row 138)" would be exact.

**B7. D26:248 and register row 142 state that my re-check found every earlier ground and advisory cured. My R2 table says otherwise.**
- D26:248: "Every earlier ground and advisory it found cured (its R2 table)."
- Row 142: "every earlier ground and advisory cured (its R2 table)".
- My R2 table, in the saved report's second section, reads for A10: "Not addressed. The saved copy of my own first report has the same property. | stands, cosmetic". For A2 it reads "cured in substance; remainder A11".

So the record now attributes to a door a finding it did not make, and cites the very table that refutes it. This is §3.17's class: a checker's reservation erased in the relay. Row 139 has it right ("its B1–B4 and A1–A9 cured"). A true form is "every earlier ground and A1–A9 cured, A2 with a remainder (A11); A10 stands (its R2 table)".

### Advisory at 39af6e98

- **A15. The message's inventory names "records door 4625's refusal of this part's first cut with its cures" but not the refusal of the second cut (D26:248) or its cures.**
  - The clause is true, and the list is not presented as exhaustive, so this is not B5's shape.
  - The generated-from-the-docket approach used for the landings could cover the door verdicts too.
- **A10 stands**, cosmetic.

### Could not verify at 39af6e98

- **The founder's selections themselves.** They are relayed, as before.
- **#296's CI beyond the CI door's COMMENT.** I did not read its shards.
- **My own token figure.** The session counter did not move during this re-check either (14,698,533 at the resume; about 14,670,000 at the last readings, a drift I cannot attribute to this re-check alone). The harness's notification is the figure to use.

### Cost of this re-check

- **Tokens:** not measured reliably by me (see above).
- **Tool uses:** 17, counted by hand, including this hand-back.
- **Wall time:** 08:37:47Z (14:07:47 IST) to about 08:41Z.
- **Worktree:** `door-4625-r3` at `39af6e98`, removed.

REFUSED

**I did not write a file.** This harness forbids sub-agents' report files. This message is the third re-check, to be appended verbatim to `P/doors/records-12-DOOR-4625.md` after the second re-check. (`P/`, `M/` and `T/` are as defined in the first report.)

## Re-check at 2eb54603 (#297, the fourth cut) — written 2026-09-26 14:15 IST

### U0. What was run

- **The tip.** `git fetch`, then `origin/main` = `52cbd514` (#294's merge). PR #297 is OPEN, head `claude/land-records-12v4-2026-09-26` = `2eb5460374699304382507e0e9516e178a215968`, one commit, `HEAD^` = `52cbd514`, committed 14:11:55 +0530.
- **#296.** CLOSED and unmerged at 08:41:50Z (14:11:50 IST).
- **Worktree.** A detached throwaway at `~/Work/.libration-platform-worktrees/door-4625-r4`. `git status --porcelain` printed 0 lines, and the worktree is removed (rc 0).
- **Commands.** No `cd`, and no scratch file outside `M/`.

**The diff.** `origin/main..2eb54603` has 6 files, +1154/−0: DOOR-4614 +781, INV-4616 +259, DOCKET +49, RULINGS +34, cost-ledger +29, HANDOFF_LOG +2.

**Against `39af6e98`.**
- The docket and the register there are each a byte-prefix of the tip's. The new material is docket lines 249–251 and register rows 143–144.
- RULINGS and both copies are byte-equal to the earlier cut's.
- The message differs only in the two byte counts and the door-verdict clause (a sentence diff).

**A correction to my own last figure.** My second re-check counted "17" tool uses. The harness's notification says 13 (`<tool_uses>13</tool_uses>`, 14:11:10 IST). I re-counted my calls for that round and there were 13, so my hand count was wrong.

### U1. Append-only

- **Byte-prefix.** Each file on main is a byte-prefix of the tip's (Python compare):

  | file | main | tip | growth |
  |---|---|---|---|
  | DOCKET | 171,512 bytes / 202 lines | 213,652 / 251 | +42,140 |
  | cost-ledger | 61,720 / 115 | 81,043 / 144 | +19,323 |
  | HANDOFF_LOG | 122,708 | 123,027 | +319 |

- **Deletions:** 0.
- **The ledger:** `git diff --quiet … -- exchange/CAPABILITY_LEDGER.md` rc 0.
- **The log line.** `## 2026-09-26 14:11 IST — records part 12 … cut from main 52cbd514`. Its time and base both match.

### U2. Each finding against the cure

| finding | the cure at 2eb54603 | status |
|---|---|---|
| B6 (row 141's "below it") | Line 251 and row 144 say row 141's "see the hand-back row below it" is false, and that door 4624's hand-back row is row 138, above it. I read rows 138, 141 and 142 by `awk`: "138: 4624 (hand-back)", "141: 4624 · dispatch (written late)", "142: 4625 · re-check (hand-back)". | cured |
| B7 (the "every earlier ground and advisory" claim) | Line 251 and row 144 quote both false phrases, and each is present at line 248 and row 142. They give the door's reading, "every earlier ground and A1–A9 cured, A2 with a remainder (A11); A10 stands", which is my B7's proposed wording less "(its R2 table)", and true of my R2 table. On the locus, see A16. | cured |
| A15 (the second refusal missing from the inventory) | The clause now reads "records door 4625's verdicts on this part's earlier cuts, read from those lines by the generator — #293 (REFUSED), #295 (REFUSED), #296 (REFUSED) — with the hand's cures of each". Detail in the list below. | cured |
| B1–B5, A1–A9, A11–A14 | unchanged from `39af6e98` | stay cured |
| A10 | not addressed | stands, cosmetic |

**How the A15 clause is generated and checked:**
- `P/cut-records-12v4.sh` applies the regex `\*\*Records door 4625 (SAFE|REFUSED)[^#]*\(#(\d+)` to the docket lines after main's last.
- My own reading: the only door-4625 verdict lines in D26:203–251 are 238 (#293, REFUSED), 248 (#295, REFUSED) and 250 (#296, REFUSED).
- Line 236, the dispatch, does not match the regex, rightly.
- None is missed, none is invented.
- The cures sit at 239–242, in line 248's cure list, and at 251.

**The landings list (B5's generator) reads the same** five merges, #289, #290, #291, #292 and #294. `gh pr list --state merged` since 06:09Z gives exactly those five.

### U3. The message, sentence by sentence

| claim | measurement | holds / false |
|---|---|---|
| Subject; "third stretch … cut from main 52cbd514" | `HEAD^` | holds |
| "extended: DOCKET (+42140 …; main's 171512 …); cost-ledger (+19323 …; main's 61720 …)" | measured; equal to `P/copies-records-12v4.txt` | holds |
| the two copies and their classification | byte-equal to the earlier cuts' (DOOR-4614 equals its source; INV-4616 differs by the disclosure and one path) | holds |
| RULINGS "… the relay disclosed in its first paragraph, the ruled shape copied verbatim" | 7,973 bytes, equal to the earlier cut's; hashes in U6 | holds |
| "Modified files … session/HANDOFF_LOG.md" | measured | holds |
| the guard: "all 6 staged files … found it in none" | My scan of the 1,154 added lines finds 0. The hand's captured output at 14:12:01 IST shows only the tail ("check_landing: ✓ all five checks clean", "pushed … tip 2eb54603"), so I did not see the guard's printed line for this cut. The script exits before committing when the guard finds a line (`cut-records-12v4.sh`, the `[ "$left" = "0" ] \|\| … exit 2` step), and the commit exists. | holds (the printed line unseen) |
| "The ledger step: none"; the 15 counts | `diff --quiet` rc 0; my run's counts equal `P/ledger-records-12v4.txt` (`diff` rc 0) | holds |
| the landings list; the door's verdicts #293, #295, #296 | U2 | holds |
| the fourth re-check of door 4614; the hand's dated corrections; the CI door's non-verdicts (#297's review at 08:42:29Z is again "exit 2 → COMMENT"); 4616; 4571; the §6 selections; the forks | as before | holds |
| "No product or test file moves" | measured | holds |
| Landing-Basis "records door 4625 (dispatched on the part's first cut and resumed by message on each later cut it reviewed, …)" | Four inbound messages: 13:12:40 IST (the dispatch, #293), 13:57:51 (#295), 14:07:40 (#296) and 14:12:34 (#297). The part's cuts are #293, #295, #296 and #297 only (`gh pr list`, head `land-records-12*`). | holds |

**Commit = PR.** The title equals the subject, the body equals the message less its trailers, and three trailers parse. `P/msg-records-12v4.txt` equals the commit message.

### U4. The docket's new lines (D26:249–251)

**Line 249 (14:07 IST).** The third cut pushed.
- The generated list is quoted verbatim from the third cut's message.
- The guard line and "1 commit(s) 6 path(s)" / "✓ all five checks clean" are in the hand's tool result at 14:07:12 IST, with tip `39af6e98`.
- #296 was created at 08:37:11Z.
- "door 4625 asked by message" is 14:07:40 IST in my transcript.
- Holds.

**Line 250 (14:11 IST).**
- My hand-back is at 14:10:58 IST, and #296 was closed at 14:11:50 IST.
- Both headings are verbatim ("B6. Register row 141 sends the reader to a row that is not there."; "B7. D26:248 and register row 142 state that my re-check found every earlier ground and advisory cured. My R2 table says otherwise.").
- "A10 "stands, cosmetic" and A2 "cured in substance; remainder A11"" is my R2 table's wording.
- "Its own words for the cure, taken" is my B7's wording.
- "B5 and A11–A14 it found cured" is my S2. A13 was cured with the defect I raised as B6, which the line names separately.
- Holds.

**Line 251 (14:11 IST).**
- The pointers resolve: line 248 is labelled 14:06 IST and carries "Every earlier ground and advisory it found cured (its R2 table)"; row 142 carries "every earlier ground and advisory cured (its R2 table)"; row 141 carries "see the hand-back row below it"; row 138 is 4624's hand-back.
- Holds (A16 on the locus).

**The saved report.** `P/doors/records-12-DOOR-4625.md` carries all three of my hand-backs byte-for-byte, in order (27,839, 16,569 and 11,460 characters, at offsets 275, 28,116 and 44,687). Its first line now says "the harness forbids sub-agents' report files".

### U5. The register's new rows (143–144)

- **Row 143 (4625 · re-check 2):** "dispatched 14:07 IST", matching 14:07:40. Holds.
- **Row 144 (the correction):** it points at rows 141 and 142 and says what is false in each. The hand-back row is row 138, above. Holds (A16 on the locus).
- **The hand-back row for my second re-check is not at this tip.** The figures the hand gives for it (338,274 tokens cumulative, 13 tool uses, 3 min 31 s) match the harness notification at 14:11:10 IST (`duration_ms` 210,711). 338,274 ≥ 309,510, my earlier row. Nothing in this landing claims the row (A17).

### U6. The rulings file

- **Unchanged from `39af6e98`** (byte-equal), where every relayed question, option label, selection and third-person description was checked, 12 of 12.
- **Hashes, recomputed.** SKILL.md sha256 `e3578b4a487cc726a6d80260b544f4a429c06f89e9874a748a2c71408972da78`. SKILL.md lines 128–147 are `cmp`-equal (rc 0) to RULINGS lines 15–34, which hash to `8a6505bd048033ce…`.

### U7. The walls

- **Paths.** No sealed path, and no walled path.
- **Person-data.** `pii.non_fictional_pii` over all 1,154 added lines: 0 hits.
- **Names.** The account name and the co-founder's first name and surname occur 0 times each.
- **The ledger module.** `SPINE_TEST_WORKER=4625 python3 -m unittest packages.spine.tests.test_capability_ledger` gave `Ran 3 tests in 0.579s` / `OK`.
- **Clean tree.** `git status --porcelain` printed 0 lines.

### BLOCKING at 2eb54603

**None.** B6 and B7 are cured, and every earlier ground stays cured. I found no false statement in the new lines, the new rows, the message or the trailers against the bytes, git, gh or the transcripts.

### Advisory at 2eb54603

- **A16. Line 251 and row 144 say "the door's R2 table reads, in its words, "every earlier ground and A1–A9 cured, A2 with a remainder (A11); A10 stands"".**
  - The words are mine, from the B7 paragraph of my second re-check ("A true form is …"). The R2 table itself states the same thing row by row, in other words.
  - Line 250 places them correctly ("Its own words for the cure").
  - The substance is true; only the locus is loose.
- **A17. At this cut, row 143 (my second re-check) still reads "in flight".** Its hand-back (REFUSED, 14:10:58 IST) is recorded at line 250 and happened before the cut, but its hand-back row is not in this landing. No line claims it. The coordinator says it is appended after this message.
- **A10 stands**, cosmetic.

### Could not verify at 2eb54603

- **The founder's selections themselves.** They are relayed, as before.
- **This cut's guard printed line.** It is not in the captured tool output; U3 gives what stands in for it.
- **#297's CI beyond the CI door's COMMENT.** I did not read its shards.
- **My own token figure.** The harness's notification is the figure to use.

### Cost of this re-check

- **Tokens:** not measured by me.
- **Tool uses:** 10, counted by hand, including this hand-back. My last hand count was 4 over the harness's, so take the harness's figure.
- **Wall time:** 08:42:44Z (14:12:44 IST) to about 08:46Z.
- **Worktree:** `door-4625-r4` at `2eb54603`, removed.

SAFE
