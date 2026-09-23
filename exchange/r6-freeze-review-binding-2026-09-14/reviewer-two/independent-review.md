# Independent freeze/lift server core review — frozen first candidate

2026-09-14. Reviewer two; delegated, report-only, T0/off-cliff. I authored none of the candidate. This review concerns the exact campus freeze/lift server core and its named preceding server dependencies. It does not review the moving, separately authored posture cure, a client, or a composed release. Verdict: **NOT SAFE TO LAND** because of F1 below.

## Exact subject and independent composition verification

| Artifact | SHA-256 |
|---|---|
| Cumulative 21-target candidate.patch | `0752a314671243cf0aa620ca05d2398266efa79a24340a527b2dc97333e93ed1` |
| Five-target freeze-only.patch | `d57cd92d3b1aa60ba715f3f50b3c7eb2184f309afdce51dc4b3b99e0790602f5` |
| source-manifest.json | `44db8c73aba9b10ec071d116ce11479cbf16be0b3d4c9a3438be791a9d392649` |
| README.md | `74ddc97e8ab9ea9d74d1a34bce2de986ae86def2c72bc8b7545824da8cd7acae` |
| console_api.py | `6b963dfd1e44e6c4a4c00b7d6d9e4d8156802d72184964c86bfbb4ab46a86ddc` |
| console/freeze_review.py | `3e7cf4b1cd6f948c25854da5e7d5b0695e7ed1a50740b340c3235daf17f9811a` |
| Exact notice server base patch | `5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827` |
| Unchanged notice base manifest | `465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350` |
| Unchanged freeze scope/store source | `c44ec2e35a16171423d8b9d8ada3ba8a49885027742b4e489663e6e53c987fea` |
| Unchanged actor-lock/notice review source | `67df7a41454ce8abcf6c899bace05361ad8e2fb2640f3540d180b18589238563` |
| CONTRACT.md | `b374c5f3ea885c7560a680b9866651ecfb27e644e079f6dd567a6746f1165aab` |

I read the actual delta and helper/route sources, inspected the existing scope writer, directory/session helper, episode/version schema, and relevant finite tests. `prepare-review.py` independently checked all 21 original/candidate bindings, finite declared dependency files, and reconstructed both original+cumulative patch and notice-base+delta using `/usr/bin/patch` solely in this reviewer directory. Every final source matched. The runner repeats the candidate/dependency checks before each test process. No maker result or another review verdict substitutes for these checks.

## F1 — P1: a valid uppercase campus UUID prepares successfully but its final fails

After my initial four independently conceived probes passed, root disclosed another independently found uppercase-configuration defect. I then wrote and executed a separate reproduction against the unchanged frozen candidate; this finding's discovery is root's, and the reproduction below is my own.

Configure the disposable fictional campus with its valid uppercase UUID. Sign-in succeeds. POST `/send-posture/freeze-review` returns 200 and places that uppercase spelling in `target.tenant_id`. Submit its unchanged reason and commitment to POST `/send-posture/freeze`: the result is **500 Internal Server Error**, not a completed freeze. PostgreSQL afterward contains **no first campus switch row and zero campus episodes**, demonstrating the act rolled back.

The source cause is `files/packages/spine/console/freeze_review.py:110`: `str(episode[2]) != tenant_id` compares PostgreSQL's canonical UUID string against the raw review target. The target is copied from the configured value at lines 62–63; scope locking and SQL UUID lookup already accept equivalent spelling. The receipt checker therefore rejects the same UUID as though it were a different target. The new exact-receipt condition breaks a valid configuration after allowing review, making the gravest control unusable in that configuration. It does not fabricate success or leave an unrecorded freeze; rollback is a passing containment property, not a cure.

`uppercase-results.txt` preserves an expectation test that fails on the required final 200, and `uppercase-observation.json` records the actual 200 → 500 / absent row / zero episodes. Recommended cure: establish a consistent canonical UUID identity at the review boundary and carry it consistently through actor, target, commitment, and receipt comparisons; preserve full identity and target validation. Do not turn off the receipt comparison or accept a claimed completed result. Root is preparing a separate version; none of its bytes or evidence is included in this verdict.

## Independent finite verification

