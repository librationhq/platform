# Independent source review — Q5 evidence candidate01

2026-09-23. Reviewer: `/root/spend_outcome_review`. I authored none of this
candidate's source, schema, interface or draft tests. This is static source
review, not a database/runtime result or a review of my own whole-pass tests.

**Verdict: REFUSED for integrated qualification.** Three concrete P1 defects
must be corrected in a preserved successor. The disclosed absent runner-use
producer, worker/queue integration and human delivery workflow are separate
unfinished work, not concealed defects charged to this source unit.

## Exact basis and method

- `BINDINGS-v1.json`: `51ececd9dd8300466366065f1588b929188c495eb167853a3b4807895ad41cb8`.
- `candidate01/evidence.py`: `e764c13fb42fa2108ac9ea78c927cab343760c4d1e50df90cb0d472fa8aaff70`.
- `candidate01/schema.sql`: `4ff6ca046ccdd4fa7103df9a59070a47d9118e63095bb0c6cc8ae6f128064422`.
- Whole-pass source basis: `BINDINGS-v6.json`, `89adc943c52af140583eb5720050e2b3cfb3eb8242aa8a828393068d5880fd5d`.
- Ratified twelve-clause text: `exchange/qualification-outcome-amendment-2026-09-14/AMENDMENT-CANDIDATE.md`,
  `9968ea755940f834fcc76e04eadcb82899f4bd7e19a4931ccf01e6bc5f873676`.
  Its historical proposed-text heading does not negate the founder's explicit
  ratification in this session. Clauses 4–8 and 10–12 govern this review.

I read the complete source/schema, INTERFACE, STATUS-v1, draft tests/plan and
the amendment. I followed relevant selected attempt, completion, acceptance,
pass-basis, fold-receipt and SQL guards rather than assuming their behavior.
Standard-library SHA-256 inspection verified all nine direct structured binding
references; AST parsing checked the two Python files without importing them.
No target import, SQL parser/server, test, Docker, provider or Git operation
was executed. No source or frozen binding was edited.

## P1 F1 — Known model decline disappears when projection is absent

At `candidate01/schema.sql:88`, the terminal cause mapping omits
`model_declined_valid`. A missing stage-result row is marked unresolved, but
the known decline contributes neither `low_confidence` nor its degraded step;
for U1 it also leaves the evidenced gate unknown.

This is not an unknown-positive interpretation question. Selected
`candidate06/composition.py:504` emits that terminal outcome only for the
closed model-declinable vocabulary, and the selected contracts define that
vocabulary as exactly `{'low_confidence'}`. The completed attempt establishes
the decline even if result persistence fails. Clause 7 requires the union of
evidenced stage and attempt facts, counting each degraded logical step once.
Dropping this known fact can undercount degradation and change the guarded
queue verdict. Keeping the attempt unresolved does not supply the missing fact.

Required correction: derive the bounded decline cause and degraded step from
that actual terminal outcome, including the corresponding known U1 gate,
while retaining unresolved accepted-use/qualification status. Do not turn it
into an accepted result, fabricate output or manufacture qualification loss.
Falsifiable witness: use a genuine valid model-decline terminal whose projection
fails; read and retain queue basis with no ai_run projection and verify the
decline, one degraded step, exact attempt/settlement and unresolved status.
Keep completed-positive-without-projection unknown as its separate control.

## P1 F2 — Publication can commit after its source was deleted before birth completes

`publish_fictional_attempt_observation` inserts the source and retained
association at `candidate01/schema.sql:200–204`. Its source guard listens only
to INSERT/UPDATE (`:249`). The deferred constraint (`:253–265`) checks only
that an association exists; it does not check that the raw source survived or
that an exact sealed/quarantined outcome replaced it.

The selected ordinary attempt fixture role already has DELETE on staging.
It can publish an observation, delete that exact pending source in the same
transaction, and satisfy the new deferred association check. Existing result
source deletion guards do not protect this untagged observation event. The
publication association then suppresses the anti-join; exact publication retry
returns it without rebuilding the source; FoldBinding reports unavailable.
The raw event never survives a committed pending/foldable state. Later cleanup
after a valid retained outcome is a different case.

