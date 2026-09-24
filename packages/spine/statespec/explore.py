"""The bounded explicit-state checker — TLC's own method at our scale (D-079).

BFS from INITIAL over every enumerated action; every reachable state is
asserted against the invariants (the law as predicates) and the commutation
obligations (§5.9's STATE-DIMENSION LAW: the overlay engaging must not halt
or corrupt base-flow transitions, and vice versa — AC-15's co-gate carries
this). Zero violations or a red exit; the counts are printed so the gate's
output is evidence, not a bare green.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from .model import (
    INITIAL,
    OVERLAY_LIVE,
    REOPENABLE,
    TERMINALS,
    Action,
    Base,
    CardState,
    Overlay,
    Protect,
    Resolve,
    actions,
    live_notice,
    obligations_met,
)

# ── the invariants: the law as predicates over every reachable state ─────────


def inv_discharge_law(s: CardState) -> bool:
    """I1 (FX-1): protect_complete ⇒ every ratified audience served|discharged.
    An audience seated after completion (a confession's, `impact_expanded`)
    reopens the track to guiding in the same move, so this holds there too."""
    return s.protect is not Protect.PROTECT_COMPLETE or obligations_met(s)


def inv_overlay_blocks_terminals(s: CardState) -> bool:
    """I2 (§5.9): a live emergency overlay and a terminal base cannot coexist."""
    return s.base not in TERMINALS or s.overlay not in OVERLAY_LIVE


def inv_resolved_requires_verified(s: CardState) -> bool:
    """I3 (§5.9): the resolved path demands verified_resolved + protect terminal;
    closed_unverified never satisfies it."""
    if s.base in {Base.RESOLVED_PENDING_PROOF, Base.RESOLVED}:
        return s.resolve is Resolve.VERIFIED_RESOLVED and s.protect is Protect.PROTECT_COMPLETE
    return True


def inv_closed_unverified_honest(s: CardState) -> bool:
    """I4 (§5.9): closed_unverified is never dressed as resolved — the resolve
    track carries its own honest terminal, and the discharge law held at exit."""
    if s.base is Base.CLOSED_UNVERIFIED:
        return s.resolve is Resolve.CLOSED_UNVERIFIED and obligations_met(s)
    return True


def inv_terminals_clean(s: CardState) -> bool:
    """I5 (D-059 + X-11): every terminal holds with obligations met, no
    in-flight notice, and no open escalation task — nothing closes owing."""
    if s.base in TERMINALS:
        return obligations_met(s) and not live_notice(s) and not s.stale_pending
    return True


def inv_guiding_holds(s: CardState) -> bool:
    """I6 (§5.9, door F-3): "guiding holds while any notice is live" — a live
    notice and a completed protect track cannot coexist in ACTIVE. The
    confession's notice is approvable only because `impact_expanded` has
    reopened the track first — `_prog` refuses it at protect_complete."""
    if s.base is Base.ACTIVE and s.protect is Protect.PROTECT_COMPLETE:
        return not live_notice(s)
    return True


def inv_prior_terminal_discipline(s: CardState) -> bool:
    """I7 (§5.9 B-8/W4A + the row's own From-column, door F-1):
    reopened_for_correction always knows its origin — one of the four
    REOPENABLE states; nothing else carries one."""
    if s.base is Base.REOPENED_FOR_CORRECTION:
        return s.prior_terminal in REOPENABLE
    return s.prior_terminal is None


INVARIANTS = [
    inv_discharge_law,
    inv_overlay_blocks_terminals,
    inv_resolved_requires_verified,
    inv_closed_unverified_honest,
    inv_terminals_clean,
    inv_guiding_holds,
    inv_prior_terminal_discipline,
]


def _terminal_committing(a: Action, s: CardState) -> bool:
    return a.guard(s) and a.effect(s).base in TERMINALS


@dataclass
class Result:
    states: int = 0
    edges: int = 0
    fired: dict[str, int] = field(default_factory=dict)
    invariant_violations: list[str] = field(default_factory=list)
    commutation_violations: list[str] = field(default_factory=list)


def explore(max_audiences: int = 1, max_notices: int = 1,
            check_commutation: bool = True) -> Result:
    acts = actions(max_audiences, max_notices)
    overlay_acts = [a for a in acts if a.overlay_axis]
    other_acts = [a for a in acts if not a.overlay_axis]
    res = Result(fired={a.name: 0 for a in acts})

    seen: set[CardState] = {INITIAL}
    q: deque[CardState] = deque([INITIAL])
    while q:
        s = q.popleft()
        res.states += 1

        for inv in INVARIANTS:
            if not inv(s):
                res.invariant_violations.append(f"{inv.__name__} at {s}")

        en = [a for a in acts if a.guard(s)]
        for a in en:
            t = a.effect(s)
            res.edges += 1
            res.fired[a.name] += 1
            if t not in seen:
                seen.add(t)
                q.append(t)

        if not check_commutation:
            continue

        # ── §5.9's STATE-DIMENSION LAW, checked as diamonds at this state ────
        en_overlay = [o for o in overlay_acts if o.guard(s)]
        en_other = [a for a in other_acts if a.guard(s)]
        for o in en_overlay:
            so = o.effect(s)
            # C1: an overlay action moves ONLY the overlay axis.
            if (so.base, so.resolve, so.protect, so.audiences, so.notices,
                    so.prior_terminal, so.stale_pending) != (
                    s.base, s.resolve, s.protect, s.audiences, s.notices,
                    s.prior_terminal, s.stale_pending):
                res.commutation_violations.append(
                    f"C1 {o.name} moved a non-overlay axis at {s}")
            for a in en_other:
                sa = a.effect(s)
                designed_block = (
                    sa.base in TERMINALS and so.overlay in OVERLAY_LIVE)
                if designed_block:
                    # C2a: the block is the overlay's DESIGNED effect — the
                    # terminal action must be disabled once the overlay is live.
                    if a.guard(so):
                        res.commutation_violations.append(
                            f"C2a {a.name} still terminal-enabled under live "
                            f"{o.name} at {s}")
                    continue
                # C2b: true diamond — both orders enabled and confluent.
                if not a.guard(so):
                    res.commutation_violations.append(
                        f"C2b {o.name} halted {a.name} at {s}")
                    continue
                if not o.guard(sa):
                    res.commutation_violations.append(
                        f"C2b' {a.name} halted {o.name} at {s}")
                    continue
                if a.effect(so) != o.effect(sa):
                    res.commutation_violations.append(
                        f"C2c {o.name}/{a.name} do not commute at {s}")

    return res


def main() -> int:
    r = explore()
    dead = sorted(n for n, k in r.fired.items() if k == 0)
    print(f"statespec: {r.states} reachable states · {r.edges} transitions · "
          f"{len(r.fired)} actions ({len(dead)} never fired)")
    ok = not r.invariant_violations and not r.commutation_violations and not dead
    for v in r.invariant_violations[:10]:
        print(f"  ✗ invariant: {v}")
    for v in r.commutation_violations[:10]:
        print(f"  ✗ commutation: {v}")
    for n in dead[:10]:
        print(f"  ✗ dead law (action never fired): {n}")
    print("statespec:", "GREEN — every reachable state lawful, every diamond commutes"
          if ok else "RED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
