*Saved verbatim from the report of door 9072 on F-B1; nothing below this line is added or removed.*

# Template lifecycle ACK V2 — independent source disposition

**SOURCE-CLEAR for the exact external three-site protocol cure. Runtime remains owed.** Checker9072, requested Sol/high; served identity unexposed. Maker9093 is distinct. No test, import, compile/build, generator, DB/resource operation, clone edit or Git mutation occurred in this review. Root's active apply314 remains on unchanged core-v5.

Candidate `template-lifecycle-cure-9093/test_db_template.candidate-ack-v2.py` verified SHA `fb40c64840e8b968602225aa39ab38dec2196fa306e175066746de5f52abbd0d`; complete patch `cdd26f69e22161eb693d7617009be44f3b7602efe055ee3cbac901e71d8290e0`. Original snapshot and current clone both remain `e0e6406ed788b5d504b1075c37013ad5c23118a923b015004f8a51712d93efca`; current db_util remains `43a07e07b153de939a3c337f1c2445f8a8bc15512a37db5d05bf65b189ec9ace`. I read the whole exact diff and all affected call flows. Preserved fork-only V1 is not this disposition's subject.

## Protocol and adversarial meaning

Every shared `_REPORT` now flushes UP and waits on its existing stdin. `_up` checks volumes and actual running ID, registers exact-ID fallback cleanup, **then** writes/flushes one newline. The scratch unittest module gains its needed `sys` import. No other delta appears:17 methods, original assertions, real Docker/process operations, production cleanup, SQL, failure injection, exit expectations and timeouts remain intact.

This establishes an observation barrier rather than manufacturing a successful cleanup result. If a fork wrongly removes the container, the second Docker inspect still fails before ACK. If starter cleanup fails after release, the final absence assertions still fail. The starter can exit immediately after the ACK because the required live observation has already happened. The observed old RED remains unattributed: source permits legitimate starter-exit racing, but the raw log does not identify which process removed its container.

| Flow | ACK interaction and preserved witness |
|---|---|
| i_a normal end | First live observation precedes release. `_end` closes stdin, reads remaining output and waits; real status0 plus exact container/volume absence remain required. Exit before `_end` is now harmless to the earlier observation. |
| i_b generated unittest | `sys` exists in generated module; its static report blocks during setUpClass until parent observation. ACK permits real test execution, then real unittest exit, `Ran 1 test` and absence checks. |
| ii unhandled exception | Actual RuntimeError is reached after initial live observation. Status1, exception marker and resource disappearance still required. |
| iii nonstarter child | Does not use shared report/ACK. Explicitly starts its parent resource, runs an import-only separate child, and proves the resource survives. |
| iv fork | Initial ACK permits the actual fork; starter waits for actual fork child. Its second report blocks separately until parent re-observes the same running container, registers cleanup and ACKs again. `again == container`, real starter status0 and final absence remain unchanged. Fork-child removal cannot be hidden by the barrier. |
| v foreign named container | First ACK permits explicit removal of starter's own ID and FREE output; existing additional stdin wait holds it while parent creates the foreign container. `_end` EOF releases that wait. The hook must leave the replacement standing. |
| vi SIGKILL leftover | First ACK is consumed before the existing body wait, so the process remains alive for actual SIGKILL. Its resource/volumes must survive. Replacement starter also consumes one ACK then waits for `_end` EOF; distinct ID, old-resource reclamation and final new-resource absence still required. |
| vii failed removal | ACK precedes setting each real failing `_RM` command and exit7. Parent still requires exit7, worker/ID diagnostic and the resource remaining live. This does not replace the failing removal with a mock success. |

There is one newline per report; each body-level wait receives later EOF, not a queued second ACK. No large pipe write or new parent/child circular dependency is apparent. A missing/failed ACK write is an error rather than a fabricated success. `_spawn` already registers child kill/wait/stream cleanup before `_up`; exact-ID cleanup is registered before ACK, including if write/flush fails. On an observation assertion failure, the child stays held until existing cleanup kills/reaps it; that pre-ACK assertion path still has the original narrower resource fallback scope, so bounded root postflight remains necessary. The existing unbounded stdout-read/outer-incomplete limitation is unchanged; this source reading does not prove universal cleanup, immunity to external interference or repeated-run reliability.

## Lean complete validation

Adopt only after active runtime closes, then freeze the new source and bind fresh runner admission. On312, carry the **nine individual actual nonlifecycle PASS results** (`a_a`, `b`, `c_a`, `c_b`, `d_a`, `e`, `f`, `g_a`, `h`) from the preserved17-method RED, plus execute the complete **eight lifecycle methods i_a/i_b/ii/iii/iv/v/vi/vii together** through ordinary unittest, with existing class setup/cleanup and order. The complete delta leaves those nine bodies/helpers and all their consumed product/corpus inputs untouched; none calls or reads the changed `_REPORT`/spawn/up/end seam. Fresh eight-method context is explicit: iii creates its own one-migration parent resource, so the earlier nine are not a prerequisite. The group exercises every consumer of the changed protocol and every surrounding ownership scenario; rerunning only iv would be insufficient.

On314, run the **whole17-method module**: no prior314 template result exists. That also provides full-order coverage on the final candidate. Retain all original bounds and existing outer incomplete handling; no new harness, result substitution or broader product timeout is needed. Save complete raw/actual argv/PID/exit/source bindings and bounded resource closure for each new invocation. Historical312 raw remains RED, with the specific nine carried results and fresh eight result separately named; do not print a new312 whole-module17/17 claim. Any delta beyond this exact helper-only closure requires reassessing carry.

No supported material source defect in ACK V2. No final SAFE, new runtime PASS, application permission or unit acceptance is implied.

Signed: independent checker9072, source-only ACK V2 and scoped validation plan.
