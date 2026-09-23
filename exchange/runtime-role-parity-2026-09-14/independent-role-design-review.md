# Independent runtime-role design review — 2026-09-14

**Verdict: a narrowly directed app-to-reader membership is the appropriate proposed repair. The current migration set does not establish that membership, and queue success under a superuser does not establish runtime parity.** This review approves a design direction, not an implementation, deployment or completed runtime qualification.

Report-only, T0/off-cliff; the proposed authorization-boundary implementation is at least T2. Read against HEAD `8cdf05de0c1f59aa5f3cbb9bbba02f378873e233` and the current working tree. I ran no Docker process, test suite or database probe and changed no product, canon, safeguard or parked package. This report does not reopen a founder decision about repairing the already named runtime role. The parent owns the independent fictional runtime probe.

## Established source behavior

Migration 0015 creates `spine_console_reader` and grants it to `CURRENT_USER`, the migration applier (lines 78–86). Migration 0116 creates `spine_app` and separately grants that role to its applier (38–43). These are sibling memberships: having a common member does not make either role a member of the other. No subsequent migration grants the reader to `spine_app`.

0116 directly grants the app SELECT on console views, but object privileges do not authorize `SET ROLE`. Both `read_queue` and `read_evidence` explicitly execute `SET LOCAL ROLE spine_console_reader` through `_assume_reader` (queue.py:59–63, 353, 452). A genuinely authenticated app session without the missing membership therefore cannot run these paths. A session authenticated as `postgres` that first executes `SET ROLE spine_app` is an invalid witness of this refusal: permission to change roles still derives from the session user. PostgreSQL documents that exception explicitly. [PostgreSQL 18 SET ROLE](https://www.postgresql.org/docs/18/sql-set-role.html).

The final reader's relation surface is exactly **three views**: `console.queue`, `console.intake_backlog`, `console.card_evidence`. 0017 removes its base-table authority and makes the queue a definer view owned by the unprivileged, non-login `spine_console_owner`, with its own tenant predicate. Later migrations add the backlog and evidence views. 0048 briefly added `console.card_assignment`; **0049:78 drops it**. My interim message counted historical grants without applying that DROP and incorrectly said four; this paragraph explicitly corrects that mistake. The existing three-view comments are right on that count.

The owner has the restricted underlying column grants needed by its views; the reader must not gain them. The owner's membership is empty by the source/test contract. Neither role receives SUPERUSER, BYPASSRLS, LOGIN, CREATEROLE or database-creation powers. The runtime app's separate broad tenant-scoped capabilities are 0116's existing posture, not capabilities this repair should copy into the reader.

## Proposed membership cure — not present behavior

For the repository's PostgreSQL 18 fixture, the least additional capability is:

```sql
GRANT spine_console_reader TO spine_app
    WITH SET TRUE, INHERIT FALSE, ADMIN FALSE;
```

This lets the app explicitly assume the reader, does not delegate authority to grant that membership onward, and does not add automatic inheritance through this edge. PostgreSQL exposes these three options separately; omitted options on an existing membership retain their old values, so explicit desired values make the boundary reviewable. [PostgreSQL 18 GRANT](https://www.postgresql.org/docs/18/sql-grant.html).

A plain correctly directed GRANT would also normally allow the switch, and `spine_app` already directly reads the three views. The explicit options describe the smaller intended relationship. **Do not reverse the grant**, make the reader a member of the app, give either runtime role the console-owner membership, expand reader table/column/function privileges, change view ownership or definitions, or catch the role-switch error and fall back to the app's broader reads. No second login or credential is needed for the reader. Preserve the existing migration-applier relationship; replacing migration history is unnecessary. A later ordinary migration can record the additive relationship and its migration-ledger entry.

`SET LOCAL ROLE` is a scoped privilege reduction for these trusted read statements. It is not a sandbox against a hostile app process that already holds the app credential: the authenticated session can reset its role. Likewise, neither membership nor RLS binds a login permanently to a campus; `spine.current_tenant()` reads the mutable session GUC. The server must keep deriving the tenant from its trusted tenant/session binding, as current routes do, rather than treating a client-supplied tenant as authorization.

## Tenant and role lifetime

Both readers require an IDLE connection, start their own transaction, use REPEATABLE READ, set the role and tenant locally, and let transaction exit restore the caller's state (queue.py:325–376, 444–465). Keep that precondition. A nested transaction is a savepoint; releasing it would leave the local role and tenant active in the outer transaction. A manual `RESET ROLE` is not a substitute for preserving the owned-transaction contract and its rollback behavior.

Verify successful reads and a genuine SQL error after the role switch. Afterwards the connection must be IDLE, back at its original current role, with its original effective tenant, and capable of its next lawful app operation. Check both an initially unset tenant and an existing different tenant; `current_tenant()` deliberately normalizes an empty GUC to NULL, so compare effective tenant identity rather than insisting an originally absent raw custom setting remains byte-for-byte absent. A busy caller should be refused before its role/context or pending work changes.

For isolation, seed both campuses and query the same known identifiers under own, foreign and unset contexts. Demand positive own-campus results as well as foreign/unset absence or the documented loud refusal. An all-empty result is not isolation success. The readers intentionally set their supplied tenant locally; calling a helper with another tenant is not itself an authorization test, because the helper's tenant argument is trusted server input. Test the HTTP boundary's fixed/session-derived tenant separately. Retain malformed-tenant refusal and elevated, implicated-chain, shredded-content and evidence-withholding cases.

## Runtime parity acceptance beyond the queue

| Boundary | Meaningful acceptance |
|---|---|
| Database identity | Connect through a genuine non-superuser session with the production-equivalent role relationship. Record session/current role, NOSUPERUSER/NOBYPASSRLS and ownership facts, without credentials. No test-side blanket GRANT should silently repair missing product privileges before the baseline measurement. |
| Reader capability | Both production queue and evidence helpers succeed on populated fictional fixtures. Catalog/table/column probes and actual denied queries show the reader still reaches only the three views, cannot read reporter identity or elevated raw content from base tables, cannot write records and cannot become the console owner. An unrelated login remains unable to assume the reader. |
| HTTP connection families | Exercise app.py `_conn` (tenant-neutral until route/helper initialization), console_api.py `_conn` and session.py `_conn` (session tenant set), including operator lookup, notice/approval review, posture, holds, quarantine and ledger/export. These later reads run as the connected app role with explicit predicates; the membership repair neither moves them to the reader nor proves their separate projection/privacy policies. |
| Member and callback paths | Intake submission, consent/STOP, delivery callbacks and notice-page fetch recording must produce their expected domain/event effects as the app role. Seed work so RLS-induced empty sets or swallowed permission failures cannot pass as a quiet campus. |
| Worker connections | Both worker `_connect` paths and reconnection must restore tenant context. Exercise a real beat/entrypoint with bounded fictional seams, including intake/cache cleanup, understanding/routing, lifecycle/send work and proof folding as applicable. Check expected effects and every organ's `errors`; beat completion or a fresh `last_beat_at` is not proof of success because `beat` catches organ exceptions. |
| Auxiliary connections | Fresh model-health/global-registry connections use the same configured DSN but may intentionally have no tenant context. Verify their actual global-only accesses and any tenant-requiring assembly paths individually; a preconfigured main connection cannot qualify those factories. |
| Schema succession | Apply the new membership on the current migration chain, verify the exact membership graph/options and retain owner/reader privilege witnesses. Later-object default privileges depend on the migration creator; qualify the actual apply/runtime combination rather than assuming one grant covers every creator. |

Current constructors in app.py, console_api.py, session.py, worker.py and intake/worker.py all accept the configured DSN; they do not themselves enforce NOSUPERUSER/NOBYPASSRLS. Therefore source review cannot establish the deployed identity. The current `db_util` fixture authenticates as `postgres`; its success is useful functional evidence, but not an app-role qualification. The apply harness's app-role RLS probes and separately superuser-driven reader probes do not by themselves compose into a working app-to-reader transition.

One existing regression records the old defect as its expected shape: `test_console.py::test_the_readers_membership_is_COUPLED_to_whoever_applied_0015` expects only the applier as reader member. A repair must replace that expectation with the precise intended applier-plus-app relationship while preserving the owner's empty membership, unrelated-login refusal, role-attribute and reader-reach assertions. Removing the test or widening its acceptance to arbitrary members would weaken the boundary. The old Q-12 error language also needs truthful repair once the named app role's membership exists; no new founder question is necessary to rediscover a role already present in 0116.

Recorded stop: independent source/design review complete. Present defect and proposed repair are distinguished above. No runtime result, cure implementation or deployment parity is claimed by this reviewer.

## Reviewed source binding

- `db/migrations/0015_console_read_path.sql`: `2d0afb6fd61bdce25c5142b5c21bb5bd0392995aba988370fa0c3b8567a61bd2`
- `db/migrations/0017_console_definer_view.sql`: `39b04ef9534e6867657995df292c85710b768bd107607260801c56349ba94072`
- `db/migrations/0049_the_incumbent_and_the_person_i_left_out.sql`: `d66a808e3a521c49784439143a29cfaf6cfa4e4fa3bb293179a667bdff2dd09c`
- `db/migrations/0116_the_role_that_rls_binds.sql`: `fb19c3d250818312d4330a78f65c504916b5513a204bd88b5cf92d701e9aebf4`
- `packages/spine/console/queue.py`: `47af37566cc272cb8ad73c548b16827a121008d9fe134fb4e218837f4a3a95b4`
- `packages/spine/api/app.py`: `4a2b33e6776983313b2d40f22249a434fd1833192ede4e3ff99fb6f1023c4e5e`
- `packages/spine/api/console_api.py`: `bf25e61fff33a614443d194f0e06a13506a3f69133b2df0de255e21e0b2183fe`
- `packages/spine/api/session.py`: `508d9ccc95b080b8a7e6b2f594392d853258e20afad7d0173ded9b05c706dd1a`
- `packages/spine/worker.py`: `77f2e680c44b70d0f89690954b5a7640f301292770f84a9d824a1f6518880aef`
- `packages/spine/intake/worker.py`: `d9e504c85decadd2af58825673c0deea66c1a9a0bb5f03bd3fda9571cab9be4c`

## Evidence audit — completed run-02 capture, 2026-09-14

**The saved runtime capture supports the missing-membership defect and the proposed repair on the exercised paths. It does not establish full runtime parity or a shipped cure.** I inspected the complete current `runtime_probe.py`, both retained result files, both driver logs, source manifests and the called fixture setup. I performed read-only cross-checks of saved JSON and hashes; I did not rerun the instrument or connect to a database.

The restricted legs use a newly opened connection whose captured `session_user` AND `current_user` are `spine_app`, with `rolsuper=false` and `rolbypassrls=false`. This is the correct direct-login witness, not a reduced `postgres` session. The probe enables LOGIN with a fictional credential only inside its disposable database. `SendWorker.setUpClass` applies the migrations and seeds fictional data; it does not add object grants or role memberships. Before the candidate leg, the only explicit role mutation is that local LOGIN/password change. The baseline thus retains the source role/object grant posture while making the app role connectable for the experiment.

The candidate SQL grants only `spine_console_reader TO spine_app WITH INHERIT FALSE, SET TRUE`. Its recorded catalog tuple is `inherit_option=false`, `set_option=true`, `admin_option=false`; the omission of ADMIN in this fresh membership did not confer it. Both source manifests contain the same 336 Python/migration files, and every digest matches the current file. No product migration implementing this candidate is present in the reviewed change.

| Observation | Current-grant app session | Candidate-member app session |
|---|---|---|
| Can SET the reader role | false | true |
| Queue HTTP helper | RuntimeError naming inability to assume reader | HTTP 200, 5 own-campus rows |
| Own/foreign evidence HTTP helper | Same role-switch exception | HTTP 200 with empty arrays |
| Intake, local sign-in, whoami, notice/review reads, approval | HTTP 200; intake admitted and approval approved | Same successful outcomes |
| No-session ledger request | HTTP 401 | HTTP 401 |
| Worker dispatch and durable rows | 3 fake accepts; 3 gateway_accepted; notice_active | Same successful outcomes |
| Worker fold and ledger read | 11 newly sealed, no quarantines; tenant chain 22 entries, 0 breaks | 11 newly sealed, no quarantines; tenant chain 33 entries, 0 breaks |
| Reader's SELECT-readable user relations | queue, intake_backlog, card_evidence | Same three views |

The initial postgres control also completes with three accepted deliveries and eleven folded events. The three legs use separate notices but share one cumulative tenant fixture. The worker's returned notice ID matches the leg's fixture notice; fake acceptance count, durable outcome count and notice state agree in all three legs. Every captured worker `errors` map is empty. The chain counts are tenant-wide cumulative totals, while each queried card lists ten relevant events; they are not inconsistent counts of the same set. Ledger verification explicitly covers canonical and chain checks and leaves merkle, timestamp and coverage unchecked.

The RLS checks have a real positive control: the app reads its own known card, cannot read the known foreign card, and the privileged control proves that foreign card exists. A foreign-tenant INSERT fails with SQLSTATE 42501 naming the row-level security policy. These observations hold before and after the candidate. After the candidate, the queue contains the protected own-campus row with `content_withheld=true` and NULL text, and excludes the seeded foreign card. These are useful boundary witnesses, not merely empty result sets.

Distinguish the two kinds of negative read. **Before the candidate**, the reporter-reference, raw-content and base-card attempts fail at `SET LOCAL ROLE`; they do not reach their target queries and cannot independently prove base-table denial. **After the candidate**, the switch succeeds and the queries fail with table-specific permission-denied messages for `reports` and `cards`. Those are the actual runtime shield witnesses. The column-privilege enumeration independently shows exactly three SELECT-readable user relations on both sides, avoiding the known weakness of asking only `has_table_privilege`.

Current role returns to `spine_app` after the queue call and after the explicit failing reduced-role transactions. A lawful own-campus INSERT after the queue call succeeds. This establishes the observed role restoration and next-write capability. It does not measure every role/context lifetime obligation in the design review above: the probe does not capture transaction status or effective tenant before/after, vary the original tenant, start with an unset/malformed tenant, or exercise a busy caller. No tenant-GUC reset or unset-tenant runtime claim should be inferred from this run.

### Limits and claims that would overreach

- The own and foreign evidence arrays are both empty, and the instrument seeds reports but no populated evidence witness for those cards. The candidate proves the evidence route gets through its role switch/query/empty-response path. It does not qualify populated evidence serialization, its withholding variants, or foreign evidence isolation against a known existing evidence row.
- The POSTed intake report is a separate card from the notice that is approved and sent. The latter's graph/person fixture and `assess_and_draft` run as the privileged fixture administrator. This is useful app-role intake and approval/send/fold coverage; it is not a full report-to-understanding-to-route-to-draft integration under the app role.
- The production `beat` and `_connect` functions run with a fake SMS adapter in-process. No real provider, email path, callback qualification, restarted worker CLI/supervisor or deployed application identity is exercised. Model/understanding, calendar routing/pages and TSA anchoring explicitly remain unconfigured. Zero-work lifecycle/stale results do not qualify their positive work paths.
- The HTTP calls use FastAPI TestClient. With its default server-exception behavior, the baseline records a RuntimeError rather than an actual network HTTP 500 response. Calling it a route exception is accurate; assigning a captured HTTP status to it would not be.
- The three-view enumeration concerns column SELECT privileges on the included ordinary/view/materialized/partitioned relation kinds. It is not a complete audit of executable functions, all DML, sequences, arbitrary role succession or console-owner membership. The candidate's unchanged reader object grants and correct membership direction are independently supported by the inspected SQL, but do not manufacture unperformed runtime negatives.
- The source manifests bind product and fixture code, not the probe script itself or installed dependency/image versions. The digest below identifies the current audited probe. The saved failed run-01 trace remains valuable evidence of its fixture failure, but its previous probe-source version is not separately retained by those manifests. No historical exact-rerun guarantee is claimed.

Run-01 stops during privileged preparation for the restricted baseline, when a freshness trigger correctly rejects a future `as_of`. Its driver traceback and result error agree; it contains only the completed postgres control, no completed restricted/candidate comparison. The current script uses the database clock minus a two-minute margin for fixture timestamps; the product freshness trigger is unchanged. Preserve the failed run as history, not as a failing app-role verdict or an additional successful parity run.

Run-02 records `completed=true` with no instrument failure, and its driver log prints that completion. Both result files record the owned fixture container absent after cleanup. Because individual operations are deliberately captured rather than asserted as universally successful, instrument completion is a characterization result, not an acceptance-gate pass. The parent should retain the above limits alongside any claim of the candidate's success; no further runtime replay is needed to support the bounded findings already measured.

Evidence digests at audit:

- Current `runtime_probe.py`: `a311c745614b32659eb1e5578e671c4581bbd5b7ebc4bb2674127eaa5a6eacf2`
- `run-01/results.json`: `18e3892366f2b934cae30658da53098c1497645a36a5f33accda2595071d5e63`
- `run-01-driver.log`: `4d4abec9c03656f47d85d2f595d964b6e359fb8e1277d27aa15e0094c4e9a908`
- `run-02/results.json`: `3b63ec7557105c86bd59f0eec4e98e6e85a8b445ed9a9bd3a42a70fc316c4d9f`
- `run-02/source-manifest.json`: `792af97c3084f9e87b5d4088064f815bf2eec7d7300b3b8b79b3d18cc806ecb2`
- `run-02-driver.log`: `e5a8eba3b1d637f29ea9f24997d9d1c2d181919b3572390f0ff2ca3518e7b561`

Recorded stop: independent evidence audit complete. The earlier statement that this reviewer ran no runtime probe remains true. The candidate membership has now been characterized by the parent in the disposable fixture, but remains a proposed product repair; no deployment or complete-platform verdict follows.

### README and offline-check follow-up — same audit

I also reviewed the accompanying README's runtime claims, `check_capture.py`, and the saved `run-02/claim-check.json`. The saved check has 52 named predicates, all true; the script derives them from this one captured result and the README correctly labels them offline assertions, not 52 new runtime experiments. I did not execute the script, which would write a separate artifact. Its narrower role-reset/write predicate means restoration after both paths plus a successful write after the queue; it does not assert a write after the denial loop.

The README now makes that ordering explicit and bounds the evidence response, tenant restoration, relation SELECT reach, fake provider and privileged drafting correctly. **No further runtime overclaim was found in that bounded narrative.** One non-runtime label was flagged to the parent: the approval-cure manifest's 21 entries are reviewed files including tests/evidence, so “21 reviewed files” is more accurate than “21 product files.” README statements about current main, oracle history, founder decision records and parked-package verdicts are outside what this runtime capture proves; I did not inspect the forbidden package paths or independently qualify those statements in this audit.

After capture completion the parent retained an unchanged copy at `run-02/runtime_probe.py`. I compared its bytes with the audited current script: both hash to `a311c745614b32659eb1e5578e671c4581bbd5b7ebc4bb2674127eaa5a6eacf2`. This preserves the audited successful-run instrument without pretending it was included in the pre-run product manifest. The run-01 source-version and installed dependency/image limitations remain as stated above.

Additional artifact binding: `check_capture.py` SHA-256 `fc650a281205438a344aacf0da92a7b3499b988312e3fe0a2fffa3bfd07cf0ad`; saved `run-02/claim-check.json` SHA-256 `4fbd7e4f50b1fe2eca9069fc1f44515ffca7c3e963424aeadb9c70a377a72dc8`. Recorded stop: capture, README runtime narrative and offline-check audit complete; no runtime replay or product edit performed.

Closure of the minor README label: I reread its correction to “all 21 reviewed files,” including its explicit source/tests/evidence distinction. That labeling observation is closed; the separate continuity/parked-package measurements remain the parent's findings, not this audit's.
