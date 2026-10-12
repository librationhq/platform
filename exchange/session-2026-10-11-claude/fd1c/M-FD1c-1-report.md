# M-FD1c-1 — reporting without JavaScript, the Python and migration half (worker 4855)

*Disclosure by the hand: the maker returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

---

# M-FD1c-1: reporting without JavaScript, Python and migration half (maker 4855)

**I did not write the report file.** This harness does not let a sub-agent write report `.md` files, so the full report is here as text. Please save it verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/fd1c/M-FD1c-1-report.md`.

**Outcome.** All six allowed modules pass on the final tree. A person on a fictional campus can now open `/report`, send their words with a plain form POST, and get an honest receipt. Sending the same words again does not create a second report. Sending changed words after the commit gets a 409 that shows the first receipt.

**Three things block or matter at landing:**
- **`test_stranger` will fail until the register is re-bound.** I edited journey 1, which `tools/stranger_sources.json` pins by hash. Re-binding the register waits on the founder (ruling 194). This was established by reading; I did not run `test_stranger`.
- **I committed the cures in a different order from the brief: C, B, A, D, E.** On commit 1 the native POST already returns 503 because no campus is bound and the table does not exist. A red there would not point at the `disposition` defect, so I showed Cure A's red after C and B instead.
- **Two intermediate commits have a safety defect.** In `0227152ce` and `d9d863c3d`, the bound campus's pages show no 911 line. `68c3b0ca8` fixes it.

Clock: started 03:04 IST and finished 03:39 IST on 2026-10-11 (read with `date`).

## Base, worktree and branch
- Tip I built on: `git -C "/Users/deepankerseth/Work/Libration AI Platform" rev-parse main` printed `a2eed0dfb42a3416b5ef437168285d245d555c81`. It printed the same value again at the end.
- Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-4855`. Creating it printed "HEAD is now at a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)".
- Branch: `claude/fd1c-python-4855`.
- **Not pushed, as the brief says.** The local tip is `68c3b0ca8dfebfaca12abed6e540073e7f492d03`. `@{u}` prints "fatal: no upstream configured". The worktree is clean.
- Source branch: FD1c HEAD is `afb178b537779feb751dd827b3aa36538cd56d9c`.

## Commits, oldest first, with numstat (added, deleted, path)

**1. `1167bc1e1` — the four Python paths, byte for byte from FD1c**
- 33 / 0 — `packages/spine/api/app.py`
- 441 / 0 — `packages/spine/api/member_front_door.py`
- 16 / 3 — `packages/spine/intake/damper.py`
- 765 / 0 — `packages/spine/intake/web_attempts.py`

**2. `4f1e60bf9` — Cure C: migration 0129 (provisional number), tenancy guard, map**
- 67 / 5 — `ARCHITECTURE_MAP.md`
- 5 / 1 — `db/apply_harness.py`
- 166 / 0 — `db/migrations/0129_member_web_attempts.sql`
- 5 / 0 — `packages/spine/intake/web_attempts.py`
- 34 / 2 — `packages/spine/tests/test_migrations.py`

**3. `0227152ce` — Cure B: synthetic-only binding at startup**
- 3 / 2 — `ARCHITECTURE_MAP.md`
- 92 / 10 — `packages/spine/api/app.py`
- 197 / 0 — `packages/spine/tests/test_fd1c_native_gate.py`

**4. `d9d863c3d` — Cure A: read `disposition`, plus families 1, 4, 6, 7 and 12**
- 1 / 1 — `packages/spine/intake/web_attempts.py`
- 219 / 4 — `packages/spine/tests/test_fd1c_native_gate.py`

**5. `45585ad83` — Cure D: the sessionless census**
- 17 / 2 — `packages/spine/tests/test_journey_1_member_reports.py`

**6. `68c3b0ca8` — Cure E: `tel:` links, the DRAFT mark, labels on the 409**
- 5 / 5 — `ARCHITECTURE_MAP.md`
- 1 / 1 — `packages/spine/api/app.py`
- 47 / 44 — `packages/spine/api/member_front_door.py`
- 48 / 0 — `packages/spine/tests/test_fd1c_native_gate.py`

