# Workstream map — engineering work recorded since 2026-09-14

- **Written:** 2026-09-24, by a report-only investigator (claude-opus, delegated; not the accountable hand; not a door).
- **Tip verified before any reading:** `git rev-parse --short HEAD` printed `c484288d` (required `c484288`), so the tip had not moved at the start. It moved later; see the notice below.
- **Method:** read-only. Stdlib shell/python only, to list, grep, hash and read. No candidate or product module imported or executed; no test, docker, psql, network, or launcher run.
- **Walls held:** nothing opened under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, `~/Work/libration-campaign/build/`, `~/Work/Libration Docs`, or the c380 worktree.
- **Sources, in order:** (1) `exchange/checkpoint-2026-09-23/HANDOFF.md` and `exchange/checkpoint-2026-09-23/AUTHORITY-AND-STATE-REVIEW.md`; (2) `exchange/BUILDOUT-CONTINUATION-2026-09-15.md`, read tail-first; (3) `exchange/` packet directories dated 2026-09-14 onward, README/OUTCOME/REVIEW files only as needed.
- **Status vocabulary (never blurred, never upgraded):** `preserved code` · `component evidence` · `refused` · `failed run` · `integrated` · `landed on main`. Where the record's own words carry weight they are quoted.

*This file is written incrementally; entries appear as each workstream is finished. If it ends abruptly, the investigator was stopped mid-turn.*

> **⚠ TIP MOVED DURING THIS INVESTIGATION — read this first.**
> - **What happened:** `c484288d` was verified at the start (about 00:5x IST, 2026-09-24). While I worked, another hand committed two changes to this worktree's branch `claude/checkpoint-continuation-20260923`, and HEAD became `1779ec0e`:
>   - `b021ccb3` (01:21 IST): "exchange: the source12 dispatch11 instrument review, its enabling-only successor, the runtime restoration packet, and the Q13 fork".
>   - `1779ec0e` (01:24 IST): "exchange: the living-loop runtime restored byte-identical to RUNTIME-v2, with its door and its record".
> - **What this map describes:** the tree at `c484288d`, plus the untracked files I observed, at the times stated.
> - **What I did not do:** I did not read the contents of those two commits or re-verify any status at the new tip. The brief says to stop if the tip moves. I learned of the move only after the entries were written, so I stopped investigating and finished only the closing sections, as of `c484288d`.
> - **Entries these commits bear on, judged by file names only:**
>   - **M-4:** now has `candidate12/phase-rehearsal-v1/INSTRUMENT-REVIEW.md` and `INSTRUMENT-REVIEW-LENS2.md`, a `phase-rehearsal-v2/` enabling successor, and `candidate12/precheck/`. At 01:26 there was also an untracked `phase-rehearsal-v2/ENABLING-REVIEW.md`. **M-4's "no independent instrument review" statement may therefore be superseded.**
>   - **Q13 fork, runtime restoration packet:** `FORK_Q13_2026-09-24.md` and the restoration `README.md`, `RESTORATION-PLAN.json` and `restore.py` are now committed (`b021ccb3`). `RESTORATION-REVIEW.md` and `RESTORATION-RESULT.json` are committed in `1779ec0e`.
>   - **F-4 and M-4:** the commit subject claims the runtime was "restored byte-identical to RUNTIME-v2". **I have not verified that claim.**
>   - **M-5:** `candidate02/SOURCE-REVIEW.md` was still untracked at 01:26.
>   - **Source12 worker adapter:** an untracked `monitoring-wait-source12-v1/INSTRUMENT-REVIEW.md` appeared.
> - **"untracked" labels below:** they were true when I read those files. Some of those files are now committed, as listed above.
> - **Final check** (HEAD still `1779ec0e`): two more untracked items had appeared, which I have not read. They are `inference-attention-2026-09-23/budget-integration-preparation/candidate03/` (a finalization successor; it bears on M-5) and `inference-whole-pass-2026-09-23/candidate12/phase-rehearsal-v1/INSTRUMENT-REVIEW-LENS2-CURE.md` (it bears on M-4).

## How to read this map

- **Scope.** "Workstream" = one coherent engineering objective with its own packet(s). The ledger `exchange/BUILDOUT-CONTINUATION-2026-09-15.md` (160 headings, 4,984 lines, 2026-09-15 → 2026-09-23 PARK) was read whole, tail-first. Packets dated 2026-09-14/15 that the ledger does not narrate were confirmed from their own README / REVIEW / OUTCOME files.
- **Where things are.** Every path below is under `exchange/` unless it says otherwise. On this tree all of those packets are committed; they came in with snapshot commit `303018d2`. **None of them is on `origin/main`.** I checked with `git ls-tree -r origin/main` against every dated packet directory, using the cached ref `187deac9`. The reflog shows a fetch at 2026-09-24 00:56:44 IST, which I did not make. I did no network fetch.
- **The only product bytes outside `exchange/`** in `packages/`, `db/migrations/` or `web/` since merge-base `eb18e296` are the approval-integrity cure (entry G-1). It is `integrated` on this branch and **not landed on main**.
- **Counts.** "N/N" is the methods selected in that one finite rehearsal. Suites overlap: the retained37 regression re-runs five earlier cohorts, and LivingLoop re-exercises owner suites. **Never add the counts across entries.**
- **sha256 prefixes.** I recomputed each one from the file's raw bytes during this investigation. They match the ledger and HANDOFF citations wherever those cite them.

## Family A — Member reporting, protection and own record

### A-1. Member session and the report screen (sign-in, layout, credential lifecycle, focus) — 2026-09-15
- **Packets:** `member-continuity-scope-2026-09-15/` (scope only), `member-session-foundation-2026-09-15/`, `member-report-layout-cure-2026-09-15/` (with `password-lifecycle/logout-focus/retry-focus/`), `member-signin-focus-review-2026-09-15/`, `member-signin-focus-cure-2026-09-15/`, `member-return-focus-2026-09-15/`, `member-return-focus-cure-2026-09-15/`, `member-http-integration-2026-09-15/`, and the native harnesses `member-native-rehearsal-`, `member-layout-native-rehearsal-`, `member-logout-native-rehearsal-`, `member-native-visibility-witness-2026-09-15/`.
- **What it is:** a fictional member session (backend plus client) and a report-first screen. Each defect found was cured and then re-checked in jsdom, over local HTTP and in native-browser rehearsals.
- **Status:**
  - The work is `preserved code`; `web/` itself is unchanged.
  - `component evidence` (finite, fictional):
    - Session backend: "17 unittest methods: 17 passed" (`member-session-foundation-2026-09-15/review-two/REVIEW.md`; `BACKEND-EVIDENCE.json` `5498c6f4…`).
    - Session client: candidate06 was `refused` by both client reviewers; candidate07 was approved by both.
    - Report layout: candidate05 was `refused` by both reviewers. Review-two: "REFUSED for the composed candidate05 surface pending credential-lifecycle cleanup".
    - The password-lifecycle successor was approved by both reviewers.
    - Its logout-focus successor was `refused`: "REFUSED for the requested logout/failure/retry focus-continuity scope".
    - Retry successor `536b1a90…` was approved by both reviewers. Review-two: "My previous P2 is resolved in this candidate".
    - Native logout run: `member-logout-native-rehearsal-2026-09-15/NATIVE-EVIDENCE.json` `03a469a6…`. It exposed a sign-in P2 ("its form disappears and focus becomes BODY"). One-line cure `2e3799a8…`: 107/107, two approvals. It was re-observed natively in A-2.
    - Return focus: P2 confirmed. Successor03 approved by both reviewers ("63 passed").
- **Latest independent review:** two reviewers per successor. Each states it built none of the candidate. Some disclose authoring earlier probes.
- **Open, in the record's words:** "Native hidden/return and full AT remain unestablished; do not fabricate browser events to close that gap. Real SSO, production notice generation, current migrations and sealed proof remain distinct dependencies." (ledger, *Native member journey verified…*)
- **Depends on:**
  - F-1 (tenant/session transactions);
  - real SSO/IdP, which is pilot/access-dependent (Q10, Q12);
  - D10 wording authority for any new copy (founder-reserved initial enactment).
- **Next step (record):** the ledger names only "finish the remaining member-record recovery and rights journeys". No packet was opened for it. Nothing founder-gated blocks further fictional work; the PARK applies.

### A-2. Member own record (retained-record read) through HTTP and the native browser — 2026-09-15
- **Packets:** `member-own-record-foundation-2026-09-15/` (`backend/`, `client/`, `ui/`), `member-record-host-preparation-`, `member-record-http-integration-`, `member-record-ui-http-integration-`, `member-record-native-preparation-`, `member-record-native-rehearsal-`, `member-record-selection-style-`, `member-record-style-native-rehearsal-2026-09-15/`.
- **What it is:** the member's retained-record reader:
  - a backend that reads and stages access events;
  - a client adapter;
  - a record host and body;
  - all composed across the actual local API and exercised natively.
- **Status:** `preserved code` + `component evidence`:
  - **UI/HTTP:** "36 frontend regressions plus two actual UI/HTTP journeys pass, TypeScript0" (`member-record-ui-http-integration-2026-09-15/EVIDENCE.json` `96c80270…`).
  - **Native journey:** `member-record-native-rehearsal-2026-09-15/NATIVE-EVIDENCE.json` `f6d6f5d9…`. The record says: "One submitted report appeared in its member's record; a second member saw no reports … Five record reads matched five durable access-staging rows exactly. All 29 API requests returned 200".
  - **Visual P2:** cured by a CSS successor with two approvals, then re-observed (`member-record-style-native-rehearsal-2026-09-15/NATIVE-EVIDENCE.json` `4c42d509…`).
  - **Backend:** the first review was `refused` ("should receive the bounded cursor cure and an actual discriminating test before approval"). Successor01 was approved.
  - **Harness:** the cleanup P1 was cured in harness successor `7019007d…`, with two source reviews.
- **Open:** "The staged access rows and fictional notice read fixtures must not be described as those capabilities". "Those capabilities" are production notice producers, complete retained-record rights and sealed proof.
- **Depends on:**
  - E-1 (proof coverage of card-less access events);
  - F-1;
  - current migrations (see F-3);
  - real SSO.
- **Next step:** "finish the remaining member-record recovery and rights journeys" (ledger). No packet exists for it.

### A-3. Report acceptance boundaries: member binding, text validation, report origin — 2026-09-15
- **Packets:** `member-report-binding-2026-09-15/`, `member-binding-extra-checks-2026-09-15/`, `report-text-boundary-2026-09-15/`, `report-origin-access-foundation-2026-09-15/` (v2, v3).
- **What it is:** three changes at report acceptance:
  - bind the presented member cookie at `POST /api/reports`;
  - reject NUL and lone-surrogate text honestly instead of returning 500;
  - candidate schema "0131", an exchange allocation, which closes three rebinding defects: shred reparent, deleted-UUID reuse, and a missing AI source acquiring an unrelated report.
- **Status:** `preserved code` + `component evidence`:
  - **Binding:** 14 ASGI/PostgreSQL methods plus 4 reviewer-authored methods (`EVIDENCE.json` `fd3fa973…`, `member-binding-extra-checks-2026-09-15/EVIDENCE.json` `d20e3c5f…`). Both reviewers approved; "neither reviewer executed API/DB tests".
  - **Text boundary:** reviewer-two says "Verdict: PASS within the direct `POST /api/reports` candidate boundary". Both reviews are "source/evidence reviews with zero independent runtime executions".
  - **Report origin:**
    - v2 reviewer-two: "BOUNDED APPROVE of the observed report-ancestry cure".
    - v2 reviewer-one: `refused` ("REFUSED — P2 test integration").
    - v3 test-discovery cure: 10/10, maker-run. The v3 README (written before its review) says "independent recheck remains owed". The original refuser's later `v3/reviewer-one/REPORT.md` (`e72f4cb1…`) reads: "**Bounded approval of this test-discovery cure.** My v2 F1/P2 refusal is resolved". Per the decision log, root's own source review also approved. The log adds: "The full narrow-maintenance-role migration still fails at the existing tenants RI hardener".
- **Depends on:**
  - migration sequencing (F-3); 0131 is not a repository migration slot;
  - P0 (parked) for protected retention;
  - "the separate refused receipt paths remain outstanding" (binding README), which is the R3 lane, A-4.
- **Next step:**
  - the narrow-maintenance-role migration failure at the tenants RI hardener, an open finding;
  - then integration into the current migration chain. That waits on the 0124→0125 order, and any landing waits on Q13.
  - The report-origin v3 recheck I first listed as owed has in fact happened, as shown above.

### A-4. R3 receipt / engagement intake — 2026-09-15 — **STOPPED lane**
- **Packets:**
  - build: `r3-intake-client-`, `r3-intake-http-integration-`, `r3-intake-engagement-`, `r3-intake-engagement-design-review-`, `r3-intake-engagement-review-one-`, `r3-intake-engagement-review-two-`, `r3-receipt-engagement-` (fold receipts, candidate 0128), `r3-source-composition-`, `r3-ground-subject-cure-`, `r3-input-compatibility-`, `r3-foundation-fit-2026-09-15/`;
  - preparation: `r3-combined-amendment-preparation-`, `intake-decision-preparation-`, `urgent-support-preparation-2026-09-14/`.
