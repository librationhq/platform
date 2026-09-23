# Independent retention-gap design review

2026-09-19 · `/root/runtime_preflight_review` · T0/off-cliff static review of a future T2 integrity cure. I authored neither the proposal nor the inspected implementation. Only this report was written; no imports, SQL, Docker, Git, source changes, private/parked reads or executions occurred.

**Disposition: support the minimal identity-capture direction; revise before describing it as a complete cure.** Four fields and the existing exact-origin outcome are sufficient to preserve prospective discoverability without retaining raw claims. They are not sufficient to establish historical completeness, truthful subsequent ratification records, or completion of the quarantine recovery journey. None of these findings authorizes a landing or policy enactment.

Reviewed proposal: `RETENTION-GAP-REMEDY.md`, SHA-256 `97d842af6c4847e6baaf320d201133bb24da4a970150e2d4a286cc43cde2806b`. Here `F` means `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/`.

## Material revisions

**1. P1 — Coverage must participate in executable eligibility.** Proposal lines 59–63 acknowledge unknown history, but its lines 25–38 predicate only asks whether a retained witness is unresolved. An old card with an old folded claim and a deleted, unwitnessed pending act has no such witness: the predicate is false and candidate02's queue accepts it (`worker.py:1037–1055`). The owned read has the same hole (`:907–917`). A deployment assertion does not change this result.

Require positive, evidence-backed coverage in both the advisory queue and the owned read; unknown coverage must defer without route/draft writes. Revocation before witness expiry must persist after the witness disappears and serialize with the owner's eligibility read. Reuse suitable proven origin/capture machinery if available; a second general-purpose ledger is not inherently necessary. Neither wall-clock cutover nor a tenant stamp establishes missing history. Even a new card marker alone is insufficient: `0002:156–164` has no card foreign key, so staging could have named that card UUID before creation. A genuinely empty fictional population whose whole source lifetime is captured is a defensible initial qualification scope, not evidence that existing populations are repaired.

**2. P1 — The producer still derives the supersession record from erasable raw staging.** `F/candidate01/files/packages/spine/triage/ratify.py:279–288` uses `max(events.seq)` plus the count of current unfolded staging; lines 300–302 choose first/repeat and line 337 chooses the predecessor pointer. Delete the first pending raw act after witnessing it, with no folded claim, and the next valid act is again named `claim.ratified`. With older folded A and pending B, deleting B makes C point to A. This reproduces the semantic failure explicitly corrected in `0123:64–83`, even if the worker now safely defers.

Include the producer in the cure: use the durable prior-act/unresolved evidence when deciding first/repeat and whether a folded predecessor can truthfully be named. Preserve greatest folded `seq`, the honest null pointer where the predecessor is not established, and the existing owner transaction. A witness proves source existence, not valid human attribution or claim truth. Add both sequences above as regressions; a new act must not implicitly discharge its unresolved predecessor.

**3. P1 — Terminal quarantine is unreleasable under the proposed predicate even when content survives.** This is broader than the erased-act qualification in proposal line 63. Selected `0128:12–22` allows one outcome per staging identity; `:78–116` makes it immutable and forbids consumed-identity reuse/reopening. The event association inserts another outcome (`:181–197`), so a source already assigned a quarantine outcome cannot subsequently acquire a published event outcome under the same identity. Correcting retained payload or setting `reconciled_at` does not change that. A replacement source also leaves the original witness blocked, as intended by the proposal.

Expose this as an explicit recovery dependency, with retained blockers discoverable after raw quarantine deletion. The current fold's pager reads quarantine, and its own documentation says the re-staging act remains unbuilt (`packages/spine/store/fold.py:195–210`); a queue count alone is not that missing user journey. Prepare an exact, source-bound human disposition design preserving the old outcome and distinguishing replacement, cancellation and unresolved responsibility. Do not invent which disposition releases the blocker. Supplying missing human attribution or introducing substantive discharge authority is a genuine reserved policy choice. Capture, fail-closed behavior, operational visibility and fictional tests can proceed independently; full recovery acceptance cannot be claimed yet.

