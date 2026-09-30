*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 8 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own `Write` of this file, and the maker did not route around that. The scratch files beside this file are the maker's own.*

The report file was refused. The harness refused my Write to `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4667/REPORT.md` with "Subagents should return findings as text, not write report files." As the brief says, I did not route around it. The whole report follows.

# MAKER 4667 — REPORT: the governed console routes read the request as `req` (PR-120)

The OnlyReader scan now passes. The change is six tokens on six lines of `packages/spine/api/console_api.py`, committed locally as `00bbd5a1`. Nothing was pushed and no pull request was opened.

I am maker 4667, Claude Opus 5.5. The agent definition pins extra-high effort; the founder asked for high, and it ran as defined. Tier T0, no cliff, fictional data only.

## Basis
- **Pinned tip, checked first.** `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` printed `f5c4a84db8a5d7e285c543225e583c67eb68f730`, which matches.
- **Worktree (WT).** `~/Work/.libration-platform-worktrees/gh-reader-scan-4667`, made with the brief's exact `worktree add`. It printed `HEAD is now at f5c4a84d test: the access-matrix total and the closed literal table meet 0127's eight tables and three literals`.
- **Branch.** `claude/gh-reader-scan-4667`. `git branch -vv` shows no upstream.
- **Commit.** `00bbd5a135306f0ddab72d630b8bcd4636304f4b`
- **Tree.** `99940e25195cc54d48b03fd05ebda88eeed849f1`
- **Parent.** `f5c4a84db8a5d7e285c543225e583c67eb68f730`
- **W2 was not edited.** After my work its HEAD was still `f5c4a84d…`, and `git status --short | wc -l` printed `0`.

## Files changed
| file | numstat | lines | sha256[:16] before | sha256[:16] after |
|---|---|---|---|---|
| `packages/spine/api/console_api.py` | `6	6` | 3572 before, 3572 after | `86feb140915938ba` | `cec1a7800c183d2a` |

- The numstat comes from `git show --numstat --format= HEAD`.
- Both hashes are taken from the committed bytes (`git show HEAD~1:<path>` and `git show HEAD:<path>`, then `shasum -a 256 | cut -c1-16`). The after-hash also matches the working file I measured before committing.

## Red (untouched WT)
`env -C "<WT>" SPINE_TEST_WORKER=4667 python3 -B -m unittest -v packages.spine.tests.test_notice_templates.OnlyReader` exited 1:
```
The load-bearing half of the narrowed claim: if no other ... FAIL
AssertionError: Lists differ: ['console_api.py', 'templates.py'] != ['templates.py']
- ['console_api.py', 'templates.py']
+ ['templates.py']
Ran 2 tests in 0.023s
FAILED (failures=1)
```
Before the edit, `grep -n 't\.body\|SELECT body' packages/spine/api/console_api.py` exited 0 and printed:
```
3503:        body = governed_handoff.parse_body(await request.body())
3528:        body = governed_handoff.parse_body(await request.body())
3566:        body = governed_handoff.parse_body(await request.body())
```

## The hunks (`git -C "<WT>" diff`, verbatim; trailing context lines left out)
```
@@ -3497,10 +3497,10 @@ def _handoff_conn():
 @router.post("/emergency-handoff/artifacts")
