Parent save: complete returned text from independent reviewer5216, preserved verbatim below.

Independent reviewer 5216 — T2, off-cliff, report-only.

**The common core needs corrections before source clearance. Four P2 finding families are established below.** The unconditional NOT_READY barrier remains honest; I found no path to AC5-260 acceptance GREEN. Missing producers and unimplemented case bindings are disclosed unfinished scope, not findings by themselves.

Registered brief SHA256 matched:

```text
29917d53caab4c41a5ee141e8f6d44231976be9d2221ea8a4c1b6c1fadeaabd8
```

The six final pins for candidate source, tests, fixture, patch, manifest and report all matched. The fixture also compares byte-identical to 5201’s round4 candidate. Static JSON checks confirmed 260 unique fixed IDs, the complete bounded ID ranges, and allocation 100/100/20/20/20.

Constitution/Vision outputs:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

All source anchors below refer to maker5214’s candidate `evals/ac5_campaign.py`.

**F1 — P2: detected setup-peer inversions do not invalidate the run.**

`OperatorObservation.ingest`, lines 676–682, records an inversion under the displaced card. `_row260`, line 772, rejects only inversions keyed to that counted row’s card. `grade_run260`, lines 1002–1043, never rejects the remaining inversion map globally.

Consequently, a counted card incorrectly placed ahead of an older or higher-priority setup peer can retain `core_valid=True`: the inversion is keyed to the setup peer, which has no counted row to grade.

Falsifiable witness: in the otherwise positive synthetic run, add an older ordinary setup peer **after** counted O060 in O060’s snapshot. Preserve actual row order and update total. The observer records the peer’s inversion, but no counted row receives an ordering error. Frozen O060 explicitly requires the older peer first. O065’s older native-refusal peer exposes the same attribution issue.

Reject every relevant observed inversion, or explicitly attribute each inverted pair to its counted scenario. Preserve the actual order.

**F2 — P2: health witnesses can establish the wrong provider or an impossible chronology.**

At lines 879–888, onset health validation checks window contents but neither joins `health.provider_key` to the actual route nor requires that health observation precede B. The authored positive control omits that provider field entirely. Moving its health snapshot to time 100, after B and Q, introduces no corresponding error.

At lines 927–943, failed-probe restamp and competitor providers are compared only with each other, not with the routed provider/winning admission. Both can name another provider and still supply the claimed re-trip.

There is also a concrete negative-age escape: change H001’s positive-control `restamp.opened_t` from 3.6 to **100**, keeping restamp observation at 3.8 and denial at 3.9. The existing predicates still hold:

- 100 is after failed-call completion.
- Restamp observation precedes denial.
- `3.9 − 100 < 30`.

The missing nonnegative-age and stamp-versus-observation bounds allow an impossible future OPEN stamp to earn common-core credit.

Join all relevant health state to the routed provider and actual winning admission/outcome. Enforce conservative pre-B and re-trip/observation/denial chronology.

**F3 — P2: event identity and ownership validation is incomplete.**

The duplicate-ID registry at lines 988–992 covers `evidence` only. Operator snapshots require a nonempty ID at lines 644–647 but have no uniqueness check. Giving every snapshot the same ID and updating each row’s `q_id` accordingly encounters no duplicate-event detector.

The global evidence ownership check at lines 993–1001 checks run and case membership, but not the case’s report/card tuple. Referenced events receive stronger joins through `event()`, while whole-report enumeration at lines 851–856 covers only six kinds.

Falsifiable witness: append a fresh-ID, clock-valid `typed_result` carrying an existing case/run but an unrelated report/card. Leave it unreferenced. No ownership or enumeration check rejects it. This contradicts the report/register’s claim that orphan evidence and event identities are comprehensively checked.

Validate ownership for every retained event and unique snapshot identity. Check producer call identity across reports within each run as well; its present uniqueness check is local to one row.

**F4 — P2: structural U5 completeness trusts the asserted visitation boolean.**

Lines 789–801 determine the required structural count entirely from `conclusion.entered_round2`. They do not reconcile that boolean with actual round-two admissions/calls.

Falsifiable witness: for positive-control O001, retain its actual U2 call, set `entered_round2=False`, remove its structural event, and clear `structural_ids`. The local count and whole-report structural enumeration both agree with zero, so this contradiction is not detected.

MAIN `pipeline.py:1675–1728` establishes that reaching actual U2 dispatch traverses the round-two iteration containing the structural U5 skip. Reconcile visitation/counts with actual DAG evidence; an asserted boolean must not erase the required seal.

**What is sound within this static scope**

Fixed denominators and fixture freeze checks are independent of observed length. Mandatory/supporting statistics remain separate; nearest-rank p95, individual maximum, finite nonnegative timing checks and explicit invalid histogram representation are present. Missing realization fails closed. Three-run grading requires three distinct run identities and the same freeze without pooling.

The rank expression matches the inspected SQL, and the observer compares earlier/later peers and stable ties without sorting its input. O025–27 compare actual `slot.done_at` records rather than collection order. Actual producers, typed-result provenance and all remaining semantic bindings still require implementation and qualification.

**Tests and next qualification**

I read all sixteen new tests statically. Their detector-specific assertions generally provide useful causal checks. The four finding families above are not covered. A text comparison against exact I confirmed that inherited test content and assertions remain unchanged; only blank lines precede the added class.

5211’s next bounded execution should qualify the positive common-core/NOT_READY control and add failure-first witnesses for these four families. Assert each specific detector reason, not merely RED or NOT_READY. Preserve the failing results, apply independently reviewed corrections, then rerun the targeted pure class and relevant preserved diagnostic tests.

This would qualify the common core only. Protocol/UI/clock producers, lawful action and pagination evidence, whole-app resource/network/cadence controls, complete fixture bindings, runtime integration and three counted runs remain unproved.

I read both authored Python candidates and exact inherited I versions, maker brief/report/manifest/register draft, 5198’s report, round4 design/delta, saved 5205 review, and targeted permitted SQL/pipeline/health/UI source sections. I did not perform a fresh whole-population semantic review or whole-product audit. The separate-report competitor schema also still needs explicit integration treatment: the current generic `event()` join forces its witness onto the counted report/card.

No project imports, helpers, tests, runtime, network, Docker, installations, source edits, commits, publication, protected reads or subagents were used. All execution remains UNRUN.

Recorded stop: bounded static review complete; corrections and 5211’s qualified checks are next. **No acceptance signature.**
