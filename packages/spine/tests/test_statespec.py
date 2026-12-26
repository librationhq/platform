"""The H-5 state-spec suite — every law a named, failing-first case (G-4).

Landed through v1.20's governed test-growth door: append-only, maker≠checker
reviewed, each addition disclosed in its commit. stdlib unittest by design
(D-079). The suite discovers it by filename through road/suite.py.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from dataclasses import replace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.statespec.explore import INVARIANTS, explore  # noqa: E402
from packages.spine.statespec.model import (  # noqa: E402
    INITIAL,
    REFINEMENT,
    TERMINALS,
    Aud,
    Base,
    CardState,
    Notice,
    NoticeObj,
    Overlay,
    Protect,
    Resolve,
    actions,
)


def _act(acts, name):
    for a in acts:
        if a.name == name:
            return a
    raise KeyError(name)


def _walk(s, acts, *names):
    for n in names:
        a = _act(acts, n)
        assert a.guard(s), f"{n} not enabled at {s}"
        s = a.effect(s)
    return s


class TestExhaustiveModelCheck(unittest.TestCase):
    """The model checker IS the test: every reachable state lawful, every
    overlay/base diamond commutes, no dead law (AC-15's co-gate seed)."""

    @classmethod
    def setUpClass(cls):
        cls.result = explore()

    def test_no_invariant_violations(self):
        self.assertEqual(self.result.invariant_violations, [])

    def test_no_commutation_violations(self):
        self.assertEqual(self.result.commutation_violations, [])

    def test_no_dead_law(self):
        dead = sorted(n for n, k in self.result.fired.items() if k == 0)
        self.assertEqual(dead, [],
                         "a declared action never fired. Provide a reachable case "
                         "or correct the declared transition")

    def test_space_is_nontrivial(self):
        self.assertGreater(self.result.states, 1000)
        self.assertGreater(self.result.edges, self.result.states)


class TestWalkingSkeletonPath(unittest.TestCase):
    """AC-1's spine at model level: one report walks every step to sealed
    resolved — through the U pipeline, both tracks, a real dispatched notice."""

    def test_happy_path(self):
        acts = actions()
        s = _walk(
            INITIAL, acts,
            "u_pipeline_start", "pipeline_complete", "routing_success",
            "resolve_ack", "resolve_start", "resolve_work_done",
            "impact_estimated_1aud", "guide", "notice_draft_aud0",
            "notice_submit_0", "notice_approve_0", "notice_dispatch_0",
            "notice_active_0", "notice_resolved_0", "protect_complete",
            "resolve_verified", "resolve_pending_proof", "seal_proof",
        )
        self.assertIs(s.base, Base.RESOLVED)
        self.assertIs(s.resolve, Resolve.VERIFIED_RESOLVED)
        self.assertIs(s.protect, Protect.PROTECT_COMPLETE)
        self.assertEqual(s.audiences, (Aud.SERVED,))


class TestDischargeLaw(unittest.TestCase):
    """FX-1's cure, pinned: draft disposal never discharges an obligation."""

    def setUp(self):
        self.acts = actions()
        self.guiding = _walk(
            INITIAL, self.acts,
            "u_pipeline_start", "pipeline_complete", "routing_success",
            "impact_estimated_1aud", "guide", "notice_draft_aud0",
        )

    def test_withdraw_never_completes_protect(self):
        s = _walk(self.guiding, self.acts, "notice_withdraw_0")
        self.assertFalse(_act(self.acts, "protect_complete").guard(s),
                         "AC-1 negative leg: draft disposal must not complete protect")

    def test_reject_never_completes_protect(self):
        s = _walk(self.guiding, self.acts, "notice_submit_0", "notice_reject_0")
        self.assertFalse(_act(self.acts, "protect_complete").guard(s))

    def test_discharge_seal_completes(self):
        s = _walk(self.guiding, self.acts, "notice_withdraw_0",
                  "discharge_audience_0")
        self.assertTrue(_act(self.acts, "protect_complete").guard(s),
                        "the named-human per-audience seal IS the lawful discharge")

    def test_completion_requires_verified_never_unverified_resolve(self):
        s = _walk(self.guiding, self.acts, "discharge_audience_0",
                  "protect_complete", "resolve_ack", "resolve_start",
                  "resolve_work_done")
        self.assertFalse(_act(self.acts, "resolve_pending_proof").guard(s),
                         "work_done alone never reaches the resolved path")


class TestOverlayHold(unittest.TestCase):
    """§5.9: the emergency overlay blocks EVERY terminal until confirmed."""

    def setUp(self):
        self.acts = actions()

    def test_every_terminal_blocked_under_live_overlay(self):
        r = explore()
        # structural re-check at every reachable state with a live overlay:
        # no enabled action may commit a terminal.  (The explorer's C2a covers
        # the diamond form; this covers the direct form.)
        from packages.spine.statespec.model import OVERLAY_LIVE
        seen = set()
        stack = [INITIAL]
        acts = self.acts
        while stack:
            s = stack.pop()
            if s in seen:
                continue
            seen.add(s)
            for a in acts:
                if a.guard(s):
                    t = a.effect(s)
                    if s.overlay in OVERLAY_LIVE:
                        self.assertNotIn(
                            t.base, TERMINALS,
                            f"{a.name} committed a terminal under a live overlay")
                    if t not in seen:
                        stack.append(t)

    def test_handoff_confirm_releases(self):
        s = _walk(INITIAL, self.acts, "u_pipeline_start", "overlay_engage",
                  "overlay_contact_attempted", "overlay_handoff_confirmed")
        self.assertIs(s.overlay, Overlay.HANDOFF_CONFIRMED)
        # after confirmation the terminal gate no longer sees the overlay:
        s2 = _walk(s, self.acts, "pipeline_complete")
        self.assertTrue(_act(self.acts, "early_not_campus").guard(s2))

    def test_reengagement_after_confirmation(self):
        """Door F-4: a second emergency hit re-opens the overlay and the
        terminal block re-arms."""
        s = _walk(INITIAL, self.acts, "u_pipeline_start", "overlay_engage",
                  "overlay_contact_attempted", "overlay_handoff_confirmed",
                  "overlay_reengage")
        self.assertIs(s.overlay, Overlay.ENGAGED)
        s2 = _walk(s, self.acts, "pipeline_complete")
        self.assertFalse(_act(self.acts, "early_not_campus").guard(s2),
                         "the re-engaged hold blocks terminals again")

    def test_progression_blocked_after_protect_complete(self):
        """Door F-3: a resting draft may be disposed but never advanced once
        protect completed in ACTIVE."""
        acts = actions()
        s = _walk(INITIAL, acts, "u_pipeline_start", "pipeline_complete",
                  "routing_success", "impact_estimated_1aud", "guide",
                  "notice_draft_aud0", "discharge_audience_0",
                  "protect_complete")
        self.assertFalse(_act(acts, "notice_submit_0").guard(s),
                         "F-3: no advance toward dispatch after completion")
        self.assertTrue(_act(acts, "notice_withdraw_0").guard(s),
                        "disposal of the resting draft stays lawful")


class TestLateNotCampusGuard(unittest.TestCase):
    """D-059's jurisdiction: a late not-campus disposition never abandons a
    ratified audience or a live notice."""

    def test_unserved_audience_blocks(self):
        acts = actions()
        s = _walk(INITIAL, acts, "u_pipeline_start", "pipeline_complete",
                  "routing_success", "impact_estimated_1aud", "guide")
        self.assertFalse(_act(acts, "late_not_campus").guard(s))
        self.assertFalse(_act(acts, "merge").guard(s), "B-3: merge equally blocked")
        s = _walk(s, acts, "discharge_audience_0")
        self.assertTrue(_act(acts, "late_not_campus").guard(s))


class TestCorrectionCycle(unittest.TestCase):
    """B-8/W4A: reopen on a terminal, run a correction notice on the frozen
    audience, re-terminalize to the origin."""

    def test_reopen_correct_reterminalize(self):
        acts = actions()
        s = _walk(
            INITIAL, acts,
            "u_pipeline_start", "pipeline_complete", "routing_success",
            "resolve_ack", "resolve_start", "resolve_work_done",
            "impact_estimated_1aud", "guide", "notice_draft_aud0",
            "notice_submit_0", "notice_approve_0", "notice_dispatch_0",
            "notice_active_0", "notice_resolved_0", "protect_complete",
            "resolve_verified", "resolve_pending_proof", "seal_proof",
        )
        self.assertIs(s.base, Base.RESOLVED)
        s = _walk(s, acts, "reopen_for_correction")
        self.assertIs(s.prior_terminal, Base.RESOLVED)
        # the correction lifecycle drafts on the FROZEN (served) audience —
        # a PURE reachable walk at the 2-notice bound (door F-7e): the
        # correction notice is the card's second notice, no teleport.
        acts2 = actions(max_audiences=1, max_notices=2)
        s = _walk(s, acts2, "notice_draft_aud0", "notice_submit_1",
                  "notice_approve_1", "notice_dispatch_1", "notice_active_1",
                  "notice_resolved_1", "reterminalize")
        self.assertIs(s.base, Base.RESOLVED)
        self.assertIsNone(s.prior_terminal)

    def test_pending_proof_reopens_merged_does_not(self):
        """Door F-1, the row's From-column as written."""
        acts = actions()
        s = _walk(INITIAL, acts, "u_pipeline_start", "pipeline_complete",
                  "routing_success", "resolve_ack", "resolve_start",
                  "resolve_work_done", "impact_estimated_0aud",
                  "no_impact_determination", "resolve_verified",
                  "resolve_pending_proof")
        self.assertTrue(_act(acts, "reopen_for_correction").guard(s),
                        "resolved_pending_proof is in the row's From-column")
        s2 = _walk(s, acts, "reopen_for_correction", "reterminalize")
        self.assertIs(s2.base, Base.RESOLVED_PENDING_PROOF,
                      "re-terminalization returns to the reopened-from state")
        merged = _walk(INITIAL, acts, "merge")
        self.assertFalse(_act(acts, "reopen_for_correction").guard(merged),
                         "merged reopens through its survivor, never the husk")


class TestEscalationAxis(unittest.TestCase):
    """X-10/B-18: stale escalation is an event on its own axis — no other
    axis moves, and an open task holds every terminal."""

    def test_stale_moves_nothing_else(self):
        acts = actions()
        s = _walk(INITIAL, acts, "stale_escalate")
        self.assertTrue(s.stale_pending)
        self.assertIs(s.base, Base.RECEIVED)
        self.assertFalse(_act(acts, "early_not_campus").guard(s),
                         "an open escalation task blocks the terminal gate")
        s = _walk(s, acts, "stale_resolved")
        self.assertTrue(_act(acts, "early_not_campus").guard(s))


class TestRefinementMap(unittest.TestCase):
    """H-5 + door F-2: the map is total AND every real target is a §5.7
    closed-table literal; proposals are disjoint from the table."""

    def test_every_action_mapped_or_declared(self):
        from packages.spine.statespec.model import (
            INTERNAL_ACTIONS, PROPOSED_LITERALS)
        for a in actions(max_audiences=2, max_notices=2):
            def hits(coll):
                return a.name in coll or any(
                    p.endswith("_") and a.name.startswith(p) for p in coll)
            self.assertTrue(
                hits(REFINEMENT) or hits(INTERNAL_ACTIONS) or hits(PROPOSED_LITERALS),
                f"{a.name} is neither mapped, internal, nor a declared proposal")

    def test_real_targets_are_closed_table_literals(self):
        from packages.spine.statespec.model import CLOSED_LITERALS
        for key, events in REFINEMENT.items():
            for e in events:
                self.assertIn(e, CLOSED_LITERALS,
                              f"{key} → {e} is not in §5.7's closed table "
                              "(X-16: a literal not in the table does not exist)")

    def test_proposals_disjoint_from_table(self):
        from packages.spine.statespec.model import (
            CLOSED_LITERALS, PROPOSED_LITERALS)
        for key, events in PROPOSED_LITERALS.items():
            for e in events:
                self.assertNotIn(e, CLOSED_LITERALS,
                                 f"{key} proposes {e} which already exists")


class TestWithdrawFromApproved(unittest.TestCase):
    """Safety fork #1 (founder ruling 2026-08-12): the SECOND edge out of
    'approved' — a named human recalls an approved-but-undispatched notice.
    spec==code, the C1b door's law: this edge exists in the model AND in the
    runtime (`notify/lifecycle.py`) AND behind the route; the model is what
    proves the recalled notice can never fly."""

    def setUp(self):
        self.acts = actions()
        # walk a notice to APPROVED (the state the fork is about).
        self.approved = _walk(
            INITIAL, self.acts,
            "u_pipeline_start", "pipeline_complete", "routing_success",
            "impact_estimated_1aud", "guide", "notice_draft_aud0",
            "notice_submit_0", "notice_approve_0")

    def test_approved_now_has_a_SECOND_exit_besides_dispatch(self):
        s = self.approved
        self.assertIs(s.notices[0].state, Notice.APPROVED)
        # both edges out of approved are enabled: dispatch (fly) and withdraw
        # (recall). Before the fork, only dispatch existed.
        self.assertTrue(_act(self.acts, "notice_dispatch_0").guard(s))
        self.assertTrue(_act(self.acts, "notice_withdraw_approved_0").guard(s),
                        "approved → withdrawn is not a lawful edge — the fork "
                        "did not land in the spec")

    def test_withdraw_reaches_the_terminal_and_frees_the_card(self):
        from packages.spine.statespec.model import live_notice
        s = _walk(self.approved, self.acts, "notice_withdraw_approved_0")
        self.assertIs(s.notices[0].state, Notice.WITHDRAWN)
        # no longer in flight → it stops blocking terminals: the wrong
        # approval no longer deadlocks the card.
        self.assertFalse(live_notice(s),
                         "a withdrawn notice still counts as in flight")

    def test_a_WITHDRAWN_notice_CANNOT_DISPATCH_in_the_model(self):
        """The safety property, model-level: there is NO edge from a withdrawn
        notice to dispatching — the only path to dispatching is from approved,
        which the withdrawal has left."""
        s = _walk(self.approved, self.acts, "notice_withdraw_approved_0")
        self.assertFalse(_act(self.acts, "notice_dispatch_0").guard(s),
                         "a withdrawn notice could still be dispatched")

    def test_withdraw_from_approved_does_NOT_serve_the_audience(self):
        """Like the draft-side withdraw, recalling an approval does not serve
        the audience (only a real send's honest end does): protect_complete
        stays blocked until a human discharges or re-notifies."""
        s = _walk(self.approved, self.acts, "notice_withdraw_approved_0")
        self.assertEqual(s.audiences, (Aud.UNSERVED,))
        self.assertFalse(_act(self.acts, "protect_complete").guard(s),
                         "the discharge law must still bind after a recall")


class TestRejectMatchesSign(unittest.TestCase):
    """D-081 (founder, 2026-08-14): **WIDEN REFUSE TO MATCH SIGN.**
    *"`notice_reject_` accepts `draft` ∪ `pending_approval`, exactly as
    signing does. The asymmetry reads as an oversight, not a design: the
    machine drafts, so refusing to sign a MACHINE's draft is precisely what
    'the approver declines' means."*

    Before this, reject left `pending_approval` alone — a state whose only
    non-test writer is `reassess.py:196`, whose function has no caller. So on
    a real drafted notice a human could SIGN and not REFUSE: the seat still
    had one exit. §5.9's B-4 row already spoke of *"a no-longer-needed or
    **rejected draft**"* and of `withdrawn`/`rejected` as *"first-class DRAFT
    terminals"*, and its twin `notice_withdraw_` has always left from
    draft ∪ pending_approval — so this is the canon's own reading, not a new
    law."""

    def setUp(self):
        self.acts = actions()
        self.drafted = _walk(
            INITIAL, self.acts,
            "u_pipeline_start", "pipeline_complete", "routing_success",
            "impact_estimated_1aud", "guide", "notice_draft_aud0")

    def test_a_DRAFT_can_be_REJECTED(self):
        """The ruling itself, at the model. RED before it: the guard was
        `_has(j, Notice.PENDING_APPROVAL)` and answered False here."""
        s = self.drafted
        self.assertIs(s.notices[0].state, Notice.DRAFT)
        self.assertTrue(_act(self.acts, "notice_reject_0").guard(s),
                        "a DRAFT cannot be refused — the seat's second exit "
                        "still leaves from a state no beat produces")
        self.assertIs(
            _walk(s, self.acts, "notice_reject_0").notices[0].state,
            Notice.REJECTED)

    def test_reject_and_withdraw_are_now_ENABLED_at_exactly_the_same_states(self):
        """§5.9 B-4 calls them the same law (*"a DRAFT-side terminal; same
        law"*) and now the guards agree at every reachable state, not just in
        the prose. A widening that stopped one state short would pass the test
        above and fail this one."""
        rej, wd = (_act(self.acts, "notice_reject_0"),
                   _act(self.acts, "notice_withdraw_0"))
        seen, stack, diff = {INITIAL}, [INITIAL], []
        while stack:
            s = stack.pop()
            if rej.guard(s) != wd.guard(s):
                diff.append(s)
            for a in self.acts:
                if a.guard(s):
                    t = a.effect(s)
                    if t not in seen:
                        seen.add(t)
                        stack.append(t)
        self.assertEqual(diff, [], "reject and withdraw disagree about where "
                                   "a draft-side terminal is lawful")

    def test_the_WIDENING_DID_NOT_WIDEN_ANYTHING_ELSE(self):
        """The neighbours are pinned by their ENABLED SETS, not by reading the
        source: an edit that widened `notice_approve_0` or
        `notice_withdraw_approved_0` while widening reject would leave the two
        tests above green and redden this one. The signature in particular
        must NOT move — D-081 widened the refusal to match it, not both."""
        approved = _walk(self.drafted, self.acts,
                         "notice_submit_0", "notice_approve_0")
        # sign: pending_approval ONLY, in the model (`_prog`) — its runtime CAS
        # is the wider draft ∪ pending_approval, and that asymmetry is Q-19
        # door F3's, untouched here.
        self.assertFalse(_act(self.acts, "notice_approve_0").guard(self.drafted))
        self.assertTrue(_act(self.acts, "notice_approve_0").guard(
            _walk(self.drafted, self.acts, "notice_submit_0")))
        self.assertFalse(_act(self.acts, "notice_approve_0").guard(approved))
        # the approved-side siblings: still approved-only, both of them.
        for name in ("notice_dispatch_0", "notice_withdraw_approved_0"):
            self.assertTrue(_act(self.acts, name).guard(approved))
            self.assertFalse(_act(self.acts, name).guard(self.drafted),
                             f"{name} leaked onto a draft")
        # and a REFUSED notice is terminal — reject does not re-fire on itself.
        rejected = _walk(self.drafted, self.acts, "notice_reject_0")
        self.assertFalse(_act(self.acts, "notice_reject_0").guard(rejected))

    def test_a_REFUSED_DRAFT_still_never_completes_protect(self):
        """FX-1's negative leg survives the widening: the ruling gives the
        approver a second exit, never a cheaper way to close a card owing a
        person a notice. `TestDischargeLaw` pins this through the SUBMIT path;
        this pins the new one."""
        s = _walk(self.drafted, self.acts, "notice_reject_0")
        self.assertEqual(s.audiences, (Aud.UNSERVED,))
        self.assertFalse(_act(self.acts, "protect_complete").guard(s),
                         "refusing a draft completed the protect track — "
                         "draft disposal is not discharge (FX-1)")


class TestGeneratedTable(unittest.TestCase):
    """The authoritative enumeration never drifts from the model."""

    def test_table_current(self):
        from packages.spine.statespec.table import generate
        committed = pathlib.Path(__file__).resolve().parents[1] / (
            "statespec/TRANSITIONS.generated.md")
        self.assertEqual(committed.read_text(), generate(),
                         "regenerate: python3 -m packages.spine.statespec.table "
                         "> packages/spine/statespec/TRANSITIONS.generated.md")


class TestConfessionReopens(unittest.TestCase):
    """U11f (door 4450 A1; a PRESUMED RULING under SR-7): a confession seats
    a NEW owed audience after the estimate, and `audience_added` (U11f's
    `impact_expanded`, renamed by U11f-b) is the
    model's edge for it. On a completed track it REOPENS to guiding, so the
    discharge law (I1) and "guiding holds while any notice is live" (I6)
    hold across the whole confession timeline, and the confession's notice
    is approvable only because the track reopened first (`_prog`)."""

    BOUNDS = {"max_audiences": 2, "max_notices": 2}

    def _lawful(self, s):
        broken = [inv.__name__ for inv in INVARIANTS if not inv(s)]
        self.assertEqual(broken, [], f"invariants broken at {s}")

    def _walk_lawful(self, s, acts, *names):
        for n in names:
            s = _walk(s, acts, n)
            self._lawful(s)
        return s

    def test_a_confession_REOPENS_a_completed_track_and_the_law_holds_throughout(
            self):
        acts = actions(**self.BOUNDS)
        done = self._walk_lawful(
            INITIAL, acts, "u_pipeline_start", "pipeline_complete",
            "routing_success", "impact_estimated_1aud", "guide",
            "notice_draft_aud0", "notice_submit_0", "notice_approve_0",
            "notice_dispatch_0", "notice_active_0", "notice_resolved_0",
            "protect_complete")
        self.assertIs(done.protect, Protect.PROTECT_COMPLETE)
        reopened = self._walk_lawful(done, acts, "audience_added")
        self.assertIs(reopened.protect, Protect.GUIDING,
                      "a completed track took an owed audience and stayed "
                      "complete")
        self.assertEqual(reopened.audiences, (Aud.SERVED, Aud.UNSERVED))
        # THE REOPEN IS LOAD-BEARING: the same slot appended with the track
        # left complete is the stored state door 4450 drove — I1 broken, and
        # I6 too once the confession's notice is approved.
        naive = replace(done, audiences=done.audiences + (Aud.UNSERVED,))
        from packages.spine.statespec.explore import (
            inv_discharge_law, inv_guiding_holds)
        self.assertFalse(inv_discharge_law(naive))
        self.assertFalse(inv_guiding_holds(replace(
            naive, notices=naive.notices + (NoticeObj(Notice.APPROVED, 1),))))
        # …and the confession runs its whole lifecycle to a completed track.
        again = self._walk_lawful(
            reopened, acts, "notice_draft_aud1", "notice_submit_1",
            "notice_approve_1", "notice_dispatch_1", "notice_active_1",
            "notice_resolved_1", "protect_complete")
        self.assertIs(again.protect, Protect.PROTECT_COMPLETE)
        self.assertEqual(again.audiences, (Aud.SERVED, Aud.SERVED))

    def test_on_a_GUIDING_track_the_audience_is_appended_and_protect_stays(
            self):
        acts = actions(**self.BOUNDS)
        guiding = _walk(INITIAL, acts, "u_pipeline_start", "pipeline_complete",
                        "routing_success", "impact_estimated_1aud", "guide")
        s = self._walk_lawful(guiding, acts, "audience_added")
        self.assertIs(s.protect, Protect.GUIDING)
        self.assertEqual(s.audiences, (Aud.UNSERVED, Aud.UNSERVED))

    def test_the_edge_runs_only_on_the_LIVE_track_and_refines_to_a_closed_literal(
            self):
        from packages.spine.statespec.model import CLOSED_LITERALS
        act = _act(actions(**self.BOUNDS), "audience_added")
        for protect in Protect:
            self.assertEqual(
                act.guard(CardState(base=Base.ACTIVE, protect=protect)),
                protect in (Protect.GUIDING, Protect.PROTECT_COMPLETE),
                f"audience_added at (active, {protect.value})")
        for base in Base:
            if base is not Base.ACTIVE:
                self.assertFalse(act.guard(CardState(
                    base=base, protect=Protect.PROTECT_COMPLETE)),
                    f"audience_added fired on a {base.value} card")
        # ~~self.assertEqual(REFINEMENT["impact_expanded"], ("impact.expanded",))
        # self.assertIn("impact.expanded", CLOSED_LITERALS)~~ — RETIRED
        # 2026-09-24 (U11f-b; doors 4463 A4, 4484 A2): the edge rides the
        # confession mint's `impact.assessed`, the SAME word the ordinary
        # estimate rides, until the founder rules which word the reopen
        # carries.
        self.assertEqual(REFINEMENT["audience_added"], ("impact.assessed",))
        self.assertEqual(REFINEMENT["audience_added"],
                         REFINEMENT["impact_estimated_"])
        self.assertIn("impact.assessed", CLOSED_LITERALS)

    def test_every_reachable_state_is_lawful_at_TWO_audiences(self):
        """The default bound fires the edge only from a zero-audience
        completion; two audiences let it fire from `guiding` and from a
        track completed over a real served audience, interleaved with
        everything else."""
        r = explore(max_audiences=2, max_notices=1)
        self.assertEqual(r.invariant_violations, [])
        self.assertEqual(r.commutation_violations, [])
        self.assertGreater(r.fired["audience_added"], 0)


class TestReopenEdge(unittest.TestCase):
    """N4 (the ride-back plan v3 as corrected by Errata 1, revision 2; the
    founder's rulings 134 and 135 of 2026-09-30; maker 4696): a reporter's
    No moves the resolve track `work_done → in_progress` by ONE new edge,
    `resolve_reopen`, sealed `verification.negative`. Written RED before the
    model has the edge; its first assertion is a FAIL, never an ERROR."""

    def test_the_NO_edge_fires_only_from_WORK_DONE_and_moves_only_RESOLVE(
            self):
        """*Failure mode:* the new edge is wider than ruled (it reopens a
        card that is not `('active', 'work_done')`), moves an axis besides
        `resolve`, or maps to no closed word.

        *Construction:* the model's own actions at their default bounds; the
        edge's guard asked of every `(base, resolve)` pair, and of
        `('active', 'work_done')` under the other axes a card can carry
        there; its effect applied to each.

        *Surface read:* `statespec/model.py::actions`, the action's guard
        and effect, `REFINEMENT` and `CLOSED_LITERALS`.

        *σ:* the guard drops its resolve clause — red at the `in_progress`
        negative case.

        *First red before the build:* `assertIn("resolve_reopen", names)` —
        no such action exists yet.
        """
        from packages.spine.statespec.model import CLOSED_LITERALS
        acts = actions()
        names = [a.name for a in acts]
        self.assertIn("resolve_reopen", names,
                      "the model has no edge for a reporter's No")
        act = _act(acts, "resolve_reopen")
        self.assertFalse(
            act.guard(CardState(base=Base.ACTIVE,
                                resolve=Resolve.IN_PROGRESS)),
            "the NO edge fired on a card whose work is already in progress")
        for base in Base:
            for resolve in Resolve:
                self.assertEqual(
                    act.guard(CardState(base=base, resolve=resolve)),
                    base is Base.ACTIVE and resolve is Resolve.WORK_DONE,
                    f"resolve_reopen at ({base.value}, {resolve.value})")
        for s in (CardState(base=Base.ACTIVE, resolve=Resolve.WORK_DONE,
                            protect=Protect.PROTECT_COMPLETE,
                            audiences=(Aud.SERVED,)),
                  CardState(base=Base.ACTIVE, resolve=Resolve.WORK_DONE,
                            protect=Protect.GUIDING, overlay=Overlay.ENGAGED,
                            audiences=(Aud.SERVED, Aud.UNSERVED),
                            stale_pending=True)):
            self.assertTrue(act.guard(s), f"resolve_reopen refused at {s}")
            self.assertEqual(act.effect(s),
                             replace(s, resolve=Resolve.IN_PROGRESS),
                             f"resolve_reopen moved more than resolve at {s}")
        self.assertEqual(REFINEMENT["resolve_reopen"],
                         ("verification.negative",))
        self.assertIn("verification.negative", CLOSED_LITERALS)


if __name__ == "__main__":
    unittest.main()