Every commit body carries its red and green result lines, and ends with `Claude-Session: libration-phase-1-784211` followed by `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Touched files at the final tree

Columns: sha256 (first 16 hex), line count, path.

| sha256 (16) | lines | path |
|---|---|---|
| `2287065980469fd0` | 1681 | `ARCHITECTURE_MAP.md` |
| `734fa7eed721f3de` | 2602 | `db/apply_harness.py` |
| `023637ec4590e43e` | 166 | `db/migrations/0129_member_web_attempts.sql` |
| `b29ee15c4978c4b8` | 1785 | `packages/spine/api/app.py` |
| `dd910b761a028588` | 444 | `packages/spine/api/member_front_door.py` |
| `c6bb4756dfc72c92` | 1422 | `packages/spine/intake/damper.py` |
| `63e0fbeeadf379bb` | 770 | `packages/spine/intake/web_attempts.py` |
| `73c84dda971e798d` | 460 | `packages/spine/tests/test_fd1c_native_gate.py` |
| `288dffad88fc25e2` | 838 | `packages/spine/tests/test_journey_1_member_reports.py` |
| `26acf301d44e28eb` | 2000 | `packages/spine/tests/test_migrations.py` |

- `damper.py` is still FD1c's blob `4cd94913db3b`.
- Total change from main to the final tree: +1696 / −14 across 10 files.

## Commands and their verbatim result lines

**How the tests were run.**
- Command: `SPINE_TEST_WORKER=4855 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.<module>`.
- It runs through a script in my scratch folder, `<scratchpad>/4855/run.sh`. The script saves the output to a file and prints the exit status on its own line, so no pipe hides it.
- `-P` stops Python putting the session checkout on the path. I checked that imports resolve to my worktree and that the container is `spine-intake-test-pg-4855` on port 10356.
- Local Python is 3.14.3. CI uses 3.12, so this is not the same oracle.

**Composition (commit 1)**
- `git cat-file` blob ids at `afb178b5`, and `git hash-object` of my copies, matched:
  - `web_attempts.py` b9be35f3f623…
  - `member_front_door.py` a3317ae7be86…
  - `app.py` 208b35c4c0f7…
  - `damper.py` 4cd94913db3b…
- `git diff --numstat a2eed0dfb afb178b5 -- <the four paths>`: 33 0 / 441 0 / 16 3 / 765 0.
- `python3 -m py_compile` on the four files: exit 0.

**Cure C**
- Reds:
  - `test_archmap` on commit 1:
    - "Ran 13 tests in 6.364s" / "FAILED (failures=1)"
    - committed "**98 modules · 495 public symbols**", generated "**100 modules · 542 public symbols**"
  - `test_tenancy_guard` on commit 1:
    - "Ran 11 tests in 18.368s" / "FAILED (failures=1)"
    - "AssertionError: Lists differ: [] != ['packages/spine/intake/web_attempts.py']"
  - `test_migrations` with the bare draft copied in as 0129:
    - "Ran 10 tests in 0.659s" / "FAILED (failures=3)"
    - L3: "'INSERT INTO spine.schema_migrations' not found"
    - L6: "Lists differ: ['GRANT', 'CREATE ROLE', 'GRANT', 'GRANT', 'GRANT', 'GRANT', 'GRANT', 'GRANT'] != []"
    - "AssertionError: 107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved"
- Independent measurement with the lint's own functions: "129 107 65", and 0129's shapes are `['GRANT', 'CREATE ROLE', 'GRANT', 'GRANT', 'GRANT', 'GRANT', 'GRANT', 'GRANT']`.
- Greens:
  - `test_migrations`: "Ran 10 tests in 0.403s" / "OK"
  - `test_archmap`: "Ran 13 tests in 5.062s" / "OK"
  - `test_tenancy_guard`: "Ran 11 tests in 16.929s" / "OK"
  - `tools/archmap.py --check`: "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration"
- The apply harness, run from a scratch copy:
  - The copy's only change is `CONTAINER = "spine-scratch-pg-4855"` (`diff`: one line at 109). Migrations are reached through a symlink.
  - Result lines: "harness exit=0", "• applied 0129_member_web_attempts.sql · sha reconciled 023637ec4590…", "db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL".

**Cure B**
- Red: "Ran 1 test in 16.047s" / "FAILED (failures=1)" / "AssertionError: unexpectedly None : the synthetic campus was not bound at startup".
- Green: "Ran 1 test in 18.766s" / "OK". The log line was "native member reporting stays closed: ValueError('FD1C_NOT_SYNTHETIC')".
- Sabotage: I reduced the check to `if row is None:` and got "Ran 1 test in 16.612s" / "FAILED (failures=1)". The non-synthetic campus was bound. I restored the file (`cmp` exit 0).
- `test_archmap`: "Ran 13 tests in 5.576s" / "OK".
- `test_suite_integrity`: "Ran 6 tests in 38.032s" / "OK".

**Cure A**
- First red: "Ran 7 tests in 16.844s" / "FAILED (failures=4, errors=1)". The error was a KeyError in my own test. I changed it to fail cleanly, then: "Ran 7 tests in 16.993s" / "FAILED (failures=5)".
- After the one-line cure: "Ran 7 tests in 16.817s" / "FAILED (failures=3)".
  - The cause was in my test, not the product. The damper queues the third identical body sent within a minute (`BURST["identical_tolerance"]` = 2), so receipts read "queued".
  - I made the default words differ per attempt. Then: "Ran 7 tests in 17.173s" / "OK".
- Re-red with the final witnesses and the old `status` line put back: "Ran 7 tests in 16.892s" / "FAILED (failures=5)". The failures are families 1, 6, 7 (both tests) and 12, each "503 != 303". Family 4 and the binding test pass there.
- Sabotage of the post-commit guard (`if earned is None: raise` changed to `raise`): "Ran 1 test in 16.428s" / "FAILED (failures=1)" / "AssertionError: Tuples differ: (503, None) != (303, '/report/attempts/2bf6fda7-…/receipt')". Restored.

**Cure D**
- Red: "Ran 1 test in 18.753s" / "FAILED (failures=1)". The message listed the five routes "Items in the first set but not the second: 'POST /report/attempts/{attempt}/submissions' 'GET /report/attempts/{attempt}/form' 'GET /report/attempts/{attempt}/receipt' 'GET /emergency-help' 'GET /report'".
- Green: "Ran 1 test in 21.105s" / "OK".

**Cure E**
- Red: "Ran 1 test in 16.602s" / "FAILED (failures=7)". Six pages failed with "href='tel:911'" not found; on the bound campus the help header was empty. The receipt's word set lacked 'DRAFT — not seated'.
- Green: "Ran 8 tests in 17.836s" / "OK".
- Map: the check first said "differs from regeneration at line 1677" because two route line numbers moved. After regeneration: "byte-equal".

**Final tree `68c3b0ca8`**
- `test_fd1c_native_gate`: "Ran 8 tests in 18.117s" / "OK"
- `test_journey_1_member_reports`: "Ran 1 test in 20.809s" / "OK"
- `test_tenancy_guard`: "Ran 11 tests in 17.726s" / "OK"
- `test_suite_integrity`: "Ran 6 tests in 36.374s" / "OK"
- `test_migrations`: "Ran 10 tests in 0.429s" / "OK"
- `test_archmap`: "Ran 13 tests in 5.289s" / "OK"
- Native module and journey 1 in one process, both orders, to check that the process-wide binding does not leak: "Ran 9 tests in 37.512s" / "OK" and "Ran 9 tests in 36.232s" / "OK".
- `docker ps -a | grep 4855`: no container (grep exit 1). Every run removed its container. I never touched the other workers' containers (`-732`, `-1019`).

## What each cure does

**Cure A** — one line in `web_attempts.submit`: it now reads `actual.get("disposition")` instead of `status`.

**Cure B** — I replaced FD1c's `bind_member_web_context`, which nothing called, with `bind_fictional_member_web(tenant_id, origin)` in `api/app.py`.
- It refuses with `FD1C_NOT_SYNTHETIC` unless `spine.tenants.synthetic` is true. That column is defined at `0001:37`; 0127's `eh_synthetic` (`:455`, `:496`) keeps the same boundary.
- **Your pointer to 0120 was off.** It never mentions the column (`grep -c` gives 0).
- Removing the old seam is deliberate: the only way to open the front door now checks the campus first.
- Startup (`app.router.lifespan_context`) calls the binding when `SPINE_MEMBER_WEB_ORIGIN` is set. A refusal is logged and the routes stay on their 503 page.
- What it binds, all fictional:
  - two retention clocks per start, expiring in 30 days;
  - a profile with policy `fictional-fd1c-control-v2`;
  - a cap of 1000 live attempts;
  - `key_id` `fictional-v2`, with a key from `secrets.token_bytes(32)` and a generation from `uuid4`;
  - a read owner limited to its own generation;
  - cleanup and worker-ready owners that return True.
- A `ponytail:` docstring names every ceiling and the upgrade at real activation.

**Cure C**
- The migration body is the draft's lines 6–139 unchanged (`diff` exit 0). Only the header is new, plus the L3 self-record.
- `ALLOWED_WEAKENINGS["0129"] = ["GRANT", "CREATE ROLE"] + ["GRANT"] * 6`.
- The two corpus anchors moved: ALWAYS from 106 to 107, ENABLE RLS from 64 to 65. Dated lines were appended in the three places the test names.
- Harness step 4b now asks `pg_roles` about `spine_member_web_cleanup` (not SUPERUSER, not BYPASSRLS).
- `close_source_mapping` now calls `assert_session_tenant(cur, tenant_id)`, the same pattern as `damper.py:1266`. There is no EXEMPT entry.
- The map was regenerated.

**Cure D**
- Added the five routes to `SESSIONLESS`, with a comment on what each gives a holder of a member's ids.
- Added `ids["attempt"]` (her report id). Without it the census loop raises KeyError on `{attempt}`.
- The register file is untouched.

**Cure E**
- One fixed fictional help block in FD-1 web's words: `tel:911`, `tel:555-0199` "555-0199 (demo)", and `tel:555-0100` "555-0100 (demo)".
- "DRAFT — not seated" appears in the help section and at the end of `<main>` on every page.
- The 409 uses the form's labels.
- I removed the `safety_help` field and the context plumbing that existed only to carry it.
- The receipt's words are unchanged and the witness pins them as an exact set.

## Witnesses — `packages/spine/tests/test_fd1c_native_gate.py` (8 tests)

All of these run through the app's own routes over https, with Origin set to `https://meridian-ridge.example.edu`. The data is fictional (`example.edu`).

