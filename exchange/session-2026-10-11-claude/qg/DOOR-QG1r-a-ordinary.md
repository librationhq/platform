# DOOR-QG1r-a (ordinary): worker 4900, over `claude/qg1r-session-guard-4883` at `b6b0eef4f`

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Clock:** finished at 2026-10-11 05:45 IST (from `date`). I did not read the clock at the start.
**Subject:** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-4883`. Tip `b6b0eef4f4636045924476c979c85d1c30a04708`, 9 commits on `a2eed0dfb` (`git log --oneline a2eed0dfb..HEAD`).
**Environment:** Python 3.14.3 and Docker 29.8.1. CI installs 3.12, so these runs are not the same oracle.
**State at the end:** W is clean (`git status --porcelain --ignored | wc -l` = 0, before and after my runs). Container `spine-intake-test-pg-4900` count is 0. I pushed nothing, fetched nothing and ran no `npm install`.
**Scratch:** experiments ran in `git archive` exports by sha, with the walled paths excluded (a `find` for walled names in each export counted 0), under `…/scratchpad/4900/`.
**Report file:** not attempted. I have no Write tool, and this harness tells sub-agents not to write report files. The root can save this text verbatim to `exchange/session-2026-10-11-claude/qg/DOOR-QG1r-a-ordinary.md`.

## Mandate 1: the delta, sealed paths and canon, the binding

- **Size.** `git diff --numstat a2eed0dfb b6b0eef4f | awk …` gives **62 files +4201 −183**, which matches the brief. Split (by `grep -v exchange/qg1-`):
  - 14 code/test files. The brief says "13"; `test_sms_help.py` +8/−0 is the 14th.
  - 4 binding files.
  - 44 replayed evidence files under `exchange/qg1-*` (door 4895's charge).
  - The maker's first report says 61 / +4193; that was at `d87ac506f`, before `b6b0eef4f`.
- **No sealed path.** I parsed `tools/session.py`'s `SEALED` list (12 paths) with `ast`; the intersection with the changed names is `[]`. `1_Vision.md` and `CAMPAIGN_CONTRACT.md` are not among the changes either.
- **No canon.** These are all untouched (grep count 0 over the changed names): `ARCHITECTURE.md`, `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `exchange/PROVISIONAL_SETTINGS.md`, `exchange/CAPABILITY_LEDGER.md`, `tools/stranger_sources.json`.
- **Bound files edited.** Of the 14 names in `tools/stranger_sources.json`, the edited ones are exactly `test_journey_1_member_reports.py` and `test_journey_3_recipient_guided.py`.
- **The postimage:**
  - It has 14 entries. Its non-`files` keys equal the current register's (`reviewed_base` and `required_ids` unchanged).
  - Exactly those two digests move.
  - **All 14 equal sha256 of `git show b6b0eef4f:<file>`** (script, no mismatch).
  - Current register: 2603 B, `5ad0f49208a5…e818`. Postimage: `74d8b039ba83…127e`.
  - Forward and inverse diffs are 1480 B each: `63207c66…c8de` and `5b640939…fd44`.
- **Forward diff, in a scratch copy of the tip:** `git apply --check` exits 0, `git apply` exits 0, and `cmp tools/stranger_sources.json REGISTER-POSTIMAGE.json` exits 0. Applying the inverse diff to that result gives `5ad0f49208a540157adc439c2d2c00d776074dcd4da9e7c72a93548acd16e818`.
- **`check_source` (the frozen caller):**
  - At the tip it exits 1: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
  - In the forward-applied copy it exits 0: `check_source OK; files bound: 14`. `stranger.__file__` was the copy's own.
- **`test_stranger`:**
  - Forward-applied copy: `Ran 34 tests in 5.048s` / `OK`, exit 0. Module files were the copy's.
  - Tip: `Ran 34 tests in 1.734s` / `FAILED (errors=44)`. All 44 carry the journey-1 refusal (`grep -c` = 44).

## Mandate 2: the guard

**(a) Order and the matrix.**
- Each of the four handlers opens `_conn()` only inside its body:
  - `app.py:592` (queue), `:627` (evidence);
  - `console_api.py:431` (send-posture), `:1005` (notices).
- The `Depends(require_operator)` is a parameter (`app.py:568–570`, `:598–601`; `console_api.py:404–406`, `:981–984`), so FastAPI resolves it before the body runs.
- `require_operator` (`session.py:533–555`) raises the one `_UNWITNESSED` (`session.py:402–406`) on any failure.
- **On W:** `test_session` gives `Ran 23 tests in 20.168s` / `OK`. It includes `test_every_data_read_requires_a_live_local_witnessed_session` (`test_session.py:507–511`). That test drives `qg_refusal_matrix` (`:31–124`):
  - the absent cookie across 18 reads (asserted `len == 18`, `:52`);
  - six bad credentials across the 4 reads;
  - for each: 401, the flat body, no seated or disabled id in the text, the directory count, protected `_conn` `[0,0]` and the readers `[0]*4`;
  - then body/query identity → 401, the authenticated 200 control, and the cleared cookie → 401.
