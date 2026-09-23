# Candidate notice action wire — v1

Every path below has prefix `/api/console`. JSON bodies forbid extra keys. Reasons remain required visible plain lines of 1..2000 characters under the existing server predicate. No client normalization. Tokens are opaque exactly 64 lowercase hexadecimal characters. All five actor values come from the fresh locked operator/campus rows: `{operator_id:UUID, handle:string, display_name:string, tenant_id:UUID, seat:string}`.

POST `/notices/{notice_id}/approval-review`, body `{reason:string}`:
```
{format:"notice-approval-action-review/v1",
 approval: ExistingApprovalReviewV1,
 actor: WhoAmI,
 reason: string,
 commitment: Hex64}
```
`reason` echoes raw input exactly. `approval` is the complete existing `notice-approval-review/v1` object: `{format, tenant_id, notice_id, card_id, harm_correction, audience_idx, state, owner_ref, urgency, expiry, correction_event_id, safety_adjacent, approver_ref, view, commitment}`. State is `draft|pending_approval`; IDs are UUID strings; audience_idx is integer; urgency is existing nullable urgency enum; expiry ISO datetime or null; correction_event_id UUID or null; flags boolean; owner_ref/approver_ref strings. `view` retains the existing ten-field safe allowlist `{snapshot_id,recipient_count,criteria_version,template_release,template_id,template_slots,instruction,rendered_body,link_rule}` unchanged. No private opening, snapshot digest, trace, dependency sample or suppression flags enter this response.

POST `/notices/{notice_id}/approve`, body `{reason:<raw reviewed reason>,review_commitment:<approval.commitment>,action_commitment:<outer commitment>}`. Success remains `{approval_id:UUID,state:"approved",approved_by:<actual handle>}`. Old GET `/approval-review` remains an authenticated artifact read and its v1 token alone cannot satisfy the final body. Existing sealed approval v1 history is unchanged; outer action commitment is not separately persisted as historical proof.

POST `/notices/{notice_id}/reject-review`, body `{reason:string}`:
```
{format:"notice-refusal-review/v1",
 notice:{tenant_id,notice_id,card_id,harm_correction,audience_idx,state,
         owner_ref,urgency,expiry,correction_event_id,safety_adjacent},
 words:{source:"notice_columns",body:string|null,refusal:string|null,
        instruction:string|null},
 actor:WhoAmI,
 reason:string,
 recorded_reason:string,
 commitment:Hex64}
```
Notice types are the same existing metadata types above. `reason` echoes raw input exactly; `recorded_reason` is Python `reason.strip()`, the exact existing lifecycle representation. Both are bound. The client displays that explicitly as the recorded representation and sends RAW reason for final submission. `words` uses existing notice_read._words rendering: body exists exactly when refusal is null. When unavailable, body null plus existing rendering refusal does not block refusal. Hidden raw template release/id/slots/instruction remain commitment-significant even when unavailable. No assessment, recipient count, membership or private audience evidence is read or bound for refusal because existing reject_notice reads none and ends no audience obligation. This is refusal of this notice and these available words, not an audience approval.

POST `/notices/{notice_id}/reject`, body `{reason:<raw reviewed reason>,review_commitment:<commitment>}`. Success remains `{notice_id:UUID,state:"rejected",held_rows_withdrawn:0,rejected_by:<actual handle>}`.

Application errors retain FastAPI `{detail:string}` for 401/404/409 and string-or-validation-list detail for 422. 401 means current session was not witnessed, including after lock waits; 404 is the existing flat unreadable notice response. 409 includes state/eligibility failures and exact commitment mismatch. Approval mismatch uses the already independently classified detail: “This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming.” New refusal mismatch proposed for independent D10 classification: “This review cannot be used for this notice refusal. This attempt did not record a notice refusal. Review it again before confirming.” Transport failure, malformed response or server error does not establish refusal or success. Repeat submissions cannot create a second approval/refusal because the existing notice-state CAS is protected by the notice lock, but there is no durable receipt/reconciliation endpoint here.

Precision correction: the unchanged safe_view allowlist enumerated above contains **nine** fields; “ten-field” above is a count error, not a wire change.
