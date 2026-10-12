## DOOR-ACT0-a (ordinary), worker 4880: the ACT-0 product at `a9294a14`

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file:** I did not write `exchange/session-2026-10-11-claude/act0/DOOR-ACT0-a-ordinary.md`. This harness tells sub-agents not to write report files, and the memory note `libration-subagent-report-files-refused` records the same refusal. Please save this text verbatim.

**Clock:** IST, read from `date`. Start 04:37:07, end 04:56:03.
**Subject:** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/act0-product-4870`, branch `claude/act0-product-4870`, tip `a9294a148fdc7b1eea98232729044e61fd8b5859`. Interpreter Python 3.14.3; CI uses 3.12, so **this is not the same oracle**.
**My container:** `spine-intake-test-pg-4880`, nothing else. Every run was sequential, redirected to a file, followed by `echo "exit=$?"`. Evidence is in `scratchpad/4880/` (`runs/*.txt|.exit|.start`, `prep.py`, `inject_test.py`, `probe_role.py`, `*.mine.diff`).

### 1. The delta
- `git diff --numstat 150d47a7 a9294a14` gives exactly the brief's four lines (`11 2 ARCHITECTURE_MAP.md`, `79 0 enclosure.py`, `14 0 ride_back.py`, `33 12 worker.py`), exit 0.
- `git diff --quiet 150d47a7 a9294a14 -- packages/spine/tests/` → exit 0.
- The witness is 25999 B with sha256 `32163f196525d504b88169e639840daf8380332d3f7231242b5eb0d5d0f0fcd3`, identical at the tip and in `git show 150d47a7:`.
- 150d47a7 is one commit on `a2eed0dfb`: `rev-list --count` gives 1, and its numstat is `463 0` on the witness only.
- I parsed `SEALED` from `tools/session.py` with `ast` (12 entries). Its intersection with the changed files is empty. So is the intersection with the 14 `files` in `tools/stranger_sources.json`.
- `git diff --name-only … -- db/ packages/spine/api/ packages/spine/triage/` printed nothing, so there is no migration and no edit to `handoff.py` or `api/`. `handoff.py:200–206` is untouched, and so is `ride_back._fictional` at :178.
- No canon file is touched. `ARCHITECTURE_MAP.md` is generated and is not on LAW 3's list.

### 2. Red and green (driven by me)
- **Red at 150d47a7** (fresh `git archive` export), exit 1: `Ran 5 tests in 38.660s` / `FAILED (failures=6, errors=1)`. The four assertion lines:
  - E1, line 226: `AssertionError: Tuples differ: ('closed_unverified', 'closed_unverified', 'protect_complete') != ('active', 'work_done', 'protect_complete')`
  - E2, line 269: the same tuple difference.
  - E3, line 328: `AssertionError: False is not true : E3: real flip backend never waited on terminal owner`
  - E4, line 375, three times: `AssertionError: ValueError not raised`
  - Also: P class `ModuleNotFoundError: No module named 'packages.spine.enclosure'` → `SetupBindingDebt: primitive interface unimplemented`. Q01 `ok`.
- **Green at the tip in W**, exit 0: `Ran 8 tests in 37.485s` / `OK`. Eight `... ok` lines: E1–E4, Q01, P01–P03.
- **Sabotages.** Each copy is my own `git archive a9294a14` with one edit, asserted to match exactly once. I compared each hunk with the maker's `sab-*.diff` (copied, not written there) and they are identical. Each turned exactly its own leg red:
  - **σE1** (closable's enclosure replaced by `assert_session_tenant`): E1 only, line 230, `AssertionError: '<card>' unexpectedly found in {…}` → `Ran 8 tests in 36.162s` / `FAILED (failures=1)`.
  - **σE2-narrow** (the recheck's refusal swallowed): E2 only, line 269, the tuple line → `Ran 8 tests in 39.593s` / `FAILED (failures=1)`.
  - **σE3** (` FOR SHARE` dropped): E3 only, line 328 → `Ran 8 tests in 37.482s` / `FAILED (failures=1)`.
  - **σE4** (the tenant assertion removed from `require_enclosure`): E4 ×3 only, line 375, `ValueError not raised` → `Ran 8 tests in 35.548s` / `FAILED (failures=3)`.

### 3. The plan's rules, against the bytes
- **Rule 1 (tenant first, through the one guard).** `enclosure.py:65` calls `tenancy.assert_session_tenant` before any campus read. It is not a private copy, and `test_tenancy_guard` (which scans `packages/spine/*.py` outside `tests/`, test_tenancy_guard.py:696–698) is green.
- **Rule 2 (unknown declarations refuse).** `:66–71` raise `DeclarationError` before the read. `closable` does not catch it (ride_back.py:506–511), so a caller's mistake is not hidden.
- **Rule 3 (database only).** `:75–76` read `spine.tenants.synthetic`. The signature takes no flag.
- **Rule 4 (`synthetic is True`).** `:78` refuses `None` and `False` alike.
- **Rule 7 (refuse first, names only).** closable refuses before its card query (ride_back.py:506–512). The terminal refuses before `commit_action`, inside a transaction that rolls back (worker.py:1612–1621). The sentence is `"{capability} ({purpose}): {code}"` (`:56`), and the hold carries `exc.code` only (worker.py:1632–1634).
- **§2.** Nothing falls back: a missing row refuses. No body flag exists. No real-campus capability is declared (`:23–25`, `:38–43`), so nothing is promoted.
- **Production role** (the maker's open item 4, now established). `probe_role.py` ran under `SET ROLE spine_app` (`rolsuper=False, rolbypassrls=False`). Fictional `terminal_commit` was admitted, holding `RowShareLock`, and a second backend's flip hit `LockNotAvailable` under a 300 ms `lock_timeout`, so it waited. Non-fictional select and commit both raised `EnclosureRefused code=not_fictional`. A foreign context raised the guard's `ValueError`. Exit 0.

**Does closable's `{}` hide a refusal from anyone who should see it?** I judged this from the bytes:
- **A campus that was never fictional.** No ask can be approved there: `approve` checks the enclosure first and the console returns 409 `not_fictional` (console_api.py:3410–3423). So no ask lapses, and the guard in closable changes nothing anyone can observe.
- **A campus flipped after an ask lapsed** (E1's story):
  - Each beat's log line (`_log_beat`, worker.py:2304–2315) carries the existing `emergency_handoff: HandoffRefused: This handoff unit serves the fictional enclosure only.` and `terminal: {"resolved": 0, "returned": 0, "held": []}`. The card is not named.
  - The card's holds read (console_api.py:1398 → `ride_back.holds_rows`, ride_back.py:442–457) shows its newest ask as `lapsed`.
  - An attestation is refused, naming the lapsed ask (ride_back.py:466–469). A fresh ask is refused `not_fictional`.
  - The card stays `(active, work_done, protect_complete)`. That is truthful and fail-closed, and nothing happens to it.
  - Only in the race beat (E2) does the terminal name `enclosure`/`not_fictional`, and only once; on the next beat closable refuses silently.
- **J-4's recovery view** (the console health read) and every other API, console or web surface read no terminal `held` at all, before or after this change. `git grep` over `packages/spine/api`, `console` and `web/src` found no reader. So there is no regression there.
- **Verdict.** This is an honest state, not a false one. The operator can only decode it indirectly, by trying an act. On main the same card would be closed `closed_unverified`, which is exactly the defect E1 names. I rate it advisory (A1), not blocking.

**Is the new `enclosure` layer reachable?** Only through the beat's return and `_log_beat`. On main, no code outside tests consumes the terminal's `held` or `layer` (the producers are worker.py:1557 and :1651; `handoff.py`'s `held` is a different dict).

### 4. The outer transaction
- **Before, by the bytes, nothing in a move's scope ran after `commit_action` committed:**
  - The export runs before all moves (worker.py:1559–1572).
  - The checkpoint walk is the payload, called inside `commit_action`'s transaction before `_write` and the staging INSERT (apply.py:334–342).
  - `_seal` (fold and anchor) runs after the loop, outside both transactions (worker.py:1660–1666).
  - So the brief's premise does not arise in today's code. The connection is autocommit (worker.py:394).
- **After:**
  - For seal_proof, reterminalize and reopen_verdict_error, BEGIN…COMMIT becomes BEGIN, SAVEPOINT, RELEASE, COMMIT. That is behaviour-neutral.
  - For close_unverified, the enclosure read and the move now commit together under the row lock.
- **Injected** (`inject_test.py` subclasses the witness fixture; copies `inj150` and `injtip`; both runs `Ran 2 tests` / `OK`):
  - **(a) `RuntimeError` raised after the real `commit_action` returns, on the close.**
    - At 150d47a7, beat 1: the card is `closed_unverified` and `verification.unobtainable` is staged, yet the terminal reports `held:[{layer: seal, detail: "RuntimeError: …"}]` with no `closed`. Beat 2: `held: []`, still no `closed`, and the seal is folded into `spine.events`. The close happened, but no beat ever counted it, and the beat that made it reported a hold.
    - At the tip, beat 1: the card stays `active/work_done`, nothing is staged, and the same `seal` hold appears. Beat 2: `"closed": 1`, the card is closed, and there is exactly one `verification.unobtainable` event.
  - **(b) `RuntimeError` inside `_checkpoint_over`:** identical before and after. Beat 1 holds at `seal` with nothing staged; beat 2 gives `"closed": 1`.
- **Verdict:** a correction, not a regression. No half state is visible, and the next beat retries cleanly.
- **`test_terminal_organ`: `Ran 28 tests in 25.471s` / `OK`.**
  - It covers: the seal_proof failure inside `commit_action` (`_Unsealable` → `seal`, :575–608); guard holds (:393–412, :877–902, :1060–1084); reopen_verdict_error's verdict hold (:1334–1350); and `_seal` failing after the seals (:654).
  - It has **zero** matches for `close_unverified|closable`, and no test of a failure after `commit_action`; no such step exists in the code.

### 5. Neighbours on W (`SPINE_TEST_WORKER=4880`, `PYTHONDONTWRITEBYTECODE=1`; every exit 0)

| Module | Result line |
|---|---|
| test_activation_enclosure | `Ran 8 tests in 37.485s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 16.853s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 37.717s` / `OK` |
| test_archmap | `Ran 13 tests in 5.313s` / `OK` |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| test_terminal_organ | `Ran 28 tests in 25.471s` / `OK` |
| test_verification | `Ran 47 tests in 195.385s` / `OK` |
| test_living_loop | `Ran 20 tests in 35.471s` / `OK` |
| test_cascade_wire | `Ran 11 tests in 16.085s` / `OK` |
| test_console_route_guard | `Ran 9 tests in 0.025s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 19.433s` / `OK` |
| test_journey_2_operator_accepts | `Ran 1 test in 19.165s` / `OK` |
| test_journey_3_recipient_guided | `Ran 1 test in 28.127s` / `OK` |
| test_journey_4_maintainer_recovers | `Ran 1 test in 27.071s` / `OK` |
| test_journey_5_verifier_establishes | `Ran 1 test in 21.507s` / `OK` |
| test_third_party_verifier | `Ran 26 tests in 34.915s` / `OK` |

- No module is red, so I needed no export of main.
- No run printed a skip or an expected failure. The only grep hit for "skipped" was the name of test_suite_integrity's own test, which passed.

### 6. Disclosure
- I scanned the 137 added lines and the four commit messages with main's `pii.py`; it is unchanged on this branch (`git diff --quiet a2eed0dfb a9294a14 -- packages/spine/pii.py` exit 0). I also scanned for account paths, URLs, hostnames and credential shapes.
- Added lines: nothing on any pattern.
- Commit messages: one email class and one hostname class, both the standard `Co-Authored-By` attribution trailer, ×4.
- The commit author identity is the repository owner's configured git identity, the same as 16 of main's last 20 commits (`git log -20 --format=%ae a2eed0dfb`). It is not a new disclosure.
- The map is a true regeneration: `python3 tools/archmap.py` to scratch, then `cmp` with the committed file, gives exit 0. The diff is the header (`99 modules · 498 public symbols`), the `enclosure.py` section, `164 files`/`155` and `test_activation_enclosure.py`. The commit after the regeneration (`a9294a14`) is 5 comment lines in `worker.py`.

### 7. Facts the landing message may claim (each re-derived above)
- The four-line numstat.
- The witness is unchanged (size and sha above).
- Red at 150d47a7 is `FAILED (failures=6, errors=1)` over 5 tests; green at the tip is 8 tests `OK`. Claim the counts, not the seconds.
- σE1, σE2-narrow, σE3 and σE4 each turned exactly their own leg red.
- The map is byte-equal (99 modules · 498 symbols).
- The sixteen rows in §5 are green on Python 3.14.3 at the tip only.
- `spine_app` admits the `FOR SHARE` and the flip waits.

It may **not** claim:
- that ACT-0 is complete (A4);
- a single implementation of the campus reading (A3);
- that a handoff writer "waits out one close" (A2);
- that each commit is green (A5);
- that CI or Python 3.12 has passed.

## BLOCKING
**None.**

## Advisory
- **A1. A non-fictional campus's lapsed card stalls silently at the terminal.**
  - closable's `{}` (ride_back.py:510–511) means the beat names neither the card nor the reason. The operator learns it only by attempting an attestation (refused: "lapsed") or a new ask (refused: `not_fictional`).
  - It is honest and fail-closed, and plan §3 gives "what a person sees" to the deferred inventory.
  - Suggested cure, witnessed red-first: a terminal key that appears only when non-zero (the way `recalled` does), naming the campus-level refusal.
- **A2. The `ponytail` comment at worker.py:1607–1611 overstates waiting.**
  - Handoff writers set `lock_timeout = '250ms'` (handoff.py:212) before their tenant-row `FOR UPDATE` (:277, :313).
  - On a fictional campus, an operator's ratify or revoke that races a close longer than 250 ms is refused 55P03. The console turns that into 503 `temporarily_unavailable`, "Read or replay this request identifier" (console_api.py:3530–3536, :3551). That is honest and replayable, but it is not "waits out". The lock span is unmeasured.
- **A3. `enclosure.py:1–2` overclaims.** It says "one reading … for every capability that serves the fictional campus only", but `ride_back._fictional` (:178–183) and `handoff._fictional` (:200–206) are still separate readings. The plan §6.1 wrappers were declined, as the maker's report §7 discloses.
- **A4. ACT-0 is partial.** Plan §4, §6.2 and §8.10's inventory, generator, sheet, words and ledger rows are not built (enclosure.py:23–25 says so). The landing's scope sentence should say "the enclosure and its first capability".
- **A5. The intermediate commits are red.**
  - At 150d47a7, `archmap.py --check` exits 1 ("differs from regeneration at line 989", my run), and the witness is red.
  - At f4ddf868 the witness gives `FAILED (failures=2)`, and at c0008258 test_archmap fails F1. Both are the maker's runs, not mine.
  - Land as one unit.
- **A6. The witness comment at test_activation_enclosure.py:322–323 ("no concurrent SQL") is inaccurate.** The poll's `self._q` runs on `self.conn` (test_verification.py:1385–1388), the owner's own connection, inside its open transaction. The verdict stands, which confirms the maker's concern 2. Only a later witness edit can fix the prose.
- **A7. Journey 4 writes bytecode despite `PYTHONDONTWRITEBYTECODE=1`.** My W run of it left 13 ignored `__pycache__` directories (70 `.pyc` files, born 04:49:41–42). I removed exactly those, and `git status --porcelain --ignored` is now empty. A future door working in a shared worktree should expect this.
- **A8. None of the four commits carries `Landing-Basis:`.** Each ends with `Claude-Session` and `Co-Authored-By`. The landing commit must carry it.

## Could not verify
- **Not run:** CI, Python 3.12, the full oracle (the walls forbid it), and modules outside the named list.
- **Deadlock, not established.** The terminal takes the tenant row `FOR SHARE` and then the card row `FOR NO KEY UPDATE`. I did not establish whether any writer takes a card row first and then the tenant row. The tenant-row writers I found are handoff.py:277/:313, 0127 :495, :600, :1181, :1276, :1347, and `_mark_beat`. If such a writer exists, PostgreSQL aborts one side; on the terminal's side that lands as a `seal` hold (worker.py:1641–1643) and is retried on the next beat.
- **The lock span's duration** (an openssl walk inside the lock) is unmeasured.
- **Not run by me:** `evals/check_landing.py` (not named in the brief); the maker's E2-literal and E1-crude sabotages; the maker's intermediate-commit runs.

SAFE
