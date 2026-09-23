# Quarantine reviewed re-admission — frozen server candidate

15 September 2026. **T0, off-cliff, delegated exchange-only maker work. Awaiting two maker-distinct independent reviews.** This packet implements the root-adopted protocol in candidate files; it is not an approving review, guard enactment, deployment, landing or full R6 qualification. No product, canon, Git, schema, grant, secret or parked-package change was made.

## Exact subject

| Artifact | SHA-256 |
|---|---|
| Parent `PROTOCOL-PROPOSAL.md` | `c5381b256158fe0b3913611e2201084700341293c9f665ec3defddecccde7539` |
| Parent `evidence-manifest.json` | `76e5b851e035c3a2b15851bf38557b9429e8b906c80f886419cec02d04de5c1b` |
| Exact 31-source Holds server dependency manifest | `e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2` |
| `source-manifest.json` — 35 composed targets | `b9f91e501fe8857ebaff52de5eaf50f85c402805181e6b28edfbb6e349f39dfd` |
| `own-delta.patch` — five targets over dependency/actual originals | `c29eee3cf2d3937785ae6d4bb44ccf6caec66281481b60a7373b72a5ad1b42ba` |
| `candidate.patch` — 35 cumulative targets against actual originals | `fa55a7606ae27fbd0d703cbab4f864a61c5fe8b1dfe3ae61a50fa4b449f94c01` |
| `reconstruction.json` | `f7ea3fb8135a43f3def0ae9aca2649aab5699491b1c6f02aad2bcde70500c78e` |
| `verification.json` | `fd04de25698e934f93e1b5275704c5bd7033e89a2bfd5fdf4549360872e7b86a` |

Own runtime: `console_api.py` **72b43ed46bdebdef676c8a03b0dade97fae05896b63a863d3a38c1f57ab15301**; new `console/quarantine_review.py` **4f75757708fa4b3328101f095e67d53ea0b0da17109fb18524bbe814525e6d93**; `intake/damper.py` **cf2f76e937548cada9267d86a95efddb243d5f38509105a0c546968c4d712638**. The two own test targets and every inherited candidate/original hash are enumerated in the manifest. Only API overlaps the supplied 31 targets; its other 30 candidate files are exact dependencies. The optional migration in the cumulative patch is inherited 0125, not a Quarantine migration.

Both patches were actually applied with `patch -p1 --fuzz=0 --batch --forward` to finite owned reconstructions. Every resulting target hash matches; neither run used offsets. `freeze.py` verifies the 31 dependency sources, their actual originals and the 14 named public inputs before generating this packet. `verification.json` binds each run's full input inventory, including its exact 125-migration fixture, and the historical test versions. All 34 composed Python targets compile without executing them. `freeze.py` is a one-time generator whose existing reconstruction directories deliberately prevent a silent rerun; `verify_evidence.py` checks the final evidence without a service.

## Behavior and causal boundary

The new authenticated preparation route returns only the existing eight-field Quarantine projection, the exact five-field witnessed actor, raw and Python-stripped reason, and an opaque domain-separated HMAC. Hidden staging payload/metadata, original reason/time/reconciliation, logical target/campus and current ADMISSION/BURST/TRIPWIRE_VERSION inputs are bound privately. Preparation never calls intake or reserves capacity. `paged_at`, unrelated rows and transient queue pressure do not invent stale-review refusals.

Final requires the commitment; the legacy reason-only HTTP bypass now returns 422. One outer transaction owns row lock, locked actor/tenant display, exact-cookie authentication, HMAC verification, existing performer, its opportunistic drain, actual result verification and final same-cookie/full-actor/key check. The inner performer savepoint rolls back before the route reauthenticates an exceptional result; private post-wait diagnostics cannot bypass current authentication. No consequential retry is added.

Admitted verification checks the actual reconciled row, report/card/campus and re-entry values, then the **exact `quarantine.readmitted` INSERT RETURNING** staging id and complete expected payload. There is no latest-event lookup. Overflow verification checks the actual returned overflow row and payload; receipt must be `None`. Neither private payload nor receipt is exported. Malformed/contradictory producer output causes a generic server failure and outer rollback. All business/receipt reads precede the last authentication check. The result uses canonical target/destination UUIDs and the actual database timestamp spelling with microseconds preserved. Configured WhoAmI actor spelling remains exact; the performer receives canonical logical tenant spelling for its existing channel advisory key.

The direct performer retains its default dictionary result and existing re-entry/CAS/intake semantics. Only explicit `with_record=True` adds the private tuple receipt. Caller-owned non-autocommit connections still refuse. The prior explanation claiming savepoint rollback could leave a reconciled row behind was false; the replacement states the actual nested-transaction ownership. Original API docstrings and performer bytes remain in `originals/`; no historical evidence was rewritten.

Root questioned whether Python-stripped actor attribution could differ from raw WhoAmI. The existing 0092 constraint is `handle ~ '^[!-~]{1,64}$'`; current migrated PostgreSQL rejected leading/trailing space, NBSP, ideographic space and tab. Thus every currently admitted persisted handle is unchanged by Python strip. Login's length bound alone would not prove that restriction. No new actor normalization or schema restriction was introduced.

## Actual qualification and preserved failures

