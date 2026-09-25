# DISPOSITIONS — G4a (console reads + session + authorization), ruling 99's fan-out, wave 2 (INV-4543)

*Investigator 4543 (report-only; Claude Opus 5.5). I made nothing that lands and changed no committed file. Every sabotage σ was applied in my own detached worktree, run, and reverted before the next; `git status --porcelain` was asserted empty by the driver before and after every σ. I spawned no agents; no σ touched a sealed path (the driver refuses one, `sab.py`'s `SEALED` set mirroring `tools/session.py`'s list); no test reached the network (the package socket fence, `packages/spine/tests/__init__.py`). Every number carries its definition and the command that produced it; what I could not establish is said so where it arises and again under "Could not measure".*

**How this file was written (disclosed, because the brief said "with the Write tool — not a script").** For most of this run my harness offered no Write tool (the tools were Read, Bash, WebFetch, WebSearch and the hand-back); it appeared only in the run's last session, after the σ runs. The prose of every section is my own text, written into `parts/*.md` in my scratch as literal here-documents. The tables that carry counts, σ lists and per-test entries are **extracted mechanically** from the σ ledger (`ledger.jsonl`, one JSON line per σ; `ledger_b.jsonl` for the supplementary E\* pass) and the trace map by `gen_tables.py`, and `assemble.py` concatenates prose and tables into this file. I did not re-type them through the Write tool when it appeared: they are about 250 KB, the campaign's rule is that a figure in a record comes from its source table by a command (THE_HANDOFF §3.18), and re-typing is the error class §8.8's E-1 and E-4 record. Where a table below is marked "(generated)", that is what it is; nothing in a generated table was edited by hand. The FOLD/DELETE readings (`fold_readings.json`) and the carve decisions (`decide_carve.py`'s three lists) are my hand-written judgements, and the tables print them.

## 0. The tree and the group

