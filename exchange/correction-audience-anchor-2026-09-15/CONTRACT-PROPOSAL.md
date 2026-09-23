# Correction origin and obligation anchor — concrete preparation proposal

15 September 2026. **T0/off-cliff, report-only.** No runtime or migration candidate has been authored yet. Root review of this contract precedes implementation. This is ordinary compatibility preparation under the existing model, not enactment of schema, proof vocabulary, copy, or new correction authority.

## Measured predecessor

The runtime base is the complete 38-source state candidate, cumulative patch `c4462c1c07093cafbb37168a7429b30b2032e0804751b1aa72b5e1c05b609adb`, source manifest `c7cfbd5115b9b2b1df9042c5fda0e3bdf32c8698800ce8b8645b243df53a79a8`. `overlay.py` verifies and selects all 38 sources and the exact migration bootstrap, including the proposed hold guard. It does not alter the product.

`baseline-pg-owned.txt`: three methods, 15.572 seconds, two controls pass and one intended red. C1a mints on a reopened card whose completed protect and original `served` obligation are lawful; C1b creates one fresh `unserved` slot, then its commit raises `card_hold_i1`. The whole C1b act rolls back and leaves the original served obligation intact. The fixture obtained `served` through actual `resolve_notice`, never by assigning that status. Its terminal/reopened card rows are explicit fixtures, not a claim to a working proof/reopen performer. An incomplete-protect direct C1b control succeeds and leaves `correction_event_id=NULL`; a true-terminal C1c control refuses before minting and does not reopen. Owned PG4308/localhost9809 was label-checked and cleaned. The first sandbox Docker denial remains in `baseline-pg.txt`.

## Existing contracts that constrain the change

1. C1a receives `corrected_notice_id`, follows the current notice→approval→snapshot relation, borrows exact graph/criteria/threshold context, and resolves the entire named harmed set from current membership evidence. It returns only the new snapshot UUID. Neither the snapshot nor its `impact.assessed` payload retains the source notice/approval/obligation. Equal borrowed contexts cannot recover that origin.
2. C1b receives that snapshot UUID, derives newest confession lineage at approval, then verifies the exact bound snapshot ID. The source notice is absent from its inputs. Its fresh-slot policy is implementation prose and tests; the formal reopened cycle instead drafts on the frozen existing audience. Null correction-event provenance is expressly permitted for direct C1b by 0087 and remains permitted.
3. C1c derives the human, raw reason, harmed set and corrected notice from a sealed `correction.issued`. It holds the existing in-process lock plus session advisory lease across C1a, C1b and explicit-expiry/outbox transactions. It does not perform reopen, survivor transfer or outsider-expansion ratification. Expiry is the caller's explicit future aware timestamp. Existing STOP/restore-reach behavior is separate from quiet-hour priority.
4. `snapshot_commitment` binds exactly criteria version, graph release, membership digest and threshold JSON text. Those historical bytes stay unchanged. `rendering_artifact` binds its snapshot ID, but `artifact_hash` enumerates thirteen fields and ignores arbitrary added fields. An origin column alone would not put origin bytes in the approval hash.
5. `approval_review.review_for_artifact` already commits the complete private artifact, with a retained private opening, while `safe_view` allows nine public fields. The outer R6 notice-action review commits that inner commitment, raw reason, full actor and hidden parent/freeze state. C1b's internal authority does not claim that console ceremony.
6. Public proof export contains sealed event envelopes and their chain/checkpoint evidence, not the private approval artifacts or snapshot rows. A new private artifact field must not be described as independently reconstructible from the current public export. Do not publish a plain private-artifact hash and create the low-entropy guessing oracle the existing opening avoids.

## Proposed durable origin: four typed columns on the existing snapshot

Add nullable columns to `spine.impact_snapshots` in one reserved migration candidate:

| Column | Type | Meaning |
| --- | --- | --- |
| `correction_source_notice_id` | uuid | The exact notice C1a was told to correct and verified. |
| `correction_source_approval_id` | uuid | That notice's actual readable approval at the protected C1a read. |
| `correction_source_snapshot_id` | uuid | The exact source snapshot named by that approval artifact. |
| `correction_source_audience_idx` | integer | The source notice's existing obligation index, including valid negative indexes. |

The source card and tenant are the new snapshot's existing `card_id` and `tenant_id` in this **same-card-only version**. They are checked against all three source rows. There is no inferred survivor, second copy of membership evidence, new table, new event literal, new role/grant, definer, or broad guard exception. A future merged-source version needs a separately proven source→survivor mapping; this version refuses that case.