- **What it is:** R3 intake. It has three parts:
  - a receipt client (request_id, strict affirmative request);
  - exact fold receipts (0128);
  - a receipt/engagement backend with grounds, engagement and original-clock work.
- **Status:**
  - **Receipt client v5:** `component evidence` in jsdom. Reviewers: "SAFE for this bounded candidate". There is an HTTP→PostgreSQL run (`r3-intake-http-integration-2026-09-15/EVIDENCE-v4.json` `3fa979e7…`).
  - **Fold receipts v2:** "38 passed, 0 failures/errors", with two bounded approvals.
  - **Engagement backend:**
    - iteration06: "All 23 maker methods pass … These are maker results, not the independent replay".
    - review-one on iteration03: `refused`. Its successor-06 was "APPROVED for the bounded first-unit source recheck".
    - review-two: `refused` ("Bounded verdict: REFUSED for the frozen iteration-05 eleven-target candidate"; source assessment "NOT ACCEPTED").
  - **Ground-subject cure:** "unverified". "The original independent execution recorded a pending receipt ground whose card ID was changed to an unrelated card and then published there by the actual fold. That original source remains refused." Its successor review "stopped with an agent-service error: the task was flagged for possible cybersecurity risk", and it was not retried.
  - The HANDOFF says: "Never execute/import the stopped normalizer07, ground-subject candidate, iteration06 Python or old composite". The ledger says: "The broader stop's origin is not established by the finite public records; no founder HOLD is lifted or invented."
- **Depends on:**
  - the R3 combined amendment, which is reserved. Its review reads "ACCEPT for unratified preparation scope";
  - answer 7 (a distinct urgent-support route), which needs an exact amendment;
  - P0 (parked);
  - M-5, which reuses the R3 receipt/engagement responsibility boundaries.
- **Next step:** none is armed. Any successor to the stopped lane needs a fresh, explicit assignment. The later legacy-intake cure (A-5) deliberately "does not introduce or duplicate R3 receipt acceptance".

### A-5. Legacy intake endpoint under a tenant/source owner — 2026-09-19
- **Packet:** `intake-api-source-owner-2026-09-19/`.
- **What it is:** `create_report` now opens a `tenant_connection` and calls `enter_source_write` before it takes the channel and domain locks. This cures LivingLoop run02's five intake errors.
- **Status:** `preserved code` + `component evidence`:
  - 4/4 PASS, `rehearsal/OUTCOME-run01.md` `ddccfcc2de84144e…`.
  - Ledger: "legacy intake-owner qualification, not R3 acceptance or full API authority."
- **Latest independent review:**
  - Source review `0ce3274c…` was accepted.
  - The readiness reviewer discloses: "I authored the app and four-test packet, so this is independent review of the launcher/enabling delta only".
- **Depends on:** F-2 (source fence). It is consumed by M-6 (LivingLoop run03 and later).
- **Next step:** none on its own.

### A-6. Intake overflow drain: failure classification and privilege — 2026-09-15
- **Packets:** `overflow-error-classification-2026-09-15/` (v2), `overflow-permission-analysis-2026-09-15/`, `overflow-permission-review-2026-09-15/`.
- **What it is:** stopping a destination-permission fault from sending a valid report to quarantine as "undrainable intake_overflow row: InsufficientPrivilege".
- **Status:**
  - **Diagnostic:** `failed run`. Run01 "**fails** the required assertion that an actual permission failure propagates and leaves the valid report queued".
  - **Classification v2:** `preserved code`.
    - reviewer-one: "APPROVED … Original refusal R1 is resolved".
    - reviewer-three: "PASS for the frozen cumulative three-target candidate".
- **Open:** "The readmission permission failure and grant-only false-poison failure remain unresolved pending a qualified cure." The assessment's first-best is "a narrowly privileged, tenant-reasserting consume operation". It has not been implemented.
- **Depends on:**
  - C-4 (the quarantine tenant unit, "not ready for adoption on the existing application role");
  - any privilege or grant change, which is migration material (F-3).
- **Next step:** build the consume operation together with the classification. Nobody is assigned; the record names no founder act for it.

### A-7. Member appeal workflow: admission, responsibility, identity, opening, grants — 2026-09-16 → 09-18
- **Packets:**
  - `member-appeal-workflow-2026-09-15/`, including `member-action/`, `responsibility/`, `operator-action/`, `case-authority/member-target/`, `case-authority/operator-grant/`, `opening-transaction/`, `case-authority/security/case-access/`, and the assessments `assessment/`, `authorization-review/`, `escalation-review/`;
  - `member-appeal-continuation-2026-09-15/`.
- **What it is:**
  - transaction-fenced member admission;
  - immutable answer/correction responsibility storage for both linked and unanchored appeals;
  - transaction-fenced operator identity;
  - member opening targets;
  - explicit appeal grants;
  - an atomic private member opening that creates an initial unassigned answer duty;
  - case metadata read and routing.
- **Status:** `preserved code` + `component evidence`. Every result below is a finite run on fictional PostgreSQL data.

  | Unit | Result | Evidence (sha256 prefix) | Notes |
  |---|---|---|---|
  | Member action | 30/30 | `member-action/review-two/EVIDENCE-REVIEW.md` `80515cb3…` | |
  | Responsibility | 10/10 | `responsibility/EVIDENCE.md` `1933c197…`; audit `6821af5b…` | |
  | Route-source projection | 6 SQL groups | `4bb1154a…` | |
  | Operator identity | 13/13 | `18fc7c89…` | dbtest01 was 12/13 and is preserved |
  | Member targets | 21/21 | `a95511bc…` | two earlier failures preserved |
  | Explicit grants | 17/17 | `6d06c949…`; audit `5c671b04…` | |
  | Private opening | 16/16 | `16bccc71…` | dbtest01 FAILED on a missing sequence USAGE grant; preserved |
  | Case-access SQL supplement | 8 groups | `case-authority/security/case-access/sql-rehearsal/EVIDENCE.md` `e8023fc1…` | sqltest01 failed |

  The case-access unit's 20 prepared Python API methods ran only later, unchanged, as a compatibility cohort against the extracted shared successor: 20/20, `card-context-foundation-2026-09-19/shared/compatibility/rehearsal/OUTCOME-run01.md` `277c6caa…`.
- **Limits, in the record's words:**
  - "It does not qualify protected references/public acceptance, burst handling, operator case security/routing, proof sealing, or the whole appeal journey."
  - "Explicit grants are not actual issuer authority, scope/shield/ancestry clearance, destination eligibility or a complete producer."
- **Depends on:**
  - P0 (parked), for "protected content references and departed-member proofing";
  - E-1, for a sealed answer ("An answered projection alone is not a sealed answer");
  - the paging and resolver treatment of appeal tasks ("adding rows alone would enroll them in paging");
  - reserved vocabulary ("Proposed logged overdue vocabulary requires its reserved admission");
  - a real issuer and real seating (founder/campus).
- **Next step:** the actual appeal producer and HTTP route, plus "actual qualifiedconcern/originaljurisdiction/authority admission and protectedreview workflow" (ledger, *Current card evidence and appeal compatibility pass*). Neither has started. The case-authority work continued as F-2 (source fence) and M-7 (card context).

## Family M — Model and operator understanding

The inference chain M-1 → M-2 → M-3 → M-4 → M-5 is one lineage. Each later packet's `BINDINGS` selects earlier packets' bytes as predecessors. A later PASS never re-qualifies an earlier refused or failed version.

### M-1. Understanding-pass foundations: captured inputs, retained pass, orchestration — 2026-09-19
- **Packets:** `understanding-pass-inputs-2026-09-19/`, `understanding-pass-basis-2026-09-19/`, `understanding-pass-orchestration-2026-09-19/`.
- **What it is:** three parts of one understanding pass:
  - one immutable input capture per pass, with a pure renderer;
  - a retained pass basis: a monotonic card head, per-step run association, and a retained conclusion basis;
  - a worker/walk/pipeline composition. It commits the capture, the new head and the received-card transition before any model call, and holds the per-card lease across the walk.
- **Status:** `preserved code` + `component evidence`:
  - **Inputs:** 10/10, `rehearsal/OUTCOME-run03.md` `90ec271d…`. Run01 failed in fixture setup and run02 was 9/10; both are preserved. The ledger says this is "captured-input/rendering evidence, not retained-pass/worker/platform qualification".
  - **Basis:** 9/9, `rehearsal/OUTCOME-run02.md` `6760166e…`. Run01 failed at schema setup and is preserved.
  - **Orchestration:** 10/10, `rehearsal/OUTCOME-run01.md` `64ff860e…`. The ledger's limit: "No model/provider/authority/fullplatformclaim and no successfulcommit-lostACK qualification."
- **Latest independent review:**
  - Candidate01 was refused. The first source review (`SOURCE-REVIEW.md`) says "Candidate01 needs the recovery/lease correction below before multiworker qualification".
  - Candidate02's source review (`SOURCE-REVIEW-v2.md`) and the saved-outcome audits were accepted by root.
- **Depends on:** nothing founder-gated for fictional mechanics.
- **Next step:** none on their own. They are consumed as predecessors of M-3 and M-4.

### M-2. Qualification, transport, completion and durable-attempt components — 2026-09-19
- **Packets:** `inference-qualification-foundation-`, `inference-qualification-store-`, `inference-transport-observations-`, `inference-attempt-completion-`, `inference-completion-integration-`, `inference-attempt-store-`, `inference-dispatch-source-2026-09-19/`.
- **What it is:** the first components of the founder-ratified Q5 twelve-clause direction:
  - qualification candidates, and a fictional durable qualification store;
  - client/provider wire observations;
  - owned in-memory completions and their persistence;
  - a durable attempt with attempt-owned provider health;
  - exact-attempt protected-source inspection.
- **Status:** `preserved code` + `component evidence`. Every result is finite and fictional.
  - **Qualification candidates:** 14/14, `44776d96…`. "This establishes candidate representation, canonical encoding and commitments only. Signatures remain unverified and candidates confer no current authority."
  - **Qualification store:** 10/10, `7356982c…`. The first test review refused two coverage claims (`SOURCE-REVIEW.md` `b5140564…`). "Production entry points still explicitly refuse".
  - **Transport:** 20/20 with all 180 sockets closed, `rehearsal-v2/OUTCOME-run01.md` `cfc2b945…`.
    - `rehearsal/OUTCOME-run01.md` `6ad47f14…` is a `failed run` (one socket left open).
    - Candidate04 was `refused`: "REFUSED for execution in these exact bytes: the response cleanup cure is appropriate, but its cleanup-only error branch can replace an active process-control exception" (`SOURCE-REVIEW-v4.md`).
  - **Completion:** 13/13, `c8cd98e1…`. The ledger calls it "in-memory completion evidence, not durable attempt settlement".
  - **Completion integration:** 12/12, `4e6e55dd…`. "Scripted calls are not real provider evidence."
  - **Durable attempt:** 8/8, `rehearsal-v3/OUTCOME-run01.md` `6fea1b26…`.
    - The first source was `refused`: "the local pre-transport deadline case below can manufacture a provider-health failure".
    - The earlier `rehearsal/` and `rehearsal-v2/` runs failed.
    - Ledger: "fictional attempt/health qualification, not real provider, production issuance, before-wire or accepted-use qualification".
  - **Source inspection:** 7/7, `rehearsal-v4/OUTCOME-run01.md` `752bf32e…`. The v2 and v3 fixture failures are preserved.
- **Depends on:**
  - the Q5 reserved enactment, meaning architecture/schema/safeguard implementation, oracle and provider qualification ("Their reserved enactment, evaluation evidence, authorized issuer, provider qualification and activation remain separate acts" — qualification-foundation README);
  - "Existing legacy health writers require coordinated migration; this schema cannot be deployed standalone" (ledger).
- **Next step:** none on their own. They are consumed by M-3 and M-4.

### M-3. Connected dispatch → acceptance → terminal metering → effective spend → ordered observer — 2026-09-19 → 09-23
- **Packets:** `inference-dispatch-composition-2026-09-19/`, `inference-stage-acceptance-2026-09-20/`, `inference-terminal-metering-2026-09-20/`, `inference-effective-spend-2026-09-20/`, `inference-ordered-observer-2026-09-20/`.
- **What it is:** a composed fictional U1 dispatch. It has:
  - the real socket client;
  - same-attempt run/event/result acceptance;
  - a recoverable per-field terminal meter;
  - effective spend with linked late usage;
  - ordered (prefix and final) wire observation.
