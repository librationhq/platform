# Independent review three — overflow classification v2

2026-09-15. Reviewer: `/root/overflow_v2_independent`. Report-only;
T0/off-cliff. The cumulative candidate makers are `r6_combined_review_two`
(classification runtime) and `holds_independent_review_two` (v2 caller/tests).
I authored none of the candidate. I did not read peer reports or probe bodies.

**Bounded verdict: PASS for the frozen cumulative three-target candidate over
common61. No actionable P0–P3 defect was established by this review.** This is
an independent source/behavior/copy-classification review, not a production
privilege approval, full-platform qualification, or landing authorization.

## Identity and reconstruction

The supplied identities match actual SHA-256 calculations:

| Input | SHA-256 |
| --- | --- |
| README | `bbbc82280b80f1426614f5b1b2f71338e655a4374fbf8a498aa29384b5840de1` |
| source manifest | `f120e061f59df308751fce696b51697b28d7891c142fc43f671c3c919efeacec` |
| cumulative patch | `4b0d6b9baa623df462cb4097b7f1571a751bf3a35e850b8d0ffbc6d5d52f9713` |
| maker evidence manifest | `6f8d8c2540716256b6622e77223d2b368b7028350e904a279b83dd315b74a4f6` |

I verified all 62 selected source hashes and compiled 59 Python sources in
memory. Comparing the selected hashes with common61 identifies exactly
`packages/spine/intake/damper.py`, `packages/spine/console/quarantine_review.py`,
and `packages/spine/tests/test_overflow_error_classification.py` as the
cumulative changes. An independently created reconstruction from the named
common61 sources, applying `cumulative.patch` with `--fuzz=0`, matches all three
candidate bytes. The patch emitted no offset, fuzz, failure, or stderr. All 35
files in the maker evidence manifest's `files` mapping match. The prior
seven-method classification test file remains an exact byte prefix of the new
file. These results are in `run02/source-verification.json`.

Source review covered the README, cumulative deltas, changed source behavior,
and the relevant finite manifest dependencies: selected Quarantine API routes,
review/receipt preparation, the existing intake performer, worker retry loop,
Quarantine projection, tenant transaction layer, and reusable test fixtures.
The runtime source selection and actual imported repository inputs are retained
in `run02/runtime-sources.json` and `run02/inputs.json`.

## Executed evidence

`run02/tests.txt` records **18 tests passed in 69.426 s**; the runner including
cleanup took 69.558 s. There were zero failures, errors, or skips.

| Evidence class | Count and meaning |
| --- | --- |
| Ordinary module discovery | 10 unique methods, equal to the methods declared in this source; no foreign TestCase duplication |
| Ordinary methods I executed | All 10: seven inherited classification tests plus three v2 caller tests |
| Newly authored independent probes | 8, in `review_run.py`; no peer probe bodies used |
| Maker's separate selected run | 24 unique ordinary methods; its hashed results and log say 24 pass, 0 failures/errors/skips; I did not rerun its additional 14 selected compatibility methods |

The eight independent probes establish the following measured boundaries:

1. Revoking overflow DELETE makes the real nonowner drain fail with
   `InsufficientPrivilege` after intake is attempted. The full snapshot remains
   unchanged; restoring the disposable fixture grant permits exactly one
   report and one received event, and another drain is empty.
2. Revoking quarantine INSERT for explicitly invalid input preserves the
   malformed original and its good neighbor unchanged. Restoring that grant
   permits one quarantine containing the exact original payload and one
   neighboring admission. A further drain is empty.
3. A first neighbor actually completes the performer, then a second performer
   raises an unknown `RuntimeError`. The caller-owned transaction restores the
   entire before-state, including the first neighbor. Removing the fault
   admits the two queued reports once each.
4. New-submission reporter values `False`, `0`, empty list/object, and a list
   containing a fictional marker raise `InvalidIntakePayload` before any
   connection method is called.
5. A malformed stored reporter gives an unauthenticated request 401, an
   authenticated missing target 404, and a current authenticated request 409
   with exactly the fixed reporter diagnostic. The marker is absent and state
   remains unchanged.
6. A preparation request is observed waiting on the actual quarantine row
   lock. Expiring its signed session before releasing the lock produces 401,
   with neither the reporter diagnostic nor fictional private marker exposed,
   and no state changes.
7. Changing a previously reviewed lawful reporter to a malformed false value
   refuses final confirmation before `submit_report` can run. The fixed 409
   detail is truthful about the current input. Repair and a current review
   admit once; repeated confirmation refuses.