- **Tree:** `origin/main` = **`fc6859d8c74b04472e630a1965b47e11c77f19cc`** ("record: the seventh records landing of 2026-09-25, part 7a of four — everything but exchange/investigations/ …", committed 2026-09-25T09:29:02+05:30), read by `git -C "…/Libration AI Platform" fetch -q origin` then `git rev-parse origin/main` (the clock read in the same command: 2026-09-25T04:17:50Z). **Worktree** `~/Work/.libration-platform-worktrees/inv-4543`, detached at that sha (`git worktree add --detach … origin/main`); `SPINE_TEST_WORKER=4543`; container `spine-intake-test-pg-4543` (port 10044), removed by the driver before and after every module run.
- **The three documents the brief names are not on `origin/main` at this tip.** The tip's own subject says part 7a landed "everything but exchange/investigations/". `git ls-tree` of `fc6859d8` has no `exchange/investigations/`; `git log --all -- exchange/investigations/testing-inventory-INV-4507.md` finds them only on `origin/claude/land-records-7v3-2026-09-25` at **`85b84eeb`** (not an ancestor of main: `git merge-base --is-ancestor 85b84eeb origin/main` → 1). I read them there, read-only, by blob: the inventory `9569abf1b8850c5ad4a6e6847368aa8b857b0e69`, G5's report `e62f2bc599fd62cdd94d3ec1b794e853f6fe06b4`, G4b's report `a9142d361acfef91d315eb59d98289511841670d`. `exchange/TESTING_DOCTRINE.md`, `exchange/RULINGS_2026-09-25.md` and `exchange/THE_HANDOFF.md` are byte-identical between `85b84eeb` and `fc6859d8` (`git diff --stat origin/main 85b84eeb -- <those three>` printed nothing), and I read those on main.
- **What moved in G4a's product since the inventory's `cc207fd5`:** nothing. `git log --oneline cc207fd5..HEAD -- packages/spine/api/session.py packages/spine/api/oidc.py packages/spine/api/app.py packages/spine/console` printed no commit (48 commits on main in that range; none touches an owned file). Two commits touch the group's test modules: `2aaba405` (U2i) added two tests to `test_console_text_boundary` (6 → 8), and `d8626a32` (U11f-b) moved one pin inside `test_human_act_actor` (10 → 10).
- **The group** (inventory §6a): owns `packages/spine/api/session.py`, `api/oidc.py`, `api/app.py`, `packages/spine/console/` (8 files). **13 modules, 270 tests** by the loader (`unittest.defaultTestLoader.loadTestsFromName(...).countTestCases()` over each module, `count.py`): session 18, session_oidc 40, oidc_expiry 11, console_route_guard 7, health_seam 31, api 23, console 55, console_notices 16, console_ledger 9, console_escalations 20, console_text_boundary 8, reason_visible 22, human_act_actor 10. At `cc207fd5` the same modules held **268** by an AST count of `test*` methods (`ast_ids.py`, the inventory's own cross-check method) — the two new tests are U2i's.
- **Owned functions.** By AST, the 11 owned Python files hold **77** `def`s (nested included). The per-test trace (below) reached **all 77**, and **145** owned code objects in all — the 77 plus class bodies, `<module>` bodies, `__annotate__` objects (Python 3.14 compiler artefacts that do not exist on CI's 3.12) and one generator expression; **120** excluding `<module>` and `__annotate__`. The inventory's "≈133 owned functions run by tests" was counted at `cc207fd5` under its own definition (calls, not `<module>` bodies); mine is 145 by the same tracer at this tree with `test_suite_integrity` included (it imports every test module, so every class body and module body "runs in a test" there).
- **E\* (doctrine §2, §8.7):** the inventory names 171 tests in 25 modules and gives full names for only part of them (its §3b marks the rest n.r.). I regenerated the list by the inventory's own rule (§3's ENTRY/ARTIFACT test, re-applied to my per-test trace, `analyze.py`), restricted to tests that existed at `cc207fd5` (`ast_ids.py` at that sha), and adopted it **only where its per-module count equals the inventory's count and it contains every name the inventory printed**; where the inventory printed a module's names in full (test_api 10, test_console_ledger 3, test_console_text_boundary 1, test_health_seam 1, test_third_party_verifier 9) the printed names were used verbatim. The result is **172 = 171 + the §8.7 append** (`test_living_loop::…LOOP_ENDS_AT_RESOLVED…`), every one of the 25 per-module counts equal to the inventory's (`estar.json`). One reading of the rule had to be settled to reproduce the inventory's 29 for `test_session_oidc`: in the two session modules the session routes are the feature, including the GET crossing routes, so they are not "read-only entry" — with that reading the count is 29 and the four names the inventory printed are among them; without it the count is 2. **59 of the 172 are this group's** (api 10, console_escalations 3, console_ledger 3, console_text_boundary 1, health_seam 1, reason_visible 3, session 9, session_oidc 29), as the brief says.
- **Carve-out (doctrine §5; inventory §4b/§4d):** the inventory's rule re-applied to the 270 tests (`carve.py`) gives **151 firm + 21 candidate** at this tree (149 + 21 = **170** at `cc207fd5`, the brief's figure). My confirmations, rejections and additions are in §2 and in `carve_final.json`; each names its reason.
- **Machine:** Python 3.14.3 (`/opt/homebrew/bin/python3`; CI runs 3.12), docker 29.8.0, 10 CPUs, 16 GiB. Six other workers' containers (`spine-intake-test-pg-4518`, `-4538` … `-4542`) ran beside mine throughout, so every wall-clock here carries contention.
- **Walls kept:** no walled path opened; every search ran over `packages/`, `evals/`, `tools/`, `scripts/`, `crucible/`, `verifier/`, `infra/` or carried `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. One slip to disclose: one early read-only command in this run used `cd <worktree> && …` (listing the owned files and their line counts) instead of `git -C`/absolute paths; it changed nothing and every later command used absolute paths (THE_HANDOFF §3.20). **The outage:** my run was stopped by the harness's usage limit at about 04:40Z and resumed at 06:23Z; the trace pass had completed while I was down, and nothing was lost (the worktree was clean and my container absent when I resumed).

## 1. The baseline

*Module green* = the module's own process exits 0 (`unittest`'s `wasSuccessful()`, which counts failing subtests), with no fixture error.

| when | runner | modules | tests ran | red | wall (s, summed) |
|---|---|---:|---:|---:|---:|
| **before the first σ**, the trace pass, 04:22:17Z → 04:38:22Z | `per_test.py` (the inventory's Appendix tracer, extracted verbatim from its lines 834–879; sha256 `d46c488b…cd96e1`) via `drive.py trace` | 41 | 772 | 0 | 959.3 |
| — of which the group's 13 modules | | 13 | 270 | 0 | 262.4 |
| — of which E\*-core (`test_full_loop_rehearsal`, `test_living_loop`, `test_third_party_verifier`, `test_console_ledger`) | | 4 | 50 | 0 | 102.3 |
| — of which all 25 E\*-holding modules | | 25 | (in the 772) | 0 | |
| **after the last σ**, 13:10:20Z → 13:16:15Z, clean tree | `run_tests.py` via `drive.py run` | 16 (the group's 13 + `test_full_loop_rehearsal`, `test_living_loop`, `test_third_party_verifier`) | 311 | 0 | 375.0 |

The 41 modules are the 39 test modules that import `packages.spine.api` or `packages.spine.console` (`git grep -l -E "packages\.spine\.(api|console)|…" -- 'packages/spine/tests/*.py'`; no product module outside `api/` imports either package, `git grep` over `packages verifier infra evals tools`, so no other module can run an owned function in-process), plus `test_suite_integrity` (it imports every test module) and `test_third_party_verifier` (E\*-core). They hold all 25 E\*-holding modules. The figures are summed from the driver's per-module lines (`trace/_driver.out`). The σ runs use a second runner, `run_tests.py` (same one-module-per-process shape; it records a failing `subTest` against its test, which the inventory's tracer does not, and records class-fixture errors apart); `git status --porcelain` was empty after the trace pass (the driver printed `git-status-porcelain-bytes 0`).


## 2. Dispositions

### 2a. The σ runs — the method, and the ledger counted

**Each σ** is one hunk in one owned file (the driver counts `@@` headers in `git diff` and records the count; every σ below carries `hunks=1`), compiled before running (the list was validated by applying each σ to the committed bytes and `compile()`-ing the result), named `G4a-<nnn>-<function>-<class>` with the inventory's classes (§6b): **a** invert a guard, **b** delete a refusal/raise, **c** change a constant/literal/predicate, **d** skip a write, **e** swallow or re-route an error, **f** drop a lock. The list is `sigmas.py` in my scratch, one `old`→`new` pair per σ; each σ's diff was saved as `sigma/G4a-<nnn>.diff` and each module's run record as `sigma/G4a-<nnn>/<module>.json` (+ `.log`). **A σ in a module constant** (a SQL string, a model's field, `_SEAT_SELECT`, `ESP_EVENTS`, `READER_ROLE`) is attributed to the function that reads it, so its run set is that function's coverage; three σ are text σ on `app.py`'s module body (199, 200) or on a sealed-actor literal (201), aimed at the tests that read those bytes as source.

**Which modules each σ ran** (the reverse coverage map is my own trace at this tree, `map.json`; C(E) and C(T) are per-test sets of owned code objects whose code started during the test body):
- **Phase A.** For a σ in a function the trace shows run by ≤ 9 modules' tests (every owned function outside the session guard path): **every module whose tests run the function, in every group**, plus the named extra modules the σ can reach by text (`test_tenancy_guard` for a removed `assert_session_tenant`, `test_console_route_guard` for a guard or model change, `test_human_act_actor`, `test_archmap`) and the G4b modules whose open tests read the function. For a σ in one of the **22 "hot" code objects** — `api/session.py`'s guard path (`_secret`, `_b64e`, `_b64d`, `_sign`, `mint_token`, `_verify_token`, `_witnessed`, `_resolve_operator`, `require_operator`, `storable_text`, `_whoami`, `_set_session_cookie`, `login`, `_conn`, `_dsn`, and the `LoginIn` model), `oidc.ct_eq`/`provider`/`required`, `app.validation_refused`, `app._conn`/`_dsn` — whose tests span 16–25 modules (≈ 400–565 s of summed module wall per σ; `LoginIn` is a class body run at import, marked hot because every sign-in validates against it), **phase A is the group's own modules that run the function, plus `test_session`** (and the σ's named extras). This is the narrowing the brief allows; its cost is said in "Could not measure".
- **Phase B.** If a test of this group that is neither E\* nor carved (by the first-sight rule) reddened in phase A and no E\* test did, the σ ran every module holding an E\* test whose body runs the function, not already run.
- **Phase B2 (supplementary, `sab_b.py`).** After the main run, every σ that reddened any non-E\* test (in any module) and no E\* test was re-applied and run on every module holding an E\* test whose body **or class fixture** runs the function, not already run for it. So a "no E\* reddened" in the tables below means: no E\* test reddened in any module holding an E\* test that runs the function, body or fixture.
- **Phase C.** A σ that reddened nothing in A (and B) ran every remaining module whose tests run the function; then (**phase C2**, in the same supplementary pass) every module whose class fixtures run it, not yet run — so "reddened nothing" is measured over the whole traced coverage, body and fixture. (A model's class body runs at import, so for the σ in `ReportIn`, `LoginIn`, `LivenessOut` and `EvidenceRow` the fixture coverage is every module that imports the app; their phase A named the modules that post to the model's route.)
- **Fixture-red** (a class's `setUpClass` failed under σ, so its tests did not run) is recorded apart and is never read as signal for those tests (inventory §6b rule 8). A module whose process crashed is recorded as a crash.
- **E\* on σ** is read from the same runs: the E\* tests (the 172 of §0) that went red in any module the σ ran.

**The disposition key** (doctrine §3 with §8.2, §8.5/ruling 110, §8.6/PR-17; G4b's categories reused so the fan-out's reports read alike):
- **KEEP (named E\*)** — a member of the 172.
- **KEEP (§5 …)** — carved; the class is named. *§5* = the first-sight carve confirmed by reading; *added by reading* = a test the name rule missed whose subject is a security refusal or privacy boundary; *on the ACCOUNT reading* = carved only on the broader reading G4b used ("a human act refused without its named human"), which the orchestrator may narrow; *PR-17 control* = a guard's can-it-fail control. Carved tests were still run; their red/green is evidence for others.
- **KEEP** — some G4a σ reddens T and no E\* reddens on it (§3 row 1); the σ is named.
- **FOLD-or-DELETE** — every G4a σ that reddens T also reddens an E\*; the E\* are named. Which of FOLD and DELETE (§8.2) is a reading of T's and E's assertions; I give it for each such test in §5.
- **DELETE** — "nothing caught" (ruling 110): C(T) lies wholly in G4a's files and no σ run over it reddened T.
- **DELETE-IF** — nothing caught by G4a's σ over T's G4a-owned C(T), but T's body also runs other groups' functions: final only if their σ also catch nothing.
- **UNDECIDED** — only undiscriminating σ redden T, so G4a's σ cannot discriminate its assertion: the four connection σ (G4a-041, -042, -082, -083: every database-backed route or guard fails) and three that break every sign-in (G4a-002 and -003, the token codec; G4a-027, crash-shaped — see "Could not measure").
- **REMAINS** — T's body runs no G4a-owned function; the owning group's σ decide it (their group and the count of their functions in T's body are named).
- **NOT MEASURED** — T's body runs G4a functions but no σ over them ran on T's module (should be empty at the end; if not, it is listed under "Could not measure").


### 2b. The σ ledger, counted

**215 σ run** of 215 listed; each one hunk (the `hunks` field of every ledger line: 226 line(s) with 1); by class **a** 4, **b** 66, **c** 123, **d** 16, **e** 5, **f** 1; by file `api/app.py` 68, `api/session.py` 44, `api/oidc.py` 32, `console/queue.py` 18, `console/notice_read.py` 14, `console/ledger.py` 9, `console/escalation_read.py` 8, `console/quarantine_read.py` 7, `console/holds.py` 6, `console/posture.py` 5, `console/dispatch_read.py` 4. **184 reddened at least one test; 31 reddened nothing** (§3). **841 σ×module runs**, **23067 s** of summed σ wall. `git status --porcelain` empty after every σ: **True** (the driver's `clean_after`, asserted per σ). Counted by `gen_tables.py` from `ledger.jsonl` + `ledger_b.jsonl`.

The ledger itself — one row per σ, the hunk's file:line, what it breaks, the modules it ran (by phase), how many tests went red, how many of them E\*, and any fixture-red or crash — is the generated table below. The per-σ red test ids are in `ledger.jsonl` (`red`, `estar_red`); the per-test view of the same data is §2d.



| σ | class | file:line (the hunk) | what it breaks | modules run (phases) | red | E\* red | fixture/crash |
|---|---|---|---|---|---:|---:|---|
| `G4a-001-_secret-c` | c | `api/session.py:278` | a hardcoded signing key; the env secret ignored | 7 (A:7) | 1 | 1 | — |
| `G4a-002-_b64e-c` | c | `api/session.py:290` | token encoding changed (the decoder no longer round-trips) | 7 (A:7) | 41 | 19 | — |
| `G4a-003-_b64d-c` | c | `api/session.py:294` | the padding restore dropped | 7 (A:7) | 41 | 19 | — |
| `G4a-004-_sign-c` | c | `api/session.py:298` | the HMAC key dropped: a signature anyone can forge | 7 (A:7) | 1 | 1 | — |
| `G4a-005-mint_token-c` | c | `api/session.py:307` | the session TTL x1000 | 7 (A:7) | 1 | 1 | — |
| `G4a-006-_verify_token-b` | b | `api/session.py:327` | the signature check deleted | 7 (A:7) | 2 | 2 | — |
| `G4a-007-_verify_token-c` | c | `api/session.py:336` | the expiry comparison deleted | 7 (A:7) | 1 | 1 | — |
| `G4a-008-_verify_token-b` | b | `api/session.py:319` | the two-part shape check deleted (a malformed token raises) | 20 (A:7 · C:13) | 0 | 0 | — |
| `G4a-009-_verify_token-b` | b | `api/session.py:333` | the payload-is-an-object check deleted | 20 (A:7 · C:13) | 0 | 0 | — |
| `G4a-010-_mint_flow-d` | d | `api/session.py:353` | the flow cookie's type stamp not written | 1 (A:1) | 7 | 7 | — |
| `G4a-011-_read_flow-b` | b | `api/session.py:365` | the flow reader's type-stamp check deleted | 1 (A:1) | 0 | 0 | — |
| `G4a-012-_witnessed-c` | c | `api/session.py:483` | handle and display name swapped | 7 (A:7) | 10 | 6 | — |
| `G4a-013-_resolve_operator-b` | b | `api/session.py:497` | the token-tenant check deleted (a foreign token reaches the database) | 7 (A:7) | 1 | 0 | — |
| `G4a-014-_resolve_operator-b` | b | `api/session.py:506` | the op-is-a-UUID check deleted | 7 (A:7) | 1 | 0 | — |
| `G4a-015-_resolve_operator-c` | c | `api/session.py:478` | _SEAT_SELECT: the active-seat predicate dropped (all three doors) | 7 (A:7) | 1 | 1 | — |
| `G4a-016-require_operator-b` | b | `api/session.py:535` | the no-cookie refusal deleted (a cookieless request raises) | 8 (A:8) | 10 | 3 | — |
| `G4a-017-require_operator-b` | b | `api/session.py:542` | the unresolved-seat refusal deleted | 8 (A:8) | 5 | 1 | — |
| `G4a-018-storable_text-b` | b | `api/session.py:554` | the NUL refusal deleted | 9 (A:9) | 3 | 2 | — |
| `G4a-019-storable_text-b` | b | `api/session.py:560` | the lone-surrogate refusal deleted | 9 (A:9) | 1 | 0 | — |
| `G4a-020-LoginIn-c` | c | `api/session.py:574` | LoginIn: extra fields ignored, not refused | 3 (A:3) | 1 | 1 | — |
| `G4a-021-LoginIn-c` | c | `api/session.py:576` | LoginIn: the password bound widened | 3 (A:3) | 1 | 0 | — |
| `G4a-022-_whoami-c` | c | `api/session.py:598` | whoami's seat drops the named human | 7 (A:7) | 1 | 1 | — |
| `G4a-023-_set_session_cookie-c` | c | `api/session.py:616` | the session cookie loses HttpOnly | 7 (A:7) | 1 | 0 | — |
| `G4a-024-_set_session_cookie-c` | c | `api/session.py:616` | the session cookie SameSite strict -> lax | 7 (A:7) | 1 | 0 | — |
| `G4a-025-login-b` | b | `api/session.py:663` | the password retirement under a configured IdP deleted | 7 (A:7) | 2 | 2 | — |
| `G4a-026-login-b` | b | `api/session.py:665` | the login latch (SSO required, config partial) deleted | 7 (A:7) | 2 | 1 | — |
| `G4a-027-login-c` | c | `api/session.py:674` | the password is no longer checked | 7 (A:7) | 43 | 19 | — |
| `G4a-028-login-c` | c | `api/session.py:679` | a refused sign-in answers 403, not 401 | 7 (A:7) | 3 | 3 | — |
| `G4a-029-whoami-c` | c | `api/session.py:695` | whoami answers another handle | 2 (A:2) | 4 | 4 | — |
| `G4a-030-_resolve_by_subject-c` | c | `api/session.py:712` | any IdP subject resolves to a seat | 1 (A:1) | 4 | 4 | — |
| `G4a-031-oidc_start-c` | c | `api/session.py:761` | the flow cookie lax -> strict | 1 (A:1) | 0 | 0 | — |
| `G4a-032-oidc_start-e` | e | `api/session.py:744` | the issuer-mismatch branch disabled (falls to 'unreachable') | 1 (A:1) | 1 | 1 | — |
| `G4a-033-oidc_start-b` | b | `api/session.py:737` | oidc_start ignores the latch | 1 (A:1) | 1 | 1 | — |
| `G4a-034-oidc_callback-b` | b | `api/session.py:807` | the callback's state (CSRF) check deleted | 1 (A:1) | 2 | 2 | — |
| `G4a-035-oidc_callback-b` | b | `api/session.py:810` | the callback's missing-code refusal deleted | 1 (A:1) | 0 | 0 | — |
| `G4a-036-oidc_callback-d` | d | `api/session.py:835` | the used flow cookie is not deleted | 1 (A:1) | 0 | 0 | — |
| `G4a-037-oidc_callback-c` | c | `api/session.py:833` | the landing redirect 303 -> 307 | 1 (A:1) | 4 | 4 | — |
| `G4a-038-oidc_callback-b` | b | `api/session.py:829` | the no-seat refusal disabled | 1 (A:1) | 3 | 3 | — |
| `G4a-039-_redirect_uri-c` | c | `api/session.py:849` | the configured redirect URI ignored | 1 (A:1) | 0 | 0 | — |
| `G4a-040-logout-d` | d | `api/session.py:859` | logout clears nothing | 1 (A:1) | 1 | 1 | — |
| `G4a-041-_conn-d` | d | `api/session.py:252` | session._conn sets no tenant GUC (connection sigma) | 7 (A:7) | 53 | 27 | — |
| `G4a-042-_dsn-c` | c | `api/session.py:218` | session._dsn points at a closed port (connection sigma; first written as 127.0.0.2, abandoned: each connect hung ~75 s) | 7 (A:7) | 53 | 27 | — |
| `G4a-043-ct_eq-c` | c | `api/oidc.py:142` | ct_eq raises on a lone surrogate | 8 (A:8) | 1 | 0 | — |
| `G4a-044-provider-c` | c | `api/oidc.py:171` | a half-configured IdP counts as configured | 7 (A:7) | 2 | 1 | — |
| `G4a-045-provider-c` | c | `api/oidc.py:179` | the issuer's trailing slash trimmed | 7 (A:7) | 1 | 1 | — |
| `G4a-046-required-c` | c | `api/oidc.py:195` | the latch reads only '1' | 20 (A:7 · C:13) | 0 | 0 | — |
| `G4a-047-_assert_reachable-b` | b | `api/oidc.py:219` | plain http to anywhere allowed | 1 (A:1) | 2 | 0 | — |
| `G4a-048-_assert_reachable-c` | c | `api/oidc.py:216` | http loopback allowed without the test flag | 1 (A:1) | 1 | 0 | — |
| `G4a-049-_fetch-b` | b | `api/oidc.py:232` | the document size bound deleted | 1 (A:1) | 0 | 0 | — |
| `G4a-050-_fetch-b` | b | `api/oidc.py:236` | the not-an-object refusal deleted | 1 (A:1) | 0 | 0 | — |
| `G4a-051-discover-b` | b | `api/oidc.py:256` | discovery's issuer check disabled | 1 (A:1) | 1 | 1 | — |
| `G4a-052-discover-b` | b | `api/oidc.py:261` | discovery's required-endpoint check deleted | 1 (A:1) | 0 | 0 | — |
| `G4a-053-authorization_url-c` | c | `api/oidc.py:271` | the authorization request widens its scope | 1 (A:1) | 1 | 1 | — |
| `G4a-054-authorization_url-b` | b | `api/oidc.py:274` | the authorization endpoint's https check deleted | 1 (A:1) | 0 | 0 | — |
| `G4a-055-exchange_code-a` | a | `api/oidc.py:294` | the exchange ignores the advertised auth method | 1 (A:1) | 1 | 1 | — |
| `G4a-056-exchange_code-b` | b | `api/oidc.py:306` | the missing-id_token refusal deleted | 1 (A:1) | 0 | 0 | — |
| `G4a-057-fetch_jwks-c` | c | `api/oidc.py:316` | non-object JWKS entries pass through | 1 (A:1) | 0 | 0 | — |
| `G4a-058-_b64d-c` | c | `api/oidc.py:321` | oidc._b64d: the padding restore dropped | 2 (A:2) | 19 | 4 | — |
| `G4a-059-_rs256_ok-b` | b | `api/oidc.py:331` | the RSA key-type check deleted | 2 (A:2) | 0 | 0 | — |
| `G4a-060-_rs256_ok-c` | c | `api/oidc.py:338` | the minimum modulus deleted | 2 (A:2) | 1 | 0 | — |
| `G4a-061-_rs256_ok-b` | b | `api/oidc.py:341` | the signature-length check deleted | 2 (A:2) | 1 | 0 | — |
| `G4a-062-_rs256_ok-b` | b | `api/oidc.py:344` | the out-of-range signature spelling accepted | 2 (A:2) | 1 | 0 | — |
| `G4a-063-_rs256_ok-c` | c | `api/oidc.py:354` | the verifier PARSES the recovered block's tail instead of constructing the whole | 2 (A:2) | 0 | 0 | — |
| `G4a-064-_select_key-c` | c | `api/oidc.py:367` | with no kid and several RSA keys, the first is used | 2 (A:2) | 0 | 0 | — |
| `G4a-065-_select_key-b` | b | `api/oidc.py:365` | an unknown kid falls back to the first key | 2 (A:2) | 1 | 1 | — |
| `G4a-066-validate_id_token-b` | b | `api/oidc.py:404` | the RS256 alg pin deleted | 2 (A:2) | 2 | 1 | — |
| `G4a-067-validate_id_token-b` | b | `api/oidc.py:411` | the issuer check deleted | 2 (A:2) | 2 | 1 | — |
| `G4a-068-validate_id_token-b` | b | `api/oidc.py:415` | the audience check deleted | 2 (A:2) | 2 | 1 | — |
| `G4a-069-validate_id_token-b` | b | `api/oidc.py:422` | the present-azp check deleted | 2 (A:2) | 1 | 1 | — |
| `G4a-070-validate_id_token-b` | b | `api/oidc.py:424` | the multi-audience azp check deleted | 2 (A:2) | 1 | 1 | — |
| `G4a-071-validate_id_token-c` | c | `api/oidc.py:430` | the clock skew x100 | 2 (A:2) | 3 | 1 | — |
| `G4a-072-validate_id_token-b` | b | `api/oidc.py:427` | non-finite and boolean expiries accepted | 2 (A:2) | 2 | 0 | — |
| `G4a-073-validate_id_token-b` | b | `api/oidc.py:433` | the nonce binding deleted | 2 (A:2) | 2 | 1 | — |
| `G4a-074-validate_id_token-b` | b | `api/oidc.py:436` | an empty/invisible subject accepted | 2 (A:2) | 1 | 0 | — |
| `G4a-075-validation_refused-c` | c | `api/app.py:81` | every pydantic message passed through (they can quote the input) | 18 (A:6 · B:12) | 2 | 1 | — |
| `G4a-076-validation_refused-b` | b | `api/app.py:73` | the report route's fixed 422 body deleted | 6 (A:6) | 1 | 1 | — |
| `G4a-077-validation_refused-b` | b | `api/app.py:75` | the SMS webhook's fixed 400 disabled | 19 (A:7 · B2:12) | 3 | 0 | — |
| `G4a-078-validation_refused-c` | c | `api/app.py:80` | the whole loc (a key the caller chose) passed through | 20 (A:6 · C:14) | 1 | 1 | — |
| `G4a-079-_openapi-d` | d | `api/app.py:90` | the webhook's generated 422 not removed from the OpenAPI document | 1 (A:1) | 1 | 0 | — |
| `G4a-080-_server_provenance-c` | c | `api/app.py:125` | the web channel's provenance says relay | 5 (A:5) | 1 | 0 | — |
| `G4a-081-_witnessed_tier-c` | c | `api/app.py:140` | the witnessed tier overclaims | 5 (A:5) | 6 | 1 | — |
| `G4a-082-_conn-d` | d | `api/app.py:149` | app._conn is not autocommit: writes outside an explicit transaction never commit (connection sigma) | 4 (A:4) | 8 | 1 | — |
| `G4a-083-_dsn-c` | c | `api/app.py:144` | app._dsn points at a closed port (connection sigma) | 4 (A:4) | 13 | 1 | — |
| `G4a-084-_safety_line_elevated-e` | e | `api/app.py:182` | an unreadable breaker reads CLOSED (fail toward closed) | 8 (A:8) | 1 | 0 | — |
| `G4a-085-_safety_line_elevated-a` | a | `api/app.py:178` | the breaker's answer inverted | 8 (A:8) | 4 | 1 | — |
| `G4a-086-ReportIn-c` | c | `api/app.py:197` | ReportIn: a client-asserted tier/channel/provenance ignored, not refused | 4 (A:4) | 5 | 5 | — |
| `G4a-087-ReportIn-c` | c | `api/app.py:202` | ReportIn: the reporter_ref bound widened | 3 (A:3) | 1 | 1 | — |
| `G4a-088-ReportIn-c` | c | `api/app.py:203` | ReportIn: empty content admitted at the edge | 3 (A:3) | 1 | 1 | — |
| `G4a-089-ReportIn.storable_text-b` | b | `api/app.py:214` | ReportIn's text rule skipped | 8 (A:8) | 6 | 2 | — |
| `G4a-090-SmsInboundIn.storable_text-b` | b | `api/app.py:282` | SmsInboundIn's text rule skipped | 4 (A:2 · B2:2) | 3 | 0 | — |
| `G4a-091-EmailEventIn.storable_text-b` | b | `api/app.py:337` | EmailEventIn's text rule skipped | 2 (A:2) | 2 | 1 | — |
| `G4a-092-deflection_rendered-f` | f | `api/app.py:401` | the card lock dropped from the check-then-insert | 1 (A:1) | 1 | 0 | — |
| `G4a-093-deflection_rendered-b` | b | `api/app.py:411` | the no-live-deflection 409 disabled | 1 (A:1) | 1 | 1 | — |
| `G4a-094-deflection_rendered-d` | d | `api/app.py:422` | the deflection seal never staged | 1 (A:1) | 3 | 0 | — |
| `G4a-095-deflection_rendered-c` | c | `api/app.py:462` | the engaged->contact_attempted CAS predicate dropped | 1 (A:1) | 1 | 0 | — |
| `G4a-096-deflection_rendered-d` | d | `api/app.py:465` | the contact_attempted seal never staged | 1 (A:1) | 1 | 0 | — |
| `G4a-097-console_queue-c` | c | `api/app.py:505` | the queue route reads one row | 2 (A:2) | 0 | 0 | — |
| `G4a-098-console_card_evidence-c` | c | `api/app.py:533` | the evidence route reads another tenant | 1 (A:1) | 1 | 0 | — |
| `G4a-099-create_report-c` | c | `api/app.py:573` | the redirect flag inverted | 4 (A:4) | 5 | 1 | — |
| `G4a-100-create_report-c` | c | `api/app.py:560` | a queued report is told it was admitted | 4 (A:4) | 2 | 0 | — |
| `G4a-101-create_report-c` | c | `api/app.py:561` | a queued emergency report gets no deflection | 4 (A:4) | 1 | 0 | — |
| `G4a-102-create_report-c` | c | `api/app.py:547` | the web route records the SMS channel | 4 (A:4) | 2 | 1 | — |
| `G4a-103-sms_inbound-c` | c | `api/app.py:661` | a texted STOP is not a consent keyword | 3 (A:1 · B2:2) | 5 | 0 | fixture FullLoopRehearsal, LivingLoop |
| `G4a-104-sms_inbound-c` | c | `api/app.py:726` | the emergency redirect no longer leads the reply | 3 (A:1 · C2:2) | 0 | 0 | — |
| `G4a-105-sms_inbound-c` | c | `api/app.py:709` | the SMS provenance says direct | 3 (A:1 · C2:2) | 0 | 0 | — |
| `G4a-106-sms_inbound-b` | b | `api/app.py:674` | a reserved emergency word no longer forces the redirect | 3 (A:1 · B2:2) | 1 | 0 | — |
| `G4a-107-email_events-b` | b | `api/app.py:781` | an unknown ESP word is read as delivered | 1 (A:1) | 2 | 2 | — |
| `G4a-108-email_events-e` | e | `api/app.py:794` | an unmatched ref's refusal escapes (the anti-oracle broken) | 1 (A:1) | 2 | 0 | — |
| `G4a-109-email_events-c` | c | `api/app.py:302` | ESP_EVENTS: a complaint folded into a bounce | 1 (A:1) | 1 | 1 | — |
| `G4a-110-_sms_consent-c` | c | `api/app.py:853` | a repeated STOP re-supersedes (unbounded churn) | 6 (A:4 · B2:2) | 1 | 0 | — |
| `G4a-111-_sms_consent-c` | c | `api/app.py:860` | a START is recorded as a stop | 6 (A:4 · B2:2) | 1 | 0 | — |
| `G4a-112-_sms_consent-d` | d | `api/app.py:879` | the endpoint's own suppression not recorded | 6 (A:4 · B2:2) | 4 | 0 | fixture FullLoopRehearsal |
| `G4a-113-notice_page-c` | c | `api/app.py:990` | every notice state reads live | 2 (A:2) | 3 | 3 | — |
| `G4a-114-notice_page-c` | c | `api/app.py:995` | an unmapped state claims resolved | 2 (A:2) | 1 | 1 | — |
| `G4a-115-notice_page-c` | c | `api/app.py:996` | the clock expiry never read | 2 (A:2) | 2 | 2 | — |
| `G4a-116-notice_page-c` | c | `api/app.py:1000` | an over notice still counts fetches | 2 (A:2) | 3 | 3 | — |
| `G4a-117-notice_page-c` | c | `api/app.py:977` | an unknown token answers 410 | 2 (A:2) | 1 | 1 | — |
| `G4a-118-notice_page-d` | d | `api/app.py:1028` | the no-referrer header dropped | 2 (A:2) | 1 | 1 | — |
| `G4a-119-notice_page-e` | e | `api/app.py:1018` | a failing fetch record costs the reader the page | 2 (A:2) | 1 | 1 | — |
| `G4a-120-_record_fetch-c` | c | `api/app.py:1106` | the prefetch window ignored | 1 (A:1) | 3 | 3 | — |
| `G4a-121-_record_fetch-c` | c | `api/app.py:1106` | a NULL anchor never counts | 1 (A:1) | 0 | 0 | — |
| `G4a-122-_record_fetch-d` | d | `api/app.py:1116` | the first counted fetch is never sealed | 1 (A:1) | 1 | 1 | — |
| `G4a-123-_record_fetch-c` | c | `api/app.py:1097` | a re-fetch re-dates the first | 1 (A:1) | 1 | 1 | — |
| `G4a-124-_notice_html.<locals>.esc-c` | c | `api/app.py:1137` | the notice page stops escaping | 2 (A:2) | 0 | 0 | — |
| `G4a-125-_notice_html-c` | c | `api/app.py:1211` | the fetch sentence says the opposite of what happened | 2 (A:2) | 7 | 7 | — |
| `G4a-126-_notice_html-c` | c | `api/app.py:1158` | the approval sentence inverted | 2 (A:2) | 1 | 1 | — |
| `G4a-127-intake_safety_posture-c` | c | `api/app.py:1227` | the safety posture never elevates | 4 (A:4) | 4 | 1 | — |
| `G4a-128-LivenessOut-c` | c | `api/app.py:1247` | /healthz grows a field | 3 (A:3) | 2 | 0 | — |
| `G4a-129-healthz-c` | c | `api/app.py:1289` | /healthz probes the database | 1 (A:1) | 1 | 0 | — |
| `G4a-130-mount_console.<locals>.console_spa-b` | b | `api/app.py:1377` | the machine-prefix guard deleted | 1 (A:1) | 3 | 0 | — |
| `G4a-131-mount_console.<locals>.console_spa-c` | c | `api/app.py:1377` | the machine-prefix guard is case-sensitive | 1 (A:1) | 1 | 0 | — |
| `G4a-132-mount_console.<locals>.console_spa-c` | c | `api/app.py:1376` | empty segments no longer dropped | 1 (A:1) | 1 | 0 | — |
| `G4a-133-mount_console.<locals>.console_spa-b` | b | `api/app.py:1380` | a missing build serves a shell that is not there | 1 (A:1) | 1 | 0 | — |
| `G4a-134-mount_console-c` | c | `api/app.py:1352` | the static mount requires the directory | 1 (A:1) | 1 | 0 | — |
| `G4a-135-open_dispatch-b` | b | `console/dispatch_read.py:160` | the dispatch read's tenant guard deleted | 2 (A:2) | 2 | 0 | — |
| `G4a-136-open_dispatch-c` | c | `console/dispatch_read.py:53` | _PAGES: acked pages stay in the lane | 1 (A:1) | 1 | 1 | — |
| `G4a-137-open_dispatch-c` | c | `console/dispatch_read.py:82` | _ASSIGNMENTS: terminal cards' assignments stay in the lane | 1 (A:1) | 1 | 1 | — |
| `G4a-138-open_dispatch-c` | c | `console/dispatch_read.py:171` | page contact and channel swapped | 1 (A:1) | 0 | 0 | — |
| `G4a-139-read_escalations-b` | b | `console/escalation_read.py:250` | the escalations read's tenant guard deleted | 4 (A:4) | 2 | 0 | — |
| `G4a-140-read_escalations-c` | c | `console/escalation_read.py:166` | _OPEN: high-need no longer first | 3 (A:3) | 3 | 2 | — |
| `G4a-141-read_escalations-c` | c | `console/escalation_read.py:165` | _OPEN: resolved tasks listed | 3 (A:3) | 2 | 1 | — |
| `G4a-142-read_escalations-c` | c | `console/escalation_read.py:164` | _OPEN: the join's own tenant leg dropped | 3 (A:3) | 1 | 0 | — |
| `G4a-143-read_escalations-c` | c | `console/escalation_read.py:163` | _OPEN: an orphan-notice task drops out | 3 (A:3) | 2 | 0 | — |
| `G4a-144-read_escalations-c` | c | `console/escalation_read.py:258` | the notice's own owner not carried | 3 (A:3) | 1 | 0 | — |
| `G4a-145-read_holds-b` | b | `console/holds.py:177` | a malformed card id reaches the database | 1 (A:1) | 0 | 0 | — |
| `G4a-146-read_holds-b` | b | `console/holds.py:189` | a missing card is not a LookupError | 1 (A:1) | 1 | 1 | — |
| `G4a-147-read_holds-c` | c | `console/holds.py:193` | served/discharged audiences listed as holds | 1 (A:1) | 7 | 6 | — |
| `G4a-148-read_holds-c` | c | `console/holds.py:206` | resolved tasks listed as holds | 1 (A:1) | 1 | 1 | — |
| `G4a-149-read_holds-c` | c | `console/holds.py:84` | _IN_FLIGHT narrowed to one state | 1 (A:1) | 4 | 3 | — |
| `G4a-150-read_holds-b` | b | `console/holds.py:184` | the holds read's tenant guard deleted | 2 (A:2) | 2 | 0 | — |
| `G4a-151-_walk-b` | b | `console/ledger.py:184` | the ledger's canonical check disabled | 2 (A:2) | 0 | 0 | — |
| `G4a-152-_walk-b` | b | `console/ledger.py:188` | the ledger's prev-link check disabled | 2 (A:2) | 0 | 0 | — |
| `G4a-153-_walk-b` | b | `console/ledger.py:192` | the ledger's row-hash check disabled | 2 (A:2) | 0 | 0 | — |
| `G4a-154-_walk-c` | c | `console/ledger.py:200` | the walk links on the wrong value | 2 (A:2) | 2 | 0 | — |
| `G4a-155-read_ledger-c` | c | `console/ledger.py:239` | the ledger serves every card's events | 2 (A:2) | 4 | 3 | — |
| `G4a-156-read_ledger-b` | b | `console/ledger.py:240` | a card with no sealed event is not a LookupError | 2 (A:2) | 1 | 1 | — |
| `G4a-157-read_ledger-b` | b | `console/ledger.py:235` | the ledger read's tenant guard deleted | 3 (A:3) | 2 | 0 | — |
| `G4a-158-read_ledger-c` | c | `console/ledger.py:257` | the ledger claims layers it never checked | 2 (A:2) | 1 | 0 | — |
| `G4a-159-read_ledger-c` | c | `console/ledger.py:251` | the payload keys leak the actor key | 2 (A:2) | 1 | 0 | — |
| `G4a-160-_classify-c` | c | `console/notice_read.py:117` | gateway_accepted claims a read | 2 (A:2) | 3 | 1 | — |
| `G4a-161-_classify-b` | b | `console/notice_read.py:119` | a suppressed/failed rung reads presumed | 2 (A:2) | 3 | 1 | — |
| `G4a-162-_words-a` | a | `console/notice_read.py:333` | a signed notice is re-rendered | 4 (A:4) | 4 | 1 | — |
| `G4a-163-_words-c` | c | `console/notice_read.py:341` | a seal with no signed words refuses in no words | 4 (A:4) | 1 | 0 | — |
| `G4a-164-_words-e` | e | `console/notice_read.py:353` | an unwordable draft's refusal escapes the read | 4 (A:4) | 1 | 0 | — |
| `G4a-165-read_notices-b` | b | `console/notice_read.py:375` | a malformed card id reaches the database | 4 (A:4) | 1 | 0 | — |
| `G4a-166-read_notices-b` | b | `console/notice_read.py:394` | a card with no notice reads empty, not flat-refused | 4 (A:4) | 2 | 0 | — |
| `G4a-167-read_notices-c` | c | `console/notice_read.py:409` | an uncountable notice says zero | 4 (A:4) | 1 | 0 | — |
| `G4a-168-read_notices-c` | c | `console/notice_read.py:435` | the recipient count is read off the wrong lineage | 4 (A:4) | 1 | 1 | — |
| `G4a-169-read_notices-a` | a | `console/notice_read.py:422` | a draft is given an approval block | 4 (A:4) | 10 | 1 | — |
| `G4a-170-read_notices-d` | d | `console/notice_read.py:426` | the confession linkage never read | 4 (A:4) | 1 | 0 | — |
| `G4a-171-read_notices-b` | b | `console/notice_read.py:390` | the notices read's tenant guard deleted | 5 (A:5) | 2 | 0 | — |
| `G4a-172-read_notices-c` | c | `console/notice_read.py:318` | _DELIVERIES: one rung per recipient (the aggregate broken) | 4 (A:4) | 1 | 0 | — |
| `G4a-173-read_send_posture-c` | c | `console/posture.py:224` | a campus freeze reads open | 9 (A:9) | 11 | 5 | — |
| `G4a-174-read_send_posture-c` | c | `console/posture.py:243` | a platform freeze reads as the campus's | 9 (A:9) | 2 | 0 | — |
| `G4a-175-read_send_posture-d` | d | `console/posture.py:246` | the standing freeze names nobody | 9 (A:9) | 7 | 1 | — |
| `G4a-176-read_send_posture-c` | c | `console/posture.py:235` | the beat never read | 9 (A:9) | 5 | 0 | — |
| `G4a-177-read_send_posture-c` | c | `console/posture.py:79` | _FENCE: a missing platform row reads OPEN (fail open) | 9 (A:9) | 0 | 0 | — |
| `G4a-178-read_quarantine-b` | b | `console/quarantine_read.py:268` | the quarantine read's tenant guard deleted | 3 (A:3) | 2 | 0 | — |
| `G4a-179-read_quarantine-c` | c | `console/quarantine_read.py:156` | _OPEN: oldest first | 2 (A:2) | 1 | 0 | — |
| `G4a-180-read_quarantine-c` | c | `console/quarantine_read.py:155` | _OPEN: reconciled rows stay on the surface | 2 (A:2) | 1 | 0 | — |
| `G4a-181-_row-c` | c | `console/quarantine_read.py:298` | every quarantined row offers re-admission | 2 (A:2) | 2 | 1 | — |
| `G4a-182-_row-c` | c | `console/quarantine_read.py:306` | the claimed lane never read | 2 (A:2) | 4 | 0 | — |
| `G4a-183-_row-b` | b | `console/quarantine_read.py:289` | a non-object payload is not defended | 2 (A:2) | 1 | 0 | — |
| `G4a-184-_row-c` | c | `console/quarantine_read.py:299` | the claimed channel reads the tier | 2 (A:2) | 1 | 0 | — |
| `G4a-185-_assume_reader-d` | d | `console/queue.py:63` | the console reads never drop to the reduced role | 5 (A:5) | 1 | 0 | — |
| `G4a-186-_refuse_a_busy_connection-b` | b | `console/queue.py:76` | read_evidence accepts a busy connection | 2 (A:2) | 1 | 0 | — |
| `G4a-187-read_queue-b` | b | `console/queue.py:316` | a zero limit is not refused | 4 (A:4) | 1 | 0 | — |
| `G4a-188-read_queue-b` | b | `console/queue.py:326` | read_queue accepts a busy connection | 4 (A:4) | 1 | 0 | — |
| `G4a-189-read_queue-c` | c | `console/queue.py:351` | the page is read at two snapshots | 4 (A:4) | 1 | 0 | — |
| `G4a-190-read_queue-c` | c | `console/queue.py:376` | the queue's tenant context outlives the call | 4 (A:4) | 1 | 0 | — |
| `G4a-191-read_queue-c` | c | `console/queue.py:378` | the cursor never advances | 4 (A:4) | 1 | 0 | — |
| `G4a-192-read_queue-c` | c | `console/queue.py:389` | the total is the page's, not the set's | 4 (A:4) | 3 | 0 | — |
| `G4a-193-read_queue-c` | c | `console/queue.py:398` | the degraded banner reads the first row only | 4 (A:4) | 2 | 0 | — |
| `G4a-194-QueuePage.truncated-c` | c | `console/queue.py:282` | an exact page claims truncation | 1 (A:1) | 2 | 0 | — |
| `G4a-195-read_evidence-c` | c | `console/queue.py:470` | evidence in reverse step order | 2 (A:2) | 0 | 0 | — |
| `G4a-196-read_evidence-d` | d | `console/queue.py:452` | read_evidence never drops to the reduced role | 2 (A:2) | 0 | 0 | — |
| `G4a-197-EvidenceRow-c` | c | `console/queue.py:427` | EvidenceRow.claim typed as an object only | 3 (A:3) | 0 | 0 | — |
| `G4a-198-read_queue-c` | c | `console/queue.py:56` | the console reads assume the owner role | 4 (A:4) | 1 | 0 | — |
| `G4a-199-<module>-c` | c | `api/app.py:1392` | a route registered below the SPA mount (text sigma on app.py) | 26 (A:5 · B2:21) | 2 | 0 | — |
| `G4a-200-<module>-c` | c | `api/app.py:1392` | the SPA fallback mounted twice (text sigma on app.py) | 24 (A:3 · B2:21) | 1 | 0 | — |
| `G4a-201-_record_fetch-c` | c | `api/app.py:1125` | the page-fetch seal names a human actor (an unclassified human-actor site) | 2 (A:2) | 1 | 0 | — |
| `G4a-202-whoami-b` | b | `api/session.py:689` | whoami is no longer behind the acting-plane guard | 3 (A:3) | 15 | 9 | — |
| `G4a-203-_openapi-d` | d | `api/app.py:91` | the OpenAPI document drops the report body's schema (the D-003 seam) | 1 (A:1) | 1 | 0 | — |
| `G4a-204-mount_console-c` | c | `api/app.py:1355` | the SPA fallback answers every method | 2 (A:2) | 2 | 0 | — |
| `G4a-205-mount_console.<locals>.console_spa-c` | c | `api/app.py:1384` | a client-routed path never gets the SPA shell (returned-value class) | 1 (A:1) | 4 | 0 | — |
| `G4a-206-healthz-b` | b | `api/app.py:1250` | /healthz put behind the operator gate (the public answer refused) | 2 (A:2) | 3 | 0 | — |
| `G4a-207-read_queue-c` | c | `console/queue.py:116` | _SQL: the page ordered by arrival before the law's rank (ordering class) | 4 (A:4) | 3 | 0 | — |
| `G4a-208-read_queue-c` | c | `console/queue.py:186` | _BACKLOG_SQL: the waiting and deferred counts swapped | 4 (A:4) | 3 | 0 | — |
| `G4a-209-read_queue-c` | c | `console/queue.py:94` | _SQL: the floored flag never read | 4 (A:4) | 1 | 0 | — |
| `G4a-210-read_queue-c` | c | `console/queue.py:95` | _SQL: every row reads as understood | 4 (A:4) | 5 | 0 | — |
| `G4a-211-read_notices-c` | c | `console/notice_read.py:434` | the notice's expiry never read (the triad's third lock) | 4 (A:4) | 1 | 0 | — |
| `G4a-212-read_escalations-c` | c | `console/escalation_read.py:256` | the task's own reason not carried | 3 (A:3) | 2 | 1 | — |
| `G4a-213-read_escalations-c` | c | `console/escalation_read.py:257` | the high-need flag never carried | 3 (A:3) | 4 | 2 | — |
| `G4a-214-notice_page-c` | c | `api/app.py:887` | the member's notice page moved off /n/ (so the SPA fallback answers /n/<token>) | 3 (A:3) | 17 | 15 | — |
| `G4a-215-login-c` | c | `api/session.py:674` | the password is no longer checked (027's class, correctly typed) | 7 (A:7) | 3 | 3 | — |


### 2c. The verdict table per module (generated from the per-test dispositions of §2d)


| module | tests | KEEP (named E\*) | KEEP (§5) | KEEP (§5, added by reading) | KEEP (§5 on the ACCOUNT reading) | KEEP (§5, PR-17 control) | KEEP (sealed C(T)) | KEEP | FOLD-or-DELETE | DELETE | DELETE-IF | UNDECIDED | REMAINS | NOT MEASURED |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `test_api` | 23 | 10 | 1 | 1 | 0 | 0 | 0 | 8 | 3 | 0 | 0 | 0 | 0 | 0 |
| `test_console` | 55 | 0 | 22 | 9 | 0 | 0 | 0 | 13 | 0 | 0 | 7 | 0 | 4 | 0 |
| `test_console_escalations` | 20 | 3 | 7 | 0 | 1 | 0 | 0 | 2 | 5 | 0 | 0 | 1 | 1 | 0 |
| `test_console_ledger` | 9 | 3 | 5 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| `test_console_notices` | 16 | 0 | 3 | 1 | 0 | 0 | 0 | 5 | 6 | 0 | 0 | 0 | 1 | 0 |
| `test_console_route_guard` | 7 | 0 | 6 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `test_console_text_boundary` | 8 | 1 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `test_health_seam` | 31 | 1 | 2 | 1 | 0 | 0 | 4 | 12 | 1 | 0 | 0 | 9 | 1 | 0 |
| `test_human_act_actor` | 10 | 0 | 0 | 0 | 4 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 3 | 0 |
| `test_oidc_expiry` | 11 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| `test_reason_visible` | 22 | 3 | 13 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 4 | 0 |
| `test_session` | 18 | 9 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `test_session_oidc` | 40 | 29 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| **all** | **270** | **59** | **94** | **12** | **5** | **1** | **4** | **42** | **19** | **0** | **8** | **12** | **14** | **0** |


**Counted (from the table's last row):** 217 KEEP of 270 — KEEP 42, KEEP (named E\*) 59, KEEP (sealed C(T)) 4, KEEP (§5 on the ACCOUNT reading) 5, KEEP (§5) 94, KEEP (§5, PR-17 control) 1, KEEP (§5, added by reading) 12; FOLD-or-DELETE 19 (by my reading, §5: DELETE 4, FOLD 15); DELETE (nothing caught) 0; DELETE-IF 8; UNDECIDED 12; REMAINS 14; NOT MEASURED 0.


**The carve-out, confirmed, rejected and added** (`carve_final.json`, generated by `decide_carve.py`, whose three hand-written lists — REJECT, ACCOUNT, ADD, with their reasons — are the investigator's reading; the reasons are repeated in each test's entry below). The first-sight rule gives **172** at this tree: **151 firm** (106 module-wide `(M)` + 45 by name `(N)`) and **21 candidates**. Counted by decision: of the 106 `(M)`: 42 are E\*, 54 confirmed, 1 named a PR-17 control, **9 rejected** (each witnesses a pass or a read, not a refusal: `test_reason_visible` 6 — three predicate/edge passes and three non-refusal reads; `test_oidc_expiry` 2 passes; `test_session_oidc`'s unconfigured-posture pass). Of the 45 `(N)`: 5 are E\*, 35 confirmed by reading, **5 rejected** because the matching keyword is incidental (`test_health_seam` "TENANT" in a configuration fault and "without a session" on the public route; `test_console_escalations` "SUPPRESSED" as a display; `test_human_act_actor` "reporter/ANONYMOUS" as an intake shape; `test_console` "shred" in a labelling honesty). Of the 21 candidates: 5 are E\*, **5 confirmed** (two refusals that keep the reduced reader's role and tenant from leaking into a caller's transaction, a body naming the resolver refused, the reader denied the task tables and the chain tables), **5 carved only on the ACCOUNT reading** (a human act refused without its named human — G4b's broader reading, tagged so the orchestrator can narrow), and **6 go to the table**. **12 tests the name rule missed are carved by reading** (the reduced-reader shield of `test_console`, a 422 that echoes nothing, no recipient identity on the operator surface, and the machine-prefix bypass on the SPA gate). `test_console_route_guard::…test_the_WALK_IS_NOT_VACUOUS` is named a **PR-17 control** (it certifies the require_operator census); `test_session::…test_the_signing_bites_when_the_SECRET_is_sabotaged` would be one too (it certifies the signature guard), but it is a member of the named E\*, and is counted there. The four `test_health_seam.DockerfileDeclaration` tests read only sealed bytes (`Dockerfile`, `packages/spine/pyproject.toml`) — no σ may touch them (inventory §6b rule 6), so they are **KEEP (sealed C(T))** until the orchestrator rules a method.

### 2d. Per-test entries (generated)

Each entry: the disposition and its reason; C(T) as traced (the G4a-owned code objects its body ran; the count of other groups' functions by owner); the first-sight carve and the decision; the σ that reddened T; the σ over its own C(T) that ran on its module and left it green; and, for each reddening σ, how many E\* tests (other than T) went red and in which modules. Every σ's diff is `sigma/G4a-<nnn>.diff`, T's run line is `sigma/G4a-<nnn>/<T's module>.json` (+`.log`), the E\* run lines are `sigma/G4a-<nnn>/<E's module>.json` (and `sigma/G4a-<nnn>-B/…` for the supplementary pass), each produced by `SPINE_TEST_WORKER=4543 python3 run_tests.py <module> <out.json>` from the worktree root with σ applied (`sab.py`, `sab_b.py`).

*⟨sign-in/guard path⟩ abbreviates, where at least 12 of them ran, the 18 code objects a signed-in request runs: `api/session.py` `_b64d _b64e _conn _dsn _resolve_operator _secret _set_session_cookie _sign _verify_token _whoami _witnessed login mint_token require_operator storable_text` and `api/oidc.py` `ct_eq provider required`. "n hot σ (a…b)" counts the hot σ (§2a) over T's C(T) that left T green, first and last id.*


### `test_api`

- **`ApiEvidenceTest.test_the_EVIDENCE_endpoint_carries_the_shield_it_did_not_write`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): _conn, _dsn, console_card_evidence, _assume_reader, _refuse_a_busy_connection, read_evidence · other groups' functions: G1 1 · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: G4a-083, G4a-098 · green although σ ∈ C(T): G4a-185, G4a-186, G4a-195, G4a-196, 1 hot σ (082…082).
  E\* on each reddening σ: G4a-083 → 1 (test_api); G4a-098 → 0.
- **`ApiSliceTest.test_a_CONSOLE_routes_422_carries_nothing_the_caller_sent`** — **KEEP (§5, added by reading)**: PRIV — a refusal echoes nothing the caller sent (the sign-in password included).
  C(T) G4a-owned (traced, body): validation_refused, storable_text · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (PRIV — a refusal echoes nothing the caller sent (the sign-in password included)).
  T red on: G4a-021, G4a-075 · green although σ ∈ C(T): 5 hot σ (018…078).
  E\* on each reddening σ: G4a-021 → 0; G4a-075 → 1 (test_cascade_cancel).
- **`ApiSliceTest.test_channel_and_tier_are_server_derived`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-081, G4a-102; E\* red on them: test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE; conditional on G1, G3a, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, _server_provenance, _witnessed_tier, create_report, storable_text · other groups' functions: G1 21, G3a 2, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-081, G4a-082, G4a-083, G4a-102 · green although σ ∈ C(T): G4a-080, G4a-084, G4a-085, G4a-089, G4a-099, G4a-100, G4a-101, 2 hot σ (018…019).
  E\* on each reddening σ: G4a-081 → 1 (test_full_loop_rehearsal); G4a-082 → 1 (test_api); G4a-083 → 1 (test_api); G4a-102 → 1 (test_full_loop_rehearsal).
- **`ApiSliceTest.test_deflection_seal_malformed_id_is_422`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): validation_refused · other groups' functions: none · first sight: -; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: none · green although σ ∈ C(T): 4 hot σ (075…078).
- **`ApiSliceTest.test_deflection_seal_refused_without_live_deflection`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, _server_provenance, _witnessed_tier, create_report, deflection_rendered, storable_text · other groups' functions: G1 21, G3a 2, G5 2 · first sight: CANDIDATE; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-082, G4a-083, G4a-093, G4a-099 · green although σ ∈ C(T): G4a-080, G4a-081, G4a-084, G4a-085, G4a-089, G4a-092, G4a-094, G4a-095, G4a-096, G4a-100, G4a-101, G4a-102, 2 hot σ (018…019).
  E\* on each reddening σ: G4a-082 → 0; G4a-083 → 0; G4a-093 → 0; G4a-099 → 0.
- **`ApiSliceTest.test_deflection_seal_stages_at_confirmed_render`** — **KEEP**: the only witness of G4a-094 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, _server_provenance, _witnessed_tier, create_report, deflection_rendered, storable_text · other groups' functions: G1 13, G3a 2, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-082, G4a-083, G4a-094, G4a-099 · green although σ ∈ C(T): G4a-080, G4a-081, G4a-084, G4a-085, G4a-089, G4a-092, G4a-093, G4a-095, G4a-096, G4a-100, G4a-101, G4a-102, 2 hot σ (018…019).
  E\* on each reddening σ: G4a-082 → 1 (test_api); G4a-083 → 1 (test_api); G4a-094 → 0; G4a-099 → 1 (test_api).
- **`ApiSliceTest.test_deflection_seal_survives_concurrency`** — **KEEP**: the only witness of G4a-092, G4a-094 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, _server_provenance, _witnessed_tier, create_report, deflection_rendered, storable_text · other groups' functions: G1 13, G3a 2, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-082, G4a-083, G4a-092, G4a-094 · green although σ ∈ C(T): G4a-080, G4a-081, G4a-084, G4a-085, G4a-089, G4a-093, G4a-095, G4a-096, G4a-099, G4a-100, G4a-101, G4a-102, 2 hot σ (018…019).
  E\* on each reddening σ: G4a-082 → 1 (test_api); G4a-083 → 1 (test_api); G4a-092 → 0; G4a-094 → 0.
- **`ApiSliceTest.test_emergency_deflection_does_not_wait_on_the_queue`** — **KEEP**: the only witness of G4a-100, G4a-101 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, _server_provenance, _witnessed_tier, create_report, storable_text · other groups' functions: G1 20, G3a 2, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-081, G4a-082, G4a-083, G4a-100, G4a-101 · green although σ ∈ C(T): G4a-080, G4a-084, G4a-085, G4a-089, G4a-099, G4a-102, 2 hot σ (018…019).
  E\* on each reddening σ: G4a-081 → 1 (test_full_loop_rehearsal); G4a-082 → 1 (test_api); G4a-083 → 1 (test_api); G4a-100 → 0; G4a-101 → 0.
- **`ApiSliceTest.test_emergency_text_returns_redirect_flag`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-099; E\* red on them: test_api.ApiSliceTest.test_deflection_seal_refused_without_live_deflection; conditional on G1, G3a, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, _server_provenance, _witnessed_tier, create_report, storable_text · other groups' functions: G1 13, G3a 2, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-083, G4a-099 · green although σ ∈ C(T): G4a-080, G4a-081, G4a-084, G4a-085, G4a-089, G4a-100, G4a-101, G4a-102, 3 hot σ (018…082).
  E\* on each reddening σ: G4a-083 → 1 (test_api); G4a-099 → 1 (test_api).
- **`ApiSliceTest.test_empty_content_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, validation_refused, storable_text · other groups' functions: none · first sight: CANDIDATE; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-088 · green although σ ∈ C(T): G4a-089, 6 hot σ (018…078).
  E\* on each reddening σ: G4a-088 → 0.