- **Red on main's product** (my export of the tip with main's `app.py` and `console_api.py`): `Ran 1 test` / `FAILED (failures=36)`.
  - That is 7 credentials × 4 reads (`200 != 401`, or `404 != 401` on notices), plus 4 `body/query identity created authority`, plus 4 `removed browser session retained read authority`.
  - Only the four new paths failed (7 each). The other 14 reads, including `/export`, already refused on main; export is `Depends(require_operator)` at main's `console_api.py:1509`.
- **The spies bite (my own sabotage).** In a copy of the tip I added `dependencies=[Depends(lambda: _conn())]` to the queue decorator, so `_conn` is touched before the guard. Result: `FAILED (failures=7)`, every one `Lists differ: [1, 0] != [0, 0]` on `/api/console/queue`, for each of the 7 credential cases.

**(b) The open list.**
- `RATIFIED_PUBLIC` (`test_console_route_guard.py:89–110`) holds exactly the four bootstrap pairs. `DOCKETED_OPEN: dict[str, str] = {}` is at `:144`.
- Pins: `:552–578` (docket empty), `:581–585` (exact four), `:587–607` (planted exemption and removed pairs).
- The totality tooth is at `:363–392`; its self-test is at `:748–791`.
- **My source plants in scratch copies:**
  - Main's product, plus the four GETs written into `RATIFIED_PUBLIC` with reasons: only `test_only_the_EXACT_FOUR_bootstrap_pairs_are_public` fails (1 failure). So an exemption satisfies the totality tooth and the pin is what catches it.
  - Tip with the logout pair removed: 2 failures (totality and exact-four).
  - Tip with notices written into `DOCKETED_OPEN`: 3 failures (totality, the docket pin, and the totality self-test).

**(c) Sabotage.** Tip export with main's `app.py` and `console_api.py` restored (`diff -q` against main's export: equal):
- `Ran 21 tests in 0.119s` / `FAILED (failures=1)`, in `test_EVERY_console_route_is_gated_except_the_named_exemptions`.
- The right-hand list adds `'GET /api/console/cards/{card_id}/evidence'`, `'GET /api/console/cards/{card_id}/notices'`, `'GET /api/console/queue'`, `'GET /api/console/send-posture'`.
- The message ends: "…a route in the right column and not the left is an opening nobody ruled…".

**(d) Non-ASCII message.**
- `session.py:331–333` returns None before `_sign` when `msg.isascii()` is false.
- `_read_flow` (`:376`) routes through the same function, so the one guard covers both callers.
- `MalformedSessionMessageTest` with main's `session.py`: `Ran 5 tests` / `FAILED (errors=10)`; 10 lines carry `UnicodeEncodeError: 'ascii' codec can't encode character '\xe9'…` (`grep -c` = 10).
- At the tip: `Ran 5 tests in 0.003s` / `OK`.

**(e) ConsoleShell.**
- `SessionRead` (`ConsoleShell.tsx:77–83`) returns null unless `session.at === 'in'`.
- Storm (`:881–883`), CaseRoom (`:909–914`, keyed by `cardId`) and ThisSeat (`:961–963`) are wrapped.
- The `DRAFT, not locked` note is at `:744`.
- `npm --prefix <export>/web test`: `Test Files  11 passed (11)` / `Tests  382 passed (382)`, exit 0.
- `npm --prefix <export>/web run build` (`tsc -b && vite build`): exit 0, `✓ built in 180ms`.
- `node_modules` was copied from fd1-web-4848; its lockfile digest `b30a76703eeea7bf` equals the export's.

## Mandate 3: the cures

- **Suite integrity:**
  - Export of `89a38f241`: `Ran 6 tests in 39.808s` / `FAILED (failures=1)`, `AssertionError: Lists differ: ['test_session.py::MalformedSessionMessageTest'] != []`.
  - Export of `0b8d8f162`: `Ran 6 tests in 39.904s` / `OK`.
- **What `0b8d8f162` changes:** four `db_util.TENANT` reads become the class literal `FICTIONAL_TENANT` (`test_session.py:536`), and `if __name__` moves to `:622–623`, the file's end (623 lines). No assertion changed. Inside the class, `db_util` appears only in a comment.
- **`c7fd906c8` (test_api):** adds a sign-in as `ops-lead` with `test_session.PW` per `root_path`, and asserts 200. The 422 assertions are untouched.
- **`b6b0eef4f` (test_sms_help):** signs in during `setUpClass` and raises if refused.
- **No exemption widened.** Per-commit `grep -cE '^[+-].*(RATIFIED_PUBLIC|DOCKETED_OPEN)'` gives `ea89861cb` 21, `89a38f241` 6, every other commit 0.
  - `ea89861cb`'s lines remove three GETs from `RATIFIED_PUBLIC` and empty `DOCKETED_OPEN`: narrowing only.
  - `89a38f241`'s 6 lines are `_qg_routes`'s save/restore (`:614–627`). Its file is byte-equal to `b2dc6b289`'s (0 diff lines) and unchanged after it.
  - The cures touch neither dict.

## Mandate 4: runs on W at the tip

Each module ran in its own process, cwd W, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4900`. Every module exited 0.

