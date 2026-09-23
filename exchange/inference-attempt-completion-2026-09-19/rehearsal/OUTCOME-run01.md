# Independent saved-outcome audit — completion run01

Reviewer `/root/retention_schedule_review`, 2026-09-19. T0/off-cliff audit; I
made none of these completion subjects, tests or launchers. I read the saved
parent/child results and complete test transcript, inspected selected timeout
control flow, and used only standard-library file/hash/AST checks. No rerun,
target import, database, provider or network action occurred.

**Actual result: RED, thirteen methods entered, twelve passed and one failed.**
There were no errors, skips, expected failures or unexpected successes. The
thirteen recorded identities exactly equal the enabled selection. The failure
was `test_timeout_snapshot_cannot_acquire_late_identity_or_usage`, at its first
cause assertion: actual `first_progress`, expected `hard_timeout`. Its following
late identity/usage snapshot assertions were not reached. TearDown released and
joined its fictional thread; cleanup is not evidence for those missed assertions.

The selected `_wait_alive` uses a 6.0-second first-progress budget and a
30.0-second hard cap. This case supplies a past start and keeps the call pending
behind a barrier without reporting progress. The earlier liveness deadline
therefore determines `first_progress`; that is the existing implementation's
intended branch. The separate already-completed late sibling exercises the
ready-completion/hard-cap branch and passed. The observed failure supports a
narrow test-expectation correction, not a product deadline change. A successor
run must still execute and pass the previously unreached snapshot assertions.

| Saved input/output | SHA-256 |
| --- | --- |
| Enabled runner | `7a5c20aafb2601e32b98937592c2067550ddaeadee9b4192c8c48893286e1a93` |
| Enabled selection | `7111a3b5c2e6691051f8a223ff06ba0dfbe9485110b215261a14b5681156b6e5` |
| Parent results | `3e0c91fcaea8cd51f2a0931a2f4b09bfcb3918e18b6495c1412b3e63cf38587d` |
| Child results | `696bdda7465e6e93c4000a1bb6950a81df6f975b752c41e844914264f533ccf7` |
| Test transcript | `41ad7bef79223bda8ef02aeb9083128b1dc07546f438e3e5392371643b7e28f2` |

Both stdout and stderr are empty, SHA-256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
The parent's recorded lengths/digests match the actual four saved child/output
files. The test transcript reports 0.006 seconds; child elapsed 1.179 seconds,
parent 1.604 seconds. Parent return code is 1, child spawned and reaped, no timeout
or interruption, no bytecode cache created. No database/container was part of
this instrument, so no database cleanup claim is applicable.

The seventeen selected whole-module origins (four empty initializers) match the
actual child origin paths and hashes within 395 total recorded origins. I
independently rehashed all 356 observed runtime files without mismatch. The
fourteen before-subject and fifteen after-test hashed native images match their
saved digests; the added image is the selected Pydantic core. Two host-trusted
system images are separately recorded before and after, with macOS product/kernel
identity revalidated; these are not standalone file-hash or general sandbox claims.

The saved records show empty audit refusals, forbidden-driver calls, live-thread,
startup-module, input and runtime drift lists; profiling boundaries remained
installed through the tests. Parent and child both honestly retain `passed=false`.
These finite observations do not establish whole-pipeline persistence, queue or
late-observation consumers, durable attempts/health, provider qualification or
production current-use. Preserve run01 as failed evidence. Next: independent
narrow successor readiness, then root-owned execution if its prerequisites hold.
