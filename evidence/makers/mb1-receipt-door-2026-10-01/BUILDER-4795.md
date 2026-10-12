*Saved by the orchestrator from maker 4795's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4795: MB-1-B, the builder of the receipt's door (ruling 144)

Clock (`date`, IST): started Thu Oct 1 03:06:37; σ runs ended 04:29:23; a harness session limit then cut the run; resumed and closed at 07:21:35.
I ran as Claude Opus 5.5 under my definition, which pins extra-high effort. The founder asked for high. I spawned no agent, pushed nothing, landed nothing, and did not open `<S>/4766/proto/`.

## Resume, re-established by measurement (the coordinator's RESUME message)

The message said the cut came while I was rewriting my sabotage runner and while the map commit was being made. My measurement after the resume disagrees:
- The worktree reads `git status --porcelain` → 0 lines. `git log` shows the map commit `c9d9b1cc` already made, at 03:24:30.
- Every σ run has a completed log, the last at 04:29:23, each with `cmp_equal=True clean=True`. So no run was in flight at the cut.
- `spine-intake-test-pg-4795` did not exist. It is created and removed by each run.
- As a fresh check after the resume, I re-ran the four witness modules at the tip (07:19–07:20): `Ran 25 tests in 80.839s · OK`.

## Summary

| # | sha | subject |
|---|---|---|
| 1 | `ee9df716f0a88b7bf371d0d82a8fa99d438b5e30` | feat: the receipt's door — GET /r/{receipt} opens that one report's status and nothing else (MB-1-B, ruling 144) |
| 2 | `99de2f643e142b4aa3bbecc49a765180dd4682d1` | feat: the web receipt links her report's status, marked, with no id (MB-1-B, ruling 144) |
| 3 | `c9d9b1cc26536a7b36501d8d67e0cf443e8c2131` | chore: ARCHITECTURE_MAP.md regenerated |

- **Branch and tip:** local branch `claude/mb1-receipt-door-build-4795` in `/Users/deepankerseth/Work/.libration-platform-worktrees/mb1-receipt-door-build-4795`. Tip `c9d9b1cc`, tree `cdf1b668ee63a17534119ca6044ffb145a5d2a1e`. Nothing is pushed, per the brief.
- **What the unit now does:**
  - `POST /api/reports` hands a web reporter on a fictional campus a 43-character receipt.
  - `GET /r/{receipt}` opens that one report's status page and nothing else. The page is server-rendered, writes nothing, and carries the safety line first and "DRAFT, not locked" once.
  - Every link that opens nothing gets one flat refusal page, before any connection opens.
  - A database outage gets the hand's outage page (503), with a log line that names no id.
  - The web banner and the deflection link the page.
- **All 9 witness reds of maker 4766 are green.** I changed no witness byte: `git diff 604cfc7d HEAD -- packages/spine/tests web/src/a11y.test.tsx tools/stranger_sources.json` is empty.

## Basis

- **Base:** maker 4766's tip `604cfc7d1cfa08911b16f6aebc1dafbfa29f94de`. It exists on `remotes/origin/claude/mb1-receipt-door-witness-4766`. I made the worktree with the brief's exact `git worktree add`.
- **Read whole:**
  - both briefs;
  - PLAN-V2 and door 4740's re-check;
  - 4766's brief and report;
  - THE_HANDOFF §2, §3 and §8 (with §8.8), TESTING_DOCTRINE and STANDING_AUTHORITY (its first 120 lines);
  - rulings 144, 147, 100 and 69 on the tree, and 187 in C's RULINGS_2026-09-30.md.
- **Web dependencies:** both `web/package-lock.json` files hash to `b30a7670…`, so I copied `web/node_modules` from 4721's tree.

**Facts in the briefs or the plan that the bytes contradict, or where I departed:**
1. **`test_access_matrix` "(the new route's row)".** That module has no route rows; it pins database grants by role. MB-1 adds no database object, so nothing in it moves. It ran green, unchanged, in the guard set.
2. **Plan §1.6 places the import "beside the late imports (:102-113)".** I put it in the top import block (`from packages.spine.api import receipt_door, session`). That is a placement departure only.
3. **The `isascii` step in plan §1.2 is not written as a separate check.** `base64.b64decode` raises `ValueError` on non-ASCII text, and `read` catches it.
   - My drive, `<S>/4795/odd_chars.py`, printed: "non-ASCII and control substitutions tried 430 opened 0".
   - The substitutions were é, ü, NUL, tab, a lone surrogate, fullwidth A, a zero-width space, an Arabic-Indic digit, an emoji and a space, at each of the 43 positions.
