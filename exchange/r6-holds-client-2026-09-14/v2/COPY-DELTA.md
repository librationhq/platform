# V2 copy delta — proposed, not enacted

15 September 2026. Root-coordinated maker successor. V1 COPY.md and its historical
classifications/findings remain unchanged. This delta resolves the independently
reported distinction between a reviewed proposal and a result known to have been
recorded. It changes no consequence, policy, actor, wire reason or server act.
Two independent classifications of the exact new wording remain required.

Every retained request, whether pending, refused, unknown or completed, now has:

> Facts and proposal reviewed before this request

Only a validated successful response gains the separate heading:

> Record returned for this request

The shared review facts use these exact label replacements in fresh reviews and
retained history alike:

| V1 label | V2 label |
|---|---|
| Current obligation status | Reviewed obligation status |
| Resulting obligation status | Proposed obligation status |
| Current notice state | Reviewed notice state |
| Resulting notice state | Proposed notice state |
| Current audience status | Reviewed audience status |
| Resulting audience status | Proposed audience status |
| Queued deliveries to withdraw | Proposed queued deliveries to withdraw |
| Resulting task state | Proposed task state |
| Recorded card escalation hold | Reviewed card escalation hold |
| Recorded hold after this action | Proposed card escalation hold |
| Current open tasks | Open tasks in this review |
| Reason as recorded | Proposed recorded reason |
| Operator handle as recorded | Proposed recorded operator handle |

The unchanged consequential explanation is now explicitly labelled `Proposed effect`.
A retained `notice_active`, proposed `notice_resolved`, proposed `discharged` or
Python-stripped reason/handle is therefore never labelled a newly observed write.
The verified response's actual actor remains `Recorded by`, under its distinct
returned-record heading. The actual current public row retains its current-read
wording. No old review is used as a replacement for that read.

The reported stale2→1 recovery loop is addressed with exact new wording:

> Reload holds before preparing this action again.

and the native recovery control:

> Reload holds for a new review

This appears for a recognized application preparation/final 404 or 409, or a
prepared snapshot that does not pass the existing strict parser against its read.
The operator explicitly requests a new public read; no final request is retried.
The same old read cannot be used to open another review. Successful reread replaces
that read context; failed reread preserves raw draft state and unresolved attempts.
A malformed or incompatible server response can remain unverifiable after a read;
this copy and control are a recovery path, not a promise that every server/session
problem is fixed by refreshing Holds.

The earlier runtime freeze9b0b618e used all temporal labels above except the final
two projection replacements. Root identified that remaining ambiguity before
final copy freeze. Its exact source is preserved in prior-runtime-9b0b618e/Holds.tsx.
The final runtime4b8a5139 includes both projection labels and their explicit tests.
All other v1 copy and its unresolved enactment/classification requirements remain.
