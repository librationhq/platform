*Saved verbatim from the report of door 9072 on F-B1; nothing below this line is added or removed.*

# Unit9007 finite timeout witness V2 — ordinary source review

**SOURCE-CLEAR for this exact external V2; no application, runtime result or final unit SAFE.** Independent checker9072, requested Sol/high; served identity unexposed. Maker9093 is distinct. I did not author the cure, import/run it, probe resources or edit product/Git state.

Read whole proposal `timeout-witness-proposal-9093/PROPOSAL-v2.md` SHA `305ef2a0be18ad987c3f092286d245cdcfb9538bcae144d63923ab4e35298345`, exact candidate `38072523f7ea1e6223f6cbca9631da83666bbc07a85de64129ec222dfd342d60` and full patch `54975b6b07b8abb2ec042bf57782e7a7fc0a461360a4b355a06d075a74ba389a`. Independent actual live-source diff confirms the only change is the existing timeout test method;34 test names remain. Live module remains092d8f…; production supervisor remains e5bb2b… and replay contract9b5a8a…. Preserved/rejected V1 is not this verdict's subject.

## Real observation and timeout remain distinct

The local wrapper captures **real subprocess.Popen before patching** the shared `stranger.subprocess` attribute. It forwards the supervisor's actual argv/stdout/stderr/env/start_new_session options, adding only the one owned readiness write descriptor via pass_fds; the actual supervisor call supplies no conflicting pass_fds. It returns the genuine Popen object, not a fabricated process/result. The child actually prints and flushes the marker to the supervisor's real exclusive stdout file, then writes R to the separate pipe, closes that descriptor and retains original finite `time.sleep(10)`.

One five-second select and exact one-byte read establish the fixture precondition before the genuine supervisor `wait(timeout=0.2)`. The pipe does not write stdout or substitute its marker. This removes the unsupported assumption that a fresh interpreter already printed within0.2s; it is not a changed production timeout or a proof of end-to-end launch latency. If the parent stalls until the finite child exits normally, the actual timeout/SIGKILL assertions fail; the fixture does not manufacture a successful timeout.

All original assertions remain: incomplete evidence, timed_out, retained real marker and unmeasured resource closure. Added no-error/one-child/report -SIGKILL/actual returncode -SIGKILL checks run before the marker assertion. A supervisor that fails to kill/reap cannot be rescued into PASS by the method's later fallback. Actual process-group kill and wait in unchanged supervise stay in the exercised path.

## Ownership and exceptional paths

The wrapper appends the genuine child to its owned list immediately after creation, before select/readiness assertions and before returning to supervise. On readiness failure, supervise's assignment never completes, so its local process remains None; it records the caught assertion as an error. After the context restores the shared Popen attribute, `assertNotIn('error', result)` fails and the method finally closes both pipe ends, kills only the recorded direct child if still alive and performs a bounded five-second wait. Reap failure remains an error. The finite child spawns no descendants; this is direct-child ownership, not universal process/DB closure.

The parent intentionally retains its pipe write end until finally: withholding R therefore takes the explicit five-second setup bound rather than masquerading as ready EOF. A readable pipe still must yield exactly R. Patch restoration is context-managed before all result assertions and fallback cleanup, including exceptions. Capturing real Popen first prevents recursion through the shared subprocess module. No source-supported circular wait/unbounded new fixture loop or generic Popen protocol is introduced. Existing POSIX pass_fds/killpg scope matches this supervisor; no Windows claim follows.

## Meaningful controls and revalidation

Both proposed private one-line controls are well targeted, **not executed here**:

- Remove only print, keep R: real readiness/0.2 timeout/SIGKILL/one-child/reap assertions must pass first, then actual retained-stdout assertion must fail. This detects a fake side-channel/output substitute; generic early RED is inconclusive.
- Remove only R write, keep print: bounded readiness must fail, supervisor error must be visible rather than a successful timed_out claim, and the method's recorded-child fallback must reap it. This targets the pre-return ownership gap; it is an intentional setup/control RED, not positive supervisor-timeout acceptance. No raw child/output/control result is invented by source review.

Root's chosen complete ordinary50-method ordering on both312/314 is coherent: stranger34, then archmap13 (including fresh subprocess probes), then capability3. It meaningfully exercises restoration of the shared Popen attribute, preserves all neighbors and avoids a new fragmentary aggregate. Keep original final50/31249pass/oneFAIL rawf018… as RED. Preserve internal bounds/0.2 supervision; new5s readiness is declared fixture setup. No unchanged DB/bootstrap/restore/template/apply/J4 rerun follows from this one-method cure.

## Source/record applicability

This module is not one of replay contract's14 bound files; actual contract/guard bytes stay unchanged, so no second123 rebind/refusal is needed for this cure. Existing db_util43a07…→contract9b5a… ordinary/bypass obligations remain in the final union. Generator reads test filenames rather than bodies; existing file/name inventory and34 method names do not change the map. Actual full map checks remain required, not a claimed generation here. Ledger states/columns/IDs/Counts/E* and settings need no new change from this test fixture. A truthful append to the existing checker entry plus a new full-source freeze must retain this failure/cure/finite precondition and actual later results; do not overwrite old records or insert a future verdict into source.

No supported material source defect found in exact V2. Final acceptance still requires actual controls/complete positive results, source applicability/closure and both final independent readings. This source disposition preserves the prior core-v7 source-clear work without issuing its withheld final signature.

Signed: checker9072, independent finite V2 source review only.