4. **The trailer.** The standing brief adds a `Co-Authored-By: Claude Fable 5.1` line; the unit brief gives only the Opus line. The unit brief governs.
5. **4766's σ table was measured on its prototype.** On my bytes it holds as 4766 stated, with one difference: W1's "mark removed" σ also reddens W1b (`:646`), because my `ReceiptLink` paragraph is shared by the banner and the deflection.

## What was built

| file | lines | sha256 (16 hex) | +/− vs base | plan section |
|---|---|---|---|---|
| `packages/spine/api/receipt_door.py` (new) | 297 | `7497e511de7e1dd9` | +297 −0 | §1.2–§1.4, §2, §3; door A1, A11, A12, A17 |
| `packages/spine/api/app.py` | 1656 | `4b65f9979e11edb5` | +53 −67 | §1.3 (route), §1.6 (mint), §4 (moves and deletes) |
| `web/src/ReportPage.tsx` | 258 | `087435666efe6234` | +23 −4 | §1.5; D-9; A7, A15 |
| `ARCHITECTURE_MAP.md` | 1629 | `5747d53d201f6f08` | +15 −4 | standing brief, step 6 |

**`receipt_door.py`:**
- `token` and `read`: `read` opens no connection and admits exactly one spelling. The MAC is HMAC-SHA256 over `b"libration.receipt\x00"` + campus + report, truncated to 16 bytes and keyed by `session._secret()`.
- `status`: calls `assert_session_tenant`, then runs one statement keyed by `r.tenant_id = %s AND r.report_id = %s`, joined to the campus with `AND t.synthetic`. The state is derived from `BASE_KEY` and `RESOLVE_KEY`, and `merged → unknown` (A1, so no join is disclosed). The place comes from `ride_back._place_of`. The role comes from `graph.nodes` with `node_type = ANY(ROLE_TYPES)`, filtered through `non_fictional_pii`.
- `render`, `refused_page` and `unavailable_page` sit over `ride_back._html`, and every sentence is escaped.
- The docstring carries:
  - D-1's obligation verbatim;
  - the access-log obligation;
  - the coupling to the ride-back page (A12);
  - "never shows any other report";
  - that the page is English (`lang=en`) and a member's language (ruling 187) is another unit's.
- `ponytail:` one key, no keyring. Its ceiling and upgrade are the docstring's "Before any real campus" line.

**`app.py`:**
- `REENTERED_TRIAGE` moved into `receipt_door`, and `ReportReadOut` is deleted.
- `ReportOut.receipt` is new.
- `create_report` reads `c.overlay, t.synthetic` in its existing statement, so no statement is added after the save. It mints only when `synthetic`, inside `try/except Exception`, with a warning that names no id.
- `GET /r/{receipt}` replaces the old route in place, still named `report_read`, so `worker.py:1463`'s pointer stays true. It carries `include_in_schema=False`.

**The four hunks 4766 found no witness catches** are built correctly and named in commit 1:
- the MAC's domain prefix;
- the role lookup's type filter;
- `include_in_schema=False`;
- the mint's `try/except → None`, wrapped around the mint alone.

## The witnesses

**Red first.** At `604cfc7d`, clean, product unchanged: `Ran 25 tests in 77.481s · FAILED (failures=8, errors=1)`.
- M1, M4, M5 and M7 fail at `test_member_door.py:137` ("unexpectedly None : the web receipt carries no key…").
- M2 fails at `:337` (`(404, []) != (404, [...])`).
- M6 errors at `:596` (`ImportError: cannot import name 'receipt_door' from 'packages.spine.api'`).
- J1 fails at `:470`.
- The deflection tooth fails at `:262`; the preflight tooth at `:155`.
- The web reds are 4766's, measured at its tip.

**Green at my tip:** `Ran 25 tests in 109.273s · OK`, re-run after the resume as `Ran 25 tests in 80.839s · OK`. Vitest: `Tests 375 passed (375)`.

**Each σ, re-applied to my committed bytes.** Each was uncommitted, then restored. Every line below carries `cmp_equal=True clean=True` (`cmp -s` against `git show HEAD:<file>`, and `git status --porcelain` empty). Diffs and logs are in `<S>/4795/sigma/`, the table in `SIGMA.tsv`. Python σ ran the four witness modules (25 tests); web σ ran `src/a11y.test.tsx` (33 tests).

