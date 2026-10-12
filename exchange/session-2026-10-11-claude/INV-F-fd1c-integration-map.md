# INV-F — the FD1c integration map: reporting without JavaScript (worker 4854)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. Harness figures: 276,468 tokens, 132 tool uses, 1213 s.*

---

# INV-F: FD1c integration map (worker 4854)

**Not saved to disk.** The harness instruction for this run says not to write report files, so the full report is below for the orchestrator to save verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/INV-F-fd1c-integration-map.md`.

**Clock and scope.** `date` read 2026-10-11 02:56 IST. Report-only: I ran no test, started no container, used no network and did not run `tools/session.py`.

**How I measured merges.** I copied the files out of git into my scratchpad and ran `git merge-file -p` on the copies, which prints to stdout and changes nothing in the repository. I did not use `git merge-tree --write-tree`, because it writes objects into the shared object store.

**Commits checked with `git rev-parse`:**
- main: a2eed0dfb
- FD-1 web: f2c1efb43
- FD1c: afb178b53
- WF (witness fixture branch): 1e3b3acee
- WS (witness source branch): d622f77d7
- STORE: bce53f905
- EM-2: 3d383b9d4
- QG-1: a77776208

All of them are worktrees of one repository (`git rev-parse --git-common-dir`).

## Headline findings (details in A–G)

1. **FD1c's `web/` is not FD1's.**
   - FD1c's `web/` tree is 8a6bbad1. The tree at d4d2a3e8 is 8391024d, which equals 17aecbdb's.
   - FD1c changed four more web files: +21/−285 (`git diff --numstat 17aecbdbd afb178b53 -- web`).
2. **By reading (not run), a native submission cannot succeed through the app's own submission function.**
   - `web_attempts.py:565` reads `actual.get("status")`.
   - `submit_report` returns the key `"disposition"`: `damper.py:867` and `:903` on main, `:869` and `:905` on FD1c.
   - Neither branch at `:569-572` matches, so `:573` raises `Unavailable`. The transaction rolls back and the person gets the 503 page.
   - I grepped the 13 FD1c doors (C `exchange/session-prepared-2026-09-25/doors/CODEX-FD1C-*`) for `"status"` and `overflowed`. The only hit is the source-admission door `:29`, which describes `submit_report`'s return. No door names the mismatch, though a grep can miss other wording.
3. **Landed as it stands, FD1c removes main's working web form.**
   - FD1c's `ReportPage.tsx` is now 28 lines and only links to `/report`.
   - `/report` needs a bound campus context, and `bind_member_web_context` has no caller anywhere (`git grep` finds only its definition, `app.py:1665` at afb).
   - So `/report` returns 503 (`member_front_door.py:338-339` → `:240-248`).
4. **The migration cannot take 0130 while 0129 is missing.**
   - `test_migrations.py:1481-1485` requires migration numbers 1..n with no gap.
   - FD1c's drain hook queries `spine.member_web_attempts` on every drain (`damper.py:807` and `worker.py:171` reach it). So `damper.py` and the migration must land in one landing.
5. **Gate checks the composition would trip, by reading:** the tenancy guard, the journey-1 census of routes reachable without a session (a file pinned in `tools/stranger_sources.json`), the architecture-map drift test, the migration lint, and ten web tests.
6. **Contested Python files:** `app.py` merges clean in every order. `damper.py` has one import-block conflict with EM-2, in either order.

## A. FD1c's changes against main

`git diff --numstat a2eed0dfb...afb178b53 -- . ':!exchange' ':!evidence'`, summed with awk: **17 paths, +2061/−313**. This matches the prior scope map's figure.

**Python: 4 paths, +1255/−3.**
- **`packages/spine/intake/web_attempts.py` (added, +765)** — the attempt engine.
  - Credential, challenge and commitment encoding (`:61-155`); policy profile, source association and read scope (`:157-209`).
  - The `Authority` owner starts unbound (`:218-236`).
  - `issue` writes an ISSUED row under a per-tenant lock with a cap on live attempts (`:467-515`).
  - `submit` (`:531-603`): a retry with the same body after commit returns the original outcome (`:558-560`). A changed or invalid body after commit raises the conflict that becomes the 409 (`:554`, `:559`). A lost commit acknowledgement raises "commit unconfirmed" (`:601`).
  - `receipt` (`:605-640`) shows the initial outcome and the current state: admitted, queued or unconfirmed.
  - Drain hook, erasure and close-mapping functions (`:693-765`).
- **`packages/spine/api/member_front_door.py` (added, +441)** — no-JavaScript HTML routes, registered before the single-page app's catch-all route:
  - `GET /emergency-help` (`:309-321`).
  - `GET /report`: creates an attempt, then 303 with a Secure, HttpOnly cookie scoped to that attempt's path (`:323-339`).
  - The form page: POST form, `textarea name=content_text`, labels and an anti-forgery token (`:251-279`, `:341-355`).
  - The submission: 303 to the receipt, or JSON 201/202 (`:378-381`).
  - 422 correction page that refills the person's words safely escaped (`:382-393`).
  - 409 "This attempt already has a receipt", with the words read-only and the receipt link (`:394-404`).
  - Commit unconfirmed: a fresh protected read of the receipt (`:405-414`).
  - The receipt (`:424-441`, sentences at `:282-296`) and the 503 page (`:240-248`).
  - Security and caching headers: CSP, no-store, no-referrer (`:31-39`).
- **`packages/spine/api/app.py` (modified, +33)**
  - Registers the native routes when the module is imported, just before the module's last statement (FD1c `:1657-1689`).
  - `bind_member_web_context` at `:1665` has no caller.
  - Its submission function calls `submit_report`.
- **`packages/spine/intake/damper.py` (modified, +16/−3)**
  - `submit_report` and `drain_overflow` now run inside FD1c's receipt-transaction wrapper.
  - The queue drain links each queued web report to its attempt before deleting the queue row. A failure in that linking step re-raises instead of quarantining the row as poison.

**Web: 13 paths.** Nine are FD1's bytes unchanged. FD1c's own four:
- `ReportPage.tsx` (+15/−283): the React form is deleted and replaced by a link page.
- `index.html` (+1): a `<nav>` link to `/report`.
- `main.tsx` (+4/−1): React does not mount on a native form page.
- `router.tsx` (+1/−1): the not-found link points to `/report`.

**Composing onto main after FD-1 lands** touches the four Python paths and these four web paths, plus the migration and the test edits listed in B and E.

**Web conflicts if FD1c's own three commits are cherry-picked onto f2c1efb (base 17aecbdb): 2 hunks.**
- `index.html`: FD-1 put the served help `<main>` inside `#root`; FD1c inserted its nav line directly above. Keep both, with the nav outside `main`.
- `ReportPage.tsx`: FD-1's honest wording and DRAFT marks sit in the region FD1c deletes.
- `main.tsx` and `router.tsx` merge clean.

