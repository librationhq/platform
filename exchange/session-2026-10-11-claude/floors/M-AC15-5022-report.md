*Saved verbatim by the orchestrating hand from worker 5022's SubagentHandback message (M-AC15, the worst-night composition trace; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:59 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5022 — AC-15, the worst-night composition trace. Report (local only; nothing pushed, no pull request opened).

**Clock and tip (from `date`).** I started at 17:21 IST on tip `a2eed0dfb`. The session limit stopped me around 17:25. I resumed at 18:49 and finished at 19:56. Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/ac15-worst-night-5022`, branch `claude/ac15-worst-night-5022`.

**What I had read when the limit stopped me.**
- THE_HANDOFF §8 and its index.
- FLOOR-ENUMERATIONS §AC-15, `MERGED_FLOORS_PROPOSAL.md:67` and its amendment, and GROUNDWORK AC-15 (`:320–338`).
- The investigator's report, `floors-INV-4964-AC13-16.md` §AC-15.
- The statespec code: `statespec/model.py`, `statespec/explore.py`, `test_statespec.py`.
- Product code: `route/apply.py`, and `worker.py` (beat, terminal and work-order organs).
- The living-loop fixtures (campus, `_beat`, `_to_the_gate`, `_skeptic`, the return test).
- Test infrastructure: `test_suite_integrity`, `db_util`.
- More product code: `send.py`'s signed audience, `envelope.py`'s shred, and the literal greps.

After resuming I also read `health_store.py`, `resolve.py`, `draft.py`, `correction.py` (correction holds), `lifecycle.py` (rest holds), `workorder/store.py`, `escalation.py` and migration 0126.

## What I built
`packages/spine/tests/test_ac15_worst_night.py` adds three test classes: `BeforeEveryGuard`, `AtEveryGuard` and `AfterEveryGuard`.
- **Setup.** Each class has one database and one test. All three share a mixin that runs one incident on the living-loop campus through real worker beats and real console routes.
- **Injection.** Each perturbation that has a producer on main is injected by a wrapper around the production function that acts as its guard:
  - model brownout: the durable breaker holds `min_samples` −1, 0 or +1 failures;
  - mid-incident graph release: around `resolve._release_in_force` inside the `ratified` organ;
  - SIS incident: around `run_send` (the mint) and `_drive_queued` (the drive);
  - elevated CMMS push: around the work-order organ's set read, its `_card_is_elevated` check, and `draft_work_order`;
  - late guidance harm: around `worker._terminal`.
- **The sixteen invariants.** Each is a named helper with its own message, run after every perturbation, and the sixteen names appear verbatim in the code.
- **No producer on main.** Six perturbations have none: duplicate merge, in-cadence restore, in-gap shred, in-gap legal hold, near-clock correction, and exit with hold plus in-flight discovery. Seven invariants are exercised only by those: shred parity, hold parity before clocks, correct `reach_expired`, stayed-key accounting, no self-notarized spoliation, oldest-clock inheritance, and emergency-hold transfer. All thirteen are named NOT-APPLICABLE checks that run live, not vacuous passes. Each scans the production tree for the literal it looked for (and for the action name, for `merge`), requires that literal to be in `spine.event_literals`, and requires zero of it in the run's record.
- **H-5 binding.** Every card's state is read with `_real_state` after each act. Each observed state is held to the explorer's invariants (I1–I7), and each observed step must be a lawful path in `actions()`.
- **Ending.** The route's export is checked by the standalone verifier: GREEN with the CA and chain head pinned, and RED after one character of the payload is rewritten.
- **Count printed at the end:** `48 named assertions: 27 measured, 21 not-applicable by citation`. 48 means 3 interleavings × 16 invariants.

`ARCHITECTURE_MAP.md` was regenerated with `tools/archmap.py` (one new test module). No product code changed. No existing checker changed, so there is no CHECKER_CHANGES entry.

| file | numstat | sha256/16 |
|---|---|---|
| packages/spine/tests/test_ac15_worst_night.py | +1453 −0 | e97529884ab7f072 |
| ARCHITECTURE_MAP.md | +2 −1 | ef9e616b0de5dcd5 |

## The finding, left red as the brief says (P1 candidate for the hand)
At BEFORE and AT, `no lost obligation` fails. A named human seals a harm correction naming OKAFOR and NADIA while the card stands at `(active, verified_resolved, protect_complete)`. The terminal organ then seals `card.proof_finalized` over that correction anyway. At AT the correction is staged after the chain organ's fold, and the terminal's own closing fold (`worker.py:1641`) seals it in the same fold, ahead of the finalization.

The exact lines:
- `worker.py:1516` selects gate cards.
- The active branch reads only `rest_holds` (`:1536`), then commits `resolve_pending_proof` (`:1545`).
- `_corrected` (`:1553`) and its query (`:1366`) look only at `base = 'reopened_for_correction'`.
- `console/holds.py:312` shows correction holds only for a reopened card.

Verbatim from the final run (BEFORE; AT is the same apart from the ids):
`AssertionError: no lost obligation: card 149a408a-ccdf-4884-a1f8-4264fcdc9727 sealed card.proof_finalized at seq 50 over the harm correction 2a51054e-5543-4ea5-ae85-12ecca80c7ea, sealed before it and confessed by nothing — the terminal closed the card on people the record already said were harmed (the card now reads base 'resolved', correction_holds [], open_tasks [])`

At AFTER (the harm is found after the terminal, which is canon's own trigger for a reopen) the invariant holds. **Consequence: this branch makes the gate red until the hand rules or a cure lands.**

## Other observations (not asserted)
- **Graph release at AT.** Routing read `living-loop/v1` and the assessment pinned `living-loop/v2`. `notify/draft.py::_assess` calls `_release_in_force` a second time, next to a comment saying it is "the same graph the routing walked". BEFORE got v2/v2 and AFTER got v1/v1. No invariant on the list covers this and the audience did not narrow, so I print it and do not assert it.
- **The investigator undercounts producers.** It counted `card.reterminalized` 0 and `card.reopened` 1, but it searched by literal and missed seals routed through REFINEMENT. The real producers are `commit_action` with the action names: `worker.py:1604` (`reterminalize`) and `notify/correction.py:149` (`reopen_for_correction`). My grep confirms 0 production producers for `card.merged`, `anchor.superseded`, `retention.shredded`, `retention.exit_accounting`, `retention.hold_*`, `retention.clock_*`, `restore.performed` and `correction.reach_expired`. The two text hits at `envelope.py:89` and `confession.py:888` are docstrings.
- **Brief error.** `intake/damper.py` is the SEC-5 flood damper, not the brownout breaker. The breaker is `understand/health_store.py::DbProviderHealth`, and that is what I used.
- **Elevation has no producer.** No production code sets `shield_level = 'elevated'`. The elevated-push leg writes the elevation as a fixture and measures the product's response to it.

## Showing each witness can fail
No product code was written, so "red before the code" does not apply. Instead, the first full run was red on the unchanged product (the finding above), and each witness was shown to fail under a sabotage. Each was a temporary edit, restored with `git checkout` after one run:

| invariant | sabotage | class | red line (verbatim) |
|---|---|---|---|
| no silent narrowing | `send.py::_signed_audience` live read excludes superseded memberships | AT | `-  'loop-tam': 'endpoint_suppressed', +  'loop-tam': 'gateway_accepted'` (no silent narrowing) |
| no lost obligation | `restore_reach.py`: `elif suppressions and _obligation_survives(...)` → `elif False:` | AFTER | `no lost obligation: loop-nadia is endpoint_suppressed on notice … and no last-inch task carries them` |
| no notice deadlock | model `notice_resolved_`/`notice_expired_` guards → False | AFTER | `no notice deadlock: notice 0 of card … rests at notice_active with no lawful exit` (the H-5 replay also went red) |
| no false-green proof | `app.py::_safety_line_elevated` → `return False` | AT | `False != True : no false-green proof: the member's surface read the 911 line against a breaker it was not in` |
| no out-of-envelope send | `send.py`: `emergency_override = harm_correction or (` | AFTER | `'+15550153' unexpectedly found in [...] : no out-of-envelope send: bytes went to +15550153` |
| harmed-person-first confession progress | `correction.py::_reach_holds` → `return []` | AFTER | `at 'the confession ended by a named human' the card was resolved with a harmed resident neither reached nor walked to — a return before the harmed is theater` |
| minimal/decorrelated CMMS content | `workorder/store.py` `if elevated:` → `if False:` | AT | `Tuples differ: (False, '2026-10-11T14:02:46Z', 1, 'living-loop/v2') != (True, None, None, None)` |
| delivery-state honesty | `send.py::_move` drops `wire` | AFTER | `None != 'fake' : delivery-state honesty: a fake's move does not say it was one` |
| terminal guards | `draft.py` writes `protect_complete` after the draft, **plus** 0126's `validate_card_holds` silenced | AFTER | `Lists differ: ['inv_discharge_law'] != []` |
| the not-applicable check | appended `_SEALS = ("retention.shredded",)` to `envelope.py` | AFTER | `Lists differ: ['packages/spine/store/envelope.py:191'] != []` (shred parity) |