All four columns are null together for historical snapshots and ordinary assessments; all four are present together only for `harm_correction=true`. SQL types enforce UUID and signed 32-bit integer shapes. The current whole-row INSERT-only ALWAYS trigger already forbids changing or deleting any new origin field, including under replica mode. No origin is backfilled. The candidate tests must exercise actual `spine_app` permissions and owner/replica behavior rather than infer protection from prose.

Proposed tenant-composite FKs reference the existing notice and approval keys. The original anchor references `(tenant_id, card_id, correction_source_audience_idx)` in `audiences`. A new unique `(tenant_id,snapshot_id)` key on `impact_snapshots` supports its tenant-composite self-FK to the original snapshot. No FK uses CASCADE. The existing DDL RI-hardening mechanism must be verified on every new FK. These FKs prove existence/tenant coherence; C1a/C1b must still verify that the particular notice, approval, snapshot and audience belong together. Direct INSERT privileges do not become proof that C1a executed or that the human's harm allegation is true.

C1a continues to return a string UUID and takes the same required public inputs. It reads the exact source notice/approval/snapshot relation in one READ COMMITTED transaction under the existing lineage and child/parent protocol, then supplies these four values to `seal_assessment`. The seal must refuse source metadata on an ordinary assessment and write origin in the same INSERT as membership evidence and its staged `impact.assessed`. The borrowed threshold context and membership traces are untouched. No nullable/malformed original artifact UUID should escape as an accidental database 500.

For proof precision, propose adding a bounded `correction_origin` object to the existing `impact.assessed` event **only for new originated correction snapshots**, using those same already-validated values plus its format marker. It contains no recipient list, sample, threshold or person-data. After folding, the existing event chain binds that claimed origin to the snapshot ID. This is a separately identified sealed-payload/source change for review; it does not turn the export into a full approval/snapshot verifier.

## C1b qualification and the two contexts

Every new C1b act requires a new snapshot carrying complete origin. Missing/partial origin refuses before composing. Historical ambiguous snapshots are not repaired by matching counts, thresholds, newest notice or slot zero; the recovery is a fresh C1a mint against an explicitly verified source. Previously committed approvals remain historical and retain their original hash interpretation. Direct C1b still permits `correction_event_id=None`; an absent sealed correction event is not an automatic refusal.

At C1b, read origin by the requested snapshot ID; verify tenant/card/lineage, current source notice's captured index and approval relation, source approval's exact snapshot, and borrowed context. Refuse a changed or unavailable mapping. Never substitute a new source approval or a matching snapshot. Approval still derives newest lineage and the exact requested-snapshot postcondition remains; no `record_approval(snapshot_id=...)` override is restored.

**Recommended compatibility split, to be agreed before code:**

- On `reopened_for_correction`, use precisely the source obligation index. Require the original obligation to be `served` or `discharged`, preserve that exact status/reason/actor, and require the source notice to have ended. Preserve all parent axes. The new correction notice is independently live and blocks reterminalization even though its anchor is ended. No new audience row, protect reset, fabricated ending or I1 exemption.
- On the existing nonterminal, incomplete-protect C1b path, preserve the present fresh-unserved-slot behavior while retaining the new exact source origin. Bind the **actual newly selected target anchor** separately in the new approval artifact. This minimizes unrelated behavior changes and retains active mid-flight correction capability. Existing triaged fixture compatibility is not promoted to formal active-model workflow qualification. Active completed protect still refuses through I1/I6; this cure does not invent an active→reopened move.

The smaller alternative is reusing the source slot in both modes when it is unserved on active cards and ended on reopened cards. That eliminates fresh-slot allocation but changes the existing active semantics and would newly refuse active corrections whose source obligation already ended. The model's active notice-draft guard requires an unserved audience, so reusing an ended anchor on active without changing its status is not a lawful shortcut. Root should choose this ordinary compatibility scope explicitly rather than letting one test's fresh-slot assertion decide policy.

If a C1b invocation carries `correction_event_id`, validate its existing C1c provenance against the originated snapshot/source and supplied human/reason/harmed set; a null direct provenance remains distinct. This does not create a new approval class. The current mutable `notices.correction_event_id`/urgency/lineage direct-DML ceiling remains explicit unless separately cured.

## Versioned approval artifact, hash and consumers

For a newly originated correction, append two explicit fields to the existing artifact:

