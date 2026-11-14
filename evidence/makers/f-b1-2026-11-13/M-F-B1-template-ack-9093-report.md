*Saved verbatim from the report of maker 9093 on F-B1; nothing below this line is added or removed.*

# Unit9007 template lifecycle witness: source-only proposal

**Prefer the small shared observation ACK (V2), rather than only the fork wait (V1).** The fork failure exposed a missing ordering guarantee shared by several lifecycle witnesses. Both options are preserved outside the frozen clone. Neither has been imported, run, applied, independently checked or accepted. Requested maker Sol/high; served identity is unexposed. This is a T0 proposal for a T2 test-fixture change; no product cleanup code, Docker/resources, Git/index or clone file changed.

## Evidence and limits

Read the entire `test_db_template.py`, `db_util.py` cleanup/fork/reuse guard and full raw output, displaying the raw with giant bootstrap notice/receipt lines filtered only for reading. Original raw remains intact, SHA256 `432cf57c28d6c44f85a7bb76803a463b242897871f1ff213951a15bcd4b861ba`. The complete3.12 module finished17 tests in2580.565s,16 passing and one failure. It remains RED.

The fork witness passed its first `_up`, then the second `_up` read an UP line and reached `_running() == container` at449, which returned empty versus ID `a491b592e0e1bfa843a9edee0246088e6560595501d8bf0b772e88d4f1bd8f5f`. This proves a first successful running observation and a later failed running observation after a second report. The second report is authored after `os.waitpid(pid, 0)`, and its Docker inspect uses check=True, so the source/trace together establish a successful ID/mount report after the fork had finished. That report does not include running state.

The raw does **not** record the starter's exit time, Docker removal caller or the second inspect's stdout/stderr/exit. `_running` returns empty for any result whose tail is not exactly true, including stopped/absent/unexpected or failed inspection. Do not call this proof that the fork child removed the container, or a measured production cleanup defect. Root's later resource closure cannot retroactively supply that actor/timing evidence.

There is nevertheless a concrete source-level confound. The starter prints its second flushed UP and immediately falls off the script. Its normal atexit cleanup may remove its exact container while the parent subsequently performs a separate Docker inspect. No handshake orders that inspect before the legitimate starter cleanup. The observed failure is consistent with this path, without proving it was the actual actor in that run.

`db_util._remove_started` first refuses `_started_pid != os.getpid()`, then removes the recorded exact ID. The fork inherits the starter PID record but has a different PID; the original starter matches it. This is the intended distinction to witness. Both candidates leave that function and all product behavior unchanged.

## Scope comparison

| Witness | Source ordering without ACK |
|---|---|
| i_a normal end | `_START` emits UP and the empty body ends immediately; starter cleanup can race the first `_up`. |
| i_b unittest completion | The generated setUpClass reports UP; its sole test passes and unittest can finish/cleanup before the separate parent inspect. |
| ii exception | The child can raise and run atexit immediately after UP, before the parent inspect. |
| iv fork | After the fork exits, the second UP is followed immediately by starter exit; the observed failing boundary is here. |
| v exact-ID/name ownership | The body deliberately removes its own container immediately after the first UP; that intentional action can also race the initial `_up`. |
| vi SIGKILL/reclaim | Each body already waits on stdin after reporting; its original post-report lifecycle is held. |
| vii failed removal/exit7 | The body exits after UP, but the deliberately failing removal leaves the container standing. A disappearance race from that stub is not established; status/report assertions still require the actual exit7 path. |

The never-started-child case iii uses a separate subprocess protocol and is unaffected. Other16 passing cases do not supply the missing protocol ordering.

V1 (`test_db_template.candidate-fork-only-v1.py`, SHA256 `3e63f3845531c6e5e8ac54b5afbf5cf7b28ee1170863532960d8e0e21229a256`) adds only a stdin wait after the fork body's second report; existing `_end` closes stdin after observation. It cures that local confound and also keeps that starter alive through its first observation. It leaves the other immediate-progress cases above unheld. Original `test_db_template.candidate.py` and `candidate.patch` are preserved V1 copies; do not mistake them for V2.

V2 (`test_db_template.candidate-ack-v2.py`, SHA256 `fb40c64840e8b968602225aa39ab38dec2196fa306e175066746de5f52abbd0d`) changes only three sites:

1. `_REPORT` waits on existing stdin immediately after its flushed UP.
2. `_up` sends and flushes one newline only **after** its existing volume/running assertions and exact-ID cleanup registration.
3. The generated unittest scratch module imports sys for that same report code.

This orders every reported observation before the corresponding child resumes its body, exception, fork work or normal end. In the fork case, the first ACK admits the fork, the second report follows waitpid, and the second ACK admits starter completion. Existing `_end` still closes stdin, collects output and requires terminal status; existing v/vi body waits remain separate and receive EOF as before. There is one parent reader/writer and one serialized outstanding report per child; no token protocol, new helper/framework, sleep, retry or wider timeout is needed. Failure before ACK leaves the child held for the already registered kill/wait cleanup rather than allowing an unobserved normal exit.

