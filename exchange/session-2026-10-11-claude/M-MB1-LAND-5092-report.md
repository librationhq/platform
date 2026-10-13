*Saved verbatim by the orchestrating hand from maker 5092's round-3 SubagentHandback message (M-MB1-LAND round 1: MB-1's landing package prepared on a fresh clone of main at `e397136c5` while HARDENER-1 gates; cut by the fifth strike after items 1–2 and finished after the resume; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:33 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5092, round 3: MB-1's landing package

The package is built: staged, uncommitted, on `main` at `e397136c5`, in `<S>/mb1-land/clone`, where `<S>` is `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

**It cannot go green as briefed: the capability ledger test is red until you add the ledger rows (ruling 125).** Everything else checks out.

Nothing was pushed, there were no `gh` writes (two `gh pr list` reads, both inside the window dry run), nothing was written in H, and no walled path was opened.

## State after the session-limit cut
- **Clock:** I resumed at `Tue Oct 13 07:19:56 IST 2026` and closed at `Tue Oct 13 07:29:55 IST 2026`. Round 3 had started at 03:04:56; the limit cut it at about 03:21.
- **What existed at the resume, all intact:**
  - the clone at `e397136c5` with the diff applied, 39 paths staged, 0 unstaged and 0 ignored;
  - all 39 digests matching my table (re-checked on resume, 0 moved);
  - the evidence carried and both READMEs written;
  - the register's integration block appended;
  - three runs done: `test_fictional_register`, `test_capability_ledger` and `test_stranger`. The ledger probe had been deleted.
  - Containers named 5092: 0.
- **Items finished before the cut:** 1 (clone, diff, register) and 2 (evidence and READMEs), plus part of 5.
- **Finished after the resume:** the rest of 5, then 3 (the texts), then 4 (the window), then 6 (this report).
- **H changed under the hand, not under me.** H's HEAD is now `79c56758b`, local saves of the hand's. The MB-1 records are now tracked in H's local branch. Their bytes are unchanged: four `cmp` exit 0, and the three originals hash as recorded.

## 1. The clone, the diff and the register
- **Clone:** `git clone --branch main https://github.com/librationhq/platform.git <S>/mb1-land/clone`, then `core.abbrev 9`.
  - HEAD = `origin/main` = `e397136c595aa51ca14dbf7da33827b55ab3850f`.
  - `origin/claude/mb1-recut-5080` = `db89321a77e298cbfa467c5c88e9bcd054e9a361`, the same as H's ref.
- **The diff:** `mb1.diff` = `git -C H diff a2eed0dfb..db89321a7`, 6271 lines, sha256/16 `05846b11bee95dba`, 0 binary patches. `apply --index --check` → exit 0, then `apply --index` → exit 0. No hunk failed.
  - Staged blob and mode equal the tip for all 30 paths (30 compared, 0 differing).
  - #326's paths ∩ MB-1's = 0.
- **Your figures differ from what I measured.** You gave "38 files, +5629 −1537". `git diff --shortstat a2eed0dfb db89321a7` gives **30 files, +5629 −143**: 11 non-evidence paths and 19 evidence files. 23 commits: 22 under the hand's git identity (maker 5080) and 1, `474625022`, authored by Codex.
- **Journey 5 was not re-bound.** You said journey 1 and journey 5 were re-bound. `tools/stranger_sources.json` changes **one digest, journey 1's**: `65c7ab56…` → `3daaecf52295e689…`. Journey 5 is unchanged (`git diff --quiet` exit 0); its bound digest stays `f81a6049022ac2bb…`. The staged contract is `cmp`-equal to the tip's (sha256/16 `017b8655f8e225c7`).
- **The register = main's 725 lines + the branch's 203 + a 19-line dated integration block.**
  - The first 928 lines equal `db89321a7`'s, and the first 725 equal main's. The file is +222 −0 against main.
  - The block names doors 5087 and 5088 per round, with their verdict lines verbatim and their carried paths.
  - It maps the three cited session paths to the carried copies (rule 38).
  - It says "MB-1 lands after HARDENER-1, whose register entry is 32. So these five entries are 33a–33e". The headings `32a–32e (provisional…)` stay as written.
  - It says ruling 235's file is on main from `e397136c5` (#326). That answers 5087's A7 under rule 36.
  - It gives the revert as this one commit, found by `git log --diff-filter=A --format=%H main -- packages/spine/api/receipt_door.py`.