-async def console_handoff_ratify(request: Request, response: Response,
+async def console_handoff_ratify(req: Request, response: Response,
                                  operator: WitnessedOperator = Depends(require_operator)):
     try:
-        body = governed_handoff.parse_body(await request.body())
+        body = governed_handoff.parse_body(await req.body())
@@ -3522,10 +3522,10 @@ def console_handoff_artifact(artifact_id: uuid.UUID,
 @router.post("/emergency-handoff/artifacts/{artifact_id}/revoke")
-async def console_handoff_revoke(artifact_id: uuid.UUID, request: Request,
+async def console_handoff_revoke(artifact_id: uuid.UUID, req: Request,
                                  operator: WitnessedOperator = Depends(require_operator)):
     try:
-        body = governed_handoff.parse_body(await request.body())
+        body = governed_handoff.parse_body(await req.body())
@@ -3560,10 +3560,10 @@ def console_card_handoff(card_id: uuid.UUID,
 @router.post("/emergency-handoffs/{episode_id}/claim")
-async def console_handoff_claim(episode_id: uuid.UUID, request: Request,
+async def console_handoff_claim(episode_id: uuid.UUID, req: Request,
                                 operator: WitnessedOperator = Depends(require_operator)):
     try:
-        body = governed_handoff.parse_body(await request.body())
+        body = governed_handoff.parse_body(await req.body())
```
- **Every `request` reference in the three functions.** Each function had exactly two: the parameter and one `await request.body()`. That is six tokens on six lines. I found them with a grep for `request\b|request\.` over lines 3470–3640.
- **Nothing else moved.** The continuation lines needed no re-alignment, because they align to the opening parenthesis and that did not move.
- **No other callers.** `git grep` for the three function names, with the walled paths excluded, finds only their definitions and `ARCHITECTURE_MAP.md`, which lists names and paths only. Nothing calls them with `request=`.

## Runs (each exit code captured with its own `echo "exit=$?"`, never through a pipe)
| # | command (run from the WT root) | summary line | exit |
|---|---|---|---|
| 0 | `docker info --format '{{.ServerVersion}}'` | `29.8.1` | 0 |
| 1 | red: `env -C "<WT>" SPINE_TEST_WORKER=4667 python3 -B -m unittest -v packages.spine.tests.test_notice_templates.OnlyReader` | `Ran 2 tests in 0.023s` / `FAILED (failures=1)` | 1 |
| 2 | green: the same selector, after the edit | `Ran 2 tests in 0.017s` / `OK` (both lines `... ok`) | 0 |
| 3 | `env -C "<WT>" SPINE_TEST_WORKER=4667 python3 -B -m unittest -v packages.spine.tests.test_governed_handoff.GovernedHandoffCutBProducer` | `Ran 21 tests in 22.769s` / `OK` | 0 |
| 4 | `env -C "<WT>" SPINE_TEST_WORKER=4667 python3 -B -m unittest packages.spine.tests.test_console` | `Ran 54 tests in 17.057s` / `OK` | 0 |
| 5 | `env -C "<WT>" SPINE_TEST_WORKER=4667 python3 -B -m unittest packages.spine.tests.test_api` | `Ran 23 tests in 36.867s` / `OK` | 0 |
| 6 | `env -C "<WT>" python3 -B -m py_compile packages/spine/api/console_api.py` | (no output) | 0 |
| 7 | `env -C "<WT>" python3 -B -m unittest packages.spine.tests.test_suite_integrity` | `Ran 6 tests in 31.535s` / `OK` | 0 |
| 8 | `env -C "<WT>" python3 -B tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | 0 |
| 9 | `grep -n 't\.body\|SELECT body' packages/spine/api/console_api.py` (after the edit) | (no output) | 1 |

- **Run 3's ok lines.** `grep -c ' \.\.\. ok$'` over the captured output gives `21`, equal to the `Ran 21` count. A grep for `... (FAIL|ERROR|skipped)` found nothing (exit 1).
- **The 21 tests that ran in run 3:**
  - acquisition_failure_is_typed_separately_from_body_sql_failure
  - app_actor_absent_disabled_wrong_tenant_and_machine_are_named
  - body_uuid_spelling_is_canonical_before_replay
  - connection_modes_refuse_without_changing_caller_transaction
  - disabled_session_and_unavailable_owner_do_not_ratify
  - extra_actor_tenant_and_nested_duplicate_keys_refuse
  - missing_actor_quarantines_explicit_machine_folds_and_read_refuses
  - stale_head_conflict_leaves_original_head_and_proof
  - strict_contact_template_and_reason_boundaries
  - unknown_ids_and_invalid_list_selection_are_typed
  - z_actual_app_role_can_commit_route_artifact_and_read_its_pending_proof
  - z_all_new_routes_require_actual_session
  - z_app_role_refuses_missing_actor_and_preserves_immutable_artifact
  - z_independent_canonical_snapshot_and_unicode_request
  - z_loader_refuses_an_explicit_machine_counterexample_after_folding
  - z_nested_transaction_refusal_does_not_commit_callers_work
  - z_replay_is_original_committed_response_even_after_revocation
  - z_replay_revoked_at_is_first_response_text_on_a_trailing_zero_instant
  - z_saved_artifact_waits_for_actual_fold_and_independent_chain_binding
  - z_settings_are_exact_immutable_global_data_and_tenant_relations_force_rls
  - z_strict_body_refusals_are_not_artifacts

  (Each name is prefixed `test_`.)
- **Run 8.** The architecture map lists routes by decorator path and function name. Neither changed.
- **One extra read-only inspection, not a test and not on the brief's list.** I added it because of the claim-route gap under "Could not verify". It ran `python3 -B -c`, importing `packages.spine.api.console_api` and reading each route's `route.dependant`. It exited 0:
```
console_handoff_ratify ['POST'] /api/console/emergency-handoff/artifacts request_param_name='req' query=[] body=[]
console_handoff_revoke ['POST'] /api/console/emergency-handoff/artifacts/{artifact_id}/revoke request_param_name='req' query=[] body=[]
console_handoff_claim ['POST'] /api/console/emergency-handoffs/{episode_id}/claim request_param_name='req' query=[] body=[]
```

## Closure (container and volumes)
- **Container and port.** Container `spine-intake-test-pg-4667`, port 5501+4667 = 10168.
- **Pre-state:**
  - `docker ps -a --filter name=spine-intake-test-pg-4667` printed nothing (exit 0).
  - `lsof` found nothing listening on 10168 (exit 1).
  - There were 8 volume ids; I resolved each one's owner with `docker ps -a --filter volume=<id>`.
  - None was owned by 4667.
  - Four had no owner before any run of mine: `7e6cf19d…`, `9cd26430…`, `b68ff35d…`, `d79c49f5…`.
- **Closure:**
  - The same filter printed nothing (exit 0), and 10168 was not listening (exit 1).
  - There are 7 volume ids, and none is owned by 4667.
  - One id is new since the pre-state: `4e479dbe430fc8b0c984b775367370c754711214385cc579a0ea238fdd448965`. Its owner is `spine-intake-test-pg-4663`, another worker.
  - Two ids are gone: `82c2c118…` (was owned by 4663) and `8fd95f74…` (was owned by 4664).
  - The four unowned ids are the same pre-existing four.
- **Where the listings are.** `scratchpad/4667/volume-owners-before.txt` and `volume-owners-after.txt`.
- **Bytecode cleanup.** `py_compile` wrote an ignored `packages/spine/api/__pycache__/console_api.cpython-314.pyc` in WT. I removed the file and its directory, and `git status --short --ignored` is now empty.

## The commit message
- **Subject, as briefed:** `fix: the governed console routes read the request as req, so the template-store reader scan keeps its one reader`.
- **The body covers:**
  - the finding;
  - the three functions;
  - the scan's predicate, quoted: `"t.body" in p.read_text() or "SELECT body" in p.read_text()`;
  - that no behaviour changed, with the dependant evidence;
  - that the checker was not touched, and why: it belongs to its owner and changes through `exchange/CHECKER_CHANGES.md`'s ceremony;
  - maker 4667, Claude Opus 5.5;
  - a `Work manifest:` line with the numstat.
- **Trailers.** `git log -1 --format=%B | git interpret-trailers --parse` exited 0 and parsed four:
```
Landing-Basis: founder 2026-09-29 · PR120 reader-scan respelling under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```

## What the brief asked that I did not do exactly, and why
- **The trailer paragraph has one extra line.** The brief named three trailers, ending in Fable 5.1. This session's harness requires every commit message to end with `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`, and THE_HANDOFF §4.9 says the co-author line is "the hand's model". So I kept the brief's three lines verbatim and put the Opus line last, in the same unbroken paragraph.
- **Why the extra line is safe for the checker.** `evals/check_landing.py` makes only `Landing-Basis` singular (`SINGULAR_TRAILERS = frozenset({BASIS_TRAILER})`).
- **What I did not run.** I did not run `check_landing.py` itself, because it is not on the brief's list. If you want exactly three lines, the commit is local and can be re-cut.
- **No push, no pull request.** The brief forbade both.
- **No test touched.** That includes `packages/spine/tests/test_notice_templates.py`.
- **The scan is still crude.** It matches `t.body` inside any identifier that ends in `t`. This respelling makes the tree pass it as it stands. It does not make the scan precise, and the next such spelling in production will trip it again. Sharpening it is the checker owner's work, through `exchange/CHECKER_CHANGES.md`.

## Could not verify
- **Claim's body read was not executed with a session.** Among the runs the brief allows, `console_handoff_claim`'s renamed `await req.body()` never ran under a live session.
  - Inside `GovernedHandoffCutBProducer`, claim is reached only by `test_z_all_new_routes_require_actual_session`, which asserts 401. `require_operator` refuses before the endpoint body runs, so the body read never executes there.
  - Ratify and revoke are posted with a session inside that class.
  - I did not establish whether `test_console` or `test_api` drive `/claim`.
- **Where the session-backed claim witnesses are.** By grep for `/claim`, they sit in `test_governed_handoff.py` at lines 1223–1234 (`GovernedHandoffCutBStore`) and 2879 (`GovernedHandoffCutBFinalCases`). Both are outside the brief's selectors, so I did not run them.
- **What does establish the binding for claim** is the read-only dependant inspection: FastAPI reports `request_param_name='req'` for claim, as it does for the two routes that were driven.
- **To close the gap by execution,** a door or you can run `packages.spine.tests.test_governed_handoff.GovernedHandoffCutBStore`.

## Revert
The commit is local and unpushed. Either:
- `git -C "~/Work/.libration-platform-worktrees/gh-reader-scan-4667" revert --no-edit 00bbd5a135306f0ddab72d630b8bcd4636304f4b`, or
- discard it: `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" worktree remove "~/Work/.libration-platform-worktrees/gh-reader-scan-4667"`, then `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" branch -D claude/gh-reader-scan-4667`. Whether to delete the branch is your call, not mine.

## Branch sha pushed
None; the brief said no push. The local branch `claude/gh-reader-scan-4667` is at `00bbd5a135306f0ddab72d630b8bcd4636304f4b`.

Files in scratch:
- `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4667/`
  - `COMMIT_MSG.txt`
  - `run-cutb.txt`
  - `run-console.txt`
  - `run-api.txt`
  - `run-integrity.txt`
  - `volumes-before.txt`
  - `volumes-after.txt`
  - `volume-owners-before.txt`
  - `volume-owners-after.txt`
