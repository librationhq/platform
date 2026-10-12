# DOOR FD1c-c, ruling 123's second door: worker 4899

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Subject.** Branch `claude/fd1c-python-4855` in worktree W `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-4855`. The tip is `3cc18d0e4c5aec67a3a9468c0d0cc8b5f32b3bcd` (`git rev-parse HEAD`). It sits eight commits above main `a2eed0dfb` and changes 10 paths, 2318 insertions and 14 deletions (`git diff --stat main...HEAD`). I built none of it. I read the git objects and exports made by `git archive` (exchange, crucible, evidence and sheets left out) into `<scratchpad>/4899/`. The tests ran on W. Clock: 05:40 IST 2026-10-11, read with `date`.

**The question (`exchange/RULINGS_2026-09-30.md:15`):** does this change "bind unreviewed bytes or weaken the instrument?"

## Answer: NO

### Bind unreviewed bytes

**(a) The four composed paths.**
- The source is `codex/fd1c-native-reporting-20261005` at `afb178b537779feb751dd827b3aa36538cd56d9c`. The `1167bc1e1` commit message names it, and so does INV-F:18.
- Blob ids are identical at afb178b5 and at 1167bc1e1, checked with `git rev-parse <sha>:<path>`:
  - `web_attempts.py` b9be35f3f623…
  - `member_front_door.py` a3317ae7be86…
  - `app.py` 208b35c4c0f7…
  - `damper.py` 4cd94913db3b…
- sha256 at 1167bc1e1 (`git show | shasum -a 256`), compared with the tip:
  - `web_attempts.py`: 4c26f34d…ab61, then 0f15cd99…4a94 at the tip.
  - `member_front_door.py`: 2e0a40ac…95b9, then dd910b76…a506.
  - `app.py`: 6be79fb3…4e0a, then 6aee145c…ec2.
  - `damper.py`: c6bb4756…87d7, **the same at the tip**.
- Changes after composition (`git log 1167bc1e1..3cc18d0e4 -- <path>`, and numstat):
  - `web_attempts.py` +51/−14: commits 4f1e60bf9, d9d863c3d, c20a48f25, 3cc18d0e4.
  - `member_front_door.py` +47/−44: commit 68c3b0ca8.
  - `app.py` +107/−10: commits 0227152ce, 68c3b0ca8, c20a48f25.
  - `damper.py`: none.
- **Earlier doors of record.** These are on C, `claude/checkpoint-continuation-20260923`, under `exchange/session-prepared-2026-09-25/doors/`:
  - `CODEX-FD1C-R3-PRODUCT-REPAIR-INDEPENDENT-DOOR-2026-10-05.md:13-22` pins afb178b5. Its digests for web_attempts, damper and member_front_door are exactly the three above. Verdict (`:7`): "SOURCE READY … this is not product acceptance."
  - `CODEX-FD1C-PRODUCT-SOURCE-INDEPENDENT-DOOR-2026-10-05.md:55` pins `app.py` 6be79fb3…, the same as 1167bc1e1. That door's verdict (`:5`) is "SOURCE CORRECTIONS REQUIRED" at 6afb6538. Its findings F1–F3 (`:24-38`) are about the drain and `submit`, not app.py. app.py did not change between 6afb6538 and afb178b5 (equal digest).
  - Both are source-only Codex reviews; no door executed anything. INV-F:36 records that none of the 13 FD1c doors named the `status`/`disposition` defect.
  - **Plainly:** the composed bytes have source-scope review of record and no behaviour acceptance. Every byte changed after 1167bc1e1, the migration header, the self-record row and the tests are reviewed only by this branch's doors.

**(b) The synthetic-only binding** (`packages/spine/api/app.py:1668-1753` at the tip).
- It refuses with `FD1C_NOT_SYNTHETIC` unless `spine.tenants.synthetic` is true (`:1702-1706`). That column defaults to false (`db/migrations/0001_tenants_and_rls.sql:37`), so it fails closed.
- Everything it binds is fictional by class:
  - a policy label constant (`:1668`);
  - a 30-day clock literal (`:1715`);
  - a cap and a window as integer literals (`:1736-1737`);
  - a key-id label (`:1738`);
  - a per-process random key, `secrets.token_bytes(32)` (`:1739`), so no key value is in the tree;
  - a per-process `uuid4` generation (`:1738`);
  - in-process owner functions (`:1722-1753`).
- None of them pins an artifact outside the tree. It reads only `SPINE_TENANT_ID`, which main already uses (`:425` and others), and the new `SPINE_MEMBER_WEB_ORIGIN` (`:1760`).
- The one outside name is prose: "FD1c HANDOFF.md" (`:1682`). That file exists only at `afb178b53:exchange/fd1c-native-reporting-20261005/HANDOFF.md`, not at the tip (`git ls-tree` printed nothing). See advisory A5.