**If the whole branch is merged instead (base f05): 7 hunks in 6 files** — `index.html` 1, the production-mount test 1, `FrontDoor.test.tsx` 1, `ReportPage.tsx` 2, `main.tsx` 1, `router.tsx` 1.

**Web tests that would fail, by reading (not run).** These tests need a `<form>` or `<textarea>` that FD1c's `ReportPage` no longer renders. The shared `submit` helper is `FrontDoor.fixture.tsx:131-135`.
- `FrontDoor.honest.test.tsx:40` and `:57`.
- `FrontDoor.test.tsx:32`, `:66`, `:83` (loop), `:96` (loop), `:157`, `:178` (loop).
- `a11y.test.tsx:174` and `:191`.

## B. The migration draft

File: `exchange/fd1c-native-reporting-20261005/member_web_attempts.sql`, 140 lines, wrapped in `BEGIN…COMMIT`.

**Content:**
- **Table `spine.member_web_attempts`.**
  - Primary key (tenant_id, attempt_id); tenant foreign key.
  - Version checks; key, generation, nonce and issue-time fields with format checks; 32-byte verifier and signature.
  - State ISSUED/COMMITTED/CLOSED; request commitment; initial disposition admitted/queued; commit time.
  - Initial and current report ids, with composite foreign keys to `spine.reports`. The overflow id deliberately has no foreign key (`:42`).
  - Policy and retention-clock references, with composite foreign keys to `retention_clocks`.
  - A state CHECK that ties which columns may be filled to each state (`:43-58`).
- **Indexes:** a partial unique index on (tenant_id, origin_overflow_id), plus issued and cleanup indexes (`:60-66`).
- **Row-level security:** ENABLE and FORCE, with policy `tenant_isolation` USING and WITH CHECK `tenant_id=spine.current_tenant()` (`:68-72`).
- **Trigger guard:** inserts must be ISSUED; issue context, outcome and link are immutable; no reissue; CLOSED rows frozen; the trigger is ENABLE ALWAYS (`:74-120`).
- **Grants:** everything revoked from PUBLIC and `spine_app`. `spine_app` gets SELECT/INSERT/UPDATE and no DELETE. A new role `spine_member_web_cleanup`, NOLOGIN NOBYPASSRLS, gets SELECT/DELETE/UPDATE(state) (`:124-138`). This is the same CREATE ROLE pattern as `0015:78`, `0031:159` and `0116:38`.

