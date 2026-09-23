# Durable qualification store — fictional mechanics only

T0/off-cliff preparation of prospective T2 source and real-database tests.
Nothing here has executed. No canonical migration, application assembly,
production grant, provider request or landing is made by this packet.

The ten regression scenarios and initial test bodies were written before the
schema and helper. The final test source includes ordinary fixture corrections
found during static inspection; there is no claimed RED/GREEN execution yet.

The exact accepted candidate codecs are imported whole from the preceding
qualification-foundation packet. Canonical bytes, commitments and the
application-recorded/unverified provenance stay unchanged. The schema stores
those bytes and public verifier-evidence references; it does not verify a
signature, evaluate numerical floors or establish a served model/version.

## Implemented boundary

The positive path is explicitly **fictional**. A protected immutable scope row
binds a single real synthetic tenant and an ordinary fixture issuer login.
`kind` can only be `fictional`; qualification evidence can only be
`fictional-unverified`. Ordinary reader roles cannot create a scope, publish,
reset epochs, or adopt the issuer. The issuer role is checked against the actual
SQL role as well as the scope's tenant. A second issuer's positive control
demonstrates that the cross-scope refusal is not merely a useless role.

Production `publish_configuration`, `publish_qualification` and
`read_current_locked` raise `ProductionQualificationUnavailable` immediately.
This is declared missing production implementation, not a production bypass or
a claim that verifier policy was settled. The positive result type is
`FictionalCurrentQualification`, not an authorization capability or a signed
receipt; constructing or retaining it grants nothing.

Storage contains immutable configurations, immutable qualification envelopes,
separate qualification and configuration heads, and append-only transition
tables. The signed candidate generation, manifest version, authorization epoch
and configuration epoch are distinct. New heads begin empty; a transition must
advance the actual locked head by exactly one, and a deferred check rejects an
orphan transition at commit. A head update must name the new transition from
that same transaction. Republish after withdrawal advances the authorization
epoch even when the signed candidate generation is unchanged. No delete/reset
or history repair is provided. Rollback references remain recorded values,
never an automatic rollback command.

Implemented fictional helpers, all inside the caller's actual typed owner:

- `store_fictional_configuration`: retain exact manifest bytes and actual route.
- `publish_fictional_qualification`: retain the unverified envelope/evidence and
  advance the fictional authorization head using an expected epoch.
- `activate_fictional_configuration`: advance the stage's configuration head
  using an expected epoch and coherently bound active qualification.
- `withdraw_fictional_qualification`: append withdrawal and advance that head.
- `read_fictional_current_locked`: read one to eight exact stages, with actual
  head locks, current route checks and final post-wait wall-clock validity.

There is no internal connection factory, commit, savepoint retry, provider call
or health update. Writes/results remain subject to the caller's outer commit.
No exception wraps arbitrary SQL failures as a successful unavailable result.

## Concurrency and route integration

Entry uses the selected `tenant_transaction` registry and actual source
admission before registry reads/locks. A source writer cannot upgrade in place.
Current reads then acquire the routing-revision row, sorted stage heads, and
sorted qualification identities, all SHARE NOWAIT. Issuer helpers take the
routing lock before their affected head locks, taking affected stages in sorted
order before qualification heads. Compound fictional publication
is serialized by the same tenant's source admission; no provider work occurs
while it is held. The caller must unwind the **whole** owned transaction on a
global NOWAIT refusal, as the regression verifies.

A narrow fixed-search-path definer supplies only those exact locks, so ordinary
readers gain no UPDATE right on heads or the revision row. It checks the actual
scope/tenant/synthetic binding and source-mode context. The Python boundary
checks the real owner registry; arbitrary trusted SQL can still manipulate
session settings, as the reused tenancy/fence contract already states. This is
not a database sandbox or a new general card/operator grant.