- **`ApiSliceTest.test_every_bad_REPORT_body_gets_the_fixed_422_under_a_root_path_too`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, validation_refused, storable_text · other groups' functions: none · first sight: -; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-018, G4a-076, G4a-086, G4a-089 · green although σ ∈ C(T): 4 hot σ (019…078).
  E\* on each reddening σ: G4a-018 → 1 (test_console_text_boundary); G4a-076 → 0; G4a-086 → 4 (test_api); G4a-089 → 1 (test_cascade_cancel).
- **`ApiSliceTest.test_flood_queues_at_the_edge_and_says_so_honestly`** — **KEEP**: the only witness of G4a-100 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, _server_provenance, _witnessed_tier, create_report, storable_text · other groups' functions: G1 20, G3a 2, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-081, G4a-082, G4a-083, G4a-100 · green although σ ∈ C(T): G4a-080, G4a-084, G4a-085, G4a-089, G4a-099, G4a-101, G4a-102, 2 hot σ (018…019).
  E\* on each reddening σ: G4a-081 → 1 (test_full_loop_rehearsal); G4a-082 → 1 (test_api); G4a-083 → 1 (test_api); G4a-100 → 0.
- **`ApiSliceTest.test_forged_tier_and_channel_refused_at_the_edge`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, validation_refused, storable_text · other groups' functions: none · first sight: FIRM(N); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-086 · green although σ ∈ C(T): G4a-089, 6 hot σ (018…078).
  E\* on each reddening σ: G4a-086 → 4 (test_api).
- **`ApiSliceTest.test_handoff_confirmed_without_a_session_is_401`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): require_operator · other groups' functions: none · first sight: FIRM(N); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-016 · green although σ ∈ C(T): 1 hot σ (017…017).
  E\* on each reddening σ: G4a-016 → 2 (test_health_seam, test_session).
- **`ApiSliceTest.test_invalid_tier_is_refused_typed`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, validation_refused, storable_text · other groups' functions: none · first sight: CANDIDATE; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-086 · green although σ ∈ C(T): G4a-089, 6 hot σ (018…078).
  E\* on each reddening σ: G4a-086 → 4 (test_api).
- **`ApiSliceTest.test_openapi_schema_emits_the_seam`** — **KEEP**: the only witness of G4a-203 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _openapi · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-203 · green although σ ∈ C(T): G4a-079.
  E\* on each reddening σ: G4a-203 → 0.
- **`ApiSliceTest.test_oversize_reporter_ref_refused_door_f3`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, validation_refused, storable_text · other groups' functions: none · first sight: FIRM(N); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-087 · green although σ ∈ C(T): G4a-089, 6 hot σ (018…078).
  E\* on each reddening σ: G4a-087 → 0.
- **`ApiSliceTest.test_provenance_is_server_derived_door_f2`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, validation_refused, storable_text · other groups' functions: none · first sight: -; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-086 · green although σ ∈ C(T): G4a-089, 6 hot σ (018…078).
  E\* on each reddening σ: G4a-086 → 4 (test_api).
- **`ApiSliceTest.test_provenance_shape_enforced_at_the_edge`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, validation_refused, storable_text · other groups' functions: none · first sight: -; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-086 · green although σ ∈ C(T): G4a-089, 6 hot σ (018…078).
  E\* on each reddening σ: G4a-086 → 4 (test_api).
- **`ApiSliceTest.test_server_seals_its_own_provenance`** — **KEEP**: the only witness of G4a-080 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, _server_provenance, _witnessed_tier, create_report, storable_text · other groups' functions: G1 21, G3a 2, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-080, G4a-082, G4a-083 · green although σ ∈ C(T): G4a-081, G4a-084, G4a-085, G4a-089, G4a-099, G4a-100, G4a-101, G4a-102, 2 hot σ (018…019).
  E\* on each reddening σ: G4a-080 → 0; G4a-082 → 1 (test_api); G4a-083 → 1 (test_api).
- **`ApiSliceTest.test_the_OPENAPI_document_declares_the_answers_the_wire_gives`** — **KEEP**: the only witness of G4a-079 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _openapi · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-079 · green although σ ∈ C(T): G4a-203.
  E\* on each reddening σ: G4a-079 → 0.
- **`ApiSliceTest.test_the_confirmed_render_ADVANCES_the_overlay_and_seals_it`** — **KEEP**: the only witness of G4a-094, G4a-095, G4a-096 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, _server_provenance, _witnessed_tier, create_report, deflection_rendered, storable_text · other groups' functions: G1 13, G3a 2, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-082, G4a-083, G4a-094, G4a-095, G4a-096, G4a-099 · green although σ ∈ C(T): G4a-080, G4a-081, G4a-084, G4a-085, G4a-089, G4a-092, G4a-093, G4a-100, G4a-101, G4a-102, 2 hot σ (018…019).
  E\* on each reddening σ: G4a-082 → 1 (test_api); G4a-083 → 1 (test_api); G4a-094 → 0; G4a-095 → 0; G4a-096 → 0; G4a-099 → 1 (test_api).
- **`ApiSliceTest.test_typed_report_lands_through_the_api`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-099; E\* red on them: test_api.ApiSliceTest.test_deflection_seal_refused_without_live_deflection; conditional on G1, G3a, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, _server_provenance, _witnessed_tier, create_report, storable_text · other groups' functions: G1 21, G3a 2, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-083, G4a-099 · green although σ ∈ C(T): G4a-080, G4a-081, G4a-084, G4a-085, G4a-089, G4a-100, G4a-101, G4a-102, 3 hot σ (018…082).
  E\* on each reddening σ: G4a-083 → 1 (test_api); G4a-099 → 1 (test_api).

### `test_console`

- **`ConsoleReadPathTest.test_BOTH_console_roles_are_unprivileged`** — **KEEP (§5)**: first-sight tenancy/RLS — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_ELEVATED_content_is_withheld_but_the_card_still_APPEARS`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_EVERY_console_view_is_owned_by_the_unprivileged_role`** — **KEEP (§5)**: first-sight tenancy/RLS — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_NO_tenant_context_returns_NOTHING`** — **KEEP (§5)**: first-sight tenancy/RLS — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports`** — **DELETE-IF**: nothing caught by G4a's σ over its owned C(T); final only if G6's σ also catch nothing (G6: the class builds PostgreSQL and the test reads what the schema returns).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_RAW_is_never_rendered_as_UNDERSTOOD`** — **KEEP**: the only witness of G4a-210 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-210 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209.
  E\* on each reddening σ: G4a-210 → 0.
- **`ConsoleReadPathTest.test_READ_QUEUE_ITSELF_reduces_the_role`** — **KEEP (§5, added by reading)**: PRIV — the console read drops to the reduced role.
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (PRIV — the console read drops to the reduced role).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_READ_QUEUE_does_not_leak_the_tenant_context_it_sets`** — **KEEP (§5)**: first-sight tenancy/RLS, non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS, non-disclosure — confirmed by reading).
  T red on: G4a-190 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-190 → 0.
- **`ConsoleReadPathTest.test_TERMINAL_cards_are_not_in_the_operators_work_queue`** — **DELETE-IF**: nothing caught by G4a's σ over its owned C(T); final only if G6's σ also catch nothing (G6: the class builds PostgreSQL and the test reads what the schema returns).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_WITHHELD_is_CARD_scoped_not_representative_scoped`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_X2_the_shield_resolves_at_READ_TIME_from_the_ancestors_CURRENT_level`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 18 · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_a_FOREIGN_tenants_cards_are_absent_AND_a_superuser_sees_them`** — **KEEP (§5)**: first-sight tenancy/RLS — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_a_MERGE_that_REPOINTS_a_report_LAUNDERS_the_shred_TRIPWIRE`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 1, G5 3 · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_a_NON_ARRAY_source_refs_withholds_instead_of_KILLING_the_view`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 1 · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_a_SHREDDED_card_is_not_an_EMPTY_one`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: G5 4 · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_a_SHREDDED_card_withholds_its_evidence_and_its_DIGEST`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 1, G5 3 · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_a_ZERO_limit_is_refused_rather_than_reporting_a_false_total`** — **KEEP**: the only witness of G4a-187 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): read_queue · other groups' functions: none · first sight: CANDIDATE; carve: TABLE (carve rejected: a candidate: an argument refusal, not a security refusal).
  T red on: G4a-187 · green although σ ∈ C(T): G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-187 → 0.
- **`ConsoleReadPathTest.test_a_card_with_NO_REPORTS_is_a_phantom_in_NEITHER`** — **DELETE-IF**: nothing caught by G4a's σ over its owned C(T); final only if G1, G5, G6's σ also catch nothing (G6: the class builds PostgreSQL and the test reads what the schema returns).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: G1 1, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_a_role_that_cannot_assume_the_reader_fails_BY_NAME`** — **KEEP (§5, added by reading)**: PRIV — a role that cannot drop privilege fails loudly, never reads as the owner.
  C(T) G4a-owned (traced, body): _assume_reader, read_queue · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (PRIV — a role that cannot drop privilege fails loudly, never reads as the owner).
  T red on: G4a-185 · green although σ ∈ C(T): G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-185 → 0.
- **`ConsoleReadPathTest.test_a_shredded_ancestor_on_ANOTHER_CARD_still_withholds`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 1, G5 3 · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_an_ANCESTRY_THAT_CANNOT_BE_RESOLVED_fails_CLOSED`** — **KEEP (§5, added by reading)**: PRIV — the shield fails closed.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (PRIV — the shield fails closed).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_an_ELEVATED_and_SHREDDED_card_says_BOTH`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: G5 4 · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_an_ELEVATED_cards_EXISTENCE_is_scoped_from_the_implicated_seat`** — **KEEP (§5, added by reading)**: PRIV — existence scoping of an elevated card.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (PRIV — existence scoping of an elevated card).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_an_EMPTY_report_nobody_shredded_is_not_called_shredded`** — **DELETE-IF**: nothing caught by G4a's σ over its owned C(T); final only if G6's σ also catch nothing (G6: the class builds PostgreSQL and the test reads what the schema returns).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: FIRM(N); carve: TABLE (carve rejected: a labelling honesty (empty is not shredded); the shred keyword is incidental).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_read_evidence_REFUSES_a_connection_already_in_a_transaction`** — **KEEP (§5)**: TENANT — the reduced role and tenant context must not leak into the caller's transaction.
  C(T) G4a-owned (traced, body): _assume_reader, _refuse_a_busy_connection, read_evidence · other groups' functions: G1 1 · first sight: CANDIDATE; carve: KEEP§5 (TENANT — the reduced role and tenant context must not leak into the caller's transaction).
  T red on: G4a-186 · green although σ ∈ C(T): G4a-185, G4a-195, G4a-196.
  E\* on each reddening σ: G4a-186 → 0.
- **`ConsoleReadPathTest.test_read_queue_REFUSES_a_connection_already_in_a_transaction`** — **KEEP (§5)**: TENANT — same, for the queue.
  C(T) G4a-owned (traced, body): read_queue · other groups' functions: none · first sight: CANDIDATE; carve: KEEP§5 (TENANT — same, for the queue).
  T red on: G4a-188 · green although σ ∈ C(T): G4a-187, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-188 → 0.
- **`ConsoleReadPathTest.test_the_BACKLOG_behind_the_queue_is_VISIBLE`** — **KEEP**: the only witness of G4a-208 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-208 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-208 → 0.
- **`ConsoleReadPathTest.test_the_BACKLOG_belt_holds_without_RLS_too`** — **KEEP (§5)**: first-sight tenancy/RLS — confirmed by reading.
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS — confirmed by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_the_BACKLOG_clock_reports_the_OLDEST_wait`** — **KEEP**: the only witness of G4a-208 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-208 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-208 → 0.
- **`ConsoleReadPathTest.test_the_CLEARED_VIEWER_branch_is_OWED_and_this_is_its_tripwire`** — **REMAINS**: no traced product function in its body: it asserts the schema's own behaviour (G6's untraced SQL) or reads bytes as text, and no G4a σ reddened it.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_CONSOLE_and_the_FLOOR_agree_on_every_card`** — **KEEP**: the only witness of G4a-207 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: G1 1, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-207 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-208, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-207 → 0.
- **`ConsoleReadPathTest.test_the_EXISTENCE_SCOPING_debt_has_a_tripwire`** — **REMAINS**: no traced product function in its body: it asserts the schema's own behaviour (G6's untraced SQL) or reads bytes as text, and no G4a σ reddened it.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_FLOOR_refuses_a_mismatched_tenant_context`** — **KEEP (§5)**: first-sight tenancy/RLS, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 1, G5 2 · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS, refusal (generic) — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_MODEL_FREE_tier_sorts_ahead_of_arrival_order`** — **KEEP**: the only witness of G4a-207 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-207 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-208, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-207 → 0.
- **`ConsoleReadPathTest.test_the_OWNER_holds_exactly_the_columns_it_needs`** — **KEEP (§5, added by reading)**: PRIV — the definer's column grants exclude the reporter.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (PRIV — the definer's column grants exclude the reporter).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update`** — **DELETE-IF**: nothing caught by G4a's σ over its owned C(T); final only if G6's σ also catch nothing (G6: the class builds PostgreSQL and the test reads what the schema returns).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_the_backlog_SAYS_which_part_the_damper_is_holding`** — **KEEP**: the only witness of G4a-208 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-208 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-208 → 0.
- **`ConsoleReadPathTest.test_the_banner_fires_on_RAW_DEGRADED_ALONE_not_on_every_non_understood`** — **KEEP**: the only witness of G4a-193, G4a-210 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-193, G4a-210 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-198, G4a-207, G4a-208, G4a-209.
  E\* on each reddening σ: G4a-193 → 0; G4a-210 → 0.
