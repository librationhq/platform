# Independent query review one — 2026-09-15

**Bounded technical verdict: APPROVE the frozen v3 query preparation.** I found no material defect in the reviewed query's matching, ambiguity handling, aggregation, or statement-level visibility. This is not approval of deployment, policy, copy, the complete seven-file consumer, or the platform. The earlier v1/v2 refusals remain intact.

I did not author this query. I read the frozen README, source manifest, both patches, reader, maintained semantic tests, and the named writer/fold/schema dependencies. I formed this judgment without reading or inheriting reviewer two's report or plan conclusions. I previously authored changes in the unchanged Holds lifecycle dependency; the cancellation observations below test this query against that dependency and do not independently approve my earlier writer changes. No served model/effort or door identity is asserted.

## Exact subject and reconstruction

| Item | SHA-256 |
| --- | --- |
| Final source manifest | `0e7fa4a81814030506a22e9bea6d878ae505a24c7336d006f024abf94c8e03f0` |
| Final reader | `df59639329b581c9cb673b53cbe444846b7154115d88602cdcacdff684a7666a` |
| Cumulative seven-target patch | `02f550516a46e9d01b9ce463e3985854c57d9a7d4c841d23b2c1c3b169155682` |
| Needed-grains-only patch | `b6728ca00053bdfb9ede7b0149935854689dadfa6e2a5736d5466a3f5be2a734` |
| Frozen README | `5e1413273642d911b98b8a82d6f5cbcbfe3c6407187f29429c8ab96ddd0bf183` |

`verify_subject.py` independently reconstructed all seven final sources from the five existing originals plus two additions, and from the seven v2 sources plus the narrow patch. Both reconstructions were byte-exact with zero offset/fuzz. The six nonreader targets are byte-identical to v2; the reader AST outside `_DELIVERIES` is identical. These checks establish composition, not a transferred UI/copy verdict. `verification.json` records every original/v2/final target hash.

## Source conclusions

- The initial delivery relation is tenant/card scoped. The needed set includes only actual `endpoint_suppressed` grains and is distinct before either history join. Each history branch independently constrains tenant, card, literal, and all three JSON identity fields. The final join therefore cannot multiply a delivery by the number of its records.
- Each identity field must actually be a JSON string. Notice matching lowers the string against the database UUID's canonical text; it never casts untrusted malformed text to UUID. Uppercase canonical UUIDs match. Braces, missing hyphens, whitespace, member case, Unicode normalization changes, and channel case do not acquire equality in the exercised database.
- Counting precedes cause recognition. `count(*)` includes a matching malformed/null cause. The `n IS DISTINCT FROM 1` branch makes absent or duplicate evidence unavailable before `min(why)` can select any recognized value. Equal repeated causes are still ambiguous. One unknown or malformed cause is unavailable; it is not silently dropped from the suppressed total.
- Suppressed rows retain a complete bounded cause count; other states receive an empty list. Internal recipient keys, endpoint/detail, actor payloads, and unrecognized raw cause strings do not leave the aggregate result. No current endpoint preference, record timestamp ranking, or unrelated notice supplies an inferred cause.
- The exact SQL reads delivery rows, sealed events, and unfolded staging in one statement. The inspected fold inserts the event and marks that staging row folded within its transaction. A quarantined/folded stage without an event is excluded. This statement does not verify the seal, and its snapshot does not extend over the other statements in `read_notices`.
- The no-retry interpretation is grounded in the existing unique delivery grain (`0070`) and immutable identity/transition guard (`0089`), rather than assumed from matching counts. I introduced no schema or writer change.

## Executed evidence

Existing Python **3.12.14**, local PostgreSQL **18** image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, owned worker **4304**, loopback port **9805**, 1 GiB/2 CPU/256 PID caps, and `--pull=never`. The maintained helper applied the exact 124 public migrations; their hashes were checked against the frozen subject's input bindings before execution. Fictional fixtures and existing in-process provider fakes only. Every fixture cleanup checked the owner label; worker4304 was absent afterward.