| Run | Result | Bound scope |
|---|---|---|
| `baseline-owned.txt` | **2 failures**, expected, 18.831 s | Exact 31-source predecessor: preparation 404 and reason-only final 200 refute the two new requirements. |
| `first-owned.txt` | **37 pass**, 39.132 s | 12 initial new methods plus all 25 maintained Quarantine methods. |
| `final-own.txt` | **21 pass**, 20.577 s | Expanded own cases on the same three runtime bytes. |
| `final-targeted.txt` | **3 pass**, 16.387 s | Strengthened shared-channel/backlog case; new cross-target and current handle-constraint cases. |

There are **23 distinct final own methods and 25 maintained methods**, qualified across the three successful runs, not a single 48-test invocation. `verification.json` maps each final method to its successful run and checks AST identity for the 20 unchanged methods whose evidence is the expanded run. The compatibility test's only edit is its `_readmit` helper obtaining the required review before final; unavailable/invalid preparations return their actual refusal. No existing assertion or test method was removed. Its entire original is preserved.

**Progress-count correction:** early commentary called the first selection “13 new + 24 existing” and the expanded selection “22”. Those descriptions were wrong. AST inventories and the preserved logs establish 12 + 25 = 37 and then 21. This paragraph corrects the narration; no run/log/result was changed to fit it. Final additions bring the own inventory to 23.

Meaningful witnessed schedules include actual row/operator/tenant/channel/reversal-literal FK lock waits followed by real signed-token expiry; disabled seat before a post-wait private conflict; key rotation after channel wait; two finals on one row; rollback of the first contender before a separately current success; and two different quarantines on a blocked shared channel with an actual older overflow. The latter commits three reports, two reversal events and drains the older queue item without a lock cycle in that schedule. A measured post-drain receipt-verification failure observes two uncommitted reports, no remaining overflow and an exact receipt, then verifies restoration of the complete business snapshot. No universal deadlock-proof claim follows from finite schedules.

Other checks cover unchanged public projection with changed private commitment; full raw/recorded reason and visible/microsecond/policy/actor changes; no side effects from preparation with a backlog; actual cap overflow without a reversal event; raw Unicode/BOM/Python-strip/2,000-character boundaries; cross-target, absent and cross-campus refusal; actual uppercase path/configured tenant identity; malformed result/receipt rollback; and existing provenance, lexicon, privacy, cap, fold and no-reversal witnesses.

Execution used existing Python **3.12.14** and image **sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a**, without installation or image pull. Every fixture checked assigned worker **4310** absent, checked localhost **9811**, then created only `spine-intake-test-pg-4310` with label `libration.candidate=quarantine-review-server-2026-09-15-4310`, 1 GiB/2 CPU/256 PID caps and `127.0.0.1:9811:5432`. Each creation was paired with label-checked removal including volumes, followed by actual absence verification. The initial `baseline-sandbox.txt` is a preserved Docker-inventory permission failure **before any fixture launch**, not a test or product failure. The separately authorized bounded Docker runs then completed; no fixture remains.

The runner reserves 4310 explicitly. Independent reviewers need their separately assigned worker/port in an owned runner; do not share an active fixture. No provider, account, real person-data, protected scanner, full oracle or browser was used here.

## Exact copy inventory for independent D10 classification

These are maker classification proposals; two independent truth/classification reviews and initial reserved enactment remain owed. No new consequential wording approval is inferred.

| Exact new or revised sentence | Proposed classification and predicate |
|---|---|
| “This review cannot be used for this re-admission. This attempt did not re-admit the report. Review it again before confirming.” | Routine refusal/recovery status for this attempt: fresh review/actor/key/policy comparison fails before effect or the outer transaction rolls all effects back. It does not say another actor did nothing or that the person was contacted. |
| “The recorded re-admission could not be verified.” | Internal technical diagnostic for actual result/receipt mismatch. It is raised as RuntimeError and is not exported as an application-detail refusal; the HTTP failure cannot establish a retryable client outcome. |
| “readmit_quarantined requires an AUTOCOMMIT connection; caller-owned non-autocommit connections are not supported” | Revised internal technical precondition, removing the false rollback explanation while preserving the existing restriction. The normal route owns an autocommit connection. |

Existing flat 404, session 401, plain-line/visible-reason 422 and source/shape/conflict 409 language is reused. Unrecognized malformed non-string source metadata gets the generic stale-review refusal instead of reflecting an arbitrary private object. The new preparation route can return the same safe existing intake-validation diagnostics; machine reason stays verbatim in the permitted projection. This packet changes no UI text or consequence, and does not approve the sibling client's wording.

## Remaining duties

The mandatory new HTTP review precondition is a **reserved safeguard candidate**, not an enacted guard/oracle change. This finite selection does not requalify all 31 inherited server targets, production roles or an entire deployment. Default READ COMMITTED is required; alternate transaction/constraint configurations are not a new supported mode. No browser/API composition has been run by this maker.

There is no durable operation identifier/result lookup or complete historical outer-review proof. HTTP loss after commit remains unknown to the client; an empty later queue is not this attempt's success. Admitted reversal is staged, not proven folded or sealed by the response. Overflow still has no reversal event; its returned row may later drain. Person-facing restoration messaging, that overflow proof debt, full R6/session/navigation durability, the remaining terminal/correction/legacy dependencies, and final guard/wording enactment remain separate obligations. This candidate grants no exception to any of them.
