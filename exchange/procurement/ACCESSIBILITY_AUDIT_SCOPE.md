# Scope — the professional accessibility audit (AC-7)

*Prepared 2026-09-30 by investigator 4707 for the accountable hand, under ruling 141. The founder makes the contact and the contract; the hand contacts no one. Everything the auditor sees is fictional.*

**Why this audit exists.** The platform's accessibility floor (AC-7) is judged by whether a person completes a task, not by conformance alone. A page can pass every automated check and still lose keyboard focus, or never announce a result to a screen-reader user. Either one fails the floor. The ratified plan divides the work:
- the hand writes the task scripts;
- the founder runs informal smoke passes during the build, by keyboard and with VoiceOver;
- one hired professional certifies the manual runs.

**What we ask.** Perform and certify **72 manual task runs**: the floor's 24 critical journeys, each in 3 modalities, across **four assistive-technology pairs**. (A modality is a way of using the product. An assistive-technology pair is a screen reader paired with a browser and a platform.)
- The floor names the four screen readers: NVDA, JAWS, VoiceOver, TalkBack.
- The auditor names the browser, platform and version paired with each, and records them on every run.

**Owed before the contract is final.** The names of the 24 journeys, the three modalities, and how the 72 runs spread across the four pairs. No permitted source lists them.
- The platform's own accessibility clause names eight task families: report · emergency redirect · own record and appeal · triage · route and assign · compose and approve · delivery inspection · correction.
- It also names three kinds of evidence: keyboard only · screen reader · zoom and reflow.
- The eight families do not reduce the 24 journeys.

**What the auditor is shown.** One fictional campus with fictional people, and no real person's data, ever. Each run is bound to one named product commit.

The web surfaces that exist today:
- the report page `/`, with its emergency redirect and the standing safety line;
- `/emergency-help`;
- the operator console `/console`, entered with a fictional operator sign-in: queue, dispatch and assignments, escalations, quarantine, and send posture;
- the selected-card view: evidence, notice approval and refusal, holds, the ledger, and a read panel of late-disposition obligations;
- the server-rendered notice page `/n/{token}`, which does not yet show the notice's content;
- the email opt-out page `/stop-email/{token}`;
- error and fallback pages.

Not built yet:
- screens for ten operator acts that today exist only as API routes: ratify, route, not-campus, attest verification, corrections, confessions, reopen, work-order close, withdraw, instruction;
- screens for three emergency-handoff acts, which have none either;
- the member's own record and appeal.

New operator screens land marked "DRAFT, not locked" until the founder locks them, and member pages get one design round first. So the audit of each journey starts when its surfaces exist.

**What the auditor delivers.**
- **One record per run.** It binds the observation to the product commit: route, state, viewport and zoom, browser and version, assistive technology and version, input modality, steps, expected result, observed result, each defect, and the retained evidence.
- **Separate evidence for each of:** keyboard completion, screen-reader comprehension, focus recovery, the announcement of an asynchronous result, and zoom/reflow. This holds even inside one run.
- **Blocked is recorded as blocked.** A journey stopped by a missing screen is never recorded as passed.
- **Raw counts and failures.** A summary alone is not enough.
- **A signed statement** naming the commit and the 72 results.

**What is not asked.**
- The automated scans, the six degraded profiles and the one-bar network profile. These are the hand's browser-driven runs.
- The CDC Clear Communication Index scoring of outbound templates, or the WCAG matrix's manual column, unless the founder adds them.
- Native mobile apps. None exist.
- How the product renders in SMS or email clients.
- A VPAT or ACR (the formal accessibility conformance reports). Those are Phase 2.
- Fixing anything.

**Effort, in the floor's units.** 72 manual runs across 4 assistive-technology pairs. The ratified envelope is about $3–8k for the professional audit, and about $100 for a JAWS licence.

**What the founder decides in the contract.** Ruling 141 leaves the rest of Q12 (access and review windows) deferred until he raises it. These decisions fall under it:
- how and when the auditor reaches the product, which today runs only on the build machine;
- confidentiality;
- how findings are reported: format, recipient, severity scale, re-test rounds and their price, and any later reuse of the report;
- whether the matrix column or the CDC scoring is added.

## Attachments
1. The floor of record, AC-7: the AC-7 row and the shared measurement law of `exchange/MERGED_FLOORS_PROPOSAL.md`, and the AC-7 clause of `GROUNDWORK.md`.
2. `design/ACCESSIBILITY_MATRIX.md`, the 50-row WCAG 2.1 A/AA inventory. All 50 rows read NOT VERIFIED. It is dated to its own snapshot.
3. The enumeration of the 24 journeys, the 3 modalities and the pairings. Owed.
4. The per-run record template. Owed by the hand.
5. The fictional campus description and the fictional operator sign-in. Given at audit time.
6. The task scripts, listed below.

## The task scripts the auditor will run
**Existing today: none.** None of the 24 scripts exists. These related files exist, but they are not task scripts:
- `web/src/a11y.test.tsx`, automated checks in a simulated browser;
- `packages/spine/tests/test_readability_floor.py`;
- the five journey tests, `packages/spine/tests/test_journey_1_member_reports.py` through `test_journey_5_verifier_establishes.py`. They walk the journeys through the API, not a screen.

**Owed, by the ledger row that owes each:**
- the 24 scripts, the one-bar profile and the six degraded profiles: **G-A7-b**;
- the operator screens the journeys need: **G-A7-a**;
- the member's own-record door: **G-A13-a**;
- the appeal: **G-A13-b**;
- the departed member's door: **G-A13-c**;
- the matrix document: **G-A7-c**;
- the auditor's 72 runs themselves: **G-A7-d**, WAITS-FOUNDER.
