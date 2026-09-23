# Stored approval isolation — recovery v3, 2026-09-15

T0 / off-cliff, exchange candidate only. Root made this four-source successor. It is not applied to product files and has no independent approval yet. Full dispatch remains refused on the separate wire/event boundary; no migration, provider, full oracle, AC-2/AC-10, current numbering, or parked-package qualification is claimed.

The exact v2 reviewer counterexample is now refused per notice: a persisted approval missing `link_rule` no longer stops independent queued work, receipt reconciliation or recovery-debt inspection. Valid artifact hashing retains the predecessor encoding. Unrelated engine and database exceptions still propagate.

## Change and scope

- `compose.py` adds `InvalidApprovalArtifact`, a ValueError subtype for explicitly unprocessable stored hash inputs and correction-origin shapes. All13 existing hash fields must be present; the four fields that the existing encoder directly encodes must be strings. The legacy hash function itself is unchanged, including historical NULL and extra-key behavior. No new hash version or stricter numeric/JSON encoding is introduced. Exceptions from the hash engine do not acquire this subtype.
- `send.py` converts only that subtype into the existing per-notice `ApprovalRecordRefused`. It checks the signed snapshot's UUID shape before handing it to PostgreSQL. The shared drive now performs its connection-contract check and stored-artifact validation before the same public hold-epoch check. Resume/release reach that check through the drive, and initial sending also gets the check before delivery mutation or I/O. No epoch check is skipped. Invalid-record refusal now precedes epoch refusal for a record invalid on both grounds; it preserves queued history and emits no invented event. Actual valid-record epoch refusals retain their existing consumer and proof behavior.
- `test_dispatch_record_isolation.py` carries the exact unchanged reviewer missing-link method, real persisted malformed-record cases, a historical hash vector, and narrow exception-propagation checks. It imports fixture modules, not TestCase classes.
- One preexisting regression selects its subject notice's result by ID instead of assuming it is first in a batch containing retained earlier refusals. Its engine/SQL error and unchanged-record assertions remain intact. Other24 methods and all fixture helpers in that class are unchanged.

`run_send`, `_activate`, `_begin_delivery`, `_move`, dispatch.py, worker.py and the actual adapter loop after content validation retain their predecessor ASTs. The proposed larger wire/transport protocol is not implemented here. An arbitrary malformed snapshot remains outside this narrow cure if another path reaches it before this drive; this packet establishes the measured queued recovery path, not every initial preparation or artifact consumer.

New internal diagnostics are candidates for the selected D10 routine validation boundary: missing hash inputs; invalid text hash inputs; and an approved snapshot identity that is not a UUID. They carry no supplied field values and authorize no send. Independent reviewers must assess classification and truth; this does not enact D10 or ratify consequential copy.

## Actual verification

| Capture | Actual result | What it establishes |
|---|---|---|
| baseline01 | 2 failures,0 errors;283 unchanged inputs | Earlier invalid text is encountered on both methods. The second method is not an isolated missing-link observation in this run. |
| baseline02 | 1 failure,0 errors;283 unchanged inputs | Exact reviewer method alone: two actual `KeyError: link_rule` worker failures, no independent debt calls; direct receipt recovery succeeds. |
| candidate01 | 25 methods:22 pass,2 fail,1 error;286 unchanged inputs | Preserved first attempt. Invalid snapshot text reaches the old epoch query before validation; a prior regression also assumes its subject is the first result despite retained refused records. The later method encounters the earlier invalid snapshot. |
| candidate02 | **25 methods pass,0 failures/errors/skips;287 unchanged inputs** |20 maintained compatibility methods plus5 new methods on the final candidate. Missing-link recovery acknowledges the independent receipt on both beats, invokes debt twice, makes no extra call and preserves the refused record. Five other persisted malformed shapes remain refused while a later queued neighbor sends once and is acknowledged after actual fold. |

The three unit methods include29 field-shape subtests and an exact historical digest `70e59a7ee9b98348429d6d0af5d49b762bb48b0c0f491d0dd6224c0deebfd219`. The null-encoding vector is synthetic compatibility evidence, not a claim of a previously signed production record. `historical-vector.json` binds the actual predecessor hash implementation used to derive it.

The final25 are a finite selected set, not every test in the parent or the full oracle. Actual PostgreSQL schedules retain the earlier activation-after-lock-wait cure, ordinary freeze/STOP/emergency/harm-correction behavior, signed/tampered wire text, pending/sending/ambiguous receipt refusal, real quarantine and late callback behavior. Engine ValueError/KeyError/RuntimeError unit controls and actual DivisionByZero propagation do not prove every engine failure class.

Each run uses Python3.12.14, the existing pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, exclusive worker4316/loopback9817,1GiB/2CPU/256PIDs, no pull and label-checked cleanup. Every owned fixture was removed. Only fictional data and local fake adapters were used. The runtime resolves historical migration124 from its preserved alias, with candidate Python precedence. This is the historical128 composition, not a gapless current migration application.

The first three captures preserve the actual runner. Their earlier run_env was reconstructed by reversing the single later override-list edit, then checked against each capture's recorded input hash; `run-env-used.py` is an exact reconstruction, not a claim that it was copied before execution. Actual candidate source snapshots, failures, results and input manifests remain intact.

## Frozen subject and next act

Source manifest: `1ac241aeb7e1f1386e4e3918cb5fbb77a1f53e25e12660288ab3dd93e17c91a8`.
Four-source delta: `cd091aa18bdee87a138bc333849cbe90db92d96726f2c2351008684c15f817fb`.
Cumulative62-source patch: `deb62ecf6e2296fe10d3a97f68b1eb4a6c9202429605ddc24603330f2a3eb71c`.

The freeze script verifies all61 parent sources, reverses the parent's exact cumulative patch to recorded originals, and reconstructs the final62 from both patches without fuzz or offsets.58 targets are inherited unchanged; four are owned here, including one new file. `verification.json` records AST scope and bindings. This is finite patch evidence, not application to the checkout.

Next: two maker-distinct independent reviews of this exact delta, including the original counterexample, exception classification, retained epoch checks, hash compatibility, actual next-notice/receipt recovery, ordinary test discovery and diagnostic truth. Their own probes must keep fixture or engine errors distinct from runtime defects. The original v2 refusal and strict wire/event P0 remain on the record; this packet cannot override either by narrative.