- **Status:** `preserved code` + `component evidence`:
  - **Composition:** 9/9, `ded89426…`. "No accepted-use, real provider/TLS/version, production, full-platform or landing qualification follows from this fictional U1 composition."
  - **Acceptance:** 17/17, `rehearsal-v4/OUTCOME-run01.md` `c2f4d904…`. v2 FAILED (`fc066d46…`) and v3 FAILED 16/17 (`d35e4998…`); both preserved.
  - **Terminal metering:** 22/22, `rehearsal-v2/OUTCOME-run01.md` `65740a4a…`. Run01 had 2 subcase errors and is preserved.
  - **Effective spend:** 29/29, `rehearsal-v2/OUTCOME-run01.md` `c85702ae…`. Run01 FAILED 27/28 (`4e3c1134…`). "This bounded result does not discharge the separately found historical integer-JSON decoding issue."
  - **Ordered observer:** 37/37, `rehearsal-v3/OUTCOME-run01.md` `2c48c6aa…`. `rehearsal-v2` was RED (`1ded5fd0…`). "This does not qualify usable acceptance-history correction, whole-worker recovery, Q5 human responsibility, production or the complete platform."
  - All five cohorts were later re-run together as M-4's "retained37".
- **Latest independent review:** for the ordered observer, `SOURCE-REVIEW-v3.md` `54c4b410…`: "Approved as the exact source preparation for the one-line SQL correction below; runtime qualification remains outstanding". The saved-outcome audits were accepted.
- **Open items the record names (uncured):**
  - Effective spend: `spend.py` "supplied non-UTC now currently selects that zone's month despite UTC billing language. Normalize or reject it in the later effective-spend consumer".
  - Typed accounting: "Current console catches only psycopg.Error; future typed accountingunavailable needs explicitconsole/worker handling".
  - Acceptance `_same_history`: false exact-retry refusal on integral decimals. This was moved into M-4's successor, "untested" at that entry.
- **Depends on:**
  - the existing founder price policy, kept unchanged ("don't claim historical price fixation");
  - Q5 reserved vocabulary ("Adopted qualification_unavailable needs its real reserved vocabulary lane, not an alias");
  - real provider access, which is none and needs founder/Q12.
- **Next step:** none on its own. It continues as M-4's regression basis.

### M-4. Whole-pass worker: every called stage through the durable owner — 2026-09-23
- **Packet:** `inference-whole-pass-2026-09-23/` (candidates 01–12, BINDINGS v1–v11, and the regression / whole / cleanup / diagnostic / monitoring rehearsals).
- **What it is:** routing U1, U2, U3, U4, U6, U7 and U8 of the existing worker/walk/pipeline through the durable inference owner, with receipt retention, a thread/slot lifecycle, bounded cleanup and restart recovery.
- **Status (never blended):**
  - **`refused`:**
    - candidate01 (`SOURCE-REVIEW.md` `dced6555…`). As summarised in the ledger: "F1 discards the actual unconfirmed late-observation receipt after successful terminal projection. F2 lacks a lifecycle owner across thread submission and collection."
    - candidate02 (`SOURCE-REVIEW-v2.md` `175c9881…`: "two P1 cleanup findings remain").
    - candidate03 (`SOURCE-REVIEW-v3.md` `c769d7ef…`: "one P1 control-handling correction and one P2 exit-reporting correction remain").
    - regression-v6 tests (`tests/REGRESSION-REVIEW-v6.md` `b92904ec…`: "REFUSED for execution").
    - CPU-v2 (HOLD); monitoring-worker-v1 (REFUSED); worker-path-diagnostic v1 (REFUSED).
  - **`component evidence`** (finite PASS):
    - retained37 on source-v6, `regression-rehearsal-v7/OUTCOME-run01.md` `373279dd…`;
    - retained37 on source08, `regression-rehearsal-v8/OUTCOME-run01.md` `0e310312…`;
    - cleanup14, `cleanup-rehearsal-v1/OUTCOME-run01.md` `1df47c99…`;
    - store14, `qualification-multistage-rehearsal/OUTCOME-run01.md` `cb3bc40a…`;
    - source09 component 8/8, `candidate09/rehearsal-v1/OUTCOME-run01.md` `632007f8…`;
    - source10 component 11/11, `candidate10/rehearsal-v1/OUTCOME-run01.md` `89abbce1…`;
    - one-method wait diagnostic, `monitoring-wait-v1/OUTCOME-run01.md` `f1c9b7af…` ("useful sampled contention evidence, not whole-platform or durable-visibility qualification");
    - source11 attempt boundary 2/2, `candidate11/attempt-boundary-rehearsal-v1/INDEPENDENT-OUTCOME-run01.md` `7a218afb…`;
    - source11 registry boundary 2/2, `candidate11/registry-boundary-rehearsal-v1/OUTCOME-run01.md` `8b7aaa24…`. This one is audited by its own product maker; see the review line below.
  - **`failed run`** (all preserved):
    - regression v4, `regression-rehearsal/OUTCOME-run01.md` `9e5cd55a…`;
    - regression v5, `regression-rehearsal-v5/…` `fcde4455…`;
    - whole28 v3, "all 28 selected tests errored in shared setup", `whole-rehearsal-v3/…` `9cf8dc20…`;
    - whole28 v4, "28 methods ran; 19 explicitly passed, and nine affected methods produced nine failure events and thirteen error events", `whole-rehearsal-v4/…` `ffdca8b0…`;
    - worker diagnostics: path-v2 `e08a98a4…`, cost `27ac4067…`, batch `98e22f87…`, CPU `1c2ead14…`, CPU3 `a125e101…`, CPU4 `4991f963…`, monitoring-v2 `85342d1e…`;
    - the original worker method on source09 `9a5e6216…`, source10 `28b465b8…`, and source11 `monitoring-wait-source11-v1/OUTCOME-run01.md` `5dc6d9dd…` ("FAILED. Source11 is not qualified by this worker run.").
  - **`preserved code`, disabled and never run:**
    - candidate12 (source approved);
    - `candidate12/phase-rehearsal-v1/` (the dispatch11 instrument; `SELECTION.json` has `execution_enabled: False`, and its unmet list starts "Independent exact source12 dispatch11 test/relay/selection review");
    - `monitoring-wait-source12-v1/` (the worker adapter; disabled, and its first unmet item is "Actual source12 dispatch11 component PASS");
    - `whole-rehearsal-v5/` and `whole-rehearsal-v6/`. v6 is "still a disabled SOURCE09 selection, not a source12 whole-system test" (HANDOFF).
  - Nothing here is `integrated` or `landed on main`.
- **Diagnosis so far, in the record's words:**
  - The worker test fails "triage_review versus understanding" and later the "original ten-second tail wait".
  - The source10 analysis found "pre-failure U1 command multiplication and actual landing contention established; physical latency cause and speed sufficiency remain unqualified".
  - The authority review: "Landing entry/return offsets are not a COMMIT timestamp. Whole-worker latency, AC-5 and full journey acceptance remain unproved."
  - Candidate12 reduces repeated client commands, with "No measured speed or runtime PASS".
- **Latest independent review:**
  - candidate12 `SOURCE-REVIEW.md` `49dbe0fb…`: "APPROVED as disabled source preparation, not runtime qualification. Root did not author this composition change." The reviewer is root.
  - `phase-regression-preparation/SOURCE-TEST-REVIEW.md` `5299ac17…`: "APPROVED for separately instrumented fictional qualification", by `/root/spend_outcome_review`. That reviewer "authored neither the source12 change, its two new tests, their passive relay observation, nor this selection" and discloses "historical contributions to predecessor fixtures".
  - Registry outcome `8b7aaa24…`: the checkpoint authority review says it "falsely says root 'did not author the product change'". The correct attribution is "product maker verifying saved results, not independent product approval".
  - The dispatch11 instrument and the worker adapter have **no** independent instrument review (HANDOFF).
- **Depends on:**
  - M-5 for "responsible late-evidence delivery" (ledger);
  - the RUNTIME-v2 interpreter, now purged (F-4);
  - AC-5, the ratified ≤5-second report-to-visible bound, which remains unmeasured (early-visibility investigation: "measure the selected intake/console path before claiming AC-5");
  - wider F2 cleanup obligations ("Wider F2, Q5 responsible late-evidence delivery and complete-platform acceptance remain owed");
  - Q11/Q12 only at acceptance milestones.
- **Next step (HANDOFF steps 2–4):**
  1. "Finish independent review of source12 dispatch11's full runner, parent, selector, source/test closure, call guards, network scope, SQL order and cleanup".
  2. A reviewed enabling-only delta, then ONE finite fictional run and an independent audit.
  3. "Only an actual source12 dispatch11 PASS can support a separately reviewed successor to the disabled source12 worker adapter."
  - **Blocked:** the *static* review of step 1 needs no runtime, only the founder's continuation instruction (the PARK). The run in step 2 is also blocked by the purged runtime: "Every instrument that binds RUNTIME-v2 refuses in this state, including the source12 dispatch11 instrument" (`living-loop-runtime-restoration-2026-09-24/README.md`, untracked).

### M-5. Q5 late-evidence unit, publication recovery, budget, shared finalization — 2026-09-23
- **Packet:** `inference-attention-2026-09-23/` (`candidate01–03`, `unit-rehearsal-v1…v4`, `publication-recovery-preparation/`, `budget-no-dispatch-preparation/`, `budget-integration-preparation/`).
- **What it is:**
  - a Q5 evidence unit: retain the exact queue basis, and publish a same-identity late observation through the existing proof receipts;
  - publication recovery (fairness, cleanup);
  - budget no-dispatch accounting;
  - the shared captured-finalization custody that joins budget and raw-card visibility to the pipeline.
- **Status:**
  - **Q5 schema:**
    - candidate01 `refused`: "Verdict: REFUSED for integrated qualification. Three concrete P1 defects" (`SOURCE-REVIEW-v1.md` `5aea97be…`).
    - candidate02 was source-approved, "SOURCE APPROVED FOR SEPARATELY PREPARED FICTIONAL QUALIFICATION" (`SOURCE-REVIEW-v2.md` `d97cdbef…`). Its SQL then failed to compile, a `failed run` (`unit-rehearsal-v1/OUTCOME-run01.md` `9e13afdf…`).
    - candidate03, which adds two CASE parentheses, was approved (`SOURCE-REVIEW-v3.md` `c536da0e…`).
  - **Q5 unit:**
    - `failed run` v2: 9 passed, 8 errored (`781ded1e…`);
    - `failed run` v3: 16/17 (`b69a908a…`);
    - `component evidence` v4: 17/17, `unit-rehearsal-v4/OUTCOME-run01.md` `39d19a80…`. Ledger: "Component success does not establish worker integration or human delivery."
  - **Publication recovery:**
    - the first preparation was `refused`: "REFUSED for selection in its present form" (`publication-recovery-preparation/SOURCE-TEST-REVIEW.md` `f7ddcb6e…`);
    - `component evidence` fairness 2/2 (`fairness-rehearsal-v1/OUTCOME-run01.md` `ec7cda67…`: "it does not qualify worker integration");
    - `component evidence` cleanup 6/6 (`cleanup-rehearsal-v1/OUTCOME-run01.md` `f8fb21b1…`).
    - HANDOFF: "Broader eight recovery methods and worker scheduling integration remain owed … Earlier worker integration refusal stands."
  - **Budget no-dispatch:**
    - `failed run` v1: 8/9, AmbiguousColumn (`248de5a1…`);
    - `component evidence` v2: 9/9 (`budget-no-dispatch-preparation/rehearsal-v2/OUTCOME-run01.md` `d62edb34…`: "PASS for all nine exact fictional storage/helper methods. Pipeline integration remains unqualified.").
  - **Shared finalization:**
    - candidate01 `refused`: "REFUSED for integrated qualification as submitted: two P1 findings" (`budget-integration-preparation/SOURCE-REVIEW.md` `6d204d1f…`). In the HANDOFF's words: "unresolved finalization could suppress raw visibility indefinitely; rollback/closed-status failure could replace the original process-control exception".
    - candidate02 is `preserved code`, disabled (`candidate02/BINDINGS.json` `759a9129…`).
    - At the checkpoint, its "full independent source review has NOT occurred" (HANDOFF). **New since the checkpoint:** an untracked `candidate02/SOURCE-REVIEW.md` was created 2026-09-24 01:00 (sha256 `d74774ab…` when I read it). It holds only a header, scope and "## Findings (in order found)": **no finding and no verdict yet.**
- **Latest independent review and its independence, as stated:**
  - Q5 unit-v4: audited by `/root/whole_pass_independent_review` ("saved-evidence audit only").
  - Fairness and cleanup: "I made none of the selected source, tests or instrument".
  - Budget9: "I authored the Q5 source predecessor; this independently audits the recorded instrument/outcome, not my own product design".
  - Finalization refusal: its reviewer "authored portions of the earlier budget storage/helper and fixtures".
  - candidate02's in-progress reviewer "authored **none** of candidate02, none of the original candidate, and none of the prior SOURCE-REVIEW".
