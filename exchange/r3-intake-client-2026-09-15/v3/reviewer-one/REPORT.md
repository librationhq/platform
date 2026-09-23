# Independent review one — member intake client v3

**APPROVED for the exact cumulative three-target prospective client, within this technical scope.** No material defect was found in the timeout increment or cumulative behavior reviewed. T0/off-cliff, exchange-only. I authored none of the selected client targets. Earlier v1/v2 reports and inputs remain unchanged; no peer report was read.

The interruption occurred after source inspection, before any v3 reviewer files or run existed. The resumed review verified that empty state before creating this lane. There was no duplicate or abandoned background run.

## Exact subject

All supplied bindings match: source manifest `107d582f54f39ea509be92a6a023b28303fbcf4f66413e6409d9cefd64f7eab6`, README `4b19d7d24b36ad66598765afd9d6f601e929b48f54758022b2fee90aa4c8665f`, and maker evidence `4d12574187b4cdfb696be4b50cdc419a53ab5eb2dc53560a0c49ba741c472992`.

| Selected target | SHA256 |
|---|---|
| `web/src/ReportPage.tsx` | `a5063a45eadb49107079d9e17117f83038a178089b48824ce9d440bec94ee585` |
| `web/src/reportSubmission.ts` | `ef4db843a0a08379d1c3b07a18bb073a8edb9a6d2fd865c7ea8808c7661af32a` |
| `web/src/ReportPage.test.tsx` | `40051b277d6a5ab69f021f8512a337255c49787fdd99fbcadc290ca59337c60d` |

The full cumulative patch (`cd5e868413c6c6ab50e611d84af0d87eb21adc84f4b74b2711feb13f5c41a891`) reconstructs all three targets with exact context matching. The wait-cure patch (`f62bfc321a363b7ec223fa355ec2f9b5a512ea27195f98516af9f4e1d2307331`) reconstructs two changed targets from v2; ReportPage is byte-identical to v2. The prior fourteen ordinary tests are preserved except the documented real-timer restoration in teardown. Both patches and the relevant finite sources/configs were inspected.

## Timeout and cumulative assessment

The [submission owner](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r3-intake-client-2026-09-15/v3/files/web/src/reportSubmission.ts>) races transport, JSON parsing and receipt validation together against a browser timer. The timed-out send settles its own race, aborts that attempt's signal and retains uncertainty with the existing frozen request. A later deliberate retry gets a new signal but keeps the same ID/body. Older work can still resolve or reject; it has no independent state-publishing continuation after its race has settled. The finally block clears that invocation's timer.

This addresses the stalled-confirmation limit named in the earlier review without asserting server rollback, scheduling automatic resubmission, or changing the emergency duty's clock. Receipt validation and the v2 focus correction remain intact. The cumulative client continues to distinguish receipt from admission and human responsibility, require explicit separate-report intent, preserve an earlier uncertainty warning, avoid browser persistence/server-detail display, and keep affirmative guidance independent of contact evidence. The page and all wording are unchanged from v2.

## Actual independent execution

Final [run02](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r3-intake-client-2026-09-15/v3/reviewer-one/run02/results.json>) passes finite TypeScript and **27/27 methods**: 16 ordinary maker methods, 7 unchanged prior independent methods, and 4 new independent timeout methods. Node 22.23.2 and installed Vitest 4.1.10 were reused. Vitest duration was 2.73 seconds; test process wall time 3.029 seconds; types 0.895 seconds.

The new [timeout probes](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r3-intake-client-2026-09-15/v3/reviewer-one/timeout.test.tsx>) establish, with fake time and stubbed transport:

- Two stalled bodies time out with one ID, identical bodies and separate aborted signals. Their late success and rejection cannot change a third live retry or clear its timer; the third result succeeds and leaves no timer.
- Success, non-OK HTTP, transport rejection, malformed JSON, malformed receipt and synchronous transport failure all clear timers; advancing another minute does not alter their settled states or send again. Pre-send identity preparation failure creates no timer or request. These seven cases are one method.
- At fake 29,999 ms the send remains pending; at 30,000 ms it becomes uncertain, with guidance and status focus retained. Explicit separate intent then creates another identity; late old acceptance cannot replace that result.
- A timeout while the page is unmounted remains recoverable on remount. Deliberate retry sends the exact body, and later old completion cannot replace the recovered receipt.

All seven prior independent probes pass unchanged, including the original malformed-array refusal, delayed-body/remount ownership and the focus/retry controls. Root's separately bound baseline01/candidate01 logs report 14 pass/2 fail on v2 versus 16 pass on v3; those root runs are not additional independent executions.

Run01 also passed all 27 runtime methods, but TypeScript rejected a partial Response cast in my new JSON-rejection fixture. Its ten inputs and complete logs are preserved under `run01/inputs`. I replaced only that reviewer fixture with an actual Response containing malformed JSON and reran the same selection. This was a reviewer harness correction, not a candidate defect or weakened assertion.

Forty-five external bound inputs and eleven reviewer inputs/copies stayed unchanged during run02. Both runs, input snapshots and the correction are hash-bound by this report's evidence manifest. The runner uses a reviewer-local config/cache and `configLoader=runner`. Dependency reuse is a symlink, not a read-only mount; full dependency-tree integrity was not measured.

## Limits

The 30-second check is a browser recovery choice, not an emergency/operator deadline or a hard wall-clock guarantee. Event-loop suspension/background throttling and real fetch abort behavior were not measured; abort does not prove server cancellation. No real network/provider, backend HTTP persistence, native browser/keyboard/AT, layout/language or full-app qualification occurred.

Optional request-ID echo, reload/tab-close recovery, future campus/session scope, reserved wording/guard enactment, protected access and full R3 remain outside approval. No product/canon/Git/database/protected/parked input or mutation, installation, broad scan or full oracle was used. Approval applies only to the exact frozen client bytes and bounded behavior above.