- **Binding:**
  - A campus not marked synthetic gets no binding, a 503, no form, no cookie and no attempt row.
  - The synthetic campus gets 303, then the form, and an ISSUED row.
- **Family 1:**
  - The cookie is Secure, HttpOnly and SameSite=lax, scoped to the attempt's own path.
  - The form has no script: a POST form, a `content_text` textarea, labels and an anti-forgery token.
  - The POST gives 303 to the receipt, which says "initially admitted".
  - One report (member_web, unverified), one card, and the attempt COMMITTED.
- **Family 7 (two tests):**
  - A response that is never read, then the receipt.
  - The same body again goes to the same receipt.
  - Changed words get a 409 that shows them read-only, with no form and with the receipt link.
  - The producer ran once.
  - A fault after commit (closing the connection raises) still gives 303.
- **Family 4:**
  - Two attempts give two cookies on two paths, and both are kept.
  - Attempt A's cookie at B's form gets 503; B's own cookie gets 200.
- **Family 6:**
  - Empty words, or a bad date, give a 422 with the words refilled and escaped and the same token.
  - Words over 20,000 characters give a 422 that does not echo them and says so.
  - Nothing is stored until the corrected POST.
- **Family 12:**
  - A missing attempt's receipt gets a 503 "Receipt cannot be confirmed", and the id is not echoed.
  - Another attempt's receipt with the wrong cookie gets the same status and the same bytes.
  - With the source clock paused: "The current resolution cannot be confirmed.", and no report id, words, contact or secret.