- **No doored code file cites a session path.** Only the register's notes cite `exchange/session-2026-10-11-claude/journeys/{DOOR-MB1-a-5087,DOOR-MB1-b-5088,INV-MB1-STATUS-5073}.md`, and those are mapped.

## 2. The evidence
- **Seven records under `evidence/makers/mb-1-2026-10-12/` and `evidence/doors/mb-1-2026-10-12/`.**
- **Four are verbatim** (`cmp` exit 0): `M-MB1-RECUT-5080-round2-report.md`, `DOOR-MB1-a-5087.md`, `DOOR-MB1-a-r2-5087.md`, `DOOR-MB1-b-r2-5088.md`.
- **Three had to become labelled copies, a decision you should confirm.** Check 5's rule refused the originals:
  - `INV-MB1-STATUS-5073.md:58` email;
  - `M-MB1-RECUT-5080-report.md:52` email and `:143` phone;
  - `DOOR-MB1-b-5088.md:101` email.
  
  All three emails are one value (sha256/16 `78a4a5c134103e15`): the Codex lane's commit-author address. The phone is a fiction-digit number in E.164 form, PII-1's disclosed over-refusal. Verbatim, these files would red check 5 and the tree scan.
- **How the copies were made.** Following #326's `.redacted.md` and PII-1's labelled-copy precedents, `redact.py` makes `<name>.redacted.md`:
  - only the refused spans are replaced, by `[address redacted]` and `[number redacted]`;
  - a first line names the original with its full sha256 (`d0c67f90…`, `302a34a7…`, `9da9f3d5…`) and says what was replaced;
  - `diff` against the originals shows only lines `58c58`, `52c52 143c143` and `101c101`, plus the label.

| file | sha256/16 |
|---|---|
| makers/…/INV-MB1-STATUS-5073.redacted.md | `c8c3cdd5453f7426` |
| makers/…/M-MB1-RECUT-5080-report.redacted.md | `663b0e9131671df8` |
| makers/…/M-MB1-RECUT-5080-round2-report.md | `25c184570cf69e73` |
| makers/…/README.md | `749ac1b73f90f3ad` |
| doors/…/DOOR-MB1-a-5087.md | `8decc157c99763fe` |
| doors/…/DOOR-MB1-a-r2-5087.md | `cd1bc5fa6a08d0ce` |
| doors/…/DOOR-MB1-b-5088.redacted.md | `37ee1977d601c7be` |
| doors/…/DOOR-MB1-b-r2-5088.md | `ff86250b9b87fb1c` |
| doors/…/README.md | `1747c43db19527cb` |

- **The READMEs** follow HARDENER-1's shape. They give each verdict line verbatim:
  - 5087 r1: "**Verdict: SAFE.** I found no blocking finding.";
  - 5087 r2: "**Verdict: SAFE, with no blocking finding.**", and its signature on `3daaecf5…`;
  - 5088 r1: ruling 123 "YES", B1 and B2, REFUSED;
  - 5088 r2: ruling 123 "NO", "**None.**", SAFE.
  
  They also cover what a reader may conclude, and the distinction from the branch's own `evidence/*/mb1-receipt-door-2026-10-01/`. Every quotation was read back with `grep -c -F` and gave 1.