- **Depends on:**
  - M-4, which is where this lands ("Root owns pipeline/worker integration");
  - the Q5 reserved enactment and an actual protected human workflow. Q5-CONSUMER-DESIGN `54c1ed9b…` "confirms staging-only queue protection, missing observation event/actual protected responsibility consumer, loss of refusal summary when projection fails, and empty summary on restart recovery";
  - the R3 responsibility boundaries (A-4);
  - a numeric worker budget, which is not chosen. The preferred option (`publication-recovery-preparation/WORKER-INTEGRATION-OPTIONS.md` `1d44e66c…`) records "numeric budget not chosen and no timing claim".
- **Next step:** HANDOFF step 5: "a non-maker can review finalization candidate02 against both original P1 findings and the raw-visibility design. Prepare meaningful tests and an independently reviewed instrument before execution." That review is now in progress (untracked, no verdict). "Restart proof and integrated timing remain incomplete." Static review and test preparation need no runtime; any execution waits on the PARK and on F-4.

### M-6. Integrated worker, human ratification and the eighteen-journey LivingLoop — 2026-09-19
- **Packets:** `member-appeal-workflow-2026-09-15/case-authority/security/source-fence/`, in particular:
  - `integrated-worker/`, `machine-owner/`, `worker-ratified-owner/`, `beat-log-privacy/`, `dispatch-owner/`, `expiration-owner/`, `stale-owner/`, `owner-rehearsals/`;
  - the related packet `verification-retained-ratification-2026-09-19/`.
- **What it is:** a tenant-owned, source-fenced composition of the worker's organs, with the product's eighteen LivingLoop journeys run against the composed selection. The organs are:
  - short pipeline owners; the atomic machine tail; the human-ratified tail; recovery;
  - expiration; stale opening; dispatch preparation;
  - publisher order and receipts; beat-log privacy.
- **Status:** `preserved code` + `component evidence`. Each suite is finite; the suites overlap.
  - **LivingLoop 18/18:** `integrated-worker/living-loop-rehearsal/OUTCOME-run08.md` `27fcf4e0…`. Runs 01–06 are RED and preserved; run07 was refused before execution. Ledger: "Fictional provider/delivery/TSA signer remain; no realTSA/UI/ordinarycardauthority/fullplatformclaim."
  - **Human ratification 9/9:** `ratification-cure-rehearsal/OUTCOME-REVIEW.md` `0996237b…`. The baseline was RED (`9d8e09ae…`).
  - **Diagnostic handlers 2/2:** `f1c024eb…`.
  - **Publisher order cure 8/8:** paired review `publisher-order-candidate01/OUTCOME-REVIEW.md` `5a5c016c…`. The baseline reproduced an actual DeadlockDetected.
  - **Publisher receipts 30/30:** `publisher-receipt-rehearsal-v2/OUTCOME-REVIEW.md` `3a4d0971…`. v1 was 0/30 (`1e7f89ba…`).
  - **Combined machine journeys 6/6:** `d4d7932c…`.
  - **Combined expiration 8/8 and stale 6/6:** `d49c6895…`.
  - **machine-owner:** journeys 6/6 `175375f4…` (run01 import failure `15167523…`), pipeline 7/7 `9ba82daa…`, tail 5/5 `aaf58a72…`, recovery 7/7 `3e266a49…`.
  - **Retention schema 6/6:** `a0455fd1…`.
  - **Beat-log privacy 8/8:** `fd574719…`.
  - **Dispatch-owner:** 6/6 `4b6a68a2…` and artifacts 7/7 `d6875e2d…`.
  - **Owner rehearsals:** expiration 8/8 and stale 6/6 `ce9e3c4b…`.
  - Retention candidate01 was `refused` ("remains refused and unexecuted"); candidates 02 and 03 succeeded it.
- **Latest independent review:** saved-outcome audits for each run. One readiness was reviewed by the author of a reused lifecycle; the ledger says "The independence limits are disclosed".
- **Relation to M-4:** LivingLoop run08 exercised the worker/pipeline selection *before* the inference owner (94 modules / 138 SQL). The whole-pass successors replace pipeline and worker bytes. The record names **no** re-run of the eighteen journeys on M-4 bytes.
- **Depends on:**
  - F-2 (source fence);
  - G-3 (correction-origin composition);
  - M-7 (current card authority);
  - the unanswered founder recovery/discharge question (see founder list, item 9);
  - real TSA and provider (none).
- **Next step:** after run08 the record names only "current authority preparation", which became M-7. Nothing is armed.

### M-7. Ratification authority, operations and retained verification (F-010) — 2026-09-19
- **Packets:** `verification-retained-ratification-2026-09-19/` (F-010 plus `abi-regressions/`), `ratification-review-binding-2026-09-19/`, `ratification-operation-identity-2026-09-19/`, `ratification-operation-reconciliation-2026-09-19/`, `ratification-card-authority-2026-09-19/`, `card-context-foundation-2026-09-19/`.
- **What it is:**
  - the verification basis for machine-confident versus human-ratified paths (F-010);
  - HMAC review and operation bindings;
  - the exact staging identity at INSERT;
  - operation reconciliation;
  - explicit card-ratification authority storage and a publisher;
  - a current card-evidence reader.
- **Status:** `preserved code` + `component evidence`:
  - **F-010:** 14/14, `rehearsal/OUTCOME-run02.md` `7d24e712…`. Run01 RED `73412cf0…` is preserved. Ledger: "qualifies fourteen fictional database contracts, not HTTP authority or activation".
  - **ABI:** 7 + 5, `abi-regressions/rehearsal/OUTCOME-run01.md` `8e304874…`.
  - **Binding:** 13/13, `aab987c1…`.
  - **Operation identity:** 7/7, `da601456…`.
  - **Reconciliation:** 9/9, `781bac0c…`.
  - **Card authority:** 16/16, `25f1ed2f…`.
  - **Card context:** 8/8, `f155388d…`, plus 20 unchanged appeal-compatibility methods, `277c6caa…`.
  - Ledger on the reconciliation and authority runs: "Neither pass establishes actual card permission/HTTP/expiry/real appointment."
- **Latest independent review:** independent source reviews and outcome audits. For example, the binding audit: "I authored none of these subjects/tests/instrument".
- **Depends on:**
  - "General cardjurisdiction/currentancestor/concern source, protected reviewprojection and actualadmission remain missing";
  - "Qualification/concern/originaljurisdiction/ownchain remain unknown, not positive access";
  - a real issuer or appointment (founder/campus).
- **Next step:** the last named step was "implement the ratified H1/H3/H4/Q5 qualification boundary before dispatch and accepted use", which became M-2 → M-4. The actual concern / original-jurisdiction admission and protected review workflow have **not started**. Nothing founder-gated blocks fictional preparation; real issuance is founder/campus.

### M-8. Model-quality and prompt decision preparation — 2026-09-14
- **Packets:** `served-model-qualification-preparation-`, `qualification-outcome-amendment-`, `source-minimization-preparation-`, `u1-input-generation-preparation-`, `grading-accounting-`, `intake-decision-preparation-2026-09-14/` (U1/U4 prompt candidates).
- **What it is:** characterization plus amendment candidates for founder answers 9, 12 and 13 and consolidated Q3, Q4 and Q5.
- **Status:** `preserved code` only in the weakest sense. These are documents, candidates and characterization scripts; there is no product source.
- **Reviews:**
  - served-model: "ACCEPT AS BOUNDED CHARACTERIZATION AND ENFORCEMENT PREPARATION";
  - qualification outcome: "ACCEPT FOR CONTINUED RESERVED-CANDIDATE REVIEW ON EVIDENCE FIDELITY";
  - source minimization: "Final candidate-fidelity verdict is pending the parent's candidate and findings report";
  - grading accounting's independent review: "ANSWER_REQUIRED". This was answered later by consolidated Q3 (answer 32).
- **Depends on (founder-reserved acts):**
  - Q3: "The grading/pin amendment and safeguard merge remain reserved".
  - Q4: "The sealed-source enactment, implementation and qualification remain owed".
  - Q5: "Its actual architecture/schema/safeguard implementation, independent review, oracle, reserved enactment and provider qualification remain owed".
  - Q11: hidden-evaluation custody.
  - Answer 11: final thresholds are ratified only after measured calibration.
- **Next step:** founder enactment acts, not engineering. The engineering side runs through M-2 → M-5.

## Family C — Routing, assignment and operational work

### C-1. Dispatch recovery and the wire/event boundary — 2026-09-14 → 09-15 (full dispatch **REFUSED**)
- **Packets:** `dispatch-recovery-2026-09-14/`, `dispatch-recovery-implementation-2026-09-15/` (v2, v3, v4), `dispatch-wire-boundary-2026-09-15/`.
- **What it is:** making notice dispatch survive process death and invalidation. It covers:
  - process-kill evidence;
  - a recovery candidate for `notify/dispatch.py`, `notify/send.py` and `worker.py`;
  - a design for holding the authority fence through adapter I/O.
- **Status:**
  - The process-death probe is `component evidence` of the *defect*. Its independent design review says: "the current recovery claim is not earned" (`dispatch-recovery-2026-09-14/independent-design-review.md`).
  - The recovery candidate is `preserved code`. The README (`e9f46efd…` evidence summary) says: "**The strict post-entry authorization result is RED: three tested winning invalidations each still permit one adapter call.**" v1, v2 and v3 were each `refused` by independent reviewers.
  - v4 (PostgreSQL UUID parsing) has maker "27/27" plus "two distinct passing independent runtime rechecks: reviewer ONE9/9 and TWO6/6" (decision-enactment README log, *Owned tenant/session units and real commit refusal*). The same log says: "strict wire/event P0 and full dispatch remain open."
  - The wire-boundary design is a document only, and ends: "**Stop:** design packet complete; no implementation or runtime was started."
- **Latest independent review:** the v4 rechecks, which are narrow. The whole component is still: "Full dispatch remains REFUSED on the separate strict wire/event P0" (`v4/README.md` `ee2b498c…`).
- **Depends on:**
  - the ratified AC-2/AC-10 floors: "12 × 250 = 3,000 crash matrix, per-channel coverage, 100 CMMS races";
  - F-1 (tenant units);
  - provider qualification and access (none);
  - migration renumbering. The packet "is not a qualification of the successor numbering", because the 0124→0125 rename "collides with this historical parent's 0125–0128 candidate stack".
  - A separate, narrower ownership step (the 6 dispatch-owner contracts, 2026-09-19) is recorded in M-6.
- **Next step:** "Prepare one coordinated candidate spanning send/dispatch, the enumerated writer entry points, the smallest truthful cancellation guard change, and existing lifecycle/receipt consumers" (wire design). No candidate exists; nobody is assigned.

### C-2. R6 Dispatch and contact console acts: untimed review/confirm — 2026-09-14
- **Packets:** `r6-dispatch-server-`, `r6-dispatch-client-` (v2–v4), `r6-dispatch-live-transport-`, `r6-dispatch-v4-browser-`, `r6-response-integrity-`, `r6-contact-attempt-retention-`, `r6-last-inch-binding-`, `r6-live-transport-`, `r6-browser-verification-2026-09-14/`.
- **What it is:** five Dispatch acts plus the contact-task "last inch", each with a read-only review, an explicit final act and response-integrity checks. The five acts are page acknowledgment, own acknowledgment, acknowledgment on behalf, reassignment and new assignment.
- **Status:** `preserved code` + `component evidence`:
  - **Server:** 16 final review tests. Reviewer-one: "no material defect found in the four-file Dispatch delta". `independent-review-two.md` ends "SAFE TO LAND".
  - **Client v4:** 140/140 (257/257 composed). Reviewer-one: "ACCEPT the exact v4 Dispatch client"; reviewer-two: "No material defect was found". v1 and v2 were `refused`.
  - **Live browser/API/PostgreSQL run of the five acts:** HTTP 200s and 409 refusals, recorded in `r6-dispatch-live-transport-2026-09-14/verification.json` `c3128e1a…`. That README also records an "observed interface defect to cure": the duplicate changed-review refusal.
  - **Response integrity:** 309/309 (`verification.json` `d557e915…`), with two independent ACCEPTs.
  - **Contact retention:** reviewer-two "No material defect".
  - **Last-inch server:** "No unresolved material finding".
- **Open, in the record's words:**
  - "Navigation, full-page reload, another device/tab and process loss still require durable outcome reconciliation";
  - real browser AT;
  - "The real database role is the existing elevated local test role".
- **Depends on:**
  - Q6 exact design/label enactment (reserved; see G-2);
  - D10 initial authority/guard enactment for new copy (reserved);
  - F-1 (the tenant units that later absorbed these acts, C-3).
- **Next step:** durable outcome reconciliation, which the record names; no packet was opened for it. Dispatch v4 ("one retained action status") was accepted by two reviewers after the v3 live run (decision log, *Dispatch v4 status cure accepted*). The record does not say explicitly that v4 closes the live run's duplicate-refusal observation. v4's own browser check "was explicitly simulated", and no live-transport re-run of v4 is recorded.

