# Independent admission-alias source review v5 — 2026-09-23

Reviewer: `/root/whole_pass_independent_review`; maker of none of the candidate sources or tests. T0, off-cliff, report-only inspection of the narrow candidate05 correction. Earlier sources, source reviews and failed execution evidence remain preserved. I executed no target imports, SQL, tests or runtime probes and performed no Git, canon, provider, production or parked-package action.

**Verdict: approve the exact alias-only source correction for independently reviewed bounded fictional regression execution.** It addresses the cause identified by the actual diagnostic without weakening the admission rule. Its successful execution and downstream behavior remain unestablished. The earlier v4 source approval was not runtime qualification; the actual failed run remains a failure.

## Exact subject and independent byte checks

- `BINDINGS-v5.json`: SHA-256 `42e81634d295d9f340ca1b2fdee6c0ce1b7ed26105f039f51d538d25190d1317`, 39,206 bytes.
- `candidate05/schema.sql`: `a0e5ab0e2e9c90816fbae890a6267a7908c2f494bbcffc8d5268410f5f5b8e25`, 41,028 bytes.
- `schema.sql.v5.patch`: `6264207dc818028b0d5f80547507eeb349bcab024cc6079b71b26822e7c846d1`.
- `STATIC-v5.json`: `507fa9d9415f3479193923f56f5b4514d667c5588d464bac49922819f5591282`.

Using isolated standard-library file/JSON/hash/diff inspection, independently of the maker's static report, I checked all 160 structured path/hash references covering 137 unique paths; every declared hash and byte count matched. The patch exactly equals the whole predecessor-to-successor unified diff.

I also constructed the single expected replacement from the predecessor bytes: the table alias `x` becomes `accepted_result`, and its four qualified references in that SELECT receive the same name. Applying only that replacement yields the entire candidate05 schema byte-for-byte. All other schema bytes are identical. All entries in both `sources` and `selected_product_modules` are exactly unchanged from v4. The extension order replaces the old whole-pass schema in its existing slot; it does not apply both versions.

## What the preserved diagnostic establishes

I independently read `admission-diagnostic/run01/child-results.json`, SHA-256 `ddaa38faafb03381e9d5d341d041f0c90007fbedab90834a752dbbb41f89ce97`, and the associated `tests.txt`, SHA-256 `156a76f0cb61985580b8ac4494bffbfb86feeb78d84b4a2ade7f787f745a2f6a`.

The result is `passed=false`, one method, two subtest errors. The admission diagnostic records `psycopg.errors.ObjectNotInPrerequisiteState`, SQLSTATE `55000`, reporting that record `x` has not been assigned and that its tuple structure is indeterminate. Its SQL context is the pre-loop lock-discovery SELECT in `check_fictional_pass_inputs`. That function declares `x record` before the SELECT and assigns it only in the later dependency loop. The error therefore directly supports the diagnosed name collision; no speculative policy change is required.

The first protocol subtest (`anthropic`) reports the resulting sanitized `DispatchUncertain`. The second (`openai_compat`) fails while creating its HTTP fixture with address already in use after the first failure. The diagnostic does not independently demonstrate the same SQL error on both protocols, and neither protocol passed. Empty recorded forbidden-call, audit-refusal, drift and unexpected-live-thread lists do not turn that failed result into qualification. Full instrument/outcome auditing remains the root reviewer's separate task.

## Why the change is appropriately narrow

At schema lines 35–38, the new alias no longer names the unassigned PL/pgSQL record. Its four references still identify exactly the same tenant, run, acceptance and usable-result fields. The record declaration and every later `x` loop reference are unchanged and retain their intended meaning.

The query still discovers the complete distinct sorted stage-lock set before card/pass/attempt locking. It still includes the requested next stage and only the usable accepted dependencies selected by exact tenant/card/pass/run identities. Join types, joins, predicates, sort order, cardinality handling and lock calls are unchanged. The correction adds no exception suppression, default value, early return or alternate admission path.

Function security/search path, scope admission, exact prior-round map, current head and generation, source ancestry, structural U5 restrictions, dependency DAG, current qualification/source/time checks, immutable negative projections and exact concluded-effect conditions all remain byte-identical. Grants, policies and constraints outside the query are also untouched. A broad variable-conflict setting or weakened predicate would have been unnecessary and is not present.

## Remaining evidence and next action

Run the separately reviewed finite regression selection against this exact schema replacement, preserving the original product/test identities and the existing call/network/runtime guards. The original component method must reach and pass both protocol paths on the corrected assembly; the unchanged broader regression selection must expose any subsequent defect rather than inherit a pass from the earlier ordered component.

Keeping the already-reviewed passive `_Flight._owned` exception observer is compatible at source level with the selected ordered tests' separate profile callbacks: it uses the trace slot, observes only exact-code exception metadata, and does not replace a returned value, profile callback or clock. Preserve guard-intact/profile-restored checks and make no timing qualification claim from instrumented execution. This observation is not approval of an unseen final launcher or selection delta.

The separately identified typed `CompletionUnavailable` handling question is not corrected or qualified here. It must retain its own evidence and disposition rather than be bundled into this alias cure. Whole-pass/cleanup journeys, full Q5 consumption, human recovery, production qualification and landing/platform acceptance remain outside this narrow source approval.

**ALIAS-ONLY SOURCE CORRECTION APPROVED FOR BOUNDED FICTIONAL REGRESSION — EXECUTION AND LANDING NOT APPROVED BY THIS REPORT**
