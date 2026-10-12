*Saved verbatim by the orchestrating hand from worker 4952's SubagentHandback message (round 3; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:00 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 4952, round 3: SAFE.** On tip `f60cb870`, a ghost desk now gets 409 with nothing written, the escalation comment is true, and the maker's reason for leaving placement unchecked holds up against the bytes.

The worktree showed 0 porcelain lines before and after, and HEAD did not move. Containers for 4952 at the end: `0`; `test_stale_clock` left its container running and I removed my own with `docker rm -f -v`. Scratch is deleted.

**A1, ghost desk answers 409.**
- Ghost desk → `409 "that owner is not a duty seat in the graph release in force: … Nothing was written"`. Nothing was written.
- Real desk → 200, and the notice owner is now `seat-loop-annex-desk`.
- The assign route answers a ghost seat 409 too, with its own sentence ("that assignee matches no operator seat in this campus: …"). The status matches; the sentence is the re-route's own, not the assign route's.
- `UnknownDesk` is removed from the code, the console import and the architecture map.

**A2, the escalation comment.** It now reads "An ~~OVERRIDE-routed~~ hand-PLACED card". That is true: in round 2 I drove a re-routed card keeping its sealed deadline and a hand-placed card falling to the 240-minute row.

**A3, placement left unchecked: the maker's measurement holds.**
- All six placements (`test_route:837`, `test_stale_clock:450`, `test_verification:800` and `:944`, `test_workorder:2664` and `:2763`) name `seat-locksmith-day`.
- These modules create that seat only as an operator row in `spine.operators` (e.g. `test_stale_clock:66`), and no migration mentions it. So no graph release holds it as a duty seat.
- In `test_console_text_boundary`, a helper used by `test_A1_the_CONFESSION…` creates a newer release, `u2i-graph/v1` (lines 195–205), holding only a space node. The lawful placement's `seat-facilities-oncall` exists only in migration 0032's release (line 88), so once the newer release is in force that placement would be refused. I confirmed this by reading, not by running the maker's probe.
- **Honest as stated.** Leaving placement unchecked is exactly main's behaviour, and the `ponytail:` note names the ceiling and the upgrade path.
- **Recommendation: make those fixtures lawful in a later unit, then move the check above the placement branch.** A placement also seals an owner that live notices show. In round 2 I drove `seat-loop-anywhere` and got 200.

**4. Test module assertions (AST).** 52 before, 52 after. The only change is `(422, UNKNOWN_DESK)` → `(409, UNKNOWN_DESK)`.

**5. Modules, all exit 0:**
- governed_handoff `Ran 91 tests in 609.695s OK`, run first in the background and waited for.
- route_override 3 · route 29 · stale_clock 21 · console_text_boundary 8 · tenancy_guard 11 · suite_integrity 6.
- archmap: "byte-equal to regeneration".
- All fourteen stranger pins match.

## BLOCKING
**None.**

## Advisory
- **A1.** A placement still accepts a ghost desk as its owner. Make the fixtures above lawful in a later unit, then hold placement to the same duty-seat check.
- **A2.** `test_stale_clock`'s `tearDownClass` never calls `stop_db`, so its container leaks. This is outside this unit.

## Could not verify
- The maker's probe runs (applying the check to placements). I confirmed the cause by reading the fixtures instead.
- CI runs Python 3.12; every run here was 3.14.3.
- The fork on acknowledged work (item 16) is still the founder's to decide.

SAFE