**Number:**
- Main holds 0001–0128 (`git ls-tree --name-only a2eed0dfb db/migrations/ | wc -l` → 128). STORE adds 0129.
- The apply harness only sorts and applies (`db/apply_harness.py:65`, `:345-353`); it does not check numbering.
- The migration lint refuses a gap (`test_migrations.py:1481-1485`). So a gap is not tolerated: FD1c is 0130 only after 0129 lands. If FD1c lands first, it takes 0129 and STORE renumbers.

**What numbering costs FD1c, whatever number it gets:**
- Move it to `db/migrations/NNNN_member_web_attempts.sql`.
- Add the self-record row `INSERT INTO spine.schema_migrations … ('NNNN', '(computed by the apply harness at apply time)')`. Rule L3 requires it (`:1487-1494`; the shape is `0128:179-180`).
- Add `ALLOWED_WEAKENINGS["NNNN"] = ["GRANT","CREATE ROLE"] + ["GRANT"]*6`. This is my regex count of the draft against the lint's own pattern (`test_migrations.py:1321`). The lint compares the list in order and demands a named re-check in the harness (`:1588-1601`).
- Regenerate `ARCHITECTURE_MAP.md` (`test_archmap.py:161`; the generator walks `db/migrations`, `:178`).

**Renumbering later:**
- Between 0129 and 0130, FD1c's cost is a rename plus two literals.
- Renumbering STORE instead costs more: its tests and pinned data name 0129 (`notification_activation_store_support.py:157`, `:196`; `native-source.json:106`, `:754`).

## C. The thirteen families and the witnesses

Both witness packages live under `exchange/`. The gate's suite glob (`test_suite_integrity.py:55`, `test*.py` in `packages/spine/tests` only) does not see either.

- **WS (d622f77d7):** `…/fd1c-complete-native-2026-10-04/`.
  - Manifest status "FROZEN_SOURCE_ONLY_ALL_NEW_CASES_UNRUN_REVIEW_OWED".
  - Counts: 19 methods, 97 named schedules, 0 authorized executions.
  - This manifest holds the `family_map`.
- **WF (1e3b3acee):** `…/fd1c-complete-native-r2-2026-10-05/`.
  - The same 19 method names (`diff` of the sorted lists is empty).
  - Plus 11 methods in five other files: cleanup 2, owned_operation 2, recovery 5, setup 1, source_material 1.
  - WF is built on the R2 commit 416106a2, not on afb (`merge-base --is-ancestor` exit 1). Its product files differ from afb in 3 files.
  - Its `IN_PROGRESS.md:3` says afb is the subject and the 416106a2 product bytes must not be imported.

**Families (plan C `CODEX-FD1C-R249-COMPLETE-PLAN-R2-2026-10-04.md:170-182`), with methods and line numbers in WF `test_fd1c_native.py`:**
1. Help and form: `:546`, `:555`, `:573`
2. Eligibility and erasure: `:590`, `:619`
3. Restore and key rotation: `:658`
4. Tabs and cookies: `:709`, `:906`
5. Canonical separation: `:737`, `:1454`
6. Correction: `:875`, `:1454`
7. Transaction and idempotency: `:906`, `:924`
8. Queue lineage: `:1032`
9. Legacy, poison and WORLD: `:1063`
10. Bounds and policy: `:1111`, `:1192`
11. Accessibility: `:1232`
12. Privacy: `:1262`
13. Adverse controls: `:1414`

**What every method needs.**
- Fixtures injected from outside: `fixtures = {}` at `:133`.
- A real running HTTP server reached with http.client (`:278-290`; uvicorn in `native_fixture.py:160`).
- A database connection for observing rows (e.g. `:501-503`).
- The migrated database.

**What some methods also need.**
- A real browser: `:573`, `:709`, `:1232` (the browser helper is `:507-542`).
- Real database faults injected mid-transaction: `:619`, `:924`, `:1032`.
- A modified source build: `:1414`.
- A fresh-process restart with pg_dump/pg_restore: `:658` (`native_recovery.py:82`, `:145`).
- A real assistive-technology backend for family 11: `:537-538`.

