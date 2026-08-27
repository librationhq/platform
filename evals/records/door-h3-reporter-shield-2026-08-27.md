# DOOR — H3: the reporter-shield ledger gate (the reckoning's HIGH, closed)

**Date:** 2026-08-27 · **Base:** main `9a5077b` (post-D-141) · **Change:** 6 files, +90/-85.

## The finding (the reckoning, HIGH · class C, the vulnerable person)
`GET /api/console/cards/{card_id}/ledger` was UNGATED and ran as `_conn()` (superuser), serving `report.received`'s `actor_ref` — the reporter's own contact — to any cookieless caller. Two hops from the open queue to a phone number. A breach of E5.3 floor 2 (reporter identity is never exposed to accused parties, vendors, or recipients).

## The founder ruling (council, 2026-08-27)
"Gate the ledger only" — extending the R3/C2-3 precedent that gated the export route (the code EXPLICITLY reserved this as his ruling: the pin test said "on the founder's plate… not this module's to take. The day it changes this test is the event"). The queue stays open (it serves only `card_id` via `console.queue`, a projection with no `actor_ref`).

## The fix
- `console_api.py` — `console_card_ledger` gains `operator: WitnessedOperator = Depends(require_operator)`, matching the export/escalations/quarantine routes.
- `test_console_ledger.py` — the pin `..._SERVES_A_PERSONS_REF_WITH_NO_SESSION_TODAY` flipped to its 401 twin `..._REFUSES_without_a_session_and_NAMES_NOBODY` (cookieless → 401, "no witnessed session", names nobody; queue control unchanged).
- Retired the now-false "ledger is open" posture claim in four records: `session.py` docstring, `test_session.py` posture test (ledger moved to the gated group beside `/escalations`), `console/escalation_read.py`, `design/console/DESIGN.md §A26`.
- `test_living_loop`'s 7 ledger reads were already authenticated — unaffected.

## DOOR — VERDICT: CONFIRM (no blocking findings)
Independent adversarial review (read the diff + tree, ran 45 tests green, 24 tool calls). Verified: the gate matches the sibling gated routes and `require_operator` binds no body param a forgery could use; the flipped pin is a real RED-first witness (reverting the gate flips 401→200 and fails it); the "refuses everyone" failure mode is caught by `test_both_card_ROUTES` (signs in, expects 404 not 401); no legitimate caller broke; the queue correctly stays open (its projection serves no `actor_ref`; the only other open reads — notices, send-posture — carry no reporter contact); the 401 fails closed and names nobody; the old pin name is gone tree-wide. Four NON-BLOCKING record-drift findings:
- **F1** (`test_console_ledger.py:413`): `test_both_card_ROUTES` docstring still said "the ledger is unauthenticated" — the exact claim the fix retires, in its own test file.
- **F2** (`test_console_ledger.py:74`): the `REPORTER` constant comment said "what the open ledger route hands back today" (present tense, now false).
- **F3** (`design/console/DESIGN.md:919`): the measurement cell kept present tense without the "as it stood at 4d41ebc" reframing `session.py` gave the identical measurement.
- **F4** (`fix_plan.md:1444`): a dated WAVE-2 journal entry describes the leak present-tense — out of scope; `fix_plan.md` is append-only dated history and the restore point, not edited retroactively.

## CURES (F1, F2, F3 applied; F4 left as dated history)
Applied the door's own recommended one-line sweeps — F1: both routes stated gated; F2: the constant comment reframed to "served to a witnessed seat, refused to a cookieless one since 2026-08-27"; F3: DESIGN.md's measurement to past-tense/dated matching session.py. All pure prose (comment/docstring/doc), zero behavior change. Self-verified: `test_console_ledger` + `test_console_design` (the doc-pin suite) green (26 tests). No separate micro-door for pure-prose cures the door itself recommended — proportionate; recorded here for transparency. F4 left as-is (append-only dated record; the reckoning banner supersedes it).

**VERDICT CONFIRM. The reporter-shield leak is closed at the seat; a witnessed operator still reads the record; the queue stays open by declared posture.**
