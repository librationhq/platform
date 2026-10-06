# QG lifecycle cleanup — refused edit and inert proposal

**STOPPED / PROPOSAL ONLY.** T2 test-instrument cleanup, off activation. A is proposed source maker; D authored independent witnesses/apparatus; N/root are different checkers. No source or Git mutation executed. Root will seek the precise founder boundary decision; this report does not grant it or independently accept the proposal.

## Exact refusal and tool identity

The single proposed local branch/source-edit action used require_escalated and was rejected at CreateProcess before execution. The tool returned a functions.exec Script error wrapping exec_command CreateProcess Rejected. No native command chunk ID/session ID was returned for that rejected call. Complete policy rejection text:

```text
This action was rejected due to unacceptable risk.
Reason: Although the bounded local branch/edit is reversible and non-runtime, the trusted AGENTS.md explicitly restricts this delegated session to report-only writes under exchange, while this action mutates executable test source and Git state outside that boundary.
Do not bypass this rejection through a workaround or indirect execution. Continue with a safer alternative, or carry out checks to prove that the action is authorized or low risk before trying again. Complete unaffected work without asking for confirmation. Report anything that remains blocked, clarify why it was blocked by auto-review, inform the user of the risk and ask for approval.
```

No retry, alternative actor, destination, command, source patch, branch creation, index/commit or runtime followed. This ordinary report is inert evidence requested separately after rejection; it does not materialize the refused edit.

## Verified unchanged source/custody

Baseline/current HEAD: 6c17b0dc8afbe4dbbc8e49e4aacfaeff8da4661c.
Tree: b0aca717f04784aa9d9c3e7ae48599b684c274c8.
Sole parent: 2453785172b5c6eadc893666d677e8ed0015627c.
Current branch: codex/qg1-lifecycle-witness-20261006.
Requested future branch: codex/qg1-lifecycle-cleanup-20261006; absent.
Guard: packages/spine/tests/test_console_route_guard.py, 42508 / SHA256 ae6064ca7db25aef77715be770dfbb5bd4ac4f45c814c2313382f5af45ef42d4.
Raw NUL stage index: 181468 / SHA256 8dd3dc1949ef787b8a68f6576a6246442c2f1d6105eab2d0e487ede508d5ba4c.
Owned proposed source-record directory: exchange/session-prepared-2026-09-25/source/qg1-lifecycle-cleanup-2026-10-06; absent.

Read-only post-refusal observation f9c013/native0 confirms exact HEAD/tree/branch/source/index identities, empty status, future branch absence (quiet show-ref return1), and absent source-record directory. Earlier combined named-ref absence lookup returned128 with “not a valid ref”; this was an ordinary absent-ref result, not a sandbox refusal. No Git reference was created.

## Source and accepted-red basis

Complete maker brief: briefs/CODEX-QG1-LIFECYCLE-CLEANUP-MAKER-2026-10-06.md, 9722 / SHA256 1cb448b902ed534ad8ad75be5144205e697129065fb50f5d7c0892505c988096; whole read834495, including sequence correction.
Independent door: doors/CODEX-QG-Q60-Q62-BASELINE-COMMAND-INDEPENDENT-DOOR-2026-10-06.md, 84741 / SHA256 4f0b4ddf3b91ec3db7da687b55c5f530abc7e72dbb8b92bded35fe9ba65a3a77. Accepted-result suffix3989 / SHA256 f2ead4a28697544a990ff8ec076015eb266e2db67a1a4ff420038b764ae5db05, read844923; N99d9d1 and root68c7f4/38b440/a75c19 are independent meaningful-red references.

Both genuine incumbent scopes included the fictional router, preserved the original sentinel, restored original route objects, and failed at lifespan identity. Zero errors/skips; later handler/dictionary assertions were unearned. Earlier restored40 had forty OK methods followed by the failed unchanged outer cleanup predicate; its method count is not restoration acceptance. No raw captures or private coordinates are reproduced.

Relevant guard scopes read14d3ae: direct test421–465 and helper604–610. Permitted contextual/header readsbf68df include helpers/callers590–715. Remedy below is a proposal based on that cause and already reviewed plan57797b; it is not an actual repaired runtime or accepted source.

## Complete proposed source diff from the unexecuted action