**4. P2 — Requiring a card changes the existing malformed-staging refusal path.** `0002:159` permits NULL staging cards; current fold isolates invalid rows into quarantine (`fold.py:454–480`). Unconditional capture into a NOT NULL witness instead aborts the staging transaction, potentially changing the caller's receipt/error behavior. The ordinary ratifier has an actual locked card and is unaffected, but malformed-source handling is still a real compatibility boundary.

Prefer preserving NULL-card poison handling while capturing all card-bearing ratification sources. A later correction that assigns a card must use the captured INSERT path, not an uncaptured in-place conversion. Do not invent a card or a tenant-wide routing hold for a source with no card. Alternatively, explicitly choose and qualify earlier transactional refusal and its caller behavior. This is an engineering compatibility decision unless it changes a governing receipt/reconciliation promise; it does not automatically require a new founder policy.

## Concurrency and retention obligations

The proposal correctly requires atomic staging/capture, a real source S lock despite the context marker, source-before-card ordering, exact publication, and no wait for fold while holding X. The selected fence actually reacquires its lock (`F/schema/source_fence.prospective.sql:45–58`). Keep those obligations, including finite producer and opposite-order schedules.

Extend them to **coverage withdrawal and metadata purge**, which can change eligibility even though raw erasure no longer does. Coordinate writer cutover with capture, origin enforcement and positive coverage; reject fresh NULL-origin publication at a database-enforced boundary, not a client-supplied timestamp. A raw row may disappear after an exact publication commits. Do not weaken `0128:161–175`, which currently requires the completed raw source at that publication's commit, to permit same-transaction deletion for convenience.

No additional payload, digest, actor copy, forever retention or routing-order change is justified. The four references may still be identifying metadata. Apply the existing governed retention purpose/clock where it actually covers them; a different purpose, retention duration or substantive recovery authority requires its own decision. Unknown coverage cannot be converted into authority by expiry, a later ratification, or an administrative reconciliation timestamp.

## Recommended next bounded step

Prepare the exchange-only capture/immutability candidate together with the positive-coverage condition and producer query revision. Prove the proposed raw-erasure/rebinding schedules plus the coverage, supersession and NULL-card cases above in an explicitly qualified fictional population. Keep the recovery decision and stopped publication integration visible as separate completion dependencies. This permits useful engineering without treating permanent deferral as a complete platform or silently deciding policy.

## Additional source bindings

Inspected source portions are the specific schema/functions cited above; these hashes bind files, not execution evidence.

| Source | SHA-256 |
|---|---|
| `F/worker-ratified-owner/candidate02/worker.py` | `b53d4f3d2a52a3fd9e09238850b24da7a3ecb5b896425ef131e593be6dd825e8` |
| `F/candidate01/files/packages/spine/triage/ratify.py` | `638f1ff9e69bd8bdfbec043a5ee528f50fc22b5f00ffc916901b2f139727cecd` |
| `F/candidate01/files/packages/spine/route/apply.py` | `4a5ee858a1daaf83679b59131da5c37d6e9a2645981cb8e1ecd1c06bffca061f` |
| `F/schema/source_fence.prospective.sql` | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |
| `exchange/r3-receipt-engagement-2026-09-15/v2/files/db/migrations/0128_fold_outcomes_keep_their_actual_source.sql` | `87f6fbd6dd29d14d6669a1462428f657d09cc8f549d4e27385ec4c517fe8c517` |
| `db/migrations/0002_sealed_store.sql` | `784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476` |
| `db/migrations/0123_the_second_ratification_names_the_first.sql` | `77784553047889640c76c321754432958084be886f53de81dc4241c418958160` |
| `packages/spine/store/fold.py` | `3ab6394a391318d3392b8735e57cc48fd692a7f38fd9559a5a284f26497193f6` |