| module | result |
|---|---|
| route_guard | `Ran 21 tests in 0.168s` / `OK` |
| session | `Ran 23 tests in 20.168s` / `OK` |
| suite_integrity | `Ran 6 tests in 41.029s` / `OK` |
| tenancy_guard | `Ran 11 tests in 21.463s` / `OK` |
| archmap | `Ran 13 tests in 5.681s` / `OK` |
| api | `Ran 23 tests in 56.819s` / `OK` |
| console_ledger | `Ran 9 tests in 28.861s` / `OK` |
| console_notices | `Ran 12 tests in 23.759s` / `OK` |
| full_loop_rehearsal | `Ran 1 test in 22.015s` / `OK` |
| journey_1 | `Ran 1 test in 23.090s` / `OK` |
| journey_3 | `Ran 1 test in 30.642s` / `OK` |
| console_freeze | `Ran 15 tests in 18.736s` / `OK` |
| console_posture | `Ran 11 tests in 17.688s` / `OK` |
| sms_help | `Ran 4 tests in 19.794s` / `OK` |
| process_export | `Ran 1 test in 20.043s` / `OK` |
| console | `Ran 54 tests in 18.921s` / `OK` |
| third_party_verifier | `Ran 26 tests in 35.173s` / `OK` |
| journey_5 | `Ran 1 test in 20.592s` / `OK` |

