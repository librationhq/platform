# Independent R3 intake/engagement review — iteration 03

**REFUSED for the bounded first executable component.** Two concrete defects remain: a same-transaction raw-source transfer bypass and an extra affirmative-only burst exemption. This is T0, off-cliff, fictional, report-only evidence. It authorizes no enactment or landing.

The runtime subject is `exchange/r3-intake-engagement-2026-09-15/iterations/iteration-03/source-manifest.json`, SHA-256 `a2b9429ba3a370cccc5e9457af503c8eca8b46a3891b3e5b1bd77724b9c32981`. Source inspection began on iteration 02, SHA-256 `8970b2a0315ce5b23527dc9f8d5240f5159130067e1380196de484e75eed71b6`. All 80 selected hashes match iteration 03. The only 02→03 source change is the two SQL marker corrections preserved in `iteration02-to03.diff`. Neither correction affects these findings.

## F1 — P1: flushing deferred checks permits source destruction before commit

The prospective SQL promises to retain the transfer destination through commit (`receipt_engagement.sql:291–319`, `:373–404`). Both final checks are deferrable constraint triggers. `keep_intake_source` permits later raw-field updates and marks receipt comparison unavailable (`:347–360`), without distinguishing a later cleanup transaction from the transaction still transferring the source.

**Actual PostgreSQL reproduction as `spine_app`:** accept a receipt into overflow; in a new owned tenant transaction, lock that source, create the matching report or quarantine destination and delete the source through the candidate's real transfer helpers; execute `SET CONSTRAINTS ALL IMMEDIATE`; then update `reports.content_text` or replace `staging_quarantine.staging_row` with `{}`; commit. Both transactions committed. Each original source count was zero; receipt source kind pointed to the altered destination and `comparison_available` was false. The retained input is lost in the transfer transaction itself. Honest retry unavailability does not satisfy the promised transfer preservation.

Discriminating controls passed: with checks left deferred, the report mutation rolled back with SQLSTATE 23514 and the source survived; setting constraints immediate **before** destination insertion also refused with 23514 and preserved the source. Post-flush destination **DELETE** controls refused with 42501 because this role lacks DELETE on reports and quarantine. This report claims two UPDATE bypasses, not a destination DELETE exploit. It does not establish an HTTP route that issues the scheduling command.

**Repair:** enforce destination raw-field preservation throughout the actual transfer transaction even after a caller flushes deferred constraints. A guarded transaction identity or equivalent immediate mutation fence can separate transfer-time edits from later lawful cleanup; preserve the latter's irreversible comparison-unavailable behavior. Do not add another narrative journal or retain raw input merely to satisfy the check. The repaired subject must pass both scheduling orders and the report/quarantine mutation controls under its actual role.

## F2 — P2: affirmative-only input silently gains a burst exemption

`damper.py:1029–1031` omits burst accounting when `affirmative or lexical` is true. ENTRY contract clause 6 preserves the existing **lexical** burst exemption and structural cap independently of the new duty facts. An affirmative request must survive overflow and open current duty; that does not supply another exemption.

The actual unchanged settings were two identical submissions per 60 seconds and a structural cap of 20 per 60 seconds. Three distinct receipt/request IDs with identical fictional input produced:

| Control | First | Second | Third |
|---|---|---|---|
| Ordinary, nonlexical | admitted | admitted | overflowed |
| Affirmative-only, nonlexical | admitted | admitted | admitted |
| Lexical | admitted | admitted | admitted |

The probe used three actual supported source channels to keep counters independent, with the same actual settings and unverified tier. It did not modify either threshold. The structural cap remained outside this failure assertion; no unlimited admission claim follows.

**Repair:** retain the lexical-only burst exemption while preserving the accepted affirmative ground, engagement and original clock when its report overflows. This implements ENTRY clause 6; it does not decide a new overload policy.

## Actual execution and positive evidence

`run-01/tests.txt` and `run-01/results.json` record **9 independently authored methods: 6 passed, 3 failed, 0 errors, 0 skips**. The failures are the two F1 UPDATE cases and F2. No maker or peer test method was imported or executed. Maker's ordinary test counts are separate claims, not included here.

The valid transfer control committed the actual report association, removed its source, recovered one original receipt under the same request ID and preserved the engagement's original accepted clock. Retry controls accepted changed server enrichment without replacing the receipt, rejected changed external contact under the same key, and retained a separate receipt for a separate intent. These are bounded positives, not full acceptance/COMMIT-fault or concurrency qualification.

The exact frozen command was `/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/r3-intake-engagement-review-one-2026-09-15/run.py`; `RUN-PLAN.json` binds its three source hashes. An initial sandbox preflight failed before DB creation or test execution (`preflight-01.json`). The same command passed automatic escalation review. The root subsequently explicitly confirmed the frozen run after reviewing its whole harness and probes; no second process was started.

The one actual run used worker 4318, loopback port 9819, cached image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, `--pull=never`, 1 GiB / 2 CPU / 256 PID limits and label `r3-intake-review-one-20260915-4318`. Its **311 bound inputs were unchanged**, with zero unbound repository Python imports. The owned container was label-checked and removed with its volumes; it was absent afterward. There is no live review runtime handle.

## Inspection and limits

I authored none of the component's 11 own targets. Those are the two APIs, Quarantine review, damper, intake, receipt intake, intake worker, route apply, receipt test and legacy release sources, plus prospective SQL, exactly listed in `source-inspection.json`. The new receipt helper and prospective SQL were inspected in full; changed runtime hunks and their finite relevant callers/guards were inspected. Only maker test lines 1–98 were read for fixture conventions, not its test matrix. The 69 inherited selections were mechanically bound; prior component reviews, including earlier overflow/caller and console-composition reviews, do not reapprove every inherited source here. The review probe files are independent and not adopted product sources.

Authoritative inspected scope is the supplied ENTRY candidate (SHA `158df7b12c84d77ead08edc1ee0de2ba830eacd90f014552b8f538cd9911f925`), HANDOFF candidate (SHA `9990b0dae7fb47870c10faa6a7cf528e66f2f87585fdf4734129a64f117311ed`) and foundation first-unit brief (SHA `2b059fba961c2d1573dcc8fd77575f8e65ac5126cc7b0f248742b4daa0ba1d9e`), with the already supplied guarded-transfer/design boundary. Their historical reservation language is not used to reopen settled directions. No new founder policy conflict is raised by these repairs.

This fixture composes 130 explicitly selected SQL inputs: historical 127 plus fold 128, origin 131 and unnumbered prospective SQL. It is not current gapless migration, P0, privilege-enactment or production-role qualification. The prospective overflow DELETE permission is present only in this disposable fixture. No provider, model, browser, network service, actual SMS carrier or real-data journey was exercised. No legacy Quarantine owner/RLS HTTP path was qualified.

The source uses receipt-scoped metadata rather than a second raw narrative store, returns generic retry mismatch/unavailable signals, and keeps current duty separate from the legacy scalar overlay. Those observations do not prove every protected reader, original/current card transfer, terminal race, fold/export or cleanup pathway. Full late-model consumers, contextual historical-support assessment, real dispatch, manual confirmation/recovery, staffing, escalation and protected access remain expressly unfinished; their absence is not counted as these first-unit defects. API/client composition and member-facing reserved wording are separate reviews. This verdict does not promote iteration 04/05 or a later cure.

**Recorded stop:** this frozen source review and nine-method run are complete. Preserve this refusal and its original failing probes; a successor requires an append-only recheck of its exact changed inputs.