### C-3. Assignment/paging tenant unit and dispatcher/session composition — 2026-09-15
- **Packets:** `dispatch-tenant-unit-2026-09-15/` (v2), `dispatch-session-integration-2026-09-15/`.
- **What it is:** running the five human assignment/page acts on the owned tenant connection, reauthenticating after lock waits, and composing that with the signed-UUID cure (F-1).
- **Status:** `preserved code` + `component evidence`:
  - The unit was first `refused` ("REFUSED — P1 current-response authorization gap in the composed candidate").
  - v2: "P1 CLOSED on these exact successor bytes; bounded runtime cure APPROVED". Two further non-author approvals followed (`v2/reviewer-two/REPORT.md` `81120436…`).
  - Composition: 24 actual PostgreSQL methods (`evidence-manifest.json` `81c39c45…`). Independent reviewer: "APPROVED within scope" (`reviewer-one/REPORT.md` `a71a4466…`).
- **Depends on:** F-1; a real server transaction pooler, which is unqualified ("A client pool is not a server transaction proxy").
- **Next step:** none on its own. It is consumed by later compositions (C-4, G-4, F-1).

### C-4. Quarantine review and re-admission: server, client, tenant unit — 2026-09-15 (tenant unit **not ready**)
- **Packets:** `quarantine-review-binding-2026-09-15/` (protocol, `server-candidate`, `server-v2`, `client-candidate`, `client-v2`), `quarantine-row-composition-2026-09-15/`, `quarantine-row-composition-v2-2026-09-15/`, `quarantine-proposed-reason-2026-09-15/`, `quarantine-tenant-unit-2026-09-15/`.
- **What it is:** an authenticated, committed review of re-admitting a quarantined intake row, the console rows that show it, and moving the operation onto the owned tenant connection.
- **Status:**
  - **Server:** v1 was `refused` ("NOT APPROVED for the frozen five-target delta"). v2 was approved by both reviewers after "59 methods passed" (`server-v2/README.md` `ef413b6d…`).
  - **Client:**
    - client-v2 was `refused` by both reviewers ("REFUSE on the remaining P2 wording predicate"; "NOT APPROVED").
    - The label successor `quarantine-proposed-reason-2026-09-15/` has two reviewer ACCEPT/APPROVED verdicts on the one-label change (`verification.json` `0246e636…`).
    - The 70-source row composition v2 passed "685/685 tests in 23 suites".
  - **Tenant unit:** `preserved code`, "**not ready for adoption on the existing application role**" (README). Grant prerequisite (`GRANT-PREREQUISITE.md` `43e254be…`): "Application-role queue consumption is not authorized by current grants". There, "the unchanged base and the transaction successor both return500/42501".
- **Open:** "Durable attempt lookup, whole-application-unmount recovery, outer review history, overflow reversal, sealed proof and full visual/AT/operational acceptance remain open."
- **Depends on:**
  - A-6. The overflow consumption capability and failure classification are prerequisites. The overflow assessment's first-best is a narrowly privileged consume operation; the second-best is a table-specific DELETE exception. Either is a privilege/migration change.
  - D10 wording classification.
- **Next step (README):** "root evaluates the documented overflow-consumption prerequisite and its reserved-safeguard implications, then integrates any separately reviewed cure and reruns these unchanged regressions on the actual intended privilege basis." Blocked on the A-6 cure. The record does not state whether the grant change counts as a founder-reserved safeguard act. The README only says "reserved-safeguard implications" must be evaluated.

### C-5. Responsibility handoff and support obligations: decision preparation — 2026-09-14 → 09-15
- **Packets:** `handoff-event-preparation-2026-09-14/`, `support-obligation-preparation-2026-09-14/`, `handoff-build-readiness-2026-09-15/` (with `urgent-support-preparation-2026-09-14/`, listed under A-4).
- **What it is:**
  - a handoff contract candidate; Q8/answer 37 adopted its clause 10a;
  - a support-obligation candidate;
  - an R3 handoff implementation-readiness recommendation.
- **Status:** `preserved code` only as documents and characterizations; there is no product source.
  - The reviews are "ACCEPT the stated bounded current-behavior characterization" and "coherent as an unratified decision candidate".
  - READINESS says: "a wrapper around historical render-as-contact would preserve the wrong R3 semantics" (as the log paraphrases it).
- **Depends on:**
  - the Q8 exact schema/authority implementation and reserved enactment ("Its exact schema/authority implementation and reserved enactment remain owed");
  - answers 5–7 amendments;
  - P0 (parked) storage;
  - the stopped R3 lane (A-4).
- **Next step:** implementation through the R3 receipt→engagement→owned-work unit, which is stopped (A-4).

### C-6. CMMS reference qualification: decision input — 2026-09-14
- **Packet:** `CMMS-REFERENCE-QUALIFICATION-2026-09-14.md`.
- **What it is:** decision input. It opens: "Keep the locked reference pair: AssetWorks AiM and Brightly Asset Essentials."
- **Status:** a document; no code.
- **Depends on:** Q10 (answer 39, "Retain pilot-first qualification and its completion dependency"); campus/vendor access (Q12). The record authorizes no vendor contact.
- **Next step:** none. Judged by directory names and READMEs, no packet dated 2026-09-14 or later builds a CMMS integration.

## Family G — Approved guidance and delivery

### G-1. Approval-integrity cure (notice approval bound to an authenticated reviewed artifact) — 2026-09-14 — **the only `integrated` work**
- **Where:**
  - product paths, all tracked on this tree:
    - `packages/spine/api/console_api.py`, `packages/spine/criteria/people.py`, `packages/spine/notify/compose.py`;
    - new `packages/spine/approval_lock.py` and `packages/spine/notify/approval_review.py`;
    - seven test modules;
    - `web/src/console/CaseRoom.tsx`, `CaseRoom.test.tsx`, `ApprovalReview.test.tsx`;
    - new `db/migrations/0125_the_review_opening_stays_private.sql`;
  - evidence: `evidence/doors/approval-review-2026-09-14/`;
  - successor delta: `exchange/approval-refusal-wording-2026-09-14/`.
- **What it is:**
  - approval content is bound to an authenticated, coherent review;
  - the supported assessment and approval writers coordinate their transactions;
  - private proof material stays beside the immutable approval, outside the public projection.
- **Status:**
  - **`integrated`.** `git ls-files` lists every path above on HEAD `c484288d`. They arrived through the three red-first test commits `48b3956f`, `1d99dc4a`, `7b2f5f7a` (2026-09-14) and snapshot commit `eed41a66` ("snapshot: preserve unfinished approval integrity cure").
  - **NOT `landed on main`.** `git log origin/main --oneline -- <path>` returns nothing for `approval_lock.py`, `approval_review.py`, the 0125 migration, `test_approval_review.py` or `ApprovalReview.test.tsx`. Main's migrations end at 0123. This tree has 0125 and no 0124.
  - The **last full oracle on the cure is RED**: `evidence/captures/approval-review-oracle-cure-2026-09-14.txt` (`928eba31…`) reads "statespec-shards: RED ❌ · 118 modules · 2254 tests". Per the tracked-work review, "the console sentence guard rejecting `Audience evidence for this approval`".
  - Byte match: I recomputed 19 of the 21 manifest files matching on this tree (`code-review-two-cure-manifest-final.json`). The two differences are the rename to 0125 and `test_approval_review.py`. The tracked-work review proved both "are exactly their predecessors with literal `0124` changed to `0125`".
- **Latest independent review:**
  - the two original code reviews: review one "**Verdict: DO NOT LAND.**" (restricted-audience P1); review two refused the same defect;
  - the two cure reviews approve: review one "APPROVE for this bounded ordinary code review of the exact manifest below"; review two "APPROVE for this ordinary code-review stage on the bound 21-file submission … not a landing approval, the parent's full oracle".
  - The tracked-work review (`/root/whole_regression_review`, "I made none of the approval-integrity cure") calls the non-landing preservation "faithful".
  - The refusal-wording successor has two approvals. Review-two: "SAFE TO LAND for this exact two-file correction". It is not applied to the tracked product.
- **Depends on:**
  - **P0's migration 0124 landing on main first** ("P0 owns migration 0124 and must land first before 0125 can satisfy the gapless migration invariant"; "rebase once at PR time");
  - **restraint landing before Codex's first merge** (ledger: "Ruling42 explicitly keeps restraint before Codex's first merge");
  - D10's initial authority/guard enactment (founder-reserved) for the refused sentence, or a wording change. The D10 candidate is X-2;
  - Q13 or a human-run complete oracle, to earn a green oracle;
  - G-2, for the timed hold still in the tracked UI ("The tracked cure still uses the timed hold").
- **Next step:**
  1. Reconcile the refused sentence through D10.
  2. Integrate the approved refusal-wording delta.
  3. Once P0's 0124 is on main, rebase once and re-run the full oracle.
  - **Blocked:** on P0 (parked, owned by another hand), the D10 enactment (founder) and the oracle-access question (Q13).

### G-2. R6 notice approval/refusal review and accessible untimed confirmation — 2026-09-14
- **Packets:** `r6-notice-review-binding-`, `r6-notice-client-` (v2–v4), `r6-notice-live-transport-`, `r6-python312-verification-`, `r6-native-confirmation-` (v5, v6), `untimed-confirmation-preparation-2026-09-14/`, `untimed-confirmation-ratification-request-2026-09-14.json`.
- **What it is:** an outer reviewed-action commitment for notice approval and refusal (server), native untimed review/confirm controls replacing the timers (client), and the shared ReviewConfirm primitive.
- **Status:** `preserved code` + `component evidence`:
  - **Server:** "59/59 passed", with two approving reviews: reviewer-one "ACCEPT for the bounded server-cure review scope"; reviewer-two "No material refusal found in this bounded server candidate". Python 3.12 rerun: "All 99 distinct finite cases passed" (`r6-python312-verification-2026-09-14/verification.json` `c764dac0…`).
  - **Client:** v3 was `refused` ("Notice client v3 … is **REFUSED** despite its 127 maker cases", decision log). v4 has "182 suite tests passed", and reviewer-two says "No material refusal remains in the bounded v4 subject".
  - **Live browser/API/PostgreSQL witness:** "432 tests in nine files passed"; approval, refusal, changed-notice and invalidated-session actions were observed (`verification.json` `362ed03e…`).
  - **Shared confirmation v6:** "109/109 cases passed". Reviewer one on the v6 client slice: "No unresolved material finding". Reviewer two first `refused` client v5 ("Client v5 is **REFUSED** until corrected and rechecked"). Its appended "v6 cure review — supersedes only the client-v5 refusal" ends "SAFE TO LAND" (`r6-native-confirmation-2026-09-14/independent-review-two.md`).
- **Open:** "full ConsoleShell integration; complete native assistive-technology, visual and responsive qualification; durable outcome recovery after parent destruction; historical proof of the outer review; event folding/provider/delivery/reach."
- **Depends on:**
  - the **Q6 coupled reserved enactment**: "The coupled reserved design/wording/safeguard enactment and verified implementation remain owed" (answer 35);
  - D10 for the new routine refusal sentences.
- **Next step:** no packet after 2026-09-15. Its consumers were composed into the console lanes (C-2, G-4, F-6). Integrating it with the tracked approval cure (G-1) is my inference of the remaining product step; the record names no such packet.

### G-3. Correction workflow: origin/anchor, producer receipt, issuance storage, access, confession — 2026-09-15 → 09-19
- **Packets:** `correction-audience-anchor-2026-09-15/`, `correction-staging-receipt-2026-09-15/`, `correction-issuance-workflow-2026-09-15/` (`storage-v2`), `correction-origin-review-preparation-2026-09-15/`, `correction-access-investigation-2026-09-15/`, `confession-origin-owner-composition-2026-09-19/`.
- **What it is:**
  - a stored correction origin and obligation anchor;
  - an exact staging receipt for the correction producer;
  - metadata-only issuance operation storage (candidate 0129);
  - a human-review protocol for the origin;
  - access/ancestry investigation;
  - composition of the origin-aware constructors with the phase-owned confession module.
- **Status:** `preserved code` + `component evidence`:
  - **Anchor:** "passes **53 selected methods**" (maker); both reviewers gave a bounded APPROVE (`evidence-manifest.json` `011ce324…`).
  - **Producer receipt:** "10/10 passing actual PostgreSQL tests"; both reviewers APPROVED (`verification.json` `c2ab90a6…`).
  - **Issuance storage:** v1 `refused` ("REFUSED — P1: a concurrent staging write can reuse a deleted operation source and seal substituted correction content"). storage-v2 got two approvals (`482101b9…`, `da0bf3b6…`). The log adds: "This establishes the narrow post-wait storage cure, not protected HTTP access, complete issuance".
  - **Confession origin/owner composition:** 12/12, `owner-regressions/rehearsal/OUTCOME-run01.md` `a80e4119…`. This composition cured LivingLoop run04's three 409 failures.
  - **Origin review and access:** report-only proposals.
- **Open, in the record's words:**
  - "actual historical-source selection after withdrawal; merged source/survivor and transferred obligation provenance; actual reopen/reterminalize/reporting/proof performers … the separate two-human correction-under-freeze mechanism; and human review/display of the new origin/anchor";
  - "The temporary ordinary subset must remain explicitly incomplete until these branches work" (access note).