- **Words:**
  - Every page — help, form, 422, 503, receipt, 409 — carries the three `tel:` links and the mark in both regions.
  - The receipt's words are an exact set.

## Asked but not done, and why
1. **Cure order and the commit-1 red.** Covered in the summary: families 1 and 7 were shown red on `0227152ce`, not on commit 1.
2. **I did not run the apply harness in place.** It hard-codes container `spine-scratch-pg` and removes it first, which could remove another worker's container. I ran a copy whose only change is the container name.
3. **No report file and no push.** The harness rule forbids the file; the brief forbids the push.
4. **Browser and assistive-technology families were not attempted.** These are family 1's scripts-off rendering half, family 11 and family 13. Families 2, 3, 5, 8, 9 and 10 have no witness either.
5. **The brief's wording for families 6 and 12 differs from FD1c's behaviour.**
   - Over-long words are not refilled; this is FD1c's design and the page says so.
   - A missing attempt gets the 503 page "Receipt cannot be confirmed". The sentence "The current resolution cannot be confirmed." appears only for a committed attempt whose source is out of scope.
6. **I did not run the damper, worker or drain modules, nor `test_stranger`.** They are not on the allowed list.
7. **One change goes slightly beyond the brief.** I edited `db/apply_harness.py`, which is not sealed. L6's own failure message demands a re-witness in the harness for a `CREATE ROLE`.

