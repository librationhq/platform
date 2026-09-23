# Exact copy candidates and branch basis

15 September 2026. Delegated maker with root coordination. Preparation only.
The selected Q6 controls below were supplied as the approved direction; their
actual enactment remains owed. All other new strings below are candidates for
independent classification and, where reserved, concrete wording enactment. They
are not attributed to the founder or deemed D10 merely because factual.

## Selected controls

| Act | Preparation | Final act | Reason label (proposed) |
|---|---|---|---|
| audience_discharge | Review obligation discharge | Discharge this obligation | Why this obligation is being discharged, in your words |
| notice_resolve | Review notice ending | End this notice | Why this notice is ending, in your words |
| stale_resolve | Review escalation resolution | Resolve this escalation | Why this escalation task is being resolved, in your words |

The unchanged shared component supplies `Back to edit` and `Cancel review`.

## Consequences — exact root-coauthored proposed wording

Audience discharge, only reviewed unserved slot with no in-flight notice:

> Records this audience obligation as discharged. This does not establish that anyone was told, and it does not prevent a later notice.

Basis: `protect.discharge_audience`'s current-obligation CAS and unchanged notice
creation authority. No permanent prohibition is inferred from a one-time CAS.

Notice ending, N = reviewed queued_rows_to_withdraw:

> Ends this notice and withdraws the {N} queued deliveries shown in this review. Messages already being sent may still arrive. Delivered messages are not recalled. The resulting audience status does not establish delivery.

Basis: `_end_notice` moves notice_active to notice_resolved and withdraws queued
rows. It does not recall sending/sent rows; the audience transition marks an
unserved slot served, retaining served/discharged otherwise. Signed-artifact or
notice-column content can be unavailable without removing ending authority.

Card-associated overdue task, N = reviewed open task count minus the named task:

> Records this escalation task as resolved. The review shows {N} other open escalation tasks on this card. Resolving this task does not establish that the problem is fixed or that the card can close.

Cardless protocol branch (supported by parser; no invented campus task browser):

> Records this escalation task as resolved. This task is not associated with a card. Resolving this task does not establish that the problem is fixed or that the card can close.

Basis: escalation.resolve resolves the named open task and changes the card's
stale_pending flag only under its existing last-open-task condition. The review
shows the exact current open set and actual current/resulting flag. An inconsistent
historical flag is not repaired or represented as repaired by a read.

## Primary outcomes and recovery — proposed factual classification

- `The obligation discharge was recorded.`
- `The notice ending was recorded.`
- `The escalation task was recorded as resolved.`
- `The proposal changed. Return to editing and review it again.`
- `The action review could not be verified. Review it again before confirming.`
- `The action review is unavailable.`
- `The action result could not be verified. This attempt will not be repeated here.`
- `A previous request for this target still needs its recorded outcome checked.`
- `This request is awaiting a result.`
- `The action review is being read.`
- `This request was refused. Check the reason and review it again.`
- `Use a visible reason, up to 512 characters.`
- `Use one visible line of plain text, up to 2000 characters.`
- `Reload holds`
- `what holds this card open could not be read` followed by ` — reload the current record before reviewing an action`
- `The current read lists no emergency hold, outstanding obligation, in-flight notice or open escalation task. This read does not establish the outcome of a previous request.`

These outcomes require the exact parsed server response. The staging ID comes
from the exact reviewed performer's direct INSERT RETURNING association, not
independent receipt authentication by the browser. An unknown outcome stays
locked in the mounted parent; an empty read never resolves it. Application
refusal text is rendered only for the bounded status/body predicate. The unchanged
shared admission is `a verified operator identity is required to read this record`.

## Reviewed facts and receipt qualification

Exact field labels:
`Card reference`; `Audience slot`; `Current obligation status`;
`Resulting obligation status`; `In-flight notices on this slot`; `Notice reference`;
`Current notice state`; `Resulting notice state`; `Current audience status`;
`Resulting audience status`; `Queued deliveries to withdraw`; `Notice content source`;
`Notice content`; `Notice content unavailable`; `Instruction`; `Task reference`;
`Task kind`; `Opened at`; `Resulting task state`; `Recorded card escalation hold`;
`Recorded hold after this action`; `Current open tasks`; `Acting operator`;
`Operator reference`; `Campus reference`; `Your reason`; `Reason as recorded`;
`Operator handle as recorded`; `Recorded by`; `Staging record reference`;
`Task record reference`; `Record timestamp`.

The two card hold fields render exact booleans as `present` / `not present`, only
for a card-associated task. Task result state is `resolved`. Other states/source
names are the existing raw server enums. No new policy interpretation is attached.
Null instruction renders `No instruction recorded.` The full acting operator is
`{display_name} ({handle}) · {seat}` with operator and campus UUIDs also shown.
Final control detail: `signs {display_name} ({handle}) · reason required`.

For the two stripping stores, the raw reason and separately validated recorded
reason are both shown. A different stripped stored handle is shown separately.
No raw value is trimmed on the wire. The stale task's reason and actor stay raw.

Staging receipt qualification, exact:

> This receipt identifies an event staging record. It does not establish that the event has been folded into sealed evidence.

The stale receipt identifies the task row and recorded resolution timestamp; it
makes no sealing claim. Neither timestamp is called the exact physical action time.

## Public row context — proposed factual/consequential classification

- `obligation` / `audience {audience_idx}`
- `Current obligation status: {status}. This status does not establish whether anyone was told.`
- `A notice on this slot is still in flight. Discharge is unavailable while it remains in flight.`
- `notice · still in flight`
- `This notice state has no ending action here.`
- `escalation · open task`

The existing handoff timer, its existing copy and its SessionRefusal callback are
preserved from the frozen session dependency. They remain unqualified for R3/R6;
this packet neither restates their broad proof claims as new authority nor adds a
legacy handoff review wrapper. The full platform's terminal-hold enforcement gap
also remains a separate dependency, as recorded by the frozen server packet.
