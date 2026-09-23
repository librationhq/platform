# R6 — Accessible untimed confirmation, prepared for the reserved window

14 September 2026. **Report-only, off-cliff T0 preparation.** Founder answer 23
already chooses the interaction. This packet makes its scope and verification
requirements concrete. It implements nothing, enacts no amendment and grants no
landing approval. The seven earlier decision requests remain pending; this
packet does not reopen them or the untimed-interaction choice.

## Recommendation and evidence

Use one common untimed review-and-confirm interaction for the consequential
console acts below. Keep action-specific authority, reasons, target state and
truthful consequences at the component/server boundary. Prefer an inline review
within the existing act card where it can provide coherent focus and reading
order; use a dialog only where the flow needs one and its focus behavior is
verified. Do not introduce a new application-wide approval engine merely to
replace timers. This implementation shape is an engineering recommendation,
not a claim that a new layout has already been accepted.

The finite TypeScript AST inventory finds **seven timer implementations in six
console files**. Their current call sites represent **15 action paths**:
2 in CaseRoom + 2 directions of FreezeSwitch + 5 dispatch acts + 1 last-inch
resolution + 4 obligation/hold acts + 1 quarantine re-admission. The action-path
count is a source interpretation documented below, not an automated endpoint
census. References to three dispatch acts in its old helper comment are stale:
the source currently has five. No inference about all future platform acts is
made from this count.

The actual Escalations component was exercised under jsdom with fake HTTP and
six behavioral cases. Ordinary click and Enter do not issue its request;
short Space and early pointer cancellation do not either. The 900 ms Space or
pointer hold issues the request **before release**. The simulated POST is refused
409, so this establishes client behavior, not a backend commit. Other act files
have source evidence only in this packet. [Probe and limitations](probe-result.md)
and [source hashes/timer sites](inventory.json).

This confirms a reason for the founder's selected change: required key timing
excludes keyboard interfaces that cannot reproduce a sustained hold. WCAG's
keyboard guidance explicitly discusses this case. The new path requires real
browser/AT verification; jsdom and an axe pass cannot establish it.
[W3C keyboard guidance](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html)

The optional-hold alternative was already declined in answer 23. It adds another
input path and parity burden with no established benefit here. Simply shortening
the timers would preserve the accessibility conflict and would not implement the
decision. No new choice between those alternatives is requested.

## Exact candidate and authority

[Proposed design addendum](design-addendum-candidate.md) is the exact candidate
for the locked design amendment. It preserves old text as history and explicitly
supersedes duration, hold-only activation and their guard requirements. The
candidate's authority remains founder answer 23 and the reserved amendment act;
it is not ratified merely because it is written here.

The standing current design at `design/console/DESIGN.md:679–724` and `:777–779`
still mandates the opposite interaction. Its §11-A33 conflict between 900 ms and
3000 ms for grave acts becomes obsolete under the chosen untimed rule. Other
design questions survive. In particular, A31's layout, A28's capped audience
read, A32's freeze recording/wording questions and A34's override emphasis do not
gain an answer from removing a timer. The existing A44 last-inch consequence
sentence stays attributed to its ratification; its old A31 question is history.

D10's proposed routine-copy delegation is still pending and reserves approval
consequences. The existing A43 hold-label class therefore needs an explicitly
attributed replacement during R6; ordinary regression-test permission cannot
amend that class or its scanner. [Draft control labels](control-copy-candidate.md)
make those replacements reviewable now. They are proposals, not deployed copy or
an expansion of D10. The already approved intake disclosure is unaffected and
does not need another wording decision.

## Current action inventory and preserved meaning

Source line references describe this working tree, including the frozen,
unlanded approval cure. They are not claims about clean main.

| Action path | Source entry | Current request identity/values | Meaning and reason requirement to preserve |
|---|---|---|---|
| Approve notice | CaseRoom.tsx:485 | notice ID, reason, review commitment | Session signer; exact reviewed content/audience; visible reason required. Approval is not delivery. |
| Refuse notice | CaseRoom.tsx:791 | notice ID, reason | Terminal refusal; own reason, separate from approval. No claim that the drafter was told. |
| Stop campus sends | ConsoleShell.tsx:317 | freeze endpoint, reason | Campus scope, session actor, recorded episode. Preserve actual server scope and refusal behavior. |
| Resume campus sends | ConsoleShell.tsx:317 | lift endpoint, reason | Same scope; lifting does not resend anything. A reason remains required. |
| Acknowledge page | Dispatch.tsx:243 | page ID, empty body | Session actor; no reason required. Acknowledgment does not close underlying breach. |
| Close assignment acknowledgment on behalf | Dispatch.tsx:301 | assignment ID, reason | Actor's own act for the absent assignee; never the assignee's statement. |
| Reassign | Dispatch.tsx:378 | assignment ID, new assignee, acknowledgment minutes, reason | Old closes under dispatcher; new assignment has its own clock. Review all proposed values. |
| Acknowledge own assignment | Dispatch.tsx:476 | assignment ID, empty body | Assignee-only statement; no new reason requirement. |
| Assign case | Dispatch.tsx:528 | card ID, assignee, acknowledgment minutes | Named handoff; no reason currently required. Assignment does not prove work began. |
| Resolve last-inch task | Escalations.tsx:145 | task ID, reason | Human claim of contact; never wire proof. |
| Confirm emergency handoff | Holds.tsx:332 | card ID, reason | Existing state eligibility; confirms reaching channel, not an answered call. |
| Discharge audience obligation | Holds.tsx:407 | card ID, audience slot, reason | Existing live-notice exclusion; ends an obligation, not proof anyone was told. |
| Resolve live notice | Holds.tsx:460 | notice ID, reason | Eligible notice ending; held rows end unsent, not recall of delivered content. |
| Resolve overdue task | Holds.tsx:509 | task ID, reason | Records response to an escalation; does not alone clear every card hold. |
| Re-admit quarantined report | Quarantine.tsx:155 | quarantine ID, reason | Real intake re-evaluates cap/lexicon; keep admitted versus overflowed result honest. |

