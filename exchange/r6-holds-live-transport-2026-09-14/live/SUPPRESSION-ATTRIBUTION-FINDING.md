# Delivery cause is not established by its state

Root P2 finding, 15 September 2026; exact actual-browser/API/PG witness here.

After ending notice445095a3…82efd, CaseRoom displayed one SMS as “they texted
STOP — honored ahead of the roster”. No opt-out request was submitted. Final
database delivery31ae21ad…974a instead records `notice resolved: never sent —
Fictional notice ending review.`; its staged suppression575ccb01…8a76 has
`why: notice_resolved`. Two sending rows were untouched.

Root cause: snapshot CaseRoom.tsx:284–297 chooses the lexicon sentence solely
from `endpoint_suppressed`. The existing lexicon entry at329 describes STOP.
Actual `packages/spine/console/notice_read.py:140–158,312–319` aggregates only
notice/channel/state/count, with no suppression-cause evidence. It cannot
establish that a recipient acted, even though the state itself is accurate.

First-best: preserve aggregate privacy and make the presentation claim only what
this read establishes; add a bounded cause-specific aggregate only if its producer
can establish an unambiguous cause across every supported suppression writer.
Existing STOP wording applies only to established STOP evidence. An immediate
generic factual explanation needs the selected D10 classification/enactment lane.
The existing raw-state fallback is a narrower honest interim alternative, but is
less understandable. Do not infer cause from unrelated current preferences or
expose recipient identities/free-form private details to fill this gap.

This is an implementation/attribution defect, not a ruling that STOP should be
ignored. No lexicon, reader or product source was changed by this finding. The
record binds source hashes in verification.json; a finite producer/consumer cure
and independent checks remain required. A false cause is not accepted merely
because the underlying action/record pair was correctly verified.