```json
{
  "artifact_format": "notice-rendering-artifact/correction-origin-v1",
  "correction_origin": {
    "source_notice_id": "<canonical UUID>",
    "source_approval_id": "<canonical UUID>",
    "source_snapshot_id": "<canonical UUID>",
    "source_audience_idx": -1,
    "anchor_card_id": "<canonical UUID>",
    "anchor_audience_idx": -1
  }
}
```

The first four fields come only from the immutable correction snapshot. The last two identify the notice's actual target anchor; they differ from the source on the preserved active fresh-slot path, so they are not redundant authorities. The artifact's existing `snapshot_id` continues to identify the distinct harmed-set snapshot. No original-recipient intersection is substituted for that harmed set.

The legacy unversioned artifact hash remains byte-for-byte the current thirteen-field `commit_fields` computation. New-format hashing uses an explicit domain/version and the legacy digest plus canonical typed origin JSON as length-delimited components. Reject unknown formats, partial origin, origin without its format, or malformed types. Dropping both extension fields from a new artifact must fail comparison with its stored new hash. Never reinterpret an old approved artifact as carrying new origin.

Known runtime consumers to qualify are `_record_approval`/`rendering_artifact`/`artifact_hash` in the composed `compose.py`, `send._drive_queued`'s pre-provider hash check, `token.snapshot_commitment` (unchanged), `approval_review`'s complete private artifact commitment, the composed outer `notice_action_review`, and the dispatch fence's snapshot-identity path. `signed_words` and notice reads keep sourcing the existing rendered body; no new public field or permission is implied. `proof/export.py` and `verify.py` keep their stated event-chain scope. Golden legacy hashes and malformed/new-origin mutation controls must demonstrate the boundaries before acceptance.

The full artifact participates in the existing blinded approval review automatically, but the current nine-field public view does not display origin/anchor. That is a consumer/review-context dependency: this server preparation must not claim a human reviewed an undisplayed original/target binding. A concrete non-person-data origin/anchor display extension, if required for console correction approval, needs root-owned interface/copy work. C1b's pre-existing internal correcting-human authority remains separately labelled; no fake R6 ceremony is asserted.

## Lock and coupled-duty boundaries

The implementation must reuse transaction-scoped lineage coordination, the original notice→audience child order, and `lock_hold_cards` after child waits. It must not acquire a contested child row after the parent gate. The new notice belongs to the same transaction and has no independent published row owner. The exact freeze-scoped shared locks and C1c session lease remain; inspect and test their order against the existing notice-review path before claiming deadlock avoidance. Full supported concurrent source change/ending and two same-card corrections require actual tests, including absent/changed source rows and immutable FK waits.

No reopen/reterminalize/merge performer is introduced by this proposal. A true-terminal call continues to refuse; a merged source cannot be translated by card ID or index guesses. The no-dispatched-audience G4 branch remains reporter-facing, not synthetic C1b composition. A separately ratified outsider must be preserved in a correction's exact harmed set, but the inspected C1a/C1c path has no governed `impact.expanded` producer/provenance consumer. Do not treat membership existence or `harmed_recipients` alone as that ratification. Post-terminal outsider qualification is therefore withheld pending the explicit expansion producer/binding; refusal must be whole, never a silent intersection or drop.

Likewise, correction-under-freeze still needs the separate two-human artifact-bound authority and currently refuses on this single-human path. Explicit expiry, consent/restore-reach duties, confession ordering, actual terminal proof/reporting, legacy violations, and survivor transfer remain visible dependencies. This narrow origin/anchor cure cannot make the standalone guard or the complete correction lifecycle deployable.

## Proposed finite implementation and evidence

Subject to root agreement on the context split: one migration; narrowly changed `criteria/people.py`, `notify/confession.py`, composed `notify/compose.py`, and a small typed origin helper if it actually avoids duplicated validation; corresponding finite tests. Any send/review change should be only the necessary format validation/binding consequence. Preserve all 38 predecessor targets and actual originals in cumulative source bindings.

Qualify the maintained red→green; source substitution and stale mapping; negative/sparse anchor IDs; no new slot on reopened; unchanged discharged history; active compatibility; missing legacy origin; new-origin schema immutability/tenant/FKs/replica; exact legacy hashes; mutation/downgrade/unknown-format refusal before provider; actual send on existing fakes; derived-snapshot race; unchanged freeze/two-human refusal and lease idempotency; source/parent ordering and rollback. Distinguish these results from the explicitly missing G4 expansion, reporter, reopen, merge and proof performers. No scanner, full oracle, schema enactment, actual source edit or maker acceptance is authorized by this proposal.
