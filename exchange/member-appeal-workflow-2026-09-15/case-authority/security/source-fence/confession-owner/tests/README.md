T0/off-cliff independent test preparation. Twelve methods are prepared and AST-parsed, not executed. No candidate/app imports, SQL, database, HTTP, services or provider calls ran during preparation. The test author reviewed the implementation independently before authoring these tests; this packet is not an independent approval of its own tests.

The intended suite uses the actual full app/endpoint, selected confession orchestrator, operator cookie verifier, owned transactions, source fence, criteria, draft, compose and approval functions. Every caller callback invokes the real `operator_for_action`; observing its transaction ID does not replace authentication. No router, auth, clock, SQL or renderer mock is supplied. Only fictional deployment variables and additive test faults are scoped locally.

The twelve methods cover:

1. Four distinct durable transactions with paired entry/final callbacks, independently observed commit boundaries and the correction author's preserved approval identity.
2. Actual SQL failures during sealing, composition and arming; only completed predecessor phases survive. A fresh retry after arm failure preserves the earlier approved, unarmed notice.
3. Canonical UUID spellings contend on one correction lease before source admission; that lease remains held across all four phases and is released afterward.
4. Source-fence waiting precedes actor locks; disablement committed during that wait produces current-identity refusal without writes.
5. Real lineage waiting holds source and actor fences; cookie expiry and notice expiry separately roll back C1a.
6. Real outbox insertion waiting after the expiry update; either expiry rolls back C1c while the committed snapshot/approval survive.
7. Freeze entering at C1b or C1c retains the two-person policy and reports the appropriate already-committed work.
8. Actual tenant-context/ownership guards propagate their typed failures rather than domain refusals.
9. A real card-query lock timeout retains its psycopg cause; an actually absent card remains a domain refusal with reauthentication.
10. Actual HTTP missing/wrong-card/wrong-literal correction responses are flat404, naive expiry is422, success distinguishes author/caller, and a repeat authorization is409.
11. Actual correction-lookup waiting followed by cookie expiry produces401 before a missing-record404.
12. At arm COMMIT, an additive deferred trigger revokes the ordinary role's approval-read privilege. The endpoint must return its captured result; a separate ordinary query must fail42501 afterward. The grant is restored in `finally`, including HTTP failure.

All fixtures are fictional. Initial notices use actual assessment, composition and approval. The administrator then inserts explicit structural `notice.approved` and `correction.issued` event markers, with a real event reference, same-card notice/approval references and enabled guards. NULL fold origin uses the selected0128 legacy shape. Their marker bytes/digests do not establish canonicalization, a chain head, staging-fold fidelity, proof, or correction-producer provenance. No fold Python or provider/send consumer is imported by the test itself. No recipient delivery is performed; armed observations require zero delivery rows.

The proposed SQL basis is the bound case SQL manifest's first132 ordered schema inputs, excluding its former fixture, followed by this `fixture.sql`:133 inputs. This retains the actual historical constraints and selected receipt, member, responsibility, grant, fence and case schemas. The fixture activates the existing broad0116 `spine_app` profile only in the isolated DB and adds the named fence grants and test triggers. It does not grant witness DML or case authority. This is not production least privilege. The commit probe's definer has a fixed search path, exact fictional tenant/correction marker and no ordinary direct EXECUTE privilege. **Run serially in an exclusively owned database; no concurrent suite may use this shared role.**

Real `pg_blocking_pids` observations establish each intended wait while the relevant deadline remains future. Privileged relation locks are read-only contention instruments, not alternative product writers. Application connections have finite SQL timeouts. Cleanup cancels only random-name owned backends and joins owned threads before restoring environment/closing observers. The parent must still supply an outer deadline and owned process/database disposal.

`configure` accepts only explicit same-port loopback URLs, databasepostgres, connect_timeout3, no fragments or extra query parameters, adminpostgres/test and ordinaryspine_app/fictional-confession. No worker/port, lifecycle, install, fallback or dependency skip is supplied. `PREPARATION.json` records selected modules and finite source evidence, **not a complete runtime import allowlist**. The full real app/router closure remains unqualified; the public template renderer's `understand/prompts.py` import and any sealed resources are unread/unbound, not replaced. The damaged cached Python dependencies remain unavailable. Intact authorized runtime dependencies, full closure, independent fixture review and a bounded parent instrument are prerequisites to execution.

Even later passing tests would not establish current case/shield permission, the unresolved approver-seat policy, protected-content acceptance, delivery, complete writer closure, fairness, commit-time credential validity, full original regression coverage, activation or landing acceptance. No runtime result or new acceptance claim is made here.
