*Saved by the orchestrator from door 4710's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# Records door 4710: PR #302 (records part 14 of 2026-09-30) on head `33f452df`

## Basis
- **Door.** Records door 4710, Claude Opus 5.5. It ran at the extra-high effort its definition pins. The founder asked for high, and I did not change the definition; I am noting this as instructed. I made none of this landing.
- **What was judged.** `librationhq/platform` PR #302, branch `claude/land-records-14-2026-09-30`.
  - Head: `33f452dfed74b68528e40f61788a05cd671977d7`, one commit.
  - Its parent is `ac26388c7d8173a6d0942dbbfb351a58ace913b3`, which equals `origin/main` and equals the PR's `baseRefOid`.
  - Records pin: `5ef8527278c6471fec6d60e335cc919160e4d257`.
- **How I got the head.** `git -C <product checkout> fetch origin refs/pull/302/head` printed `* branch refs/pull/302/head -> FETCH_HEAD`, and `rev-parse FETCH_HEAD` gave `33f452df…`.
  - I made a detached worktree at `S/4710/wt` on that sha, and every read below comes from it.
  - Every script I wrote and every output I captured is under `S/4710/`.
- **What I read first.** `exchange/THE_HANDOFF.md` §8, including the §8.8 index.
- **The maker's report.** Maker 4709's report was read as a claim. Everything I rest on is re-derived below.

## Findings

**1. Shape.** One commit, 12 paths, 3,279 lines added and 0 deleted (`git diff --numstat` and `--shortstat`; `rev-list --count` = 1).
- Nine new files: `exchange/ACTIVATION_SHEET.md`, `CONTINUE-LIBRATION-2026-09-29.md`, `HANDOFF-2026-09-29-{clean-stop,cut-c-performer,governed-handoff-stop}.md`, `RETRIEVABLE-2026-09-30.md`, `RULINGS_2026-09-30.md`, `procurement/{ACCESSIBILITY_AUDIT_SCOPE,NATIVE_SPEAKER_REVIEW_SCOPE}.md`.
- Three modified files: `exchange/DOCKET-2026-09-26.md`, `exchange/PRESUMED_RULINGS.md`, `session/HANDOFF_LOG.md`.

**2. The carried bytes match the records commit.** I compared each file at head, at the pin and at base with `git show` in Python (`S/4710/cmp.py`).
- **The eight copied new files are byte-identical to the pin**, with the same sizes the message gives: 24027, 4990, 24239, 38561, 22416, 38479, 6292 and 4790 bytes.
- **`PRESUMED_RULINGS.md`:** head equals the pin (`head==records True`), and main's 36,850 bytes are a byte-prefix (`startswith` True).
- **`DOCKET-2026-09-26.md`:** main's 250,013 bytes are a byte-prefix of both head and pin. Head is 752,012 bytes and the pin is 751,533; head has 964 lines, the pin 960, base 281.
- **Docket diff, pin to head:** `git diff 5ef85272 HEAD -- exchange/DOCKET-2026-09-26.md` gives `6 insertions(+), 2 deletions(-)` in exactly three hunks: `@@ -281,0 +282,4 @@`, `@@ -284 +288 @@` and `@@ -843 +847 @@`.
  - The insertion is the two disclosure paragraphs, each followed by a blank line, at the start of the extension.
  - For each changed line I stripped the common prefix and suffix (`S/4710/redact2.py`):
    - Pin line 284 → head line 288: 13 characters were removed at `[1382:1395]` and replaced by `<user>`. The removed span equals this machine's account name (the basename of `$HOME`, compared and never printed).
    - Pin line 843 → head line 847: 21 characters were removed at `[114:135]` and replaced by the disclosed bracket text. The removed span is exactly one unregistered email-shaped hit.
    - The rest of both lines is byte-equal.
- **The repository's own guard.** I imported `packages.spine.tests.test_fictional_register`; its `_EMAIL`, `_PHONE` and `_ALLOWED_PHONE` are `pii.py`'s own objects (`is` → `True True True`). I applied both register tests' rules, exemptions included, line by line (`S/4710/guard.py`):
  - The pin's docket gives `[(843, 'email')]`, and main's docket gives `[]`.
  - Every one of the 12 paths at head gives whole-file hits 0 and per-line `[]`.
  - **Pin line 284 (the account name) is not a `pii.py` shape.** The guard does not flag it, and no instrument in `evals/`, `tools/`, `scripts/` or the guard checks account names. I re-derived that redaction by the account-name comparison instead: the pin's docket tail holds 1 occurrence, main's prefix 0, the landed docket 0, and none of the 12 carried paths holds any.
  - Both disclosure counts ("1 occurrence", "1 address-shaped token") are exact. No value is printed anywhere in this report.