**Twenty distinct test methods have passing executions: eight independently authored probes plus twelve exact maintained methods. This was not one clean twenty-method run.**

`independent-02.txt` ran twenty methods in **66.538 s**: eighteen passed; my two cancellation probes failed during fixture activation because I omitted the required expiry. Neither reached the query/interleaving under test. That exact probe and runner source is preserved under `history/independent-02/`, with their executed hashes in `independent-02-bindings.json`. The only probe correction supplied `expiry=now()+interval '1 day'` when activating the fictional notice. `independent-03.txt` reran only those two methods: **2/2 passed in 16.195 s**. The frozen reader never changed. The earlier sandbox Docker access denial is retained in `independent-01.txt`; the authorized owned-worker reruns then succeeded.

The eight independent methods establish:

1. A separate row-oriented Python classifier agrees with the actual query for 240 deliveries, five channels, suppressed and four nonsuppressed states, and thirteen record patterns, both before and after actual folding. These include duplicates, malformed causes/identity fields, wrong tenant/card/notice/literal, and folded-only records. Public output omits the fictional private member marker.
2. Boolean, numeric, null, array and object member values do not match strings that resemble their JSON serialization. Adding the actual string record yields one recognized cause; the nonstring impostor does not create false ambiguity.
3. Canonical uppercase UUIDs match while the explicit UUID, member, Unicode and channel near misses above remain distinct.
4. One sealed recognized record plus one unfolded malformed-cause record is unavailable, both before and after folding the latter. The recognized minimum cannot override the duplicate count.
5. JSONB duplicate keys have PostgreSQL's stored-value semantics: earlier duplicate keys are already lost before this reader runs. The probe verifies that boundary; it does not claim detection of original serialized duplicate keys.
6. An actual notice cancellation pauses after both its delivery update and matching cause insertion, inside the uncommitted writer transaction. Three exact-query reads still see the queued row with no cause. After commit, the exact-query read sees its suppressed row with `notice_resolved`.
7. The same boundary followed by a forced transaction rollback leaves the queued row and no persisted suppression cause. No query was replaced or amended to obtain either cancellation observation.
8. With `work_mem=64kB`, 256 queued rows and 8192 history records execute neither history relation when the needed set is empty. After those rows become suppressed, the exact query still returns 256 `opted_out` causes and only 256 evidence groups.

The two independent actual plans are retained. Empty-needed execution was **0.331 ms**, history loops **0/0**; nonempty execution was **8.904 ms**, history loops **1/1**, evidence groups **256**. Both recorded zero temporary I/O. These are individual local observations, not latency guarantees or a universal plan-shape claim.

The twelve unchanged maintained cases also passed, including the actual fold paused between sealed insertion and folded-flag update, quarantine exclusion, total/privacy checks, real mint/held-drive suppression, notice resolution/expiry, sibling cancellation, and the known complaint/failed-state control. The latter confirms the preserved `failed → did_not_go` semantic debt; this approval does not settle it.

## Limits and disposition

No material query refusal remains from this review. The frozen source is untouched. This review did not rerun the maker's 128-plan matrix or inherit the other reviewer's 96 plans. Finite plans cannot guarantee behavior at arbitrary production scale, statistics, collation, or planner settings. The query still scans relevant history branches for nonempty needs; the documented sparse-history tradeoff remains.

Matching existing records is not a cryptographic seal check, verified consent, delivery proof, or a durable causal receipt. Unfolded staging is intentionally included and may later be quarantined. Original serialized JSON history cannot be recovered from JSONB. The separate notice/words/assessment statements can observe different committed moments from the delivery statement. The application's connected-role/explicit-tenant boundary remains; I did not qualify reduced-role grants or new access policy.

No browser, TypeScript, complete consumer, copy classification, production, provider, full oracle, or complete platform qualification is claimed. No authority or enactment follows from this report. Work stops with this bounded frozen report for root adjudication and subsequent integration.
