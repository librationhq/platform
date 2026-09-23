# Independent source review — retention candidate 02 producer

2026-09-19 · Reviewer `/root/dispatch_db_runner`, maker of none of this retention candidate. T0/off-cliff source review of a prospective T2 cure. Only this report was authored. No target import, SQL execution, test run, Docker, dependency action, Git, product mutation, private or parked-package access occurred.

**PASS for finite producer qualification preparation.** No remaining material defect was established in the corrected producer by this static review. Candidate02 corrects candidate01's specific conflation of unresolved responsibility with an established, still-pending human act. This is neither an execution/readiness verdict nor acceptance of the combined retention system, and supplies no landing or recovery/discharge authority. Candidate01's refusal remains historical evidence.

## Exact evidence

Paths in this table are relative to `worker-ratified-owner/retention-candidate02/`.

| File | Verified SHA-256 |
|---|---|
| `ratify.py` | `80d372bd03f02376a95f19d6b8b142bcf97ba9628fb0301464fd02df649ddf9b` |
| `SOURCE-BINDINGS.json` | `0362a6cdfadd16b2ec677187ec11eea58209925ec129d95a506753abebb94536` |
| `README.md` | `be83fb7e2d10d58d65ae1d80d0b5ac5e480968342be79678c2a2d55560a22e5d` |
| `ratify.py.patch` | `b10cfc133aca9c17b4b7999098af10a26276941a27ead745f606f2929ee92b25` |
| `schema.sql` | `339a1c5985bf22a1f912cf3bec048a74da76945b82df6e9eff3709139983d8be` |
| `worker.py` | `f5a85230c595521376429b9f0fd7160ebb1fadc31c518cef5a559d99bc49641a` |

I read the complete changed producer, candidate02 README/bindings/patch, candidate schema, both previous source reviews including review two's superseding refusal, worker claim-read/owned-route/queue functions, public 0002/0116/0123, selected exact-origin 0128, canonical public fold, source-fence SQL/Python, visibility predicate and action-engine interface. All declared input/output hashes match. A stdlib-only AST comparison found only `ratify` changed; schema and worker are byte-identical to candidate01. The patch regenerates exactly. No target code was imported by that instrument.

Contract pins independently verified: public 0123 `77784553047889640c76c321754432958084be886f53de81dc4241c418958160`; selected `exchange/r3-receipt-engagement-2026-09-15/v2/files/db/migrations/0128_fold_outcomes_keep_their_actual_source.sql` `87f6fbd6dd29d14d6669a1462428f657d09cc8f549d4e27385ec4c517fe8c517`; public `packages/spine/store/fold.py` `3ab6394a391318d3392b8735e57cc48fd692a7f38fd9559a5a284f26497193f6`.

## Producer assessment

- **The previous refusal is addressed.** Public 0123's inserted literal note permits a null predecessor only while the earlier act is staged and not folded. The new query (`ratify.py:287–340`) requires an exact captured raw association, `folded=false`, no outcome, and a precisely shaped human actor before treating an unresolved source as such a predecessor. Terminal quarantine, erased pending evidence, unexplained folded state, mismatched evidence and any mixture containing one unclassifiable unresolved source refuse before `commit_action`. Neither an erased identity nor a quarantine becomes a new first act or a null-pointer justification.
- **Published evidence is distinct.** The latest event is selected by greatest `seq`; its exact tenant/source/card/literal witness-and-outcome binding and visible human actor are required. With no unresolved source it supplies the pointer, including after lawful raw deletion. A legacy null-origin event cannot silently acquire provenance. With a valid retained pending B after published A, C retains the null case; C does not falsely point back to A. The shared metadata predicate's unresolved responsibility remains intact.
- **Actor handling is bounded.** Pending `_actor` must contain exactly `type` and `ref`, with type `human`, a JSON string reference and the existing visibility predicate. Missing, blank, invisible, non-string, malformed and explicit-machine declarations refuse. The producer neither coerces a past reference nor imports a replacement actor. This is classification of a declared source fact, not authenticated human authority or revalidation of every historical claim/reason. Canonical fold intentionally records an explicit machine declaration faithfully; this producer's refusal to use it as a human predecessor does not change that fold policy.
- **Current act remains unchanged.** Existing current actor/reason/claim checks, legal-base selection, source-X-before-card ordering, card lock and action CAS remain. The new errors contain no predecessor actor reference or raw content. Refusal-handler/UI integration and the real caller-owned transaction still need qualification.