**(c) Provisional numbers.**
- `exchange/PROVISIONAL_SETTINGS.md` on main carries the ruling-209 line at `:26`. A grep for `0129|3600|member.web|fd1c|issued|attempt` finds no FD1c row.
- The branch does not touch that file (it is not in `git diff --name-only main 3cc18d0e4`).
- So the 3600 s window, the 1000 cap and the 30-day clocks are **not registered**.
- None of them is presented as ratified. `app.py:1689` reads "a fictional provisional number". The migration's header reads "THE NUMBER IS PROVISIONAL" (`0129_member_web_attempts.sql:4`). The landing owes the register rows (A1).

**(d) Journey 1 and its source contract.**
- `tools/stranger_sources.json:17` pins `65c7ab56d8c6…c51d`. The tip's file digests `288dffad88fc25e2fb6b7194db3848bbef76e6bfaf405deafa3c0b4df83b46ea` (`shasum -a 256`; `stranger_capture.digest` is sha256 at `:181-182`).
- I ran `tools.stranger.check_source` on each export (`python3 -P`, `PYTHONPATH` set to the export):
  - main: `check_source: accepted`
  - tip: `check_source: Refused source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`
- Of the 14 bound files, the other 13 print `MATCH` at the tip. Only journey 1 prints `DIFFER`.
- The diff is +17/−2 in two hunks:
  - five routes added to `SESSIONLESS`, with a 10-line comment (`:205-222`);
  - one key added to the probe's slot map, `"attempt": receipt["report_id"]` (`:552`), without which the loop raises KeyError on `{attempt}`.
- That second hunk goes beyond "the census line and its comment". It is a slot value only.
- A re-binding to 288dffad… would bind main's reviewed bytes plus these 17 lines, which I read whole. Nothing else.

**(e) Sealed files, canon and the map.**
- I intersected the 10 changed paths with the 12 sealed paths in `tools/session.py:108-121` and with the root canon. `grep -x -F` returned exit 1: no hit.
- `python3 -P <tip>/tools/archmap.py > regen.md` then `cmp regen.md <tip>/ARCHITECTURE_MAP.md` gives `cmp-exit=0`. The map is a true regeneration.

### Weaken the instrument

**(a) Journey 1's assertions.**
- I compared the AST of every `assert*`, `fail*` and `skip*` call and every `Assert`, `Try` and `Raise` node, before and after: `before 96 after 96 identical-multiset True`.
- The census's total check `assertEqual(sessionless, SESSIONLESS, …)` (`:544`) still requires equality.
- `with_words` and `with_ids` expect the same sets as before (`:564-568`). The four new GETs are now probed and must not serve her words, her ids or a reporter name. The probe covers more than before, and nothing is weaker.

**(b) `test_migrations.py`.**
- The AST comparison shows only two calls differ. The two removed lines are the anchor literals: `106` became `107` (`:1763`), and `64` became `65` in the RLS anchor's assertion just below it.
- Both remain strict `assertEqual` checks. This is a registration, not a loosening.
- My own count, with the lint's `strip_comments` and `_WEAKENING` imported from the tip:
  - `migrations 129 last 0129_member_web_attempts.sql`
  - `ALWAYS 107` and `ENABLE RLS 65`
  - `0129 shapes ['GRANT', 'CREATE ROLE', 'GRANT', 'GRANT', 'GRANT', 'GRANT', 'GRANT', 'GRANT']`, which equals `ALLOWED_WEAKENINGS['0129']` (`:159`).
- The lint compares exact ordered lists keyed by version (`:1610-1622`), so the new key admits nothing in any other file.
- The created role is `NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION`.
- No `GLOBAL_TABLES` change. The table carries `tenant_id` (`0129:32`) with ENABLE and FORCE RLS on the tenant predicate (`:91-95`).

**(c) `db/apply_harness.py` (+5/−1).**
- The step-4b role loop gains `"spine_member_web_cleanup"` (`:599-600`), plus a comment.
- The assertion requires `"false,false"` from `pg_roles`, so a missing role also fails it. The harness refuses more than before, not less.

**(d) `test_fd1c_native_gate.py`.**
- `grep -c "    def test_"` gives `12`.
- A grep for `except|skip|expectedFailure|assertRaises` gives no hit. The only `pass` is at `:151`, `with cls.TestClient(cls.api.app): pass`, which runs the startup.
- There are six `try`/`finally` blocks (`:149`, `:208`, `:402`, `:498`, `:592`, `:622`). Each only restores state, so assertions propagate.
- Suite integrity's law is per TestCase *class* (`test_suite_integrity.py:282-351`). The one class `NativeFrontDoor` calls `db_util.start_db()` in `setUpClass` (`:109-110`). The law holds; the 12 tests share that one database.
- The cap witness pins `web_attempts.datetime` (`:463-475`). The window reads only `datetime.now` (`web_attempts.py:451`, `:519`). The ceiling is in A4.