The fork child still exits through sys.exit and inherited atexit. A genuine wrong-owner removal would prevent the post-fork report/live check; the ACK does not disable that failure. All assertions,17 test methods, Docker call/wait bounds, exit statuses, exact-ID/volume checks, no-start, wrong-name, SIGKILL and failed-removal behavior are retained. `db_util.py` remains SHA256 `43a07e07b153de939a3c337f1c2445f8a8bc15512a37db5d05bf65b189ec9ace`. Original test SHA256 is `e0e6406ed788b5d504b1075c37013ad5c23118a923b015004f8a51712d93efca`; full original is saved here. OPTIONS-PINS.json selects V2; its exact patch is candidate-ack-v2.patch.

## Minimal meaningful revalidation

After independent source judgment, root should apply the selected exact candidate and refreeze source, then run the complete17-test template module once on each3.12/3.14 under unchanged bounds. This checks all seven shared-report lifecycle methods in their ordinary earlier/later module context, and closes the already-required full template obligations. Do not automatically add duplicate standalone runs of those same cases. A cheap focused fork run can be a diagnostic before a costly module only if root/checker needs it; it supplies no whole-module acceptance.

One meaningful optional negative control in a throwaway owned test variant is to set `db_util._started_pid = os.getpid()` only in the fork-child branch before sys.exit. That simulates wrongful ownership without editing production cleanup. The corrected witness must fail when the child removes the starter's actual container; an observed control failure would establish that synchronization has not turned the witness vacuous. This is a proposed future control, not executed evidence or a required third full-module run.

Preserve the original17-case RED and complete root postflight over its known IDs/PIDs/volumes. No actual cleanup probe was performed by this maker. Other9007 consumer/runtime evidence can carry only through unchanged actually consumed inputs and independent applicability; a changed test-file/full-source digest must not be backfilled into historical run records. The existing map generator reads this test file only by filename, which is unchanged, so this cure adds no map delta by itself; required archmap validation still stands. Earlier F1/F2 donor mappings must rebind their test_db_template donor row and core/full-source manifests if this cure is adopted, while preserving their historical proposal pins. Map generation, final two independent SAFE readings, record/scans/push and honest checked landing remain separate. Maker9093 cannot check its own cure. Next action belongs to root and independent reviewers; no runtime is released here.


## Source-closure reconciliation:9 carried312 passes + fresh8 lifecycle group

After reading checker9072's full TEMPLATE-LIFECYCLE-ACK-V2 and TEMPLATE-312-V2-ACTUAL reports and comparing actual cache/ownership transitions, I agree the proposed scoped validation is sound **conditional on the exact ACK V2 closure and unchanged consumed inputs**. This supersedes my earlier default requirement to rerun all17 on312. The reason is the source dependency boundary, not execution cost. I remain the maker; this is not a second independent acceptance judgment.

The nine earlier methods a_a/b/c_a/c_b/d_a/e/f/g_a/h executed successfully and use their direct fixture/dump/connection/fingerprint paths. None calls or reads the changed shared REPORT/START/spawn/up/end protocol. Their method bodies, helper bodies, db_util/bootstrap/package/canonical SQL, migration corpus and applicable interpreter/image/environment must remain bound to the original actual passes. A changed module-level string assignment does not enter those paths merely because the module imports it; bootstrap/template identity hashes the unchanged bootstrap/package/corpus inputs, not this test-file text.

There is a real initial-state difference, but not a missing prerequisite. Full ordering leaves an outer-parent started-ID/frozen-template record after h; fresh8 starts with none. i_a, i_b and ii spawn fresh exec interpreters, each importing its own db_util globals and establishing its own resource. They do not borrow the outer parent's _frozen/_started_pid/atexit state. The full run's first child legitimately replaces the old named parent container; that unasserted initial removal is not the normal-exit assertion's subject. The fresh group's i_b still builds its actual full-corpus unittest fixture, exactly as authored.

Method iii explicitly patches only its own MIGRATIONS selection to the first migration and calls parent start_db. In full ordering _reuse refuses the stale/non-running named parent ID; in fresh ordering it refuses a parent that never started one. Both reach the same fresh build/freeze/clone path. Full ordering already has one parent atexit hook; fresh ordering registers one at this first parent build. From iii onward both have one matching owner-PID record, the freshly started one-migration ID/template and the same caller role. _last_caller changes only the optional reason text and is set by iii; it grants no reuse or cleanup capability. Subsequent fork and other starters again run fresh exec children; the fork inherits that starter's own hook/record, not the outer test parent's cache.

Class setup only registers the unchanged stop_db cleanup and does not prebuild a database. The same class setup/cleanup and per-test kill/wait/streams/exact-ID cleanup must run for the eight selected methods, together in original order in one ordinary unittest process. Earlier temporary patches/connections are scoped and cleaned per test; no source-supported live connection, hook configuration, loaded capture cache or fixture mutation from the first nine is required by the eight assertions. The terminal parent ownership/cleanup role after iii is the same. Source inspection found no dependency that requires replaying the first nine to interpret the fresh eight.

Therefore: carry only the nine individually named historical312 PASS results; freshly execute all eight i_a/i_b/ii/iii/iv/v/vi/vii312 cases as a group with complete source/environment/resource evidence; run the whole17-method314 module to provide the still-owed complete-order execution on ACK V2. Do not relabel the old17-case RED or claim a new312 whole-module17/17 run. Changes outside the exact three ACK sites, altered consumed inputs, a source-supported ordering dependency or new failure require reassessment. No source, candidate, test, resource or application change occurred during this reconciliation.