## Lock, snapshot and privilege assessment

The pending CTE locks the actual raw rows `FOR SHARE OF s`, ordered by immutable staging identity. Those locks live in the same owner transaction as the card decision and insertion. Selected 0128 takes conflicting `FOR UPDATE` ownership when binding an event/quarantine to that source; deletion, payload edits and completion updates also conflict. No new captured claim can enter behind the producer's source X through the selected capture interface. Stable witnesses and immutable events/outcomes do not need equivalent mutation locks.

That is a coherent lock design, not a demonstrated schedule. PostgreSQL documents that SHARE row locks conflict with updates/deletes and stronger row locks, and that locks survive until transaction end or rollback of their acquiring savepoint. [PostgreSQL explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html)

All classification components use one statement, but a locking READ COMMITTED query can follow a concurrently updated row after waiting while other reads retain the statement snapshot. I therefore do **not** accept a claim that every observation necessarily comes from one physical version. If publication/deletion wins before a pending lock, the query is designed to refuse through missing pending evidence or the unresolved-consistency check; that safe outcome needs a real paired schedule. Actor edits need an equally concrete recheck. [PostgreSQL transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html) The STABLE metadata function retains the caller statement's snapshot; it is not an independent fresh authorization read. [PostgreSQL function volatility](https://www.postgresql.org/docs/current/xfunc-volatility.html)

The producer now requires SELECT on raw `payload` and the other referenced columns, plus UPDATE privilege on at least one staging column for its row lock. Projecting only actor metadata does not narrow a column-level payload privilege. Candidate02 supplies no new grants or definer bypass; the eventual seated producer must receive and prove the intended rights explicitly. Worker metadata-reader privileges must remain separately assessed. [PostgreSQL SELECT privileges](https://www.postgresql.org/docs/current/sql-select.html)

## Runtime obligations

Use the exact selected schema and ordinary non-owner roles, preserve actual triggers, bound waits, and record blockers/committed outcomes rather than inferring concurrency from sleeps.

1. Drive first ratification, repeated valid pending ratification, exact published predecessor, and published A/pending B/fresh C. Assert exact literal/pointer/actor and unchanged original rows; C must not discharge B.
2. Drive retained and erased terminal quarantine, erased first pending source, erased B after A, folded-without-exact-outcome evidence, unbound legacy event, and mixed valid/invalid unresolved sources. Assert refusal, no current card/staging change, and surviving responsibility.
3. Exercise missing/null/false/empty/malformed actor shapes, extra keys, numeric references, blank/invisible references, explicit machine actors, and valid padded visible references. Include invalid latest published actors even when another valid pending source exists. Preserve accepted bytes.
4. Hold the producer after it acquires pending SHARE, then attempt exact publication, deletion and actor edit separately. Observe the real blocking relationship and both commit/rollback controls. Reverse each ordering so the producer's statement starts before the competing commit; it must refuse or classify current evidence honestly, never stage from stale actor/pending assumptions. Qualify savepoint rollback and lock release as well.
5. Publish exactly, complete the raw source atomically, then delete raw content through the separately permitted fixture operation. The next producer may point to the exact published sequence. An unmatched outcome, missing completion or terminal quarantine must not gain that result. A direct synthetic SQL publisher establishes only the selected SQL contract, not full fold integration.
6. Verify effective RLS/ACLs, insufficient payload/row-lock grants, cross/null tenant refusal, unknown coverage, invalidation ordering and no unauthorized witness/coverage writes. Preserve the earlier two reviews' schema rollback, identity-reuse, lock-order and all-staging compatibility schedules; this producer-only correction does not satisfy or replace them.

The unchanged worker still lacks an independent actor check at claim consumption. This report expressly leaves that known consumer defect unqualified; producer classification cannot confer human authority on an already published machine declaration. Full publisher integration, historical qualification, metadata purpose/clock/purge, operator recovery, and actual role seating remain unfinished. The founder's pending recovery/discharge direction remains unanswered and grants nothing here.

SOURCE REVIEW PASS — CORRECTED PRODUCER PREPARATION ONLY; NO EXECUTION OR LANDING VERDICT