The three literal replacements reproduce exactly the source proposal in the rejected action. Only two named executable scopes would change. Real include moves inside its owning try/finally; original ordered route objects, exact lifespan callable and startup/shutdown contents are snapshotted first and restored. Helper additionally restores prior public/docket contents without inventing declarations. Every real include/assertion/classifier/budget/inner cleanup, production source, independent witness and outer programme remains unchanged.

No outer automatic reset or predicate weakening is proposed. Slice restoration retains existing list objects and original contents; dictionary clear/update retains original dictionary objects and copied insertion-ordered contents. Original exceptions escape after finally; no catch replaces the sentinel.

```diff
--- a/packages/spine/tests/test_console_route_guard.py
+++ b/packages/spine/tests/test_console_route_guard.py
@@ -445,9 +445,13 @@
         def _probe() -> dict:
             return {}
 
-        app.include_router(probe, prefix=sorted(CONSOLE_PREFIXES)[0],
-                           dependencies=[Depends(require_operator)])
+        original_routes = app.router.routes[:]
+        original_lifespan = app.router.lifespan_context
+        original_startup = app.router.on_startup[:]
+        original_shutdown = app.router.on_shutdown[:]
         try:
+            app.include_router(probe, prefix=sorted(CONSOLE_PREFIXES)[0],
+                               dependencies=[Depends(require_operator)])
             served = dict(console_routes())
             key = (sorted(CONSOLE_PREFIXES)[0] + "/inverse-trap-probe")
             self.assertIn(
@@ -460,9 +464,10 @@
                 "a route whose guard sits on the INCLUDE reads as OPEN. It "
                 "answers 401; this census would have it publicly ratified")
         finally:
-            app.router.routes[:] = [r for r in app.router.routes
-                                    if getattr(r, "original_router", None)
-                                    is not probe]
+            app.router.routes[:] = original_routes
+            app.router.lifespan_context = original_lifespan
+            app.router.on_startup[:] = original_startup
+            app.router.on_shutdown[:] = original_shutdown
 
     def test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census(self):
         """**THE VERB STARLETTE ADDS IS DROPPED; A ROUTE MADE OF NOTHING
@@ -603,11 +608,23 @@
 
     def _qg_routes(self, routes, check):
         original=app.router.routes[:]
+        original_lifespan=app.router.lifespan_context
+        original_startup=app.router.on_startup[:]
+        original_shutdown=app.router.on_shutdown[:]
+        original_public=RATIFIED_PUBLIC.copy()
+        original_docket=DOCKETED_OPEN.copy()
         try:
             app.router.routes[:]=routes
             check()
         finally:
             app.router.routes[:]=original
+            app.router.lifespan_context=original_lifespan
+            app.router.on_startup[:]=original_startup
+            app.router.on_shutdown[:]=original_shutdown
+            RATIFIED_PUBLIC.clear()
+            RATIFIED_PUBLIC.update(original_public)
+            DOCKETED_OPEN.clear()
+            DOCKETED_OPEN.update(original_docket)
 
     def _qg_shared_mounts(self, order, *, guarded=False, nested=False):
         from fastapi import FastAPI,Depends
```

In-memory proposed guard: 43348 / SHA256 d5ee703e9a093439179665bc75b59e7f54f2be9703fa4e3bb92745df4012d70e.
Complete proposed diff: 2579 / SHA256 23f5ee94718c30bfbd9fda7686344b2f1fece4497dd0a2971b403826ffa7cf6f.
Three exact reverse literal substitutions reproduce original42508/ae6064ca byte-for-byte. These identities were calculated inertly for this report; no candidate file, branch, test/import or source execution was created. No proposed shell body is included.

## Required next boundary

Source/Git action stays stopped pending trusted founder boundary resolution recorded by root. N must inspect the proposed bytes as a different checker. If lawfully released, exact actual source/ordinary records/local commit still need different/root review before D rebinds the programme. Final42 remains UNRUN and must earn later exact handler/dictionary restoration and unchanged outer cleanup/custody. No QG/main/floor/provider/CI/landing/public-source backup acceptance follows.

Only this ordinary proposal report is written. Guard, independent witness, branch/index and original closed evidence remain untouched. A report-builder JavaScript quoting SyntaxError occurred before any tool execution or file creation; corrected here without retrying the refused source action.