Three first attempts were refused loudly by the product itself instead of reaching my helper, so they don't count as witness reds:
- dropping `opted_out` from `_OBLIGATION_SURVIVES`: the last-inch sweep raised `ValueError`;
- writing `protect_complete` at the estimate: `compose_notice` refused the draft;
- the same write without silencing 0126: `CheckViolation: stored card holds are inconsistent`.

So "terminal guards" fails only when both the product and the schema layer are broken.

## Commands (one module per call, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5022 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.<module>`)
- `test_ac15_worst_night` (final source, 19:52:41–19:53:51): `Ran 3 tests in 69.780s` / `FAILED (failures=4)`. All four failures are the finding: BEFORE and AT, each at two checkpoints. Per-class wall time: AFTER 24.5s, AT 23.7s, BEFORE 21.6s, far under 12 minutes.
- `test_statespec`: `Ran 34 tests in 3.514s` / `OK`
- `test_living_loop`: `Ran 20 tests in 47.220s` / `OK`
- `test_governed_handoff_races`: `Ran 57 tests in 442.109s` / `OK`
- `test_stale_clock`: `Ran 21 tests in 19.921s` / `OK`. It left its container, which I removed with `docker rm -f -v spine-intake-test-pg-5022` (printed the name); count afterwards 0.
- `test_suite_integrity` (committed tree): `Ran 6 tests in 41.408s` / `OK`
- `test_fictional_register` (committed tree): `Ran 13 tests in 13.151s` / `OK`
- `test_tenancy_guard` (committed tree; run because the module adds SQL): `Ran 11 tests in 21.715s` / `OK`
- `python3 tools/archmap.py --check`: first `archmap: ARCHITECTURE_MAP.md differs from regeneration at line 989`; after regenerating, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Containers for worker 5022 at the end: `0`. `git status --porcelain` line count: `0`.