**What "IN_PROGRESS_ALL_UNRUN" means (WF `COVERAGE.json`):**
- Nothing has run.
- It claims no complete apparatus, no browser or assistive-technology pass, no database or HTTP result, no floor, no deployment permission and no accepted apparatus.
- Six bridges are missing: process restart and database image; browser and assistive technology; source variant and build; source key registration; full import and runtime admission; per-case lifetime and the second-tenant peer.
- Its counters are older than the files: it counts 2 extra methods where WF now has 11. The WF manifest's later status is "IN_PROGRESS_RECOVERY_CUSTODY_CURE_UNACCEPTED".

**The one incumbent red** (WS manifest `behavioral_red_predicate`; WF `:555-570`): the served page has no native POST form with a `content_text` field.
- FD1c does not cure it on that page: `/` still serves `index.html`, which only gains a nav link.
- FD1c serves such a form on a different route (`member_front_door.py:274-277`), and only once a context is bound.
- By finding 2, submitting that form cannot complete.
- The red test is pinned to the incumbent bytes (`:562-563`). It stays a baseline record; families 1 and 6 would witness the cure.

## D. Contested files

Main's `app.py` and `damper.py` are identical to f05's (`cmp` exit 0). EM-2 is based on aec4670ba, whose `app.py` is 66 lines behind f05.

**`app.py`: zero conflicts in all seven orders tried.** Each of EM-2, QG-1 and FD1c alone onto main; QG-1 after EM-2; FD1c after EM-2 and QG-1; EM-2 after FD1c; QG-1 after FD1c.
- EM-2 edits lines 35, 262-270, 709-720, 763-775 and 810-830.
- QG-1 edits 25, 567, 597 and 615.
- FD1c only adds at the end, before the catch-all.

**`damper.py`** (QG-1 does not touch it): EM-2 alone 0; FD1c alone 0; FD1c after EM-2 **1**; EM-2 after FD1c **1**.
- The one hunk is the import block, lines 77-80: EM-2 adds `engages` and drops `tripwire_hit`; FD1c adds the `web_attempts` import. Keeping both edits resolves it.
- EM-2's comment edit at 1027-1030 sits one line from FD1c's `lineage_phase = True`. It merges clean, but a reviewer should read the two together.

**`test_journey_1_member_reports.py`:**
- EM-2 and QG-1 merge clean in either order.
- FD1c must add its five new routes to `SESSIONLESS` (`:182-206`, checked at `:530`), beside QG-1's removals (QG-1 hunks at 187 and 209).
- The file is pinned in `tools/stranger_sources.json:17`, so editing it means re-binding that pin.

**Proposed landing order:** QG-1 → EM-2 → FD-1 web → STORE (0129) → FD1c in **one** landing. That landing carries the four Python paths, the four web paths by cherry-picking 6afb6538, 416106a2 and afb178b5, migration 0130, and the test edits.
- Conflicts to resolve by hand: 3 (1 in `damper.py`, 2 in web).
- Merging FD1c whole instead would mean 8 (1 + 7).
- This order agrees with the settlement's lane M (C `SETTLEMENT-2026-10-01.md:167`). FD-1c is not in the settlement's migration-slot queue (`:169`).

## E. What a checker needs

**Before anything can pass:**
- The status/disposition fix.
- A fictional binding called at startup or by the test: campus context, policy profile, key, generation, and the source, read and cleanup owners.
- The migration applied.
- The witnesses moved where the gate runs them, or gate-native equivalents.

| Journey | Witness that proves it | Failure it must catch | Where it can be proved |
|---|---|---|---|
| Report without JavaScript | GET `/report` → 303 and cookie; the form page has a POST form with `content_text`; a urlencoded POST → 303 → receipt says "initially admitted"; database shows one report, one card, attempt COMMITTED | unbound service gives 503; no draft row kept on a refusal | Gate, with the test HTTP client and Postgres; the page-without-scripts half needs a browser with scripts off (family 1) |
| Submission saved before network loss | the POST commits; the response is dropped; GET receipt shows the same outcome; the submission function ran once | a false "not received"; a replayed report (`:601`, `:405-414`) | Gate for a discarded response and a fault after commit; a real dropped connection needs a live server or browser (family 7) |
| Duplicate retry | same attempt and same body twice → same receipt, one report row; changed body after commit → 409, no new row; double-click from two connections | a second card; 422 where 409 is due | Gate (families 4 and 7) |
| Honest uncertain receipt | report missing or out of scope → "The current resolution cannot be confirmed."; the 503 page says it cannot tell whether a report was received | a page claiming receipt or non-receipt it cannot know | Gate (family 12) |
| Keyboard only | Tab reaches the textarea; the error heading takes focus (`:255-259`); Enter submits | lost focus; a control with no label | Browser plus assistive technology (family 11); the gate can only check the markup |