8. Malformed non-string channel or tier together with malformed reporter data
   retains the generic review refusal. It reveals neither marker nor reporter
   diagnostic and makes no changes.

The ordinary tests separately exercise real destination INSERT refusal,
post-insert SQL schema/function/arithmetic/constraint errors, statement
cancellation, unknown and retryable Python/driver failures, malformed-input
quarantine and neighbor progress, legacy ISO-week occurrence normalization,
worker retry classification, falsey reporter rejection, lawful anonymous and
visible-string behavior, and private commitment invalidation/recovery.

All **290 bound inputs remained unchanged**, with no unbound repository Python
import. Python was the assigned 3.12.14 executable. The assigned worker was
`spine-intake-test-pg-4319` at loopback 9820 with exact cached image
`sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`.
Preflight checked name absence, free loopback port, and exact image. The
inspected finite environment imposed no-pull, 1 GiB, 2 CPUs, and 256 PIDs. Each
of four fixture lifecycles used my exclusive label
`overflow-independent-three-20260915-4319-4fdce2`; each removal verified that
label and removed its own volumes. Final worker absence is recorded.

The first attempt stopped before tests/container creation because the sandbox
could not access the Docker socket. `run01` preserves the source verification,
original runner snapshot, and actual failure description. Escalation allowed
the same authorized bounded work in `run02`. The first attempt is a transport
failure, not a candidate regression, and was not discarded.

## Correctness and caller consistency

The cumulative change makes a known input-contract failure an explicit type.
The current finite source raises that type in the validator and queued-payload
shape checks; engine, permission, and unknown performer errors escape the row
transaction. The worker's existing retry/backoff tuple remains a separate
question. The SQL and permission witnesses support that separation without
pretending every unknown error is transient or every possible malformed input
is recognized.

Queued fields are validated before the performer. Occurrence normalization
changes only the arguments sent onward; the original JSON remains available
for quarantine. The new reporter rule prevents accidental falsey-to-anonymous
coercion for non-string values while preserving the existing lawful string and
null normalization.

The v2 one-line caller cure at `quarantine_review.py:59` supplies the same full
effective payload to the same validator. Validation therefore precedes creating
a review artifact and also participates in current final review/receipt
verification. The non-string channel/tier guard still precedes it. The private
payload remains in the binding, without appearing in public review/result
projections. Preparation neither admits nor reserves capacity.

## Exact diagnostic classification and truthfulness

**Specific exposure reviewed:** `reporter_ref must be a string or None`, as
the sole `detail` value of the preparation HTTP 409. The same validator text
already reaches final confirmation; v2 reaches it earlier, before offering an
unusable review. It is a fixed field/type explanation, not a formatting of the
stored value. Its predicate at `damper.py:441–442` is exactly non-null and
non-string. Here `None` names the Python contract's null value. The message
does not claim successful admission, anonymity, a privacy guarantee, human
attention, or a different approval authority.

I classify this specific added surface as a **delegated neutral explanation
of an existing measured implementation limit**, under the user-supplied D10
delegation and the public
`~/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md`, Boundary
lines 38–48 and Related line 66. That classification rests on the exact text,
fixed predicate, unchanged operator/authentication boundary, and measured
absence of payload values. It is not a blanket entitlement to expose internal
diagnostics. The initial reserved wording/guard enactment remains reserved;
this review neither changes that safeguard nor attributes maker wording to
founder ratification.

The cumulative classifier also yields the existing recorded-reason template
with the new token: `undrainable intake_overflow row: InvalidIntakePayload`.
The open Quarantine read carries recorded reasons unchanged. For the measured
validator-rejected inputs, this is a truthful, content-free classification of
the current contract failure, likewise an ordinary technical explanation. It
is not applied to the measured SQL, permission, cancellation, or unknown faults.
The text creates no new recipient instruction or policy promise.

## Limits and stop

The 127 historical migration aliases are intentional fixture inputs, not a
current-migration qualification. The overflow DELETE grant is explicitly
counterfactual and remains confined to disposable tests; the existing production
role still refuses that operation. Legacy Quarantine HTTP fixtures do not
qualify an owner/RLS journey. This review does not establish real pooler,
retention/shred, full Quarantine, full intake, or broad platform readiness.
The unchanged source-based `readmittable` projection and a successful
preparation remain distinct from a guarantee of final admission.

No full scanner, full oracle, checker suite, product/canon edit, Git/index/ref
change, remote/provider/account action, pull, install, spend, or protected
build-package access occurred. My authoring is confined to this reviewer
directory and uses fictional data. No further firing is armed: this bounded
review is complete, the worker is absent, and the report returns to root for
composition.