- **Depends on:**
  - D10 wording;
  - answer 23's two-human freeze correction requirement ("Corrections under freeze retain two independent approvers or the artifact-bound out-of-band witness fallback");
  - migration allocation, where 0129–0131 are exchange-only allocations (F-3);
  - P0 (protected content);
  - A-3 (report origin).
- **Next step:** "authenticated durable correction issuance/recovery, followed by the separately prepared pre-C1c review and partial-result recovery" (staging-receipt README). Not started after 2026-09-15 except the confession composition.

### G-4. Holds and campus freeze: server, consumers, tenant units, terminal invariants — 2026-09-14 → 09-15
- **Packets:** `r6-holds-review-binding-`, `r6-holds-client-` (v2, v3), `r6-holds-live-transport-`, `r6-freeze-review-binding-` (`composition-v2`, `posture-cure`), `r6-freeze-client-` (`integration`), `holds-tenant-unit-`, `freeze-tenant-unit-`, `holds-session-integration-`, `holds-freeze-integration-`, `terminal-hold-invariants-2026-09-15/`.
- **What it is:** three untimed-reviewed Holds acts (audience discharge, notice ending, overdue-task resolution) and the campus send freeze/lift. Each act runs on its owned tenant unit, and the two are composed. Terminal-hold invariants are enforced by a guard and a state candidate.
- **Status:** `preserved code` + `component evidence`:
  - **Holds server:** maker "103 selected test methods passed". Reviewer-one: "Bounded code verdict: APPROVE the eight-file delta".
  - **Holds client:** v2 was `refused` ("NOT SAFE TO LAND"). v3 has reviewer-one "ACCEPT for the bounded cancellation-ownership cure" and reviewer-two "SAFE TO LAND" (`0ace342f…`).
  - **Freeze server:** core `refused` ("REFUSE the frozen core candidate") → posture-cure v2 "APPROVE" → composition-v2 "81 tests passed".
  - **Freeze client:** `refused` (P2 focus) → the integration successor was accepted ("SAFE TO LAND", `2a1f2c2d…`).
  - **Tenant units:** Holds v2 and Freeze each have two non-author approvals.
  - **Holds+Freeze composition:** 4 root PostgreSQL methods. Independent composition review: "APPROVED for the exact bounded composition" (`holds-freeze-integration-2026-09-15/evidence-manifest.json` `ef43aa52…`).
  - **Terminal holds:** guard v2 "All80 methods passed". Both v2 reviewers approve: reviewer-one gives a "Bounded approval"; reviewer-two says "SAFE TO LAND … not approval to deploy the guard by itself", with 8 passing probes of its own. State candidate: "20/20".
- **Open, in the record's words:**
  - "The terminal-hold defect remains an explicit full-platform dependency: the maintained actual-PG witness still demonstrates terminal state with an unserved audience and live notice";
  - "Durable navigation recovery, persisted full outer review/actor history, historical receipt reconciliation, complete R3, full oracle, reserved enactment";
  - the Freeze posture's "known posture representation cure".
- **Depends on:** Q6 enactment (G-2); A-4 (the R3 handoff, "The handoff remains dependent on actual R3"); F-1.
- **Next step:** none named after the 2026-09-15 composition (console-tenant-units, F-1). Terminal enforcement is carried as a "full-platform dependency" with no owner.

### G-5. Delivery-outcome honesty and suppression cause — 2026-09-15
- **Packets:** `delivery-failure-honesty-2026-09-15/` (`candidate-work`, `read-error-v2`), `suppression-cause-preparation-2026-09-15/` (`candidate-work` v1–v3).
- **What it is:** truthful member/operator presentation of `failed` deliveries and suppression causes. No cause, receipt or read is inferred.
- **Status:** `preserved code` + `component evidence`:
  - **Delivery honesty:** the first composition was `refused` by both reviewers ("REFUSE … for the P2 read-error wording defect"; "NOT SAFE TO LAND"). read-error-v2 is approved by both ("my original P2 false-absence finding is resolved", `a8c356f2…`).
  - **Suppression query v3:** "12 focused methods passed" (`candidate-work/v3/final/README.md` `5e141327…`). That README was written before review. The decision-enactment log later records: "Suppression query finalv3 is now independently approved by two reviewers". It also records: "Sparse64/1/32768 still costs38.735ms versus v1's19.435ms; universal speed or production SLOs are not claimed."
- **Open:** "Existing failed-to-did_not_go semantics are untouched and remain the separate debt already assigned by root."
- **Depends on:** D10 (A43 panel sentence basis; "the initial D10 authority/guard enactment remain owed").
- **Next step:** the failed-to-did_not_go classification debt has no packet. No further step is named for suppression v3, which is approved.

### G-6. Restore-reach review/confirmation on the tenant owner — 2026-09-15
- **Packet:** `restore-reach-tenant-unit-2026-09-15/` (v2).
- **What it is:** restore-reach preparation and confirmation run on the owned tenant connection. The session is rechecked after the staging waits.
- **Status:** `preserved code` + `component evidence`:
  - v1 was `refused` ("REFUSED for the submitted current-authority boundary": the session expired during an actual event-literal FK wait and still committed).
  - v2 passed a cumulative 38 methods. Reviewer-one says "SAFE TO LAND" and reviewer-two gives a bounded APPROVE (`v2/evidence-manifest.json` `b6b2f1a0…`).
  - It was then composed into `console-tenant-units-integration-2026-09-15/` (F-1).
- **Open:** "A recorded closure remains a human claim, not proven contact or comprehension". Current numbering, server pooling and full ancestry are unqualified.
- **Next step:** none on its own.

## Family E — Proof and independent verification

### E-1. Tenant/system-event proof, worker chain checkpointing, card-proof recovery — 2026-09-15
- **Packets:** `member-system-proof-preparation-2026-09-15/`, `member-system-proof-worker-2026-09-15/`, `member-card-proof-recovery-2026-09-15/`.
- **What it is:**
  - a versioned tenant-head timestamp checkpointer, an additive export and an independent verifier extension, so proof covers card-less events such as member-record access;
  - wiring into the worker's chain organ;
  - additive recovery of invalid card timestamps.
- **Status:** `preserved code` + `component evidence`, all using local fictional RFC-3161 tokens:
  - **Checkpointer:** verifier 29 methods plus DB 10/10 (`EVIDENCE.json` `f5e3b4e8…`).
  - **Worker chain:** 24/24 (`EVIDENCE.json` `d0ce0868…`).
  - **Card-proof recovery:** "37/37 verifier methods and 38/38 PostgreSQL methods" (`EVIDENCE.json` `e2ce81f9…`). Its verifier reviews read "APPROVED for the bounded verifier recovery demonstrated here".
- **Open, in the record's words:**
  - "Production-scale anchoring cadence, institutional push, two independent TSAs, LTV, restore-gap handling, real member API composition, current migrations and external custody are not established here."
  - "Concurrent workers or a crash after signing can still cause duplicate TSA requests."
  - "Whole-tenant exports remain privileged and never become member-record projections."
- **Depends on:**
  - **the reserved safeguard enactment**: "this schema and verifier change remains a reserved safeguard enactment" (preparation README);
  - a real TSA and custody (founder/provider, answer 27);
  - P0 (parked) for appeal-content storage;
  - migration slotting (F-3).
