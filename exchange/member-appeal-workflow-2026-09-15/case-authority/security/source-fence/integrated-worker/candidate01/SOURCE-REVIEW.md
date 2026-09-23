# Independent source review — integrated worker candidate 01

2026-09-19 · `/root/retention_schedule_review`. I authored neither predecessor nor this composition. This report is T0/off-cliff; the reviewed integrity candidate is prospective T2. Only this report was written. No target import/execution, SQL, Docker, Git, canonical change, private or parked-package access occurred.

**The declared composition checks pass. Candidate01 does not receive an unqualified integrated-worker approval: a material inherited diagnostic disclosure remains.** The frozen source can support separately reviewed, finite fictional qualification and defect reproduction; a passing functional/privacy verdict requires its cure and evidence. This is neither an execution authorization for an unseen launcher nor a landing/platform verdict.

## Exact source and instruments

| Candidate01 file | Verified SHA-256 |
|---|---|
| `README.md` | `43756e220a95ed4f27c94ac3d3c7d65cc04df6530266774ac64d012c48b73cfb` |
| `SOURCE-BINDINGS.json` | `c4d55d3c5f8340ae4414dae706c4bf562515edb6b1afe5bed3d036247ddcab40` |
| `worker.py` | `2ec86f44b786051e591ab21f4e1181d86357d0805eefabfeeef70655554993af` |
| `worker.py.patch` | `7d2cc75df01dfe89160d739e81cc6d16484c345fe5f6707b58d7f8e4363c6b4d` |

I independently rehashed all seven declared inputs and both outputs. The principal exact inputs are the journey worker `72281c09e72bfc557cd9c6ad8d12dcc8ca2bdf35b1933d551f015b0c76f63244`, retention03 worker `c0941fd7aec81fb741b64389eb386755214d247ec6fefcc9bbafd8c32127f219`, retention03 ratifier `80d372bd03f02376a95f19d6b8b142bcf97ba9628fb0301464fd02df649ddf9b`, unchanged retention schema `339a1c5985bf22a1f912cf3bec048a74da76945b82df6e9eff3709139983d8be`, journey walk `8b6be090cb532d570c21ec680e1fd6a80035fa8b20b8ff36b35e1202f97e5a07`, and pipeline `d689c83f7755dfb2933287421a6637d8f34354df8b82d5d5fc648a3166c49f76`. The bound retention consumer review also matches its declared digest.

I read the complete candidate README/bindings/patch, changed functions, their unchanged owned caller, machine handoff and relevant ratifier guards, and the actual return-to-log path. Stdlib-only AST/source/diff inspection established:

- Base has 28 top-level functions; candidate has 29. Exactly `_ratified_claims` and `_route_ratified` change, `_declares_named_human` is added, and no base function is removed. The other 26 function ASTs and complete source spans are identical.
- All three carried function ASTs match retention03. The predicate and reader also match source text; the queue differs only by the disclosed server-cost comment correction.
- Imports and remaining module structure are unchanged. The sole constant replacement is `_RATIFICATION_UNPUBLISHED_SQL` with the retention03 `_RATIFICATION_LATEST_SQL`; no reference to the old name remains. The complete regenerated unified diff matches the saved patch.
- `_assess_and_draft_owned` from the obsolete retention predecessor is absent. The journey's owned machine tail, `_understand`, recovery helpers and `_pending_cards` remain unchanged.

These checks establish composition fidelity, not behavioral qualification under the added schema.

## Material finding: arbitrary exception text enters heartbeat logs

**P1 — privacy-relevant diagnostic boundary remains incomplete.** At candidate `worker.py:1090–1093`, the per-card `_route_ratified` handler places `f"{type(exc).__name__}: {exc}"` in `failures`, despite its immediately preceding counts/IDs-only comment. Exceptions from the window callback, owned routing, drafting or transaction exit can therefore contribute arbitrary text. Database exceptions can include error detail or row values; the formatter performs no minimization.

The downstream path is concrete: `beat` stores the ratified result unchanged through `organ("ratified", …)`; `_log_beat` at lines 1630–1641 serializes every interesting result, including the nested failures, using `json.dumps`; `run_forever` calls that logger at line 1667. A JSON escape does not remove protected text. A queue/stream exception that escapes the per-card handler also reaches the organ wrapper's raw-text formatter at line 1223. The separate last-beat wrapper at line 1293 has the same inherited pattern. Thus correcting only one per-card branch would not establish full-beat diagnostic privacy.

This is inherited behavior, not an accidental composition regression. The unchanged machine path already uses phase/type-only diagnostics, which makes the proposed analogous cure narrow and consistent. Root independently surfaced this issue during review; I verified the source path rather than treating that report as runtime evidence. No real-person disclosure or executed SQL reproduction is claimed here.

