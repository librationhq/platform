# Runtime identity parity — 2026-09-14

**A direct `spine_app` login reproduces the queue/evidence failure while the exercised intake, session, approval, fake-dispatch and folding paths work. A narrowly directed reader membership removes those two failures in the disposable database without expanding the reader's measured object privileges.** This is a characterized defect and tested repair proposal, not an applied product cure, complete runtime qualification, green oracle or deployment acceptance.

The governing buildout decisions remain in the founder's decision record outside the repository. This work is report-only T0 sandbox preparation, under the requested investigation and independent-verification scope. Product/canon/safeguard files and all four parked packages were left unchanged. The broader implementation sequence and reserved amendments remain unactivated by this report.

## Instrument and distinction from earlier evidence

The earlier assessment drove the queue with `SET SESSION AUTHORIZATION spine_app`. This run goes further: the application connects directly as `spine_app`, and its actual HTTP connection factories and worker `_connect` use that DSN. PostgreSQL reports both `session_user` and `current_user` as `spine_app`, `rolsuper=false`, `rolbypassrls=false`. The baseline cannot SET the reader role.

In the uniquely owned, fictional `spine-intake-test-pg-24141` container only, the instrument applied the working tree's migrations and temporarily gave `spine_app` LOGIN with a fictional local credential. That enables a genuine login test of the existing role/grants; it does not establish that a deployed credential, infrastructure account or real environment has been seated. No credential or role was changed in an existing deployment. The container and owned volume were removed afterward by the test harness's `docker rm -f -v` cleanup; its container-absence check returned false for presence. The final captured cleanup does not inventory all Docker volumes independently.

`runtime_probe.py` runs three sequential legs against that one disposable database: privileged control, restricted login with shipped grants, restricted login with candidate membership. Each leg seeds its own draft notice and three fictional recipients using privileged fixture setup, then approves it through the actual session/review/approval HTTP routes. The real worker `beat` is called with an in-process fake SMS adapter. This is **not** a report flowing through understanding and routing into that draft: those connections are deliberately not claimed.

The candidate's only role-membership change is:

```sql
GRANT spine_console_reader TO spine_app WITH INHERIT FALSE, SET TRUE;
```

The actual resulting membership is `inherit=false, set=true, admin=false`. An eventual reviewed migration should state all three options explicitly, as the independent design review recommends. No object privilege, role ownership, view definition, RLS policy or application exception handling was changed for the candidate.

## Observed result

| Exercised behavior | Privileged control | Restricted, shipped grants | Restricted, candidate membership |
|---|---|---|---|
| Unauthenticated card ledger | 401 | 401 | 401 |
| Member intake | 200, admitted | 200, admitted | 200, admitted |
| Sign-in and who-am-I | 200 | 200 | 200 |
| Queue | 200 | Role-assumption exception | 200 |
| Evidence / foreign-evidence endpoint | 200 | Role-assumption exception | 200 |
| Notice list, exact review, approval | 200 | 200 | 200 |
| Console health | 200 | 200 | 200 |
| Worker beat errors | Empty | Empty | Empty |
| Each leg's delivery results | 3 gateway-accepted | 3 gateway-accepted | 3 gateway-accepted |
| Each leg's notice state | notice_active | notice_active | notice_active |
| Newly folded events per beat | 11 | 11 | 11 |
| Ledger after beat | 200 | 200 | 200 |

HTTP exceptions were captured from TestClient's application-exception path; no numeric HTTP status is invented for those failures. Each fake adapter accepted three calls; acceptance is not carrier delivery or human receipt. Every ledger returns ten card entries including approval and dispatch; each beat also folds its intake report, hence eleven newly folded events. The ledger's cumulative tenant chain counts are 11/22/33, not each card's entry count. Its verifier reports zero canonical/chain breaks while expressly leaving Merkle, timestamp and coverage unchecked.

Both evidence-success responses used for the restricted candidate are empty lists. The experiment establishes restoration of the route's role switch and query execution, **not successful retrieval of populated evidence**. That positive fixture remains part of later runtime qualification.

After the candidate, direct catalog/column-privilege enumeration still finds exactly three SELECT-readable reader relations: `console.queue`, `console.intake_backlog`, `console.card_evidence`. Actual queries under the reduced role cannot read reporter identity or raw content from `spine.reports`, or base rows from `spine.cards`. A populated queue contains ordinary content and an elevated-content row with NULL content. Its foreign card is absent; an administrator query proves that foreign card exists. Restricted base-table reads see the own card and not the foreign card, and a foreign insert is refused by RLS. The app role is restored after both successful reader work and denied SQL. A subsequent own-tenant write was tested after the queue read; it was not repeated after the later denied-SQL loop.

