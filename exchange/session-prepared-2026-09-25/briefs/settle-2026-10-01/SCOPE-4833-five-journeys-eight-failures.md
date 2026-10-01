# SCOPE — investigator 4833: the five journeys against the eight failure paths — who owns each cell

Read `COMMON.md` (beside this file) whole first; it binds you. This is the sweep most likely to find what nobody has named. Be concrete about the person in each cell.

## The matrix (5 × 8 = 40 cells; split a cell when two different people are in it)
**Journeys:** J-1 a member REPORTS a problem (web and SMS; includes a person in distress and a bystander) · J-2 an operator ACCEPTS responsibility (triage, routing to the named owner, approval, send, correction) · J-3 a recipient RECEIVES protective guidance (the notice, its link, the last inch, corrections, their language, their access needs) · J-4 a maintainer RECOVERS a failed system (dead letters, worker restarts, database restore, key rotation, a provider outage, runbooks) · J-5 a verifier ESTABLISHES what happened (the export, the published CLI, timestamps, a stranger with no account).

**Failure paths (the founder's list):** (1) **distress** — the person is frightened, hurried, in danger, or writing about self-harm or violence; (2) **inaccessible interfaces** — no JavaScript, a screen reader, low vision, low literacy, another language, no smartphone, a shared or public device; (3) **interrupted sessions** — a lost link, an expired session, a closed tab, a device change, a crash mid-approval or mid-send; (4) **absent staff** — the named owner unavailable, the on-call unreachable, nobody signs, the founder absent; (5) **stale approvals** — the audience moved, criteria changed, a token expired, a freeze began, the approver left; (6) **failed delivery** — provider down, the carrier never delivers, a bounce, a suppression, quiet hours, a storm of failures; (7) **privacy** — who can see whom, exports, logs, links as bearer capabilities, retention and shredding, the reporter's identity, a small audience that identifies a person; (8) **appeal** — a person contests a not-campus verdict, a decline, a throttle, a suppression, a wrong or harmful notice; a harmed person's standing; an operator contests a machine judgment.

## For each cell, establish from the bytes
1. **The promise** — the covenant or canon sentence that speaks to this person in this failure (quote it with file:line from `origin/main:1_Vision.md`, `ARCHITECTURE.md` §5, `GROUNDWORK.md`'s ACs, `3_Engineering.md` where it binds product behaviour). If canon is silent, say "canon silent" — that is itself a finding.
2. **Today** — what the platform does for that person at `origin/main` (and what the ten unit branches will change): the route, page, reply or task they meet, in plain words; the ledger row id and state if one exists (`origin/main:exchange/CAPABILITY_LEDGER.md`); `design/ACCESSIBILITY_MATRIX.md`'s row for interface cells.
3. **The owner of the gap** — the unit in `PROGRAM-PHASE-1.md` / the THIRD STOP (name and state), a ruling, a reserved question, the activation sheet — or **NO OWNER**.
4. The common columns (complete version; who took the smaller road; decider; reversibility).

Id form: `J1×distress`, `J3×failed-delivery (a)`, … One row per cell or sub-cell. A cell that is honestly fully served gets a row too (state "served" and the witness) — the founder wants the picture whole.

## Then
- **The cells with NO OWNER**, most serious first, each with one sentence a founder could read aloud about the person.
- **Handoffs without an accountable owner or an honest state:** every point where responsibility passes (reporter → intake → triage → owner → approver → sender → provider → recipient → last inch → resolver → verifier; and worker → maintainer on failure) and nobody is named, or the state shown to the person is not what is true (e.g. "it will be picked up" with no alarm; "sent" for provider-accepted). One row each.
- **What a person would need that no journey names** (e.g. a guardian or proxy acting for someone; a person with no phone and no email; a reporter who wants to withdraw a report; a recipient who wants to know why they were told; a person wrongly named in a report).

Read: `1_Vision.md` whole; ARCHITECTURE §5 (lines ~200–900 on `origin/main`) for the promise sentences; the ledger whole; the accessibility matrix whole; the program's unit index; the journeys' tests' docstrings (`packages/spine/tests/test_journey_*.py` heads) for what each journey covers; `web/src` page files and `packages/spine/api/app.py` routes for what a person meets. Run nothing.