| σ | red at (test file:line) | summary |
|---|---|---|
| M1a the mint omitted | M1, M2, M4, M5, M7 `test_member_door.py:137`; J1 `:470`; preflight `:155` | FAILED (failures=7) |
| M1b `owner_assigned`→`received` | M1, M5 `:178`; J1 `:728`; preflight `:176` | failures=4 |
| M1c the route's `set_config` deleted | M1, M2, M4, M5 `:170` (text/plain 500); J1 `:566`, deflection `:274`, preflight `:165` ERROR `ValueError: this session has no tenant context` | failures=4, errors=3 |
| M1d `set_config` and `assert_session_tenant` deleted | M1 `:178` (404 refused as `spine_app`); M5 `:178`; J1 `:728` | failures=3 |
| M2a `compare_digest` skipped | M2 `:170` | failures=1 |
| M2b the re-encode check dropped | M2 `:170` | failures=1 |
| M4a `AND t.synthetic` dropped at the read | M4 `:422` | failures=1 |
| M4b the mint ignores `synthetic` | M4 `:434` | failures=1 |
| M5a the raw `owner_ref` as the role | M1, M5 `:178`; J1 `:728` | failures=3 |
| M5b `html.escape` removed | M5 `:178` | failures=1 |
| M5c `(r.tenant_id = %s OR true)` | M5 `:556` (the second campus) | failures=1 |
| M6a `merged` dropped | M6 `:597`; M5 `:170` (500) | failures=2 |
| M6b one byte of S:51 | M6 `:606` | failures=1 |
| M6c D12 over 20 words | M6 `:612` | failures=1 |
| M7a the `except` removed | M7 `:170` | failures=1 |
| M7b the receipt logged | M7 `:582` | failures=1 |
| J1a the `returned` key ignored | J1 `:728`; deflection `:289`; preflight `:170` | failures=3 |
| J1b a bare report id accepted | M2 `:170`; J1 `:572`; preflight `:181` | failures=3 |
| the read restricted to `member_web` | deflection `:280` | failures=1 |
| W1 href from `report_id` | `a11y.test.tsx:619` | 1 failed / 33 |
| W1 the mark removed | `:622` and W1b `:646` | 2 failed |
| W1 the draft unmarked | `:621` | 1 failed |
| W1 the old clause kept | `:623` and `:632` | 2 failed |
| W1b the deflection link removed | `:644` | 1 failed |
| W1b a link with no receipt | `:655` | 1 failed |

**On my bytes, no witness catches four hunks.** Each run gave `Ran 25 tests … OK`:
- U1, the domain prefix dropped;
- U2, the role-type filter made always true;
- U3, `include_in_schema` removed;
- U4, the mint's `except` narrowed to `KeyError`.

These confirm 4766's gap statement on my bytes. They are not witnessed failures. The two other witnessing gaps 4766 named stand:
- S:50's place-filled `received` branch has no witness.
- The `isascii` step has no σ. My drive above is a probe, not a witness.

## Runs

Every run went through `<S>/4795/run.py`, which records the command's own exit status, HEAD and the dirty count. Unless a row says otherwise, HEAD is the tip `c9d9b1cc` and dirty is 0.

| run | exit | wall | summary line |
|---|---|---|---|
| base: the four witness modules (`604cfc7d`) | 1 | 78.3 s | `Ran 25 tests in 77.481s · FAILED (failures=8, errors=1)` |
| tip: the four witness modules | 0 | 110.6 s | `Ran 25 tests in 109.273s · OK` |
| after the resume: the same four | 0 | 81.6 s | `Ran 25 tests in 80.839s · OK` |
| the guard set¹ | 1 | 127.0 s | `Ran 66 tests in 125.331s · FAILED (failures=1)`: only `test_the_LEDGER_tells_the_truth`, "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes" (see Instruments) |
| the modules that POST reports or serve pages² | 0 | 1541.0 s | `Ran 314 tests in 1539.672s · OK` |
| `npm --prefix web test` | 0 | 31.6 s | `Test Files 11 passed (11) · Tests 375 passed (375)` |
| `npm --prefix web run build` | 0 | 3.6 s | `✓ built in 447ms` |
| `tools/archmap.py --check` | 0 | 1.6 s | "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" |
| `test_archmap` | 0 | 6.1 s | `Ran 13 tests in 6.002s · OK` |
| `test_stranger` | 1 | 2.0 s | `Ran 34 tests in 1.854s · FAILED (errors=44)` (the recorded refusal, see Instruments) |
| `evals/check_landing.py --base d3c31be4 --head HEAD` | 0 | 1.5 s | "check_landing: ✓ all five checks clean" (9 commits, 9 paths; sealed none; trailers parsed; person-data clean over 1305 added lines) |

