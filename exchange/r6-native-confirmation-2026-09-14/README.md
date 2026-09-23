# Current candidate — v6 cure

The current frozen patch is `73f81f6cd9a3779e45c2c07ee4177723a4c6444a926474a0187188f8afdf89de`.
Read [the v6 cure and evidence](v6/README.md) first. It corrects independently
measured timestamp-normalization and pending/result-focus defects. The current
component run passes 109 cases; review and browser qualification remain
independent. The former full packet is preserved verbatim in `v5/`.

The preceding maker report follows as history. Its c0f690 patch and 66-case
run are superseded by v6, and its earlier readiness statement does not approve
that predecessor in the face of the later measured defects.

---

# R6 native confirmation — first contact-task adapter

2026-09-14. **T0, off-cliff, report-only candidate preparation.** This maker
changed only this exchange directory. No product/canon, index, ref, remote,
reserved safeguard or parked campaign package was changed. The founder's Q6
approval supplies the chosen interaction and exact control labels; its reserved
enactment remains separate. This packet is one of the fifteen action paths,
not completion of R6 or a landing verdict.

The frozen five-target patch is [candidate.patch](candidate.patch), SHA-256
`c0f6905e16132bdce2b673ed1a613cb291e2944469b8fc8bab30bf35a10df907`.
[source-manifest.json](source-manifest.json) binds its original and candidate
files plus three finite support files. All original hashes still match; the
two new target files remain absent from the actual product tree. The current
implementation is exclusively `candidate/web/src/console/`. Early fragment
text and predecessor overlays are preparation history, not active inputs.

## What the candidate does

`ReviewConfirm.tsx` owns a small native interaction: explicit preparation,
review, distinct confirmation and outcome. The adapter supplies immutable
scalar proposals, an explicit revision, server preparation, review rendering,
submission and outcome classification. It is not a generic authorization,
persistence, signing or recipient-access engine.

The review opener and final button are different DOM nodes. The opening click
cannot commit; focus goes to the review heading, never automatically to the
final button. Native `type=button` click activation carries pointer, keyboard
and assistive-technology behavior; no timed input handlers remain in this
adapter. Back preserves the reason; cancellation clears it and returns focus
to the reason input. A pending review can be cancelled, and an old response
cannot replace a later review. Relevant changes invalidate permanently until
a fresh review, including a change that is then restored to its old value.
A synchronous ref check prevents duplicate submission before React rerenders.

`Escalations.tsx` uses the proposed server maker's authenticated
`POST /api/console/escalations/{task_id}/resolve-review` with `{reason}`.
It validates the response's ten task fields, all five existing whoami fields,
reason and opaque commitment. Every task field must match the queue proposal;
a stale queue instead receives a truthful reload instruction. The returned
actor must match operator ID, handle, display name, tenant ID and seat. The
human sees readable identity and context, not raw actor/tenant UUIDs. The final
control repeats the accountable name and reason requirement beside activation.

Final submission sends exactly the returned reason and `review_commitment`
to the existing resolve route. It never sends a caller-selected resolver.
Completion requires the exact seven-field success shape with matching task,
notice, member, opening reason, high-need value and actor handle, plus an
ISO-shaped parseable recorded timestamp. A bare HTTP 200, malformed body or
wrong context does not award success. The parent owns a persistent attributed
status and focus target across the subsequent queue reread, including an empty,
malformed or failed reread. It does not remove a row merely from local memory,
claim a delivery, or display a chain seal.

An unknown transport/server outcome remains locked for the mounted action,
even after dismissing review or editing values. There is no silent retry and
no inference that absence from the open queue proves this attempted act
succeeded. This client lock is not durable cross-navigation reconciliation;
that limitation remains explicit. Application response statuses 401, 404, 409
and 422 are treated as definite refusal according to the server maker's
endpoint inspection. Other unsuccessful statuses remain uncertain.

## Evidence and limits

Final finite commands used the verified Node **v22.23.2**, local Vitest
**4.1.10**, jsdom and installed dependencies, with no installation or network.
`prepare.py --name candidate-05` made a named exchange-only overlay, copied
only the five candidates and three support files, and linked existing
`web/node_modules`. Its manifest records the exact source population.

