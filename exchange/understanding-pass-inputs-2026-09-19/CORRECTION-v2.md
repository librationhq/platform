# Typed taxonomy unavailability

2026-09-19. T0/off-cliff successor preparation for the same prospective T2
capture change. Preserve candidate01, its eight tests/preparation and the
disabled root-authored launcher unchanged. This file supersedes only their
expected-taxonomy-error typing and selected test inventory; no execution or
pass is claimed.

Root and the independent source reviewer found that the actual taxonomy
reader raises ordinary `ValueError` for unknown, wrong-kind, empty or
over-bound releases. Candidate01 allowed that error to escape the capture's
typed unavailable boundary. The new retained-pass caller needs to distinguish
controlled unavailable input (which can honestly create an unavailable start)
from a failed database transaction (which must unwind and cannot claim a start).

`candidate02/prompts.py` changes only the `load_release` call at the end of
`capture_pass_inputs`: catch `ValueError` immediately around that call and raise
the existing value-free `PassInputsUnavailable` with context suppressed.
Psycopg/database exceptions are not caught by this branch. No broad catch,
empty vocabulary, invented source metadata, prompt wording, lock, privilege,
renderer behavior or policy is added. The whole unchanged selected taxonomy
module remains `candidate01/taxonomy.py`.

`tests/test_pass_inputs_v2.py` preserves the original eight methods and helpers
byte-for-byte, adding two exact method identities. One drives the actual capture
against genuinely missing, wrong-kind, empty and 4097-leaf fictional releases;
it expects the typed value-free refusal and a usable outer owner afterward.
The other captures one report plus 511 actual associated DEK witnesses at the
512-source boundary, then adds a real 512th DEK and requires refusal at 513
total sources. It does not alter resource constants or delete witnesses. Receipt
IDs remain null in these direct-report fixtures; the cumulative report/DEK
case does not claim actual receipt-transfer qualification. Database failure
non-translation is a narrow source property here, not an executed fault result.

`tests/PREPARATION-v2.json` selects the same ten whole modules/three real empty
initializers, 134 SQL applications, runtime and loopback 9868 credentials, with
only the complete prompts and test module replaced. It binds the frozen
predecessors and exact two patches. Ten actual method definitions are prepared,
not passed. Root owns the launcher successor after independent source review;
the original rehearsal selection must not be silently repointed.
