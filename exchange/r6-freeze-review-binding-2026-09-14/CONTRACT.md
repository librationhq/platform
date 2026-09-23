# Proposed campus send review wire — v1

All endpoints have `/api/console` prefix and existing `require_operator`. No tenant/global scope input, actor input or extra JSON key is accepted. Reason remains a raw, visible plain line of 1..512 characters under existing predicates. No trim/normalization is introduced. Commitment is opaque 64-character lowercase hexadecimal.

POST `/send-posture/freeze-review` and POST `/send-posture/freeze/lift-review`, body `{reason:string}`:
```
{
 format:"campus-send-review/v1",
 act:"freeze"|"lift",
 target:{tenant_id:UUID,campus_name:string},
 current:{frozen_globally:boolean,frozen_for_campus:boolean,sends_open:boolean,
          campus_stop:{actor_ref:string,reason:string,at:ISODateTime}|null},
 proposal:{reason:string,frozen_for_campus:boolean,sends_open:boolean},
 actor:{operator_id:UUID,handle:string,display_name:string,tenant_id:UUID,seat:string},
 commitment:Hex64
}
```
`campus_stop` exists only while the target campus is frozen. It comes from the campus row, so a platform freeze cannot substitute the platform actor for the stop being lifted. No former lifter is displayed as the owner of an open switch. `current.sends_open` is the existing two-switch fence predicate; `proposal.sends_open` is the same predicate with only the campus switch changed. These are permission-state facts, never claims of provider recall/delivery/resending. The heartbeat is not an approval-significant freeze input. Global and campus state versions and absent-row markers bind privately, including a freeze/lift ABA cycle.

POST existing `/send-posture/freeze` or `/send-posture/freeze/lift`, body `{reason:<raw reviewed reason>,review_commitment:Hex64}`:
```
{
 format:"campus-send-result/v1",
 act:"freeze"|"lift",
 target:{tenant_id:UUID,campus_name:string},
 episode:{episode_id:UUID,scope:"tenant",tenant_id:UUID,
          action:"frozen"|"unfrozen",actor_ref:string,reason:string,at:ISODateTime},
 posture:SendPosture
}
```
`episode` is the exact immutable row created by this request, verified in the same transaction. `at` retains its existing database meaning (transaction-start timestamp); it is not claimed to be response or commit time. `posture` preserves the existing SendPosture fields including global precedence and last_beat_at, but is not the proof of which campus episode this request recorded. Client success validation uses the exact episode/act/target/reason/actor relation. A campus lift under global freeze succeeds with `episode.action="unfrozen"`, `posture.frozen_for_campus=false`, and `posture.sends_open=false`.

Errors remain `{detail:string}` for application 401/409, and normal 422 reason/body validation. Invalid/expired session after waits is 401. Valid-session identity/material-input/commitment mismatch is 409. Existing already-there/schema conflicts stay 409 and preserve the recorded first actor. Proposed new routine factual mismatch sentence for independent D10 classification: “This review cannot be used for this campus send change. This attempt did not record a campus send change. Review it again before confirming.” No 404 target enumeration surface is added.

An unknown/malformed/transport-failed result is not proof that no episode was recorded. Existing rows preserve actual episode history, but this packet adds no persisted request identifier, historical full-actor review proof or navigation-reconciliation endpoint. The consumer must retain uncertain attempts and reconcile before inviting another intended change. Existing reason-only finals become 422. No new platform-wide route or witness bypass is created.

Dated qualification, 2026-09-14: the nested existing `posture` retains a confirmed pre-existing standing-attribution and standalone snapshot defect described in POSTURE_FINDING.md. The new exact `episode` field does not cure that display dependency. Complete consumer/release truth remains dependent on the separately reviewed representation cure; no statement here upgrades the old reader into complete causal history.
