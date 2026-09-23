# Member admission for appeal mutations

The prospective member-session module now provides `member_for_action` for a
short mutation in an explicitly owned tenant transaction. It resolves the real
bearer, locks the member before its exact session, and checks revocation and
expiry after any lock waits. Earlier revocation or membership disablement causes
refusal; a later conflicting update waits while the admission locks remain held.
Identity remains distinct from permission to act on an appeal or view its content.

The caller must invoke this immediately before local writes. Expiry is checked at
admission, not frozen through commit. Containing-savepoint rollback releases the
locks: discard the admission and call again before further action. Successful
savepoint release preserves them until the outer transaction ends. Candidate01's
broader lock-lifetime wording and its review finding are preserved; candidate02
corrects that contract without changing the executable helper.

Actual verification on 2026-09-16 passed **30/30 tests**, with no failures, errors
or skips: 17 unchanged session API regressions and 13 independent PostgreSQL
admission cases. The new cases use observed database blockers for controlled
revocation/disable orderings and the database clock for expiry. They also exercise
both savepoint outcomes, transaction ownership, no hidden commit, independent
member/session progress, and the unchanged nonlocking snapshot reader. These are
controlled schedules, not simultaneous stress or proof that future callers comply.

[The transcript](dbtest01/tests.txt) ran in 6.991 seconds; total rehearsal time was
11.255 seconds. All 23 bound inputs stayed exact, with 11 loaded modules and five
SQL setup files. The child was reaped, worker 4335 on localhost:9836 removed, and
scratch cleaned. The terminal retained an existing Starlette/httpx TestClient
deprecation warning; no dependency was installed or changed.

Two independent [source reviews](review-one/SOURCE-REVIEW.md) and the
[complete runtime review](review-two/RUNTIME-REVIEW.md) found no remaining issue
within this scope. The fixture's narrow UPDATE(member_id) grant enables row locks;
the identity trigger refuses actual key changes. This does not qualify production
role grants, current full migrations, institutional identity or deployment.

Existing routes have not been switched to the new helper; the appeal service must
compose it with current object/case authorization, protected references, durable
responsibility and event staging. The full appeal workflow, departed-member door,
escalation/paging integration, production timeouts and scale remain unfinished.
All work stays in exchange; no landing, oracle, parked package or activation was
advanced. [The appeal assessment](../assessment/REPORT.md),
[authorization findings](../authorization-review/REPORT.md) and
[escalation findings](../escalation-review/REPORT.md) define the next integration
constraints, not completed capabilities.

The [independent execution audit](review-two/EVIDENCE-REVIEW.md) accepted the
actual results and source/schema/cleanup bindings. [Root evidence](EVIDENCE.json)
records the completed prerequisite and its limits. No repeat run was needed.
