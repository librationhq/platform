# Independent Dispatch server review — 14 September 2026

**Verdict: no material defect found in the four-file Dispatch delta.** This is a bounded independent code review, T0/off-cliff and report-only. It is neither a door-identity review nor permission to land or activate anything. Browser/client integration, Q13 and the full oracle remain outside this verdict.

Reviewed immutable subjects:

- `dispatch-only.patch`: `8e021360969c705e9a625202da10237741818ce14dccf137a47905d4e5fac7e8`.
- Composed `candidate.patch`: `72a82c9637c112f73472ef0afbbcf3250bd1cc239947db87386bc9a1effb0dfc`.
- The unchanged contact predecessor is `a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493`; it was composition/runtime context, not a re-review subject.

The four reviewed files are the Dispatch portion of `api/console_api.py`, new `console/dispatch_review.py`, adapted `tests/test_console_dispatch.py`, and new `tests/test_dispatch_review.py`. I read the full 1,750-line Dispatch patch and the approved-design/control-copy candidates before reading implementation dependencies. No peer findings or maker test-result reports informed this verdict. I used the review skill's source/checklist method; its broader mutation, remote, telemetry and delegation workflow was inapplicable to this explicitly bounded report-only task.

## Findings and implementation assessment

No actionable P0–P3 finding established. The delta implements the selected Q6 server precondition for the five existing acts without adding an assignment policy, page-contact claim, new durable event, automatic act or additional human authority.

The reviewed target, act, original proposal and server-resolved actor enter a domain-separated keyed commitment. Private assignment context and proposed-seat UUID also enter the commitment without entering the returned public projection. The final request reconstructs this commitment under locks; a changed body cannot simply obtain the former commitment's authority. Session identity, current directory eligibility and key are checked again after the input-lock waits. These are concrete mechanisms, not reliance on client-supplied actor names: candidate `console/dispatch_review.py:84–208`; `api/console_api.py:2756–2821`.

The public projection retains the live Dispatch assignment fields and explicit current state, page context, relevant card axes, acting identity, proposed seat and proposed values. It does not expose historical assignment rows, assignment acknowledgment/escalation clocks, prior dispatcher identities or work-order payloads. The original read's shape is the comparison basis (`packages/spine/console/dispatch_read.py:88–148`). Work-order identity/state/source distinction remains private commitment input; the returned consequence is `resolve_after`.

Card locks precede assignment rows; the relevant work-order and closure-staging rows are held before directory/campus locks and reauthentication. Normal work-order polling takes the card first, while its own close finishes its work-order move and stage together (`workorder/store.py:142–165`, `447–478`, `654–702`). The review covers catch-up's actual newest-work-order and closure-actor inputs and refuses an ambiguous latest timestamp. The own acknowledgment can advance through `acknowledged`, `in_progress` or `work_done`; the existing on-behalf store does not take those card transitions, and the review correctly preserves that distinction (`assign/store.py:417–490`, `592–636`).

The caller retains one outer transaction through verification, original business CAS and staging. No review path records the act. Original tenant scoping, named-assignee-only acknowledgment, inactive/missing-seat refusal, terminal/history refusal, existing reason requirements and minute range remain. Integer wire values are now strict, explicitly rejecting booleans, strings and floats rather than coercing them; the numeric interval remains 1–525600. Exact reason whitespace remains part of the proposal and event. Initial assignment upgrades a lawful `unassigned` placeholder in place; reassignment closes the previous row and returns a new ID. That distinction was measured, not inferred from naming.

The new stale-review refusal says **this attempt** did not record the action; its position before the business write and enclosing rollback support that claim. It does not assert that another attempt failed or that no earlier act exists. I found no D10 authority expansion in this routine refusal copy. Existing field validations and eligibility sentences retain their prior purposes.

The design basis is `exchange/untimed-confirmation-preparation-2026-09-14/design-addendum-candidate.md:6–48` and `control-copy-candidate.md:16–20,43–46`, with the parent's explicit current Q6/D10 authority instruction. Their historical preparation headers alone are not evidence of enactment; this review does not infer further permission from them.

## Independent evidence

`source-check.json` and `post-check.json` verify all ten listed source/candidate hash pairs and both patch hashes before and after the probe. `patch-reconstruction.json` records exact in-memory hunk application, including context/count checks, byte equality with every final candidate and Python AST parsing. The Dispatch patch reconstructs four files from the stated predecessor/original inputs; the composed patch reconstructs ten from original source. No patch was applied to the repository.

I authored and ran **five independent tests**, reusing the existing fictional fixture builders and inspected overlay/containment runner:

1. Placeholder assignment ID is retained; reassignment creates a different ID; repeated confirmation refuses; the three expected human events fold cleanly in order.
2. Missing and cross-tenant targets return identical 404 responses on all five review and final paths.
3. Folding a work-order closure does not invalidate unchanged catch-up facts; own acknowledgment reaches the reviewed state; on-behalf closure preserves its different card-state behavior.
4. Session expiry while blocked on an actual work-order row lock returns 401 after release, with no new staging and assignment still awaiting acknowledgment.
5. Changing only reason whitespace invalidates confirmation without writing; the unchanged proposal records the exact reason and acting dispatcher for the named absent assignee.

Result: **5 passed in 16.206 seconds**, using FastAPI/ASGI TestClient and real local PostgreSQL, Python 3.14.3. See `probe.py`, `run_review.py` and `probe-result-authorized.txt`. Worker **4277** was initially required absent; the inspected runner bound only `127.0.0.1:9778`, required `--pull=never`, capped memory/CPU/PIDs, and removed only its matching labeled container and volume. The final output confirms the owned container absent. The first sandboxed attempt stopped at the Docker inventory read because socket access was denied; no container was created by that attempt (`probe-result.txt`). The authorized retry above supplied the actual evidence.

These five are my results. The final candidate statically contains **16 maker test methods**; I did not rerun or independently adopt the maker's 16-test or earlier 65-test claims. This was no production test, provider/wire qualification, browser accessibility check, performance assessment, whole-R6 acceptance or comprehensive adversarial pass. No product/canon/Git/remote/parked/protected material was edited; authored artifacts are confined to this reviewer directory.
