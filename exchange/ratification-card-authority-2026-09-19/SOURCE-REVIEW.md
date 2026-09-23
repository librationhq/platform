# Independent authority-storage source review

2026-09-19; report-only T0 review of prospective T2 privacy/authorization storage.
The reviewer made neither the SQL nor its README. No SQL, target import or test
was executed. This is a finite source verdict, not a landing, issuer appointment,
production permission or qualification of the missing admission adapter.

**Verdict:** no material defect found in the SQL's stated storage invariants.
One publishing-protocol correction is required in the README before that
adapter is qualified: enter typed **admission/X mode before any row locks**, not
the proposed source-write/KEY SHARE mode. Shared source-write mode allows a
concurrent graph writer between complete-set validation and publication. The
source-statement hooks correctly preserve an already-established admission mode;
the storage SQL need not be replaced to make this correction. Root independently
identified and accepted this refinement while preparing the separate publisher.

Reviewed bytes:

| Source | SHA-256 |
| --- | --- |
| `authority.sql` | `e975fcf7d87318ddd896f6e5eb55f943f17f0549e383dbfd07523fe8067583d2` |
| `README.md`, before the stated publisher-mode correction | `b91337ce71e580395cf3847ab41c33d299cb0ad168c3b751f0720bf33ac3f52d` |
| Integrated-worker `ratification-api-preparation/AUTHORITY-MAP.md` | `5df1c5da08194c7ff10ca642cf195eeb03cb45c33d8ad44479acf708d6d35a45` |
| Existing `security/case-access/schema/case_access.prospective.sql` | `743cf5acadb72ec47eb96933bd4ac4c267adf5b8d757bfc247bdeccb72ecd3de` |
| Existing `security/source-fence/schema/source_fence.prospective.sql` | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |

Architecture §§5.0–5.1 and 7.1 were checked for the shield, explicit scope and
stable operator/tenant boundaries. This review does not turn graph relationships
or an operator-directory row into a grant.

The three-table design preserves explicit node versus campus-wide assignments.
Composite foreign keys bind tenant, revision, graph and operator identities;
nullable scope is accepted only for an explicitly campus-wide row. Officer and
backup checks require a named counterpart in the same revision and scope in
both directions. They establish configuration relationships, not availability,
current shield clearance or actual authority of `issuer_ref`.

Revision and child insertion lock the tenant head; only its next revision can
assemble. The server overwrites transaction identity and recording time. A head
can start only at zero and advance only to a revision assembled in that same
transaction. Deferred publication checking prevents an unfinished revision from
committing for later completion; child insertion after publication or in another
transaction refuses. Multiple consecutive revisions in one transaction remain
possible, but each must pass its own head publication check. Rollback is atomic;
the current-head reader must accept an empty successor as revocation and never
search historical grants for a fallback.

Statement source fencing precedes tuple work; the row-level tenant trigger runs
before the preparation triggers. All declared triggers are ALWAYS, including
history mutation/TRUNCATE refusal and the deferred publication check. FORCE RLS
and tenant checks are present. Functions are SECURITY INVOKER with fixed search
paths, and table/function access is revoked from PUBLIC and `spine_app`. There
is no new role, grant, definer publisher, numbered registration or fixture seed.
Trusted schema ownership remains a separate privilege boundary; these triggers
do not stop an owner from deliberately altering the schema itself.

Real execution must still establish ordinary configuration-writer permissions;
app refusal; complete, empty and incomplete publication; deferred-COMMIT rollback;
late children and immutable history; tenant/graph/operator foreign keys; exact
counterpart scope; concurrent head publication and actual source/operator lock
ordering. The separate publisher must validate current non-hypothesis graph node
types, stable active operators and complete assignments under admission/X before
publication. Current card admission must additionally validate original-card and
proposed-target jurisdiction, implicated chains, authority/version freshness and
post-wait state. None of those producer or reader obligations is proved by these
storage definitions or by this source review.
