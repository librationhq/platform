*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refused the door's own report file, and the door did not route around that. The scratch files beside this file are the door's own.*

*The harness forbids sub-agents from writing report `.md` files, so I did not write `…/scratchpad/4671/REPORT.md`. As the brief says, the whole report is returned here as text, and I did not route around the refusal. The only files I wrote are the captures under `…/scratchpad/4671/`.*

# DOOR 4671: review of maker 4667's unit (the governed console routes read the request as `req`, PR-120)

I am door 4671, Claude Opus 5.5. My agent definition pins extra-high effort; the founder asked for high, and I ran as defined. I built none of this work. I wrote nothing in either worktree.

## Basis
- **Worktree (WT):** `~/Work/.libration-platform-worktrees/gh-reader-scan-4667`.
- **`git -C <WT> rev-parse HEAD`** printed `00bbd5a135306f0ddab72d630b8bcd4636304f4b`. `status --porcelain` printed nothing (exit 0).
- **Parent:** `git log --format='%H %P' -1` printed `00bbd5a1… f5c4a84db8a5d7e285c543225e583c67eb68f730`. `rev-list --count f5c4a84d..HEAD` printed `1`.
- **Before any command** I read the brief whole, the maker's report and brief, and `exchange/THE_HANDOFF.md` §8 and §8.8 in WT.

## Mandate 1: shape
**The diff touches one file.** `git -C <WT> diff --numstat f5c4a84d HEAD` (exit 0):
```
6	6	packages/spine/api/console_api.py
```

**The hunks.** `git -C <WT> diff -U3 f5c4a84d HEAD` (exit 0), verbatim:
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
Blank and trailing context lines are left out of this paste; nothing else is in the diff. Each changed line is either one of the three signatures or one of the three `await …body()` reads.

**No `request` is left in the three functions.** I read the three function bodies whole at HEAD: `console_api.py:3499–3510` (ratify), `:3524–3534` (revoke) and `:3562–3572` (claim, the end of the file, which is 3572 lines). A `grep -n 'request'` over each body returned nothing, with exit 1 each time (`--ratify … exit=1`, `--revoke … exit=1`, `--claim … exit=1`).

**The predicate's two strings are gone from the file.** `grep -n 't\.body\|SELECT body' packages/spine/api/console_api.py` at HEAD printed nothing, exit 1.

**No other callers.** A walled-excluded `git grep` for the three function names finds only their definitions (`console_api.py:3500`, `:3525`, `:3563`) and `ARCHITECTURE_MAP.md:102/105/106/1339/1341/1343`. The map lists names and paths only. Nothing calls these functions by keyword.

**No decorator depends on the parameter's name.** A grep for `limiter|slowapi|.limit(|inspect.signature|__code__|co_varnames` over `console_api.py` found nothing (exit 1).

**Tests and the sealed set are untouched.**
- `git diff --quiet f5c4a84d HEAD -- packages/spine/tests/` exited 0.
- The same `--quiet` diff over all 15 sealed paths exited 0. Those are `tools/session.py:108–121`'s twelve plus `CLAUDE.md`, `1_Vision.md` and `CAMPAIGN_CONTRACT.md`.

## Mandate 2: red then green, re-run by me
**Green at HEAD in WT.** `env -C <WT> SPINE_TEST_WORKER=4671 python3 -B -m unittest -v packages.spine.tests.test_notice_templates.OnlyReader` exited 0:
```
test_ONE_production_module_names_the_store (...) ... ok
test_ONE_production_module_reads_a_template_BODY (...)
The load-bearing half of the narrowed claim: if no other ... ok
Ran 2 tests in 0.029s
OK
```

**Red in W2, read-only.**
- **W2 before the run:** `rev-parse HEAD` printed `f5c4a84db8a5d7e285c543225e583c67eb68f730`, and its porcelain status was empty.
- **W2 does not contain the unit:** `merge-base --is-ancestor 00bbd5a1 HEAD` exited 1.
- **The run:** the same selector with `env -C "<W2>"` exited 1:
```
AssertionError: Lists differ: ['console_api.py', 'templates.py'] != ['templates.py']
- ['console_api.py', 'templates.py']
+ ['templates.py']
Ran 2 tests in 0.032s
FAILED (failures=1)
```
- **I left nothing in W2.** `find … -path '*__pycache__*' -newer <my first scratch file>` over W2's `packages/spine` found nothing (exit 0). The ignored `__pycache__` directories in W2 predate my runs.