- **`ConsoleReadPathTest.test_the_cursor_REACHES_what_truncated_only_named`** — **KEEP**: the only witness of G4a-191, G4a-192, G4a-194, G4a-207 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): QueuePage.truncated, _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-191, G4a-192, G4a-194, G4a-207 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-193, G4a-198, G4a-208, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-191 → 0; G4a-192 → 0; G4a-194 → 0; G4a-207 → 0.
- **`ConsoleReadPathTest.test_the_page_carries_5_8s_NAMED_banner`** — **KEEP**: the only witness of G4a-192, G4a-193 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): QueuePage.truncated, _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-192, G4a-193 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-194, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-192 → 0; G4a-193 → 0.
- **`ConsoleReadPathTest.test_the_page_is_read_at_ONE_snapshot`** — **KEEP**: the only witness of G4a-189 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-189 · green although σ ∈ C(T): none.
  E\* on each reddening σ: G4a-189 → 0.
- **`ConsoleReadPathTest.test_the_projection_type_carries_no_reporter_field`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_queue_SAYS_when_it_truncated`** — **KEEP**: the only witness of G4a-192, G4a-194 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): QueuePage.truncated, _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-192, G4a-194 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-192 → 0; G4a-194 → 0.
- **`ConsoleReadPathTest.test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards`** — **DELETE-IF**: nothing caught by G4a's σ over its owned C(T); final only if G6's σ also catch nothing (G6: the class builds PostgreSQL and the test reads what the schema returns).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_the_queue_says_WHY_a_card_was_floored`** — **KEEP**: the only witness of G4a-209 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-209 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-210.
  E\* on each reddening σ: G4a-209 → 0.
- **`ConsoleReadPathTest.test_the_queue_sorts_by_the_LAWS_secondary_key`** — **DELETE-IF**: nothing caught by G4a's σ over its owned C(T); final only if G6's σ also catch nothing (G6: the class builds PostgreSQL and the test reads what the schema returns).
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_the_reader_is_SEALED_OUT_of_the_base_table_yet_still_works`** — **KEEP (§5, added by reading)**: PRIV — the reader is denied the base tables.
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (PRIV — the reader is denied the base tables).
  T red on: G4a-198 · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-207, G4a-208, G4a-209, G4a-210.
  E\* on each reddening σ: G4a-198 → 0.
- **`ConsoleReadPathTest.test_the_reader_reaches_NOTHING_ELSE_in_the_whole_database`** — **KEEP (§5, added by reading)**: PRIV — the reader's reach is exactly its views.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (PRIV — the reader's reach is exactly its views).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_readers_membership_is_COUPLED_to_whoever_applied_0015`** — **KEEP (§5, added by reading)**: PRIV — the reader grant's coupling, pinned.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (PRIV — the reader grant's coupling, pinned).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_scoping_demands_ELEVATION_not_just_a_recorded_scope`** — **KEEP (§5, added by reading)**: PRIV — existence scoping demands elevation.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (PRIV — existence scoping demands elevation).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_shield_walks_EVERY_ancestor_not_just_the_first`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 1 · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_tenant_BELT_holds_even_when_RLS_DOES_NOT`** — **KEEP (§5)**: first-sight tenancy/RLS — confirmed by reading.
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 1 · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS — confirmed by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_views_COMMENT_names_every_state_it_can_RETURN`** — **REMAINS**: no traced product function in its body: it asserts the schema's own behaviour (G6's untraced SQL) or reads bytes as text, and no G4a σ reddened it.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleReadPathTest.test_the_views_OWN_tenant_predicate_holds_without_RLS`** — **KEEP (§5)**: first-sight tenancy/RLS — confirmed by reading.
  C(T) G4a-owned (traced, body): _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS — confirmed by reading).
  T red on: none · green although σ ∈ C(T): G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210.
- **`ConsoleReadPathTest.test_waiting_tripwire_is_a_LOWER_bound_and_only_ever_grows`** — **REMAINS**: no G4a-owned function in its body; its code is G1 (4), G3a (2), G5 (2); and G6 (the schema its class builds).
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 4, G3a 2, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.

### `test_console_escalations`

- **`Escalations.test_HIGH_NEED_sorts_FIRST_the_loud_ones_the_seat_meets_first`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-140; E\* red on them: test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE, test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS; conditional on G1, G2, G3a, G3b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): read_escalations · other groups' functions: G1 2, G2 29, G3a 12, G3b 15, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-140 · green although σ ∈ C(T): G4a-139, G4a-141, G4a-142, G4a-143, G4a-144, G4a-212, G4a-213.
  E\* on each reddening σ: G4a-140 → 2 (test_full_loop_rehearsal, test_living_loop).
- **`Escalations.test_NO_OTHER_CAMPUSS_person_or_owner_LEAKS_onto_this_seat`** — **KEEP (§5)**: first-sight tenancy/RLS, non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): read_escalations · other groups' functions: G1 2, G2 29, G3a 12, G3b 15, G5 2 · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS, non-disclosure — confirmed by reading).
  T red on: none · green although σ ∈ C(T): G4a-139, G4a-140, G4a-141, G4a-142, G4a-143, G4a-144, G4a-212, G4a-213.
- **`Escalations.test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_CLOSE_A_TASK`** — **KEEP (§5)**: first-sight session/authn, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): require_operator · other groups' functions: G1 2, G2 29, G3a 12, G3b 15, G5 2 · first sight: FIRM(N); carve: KEEP§5 (first-sight session/authn, refusal (generic) — confirmed by reading).
  T red on: G4a-016 · green although σ ∈ C(T): 1 hot σ (017…017).
  E\* on each reddening σ: G4a-016 → 3 (test_api, test_health_seam, test_session).
- **`Escalations.test_a_BLANK_reason_refuses_422_and_the_task_STAYS_OPEN`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, validation_refused · other groups' functions: G1 2, G2 29, G3a 12, G3b 15, G4b 2, G5 2 · first sight: CANDIDATE; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 30 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`Escalations.test_a_HIGH_NEED_person_APPEARS_flagged_and_a_REACHED_one_does_NOT`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-213; E\* red on them: test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE, test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS; conditional on G1, G2, G3a, G3b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): read_escalations · other groups' functions: G1 2, G2 29, G3a 12, G3b 15, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-213 · green although σ ∈ C(T): G4a-139, G4a-140, G4a-141, G4a-142, G4a-143, G4a-144, G4a-212.
  E\* on each reddening σ: G4a-213 → 2 (test_full_loop_rehearsal, test_living_loop).
- **`Escalations.test_a_MISSING_or_CROSS_TENANT_task_is_the_FLAT_404`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G1 2, G2 29, G3a 12, G3b 16, G4b 4, G5 2 · first sight: FIRM(N); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`Escalations.test_a_RESOLVED_task_DROPS_OUT_of_the_open_queue`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-012, G4a-141; E\* red on them: test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person, test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE, test_reason_visible.Routes.test_a_real_reason_still_reaches_past_the_guard, test_session.SessionSeamTest.test_login_then_whoami_carries_the_operator, test_session.SessionSeamTest.test_the_operator_is_the_directory_name_not_a_body_string, test_session_oidc.OidcCrossingTest.test_TWO_INTERLEAVED_flows_each_get_their_OWN_token (+1); conditional on G1, G2, G3a, G3b, G4b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_escalations · other groups' functions: G1 2, G2 29, G3a 12, G3b 16, G4b 4, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-012, G4a-027, G4a-041, G4a-042, G4a-141 · green although σ ∈ C(T): G4a-139, G4a-140, G4a-142, G4a-143, G4a-144, G4a-212, G4a-213, 25 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-012 → 6 (test_console_escalations, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-141 → 1 (test_full_loop_rehearsal).
- **`Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G1 2, G2 29, G3a 12, G3b 16, G4b 4, G5 2 · first sight: CANDIDATE; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-012, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 25 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-012 → 5 (test_reason_visible, test_session, test_session_oidc); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`Escalations.test_a_SIGNED_IN_seat_SEES_the_last_inch`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_escalations · other groups' functions: G1 2, G2 29, G3a 12, G3b 15, G4b 3, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-139, G4a-140, G4a-141, G4a-142, G4a-143, G4a-144, G4a-212, G4a-213, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`Escalations.test_a_SUPPRESSED_obligation_APPEARS_with_its_REASON`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-212; E\* red on them: test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS; conditional on G1, G2, G3a, G3b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): read_escalations · other groups' functions: G1 2, G2 30, G3a 12, G3b 16, G5 2 · first sight: FIRM(N); carve: TABLE (carve rejected: a display read; 'SUPPRESSED' is not a consent refusal here).
  T red on: G4a-212 · green although σ ∈ C(T): G4a-139, G4a-140, G4a-141, G4a-142, G4a-143, G4a-144, G4a-213.
  E\* on each reddening σ: G4a-212 → 1 (test_living_loop).
- **`Escalations.test_a_body_that_NAMES_A_RESOLVER_is_REFUSED_not_reinterpreted`** — **KEEP (§5)**: FORGE — a body naming the actor is refused.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, validation_refused · other groups' functions: G1 2, G2 29, G3a 12, G3b 15, G4b 1, G5 2 · first sight: CANDIDATE; carve: KEEP§5 (FORGE — a body naming the actor is refused).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 30 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`Escalations.test_an_ORPHAN_NOTICE_task_SURVIVES_the_read_rather_than_DROPPING`** — **KEEP**: the only witness of G4a-143 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): read_escalations · other groups' functions: G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-143, G4a-213 · green although σ ∈ C(T): G4a-139, G4a-140, G4a-141, G4a-142, G4a-144, G4a-212.
  E\* on each reddening σ: G4a-143 → 0; G4a-213 → 2 (test_full_loop_rehearsal, test_living_loop).
- **`Escalations.test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY`** — **KEEP (§5)**: first-sight tenancy/RLS, session/authn, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): read_escalations · other groups' functions: G1 2, G2 29, G3a 12, G3b 15, G5 2 · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS, session/authn, refusal (generic) — confirmed by reading).
  T red on: G4a-139 · green although σ ∈ C(T): G4a-140, G4a-141, G4a-142, G4a-143, G4a-144, G4a-212, G4a-213.
  E\* on each reddening σ: G4a-139 → 0.
- **`Escalations.test_spine_console_reader_is_DENIED_on_the_task_tables`** — **KEEP (§5)**: PRIV — the reduced reader is denied the person-naming tables.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: CANDIDATE; carve: KEEP§5 (PRIV — the reduced reader is denied the person-naming tables).
  T red on: none · green although σ ∈ C(T): none.
- **`Escalations.test_the_JOINS_OWN_TENANT_LEG_refuses_a_CROSS_TENANT_notice`** — **KEEP (§5)**: first-sight tenancy/RLS, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): read_escalations · other groups' functions: G1 2, G2 29, G3a 12, G3b 10, G5 2 · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS, refusal (generic) — confirmed by reading).
  T red on: G4a-142, G4a-143 · green although σ ∈ C(T): G4a-139, G4a-140, G4a-141, G4a-144, G4a-212, G4a-213.
  E\* on each reddening σ: G4a-142 → 0; G4a-143 → 0.
- **`Escalations.test_the_RESOLVE_route_CLOSES_the_task_and_the_SEAL_NAMES_THE_HUMAN`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-012; E\* red on them: test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person, test_reason_visible.Routes.test_a_real_reason_still_reaches_past_the_guard, test_session.SessionSeamTest.test_login_then_whoami_carries_the_operator, test_session.SessionSeamTest.test_the_operator_is_the_directory_name_not_a_body_string, test_session_oidc.OidcCrossingTest.test_TWO_INTERLEAVED_flows_each_get_their_OWN_token, test_session_oidc.OidcCrossingTest.test_a_seated_subject_crosses_and_gets_THE_SAME_witnessed_session; conditional on G1, G2, G3a, G3b, G4b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G1 2, G2 29, G3a 12, G3b 16, G4b 4, G5 4 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-012, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 25 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-012 → 6 (test_console_escalations, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`Escalations.test_the_SCHEMA_refuses_a_close_with_NO_HUMAN_behind_it`** — **KEEP (§5 on the ACCOUNT reading)**: carved on the broader ACCOUNT reading only.
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 2, G2 29, G3a 12, G3b 15, G5 2 · first sight: CANDIDATE; carve: KEEP§5-ACCOUNT (carved on the broader ACCOUNT reading only).
  T red on: none · green although σ ∈ C(T): none.
- **`Escalations.test_the_act_REFUSES_a_CALLER_OWNED_TRANSACTION`** — **REMAINS**: no G4a-owned function in its body; its code is G2 (29), G3b (16), G3a (12), G1 (2), G5 (2); and G6 (the schema its class builds).
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 2, G2 29, G3a 12, G3b 16, G5 2 · first sight: CANDIDATE; carve: TABLE (carve rejected: a candidate: a transaction-shape refusal, not a security refusal).
  T red on: none · green although σ ∈ C(T): none.
- **`Escalations.test_the_read_carries_the_NOTICES_OWN_CONTEXT_from_the_record`** — **KEEP**: the only witness of G4a-144 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): read_escalations · other groups' functions: G1 2, G2 30, G3a 12, G3b 15, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-144 · green although σ ∈ C(T): G4a-139, G4a-140, G4a-141, G4a-142, G4a-143, G4a-212, G4a-213.
  E\* on each reddening σ: G4a-144 → 0.
- **`Escalations.test_the_route_REFUSES_without_a_session_and_the_401_NAMES_NOBODY`** — **KEEP (§5)**: first-sight session/authn, non-disclosure, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): require_operator · other groups' functions: G1 2, G2 29, G3a 12, G3b 15, G5 2 · first sight: FIRM(N); carve: KEEP§5 (first-sight session/authn, non-disclosure, refusal (generic) — confirmed by reading).
  T red on: G4a-016 · green although σ ∈ C(T): 1 hot σ (017…017).
  E\* on each reddening σ: G4a-016 → 3 (test_api, test_health_seam, test_session).

### `test_console_ledger`

- **`ConsoleLedgerTest.test_a_BROKEN_chain_reads_as_a_BREAK`** — **KEEP (§5)**: first-sight proof/tamper — confirmed by reading.
  C(T) G4a-owned (traced, body): _walk, read_ledger · other groups' functions: G1 2, G2 30, G3a 12, G3b 10, G5 5 · first sight: FIRM(N); carve: KEEP§5 (first-sight proof/tamper — confirmed by reading).
  T red on: G4a-154 · green although σ ∈ C(T): G4a-151, G4a-152, G4a-153, G4a-155, G4a-156, G4a-157, G4a-158, G4a-159.
  E\* on each reddening σ: G4a-154 → 0.
- **`ConsoleLedgerTest.test_a_SIGNED_IN_seat_STILL_GETS_the_whole_sealed_proof`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G4b 3, G5 15 · first sight: -; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`ConsoleLedgerTest.test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY`** — **KEEP (§5)**: first-sight tenancy/RLS, session/authn, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): _walk, read_ledger · other groups' functions: G1 2, G2 30, G3a 12, G3b 10, G5 5 · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS, session/authn, refusal (generic) — confirmed by reading).
  T red on: G4a-157 · green although σ ∈ C(T): G4a-151, G4a-152, G4a-153, G4a-154, G4a-155, G4a-156, G4a-158, G4a-159.
  E\* on each reddening σ: G4a-157 → 0.
- **`ConsoleLedgerTest.test_both_card_ROUTES_refuse_FLAT_with_no_enumeration_oracle`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_ledger · other groups' functions: G4b 4, G5 5 · first sight: FIRM(N); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042, G4a-155, G4a-156 · green although σ ∈ C(T): G4a-157, G4a-158, G4a-159, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-155 → 2 (test_living_loop); G4a-156 → 0.
- **`ConsoleLedgerTest.test_the_LEDGER_REFUSES_without_a_session_and_NAMES_NOBODY`** — **KEEP (§5)**: first-sight session/authn, non-disclosure, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): _conn, _dsn, console_queue, require_operator, _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: G1 4, G3a 2, G5 4 · first sight: FIRM(N); carve: KEEP§5 (first-sight session/authn, non-disclosure, refusal (generic) — confirmed by reading).
  T red on: G4a-016, G4a-083 · green although σ ∈ C(T): G4a-097, G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210, 2 hot σ (017…082).
  E\* on each reddening σ: G4a-016 → 3 (test_api, test_health_seam, test_session); G4a-083 → 1 (test_api).
- **`ConsoleLedgerTest.test_the_console_READER_ROLE_is_REFUSED_on_the_chain_tables`** — **KEEP (§5)**: PRIV — the reduced reader is denied the chain tables.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: CANDIDATE; carve: KEEP§5 (PRIV — the reduced reader is denied the chain tables).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleLedgerTest.test_the_export_REFUSES_without_a_session_and_NAMES_NOBODY`** — **KEEP (§5)**: first-sight session/authn, non-disclosure, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): require_operator · other groups' functions: G5 12 · first sight: FIRM(N); carve: KEEP§5 (first-sight session/authn, non-disclosure, refusal (generic) — confirmed by reading).
  T red on: G4a-016 · green although σ ∈ C(T): 1 hot σ (017…017).
  E\* on each reddening σ: G4a-016 → 3 (test_api, test_health_seam, test_session).
- **`ConsoleLedgerTest.test_the_export_ROUTE_round_trips_through_verify_export`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G3a 2, G4b 3, G5 26 · first sight: -; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`ConsoleLedgerTest.test_the_ledger_reads_its_entries_in_order_and_NAMES_the_human`** — **KEEP**: the only witness of G4a-154, G4a-158, G4a-159 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _walk, read_ledger · other groups' functions: G1 2, G2 30, G3a 12, G3b 10, G5 5 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-154, G4a-155, G4a-158, G4a-159 · green although σ ∈ C(T): G4a-151, G4a-152, G4a-153, G4a-156, G4a-157.
  E\* on each reddening σ: G4a-154 → 0; G4a-155 → 3 (test_console_ledger, test_living_loop); G4a-158 → 0; G4a-159 → 0.

### `test_console_notices`

- **`ConsoleNoticesTest.test_NO_recipient_identity_rides_out`** — **KEEP (§5, added by reading)**: PRIV — no recipient identity on the operator surface.
  C(T) G4a-owned (traced, body): _classify, _words, read_notices · other groups' functions: G1 2, G2 30, G3a 12, G3b 11, G5 2 · first sight: -; carve: KEEP§5-ADDED (PRIV — no recipient identity on the operator surface).
  T red on: none · green although σ ∈ C(T): G4a-160, G4a-161, G4a-162, G4a-163, G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-169, G4a-170, G4a-171, G4a-172, G4a-211.
- **`ConsoleNoticesTest.test_a_CROSS_TENANT_card_is_the_same_flat_refusal`** — **KEEP (§5)**: first-sight tenancy/RLS, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): read_notices · other groups' functions: G1 2, G2 30, G3a 12, G3b 10, G5 2 · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS, refusal (generic) — confirmed by reading).
  T red on: G4a-165, G4a-166 · green although σ ∈ C(T): G4a-167, G4a-168, G4a-169, G4a-170, G4a-171, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-165 → 0; G4a-166 → 0.
- **`ConsoleNoticesTest.test_a_DRAFT_notice_names_no_approver`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-169; E\* red on them: test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE; conditional on G1, G2, G3a, G3b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): _words, read_notices · other groups' functions: G1 2, G2 30, G3a 6, G3b 10, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-169 · green although σ ∈ C(T): G4a-162, G4a-163, G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-170, G4a-171, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-169 → 1 (test_full_loop_rehearsal).
- **`ConsoleNoticesTest.test_a_PRE_PIECE_2_SEAL_refuses_in_THE_WIRES_OWN_WORDS`** — **KEEP**: the only witness of G4a-163 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _words, read_notices · other groups' functions: G1 2, G2 30, G3a 6, G3b 6, G5 2 · first sight: CANDIDATE; carve: TABLE (carve rejected: a candidate: an honesty refusal (no signed words), not a security refusal).
  T red on: G4a-162, G4a-163 · green although σ ∈ C(T): G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-169, G4a-170, G4a-171, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-162 → 1 (test_console_instruction); G4a-163 → 0.
- **`ConsoleNoticesTest.test_a_SIGNED_notice_reads_the_ARTIFACT_BYTES_not_a_rendering`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-162; E\* red on them: test_console_instruction.InstructionRoute.test_a_SIGNED_notices_words_CANNOT_BE_RETYPED; conditional on G1, G2, G3a, G3b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): _words, read_notices · other groups' functions: G1 2, G2 30, G3a 12, G3b 11, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-162 · green although σ ∈ C(T): G4a-163, G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-169, G4a-170, G4a-171, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-162 → 1 (test_console_instruction).
- **`ConsoleNoticesTest.test_a_gateway_accepted_rung_is_PRESUMED_and_claims_NO_read`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-160, G4a-161; E\* red on them: test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE.
  C(T) G4a-owned (traced, body): _classify · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-160, G4a-161 · green although σ ∈ C(T): none.
  E\* on each reddening σ: G4a-160 → 1 (test_full_loop_rehearsal); G4a-161 → 1 (test_full_loop_rehearsal).
- **`ConsoleNoticesTest.test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY`** — **KEEP (§5)**: first-sight tenancy/RLS, session/authn, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): _words, read_notices · other groups' functions: G1 2, G2 30, G3a 12, G3b 11, G5 2 · first sight: FIRM(N); carve: KEEP§5 (first-sight tenancy/RLS, session/authn, refusal (generic) — confirmed by reading).
  T red on: G4a-171 · green although σ ∈ C(T): G4a-162, G4a-163, G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-169, G4a-170, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-171 → 0.
- **`ConsoleNoticesTest.test_an_UNSIGNED_notice_reads_its_OWN_COLUMNS_and_says_so`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-169; E\* red on them: test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE; conditional on G1, G2, G3a, G3b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): _words, read_notices · other groups' functions: G1 2, G2 30, G3a 6, G3b 10, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-169 · green although σ ∈ C(T): G4a-162, G4a-163, G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-170, G4a-171, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-169 → 1 (test_full_loop_rehearsal).
- **`ConsoleNoticesTest.test_an_UNWORDABLE_draft_carries_the_RAISERS_OWN_SENTENCE`** — **KEEP**: the only witness of G4a-164 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _words, read_notices · other groups' functions: G1 2, G2 30, G3a 6, G3b 6, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-164, G4a-169 · green although σ ∈ C(T): G4a-162, G4a-163, G4a-165, G4a-166, G4a-167, G4a-168, G4a-170, G4a-171, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-164 → 0; G4a-169 → 1 (test_full_loop_rehearsal).
- **`ConsoleNoticesTest.test_the_OPERATORS_TYPED_LINE_rides_the_read_AND_the_body`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-169; E\* red on them: test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE; conditional on G1, G2, G3a, G3b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): _words, read_notices · other groups' functions: G1 2, G2 30, G3a 6, G3b 10, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-169 · green although σ ∈ C(T): G4a-162, G4a-163, G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-170, G4a-171, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-169 → 1 (test_full_loop_rehearsal).
- **`ConsoleNoticesTest.test_the_ROUTE_refuses_FLAT_with_no_enumeration_oracle`** — **KEEP (§5)**: first-sight non-disclosure, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): read_notices · other groups' functions: G4b 3, G5 2 · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure, refusal (generic) — confirmed by reading).
  T red on: G4a-166 · green although σ ∈ C(T): G4a-165, G4a-167, G4a-168, G4a-169, G4a-170, G4a-171, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-166 → 0.
- **`ConsoleNoticesTest.test_the_SCHEMA_itself_refuses_confirmed_read_on_sms`** — **REMAINS**: no G4a-owned function in its body; its code is G2 (30), G3a (12), G3b (10), G1 (2), G5 (2); and G6 (the schema its class builds).
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 2, G2 30, G3a 12, G3b 10, G5 2 · first sight: CANDIDATE; carve: TABLE (carve rejected: a candidate: the delivery honesty ceiling (a schema CHECK), not a security refusal).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleNoticesTest.test_the_confession_linkage_POINTS_BACK_to_the_corrected_event`** — **KEEP**: the only witness of G4a-170 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _words, read_notices · other groups' functions: G1 2, G2 30, G3a 12, G3b 11, G5 4 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-170 · green although σ ∈ C(T): G4a-162, G4a-163, G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-169, G4a-171, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-170 → 0.
- **`ConsoleNoticesTest.test_the_ladder_reads_with_its_honesty_and_a_COUNT`** — **KEEP**: the only witness of G4a-172 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _classify, _words, read_notices · other groups' functions: G1 2, G2 30, G3a 12, G3b 11, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-160, G4a-161, G4a-172 · green although σ ∈ C(T): G4a-162, G4a-163, G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-169, G4a-170, G4a-171, G4a-211.
  E\* on each reddening σ: G4a-160 → 1 (test_full_loop_rehearsal); G4a-161 → 1 (test_full_loop_rehearsal); G4a-172 → 0.
- **`ConsoleNoticesTest.test_the_read_NEVER_RE_RENDERS_a_notice_that_was_SIGNED`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-162, G4a-169; E\* red on them: test_console_instruction.InstructionRoute.test_a_SIGNED_notices_words_CANNOT_BE_RETYPED, test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE; conditional on G1, G2, G3a, G3b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): _words, read_notices · other groups' functions: G1 2, G2 30, G3a 12, G3b 11, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-162, G4a-169 · green although σ ∈ C(T): G4a-163, G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-170, G4a-171, G4a-172, G4a-211.
  E\* on each reddening σ: G4a-162 → 1 (test_console_instruction); G4a-169 → 1 (test_full_loop_rehearsal).