An additional BEFORE STATEMENT trigger on actual `ai_model_routing` INSERT
advances a dedicated revision and its immutable history in the same transaction.
It preserves the existing UPDATE/DELETE/TRUNCATE prohibition. Its fixed definer
cannot be invoked as an ordinary function or redirected to another table. The
revision is a serialization witness, not qualification authority; a successful
zero-row INSERT statement may conservatively advance it. Reads hold SHARE so
a later INSERT cannot slip a wildcard/new exact route between selection and
owner close. Inserts acquired first cause a reader's NOWAIT refusal.

The helper checks the exact current routing_id and calls the actual
`router.route_in_force`; exact step, wildcard, rank-zero and authority/date/id
ordering remain the router's rules. Manifest provider/model/version and actual
registered endpoint/protocol must agree. A new effective route makes the old
configuration unavailable; it does not select another provider or silently
publish new qualification. Pricing/spend admission is not supplied by this
currentness slice and remains required for actual dispatch.

The SQL schema revokes all new table/function privileges from PUBLIC and
spine_app. The separate fixture grants ordinary roles only for the finite tests;
its issuer deliberately receives mutation permissions so actual immutable/head
guards can be exercised. No production role is seated. RLS is forced on scoped
registry tables. Global revision metadata holds no tenant report content.

## Verification prepared and limits

The suite selects exactly ten methods, not inherited suites. It uses actual
ordinary login roles, real INSERT and deferred-commit faults (PX981/PX982), real
`pg_blocking_pids` waits, both read/withdrawal and route-insert/read orders,
post-wait expiry, NOWAIT owner unwind, malformed immutable records and ABA
epochs. Direct malformed-row insertion is clearly a fixture robustness control,
not a qualified publication or signature test. Thread joins/cancellation and
six-second statement/four-and-a-half-second lock ceilings bound the test jobs.

The full import closure includes actual router → provider → client and
`runs.Prompt`/contracts. Their whole modules are selected, but provider factories,
transport, run persistence and pipeline are not called. The later instrument
must preserve the no-provider/no-external-network boundary; importing those
definitions does not qualify their behavior. There are thirteen selected whole
modules, including three unchanged empty package files, and 134 SQL inputs:
the already selected 132-file prefix, this unnumbered schema, then its fixture.

Production trust issuance/verifier integration, evidence adjudication, actual
served-version guarantees, request-generation/withdrawal admission, attempts,
health ownership/settlement, run acceptance, dependent use, late safety signals,
queue/proof/metering, real data and activation remain unimplemented by this
packet. A passing finite rehearsal would establish only the tested fictional
durable mechanisms. It would not establish complete Q5 enforcement or a landing.


## Addendum 2026-09-19 — test-only F1/F2 successor

The independent SOURCE-REVIEW.md found two coverage gaps in the original
prepared suite, without identifying a schema/helper defect. The original
configuration-head reset stopped at missing admission (and its epoch-only
shape also violated a CHECK). The original malformed manifest case exercised
activation and rolled back; the current-reader case tested a canonical but
wrong-bound envelope. Neither original case established both current-reader
malformed-byte parser refusals. The preceding verification description is a
preparation scope, not evidence that these paths had executed.

tests/test_store_v2.py preserves all ten method identities and changes only
the two affected method bodies. The reset now enters actual source admission,
sets the shape-valid empty head, and requires the exact head guard diagnostic.
Two additional isolated fictional scopes each earn a positive actual current
read before their ordinary fixture issuer inserts new immutable records and
coherent transitions/heads: malformed manifest in one, malformed envelope in
the other. The actual current reader must return its specific parser refusal.
The tests compare prior valid records and transitions unchanged. The earlier
activation-refusal and wrong-binding reader regressions remain intact. This
uses the existing fixture grants and is a robustness control, not successful
qualification publication or signature verification.

PREPARATION-v2.json and BINDINGS-v2.json select that successor. The original
source, fixture, tests, preparation and binding files remain unchanged. This
README retains its original 7,782-byte prefix; historical manifests keep the
original README digest and are not rewritten to claim these new bytes. Eight
other method ASTs and all other module AST nodes match exactly; source and SQL
remain unchanged. Only static parsing, source comparison and file-hash checks
have been performed. Independent successor review and actual finite execution
remain required; no production or Q5-completion claim follows from preparation.