Before the candidate, attempted base-table negatives inside the reader transaction fail at SET ROLE itself. They are not evidence of the reader's table-level restrictions. The after-candidate negatives reach the actual table checks and name those tables in their refusals. Neither role reduction nor the mutable tenant GUC is a security sandbox against a hostile process already holding the app credential; the independent review explains that boundary.

## Evidence and limits

Run command:

```sh
SPINE_TEST_WORKER=24141 SPINE_ROLE_PROBE_RUN=run-02 python3 exchange/runtime-role-parity-2026-09-14/runtime_probe.py
python3 exchange/runtime-role-parity-2026-09-14/check_capture.py
```

The script refuses an existing container identity and an existing output directory. A deliberate rerun must select a new output name, after verifying the fixture container remains unused. Run 02 completed with exit 0. `check_capture.py` independently derives 52 Boolean predicates from that captured result; all are true. These are **offline capture assertions**, not 52 independent runtime tests or acceptance cases. Runtime output and migration/Python source digests are in `run-02/`; the report and capture audit are in `independent-role-design-review.md`.

Run 01 is preserved with its failure: fixture setup used host time and the database rejected an as-of value slightly ahead of its own clock. The instrument was corrected to derive fixture time from `clock_timestamp()` with a two-minute past margin. No freshness invariant was relaxed. Run 01 did not reach the restricted comparison and is not counted as a completed qualification. Its source manifest hashes product/migration files, not the earlier version of the probe itself; the two statement changes and their explanatory comments are recorded in this session's tool transcript.

Not established here: populated evidence, all console/member/callback routes, consent handling, alternate tenant/unset-tenant connection restoration, busy-connection refusal, actual supervisor restart/reconnect, intake worker, model/graph pipeline, calendar/page organs, real vendor credentials or behavior, timestamp anchoring, full export coverage, load/latency, privacy of every HTTP projection, or deployment identity enforcement. The worker explicitly reports understanding/calendar/TSA as unconfigured. Empty organ errors alone would not prove functionality; the notice, delivery and folded-event effects support only the paths exercised above. The existing process-death recovery defects remain independently open in the adjacent dispatch-recovery report.

## Recommended next implementation and acceptance

Once the decision session and required reserved acts permit the build lane, implement the narrow role relationship in a new migration and qualify real application paths under genuine restricted sessions. Keep the reader's exact view/column boundary, empty owner membership, unrelated-login refusal and role attributes. Never repair a read by falling back to the app's wider direct table access. No new provider, campus policy or founder choice is needed to identify the already specified app role.

One current membership regression explicitly expects the migration applier to be the only member. Its replacement must assert the exact intended applier-plus-app relationship and all negative boundaries. Treat any required safeguard change under the founder's answered D2 reservation; this report does not reclassify such a change as an ordinary regression edit or authorize its merge. The implementation and test diff need their own tier declaration, applicable review, full oracle and landing authority. The independently reviewed design lists the remaining runtime acceptance cases.

This proposal improves the path to the full platform; it is not a replacement for the committed scope. The highest-priority foundation work also includes completing dispatch crash recovery, coherent authorization/privacy views and genuine end-to-end ownership/repair journeys. The source-role defect is bounded enough to repair without an architectural expansion.

## Continuity and explicit stop

Current main was measured during this turn at `eb18e296d91b619dfa7359eb26694c789e6d84c7`, branch `main`, zero porcelain entries. The isolated branch remains `codex/approval-review-regression`. All 21 reviewed files in the existing approval-cure submission manifest matched their reviewed hashes; that set includes source, tests and evidence. Earlier shorthand calling this entire set "product files" was imprecise. That cure remains unlanded and its full oracle remains RED on the pending wording/safeguard issue; this probe did not rerun or override that oracle. `boundary-check.json` records the separate main, submission-hash and parked-verdict measurements; these are not findings of the independent runtime reviewer.

The requested parked-package checks were also re-derived: P0 and item1 each have SAFE code and banner final verdicts after markdown stripping and explicit negation rejection. Restraint's code/banner/third doors are SAFE, and its off-tree `pkg/tools/door.py` hashes to `fb5cbc12d49b13e250105dc263e5c088dc1583578198f6d6e092a211c9eb2a0c`. Restraint also contains a separate `RECORDS-DOOR.md` ending REFUSED; naming the requested three does not erase that fourth report. Doctrine's code/banner doors end REFUSED; the banner explicitly invokes §4.8b's two-refusal HOLD, whose governing text remains at `exchange/THE_HANDOFF.md` §4.8b. This verification advances none of the packages and lifts no hold.

This bounded investigation is complete. The four pending asks remain hidden-test custody, people/resources/windows, exact keeper-seat trigger, and D10 wording authority. The 29 recorded choices are not reopened. No new appointment, access grant, sealed amendment, real send, implementation or landing is inferred from those unanswered questions. No fixture process is left running. The full platform goal remains incomplete; dependent implementation remains paused at the recorded decision boundary, with this evidence ready for the eventual build lane.