- **`ConsoleNoticesTest.test_the_read_carries_the_TRIAD_and_NAMES_the_approver`** — **KEEP**: the only witness of G4a-211 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _words, read_notices · other groups' functions: G1 2, G2 30, G3a 12, G3b 11, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-211 · green although σ ∈ C(T): G4a-162, G4a-163, G4a-164, G4a-165, G4a-166, G4a-167, G4a-168, G4a-169, G4a-170, G4a-171, G4a-172.
  E\* on each reddening σ: G4a-211 → 0.

### `test_console_route_guard`

- **`TheConsoleAuthorizationCensusIsDerived.test_EVERY_console_route_is_gated_except_the_named_exemptions`** — **KEEP (§5)**: AUTHZ — the require_operator census (a law guard).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHZ — the require_operator census (a law guard)).
  T red on: G4a-202 · green although σ ∈ C(T): none.
  E\* on each reddening σ: G4a-202 → 9 (test_session, test_session_oidc).
- **`TheConsoleAuthorizationCensusIsDerived.test_NOTHING_THE_APP_SERVES_IS_SILENTLY_OMITTED`** — **KEEP (§5)**: AUTHZ — the require_operator census (a law guard).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHZ — the require_operator census (a law guard)).
  T red on: none · green although σ ∈ C(T): none.
- **`TheConsoleAuthorizationCensusIsDerived.test_a_route_gated_ON_THE_INCLUDE_reads_as_GATED`** — **KEEP (§5)**: AUTHZ — the require_operator census (a law guard).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHZ — the require_operator census (a law guard)).
  T red on: none · green although σ ∈ C(T): none.
- **`TheConsoleAuthorizationCensusIsDerived.test_every_exemption_carries_a_REASON`** — **KEEP (§5)**: AUTHZ — the require_operator census (a law guard).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHZ — the require_operator census (a law guard)).
  T red on: none · green although σ ∈ C(T): none.
- **`TheConsoleAuthorizationCensusIsDerived.test_no_exemption_OUTLIVES_the_route_it_was_written_for`** — **KEEP (§5)**: AUTHZ — the require_operator census (a law guard).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHZ — the require_operator census (a law guard)).
  T red on: none · green although σ ∈ C(T): none.
- **`TheConsoleAuthorizationCensusIsDerived.test_the_DOCKET_is_not_a_ratification`** — **KEEP (§5)**: AUTHZ — the require_operator census (a law guard).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHZ — the require_operator census (a law guard)).
  T red on: none · green although σ ∈ C(T): none.
- **`TheConsoleAuthorizationCensusIsDerived.test_the_WALK_IS_NOT_VACUOUS`** — **KEEP (§5, PR-17 control)**: certifies the require_operator census.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5-PR17 (certifies the require_operator census).
  T red on: none · green although σ ∈ C(T): none.

### `test_console_text_boundary`

- **`TextBoundaryRoutes.test_A1_the_CONFESSION_refusal_counts_the_unresolvable_names_none`** — **KEEP (§5)**: PRIV/VALID — value-free refusal at the text boundary.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G1 2, G2 41, G3a 13, G3b 18, G4b 11, G5 4 · first sight: FIRM(M); carve: KEEP§5 (PRIV/VALID — value-free refusal at the text boundary).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`TextBoundaryRoutes.test_A3_the_ACT_refuses_a_BLANK_ref_among_named_ones_value_free`** — **KEEP (§5)**: PRIV/VALID — value-free refusal at the text boundary.
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 2, G3b 1, G5 2 · first sight: FIRM(M); carve: KEEP§5 (PRIV/VALID — value-free refusal at the text boundary).
  T red on: none · green although σ ∈ C(T): none.
- **`TextBoundaryRoutes.test_A4_a_HARMED_REF_meets_the_MEMBER_REF_rule_at_the_edge`** — **KEEP (§5)**: PRIV/VALID — value-free refusal at the text boundary.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, validation_refused · other groups' functions: G3a 2, G4b 3, G5 4 · first sight: FIRM(M); carve: KEEP§5 (PRIV/VALID — value-free refusal at the text boundary).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 30 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`TextBoundaryRoutes.test_B1_the_SIGN_IN_route_refuses_a_NUL_or_a_surrogate_value_free`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, validation_refused · other groups' functions: G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-018, G4a-027, G4a-028, G4a-041, G4a-042, G4a-215 · green although σ ∈ C(T): 18 hot σ (001…078).
  E\* on each reddening σ: G4a-018 → 1 (test_api); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-028 → 2 (test_session); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-215 → 2 (test_session).
- **`TextBoundaryRoutes.test_B2_a_HARMED_REF_is_bounded_and_storable_or_refused_value_free`** — **KEEP (§5)**: PRIV/VALID — value-free refusal at the text boundary.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, validation_refused · other groups' functions: G3a 2, G3b 1, G4b 6, G5 4 · first sight: FIRM(M); carve: KEEP§5 (PRIV/VALID — value-free refusal at the text boundary).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 30 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`TextBoundaryRoutes.test_every_console_TEXT_FIELD_refuses_a_NUL_or_a_surrogate_value_free`** — **KEEP (§5)**: PRIV/VALID — value-free refusal at the text boundary.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, validation_refused, read_send_posture · other groups' functions: G1 5, G2 22, G3a 3, G4b 17, G5 2 · first sight: FIRM(M); carve: KEEP§5 (PRIV/VALID — value-free refusal at the text boundary).
  T red on: G4a-002, G4a-003, G4a-012, G4a-018, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 28 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-012 → 6 (test_console_escalations, test_reason_visible, test_session, test_session_oidc); G4a-018 → 2 (test_api, test_console_text_boundary); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`TheTextRuleAndEverySentence.test_A1_the_explicit_SURROGATE_check_refuses_on_its_own`** — **KEEP (§5)**: PRIV/VALID — value-free refusal at the text boundary.
  C(T) G4a-owned (traced, body): ReportIn.storable_text, storable_text · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (PRIV/VALID — value-free refusal at the text boundary).
  T red on: G4a-019, G4a-089 · green although σ ∈ C(T): 1 hot σ (018…018).
  E\* on each reddening σ: G4a-019 → 0; G4a-089 → 2 (test_api, test_cascade_cancel).
- **`TheTextRuleAndEverySentence.test_A2_no_validator_sentence_carries_the_value_it_refused`** — **KEEP (§5)**: PRIV/VALID — value-free refusal at the text boundary.
  C(T) G4a-owned (traced, body): EmailEventIn.storable_text, ReportIn.storable_text, SmsInboundIn.storable_text, storable_text · other groups' functions: G4b 8 · first sight: FIRM(M); carve: KEEP§5 (PRIV/VALID — value-free refusal at the text boundary).
  T red on: G4a-089, G4a-090, G4a-091 · green although σ ∈ C(T): 2 hot σ (018…019).
  E\* on each reddening σ: G4a-089 → 2 (test_api, test_cascade_cancel); G4a-090 → 0; G4a-091 → 1 (test_cascade_cancel).

### `test_health_seam`

- **`DockerfileDeclaration.test_the_Dockerfiles_pins_MATCH_the_declared_dependencies`** — **KEEP (sealed C(T))**: its C(T) is the sealed `Dockerfile` and `packages/spine/pyproject.toml`, read as text; no σ may touch a sealed path (inventory §6b rule 6), so it stays KEEP until the orchestrator rules a method.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`DockerfileDeclaration.test_the_THREE_commands_ride_ONE_image`** — **KEEP (sealed C(T))**: its C(T) is the sealed `Dockerfile` and `packages/spine/pyproject.toml`, read as text; no σ may touch a sealed path (inventory §6b rule 6), so it stays KEEP until the orchestrator rules a method.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`DockerfileDeclaration.test_the_image_runs_as_NON_ROOT`** — **KEEP (sealed C(T))**: its C(T) is the sealed `Dockerfile` and `packages/spine/pyproject.toml`, read as text; no σ may touch a sealed path (inventory §6b rule 6), so it stays KEEP until the orchestrator rules a method.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`DockerfileDeclaration.test_the_test_only_dep_is_NOT_INSTALLED_in_the_image`** — **KEEP (sealed C(T))**: its C(T) is the sealed `Dockerfile` and `packages/spine/pyproject.toml`, read as text; no σ may touch a sealed path (inventory §6b rule 6), so it stays KEEP until the orchestrator rules a method.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`HealthSeam.test_INVERTING_the_route_order_really_does_break_the_api`** — **KEEP**: the only witness of G4a-130, G4a-205 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, intake_safety_posture, mount_console.<locals>.console_spa, validation_refused · other groups' functions: G1 4 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-130, G4a-205, G4a-214 · green although σ ∈ C(T): G4a-084, G4a-085, G4a-127, G4a-131, G4a-132, G4a-133, 6 hot σ (075…083).
  E\* on each reddening σ: G4a-130 → 0; G4a-205 → 0; G4a-214 → 15 (test_lifecycle, test_notice_page).
- **`HealthSeam.test_NOTHING_registers_a_route_below_the_mount_call`** — **KEEP**: the only witness of G4a-199 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-199 · green although σ ∈ C(T): none.
  E\* on each reddening σ: G4a-199 → 0.
- **`HealthSeam.test_a_BLANK_key_is_unconfigured_not_configured`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 9, G3a 2, G4b 4, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`HealthSeam.test_a_MALFORMED_notice_link_gets_the_shell_and_its_911_line`** — **KEEP**: the only witness of G4a-205 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): mount_console.<locals>.console_spa · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-205 · green although σ ∈ C(T): G4a-130, G4a-131, G4a-132, G4a-133.
  E\* on each reddening σ: G4a-205 → 0.
- **`HealthSeam.test_a_console_DEEP_LINK_serves_the_shell_and_not_a_404`** — **KEEP**: the only witness of G4a-205 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): mount_console.<locals>.console_spa · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-205 · green although σ ∈ C(T): G4a-130, G4a-131, G4a-132, G4a-133.
  E\* on each reddening σ: G4a-205 → 0.
- **`HealthSeam.test_a_dead_database_is_a_LOUD_500_and_not_a_quiet_false`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`HealthSeam.test_a_missing_TENANT_env_is_LOUD_and_not_a_database_outage`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G3a 2, G4b 1, G5 2 · first sight: FIRM(N); carve: TABLE (carve rejected: a configuration fault reported loudly — 'TENANT' in the name is not a tenancy boundary).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`HealthSeam.test_a_missing_build_serves_the_api_and_NOT_a_fake_console`** — **KEEP**: the only witness of G4a-133, G4a-134 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, intake_safety_posture, mount_console, mount_console.<locals>.console_spa · other groups' functions: G1 4 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-133, G4a-134 · green although σ ∈ C(T): G4a-084, G4a-085, G4a-127, G4a-130, G4a-131, G4a-132, G4a-204, G4a-205, 2 hot σ (082…083).
  E\* on each reddening σ: G4a-133 → 0; G4a-134 → 0.
- **`HealthSeam.test_a_non_GET_miss_becomes_405_and_stays_JSON`** — **KEEP**: the only witness of G4a-204 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-204 · green although σ ∈ C(T): none.
  E\* on each reddening σ: G4a-204 → 0.
- **`HealthSeam.test_an_UNREACHABLE_database_reports_itself_and_does_not_guess`** — **REMAINS**: no G4a-owned function in its body; its code is G4b (3), G3a (2); and G6 (the schema its class builds).
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 2, G4b 3 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`HealthSeam.test_healthz_LEAKS_NOTHING`** — **KEEP (§5)**: first-sight non-disclosure — confirmed by reading.
  C(T) G4a-owned (traced, body): healthz · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight non-disclosure — confirmed by reading).
  T red on: G4a-128, G4a-206 · green although σ ∈ C(T): G4a-129.
  E\* on each reddening σ: G4a-128 → 0; G4a-206 → 0.
- **`HealthSeam.test_healthz_answers_WITHOUT_a_session`** — **KEEP**: the only witness of G4a-206 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): healthz · other groups' functions: none · first sight: FIRM(N); carve: TABLE (carve rejected: a pass: the public route answers (its non-disclosure is the LEAKS test's)).
  T red on: G4a-206 · green although σ ∈ C(T): G4a-129.
  E\* on each reddening σ: G4a-206 → 0.
- **`HealthSeam.test_healthz_answers_the_SAME_when_the_world_is_broken`** — **KEEP**: the only witness of G4a-128, G4a-129, G4a-206 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): healthz · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-128, G4a-129, G4a-206 · green although σ ∈ C(T): none.
  E\* on each reddening σ: G4a-128 → 0; G4a-129 → 0; G4a-206 → 0.
- **`HealthSeam.test_no_beat_ever_recorded_reads_as_ABSENT_and_not_as_zero`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 9, G3a 2, G4b 4, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`HealthSeam.test_the_MACHINE_PREFIX_gate_cannot_be_bypassed_by_slashes_or_case`** — **KEEP (§5, added by reading)**: AUTHN — a machine path cannot reach the SPA shell around the operator gate.
  C(T) G4a-owned (traced, body): mount_console.<locals>.console_spa · other groups' functions: none · first sight: -; carve: KEEP§5-ADDED (AUTHN — a machine path cannot reach the SPA shell around the operator gate).
  T red on: G4a-130, G4a-131, G4a-132, G4a-205 · green although σ ∈ C(T): G4a-133.
  E\* on each reddening σ: G4a-130 → 0; G4a-131 → 0; G4a-132 → 0; G4a-205 → 0.
- **`HealthSeam.test_the_REAL_api_routes_are_untouched_by_the_mount`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _conn, _dsn, _safety_line_elevated, _safety_line_elevated.<locals>.<lambda>, intake_safety_posture, validation_refused, require_operator · other groups' functions: G1 4 · first sight: -; carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-016 · green although σ ∈ C(T): G4a-084, G4a-085, G4a-127, 7 hot σ (017…083).
  E\* on each reddening σ: G4a-016 → 2 (test_api, test_session).
- **`HealthSeam.test_the_beat_AGE_is_the_servers_own_subtraction`** — **KEEP**: the only witness of G4a-176 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 9, G3a 2, G4b 4, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042, G4a-176 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-177, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-176 → 0.
- **`HealthSeam.test_the_beat_is_the_RAILS_OWN_READ_and_cannot_disagree`** — **KEEP**: the only witness of G4a-176 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 9, G3a 2, G4b 4, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042, G4a-176 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-177, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-176 → 0.
- **`HealthSeam.test_the_fallback_REFUSES_the_machine_prefixes`** — **KEEP**: the only witness of G4a-130 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): mount_console.<locals>.console_spa · other groups' functions: none · first sight: CANDIDATE; carve: TABLE (carve rejected: a candidate: a routing miss stays JSON — the bypass leg is MACHINE_PREFIX's).
  T red on: G4a-130 · green although σ ∈ C(T): G4a-131, G4a-132, G4a-133, G4a-205.
  E\* on each reddening σ: G4a-130 → 0.
- **`HealthSeam.test_the_honest_picture_CARRIES_the_four_facts_with_a_session`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 9, G3a 2, G4b 4, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`HealthSeam.test_the_honest_picture_REFUSES_without_a_session`** — **KEEP (§5)**: first-sight session/authn, refusal (generic) — confirmed by reading.
  C(T) G4a-owned (traced, body): require_operator · other groups' functions: none · first sight: FIRM(N); carve: KEEP§5 (first-sight session/authn, refusal (generic) — confirmed by reading).
  T red on: G4a-016 · green although σ ∈ C(T): 1 hot σ (017…017).
  E\* on each reddening σ: G4a-016 → 3 (test_api, test_health_seam, test_session).
- **`HealthSeam.test_the_members_notice_page_is_not_shadowed`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-214; E\* red on them: test_lifecycle.Lifecycle.test_the_PAGE_finally_meets_a_REAL_resolved_notice, test_notice_page.NoticePage.test_RE_FETCHES_are_counted_and_never_RE_DATE_the_first, test_notice_page.NoticePage.test_a_FAST_DLR_does_NOT_END_the_window_EARLY, test_notice_page.NoticePage.test_a_PREFETCH_inside_the_ruled_window_is_NOT_COUNTED, test_notice_page.NoticePage.test_a_notice_CLOSED_BY_STATE_is_over_even_with_a_LIVE_CLOCK, test_notice_page.NoticePage.test_a_notice_with_NO_EXPIRY_never_says_None (+9).
  C(T) G4a-owned (traced, body): validation_refused · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-214 · green although σ ∈ C(T): 4 hot σ (075…078).
  E\* on each reddening σ: G4a-214 → 15 (test_lifecycle, test_notice_page).
- **`HealthSeam.test_the_mind_does_NOT_read_the_legacy_constants_key_on_a_routed_campus`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 9, G3a 2, G4b 4, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`HealthSeam.test_the_mind_with_a_key_reads_CONFIGURED`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 9, G3a 2, G4b 4, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`HealthSeam.test_the_mind_with_no_key_reads_UNCONFIGURED_and_does_not_raise`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 9, G3a 2, G4b 4, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`HealthSeam.test_the_mount_is_registered_exactly_once`** — **KEEP**: the only witness of G4a-200 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-200 · green although σ ∈ C(T): none.
  E\* on each reddening σ: G4a-200 → 0.
- **`HealthSeam.test_the_spend_breaker_reads_BOTH_ways_against_the_ratified_ceiling`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 9, G3a 2, G4b 4, G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).

### `test_human_act_actor`

- **`HumanActActor.test_EVERY_member_REFUSES_without_its_human_and_SEALS_with_one`** — **KEEP (§5 on the ACCOUNT reading)**: carved on the broader ACCOUNT reading only.
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 2, G5 2 · first sight: CANDIDATE; carve: KEEP§5-ACCOUNT (carved on the broader ACCOUNT reading only).
  T red on: none · green although σ ∈ C(T): none.
- **`HumanActActor.test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED`** — **KEEP**: the only witness of G4a-201 (no E\* reddened on it).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: G4a-201 · green although σ ∈ C(T): none.
  E\* on each reddening σ: G4a-201 → 0.
- **`HumanActActor.test_a_BLANK_human_ref_is_REFUSED_like_a_MISSING_one`** — **KEEP (§5 on the ACCOUNT reading)**: carved on the broader ACCOUNT reading only.
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 2, G5 1 · first sight: CANDIDATE; carve: KEEP§5-ACCOUNT (carved on the broader ACCOUNT reading only).
  T red on: none · green although σ ∈ C(T): none.
- **`HumanActActor.test_a_MACHINE_literal_with_NO_actor_still_SEALS_as_SYSTEM_JOB`** — **REMAINS**: no G4a-owned function in its body; its code is G5 (2); and G6 (the schema its class builds).
  C(T) G4a-owned (traced, body): — · other groups' functions: G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`HumanActActor.test_a_WHITESPACE_reporter_ref_lands_as_ANONYMOUS_and_SEALS`** — **DELETE-IF**: nothing caught by G4a's σ over its owned C(T); final only if G1, G3a, G5, G6's σ also catch nothing (G6: the class builds PostgreSQL and the test reads what the schema returns).
  C(T) G4a-owned (traced, body): ReportIn.storable_text, storable_text · other groups' functions: G1 9, G3a 2, G5 4 · first sight: FIRM(N); carve: TABLE (carve rejected: an intake data-shape rule; 'reporter'/'ANONYMOUS' is not a non-disclosure boundary here).
  T red on: none · green although σ ∈ C(T): G4a-089, 2 hot σ (018…019).
- **`HumanActActor.test_a_WIDER_actor_is_REFUSED_rather_than_SEALED_UNVERIFIABLE`** — **KEEP (§5 on the ACCOUNT reading)**: carved on the broader ACCOUNT reading only.
  C(T) G4a-owned (traced, body): — · other groups' functions: G5 2 · first sight: CANDIDATE; carve: KEEP§5-ACCOUNT (carved on the broader ACCOUNT reading only).
  T red on: none · green although σ ∈ C(T): none.
- **`HumanActActor.test_an_EXPLICIT_MACHINE_actor_FOLDS_and_is_LEFT_FOR_THE_BOUNDARY`** — **REMAINS**: no G4a-owned function in its body; its code is G5 (2); and G6 (the schema its class builds).
  C(T) G4a-owned (traced, body): — · other groups' functions: G5 2 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`HumanActActor.test_the_F5_DRIVE_QUARANTINES_instead_of_INHERITING_the_HUMANS_ACT`** — **REMAINS**: no G4a-owned function in its body; its code is G5 (1); and G6 (the schema its class builds).
  C(T) G4a-owned (traced, body): — · other groups' functions: G5 1 · first sight: -; carve: TABLE (not caught by the rule; no §5 ground found by reading).
  T red on: none · green although σ ∈ C(T): none.
- **`HumanActActor.test_the_QUARANTINE_SURFACE_shows_the_REFUSAL_in_the_MACHINES_VOICE`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-181; E\* red on them: test_console_quarantine.Quarantine.test_a_FOLD_shaped_row_is_VISIBLE_and_REFUSES_re_admission; conditional on G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): _row, read_quarantine · other groups' functions: G5 3 · first sight: CANDIDATE; carve: TABLE (carve rejected: a candidate: a display of a refusal, not itself a refusal).
  T red on: G4a-181 · green although σ ∈ C(T): G4a-178, G4a-179, G4a-180, G4a-182, G4a-183, G4a-184.
  E\* on each reddening σ: G4a-181 → 1 (test_console_quarantine).
- **`HumanActActor.test_the_VERIFICATION_words_are_REFUSED_without_their_human_BY_NAME`** — **KEEP (§5 on the ACCOUNT reading)**: carved on the broader ACCOUNT reading only.
  C(T) G4a-owned (traced, body): — · other groups' functions: G5 1 · first sight: CANDIDATE; carve: KEEP§5-ACCOUNT (carved on the broader ACCOUNT reading only).
  T red on: none · green although σ ∈ C(T): none.

### `test_oidc_expiry`

- **`ExpiryValidation.test_existing_sixty_second_skew_is_preserved`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-058, G4a-071; E\* red on them: test_session_oidc.OidcCrossingTest.test_TWO_INTERLEAVED_flows_each_get_their_OWN_token, test_session_oidc.OidcCrossingTest.test_a_MULTI_AUDIENCE_token_with_NO_azp_is_REFUSED, test_session_oidc.OidcCrossingTest.test_a_seated_subject_crosses_and_gets_THE_SAME_witnessed_session, test_session_oidc.OidcCrossingTest.test_an_EXPIRED_token_is_refused, test_session_oidc.OidcCrossingTest.test_an_issuer_configured_WITH_A_TRAILING_SLASH_still_crosses; conditional on G3a's ledger (C(T) runs their code).
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, ct_eq, validate_id_token · other groups' functions: G3a 2 · first sight: FIRM(M); carve: TABLE (carve rejected: a pass inside the skew).
  T red on: G4a-058, G4a-071 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-072, G4a-073, G4a-074, 1 hot σ (043…043).
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-071 → 1 (test_session_oidc).
- **`ExpiryValidation.test_finite_expired_values_are_refused`** — **KEEP (§5)**: AUTHN — the ID-token verifier's refusals.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, validate_id_token · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the ID-token verifier's refusals).
  T red on: G4a-058, G4a-071 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-072, G4a-073, G4a-074.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-071 → 1 (test_session_oidc).
- **`ExpiryValidation.test_finite_future_expiry_is_accepted`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-058; E\* red on them: test_session_oidc.OidcCrossingTest.test_TWO_INTERLEAVED_flows_each_get_their_OWN_token, test_session_oidc.OidcCrossingTest.test_a_MULTI_AUDIENCE_token_with_NO_azp_is_REFUSED, test_session_oidc.OidcCrossingTest.test_a_seated_subject_crosses_and_gets_THE_SAME_witnessed_session, test_session_oidc.OidcCrossingTest.test_an_issuer_configured_WITH_A_TRAILING_SLASH_still_crosses; conditional on G3a's ledger (C(T) runs their code).
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, ct_eq, validate_id_token · other groups' functions: G3a 2 · first sight: FIRM(M); carve: TABLE (carve rejected: a pass of the verifier).
  T red on: G4a-058 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 1 hot σ (043…043).
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc).
- **`ExpiryValidation.test_rs256_algorithm_pin_is_preserved`** — **KEEP (§5)**: AUTHN — the ID-token verifier's refusals.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, validate_id_token · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the ID-token verifier's refusals).
  T red on: G4a-058, G4a-066 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-066 → 1 (test_session_oidc).
- **`ExpiryValidation.test_signed_exponent_overflow_is_refused`** — **KEEP (§5)**: AUTHN — the ID-token verifier's refusals.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, validate_id_token · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the ID-token verifier's refusals).
  T red on: G4a-058, G4a-072 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-073, G4a-074.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-072 → 0.
- **`ExpiryValidation.test_signed_missing_or_non_numeric_expiry_is_refused`** — **KEEP (§5)**: AUTHN — the ID-token verifier's refusals.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, validate_id_token · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the ID-token verifier's refusals).
  T red on: G4a-058 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc).
- **`ExpiryValidation.test_signed_nonfinite_literals_are_refused`** — **KEEP (§5)**: AUTHN — the ID-token verifier's refusals.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, validate_id_token · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the ID-token verifier's refusals).
  T red on: G4a-058, G4a-072 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-073, G4a-074.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-072 → 0.
- **`ExpiryValidation.test_signed_wrong_audience_is_refused`** — **KEEP (§5)**: AUTHN — the ID-token verifier's refusals.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, validate_id_token · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the ID-token verifier's refusals).
  T red on: G4a-058, G4a-068 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-068 → 1 (test_session_oidc).
