# ACT1 sender ordering: finite witness design

2026-10-04. T2 source investigation, no cliff act/runtime/acceptance. Recommend five witness families for S6/S10/S12/D1-A/I, with public sender code and a reviewed timing observer.

## Basis and fixture

Pinned brief, C1/D1 contract, product records, relevant whole functions and R3 door read. R3 remains partial RUN/RED at UUID assertion. Canon f05c1bc6 and admitted 0067/0068/0083 clauses checked.

Reuse genuine setup; add one signed elevated SMS notice: two ordered fictional refs, separate memberships/contacts sharing 555-0101, no suppression, future expiry, revision2 grant. Preserve real approval/case token/outbox, freeze throw/lift and exact LocalSmsReceiptV1; assert cap supports two. App data/guard/observer/blocker/STOP handles; registrar writer and setup owner. Prove PIDs, UTC/READ COMMITTED/context/privileges; no owner runtime decisions.

## Public paths and precise cuts

run_send commits mint before760; resume_send:990 requires dispatching and drives _drive_queued. release_deferred:1043 selects due queued rows (including NULL clocks) on dispatching/notice_active, excluding sending.

_drive_queued:888 begins guard before data reads/parent locks and delivery FOR NO KEY UPDATE:892. Authority locks global/tenant/control SHARE. STOP helper:1178 takes tenant NO KEY UPDATE before reads; direct INSERT participates through consent triggers.

Delivery blocking cannot expose post-final-read/pre-release. Select a bounded thread line observer; verify exact loaded absolute filename/hash/function/event line:

- Product root /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/source/act1-sender-2026-10-04.
- packages/spine/notify/send.py SHA256 d81b284c0f8a61aa9dc83da6975bf710c8c8a444f6274bd72ae4f4d7c2182c1f: run_send:760 after mint; _drive_queued:923 after preparation commit; :888 on second iteration.
- packages/spine/notify/entry.py SHA256 896a86ccb5d84c06b85958da55c2dd2cdc491a56c3b5a53742fd6535e4319cf1: NoticeEntryV1.acknowledge_entry:368 after final domain/authority reads, before guard rollback.

Only record/pause/resume with bounded events; preserve arguments/returns/exceptions/code. No replacements/wrappers/transport substitutes/product hooks. Missing/extra cuts or timeout fail. Root explicitly selects this timing apparatus. Seed stranded rows by pausing actual run_send at760 and closing native data; preserve real exception, committed dispatching/queued IDs. Fresh connections invoke public resume; no owner-authored states.

## Five witness families

1. Writer-first. Commit actual registrar revoke (prior authorize ID, observed expected revision) or absent STOP before public resume. Revoke: exact REVOKED, unchanged queued IDs, no admissions/calls. STOP: both endpoint_suppressed/opted_out, no admissions/calls. Cover helper and independent direct INSERT. Rolled-back STOP permits both rows; no-writer control earns two calls.

2. Entry-first STOP. Block first known delivery with a separate app transaction FOR NO KEY UPDATE. Prove data waiting on blocker via pg_blocking_pids, guard INTRANS. Start STOP writer, prove its guard/data wait, then release blocker. At923: committed sending, xid8 marker, attempt1/admission, data IDLE, guard INTRANS, calls0; writer still waits on guard. At368 final refresh finished but writer remains blocked. Release acknowledgement; gate second888 until actual STOP commit. First call/outcome succeeds once; second suppresses before preparation, without admission. Repeat direct INSERT for absence participation.

3. Entry-first revoke. Same public resume cuts with actual registrar revoke waiting on tenant/control. Gate second888 until revoke commits. First attempt stays accepted; second queued, no marker/admission, exact REVOKED. Observe fresh authority; fresh STOP/revoke clusters.

4. Loss/no-repeat. Native data cancel while blocked before preparation: original57014, queued/attempt0/no admission; guard cleanup permits writer completion. Data close at923: real connection error, stable sending/attempt1/admission, calls0. Guard close at368: real acknowledgement/release error, calls0, sending uncertainty. Keep original/cleanup errors separately. Fresh public resume drives only remaining queued IDs; release_deferred excludes prepared ID. Later notice_active resume refuses; repeated release adds no calls. Assert exact stable IDs/client_ref/origin/marker/admission/receipt/accepted_at/seals. Do not fabricate outcome_ambiguous.

5. Native40P01 control. STOP writer holds tenant NO KEY UPDATE. Public resume head holds global SHARE and waits on tenant. Writer SELECTs activation.global_source_epoch singleton=1 FOR UPDATE; store SQL:644/647 grants SELECT/UPDATE(activation_lock_guard). Prove held locks, both native wait edges and actual40P01; no policy/epoch mutation. Either backend may be victim: explicit writer victim INERROR/25P02 before rollback; sender owned phase IDLE. Roll back survivor. Writer-victim/sender-success proves a cycle only. Sender propagation remains owed unless sender actually loses; no fake errors/arbitrary retries to choose it. Delivery blocker plus idle guard alone is no native cycle.

## Discrimination and remaining duties

Guard removal loses writer waits at923/368. Removing per-row consent refresh changes row2 from pre-preparation suppression to sending/refusal. For authority refresh, assert refusal phase/reader observations: admission/ack readers can mask one removed Python check; zero calls alone is insufficient. IDs/attempts/admissions/call history discriminate requeue/resend.

Public loops use disclosed timing. Manual begin_guard/_move_cursor/_prepared/ack proves only that protocol. Natural notice-source deadlock feasibility, sender-victim selection, future-clock/other-notice release, other S/D1 and pool/races remain separate. All holds persist; no code edits/runtime/acquisition/Git writes/self-acceptance. Different maker/door and root follow.