`Holds.tsx` is the overlay/obligation/notice/overdue-task surface. An early
progress update mistakenly called it retention holds; no retention functionality
was inspected or changed. Approval's current keyed review/commitment cure remains
frozen. The other request bodies are not evidence that each already binds a
complete reviewed artifact. The implementation must establish the appropriate
target/version/value binding for each act, without claiming the existing timer
or a client-only summary proves it. No new hidden-person-list access is granted.

## Implementation sequence after the necessary reserved acts

1. Record the selected interaction with retrievable founder attribution and
   enact the locked-design and exact-copy amendments. Preserve old provenance;
   do not disguise proposed labels as existing A43 wording. D10 and the R1/R2
   session/sequence dependencies retain their own boundaries.
2. Define a small shared review state and native activation primitive, with
   action-specific adapters for these 15 paths. Keep reasons and editable values
   out of the committed review until the user deliberately opens it. Any later
   relevant edit or changed target invalidates confirmation; cancellation or
   return to editing has an obvious path. Do not require an extra ceremony to
   dismiss a review.
3. Preserve the approval commitment cure's exact dependency binding and private
   opening. Verify the needed server compare-and-set/version checks for the
   remaining acts. A stale target is a useful refusal, never silent rebinding.
   Preserve existing two-person correction/witness rules separately from the
   number of UI activations. Do not invent a universal persistence or signing
   mechanism where a specific existing state check supplies the guarantee.
4. Replace the duration and timer-mandating safeguards through the reserved
   checker lane. Retain their subjects, typed-reason coverage, identity checks,
   contrast and other design guards. Add behavioral witnesses for the new
   guarantees before removing the old duration assertions. There must be no
   landing whose only cure for a red timer check is dropping the protected act.
5. Run appropriate component/server checks and the full oracle; obtain ordinary
   independent review. Qualify keyboard, pointer, touch and representative AT
   behavior in real browsers, as well as focus, responsive layout and reduced
   motion. Do not defer a known accessibility defect to the comprehensive pass.

The relevant existing duration witnesses are
`packages/spine/tests/test_console_design.py:740`, `:780` and `:993`.
The same module owns the six-file `ACT_PANELS` census at `:74`; the typed-reason
guard imports that census in `test_reason_visible.py`. Native activation may
change source shapes that those checks recognize: adapt them deliberately and
retain negative witnesses, rather than gaining green through a missed pattern.
Token/CSS sites are `console-tokens.css:160–163`, `:456–484`, and
`console-shell.css:441–480`, `:763–804`. Remove the unused duration/ring
authorization mechanism after its replacement is verified. Preserve ordinary
decorative motion unless another accepted design requirement changes it.

## Demanding acceptance for this change

* **All 15 current paths:** signed-out/ineligible behavior, correct target,
  required-versus-not-required reason, current values, consequences and result
  are verified. No reason is added to acknowledgment/assignment by accident.
* **Before confirmation:** opening review, editing, focus movement, Enter in a
  reason field, timer passage and pointer-down issue no act. Cancellation and
  return to editing issue no act. The opening event cannot activate the newly
  rendered final control. No default focus on the committing control.
* **Deliberate native activation:** a fresh explicit activation of the final
  control can perform the authorized act via pointer release, Enter, Space and
  supported AT activation, without key duration or timing precision. No second
  request from pointer/keyboard event duplication; ambiguous responses retain
  uncertainty and reconcile without silently repeating a consequential act.
* **Review integrity:** change content, actual recipient membership with an
  unchanged count, target version, proposed assignment values or actor while a
  review is open. Confirmation must be invalidated or refused; it cannot approve
  unreviewed state. Session expiry and concurrent acts remain server-enforced.
  Client component tests alone cannot establish these properties.
* **Access and usability:** perceivable focus, coherent reading order, associated
  reason/errors, meaningful native button names, accessible cancellation and
  announced status changes. Verify actual layouts at 320 CSS px/zoom, touch
  operation and reduced motion. No color-only distinction, clipped consequence
  or visual seal unsupported by a server record. AT/browser coverage is recorded
  by named configuration; no blanket accessibility claim from a test count.
* **Human independence:** correcting under freeze retains the independent second
  human or the complete registered-channel artifact-bound fallback. Two clicks,
  two accounts controlled by one person or a hash copied by the requesting
  approver do not discharge that requirement. A correction-under-freeze journey
  is separately qualified before being claimed; this inventory does not show a
  complete UI for it already exists.

## Limits and explicit stop

No product/canon/safeguard was changed. The full oracle was not rerun against
unchanged product bytes; its prior approval-copy refusal remains. No new model,
provider, database, browser or infrastructure activation occurred. No vault,
protected lane, sheet, secret or parked package was read for this preparation.
All four parked packages and doctrine's founder-held HOLD remain parked.

The untimed policy is settled. Exact candidate wording, replacement guard/code
changes and the resulting reserved landing remain to be handled in the founder
window; they are not silently approved by this packet. No new consequential
policy fork was found that requires reopening answer 23. Continue independent
authorized preparation while the earlier seven requests await answers; do not
advance dependent implementation or a landing from this report-only turn.
