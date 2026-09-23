# Own-record baseline harness — prepared, not executed

T0, off-cliff fictional exchange preparation. Root must read this exact harness and assign the worker before execution. No container, API, database, installation, provider access, or product edit occurred during preparation. The candidate remains unchanged, including the independently identified UTC cursor normalization defect; the two new root-owned regressions have not yet established its API outcome.

The proposed first command is:

```sh
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/member-own-record-foundation-2026-09-15/backend/runtime/run.py --worker 4324 --run baseline01 --suite all
```

`run.py` accepts only proposed worker **4324**, port **127.0.0.1:9825**, and a new alphanumeric output directory under this directory. The fixed Python must report 3.12.14 and its executable bytes must hash to `30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e`. The inherited cached PostgreSQL image is `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`; image pull is disabled. No mounts or public HTTP listener are used. Container limits remain 1 GiB, 2 CPUs, and 256 PIDs.

## Exact derivation and selection

`base-run.py` preserves the reviewed member-report-binding harness. `base-inputs.json` is byte-identical to its candidate01 `inputs.json` (SHA-256 `d6a300840f315f5c1dde514b84f94518c226f6f41738c633b0fac664b5dc5f44`). `harness.diff` contains the exact harness changes. Every one of the predecessor's **237 input bindings** is preserved unchanged in `runtime-sources.json`.

The eight additional bindings are the own-record module, primary tests, correction test, root-owned cursor-boundary test, explicit grants, audit fault fixture, source-checks-v2, and preserved base-inputs. Totals: **245 inputs, 102 named repository import bindings, 135 SQL inputs**. There is no discovery. The historical SQL order is unchanged, followed by the two new test-only SQL files. No product migration is proposed.

The `ordinary` suite selects exactly the **14** methods named in source-checks-v2: 13 primary methods plus one correction method. `cursor-boundaries` selects exactly the **2** root-owned underflow/overflow methods. `all` selects their **16** distinct methods. Subclass-inherited methods are not rediscovered. Predecessor tests remain source-bound dependencies but are not selected. A skipped test or a test-count mismatch fails the run.

The composed application remains the predecessor's actual `api.app`, member-session resolver, receipt producer, and bounded source dependencies. The own-record test setup mounts its router onto that application once. It uses real TestClient ASGI requests and the same application DSN for the application and member-record reader. The inherited report-path connection seam supplies that DSN; it does not supply a second privileged reader. The existing fictional false safety-posture fixture remains an explicit report-intake limitation.

## Privileges, environment, and ownership

The role remains **member_report_candidate**, created **NOSUPERUSER NOBYPASSRLS**, inheriting **spine_app**. Its predecessor grants include member/session reads, session insert and revocation update; all inherited application privileges remain. This harness does not demonstrate a read-only-role boundary. `read-grants.sql` enumerates the additional column reads used by the own-record projection plus event-staging insert and sequence use. Administrative setup, fixture mutations, and audit inspection retain the inherited separate fixture administrator. Request reads exercise the application role and tenant transaction.

The parent uses the existing local Docker CLI arrangement from the reviewed predecessor. It does not inspect provider credentials or environment values. The child receives only the fixed system PATH, LANG, three Python behavior flags, two fictional loopback fixture DSNs, SPINE_DATABASE_URL, and the fictional SPINE_SESSION_SECRET named in `run.py`. Tests select fictional tenant IDs. No inherited provider environment is passed to the child. Application statements have the inherited 8-second timeout, locks 7 seconds, and idle transactions 10 seconds.

The parent refuses an occupied named worker or port. Its new container has a unique label; removal requires that exact label. The parent launches the child into its own process group, records its PID, allows at most 90 seconds within the 180-second work deadline, and kills/reaps that owned live group before database cleanup on a timeout/interruption. Reaping has a 5-second bound. Readiness has a 30-second bound; each ordinary Docker operation is capped by the remaining work deadline and 30 seconds. Cleanup has a separate 30-second limit **per command**, not one combined 30-second deadline. An external forced kill of the parent is not evidence of cleanup; successful evidence requires the recorded owned-worker-absent check. There is no external retry or allocator.

## Evidence limits

This is the inherited **historical130** SQL fixture plus member SQL, predecessor role/insert-witness fixtures, and the two own-record fixtures. Its historical numbering and source selection do not establish current migration continuity or a landing on current main. Notice rows are direct canonical synthetic read fixtures, not evidence that `run_send`, campus identity ingestion, or a real recipient producer generated them. Retired receipt comparison excludes report ownership until a qualified retained mapping exists; this is not complete post-shred own-record access. No general redaction, full inbox, appeal, departed-member, live-use, or full-platform claim follows.

`preparation-checks.json` records only AST parsing, exact finite source checks, unchanged predecessor bindings, and suite counts. Current implementation SHA-256: `e928442a710225abe67b9c2d7b319c2cd3de2f3526874bf50cbfd723dcf31ba5`. Harness SHA-256: `1ab5d05904a75f17bd3f0260215bb209289fd569fbc58ab58bf67041039e2362`. Manifest SHA-256: `5d0e92872c739ffefed87882f7e1767a707d442be6625c6091f37c5ab6302e3e`.

Stop: prepared for root review and explicit worker assignment; **not executed**.
