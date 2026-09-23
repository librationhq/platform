# Independent saved outcome — wait run01

**PASS for the one selected fictional happy-worker test; useful sampled contention evidence, not whole-platform or durable-visibility qualification.** The root consumed session 67795 with exit 0. This reviewer performed T0/off-cliff reads, hashes and ordinary JSON arithmetic only; no rerun, product import, SQL, Docker, Git or parked-package action. I built none of the selected product, test or wait instrument.

## Exact saved evidence

| Artifact in `run01/` | SHA-256 |
| --- | --- |
| `parent-results.json` | `a0ae2267d846e998f47da2bd153931a8adde5e2da9e090b6855ab17f9f52f81c` |
| `child-results.json` | `4701219badc49fabe6ee3e0bfc22fc84272c341166f86d3eb5d81d25b48954d6` |
| `tests.txt` | `1435ca414490b5b1b7f64ea0c78881c2d7b16e1b62ee9e0247a95f011dfc4dbd` |
| `child-terminal.txt` | `ca77fe2ff58bcba621a6f0566cef1c3855bf373cf43a774fe70763c604012f38` |

Parent output hashes match the actual files. Recorded runner `cf9150f55d7c6ba2665ee1d921e7fc1f7496973c29dea411419b8e89ec5510b6`, selector `a7b188f1d661b322047e3fb62e3d64432274e26159d459495d39a251e258b838`, runtime `9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946` and preflight result `e308fe85acd58feb3c922abec4a09bde4a1ddf23a10ad5254664397479217132` match the admitted inputs. The carried descriptive scope string still begins “DISABLED”; the operative selector/runner are the reviewed enabled files, and actual execution is established by these saved outputs.

All 82 selected aliases, including 11 empty packages, match their exact paths/hashes and observed origins; all 160 SQL entries match the selected order and recorded application. The original 81 aliases, source08, test assertions and product clocks are unchanged. All 428 observed runtime-file hashes match. All 160 SQL commands exited zero. The 173 recorded Docker commands include three initial `pg_isready` exit-2 probes; the other 170 exited zero. Those initial readiness probes are not hidden test failures.

## Actual result and boundaries reached

`WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once` is the sole selected and executed test. It passed: 1 method, zero failures/errors/skips/expected failures/unexpected successes; unittest 5.198 s, child 6.624656166 s, parent 28.387468208 s. The marker reports U1/U2/U3/U4/U6/U7/U8, structural U5, seven terminals and one draft. Intake commit to U1 wire observation was 0.352617375 s.

The unchanged method reached its assertions for capture committed before provider entry, the pipeline-return barrier and lease exclusion, a competing worker finding no work, the final active owner/assignment/impact state, exact dependency/order behavior, seven attempts/terminals, one draft, an unchanged repeat and empty runtime recovery. This is substantive success of that method, not merely a clean launcher.

The passive trace contains 1,548 rows forming 774 balanced call/return pairs, with no orphan, unmatched or negative interval. It observes seven dispatches, seven collections and three rounds. `run_pipeline` returned after 4.405868833 s wall and 0.452884542 s caller-thread CPU, with route `continue`, `landed=false`, `current=true`, source `current`, and empty degraded steps, causes and recovery IDs. `_seal_pipeline` occupied 0.192379000 s. No `_land_the_card` pair appears: this run did not exercise early deadline landing. Overlapping inclusive function spans must not be added as total time.

The intake marker measures intake commit to U1 entry, not report intake to durable externally visible triage. Neither the 4.406 s pipeline nor this passing test qualifies the five-second durable-visibility objective.

## What the PostgreSQL samples establish

The exact sampler `348175972ead4f5bb43512c194849322a05fb6ad7b57d188c515d2848614d2ab` reports validated read-only/autocommit operation with the expected transaction isolation, activity tracking and statement/lock timeouts. Its separate connection was closed and thread joined; errors, overflow and duration-expired flags are clear. Observer thread CPU was 0.032322083 s.

