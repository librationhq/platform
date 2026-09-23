# Independent read-only wait instrument review

**APPROVED as disabled preparation for a separately reviewed enabling successor and one finite fictional diagnostic run.** T0/off-cliff; static source/JSON/hash/AST inspection only. I made none of this sampler, launcher delta, selected test or source08 product. No target imports, adapter/sampler execution, SQL, Docker, Git or parked-package action occurred in this review.

## Exact reviewed bytes

| File | SHA-256 |
| --- | --- |
| `BINDINGS.json` | `6882c7ce7b1ee829cec9647a5e425019a0478812e5922c83f9a40d3a48503c93` |
| `PREPARATION.json` | `87ba99d94f566baefbd63d39f5ab5064f4a9765e69eb0eab5126912e3369a495` |
| `SELECTION.json` | `c8b4eb22ab0d60d7ef3c343cadca867d20746ecb630c0ec158aa9e429020a0be` |
| `run_db.py` | `fead23067a17b4f41f63dec8fdf067bbbfb66fa9fcb969ca70d5d3811fcdee2c` |
| `wait_sampler.py` | `348175972ead4f5bb43512c194849322a05fb6ad7b57d188c515d2848614d2ab` |

All 567 reference occurrences across bindings/preparation/selection match hashes and declared lengths, covering 301 unique paths. This count includes the binding file's references. Both patches reproduce exactly. `bindings` and `child` are the only changed operational launcher ASTs; the other four functions and owned parent are unchanged. The only added alias is `inference_pg_wait_sampler`: all original 81 aliases, selected test bytes, source08, ordered 160 SQL inputs, runtime and test identity remain exact. Total selection is 82 aliases/11 empty packages/160 SQL/one method. The original 6/30-second product clocks, 4.5-second landing target, 10-second test barrier and 480/600-second child/parent limits are preserved.

## Sampler and callback scope

I read the entire sampler, launcher patch, README and maker readiness. The sampler owns a separate non-daemon thread and physical connection with fixed numeric loopback host/hostaddr and port 9878, the disposable `postgres` database and existing fictional setup account. It shares no product connection, adds no role/grant and invokes no product helper. All actual database statements in its source are fixed SELECTs. Startup options enforce autocommit/read-only work, one-second statement and 500ms lock timeouts; the first query verifies actual read-only settings, READ COMMITTED, activity tracking, PID and connection scope. This is a privileged fictional diagnostic account restricted by the exact operations and read-only connection, not a least-privilege account claim.

The fixed activity query filters current-database client backends, excludes its own PID, orders by PID and fetches at most 65 rows to detect the 64-row cap. Recorded fields are the stated numeric identity/timestamp metadata and bounded state/wait names plus blocking PID arrays. SQL text, application names, usernames, prompts, parameters, DSNs and credentials are not selected or copied into results. Prepared-transaction blocker zero is retained. Errors retain only region, class and a five-character SQLSTATE. Actual per-query timestamps, wall time and sampler-thread CPU are recorded, with no inference that the target pause is a measured sampling frequency.

The sole changed monitoring callback reads `closed` and `info.backend_pid` after exact connection-type checks. I inspected the actual pinned psycopg implementations: `BaseConnection.closed` reads `pgconn.status`; `info` constructs `ConnectionInfo(pgconn)`; `ConnectionInfo.backend_pid` returns `pgconn.backend_pid`. Selected `_DeadlineConnection` inherits these properties without overriding them. These reads issue no SQL or product helper call in the monitoring-suppressed callback region. Unknown types, invalid PIDs and observer exceptions are sticky failures. The prior exact callback exclusion remains; no new nested-call guard claim is made. The sampler's actual work occurs on an ordinary thread while the existing selective monitor is installed.

## Bounds, ownership and final verdict

The source matches the bound contract: 50ms target pause after completed samples, 60-second sampling duration, 1,200 samples, 64 rows/sample, 32,768 total rows, 64 blockers/row and eight error records. Cap/duration exhaustion disqualifies. Startup waits four seconds; stop requests termination and joins for five seconds. The server timeout does not guarantee timely network acknowledgment; a stuck thread remains unclean and the existing finite parent remains the ultimate process owner. No new timing guarantee is inferred.

Sampling begins before unittest and ends on its return, including fixture cleanup; the subsequent existing product-thread cleanup is explicitly outside sampling coverage. `stop` runs in `finally`, including startup/test failure. Final success rechecks joined/closed/validated/sample/error/cap state after product-thread and monitor cleanup. A failed initial join remains false even if a later cleanup wait drains the thread. A still-live observer's mutable sample record is withheld. The launcher retains final import/origin/native/CA, cache, audit, guard and drift checks; the final sampler result is an additional conjunct, never a replacement for test success. Actual guard inventory, monitoring lifecycle and owned-container lifecycle are unchanged.

No concrete blocking defect was found in this exact diagnostic scope. No preliminary product rerun or expanded synthetic suite is required by this review; the reviewed finite diagnostic run is the prospective actual sampler witness. Its actual startup validation, query success, samples, caps, errors and cleanup must be inspected before using its measurements. An observed `Lock`/blocking-PID sample establishes that sampled condition; missing or unsampled activity does not prove absence of blocking, and wait samples are not a globally simultaneous history. Added observer workload may perturb the system. Prior failed outcomes remain failed; this review establishes neither product success nor latency/whole28/F2/Q5/platform qualification.