* [tests-05.txt](tests-05.txt): **66/66 cases passed in two test files**, exit 0,
  2.21 seconds. These comprise six shared-component cases and sixty
  Escalations cases, including preserved read/high-need/age/refusal/axe cases.
  Coverage includes native-click preparation, no pointer-down/time commit,
  distinct controls and focus, all ten observed task fields and five actor
  fields, change-and-restore, cancelled preparation races, blank/invisible
  reasons, cancellation, synchronous duplicates, malformed reviews/results,
  unknown outcomes, and durable success focus through three reread outcomes.
* [types-05.txt](types-05.txt): the overlay's strict, finite TypeScript check
  exited 0 with no output. It is not the complete application's build.
* [baseline-final-test.txt](baseline-final-test.txt): the final exact test
  source against the old Escalations implementation fails the distinct-review
  witness at the missing native opener. One selected case fails; the other
  sixty-five were not selected. This is not a claim that tests were committed
  before the candidate implementation.
* [latch-negative.txt](latch-negative.txt): removing only the final entry's
  direct busy/outcome ref checks makes the synchronous activation witness
  fail with **two calls instead of one**. This proves that witness detects the
  in-progress race the root reviewer found. The final implementation passes it.
* `git apply --check --whitespace=error candidate.patch` exited 0. No patch
  application occurred in the actual repository.

Earlier numbered captures remain history: initial 36 cases passed with a test
mock typing failure; later 65 cases passed with a literal-type fixture error.
The two test-only typing corrections and parent focus correction are present
in the final sixty-six-case source. Captures are not substituted or erased.
Axe explicitly reports color contrast **incomplete**, not passed.

These are client/component witnesses using fictional HTTP fixtures. They do
not prove the HMAC producer, live session/role enforcement, PostgreSQL CAS,
server/client integration, actual assistive technology, full reflow or the
full application's release. The root's independent browser investigation and
the separate server binding candidate have their own evidence and scope. The
root found the original post-success focus loss; this packet fixes it and
adds durable component witnesses, while the root rechecks actual browser
behavior against frozen bytes.

The existing timer-mandating design guards still need their expressly
reserved replacement; no safeguard was skipped or weakened here. The complete
oracle was not run while the root's Q13 protected-file scanner question is
pending. All fifteen paths, full oracle, actual browser/AT qualification,
ordinary independent review and the real landing door remain separate work.

## Wording classification for independent review

The ratified exact controls are “Review contact claim”, “Close this contact
task”, “Back to edit” and “Cancel review”. Existing contact consequence and
human-claim/evidence-limit text are preserved. Q6 expressly removes “The hold
is the weight.” The old preemptive “sealed” suffix is removed; a UI review
cannot establish a folded chain seal. Current source comments describe R6;
obsolete timer comments remain in source history instead of falsely describing
this implementation.

The following are proposed **routine truthful status/recovery or neutral
labels** under the selected D10 bounds, pending two independent classification
and truth checks, not a manufactured new founder decision:

* “The close request’s outcome is unknown. Check the task’s recorded outcome
  before taking another action.”
* “The proposal changed. Return to editing and review it again.”
* “The contact task changed. Reload the last inch before reviewing it again.”
* “The record is being reloaded.”
* “The contact task was closed by {name}. Reloading the last inch.” and its
  measured reread outcomes, “The last inch has been reloaded.” / “The last inch
  could not be reloaded.”
* Neutral task/notice/identity/reason field labels and “Yes”, “No”,
  “Not available”. Existing lexicon supplies known state/reason wording.

“The review is unavailable.” is the already selected W6. The existing A44
close-refusal fallback and server detail remain, limited to the inspected
refusal statuses. No new permission, outward/safety instruction, privacy/legal
assurance, consequence or evidentiary power is introduced by these status
sentences. The initial D10/design/authority enactments remain reserved as
already recorded; this classification does not enact them.

**Candidate ready for independent review. No landing approval is claimed.**