There are 93 query windows, indices 0–92, totaling 1,161 rows across 56 distinct backend PIDs in database OID 5. Each PID has one observed backend birth; no observed PID reuse. The observer PID 1224 is excluded. First query-before through last query-after spans 5.163462250 s. Successive query starts are 0.050701–0.062264 s apart; query wall durations total 0.081388454 s, maximum 0.006011625 s. Maximum rows per sample is 14; all declared bounds hold.

The samples contain 43 `Lock/transactionid` rows and 39 `Lock/tuple` rows: **82 blocked rows in 43 sample windows**, each with one reported blocker. Every blocker has its own row in that sample. Every blocked row's complete query-before/query-after window lies within the matching actual admission-fence call/return span for that PID. I correlated both waiting and blocking PIDs with enclosing `_Flight._owned` calls on their actual threads, using each owner's enclosed fence PID and actual U-stage/operation fields; the generic admission wrapper name alone was not treated as stage identity.

Examples of actual admission spans and their contained observations:

| Waiting owner | Admission wall / caller CPU | Fully contained samples | Blocker owner |
| --- | --- | --- | --- |
| PID 1279, U6 phase | 0.357288417 / 0.000604167 s | 56–61 | PID 1278, U7 phase |
| PID 1278, U7 phase | 0.354098791 / 0.000632625 s | 53–58 | PID 1277, U8 phase |
| PID 1277, U8 phase | 0.329548833 / 0.000570417 s | 50–55 | PID 1276, U6 phase |
| PID 1280, later U8 phase | 0.328489000 / 0.000891875 s | 59–64 | PID 1279, U6 phase |
| PID 1275, U7 admission | 0.310123000 / 0.000411000 s | 44–49 | PID 1274, U8 admission |

These six-sample groups show tuple waits followed by transaction-ID waits. Across all 82 blocker observations, 39 blockers themselves show a transaction-ID wait, 13 show active/no wait, 29 show idle-in-transaction/ClientRead and one shows idle-in-transaction/no wait. A waiting backend can block a later queue member. An idle-in-transaction/ClientRead sample means PostgreSQL was awaiting that client's next command while its transaction remained open; it does not identify which Python operation consumed the intervening time.

The selected fence source takes the shared tenant row `FOR UPDATE` at admission. Selected composition `_owned` holds its short owner across currentness, capture/attempt, source/permission and phase work; admission and phase owners commit before wire activity. Together with the actual stage/PID overlap and lock samples, this supports **shared-tenant admission serialization during concurrent pre-wire work** as a measured bottleneck in this run. The sampler captured neither SQL text nor lock tags, and its catalog functions are sampled rather than an atomic transaction-wide trace. It therefore does not prove a particular SQL statement/row caused each observed wait or establish exact total database-wait time. Wall minus caller-thread CPU is not a wait-time measurement.

## Guard and cleanup audit

Forbidden-call and audit-refusal lists are empty; diagnostic errors/overflow are absent. Monitoring records 782 starts and 782 normal returns, zero unwinds, two fixture scopes opened/closed, no monitor errors and intact identity through cleanup. Legacy observers stayed absent. Tool IDs were freed, global/local masks cleared and fixture activity ended. The previously reviewed callback-exclusion limitation remains; this does not claim adversarial in-process tamper resistance.

No live/unexpected test threads remain. Sampler cleanup is validated, closed and joined, with no sticky failure. Source/startup/runtime drift lists and cache-created flags are clear; host/native/CA identities were revalidated. Network scope remained the selected loopback database/wire endpoints.

The parent reaped its child and removed only its inspected owned container `bf0a432d61f22cd3215eb16b811cbc0f5c4fde366361118cdbf63ddb290b33ad`, under matching name and owner label `dc6832fcdf6c426987b04f3fba898fb8`. Removal returned zero; the final exact-name query is empty and `owned_container_absent=true`. No interrupt is recorded.

## Limits

The earlier CPU4 and selective-monitor failures remain preserved failures. This successful run with unchanged source and assertions does not causally explain those slower runs, erase their missed boundaries or establish stable latency. It establishes one admitted fictional happy-worker success and the contention observations above. The full 28-case/control suite, broader F2/Q5 integration, real concurrency guarantees, responsible-human consumption/delivery, activation and platform completion remain separate obligations. No rerun, source cure, landing or authority expansion follows from this report alone.