## Every staged path: sha256/16, staged = disk
- **29 equal the tip `db89321a7`:**
  - ARCHITECTURE_MAP.md `ca6a32381020a397`
  - app.py `4b65f9979e11edb5`
  - receipt_door.py `8aac02bcb12a0c46`
  - test_deflection_channel `219d540e871494bb`
  - test_disposition_preflight `e1608515498b74e5`
  - journey 1 `3daaecf52295e689`
  - test_member_door `adbc5c6ded93f765`
  - stranger_sources.json `017b8655f8e225c7`
  - a11y.test.tsx `885b595ba0535f3e`
  - ReportPage.tsx `087435666efe6234`
  - the branch's 19 records under `evidence/*/mb1-receipt-door-2026-10-01/`: BYPASS-4819 `e17c01213bbfe16d`, DESIGN-4820 `2b4ed1def5c1770e`, DOOR-4818 `7dc609ec749c30ac`, PLAN-DOOR-4740-v2-recheck `5427d1adbb8bd416`, PLAN-DOOR-4740 `13aabe8591372e31`, doors README `a548065eec5e2576`, BUILDER-4795 `3b5cb01e144ada18`, MANIFEST `e34ae2edddf98edf`, STATIC.json `af290d37a7465df2`, CHECKPOINT `b9367d3a00fecde4`, HANDBACK `189c1b28485c8b63`, PREPARATION `c33d063b18d586e1`, REVIEW `e5e2dec93ddf4f20`, VERDICT `5eee1f2f2f080f5d`, PROPOSAL `3760084adc84e912`, PLAN-INV-4732-v2 `c201f71130bacd82`, PLAN-INV-4732 `9fde9eb2c5984b19`, makers README `da01c1ff2c2b1e4b`, WITNESS-MAKER-4766 `fc83a2cd0b90b640`.