Python **3.12.14**, existing dependency environment, local real PostgreSQL `pgvector/pgvector:pg18`. Only assigned worker **4287**, loopback port **9788**, ownership label `r6-freeze-review-two`, `--pull=never`, 1 GB / 2 CPU / 256 PID limits. Both runs performed label-checked container-and-owned-volume removal and explicitly verified container absence. The original four-probe capture remains untouched after the later failing reproduction.

Command prefix: `/private/tmp/libration-r6-py312-olh27u7l/bin/python`.

1. `reviewer-two/run.py --worker 4287`: **4 tests passed in 16.171 seconds**. These are independently conceived assertions, with existing fixture/loading plumbing reused, not the maker's 78 cases replayed.
   - **First insertion with multiple real episodes:** inject three actual supported store calls inside the one final transaction (freeze/lift/freeze). The final state matches the desired boolean but the row version and episode cardinality do not. Actual receipt verification refuses and removes the new row plus all three episodes on rollback. The same unchanged review remains current; retry succeeds with one exact receipt and version 1 despite the consumed sequence gaps. The NBSP-edge reason remains byte-for-byte unchanged in the actual episode.
   - **Expiry takes precedence over private already-there detail:** for preparation and finalization separately, another transaction holds a real campus freeze uncommitted. The request is measured waiting through `pg_blocking_pids`; expire its token, then commit that other freeze. Both requests return 401, disclose neither the standing actor nor its reason, and leave the other writer's real episode intact. The already-there branch does not bypass post-wait authentication.
   - **First insertion after campus rename:** hold a real tenant-name update uncommitted while the final waits; commit the changed name. The stale final returns 409 and creates neither row nor episode. A new review has the new target name and matching actor seat, a different commitment, and finalizes successfully.
   - **Actual final keeps both scopes through receipt/posture construction:** pause the HTTP final after actual episode verification, start a same-campus lift and global freeze, and measure both blocked behind its database transaction. Its final 200 contains its exact actor/reason/episode and the campus/global state protected during that result. Only afterward do the other writers establish the newer campus/global values. This checks the outer HTTP transaction lifetime rather than just a helper lock.
2. `reviewer-two/run-uppercase.py --worker 4287`: **1 test failed in 15.350 seconds**, the deliberate valid-configuration acceptance test described in F1. No success claim is transferred from the previous four tests.

Both captures include an existing Starlette/httpx deprecation warning. No dependencies were installed or changed. These finite methods establish their stated properties; they do not rerun the complete maker suite, full oracle, or a browser.

## Source assessment beyond the defect

The proposed preparation/final design is materially stronger than the reason-only route. The HMAC includes the act, target name/identifier, raw reason/proposal, exact five-field current actor, visible current state, and raw global/campus rows including version, timestamps and absence. A boolean freeze/lift cycle cannot restore the old commitment merely because public state looks equal. Missing global state remains fail-closed; missing campus state remains open; trying to lift the latter remains a refusal. Campus lift under global freeze remains eligible and does not imply global reopening.

The lock order is shared global scope → exclusive campus scope → existing global row SHARE → campus row UPDATE → operator SHARE → tenant SHARE → original-cookie reauthentication. It matches the existing correction-reader scope order; the one-scope supported writer does not acquire a notice/directory lock afterward. No new ordinary path back from those directory locks into another scope is introduced. Tenant protection precedes a first insertion's FK check. Ordinary DML relation locks are compatible; random episode primary keys and monotonic sequence allocation do not present another supported same-record lock wait. This is a bounded lock argument for the actual routes and supported writer protocol, not a guarantee for arbitrary caller-composed multi-scope transactions, DDL, or privileged SQL bypass.

An already-there response is calculated only after directory locks and session reauthentication. A valid identity mismatch refuses rather than silently replacing the reviewer. Current inactivity/expiry is handled by the existing session guard. The raw 1..512-character visible plain-line reason requirement and storage representation remain; the new preparation does not trim or invent a reason. The final schema forbids extra actor/scope keys and requires the opaque commitment.

