# Card ratification authority: storage preparation

Prospective T2 privacy/authorization work under the existing Architecture §§5.0,
5.1 and 7.1, the ratification `AUTHORITY-MAP.md`, and the independent current
source investigation. This is unnumbered exchange preparation, not an applied
migration, real appointment, production issuer or authority to activate.

The ordinary operator directory establishes identity; appeal-specific synthetic
grants establish no right to ratify a card. `authority.sql` supplies the missing
separate storage for explicit ratification assignments: a tenant current head,
immutable revisions and immutable assignment children. Each revision names its
graph release, validity interval and issuer/evidence references. Each assignment
names the stable operator, duty seat, exact action, explicit node/campus-wide
scope, and ordinary/officer/backup capacity. Campus-wide scope is never inferred
from an absent location. Officers and backups must name counterparts in the
same revision/scope; no relationship edge grants a capacity by itself.

Publication is monotonic and atomic. The next revision and all children must be
assembled and published in one transaction. Later child additions, mutation,
history deletion, head rewind and an uncommitted draft cannot become accepted
configuration. A complete empty successor revokes all assignments; readers must
use the current head and must never search backwards for an old allowance.

All three tables reuse the existing tenant source-write fence before tuple
locks, tenant coherence checks and FORCE RLS. There is no SECURITY DEFINER
publisher, new database role, table/function grant, fixture seed, or numbered
migration. `issuer_ref` and `evidence_ref` are provenance references, not proof
of real-world issuer authority. Only separately authorized, privileged
configuration publication can populate them; the ordinary app is ungranted.

The publishing adapter remains to be implemented and qualified. It must enter
the actual typed READ COMMITTED owner/source-write mode before row locks; lock
all referenced operator IDs in sorted order before the authority head; validate
the entire proposed set against the current hypothesis-excluding graph; and
commit the exact complete revision. Direct trusted SQL must respect that same
order. Referential integrity in these tables alone does not validate graph node
types, current graph release, active seats, territorial containment or shield
clearance. Those checks belong to publication and current admission, not to a
claim that a graph FK is a permission.

The admission adapter must separately establish current identity, assigned
action, original-card jurisdiction and proposed-target scope, current ancestor
shield/implicated-chain clearance and post-wait validity. A campus-wide grant
does not waive the pre-routing raw-report privacy rule. These storage rows do
not supply card jurisdiction/concern assessments or a minimized review
projection. Existing synthetic appeal assessments must not be relabeled as
qualified general producers. Actual source/version/graph inputs, review binding,
operation reconciliation and the final ratifier remain necessary integration.

No execution has occurred. Independent source review and real ordinary-role
publication/rollback/immutability/tenant/concurrency tests remain required.

## Publisher preparation and protocol correction

The preceding description records the initial storage-only preparation. The
publisher now exists as `publisher.py`; its independent source review and the
independent SQL review found no material source defect. Neither is runtime
qualification. The earlier source-write-mode instruction is corrected:
publication must acquire actual **admission/UPDATE** fencing before any
directory/head/graph locks. This excludes concurrent graph changes while the
complete proposed set is validated. The SQL writer hooks preserve this stronger
mode. Ordinary KEY SHARE would not establish that validation interval.

The prepared publisher validates an immutable, bounded tuple of explicit
assignments, locks stable operator IDs in sorted order, checks active identities
and the expected head, and validates the current hypothesis-excluding graph,
duty-seat/node types and explicit backup relationships. It creates only the
structural authority head if absent; the tenant/source fence and privileged
writer must already exist. Its savepoint writes the revision, children and head
atomically. The returned revision is pending until the outer typed owner
commits. An empty successor revokes the complete set. No production appointment
or campus enrollment has occurred. Real-role, rollback and observed-wait tests
are being prepared before execution.