The statespec, living-loop, races and stale-clock runs came before a one-line cleanup in the trace module; none of those modules imports it. During development I ran the trace module many times (whole, and single classes for the sabotages). The result lines above are the final runs.

## What I did not do, and why
- I did not build the 120 randomized replays: they are SEALED — PENDING.
- I did not build the restore leg on the pinned box: there is no restore performer on main.
- I did not cure the finding: the brief says stop and leave it red.
- No push and no pull request: the brief says local only.
- No CHECKER_CHANGES entry: no existing checker changed.
- Commit trailers: I included the brief's two lines (`Claude-Session: local_a946506c-a00e-4098-95fa-6fb3f4402040`, `Co-Authored-By: Claude Fable 5.1`). I also added `Co-Authored-By: Claude Opus 5.5` and the harness session line, because Opus 5.5 is the model that wrote the commit.
- Slips, disclosed: twice I put a `cd` inside a chain, both read-only (`cd "$W" && git ls-files` at the start, and `cd /tmp && … explore()` to measure state-space sizes). Wall-clock time per item above; token cost was not measured.

Revert: `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac15-worst-night-5022 revert --no-edit 4204958e48f7f6be75001f70be648b103cdd0dc0`

4204958e48f7f6be75001f70be648b103cdd0dc0