¹ The guard set: `test_suite_integrity`, `test_fictional_register`, `test_pii`, `test_tenancy_guard`, `test_capability_ledger`, `test_console_route_guard`, `test_access_matrix` and `test_readability_floor`.
² `test_api`, `test_full_loop_rehearsal`, `test_governed_handoff`, `test_governed_handoff_races`, `test_intake_interstitial`, `test_journey_4_maintainer_recovers`, `test_living_loop`, `test_overlay_release`, `test_process_export`, `test_verification`, `test_health_seam`, `test_notice_page` and `test_sms_help`.

**The readability floor**, by the floor's own extractor (`<S>/4795/floor.py`). Member surface = EmergencyHelp + ReportPage + SafetyLine + router.
- Base: 40 sentences, 38 short, 95.0000 %.
- Tip: 44 sentences, 42 short, 95.4545 %.
- ReportPage.tsx goes from 28 to 32 sentences, adding "Keep this link … report." (10 words), "We cannot give it to you again." (7), and the two marks. It changes "Your report is on the record — reference" (8) into "Your report is on the record." (6).
- The link text "Your report's status" is not reached by the extractor.

**The partition** (`<S>/4795/shards.py`; `evals/statespec_shards` read, not edited): 154 modules; sizes [26, 26, 26, 26, 25, 25]; `check_complete []`. `test_member_door` is in shard 5. This is unchanged from 4766's figure, since no test file moved.

## Instruments

- **No census anchor, pinned set, oracle gate, `tools/` or `evals/` file is moved by my commits.** The `SESSIONLESS` swap (23 → 23) and ④'s list are 4766's commit. My route makes them true, and J1 passes.
- **Journey 1's re-binding (ruling 123) is the hand's, and its refusal is recorded first** (`<S>/4795/check_source.py`, reviewed contract unchanged, over the tip):
  - "check_source: REFUSED — source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py".
  - Contract `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` → tip `ed6c17f0460381d31afd36a3d05f4f4e4752f0cd0f474e8b0e14060e5b86aa16`. It is the only bound file that moved.
  - `test_stranger`: `FAILED (errors=44)`, all 44 errors `Refused: source differs from reviewed contract: …test_journey_1_member_reports.py`.
  - I did not edit `tools/stranger_sources.json`. 4766's drafted register entry (i) stands, and its digest matches.
- **`test_capability_ledger` is red at the tip by design of the brief.** J-1.outsider's mechanism names the retired route, and the row moves at landing (ruling 125). I drafted the rows (below).
  - Control: I applied them uncommitted, ran the module, then restored: "drafted-ledger control: exit=0 wall=2.4s cmp_equal=True clean=True :: Ran 3 tests in 0.755s | OK".
  - Drafted file: `<S>/4795/ledger/CAPABILITY_LEDGER.drafted.md` (sha256 `08eedb5fa8edb34f`). Diff: `<S>/4795/ledger/drafted.diff` (`fb6e48bf4476c085`), 5 lines changed, +5 −5.
- **No register entry is owed by my commits.** The ledger row move is ruling 125's landing act, not a checker change.

## Words and screens

- **Seated, byte for byte** (`SEATED`; M6 checks them against `SEATED_SENTENCES_2026-09-24.md`): received, routed, done, closed_verified, closed_unverified, and not_campus's first sentence. Each shows only where its slots fill.
- **Drafts, each followed by "DRAFT — not seated"** (ruling 69):
  - D2–D7 and D9 (`DRAFTS`);
  - not_campus's second paragraph, D8;
  - D10 (`unknown`, also used for `merged`; D10m is not built);
  - D11 and D12;
  - on the web, D15.
- **The hand's words under ruling 100**, on any campus and marked in code as his to strike or amend: `TITLE`, `REFUSED`, `UNAVAILABLE` and `REENTERED_TRIAGE`.
- **"DRAFT, not locked":**
  - once per server page, through `ride_back._html`;
  - once on the web, beside the link, in the `ReceiptLink` paragraph inside `#report-status`, as plain `<small>` text (W1 counts exactly 1).
- **No new class or token.**