**Falsifiable qualification:** a fictional owned-route SQL failure containing a unique sentinel in its actual server error must roll back card/route/draft changes, report a bounded phase/type failure, and leave the sentinel absent from the returned structure and captured heartbeat log. Repeat at the queue/organ boundary for its distinct path before claiming full-beat privacy. Preserve useful error identity without serializing arbitrary exception strings, parameters, SQL, row details or tracebacks into routine logs. A successor requires a new source binding and review; the original candidate's expected failure must remain visible as such.

## Composition and transactional assessment

**Machine handoff is preserved in source.** The actual journey walk carries the successful pipeline's same claims into its owned route/assessment/draft tail and returns those claims; sticky-human/noncontinuing paths do not manufacture a draft. Candidate `_understand` retains that handoff, its counter timing after successful completion, and type-only machine failure reporting. It does not reintroduce the obsolete second draft owner. However, the capture schema adds staging-trigger requirements affecting machine writes too. The six previously passing journeys ran the base, so they do not prove this combined worker under that schema. Combined machine regression remains required.

**Latest declaration is classified before payload admission.** The shared constant selects greatest claim sequence without prefiltering the actor. A newer invalid declaration cannot reveal an older human claim. The predicate uses the existing string/visibility rule and requires `human`; it establishes a declared actor, not authenticated seat or current case authority. The unchanged owned caller enters a typed tenant transaction and takes source X before card/graph reads. Its first query fetches only card, capture and latest-event metadata. Unknown coverage, unresolved sources or invalid newest actors return `claims=None` before the second statement. An accepted read then binds payload selection to the same tenant, card, event ID, sequence and literal; absence defers without fallback.

The two-statement argument depends on the actual capture/source/publisher invariants: X excludes supported new source/card writers and coverage invalidation, while a captured pending publication should already make admission unresolved. X does not itself stop every publisher. Exact event/outcome immutability and genuinely qualified coverage are essential premises, not properties this Python diff alone establishes. The reader also relies on its owning caller; arbitrary direct calls are not qualified. Projection minimization is an application behavior boundary, not a column-privilege boundary against arbitrary SQL by the same database role. Default-false coverage and the corrected ratifier's refusal of unclassifiable predecessor state remain intact; no recovery/discharge authority is introduced.

**Queue enumeration and ownership remain separate.** The stream orders candidates by creation time and card ID. No folded event counts as unclaimed, including first-only pending cases; a folded event with unknown coverage, unresolved capture or invalid newest declaration counts as queue-deferred. Invalid early rows do not consume the ten eligible IDs. Enumeration continues after ten to complete snapshot counts. The stream closes and cursor exits before the first routing owner; enumeration/classification/close failure cannot act on a partial queue. Queue and owned deferrals are distinct observations and cannot be added as a unique-card total. Route/draft success counters follow owner completion and transaction exit.

The actual selected psycopg `Cursor.stream` implementation was read at hash `9fedba5e8322628df838d749a7f48a7b9082601ab3b4d552ce594c5487f13e0f`, with `_cursor_base.py` at `6aa7e17b57fe37f343809ead45ebba3764666afebfee1517fe930a9ea74186e7`. It uses single-row mode by default, excludes pipeline mode, and attempts cancellation/draining on unfinished close. Cleanup is best effort, not a universal proof of IDLE/reusable connection state. Actual interrupted-stream qualification must demonstrate healthy reuse or disposal. The narrower cost comment is accurate: one metadata row per candidate and at most ten retained eligible IDs do not establish bounded server sorting/history work, actor-reference size or beat latency.

## Finite remaining obligations

The separately reviewed launcher/test selection must bind the actual compatible modules, including the corrected card-proof anchor. The known four function-local dispatch dependencies remain outside this finite source approval; they need their existing dispatch-owner candidates if that organ is selected. No newly invented module or substituted stub can silently satisfy that dependency.

Required evidence remains: corrected diagnostics and actual rollback/retry behavior; latest-invalid/no-fallback and deferred-no-payload cases; greater-than-ten queue ordering/counts; queue-to-owner and metadata-to-payload schedules; supported writer/coverage exclusion behind X; pending publication and capture/erase/reinsert arbitration; producer lock ordering; actual role/RLS/grants; normal and interrupted stream cleanup; and combined machine regressions. Schema/producer tests have separate reviewers. Full heartbeat and performance claims require their own actual coverage, not extrapolation from six journeys or this AST comparison.

No app coverage enablement, purge, discharge, real provider/data use, retention operation, publication/proof, founder recovery decision, full oracle or landing is approved or established by this report.

SOURCE COMPOSITION VERIFIED — CANDIDATE01 FUNCTIONAL/PRIVACY ACCEPTANCE WITHHELD PENDING DIAGNOSTIC CURE AND QUALIFICATION
