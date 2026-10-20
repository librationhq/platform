# Preserved independent ordinary review 5648

Complete original read and all 11 indexed outputs verified. Original report below is unchanged; no runtime or publication claim.

---

# 5648 — independent ordinary review of the API composition

**Verdict: NOT ACCEPTED for source readiness.** The mechanical composition preserves current P1 startup and authenticated operator reads, but the selected receipt path has one supported outcome defect and two invalid test setups. This is an ordinary review of the one-file 5646 composition and its affected interfaces, not a complete P3 signature, an approval of 5640, or runtime acceptance. Every test remains **UNRUN**.

I authored none of the subject source, either frozen base, or selected dependency/test source. My earlier 5643 work was an independent P1 review, not authorship. I did not read a counterpart's current review or live 5641/5647 artifacts. Only this directory's inert review records were written. T2, off-cliff, STATIC; no children. Existing door, constitution, handoff, current-goal orientation and disclosure walls were retained as this brief required; no fresh INITIATE was performed.

Actual UTC start: **2026-10-20 19:51:16**. Allocation: 35 minutes. Deadline: **20:26:16**. Mandatory handback cutoff: **20:21:16**. Actual sealing time is recorded in TIMING.json. Work stops at handback.

## Exact subject and identity

The root directory used below is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16` (W). Repository paths name files inside the specified frozen candidate, never an assumed installed checkout.

- Brief: `5648/BRIEF.md`; SHA256: `aa104a45d02dce354e10f8a9868b824abadbb71aecd51b64c04b95d91169b75d`.
- Subject manifest: `5646/SOURCE-MANIFEST.json`, 1,130 bytes; SHA256: `a0371c5d47ae7be0bccedbb3203cc80ad84b947fc47c2229f0cb5861f73f2124`.
- Subject API: `5646/candidate/packages/spine/api/app.py`, 115,829 bytes; SHA256: `bb2dbde7e246aff489123017cebd4df21526a67a91789bc65d85563da89c72a2`.
- Whole patch: `5646/SOURCE.patch`, 24,481 bytes; SHA256: `f3b5ffa6d7e68f45f5a18f615eae16ed6ca10693d3b98248053f953b1a2e89a3`.
- Maker REPORT and FINAL-TEXT: identical, 4,372 bytes; SHA256: `2f73853b0bb563f06d2745c167aac124995462a0086b4ec2bc220f36ad0fb9c2`.
- Maker output index: 2,655 bytes; SHA256: `791a4f9eee297d1236cdf1c57dd4f11fd19eb59c27d2e00fa2e04951e2eff11c`.
- Nineteen-dependency identity list: 8,076 bytes; SHA256: `ef7f49a9a4883dc85847b212ce6d05ea6c00d283fb68e32ffdfbd2b89c643770`.

All 12 maker-index rows and all 19 dependency identities matched their actual bytes. IDENTITY-CHECKS.json preserves the results. The whole maker report, manifest, patch and preservation/inverse records were read. All eleven added/changed executable function bodies, their decorators, imports and response models were examined. Hashes establish identity, not behavior.

The only public unchanged Git context was local object `7d9185acef112b0da5b3123350f9de6e9428066c`. The 5645 prospective path plan was used only to identify missing affected interfaces, not as source adoption. Its pinned appeal provider, ReportPage consumer, Vite entry and two adjacent migrations were verified and inspected as explicitly identified provenance. See ADDITIONAL-DEPENDENCY.json and ADDITIONAL-CONSUMER-IDENTITIES.json. No unpublished plan was treated as an installed tree.

## F1 — P1: optional receipt lookup can misreport a committed queued submission as failed

**Location:** 5646 API `_queue_receipt`, lines 611–620; report caller 1033–1052; JSON appeal caller 1094–1123 and 1132–1139; saved-page contest caller 843–905. Producer: 5540 `packages/spine/intake/damper.py`, transaction beginning at 808, queue insert 915–929, returned result at 930. The plan-pinned 5540 `packages/spine/appeal.py` returns the queued identifier inside a transaction context at 482–511, whose exit must complete before the caller receives the result.

The API connection is autocommit (`app.py` 185–190). The report producer has exited its transaction before returning `disposition="overflowed"`. The new queued response then calls `_queue_receipt`. Its `SELECT synthetic ...` and `fetchone()` are **outside** the exception handler. Only token minting is protected. A database error in this optional scope read therefore propagates after the report was saved. The JSON report/appeal route does not catch it, so an otherwise successful queued submission can answer with a server error instead of its queued acknowledgement and emergency flags. The saved-page contest catches database errors and returns an outage response, but still loses the known queued acknowledgement.

This is distinguishable from an unknown COMMIT result: the producer has already returned successfully. It is also distinguishable from a minting failure, which the code explicitly says must not turn a saved submission into a retry. The receipt branch introduces a fallible query into the queued response after that successful producer return; the former P1 queued branch did not require this query. The fact that these lines already existed in the receipt base does not make their behavior acceptable in this composition.

The actual plan-pinned consumer makes the consequence concrete. 5540 `web/src/ReportPage.tsx` treats a non-OK report response as `failed` (submit function), then says **“Not received”** and invites another attempt at lines 234–238. Its failed contest branch likewise says “Not received” at 262–265. A person can consequently be told the opposite of the committed queue state and submit again; the new submission is not this already committed row's idempotent acknowledgement. On an emergency submission the successful queued response's immediate deflection flags also disappear. The standing safety surface is separate and does not repair this false outcome statement.

**Required correction:** preserve the known saved/queued outcome when the optional scope lookup or mint fails, while issuing no capability if fictional scope cannot be established. Do not swallow admission/commit failures, fabricate a saved outcome for uncertain transactions, or treat a missing receipt as human notification. The exact response/UI behavior must remain honest about what is and is not known.

**Falsifiable qualification:** use the real producer to commit a fictional queued report, then fault only the subsequent synthetic-scope read. Establish the committed row independently, one queued submission, preserved queued/emergency response fields, no capability minted without successful scope proof, and no false “Not received” presentation or automatic resubmission. Cover the JSON appeal and saved-page contest equivalents. Include healthy and non-fictional controls and distinguish a producer/commit failure from this post-commit optional-read failure. The selected queue API witnesses at 5582 lines 237–268 exercise healthy report and both appeal ingress paths; they do not inject this fault. This review predicts the failure from source; it did not execute the scenario.

## F2 — P1: two selected receipt witnesses cannot reach their intended assertions

**Location:** 5548 `packages/spine/tests/test_receipt_guidance.py`, `state()` 48–54; merged test 178–185; finished/live-hold test 202–209. Constraint basis: public `db/migrations/0003_cards_and_tuple.sql`, default `resolve='none'` at 52 and CHECK constraints at 69–78. Public `packages/spine/intake/intake.py` 145–151 inserts a new card with only tenant and overlay, retaining those defaults.

1. The merged test calls `state(r, base='merged')`, inheriting the helper's default `overlay='engaged'`. `overlay_blocks_terminals` forbids a merged card with engaged/contact-attempted overlay. Its setup UPDATE fails before the receipt read/acknowledgement assertions.
2. The finished-report test first sets `base='closed_unverified', overlay='none'` without changing the new card's `resolve='none'`. `closed_unverified_honest` requires `resolve='closed_unverified'`. That first setup already fails. Its later attempt to combine `base='closed_unverified'` with `overlay='engaged'` is additionally forbidden by `overlay_blocks_terminals`, even if the resolve value is repaired.

The explicit public migration search finds the terminal constraint at its definition and a later explanatory comment, with no replacement/drop; the selected adjacent migrations do not remove it. These are static fixture/provider contradictions, not observed SQL failures and not evidence that receipt behavior has passed or failed after legal setup. Since these selected witnesses are intended to qualify this join, their unreachable assertions block that qualification.

**Required correction:** construct legal tuples, assert the resulting setup as a separate control, and then exercise the actual receipt routes. Test merged-card nondisclosure with a lawful terminal overlay. Test finished-card watch termination with the correct terminal resolve state. Keep a distinct live-guidance witness on a lawful nonterminal held card. Preserve the database invariants; do not weaken them merely to make a test arrangement possible.

**Falsifiable qualification:** each corrected setup succeeds with constraints enabled, the intended GET/POST is actually reached, a healthy control succeeds, and a deliberate receipt-disclosure/watch regression causes the behavioral assertion rather than fixture setup to fail. All such execution remains outstanding.

An early review hypothesis compared terminal-with-live-hold behavior between the direct and queued receipt readers. I rejected it as a reachable product defect after checking these constraints. That impossible tuple is not counted as a third finding. The supported issue is the fixture's use of it.

## Nonblocking evidence correction and source-binding requirement

**P2 record correction:** the maker report calls its top-level decorator inventory 16 → 18 routes. An independent AST inventory restricted to HTTP method/path decorators gives **15 → 17**. The extra string decorator is `app.middleware('http')`, not an HTTP route. The two additions are the receipt-guidance GET and capability render-acknowledgement POST. No duplicate top-level method/path pair was found. Included-router expansion, mounted routes, HEAD/OPTIONS behavior and runtime route census were not executed. Correct the record append-only; this count error alone is not a behavioral or security blocker.

**Binding requirement:** the 19-row list does not include `packages/spine/appeal.py`, despite the API requiring its queued result's `overflow_id`. The public unchanged provider returns only the old queued disposition. The explicit 5645 plan does identify 5540's changed provider, whose inspected queued branch returns the identifier and sets the appeal receipt kind. I therefore do **not** claim the intended complete P3 has a demonstrated KeyError; it has not been assembled here. Final composition must explicitly bind that provider and the actual frontend consumer/build entry. ADDITIONAL-DEPENDENCY.json names the examined appeal identity: SHA256 `8ec574e5943fd1369c175c6f16eabba51bc2c22a1701a3fe746abc7d9d487a33`, 37,849 bytes. A report claiming to have pinned “report/appeal intake” should distinguish the listed damper from this separately identified provider. This source inventory follow-up does not permit adopting a prospective plan by implication.

## Checks that support the bounded preservation judgment

I independently parsed source as data; no target module was imported or compiled. STATIC-COMPOSITION-CHECKS.json records the recomputation:

- All 42 P1 top-level definitions remain. Thirty-six retain exact complete text including decorators; ReportOut retains identical executable AST with its disclosed comment change. Five definitions change executable AST and six are added. All eleven equal the corresponding receipt-base text, including their decorators.
- Removing the six additions and two imports, and restoring the five P1 definitions, reconstructs the entire P1 AST. `console_queue_card` is byte-identical to P1 and keeps `Depends(session.require_operator)` plus the witnessed operator's tenant. It does not revert to an environment-only selected-card read.
- Global FastAPI still receives `api_lifespan`; the command router remains included. The actual runtime publishes its owned service under the lifespan claim; `_OwnedService.handle` acquires ownership inside the synchronous worker. The router passes the witnessed tenant/operator to the service and retains flat refusal/uncertain-outcome responses. The service's outer transaction and leases still complete before returning. No ownership or auth downgrade was found in the changed join. This is not a renewed approval of all P1 internals or its still-outstanding witness repairs.
- Capability readers distinguish report, appeal and queue domains, authenticate before database access, and retain tenant/fictional-scope checks. Queue binding never trusts a caller-supplied destination. A merged or unavailable binding refuses; an unanchored self-asserted collapse gains no older appeal's receipt. Minimal guidance JSON contains no report/card/contact identifiers. Page responses retain no-store/no-referrer/nosniff. The underlying capability's already documented lifetime, signing-key persistence and real-use custody limitations remain; this merge does not qualify them.
- GET status/guidance does not record rendering. Capability acknowledgement holds the card through scope check and the sealing transaction; a late browser cannot manufacture the absent predecessor of an already advanced human attempt. Queue acknowledgement locks the queue before the card, matching transfer ordering. It returns `recorded` rather than alleging human delivery. Terminal state does not re-open from a new claim.
- Drain transfer, binding, payload scrubbing and resulting source events remain in the outer claimed-row transaction. Transfer failure is outside the bad-intake quarantine catch. Queue acknowledgement and transfer preserve the database-observed first claim; unverified old history remains unverified instead of being decoded into a fabricated new observation. The 0137 source classification compares both insert observations. These are source traces, not crash/concurrency or migration results.
- The actual frontend transport accepts exactly the guidance response shape and the two honest acknowledgement shapes. Fetch and body share the 4000 ms attempt timer; decoded and raw limits remain 4096 UTF-16 units and 12291 bytes. Late completion is ignored/cancelled, failed POST is not automatically retried, and an explicit retry remains uncertain until a valid response. Selected 5557 witnesses include both failure and timely-success controls for GET and both POST result shapes. Layout/visibility fixtures are explicitly synthetic; they do not prove native paint, accessibility or human perception.
- Saved-page enhancement retains the contest/form rather than replacing it. Its relative receipt path and transport omit credentials, reject redirects and suppress referrers. The explicit Vite entry and last-registered static/SPA mount are consistent in source; actual asset generation/loading and full application census remain unrun.
- Journey 5545's selected route census and exact page-byte/header expectations include the new receipt routes without making the authenticated selected-card route sessionless. Receipt 5548, queue 5582, HTTP/queue-page 5640 and browser 5557 witnesses were compared at their actual affected interfaces. F2 identifies the invalid fixture arrangements rather than treating test count or prior reviewer prose as acceptance.

## Coverage, limitations and handback

REVIEW-COVERAGE.json records all nineteen verified dependency identities with the actual read extent, plus the API and explicitly followed prospective/public interfaces. Entire unchanged bodies of the large command, handoff and journey modules were not re-reviewed. The review follows their relevant ownership, disclosure, transfer, source-classification and caller seams. No blanket claim is made for all P3 paths, native-refusal handling, migration harness, full retention/restoration design, model execution or the complete runtime environment.

Complete P3 ordinary and bypass review, exact source adoption/binding and R123 obligations, lawful baseline and causal witnesses, the isolated P1 test repairs, migration/upgrade/rollback qualification, actual lifespan and concurrent shutdown evidence, real HTTP/browser integration, settings publication, resource preflight and the full gate/landing ceremony all remain separate. The report cannot be used to execute, publish, merge, spend, access hidden data, or claim a real-campus capability.

Operations were limited to file/hash/JSON inspection, nonexecuting AST comparison, explicitly named read-only local Git source, and owned inert record writes. A few preliminary reads used incorrect inferred path spellings and returned ordinary file-not-found errors; the exact manifest/Git path names were then used. No approval denial or service refusal was bypassed. No target import, compile, test, helper, scanner, SQL/DB, native/process inspection or execution, browser, network, provider, build/install, host/account, spending or public action occurred.

The corrective next step is a newly attributed source/test packet addressing F1 and F2, followed by fresh independent review and the separately authorized qualification path. The one-file candidate stays unadopted. This review hands back and stops; it does not arm an automatic test or follow-up.