- **`ExpiryValidation.test_signed_wrong_issuer_is_refused`** — **KEEP (§5)**: AUTHN — the ID-token verifier's refusals.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, validate_id_token · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the ID-token verifier's refusals).
  T red on: G4a-058, G4a-067 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-067 → 1 (test_session_oidc).
- **`ExpiryValidation.test_signed_wrong_nonce_is_refused`** — **KEEP (§5)**: AUTHN — the ID-token verifier's refusals.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, ct_eq, validate_id_token · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the ID-token verifier's refusals).
  T red on: G4a-058, G4a-073 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-074, 1 hot σ (043…043).
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-073 → 1 (test_session_oidc).
- **`ExpiryValidation.test_wrong_signature_is_refused`** — **KEEP (§5)**: AUTHN — the ID-token verifier's refusals.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, ct_eq, validate_id_token · other groups' functions: G3a 2 · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the ID-token verifier's refusals).
  T red on: G4a-058 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 1 hot σ (043…043).
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc).

### `test_reason_visible`

- **`Acts.test_every_act_refuses_an_invisible_NAME`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 1, G2 1, G3a 6, G3b 5 · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`Acts.test_every_act_refuses_an_invisible_reason`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 1, G2 1, G3a 5, G3b 7 · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`Acts.test_set_freeze_used_to_pass_a_single_space`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 3 · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`Acts.test_the_key_env_gap_reads_an_INVISIBLE_key_as_ABSENT`** — **REMAINS**: no G4a-owned function in its body; its code is G1 (21), G2 (14), G5 (13), G3b (9), G3a (5), G4b (2); and G6 (the schema its class builds).
  C(T) G4a-owned (traced, body): — · other groups' functions: G1 21, G2 14, G3a 5, G3b 9, G4b 2, G5 13 · first sight: FIRM(M); carve: TABLE (carve rejected: a configuration-honesty read (an invisible key reads absent), no refusal).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleGateIsShared.test_every_acting_panel_imports_the_shared_gate`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleGateIsShared.test_every_control_that_ARMS_an_act_routes_through_the_gate`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleGateIsShared.test_no_panel_gates_on_trim`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`ConsoleGateIsShared.test_the_REASON_is_never_TESTED_except_through_the_predicate`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`NoGateMayGoBackToStrip.test_no_module_gates_emptiness_on_strip`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`Predicate.test_a_real_reason_passes`** — **REMAINS**: no G4a-owned function in its body; its code is G3a (2).
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 2 · first sight: FIRM(M); carve: TABLE (carve rejected: a pass of the predicate (not a vacuity control)).
  T red on: none · green although σ ∈ C(T): none.
- **`Predicate.test_a_visible_reason_carrying_an_invisible_still_passes`** — **REMAINS**: no G4a-owned function in its body; its code is G3a (2).
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 2 · first sight: FIRM(M); carve: TABLE (carve rejected: a pass of the predicate).
  T red on: none · green although σ ∈ C(T): none.
- **`Predicate.test_every_invisible_reason_is_refused`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 2 · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`Predicate.test_none_is_refused_rather_than_raising`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 2 · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`Predicate.test_the_old_spelling_would_have_passed_three_of_them`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 2 · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`Routes.test_a_correction_refuses_an_all_INVISIBLE_harmed_name`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, validation_refused · other groups' functions: G4b 3, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 30 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`Routes.test_a_real_reason_still_reaches_past_the_guard`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 1, G3a 4, G3b 6, G4b 15, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-012, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 27 hot σ (001…215).
  E\* on each reddening σ: G4a-012 → 5 (test_console_escalations, test_session, test_session_oidc); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`Routes.test_every_route_refuses_every_invisible_reason`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, validation_refused · other groups' functions: G3a 2, G4b 12, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 30 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`Routes.test_the_health_page_calls_an_INVISIBLE_key_unconfigured`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-002, G4a-003, G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G1 9, G3a 2, G4b 4, G5 2 · first sight: FIRM(M); carve: TABLE (carve rejected: a read of the health page's mind field, no refusal).
  T red on: G4a-002, G4a-003, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 26 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`Routes.test_the_operators_words_are_sealed_exactly_as_typed`** — **FOLD-or-DELETE**: every reddening G4a σ also reddens an E\*: G4a-012; E\* red on them: test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person, test_reason_visible.Routes.test_a_real_reason_still_reaches_past_the_guard, test_session.SessionSeamTest.test_login_then_whoami_carries_the_operator, test_session.SessionSeamTest.test_the_operator_is_the_directory_name_not_a_body_string, test_session_oidc.OidcCrossingTest.test_TWO_INTERLEAVED_flows_each_get_their_OWN_token, test_session_oidc.OidcCrossingTest.test_a_seated_subject_crosses_and_gets_THE_SAME_witnessed_session; conditional on G3a, G4b, G5, G6's ledger (C(T) runs their code; G6 = the schema this class builds).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, read_send_posture · other groups' functions: G3a 3, G4b 7, G5 2 · first sight: FIRM(M); carve: TABLE (carve rejected: sealing fidelity, no refusal).
  T red on: G4a-002, G4a-003, G4a-012, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, 25 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-012 → 6 (test_console_escalations, test_reason_visible, test_session, test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`TheConfessionsAudienceDropsInvisibleNames.test_an_invisible_harmed_ref_is_not_a_named_person`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: G3a 2, G3b 1 · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`TheEdgeRefusesControlCharactersWithWords.test_a_control_or_separator_INSIDE_a_visible_reason_is_refused_with_the_guards_sentence`** — **KEEP (§5)**: VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading).
  C(T) G4a-owned (traced, body): — · other groups' functions: G4b 1 · first sight: FIRM(M); carve: KEEP§5 (VALID — the visible-reason refusal at the acting entry (§8.4's trust-boundary reading)).
  T red on: none · green although σ ∈ C(T): none.
- **`TheEdgeRefusesControlCharactersWithWords.test_a_plain_visible_reason_still_passes_every_edge`** — **REMAINS**: no G4a-owned function in its body; its code is G4b (1).
  C(T) G4a-owned (traced, body): — · other groups' functions: G4b 1 · first sight: FIRM(M); carve: TABLE (carve rejected: a pass at every edge).
  T red on: none · green although σ ∈ C(T): none.

### `test_session`

- **`SessionSeamTest.test_a_NON_ASCII_signature_refuses_and_does_NOT_raise`** — **KEEP (§5)**: AUTHN — the acting-plane guard, the session seam.
  C(T) G4a-owned (traced, body): ct_eq, _b64e, _secret, _sign, _verify_token · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the acting-plane guard, the session seam).
  T red on: none · green although σ ∈ C(T): 8 hot σ (001…043).
- **`SessionSeamTest.test_a_cross_tenant_token_NEVER_REACHES_THE_DATABASE`** — **KEEP (§5)**: AUTHN — the acting-plane guard, the session seam.
  C(T) G4a-owned (traced, body): ct_eq, _b64d, _b64e, _conn, _dsn, _resolve_operator, _secret, _sign, _verify_token, mint_token, require_operator · other groups' functions: G5 2 · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the acting-plane guard, the session seam).
  T red on: G4a-002, G4a-003, G4a-013, G4a-017, G4a-041, G4a-042, G4a-202 · green although σ ∈ C(T): 11 hot σ (001…043).
  E\* on each reddening σ: G4a-002 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 19 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-013 → 0; G4a-017 → 1 (test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-202 → 9 (test_session, test_session_oidc).
- **`SessionSeamTest.test_a_cross_tenant_token_is_refused`** — **KEEP (§5)**: AUTHN — the acting-plane guard, the session seam.
  C(T) G4a-owned (traced, body): ct_eq, _b64d, _b64e, _resolve_operator, _secret, _sign, _verify_token, mint_token, require_operator · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the acting-plane guard, the session seam).
  T red on: G4a-017, G4a-202 · green although σ ∈ C(T): 14 hot σ (001…043).
  E\* on each reddening σ: G4a-017 → 1 (test_session_oidc); G4a-202 → 9 (test_session, test_session_oidc).
- **`SessionSeamTest.test_a_signed_token_for_an_unknown_operator_is_refused`** — **KEEP (§5)**: AUTHN — the acting-plane guard, the session seam.
  C(T) G4a-owned (traced, body): ct_eq, _b64d, _b64e, _conn, _dsn, _resolve_operator, _secret, _sign, _verify_token, mint_token, require_operator · other groups' functions: G5 2 · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the acting-plane guard, the session seam).
  T red on: G4a-017, G4a-041, G4a-042, G4a-202 · green although σ ∈ C(T): 14 hot σ (001…043).
  E\* on each reddening σ: G4a-017 → 1 (test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-202 → 9 (test_session, test_session_oidc).
- **`SessionSeamTest.test_a_tampered_token_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-006, G4a-027, G4a-041, G4a-042, G4a-202 · green although σ ∈ C(T): 23 hot σ (001…215).
  E\* on each reddening σ: G4a-006 → 1 (test_session); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-202 → 8 (test_session, test_session_oidc).
- **`SessionSeamTest.test_a_validly_signed_token_with_a_NON_UUID_op_refuses_FLAT_not_500`** — **KEEP (§5)**: AUTHN — the acting-plane guard, the session seam.
  C(T) G4a-owned (traced, body): ct_eq, _b64d, _b64e, _resolve_operator, _secret, _sign, _verify_token, mint_token, require_operator · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the acting-plane guard, the session seam).
  T red on: G4a-014, G4a-017, G4a-202 · green although σ ∈ C(T): 13 hot σ (001…043).
  E\* on each reddening σ: G4a-014 → 0; G4a-017 → 1 (test_session_oidc); G4a-202 → 9 (test_session, test_session_oidc).
- **`SessionSeamTest.test_an_EXPIRED_session_token_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, whoami · other groups' functions: G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-005, G4a-007, G4a-027, G4a-041, G4a-042, G4a-202 · green although σ ∈ C(T): G4a-029, 24 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-005 → 0; G4a-007 → 0; G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-202 → 8 (test_session, test_session_oidc).
- **`SessionSeamTest.test_login_body_cannot_smuggle_an_identity`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): validation_refused, storable_text · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-020 · green although σ ∈ C(T): 6 hot σ (018…078).
  E\* on each reddening σ: G4a-020 → 0.
- **`SessionSeamTest.test_login_is_an_anti_oracle`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): provider, required, _conn, _dsn, login, storable_text · other groups' functions: G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-027, G4a-028, G4a-041, G4a-042, G4a-215 · green although σ ∈ C(T): 7 hot σ (018…046).
  E\* on each reddening σ: G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-028 → 2 (test_console_text_boundary, test_session); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-215 → 2 (test_console_text_boundary, test_session).
- **`SessionSeamTest.test_login_then_whoami_carries_the_operator`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, whoami · other groups' functions: G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-012, G4a-022, G4a-027, G4a-029, G4a-041, G4a-042, G4a-202 · green although σ ∈ C(T): 24 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-012 → 5 (test_console_escalations, test_reason_visible, test_session, test_session_oidc); G4a-022 → 0; G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-029 → 3 (test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-202 → 8 (test_session, test_session_oidc).
- **`SessionSeamTest.test_logout_clears_the_cookie`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, logout, whoami · other groups' functions: G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-016, G4a-027, G4a-040, G4a-041, G4a-042, G4a-202 · green although σ ∈ C(T): G4a-029, 25 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-016 → 2 (test_api, test_health_seam); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-040 → 0; G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-202 → 8 (test_session, test_session_oidc).
- **`SessionSeamTest.test_reads_stay_open_no_session_required`** — **KEEP (§5)**: AUTHN — the acting-plane guard, the session seam.
  C(T) G4a-owned (traced, body): _conn, _dsn, console_queue, require_operator, read_send_posture, _assume_reader, read_queue, read_queue.<locals>.<genexpr> · other groups' functions: G4b 3 · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the acting-plane guard, the session seam).
  T red on: G4a-016, G4a-083 · green although σ ∈ C(T): G4a-097, G4a-173, G4a-174, G4a-175, G4a-176, G4a-177, G4a-185, G4a-187, G4a-188, G4a-189, G4a-190, G4a-191, G4a-192, G4a-193, G4a-198, G4a-207, G4a-208, G4a-209, G4a-210, 2 hot σ (017…082).
  E\* on each reddening σ: G4a-016 → 3 (test_api, test_health_seam, test_session); G4a-083 → 1 (test_api).
- **`SessionSeamTest.test_the_constant_time_compare_is_TOTAL_over_every_str`** — **KEEP (§5)**: AUTHN — the acting-plane guard, the session seam.
  C(T) G4a-owned (traced, body): ct_eq · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the acting-plane guard, the session seam).
  T red on: G4a-043 · green although σ ∈ C(T): none.
  E\* on each reddening σ: G4a-043 → 0.
- **`SessionSeamTest.test_the_operator_is_the_directory_name_not_a_body_string`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, whoami · other groups' functions: G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-012, G4a-027, G4a-029, G4a-041, G4a-042, G4a-202 · green although σ ∈ C(T): 25 hot σ (001…215).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-012 → 5 (test_console_escalations, test_reason_visible, test_session, test_session_oidc); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-029 → 3 (test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-202 → 8 (test_session, test_session_oidc).
- **`SessionSeamTest.test_the_password_is_actually_verified`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-027, G4a-028, G4a-041, G4a-042, G4a-215 · green although σ ∈ C(T): 15 hot σ (001…046).
  E\* on each reddening σ: G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-028 → 2 (test_console_text_boundary, test_session); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-215 → 2 (test_console_text_boundary, test_session).
- **`SessionSeamTest.test_the_session_cookie_is_HTTPONLY_and_SAMESITE_STRICT`** — **KEEP (§5)**: AUTHN — the acting-plane guard, the session seam.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G5 2 · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the acting-plane guard, the session seam).
  T red on: G4a-023, G4a-024, G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 15 hot σ (001…215).
  E\* on each reddening σ: G4a-023 → 0; G4a-024 → 0; G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`SessionSeamTest.test_the_signing_bites_when_the_SECRET_is_sabotaged`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-001, G4a-004, G4a-006, G4a-027, G4a-041, G4a-042, G4a-202 · green although σ ∈ C(T): 21 hot σ (002…215).
  E\* on each reddening σ: G4a-001 → 0; G4a-004 → 0; G4a-006 → 1 (test_session); G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-202 → 8 (test_session, test_session_oidc).
- **`SessionSeamTest.test_whoami_REFUSES_without_a_session`** — **KEEP (§5)**: AUTHN — the acting-plane guard, the session seam.
  C(T) G4a-owned (traced, body): require_operator · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the acting-plane guard, the session seam).
  T red on: G4a-016, G4a-202 · green although σ ∈ C(T): 1 hot σ (017…017).
  E\* on each reddening σ: G4a-016 → 3 (test_api, test_health_seam, test_session); G4a-202 → 9 (test_session, test_session_oidc).

### `test_session_oidc`

- **`IdTokenVerifierTest.test_a_NON_HTTPS_issuer_that_is_not_this_machine_is_refused`** — **KEEP (§5)**: AUTHN — the OIDC identity crossing.
  C(T) G4a-owned (traced, body): _assert_reachable, _fetch, discover · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the OIDC identity crossing).
  T red on: G4a-047 · green although σ ∈ C(T): G4a-048, G4a-049, G4a-050, G4a-051, G4a-052.
  E\* on each reddening σ: G4a-047 → 0.
- **`IdTokenVerifierTest.test_a_SHORT_MODULUS_is_refused_however_valid_its_signature`** — **KEEP (§5)**: AUTHN — the OIDC identity crossing.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the OIDC identity crossing).
  T red on: G4a-058, G4a-060 · green although σ ∈ C(T): G4a-059, G4a-061, G4a-062, G4a-063.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-060 → 0.
- **`IdTokenVerifierTest.test_a_SIGNATURE_OF_THE_WRONG_LENGTH_is_refused`** — **KEEP (§5)**: AUTHN — the OIDC identity crossing.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the OIDC identity crossing).
  T red on: G4a-058, G4a-061 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-062, G4a-063.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-061 → 0.
- **`IdTokenVerifierTest.test_a_signature_over_OTHER_BYTES_does_not_verify`** — **KEEP (§5)**: AUTHN — the OIDC identity crossing.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the OIDC identity crossing).
  T red on: G4a-058 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-062, G4a-063.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc).
- **`IdTokenVerifierTest.test_an_EMPTY_SUBJECT_is_refused_by_the_verifier`** — **KEEP (§5)**: AUTHN — the OIDC identity crossing.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok, _select_key, ct_eq, validate_id_token · other groups' functions: G3a 2 · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the OIDC identity crossing).
  T red on: G4a-074 · green although σ ∈ C(T): G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, 1 hot σ (043…043).
  E\* on each reddening σ: G4a-074 → 0.
- **`IdTokenVerifierTest.test_an_OUT_OF_RANGE_SIGNATURE_SPELLING_is_refused`** — **KEEP (§5)**: AUTHN — the OIDC identity crossing.
  C(T) G4a-owned (traced, body): _b64d, _rs256_ok · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the OIDC identity crossing).
  T red on: G4a-058, G4a-062 · green although σ ∈ C(T): G4a-059, G4a-060, G4a-061, G4a-063.
  E\* on each reddening σ: G4a-058 → 4 (test_session_oidc); G4a-062 → 0.
- **`IdTokenVerifierTest.test_http_loopback_is_refused_UNLESS_the_test_flag_is_set`** — **KEEP (§5)**: AUTHN — the OIDC identity crossing.
  C(T) G4a-owned (traced, body): _assert_reachable · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the OIDC identity crossing).
  T red on: G4a-047, G4a-048 · green although σ ∈ C(T): none.
  E\* on each reddening σ: G4a-047 → 0; G4a-048 → 0.
- **`OidcCrossingTest.test_LOSING_a_secret_fails_OPEN_by_default_and_CLOSED_under_the_latch`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, oidc_start · other groups' functions: G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-025, G4a-026, G4a-027, G4a-033, G4a-041, G4a-042, G4a-044 · green although σ ∈ C(T): G4a-031, G4a-032, 14 hot σ (001…215).
  E\* on each reddening σ: G4a-025 → 1 (test_session_oidc); G4a-026 → 0; G4a-027 → 18 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session); G4a-033 → 0; G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-044 → 0.
- **`OidcCrossingTest.test_TWO_INTERLEAVED_flows_each_get_their_OWN_token`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, _assert_reachable, _fetch, _rs256_ok, _select_key, authorization_url, discover, exchange_code, fetch_jwks, validate_id_token, _mint_flow, _read_flow, _redirect_uri, _resolve_by_subject, oidc_callback, oidc_start, whoami · other groups' functions: G3a 2, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-010, G4a-012, G4a-029, G4a-030, G4a-037, G4a-038, G4a-041, G4a-042, G4a-058, G4a-202 · green although σ ∈ C(T): G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 18 hot σ (001…045).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-010 → 6 (test_session_oidc); G4a-012 → 5 (test_console_escalations, test_reason_visible, test_session, test_session_oidc); G4a-029 → 3 (test_session, test_session_oidc); G4a-030 → 3 (test_session_oidc); G4a-037 → 3 (test_session_oidc); G4a-038 → 2 (test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-058 → 3 (test_session_oidc); G4a-202 → 8 (test_session, test_session_oidc).
- **`OidcCrossingTest.test_a_DISABLED_seat_cannot_cross`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, _rs256_ok, _select_key, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _conn, _dsn, _mint_flow, _read_flow, _redirect_uri, _resolve_by_subject, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: G3a 2, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-015, G4a-030, G4a-038, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-015 → 0; G4a-030 → 3 (test_session_oidc); G4a-038 → 2 (test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`OidcCrossingTest.test_a_DISCOVERY_DOCUMENT_CLAIMING_ANOTHER_ISSUER_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _fetch, discover, provider, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-032, G4a-051 · green although σ ∈ C(T): G4a-031, G4a-033, G4a-047, G4a-048, G4a-049, G4a-050, G4a-052, 2 hot σ (044…045).
  E\* on each reddening σ: G4a-032 → 0; G4a-051 → 0.
- **`OidcCrossingTest.test_a_FOREIGN_azp_on_a_SINGLE_audience_token_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, _rs256_ok, _select_key, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-069 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-069 → 0.
- **`OidcCrossingTest.test_a_MISMATCHED_state_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _fetch, authorization_url, ct_eq, discover, provider, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-034 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-034 → 1 (test_session_oidc).
- **`OidcCrossingTest.test_a_MULTI_AUDIENCE_token_with_NO_azp_is_REFUSED`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, _assert_reachable, _fetch, _rs256_ok, _select_key, authorization_url, discover, exchange_code, fetch_jwks, validate_id_token, _mint_flow, _read_flow, _redirect_uri, _resolve_by_subject, oidc_callback, oidc_start · other groups' functions: G3a 2, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-010, G4a-037, G4a-041, G4a-042, G4a-058, G4a-070 · green although σ ∈ C(T): G4a-011, G4a-030, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-071, G4a-072, G4a-073, G4a-074, 13 hot σ (001…045).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-010 → 6 (test_session_oidc); G4a-037 → 3 (test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-058 → 3 (test_session_oidc); G4a-070 → 0.
- **`OidcCrossingTest.test_a_NON_ASCII_state_refuses_FLAT_not_500`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _fetch, authorization_url, ct_eq, discover, provider, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-034 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-034 → 1 (test_session_oidc).
- **`OidcCrossingTest.test_a_TAMPERED_signature_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, _rs256_ok, _select_key, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: none · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 11 hot σ (001…045).
- **`OidcCrossingTest.test_a_WRONG_AUDIENCE_token_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, _rs256_ok, _select_key, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-068 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-068 → 0.
- **`OidcCrossingTest.test_a_WRONG_ISSUER_token_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, _rs256_ok, _select_key, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-067 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-067 → 0.
- **`OidcCrossingTest.test_a_WRONG_NONCE_token_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, _rs256_ok, _select_key, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-073 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-074, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-073 → 0.
- **`OidcCrossingTest.test_a_callback_with_NO_CODE_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _fetch, authorization_url, ct_eq, discover, provider, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: none · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, 11 hot σ (001…045).
- **`OidcCrossingTest.test_a_callback_with_NO_FLOW_COOKIE_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _fetch, authorization_url, discover, provider, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: none · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, 5 hot σ (001…045).
- **`OidcCrossingTest.test_a_code_THE_PROVIDER_WILL_NOT_EXCHANGE_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _fetch, authorization_url, ct_eq, discover, exchange_code, provider, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-010 · green although σ ∈ C(T): G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, 9 hot σ (001…045).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-010 → 6 (test_session_oidc).
- **`OidcCrossingTest.test_a_seated_subject_crosses_and_gets_THE_SAME_witnessed_session`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, _assert_reachable, _fetch, _rs256_ok, _select_key, authorization_url, discover, exchange_code, fetch_jwks, validate_id_token, _mint_flow, _read_flow, _redirect_uri, _resolve_by_subject, oidc_callback, oidc_start, whoami · other groups' functions: G3a 2, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-010, G4a-012, G4a-029, G4a-030, G4a-037, G4a-041, G4a-042, G4a-058, G4a-202 · green although σ ∈ C(T): G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 18 hot σ (001…045).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-010 → 6 (test_session_oidc); G4a-012 → 5 (test_console_escalations, test_reason_visible, test_session, test_session_oidc); G4a-029 → 3 (test_session, test_session_oidc); G4a-030 → 3 (test_session_oidc); G4a-037 → 3 (test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-058 → 3 (test_session_oidc); G4a-202 → 8 (test_session, test_session_oidc).
- **`OidcCrossingTest.test_a_token_signed_by_an_UNKNOWN_KEY_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, _select_key, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-065 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-064, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-065 → 0.
- **`OidcCrossingTest.test_an_EXPIRED_token_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, _rs256_ok, _select_key, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-071 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-072, G4a-073, G4a-074, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-071 → 0.
- **`OidcCrossingTest.test_an_IdP_SUBJECT_WITH_NO_SEAT_IS_REFUSED_AND_NOTHING_IS_CREATED`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, _rs256_ok, _select_key, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _conn, _dsn, _mint_flow, _read_flow, _redirect_uri, _resolve_by_subject, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: G3a 2, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-030, G4a-038, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-030 → 3 (test_session_oidc); G4a-038 → 2 (test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`OidcCrossingTest.test_an_UNREACHABLE_provider_says_SO_and_not_unconfigured`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _fetch, discover, provider, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: none · green although σ ∈ C(T): G4a-031, G4a-032, G4a-033, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, 2 hot σ (044…045).
- **`OidcCrossingTest.test_an_UNSIGNED_or_HMAC_token_is_refused`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: none · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 11 hot σ (001…045).
- **`OidcCrossingTest.test_an_issuer_configured_WITH_A_TRAILING_SLASH_still_crosses`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, _assert_reachable, _fetch, _rs256_ok, _select_key, authorization_url, discover, exchange_code, fetch_jwks, validate_id_token, _mint_flow, _read_flow, _redirect_uri, _resolve_by_subject, oidc_callback, oidc_start · other groups' functions: G3a 2, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-010, G4a-037, G4a-041, G4a-042, G4a-045, G4a-058 · green although σ ∈ C(T): G4a-011, G4a-030, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 12 hot σ (001…044).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-010 → 6 (test_session_oidc); G4a-037 → 3 (test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-045 → 0; G4a-058 → 3 (test_session_oidc).
- **`OidcCrossingTest.test_the_ALG_PIN_bites_an_HS_header_over_a_VALID_RS256_signature`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _b64d, _fetch, authorization_url, ct_eq, discover, exchange_code, fetch_jwks, provider, validate_id_token, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _secret, _sign, _verify_token, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-066 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 11 hot σ (001…045).
  E\* on each reddening σ: G4a-066 → 0.
- **`OidcCrossingTest.test_the_DATABASE_refuses_a_PLAINTEXT_PASSWORD_and_a_BLANK_NAME`** — **KEEP (§5)**: AUTHN — the OIDC identity crossing.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the OIDC identity crossing).
  T red on: none · green although σ ∈ C(T): none.
- **`OidcCrossingTest.test_the_DATABASE_refuses_a_second_seat_claiming_ONE_subject`** — **KEEP (§5)**: AUTHN — the OIDC identity crossing.
  C(T) G4a-owned (traced, body): — · other groups' functions: none · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the OIDC identity crossing).
  T red on: none · green although σ ∈ C(T): none.
- **`OidcCrossingTest.test_the_TWO_COOKIES_cannot_be_replayed_as_each_other`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _fetch, authorization_url, ct_eq, discover, provider, _b64d, _b64e, _mint_flow, _read_flow, _redirect_uri, _resolve_operator, _secret, _sign, _verify_token, mint_token, oidc_callback, oidc_start, require_operator · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-017, G4a-202 · green although σ ∈ C(T): G4a-010, G4a-011, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, 16 hot σ (001…045).
  E\* on each reddening σ: G4a-017 → 0; G4a-202 → 8 (test_session, test_session_oidc).
- **`OidcCrossingTest.test_the_authorization_request_is_the_real_one`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): _assert_reachable, _fetch, authorization_url, discover, provider, _b64e, _mint_flow, _redirect_uri, _secret, _sign, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-053 · green although σ ∈ C(T): G4a-010, G4a-031, G4a-032, G4a-033, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-054, 5 hot σ (001…045).
  E\* on each reddening σ: G4a-053 → 0.