**3. Hold-close.** I found no passage that reads as strategy, business, internal deliberation or a person's data rather than as this platform's engineering record.
- **What I read.**
  - Whole: the eight new files (about 163 KB) and PR-148 to PR-154.
  - The first 150–170 characters of every one of the docket extension's 683 lines, and every heading of `PRESUMED_RULINGS.md` from PR-14 to PR-154.
  - Twelve docket lines chosen at random with a fixed seed (4710), read in full.
  - Two keyword scans over all 3,279 added lines, for vault and lane names, strategy, business, money, company, investor, customer, university, personal words and names.
  - Value-free scans for credential shapes and IPv4: 0 of each.
  - The founder's name 0, the co-founder's known name 0, the account name 0.
- **Borderline passages, named by line, each traced to text already on main:**
  - `ACTIVATION_SHEET.md:230` cites a check in `sheets/DEPLOY_RUNBOOK.md` §IV-A step 3. The same words stand on main at `infra/README.md:73`, inside that section's verbatim quotation.
  - `ACTIVATION_SHEET.md:265` (the continuity letter's person as alternate): `GROUNDWORK.md:861–862`.
  - `ACTIVATION_SHEET.md:115` (AC-3's groupings): `exchange/MERGED_FLOORS_PROPOSAL.md:55`.
  - Dollar figures at `ACCESSIBILITY_AUDIT_SCOPE.md:52`, `NATIVE_SPEAKER_REVIEW_SCOPE.md:54`, `ACTIVATION_SHEET.md:181,209,211,212` and `RULINGS_2026-09-30.md:150`: `GROUNDWORK.md:852`, `CAMPAIGN_CONTRACT.md:48`, `WIRE_GATE_CHECKLIST.md:84`, and the monthly cap already in `RESEARCH.md` and evidence files.
  - `NATIVE_SPEAKER_REVIEW_SCOPE.md:16` (the language lanes): `exchange/THE_WORST_CASE_CORPUS_2026-09-03.md`.
  - `RULINGS_2026-09-30.md:3` (his standing words): `exchange/RULINGS_2026-09-25.md`.
  - DigiCert and Sectigo: already on main.
  - Co-founder mentions (`CONTINUE…:20`, `clean-stop:114`, `governed…:104`) name no one; the word is in 8 files on main.
  - `DOCKET…:959` is the campaign's own usage and capacity record.
- The limits of this method are under Could not verify.

**4. Nothing carried that must not be.**
- Every path is under `exchange/` (non-walled) or is `session/HANDOFF_LOG.md`.
- None is `STANDING_AUTHORITY.md`, `CHECKER_CHANGES.md`, `TESTING_DOCTRINE.md`, `THE_HANDOFF.md`, `fix_plan.md`, anything under `exchange/session-prepared-2026-09-25/`, a product path or a sealed path. `check_landing` reports "none of the 12 sealed paths touched, no never-open lane touched".
- `HANDOFF_LOG.md` is main's 124,172 bytes as a prefix plus 526 bytes: a blank line and one `## 2026-09-30 06:36 IST — records part 14 …` entry. It is not the records checkout's log body, which diverges from main's at byte 65841.

**5. `RETRIEVABLE-2026-09-30.md` is correct as a pin.**
- **Local check.** All 94 rows parse (94 distinct paths). For every row, `git rev-parse 5ef85272:<prefix>/<path>` equals the pinned sha and the object type matches: 94 match, 0 mismatch (`S/4710/pins.py`).
- **The pin is on the remote.** The branch head is `cca7e35e…`, and `compare/5ef85272...claude/checkpoint-continuation-20260923` returns "ahead ahead_by=5 behind_by=0".
- **Ten remote spot-checks** through the contents API at `ref=5ef85272` all equal the file's pins: `briefs/entrance-road-MAKER-4644.md`, `doors/landing-plan-DOOR-4708/REPORT.md`, `doors/sms-distress-DOOR-4695/REPORT.md`, `integrate-4704-release-SIGNED.json`, `investigations/roadmap-after-cut-c-INV-4681/PROGRAM-PHASE-1.md`, `makers/legacy-case-APPROVAL-4648.md`, `oracle-8e9a12da-20260930/capture.txt`, `scripts/cost-ledger-2026-09-26.md`, `local-integration-inventory-r15.json`, `doors/records-13-DOOR-4629.md`.
- **Generation.** The file says it was generated from `ls-tree`. My own extraction of prefix-qualified citations from the added bytes of the 10 carried files finds 94 distinct paths, all in the table, 0 unresolved. That equals its count.
- **Coverage.** 25 further paths are cited in the three handoff notes relative to the base those notes declare. They are not rows in the table, but each exists at the pin under the pinned `.` tree `927ce797…` (see A1).

**6. The message and the PR body are true of the bytes.** I verified each factual claim:
- +501999 bytes and 683 lines; records lines 282–960. +390823 bytes and 1183 lines, PR-20 to PR-154, byte-identical to the pin.
- All eight sizes; "three dated corrections" (three CORRECTION sections); RETRIEVABLE is 107 lines with 94 paths; one log line after a blank line.
- The two redactions and "differs only at those two lines and by those two paragraphs"; "0 flagged".
- The not-carried divergences, all re-measured by me:
  - `STANDING_AUTHORITY.md`: diverges at byte 1205.
  - `CHECKER_CHANGES.md` and `TESTING_DOCTRINE.md`: the pin's copies are prefixes of main's, with main ahead by 49673 and 4951 bytes.
  - `THE_HANDOFF.md`, `fix_plan.md` and `HANDOFF_LOG.md`: diverge at 50611, 978 and 65841.
  - `CAPABILITY_LEDGER.md` and `…_IDS.txt`: absent at the pin.
  - The digest has no addendum: its line 3 promises one "at the foot before it is sent", and its sections end at `## 6. Cost`.
- "0 paths under packages/ … .github/".
- The precedent is true: `0b7ea982` "record: the sixth records landing of 2026-09-24" has the basis "exchange/RULINGS_2026-09-24.md at 2e962f5e". `2e962f5e` is not an ancestor of main (exit 1) and is contained in `origin/claude/checkpoint-continuation-20260923`.
- The PR title equals the subject. The PR body equals the commit body, plus the Landing-Basis line and the tool footer.
- The maker's disclosed imprecision does not mislead (see A2).

**7. The landing checker, the trailers and the rulings.**
- `python3 -B evals/check_landing.py --base origin/main --head HEAD` exited 0. Whole output:
```
check_landing: base origin/main  head HEAD  1 commit(s)  12 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md +2 -0
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 33f452d declares: unattended · rulings 89 100 · the review: records door 4710 (dispatche
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 3279 added line(s) in 12 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```
- `git interpret-trailers --parse` exited 0 and returned four trailers: `Landing-Basis: unattended · rulings 89 100 · the review: records door 4710 (…) · exchange/RULINGS_2026-09-24.md and exchange/RULINGS_2026-09-25.md (records only)`, two `Co-Authored-By` lines (Fable 5.1 and Opus 5.5), and `Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1`.
- **The basis rulings are on main and named where they are retrieved.** Ruling 89 is at `RULINGS_2026-09-24.md:989` and ruling 100 at `RULINGS_2026-09-25.md:5`.
- **Rule 36 holds.** The message cites rulings 88, 89 and 100 and rules 36 and 38, all on main. Rulings 122–149 are recorded by the landing, not cited as its basis.
- **Ruling 89's one log line** is present.
- **§4.9's shape** holds as `git` parses it, with the deviations in A3.

**8. CI.** `gh pr checks 302`, read once, and the raw API's check runs on `33f452df` agree:
- Every check is `completed success` except `the door (libration-door)`, which is `failure`.
- The required checks (branch protection: `["success-condition (the oracle)","the deterministic checker"]`) both passed. All six shards and vitest passed.
- **The door could not judge.** Its only output is review 5360336566 by `libration-door[bot]`, state `COMMENTED`: "THE DOOR COULD NOT JUDGE — exit 2 — this is not a verdict and the workflow posts it as a COMMENT, never an APPROVE or a REQUEST_CHANGES. Reason: the diff is 1,078,965 bytes, over the 800,000-byte cap".
- The PR has no issue comments.
- `AI code review (advisory)`'s log only echoes the rubric and judges nothing.
- **No checker judged and refused.** Under rule 28, the could-not-judge is recorded and does not block. Ruling 89 makes one non-builder review sufficient for a records landing, and this report is that review.

**9. Anything else a reader of `main` would be misled by.** No blocking finding. The residuals are A1–A5 below.

## BLOCKING
**None.**

## Advisory
- **A1. RETRIEVABLE's count does not say what it counted.** "94 distinct paths under the prefix, cited in the bytes this landing adds" counts only citations spelled with the `session-prepared-2026-09-25` prefix.
  - The three handoff notes cite 25 more paths relative to the base they declare (13 in clean-stop, 6 in cut-c-performer, 6 in governed-handoff-stop). Examples: `makers/governed-handoff-CONTRACT-4650.md`, `governed-stop-state-20260929.json`, `investigations/roadmap-after-cut-c-INV-4681/REPORT.md`.
  - Nothing is lost: all 25 exist at the pin under the pinned `.` tree, and the file's own `git show <pin>:<path>` recipe reaches them. But a reader who looks one up in the table will not find it.
  - Maker 4709 disclosed this in their report; the landed file does not. Name the definition in the next records part.
- **A2. "Every carried byte was read at commit 5ef85272…" is loose.** It is true of the ten copied files. It is not true of the two disclosure paragraphs, the two replacement strings, RETRIEVABLE or the log line.
  - The same message itemises every one of those separately ("inserted", "One generated file", "Modified beyond the copies"), so a reader of the whole message is not misled about any byte's origin. Not worth a force-push; word it exactly next time.
- **A3. The trailers differ from the §4.9 model.** There are four trailers (a second `Co-Authored-By` for the maker's harness), and `Claude-Session` is a bare session id where §4.9 and part 13 use a URL.
  - `git` parses all four and `check_landing` accepts them. The id matches the orchestrating session's scratch path. Disclosed only in the maker's report, not in the landing.
- **A4. No instrument guards the account-name redaction.**
  - `check_landing`'s person-data leg (`pii.py`) cannot see a home-directory account name. I found no instrument in `evals/`, `tools/` or `scripts/` that does.
  - This redaction was right, but the only defences are the copy script and the records door (records door 4537's B4 rule).
  - If you want a machine check, that is an instrument change under ruling 64. It is your call; this door does not commission it.
- **A5. Two carried texts describe the product candidate, not `main`.**
  - `procurement/ACCESSIBILITY_AUDIT_SCOPE.md:21–28` ("The web surfaces that exist today") includes the late-disposition read panel. That panel is absent on `main` (0 files) and present on the candidate `8e9a12da` (5 files).
  - Its attachment 2, `design/ACCESSIBILITY_MATRIX.md`, is absent on `main` at this commit and present only on the candidate.
  - `RULINGS_2026-09-30.md:19` cites `tools/stranger_sources.json`, which is likewise candidate-only.
  - These are verbatim records and must not be edited. A future records message or digest could say that the scopes describe the candidate until L1–L8 land.

## Could not verify
- **Hold-close paraphrase in every body line.** For the docket extension (about 502 KB) and the presumed-rulings extension (about 391 KB), I read headlines, headings, a seeded sample, PR-148 to PR-154 and keyword scans, not every body line in full. So "no paraphrase" is established for the eight new files and at that depth for the two extensions, not line by line. I opened no walled path.
- **The first-line disclosure counts in the carried notes** (3, 7, 6 and 5 account-name occurrences). Those redactions were made on the records branch before the pin, and I had no raw originals. I verified only that no occurrence remains.
- **The co-founder-name redaction's reach.** I checked only the forms known to me; other forms are not established.
- **Maker 4709's generalised `copy-report.py`** (door 4708's A5). It is not carried, and I judged only its output bytes.
- **The CI door's 1,078,965-byte figure.** I did not re-derive it.
- **Reads beyond the literal gh scope in item 1.** All were reads, with nothing written. They were `gh api` reads of the records branch (`branches`, `compare`, `contents`) to answer item 5 against the remote, the branch-protection `required_status_checks`, and the advisory AI-review job log.

## Closure
- **My worktree is removed.** `git worktree remove S/4710/wt` exited 0, and `worktree list` no longer shows it. Before removal, `status --porcelain --ignored` printed nothing.
- **The product checkout is unchanged.** It is at `8e9a12da`, and `status --porcelain` shows 0 lines. The only trace in it is its per-worktree `FETCH_HEAD`, which now names `33f452df` because of the authorised fetch.
- **Scratch left under `S/4710/`:** my scripts (`cmp.py`, `guard.py`, `redact*.py`, `kw.py`, `ctx.py`, `pins.py`, `cov*.py`, `paths.py`, `notcarried.py`), `added.diff`, `msg.txt`, `pr302.json`, `prbody.txt`, `comments.json`, `reviews.json`, `aireview.log` and the docket headline extract. None holds a redacted value: the scripts printed only lengths and booleans, and the added diff is the guard-clean landing itself.
- **Nothing else.** No push, no merge, no PR comment or review, no container, no `cd`, no `git stash`.
- **One harmless slip.** An `echo ====` failed under zsh, so the second `sed` in that command did not run; I re-ran it on its own.

SAFE