Required correction: reciprocal assembly/source survival and deletion guards
must require the exact pending source or its valid retained sealed/quarantined
receipt. Preserve source identity and allow legitimate later cleanup, without
minting another UUID or misrepresenting unavailable receipt as delivered.
Falsifiable witnesses: same-transaction publish/delete must refuse; rollback
must leave the original observation discoverable; valid pending then real fold
or quarantine must permit the prescribed cleanup; exact retry after that cleanup
must use the original publication and existing FoldBinding outcome. Test unknown
COMMIT with those same identities. This finding does not claim human delivery
already exists or that a publication row alone could establish delivery.

## P1 F3 — Same-pass run membership is mistaken for validated stage provenance

The run loop at `candidate01/schema.sql:50–69` accepts every same-pass ai_runs
row as authoritative gate/cause evidence without validating reciprocal
inference_stage_results, attempt, terminal and reserved run identities. Sharing
`understanding_pass_id` does not establish qualified or nonpositive stage
authority. The selected ordinary fixture runner inherits existing application
run-writing capability; `guard_understanding_run` validates source/pass ancestry
but permits a NULL result_acceptance_id, and the result-member guards deliberately
skip that legacy NULL case.

Consequently an unassociated same-pass U1 row can manufacture a gate/cause
through the privileged basis builder even though it was never a validated stage
result. The U5 exception is similarly incomplete: three fields at `:60–61`
exclude a row as structural, while the existing whole-pass structural contract
also requires exact output, no usage/accepted-result identity and an actual
properly attributed staged/sealed event. A malformed U5 row can be silently
excluded by this reader. The candidate's ordinary-write prohibition on the new
basis table does not repair these weaker upstream provenance checks.

Required correction: historical immutable membership validation for called
steps and the exact historical structural U5 witness. Do not reuse the full
current-use guard: that would incorrectly make retained evidence depend on
current qualification, current head, source freshness or human-owned state.
Falsifiable witnesses: an ordinary correctly scoped same-pass unassociated U1
row cannot supply a gate; malformed/no-event/usage-bearing U5 cannot claim the
structural exclusion; a genuine result and genuine structural U5 remain readable
after withdrawal, supersession, human takeover and legitimate raw cleanup.

The maker independently acknowledged all three findings during this review and
agreed that candidate01 should remain preserved/refused. That acknowledgment is
corroborating discussion, not a substitute for the source evidence above.

## What the candidate gets right, and what remains unestablished

The source preserves unknown U1 separately from the original recorded boolean
gate. A valid terminal without projection remains visibly unresolved rather than
inventing qualification failure. Actual terminal refusal/transport facts are
unioned independently of projection; the reader does not consult live health or
qualification. Causes and degraded logical steps are deduplicated. Breaker-open
derivation uses the immutable admission decision, not a false health sample.

The publication interface derives content from a validated original observation,
not a supplied event body. The original observation UUID is the staging UUID;
it is correctly distinct from the fold's event UUID. Fixed actor/literal,
bounded typed facts/cursors, same-attempt links, RLS, exact session-owned
fictional scope, source admission, READ COMMITTED and explicit production
refusals are present. Insert/update identity-reuse and direct-fold guards are
useful. FoldBinding is the existing outcome mechanism, not a duplicate receipt
registry. The listing has a finite 1–100 result bound and uses an anti-join
instead of a permanently advancing UUID watermark. A poison row can still
starve later rows unless the separately owned worker implements the documented
fair scan/error handling; no such worker was silently assumed here.

The new deferred basis requirement applies to every newly inserted conclusion.
It deliberately demands root's same-transaction integration and cannot be
inserted into a previously frozen recipe, or a production schema, as if it were
already compatible. Existing historical conclusions are not backfilled. The
candidate still needs the separately evidenced use-refusal producer, shared
queue reading, publication integration, exact human duty/acknowledgment/retry
path and corresponding receipt/privacy protections. Those disclosed gaps remain
essential acceptance work under clauses 8 and 12.

After preserved source cures, review the exact successor and prepare actual
PostgreSQL/worker/fold witnesses for the three findings plus wrong tenant/scope/
role, same-ID conflict, rollback/acknowledgment loss, refusal union, original gate,
terminal-without-projection, historical access and cleanup. Static shape/hash
checks establish no SQL syntax success, runtime safety, human delivery, complete
Q5 implementation, production qualification or platform completion.

REFUSED FOR INTEGRATED QUALIFICATION