- **`OidcCrossingTest.test_the_code_exchange_carries_the_client_credential_and_the_uri`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, _assert_reachable, _fetch, _rs256_ok, _select_key, authorization_url, discover, exchange_code, fetch_jwks, validate_id_token, _mint_flow, _read_flow, _redirect_uri, _resolve_by_subject, oidc_callback, oidc_start · other groups' functions: G3a 2, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-010, G4a-041, G4a-042 · green although σ ∈ C(T): G4a-011, G4a-030, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-055, G4a-056, G4a-057, G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 13 hot σ (001…045).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-010 → 6 (test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).
- **`OidcCrossingTest.test_the_exchange_follows_the_issuers_advertised_auth_method`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩, _assert_reachable, _fetch, _rs256_ok, _select_key, authorization_url, discover, exchange_code, fetch_jwks, validate_id_token, _mint_flow, _read_flow, _redirect_uri, _resolve_by_subject, oidc_callback, oidc_start · other groups' functions: G3a 2, G5 2 · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-002, G4a-003, G4a-010, G4a-041, G4a-042, G4a-055 · green although σ ∈ C(T): G4a-011, G4a-030, G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, G4a-039, G4a-047, G4a-048, G4a-049, G4a-050, G4a-051, G4a-052, G4a-053, G4a-054, G4a-056, G4a-057, G4a-058, G4a-059, G4a-060, G4a-061, G4a-062, G4a-063, G4a-064, G4a-065, G4a-066, G4a-067, G4a-068, G4a-069, G4a-070, G4a-071, G4a-072, G4a-073, G4a-074, 13 hot σ (001…045).
  E\* on each reddening σ: G4a-002 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-003 → 18 (test_console_escalations, test_console_ledger, test_reason_visible, test_session, test_session_oidc); G4a-010 → 6 (test_session_oidc); G4a-041 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 26 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-055 → 0.
- **`OidcCrossingTest.test_the_sandbox_password_RETIRES_when_the_IdP_is_configured`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): provider, login, storable_text · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: G4a-025 · green although σ ∈ C(T): 8 hot σ (018…215).
  E\* on each reddening σ: G4a-025 → 1 (test_session_oidc).
- **`UnconfiguredPostureTest.test_a_PARTIAL_configuration_is_NOT_configured_but_the_LATCH_closes_it`** — **KEEP (§5)**: AUTHN — the OIDC identity crossing.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G5 2 · first sight: FIRM(M); carve: KEEP§5 (AUTHN — the OIDC identity crossing).
  T red on: G4a-026, G4a-027, G4a-041, G4a-042, G4a-044 · green although σ ∈ C(T): 15 hot σ (001…215).
  E\* on each reddening σ: G4a-026 → 1 (test_session_oidc); G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-044 → 1 (test_session_oidc).
- **`UnconfiguredPostureTest.test_the_crossing_says_it_is_NOT_CONFIGURED_rather_than_pretending`** — **KEEP (named E\*)**: a member of the named E* (inventory §3b; doctrine §8.7).
  C(T) G4a-owned (traced, body): provider, required, oidc_callback, oidc_start · other groups' functions: none · first sight: FIRM(M); carve: E* (a member of the named E* (inventory §3b; doctrine §8.7)).
  T red on: none · green although σ ∈ C(T): G4a-031, G4a-032, G4a-033, G4a-034, G4a-035, G4a-036, G4a-037, G4a-038, 3 hot σ (044…046).
- **`UnconfiguredPostureTest.test_the_sandbox_password_still_signs_a_seat_in`** — **UNDECIDED**: only σ that break every connection or every sign-in redden it (G4a-027, G4a-041, G4a-042): G4a's σ cannot discriminate its assertion.
  C(T) G4a-owned (traced, body): ⟨sign-in/guard path⟩ · other groups' functions: G5 2 · first sight: FIRM(M); carve: TABLE (carve rejected: a pass: the unconfigured posture keeps the password door).
  T red on: G4a-027, G4a-041, G4a-042 · green although σ ∈ C(T): 17 hot σ (001…215).
  E\* on each reddening σ: G4a-027 → 19 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-041 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc); G4a-042 → 27 (test_console_escalations, test_console_ledger, test_console_text_boundary, test_reason_visible, test_session, test_session_oidc).


## 3. Unwitnessed functions

**Definition.** An owned function is *unwitnessed* when no σ run over it reddened any test in any module the σ ran (phases A–C2); *partly witnessed* when some of its σ reddened nothing. A σ that reddens nothing is a finding (inventory §6b rule 5): the class it models has no witness anywhere in the traced coverage. For a hot σ (§2a) "nothing" is measured over the group's own modules and `test_session`, then over every remaining covering module (phase C) — so a hot σ that reddened nothing ran on its whole traced coverage. The table is generated; the sentences after it are my reading of what the notable rows mean.

| σ that reddened nothing | function | what it breaks | modules run |
|---|---|---|---:|
| `G4a-008-_verify_token-b` | `api/session.py::_verify_token` | the two-part shape check deleted (a malformed token raises) | 20 |
| `G4a-009-_verify_token-b` | `api/session.py::_verify_token` | the payload-is-an-object check deleted | 20 |
| `G4a-011-_read_flow-b` | `api/session.py::_read_flow` | the flow reader's type-stamp check deleted | 1 |
| `G4a-031-oidc_start-c` | `api/session.py::oidc_start` | the flow cookie lax -> strict | 1 |
| `G4a-035-oidc_callback-b` | `api/session.py::oidc_callback` | the callback's missing-code refusal deleted | 1 |
| `G4a-036-oidc_callback-d` | `api/session.py::oidc_callback` | the used flow cookie is not deleted | 1 |
| `G4a-039-_redirect_uri-c` | `api/session.py::_redirect_uri` | the configured redirect URI ignored | 1 |
| `G4a-046-required-c` | `api/oidc.py::required` | the latch reads only '1' | 20 |
| `G4a-049-_fetch-b` | `api/oidc.py::_fetch` | the document size bound deleted | 1 |
| `G4a-050-_fetch-b` | `api/oidc.py::_fetch` | the not-an-object refusal deleted | 1 |
| `G4a-052-discover-b` | `api/oidc.py::discover` | discovery's required-endpoint check deleted | 1 |
| `G4a-054-authorization_url-b` | `api/oidc.py::authorization_url` | the authorization endpoint's https check deleted | 1 |
| `G4a-056-exchange_code-b` | `api/oidc.py::exchange_code` | the missing-id_token refusal deleted | 1 |
| `G4a-057-fetch_jwks-c` | `api/oidc.py::fetch_jwks` | non-object JWKS entries pass through | 1 |
| `G4a-059-_rs256_ok-b` | `api/oidc.py::_rs256_ok` | the RSA key-type check deleted | 2 |
| `G4a-063-_rs256_ok-c` | `api/oidc.py::_rs256_ok` | the verifier PARSES the recovered block's tail instead of constructing the whole | 2 |
| `G4a-064-_select_key-c` | `api/oidc.py::_select_key` | with no kid and several RSA keys, the first is used | 2 |
| `G4a-097-console_queue-c` | `api/app.py::console_queue` | the queue route reads one row | 2 |
| `G4a-104-sms_inbound-c` | `api/app.py::sms_inbound` | the emergency redirect no longer leads the reply | 3 |
| `G4a-105-sms_inbound-c` | `api/app.py::sms_inbound` | the SMS provenance says direct | 3 |
| `G4a-121-_record_fetch-c` | `api/app.py::_record_fetch` | a NULL anchor never counts | 1 |
| `G4a-124-_notice_html.<locals>.esc-c` | `api/app.py::_notice_html.<locals>.esc` | the notice page stops escaping | 2 |
| `G4a-138-open_dispatch-c` | `console/dispatch_read.py::open_dispatch` | page contact and channel swapped | 1 |
| `G4a-145-read_holds-b` | `console/holds.py::read_holds` | a malformed card id reaches the database | 1 |
| `G4a-151-_walk-b` | `console/ledger.py::_walk` | the ledger's canonical check disabled | 2 |
| `G4a-152-_walk-b` | `console/ledger.py::_walk` | the ledger's prev-link check disabled | 2 |
| `G4a-153-_walk-b` | `console/ledger.py::_walk` | the ledger's row-hash check disabled | 2 |
| `G4a-177-read_send_posture-c` | `console/posture.py::read_send_posture` | _FENCE: a missing platform row reads OPEN (fail open) | 9 |
| `G4a-195-read_evidence-c` | `console/queue.py::read_evidence` | evidence in reverse step order | 2 |
| `G4a-196-read_evidence-d` | `console/queue.py::read_evidence` | read_evidence never drops to the reduced role | 2 |
| `G4a-197-EvidenceRow-c` | `console/queue.py::EvidenceRow` | EvidenceRow.claim typed as an object only | 3 |

**Unwitnessed owned functions** (every σ run over them reddened nothing; 9): `api/app.py::_notice_html.<locals>.esc`, `api/app.py::console_queue`, `api/oidc.py::_fetch`, `api/oidc.py::fetch_jwks`, `api/oidc.py::required`, `api/session.py::_read_flow`, `api/session.py::_redirect_uri`, `console/queue.py::EvidenceRow`, `console/queue.py::read_evidence`

**Partly witnessed** (some σ reddened nothing; 14): `api/app.py::_record_fetch`, `api/app.py::sms_inbound`, `api/oidc.py::_rs256_ok`, `api/oidc.py::_select_key`, `api/oidc.py::authorization_url`, `api/oidc.py::discover`, `api/oidc.py::exchange_code`, `api/session.py::_verify_token`, `api/session.py::oidc_callback`, `api/session.py::oidc_start`, `console/dispatch_read.py::open_dispatch`, `console/holds.py::read_holds`, `console/ledger.py::_walk`, `console/posture.py::read_send_posture`

**Traced owned code objects with no σ of their own** (63 of 145): `api/app.py::DeflectionSealOut`, `api/app.py::DeflectionSealOut.__annotate__`, `api/app.py::EmailEventIn`, `api/app.py::EmailEventIn.__annotate__`, `api/app.py::EmailEventOut`, `api/app.py::EmailEventOut.__annotate__`, `api/app.py::LivenessOut.__annotate__`, `api/app.py::Refusal`, `api/app.py::Refusal.__annotate__`, `api/app.py::ReportIn.__annotate__`, `api/app.py::ReportOut`, `api/app.py::ReportOut.__annotate__`, `api/app.py::SafetyPostureOut`, `api/app.py::SafetyPostureOut.__annotate__`, `api/app.py::SmsInboundIn`, `api/app.py::SmsInboundIn.__annotate__`, `api/app.py::SmsInboundOut`, `api/app.py::SmsInboundOut.__annotate__`, `api/app.py::__annotate__`, `api/app.py::_safety_line_elevated.<locals>.<lambda>`, `api/app.py::mount_console.<locals>.__annotate__`, `api/oidc.py::<module>`, `api/oidc.py::IssuerMismatch`, `api/oidc.py::Provider`, `api/session.py::<module>`, `api/session.py::WhoAmI`, `api/session.py::WitnessedOperator`, `api/session.py::__annotate__`, `console/__init__.py::<module>`, `console/dispatch_read.py::<module>`, `console/dispatch_read.py::DispatchAssignment`, `console/dispatch_read.py::DispatchPage`, `console/dispatch_read.py::OpenDispatch`, `console/escalation_read.py::<module>`, `console/escalation_read.py::Escalation`, `console/escalation_read.py::OpenEscalations`, `console/holds.py::<genexpr>`, `console/holds.py::<module>`, `console/holds.py::AudienceHold`, `console/holds.py::CardHolds`, `console/holds.py::NoticeHold`, `console/holds.py::TaskHold`, `console/ledger.py::<module>`, `console/ledger.py::CardLedger`, `console/ledger.py::ChainCondition`, `console/ledger.py::LedgerEntry`, `console/notice_read.py::<module>`, `console/notice_read.py::Approval`, `console/notice_read.py::CardNotice`, `console/notice_read.py::CardNotices`, `console/notice_read.py::Confession`, `console/notice_read.py::DeliveryRung`, `console/notice_read.py::NoticeWords`, `console/posture.py::<module>`, `console/posture.py::SendPosture`, `console/quarantine_read.py::<module>`, `console/quarantine_read.py::OpenQuarantine`, `console/quarantine_read.py::QuarantinedRow`, `console/queue.py::<module>`, `console/queue.py::Backlog`, `console/queue.py::QueuePage`, `console/queue.py::QueueRow`, `console/queue.py::read_queue.<locals>.<genexpr>`


**What the σ that reddened nothing say (my reading of the rows above, grouped; each line names its σ):**

- **Security-relevant legs with no witness anywhere in the traced coverage.**
  - `oidc._rs256_ok` — G4a-063: the verifier made to *parse* the recovered block's tail instead of constructing the whole expected block reddens nothing. The module's own docstring rests the safety of hand-written RSA verification on exactly that construction (`api/oidc.py:31-38`, the compare at `:348-354`); no test presents a signature whose recovered block carries the right digest behind wrong padding. G4a-059 (the `kty` check deleted) and G4a-064 (with no `kid` and several RSA keys, the first is used) are likewise unwitnessed.
  - `app._notice_html.<locals>.esc` — G4a-124: the member's notice page stops HTML-escaping `owner_ref`, `approver_ref` and the dates, and nothing reddens (`api/app.py:1136-1138`); no test puts markup in those fields.
  - `console/posture.py::_FENCE` — G4a-177: a missing platform freeze row read as OPEN instead of frozen (the fail-closed `COALESCE(…, true)`, `console/posture.py:77-82`) reddens nothing across all 9 covering modules.
  - `console/queue.py::read_evidence` — G4a-196: the evidence read never drops to the reduced reader role, and nothing reddens; the view's own withholding keeps `test_api`'s evidence test green. The queue's twin is witnessed (`test_console::…test_READ_QUEUE_ITSELF_reduces_the_role`).
  - `console/ledger.py::_walk` — G4a-151, -152, -153: each of the three chain checks (canonical, prev link, row hash) disabled alone reddens nothing, because the one forged fixture (`test_console_ledger::…test_a_BROKEN_chain_reads_as_a_BREAK`) trips all three at once; only G4a-154 (linking on the wrong value) is witnessed.
  - `session._verify_token` — G4a-008 (the two-part shape check deleted) and G4a-009 (the payload-is-an-object check deleted) ran on all 20 covering modules and reddened nothing: no test sends a cookie with no dot, or a validly signed non-object payload (`api/session.py:318-320`, `:333-334`); either would now raise inside the guard that fronts the acting plane instead of refusing flat.