**(e) Runs on W at the tip.** Settings: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4899 PYTHONPATH=W python3 -P -m unittest`. Output was saved to files, each exit printed on its own line, and the script printed `HEAD=3cc18d0e4c5a…`.
- `test_migrations` exit=0: "Ran 10 tests in 0.479s" / "OK"
- `test_archmap` exit=0: "Ran 13 tests in 5.860s" / "OK"
- `test_fd1c_native_gate` exit=0: "Ran 12 tests in 104.349s" / "OK"
- `test_journey_1_member_reports` exit=0: "Ran 1 test in 24.808s" / "OK"
- `test_suite_integrity` exit=0: "Ran 6 tests in 40.316s" / "OK"
- `test_tenancy_guard` exit=0: "Ran 11 tests in 19.462s" / "OK"

Clean-up checks:
- After the runs, `docker ps -a | grep 4899` gave exit 1: my container is gone.
- `git -C W status --short` printed nothing.
- No `.pyc` in W is newer than my script (`find -newer`). The ignored `__pycache__` directories are dated 03:14–03:56 IST, which is the maker's.

## BLOCKING

**None.**

## Advisory

- **A1. The landing owes three records that the branch does not carry.**
  - First, ruling 123's re-binding of `tools/stranger_sources.json`: journey 1 moves `65c7ab56…c51d` → `288dffad…46ea`, with its five conditions (an ordinary door's signature, this NO, the refusal recorded first, a register entry, a revert path). Until then, `test_stranger` cannot be green.
  - Second, `exchange/CHECKER_CHANGES.md` entries for the anchor moves, `ALLOWED_WEAKENINGS["0129"]` and the harness role. Main's register enters exactly these shapes: entries 13, 17 and 18 (`git show main:exchange/CHECKER_CHANGES.md`, lines 248–331).
  - Third, `PROVISIONAL_SETTINGS.md` rows for the 3600 s window, the 1000 cap and the 30-day clocks, and a note on the migration's provisional slot (0129, or 0130 if STORE lands first).
- **A2. Prior review is source-scope only.**
  - The R3 door says "not product acceptance". The door that pinned app.py said "SOURCE CORRECTIONS REQUIRED", for other files.
  - The final bytes of `web_attempts.py`, `member_front_door.py` and `app.py` have had no Codex review. The ordinary door must cover them whole.
- **A3. The cure `3cc18d0e4` changes the barrier R3 reviewed. It is product, not instrument.**
  - `_retain_drain_lease` used to raise `Unavailable`. It is now `_holds_drain_lease`, which returns False, giving `UNLINKED`.
  - `_join_drain_operation` now catches `Unavailable` (`git diff 1167bc1e1 3cc18d0e4 -- web_attempts.py`).
  - Fail-closed has become land-and-leave-unlinked. The maker discloses it: "A forged or uncertifiable attempt is now quietly left unlinked instead of failing loudly".
  - The ordinary door should judge this against FD1c's restore law, which R3 `:30-31` cites as the plan's lines 87–100.
- **A4. Ceiling of the cap witness.** It moves time through the module's `datetime` name.
  - If `_issued_since` ever reads `clock_timestamp()`, the pin stops crossing the window and the witness must be re-based.
  - Issue stamps come from the Python clock, while clock expiry is the database's `clock_timestamp()`: two clocks.
- **A5. Dangling reference.** `app.py:1682` cites "FD1c HANDOFF.md", which this tree does not carry. Name it with its sha, or drop it.
- **A6. Bisect hazards.** Commit `1167bc1e1` is not runnable on its own (its message says so). Commits `0227152ce` and `d9d863c3d` render no 911 line, as M-FD1c-1-report:16 states. A landing that keeps the individual commits keeps both hazards.
- **A7. Production role membership is not exercised.** `SET LOCAL ROLE spine_member_web_cleanup` (`app.py:1752`) refuses for a login that is not a member, so issuance answers 503 without a log line. 0129 grants the role only `TO CURRENT_USER`. This is a deployment act, and the maker disclosed it.
- **A8. Runtime.** The native module ran 104.3 s here, against the maker's 51.1 s. That is worth noting for the shard budget; it is not a defect.

## Could not verify

- **The `db/apply_harness.py` live run.** It is not on my list, and it hard-codes `spine-scratch-pg`, another name than mine. The new step-4b probe's live behaviour is established by reading, plus the maker's claim from a scratch copy.
- **`test_stranger` end to end, the damper, worker and drain modules, the full oracle, and CI's Python 3.12.** I ran Python 3.14.3 (`python3 --version`), which is not the same oracle. I proved the contract's refusal by calling `check_source` directly.
- **The Codex doors.** I read their headers, verdict lines and digest tables only, not their full reasoning.
- **Whether the ordinary door has signed.** I saw no such report.
- **Saving this report to `exchange/session-2026-10-11-claude/fd1c/DOOR-FD1c-c-ruling123.md`: not attempted.** This harness forbids a sub-agent from writing report `.md` files, and the door's walls forbid writing in any worktree. The orchestrator should save it verbatim.

SAFE