- **1 differs by the integration block:** exchange/CHECKER_CHANGES.md `f9e806bae5a628ce` (the tip's is `86e49037fc2d66aa`).
- **9 are new:** the table in §2.

**The clone at close.** HEAD `e397136c5` on `main`. Porcelain: 39 lines (28 `A`, 11 `M`), equal to `staged-paths.txt`. 0 unstaged, 0 ignored, `fix_plan.md` equal to its HEAD blob. `git diff --cached --shortstat`: `39 files changed, 7114 insertions(+), 143 deletions(-)`.

## 5. Checks
Each ran in the clone with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5092 python3 -P` and a `chdir` wrapper, one per call. The clone is itself an indexed tree.

| check | exit | result line |
|---|---|---|
| test_fictional_register | 0 | `Ran 13 tests in 21.155s` / `OK` |
| test_capability_ledger | **1** | `Ran 3 tests in 1.306s` / `FAILED (failures=1)`: "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes" |
| the same, with maker 5080's drafted ledger in a throwaway copy (deleted afterwards) | 0 | `Ran 3 tests in 1.002s` / `OK` |
| test_stranger | 0 | `Ran 34 tests in 9.135s` / `OK` |
| `tools/stranger.py` `check_source`, read-only on the staged bytes | 0 | `PASS: 14 files, required_ids 6 reviewed_base ac26388c` |
| test_migrations | 0 | `Ran 10 tests in 0.505s` / `OK` |
| test_suite_integrity | 0 | `Ran 6 tests in 45.907s` / `OK` |
| test_journey_1_member_reports | 0 | `Ran 1 test in 29.139s` / `OK` |
| test_journey_5_verifier_establishes | 0 | `Ran 1 test in 27.703s` / `OK` |
| `tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| person-data, check 5's rule over the staged diff | 0 | `TOTAL files=39 lines=7114 refused-under-check5=0` (also 0 with no exemption) |
| `check_landing.py --message land-msg-mb1.txt` | 0 | printed the declaration |

- `git interpret-trailers --parse` on the message gives exactly three trailers.
- Digest-claim lines 0; sealed ∩ staged = `[]`; walled paths staged 0.
- The banner, scanned as `fix_plan.md`, gives `[]`. The message without its attribution line gives `[]`.
- Containers named 5092: 0.

## 3. The texts (drafts; you own them). The log entry is not written.
**No log entry, and why:** HARDENER-1's package carried none, and neither `land.sh` nor THE_HANDOFF §4 writes one.

- `banner-mb1.txt`: 1 line, 3889 bytes, sha256/16 `54cdd9da960614fd`.
- `land-msg-mb1.txt`: 25 lines, sha256/16 `aa35e21581eace1b`.
- Both carry `__HAND_WRITES__` where only you can decide. The banner has one, about the ledger and matrix. The message has two: A1/A6, and the ledger run. The window refuses while they remain.

**banner-mb1.txt, whole:**

**⟢ 2026-10-12 · THE RECEIPT'S DOOR OPENS ONE REPORT'S STATUS AND NOTHING ELSE (MB-1).** WHY. The founder's ruling 144 (`exchange/RULINGS_2026-09-30.md`): "The receipt given at report time opens that one report's status and nothing else." Until now a reporter's only way back was `GET /api/reports/{report_id}`, a read keyed by her report's id. WHAT CHANGED. `packages/spine/api/receipt_door.py` (306 lines) and `packages/spine/api/app.py` (+53 −67): `POST /api/reports` hands a web reporter on a fictional campus a receipt — her report's id and an HMAC over (campus, report), 43 characters of base64url — and `GET /r/{receipt}` replaces the id-keyed read. In the module's own account, a receipt that does not verify, a report that does not exist and a campus that is not fictional all get one refusal page, byte for byte, a database that cannot answer gets one outage page, and nothing in the door writes. The page never shows another report, a reporter, a contact, an operator's name, her words, or a report or card id; its only filled slots are a place label and a role-typed node's label, each through the person-data register and escaped. The web receipt links to it (`web/src/ReportPage.tsx` +23 −4, `web/src/a11y.test.tsx` +83). `packages/spine/tests/test_member_door.py` (658 lines, 6 tests) holds a member's receipt from report to close, and journey 1, `test_deflection_channel` and `test_disposition_preflight` now read her receipt's page and compare it byte for byte, with its whole header set, against the page its expected words make. The named replay's contract (`tools/stranger_sources.json`) moves one digest, journey 1's, `65c7ab56…` → `3daaecf5…`, its refusal recorded first and then its pass. Register entries 32a–32e (provisional; 33a–33e, since HARDENER-1's entry is 32) record the five checker changes; an integration block names the doors and the carried paths. THE DOORS. 5087 (ordinary) SAFE in both rounds, and for ruling 123 it signs journey 1's bytes at `3daaecf5…`. 5088 (rulings 123 and 64(b)) refused round 1 on two counts — journey 1's page check compared only `<p>`/`<h1>` text and eight fixture values, so a disclosure main refused passed; and the deflection test's narrowing weakened a checker — then signed round 2 SAFE with its ruling-123 answer NO. The seven records — investigator 5073's report, maker 5080's two and the doors' four — are carried under `evidence/makers/mb-1-2026-10-12/` and `evidence/doors/mb-1-2026-10-12/`: four byte for byte, and three as labelled copies in which the spans the person-data guard refuses (the Codex lane's commit-author address in each, and one fiction-digit number in E.164 form in one) are replaced. Maker 5092 wrote a README in each directory. WHAT DOES NOT CHANGE. No migration, no sealed source, no activation. __HAND_WRITES__ (the capability ledger: rows J-1, J-1.interrupted and J-1.outsider move at this landing under ruling 125, or the ledger's own test stays red — say which rows moved, and the counts AMBER 60 → 61 and RED 63 → 62 if maker 5080's drafted rows are applied; and the matrix row M and 3.1.1, door 5087's A1). The receipt opens on a fictional campus only, and every page carries "DRAFT, not locked" until his member design round (ruling 147). Before any real campus, the module names what is owed: the receipt is keyed by the operator-session secret, so rotating it voids every receipt a person holds, and a dedicated receipt key or a stored per-report token comes first; a receipt never expires (PLAN-V2 F-6, his to set). J-1.interrupted's other half is not built: with no member session, a link lost before it was kept still leaves only a new report (MB-2's code door is the later cure). A change made inside the shared page shell (`ride_back._html`) still passes every test door 5088 ran — its A1, measured, and not a weakening relative to `main`.

**land-msg-mb1.txt, whole:**
```
land: the receipt's door opens one report's status and nothing else — MB-1 (rulings 64 89 123 144 235)

MB-1 lands: the receipt's door, under the founder's ruling 144 (exchange/RULINGS_2026-09-30.md:154): "The receipt given at report time opens that one report's status and nothing else." `POST /api/reports` hands a web reporter on a fictional campus a receipt, her report's id and an HMAC over (campus, report); `GET /r/{receipt}` (packages/spine/api/receipt_door.py, read by `report_read` in packages/spine/api/app.py) replaces `GET /api/reports/{report_id}`. In the module's own account, a receipt that does not verify, a report that does not exist and a campus that is not fictional all get one refusal page, byte for byte; a database that cannot answer gets one outage page; nothing in the door writes; and the page never shows another report, a reporter, a contact, an operator's name, her words, or a report or card id.

What changes, from the net diff of claude/mb1-recut-5080, a2eed0dfb..db89321a7 (23 commits, pushed; tip db89321a77e298cbfa467c5c88e9bcd054e9a361; 22 under the hand's git identity, made by maker 5080, and one, 474625022, keeping the Codex lane's authorship), applied to main at e397136c5 as one change. The branch's 30 paths, +5629 −143 (git diff --shortstat a2eed0dfb db89321a7): packages/spine/api/receipt_door.py (added, +306 −0); packages/spine/api/app.py (+53 −67); web/src/ReportPage.tsx (+23 −4); packages/spine/tests/test_member_door.py (added, +658 −0); packages/spine/tests/test_journey_1_member_reports.py (+219 −47); packages/spine/tests/test_deflection_channel.py (+42 −8); packages/spine/tests/test_disposition_preflight.py (+34 −11); web/src/a11y.test.tsx (+83 −0); ARCHITECTURE_MAP.md (+17 −5, regenerated); tools/stranger_sources.json (+1 −1, journey 1's digest); exchange/CHECKER_CHANGES.md (+203 −0, entries 32a–32e and two notes); and 19 records the branch carries under evidence/doors/mb1-receipt-door-2026-10-01/ and evidence/makers/mb1-receipt-door-2026-10-01/ (+3990 −0). This landing adds 19 lines at the register's end under a dated integration header and 9 files of evidence: 39 paths staged, +7114 −143 (git diff --cached --shortstat). The branch's 29 paths other than the register carry db89321a7's git blobs; the register's first 928 lines equal db89321a7's, and its first 725 equal main's. No migration.

The records, carried under rule 38, with a README in each directory: evidence/makers/mb-1-2026-10-12/INV-MB1-STATUS-5073.redacted.md, evidence/makers/mb-1-2026-10-12/M-MB1-RECUT-5080-report.redacted.md, evidence/makers/mb-1-2026-10-12/M-MB1-RECUT-5080-round2-report.md, evidence/makers/mb-1-2026-10-12/README.md, evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-5087.md, evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md, evidence/doors/mb-1-2026-10-12/DOOR-MB1-b-5088.redacted.md, evidence/doors/mb-1-2026-10-12/DOOR-MB1-b-r2-5088.md, evidence/doors/mb-1-2026-10-12/README.md. Four are byte-equal (cmp exit 0) to the files the hand saved at exchange/session-2026-10-11-claude/journeys/. Three are labelled copies: the person-data guard refuses the originals, so each copy replaces those spans only — the Codex lane's commit-author address once in each, and in maker 5080's round-1 report one fiction-digit number written in E.164 form — and its first line names the original with its sha256.

Each review, in its report's own words, on claude/mb1-recut-5080:
- Ordinary door 5087, round 1 on 98d3f142b (evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-5087.md): "**Verdict: SAFE.** I found no blocking finding."; SAFE.
- Rulings-123 and 64(b) door 5088, round 1 on 98d3f142b (evidence/doors/mb-1-2026-10-12/DOOR-MB1-b-5088.redacted.md): ruling 123 answer "YES"; blocking B1 and B2; REFUSED.
- Ordinary door 5087, round 2 on 98d3f142b..db89321a7 (evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md): "**Verdict: SAFE, with no blocking finding.**"; SAFE.
- Rulings-123 and 64(b) door 5088, round 2 on 98d3f142b..db89321a7 (evidence/doors/mb-1-2026-10-12/DOOR-MB1-b-r2-5088.md): "I am worker 5088, report-only. I built none of this and edited, committed, pushed and fetched nothing."; "## Item 1: is B1 cured? Yes."; "## Item 2: is B2 cured? Yes. The narrowing is undone."; ruling 123 answer "NO"; blocking findings "**None.**"; SAFE.

Ruling 123, for the one bound file MB-1 moves: tools/stranger_sources.json changes journey 1's digest, 65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d → 3daaecf52295e689aec5ecfcd7a806b3c2572c149e5466a7e8a9c6a11e4becc2, and nothing else. Condition 1, door 5087 round 2: "**I sign `packages/spine/tests/test_journey_1_member_reports.py`'s bytes at `3daaecf52295e689aec5ecfcd7a806b3c2572c149e5466a7e8a9c6a11e4becc2` on this base.**" Condition 2, door 5088 round 2, answer NO: "**The instrument is not weakened.** The contract moves one digest, and the refusal and the pass reproduce." The refusal was recorded first by maker 5080 at 07:23:07 and reproduced by door 5088 at 11:50:05; the pass at 07:23:31 and 11:50:15.

What no door read: the 19 integration lines maker 5092 appended to the register (the doors named with their carried paths, the session paths mapped to the carried copies, entries 32a–32e read as 33a–33e after HARDENER-1's 32, ruling 235's file on main since e397136c5, the revert in the landing's shape with the command that finds the landed sha), the two READMEs, and the three labelled copies' first lines. The advisories, taken or left: door 5087 round 2's A2 carries round 1's landing conditions — A7 (ruling 235's file absent at the base) is answered, because #326 landed exchange/RULINGS_2026-10-11.md on main at e397136c5; A1 (matrix row M and the 3.1.1 correction) and A6 (door 5087's report in J-1.interrupted's evidence cell) are __HAND_WRITES__; A9 (appeals items (5)–(7)) belongs to the appeals unit, which stacks on this tip. Door 5087 round 2's A1 (the docstring says "addresses" where the guard checks email addresses) is a words-only cure left open. Its A3 and door 5088's round-1 A5: the journey-1 signature is valid on this base only, and EM-1's re-cut changes the same file, so whichever lands second owes a door on the resolved bytes and a re-binding. Door 5088 round 2's A1 (the shared page shell's thin coverage) is carried as a ceiling; its A2 (two revert couplings) is met by reverting this one commit whole; its A3 and door 5087's A4 (the raw fixture loops now add no case) are kept, since removing them is a checker change.

The instrument (rulings 64, 89, 123 and 235): register entries 32a–32e, read as 33a–33e — journey 1's re-binding and its replaced assertions, the route census inside journey 1, test_disposition_preflight's and test_deflection_channel's reads of her receipt's page, and the Codex lane's strengthening — with their correction and round-2 notes. Its revert: this one commit, never part of it.

Run on this tree before the gate, by maker 5092 in this clone after staging: test_fictional_register 13 OK; test_stranger 34 OK; tools/stranger.py's check_source "PASS: 14 files, required_ids 6 reviewed_base ac26388c"; test_migrations 10 OK; test_suite_integrity 6 OK; test_journey_1_member_reports 1 OK; test_journey_5_verifier_establishes 1 OK; tools/archmap.py --check byte-equal; the person-data rule 0 refused over 7114 staged lines in 39 files; test_capability_ledger __HAND_WRITES__ (on the staged package it is FAILED (failures=1), the one by-design J-1.outsider refusal; with maker 5080's drafted ledger in a throwaway copy, 3 OK). By door 5087 round 2, on db89321a7: test_member_door, journey 1, test_deflection_channel, test_disposition_preflight, test_console, test_api, test_suite_integrity and test_fictional_register OK, the web suite (375 passed), archmap byte-equal and the person-data check over round 2's 186 added lines. By door 5088 round 2, on db89321a7: test_member_door, journey 1, test_deflection_channel, test_disposition_preflight, test_suite_integrity, test_migrations and test_stranger OK, and the person-data check over the same 186 lines. The full oracle's verdict is the gate capture's, not this message's.

Landing-Basis: unattended · ruling 19 of 2026-09-13 (exchange/STANDING_AUTHORITY.md:53-55) · MB-1, the receipt's door of ruling 144 (exchange/RULINGS_2026-09-30.md:154), landed on ruling 19's three conditions — the oracle's verdict in the gate's capture, two checkers that built none of it signed (doors 5087 and 5088 at db89321a7, carried under evidence/doors/mb-1-2026-10-12/), and the basis declared here
Claude-Session: https://claude.ai/code/session_01Chhd87BjKWtsAk8BrQpneN
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```
The derived land branch is `land-the-receipt-s-door-opens-one-report-s-status-and-nothin`. No ref of that name was in the clone.

## 4. The window script
- **File:** `free-tree-window-mb1.sh`, 134 lines, sha256/16 `4b5a5fd5ce749af1`, generated from the measured lists. `bash -n` → exit 0.
- **Pinned:** `SHA=e397136c5`.
- **Kept from HARDENER-1's script:**
  - EXPECT, the 39 porcelain lines;
  - SUMS, all 39 digests;
  - the register additions-only check;
  - the refusals `not on main`, HEAD, dirty set, fix_plan touched, `a PR is open`, banner/message missing, `placeholder left`;
  - the anchor assertion (#326's phrase `THE BUILD SESSION'S RESTORE POINT AND THE FOUNDER'S RULINGS`), the `**⟢ 2026-10-` head, the insertion-only assertion and `DRY_RUN=1`;
  - read-back residue expected 40.

**Dry run, verbatim** (`DRY_RUN=1 BANNER=…/banner-mb1.txt LANDMSG=…/land-msg-mb1.txt`, at 07:28:24):
```
REFUSE: a PR is open
window dry-run exit 1
```
That is correct: HARDENER-1's pull request is open. Every refusal before it passed: main, HEAD, the 39-line set, fix_plan and the 39 digests.

**Controls** (stream-edited copies piped to `bash`; none writes; afterwards `fix_plan.md` = HEAD blob `1f38f1f81719707d` and porcelain 39):

| control | output | exit |
|---|---|---|
| PR line removed | `REFUSE: placeholder left` (the drafts' `__HAND_WRITES__`) | 1 |
| PR and placeholder lines removed | `DRY RUN — nothing written. Would insert 53 banner lines + 1 blank (+54 -0) at fix_plan.md line 19, above #326's RESTORE POINT banner; longest line 78 chars` / `first: > **⟢ 2026-10-12 · THE RECEIPT'S DOOR OPENS ONE REPORT'S STATUS AND NOTHING` / `last:  > measured, and not a weakening relative to \`main\`.` / `DRY RUN — every refusal passed; the window was not opened` | 0 |
| `SHA=a2eed0dfb` | `REFUSE: HEAD e397136c5 != a2eed0dfb` | 1 |
| EXPECT short the doors README | `REFUSE: dirty set is not the expected one:` | 1 |
| a wrong contract digest | `REFUSE: tools/stranger_sources.json is not the packaged file (0000000000000000)` | 1 |
| round 1's anchor phrase | `AssertionError: #326's RESTORE POINT banner must sit directly below the anchor` | 1 |

## The overlap with HARDENER-1, and what the re-make must touch
- `comm -12` of HARDENER-1's eleven paths and MB-1's 39 gives `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md`.
- **HARDENER-1's landing commit, measured.** In `hardener1-land/clone2`, on branch `land-the-ri-hardener-names-its-catalogs-and-pins-its-search` at `630024078` (porcelain 0):
  - `git apply --check mb1.diff` **fails on exactly those two**: `patch failed: ARCHITECTURE_MAP.md:986` and `patch failed: exchange/CHECKER_CHANGES.md:723`.
  - With both excluded, the other 28 branch paths apply (exit 0).
- **The re-make must:**
  - regenerate the map (`python3 tools/archmap.py > ARCHITECTURE_MAP.md`), then `--check`;
  - build the register as the new main's file plus MB-1's 203 lines plus the integration block, appended after HARDENER-1's entry 32. Do not use `git apply` here: on any tree whose context matches, it would place them before entry 32;
  - re-pin `SHA`;
  - switch the anchor phrase to HARDENER-1's banner;
  - redo EXPECT and SUMS for the two shared paths;
  - change the message's one base line, plus its staged totals and the "first 725 equal main's" clause (main's register will be 760 lines).
- **Unchanged at the re-make:** HARDENER-1 touches no bound file, so the contract stays valid. MB-1 adds no migration.

## Decisions for you
1. **The ledger.** On the staged package `test_capability_ledger` is `FAILED (failures=1)`, so the gate will be RED unless the landing moves rows J-1, J-1.interrupted and J-1.outsider. That is ruling 125, the hand's act.
   - Maker 5080's drafted file is copied, `cmp`-equal, to `<S>/mb1-land/CAPABILITY_LEDGER.drafted-by-5080.md` (sha256/16 `4c1673778ab28a3f`). It differs from main's ledger on lines 113–114, 222, 230 and 238.
   - With it, the test is `OK`.
   - Its J-1.interrupted evidence cell still names only `DOOR-4818.md`. Door 5087's A6 wants its own report there; the carried path would be `evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md`.
   - Adding the ledger adds a 40th path to EXPECT and SUMS. Matrix row M and 3.1.1 (A1) are drafted only in maker 5080's report text.
2. **The three labelled copies,** instead of verbatim. The alternative is to carry them verbatim, which reds check 5.
3. **The basis.** The drafted Landing-Basis uses ruling 19 as you directed. Ruling 19's text ends "Corrections, cures, and small mechanical fixes." MB-1 is a ruled feature: the branch's own commits declare `founder 2026-09-30 · ruling 144`. Whether ruling 19 covers it is yours to judge.

## Not done, and why
- **No window run beyond the dry run, no gate, no commit, no push:** the brief.
- **No log entry:** explained in §3.
- **The web suite** is the gate's.
- **`test_tenancy_guard` was not run.** It is not in the brief's list, although MB-1 adds SQL. Maker 5080 ran it at round 1 (`Ran 11 tests … OK`), and round 2 moved no product code (door 5087: `app.py` and `web/` unchanged). The gate runs it.
- **The ledger and matrix rows were not applied.** They are your act under ruling 125.

**Revert:** `git -C <S>/mb1-land/clone reset --hard e397136c5 && git -C <S>/mb1-land/clone clean -fd`, or delete `<S>/mb1-land/`. Nothing else changed.
