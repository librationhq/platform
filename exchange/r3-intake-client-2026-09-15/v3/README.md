# Intake client v3: recover a stalled confirmation

T0/off-cliff, exchange-only. This follows frozen v2 without altering its files,
reports or remaining independent review. No product/canon/Git change occurred.
The page bytes are identical to v2. Only the submission owner and ordinary tests
change in this increment; the cumulative candidate still has three targets.

The v2 owner stays sending indefinitely if headers or response parsing never
settle. The user cannot retry that same submission. v3 races the complete
transport-and-validated-body operation against a30-second browser timer. Timeout
makes receipt uncertain, retains the exact body/request ID, and aborts the old
transport signal. A deliberate retry uses a fresh signal and the same request.
An old completion can settle only its already-finished race; it cannot change
newer state. Completion and failures clear the timer. No automatic resubmission,
new request ID, new contact or claim of server rollback is introduced.

Thirty seconds is an internal browser confirmation-wait choice. It does not set
an emergency/operator response deadline or model threshold. Event-loop suspension
and browser background throttling can delay timer execution; this is not a hard
wall-clock guarantee. A browser abort does not prove server cancellation. The
existing uncertainty wording continues to say the report may already be received.

Two new root regressions cover never-settling transport, exact retry identity,
abort signals and a late older response, plus never-settling JSON parsing and
late-body isolation/timer cleanup. The existing14 tests are preserved; only the
afterEach gains restoration of real timers for the new fake-clock fixtures.
Baseline01 with the v2 runtime passes14/fails2. Candidate01 passes16/fails0, with
finite TypeScript0; test process1.467s,Vitest1.11s,types0.936s. Each run's six
source/config bindings remain unchanged. Both patches reconstruct exactly with
fuzz0. The two new methods use fake time; no30-second real-browser measurement is
claimed. No independent review or backend integration follows from root's checks.

The complete v2 receipt-validation/focus cure, prior refusals and all v1/v2
scope limits remain. Optional request echo, reload/tab-close recovery and future
campus/session scope invalidation are not newly qualified. Wording is unchanged;
affirmative/help/responsibility and new-submission consequences remain reserved.
Actual receipt persistence, role/protection, browser/AT, layout/language and full
R3/handoff qualifications remain owed. No protected full oracle, provider,
account, deployment, parked-package action or broadened authority is claimed.

Use the existing cached Node/dependency tools with local copies/config/cache.
The dependency symlink is not a read-only enforcement mechanism. Full dependency
tree integrity is not measured. The original correction remains controlling.
Independent reviewers must examine the cumulative candidate and this timeout
behavior before it is accepted for future client/API composition.
