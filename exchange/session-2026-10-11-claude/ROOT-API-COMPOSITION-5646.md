Saved verbatim 2026-10-20T19:45:51.934471+00:00; root maker5646; UNREVIEWED / UNRUN / NOT_READY; original SHA256 2f73853b0bb563f06d2745c167aac124995462a0086b4ec2bc220f36ad0fb9c2.

# 5646 — API ownership and receipt composition

**Prepared one API source file combining current P1 ownership/authentication with the existing queued-receipt continuation. UNREVIEWED / UNRUN / NOT_READY.** Root is its maker and cannot provide its independent signature.

T2 off-cliff STATIC. Candidate `packages/spine/api/app.py` is 115,829 bytes, SHA256 `bb2dbde7e246aff489123017cebd4df21526a67a91789bc65d85563da89c72a2`. SOURCE.patch is the complete 24,481-byte delta from exact 5640. Both original bases are preserved under this unit.

The merge retains current `api_lifespan`, the FastAPI lifespan argument, `Depends(session.require_operator)`, and the witnessed tenant in the exact-card console read. That console function is byte-identical to current P1. The existing command router remains present. No earlier environment-only console read or unowned application startup was restored.

Six existing 5540 receipt/guidance definitions and five existing changes to report, appeal, contest and deflection functions are carried exactly. The necessary `RedirectResponse` and queue-helper imports are added. The response model's executable AST is unchanged; its existing 5540 comment now truthfully describes queued capabilities. Receipt authentication remains separate from operator authentication. A browser acknowledgement remains a display claim, not proof that a human received help.

All 42 current P1 top-level definitions remain. Thirty-six retain their complete text, one retains identical AST with the disclosed comment change, and five take the exact existing receipt-source body. The six additions also equal that receipt source byte-for-byte. Removing those additions and imports and restoring the five P1 bodies reproduces the **entire original P1 AST**, including all other top-level behavior. This is a mechanical preservation check, not semantic acceptance.

The top-level `app` decorator inventory changes from 16 to 18 routes, adding the existing receipt-guidance GET and receipt-render acknowledgement POST. Its route order equals 5540's, with no duplicate method/path pair. This count excludes included routers and is not the runtime application census.

The complete patch was read in bounded spans. The current queue helper was read whole, and actual capability token/read, guidance status and queued-page consumers were inspected. Nineteen dependency and witness identities are pinned in DEPENDENCY-IDENTITIES.json: corrected queue observations, report/appeal intake and transfer, handoff, receipt capability, current command ownership, corrected journey/receipt tests, frontend transport, required migrations and preserved settings. Identity is not a fresh whole-body review of all nineteen.

No new test was authored for this mechanical join. Existing exact route/privacy, witnessed-operator, queued transfer, populated-upgrade, receipt-guidance, shared-deadline and owned-lifespan witnesses must run against the final composition. The current P1 test findings still require their separate corrections. No RED/GREEN, import, database, browser or integration success is claimed.

Independent ordinary and bypass review must examine this file within the complete P3 composition, including capability privacy, transaction/lock ordering, startup ownership and the exact journey/source contracts. The 5645 path plan remains prospective; this one-file candidate does not assemble its other paths. Settings publication, checker/source-binding records, runtime qualification and landing retain their existing prerequisites.

Preparation used file/hash/JSON, nonexecuting AST and inert diffs only. An initial pre-write comparison incorrectly required unchanged source text for the intentionally changed response-model comment; it failed before writing source artifacts. The correction explicitly verifies the old executable AST and exact existing receipt comment. Original sources were never changed.

No target import, compile, test, helper, scanner, SQL/DB, native/process fixture, browser/build, provider/network, host/account/spending or public action occurred. Only 5646 was written. Pre-use withdrawal is simply to leave this isolated candidate unadopted. Any later applied correction must follow the ordinary reviewed ceremony. Root hands back the exact source for subsequent independent integration review; the complete platform goal continues.
