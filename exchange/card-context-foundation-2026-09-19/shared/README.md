# Shared current-source mechanics

T0 off-cliff source preparation for a prospective T2 change. No target imports,
SQL, tests or runtime execution. No canonical or parked inputs are changed.
The sources remain subject to independent review and real regression evidence.

`context_sources.py`, selected as `packages.spine.context_sources`, extracts
only metadata readers/traversal from the exact case-access candidate02 pinned
in SOURCE-BINDINGS.json. `case_access.py` is the preserved complete appeal
successor, selected as `appeal_case_access`. Its target-specific opening and
notice seeding, authentication, synthetic-only boundary, assessment,
configuration, grant, eligibility, time checks, responsibility and transaction
semantics remain in the original module. Nothing here creates real concern,
jurisdiction or authority producers.

The three internal interfaces are:

- `graph(cur, tenant, configured_release)` returns the existing tuple of
  node-type map, parent adjacency, escalation/backup adjacency and exact backup
  edges. It requires the named current release, uses the same visible graph
  views and bounds, and refuses relevant edges with hidden endpoints or
  malformed duty-seat endpoints. It returns no labels or protected content.
- `walk(roots, adjacency, known)` returns the original bounded reachable set
  and refuses cycles/unknown nodes. Empty roots remain a legitimate empty
  reachable set; this is not an assertion of a person's chain clearance.
- `source_closure(cur, tenant, ids)` returns `(current_version_set, elevated,
  implicated)`. The caller supplies a fresh dict with exactly six sets named
  report, receipt, card, dek, ai_run and notice. IDs must be canonical UUID
  strings. At least a card/report seed is required. The function expands this
  private scratch inventory using the original traversal. Versions are tuples
  `(source_kind, canonical_uuid_string, revision)`; elevated is a current
  report-shield observation; implicated is the union of recorded card refs.

The caller must already hold a clean actual typed tenant owner and source
admission before domain locks/reads. The shared module does not open an owner,
upgrade a source-write lock, authorize a caller, or return a reusable clearance.
Root's original card reader supplies its actual card seed and owns these
preconditions. Appeal `_run` retains its existing actual owner/admission.

`ContextUnavailable` is a generic structural refusal. Each appeal wrapper
translates only that exception to the unchanged `CaseUnavailable` from None.
Database/owner exceptions retain their existing behavior. The unanchored
appeal branch returns its prior empty set before calling the shared closure.
The three original resource ceilings retain their names and values and are
aliased to the shared constants in the appeal successor.

The graph and walk function ASTs are identical after name substitution. The
complete source-closure tail (original lines 278–368) is AST-identical. The new
shared entry only validates the scratch shape/bounds/canonical IDs and
initializes elevated/implicated; the original seeding did so before traversal.
One comment now refers to the caller's applicable concern determination
instead of the synthetic appeal assessment. These mechanical proofs preserve
behavior on the original admitted inputs; they are not executed tests.

Important limits survive the extraction. A card with no actual current or
retained report relationship refuses. A valid report closure without runs can
be structurally complete, but supplies no qualified negative concern. Every
run's report sources participate, including historical copied sources; a bare
card cannot acquire coverage solely from such a copied reference. Missing or
deleted reports still named by ancestry, unknown origins, unavailable receipt
comparison, missing/dead version witnesses and shredded ancestor DEKs refuse.
Current elevated reports cannot be cancelled by an ordinary fixture label.
NULL implicated_refs means no recorded presumptive chain, not known clearance.

All-run closure can exceed the reports rendered in a latest pass. A later
admission consumer must independently establish that its qualified concern
evidence covers the required complete source set. It must not infer ordinary
status from default shields, empty implicated refs, structural completeness or
one false model answer. The new card authorizer and pass/model qualification
remain separate root-owned work.
