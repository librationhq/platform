# Transport observations — independent source/test review

Candidate02 is suitable for a separately reviewed, bounded fictional loopback rehearsal. I found no remaining material source/test defect that blocks that narrow execution. No target has been imported or run by this reviewer; these are preparation findings, not passing tests or a landing decision.

Reviewer: Codex `runtime_preflight_review`. I authored neither transport successor nor its tests. I previously authored the selected retained-pass `runs.py` dependency; this review does not independently approve that storage implementation. Its previously reviewed whole module is selected only to supply the actual `Prompt` import closure. Scope: T0 off-cliff review of prospective T2 work, with only this exchange report written.

## Frozen inputs

| Input | SHA-256 |
| --- | --- |
| `candidate02/client.py` | `0bda2c0139095d3326aaffbdcab7e5f450d0318c24c5f124971822dc4835f971` |
| `candidate02/provider.py` | `9eaba0c1b49948fd057eacef49c51a72b48d0348f2706d4e3b8586de4e21e108` |
| `tests/test_transport_observations_v2.py` | `80e88181183576c131a840c411c6c6e77eb34d7c731c1213a0f53e0cda4116ef` |
| `PREPARATION.json` | `348d68eca7da3e18502c5f8934442c72f97889efbd263c4f55418ff8ba64baf8` |
| `README.md` | `3d650a289e637612cfded8c1b24216af916336abc1b4221ccc97e3b7abdc1260` |

I read the complete new provider, client changes and twenty-method test source, their preserved predecessors/deltas, preparation and README. The actual Q5 amendment and selected pipeline/client/provider/health-store boundaries were read in the preceding source investigation. All 22 preparation reference occurrences rehash correctly. The ten whole-module selection has three actual empty initializers and exactly the twenty declared methods in source order; no skipped/mocked test mechanism is present. The repository import closure is finite. Pydantic/Psycopg remain real dependencies through `Prompt`/contracts/fence/tenancy; DB functions and the function-local pass-basis import are outside these tests.

## Findings resolved in candidate02

Candidate01 remains preserved and is not the approved selection. Its success snapshot could precede watchdog cancellation, and its clock began after request encoding. Candidate02 orders progress, expiry and successful terminal stop through one lock, tests expiry before renewing progress, stops and bounded-joins the actual watchdog before returning success, includes encoding in the original clock, and checks the remaining deadline before connect and POST. The actual socketpair cases distinguish an already expired deadline from successful stop followed by a later live socket operation. Cancellation of an unstarted watchdog is safe. A fixed secondary cleanup code preserves an existing primary exception's facts.

The original OpenAI progress predicate ignored the newly supported refusal deltas. Candidate02 counts a nonempty documented `delta.refusal` as progress. The added real stream lasts beyond the liveness interval and separately must hit an unchanged hard cap. Refusal remains distinct from HTTP failure, in-band error, truncation and deadline.

Malformed/non-object known-protocol JSON now refuses explicitly. Duplicate keys can no longer turn contradictory identities into a last-value-wins success: they produce `invalid_frame`, retaining only protocol-path refusal-marker presence from the ambiguous object. Ambiguous identities, usage and output are not admitted. Tests cover duplicate model/refusal keys, invalid UTF-8 and preservation of already observed identity, while permitting a valid unknown Anthropic event type. These checks do not purport to validate every possible vendor frame schema.

The original aggregate-cap fixture became incompatible with explicit malformed-JSON refusal. Its successor uses real SSE comment bytes to reach the unchanged 8 MiB total bound; the 4 MiB single-line assertion remains. No cap or product callable is replaced to make the test pass.

## Source and regression assessment

The live observer runs before error, terminal and identity-limit branching. Actual refusal signals survive subsequent provider error, clean EOF truncation, incomplete HTTP chunks and watchdog expiry. Refusal does not cut off final usage before the real terminal. Failure objects expose fixed codes, numeric status and frozen observations rather than arbitrary error prose or an `.events` payload. Unknown vendor error types map to a closed code. The secondary cleanup failure path is source-reviewed; its value shape is tested, but the suite does not manufacture a hung watchdog to exercise that rare branch.

