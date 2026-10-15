*Saved verbatim by the orchestrating hand from door 5155's SubagentHandback message (the door on the hand's closing claim on MB-1, the chapter's milestone: SAFE, BLOCKING none, seven advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback2.py at 00:30 IST, 2026-10-16. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR-CHAPTER-CLOSE-5155: the door on the hand's closing claim on MB-1

I built none of MB-1, its package, its landing or the chapter-close record. I worked report-only. I wrote only under `<S>/5155/` and deleted it at close (`test -e` exit 1). I opened no walled path, and every grep in H excluded the walls. I ran no fetch or pull in H. My `gh` calls were reads only. I spawned nothing.

## STATE
- **Clock** (`date`, IST): opened Thu Oct 15 23:59:53 2026; closed Fri Oct 16 00:26:08 2026.
- **The tip I cloned.** A fresh `git clone https://github.com/librationhq/platform.git` into `<S>/5155/platform` gave HEAD `fafca3cf05ba1b347f7acb46300c9fe9c4bc96e5`. `git ls-remote origin refs/heads/main` at close gave the same sha, and no `land-the-receipt…` branch remains on the remote.
- **H** (the hand's worktree, read only):
  - mid-run: `64b28407d`, porcelain 0;
  - at close: `eb62f06c5`, porcelain 2, neither of them mine (`DOOR-HANDOFF-TEST-5156.md` and `appeals/M-APPEALS-4976-round18-report.md`, both `??`).
  - §1 of `CHAPTER-CLOSE-2026-10-16.md` is unchanged since `b80a61d6f`. The only hunk since then is the appended §8–§9 (`@@ -121,0 +122,10 @@`).
- **What I wrote, all deleted at close:**
  - the clone under `<S>/5155/`;
  - in that clone only, `git fetch origin refs/pull/336/head:refs/remotes/pr336`.
- **Not mine to delete:** the harness wrote my two background poll logs (`btizhmzqv`, `b5qtez8tz`) to the session's `tasks/` directory, outside `<S>`. I left them there.

## 1. On main by the whole ceremony: HOLDS
- **`git log --oneline -4` in the fresh clone:**
  ```
  fafca3cf records: the rulings of 2026-10-14 join main — RULINGS-2 (rule 36; rulings 13 and 275) (#337)
  f3ed1644 land: the receipt's door opens one report's status and nothing else — MB-1 (rulings 64 89 123 144 235) (#336)
  35ce008d land: every staged event is kept by the schema, for every writer — STAGING-1 (rulings 262 265 276; 64 89 123 235) (#334)
  4de20a16 land: an ambiguous send reconciles or resends once, …— AC-10 (…) (#332)
  ```
  - `f3ed1644b830d4fc…` has parent `35ce008d87b5…` and commit date `2026-10-15 19:49:55 +0530`.
- **`gh pr view 336`:** `{"baseRefName":"main","baseRefOid":"35ce008d87b58d68e6a5d44430c3bb081102fbbe","headRefOid":"3ac619b577358f5426d193f6951fcae86b6b9982","mergeCommit":{"oid":"f3ed1644b830d4fc57cd872946eb9ac00f6a380a"},"mergedAt":"2026-10-15T14:19:55Z","number":336,"state":"MERGED",…}`.
  - 14:19:55Z is 19:49:55 IST.
  - The PR head `3ac619b57` has parent `35ce008d8` and tree `d408c8d39964e91d412e7e7c6382fd4a9fc15474`. That is the same tree as `f3ed1644b`, so main holds exactly the bytes the gate and CI judged.
- **`git diff --name-status --no-renames 35ce008d8 f3ed1644b`: 46 paths, 34 A and 12 M.**
  - Under `evidence/doors/`: 15, all A. 9 are in `mb-1-2026-10-12/` and 6 in `mb1-receipt-door-2026-10-01/`.
  - Under `evidence/makers/`: 17, all A. 4 are in `mb-1-2026-10-12/` and 13 in `mb1-receipt-door-2026-10-01/`.
  - The other 14 paths: 2 A (`packages/spine/api/receipt_door.py` +306, `packages/spine/tests/test_member_door.py` +658) and 12 M:
    - `ARCHITECTURE_MAP.md`
    - `exchange/CAPABILITY_LEDGER.md` (+5 −5)
    - `exchange/CHECKER_CHANGES.md` (+203)
    - `fix_plan.md` (+86)
    - `packages/spine/api/app.py`
    - `test_deflection_channel.py`
    - `test_disposition_preflight.py`
    - `test_journey_1_member_reports.py`
    - `session/HANDOFF_LOG.md` (+6)
    - `tools/stranger_sources.json`
    - `web/src/ReportPage.tsx`
    - `web/src/a11y.test.tsx`
  - (The record's per-directory labels are wrong; see A2.)
- **The ceremony in H's `STATE-2026-10-11.md`, 17:30–19:52 on 2026-10-15:**
  - :1952 (17:36): #335 refused by records door 5136 and closed; MB-1 re-cut for a fresh banner door.
  - :1953, :1956, :1957, :1960 and :1965: maker 5092's rounds 11–13.
  - :1964 (18:37): door 5144 round 1 REFUSED.
  - :1966 (18:53): door 5144 round 2 SAFE, then the window's dry run ("exit 0 … 44 staged") and real run ("READY: 44 staged, 34 A + 10 M … residue 46") on `<S>/mb1-land/round9/clone5` at `35ce008d8`, and the gate started.
  - :1967 (19:20): "MB-1's gate is GREEN and PR #336 is open".
  - :1968 (19:20): records door 5145 dispatched.
  - :1970 (19:42): "Records door 5145 signed #336 SAFE, BLOCKING none".
  - :1971 (19:51): "MB-1 IS ON MAIN … `gh pr merge 336 --squash --delete-branch`".

## 2. Gate and CI: HOLDS
- **CI.** `gh api repos/librationhq/platform/commits/3ac619b57/check-runs --paginate --jq …` (I added `completed_at`) returned **11 runs: 10 success and 1 failure.**
  ```
  AI code review (advisory) | completed | success | 2026-10-15T14:19:08Z
  success-condition (the oracle) | completed | success | 2026-10-15T14:18:51Z
  shard 1 of 6 | completed | success | 2026-10-15T14:18:44Z
  shard 2 of 6 | completed | success | 2026-10-15T14:12:58Z
  shard 6 of 6 | completed | success | 2026-10-15T14:06:59Z
  shard 4 of 6 | completed | success | 2026-10-15T14:04:00Z
  shard 5 of 6 | completed | success | 2026-10-15T14:01:22Z
  shard 3 of 6 | completed | success | 2026-10-15T14:04:17Z
  console witnesses (vitest) | completed | success | 2026-10-15T13:51:38Z
  the deterministic checker | completed | success | 2026-10-15T13:50:10Z
  the door (libration-door) | completed | failure | 2026-10-15T13:50:23Z
  ```
  - Every run completed before the merge. The latest, at 14:19:08Z, came 47 s before the merge at 14:19:55Z. The oracle was green from 14:18:51Z (19:48:51 IST).
  - That answers records door 5145's own A1 ("The merge conditions are not met at my close").
- **The CI door's review on #336.** It is the only review: `libration-door[bot]`, COMMENTED, 2026-10-15T13:50:20Z, commit `3ac619b577358f…`. I omit its id because it is a ten-digit number, the GUARD-IDS-1 class. Its body, verbatim to its own truncation:
  > **libration-door — records door, exit 2 → COMMENT** / # Records door — 35ce008..3ac619b / ## THE DOOR COULD NOT JUDGE / exit 2 — this is not a verdict and the workflow posts it as a COMMENT, never an APPROVE or a REQUEST_CHANGES. / **Reason:** the harness exited 1: {"duration_api_ms":0,"stop_reason":"stop_sequence","session_id":"7775df95-597e-494f-afc0-2ab83bda6c24","total_cost_usd":0,"usage":{"output_tokens_details":{"thinking_tokens":0},"input_tokens":0,…"output_tokens":0,"server_tool_use":{"web_sear
  - **Judged: could-not-judge.** It says so itself, it used zero tokens, and it is a COMMENT, not an approval or a refusal.
  - Ruling 28 on main (`exchange/STANDING_AUTHORITY.md:68-73`): "A checker that **cannot** judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed."
- **The gate.** `<S>/mb1-land/round9/` holds two captures:
  - `land-capture-mb1-r10.txt` (703 lines; the #335 gate);
  - `land-capture-mb1-r13.txt` (705 lines; this landing). In it:
    - :2 `branch main  tip 35ce008d8`;
    - :53 and :647 `BINDING HOLDS`;
    - `-- 4 · verifying · index tree d408c8d39964e91d412e7e7c6382fd4a9fc15474`, equal to `3ac619b57^{tree}` and `f3ed1644b^{tree}`;
    - :646 `== RESULT: GREEN ✅ ==`;
    - :649 `[land-the-receipt-s-door-opens-one-report-s-status-and-nothin 3ac619b57] land: …`;
    - :693 `pr      https://github.com/librationhq/platform/pull/336`.
  - The oracle block above :646 passes `canon-pins`, `spine-statespec`, `db-apply` and five gate-checks, with two WAIVED (as on every landing).

## 3. The two checkers: HOLDS
- **Door 5144, round 2.** `git show f3ed1644b:evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r2-5144.md | tail -1` gives `SAFE`.
  - Heading: "# DOOR 5144, round 2: the fresh banner door on MB-1's package as maker 5092's round 13 left it (§4.8b)".
  - Its own words: "I built none of MB-1, its package or its cure."
  - BLOCKING **None.**
- **Records door 5145** (H, `exchange/session-2026-10-11-claude/DOOR-MB1-records-5145.md`, 199 lines). Its last line (:199) is `SAFE`.
  - Heading: "# DOOR 5145: records door on PR #336 (MB-1, head 3ac619b57, base main 35ce008d8)".
  - Its own words: "I built none of this."
  - BLOCKING **None.** Its ten items are all on #336.
- **The commit's own pair also signed.** Its basis names doors 5087 and 5088 at `db89321a7`. Both round-2 reports are carried and end `SAFE` (`DOOR-MB1-a-r2-5087.md:147`, `DOOR-MB1-b-r2-5088.md:142`). 5088 says "I built none of this"; 5087 says "I built nothing". See A3.

## 4. The basis and rule 38: HOLDS
- **The basis.** `git show -s --format=%B f3ed1644b` carries:
  > `Landing-Basis: founder 2026-09-30 · ruling 144 (exchange/RULINGS_2026-09-30.md:154 — in Phase 1 a receipt opens one report's status) · landed under his general delegation of 2026-10-13, rulings 265 and 276 (exchange/RULINGS_2026-10-13.md:21 and :51, on main at sha256 475970897b525c61…) · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture and in CI, two checkers that built none of it signed (doors 5087 and 5088 at db89321a7, carried under evidence/doors/mb-1-2026-10-12/), and the basis declared here`
- **The trailers.** The message ends: the `Landing-Basis:` line, then `Claude-Session: <the session URL>`, then a blank line, then `Co-authored-by: Claude Fable 5.1 <the trailer address>`.
  - `git interpret-trailers --parse` on `f3ed1644b` returns only `Co-authored-by`.
  - On the PR head `3ac619b57` it returns all three, contiguous: `Landing-Basis`, `Claude-Session`, `Co-Authored-By`.
  - `35ce008d8`, `4de20a160` and `fafca3cf0` parse the same way as `f3ed1644b`. GitHub's squash puts the co-author in its own paragraph, as the hand disclosed (A4).
- **Rule 38.** I extracted every `evidence/…` token in the message (17 unique) and ran `git cat-file -t f3ed1644b:<p>` on each. All 17 resolve: 13 blobs and 4 trees (`evidence`, `evidence/doors/mb-1-2026-10-12`, `evidence/doors/mb1-receipt-door-2026-10-01`, `evidence/makers/mb1-receipt-door-2026-10-01`). None is missing.
- **`git ls-tree -r --name-only f3ed1644b -- evidence/doors/mb-1-2026-10-12 evidence/makers/mb-1-2026-10-12`** gives 13 files:
  - doors: `DOOR-MB1-a-5087.redacted.md`, `DOOR-MB1-a-r2-5087.md`, `DOOR-MB1-b-5088.redacted.md`, `DOOR-MB1-b-r2-5088.md`, `DOOR-MB1-banner-5144.md`, `DOOR-MB1-banner-r2-5144.md`, `DOOR-MB1-banner-r4-5126.md`, `DOOR-MB1-banner-r5-5126.md`, `README.md`;
  - makers: `INV-MB1-STATUS-5073.redacted.md`, `M-MB1-RECUT-5080-report.redacted.md`, `M-MB1-RECUT-5080-round2-report.redacted.md`, `README.md`.
- **The reports the message names as not carried** (5113, 5126 rounds 1–3, 5136, maker 5092's rounds) are named as such. The message says "these texts rest on none of them".
- **The cited ruling lines**, read at `f3ed1644b`. `fafca3cf0` does not change these files.
  - `RULINGS_2026-09-30.md:154`: "## 144 · IN PHASE 1 A RECEIPT OPENS ONE REPORT'S STATUS; A ONE-TIME CODE OPENS THE MEMBER'S RECORD AND STANDING — RULED 2026-09-30 (Q23) …". Its :156 carries "The receipt given at report time opens that one report's status and nothing else."
  - `RULINGS_2026-10-13.md:21`: "**265 — Item 42, and the delegation it settles.** …".
  - `RULINGS_2026-10-13.md:51`: "**276 — Ruling 265's reach.** … **Selected: (2) "A general delegation".** … MB-1's basis may cite 265 once this file is on main".
    - The file is on main since #329 (`89416c7b`), before the base.
    - `shasum -a 256` gives `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`, matching the basis.
  - `RULINGS_2026-09-12.md:262`: "## 13. THE AUTHORITY THAT REPLACES IT — RULED: A DECLARED BASIS PLUS A CHECKER".

## 5. The ledger move under ruling 125: HOLDS
- **`git diff -U0 35ce008d8 f3ed1644b -- exchange/CAPABILITY_LEDGER.md`:** the counts go `state AMBER: 60 → 61` and `state RED: 63 → 62`, and three rows change.
  - **J-1** (:222): **AMBER → AMBER.**
    - Text rewritten. The mechanism cell gains `route:GET /r/{receipt}`, and the witness cell gains `tests/test_member_door.py::MemberDoor::test_a_MEMBER_holds_her_RECEIPT_from_REPORT_to_CLOSE`. That test exists at `test_member_door.py:233`.
    - The evidence cell is unchanged (the journeys map, DOOR-4522, DOOR-4550, DOOR-4579).
  - **J-1.interrupted** (:230): **RED → AMBER.**
    - The mechanism goes from `—` to `route:GET /r/{receipt}`. The witness goes from empty to `tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG`.
    - The evidence goes from empty to `evidence/doors/mb1-receipt-door-2026-10-01/DOOR-4818.md; evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md`. Both are carried at `f3ed1644b` (A in the diff). DOOR-4818 ends REFUSED; see A5.
  - **J-1.outsider** (:238): **AMBER → AMBER.**
    - Text rewritten. The mechanism `route:GET /api/reports/{report_id}` becomes `route:GET /r/{receipt}`.
    - The evidence cell is unchanged (`RULINGS_2026-09-25.md`, DOOR-4611).
- **The unit's doors ran its witnesses.** `grep -c -E 'test_member_door|test_journey_1_member_reports|Ran [0-9]* tests'` on the four carried reports gives:
  - `DOOR-MB1-a-5087.redacted.md` **20**
  - `DOOR-MB1-a-r2-5087.md` **14**
  - `DOOR-MB1-b-5088.redacted.md` **17**
  - `DOOR-MB1-b-r2-5088.md` **14**

  These equal the record's 20, 14, 17 and 14. The counts are mentions, so I read the run lines themselves:
  - 5087 r1 :165–166 "`Ran 6 tests in 22.373s` · `OK`" and "`Ran 1 test in 25.182s` · `OK`";
  - 5087 r2 :105–106 "6 … 20.744s · OK" and "1 … 20.271s · OK";
  - 5088 r1 :125–126 "6 … 23.671s / OK" and "1 … 25.492s / OK";
  - 5088 r2 :96–97 "6 … 20.393s / OK" and "1 … 23.789s / OK".
- **Ruling 125, `RULINGS_2026-09-30.md:27-30` at `f3ed1644b`:** "The hand moves a ledger row only when its capability has landed on main with its witnesses; the ledger's own test refuses a false row; every move is a digest line."
  - The rows move in the same commit that lands the capability and its witnesses.
  - The landing's `fix_plan.md` banner on main states the move ("J-1.interrupted goes from RED to AMBER, … counts go AMBER 60 → 61 and RED 63 → 62"). On the digest line, see A6.

## 6. The stranger's demonstration: I was the stranger, and it HOLDS
- **The wait.** I polled every 60 s from 00:06:34 for no `python3 -P -m unittest` and no `run_evals.py` process.
  - Door 5154's RUN-1 container runs (`docker run … python3 -P -m unittest packages.spine.tests.test_third_party_verifier …`) kept appearing back to back.
  - The first gap with `running=0` was at 00:24:33, within the 20 minutes, so I did not have to run anyway.
- **Before module 1.** The 1-minute load, in its own command at 00:19:23, read `{ 6.52 6.45 6.00 }`. The poll line at start read `{ 9.23 8.03 6.79 }`, which is **above the record's "under 8"**; I disclose it.
  - Live `land-capture-*.txt` grown in the last 3 min: 0. My exclusions were `*/evidence/captures/*`, `*/clone*/*`, `*/stand*/*` and my own clone; see A7.
- **Before module 2.** The load, in its own command, read `{ 8.77 8.02 6.81 }` (also over 8; disclosed). Live captures 0, processes 0, at 00:25:08.
- **The runs.** I ran in the clone at `fafca3cf0` with Python 3.14.3, Docker 29.8.2 running. I set the working directory with `env -C <clone>` and gave `PYTHONPATH` as the clone's absolute path, which is what `"$PWD"` expands to inside it, rather than putting a `cd` in a chain. Otherwise the commands were exactly as briefed, with `SPINE_TEST_WORKER=9002`:
  - `… python3 -P -m unittest packages.spine.tests.test_member_door` (00:24:33–00:24:53): `Ran 6 tests in 18.320s` / `OK`, exit 0.
  - `… python3 -P -m unittest packages.spine.tests.test_journey_1_member_reports` (00:25:14–00:25:36): `Ran 1 test in 20.716s` / `OK`, exit 0.
  - Each run printed one `StarletteDeprecationWarning` line from the installed fastapi.
- **After.** `git status --porcelain --untracked-files=all --ignored | wc -l` gave 0. `docker ps -a` names containing 9002: 0.
- **What the capability does and does not do**, in my words from `receipt_door.py`'s docstring (:1–58 at main):
  - When someone files a report through the web on a fictional campus, `POST /api/reports` gives her a receipt. It is a 43-character link token made of her report's id and an HMAC over the campus and that report.
  - `GET /r/{receipt}` checks the MAC without touching the database, looks up that one report's state, and renders it in fixed words: his seated sentences where their slots fill, otherwise the hand's drafts marked "DRAFT — not seated". Every page says "DRAFT, not locked". Nothing it does writes.
  - A link that does not verify, a report that does not exist and a campus that is not fictional all get one refusal page, byte for byte. A database that cannot answer gets one outage page.
  - The page never shows another report, a reporter, a contact, an operator's name, her words, the report or card id, an audience, or anything a human typed. Its only filled slots are a place label and a role-typed node's label, both passed through the person-data register. That register checks addresses and phone numbers, not names, so a node labelled with a person's name would print that name.
  - It is not a member session or record (MB-2). A texter gets no link (MB-1s). A receipt never expires. Receipts are keyed by the operator-session secret, so rotating it voids every receipt, and leaving it unset makes receipts fail across restarts and workers. A dedicated receipt key is owed before any real campus.
  - The assert the brief points to is **not at lines 670–672 on main**. The file has 658 lines there. The twenty-word assert is at `test_member_door.py:652-654`: `self.assertEqual([s for w in said for s in _sentences(w) if len(s.split()) > 20], [], "a sentence the door can print is over 20 words")`. It holds every sentence the door can print to twenty words or fewer (AC-7's floor). That is the words' length, not the "one report and nothing else" scope, which M1 and M2 witness (see A1).

## BLOCKING

**None.**

## Advisory

- **A1. A false line citation, and a mis-described assert, in the record's condition 6 (and in this door's brief).**
  - `CHAPTER-CLOSE-2026-10-16.md` §1 item 6 cites "`test_member_door.py`'s twenty-word assert at its lines 670–672" and says it states "a receipt opens that one report's status and nothing else".
  - On main the file is 658 lines (`git show f3ed1644b:… | wc -l` gives 658, and `fafca3cf0` does not change it), and the assert is at :652–654. Lines 670–672 are that assert's position in the appeals line's copy (`01e50ae6c:packages/spine/tests/test_member_door.py:670-672`, which is not on main). This is the very "main versus this worktree" trap the record's §7 warns about.
  - The assert bounds sentence length; the scope sentence is the module's and the test file's docstring, :1–2.
  - Cure: before the record is relied on, cite `test_member_door.py:652-654` at main for the twenty-word floor and :1–2 for the scope sentence. Advisory only because it sits outside the six measurements and the italic claim.
- **A2. §1 item 1's directory split is wrong; its totals are right.**
  - It says "15 under `evidence/doors/mb-1-2026-10-12/` and 17 under `evidence/makers/mb-1-2026-10-12/`".
  - The diff has 15 under `evidence/doors/` (9 in `mb-1-2026-10-12/`, 6 in `mb1-receipt-door-2026-10-01/`) and 17 under `evidence/makers/` (4 + 13).
- **A3. The record and the commit name different checker pairs; both hold.**
  - The commit's Landing-Basis names doors 5087 and 5088 at `db89321a7`. Both round-2 reports are SAFE and carried.
  - The record's §1 item 3 names door 5144's round 2 and records door 5145.
  - Records door 5145's report is not on main. `git ls-tree -r --name-only fafca3cf0 | grep -c -i '5145\|5144'` gives 2, both of them 5144's carried files. A stranger cannot retrieve 5145's signature from a clone (RECORDS-LANE-1's class).
  - Suggest the record name both pairs and say where 5145 lives.
- **A4. On main, `git interpret-trailers --parse` finds no `Landing-Basis` key** in `f3ed1644b`'s message, only `Co-authored-by`. GitHub's squash put the co-author after a blank line.
  - The line is present verbatim, the PR head `3ac619b57` parses all three trailers contiguously, and every neighbouring squash landing reads the same way. The hand disclosed this.
  - Any future tool that reads the basis from main's trailer block (rather than from the PR head, as CI's deterministic checker does) will find none.
- **A5. Half of J-1.interrupted's new evidence cell is a refusal.**
  - `evidence/doors/mb1-receipt-door-2026-10-01/DOOR-4818.md` ends `REFUSED`. Its B1, at :237, is "A false statement in product text that lands: `REENTERED_TRIAGE` is said to be shown on any campus, and the bytes show it on the fictional campus only."
  - Main's docstring now reads "`REENTERED_TRIAGE` is shown only on a fictional campus's status page", which is cured.
  - The cell's other path (5087 r2) is SAFE. "Carried door evidence" holds, but a ledger reader should know one of the two is a refusal of an earlier build.
- **A6. No digest line found for the move.** Ruling 125 ends "every move is a digest line".
  - I found no daily-digest line for J-1.interrupted's RED → AMBER move in H's tracked `exchange/digests/` (the newest dated digest is `2026-09-30-evening.md`) or in `FOUNDER-BATCH-2026-10-11.md` (grep for `J-1.interrupted`, "RED to AMBER" and "ledger row").
  - The move is stated in the commit message and in the landing's banner on main.
  - Whether ruling 285's daily digest owes the line is for the hand to answer.
- **A7. My own disclosures.**
  - My first capture check counted 87 files changed in the last 3 min. All were tracked copies under `<S>/4976/land/sb3/evidence/captures/`, a checkout my `clone*`/`stand*` exclusions missed. Re-run excluding `*/evidence/captures/` it gave 0.
  - Both modules started with the 1-minute load over 8 (9.23 and 8.77), with no other unittest or oracle process running. Both passed.
  - I used `env -C` and an absolute `PYTHONPATH` in place of `cd platform` and `"$PWD"`.

## Could not verify
- **The gate capture's provenance beyond its bytes.** It is a scratch file. I verified its RESULT, its PR line and that its index tree equals `3ac619b57`'s and `f3ed1644b`'s tree. I did not re-run the gate (the never-line).
- **The window's dry and real runs' own output files.** I read the hand's STATE record of them (:1966), not the run files.
- **The merge command itself** (`gh pr merge 336 --squash --delete-branch`). I established MERGED, the merge commit, that the branch is gone from the remote, and that the history is linear. I did not see the command or who ran it.
- **Whether the CI door's check is a required status check.** I did not read branch protection; it was not in the brief.
- **That `test_capability_ledger` ran green inside the gate and CI's shards.** I have only the GREEN result and the shards' `success` conclusions, not their logs.
- **Whether rulings 286 and 287 reach a package landed as cut** (records door 5145's A5). That is the founder's question; I did not judge it.

SAFE