- **The crossing's hostile-provider legs** (`test_session_oidc`'s fake IdP never sends them): an oversize document (G4a-049), a non-object document (-050), a discovery document missing an endpoint (-052), an http authorization endpoint (-054), a token answer with no `id_token` (-056), non-object JWKS entries (-057). And: the callback's missing-code refusal (-035: the flat refusal still arrives later in the callback, so this early one has no witness of its own), the used flow cookie not deleted (-036), `SPINE_OIDC_REDIRECT_URI` ignored (-039, no test sets it), the flow cookie `lax`→`strict` (-031: no test asserts the flow cookie's SameSite attribute, though its docstring calls the difference load-bearing), and the flow reader's type stamp (-011 — a belt: a session token presented as a flow has no `st`/`no`, so the next check refuses it; the class is closed from both ends as `_mint_flow`'s docstring says, and the stamp alone has no witness). `oidc.required()` reading only `"1"` (-046) is value-equivalent on the fixtures, which set `"1"` (`test_session_oidc.py:806`, `:890`); `"true"`, `"yes"` and `"on"` have no witness.
- **Read-shape legs no test reads:** the queue route reading one row (G4a-097; the one test that reads the route's content, `test_console_ledger.py:662-667`, asserts only that its own card appears, and stayed green — so that card was on the one row), a page's contact and channel swapped (-138), evidence in reverse step order (-195), `EvidenceRow.claim` typed as an object only (-197), a malformed card id reaching the database (-145; unreachable through the route, which types the path as a UUID, `api/console_api.py:1314-1315`), the SMS reply's order and its `relay` provenance (-104, -105), and a delivery row with a NULL accept anchor counting its fetch (-121).


## 4. UNDECIDED, the readings only the orchestrator can make, and G4b's REMAINS

**UNDECIDED** (only undiscriminating σ redden it — §2a's key): `test_console_escalations.Escalations.test_a_SIGNED_IN_seat_SEES_the_last_inch`, `test_health_seam.HealthSeam.test_a_BLANK_key_is_unconfigured_not_configured`, `test_health_seam.HealthSeam.test_a_dead_database_is_a_LOUD_500_and_not_a_quiet_false`, `test_health_seam.HealthSeam.test_a_missing_TENANT_env_is_LOUD_and_not_a_database_outage`, `test_health_seam.HealthSeam.test_no_beat_ever_recorded_reads_as_ABSENT_and_not_as_zero`, `test_health_seam.HealthSeam.test_the_honest_picture_CARRIES_the_four_facts_with_a_session`, `test_health_seam.HealthSeam.test_the_mind_does_NOT_read_the_legacy_constants_key_on_a_routed_campus`, `test_health_seam.HealthSeam.test_the_mind_with_a_key_reads_CONFIGURED`, `test_health_seam.HealthSeam.test_the_mind_with_no_key_reads_UNCONFIGURED_and_does_not_raise`, `test_health_seam.HealthSeam.test_the_spend_breaker_reads_BOTH_ways_against_the_ratified_ceiling`, `test_reason_visible.Routes.test_the_health_page_calls_an_INVISIBLE_key_unconfigured`, `test_session_oidc.UnconfiguredPostureTest.test_the_sandbox_password_still_signs_a_seat_in`. Each must sign in first (its helper asserts the login's 200), and the σ that redden it break the sign-in before its claim is reached. Ten of the twelve read `GET /api/console/health` (`console_api.console_health`, G4b's code, which reads `console/posture.py` for the beat — G4a's σ over that read left these ten green, reddening only the two beat-age tests); `test_console_escalations::…test_a_SIGNED_IN_seat_SEES_the_last_inch` stayed green under every σ over its G4a read (`read_escalations`); and `test_session_oidc::…test_the_sandbox_password_still_signs_a_seat_in` asserts what every sign-in exercises (the unconfigured posture keeps the password door), so only a σ that breaks every sign-in reddens it.

**REMAINS** (14 tests: no G4a-owned function in the test body and no G4a σ reddened it; the owning group's σ decide — each entry in §2d names the owners and their function counts). Two kinds: tests that assert the schema's own behaviour or read bytes as text (the `test_console` gap pins and SQL-view checks, `test_human_act_actor`'s AST classifier, the `test_health_seam` source-order checks that no σ reached), which G6's migration σ or a text σ must decide; and tests whose body runs only other groups' functions (`test_reason_visible`'s predicate passes are G3a's `reasons.py`; `test_human_act_actor`'s fold tests are G5's `store/fold.py`).

**Readings only the orchestrator can make:**

1. **The hot-function narrowing (the brief's "narrow the per-σ run set").** The 39 σ over the 22 hot code objects ran phase A on the group's own modules plus `test_session`, not on the other groups' covering modules (for `storable_text`, 25 modules cover it in all). So no disposition here depends on a hot σ's effect in another group's module, but **other groups' tests whose C(T) includes the session guard path have no G4a hot-σ evidence** (G4b's ledger says the same of its own σ, and names 7 UNDECIDED tests reddened only by its connection σ). A hot σ that reddened nothing did run everywhere (phase C). If the orchestrator wants the guard path's σ run across all 25 modules, it is 39 σ × ≈ 450 s ≈ 4.9 h serial.
2. **E\* by rule where the inventory's names are n.r.** I regenerated the unprinted E\* names by the inventory's own rule and adopted them only where every per-module count matched (§0). One reading was needed (the session modules' GET crossing routes are the feature, not a read-only entry) to reproduce `test_session_oidc`'s 29. If the orchestrator reads it the other way, 27 `test_session_oidc` tests leave E\*, none of which changes a disposition here (they are carved module-wide).
3. **The ACCOUNT reading** (5 tests, §2c): carved only if "a human act refused without its named human" is a §5 security refusal. Narrowly read, they fall to the table.
4. **Crash-shaped σ.** G4a-169 (a draft given an approval block) makes the read raise rather than lie; it reddens every notice-read test by the exception, so for the three `test_console_notices` tests it alone reddens (and a fourth it reddens beside G4a-162), "E\* reddened on the same σ" is true of the crash, not of the claim. I read all four as FOLD (their claims move into E), not DELETE. A σ that turns the read into a quiet lie (e.g. a draft that names a fabricated approver without raising) would discriminate better; it is not in my ledger.
5. **`test_oidc_expiry`'s independent signer.** Its fixture (`oidc_expiry_rsa.py`) signs tokens with RSA arithmetic written apart from the product "so a shared mistake cannot make…" (`oidc_expiry_rsa.py:34`). By the table, `…test_finite_future_expiry_is_accepted` is DELETE (its one reddening σ also reddens the crossing E\*); whether an independently-signed witness has a value the doctrine's table does not see is a reading for the orchestrator.
6. **Gap pins** (inventory §7c-1) in this group: `test_console::…test_the_EXISTENCE_SCOPING_debt_has_a_tripwire`, `…test_the_CLEARED_VIEWER_branch_is_OWED_and_this_is_its_tripwire`, `…test_a_MERGE_that_REPOINTS_a_report_LAUNDERS_the_shred_TRIPWIRE`. No product σ models "the debt is paid", so whatever the table says about them (REMAINS, KEEP §5) says nothing about the disclosure each carries; none is in §5's batch.

**G4b's REMAINS and UNDECIDED that name G4a code** (G4b INV-4519 §4 lists 34 REMAINS, 7 UNDECIDED and one DELETE waiting on G4a's ledger; only the ones below run a G4a-owned function in their body — the rest name no G4a code and my ledger says nothing about them). Generated from my ledger over G4b's test ids:

| G4b's status | test | G4a-owned functions in its body (traced here) | G4a σ run on its module | red on | E\* red on those σ | what G4a's ledger says |
|---|---|---|---:|---|---|---|
| REMAINS | `test_console_approve.ApproveRoute.test_a_notice_the_surface_cannot_count_says_NOTHING_never_zero` | _words, read_notices | 12 | G4a-167, G4a-169 | G4a-167: 0; G4a-169: 1 | KEEP on G4a's σ — the only witness of G4a-167 |
| REMAINS | `test_console_quarantine.Quarantine.test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK` | _row, read_quarantine | 7 | — | — | nothing caught by G4a's σ (7 run) |
| REMAINS | `test_console_quarantine.Quarantine.test_the_LEXICON_decides_AGAIN_and_FLOORS_the_lane_UPWARD` | _row, read_quarantine | 7 | G4a-182 | G4a-182: 0 | KEEP on G4a's σ — the only witness of G4a-182 |
| REMAINS | `test_console_quarantine.Quarantine.test_the_act_REFUSES_a_CALLER_OWNED_TRANSACTION` | _row, read_quarantine | 7 | — | — | nothing caught by G4a's σ (7 run) |
| REMAINS | `test_console_quarantine.Quarantine.test_the_read_is_NEWEST_FIRST_and_an_EMPTY_read_is_NOT_a_miss` | _row, read_quarantine | 7 | G4a-179, G4a-183 | G4a-179: 0; G4a-183: 0 | KEEP on G4a's σ — the only witness of G4a-179, G4a-183 |
| UNDECIDED | `test_console_approve.ApproveRoute.test_the_SHOWN_count_is_the_count_the_approval_BINDS` | ct_eq, provider, required, _b64d, _b64e, _conn, _dsn, _resolve_operator, _secret, _set_session_cookie, _sign, _verify_token, _whoami, _witnessed, login, mint_token, require_operator, storable_text, _words, read_notices | 15 | G4a-169 | G4a-169: 1 | every reddening G4a σ also reddens an E\* (FOLD/DELETE on G4a's σ) |
| UNDECIDED | `test_console_approve.ApproveRoute.test_the_shown_count_is_THIS_NOTICE_S_LINEAGE_not_the_card_s` | ct_eq, provider, required, _b64d, _b64e, _conn, _dsn, _resolve_operator, _secret, _set_session_cookie, _sign, _verify_token, _whoami, _witnessed, login, mint_token, require_operator, storable_text, _words, read_notices | 15 | G4a-169 | G4a-169: 1 | every reddening G4a σ also reddens an E\* (FOLD/DELETE on G4a's σ) |
| UNDECIDED | `test_console_holds.Holds.test_a_DISCHARGED_audience_is_never_downgraded_by_a_notice_ending` | ct_eq, provider, required, _b64d, _b64e, _conn, _dsn, _resolve_operator, _secret, _set_session_cookie, _sign, _verify_token, _whoami, _witnessed, login, mint_token, require_operator, storable_text | 3 | — | — | nothing caught by G4a's σ (3 run) |
| UNDECIDED | `test_console_holds.Holds.test_a_RECALL_that_lands_the_LAST_notice_out_of_flight_completes_the_track` | ct_eq, provider, required, _b64d, _b64e, _conn, _dsn, _resolve_operator, _secret, _set_session_cookie, _sign, _verify_token, _whoami, _witnessed, login, mint_token, require_operator, storable_text | 3 | — | — | nothing caught by G4a's σ (3 run) |
| UNDECIDED | `test_console_holds.Holds.test_a_card_with_NO_holds_reports_four_empty_answers` | ct_eq, provider, required, _b64d, _b64e, _conn, _dsn, _resolve_operator, _secret, _set_session_cookie, _sign, _verify_token, _whoami, _witnessed, login, mint_token, require_operator, storable_text, read_holds | 9 | — | — | nothing caught by G4a's σ (9 run) |
| UNDECIDED | `test_console_holds.Holds.test_the_DISCHARGE_that_ends_the_LAST_obligation_completes_the_track` | ct_eq, provider, required, _b64d, _b64e, _conn, _dsn, _resolve_operator, _secret, _set_session_cookie, _sign, _verify_token, _whoami, _witnessed, login, mint_token, require_operator, storable_text | 3 | — | — | nothing caught by G4a's σ (3 run) |
| UNDECIDED | `test_console_quarantine.Quarantine.test_the_CAP_still_BINDS_on_re_entry_and_the_word_is_OVERFLOWED` | ct_eq, provider, required, _b64d, _b64e, _conn, _dsn, _resolve_operator, _secret, _set_session_cookie, _sign, _verify_token, _whoami, _witnessed, login, mint_token, require_operator, storable_text | 3 | — | — | nothing caught by G4a's σ (3 run) |
| DELETE (waits on G4a) | `test_console_holds.Holds.test_a_SERVED_or_DISCHARGED_audience_is_NOT_a_hold` | ct_eq, provider, required, _b64d, _b64e, _conn, _dsn, _resolve_operator, _secret, _set_session_cookie, _sign, _verify_token, _whoami, _witnessed, login, mint_token, require_operator, storable_text, read_holds | 9 | G4a-147 | G4a-147: 6 | every reddening G4a σ also reddens an E\* (FOLD/DELETE on G4a's σ) |


**What this closes of G4b's list.** Of G4b's 5 REMAINS that run a G4a function, **3 are now KEEP on G4a's σ** — `test_console_approve::…test_a_notice_the_surface_cannot_count_says_NOTHING_never_zero` (the only witness of G4a-167: an uncountable notice says zero), `test_console_quarantine::…test_the_LEXICON_decides_AGAIN_and_FLOORS_the_lane_UPWARD` (G4a-182) and `…test_the_read_is_NEWEST_FIRST_and_an_EMPTY_read_is_NOT_a_miss` (G4a-179, -183); the other 2 (`…test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK`, `…test_the_act_REFUSES_a_CALLER_OWNED_TRANSACTION`) are caught by none of the 7 G4a σ over `quarantine_read.py` that ran on their module, and remain with G1, G3a and G5 (and G6). G4b's **UNDECIDED** 7 are not decided by my ledger: the two `…SHOWN_count…` tests are reddened only by G4a-169, which is crash-shaped and also reddens an E\*; the other five are caught by none of the non-hot G4a σ over their G4a code, and **my hot σ were not run on G4b's modules** (§4 reading 1), so the session-path half of their C(T) has no G4a evidence. G4b's **DELETE waiting on G4a** (`test_console_holds::…test_a_SERVED_or_DISCHARGED_audience_is_NOT_a_hold`, its leg (b) "reached by no G4b σ") **stands on G4a's σ**: G4a-147 (served or discharged audiences listed as holds) reddens it and 6 E\* of `test_console_holds` (`…test_ONE_of_TWO_notices_on_a_slot_serves_the_audience_and_clause_3_STILL_HOLDS`, `…test_THE_LOOP_CLOSES`, `…test_resolving_a_notice_ENDS_ITS_AUDIENCE_TOO`, and three more; `ledger.jsonl`, id 147) — the E the batch names.

**G4b's batch read against my ledger** (G4b §5's two DELETE and eight FOLD, and its §4's three DELETE-IF; generated). A G4a σ that reddens one of them and no E\* makes it the only witness of that σ, which the doctrine's table reads as KEEP:

| G4b's disposition | test | G4a σ run on its module | G4a σ that reddened it | E\* red on each | what G4a's ledger does to G4b's disposition |
|---|---|---:|---|---|---|
| DELETE | `test_console_approve.ApproveRoute.test_a_PENDING_APPROVAL_notice_IS_approvable` | 20 | — | — | unchanged: no G4a σ reddened it |
| DELETE | `test_console_holds.Holds.test_a_SERVED_or_DISCHARGED_audience_is_NOT_a_hold` | 14 | G4a-147 | G4a-147: 6 | stands on G4a's σ: every reddening G4a σ also reddens an E\* |
| FOLD | `test_console_freeze.FreezeRoute.test_a_CAMPUS_LIFT_never_claims_OPEN_while_the_PLATFORM_stands` | 13 | G4a-174, G4a-175 | G4a-174: 0; G4a-175: 1 | **turns it into KEEP** — the only witness of G4a-174 |
| FOLD | `test_console_freeze.FreezeRoute.test_the_ANSWER_IS_THE_POSTURE_READ_the_strip_already_makes` | 13 | G4a-173, G4a-175 | G4a-173: 5; G4a-175: 1 | stands on G4a's σ: every reddening G4a σ also reddens an E\* |
| FOLD | `test_console_freeze.FreezeRoute.test_the_LIFT_is_a_NEW_EPISODE_never_an_erasure` | 13 | — | — | unchanged: no G4a σ reddened it |
| FOLD | `test_console_holds.Holds.test_the_read_reports_ALL_FOUR_holds` | 14 | G4a-149 | G4a-149: 3 | stands on G4a's σ: every reddening G4a σ also reddens an E\* |
| FOLD | `test_console_quarantine.Quarantine.test_a_DESTROYED_report_is_SEEN_and_a_NAMED_HUMAN_LANDS_it` | 13 | G4a-180, G4a-182, G4a-184 | G4a-180: 0; G4a-182: 0; G4a-184: 0 | **turns it into KEEP** — the only witness of G4a-180, G4a-182, G4a-184 |
| FOLD | `test_console_quarantine.Quarantine.test_an_OVERFLOWED_re_entry_SEALS_NOTHING_and_the_LIMIT_IS_DECLARED` | 13 | — | — | unchanged: no G4a σ reddened it |
| FOLD | `test_stale_clock.StaleClock.test_the_beat_carries_the_clock` | 5 | — | — | unchanged: no G4a σ reddened it |
| FOLD | `test_stale_clock.StaleClock.test_the_routed_clock_is_IDEMPOTENT_across_beats` | 5 | — | — | unchanged: no G4a σ reddened it |
| DELETE-IF | `test_paging.PageLane.test_j_the_beat_carries_the_page_organ` | 0 | — | — | unchanged: no G4a σ ran on its module |
| DELETE-IF | `test_triage_exits.TriageExits.test_the_organ_says_UNCONFIGURED_rather_than_a_QUIET_ZERO` | 8 | — | — | unchanged: no G4a σ reddened it |
| DELETE-IF | `test_verification.Attestation.test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge` | 8 | — | — | unchanged: no G4a σ reddened it |


**Two of G4b's FOLDs become KEEP on my ledger**: `test_console_freeze::…test_a_CAMPUS_LIFT_never_claims_OPEN_while_the_PLATFORM_stands` is the only witness of G4a-174 (a platform freeze read as the campus's own), and `test_console_quarantine::…test_a_DESTROYED_report_is_SEEN_and_a_NAMED_HUMAN_LANDS_it` is the only witness of G4a-180, -182 and -184 (reconciled rows staying on the surface, the claimed lane never read, the claimed channel reading the tier). Both σ ran on every module whose tests run the function (non-hot phase A), E\* modules included. G4b's report was measured at `30c6f776` and mine at `fc6859d8`; `console/posture.py` and `console/quarantine_read.py` did not change between them (`git log 30c6f776..fc6859d8 -- packages/spine/console` prints nothing), but a batch re-derives both at its own base.


## 5. What a batch would remove

Only tests whose disposition is FOLD, DELETE (E named), DELETE ("nothing caught", ruling 110) or DELETE-IF. **Every row is conditional** where its last column names another group: C(T) runs that group's code (or, for G6, the class builds PostgreSQL and the test reads what the schema returns), and that group's σ can only turn the verdict into KEEP — the batch waits on those ledgers and is re-derived at its own base. FOLD vs DELETE (doctrine §8.2) is my reading of T's and E's assertions, made for each row from the failure messages both printed on the same σ (quoted in the row); no tool derives it. No row empties a module, so no sealed edit is needed (inventory §6b rule 7).

**Counts, from the table below:** DELETE 4, DELETE-IF 8, FOLD 15 — 27 of 270 tests.

| test | disposition | E named (reddened on the same σ) | what moves (FOLD) / why nothing moves (DELETE) | conditional on |
|---|---|---|---|---|
| `test_api.ApiSliceTest.test_channel_and_tier_are_server_derived` | DELETE | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` | E fails on both reddening σ with the same pair T asserts — its own message on G4a-081 reads `('authenticated_member', 'member_web') != ('unverified', 'member_web')` and on G4a-102 `('unverified', 'member_sms') != ('unverified', 'member_web')` (the σ logs); T asserts only that pair, read by SQL | G1, G3a, G5, G6 |
| `test_api.ApiSliceTest.test_emergency_text_returns_redirect_flag` | FOLD | `test_api.ApiSliceTest.test_deflection_seal_refused_without_live_deflection` | E asserts the NEGATIVE leg (an ordinary report carries no redirect); T's positive leg — a non-English emergency phrasing (Spanish) returns `emergency_redirect: true` — is asserted by no E on G4a-099; it moves into E as a named witness | G1, G3a, G5, G6 |
| `test_api.ApiSliceTest.test_typed_report_lands_through_the_api` | DELETE | `test_api.ApiSliceTest.test_deflection_seal_refused_without_live_deflection`, `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` | T asserts 200, a `card_id` in the body and `emergency_redirect` false for an ordinary report; the first E asserts the same false on the same kind of report (its failure on G4a-099 is T's own, `True is not false`), and the second reads `card_id` off the same route's answer (`test_full_loop_rehearsal.py:570`) | G1, G3a, G5, G6 |
| `test_console.ConsoleReadPathTest.test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports` | DELETE-IF | nothing caught (on G4a's σ) | 13 G4a σ over its owned C(T) ran on its module and none reddened it | G6 |
| `test_console.ConsoleReadPathTest.test_TERMINAL_cards_are_not_in_the_operators_work_queue` | DELETE-IF | nothing caught (on G4a's σ) | 13 G4a σ over its owned C(T) ran on its module and none reddened it | G6 |
| `test_console.ConsoleReadPathTest.test_a_card_with_NO_REPORTS_is_a_phantom_in_NEITHER` | DELETE-IF | nothing caught (on G4a's σ) | 13 G4a σ over its owned C(T) ran on its module and none reddened it | G1, G5, G6 |
| `test_console.ConsoleReadPathTest.test_an_EMPTY_report_nobody_shredded_is_not_called_shredded` | DELETE-IF | nothing caught (on G4a's σ) | 13 G4a σ over its owned C(T) ran on its module and none reddened it | G6 |
| `test_console.ConsoleReadPathTest.test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update` | DELETE-IF | nothing caught (on G4a's σ) | 13 G4a σ over its owned C(T) ran on its module and none reddened it | G6 |
| `test_console.ConsoleReadPathTest.test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards` | DELETE-IF | nothing caught (on G4a's σ) | 13 G4a σ over its owned C(T) ran on its module and none reddened it | G6 |
| `test_console.ConsoleReadPathTest.test_the_queue_sorts_by_the_LAWS_secondary_key` | DELETE-IF | nothing caught (on G4a's σ) | 13 G4a σ over its owned C(T) ran on its module and none reddened it | G6 |
| `test_console_escalations.Escalations.test_HIGH_NEED_sorts_FIRST_the_loud_ones_the_seat_meets_first` | DELETE | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`, `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` | both E fail on G4a-140 with the claim T makes, in their own words: "the most-at-risk person is not what the seat meets first — high-need does not sort first" | G1, G2, G3a, G3b, G5, G6 |
| `test_console_escalations.Escalations.test_a_HIGH_NEED_person_APPEARS_flagged_and_a_REACHED_one_does_NOT` | FOLD | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`, `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` | both E fail on G4a-213 because the ORDER breaks ("high-need does not sort first"), not on the flag itself; T asserts the `high_need` flag on the row ("the amber the surface earns rides on this boolean") and that a REACHED person is absent — neither is asserted by an E; they move into the E's escalation read | G1, G2, G3a, G3b, G5, G6 |
| `test_console_escalations.Escalations.test_a_RESOLVED_task_DROPS_OUT_of_the_open_queue` | FOLD | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`, `test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person` | the first E asserts the closed task leaves the open read (its failure on G4a-141: "the closed task is s[till listed]"); T also asserts the row's `resolved_reason` carries the typed words and exactly one seal is staged — no E asserts those on these σ; they move into the first E | G1, G2, G3a, G3b, G4b, G5, G6 |
| `test_console_escalations.Escalations.test_a_SUPPRESSED_obligation_APPEARS_with_its_REASON` | FOLD | `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` | E asserts its own task's reason (`'unreached' != 'channel_failed'` on G4a-212); T asserts the `endpoint_suppressed` reason — a STOP-suppressed obligation still appears, named as such — which no E asserts; it moves into E | G1, G2, G3a, G3b, G5, G6 |
| `test_console_escalations.Escalations.test_the_RESOLVE_route_CLOSES_the_task_and_the_SEAL_NAMES_THE_HUMAN` | FOLD | `test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person` | the only reddening σ (G4a-012, handle and display name swapped) also reddens E, which asserts the operator's handle in the second close's 409; T's claims about the SEALED event (`_actor` the session's human, `resolved_by`, `member_ref`, `opened_reason`) are made by no E; they move into E, which performs the first close through the same route | G1, G2, G3a, G3b, G4b, G5, G6 |
| `test_console_notices.ConsoleNoticesTest.test_a_DRAFT_notice_names_no_approver` | FOLD | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` | the only reddening σ (G4a-169) makes the read raise (a pydantic `ValidationError` on an approval block with no approver), which reddens E by the crash, not by T's claim; T's claim — a draft's read carries `approval: None` — is made by no E and moves into E's draft-stage read | G1, G2, G3a, G3b, G5, G6 |
| `test_console_notices.ConsoleNoticesTest.test_a_SIGNED_notice_reads_the_ARTIFACT_BYTES_not_a_rendering` | FOLD | `test_console_instruction.InstructionRoute.test_a_SIGNED_notices_words_CANNOT_BE_RETYPED` | E asserts `source == 'signed_artifact'` (its failure on G4a-162 is T's own, `'notice_columns' != 'signed_artifact'`); T's byte equality with the sealed artifact's `rendered_body` is asserted by no E; it moves into E | G1, G2, G3a, G3b, G5, G6 |
| `test_console_notices.ConsoleNoticesTest.test_a_gateway_accepted_rung_is_PRESUMED_and_claims_NO_read` | FOLD | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` | E asserts the classing of the rungs its own journey meets (its failures: `'confirmed' != 'presumed'` on G4a-160, `'presumed' != 'did_not_go'` on G4a-161); T drives `_classify` over EVERY state including an unknown one ("presumed, never confirmed"), which no E does; that table moves into E | — |
| `test_console_notices.ConsoleNoticesTest.test_an_UNSIGNED_notice_reads_its_OWN_COLUMNS_and_says_so` | FOLD | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` | as the draft test: only G4a-169 reddens it, by a crash; T's claims (source `notice_columns`, body equal to the one guarded reader's render) move into E | G1, G2, G3a, G3b, G5, G6 |
| `test_console_notices.ConsoleNoticesTest.test_the_OPERATORS_TYPED_LINE_rides_the_read_AND_the_body` | FOLD | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` | only G4a-169 reddens it, by a crash; T's claim that the typed instruction rides both the field and the body is made by no E; it moves into E | G1, G2, G3a, G3b, G5, G6 |
| `test_console_notices.ConsoleNoticesTest.test_the_read_NEVER_RE_RENDERS_a_notice_that_was_SIGNED` | FOLD | `test_console_instruction.InstructionRoute.test_a_SIGNED_notices_words_CANNOT_BE_RETYPED` | E asserts the source word; T's poison — `render_body` is never CALLED for a signed notice, with the control that an unsigned one comes back poisoned — is asserted by no E; it moves into E | G1, G2, G3a, G3b, G5, G6 |
| `test_health_seam.HealthSeam.test_the_members_notice_page_is_not_shadowed` | FOLD | `test_lifecycle.Lifecycle.test_the_PAGE_finally_meets_a_REAL_resolved_notice`, `test_notice_page.NoticePage.test_RE_FETCHES_are_counted_and_never_RE_DATE_the_first` | 15 E\* of `test_notice_page`/`test_lifecycle` fail on G4a-214 because /n/<token> no longer reaches the page (`404 != 200`); T asserts the same route is not answered by the SPA shell WITH the console mounted — the E\* run with no mount (CI has no `web/dist`), so the shadowing itself is T's alone; it moves into the E as a mounted leg (the E fetches its page once with the console mounted) | — |
| `test_human_act_actor.HumanActActor.test_a_WHITESPACE_reporter_ref_lands_as_ANONYMOUS_and_SEALS` | DELETE-IF | nothing caught (on G4a's σ) | 3 G4a σ over its owned C(T) ran on its module and none reddened it | G1, G3a, G5, G6 |
| `test_human_act_actor.HumanActActor.test_the_QUARANTINE_SURFACE_shows_the_REFUSAL_in_the_MACHINES_VOICE` | FOLD | `test_console_quarantine.Quarantine.test_a_FOLD_shaped_row_is_VISIBLE_and_REFUSES_re_admission` | E fails on G4a-181 with T's own claim ("the surface would offer a re-admission that can only fabricate a report"); T also asserts the row's `source` and `claimed_channel` read `None` for a machine-voiced fold refusal, which no E asserts; those move into E | G5, G6 |
| `test_oidc_expiry.ExpiryValidation.test_existing_sixty_second_skew_is_preserved` | FOLD | `test_session_oidc.OidcCrossingTest.test_an_EXPIRED_token_is_refused` | E refuses a token expired an HOUR ago (its failure on G4a-071: `303 != 401`); T holds the boundary — accepted inside sixty seconds, refused past it — which no E asserts; it moves into E (G4a-058 is a padding σ that breaks every signed fixture and is not this test's class) | G3a |
| `test_oidc_expiry.ExpiryValidation.test_finite_future_expiry_is_accepted` | DELETE | `test_session_oidc.OidcCrossingTest.test_a_seated_subject_crosses_and_gets_THE_SAME_witnessed_session` | T asserts a validly signed token with a finite future expiry is accepted; E crosses with exactly such a token (303) and fails on the same σ; every assertion T makes is E's | G3a |
| `test_reason_visible.Routes.test_the_operators_words_are_sealed_exactly_as_typed` | FOLD | `test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person` | only G4a-012 (identity swap) reddens it, as it reddens E; T's claim — the freeze seal carries the operator's reason byte-for-byte, an invisible character included — is made by no E; it moves into an E that throws the freeze through the route (`test_console_freeze`'s E\* are G4b's; the batch names the host) | G3a, G4b, G5, G6 |



## Could not measure

- **The hot σ in other groups' modules** (§4 reading 1): not run by design; stated, with its price.
- **Class-body σ beyond their routes.** A σ in a request or response model's class body (`ReportIn`, `LoginIn`, `LivenessOut`, `EvidenceRow`) runs at import in every module that imports the app; phase A ran the modules that post to (or read) the model's route and the text guards, and the supplementary pass did not widen them (`sab_b.py`'s `CLASS_BODY` rule). For G4a-128 the widening is provably moot: `git grep -l healthz -- packages/spine/tests` names only `test_health_seam`, which phase A ran.
- **SQL.** G4a's product includes SQL strings inside Python (the console reads' `SELECT`s); those were sabotaged as σ in the reading function. The views and grants they read (`console.queue`, `console.intake_backlog`, `console.card_evidence`, the reader role's grants) are migrations — G6's, untraced — so every DB-reading DELETE here is conditional on G6.
- **Python 3.14, locally.** CI runs 3.12; the `__annotate__` code objects in the trace exist only on 3.14 (none was sabotaged).
- **Fixture-red.** Recorded apart (the ledger's last column); where a σ made a class fixture fail, that class's tests carry no signal from it (inventory §6b rule 8).
- **Interruptions.** The harness's usage limit stopped my session twice (≈ 04:40Z → 06:23Z, after the trace pass had finished; and ≈ 09:5xZ → 10:36Z). The σ driver ran on through the second stop until ≈ 10:31Z, when it was killed mid-σ (G4a-022 applied, its module runs partial). On resume I found `packages/spine/api/session.py` modified by exactly that σ's hunk (`git diff` showed only it), reverted it with `git checkout -- packages/spine/api/session.py` (empty `git status --porcelain` after), moved the partial record aside (`sigma/G4a-022.interrupted`) and re-ran G4a-022 whole. No other σ was affected: the ledger holds one complete line per σ, written only after the σ's revert. **A third stop was mine:** G4a-042 was first written to point the session DSN at `127.0.0.2`; on this machine every connect to it hung (≈ 75 s per test; `sigma/G4a-042.abandoned-127.0.0.2/test_session.log` shows 7 of the first 10 tests erroring slowly), so I killed my driver at 12:15Z (its chained waiter first), reverted `packages/spine/api/session.py` (the only change, `git diff --stat` 1 file 1+/1−), set the partial record aside, and redefined G4a-042 and G4a-083 to a closed port on `127.0.0.1` — the shape `test_health_seam` itself uses for a dead database — before running them. The abandoned variant never reached the ledger.
- **G4a-027 is crash-shaped.** Written to stop checking the password, it raises `psycopg.errors.IndeterminateDatatype` (`could not determine data type of parameter $3`, `sigma/G4a-027/test_session.log`) and so breaks every sign-in; it is counted with the undiscriminating σ, and its class was re-run correctly typed as **G4a-215** (`%s::text IS NOT NULL`).
- **G4a-169 is crash-shaped** (§4 reading 4).

- **The worktree is left in place**, clean at `fc6859d8` (`git -C …/inv-4543 status --porcelain` empty), so the orchestrator or a door can re-apply any σ from `sigma/G4a-<nnn>.diff`; my container `spine-intake-test-pg-4543` is removed (the driver removes it after every module; `docker ps -a` lists no container of that name). The scratch evidence (`…/scratchpad/g4a/`: `sigmas.py`, `ledger.jsonl`, `ledger_b.jsonl`, `sigma/`, `trace/`, `runs/`, `map.json`, `estar.json`, `carve_final.json`, `fold_readings.json`) is volatile — a reboot cleared this scratchpad once already today — and should be copied to the evidence branch if it is to outlive the session.


## Cost

This worker only: **about 0.64 M tokens by the context counter (it read 14,986,289 remaining at my first tool call and ≈ 14.32 M at this writing; it is not monotone across the resumes — it rose from 14,434,952 to 14,491,042 when the last session began — so the figure is an approximation, not a measurement)**; **no agents spawned**; local compute: the trace pass 959.3 s of summed module wall (41 modules), the σ runs **23067 s** of summed σ wall (the `wall` field of every ledger line, both passes), the after-run baseline 375.0 s — one worker, with six other workers' containers beside it. Wall-clock: 06:29:10Z (the first σ's ledger line) → 13:09:42Z (the last), about 6 h 40 min; the σ driver was idle only between its kill at ≈ 10:31Z and my resume at 10:36Z, and for ≈ 1 min at my own stop at 12:15Z. The trace pass ran 04:22:17Z → 04:38:22Z and the after-run baseline 13:10:20Z → 13:16:15Z.