**Accessibility matrix, drafted for the hand** (not committed; `design/ACCESSIBILITY_MATRIX.md`):
- **Row M**, third cell, replacing its first sentence: "The receipt's door, `GET /r/{receipt}` (`report_read` over `api/receipt_door.py`), replaced the narrow GET `/api/reports/{report_id}`: a server-rendered page in D-3's shape that opens one report's status to whoever holds the web receipt's link, on a fictional campus only (ruling 144), with one flat refusal page and one outage page in the hand's words. It is not authenticated own-record/appeal UX: there is no code door to the record (MB-2), no appeal (MB-4), and no SPA own-record/appeal route." The rest of the cell is kept.
- **Row 3.1.1:**
  - Applicability cell: add "and the receipt page under M".
  - Evidence cell: "S: SPA shell has lang=en; the N page (`_notice_html`), the O pages (`_email_stop_html`) and the receipt's door (through `ride_back._html`) each open `<html lang=en>`. No page-level AT run."
  - This corrects the matrix's "N/O generators show no explicit html language", which is false at this source: `lang=en` is in both generators in `app.py`, as PLAN-V2 §3 found.

## Departures

- The import placement, and `isascii` left to `b64decode` (Basis 2 and 3).
- `ReceiptLink` is one component used by both the banner and the deflection. For the deflection it also shows D15, which W1b does not require. That is the "same link and mark" of D-9.
- **Dev mode only:** `web/vite.config.ts` proxies only `/api`, so `/r/…` under `vite dev` serves the SPA. This is the same posture as `/n/` and `/stop-email/`, and it is not changed here.
- `ponytail:` exactly one, in `receipt_door._mac`: one key, no keyring, with D-1's upgrade.

## For the ledger

These are claims for the landing, which the hand moves (ruling 125); the drafted text is in the drafted file named above.
- **J-1** stays AMBER. Its words change, and it gains `route:GET /r/{receipt}` and the M1 witness.
- **J-1.interrupted** moves RED → AMBER on the returning half, in D-14's words: "returning with the link, on any device or day, reads her status; a link lost before keeping it still leaves only a new report (MB-2's code door)". Its mechanism becomes `route:GET /r/{receipt}`; its witness is journey 1.
- **J-1.outsider** stays AMBER. Its mechanism becomes `route:GET /r/{receipt}`, and its words carry D-1 verbatim.
- **Counts:** AMBER 59 → 60, RED 64 → 63.

## Could not verify

- CI's Python 3.12: everything ran on 3.14.3.
- A real browser or assistive technology, and the deploy's access log.
- Seconds: each figure is a single run on a shared machine.
- `web/dist` was absent for most runs and present for part of the 314-test run, because I built mid-run. I did not measure which modules saw it.
- The drafted ledger and matrix text is unjudged by any door.

## Closure

- **Worktree:** `git status --porcelain` is empty at `c9d9b1cc`. The only ignored content is `web/node_modules`, which I copied in. I removed my `web/dist`, `web/tsconfig.tsbuildinfo` and the `__pycache__` directories my subprocess runs left.
- **Container:** `docker ps -a | grep -c pg-4795` → 0. `db_util.stop_db` (`docker rm -f -v`) removed it after each run. I touched no other agent's container. A live `test_cascade_cancel` process I saw is not mine, and I left it alone.
- **Scratch:** only `<S>/4795/` (`run.py`, `commit.py`, `sigma.py`, `sigma_defs.py`, `sigma_check.py`, `ledger_control.py`, `check_source.py`, `shards.py`, `floor*.py`, `odd_chars.py`, `msg/`, `logs/`, `sigma/`, `ledger/`, `base-tree/`).
- **Harness refusals:** none. The session limit cut my run after the σ runs completed; see Resume.
- **Slips, disclosed:**
  1. One shell call began `cd /tmp >/dev/null;`, a `cd` in a command chain. It changed nothing and was not repeated.
  2. Two `python3 -c` floor measurements read the continuation checkout's tree through cwd on `sys.path`, not the trees I meant. I discarded them and re-ran them as script files with the path verified (`# …/test_readability_floor.py` printed).
- **Not done, and why:**
  - no push, per the brief;
  - `tools/stranger_sources.json` is untouched (the hand's re-binding);
  - the ledger and matrix rows are drafted, not committed.
- **Revert:** the branch is local and unlanded, so not integrating it is the revert. Once integrated: `git revert --no-edit c9d9b1cc 99de2f64 ee9df716`, newest first.
- **Branch sha (not pushed):** `c9d9b1cc26536a7b36501d8d67e0cf443e8c2131`.