**One trap for a gate witness.** The cookie is `secure=True` (`:332`). The test HTTP client on `http://testserver` will not send it back. The witness needs an https base URL and an Origin header equal to the bound context's origin (`:90-92`).

**Gate checks that need editing (by reading):**
- Tenancy guard, first check (`test_tenancy_guard.py:537-600`): `web_attempts.py` reads row sets (`.fetchall()` at `:758`) with `tenant_id=%s` filters (e.g. `:403`) but never calls `assert_session_tenant`, so it would be listed as an offender (`:583`).
- `SESSIONLESS` needs the five new routes.
- The migration lint's L3 self-record and L6 allowance (B).
- A regenerated `ARCHITECTURE_MAP.md`.

**Ledger rows it could move** (`exchange/CAPABILITY_LEDGER.md`, state column):
- J-1 (`:222`, AMBER).
- J-1.interrupted (`:230`, RED). The per-attempt receipt is a narrow status door. It is not G-A13-a's member session (`:189`, WAITS-FOUNDER).
- AC-7 (`:143`, AMBER) and G-A7-b (`:173`, RED), only with browser runs.

**Floor touched:** AC-7 (`MERGED_FLOORS_PROPOSAL.md:59`: 72 manual runs and 4 assistive-technology pairs). The accessibility auditor is the founder's act 11 (C `SETTLEMENT:205`).

## F. Walls and holds

**Holds on FD1c:**
- The plan: "Real serving remains held until root binds the exact approved profile, ownership, cleanup and restore-generation adapter" (C plan `:109`).
- The status inventory: "Real policy/serving remains held" (`CODEX-PHASE1-FOUNDER-STATUS-INVENTORY-2026-10-02.md:369`; `:288` says "remains separate").
- FD1c's handoffs: `HANDOFF.md:27` — no real policy duration, key keeper or cleanup scheduler. `HANDOFF-R3.md:41` — the outside connections stay unbound and refuse; the migration slot belongs to root. `HANDOFF.md:11` — the Q59/R259 release "grants no execution or implementation acceptance".
- The closeout, T `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md`: `:43` lists FD1c's open journeys; `:69` keeps the activation and deployment holds and fictional data only; `:108` "one migration-bearing unit at a time".
- PR287: "prepare clean integration without lifting holds" (C `PRESUMED_RULINGS.md:2815`).

**Ruling 201's DRAFT mark** (C `RULINGS_2026-09-30.md:468`; `SETTLEMENT:98`, `:132`):
- An unseated sentence renders only on a fictional campus, under a DRAFT mark.
- Main has no WS-1 instrument that enforces this: `git grep` for WORDS-TO-SEAT or "seating cite" in tools, evals, tests and web finds nothing.
- FD-1 web marks its sentences "DRAFT — not seated".
- FD1c marks only its default help paragraph (`member_front_door.py:217`). The form, receipt, 409, 422, 503 pages and the new `ReportPage` carry no mark.

**Fictional data:** FD1c uses "555-0199 (demo)" (`:217`); the witnesses use example.edu (WF `:41-42`). I saw no real data.

**Parity with FD-1:**
- FD1c's native help has no `tel:` links (`:215-222`). FD-1's help-page test requires `tel:911` and `tel:555-0199` (`honest.test.tsx:29`).
- After FD1c, a direct load of `/emergency-help` gets the native page instead of `index.html`.

**Decision for you:** whether main may bind a fictional context and profile at startup, so that `/report` actually serves on the fictional campus, is not established. The plan allows fictional profiles for "T2 source/witness work" (`:109`), and the hold names "real serving". This is your call, or the founder's if it reaches the hold.

## G. Unknowns

1. The status/disposition mismatch is read, not run.
2. Every test failure predicted above is read, not run.
3. Whether the draft migration applies cleanly, and whether the harness's step 3b accepts its policy text.
4. Whether STORE's checks (`support.py:155-157`, `:199-200`) read the migrations on disk or a saved capture. If on disk, adding 0130 after it may trip their `len == 129`.
5. Whether WF can be bound into the gate or must be rewritten for the test client. Five gate tests already use http.client or uvicorn (`git grep -l`).
6. Where D-04 stands.
7. Where FD-1c belongs in the settlement's migration queue.
8. The C inventory's "five mock custody controls passed" (`:691`), which I did not verify.
9. Whether a supported browser and assistive-technology setup is available for families 1, 4, 11 and 13.
