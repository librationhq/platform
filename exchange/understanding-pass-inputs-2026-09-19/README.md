# One immutable input capture for an understanding pass

2026-09-19. T0/off-cliff source and fictional test preparation for a prospective
T2 integrity change. Not executed, integrated, accepted or landed. This packet
implements only the capture/renderer portion of the accepted
`exchange/ratification-card-authority-2026-09-19/ADMISSION-PRODUCER-PLAN.md`.

`candidate01/prompts.py` is the complete original module plus a short-owner
capture and a pure renderer. `capture_pass_inputs(conn, *, tenant_id, card_id,
taxonomy_release)` requires actual UUIDs and the current typed transaction,
enters the existing source admission/UPDATE mode before card/source reads, then
returns a frozen, nested-immutable, `repr=False` `CapturedInputs`. The caller
must finish that owner before a provider call. Its report order and `source_refs`
are the same actual `(received_at, report_id)` order; every rendered report has
its exact `report:<UUID>` reference. No separately enumerated source list is
accepted. Capture records report content only in memory, report origins and
observed-card associations, available receipt identity/ancestry, associated
DEK identity/availability, and actual report/receipt/DEK source revisions.
Missing origins, witnesses, associations or live sources refuse. No persistent
raw copy, new content digest, assessment flag, key material or person reference
is added. Card-base and AI-run revisions are deliberately excluded: the pass's
own progress mutates those rows and is not a change to the rendered report.

`prompts_from_capture(captured, step, card_so_far)` renders all rounds without a
connection or live input read. Every original prompt constant and the actual
assembly text stay unchanged. Legacy `prompts_for` remains available, with its
existing read behavior, and shares the same assembly function. It has not yet
been replaced in worker/pipeline callers. The capture also retains the actual
current `NAMEABLE` graph `(node_id,label)` slice and the actual taxonomy
`(leaf,routing)` slice. `candidate01/taxonomy.py` adds only an optional
keyword-only positive-integer `max_leaves`: the default SQL/behavior stays as
before; the bounded path sorts and requests maximum+1, refusing overflow.

Bounds are explicit refusal limits (512 source identities/ancestor cards,
4096 observed relationships, graph nodes and taxonomy leaves), never silent
truncation or a qualified campus capacity claim. There is no recursive source
or graph traversal here. This is the rendered reports' retained ancestry, not
the complete later copied-source security context. Default shield, an empty
DEK set, possession/construction of the object and its random capture UUID are
not clearance or authority. Shredding after capture leaves historical bytes
unchanged in memory; continued use must be refused by the future current-basis
check. This packet introduces no such admission decision.

The existing tenant fence covers report, receipt, ancestry, DEK and graph
writers, including additions to an existing graph release. It does **not** cover
the global taxonomy. A single bounded leaf query provides a coherent historical
slice; it does not prevent later insertions. No global parent/table lock or new
publication privilege is introduced here. Root's separate publication/admission
work must compare the exact captured identities/material under an independently
reviewed protocol, including lock ordering with global release writers and fresh
reads after waits. A release label alone cannot establish equality. Ratified
prompt wording, sealed output schemas, thresholds and model qualification are
unchanged; fictional parsed/declined answers in tests establish none of those.

## Prepared evidence

`tests/PREPARATION.json` binds ten whole modules (three actual empty package
initializers), eight exact methods, the previously qualified runtime reference,
and 134 SQL applications. The recipe is the frozen F-010 prefix of **131**
applications, `pre-version-fixture.sql`, the original entry **132** unchanged,
then `fixture.sql`. The small pre-version fixture creates one fictional report
after the origin/receipt/fence contracts but before source witnesses exist. Its
missing witness is real; no trigger is disabled, no witness is deleted and no
old origin is fabricated. This is an explicitly mixed prospective schema
rehearsal, not numbered migration-chain acceptance.

The eight methods cover exact all-step renderer equivalence and source order;
later report changes/movement/additions; graph/taxonomy additions; actual
`record_step` plus card progress; immutable/type/ownership/empty-source refusal;
missing legacy witness and actual DEK shredding; report/taxonomy overflow; and
a real source-writer wait observed through `pg_blocking_pids` followed by a fresh
committed capture. The no-reread assertion closes the capture connection and
temporarily observes actual psycopg/read-helper calls without replacing any
product function; any earlier profile is composed and restored. One bounded
thread owns its connection and is joined/canceled during cleanup. Ordinary
roles, FORCE RLS, absent owner/bypass membership, finite SQL/connection deadlines
and exact loopback configuration are asserted. Privileged setup and its SQL
nonce are fixtures, never evidence of a Python owner or production authority.

Direct fictional report insertion intentionally leaves receipt IDs null. This
does not qualify positive real intake/receipt transfer, every inventory bound,
full ancestry traversal, graph jurisdiction, served-model safety, retained-pass
publication, current authorization, member-data activation or any provider.
No worker, pipeline, API, fold, provider or checkpoint module is selected. Root
will separately review the source/tests and any future launcher before execution.
