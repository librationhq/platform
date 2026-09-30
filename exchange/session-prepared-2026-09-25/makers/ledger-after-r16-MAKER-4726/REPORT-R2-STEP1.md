*Saved by the orchestrator from maker 4726 (ledger re-cut, step 1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

## Branch and tip
- **Branch:** `claude/ledger-after-r16-4726-r2`, off `aec4670ba83f7613a85f83a33628e2034ffa5c3e`.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/ledger-after-r16-4726-r2`. Unpushed.
- **Old branch:** `claude/ledger-after-r16-4726` is untouched at `ffafed2c`, as the record.
- **Tip:** `81b8ccaa6902fd47bc3c66b5e44bb35d5f6cb237` (tree `32e402b7697877ba78f4d3a946539715a449f1ac`).
- **Commits, in order:**
  1. `93bec7b226b311246965f338fd1df97ada78d8c5` — ledger: the rows the r16 landings bear on, moved by the ledger's own rules (ruling 125; PR-23 for the two document rows).
  2. `32e7342a0b5696259175e4561b5a5948dfe26fb2` — ledger: rows for capabilities the rulings newly owe (rulings 127–131, 134, 136, 137 and 145).
  3. `81b8ccaa6902fd47bc3c66b5e44bb35d5f6cb237` — ledger: words a founder ruling has overtaken are corrected (rulings 93, 102, 126, 131, 134–141, 143–149; D-061; PR-15), with the header's scope sentence and the activation sheet's three row states.
- **G-J3-e is left out of step 1.** No commit on r2 touches it; it waits for step 2.
- **The new-rows commit sits before the words commit** because the words commit's sentences name the new rows. That way every reference resolves at each commit.
- **Files changed against `origin/main`:**

| File | numstat | lines | sha256 (16) |
|---|---|---|---|
| `exchange/CAPABILITY_LEDGER.md` | +59 −48 | 348 | `719f7ba7c02d0459` |
| `exchange/CAPABILITY_LEDGER_IDS.txt` | +9 −0 | 221 | `072779b77a837586` |
| `exchange/ACTIVATION_SHEET.md` | +5 −3 | 391 | `95a735d733bb0379` |

- **Wall exception, disclosed.** The ids file is outside your two-file wall sentence. My brief allows it "only if a row is added", and A17's rows cannot land without it.
- **Revert** (append-only): `git -C <WT2> revert --no-edit 81b8ccaa 32e7342a 93bec7b2`. Since nothing is pushed, the branch can instead simply be dropped.

## Per finding
- **B2 — done.** Commit 3 reads "Words only, state unchanged (thirteen rows):", split three WAITS-FOUNDER + five RED + five AMBER, each named.
  - Every count in all three messages heads a list of its members, and I checked each against the diff:
    - commit 1: 8 moved + 12 words-only = 20 changed rows;
    - commit 2: 9 rows added; the no-row ledger is 9 + 13 + 2 = 24 = rulings 126–149;
    - commit 3: 9 moved + 13 words-only = 22.
  - I also caught "six rows" citing the activation sheet in my own draft. A mechanical count gives **seven**: G-A3, G-A15-e, G-A16-b, G-I-1g, G-I-3g, G-I-6g, G-I-7g. The old tip `ffafed2c` also had seven, so door 4737's "Six rows here cite the sheet" is off by one by the bytes.
- **A1 — done.** G-J4-b carries door 4641's words ("Could not verify this new module on CI Python 3.12/Ubuntu OpenSSL 3.0.x, native Linux") and says it "is not run on CI's platform by a recorded door".
- **A4 — done, in commit 3.**
  - The sheet is **hand-kept**. It says the hand fills its placeholders when a unit lands "and regenerates this sheet"; `git grep` finds no tool that writes it (only the ledger and a docket name it); its one commit is records part 14.
  - Its own correction form is an italic note under the header, as its first change shows. I followed that form:
    - three lines now read RED and say why: §1 G-I-3g and §3 G-I-6g (both "today WAITS-FOUNDER"), and §7 G-I-1g ("WAITS-FOUNDER");
    - one italic note says exactly what changed;
    - §4's G-I-7g and G-A6-c remain WAITS-FOUNDER, which is still true.
  - The door's line numbers 40/145/300 are right. Line 300 says "WAITS-FOUNDER", not "today WAITS-FOUNDER".
- **A6 — done; the state is unchanged.**
  - AC-9 and G-A9-a each gain a dated sentence naming the read (L2 `a53fc6a8`, L6 `76453f0d`) and door 4651's five exclusions verbatim, plus "They do not silently solve bitemporal history or AC9" and "Full AC9 remains owed".
  - **The rule, as the rows state it:** RED stays under the ledger's law that "a state changes only by a landing whose door cites the witness". The one door on this read cites its witness for "the bounded stored-timestamp ledger specification", not for AC-9, so no mechanism is named on either row. Door 4737 judges it.
- **A7 — done.** G-A7-c and G-J4-a cite PR-23 (for G-A7-c it is marked "the maker's reading") and name the two lawful resolutions, each its own unit:
  - a checker change under ruling 64 adding a document form with a witness, which earns AMBER at most (for G-A7-c it moves nothing of AC-7);
  - superseding the row onto executable work: G-J4-a's first option; G-A7-b and G-A7-d for G-A7-c.
  - PR-23 is on main. Door 4737's report is not, so it is not cited.
- **A8 — done.** Each subject and Landing-Basis names the rulings its body rests on. Commit 3's body also lists the rulings its words cite only as context: 19 of 09-03, 72, 75, 85, 97, 108, 111, SR-5, SR-11, and the 13th council's ④.
- **A9 — done for three of the four rows.** R-S7b.store, R-S1.sms-help and G-A14-e keep their old words as a byte prefix and append.
  - Measured by script at commits 1 and 3: every changed row's old capability is a byte prefix (`[]` failures both times).
  - The fourth row, G-J3-e, is step 2.
- **A10 — done.** Every sentence drawn from a ruling's reading says "the hand's reading" (or "143's reading" and the like); quotations are marked "as offered". G-A13-a now quotes 144's "every view logged" and marks `access.member_view` as the reading. The header marks ruling 108 and SR-11 as the hand's reading of 146.
- **A12 — done.** `grep -ci program` over the r2 diff and messages: 0 and 0.
- **A13 — done.** A script over the tip found 0 "Dated 2026-09-30" not preceded by a sentence end, including G-A7-a and J-1.distress, which each have two.
- **A14 — done.** The header reads "2026-09-30 18:28 IST, read from the machine's clock with `date`"; `date` printed 18:28:12 IST just before.
- **A16 — done.** G-J4-c quotes infra/BEAT_WATCH.md: "task/scheduler setup", "a supervisor/check-in deadline" and "CI interpreter/platform evidence" (line 187).
- **A2 — done** (lines below).
- **A17 — done.** Nine rows are added in commit 2. No change to the test is needed (see the rule quoted below).
- **A5 — not done, as instructed.** The test's `WAITS_FOUNDER` still pins the nine rows moved out (G-A13-a, G-A14-b, G-A15-e, G-A16-b, G-I-1g, G-I-3g, G-I-6g, G-FM-1, G-FM-2). Shrinking it from 13 to 4 (G-A6-c, G-A7-d, G-I-7g, G-J1-b) is a change to the bound test under rulings 64 and 123, owed as its own instrument unit. Commit 3's message says so.
- **A3 — no ledger change.** The test accepts GREEN on R-S1.sms-help and G-J4-b today, and on G-J3-e once it moves (ceiling (a)). Only a door reading E\* membership and the could-not-verify hedges stops that promotion.
- **A15 — my earlier report overstated.** I wrote that admitting two HELP tests "would let R-S1.sms-help be GREEN… no platform could-not-verify stands". The law is that a door's could-not-verify keeps a row AMBER until it is disposed of. Door 4638's "restricted-writer role swap" and R-S1.overflow-delete need a disposition before any GREEN, and R-S1.sms-help's row now names both as ceilings.
- **B1, A11 — step 2.** Nothing is done yet.

**Every quotation is verified verbatim by a script.** `r2/quoteverify.py` extracts each double-quoted span of 8 characters or more from the edits and messages and requires it as exact bytes in a tracked file (walls excluded), listing primary sources first. Result: 0 unverified, each in its intended source.
- The sheet quotations were re-checked against `HEAD`'s sheet: "today WAITS-FOUNDER" ×2, the G-I-1g line ×1.
- One span ("A landing that adds a row appends its id at the end") crosses a comment line-break in the test, so I paraphrased it rather than quote it.

## Counts block at each commit
The ledger test's own `counts_block`; a SUPERSEDED→id state is counted as SUPERSEDED. SCOPE-PHASE-2 12, SCOPE-PHASE-4 2, SCOPE-PHASE-5 3 and SUPERSEDED 1 never change.

| Commit | rows | loop | ac | journey | integration | refusal | scope | GREEN | AMBER | RED | WAITS-FOUNDER |
|---|---|---|---|---|---|---|---|---|---|---|---|
| base `aec4670b` | 212 | 16 | 72 | 25 | 19 | 63 | 17 | 59 | 59 | 64 | 12 |
| 1 `93bec7b2` | 212 | 16 | 72 | 25 | 19 | 63 | 17 | 59 | 67 | 56 | 12 |
| 2 `32e7342a` | 221 | 19 | 76 | 26 | 19 | 64 | 17 | 59 | 67 | 65 | 12 |
| 3 `81b8ccaa` | 221 | 19 | 76 | 26 | 19 | 64 | 17 | 59 | 67 | 74 | 3 |

**Runs at each commit** (verbatim):

| Commit | `test_capability_ledger` | Control (refused, then restored byte-identical and green) | `check_landing --base origin/main --head HEAD` |
|---|---|---|---|
| 1 | `Ran 3 tests in 0.601s` / `OK` | `R-S1.sms-help: witness \`test_HELP_files_a_card_NO_SUCH_TEST\` is not defined in class SmsHelp of \`tests/test_sms_help.py\`` / `Ran 3 tests in 0.634s` / `FAILED (failures=1)`; restored to `1ec56db932d17d52` | exit 0, `check_landing: ✓ all five checks clean` (1 commit, person-data clean over 22 lines) |
| 2 | `Ran 3 tests in 0.664s` / `OK` | `G-A4-sms-reserved: AMBER with no mechanism and no \`unsettled:\` reason — an unbuilt row is RED (RED over AMBER)` and `R-S1.phone-matched: not a line of the id file — append the new row's id` / `Ran 3 tests in 0.718s` / `FAILED (failures=1)`; both files restored | exit 0, `check_landing: ✓ all five checks clean` (2 commits, 45 lines) |
| 3 | `Ran 3 tests in 0.673s` / `OK` | `G-A4-b: witness \`test_C_W2_NO_SUCH_LADDER\` is not defined…` and `G-A16-b: AMBER with no mechanism and no \`unsettled:\` reason — an unbuilt row is RED (RED over AMBER)` / `Ran 3 tests in 0.694s` / `FAILED (failures=1)`; restored to `719f7ba7c02d0459` | exit 0, `check_landing: ✓ all five checks clean` (3 commits, 3 paths, 73 lines) |

**Trailers.** Each commit ends with one contiguous paragraph: `Landing-Basis: …`, then exactly one `Claude-Session: https://claude.ai/code/session_013AbZj4T1ENzVnQQK4eUre6`, then the Fable and Opus `Co-Authored-By` lines.

**Slip, disclosed (the errors ledger's E-2 class).** My first commit-1 chain committed even though the quotation check had failed: the chain did not gate the commit on the check's exit status.
- The failure was my own line wrap inside the ruling-125 quotation in the message; the source sentence was intact.
- That commit (`f9bc931f`, same tree `f4830947`) was local and unpushed. I re-wrapped the message, re-verified (exit 0), and amended it to `93bec7b2`.
- Every later commit was gated: the check runs first, with `|| exit 1`.

**Second slip.** One helper ran without `-B` and wrote 17 ignored `__pycache__` directories into WT2. I removed them; `git status --short --ignored` now prints 0 lines in both worktrees.

## The A17 table (rulings 126–156)
State is by the ledger's rules on `main`'s bytes: every new row is RED, with mechanism `—` (not built).

| Ruling | Capability owed, in one line | Row | State |
|---|---|---|---|
| 126 | A texted emergency ends by a named human's recorded attempt, then the confirmation | G-A4-a (existing) | RED |
| 127 | A bare reserved word, or 911/SOS as its own word, places the hold and pages. Today it gets the redirect reply and a filed report, no hold (`intake.py:113` holds only on a tripwire hit; the lists lack the words) | **G-A4-sms-reserved** (added, ac) | RED |
| 128 | One page per campus per beat naming how many emergencies wait | **G-A4-page-count** (added, ac) | RED |
| 129 | A page per transfer of responsibility (the landed contract still reads one page per subject) | **G-A4-page-transfer** (added, ac) | RED |
| 130 | A send refused again and again is dead-lettered, shown, and paged; sending again needs fresh approval | **G-A10-refused-ended** (added, ac) | RED |
| 131 | A person whose only record is unknown is reached by a human under a new reason word (only AMBER J-3.delivery named it) | **G-J3-unknown-reach** (added, journey) | RED |
| 132 | Belief time on the database's clock | G-A9-a | RED |
| 133 | btree_gist for the 23P01 leg | G-A9-c (the runbook line is his, sheet §5) | RED |
| 134 | A reporter's No reopens the work; a second No escalates | **G-LS-no-reopens** (added, loop) | RED |
| 135 | The word `verification.negative` | carried by G-LS-no-reopens | — |
| 136 | Earned standing authority for asks | **G-LS-ask-standing** (added, loop) | RED |
| 137 | The web reporter is asked at their own status door | **G-LS-ask-web-door** (added, loop) | RED |
| 138 | Four adapters to their seams | G-I-1g, G-I-3g, G-I-6g → RED in commit 3; G-I-7g | WAITS-FOUNDER (G-I-7g) |
| 139 | DigiCert/Sectigo and the ceiling | G-I-6g | RED |
| 140 | Fictional shield seats | G-A16-b | RED |
| 141 | The auditor and native-speaker searches | G-A7-d (WAITS-FOUNDER), G-A14-b (RED) | — |
| 142 | Process only | none | — |
| 143 | Paid fires in tranches | G-A6-c, G-I-7g | WAITS-FOUNDER |
| 144 | Receipt door and one-time-code door | G-A13-a | RED |
| 145 | `phone_matched` is provenance only and opens no door | **R-S1.phone-matched** (added, refusal) | RED |
| 146 | Scope (header) | none | — |
| 147 | Operator screens | G-A7-a | RED |
| 148 | Exit ceremony on a simulated key | G-A15-e | RED |
| 149 | AC-3's twelve | G-A3 | RED |
| 150 | Canon texts for a No, ratified; G-LS-1's words go stale (A11) | none | step 2 |
| 151 | Authority to enact word cells | none | — |
| 152 | The walked-reach row moves | G-J3-e | step 2 |
| 153 | Process only | none | — |
| 154 | An ended confession pages the on-call human saying a new correction is needed, 131's task opens for the harmed person, and no surface reads it "signed, not yet sent" | would be **G-A15-confession-ended** (ac) | RED; waits for step 2 |
| 155 | Process only | none | — |
| 156 | Floor enumerations drafted and ratified (may reword G-A3) | none | step 2 |

**Judgment calls, disclosed for the door:**
- For ruling 144 I added **no** separate row, because RED G-A13-a carries both doors. Door 4737's A17 listed 144.
- Ruling 147's member-pages design round I treat as a design step, not a capability.

**Adding a row needs no change to the test.** Rule 22, quoted from the test:
> every row's id is a line of `exchange/CAPABILITY_LEDGER_IDS.txt`, every line there has a row, no line repeats, and the file's first `IDS_PINNED[0]` lines hash to `IDS_PINNED[1]`

The test's own comment says a landing that adds a row appends its id at the end and removes no line. Beyond that, the row must satisfy the same rules as any row:
- the `ID` regex;
- `ID_CLASS` (the id's prefix names its class);
- `RED` with mechanism `—`;
- an `ac` row's floor `UNMEASURED`;
- the regenerated counts block (rule 8).

One ceiling applies to the new rows: the test's ceiling (b). A row appended after the pinned 212 ids can be deleted together with its id line and still pass. Only a door reading the diff catches that, unless `IDS_PINNED` advances, which would be a test change.

## The eighteen digest lines, corrected
1. **R-S1.sms-help (RED→AMBER):** a texted HELP now files a card a human sees in the console queue. It stays amber:
   - its test is not yet admitted as end-to-end;
   - a door could not check the switch to the restricted database role;
   - under that role a HELP queued in a flood would be lost with every queued report (R-S1.overflow-delete, red).
2. **G-J4-b (RED→AMBER):** the API and the worker now run as real processes in one test that ends in the published verifier's green, on a fictional report with the mind and the wires unconfigured. Amber: the test is not yet admitted as end-to-end, and no door has recorded a run of it on CI's Linux.
3. **R-S7b.store (RED→AMBER):** the database itself now refuses to close a card while an audience is still owed or a notice is still live. Amber: witnessed at the store only, and it is not the whole of I6.
4. **G-A14-e (RED→AMBER):** the tripwire now catches an exact danger word even with letters in front of it, as your ruling 14 said, and a word that only starts with one still does not. Amber until the floor is measured; the old prefix-miss figures were not re-measured.
5. **G-A14-f (RED→AMBER):** the report page now checks, when it opens, whether the model is down, and keeps the 911 line prominent. Amber: the floor is unmeasured, the check is witnessed only by the web tests in a simulated browser, and it is read once on opening, with no polling.
6. **G-A4-c (RED→AMBER):** the standing authority for an emergency handoff now exists as its own class, ratified and revoked by named people, on a fictional campus only. Amber: no real campus can hold one, there is no live activation, and the floor is unmeasured.
7. **G-A4-b (RED→AMBER):** a finite contact ladder (one attempt per contact, on a provisional cadence) and a cap on how many handoffs start at once now exist, with fake contacts on a fictional campus only. Amber: no real safety desk is reached, per-contact retries and the rest of SEC-5 are not built, and the floor is unmeasured.
8. **G-J4-c (RED→AMBER):** a watcher now notices a stopped worker beat, but it tells only a fictional local receiver, pages nobody, and nothing in the tree runs or supervises it.
9. **G-J3-e (RED→AMBER, your ruling 152; lands in step 2):** once a named human resolves a last-inch task, the next beats open no new task for that person on that notice and no new page follows from it. Two limits:
   - an open task an earlier fault left beside a resolved one is not closed, and may still page;
   - it stays amber until its test is admitted and a door records a run of it on CI's platform.
10. **G-A13-a (WAITS-FOUNDER→RED):** the member's two doors (a receipt for one report's status; a one-time code for the whole record) are now the hand's to build, by your rulings 144 and 145; red until built. These stay yours: the words a member reads at either door, the `phone_matched` cell in canon, and the real wire that carries the code.
11. **G-A14-b (WAITS-FOUNDER→RED):** writing the missing tripwire language lanes and their runner is the hand's (D-061); the native-speaker review stays yours to contract (ruling 141); red until built.
12. **G-A15-e (WAITS-FOUNDER→RED):** the campus-exit ceremony is the hand's to build end to end on a local key named a simulator (ruling 148); the real ceremony and any real key act stay yours, with counsel; red until built.
13. **G-A16-b (WAITS-FOUNDER→RED):** fictional shield-officer and backup seats are the hand's to seed on the fictional campus, and the build is to refuse them anywhere else (ruling 140); real seats stay yours alone; red until built.
14. **G-I-1g (WAITS-FOUNDER→RED):** the Twilio adapter is the hand's to build against a local fake (ruling 138); the account, the toll-free verification and the activation stay yours; red until built.
15. **G-I-3g (WAITS-FOUNDER→RED):** the SES adapter is the hand's to build against a local fake (ruling 138); your verified domain and its activation stay yours; red until built.
16. **G-I-6g (WAITS-FOUNDER→RED):** the production timestamp signer (DigiCert first, Sectigo second, under a provisional daily ceiling) is the hand's to build against a local fake (rulings 138, 139). The activation and the weekly ratification of the ceiling stay yours; red until built.
17. **G-FM-1 (WAITS-FOUNDER→RED):** the AC-5 load campaign runs on the box the hand named (PR-15, under your ruling 102), reversible by you, so it no longer waits on you; red until built.
18. **G-FM-2 (WAITS-FOUNDER→RED):** the AC-12 throughput and contention run is the same: the hand's box (PR-15), reversible by you; red until built.

## Step 2 (not started)
Once rulings 150–156 are on `main`, and on your next message:
- Rebase r2 onto that `main`.
- Add G-J3-e's move as its own commit:
  - the old words kept as a byte prefix, with a dated sentence;
  - ruling 152 cited from the rulings file on `main`, with its landing sha;
  - `exchange/RULINGS_2026-09-30.md` added to its evidence;
  - its trailer restated.
- Re-read G-LS-1 against ruling 150 (A11).
- Add G-A15-confession-ended for ruling 154.

## What I could not verify
- That rulings 150–156 will land on `main` byte-identical to `822cd0bb`.
- Any CI run. I also ran none of the witness modules; they are database-backed, and their green on `main` rests on the landings' records.
- Whether G-1 and D10 have landed (G-A2-a says so).
- Whether the door and the hand read 144 as carried by G-A13-a, and the member design round as not a capability. Both are my readings, disclosed above.
- My own effort setting.
