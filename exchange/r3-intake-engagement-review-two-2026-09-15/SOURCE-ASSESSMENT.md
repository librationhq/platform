# R3 iteration 05 — independent source assessment

Status: **NOT ACCEPTED by this source review.** The concrete client/API compatibility finding below remains open. The event-subject concern is a source-supported hypothesis awaiting actual PostgreSQL execution; it is not represented as a reproduced database failure. No runtime or whole-component approval is issued.

T0, off-cliff, exchange-only, fictional data. I authored none of the eleven changed targets in this iteration. I authored an earlier `damper.py` classifier in the inherited ancestry; this is not an independent approval of that ancestor or the full eighty-source composition. I read no current peer review and no maker narrative or result claims. The analysis uses the frozen source, selected prior interfaces and the three governing public candidate documents recorded in `AUTHORITY.json`.

## Subject and exact verification

The controlling manifest is `exchange/r3-intake-engagement-2026-09-15/iterations/iteration-05/source-manifest.json`, SHA-256 `20ae66977d9f611c8da90accc603b8a176bc8d5b8b81c961b909cbc18e5e7095`. `SUBJECT.json` records the eleven exact candidate/original bindings, including the prospective SQL `dfb34343104e27e8d25ba1408e2efed1510d33c91b7f8ab6c5da6e876eeb301f` and receipt producer `cd5870fa319c5dec23078ca5b9d238176cd0794382596801fb2bf999e20c8a2f`.

I independently generated the eleven-target delta, SHA-256 `319e76c4f2974f8458a9747663e0e2846c6c3be33831dfa5b799b5e8f43ae447`. All eleven targets reconstruct byte-for-byte from their bound originals with `patch --fuzz=0`; all ten Python targets AST-parse. `STATIC-CHECK.json` and `patch-check02.txt` record the result. The first reconstruction fixture wrongly precreated three newly added paths as empty files, causing BSD patch to refuse their creation hunks. That setup error is retained in `patch-check.txt` and `reconstruction/`; the corrected fixture left new files absent, with the same patch and source bytes. This was not a product defect.

**Execution count: zero backend tests, zero API calls, zero database runs.** The four prepared methods were only AST-parsed. No worker, database, server, container, provider or network service was started by this review.

## F1 — P2: the fixed client can submit an affirmative-only body which this API rejects

The fixed client v3 `reportSubmission` guard permits submission whenever the affirmative control is true, including `content_text` consisting of spaces or newlines. It preserves those bytes in its request. In contrast, iteration-05 `api/app.py:163–168` permits a body with no visible text only when the affirmative flag is true **and `content_text == ''`**. `receipt_intake.py:65–70` repeats the exact-empty requirement through `_allow_empty`.

Thus the client permits the member to enter a space, select the affirmative emergency control and submit; the new API model refuses that body before receipt acceptance. The existing client classifies non-success responses as uncertainty, retains the exact request and offers retry. That retry repeats the rejected bytes. This is a coherent-input-boundary defect in the proposed combined member journey, not evidence of a lost accepted receipt. Existing immediate guidance still renders, and an explicit separate report remains available.

Choose one consistent affirmative-only boundary across the client, API and shared producer, preserving the agreed meaning of an affirmative request and the request comparison contract. Do not silently rewrite a previously accepted request or introduce a new policy restriction in the client. The proposed real-route method `probe_affirmative_whitespace.py::AffirmativeWhitespace.test_affirmative_input_allowed_by_fixed_client_has_a_receipt` records empty/space/newline/visible controls before asserting. It is **prepared, not executed**. SHA-256: `3a7e002a5bc72c0c3c33003cabd9fdbd6e1b5b1cbde2cdb8cb06265dda4dc122`.

## H1 — actual ground subject is not visibly retained through the pending fold boundary

Iteration-05 `record_ground` actually inserts `redirect.engaged` into staging and retains its returned staging ID. `guard_receipt_event` checks the initial staged row's card against the receipt's then-current original card. But the same guard runs only on INSERT; its final `events` branch checks the actor, payload and `fold_staging_id`, without checking the card subject. `check_ground_complete` likewise verifies the staged tenant, ID, literal and payload, without card association (`prospective/receipt_engagement.sql:462–481`, `:505–540`).

