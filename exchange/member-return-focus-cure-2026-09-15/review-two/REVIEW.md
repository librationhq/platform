# Independent focus-cure review two

**APPROVED FOR BOUNDED PREPARATION.** I found no blocking defect in the exact
focus-restoration change. This is a frontend source/jsdom verdict, not a native
accessibility, authentication, deployment or landing approval.

Reviewer `/root/member_continuity_scope`, 2026-09-15; T0/off-cliff,
exchange-only. I authored none of this focus cure and read no peer review. My
earlier HTTP harness work is separate from this implementation review. I read
the complete implementation diff, five connected implementation modules, the
original investigation and tests, and root's baseline/candidate records.

## Exact source and executed checks

I verified all 16 entries in `REVIEW-INPUTS.json`, whose SHA-256 is
`5e7782bbf9ee5908dfc0aa3d4fe88e8b323136c5830438a1a1166904333351d4`.
The sole implementation change against client07 is `MemberReport.tsx`, SHA-256
`4940767bd96a5d0d74d52ce7c023c014709c0e735bf5bd91606c6f7d60b4a87d`.
The relocated `run_checks.py` was captured as evidence and never executed.

Root's preserved 55-test baseline reports 53 passes and two failures: same-scope
window and hidden-tab editing position. Its candidate reports 55 passes and
TypeScript exit 0. These are two failing tests, not three; the window test has
two failing soft assertions.

My isolated copies then produced:

| Independent run | Actual result |
|---|---|
| All seven frozen test files | 55 passed, zero failed/skipped/todo; TypeScript 0 |
| Five reviewer-authored probes | 5 passed, zero failed/skipped/todo; TypeScript 0 |

Both runs invoked the existing Node/TypeScript/Vitest cache directly with
explicit `--configLoader runner`. Commands and logs are in `rerun01/` and
`probes01/`. All 16 maker inputs, the runtime fixture copies and the five probe
implementation copies remained unchanged. `EVIDENCE-CHECK.json` binds these
comparisons and runtime records. No installs, services, API/database calls,
product/Git edits or maker-file changes occurred.

## Why the boundary holds

At lines 31–44, the host captures only a focused textarea inside its own report
region, while the current submission is in the editing phase. The saved value
contains selection start/end/direction and the existing submission reference.
It contains no detached DOM node, copied narrative, credential or new persisted
identity. The existing session owner continues hiding the report during checks.

At lines 16–28, restoration consumes that saved position once. It requires a
ready view, the exact same submission object, editing phase, visible document
and focus on the body. The existing `reportSession` creates a different
submission when tenant/member/session scope changes and disposes the previous
one. Thus matching display names or member IDs cannot transfer the saved range
into another session. The textarea lookup is scoped to this host's region.

The `focusin` listener at lines 46–54 clears the pending position when another
control is chosen. My additional probe focuses an outside control and then
blurs it back to the body before context resolves: focus still stays on the
body. This checks remembered user intent, beyond the existing test where the
other control remains focused. Restoration uses `preventScroll`; actual native
scroll behavior remains unmeasured.

The other four independent probes pass for unmount/remount during a pending
check, replacement of the owner prop with an identical identity, overlapping
focus/pageshow checks with a late stale response, and logout during a pending
check. A new host retains the same owner's lawful draft but does not inherit
its previous host's focus coordinates. A different owner receives neither
draft nor focus. Auth actions clear the saved position; stale responses do not
revive disposed text. Listener cleanup is symmetrical.

The cure changes no context validation, authentication request, scope header,
submission body, receipt parsing or server authority. The existing ready-only
rendering rule remains in place. I found no privilege expansion or new
credential/text duplication in this delta.

## Remaining limits

The guarantee is editing-phase return within the same mounted host; it does
not promise selection retention for other submission phases or route remounts.
My checks use jsdom and stub context transport. They do not establish browser
event ordering, visual focus/scroll behavior, assistive-technology announcements
or native cookie policy. Root separately reported the focus01 HTTP successor
passing three unchanged scenarios with four receipts and four refused requests;
I did not independently execute or re-review that run here.

The existing backend refusal, statement-snapshot authentication limit and
unfinished member journey remain unaffected. No ground-subject or
quarantine-normalizer cure was inspected, composed or retried.

I used the review skill's full-diff, checklist and evidence-based finding
discipline. Its global telemetry, Git, external CLI, auto-fix and broader
delegation steps were outside this explicitly bounded review and were not run.

Review complete. Root owns the next integration/native-verification decision;
no further runtime is armed by this reviewer.