- **Next step:** the ledger's 2026-09-15 plan was the "complete member appeal/rights journey, named responsibility and privacy-safe answer proof". That became A-7, which has no sealed-answer path yet. There is no further proof packet.
- Related: F-010 retained verification lives in M-7. Hash-chain/Merkle/TSA provenance at release scale, the tamper and load evidence, and the rights/hold/shred/exit/restore behavior (the authority review's "Proof and independent verification" row) have **no packet** dated 2026-09-14 or later beyond E-1 and M-7.

## Family F — Finished interface and operations (platform foundations, runtimes, console)

### F-1. Tenant transaction ownership and session integration — 2026-09-15
- **Packets:** `tenant-transaction-boundary-2026-09-15/` (report), `tenant-transaction-foundation-2026-09-15/`, `tenant-transaction-gate-coverage-2026-09-15/`, `tenant-session-integration-2026-09-15/` (v2), `session-claim-uuid-cure-2026-09-15/`, `console-tenant-units-integration-2026-09-15/`.
- **What it is:**
  - one explicit `tenant_transaction` owner in `tenancy.py` (READ COMMITTED with LOCAL tenant context per database unit), per ARCHITECTURE §7.2;
  - session lookups and notice approval/refusal moved onto it, with same-connection reauthentication after waits;
  - a canonical-UUID cure for signed URN operator claims;
  - a console composition of the restore, Holds/Freeze and intake units.
- **Status:** `preserved code` + `component evidence`:
  - **Foundation:** maker 29/29. Its harness is "explicitly packet-only".
  - **Ordinary gate coverage:** "29/29 passed" (`verification.json` `b6654f71…`).
  - **Session integration:** the initial six-target subject was `refused` ("REFUSED — P2 ordinary regression integration"). v2 ran 67/67 on ordinary discovery, and both non-author reviewers approved it (log: "ReviewerONE ran36/36 … Original refuserTHREE ran8/8").
  - **UUID cure:** 14/14 after 14 failing baseline methods. Two approvals.
  - **Console composition:** run01 8 methods on 64 sources and intake01 3 on 65 ("distinct runs, not11-on65"). The composition reviewer said "APPROVED for this exact bounded composition" (`reviewer-one/REPORT.md` `eab762bc…`).
- **Open, in the record's words:**
  - "This proves a bounded foundation, not full §7.2 compliance: the separately owned notice/session integration, unmigrated API/worker families, actual server transaction-pooler multiplexing and reset behavior, and ordinary gate coverage remain."
  - "A client pool is not a server transaction proxy". A read-only Docker image inventory found no cached pgbouncer image.
- **Depends on:** a real server transaction pooler (unqualified; operations); F-3; production least-privilege review.
- **Next step:** "migrate remaining database units without collapsing independent durability". The 2026-09-19 source-fence work (F-2) and the integrated worker (M-6) continued this for worker organs. Legacy console routes not yet migrated remain listed as open.

### F-2. Case source-fence writer protocol — 2026-09-19
- **Packet:** `member-appeal-workflow-2026-09-15/case-authority/security/source-fence/` (with `composition-plan/` and `source-completeness/` beside it).
- **What it is:** a dedicated per-tenant source-fence row. Ordinary source writes take KEY SHARE; security admission takes an exclusive UPDATE. The fence is acquired **before** participating identity, source or parent row locks. Guards cover reports, receipts, ancestry, cards, DEKs and the graph.
- **Status:** `preserved code` + `component evidence`:
  - The first run was a `failed run` at import ("**No candidate test verdict exists.** … `ModuleNotFoundError: No module named 'psycopg'`", `EVIDENCE.md` `239b9625…`). The cached runtime had lost files.
  - After a fresh dependency setup: "all 18 exact source-fence methods passed" (`driver-rehearsal/OUTCOME-REVIEW.md` `aee520bf…`, reviewer "independent of source, test and runner makers").
- **Limits:** "Counts are finite contracts, not full-platform coverage. Writer closure, protected retention, operator authority, proof sealing, full worker/provider and real-use gates remain." Also: "No new authority, policy, deadline guarantee or caller-certified clearance follows."
- **Depends on:** F-1; F-4 (runtime).
- **Next step:** writer adapters were applied organ by organ in M-6. Complete writer closure is not claimed.

### F-3. Migration release integrity and migration numbering — 2026-09-14 → 09-15
- **Packets:** `migration-release-cure-2026-09-14/` (v2–v4, `integration/v2`), `migration-release-verification-2026-09-14/`, `migration-numbering-successor-2026-09-15/`, `founder-rulings-followthrough-2026-09-15/`.
- **What it is:**
  - a corrected migration runner, meaning release-time integrity: lexer/parsing controls, rollback and retry, lock continuity, crash at commit boundaries;
  - its maintained regression module;
  - the founder-directed 0124→0125 rename;
  - a numbering overlay for the frozen candidate stack.
- **Status:**
  - **Release cure:** v3 was accepted by two readers, then `refused` ("**Later migration finding: v3 is refused.**" — an encoded `set_config` bypass). v4 refuses the `U&` token form. The first maintained integration was `refused` (P2 cancellation cleanup). Integration v2 (`04ce0513…`) has two "SAFE TO LAND" rechecks (log, *Migration v3 accepted…*): "18 tests passed". `preserved code` + `component evidence`, with "The exact full oracle, applicable authority/enactment and release qualification remain outstanding."
  - **Release verification:** "ACCEPT the bounded probe results … as evidence of release-readiness defects. REFUSE any interpretation that the current runner is qualified for repeat release or interrupted-release recovery" (`independent-review.md` `bae5c260…`).
  - **Numbering successor:** 67 targets; "seven files change only numbers/references, 125–130 are unique, and 131 remains the report-origin allocation". The log adds: "The earlier67 numbering overlay still contains the refused predecessor storage/dispatch versions and is not silently upgraded by these reports."
  - **Rename and trailers:** done on the c380 branch at the founder's direct instruction. The tracked 0125 file exists on this tree; 0124 does not.
- **Depends on:**
  - **P0 (parked; owns 0124) landing on main first**;
  - Q13 or a human-run oracle for any complete-oracle claim;
  - a real release host / RDS / role qualification (founder activation);
  - the exchange-only allocations 0126–0131, which "are historical, not current allocations" for the older 0125–0128 stack.
- **Next step:** successors "must update their actual filenames, ledger versions, dependency maps and assertions, then earn fresh integration evidence with P0's landed floor". Blocked on P0.

### F-4. Local runtimes and dependency qualification — 2026-09-14 → 09-24
- **Packets:** `runtime-role-parity-2026-09-14/`, `r6-python312-verification-2026-09-14/`, `local-spine-runtime-qualification-2026-09-19/`, `pipeline-runtime-qualification-2026-09-19/`, `living-loop-runtime-qualification-2026-09-19/`, and **`living-loop-runtime-restoration-2026-09-24/` (untracked, created 2026-09-24)**.
- **What it is:** host-bound local interpreters and dependency sets for the fictional rehearsals, plus a runtime-role parity investigation.
- **Status:**
  - **Role parity:** a characterized defect plus a proposed repair. Record: "A direct `spine_app` login reproduces the queue/evidence failure … A narrowly directed reader membership removes those two failures". Independent review: "The current migration set does not establish that membership". `preserved code` (probe only). The fix is a migration/grant change and is not applied.
  - **Runtimes:** `component evidence` for dependency-only preflights:
    - driver preflight: `local-spine-runtime-qualification-2026-09-19/PREFLIGHT-OUTCOME.md` `d757270b…`;
    - Pydantic pipeline preflight: `pipeline-runtime-qualification-2026-09-19/PREFLIGHT-OUTCOME.md` `d0f5ee1e…`;
    - HTTP runtime: `living-loop-runtime-qualification-2026-09-19/OUTCOME-run04.md` `41dcf61c…` ("PASS within the declared dependency-only scope"). run01 to run03 were RED and are preserved.
    - The qualified manifest is `RUNTIME-v2.json` `9b9aca92…`. The HANDOFF names it as "a macOS ARM host-bound qualification, not a portable attestation".
  - **New since the checkpoint:** the restoration README (untracked) records that the nightly `/private/tmp` clean deleted the qualified runtime: "552 of RUNTIME-v2's 574 runtime files are gone; all 16 staged wheels are gone", and "Every instrument that binds RUNTIME-v2 refuses in this state, including the source12 dispatch11 instrument." `restore.py` is **DISABLED** until an independent review exists. `RESTORATION-REVIEW.md` (untracked, 2026-09-24) holds only its method, walls and packet hashes: **no finding and no verdict yet**.
  - Precedent: the 2026-09-19 source-fence failure (F-2) was also a cached runtime missing files ("its pyvenv.cfg is absent and its psycopg package source/metadata files are absent").
- **Depends on:** the macOS host and its Homebrew Python 3.12.14 (`30b2a6bf…`); the local pip cache for the wheels; the eight c380 evidence files that RUNTIME-v2 binds by absolute path ("Leave c380 intact until every run that binds RUNTIME-v2 is done").
- **Next step:**
  - an independent review of the restoration packet, then one reviewed `restore.py` invocation. The README says "Restore it, then use it promptly", because a restored runtime in `/private/tmp` will be purged again.
  - Durable relocation "changes every runtime pin and needs a reviewed successor chain".
  - This step is **on the critical path for every fictional rehearsal in M-4 and M-5**.

### F-5. OIDC expiry validation — 2026-09-19
- **Packet:** `oidc-expiry-validation-2026-09-19/`.
- **What it is:** refuse a correctly signed ID token whose `exp` is NaN, infinite or an overflowing exponent.
- **Status:** `preserved code` + `component evidence`. `OUTCOME-v2.md` `7fa40fd6…`: "**The baseline reproduces the defect; the candidate passes the same eleven methods.**" The ledger: "this is not full SSO/TLS qualification."
- **Depends on:** real IdP/SSO (pilot, Q10, Q12). It is consumed by M-6's LivingLoop selection.
- **Next step:** none on its own.

### F-6. Operator console: server composition, truthful reads, row validation, reload and session focus — 2026-09-14 → 09-15
- **Packets:** `console-server-composition-2026-09-15/` (v2, v3), `console-read-failure-`, `console-read-composition-`, `console-row-validation-`, `case-read-focus-2026-09-15/`, `r6-console-session-propagation-2026-09-14/` (v2), `r6-session-recovery-focus-2026-09-15/` (v2).
- **What it is:**
  - one composed server: correction guards, quarantine privacy and the truthful notice reader;
  - reads that cannot be verified are not shown as empty records;
  - whole-response row validation;
  - a stable Reload-case control;
  - session revocation propagated across the console shell;
  - operator-session recovery focus.
- **Status:** `preserved code` + `component evidence`:
  - **Server composition:** "53/53 passed". The v1 test integration was `refused`. Both reviewers approved the v3 successor (`integration-result.json` `d854508a…`).
  - **Read failure:** APPROVE.
  - **Case-read focus:** bounded APPROVE, 34/34.
  - **Session propagation:** "674/674". The first review was `refused`; the v2 reviews read "bounded ACCEPT" and "SAFE TO LAND" (`verification.json` `cf1e4948…`).
  - **Session recovery focus:** first `refused` (P2). v2 got two approvals (`v2/reviewer-two/REPORT.md` `e2290698…`).
  - **Row validation:** the README says "Root is the maker; two independent reviews are still owed", and the packet holds no verdict file. The decision-enactment log records one review of the row delta inside the Quarantine composition: "Client reviewone04da0102…84ea gives bounded approval to the complete Dispatch/Escalations row delta, but refuses Quarantine". The second review of the row delta is not visible to me.
- **Open:** native AT and visual qualification; the whole ConsoleShell; D10 classification of new strings. There is a "proposed routine D10 loading text", "Reading operator session".
- **Depends on:** D10 (X-2), Q6 (G-2), F-1.
- **Next step:** a second independent review of the row-validation delta appears owed. There is no later console packet.

### F-7. Hosting direction and Gate A infrastructure preparation — 2026-09-14
- **Packets:** `gate-a-infrastructure-preparation-2026-09-14/`, `free-hosting-research-2026-09-14/`.
- **What it is:** an infrastructure direction, a cost forecast and research for the future hosted release. The founder chose local development now and future AWS ECS/Fargate with managed PostgreSQL (answer 40).
- **Status:** documents only. Independent audit: "REFUSE deployment-ready interpretation; ACCEPT this report as bounded preparation evidence only."
- **Depends on:** founder acts: "The founder retains account/billing, privileged setup, secret seating, immutable-retention acceptance and Gate A go" (answer 27); credit eligibility; the outside governance reader seated before Gate A (answer 25).
- **Next step (record):** "Complete local release preparation. Close image, role, migration-history, provider-assembly, monitoring and release-concurrency gaps with ordinary regression tests and independent review. Keep the infrastructure gate shut." There is no packet for it after 2026-09-14.

## Cross-cutting — authority and enactment preparation (not an engineering capability family, listed because it gates landings)

### X-1. Decision record and the R1/R2 sequence/authority amendment — 2026-09-14
- **Packets:** `decision-enactment-2026-09-14/` (with its 3,485-line `README.md` log, 2026-09-14 → 09-15), `buildout-sequence-preparation-2026-09-14/`.
- **What it is:**
  - a public record of the founder's answers 1–40 (`public-selections-preview.md` `23167945…`; record patch `01-public-selections.patch` `1b7ca704…`);
  - the prepared contract and standing-authority addenda (`contract-addendum.md` `c5de9fac…`, `standing-addendum.md` `18f25e79…`);
  - the amendment patch `02-approved-sequence-authority-v2.patch` `17d8a880…`.
- **Status:** `preserved code` (patches). The record patch is applied only in an off-tree worktree; the tracked-work review describes it as "reconstructible" and does not claim it applied anywhere else.
  - The record's fidelity reviews read "SAFE" / "ACCEPT for the bounded public recording purpose". The record-only full oracle passed with Docker access (log). The v2 amendment's two readers accepted the correction.
  - **Not enacted.** The checkpoint authority review: "the approved September 14 sequence and standing-authority addenda have **not been enacted into the locally observed main or HEAD copies**".
- **Depends on (founder):** "The prior authority record, genuine founder-authored standing amendment, applicable independent reviews, full oracle, reserved merge and explicit session close/start remain outstanding acts" (answer 30).
- **Next step:** founder enactment. The engineering hand prepares and must not "counterfeit authorship".

### X-2. D10 console wording authority and guard — 2026-09-14
- **Packet:** `wording-enactment-2026-09-14/` (v2, v3, `evidence-candidate/`, `section22-preparation/`).
- **What it is:** the bounded ordinary console-copy delegation plus W1–W6, founder answer 31. It contains:
  - an authority/guard/catalog candidate;
  - a separate product cure (`961f10d8…`);
  - a §22 mirror/reseal preparation.
- **Status:** `preserved code`.
  - v2's mechanism was `refused` by both readers ("Mechanism verdict: REFUSED. One P1 defect remains").
  - Both v3 readers say "SAFE TO LAND" within the bounded mechanism/evidence scope. Review one: "I approve the narrow mechanism cure and the combined evidence references".
  - Neither verdict enacts it. The v3 README: "Fresh independent mechanism review, Linux/CI qualification of v3, the full oracle, reserved authority/safeguard enactment and formal §22 work remain outstanding."
- **Depends on (founder):** "The initial authority/guard change remains a founder-reserved enactment and merge" (answer 31). A guard change is a checker change: answer 29 says "The founder-reserved checker-change landing covers gate/reviewer machinery".
- **Why it matters:** the approval cure's oracle is RED on exactly this guard (G-1). New routine copy in C-2, G-2, G-3, G-5, F-6 and A-6 all wait on the enacted boundary.

### X-3. Founder rulings follow-through, the integration-authority audit, and the Q13 fork — 2026-09-15 → 09-24
- **Packets:** `founder-rulings-followthrough-2026-09-15/`, `INTEGRATION-AUTHORITY-REVIEW-2026-09-19.md` (`6036ebd8…`), and **`FORK_Q13_2026-09-24.md` (untracked, 2026-09-24, written by the current accountable hand)**. The rulings record itself is on main: `git show origin/main:exchange/RULINGS_2026-09-15.md`.
- **What it is:**
  - The follow-through carried out the founder's direct instructions: the 0124→0125 rename; three commit-trailer amendments; the non-checker merge bar ("oracle/tests green, declared retrievable basis, no actual judging refusal, and two approving reviewers who built none of the change").
  - The audit separated task scopes from genuinely reserved acts.
  - The fork asks the founder whether the oracle's person-data scan may read the never-open files.
- **Status:** documents. The fork lists options A (the narrow automated exception, "my first recommendation"), B (CI is the oracle of record) and C (a human-run complete oracle). "Nothing below is decided."
- **Depends on:** founder rulings. In the fork's own words: "**So under the conservative reading, no hand can land anything until he rules.**"
- **Next step:** the founder answers Q13. Meanwhile, per the fork, the hand "runs no scan of the full tree … keeps preparing landable packages".

### X-4. The 2026-09-23 checkpoint and PARK — preservation, not engineering
- **Packet:** `checkpoint-2026-09-23/`. Snapshot commits `eed41a66`, `303018d2`, `dab1b29a`; this tree's HEAD `c484288d`.
- **Status:** READY for continuity, per `FRESH-READER-REVIEW.md`: "**READY for continuity.**" It is conditional only on the final two-file receipt, which HEAD `c484288d` publishes ("checkpoint: publish independent continuity review and remote receipt").
- **Depends on:** the founder's continuation instruction. "No next timer, autonomous runtime or implementation assignment armed."

---

## (a) Independently doable now, without a founder act — dependency-ordered, as of `c484288d`

**Precondition.** Everything here still needs the founder's **continuation instruction**, because the PARK says "no next timer, autonomous runtime or implementation assignment armed". The untracked 2026-09-24 packets state that their maker "acted as the accountable hand under the founder's live command of 2026-09-24". No file I read says whether that command lifts the PARK for all engineering.

**What the list covers.** None of the steps below needs Q11–Q13, R1/R2, D10, a sealed amendment, activation, accounts or pilot access. **Landing** any of them does, under the Q13 fork's conservative reading; see (b).

**Order.** Items marked ‖ can run in parallel. Items marked (gap) are not named as a step in the record.

1. ‖ **Static independent reviews that need no runtime.** These gate everything after them.
   1. The F-4 runtime restoration review (possibly already done in `1779ec0e`).
   2. The full M-4 source12 dispatch11 instrument review: "runner, parent, selector, source/test closure, call guards, network scope, SQL order and cleanup" (possibly already done in `b021ccb3`).
   3. The M-5 finalization candidate02 source review (in progress, untracked).
   4. *(Removed: the report-origin v3 recheck I first listed here was already done; see A-3.)*
   5. *(Removed: the suppression v3 rechecks were already done; see G-5.)*
   6. The F-6 second review of the row-validation delta.
2. **F-4:** one reviewed `restore.py` run, or a reviewed durable relocation successor. **Critical path.** Every rehearsal binds RUNTIME-v2, and a `/private/tmp` runtime is purged again once unused.
3. **M-4:** the enabling-only delta, then **one** finite fictional dispatch11 run, then an independent audit. This needs items 1.2 and 2.
4. **M-4:** a reviewed successor to the disabled source12 worker adapter, then the one-method worker run (original clocks and child480/parent600), then an audit. This needs an actual dispatch11 PASS. A failure calls for diagnosis, "not repeated retries or relaxed deadlines".
5. ‖ **M-5:** meaningful tests for candidate02, a reviewed instrument, and a serial run. This needs items 1.3 and 2. After that come restart recovery, the broader eight publication-recovery methods and worker scheduling integration.
6. **M-4 + M-5:** integrate the finalization, Q5 unit and publication recovery into the worker. Then run a whole-journey cohort on current source. whole28-v6 is stale SOURCE09 and must not be run as the current composition. Remaining F2 cleanup cases and an AC-5 measurement of "the selected intake/console path" follow.
7. **M-6 (gap):** re-run the eighteen LivingLoop journeys on the M-4 bytes. The record names no such run.
8. ‖ **Other named engineering, fictional, not founder-gated:**
   1. C-1: the coordinated wire/event dispatch candidate.
   2. G-3: authenticated durable correction issuance and recovery, then the pre-C1c review.
   3. A-7: the appeal producer and HTTP route; the concern / original-jurisdiction admission; the protected review workflow.
   4. E-1: sealed-answer proof and duplicate-TSA concurrency.
   5. F-1: migrate the remaining console routes and worker units.
   6. A-1 and A-2: the remaining member-record recovery and rights journeys.
   7. F-7: local release preparation.
   8. A-6/C-4: the overflow consume operation plus classification. Caveat: its privilege/grant part may count as a "reserved-safeguard" change; the record leaves that to be evaluated.

## (b) Founder-gated items and the exact act each needs

| # | Item | Exact founder act (record wording) | Gates |
|---|---|---|---|
| 1 | PARK (2026-09-23) | An explicit continuation instruction ("Resume only on the founder's continuation instruction") | All work |
| 2 | **Q13**: may the oracle's person-data scan read the never-open files? | Choose A (narrow automated exception), B (CI as oracle of record) or C (human-run complete oracle), recorded in `exchange/RULINGS_<date>.md` (`FORK_Q13_2026-09-24.md`) | Every landing, under the conservative reading; every complete-oracle claim |
| 3 | **R1/R2** sequence and standing-authority addenda | "The prior authority record, genuine founder-authored standing amendment, applicable independent reviews, full oracle, reserved merge and explicit session close/start" (answer 30) | Broad execution grant (X-1) |
| 4 | **D10** wording authority/guard | "The initial authority/guard change remains a founder-reserved enactment and merge" (answer 31) | G-1's RED oracle; all new routine copy |
| 5 | Q3/D11 paired grading | "The grading/pin amendment and safeguard merge remain reserved" (answer 32) | Model-quality qualification |
| 6 | Q4 source minimization | "The sealed-source enactment, implementation and qualification remain owed" (answer 33) | M-series prompt/output recording |
| 7 | **Q5** twelve-clause qualification/attempt amendment | "reserved enactment and provider qualification remain owed" (answer 34) | M-2…M-5 going beyond fictional scope; the Q5 safety consumer |
| 8 | Q6 untimed design and control labels | "The coupled reserved design/wording/safeguard enactment and verified implementation remain owed" (answer 35) | C-2, G-2, G-4 consumers |
| 9 | Ratification recovery/discharge | Answer the pending question: "whether to approve bounded current replacement or retain individual founder dispositions. **No answer has arrived**" (ledger, *recovery question pending…*) | M-6/M-7 recovery discharge |
| 10 | Q7 co-keeper seat/trigger | Prepare, review and enact the reserved Vision amendment; no appointment is made (answer 36) | Governance plurality |
| 11 | Q8 legacy reclassification | "Its exact schema/authority implementation and reserved enactment remain owed" (answer 37) | C-5 |
| 12 | Answer 11 thresholds | Ratify the measured operating point after calibration | Model gating |
| 13 | Q9 / answer 27 infrastructure | "account/billing, privileged setup, secret seating, immutable-retention acceptance and Gate A go" | F-7, hosted release, real TSA |
| 14 | Answer 25 outside reader | Seat a willing outside governance reader before fictional Gate A | Gate A |
| 15 | Q10 pilot-first | Actual campus/vendor access (CMMS AiM/Brightly, SSO); "simulations do not earn integration acceptance" | C-6, real SSO, complete-integration claim |
| 16 | Q11 (deferred) | Hidden-evaluation custody | Qualification acceptance |
| 17 | Q12 (deferred) | People, access, review windows, procurement | Human language review, staffing, access |
| 18 | Parked packages | P0 (owner) lands migration **0124** before the approval cure's 0125 (ruling 44 per the ledger). Restraint lands "before Codex's first merge" (ruling 42). Doctrine §4.8b HOLD is "the founder's alone to lift". Owners land them in the founder's order. | G-1, F-3, every migration landing |
| 19 | Sealed/checker changes | "Checker/safeguard changes remain his merge"; the E-1 schema/verifier is "a reserved safeguard enactment" | E-1, X-2, any gate change |
| 20 | Real use | Answer 28 joint founder/campus shadow acceptance on evidence (zero sends); later activation and expansion | Field acceptance |

## (c) Where the record contradicts itself or another source

1. **Registry outcome independence.**
   - The outcome report (`candidate11/registry-boundary-rehearsal-v1/OUTCOME-run01.md`) says: "root did not author the product change or test bodies. Root authored only the separately reviewed enabling delta." The ledger (*Registry boundary passed*) says: "Root independently audited saved outcome 8b7aaa…".
   - Against both, the checkpoint authority review says: "falsely says root 'did not author the product change' … Root authored the source11 wrapper-assertion removal."
   - The record corrects this itself, append-only.
2. **Q13's identity.**
   - The ledger, 2026-09-19: "Q13 remains an unidentified carried marker: recover its actual question before asserting a specific dependency or answer".
   - The decision log, 2026-09-14, had already named it: "Q13 was submitted through AskUserTool with a narrow automated-scan exception recommended, and a human-run complete oracle as the second course."
3. **Which lineage ran the person-data scanner.**
   - `FORK_Q13_2026-09-24.md`: "The Claude Code lineage has run it locally …" and "The Codex lineage stopped and asked instead."
   - The Codex lineage's own 2026-09-14 record, `dispatch-recovery-2026-09-14/README.md` ("Preparation verification and stop record"), says: "The existing fictional-register suite passed all 12 tests (6.757 seconds)."
   - So the record says both that Codex did not run the scanner and that a Codex continuation did. That run may predate the oracle-scope finding (`decision-enactment-2026-09-14/oracle-scope-review.md`), but I did not establish the order.
4. **The runtime the HANDOFF names as qualified.**
   - HANDOFF: "The qualified local runtime is `/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python`".
   - Restoration README, 2026-09-24: "552 of RUNTIME-v2's 574 runtime files are gone". This is state that changed after the checkpoint. Commit `1779ec0e` claims the runtime was restored; I have not verified that.
5. **Finalization review.**
   - HANDOFF: candidate02 "full independent source review has NOT occurred".
   - An untracked `candidate02/SOURCE-REVIEW.md` now exists, with no verdict when I read it.
   - The state moved; this is not yet a contradiction of substance.
6. **Main's tip.**
   - HANDOFF and PUBLICATION: remote main `92c19335` ("observed remote main unchanged").
   - This tree's cached `origin/main` is `187deac9`: authored 2026-09-23 23:39 IST, committed 2026-09-24 00:56 IST. The reflog shows a fetch at 00:56:44 IST, which I did not make.
   - The Q13 fork says "#174 merged on 2026-09-23". Without network I cannot confirm that `187deac9` is #174; its subject carries no PR number.
7. **Door identity for merges** (an apparent tension; it turns on which role the hand holds).
   - HANDOFF: "Do not add an extra door-identity prerequisite against that later direct ruling".
   - Answer 2 (2026-09-14): "the required independent door identity for unattended landings".
   - `START_HERE.md`: "a delegated, scheduled or unattended session is the accountable hand only when its landing carries the approving review of the door identity `libration-door`".
8. **The HANDOFF log's end** — a stale statement, since corrected.
   - Authority review: "`session/HANDOFF_LOG.md` still ends with the September 14 continuation entry".
   - This tree's log ends with the 2026-09-23 PARK entry. The fresh-reader review records the correction (finding 1).
9. **Runtime manifest name** — corrected.
   - Fresh-reader: "The initial handoff names `RUNTIME.json` with digest `9b9aca92…` … the stated digest belongs to `RUNTIME-v2.json`".
   - The current HANDOFF names `RUNTIME-v2.json`.
10. **Untimed-confirmation status** — stale.
    - `untimed-confirmation-ratification-request-2026-09-14.json`: "No answer or ratification received."
    - Public selections, answer 35: "The founder ratifies both the untimed review-and-confirm addendum and all 15 review/final action-label pairs".
11. **0125 tracked or untracked.**
    - Tracked-work review: "this worktree additionally has untracked0125" (c380).
    - On this tree, `db/migrations/0125_the_review_opening_stays_private.sql` is tracked through snapshot `eed41a66`.
    - Both are true of different trees. The same bytes carry sha256 `3218d204…`.

## Accounting

**Counted.**
- 156 entries match the dated globs at first listing. Of those, 152 are packet directories and 4 are top-level files:
  - `BUILDOUT-CONTINUATION-2026-09-15.md`;
  - `CMMS-REFERENCE-QUALIFICATION-2026-09-14.md`;
  - `INTEGRATION-AUTHORITY-REVIEW-2026-09-19.md`;
  - `untimed-confirmation-ratification-request-2026-09-14.json`.
- One more file, `FORK_Q13_2026-09-24.md`, appeared during the investigation.
- Those entries map into **39 workstream entries**: A 7, M 8, C 6, G 6, E 1, F 7, X 4 (7+8+6+6+1+7+4 = 39). A mechanical check confirmed that every one of the 157 dated entries now present, including the later `FORK_Q13_2026-09-24.md`, is named in at least one entry, by full name or name stem. The ledger file is a source, not an entry.

**Could not determine.**
- Anything in commits `b021ccb3` and `1779ec0e`, or in the files that appeared after the tip moved; see the notice at the top.
- Whether the founder's "live command of 2026-09-24" lifts the PARK.
- Whether the overflow DELETE/consume capability counts as a founder-reserved safeguard.
- The final second review of console row validation.
- Whether `187deac9` is PR #174.
- The actual state of the parked packages. They are walled, and I did not open them.
- Any per-method result whose only evidence is inside nested run directories I did not open. I relied on README, REVIEW and OUTCOME files and the ledger.
- For deep 2026-09-15 packets such as the Holds/Freeze client versions, I recorded the latest reviewer verdict I found by filename. A later, differently named review may exist.

**Corrected during writing.**
- **G-5:** I first recorded the suppression v3 rechecks as owed, following the v3 README. The decision-enactment log records two approvals. I corrected G-5 and list (a).
- **C-2:** I first described a duplicate-refusal cure as unstarted. Dispatch v4 is a presentation-status cure accepted by two reviewers; whether it closes that observation is not stated.
- **A-3:** I first recorded the report-origin v3 independent recheck as owed, following the v3 README. `v3/reviewer-one/REPORT.md` shows the original refuser approved it. I corrected A-3 and list (a).
- **Entry count:** I first wrote "41 workstream entries". A heading count gives 39, and I corrected the figure.
- **G-2:** I first wrote that reviewer two's native-confirmation review was only a refusal. Its appended v6 section ends "SAFE TO LAND", and I corrected the entry.
- **F-6:** I first wrote that no review of the row-validation delta existed. The decision log records one bounded approval inside the Quarantine composition, and I corrected the entry.
- **C-6:** I softened a claim that no CMMS work had started. It now says only that no packet is a CMMS integration by name or README.

**Method limits.**
- sha256 prefixes were recomputed from raw bytes. The only digests I did not recompute are those I quote from the record, and each of those is attributed to its source.
- I ran no target code, test, launcher, Docker, psql or network command.
- I read nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, `~/Work/libration-campaign/build/`, `~/Work/Libration Docs`, or the c380 worktree.
- In the repository I wrote only this file. Temporary read-only extracts of the ledger and packet indexes, plus one read-only summarizing helper script, went to the session scratchpad outside the repository.
