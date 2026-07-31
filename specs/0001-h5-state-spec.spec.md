# 0001 — the H-5 executable card-state spec

Tier: T1        Cliffs touched: none (it MODELS the machinery that will carry
cliff acts; it sends nothing, stores no person-data, deploys nothing)
Owner: founder approves at the gate; the accountable hand builds (G-4, D-079)

Outcome: ARCHITECTURE §5.9's card tuple — base × resolve × protect × overlay
× escalation, with the notice sub-object — exists as ONE machine-checkable
transition model (`packages/spine/statespec/`): every §5.9 row a guarded
action citing its source, a bounded explicit-state checker proving the
invariants over EVERY reachable state, the overlay/base commutation
obligations checked as diamonds, the authoritative transition table
GENERATED from the model (prose defers to it), and the H-5 refinement map
binding each action to the §5.7 proof-log events migration zero implements.
The runtime orchestrator will import these axes and guards — the spec IS the
code's skeleton, so it cannot drift from what it governs.

Out of scope (staged, each to its own slice): the delivery-projection,
CMMS-projection, and handoff-retry sub-machines' INTERNALS (they enter here
as events at their named §5.9 transitions; their full sub-machines model at
their build slices with §5.6/§5.3 read deep); timers/clocks as real time
(the escalation axis models task-pending, not durations); persistence
(G-5); liveness/temporal properties (the D-079 tripwire names the
TLA-family escalation path if AC-15's gate needs them); the audience-delta
machinery (§5.5's ratified removals with restore-reach tasks,
`impact.reassessed{delta}`, the reopened-state `impact.expanded`) — until
modeled, a MODEL BOUND keeps every notice's audience ref valid (door F-6);
multi-card machinery (merge-transfer to a survivor, clock inheritance) —
merge is modeled as terminal-with-clean-obligations, and reopening a merged
card happens through its survivor (§5.9's From-column, door F-1).

Declared interpretations (disclosed, not §5.9 letter — door F-5): an OPEN
escalation task (`stale_pending`) holds the terminal gate and the
pending-proof edge — stronger than X-10's "no state change" row alone; the
reading is that a card must not close while its liveness clock is being
answered. Ruled here as the model's law; an ARCH note conforms the prose at
the next canon touch or the founder rules otherwise.

Acceptance criteria (each maps 1:1 to an oracle check in
`packages/spine/tests/test_statespec.py`, wired into §22 GATES as
`spine-statespec`):
- AC-a: zero invariant violations over the full reachable space
  (discharge law · overlay-blocks-terminals · resolved-requires-verified ·
  closed_unverified honesty · terminals-clean · prior-terminal discipline)
  → TestExhaustiveModelCheck.test_no_invariant_violations
- AC-b: zero commutation violations — overlay actions move only their axis;
  every overlay/base diamond commutes or is the DESIGNED terminal block
  → test_no_commutation_violations
- AC-c: no dead law — every enumerated action fires somewhere reachable
  → test_no_dead_law
- AC-d: the walking-skeleton path walks end to end to sealed `resolved`
  → TestWalkingSkeletonPath.test_happy_path
- AC-e: FX-1 pinned — draft disposal never completes protect; the
  named-human discharge seal does; work_done alone never reaches resolved
  → TestDischargeLaw (4 cases)
- AC-f: the emergency hold blocks every terminal until confirmed, then
  releases → TestOverlayHold (2 cases)
- AC-g: D-059 — late not-campus and merge blocked while any obligation
  lives → TestLateNotCampusGuard
- AC-h: the correction cycle reopens, corrects on the frozen audience,
  re-terminalizes to origin → TestCorrectionCycle
- AC-i: the escalation axis moves nothing else and holds the terminal gate
  → TestEscalationAxis
- AC-j: the refinement map is total over all actions at deep bounds
  → TestRefinementMap
- AC-k: the generated table matches the model byte-for-byte
  → TestGeneratedTable

Done = every AC has a passing oracle check AND the full oracle is green AND
the diff passed its fresh maker≠checker review (v1.20's governed door).