## Mandate 3: behaviour unchanged
All runs are at HEAD in WT with `SPINE_TEST_WORKER=4671`. Each exit status was captured on its own, never through a pipe.

| # | selector / command | summary | `... ok` lines | exit |
|---|---|---|---|---|
| 1 | `test_governed_handoff.GovernedHandoffCutBProducer` | `Ran 21 tests in 20.361s` / `OK` | 21; FAIL/ERROR/skipped grep exit 1 | 0 |
| 2 | `packages.spine.tests.test_console` | `Ran 54 tests in 17.738s` / `OK` | 54; bad-grep exit 1 | 0 |
| 3 | `packages.spine.tests.test_api` | `Ran 23 tests in 40.976s` / `OK` | 23; bad-grep exit 1 | 0 |
| 4 | `python3 -B -m py_compile packages/spine/api/console_api.py` | no output | — | 0 |
| 5 | `packages.spine.tests.test_suite_integrity` | `Ran 6 tests in 34.724s` / `OK` | — | 0 |
| 6 | `python3 -B tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | — | 0 |

- **Run 4** had `PYTHONPYCACHEPREFIX` pointed at my scratch, so it wrote nothing in WT. `status --porcelain --ignored` in WT was empty afterwards.
- **Run 5 needs no database.** `test_suite_integrity` inspects the test sources statically (`:335–351`), so it starts no container.

**How the Producer class reaches the three routes.**
- `handoff_fixture` builds `TestClient(case.api.app, raise_server_exceptions=False)` (`test_governed_handoff.py:142`). That is the full ASGI app, so FastAPI's `Request` injection really runs.
- `handoff_ratify` POSTs `/api/console/emergency-handoff/artifacts` with a session (`:167–172`).

**Which Producer tests bind the body read.**
- **Ratify's raw bytes reach `parse_body` through `req`.** `test_z_strict_body_refusals_are_not_artifacts` (`:256–278`) POSTs raw malformed bytes (a duplicate key, NaN, a lone surrogate, `{`) and expects 422 for each. Its capture line: `test_z_strict_body_refusals_are_not_artifacts (...) ... ok`.
- **Revoke is driven with a session and must read its body.** `test_z_replay_is_original_committed_response_even_after_revocation` (`:329–348`) POSTs `/revoke` and gets 200 (`:339–340`). The repeat returns `already_recorded` (`:341–344`). Its capture line: `... ok`.
- **`handoff_web` does not drive these routes** (see A2). It POSTs `/api/reports` and `/deflection-rendered` (`:205–218`), and the Producer class never calls it; its first call is at `:720`, in `GovernedHandoffCutBWalking`.

## Mandate 3b: the maker's gap on claim, closed by execution
**Store class.** `env -C <WT> SPINE_TEST_WORKER=4671 python3 -B -m unittest -v packages.spine.tests.test_governed_handoff.GovernedHandoffCutBStore` exited 0: `Ran 13 tests in 52.546s` / `OK`. All 13 status lines read `ok`. One of them printed a diagnostic line before its `ok`, which is why `grep -c ' \.\.\. ok$'` counts only 12.

**FinalCases class.** The same with `GovernedHandoffCutBFinalCases` exited 0: `Ran 3 tests in 19.651s` / `OK`. All 3 read `ok`, one again after a diagnostic line.

**The two tests that POST `/claim` with a session, and their `ok` lines:**
```
test_disabled_ownership_claim_replay_and_cursor_use_real_rows (packages.spine.tests.test_governed_handoff.GovernedHandoffCutBStore.test_disabled_ownership_claim_replay_and_cursor_use_real_rows) ... ok
test_claimed_task_owner_does_not_restore_artifact_authority_or_erase_known_history (packages.spine.tests.test_governed_handoff.GovernedHandoffCutBFinalCases.test_claimed_task_owner_does_not_restore_artifact_authority_or_erase_known_history) ... ok
```

**Why these prove claim's body read binds to `req`.**
- **The Store test.** A fictional operator logs in (`:1221`) and POSTs a claim with a `request_id` and `reason` body (`:1222–1223`).
  - It asserts 200 and `owner_operator_id == other` (`:1224`).
  - A replay of the same body returns an identical response (`:1226`).
  - The same `request_id` with a different `reason` returns 409 `request_conflict` (`:1228–1230`).
  - After `handoff_login`, a fresh claim returns 409 `already_owned` (`:1233–1235`).
- **The FinalCases test.** After `handoff_login` it POSTs a claim (`:2877–2879`) and asserts 200 (`:2880`). The new owner is then read from the store (`:2881–2890`).
- **What a broken binding would do.** If `req.body()` did not bind, the endpoint would raise before `parse_body` and the client would see 500 (`raise_server_exceptions=False`). The 200, replay and conflict assertions could not all pass.

## Mandate 4: the checker's residual, named not fixed (advisory; see A1)
The predicate at `test_notice_templates.py:1793–1796` is `"t.body" in p.read_text() or "SELECT body" in p.read_text()`. It applies to every `*.py` under `packages/spine` whose path has no `tests` or `__pycache__` part (`:1766–1770`).

- **What it catches.** A production file that spells a template-body read with a SQL alias ending in `t` (`t.body`, as `notify/templates.py:513` does against `LEFT JOIN spine.notice_templates t` at `:515`, or `nt.body`). It also catches a query literally containing `SELECT body`.
- **What it cannot catch:**
  - any other alias (`tpl.body`, `n.body`) or the qualified `notice_templates.body`;
  - a bare column in a list (`SELECT template_id, body`), `RETURNING body`, `SELECT *` or `SELECT t.*`, or a whole-row read such as `to_jsonb(t)` or `row_to_json(t)`;
  - any other casing or spacing (`select body`, `SELECT  body`, `SELECT\n  body`);
  - SQL split across string literals, a view, or a function.
- **Where it false-positives.** Any receiver identifier ending in `t` followed by `.body`: `request.body`, `result.body`, `event.body`, `artifact.body`, or the text in a comment. Any such spelling anywhere in production turns the test red again for no template reason, which is exactly what happened here.
- **The respelling fixes the symptom, not the scan.** The cure (spell the receiver so it does not end in `t`) is also the spelling a real second reader would use to go unseen.
- **The sibling check is the real bar.** `test_ONE_production_module_names_the_store` (`:1778–1786`) refuses any second module that names `spine.notice_templates`, so a direct second reader is caught there. The body scan adds little beyond it, and its own docstring (`:1755–1761`) already names fragments, views and `psql` as outside it.
- **The sharpening candidate** for `exchange/CHECKER_CHANGES.md`'s ceremony: a word-bounded match (for example `(?<![A-Za-z0-9_])t\.body\b` plus a case- and whitespace-insensitive `SELECT\s+body\b`), or a check keyed on the alias bound to `spine.notice_templates`. That would drop the `request.body` false-positive class without narrowing what is caught today. This is the checker owner's decision; this door does not make it.

## Mandate 5: the commit
**The trailers.** `git -C <WT> interpret-trailers --parse <the message saved from log -1 --format=%B>` exited 0:
```
Landing-Basis: founder 2026-09-29 · PR120 reader-scan respelling under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```
- **Work manifest.** The line under `Work manifest:` reads `6	6	packages/spine/api/console_api.py`. It matches the numstat exactly.
- **The body says no behaviour changed.** It says: "FastAPI injects a `Request` by its annotation, not its name, so no behaviour changed". It also cites the dependant's `request_param_name='req'`.
- **The body quotes the predicate** verbatim: `"t.body" in p.read_text() or "SELECT body" in p.read_text()`. It names `OnlyReader.test_ONE_production_module_reads_a_template_BODY` and the three functions.
- **It says the checker was not touched,** and why: the checker's owner changes it through `exchange/CHECKER_CHANGES.md`.

## Mandate 6: closure
- **Pre-state.** `docker ps -a --filter name=spine-intake-test-pg-4671` printed nothing (exit 0), and nothing was listening on 10172 (`lsof` exit 1). There were 6 volume ids, and none was owned by 4671; the listing is in `scratchpad/4671/volume-owners-before.txt`.
- **After my last run.** The same filter printed nothing (exit 0), and 10172 was not listening (exit 1).
- **Volumes by id.** `volume-owners-after.txt` lists the same 6 ids with the same owners; `diff` of the two listings exited 0. Four have no owner (`7e6cf19d…`, `9cd26430…`, `b68ff35d…`, `d79c49f5…`). `892c55f8…` is owned by `spine-intake-test-pg-1019` and `d8b0b02e…` by `spine-intake-test-pg-732`. None is mine.
- **WT is untouched.** `status --porcelain --ignored` was empty and HEAD was still `00bbd5a1…`.
- **One harmless slip:** a stray `echo ======` in one of my zsh read commands errored as `=====: not found`. It changed nothing.

## BLOCKING
**None.**

## Advisory
- **A1. The OnlyReader body scan is crude in both directions** (mandate 4, above).
  - It false-positives on any receiver ending in `t` followed by `.body`. It misses other aliases, column lists, whole-row reads, casing and whitespace variants, and split literals.
  - This unit dodges the scan by respelling, which is correct for a false positive, but the next `request.body` in production will trip it again.
  - The word-bounded or alias-bound candidate above is for the checker's owner through `exchange/CHECKER_CHANGES.md`'s ceremony. No change is made or asked of this unit.
- **A2. The brief's premise about `handoff_web` is inaccurate.**
  - The brief says the Producer class drives the three routes "through the web fixture".
  - In fact `handoff_web` (`test_governed_handoff.py:205–218`) drives `/api/reports` and `/deflection-rendered`, and the Producer class never calls it; its first call is `:720`, in `GovernedHandoffCutBWalking`.
  - The Producer class reaches the routes through `handoff_fixture`'s `TestClient(case.api.app)` (`:142`) and `handoff_ratify` (`:170`). That is still the full ASGI app, so the evidence holds.
- **A3. The trailer paragraph has four lines, not the brief's three.**
  - The maker added `Co-Authored-By: Claude Opus 5.5` last, in the same unbroken paragraph, and disclosed it.
  - Reading `evals/check_landing.py` (not running it, since the brief does not name it): only `Landing-Basis` is singular (`:190`). The trailer check needs a session key and a `co-authored-by` key (`:702–705`), so the reader does not refuse the extra line.
  - Whether the landing's attribution should name one model or both is the orchestrator's call.
- **A4. W2's tip moved while I was reviewing.**
  - At 18:17:33 IST W2 went from `f5c4a84d` to `f58b6296` (cherry-pick "fix: the console lexicon and §11's register meet 0127's three words…"). My W2 red run was captured at `f5c4a84d` and finished at 18:13:13.
  - `f58b6296` touches only `design/console/DESIGN.md` (2/2) and `web/src/console/lexicon.ts` (46/12). So W2's new tip still lacks this unit, and the unit's one file does not overlap it.
  - Re-pin against the current tip before carrying the unit forward.

## Could not verify
- **"C's PR-120" was not identified.**
  - `gh -R librationhq/platform pr view 120` returns an unrelated pull request, CLOSED on 2026-09-05 ("evidence: the campaign's captures, door reports and briefs enter the repository…").
  - `gh pr list --state all --head codex/governed-handoff-root-r3` (W2's branch) returned `[]`.
  - Nothing in this review depended on it.
- **No red run of the binding.** I wrote nothing in WT, so I did not break `req.body()` to watch the claim, ratify and revoke tests go red. That they would bite is established by reading their assertions (a 200 with the owner, an identical replay, a 409 `request_conflict` on a changed reason, a 422 on malformed raw bytes), not by execution.
- **Checks outside the brief were not run:** `evals/check_landing.py` was not run, and I did not re-derive the maker's before and after sha256 claims.
- **The report file was not written.** The harness forbids sub-agent report `.md` files, so the report is returned as text instead of written to `…/scratchpad/4671/REPORT.md`.

SAFE
