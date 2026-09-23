# Independent successor source and evidence review

**Approve bounded preparation of this exact successor.** The cursor fix resolves MRR2-1 from my preserved original review, and the app composition now registers the actual member-record route. I found no new actionable defect in these two changes. This is independent source/evidence review; the PostgreSQL executions were performed by root, not by this reviewer. It is not gate, landing, native-browser or whole-platform approval.

The exact target is `runtime/assembled-runtime-sources.json`, SHA-256 `eeb3356e4bee47404d2a298c9a2b13e49b78f05322f2f070f99d8fc6503acadc`. The member-record module is `0deb56f9185dea033b9324b4c55176e2e94346b6fa6688b630fe94fa39db8535`; the composed app is `619dfc007bb6b1739434bf4c7ba84f3070d8c756cc3dd5bf745cdec5a92747eb`. Both advertised diffs exactly match independently computed complete source diffs.

The member-record delta adds `OverflowError` to `_cursor`'s bounded exception conversion. Both timestamp fields are parsed within that same try block, so representational UTC overflow becomes `CursorRejected` before any record query or access audit. The existing 409 handler supplies the sanitized response and shared cache headers. Tenant/member/session/kind checks, cursor ordering, receipt lineage, signed-guidance checks, lifecycle projections and audit-before-success ordering are unchanged. This does not turn a malformed cursor into an accepted page or silently downgrade authentication.

The app delta imports `member_record` and includes its router. The route continues to use its own current-member authentication; it adds no operator credential or client authority selector. The assembly regression uses the actual composed app, requests the route without a cookie, and expects 401, `no-store`, `Vary: Cookie` and no items. It runs first, before `MemberRecord.setUp` can conditionally insert a missing router. Test-module import alone does not perform that insertion. The preserved 404 baseline therefore detects the real missing app registration rather than merely demonstrating a fixture-installed endpoint. In the assembled run the registration exists before the original tests begin, so their fallback is not needed.

Root's completed artifacts support the following results:

| Capture | Selected methods | Observed result |
| --- | ---: | --- |
| `baseline01` | 16 | 14 pass; both cursor boundaries raise `OverflowError` at UTC normalization |
| `candidate01` | 16 | 16 pass after the one-line cursor fix |
| `assemblybaseline01` | 17 | 16 pass; first app-assembly method receives 404 instead of 401 |
| `assembled01` | 17 | 17 pass; zero failures, errors or skips |

The original 14 test definitions and selections remain unchanged. The two cursor tests remain identical through all four captures; the assembly regression and suite ordering remain identical between its baseline and successor. The cursor assertions check 409, no-store, absence of items and no new audit row. They do not explicitly assert `Vary`; that header is supported here by the unchanged shared response source and the assembly assertion, not a claim of an additional cursor-header runtime assertion. No assertion, source qualification or SQL binding was weakened to obtain the passing counts.

I read the complete assembled harness and compared its predecessors: only the selected manifest filename and matching drift-report label change. It binds cached Python, the cached PostgreSQL image, a repository import allowlist, fixed SQL order and explicit fictional loopback DSNs. The fixture role is NOSUPERUSER/NOBYPASSRLS but inherits `spine_app`, as disclosed; this is not a read-only-role qualification. Limits, child process ownership, label-checked worker cleanup and pre/post input checks remain present. The assembled result records all 246 input bindings stable, 103 permitted imports, 93 loaded repository modules matching the captured bindings, the 135-entry SQL order applied, child terminated and worker 4324 absent. These runtime-state statements come from root's artifacts; I performed no process/container check or runtime myself.

`EVIDENCE.json` binds 48 directly reviewed source/evidence files and the four captures. Their hashes were checked before and after this review. Seven relevant Python files parsed as AST; no candidate module was imported and **zero runtime tests were executed by this reviewer**. Original review/finding and both failing baseline captures remain unchanged. No peer reports were read and no maker implementation/test files were edited.

The approval retains the original review's limits: ASGI TestClient with actual PostgreSQL is not native HTTP-cookie qualification; historical SQL composition is not current-migration integration; direct synthetic notice fixtures do not qualify real ingestion, sending, approval workflow or general redaction. Post-retirement ownership, full dispositions, appeals, departed-member access, session revocation serialization through commit and eventual audit sealing remain outside this candidate's demonstrated scope. No stopped ground/quarantine work is advanced by this review.
