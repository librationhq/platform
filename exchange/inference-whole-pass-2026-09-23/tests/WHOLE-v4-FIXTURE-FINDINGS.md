# Saved whole-v4: fixture investigation and narrow successor proposal

Maker investigation, 2026-09-23; static/read-only on the executed selection.
This is not the independent outcome audit. No target import, SQL, test, Docker,
Git or product-source change was performed. The executed v2 tests, source-v6
and saved whole-rehearsal-v4/run01 evidence remain intact.

## Observed failures and scope

`whole-rehearsal-v4/run01/tests.txt` records 28 methods in 249.691 seconds,
9 failure entries and 13 error entries. All six root cleanup methods passed.
The method body count is not a count of completed subcases. Twelve errors are
subsequent address-in-use cascades: four changed-source modes, three original
final-observation modes, and five diagnostic modes. Their intended assertions
were not reached. The remaining error is the first changed-source report mode's
actual `PassBasisUnavailable`, which the root is investigating separately.

## Peer lifetime: established test defect

`test_whole_pass_v2.py` registers peers for method-level cleanup at lines 72–73.
Eight pass-bearing subtest loops close peers only on their successful tails.
When a subtest fails, unittest records and suppresses that failure, allowing the
next subtest to start before method-level cleanup. The old loopback listener is
still bound. `finish_peer` also asserts the peer's error list before removing
an already closed peer, while `close_peers` stops at its first failing assertion.
That combination conceals later subcase coverage; it does not establish a
product connection leak. Saved child evidence reports no surviving threads at
the final cleanup boundary.

Proposed preserved successor: use an explicit `peer_scope` alongside each of
the eight pass-bearing subtest contexts. It records peer object identities on
entry and finally closes only newly created peers/relays. Use `ExitStack`
callbacks so every owned sibling gets a close attempt even when one close or
error assertion fails; preserve visible exception chaining. The same finite
multi-close helper serves method-level cleanup. After a successful actual
close, remove the peer before checking its recorded errors; a failed actual
close remains owned for final cleanup. Do not suppress peer errors, increase
socket bounds, invent a successful cleanup result, or close an outer peer in
the inner DAG-negative subtests. Existing explicit early relay closure in the
continuing-read-failure case remains an actual test action.

## Invalid-output completion: established stale assertion

The first diagnostic case reached `test_whole_pass_v2.py:1483` with the expected
`invalid_output` terminal and `graph_release_mismatch` diagnostic, then failed
solely because the test expected `receipt.completion is None`. The selected
`candidate06/composition.py` intentionally creates an owned completion whenever
it has a prompt and no earlier timeout decision. `candidate01/completion.py`
`own_stage_completion` strips output to `output_kind='invalid'` and
`output_bytes=None` for every non-usable outcome. Its `decode` refuses those
bytes. `candidate06/acceptance.py:_usable` requires a qualified positive/valid
decline with output bytes; the public acceptance owner translates that refusal
to `StageAcceptanceUnavailable(reason='binding_unavailable')`. An ownership
object is therefore not an accepted-use grant.

Replace only the stale absence assertion with stronger source-contract
checks: exact owned completion identity/facts, invalid kind, absent bytes,
decode refusal, and a real original-ID acceptance attempt that returns the
named binding refusal. Require the persisted result to remain nonpositive and
the exact terminal/run/event/health histories unchanged. Preserve all existing
hostile-content absence checks, wrong-stage SQL diagnostic rejection, exact
terminal retry, changed-diagnostic refusal and six diagnostic cases. Five
later cases remain unmeasured until the corrected fixture actually runs.

## Original final observation: strongly supported transport-fixture mismatch

The first `absent` subcase had no recorded attempt, original observation,
composition DB opens, reads, writes or reconciliation cycles when it failed
at line 1276. Method cleanup then exposed the relay's recorded `ValueError`.
The class-only relay error does not identify its exact raising line.

Static selection explains an early failure: line 1219 derives the relay DSN
by changing only the port. The inherited DSN specifies no SSL/GSS mode, whereas
`WholePassRelay.handle` accepts only a plaintext PostgreSQL v3 startup body
(196608), refusing negotiation requests with `ValueError`. The passing ordered
predecessor explicitly uses `sslmode='disable', gssencmode='disable'` for this
same private loopback relay. Its settings were omitted in the whole fixture.

Proposed correction: add those two explicit settings only to the disposable
loopback relay DSN. Preserve the ordinary direct database DSN, every exact
attempt/terminal/observation identity check, actual COMMIT/idle-Z interception,
one-drop limit and all socket/count/time bounds. This is a preparation cure for
the identified mismatch, not proof that it is the only relay defect. Saved
evidence cannot yet establish the watchdog, absent-final, lost-acknowledgment,
continuing-failure or same-UUID recovery claims. Any later relay failure still
fails visibly and must be diagnosed rather than admitted as expected behavior.

## Review boundary

The root separately owns the happy-path landing-time assertions, supersession,
qualification effect and changed-source findings. This proposal changes no
policy or product behavior and does not resolve those findings. Keep the same
28-method cohort and runtime/product bounds; make a preserved test successor,
exact patch and new manifest only after the root accepts these bounded changes.
The independent reviewer must assess both the changes and any actual outcome.

Additional static finding: the unreached `new_leaf_parse` branch at
`test_whole_pass_v2.py:524` repeats the same invalid-output completion-absence
expectation. It needs the same ownership/no-output distinction when the root
settles that changed-source method's expected outcome; it is not an independently
observed failure and does not expand the product correction.