## Defects in the composed source beyond the named one
- **Empty help.** The context's `safety_help` accepted `()`, because `all([])` is True. With it, every native page on a bound campus had no 911 line. My Cure B passed `()`, so `0227152ce` and `d9d863c3d` show this; `68c3b0ca8` fixes it.
- **The 409 labelled fields by their internal keys** ("content_text"), and its `<label>`s were not tied to the read-only textareas. Fixed in E.
- **Anyone can close reporting for the campus by requesting `/report` (not fixed).**
  - The issuance cap counts abandoned ISSUED attempts against a clock shared by the whole profile, and no attempt expires on its own.
  - `GET /report` needs no authentication and writes a row, so about 1000 requests close reporting until the clock expires. Crawlers and link prefetchers add to this.
- **Legacy intake depends on the web authority (by reading, not run, not fixed).** `submit_report` now enters `ordinary_receipt_transaction(conn, drain=True)`. After `Authority.stop_and_wait()`, or during `rollback_and_wait()`, `drain_operation()` raises Unavailable. That would make every `/api/reports` and SMS submission fail too.
- **Demo numbers on an unbound deployment (not fixed).** When no campus is bound, the native help and 503 pages still show the "(demo)" numbers. FD1c did this before, and main's SPA does it today. Ruling 201's "cannot render on a real campus" is not enforced on these pages.

## Open concerns
- `test_stranger` will fail until the register is re-bound (see summary). Its four `check_source()` calls are at lines 344, 387, 428 and 474. Journey 1's hash moves from `65c7ab56d8c6…` to `288dffad88fc…`.
- **Commit 1 does not run on its own.** Its drain reads a table that does not exist yet. Together with the help gap in `0227152ce` and `d9d863c3d`, this matters for bisecting.
- **Collision with STORE.** If STORE's 0129 lands first, rename this migration to 0130, change the self-record literal and the `ALLOWED_WEAKENINGS` key, and re-measure the two anchors.
- **Each drained row now runs `link_ordinary_receipt`.** That is a SELECT … FOR UPDATE on `member_web_attempts` inside the drain transaction. Nothing I ran covers queue lineage; the full oracle must.
- **Other ceilings of the fictional binding:**
  - The startup hook replaces the router's lifespan outright. None existed before (`git grep on_event|lifespan` found none in `packages/spine`), but a later one would be silently overwritten.
  - The binding is process-wide. My test resets it in place with `AUTHORITY.__init__()`, which is test-only.
  - Clock rows are never retired.
  - A restart loses every earlier receipt.
  - No cleanup scheduler runs.
- `ARCHITECTURE_MAP.md` lists the five native routes under "Could not read", because `install()` registers them on a target passed in.
- A direct load of `/emergency-help` now serves the native page instead of the SPA. The FD-1 web landing has to reconcile this.

## Revert
- **Before landing:** main is untouched. Removing the worktree and deleting the branch is the owner's decision, and destructive:
  - `git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree remove "/Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-4855"`
  - `git -C "/Users/deepankerseth/Work/Libration AI Platform" branch -D claude/fd1c-python-4855`
- **After a landing that keeps these commits:** `git revert --no-edit a2eed0dfb..68c3b0ca8` (reverts the six commits, newest first). If the landing squashes them, revert the squash commit instead.

**Walls held.** I opened no walled path, read no vault, and used only fictional data. I edited no sealed file and wrote nothing in the session checkout. Scratch files are only under `<scratchpad>/4855/`.

**Cost.** I did not measure tokens; the harness has the figure.