The selected inherited `0128_fold_outcomes_keep_their_actual_source.sql` allows changes to a pending staging row before its outcome exists. An application-role update of only `event_staging.card_id`, followed by the real fold, therefore appears able to preserve the exact ground and fold-source IDs while publishing the new event under an unrelated same-tenant card. This matters because the event envelope would assert a different case association from the actual receipt-time decision. A check against the receipt's *current* card is not a sufficient proposed cure: a legitimate pre-card decision must retain its original NULL subject even after later admission.

The pending test is a falsifiable question, not a runtime claim. `probe_subject_association.py` contains three methods: unrelated-card mutation followed by actual fold; untouched NULL-subject fold and current-work control; and changed-payload rejection control. SHA-256 `7b481e8d0eef5cd7a9bfad03bb4a7cc7f66fdbf982fc6e24e359f0b6c243c94e`. A confirmed wrong-card sealed event would require refusal and a separately frozen cure. If another guard already rejects the mutation or fold, the capture should close this hypothesis rather than preserve a speculative finding.

## What the source supports, within this first unit

- Acceptance uses an idle autocommit connection and an owned tenant transaction. Receipt, actual existing raw source, positive grounds and initial work are written before the later admission transaction. A fallback response after admission failure is reached only after acceptance committed; it does not claim that admission had no effects.
- The optional adapter UUID is scoped to tenant and channel, serialized before lookup, and compared against normalized accepted external input in the existing source. Changed input refuses; a normalizer mismatch, raw mutation or unavailable comparison does not authorize a replacement. Different keys remain distinct submissions. This is not real provider-message authentication.
- New receipt/ground/engagement metadata and new ground event payloads contain opaque identities, versions, clocks and bounded routing references, not duplicated raw narrative or contact details. Existing `report.received` content commitment and actor behavior are inherited; this review does not establish complete source minimization or protected access for every old reader.
- The new generation is separately fenced from historical render/contact/confirmation paths and terminal moves. Current work remains open, with an explicit unconfigured-owner possibility. That does not establish a human's acceptance, actual contact, delivery, comprehension or resolution.

These are source findings, not substituted green-test claims. Actual transaction rollback, source transfer, lock schedules, race outcomes and restart behavior remain unexecuted in this review.

## Wording and authority

The new machine codes `receipt_unavailable`, `receipt_input_unavailable` and `receipt_input_mismatch` are bounded refusal/status diagnostics. The owned-transaction, READ COMMITTED, routing-format and missing-source errors describe concrete preconditions. They are routine factual diagnostics when those conditions actually hold; no founder authorship or enacted D10 guard is claimed. F1 means the member-facing validation sentence does not by itself explain the narrower exact-empty rule.

The new SMS admission-unavailable sentence and receipt wording are outward member copy, so this review does not ratify them through the neutral-label delegation. Their intended assertion is receipt acceptance, not a person having read or accepted responsibility. The exact prospective R3 literals, schema safeguards and actor policy remain reserved for their required enactment. The user-selected D4/Q8 directions govern over historical pending labels; no policy decision is reopened here.

## Remaining boundary and next verification

The scope is initial receipt-time web/SMS production and retention. Actual qualified U1 and late-result consumption, new post-confirmation engagements, complete protected access and support, human contact/recovery, automatic standing handoff, merge/current-authority integration and durable client navigation recovery remain owed. The historical migration fixture would not establish the current gapless/P0 or managed deployment sequence. Q11/Q12 are deferred, Q13 remains unanswered, and parked packages are untouched.

The next useful execution is exactly the four prepared methods against the frozen iteration-05 import map plus its named historical migrations, using a separately authorized exclusive fixture. No whole maker suite or provider exercise is needed to settle F1/H1. Preserve this source record and append the actual result; do not promote it to an oracle, door, landing, activation or full R3 verdict.