The receipt uses a target episode sequence high-water boundary, not a count, timestamp ranking, or transaction-xmin guess. It checks exactly one subsequent target episode, one version advance (version 1 for first arrival), current state/actor/reason, episode scope/action/actor/reason/time, and then protected fence booleans. `set_freeze` and the existing schema alone create the actual transition and immutable episode. The outer transaction makes verification/schema errors roll back the entire attempted act. Return from inside the context commits before successful route completion. This does not create a durable request identifier or universal historical causality proof.

## Exact D10 wording classification

Basis: selected D10 wording boundary at `/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md:38–48`, plus the approved Q6 exact design and control-copy candidates. Selection does not establish enacted authority. The design requires current target/actor/state binding, unchanged underlying reasons/scope, and truthful known-versus-uncertain outcomes.

New application refusal: **“This review cannot be used for this campus send change. This attempt did not record a campus send change. Review it again before confirming.”** I classify this as **delegated routine**, maker-authored and independently assessed, not founder-authored. It explains this interface's unusable/stale review and recovery. The attempt-local no-record claim is supported by mismatch detection before the store and rollback if the guarded transaction fails. It grants no general freeze/lift permission, safety assertion, global scope, delivery claim, or relaxation of uncertain transport handling. A lost/malformed response must not be rewritten into this definite refusal by the consumer.

The repeated **“The campus send result could not be verified.”** is a new internal exception diagnostic, not a success or an HTTP application refusal. Its current unhandled RuntimeError produces a generic 500 and rolls back. It is routine implementation-limit wording, with no evidence that a public user currently receives that exact string. Existing already-there and plain-line/visible-reason refusal meaning remains inherited; the helper reuse of the existing missing-key diagnostic does not make it a founder-ratified new sentence. Actual freeze consequences, authority, audience scope, emergency behavior and retention claims remain reserved; this candidate introduces no alternative policy for them.

## Release dependencies and limits — not waived

The exact nested `posture` still uses the **known preexisting wrong-current-actor ranking and separate-statement snapshot reader**. `POSTURE_FINDING.md` (digest in the evidence manifest) preserves both defects and the correction of its initial insufficient recommendation. I inspected the governing source and limitation; I did not repeat or independently certify its diagnostic captures. The core's scoped action transaction protects supported-writer fence values in its own result, but it does not repair the reader's standing episode attribution or its standalone mixed snapshots. This is a **composed-release dependency**, not an acceptable silent omission. The separate posture-cure implementation was excluded from this review.

No browser, native/assistive-technology behavior, complete ConsoleShell, navigation-surviving intent reconciliation, exact historical full-actor/proposal snapshot, global control, two-human correction path, deployment, real-data operation, full oracle, door identity, or enactment was qualified. A present state or episode somewhere in history is not proof of an uncertain browser request's outcome. Approval of this isolated core would still not establish a release; F1 currently prevents even that bounded approval.

Only reviewer-two files and owned disposable test resources were written. Actual product/canon, Git/index/refs/remotes, protected scanner/hold-close/vault, parked campaign packages, providers/accounts and real data were not changed or advanced. The named finite source/dependency reads and disposable schema setup are not a full-repository scan or a gate run.

## Evidence digests and stopping state

`evidence-manifest.json` binds the individual probe scripts, two runners, captures and observations. Key checks:

- Source/reconstruction verification: `345a73d2730a133665bb3e271bd20fff46f8e32fa2586e3ce153fe8285f9d309`.
- Four-probe source: `b014a44706c574f25d272f5dd2260807fa728281075d2bf8f67655ea0a8f17e6`.
- Four-probe capture: `6eebaab164d41d4dd89dae38a5af4bbdfd180fcb85f0a408edc0f2d3fb626cac`.
- Uppercase reproduction source: `87cf1fc134fad9337b0865709b78d1d8147adbb3790445f7d102286c61f5565b`.
- Uppercase failing capture: `e1d28cb33f8e99ce0d77bcb91056d85215bd8df25c571f01736584339809c391`.
- Uppercase measured result: `1dde46cef930f270e1b480d4af4a10a2f875f423df99464781fa4329ca029ad7`.

Explicit stop: review and owned resource cleanup complete; frozen first candidate refused, no edits proposed as already implemented. Root coordinates a separately versioned cure and subsequent exact recheck. Preserve this report as predecessor evidence.

**NOT SAFE TO LAND**