- `python3 -B tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- W has no `web/dist`, so journey 1 above took its no-build branch. In the tip export after the build (`web/dist` present), journey 1 gives `Ran 1 test in 22.855s` / `OK`.
- No module was red, so there is no red to compare against main.

## Mandate 5: honesty to the person who reads it

- **The sentence is not new.** The 401 body is main's `_UNWITNESSED` (main `session.py:403`), already spoken by every gated console read (escalations, holds, dispatch, quarantine, ledger, export). QG-1r adds no sentence; it extends that one to four more reads.
- **Who reads it:** an operator at the console. Storm renders "**the queue could not be read** — {server sentence}" (`Storm.tsx:243–246`). CaseRoom renders the server's detail (`CaseRoom.tsx:863–880`). ThisSeat renders "Sends · could not read" in amber (`ConsoleShell.tsx:593–600`). No member surface fetches `/api/console/*`: a grep of `web/src`, excluding tests, finds only console components.
- **Seated or DRAFT?** By the words file's own scope this is not a ruling-201 sentence. `WORDS-TO-SEAT-2026-10-01.md:3` (on C's branch `claude/checkpoint-continuation-20260923`) says: "Operator-facing words … follow rulings 100 and 147 and are not here." I found no seating cite for it, so "seated" is not established. The sentence is true of itself: it says it withholds the cause.
- **Lapse mid-session:** each wrapped panel shows an honest refusal or "could not read", never stale calm and never a blank. However, the shell's seat state comes from whoami and is never re-polled, so the shell keeps showing the seat as signed in while its panels refuse. Data already read stays on screen until the panel remounts. The code admits this at `ConsoleShell.tsx:76` ("Continuous expiry observation and refresh/revocation remain separate work").

## Mandate 6: disclosure in the code paths only

- **The scan.** I scanned the added lines of the 18 non-evidence files and all nine commit messages with main's `packages/spine/pii.py` `non_fictional_pii`, plus my own patterns for account paths, URLs, hostnames/IPs and credential shapes.
  - Code and binding lines: **0 hits**. A separate grep for `/Users/|deepanker|worktrees|/private/tmp|.claude|gmail` on added lines: 0, and in the messages: 0.
  - Commit messages: 9 hits, class `email`, one per commit. Each is the `Co-Authored-By` attribution trailer carrying the vendor's noreply address, the same trailer main's own commits carry. None is a person.
- **Credentials:** no value printed.
  - The guarded sign-ins add only references to the seeded fictional sandbox password constant (`test_session.PW`, pre-existing at `test_session.py:24`): `test_api.py:~512`, `test_sms_help.py:~39`, `test_session.py:141`.
  - New: one fictional fixture password literal inside SQL `crypt(…)` for the matrix's inactive seat (`test_session.py:67`).
- **Identities.** All four replays keep their original author name, email and date (4/4 equal to the originals).
  - `ea89861cb`'s author is an automated coding-agent identity on an example-style domain. It appears as author on **0** commits of main's history today, so landing adds it to main's public history.
  - Every other author and committer is the repository's usual operator identity (948 author commits on main).
  - I have printed no values.

## Mandate 7: what the landing message may and may not claim

**May claim (re-derived above):**
- the 62-file / +4201 −183 delta and its 14 + 4 + 44 split;
- no sealed path or canon touched, and only journeys 1 and 3 bound;
- the four reads carry `require_operator`;
- the matrix is green, and red ×36 on main's product;
- the totality tooth names the four GETs when the product is reverted;
- `RATIFIED_PUBLIC` holds exactly four pairs and `DOCKETED_OPEN` is empty, with the pins refusing my plants;
- the malformed-message tests are red ×10 at main's `session.py` and green at the tip;
- the suite-integrity cure goes red → green;
- web 382/382 and the build exit 0;
- the 18 module runs above;
- the register is prepared and verified in scratch, not applied.

**May NOT claim:**
- E-star, the bypass door, design review of the UI change, CI, combined gates, the full oracle, the stranger-clone reproduction, or behaviour on Python 3.12;
- that the 44 evidence files were reviewed (that is door 4895's charge);
- that the register is applied, or that `test_stranger` is green at the tip;
- that the FD1c and EM-2 re-bind order is settled;
- "four replays with equal patch-ids" as written. Exact `patch-id --stable`: `ea89861cb`, `1d01b02a3` and `ccd8faf91` equal their originals (`8ede6708…`, `2c531b56…`, `808027ba…`). `8e168924f` gives `255e6d42…` against `a77776208`'s `abeb9886…`; they are equal only with `exchange/CHECKER_CHANGES.md` excluded, which is the hunk the maker disclosed dropping.

## BLOCKING

**None.**

## Advisory

- **A1. The tip is red at `test_stranger` until the register is re-bound.**
  - Measured: `FAILED (errors=44)`. The prepared forward diff makes it `OK` in scratch.
  - The landing must carry the hand's application under ruling 194, or the gate goes red. This is by design, not a defect of the code.
- **A2. Stale comments from when the change was only a witness candidate now land as product text:**
  - `test_console_route_guard.py:15` ("_resolved awaits its maker");
  - `:143` ("Product is still red until guarded"), which is false at the tip;
  - `test_journey_1_member_reports.py:4` ("this witness candidate");
  - also the dated `session.py:48` and `escalation_read.py:96–103`, which the maker disclosed.
  - P3.
- **A3. The `DRAFT, not locked` note (`ConsoleShell.tsx:744`) does not say what it marks.**
  - It renders on every shell state, with no anchor.
  - No test pins it (`grep -c DRAFT ConsoleShell.test.tsx` = 0), unlike the Ledger mark (`Ledger.test.tsx:902`).
  - This is a design-door matter.
- **A4. The shell's seat state is never re-observed** (see Mandate 5). After a lapse the masthead still shows a signed-in seat while the panels refuse. It is honest per panel but mixed per screen; the work is disclosed as separate at `ConsoleShell.tsx:76`.
- **A5. Journey 1 imports `qg_refusal_matrix` from the unbound `test_session.py`.** So `check_source` cannot see a weakening of the matrix. This repeats main's precedent with `_resolved`/`_is_gated`; binding it is an instrument change, not this unit's.
- **A6. Smaller items:**
  - The brief's "13 code/test files" is 14.
  - Commit `ccd8faf91`'s message line 20 says "third" where the cure is the second QG-1r commit after the replays (disclosed by the maker, not amended).
  - Inside `SessionRead`, CaseRoom's `seat.at === 'in' ? … : null` (`:912`) can no longer take its null branch.

## Could not verify

- That no test module outside my runs reads the four routes without a session. A static grep of 16 further modules naming those path fragments found only act routes, comments or unrelated `evidence/` paths. Only the full oracle establishes it, and I did not run it.
- The web red at `ea89861cb` (the maker's `18 failed | 364 passed`). The brief named one web run at the tip, so I did not run a ConsoleShell sabotage.
- Python 3.12 behaviour, CI, E-star, the bypass and design doors, and the clone reproduction.
- Whether FD1c's new sessionless GETs keep `with_words`/`with_ids == set()`.
- Whether the operator 401 sentence has a seating under rulings 100 or 147. I found no cite either way.

SAFE