`WireObservation` and its nested values use frozen/slotted dataclasses, exact primitives and immutable tuples. Identity source/value/count/frame bounds and conflict consistency are checked; 32 distinct observations and 256 UTF-8 bytes bound identity retention. The numeric projection preserves each last valid cumulative usage field independently, with explicit invalid/overflow flags. The tests challenge bool, negative, non-integer, absent and excessive values without erasing previously measured counts. Source-defined identities remain ephemeral untrusted content: neither a string limit nor a hash would make arbitrary wire text safe for immutable recording.

The provider uses that live observation rather than reconstructing it after a failed call. Successful raw events are transient assembly inputs cleared afterward. `CallResult.output` itself remains an ordinary mutable JSON object; only the observation is immutable here. The separate completion integration must own/freeze output before settlement. This packet does not close the old pipeline's mutable-slot race by itself.

The actual request body is serialized before connect and copied headers are used for the request. One explicit connection is followed by `auto_open=0`; the pinned stdlib `HTTPConnection.send` source supplies the no-implicit-reconnect branch. The fixture verifies one accepted request in its scenarios, not every network failure. Server sockets have finite waits; listeners, peers, fixture threads and watchdogs have explicit close/join handling. The test suite includes genuine HTTP framing/failures and socketpairs, not substituted product responses. No TLS, external DNS or hostile-Python cancellation guarantee follows from these local controls. Timing tests remain dependent on real local scheduling and must be assessed against their actual output.

## Integration limits and disposition

The README correctly discloses compatibility changes: three/four-argument `CallResult` construction and attribute access survive, but tuple length, four-value unpacking and tuple metadata change. The previously selected pipeline reads removed `StreamTruncated.events`; it cannot be combined unchanged. Root's separately prepared completion successor addresses that consumer, but is not qualified by this transport review. Raw frames should not be restored as a compatibility shortcut. Likewise, 64-bit observed usage is broader than the existing 32-bit SQL columns; future persistence must handle that explicitly.

Approve these exact bytes as source/test inputs for the root-owned finite runner's independent readiness review. Require the actual twenty-test inventory, selected imports/native runtime, loopback/socketpair boundary and thread/socket cleanup evidence before declaring the rehearsal passed. This review supplies no live provider/version guarantee, acceptance of third-party compatible protocols, qualification/signature/currentness authority, new call or fallback authority, durable attempt settlement, metering adjustment, queue/safety consumer, or end-to-end platform completion.

## Pre-execution correction — progress must use one sampled moment

Before this draft verdict was delivered, root identified a further narrow race in candidate02, and I independently agree. `progressed()` checks expiry using `_expire_locked()`'s clock sample, then takes a second clock sample for `_last_progress`. A scheduling pause between those samples can credit an already observed progress event with a later timestamp and extend its liveness interval. The fixed hard cap remains, but does not make the liveness accounting correct. Use one `now` sampled under the existing lock for both the deadline comparison and progress timestamp. This requires no new clock framework or budget change.

The approval language above is superseded pending review of that minimal preserved successor. All other reviewed findings and scope limits remain. No execution was authorized by this correction and no target was run by this reviewer.

## Final source disposition — candidate03 clock cure

Root prepared `candidate03/client.py` (`6463f266dc39d550b5fbd4357166220298ee7219b2dcf0f85e827e08293ca657`, 46,290 bytes), preserving both predecessors. I read its exact watchdog and complete `client-clock-cure.patch` (`1b7244ca939fcac621d31e5bdc07df5962535b3b9c4522dee10c826c1da67986`). `_expire_locked(now)` now receives the caller's single under-lock clock sample. Progress uses that same sample for expiry and `_last_progress`; check, completion and the watcher likewise use one sample per decision, including the watcher's remaining interval. This closes the reported extension race without a new clock abstraction, budget change or unrelated source change.

`PREPARATION-v3.json` is `d00cff3ece4ba2dbe7881f4e7c7f13b2cf4516443188096bc67bb2538b376d42`. Its only functional selection change is this client successor; provider02, all twenty tests and the other nine modules remain unchanged. The remaining additions name preserved02/cure provenance and the static check. I made neither this cure nor its instrument. No new target execution occurred.

Final verdict: approve the exact candidate03 client, candidate02 provider and v2 twenty-test module selected by preparation v3 for the separately reviewed bounded rehearsal. The earlier candidate02 approval is not reinstated. All integration, privacy, compatibility and evidence limits above continue to apply; this is source readiness, not a test pass, qualification or landing.
