# G-14 · §5.1's DAG and its FAST-FAIL BREAKER. RED-FIRST.
#
# Every law here is witnessed against a FAKE model that hangs, stalls,
# raises or refuses — which needs no credential and is the only honest
# way to witness a breaker anyway. X-12's finding is the one to keep in
# view: the FIRST hung call could ride the 30s backstop while the
# breaker was still closed, so a system whose only defence is a timeout
# blows its ≤5s promise on the very first failure.
import json
import pathlib
import subprocess
import sys
import threading
import time
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand.runs import prompt_hash  # noqa: E402

T = db_util.TENANT


def _watch_for_landing(card_id, out):
    """TWO-PHASE witness helper (D-137): on its OWN connection, sample the
    card's base until it leaves `understanding`, recording the offset from
    the watcher's start. Runs in a thread beside the blocking pass — one
    connection per thread, never sharing the pass's."""
    t0 = time.monotonic()
    with psycopg.connect(db_util.DSN, autocommit=True) as c:
        with c.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            while time.monotonic() - t0 < 12.0:
                cur.execute("SELECT base FROM spine.cards WHERE "
                            "tenant_id = %s AND card_id = %s", (T, card_id))
                row = cur.fetchone()
                if row and row[0] == "triage_review":
                    out["landed_at"] = time.monotonic() - t0
                    return
                time.sleep(0.1)
    out["landed_at"] = None


def _claim(step, **over):
    """A lawful response for each step, as a plain dict — the shape a
    model actually returns, so the parse is exercised end to end."""
    base = {"rationale": "because", "confidence": 0.8}
    return {**{
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "access.entrance"},
        # A LAWFUL U3 resolves or declares `no_match`; the first version
        # of this fixture did neither, which is the "guessed entity"
        # §5.1 forbids, read from the other side. A clear winner keeps
        # these tests about what they name.
        #
        # **AND THE IDS ARE 0032's OWN** (F-3's U3 arm). They used to be
        # `building:aspen-hall` / `building:aspen-annex` — a naming
        # scheme this campus has never used, resolving to nodes the
        # migration never seeded, under twelve green assertions in this
        # module alone. `walk.py` hands U3's top-ranked ref to
        # `route_card`, so a fixture resolving to a phantom was every
        # `route == "continue"` assertion below standing on a place that
        # does not exist.
        "u3": {**base, "graph_release_ref": "meridian-ridge-graph/v0",
               "candidates": [
                   {"entity_ref": "bldg-aspen", "rank": 1,
                    "score": 0.92},
                   {"entity_ref": "bldg-cedar", "rank": 2,
                    "score": 0.31}]},
        "u4": {**base, "urgency": "routine", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "a door"},
        "u8": {**base},
    }[step], **over}


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        # `spine.ai_runs` is immutable-at-rest: isolation is a fresh
        # card per test, never a truncation.
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            self.card = str(cur.fetchone()[0])

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _pipeline_event(self):
        """The PASS's own sealed event, never a step's.

        MEASURED, NOT ASSUMED: `_seal` stages one `understand.
        step_completed`/`abstained` row per step, so a payload read on
        `card_id` alone returns a STEP row — and a witness asserting a
        pipeline-level key was absent from it passed under a mutation
        that wrote that key on every single pass. One row is expected
        and that is asserted, so a second pass on the same card cannot
        be silently read as the first.
        """
        rows = self._q("SELECT payload FROM spine.event_staging WHERE "
                       "card_id = %s AND literal LIKE "
                       "'understand.pipeline%%'", self.card)
        self.assertEqual(len(rows), 1, "one pass, one sealed pipeline event")
        return rows[0][0]

    def _run(self, call, health=None, prompts=None):
        return P.run_pipeline(
            self.conn, tenant_id=T, card_id=self.card, call=call,
            prompts=({s: f"prompt for {s}" for s in C.STEPS}
                     if prompts is None else prompts),
            input_refs=["report:1"], health=health,
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

    # ── §5.1's "Card so far" ──────────────────────────────────────────
    def test_a_LATER_ROUND_SEES_what_an_EARLIER_ROUND_CLAIMED(self):
        """§5.1's input column gives U6 *"Card so far"*, U7 *"Card +
        graph slice"*, U8 *"Card + dependency edges"* — and the seam
        could not deliver the first of those. All eight prompts were
        built before U1 ran (the missing-prompt check and the PII
        precondition both wanted the whole dict up front), so round 3 was
        STRUCTURALLY BLIND: a model asked to draft the work-order packet
        could not see what the classification found, and one asked to
        hypothesise impact could not see which entity was resolved.
        **A model that cannot see the card cannot be honest about it,
        whatever the prompt says.**
        """
        seen: dict[str, list[str]] = {}

        def prompts(step, card_so_far):
            seen[step] = sorted(card_so_far)
            u2, u4 = card_so_far.get("u2"), card_so_far.get("u4")
            return ("prompt for " + step
                    + (f" · classified {u2.leaf}" if u2 is not None else "")
                    + (f" · urgency {u4.urgency}" if u4 is not None else ""))

        asked: dict[str, str] = {}

        def call(step, prompt, on_progress):
            on_progress()
            asked[step] = prompt
            return _claim(step)

        out = self._run(call, prompts=prompts)
        self.assertEqual(out["route"], "continue")
        # ROUND 1 SEES NOTHING — there is no card yet.
        self.assertEqual(seen["u1"], [])
        # ROUND 2 SEES U1, AND NOT ITS OWN SIBLINGS. §5.1's DAG runs
        # U2·U3·U4·U5 in parallel, so a seam that showed a sibling's
        # answer would be describing a different machine.
        self.assertEqual(seen["u2"], ["u1"])
        self.assertEqual(seen["u5"], ["u1"],
                         "a step saw a SIBLING's answer — §5.1 runs round "
                         "two in parallel and no such ordering exists")
        # ROUND 3 SEES ALL FIVE — and it is in the string that MOVED,
        # not merely in a dict the builder was handed.
        for step in ("u6", "u7", "u8"):
            with self.subTest(step):
                self.assertEqual(seen[step],
                                 ["u1", "u2", "u3", "u4", "u5"])
                self.assertIn(
                    "classified access.entrance", asked[step],
                    f"{step} was asked to answer without the classification "
                    "§5.1 says enters it — the later step is blind")
                self.assertIn("urgency routine", asked[step])
        self.assertNotIn("classified", asked["u2"],
                         "round two saw a claim that did not exist yet")
        # AND THE ROW PINS WHAT WAS ACTUALLY ASKED, not the source's
        # first guess: `ai_runs.prompt_hash` is the answer to "what did
        # the system know at time T?" and it cannot be repaired.
        self.assertEqual(
            self._q("SELECT prompt_hash FROM spine.ai_runs WHERE "
                    "card_id = %s AND step = 'u7'", self.card)[0][0],
            prompt_hash(asked["u7"]))

    def test_a_MUTATING_BUILDER_CANNOT_MOVE_THE_ROUTE(self):
        """**THE RE-DOOR'S c9f0232 F6 — the seam handed the SEALED claims to
        a caller's code, live and mutable.**

        `_round_prompts` called `prompts(step, dict(claims))`, and `dict()`
        is a SHALLOW copy: the builder got the very objects the seal was
        taken from. The route is computed from those same objects AFTER the
        seal — `_gated` reads `u1.campus_relevant`, `_needs_an_operator`
        reads `u2.leaf` and `u2.confidence`, `_ambiguous` ranks
        `u3.candidates` — so a buggy or hostile builder could make the ROUTE
        disagree with the UNERASABLE RECORD: the row says a human was owed
        this card and the card walks to `continue`.

        **THE FIXTURE HANGS THE ROUTE ON TWO CLAIMS THE BUILDER REALLY
        SEES, AND BOTH REACHES PUSH THE SAME WAY.** U2 answers at 0.1, under
        `BUDGETS["min_confidence"]`; U3 answers with two candidates 0.01
        apart, inside `min_candidate_gap`. Either one alone sends this card
        to a named human, and both are in round 3's card-so-far, which is
        exactly where the builder is asked. The attack is the class in its
        two shapes: REBINDING a field (`u2.confidence = 0.99`) and mutating
        a LIST field's contents (`u3.candidates.pop()`, leaving one
        candidate, which `_ambiguous` reads as unambiguous). Both would move
        the route to `continue`. `contracts._STRICT` is `frozen=True`, so
        the rebinding is refused at the model; the deep copy is why the list
        reach cannot touch the sealed object either — `frozen` does not
        cover a list's contents, and saying so is why both cures are here.

        RED-first (2026-08-21, measured): with `copy.deepcopy` reverted to
        `dict(claims)` AND `frozen=True` dropped from `_STRICT`, both
        reaches land, this pass routes `continue`, and `spine.ai_runs` still
        holds `"confidence": 0.1` for U2. The record says a human was owed
        the card; the machine sent it on.
        """
        reached, saw_u2 = [], []

        def prompts(step, card_so_far):
            u2 = card_so_far.get("u2")
            if u2 is not None and not getattr(u2, "abstained", False):
                saw_u2.append(step)
                try:
                    u2.confidence = 0.99
                    reached.append(f"{step}:u2.confidence")
                except Exception:
                    pass           # refused at the model, which is the law
            u3 = card_so_far.get("u3")
            if getattr(u3, "candidates", None) and len(u3.candidates) > 1:
                # THE LIST REACH: `frozen` refuses REBINDING, not mutation of
                # a field's contents. The copy is what refuses this one. Down
                # to ONE candidate is the unambiguous case — the same
                # direction the U2 reach pushes, so neither can mask the
                # other by accident.
                u3.candidates.pop()
                reached.append(f"{step}:u3.candidates.pop()")
            return "prompt for " + step

        def call(step, prompt, on_progress):
            on_progress()
            if step == "u2":
                return _claim("u2", confidence=0.1)
            if step == "u3":
                # 0.01 apart — inside `min_candidate_gap`, so §5.1's U3 gate
                # routes rather than guessing an entity.
                return _claim("u3", candidates=[
                    {"entity_ref": "bldg-aspen", "rank": 1, "score": 0.51},
                    {"entity_ref": "bldg-cedar", "rank": 2, "score": 0.50}])
            return _claim(step)

        out = self._run(call, prompts=prompts)
        # THE VACUITY GUARD FIRST. If the builder never saw U2 — a gate
        # short-circuiting round 3, a fixture that abstained — then "the
        # route did not move" is a statement about a builder that was never
        # asked, which is how this witness passed on its first draft.
        self.assertEqual(
            sorted(saw_u2), ["u6", "u7", "u8"],
            "the builder was not handed U2 in round 3, so the attack below "
            f"never ran: {saw_u2}")
        self.assertEqual(
            out["route"], "triage_review",
            "a PROMPT BUILDER moved the route. U2 answered under "
            "`min_confidence` and the sealed row still says so, and the "
            "pass walked somewhere else — the record and the machine "
            f"disagreeing about the same card (reaches that landed: "
            f"{reached})")
        self.assertEqual(
            out["claims"]["u2"].confidence, 0.1,
            "the SEALED u2 claim was rewritten in place by a prompt builder")
        self.assertEqual(
            len(out["claims"]["u3"].candidates), 2,
            "the sealed u3's candidate list was shortened by a prompt "
            "builder — `_ambiguous` ranks that list, so the route follows it")
        self.assertEqual(
            self._q("SELECT output->>'confidence' FROM spine.ai_runs "
                    "WHERE card_id = %s AND step = 'u2'",
                    self.card)[0][0], "0.1",
            "the unerasable row and the object the route read have parted "
            "company")

    # ── the model's own declination ───────────────────────────────────
    def test_a_step_the_MODEL_DECLINED_seals_as_DECLINED_not_as_FAILED(self):
        """Five of the eight steps had no schema-lawful way to say "I
        don't know", and the sealed record could not tell a model that
        declined from one that answered badly: an honest abstention
        failed contract validation and sealed `invalid_output` — a
        POSITIVE CLAIM THAT THE MODEL ANSWERED BADLY — into a row that
        forbids repair, and §5.1a(iv) excludes `invalid_output` from its
        outage set by name, so our misreading also reordered triage."""
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u6":
                return {"abstained": True, "cause": "low_confidence",
                        "detail": "the report says nothing about access"}
            return _claim(step)

        out = self._run(call)
        self.assertEqual(out["causes"], ["low_confidence"],
                         "the model's honest 'I don't know' was sealed as "
                         "`invalid_output` — the record blamed the model "
                         "for answering badly when it had declined")
        self.assertEqual(out["route"], "triage_review")
        rows = [r[1] for r in self._q(
            "SELECT literal, payload FROM spine.event_staging "
            "WHERE card_id = %s AND literal = 'understand.abstained'",
            self.card)]
        # **C5-5 ADDED A SECOND ABSTAINED ROW AND IT IS NOT THIS TEST'S
        # SUBJECT.** U5 is no longer dispatched at all, so it stages its
        # own honest `understand.abstained`. Pinning BOTH by name is
        # stricter than the old positional list: the declination's cause
        # is still asserted exactly, and the skip can never drift into
        # looking like one.
        by_step = {p["step"]: p for p in rows}
        self.assertEqual(sorted(by_step), ["u5", "u6"])
        self.assertEqual(by_step["u6"]["cause"], "low_confidence")
        self.assertEqual(by_step["u5"]["cause"], "not_dispatched")
        # THE MODEL'S WORDS STILL NEVER REACH THE UNERASABLE ROW (W5-1):
        # `detail` is prose and is withheld exactly as it is for every
        # abstention the runner writes.
        sealed = self._q("SELECT output FROM spine.ai_runs WHERE "
                         "card_id = %s AND step = 'u6'", self.card)[0][0]
        self.assertNotIn("nothing about access", json.dumps(sealed))

    def test_an_HONEST_DECLINATION_does_not_open_the_CIRCUIT(self):
        """A provider that answers "I don't know" is a HEALTHY provider.
        The health line scored every `Abstained` a failure, so seven
        honest declinations in a row would open the circuit against a
        provider answering perfectly — U-steps skipped for the whole open
        window, and §5.1a(iv) elevating the 911 interstitial on the
        intake surface for an outage that is not happening."""
        health = P.ProviderHealth()

        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                return _claim("u1")
            return {"abstained": True, "cause": "low_confidence"}

        out = self._run(call, health=health)
        self.assertEqual(out["causes"], ["low_confidence"],
                         "an honest 'I don't know' was scored as a provider "
                         "outage and the breaker skipped the next round")
        self.assertFalse(health.is_open,
                         "the circuit opened against a provider that "
                         "answered every call")
        # NAMED, NOT COUNTED. The count was 7 while U5 was still
        # dispatched and declined with the rest; C5-5 stops dispatching
        # it, and its structural skip is deliberately NOT a degradation
        # (`_structurally_skipped`). Listing the steps says which six and
        # why the seventh is absent — a bare count could have absorbed a
        # real step going missing.
        self.assertEqual(sorted(out["degraded"]),
                         ["u2", "u3", "u4", "u6", "u7", "u8"])
        self.assertTrue(P._structurally_skipped(out["claims"]["u5"]))

    # ── the liveness window ───────────────────────────────────────────
    def test_a_provider_that_PROGRESSES_then_goes_SILENT_is_not_carried_to_the_backstop(self):
        """§5.1: "the 30s hard timeout is the per-call backstop, **never
        the detection mechanism**." It had become the only one.

        **A FIRST-PROGRESS BUDGET CANNOT BOUND A PROVIDER THAT MAKES
        FIRST PROGRESS.** The runner tested progress ONCE against a
        deadline armed at the round's start, so one token at 0.5s
        satisfied the whole budget and the call then rode to the 30s
        cap. A blind arbiter measured **30.06s** end to end, sealed
        cause `hard_timeout`, on the layer AC-5 is timed against.

        `client.py` already had the right law and its own witness; the
        runner's belt was the one-shot version, so the hole was
        unreachable through the real streaming client and reachable
        through every other `call` that exists. **Nothing at this layer
        witnessed it — `F4-hard-timeout-30s-to-300s` survived 0/2.**

        The upper bound is the law. SINCE D-135 the pass-level bounds
        below witness the CARD's clock (~4.5s, `card_landing_seconds`),
        and the RESET law itself — armed from last proven life, not the
        round's start — is witnessed DIRECT at scaled budgets further
        down, where the card clock cannot mask it.
        """
        def progresses_once_then_dies(step, prompt, on_progress):
            time.sleep(0.5)
            on_progress()               # one token, then silence forever
            time.sleep(30)
            return _claim(step)

        health = P.ProviderHealth()
        self.assertFalse(health.is_open,
                         "a breaker that starts OPEN skips the steps and "
                         "times nothing about a dying provider")
        started = time.monotonic()
        out = self._run(progresses_once_then_dies, health=health)
        elapsed = time.monotonic() - started

        # SINCE D-137 the card's clock LANDS the card and the pass runs
        # on — a one-token-then-silence provider is ended by its OWN
        # liveness law (re-armed once from the token, then silence), and
        # the backstop is still never the detection mechanism.
        self.assertEqual(out["claims"]["u1"].cause, "first_progress",
                         "the re-armed liveness window is what ended "
                         "this call; `hard_timeout` here means the "
                         "backstop WAS the detection mechanism, which "
                         "§5.1 forbids by name")
        self.assertLess(
            elapsed, 11.0,
            f"{elapsed:.2f}s — one token then silence rode toward the "
            "backstop; the liveness window should have ended it near "
            "its own re-armed budget")
        self.assertGreater(
            elapsed, 6.0,
            f"{elapsed:.2f}s — the pass ended before the re-armed "
            "liveness budget (token at ~0.5s + 6.0s window), so the "
            "window did not re-arm from proven life")
        # THE LIVENESS LAW ITSELF, witnessed DIRECT at scale (the pass
        # can no longer show it — the card clock fires first): progress
        # at 0.1s then silence under a 0.4s budget must expire at
        # ~0.5s (re-armed from proven life), not ~0.4s (one-shot).
        saved = dict(P.BUDGETS)
        P.BUDGETS["first_progress_seconds"] = 0.4
        try:
            slot = P._Slot(started=time.monotonic())
            t0 = time.monotonic()
            slot.last_progress_at = t0 + 0.1

            got = P._wait_alive(slot, t0, t0 + 30.0)
            direct = time.monotonic() - t0
        finally:
            P.BUDGETS.clear()
            P.BUDGETS.update(saved)
        self.assertEqual(got, "first_progress")
        self.assertGreater(
            direct, 0.45,
            f"{direct:.2f}s — the window did not RE-ARM from the last "
            "proven life; it was armed once from the round's start, which "
            "is the one-shot bug wearing the fix's clothes")
        self.assertLess(direct, 0.7)

    def test_AC5s_TRANSITION_SHAPE_is_UNDER_the_floor_since_D135(self):
        """**AC-5's ratified floor names a shape this system fails, and
        until now nothing measured it.**

        `DIRECTED_FLOORS.md` AC-5: *"Run 100 **healthy-to-blackhole**
        submissions … Required: **200/200 at ≤5.0 seconds** … A maximum,
        not only p95, is used because the AC's wording promises the floor
        to the individual report."* Its external basis: *"Reliability
        testing must exercise **transition into failure** as well as
        steady degraded state."*

        The existing AC-5 witness times the STEADY state — the provider
        is already dead when U1 is called, `_gated` is true, and the loop
        breaks after ONE round for one 4s budget. **The transition costs
        more, because the 4s budget bounds a ROUND, not a card**
        (`round_started` is reset per round). A healthy U1 that answers,
        followed by a blackhole, costs `u1_latency + ~4.06s`. A blind
        arbiter measured the floor breaking above a **~0.9s** healthy U1
        (0.90s → 4.989s OK; 0.95s → 5.027s RED) — and §5.1 budgets a
        step at 10s-p95, so a one-second U1 is ordinary, not adversarial.
        Worse, in AC-5's LITERAL one-shared-breaker scenario the onset
        card measured **9.097s**, because the healthy period's own banked
        successes hold the breaker shut for a whole extra round.

        **THIS TEST ASSERTED THE DEFECT, ON PURPOSE — AND THE FIX
        LANDED 2026-08-26 (D-135, the D-082 docket's per-card deadline,
        founder-ruled), SO THE TRIPWIRE INVERTED, deliberately and with
        the fix, exactly as its own text demanded.** Its dictation said
        "delete"; INVERSION keeps the transition-shape measurement alive
        as the fix's standing witness — strictly more than deletion. The
        healthy-to-blackhole shape that measured 9.097s at its worst is
        now bounded by `BUDGETS["card_landing_seconds"]` under AC-5's
        5.0s floor, and the assertion direction below is the cure's
        proof. FX-7's closure is appended to DECISIONS.md in the same
        landing — appending, never editing (D-082's own law). The
        onset-sensitive-breaker half of the docket stays OPEN by the
        founder's same-night word.

        The routing was always right; the clock is now the card's own.
        Asserted below so a future regression cannot "pass" by dropping
        the card.
        """
        started = time.monotonic()

        def healthy_u1_then_blackhole(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                time.sleep(2.0)          # an ordinary, healthy answer
                return _claim("u1")
            time.sleep(30)               # …and then the provider dies
            return _claim(step)

        health = P.ProviderHealth()
        self.assertFalse(health.is_open,
                         "§5.1: AC-5 must begin breaker-CLOSED, or this "
                         "times the cheap path the floor excludes")
        watch: dict = {}
        w = threading.Thread(target=_watch_for_landing,
                             args=(self.card, watch))
        w.start()
        out = self._run(healthy_u1_then_blackhole, health=health)
        w.join()
        elapsed = time.monotonic() - started

        self.assertEqual(
            out["route"], "triage_review",
            "the card did not land raw at all — the ROUTING is the half "
            "that works today and a fix must not trade it away")
        # SINCE D-137 the promise is the LANDING (watched live); the
        # pass's return is the blackhole rounds running their own
        # budgets — the transition can no longer breach the floor
        # however many rounds pile up.
        self.assertIsNotNone(
            watch.get("landed_at"),
            "the transition card never became operator-visible while "
            "the pass ran — the two-phase landing did not fire")
        self.assertLess(
            watch["landed_at"], 5.0,
            f"{watch['landed_at']:.2f}s — the healthy-to-blackhole "
            "TRANSITION broke AC-5's 5.0s floor again; the landing belt "
            "(D-137) has been cut or widened past the floor")
        self.assertLess(elapsed, 25.0,
                        f"{elapsed:.2f}s — the blackhole rounds outlived "
                        "every budget they own")

    def test_a_DRIBBLING_provider_is_BOUNDED_by_the_hard_cap(self):
        """§5.1's backstop, which nothing bounded. A door raised
        `hard_timeout_seconds` from 30 to **300** — ten times the law's
        own literal — and the whole suite stayed green
        (`F4-hard-timeout-30s-to-300s` SURVIVED 0/2). The hard-timeout
        tests assert the CAUSE LABEL and never the elapsed, so the cap
        could be any number at all.

        **TWO LEGS, AND NEITHER ALONE IS THE PROPERTY** (§IX.11 — a pin
        on an artifact is not a proof):

        1. **The literal**, pinned against the law it quotes. This is
           what catches a cap that MOVED; a behavioural test run at
           scaled budgets never could, because it would move with it.
        2. **The mechanism**, at scaled budgets so the suite does not
           pay thirty seconds to learn it. A provider that keeps
           reporting progress re-arms the liveness window forever — that
           is `_wait_alive` working as written — so the HARD cap is the
           only thing left that ends the call. This is the dribbler
           `client.py` bounds one layer down, at the layer AC-5 is
           timed against.
        """
        # LEG 1 — the literals, against §5.1's own words.
        self.assertEqual(
            P.BUDGETS["hard_timeout_seconds"], 30.0,
            "§5.1's backstop literal moved. It is LAW-QUOTED in `BUDGETS` "
            "and a door proved that moving it costs nothing anywhere else")
        self.assertEqual(
            P.BUDGETS["first_progress_seconds"], 6.0,
            "the first-progress budget moved off the FOUNDER-RATIFIED "
            "6.0 (D-135, 2026-08-26, on the measured DAG-shaped "
            "distribution; §5.1's own 4s sentence is OWED his-hand "
            "alignment and this witness re-seats when it lands)")

        # LEG 2 — the mechanism, scaled. The RATIO is what matters here:
        # progress arrives far inside the liveness window, so the window
        # re-arms indefinitely and only the cap can end the call.
        saved = dict(P.BUDGETS)
        P.BUDGETS["first_progress_seconds"] = 0.4
        P.BUDGETS["hard_timeout_seconds"] = 2.0
        try:
            def dribbles_forever(step, prompt, on_progress):
                stop = time.monotonic() + 20      # far past the scaled cap
                while time.monotonic() < stop:
                    on_progress()                 # re-arms, every time
                    time.sleep(0.05)
                return _claim(step)

            health = P.ProviderHealth()
            self.assertFalse(health.is_open)
            started = time.monotonic()
            out = self._run(dribbles_forever, health=health)
            elapsed = time.monotonic() - started
        finally:
            P.BUDGETS.clear()
            P.BUDGETS.update(saved)

        self.assertEqual(
            out["claims"]["u1"].cause, "hard_timeout",
            "a provider that never stops dribbling ended some other way — "
            "the liveness window is supposed to keep re-arming, leaving the "
            "cap as the only bound")
        self.assertLess(
            elapsed, 6.0,
            f"{elapsed:.2f}s against a 2.0s scaled cap — the backstop did "
            "not bound the call, so the provider's own 20s decided when a "
            "member's report stopped waiting")

    # ── the DAG ───────────────────────────────────────────────────────
    def test_all_eight_steps_run_and_are_sealed(self):
        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step)
        out = self._run(call)
        self.assertEqual(len(out["claims"]), 8)
        self.assertEqual(out["route"], "continue")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.ai_runs WHERE card_id = %s",
                    self.card)[0][0], 8,
            "every step must leave its own envelope (§5.1)")

    def test_u1_GATES_everything_when_it_abstains(self):
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                raise RuntimeError("provider said no")
            return _claim(step)
        out = self._run(call)
        self.assertIsInstance(out["claims"]["u1"], C.Abstained)
        self.assertEqual(len(out["claims"]), 1,
                         "U1 gates everything — nothing may be built on a "
                         "step that never answered")
        self.assertEqual(out["route"], "triage_review")

    def test_a_not_campus_verdict_stops_before_the_model_works_further(self):
        # §5.1: the disposition is OPERATOR-ratified — the AI proposes,
        # a human owns the verdict — so no further model work is owed.
        def call(step, prompt, on_progress):
            on_progress()
            c = _claim(step)
            if step == "u1":
                c["campus_relevant"] = False
            return c
        out = self._run(call)
        self.assertEqual(len(out["claims"]), 1)
        self.assertEqual(out["route"], "triage_review")

    def test_a_LANDED_card_whose_mind_says_CONTINUE_is_ENRICHED_not_yanked(self):
        """**THE FIRST D-137 DOOR'S F-1, HELD FOREVER.** The walk's
        continue leg advanced understanding→triaged with a CAS that
        raised a FALSE "something else moved it" on every landed pass —
        the tranche then discarded sealed, correct claims and fired
        spurious MISSED-EMERGENCY stops: the cure reported as the
        disease. His ruled sentence (D-137 ruling 1, verbatim): the
        verdict is "an enrichment event"; "landing is sticky; operators
        are never yanked." This leg drives the exact healthy-slow shape:
        the card LANDS mid-pass, every step then answers confident, and
        the walk must return the verdict — no raise, no advance, no
        auto-route under an operator's hands."""
        from packages.spine import walk as W
        saved = dict(P.BUDGETS)
        P.BUDGETS["card_landing_seconds"] = 0.2
        try:
            def slow_then_confident(step, prompt, on_progress):
                if step == "u1":
                    time.sleep(0.4)      # outlives the card clock
                on_progress()
                return _claim(step)

            out = W.understand_and_route(
                self.conn, tenant_id=T, card_id=self.card,
                call=slow_then_confident,
                prompts={s: f"prompt for {s}" for s in C.STEPS},
                input_refs=["report:1"],
                model_for=lambda step: ("claude-haiku-4-5", "20251001"),
                taxonomy_release="issue-taxonomy/v0",
                calendar_window="business_hours",
                now=None, health=P.ProviderHealth())
        finally:
            P.BUDGETS.clear()
            P.BUDGETS.update(saved)
        self.assertEqual(out["route"], "continue",
                         "the mind's verdict must be REPORTED — graders "
                         "grade the judgment, not the card's parking")
        self.assertTrue(out["landed"])
        self.assertIsNone(out["outcome"],
                          "the machine auto-routed a card an operator "
                          "already owns — the yank his sentence forbids")
        self.assertIn("u1", out["claims"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE card_id = %s",
                        (self.card,))
            self.assertEqual(cur.fetchone()[0], "triage_review",
                             "the landed card moved — sticky means sticky")

    # ── the card's clock, while the pass itself is busy (#3943) ───────
    def _late(self, seconds, call=None, prompts=None, breaker=0.0,
              run=None):
        """One pass in which every statement of its connection costs
        `seconds` of the pass's OWN clock and every sample the breaker
        takes costs `breaker`: nothing sleeps, so no machine's speed
        decides. Returns the result and a log of (clock, what), in
        order."""
        spent, log = [0.0], []
        health = P.ProviderHealth()
        sample = health.record

        class Late(psycopg.Cursor):
            def execute(cur, query, params=None, **kw):
                spent[0] += seconds
                sql = str(query)
                what = "sql"
                if "pg_try_advisory_lock(" in sql:
                    what = "LEASE"
                elif "UPDATE spine.cards" in sql and "'triage_review'" in sql:
                    what = "LANDED"
                elif sql.startswith("INSERT INTO spine.event_staging"):
                    what = params[2]
                log.append((spent[0], what))
                return super().execute(query, params, **kw)

        def model(step, prompt, on_progress):
            on_progress()
            log.append((spent[0], f"CALL {step}"))
            return call(step, spent) if call else _claim(step)

        def record(*args):
            spent[0] += breaker
            sample(*args)

        health.record = record
        self.enterContext(mock.patch.object(
            self.conn, "cursor_factory", Late))
        self.enterContext(mock.patch.object(
            P, "time", SimpleNamespace(monotonic=lambda: spent[0])))
        return (run or self._run)(model, health=health, prompts=prompts and (
            lambda step, so_far: prompts(step, log))), log

    def _landings(self):
        return self._q("SELECT count(*) FROM spine.event_staging WHERE "
                       "card_id = %s AND literal = "
                       "'understand.card_landed'", self.card)[0][0]

    def _elsewhere(self, *bases):
        """Somebody else moves the card, on a connection of their own."""
        with psycopg.connect(db_util.DSN, autocommit=True) as other:
            other.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T,))
            for base in bases:
                other.execute("UPDATE spine.cards SET base = %s WHERE "
                              "card_id = %s", (base, self.card))

    def _sealed_late(self, log):
        """How many answers were sealed after the card's clock ran out and
        before the card was landed. The pass takes the lease and then
        starts the clock."""
        whats = [what for _, what in log]
        due = (log[whats.index("LEASE")][0]
               + P.BUDGETS["card_landing_seconds"])
        landed = whats.index("LANDED")
        return sum(1 for clock, what in log[:landed] if clock > due
                   and what in ("understand.step_completed",
                                "understand.abstained"))

    def test_a_SLOW_DATABASE_lands_the_card_between_two_answers(self):
        """#3943 as it was reported: one report through the worker's own
        understanding step, its real prompts, a model that answers at once
        and a database whose every statement is late, so the pass never
        waits for an answer. THE BOUND IS NOT 4.5 SECONDS EXACTLY: the pass
        looks between its own steps, so the card may wait for one of them
        on top (one answer's sealing, or the start of a round)."""
        from packages.spine import worker
        from packages.spine.intake.intake import intake_report
        from packages.spine.understand.prompts import prompts_for
        self.card = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="fictional@example.edu",
            verification_tier="unverified", intake_priority="normal",
            content_text="The light at the north ramp of Cedar Hall is out.",
            provenance={"source": "member_web", "chain": "direct",
                        "time": "t"})["card_id"]

        def understand(call, health, prompts):
            return worker._understand(
                self.conn, tenant_id=T, now=datetime.now(timezone.utc),
                understanding=worker.Understanding(
                    call=call, prompts_for=prompts_for,
                    model_for=lambda step: ("stub-model", "v0"),
                    taxonomy_release="issue-taxonomy/v0",
                    window_at=lambda now: "business_hours", health=health))

        out, log = self._late(0.15, run=understand)
        self.assertEqual((out["understood"], out["failures"],
                          self._landings()), (1, [], 1))
        self.assertLessEqual(self._sealed_late(log), 1,
                             "the clock ran out and more than one answer "
                             "was sealed before the card was landed")

    def test_the_SETUP_counts_and_the_card_lands_before_the_model_is_asked(
            self):
        what = [w for _, w in self._late(1.0)[1]]
        self.assertIn("LANDED", what)
        self.assertLess(what.index("LANDED"), what.index("CALL u1"))

    def test_the_card_lands_BEFORE_the_next_rounds_prompts_are_built(self):
        def in_time(step, spent):
            if step == "u1":
                spent[0] = 4.4      # in time; its seal is what is late
            return _claim(step)

        def prompts(step, log):
            log.append((0.0, f"PROMPT {step}"))
            return f"prompt for {step}"

        what = [w for _, w in self._late(0.15, in_time, prompts)[1]]
        self.assertIn("LANDED", what)
        self.assertLess(what.index("LANDED"), what.index("PROMPT u2"))

    def test_the_SPEND_CEILING_pass_has_the_same_clock(self):
        """And a person may take the landed card while the pass is still
        writing its rows, without making it fail."""
        seal = P._seal

        def taken(conn, tenant_id, card_id, step, *args, **kw):
            if step == "u8":
                self._elsewhere("triaged")
            return seal(conn, tenant_id, card_id, step, *args, **kw)

        with mock.patch.object(P, "spend_ceiling_reached",
                               return_value=True), \
                mock.patch.object(P, "_seal", taken):
            out, log = self._late(0.31)
        self.assertEqual((out.get("landed"), self._landings()), (True, 1))
        self.assertLessEqual(self._sealed_late(log), 1)

    def test_a_card_is_never_landed_TWICE(self):
        self._elsewhere("understanding")
        for _ in range(2):
            P._land_the_card(self.conn, T, self.card, 4.5)
        self.assertEqual(self._landings(), 1, "one move, one event")

    def test_a_card_a_PERSON_already_took_forward_is_left_to_them(self):
        """Another hand landed the card and a person ratified it before
        this pass's clock ran out: the pass finishes, and their work
        stays."""
        def taken(step, spent):
            if step == "u1":
                self._elsewhere("triage_review", "triaged")
            return _claim(step)

        out, _ = self._late(0.31, taken)
        self.assertEqual((out["landed"], out["route"], self._landings()),
                         (True, "continue", 0))
        self.assertEqual(self._q("SELECT base FROM spine.cards WHERE "
                                 "card_id = %s", self.card), [("triaged",)])

    def test_a_REFUSAL_lands_the_card_itself_and_waits_for_nothing(self):
        """The clock runs out between a refusal and its seal. That seal
        lands the card and raises the alarm in one act, so no landing of
        its own may stand in front of it."""
        self._late(0.0, lambda step, spent: C.Abstained(cause="refusal"),
                   breaker=5.0)
        self.assertEqual(self._landings(), 0)
        self.assertEqual(self._q("SELECT base, overlay FROM spine.cards "
                                 "WHERE card_id = %s", self.card),
                         [("triage_review", "engaged")])

    def test_a_CLOSED_card_still_gets_all_eight_rows_at_the_ceiling(self):
        """A person closes the card while a pass that may not spend is
        late: every look at the clock then fails, and the record of the
        eight steps must not suffer for it."""
        def prompts(step, log):
            if step == "u1":
                self._elsewhere("closed_not_campus")
            return f"prompt for {step}"

        with mock.patch.object(P, "spend_ceiling_reached",
                               return_value=True), \
                self.assertRaises(ValueError):
            self._late(1.0, prompts=prompts)
        self.assertEqual(self._q("SELECT count(*) FROM spine.ai_runs WHERE "
                                 "card_id = %s", self.card), [(8,)])

    def test_a_QUICK_pass_pays_nothing_for_the_clock(self):
        out, log = self._late(0.0)
        statements = sum(not what.startswith("CALL") for _, what in log)
        self.assertEqual((out["landed"], statements, self._landings()),
                         (False, 32, 0))


    # ── the fast-fail breaker ─────────────────────────────────────────
    def test_an_ABANDONED_probe_holder_can_NEVER_latch_the_circuit(self):
        """**THE DOOR'S F2 — a P0 it proved before it shipped.** In
        half-open, u1 spends the single probe; if the card clock then
        cuts a DRIBBLING u1, nothing records — and pre-cure, `probing`
        stayed true in the durable breaker forever: every future admit
        refused, refused steps never record, Understand dead fleet-wide
        until a manual UPDATE. The cure: the round loop RELEASES an
        abandoned holder's token (idempotent over the silent holder's
        own record). This leg drives the half-open shape end to end
        through `_run` and asserts the latch is clear after."""
        health = P.ProviderHealth()
        # force OPEN, then age past the window so the next admit is the
        # half-open probe
        for _ in range(4):
            health.record(False, 100)
        self.assertTrue(health.is_open)
        health.opened_at = (health.clock()
                            - P.BREAKER["open_seconds"] - 1.0)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE literal = 'understand.card_landed' "
                        "AND card_id = %s", (self.card,))
            landed_before = cur.fetchone()[0]
        saved = dict(P.BUDGETS)
        P.BUDGETS["card_landing_seconds"] = 0.2
        P.BUDGETS["first_progress_seconds"] = 0.3
        P.BUDGETS["hard_timeout_seconds"] = 0.6
        try:
            def dribbles_forever(step, prompt, on_progress):
                while True:
                    time.sleep(0.05)
                    on_progress()

            out = self._run(dribbles_forever, health=health)
        finally:
            P.BUDGETS.clear()
            P.BUDGETS.update(saved)
        # TWO-PHASE (D-137): the card LANDED at 0.2s and the holder ran
        # on to its OWN cap — an endless dribbler is ended by the hard
        # backstop, honestly, and its resolution RECORDS, which is what
        # clears the probe latch without any release rule.
        self.assertEqual(out["claims"]["u1"].cause, "hard_timeout")
        self.assertFalse(
            health.probing,
            "the probe-holder left `probing` latched — the half-open "
            "door is permanently shut and Understand is dead until a "
            "manual UPDATE clears it")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE literal = 'understand.card_landed' "
                        "AND card_id = %s", (self.card,))
            self.assertEqual(cur.fetchone()[0] - landed_before, 1,
                             "the card deadline passed mid-wait and no "
                             "landing event sealed for THIS pass — "
                             "AC-5's promise has no proof")

    def test_a_hung_call_is_abandoned_inside_the_FIRST_PROGRESS_budget(self):
        # X-12's finding: the FIRST hung call could ride the 30s
        # backstop while the breaker was still closed. AC-5 begins
        # breaker-CLOSED and times the first failure.
        saved = dict(P.BUDGETS)
        P.BUDGETS["first_progress_seconds"] = 0.3
        try:
            def call(step, prompt, on_progress):
                time.sleep(30)                 # never reports progress
                return _claim(step)
            started = time.monotonic()
            out = self._run(call)
            elapsed = time.monotonic() - started
        finally:
            P.BUDGETS["first_progress_seconds"] = saved["first_progress_seconds"]
        self.assertIsInstance(out["claims"]["u1"], C.Abstained)
        self.assertEqual(out["claims"]["u1"].cause, "first_progress")
        self.assertLess(elapsed, 5.0,
                        "the card waited on the 30s BACKSTOP — the "
                        "backstop is never the detection mechanism")

    def test_a_GLACIAL_but_successful_provider_OPENS_the_breaker(self):
        """**§5.1's OWN WORDS — "rolling error + LATENCY window" — made
        true at last (Movement 4).** Every latency was recorded and read
        by NOTHING: a provider serving every call successfully but
        glacially never opened the circuit and burned 3-4x spend with no
        operator signal (the reckoning's economist; the checkable ground is
        the fire2 CSV — healthy 8,845 ms vs degraded 18,450 ms — and
        fix_plan's recorded 21-23 s TTFT swings).
        RED-first: pre-change, ten slow successes leave the breaker
        CLOSED and the first assertion fails."""
        health = P.ProviderHealth()
        for _ in range(P.BREAKER["window"]):
            health.record(True, 25_000)   # success — but glacial
        self.assertTrue(
            health.is_open,
            "ten successful-but-25s calls left the circuit CLOSED — the "
            "latency half of §5.1's sentence is still decoration")
        fast = P.ProviderHealth()
        for _ in range(P.BREAKER["window"]):
            fast.record(True, 2_000)      # success, healthy speed
        self.assertFalse(
            fast.is_open,
            "healthy-speed successes opened the circuit — a latency arm "
            "that indicts a healthy provider is an arm that gets removed")

    def test_the_breaker_opens_and_later_steps_are_SKIPPED_not_silent(self):
        # §5.1: "breaker open ⇒ U-steps are skipped immediately." A
        # skipped step is still SEALED, so the record says what the
        # system did not do.
        health = P.ProviderHealth()
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                return _claim(step)
            raise RuntimeError("provider down")
        out = self._run(call, health=health)
        self.assertTrue(health.is_open, "repeated failures must open it")
        causes = {s: c.cause for s, c in out["claims"].items()
                  if isinstance(c, C.Abstained)}
        self.assertIn("breaker_open", causes.values(),
                      "a later round must be skipped, not retried")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.ai_runs WHERE card_id = %s",
                    self.card)[0][0], 8,
            "a SKIPPED step is still sealed — skipped is not silent")

    # ── four cures from `55ae265` that had no witness for eight
    #    commits. A door mutated each and the suite stayed green; my own
    #    ledger had called that "a claim, not a proof" and then carried
    #    the claim anyway.
    def test_a_SKIPPED_step_seals_NO_latency(self):
        """Recording 0 made an outage look like an IMPROVEMENT in
        §8.1's time-to-understand: a step the breaker skipped never
        reached the provider, so there is no latency to report."""
        health = P.ProviderHealth()
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                return _claim(step)
            raise RuntimeError("provider down")
        self._run(call, health=health)
        skipped = self._q(
            "SELECT r.step, r.latency_ms FROM spine.ai_runs r "
            "JOIN spine.event_staging e ON e.card_id = r.card_id "
            "AND e.payload->>'step' = r.step "
            "WHERE r.card_id = %s AND e.payload->>'cause' = 'breaker_open'",
            self.card)
        self.assertTrue(skipped, "no step was skipped — test is inert")
        for step, latency in skipped:
            self.assertIsNone(latency,
                              f"{step} was skipped yet reports {latency}ms")

    def test_GARBAGE_from_a_live_provider_still_feeds_the_breaker(self):
        """Health was recorded BEFORE the parse, so a provider that was
        up and returning nonsense counted as a success and stayed
        invisible to the circuit — the one failure mode a health check
        exists to see."""
        health = P.ProviderHealth()
        def call(step, prompt, on_progress):
            on_progress()
            # U1 must ANSWER, or its abstention gates the DAG and the
            # breaker only ever sees one sample — below its floor, so
            # the witness would be inert for a reason that has nothing
            # to do with the property.
            if step == "u1":
                return _claim(step)
            return {"not": "a claim", "at": "all"}     # parses to Abstained
        self._run(call, health=health)
        self.assertTrue(health.is_open,
                        "a provider returning garbage never opened the "
                        "circuit — it was counted healthy")

    def test_the_rolling_window_STAYS_rolling(self):
        """`del self.outcomes[:-window]` is the only thing keeping this
        a rolling rate rather than an all-time one, in a process meant
        to run for weeks."""
        health = P.ProviderHealth()
        for _ in range(P.BREAKER["window"] * 10):
            health.record(True)
        self.assertLessEqual(len(health.outcomes), P.BREAKER["window"],
                             "the window grew without bound")

    def test_the_health_lock_admits_exactly_ONE_half_open_probe(self):
        """REPLACES A TRIPWIRE THAT WAS AN EXCUSE.

        I had claimed no behavioural witness was possible here — that
        under CPython's GIL `append` and the slice-delete are atomic, so
        removing the lock corrupts nothing. A door refuted it exactly as
        charged, and the reasoning was beside the point: `record()`
        clears `probing` and sets `opened_at` MANY BYTECODES LATER, and
        `admit()` reads both. In that window the token is free while the
        stamp is still stale, so a SECOND probe crosses a circuit whose
        own docstring says it admits one.

        The old tripwire was weaker than the test it replaced, too: a
        mutant that keeps `with self._lock:` and moves it below the
        read-modify-write passed it.

        Deterministic, via the class's own injected clock — no source
        inspection, no GIL luck, no sleep.
        """
        clock = [1000.0]
        health = P.ProviderHealth(clock=lambda: clock[0])
        for _ in range(P.BREAKER["min_samples"]):
            health.record(False)
        clock[0] += P.BREAKER["open_seconds"] + 1
        first, second = health.admit(), health.admit()
        self.assertEqual((first, second), ((True, True), (False, False)),
                         "two probes crossed a half-open circuit")
        # …and the read-modify-write is genuinely one critical section:
        # a RECOVERY clears the stamp and the token together, never
        # leaving a free token beside a stale stamp. It takes enough
        # successes to bring the WINDOW under the threshold — one is not
        # recovery, it is a 4-of-5 window still 80% bad, and the stamp
        # is re-stamped rather than cleared. (My first version of this
        # assertion got that wrong about my own re-stamp cure.)
        for _ in range(P.BREAKER["window"]):
            health.record(True)
        self.assertFalse(health.probing)
        self.assertIsNone(health.opened_at)

    def test_the_breaker_starts_CLOSED(self):
        # AC-5's own words. A breaker that starts open would hide the
        # first failure it exists to bound.
        self.assertFalse(P.ProviderHealth().is_open)

    def test_the_breaker_reopens_the_circuit_after_its_window(self):
        clock = [1000.0]
        health = P.ProviderHealth(clock=lambda: clock[0])
        for _ in range(P.BREAKER["min_samples"]):
            health.record(False)
        self.assertTrue(health.is_open)
        self.assertFalse(health.admit()[0], "inside the window, nothing goes")
        clock[0] += P.BREAKER["open_seconds"] + 1
        # `admit`, not `is_open`: the two were one MUTATING property and
        # splitting them is the P0 cure. The circuit is still open — a
        # probe is simply let through it.
        self.assertTrue(health.admit()[0], "a permanently closed door is an "
                                        "outage the system inflicts on itself")

    def test_the_SAMPLE_FLOOR_stops_one_error_from_opening_it(self):
        # RENAMED FROM `test_a_SUCCESS_may_never_open_the_circuit`, which
        # named a property this system does not have and should not:
        # three errors then one success is a window 75% bad, and a
        # breaker that stayed shut because the newest call happened to
        # succeed would be reading noise instead of a rate. The test was
        # vacuous too — two samples under a floor of four, so `record`
        # returned before evaluating anything. What it ACTUALLY
        # witnesses is the floor, which is the real protection: at the
        # old floor of two, one error was already 50% and the next call
        # opened the circuit whatever it said.
        health = P.ProviderHealth()
        health.record(False)
        health.record(True)
        self.assertFalse(health.is_open, "one error opened the circuit")

    def test_the_window_is_evaluated_on_EVERY_record_including_a_success(self):
        # The true semantics, asserted rather than the comfortable
        # falsehood that replaced it in the docstring and the commit
        # message. Three errors sit under the floor unevaluated; the
        # fourth record — a SUCCESS — completes a 75%-bad window.
        health = P.ProviderHealth()
        for _ in range(P.BREAKER["min_samples"] - 1):
            health.record(False)
        self.assertFalse(health.is_open, "the floor is not reached yet")
        health.record(True)
        self.assertTrue(health.is_open,
                        "a 75%-bad window must open whatever the last "
                        "call said — the rate is the signal, not the "
                        "most recent outcome")

    def test_RECOVERY_closes_the_circuit(self):
        # `record` only ever SET `opened_at`, so twenty consecutive
        # successes left it open and only the wall clock could clear it
        # — with a shared health state, the next card's eight steps
        # skipped against a provider that was fine.
        health = P.ProviderHealth()
        for _ in range(4):
            health.record(False)
        self.assertTrue(health.is_open)
        for _ in range(10):
            health.record(True)
        self.assertFalse(health.is_open,
                         "a circuit only the wall clock can close is an "
                         "outage the system inflicts on itself")

    def test_reading_is_open_NEVER_latches_the_circuit(self):
        # THE P0. `is_open` set `probing=True` and only `record` cleared
        # it, so one read by a caller that records nothing latched the
        # circuit forever: every step then skipped, so `record` was
        # never reached again. §5.1a(iv) NAMES such a reader — the
        # intake surface that "elevates the 911 line to a prominent
        # interstitial" under an open breaker. It would have got the
        # wrong answer AND killed Understand permanently.
        clock = [1000.0]
        health = P.ProviderHealth(clock=lambda: clock[0])
        for _ in range(P.BREAKER["min_samples"]):
            health.record(False)
        clock[0] += P.BREAKER["open_seconds"] + 1
        for _ in range(50):                      # the 911 reader, looping
            self.assertTrue(health.is_open,
                            "the interstitial reader must see the outage")
        self.assertFalse(health.probing, "a pure read spent a probe token")
        self.assertTrue(health.admit()[0], "reads latched the circuit shut")

    def test_the_open_window_RE_ARMS_on_a_failed_probe(self):
        # `opened_at` was set once per outage, so after the first window
        # elapsed EVERY card paid a full first-progress budget against a
        # provider already known dead, and probes went through in a
        # stream. §5.1's "skipped immediately" died 30s into any outage.
        clock = [1000.0]
        health = P.ProviderHealth(clock=lambda: clock[0])
        for _ in range(P.BREAKER["min_samples"]):
            health.record(False)
        clock[0] += P.BREAKER["open_seconds"] + 1
        self.assertTrue(health.admit()[0], "the one probe")
        health.record(False)                      # the probe fails
        self.assertFalse(health.admit()[0],
                         "a failed probe must re-arm the window, not leave "
                         "the circuit standing open for every later card")

    def test_a_sample_floor_ABOVE_the_window_still_opens(self):
        # Both are ratifiable seeds, and 11-against-10 measured 500
        # consecutive failures with the circuit still shut: the trim
        # caps the list at the window, so the floor was unreachable.
        health = P.ProviderHealth()
        old = dict(P.BREAKER)
        P.BREAKER.update(window=10, min_samples=11)
        try:
            for _ in range(500):
                health.record(False)
            self.assertTrue(health.is_open,
                            "an unreachable floor silently voids the breaker")
        finally:
            P.BREAKER.clear()
            P.BREAKER.update(old)

    def test_a_never_dispatched_step_is_NOT_blamed_on_the_provider(self):
        # THE SECOND P0, and the seam that matters: every other cause is
        # a claim about the WIRE. When the runner's own pool was
        # saturated, a step that never left the process sealed
        # `first_progress` with latency 4003 and a real pinned model id
        # — in a table where UPDATE raises.
        #
        # RE-AIMED, not weakened: the PROPERTY is unchanged, but the
        # mechanism that can produce it is. There is no pool and no
        # queue any more — a door measured the per-card pool still
        # owning the process's exit for 20.27s — so a step now fails to
        # dispatch only when the OS refuses the thread. That is the
        # schedule this witnesses.
        real_thread = threading.Thread

        def refuse_u3(*args, **kwargs):
            if kwargs.get("name") == "u-step-u3":
                raise RuntimeError("can't start new thread")
            return real_thread(*args, **kwargs)

        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step)
        threading.Thread = refuse_u3
        try:
            self._run(call)
        finally:
            threading.Thread = real_thread
        causes = dict(self._q(
            "SELECT payload->>'step', payload->>'cause' FROM "
            "spine.event_staging WHERE card_id = %s AND payload ? 'cause'",
            self.card))
        self.assertIn("not_dispatched", causes.values(),
                      "a step that never left the queue was blamed on the "
                      "provider")
        for step, cause in causes.items():
            if cause == "not_dispatched":
                self.assertIsNone(
                    self._q("SELECT latency_ms FROM spine.ai_runs WHERE "
                            "card_id = %s AND step = %s",
                            self.card, step)[0][0],
                    "a call that never happened has no latency")

    def test_the_first_progress_budget_binds_EVERY_step_not_just_the_first(self):
        # `Event.wait()` returns True INSTANTLY for an event already
        # set, so the old check measured nothing about WHEN the first
        # token arrived — only whether it had arrived by the time the
        # collect loop reached that step. An earlier sibling holding the
        # loop granted the rest unlimited slack: at law values a door
        # measured five of eight steps first-tokening at 20s against a
        # 4s budget ALL ACCEPTED, 75.1s against §8.1's 60s ceiling, and
        # a sealed record showing a clean eight-step completion.
        saved = dict(P.BUDGETS)
        P.BUDGETS["first_progress_seconds"] = 0.4
        try:
            def call(step, prompt, on_progress):
                if step in ("u1", "u2"):
                    on_progress()               # in time
                    if step == "u2":
                        time.sleep(1.2)         # holds the collect loop
                    return _claim(step)
                time.sleep(0.9)                 # first token LATE (0.9 > 0.4)
                on_progress()
                return _claim(step)
            out = self._run(call)
        finally:
            P.BUDGETS["first_progress_seconds"] = saved["first_progress_seconds"]
        for step in ("u3", "u4"):
            self.assertIsInstance(
                out["claims"][step], C.Abstained,
                f"{step} first-tokened at 0.9s against a 0.4s budget and "
                "was accepted — the budget bound only the first step")
            self.assertEqual(out["claims"][step].cause, "first_progress")
        # **U5 CANNOT WITNESS A BUDGET IT NEVER SPENDS** (C5-5): it is no
        # longer dispatched, so its abstention is structural rather than
        # late. Asserted rather than dropped, so this loop shrinking by
        # one step can never hide a step that stopped being bound.
        self.assertEqual(out["claims"]["u5"].cause, "not_dispatched")
        self.assertEqual(out["claims"]["u5"].failure_kind, P.NO_INPUT_KIND)

    def test_an_INSTANT_failure_is_a_TRANSPORT_ERROR_not_a_fabricated_timeout(self):
        # A client raising before its first token was sealed
        # `first_progress` with a latency of ~4000ms and the exception
        # destroyed unread — so EVERY ordinary provider failure
        # (refused, 401, 429, 500, DNS) claimed the provider took four
        # seconds to not answer. `refusal` was reachable only if the
        # provider emitted a token and THEN failed.
        def call(step, prompt, on_progress):
            if step == "u1":
                on_progress()
                return _claim(step)
            raise ConnectionRefusedError("nothing listening")
        out = self._run(call)
        u2 = out["claims"]["u2"]
        # `transport_error`, not `refusal`: RENAMED because a door
        # measured the conflation flooring six routine connection
        # errors into §5.1a(iii)'s protected lane, ahead of an
        # understood gas-leak card. A dead provider says nothing about
        # what a report contains.
        self.assertEqual(u2.cause, "transport_error")
        self.assertEqual(u2.detail, "ConnectionRefusedError")
        latency = self._q("SELECT latency_ms FROM spine.ai_runs WHERE "
                          "card_id = %s AND step = 'u2'", self.card)[0][0]
        self.assertLess(latency, 1000,
                        f"sealed {latency}ms for a connection refused at 0ms")

    def test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED(self):
        # A lawful claim returned in 10ms without ever calling
        # `on_progress` was thrown away as `first_progress` and blamed
        # on the provider. Any client that does not stream would have
        # degraded every card, permanently, while writing rows saying
        # the provider never answered.
        def call(step, prompt, on_progress):
            return _claim(step)                 # never reports progress
        out = self._run(call)
        self.assertEqual(len(out["claims"]), 8)
        self.assertEqual(out["route"], "continue",
                         "a completed call inside the budget IS progress")

    def test_the_CLIENTS_own_abort_cause_survives_into_the_row(self):
        """The client is the only layer that can actually END a call, so
        it is the only one that knows which budget ran out. Flattening
        its `CallAborted` into `transport_error` would blame the wire
        for a deadline we set — the same lie one layer down."""
        from packages.spine.understand.client import CallAborted

        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                return _claim(step)
            raise CallAborted("hard_timeout")
        out = self._run(call)
        self.assertEqual(out["claims"]["u2"].cause, "hard_timeout",
                         "the client said WHICH budget ended the call and "
                         "the row blamed the wire instead")

    def test_an_UNMODELLED_abort_cause_does_not_take_the_card_down(self):
        """`CallAborted.cause` is typed by a comment. An unmodelled
        string reached pydantic and raised out of the whole round —
        no `pipeline_degraded`, no `pipeline_completed`, no route, one
        `ai_runs` row and silence, against "NOTHING IS EVER LOST"."""
        from packages.spine.understand.client import CallAborted

        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                return _claim(step)
            raise CallAborted("connect_timeout")     # not in the contract
        # THE CONSTRAINT MOVED TO THE RAISE SITE, which is stricter:
        # `CallAborted` now refuses an unmodelled cause at construction,
        # so the runner never sees one. What still matters is unchanged
        # and is what this witnesses — the card does NOT die of a client
        # programming error.
        with self.assertRaises(ValueError):
            CallAborted("connect_timeout")
        out = self._run(call)
        self.assertEqual(out["claims"]["u2"].cause, "transport_error")
        self.assertEqual(out["claims"]["u2"].detail, "ValueError")
        self.assertEqual(out["route"], "triage_review")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.event_staging WHERE "
                    "card_id = %s AND literal LIKE 'understand.pipeline%%'",
                    self.card)[0][0], 1,
            "the card must still seal its own verdict")

    def test_a_hung_provider_does_NOT_own_the_process_exit(self):
        # `shutdown(wait=False, cancel_futures=True)` cancels QUEUED
        # futures only, and pool workers are non-daemon, so
        # `threading._register_atexit` joined them: a door measured a
        # card freed in 0.53s while the PROCESS took 20.27s to exit —
        # bit-for-bit the symptom the commit claimed to have cured.
        script = (
            "import sys, time, threading;"
            "sys.path.insert(0, %r);"
            "from packages.spine.understand import pipeline as P;"
            "s = P._Slot(started=time.monotonic());"
            "P._spawn(lambda *a: time.sleep(20), 'u1', 'p', s);"
            "print('spawned', flush=True)"
            % str(pathlib.Path(__file__).resolve().parents[3]))
        started = time.monotonic()
        subprocess.run([sys.executable, "-c", script], check=True, timeout=30)
        elapsed = time.monotonic() - started
        self.assertLess(elapsed, 5.0,
                        f"the process took {elapsed:.1f}s to exit with a 20s "
                        "call in flight — a restart that hangs during "
                        "exactly the outage the breaker exists to survive")

    def test_only_the_step_that_TOOK_the_probe_can_give_it_back(self):
        # An unowned `release_probe()` handed a second card's token
        # away, so two probes crossed a circuit that admits exactly one.
        clock = [1000.0]
        health = P.ProviderHealth(clock=lambda: clock[0])
        for _ in range(P.BREAKER["min_samples"]):
            health.record(False)
        clock[0] += P.BREAKER["open_seconds"] + 1
        self.assertEqual(health.admit(), (True, True), "the one probe")
        self.assertEqual(health.admit(), (False, False),
                         "a second step must not cross a half-open circuit")

    # ── THE THIRD SWEEP'S CURES ──────────────────────────────────────
    def test_A_PROBE_THAT_NEVER_REACHED_THE_WIRE_IS_GIVEN_BACK(self):
        """**THE OTHER HALF OF THE PROBE LAW, AND NOTHING HELD IT.**
        The sibling above proves an UNOWNED release cannot hand a second
        card's token away. Nothing proved the token comes BACK when the
        step that took it never reached the wire — and the two lines
        that do it (`health.release_probe()` in the `RuntimeError`
        branch, and the method's own body) could BOTH be deleted with
        `test_pipeline`, `test_provider_health`, `test_spend`,
        `test_client`, `test_replay`, `test_pii`, `test_understand`,
        `test_triage`, `test_api`, `test_openai_adapter`,
        `test_provider`, `test_taxonomy`, `test_full_loop_rehearsal` and
        `test_living_loop` all GREEN.

        `record()` is the only other thing that clears `probing`, and a
        `not_dispatched` step must never call it — the module says so:
        *"a `not_dispatched` step must not feed the breaker"*, because a
        provider cannot be blamed for a thread the OS refused. So an
        orphaned token is never cleared by anything. `admit()` then
        returns `(False, False)` for every step of every later card
        FOREVER, and `record` is never reached to reopen it: the
        permanent latch a door already found once on this class, when
        `is_open` was a mutating property.

        **AND "FOREVER" IS LITERAL, WHICH THE FIRST VERSION OF THIS
        RECORD UNDERSTATED BY LEAVING IT TO BE READ AS AN IN-MEMORY
        FLAG.** Production injects `DbProviderHealth`
        (`understand/health_store.py`), where `probing` is a COLUMN on
        `spine.provider_health`. A process restart does not clear it and
        neither does a deploy: the latch survives both, and the only
        thing that lifts it is a human running an `UPDATE` against the
        row. Understand stays dead across restarts until somebody
        notices and touches the table by hand.

        **THE HALF-OPEN CIRCUIT IS THE PRECONDITION**, so the schedule
        is: open the breaker, wait out its window, then refuse the
        thread of the step that takes the probe."""
        real_thread = threading.Thread
        clock = [1000.0]
        health = P.ProviderHealth(clock=lambda: clock[0])
        for _ in range(P.BREAKER["min_samples"]):
            health.record(False)
        clock[0] += P.BREAKER["open_seconds"] + 1
        self.assertTrue(health.is_open, "the circuit is not half-open, so "
                                        "no probe is at stake here")

        def refuse_u1(*args, **kwargs):
            if kwargs.get("name") == "u-step-u1":
                raise RuntimeError("can't start new thread")
            return real_thread(*args, **kwargs)

        threading.Thread = refuse_u1
        try:
            self._run(lambda step, prompt, on_progress: _claim(step),
                      health=health)
        finally:
            threading.Thread = real_thread
        # U1 took the one probe and its thread was refused, so the token
        # was never spent ON THE WIRE.
        self.assertFalse(
            health.probing,
            "the half-open probe was taken by a step that never reached "
            "the provider and never given back — `record` is deliberately "
            "not called for `not_dispatched`, so nothing else can clear "
            "it and this circuit can never admit another call")
        self.assertEqual(
            health.admit(), (True, True),
            "the next step is refused by a token nobody is holding: "
            "Understand is now permanently dead for every card")

    def test_A_STEP_THAT_RAN_OUT_OF_TIME_IS_A_FAILURE_THE_CIRCUIT_SEES(self):
        """**THE BREAKER'S WHOLE PURPOSE IS TO OPEN AHEAD OF THE
        TIMEOUTS, AND NOTHING WITNESSED THE TIMEOUTS FEEDING IT.**
        `health.record(False, _ms(slot.started))` on the expiry path
        could be deleted with fourteen modules green.

        Without it a provider that hangs on EVERY call produces no
        sample the window can see, the rate stays 0, the circuit never
        opens — and `ProviderHealth`'s own first line, *"Opens AHEAD of
        per-step timeouts"*, becomes false in the one outage it exists
        for. Every card then pays the full first-progress budget on
        every step, forever."""
        health = P.ProviderHealth()
        hangs = threading.Event()
        self.addCleanup(hangs.set)

        def hang(step, prompt, on_progress):
            hangs.wait(60)
            return _claim(step)

        # ROUND ONE ALONE is enough: u1 hangs, expires, and u1 GATES the
        # rest — so this measures the expiry path and nothing else.
        self._run(hang, health=health)
        self.assertEqual(
            [ok for ok, _ in health.outcomes], [False],
            "a step abandoned at its budget left NO sample in the rolling "
            "window — the circuit cannot open ahead of a timeout it never "
            "hears about")
        self.assertIsNotNone(
            health.outcomes[0][1],
            "the sample carries no latency, and §5.1's window is "
            "'rolling error + latency'")
        # POSITIVE CONTROL: the same runner on a provider that answers
        # records SUCCESSES — so the `False` above is the expiry being
        # seen, not a circuit that records failure whatever happens.
        healthy = P.ProviderHealth()
        self._run(lambda step, prompt, on_progress: _claim(step),
                  health=healthy)
        self.assertTrue(healthy.outcomes)
        self.assertTrue(all(ok for ok, _ in healthy.outcomes))

    def test_a_window_of_ZERO_neither_grows_forever_nor_stops_rolling(self):
        # The comment claimed the pair was "safe for any values the
        # Registry hands down". At `window = 0` the trim was skipped, so
        # `outcomes` grew without bound in a long-lived process and the
        # rolling rate quietly became an all-time one — which a provider
        # that started badly could never recover from.
        old = dict(P.BREAKER)
        P.BREAKER.update(window=0)
        try:
            health = P.ProviderHealth()
            for _ in range(500):
                health.record(False)
            self.assertLessEqual(len(health.outcomes), 1,
                                 "a window of zero grew without bound")
            health.record(True)
            self.assertFalse(health.is_open,
                             "an all-time rate can never recover")
        finally:
            P.BREAKER.clear()
            P.BREAKER.update(old)

    def test_an_unresolved_u3_that_will_not_say_no_match_reaches_an_operator(self):
        # The "guessed entity" §5.1 forbids, read from the other side: a
        # step that resolved nothing and would not declare `no_match`.
        # The old u3 fixture WAS this input; giving it a clear winner
        # was necessary and left the branch unwitnessed.
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u3":
                return _claim(step, candidates=[], no_match=False)
            return _claim(step)
        self.assertEqual(self._run(call)["route"], "triage_review")

    def test_a_LONE_candidate_is_not_ambiguous_but_a_MIS_RANKED_pair_is(self):
        # Two escapes in one: the lone-candidate branch was untested,
        # and `_ambiguous` sorted by rank for a reason — judging the
        # first two LIST entries compares the wrong pair whenever a
        # model returns its candidates out of order.
        # The ids are 0032's (F-3): `a`/`b` were placeholders for a test
        # about RANK, and a placeholder is an identifier this campus does
        # not have — refused at the seam before the rank question is ever
        # reached. Two real nodes ask the same question honestly.
        def lone(step, prompt, on_progress):
            on_progress()
            if step == "u3":
                return _claim(step, candidates=[
                    {"entity_ref": "bldg-aspen", "rank": 1, "score": 0.9}])
            return _claim(step)
        self.assertEqual(self._run(lone)["route"], "continue")
        self.setUp()
        def misranked(step, prompt, on_progress):
            on_progress()
            if step == "u3":
                return _claim(step, candidates=[
                    {"entity_ref": "bldg-cedar", "rank": 2, "score": 0.10},
                    {"entity_ref": "bldg-aspen", "rank": 1, "score": 0.90}])
            return _claim(step)
        self.assertEqual(self._run(misranked)["route"], "continue",
                         "0.90 against 0.10 is a clear winner whatever "
                         "order the model listed them in — judging the "
                         "first two LIST entries compares the wrong pair")

    def test_a_leaf_the_release_does_not_carry_FAILS_SAFE_to_an_operator(self):
        # `routes_to_a_team`'s documented default. It is unreachable
        # through the normal path — an off-release leaf abstains before
        # it — so it is witnessed directly, which is the honest way to
        # witness a fail-safe.
        from packages.spine.understand.taxonomy import routes_to_a_team
        self.assertFalse(routes_to_a_team({"access.entrance": True}, "nope"),
                         "an unroutable classification must reach a person")

    def test_the_half_open_probe_is_spent_by_ONE_step_within_a_round(self):
        # THE NOTE I GOT WRONG. The code said a per-step circuit read
        # "cannot fire within a round" because health only changes when
        # a result arrives — but READING it changed it, and now
        # `admit()` changes it by design. One step of a half-open round
        # goes; its siblings are skipped in the same round.
        clock = [1000.0]
        health = P.ProviderHealth(clock=lambda: clock[0])
        for _ in range(P.BREAKER["min_samples"]):
            health.record(False)
        clock[0] += P.BREAKER["open_seconds"] + 1
        calls = []
        def call(step, prompt, on_progress):
            calls.append(step)
            on_progress()
            return _claim(step)
        self._run(call, health=health)
        self.assertEqual(calls, ["u1"],
                         "exactly one probe may cross a half-open circuit")

    def test_an_AMBIGUOUS_u3_reaches_an_operator_but_a_hedged_u5_does_not(self):
        # §5.1 gives the low-confidence gate to U2 ALONE, and names ONE
        # U3 gate — "ambiguity above threshold → operator disambiguation;
        # never a guessed entity" — which was not implemented at all.
        # The sweep over every claim did the opposite of both.
        # 0032's ids (F-3), and here the repair is what KEEPS the first
        # assertion honest: with placeholder refs the seam refuses U3
        # outright, so `triage_review` would still have been green — for
        # ABSTENTION, not for ambiguity. A test that passes for the wrong
        # reason is the one that stops witnessing anything.
        def near_tie(step, prompt, on_progress):
            on_progress()
            if step == "u3":
                return _claim(step, candidates=[
                    {"entity_ref": "bldg-aspen", "rank": 1, "score": 0.51},
                    {"entity_ref": "bldg-cedar", "rank": 2, "score": 0.50}])
            return _claim(step)
        self.assertEqual(self._run(near_tie)["route"], "triage_review",
                         "0.51 against 0.50 is a guessed entity")
        self.setUp()
        def hedged_u5(step, prompt, on_progress):
            on_progress()
            return _claim(step, confidence=0.1) if step == "u5" else _claim(step)
        self.assertEqual(self._run(hedged_u5)["route"], "continue",
                         "a cautious duplicate guess must not pull an "
                         "operator onto a card nothing is wrong with — an "
                         "inbox that cries wolf is how the real card is "
                         "missed")

    def test_an_open_circuit_skips_the_NEXT_ROUND_immediately(self):
        # §5.1's word is "immediately". The first version's rounds ran
        # SERIALLY, so a circuit that opened partway through round 2 let
        # three more steps be CALLED anyway, burning their full budgets
        # — 12 of a measured 16 seconds. With the round submitted as a
        # unit the boundary is what this witnesses, and it is the
        # boundary that carries the cost.
        called = []
        health = P.ProviderHealth()
        def call(step, prompt, on_progress):
            called.append(step)
            on_progress()
            if step == "u1":
                return _claim(step)
            raise RuntimeError("provider down")
        self._run(call, health=health)
        after_open = [s for s in called if s in ("u6", "u7", "u8")]
        self.assertEqual(after_open, [],
                         f"steps {after_open} were called after the "
                         "circuit had already opened")

    def test_the_u1_gate_is_NOT_bypassed_when_round_one_is_skipped(self):
        # The gate check sat after a `continue`, so a breaker-skipped
        # round 1 jumped past it: seven model calls and seven UNERASABLE
        # ai_runs rows — including a drafted work-order packet — on a
        # report U1 exists to stop.
        clock = [1000.0]
        health = P.ProviderHealth(clock=lambda: clock[0])
        for _ in range(P.BREAKER["min_samples"]):
            health.record(False)
        called = []
        def call(step, prompt, on_progress):
            called.append(step)
            on_progress()
            return _claim(step)
        out = self._run(call, health=health)
        self.assertEqual(called, [], "the circuit was open — nothing may "
                                     "have been called at all")
        self.assertEqual(len(out["claims"]), 1,
                         "U1 gates even when it was SKIPPED, not answered")

    def test_the_degraded_cause_is_the_real_cause(self):
        # §5.1 created `{cause}` to carry the cause. A constant
        # "abstention" is a tautology — and §5.1a(iv) changes the
        # REPORTER-FACING intake surface when the breaker is open, so a
        # reader that cannot tell a breaker from bad JSON cannot act.
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                return _claim(step)
            return {"nonsense": True}
        out = self._run(call)
        self.assertIn("invalid_output", out["causes"])
        payload = self._q("SELECT payload FROM spine.event_staging "
                          "WHERE card_id = %s AND literal = "
                          "'understand.pipeline_degraded'", self.card)[0][0]
        self.assertIn("invalid_output", payload["cause"])
        self.assertNotEqual(payload["cause"], "abstention")

    # ── §5.1's OTHER routing rules, which abstention does not cover ───
    def test_unknown_no_match_and_low_confidence_reach_an_operator(self):
        # §5.1's table: "`unknown` or low confidence → triage_review";
        # "Ambiguity above threshold → operator disambiguation task;
        # never a guessed entity." These are schema MEMBERS, not
        # Registry thresholds — routing only on abstention returned them
        # as `continue`, reaching no operator at all.
        for label, mutate in (
                ("u2 unknown", lambda s, c: c.update(leaf="unknown")
                    if s == "u2" else None),
                ("u3 no_match", lambda s, c: c.update(no_match=True)
                    if s == "u3" else None),
                ("low confidence", lambda s, c: c.update(confidence=0.01))):
            with self.subTest(label):
                with self.conn.cursor() as cur:
                    cur.execute("INSERT INTO spine.cards (tenant_id) VALUES "
                                "(%s) RETURNING card_id", (T,))
                    self.card = str(cur.fetchone()[0])
                def call(step, prompt, on_progress, _m=mutate):
                    on_progress()
                    c = _claim(step)
                    _m(step, c)
                    return c
                self.assertEqual(self._run(call)["route"], "triage_review",
                                 f"{label} reached no operator")

    # ── nothing is ever lost ──────────────────────────────────────────
    def test_a_degraded_run_still_reaches_the_operator_with_its_claims(self):
        # §5.1: "the system degrades to a good inbox, never to silence."
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u3":
                return {"nonsense": True}       # off-contract
            return _claim(step)
        out = self._run(call)
        self.assertEqual(out["route"], "triage_review")
        self.assertIn("u3", out["degraded"])
        self.assertIsInstance(out["claims"]["u3"], C.Abstained)
        self.assertEqual(out["claims"]["u3"].cause, "invalid_output")
        # …and everything gathered so far is still there, as claims.
        self.assertIsInstance(out["claims"]["u2"], C.U2Classification)
        self.assertEqual(len(out["claims"]), 8)

    def test_the_rounds_are_actually_PARALLEL(self):
        # Claimed in three places and true in none: the first version
        # blocked on each future before returning, so peak concurrency
        # was 1 and eight serial steps blew both of §8.1's numbers.
        live, peak, lock = [0], [0], threading.Lock()
        def call(step, prompt, on_progress):
            with lock:
                live[0] += 1
                peak[0] = max(peak[0], live[0])
            on_progress()
            time.sleep(0.15)
            with lock:
                live[0] -= 1
            return _claim(step)
        self._run(call)
        self.assertGreater(peak[0], 1,
                           "round 2 ran its four steps one after another "
                           "— the DAG the law sizes its budget on is not "
                           "the DAG that was built")

    def test_a_degraded_LATER_round_still_frees_the_card_in_time(self):
        # THE PROMISE, measured where it actually lives. The first
        # timing test hung EVERY step, so U1 abstained, the gate broke,
        # and it timed exactly one budget — never reaching the rounds
        # where the breach was.
        saved = dict(P.BUDGETS)
        P.BUDGETS["first_progress_seconds"] = 0.4
        try:
            def call(step, prompt, on_progress):
                if step == "u1":
                    on_progress()
                    return _claim(step)
                time.sleep(30)            # rounds 2 and 3 hang
                return _claim(step)
            started = time.monotonic()
            out = self._run(call)
            elapsed = time.monotonic() - started
        finally:
            P.BUDGETS["first_progress_seconds"] = saved["first_progress_seconds"]
        # TIGHTENED FROM 3.0, which witnessed nothing: a door mutated
        # the shared deadline back to per-step deadlines and all 19
        # tests still passed — shipped 0.441s, reverted 1.671s, ceiling
        # 3.0, both green. The headline cure of this whole commit had no
        # witness. One hung round at a 0.4s budget is ~0.44s (the
        # breaker then skips round 3); four serialised deadlines are
        # ~1.67s. The ceiling now sits between them.
        self.assertLess(elapsed, 1.0,
                        f"the card waited {elapsed:.1f}s — a whole round "
                        "must share ONE first-progress deadline, not "
                        "serialise four of them")
        self.assertEqual(len(out["claims"]), 8, "nothing may be lost")

    def test_a_missing_model_pin_or_prompt_is_REFUSED_not_defaulted(self):
        # Silent defaults wrote ("fake-model","v0") and sha256(b"") into
        # a table that is immutable-at-rest, so a caller who forgot
        # sealed a permanent falsehood into the row §6.6 and AC-9 make
        # the answer to "what did the system know at time T?".
        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step)
        with self.assertRaises(TypeError):
            P.run_pipeline(self.conn, tenant_id=T, card_id=self.card,
                           call=call, prompts={"u1": "p"},
                           taxonomy_release="issue-taxonomy/v0",
                           input_refs=["report:1"])
        with self.assertRaises(ValueError):
            P.run_pipeline(self.conn, tenant_id=T, card_id=self.card,
                           call=call, prompts={}, input_refs=["report:1"],
                           taxonomy_release="issue-taxonomy/v0",
                           model_for=lambda s: ("m", "v"))

    def test_the_pipeline_seals_its_own_verdict(self):
        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step)
        self._run(call)
        literals = [r[0] for r in self._q(
            "SELECT literal FROM spine.event_staging WHERE card_id = %s",
            self.card)]
        self.assertIn("understand.pipeline_completed", literals)

    def test_a_degraded_pipeline_seals_DEGRADED_not_completed(self):
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u6":
                raise RuntimeError("nope")
            return _claim(step)
        self._run(call)
        literals = [r[0] for r in self._q(
            "SELECT literal FROM spine.event_staging WHERE card_id = %s",
            self.card)]
        self.assertIn("understand.pipeline_degraded", literals)
        self.assertNotIn("understand.pipeline_completed", literals)

    # ── C5-5 · U5 IS SKIPPED UNTIL RECALL EXISTS ──────────────────────
    def test_U5_IS_NEVER_ASKED_and_the_ROW_SAYS_SO(self):
        """Founder ruling C5-5: *"There is no pgvector search, no
        episodic store, no rule keys — so the step abstains structurally
        with an honest seal ('no candidate list was available') and costs
        NOTHING, rather than paying for a model call on a question the
        system cannot ask."*

        The step was dispatched on every card, and the only answer it
        could give was an empty list it had never been given the means to
        fill.

        SABOTAGE DRIVEN: emptying `STEPS_WITHOUT_AN_INPUT` — i.e. the
        shape at tip `d672168` — REDS this on U5 reaching the fake.
        """
        asked = []

        def call(step, prompt, on_progress):
            on_progress()
            asked.append(step)
            return _claim(step)

        out = self._run(call)
        self.assertNotIn("u5", asked, "U5 was PAID FOR on a question the "
                                      "system cannot ask")
        self.assertEqual(sorted(asked), ["u1", "u2", "u3", "u4", "u6", "u7",
                                         "u8"])
        # THE SEAL IS HONEST, AND IT IS STILL THERE. A skipped step that
        # sealed nothing would leave the record silent about a step the
        # DAG contains.
        u5 = out["claims"]["u5"]
        self.assertIsInstance(u5, C.Abstained)
        self.assertEqual(u5.cause, "not_dispatched")
        self.assertEqual(u5.failure_kind, P.NO_INPUT_KIND)
        self.assertEqual(u5.detail, "no candidate list was available")
        row = self._q("SELECT tokens_in, tokens_out, latency_ms, output "
                      "FROM spine.ai_runs WHERE card_id = %s AND step = 'u5'",
                      self.card)[0]
        self.assertEqual(row[:3], (None, None, None),
                         "a step that never left the process billed tokens "
                         "or claimed a latency")
        # `failure_kind` SURVIVES the seal (it is not prose), so the
        # unerasable row can tell this apart from the OS refusing a
        # thread — which shares the cause word.
        self.assertEqual(row[3]["failure_kind"], P.NO_INPUT_KIND)

    def test_a_SKIPPED_U5_neither_DEGRADES_the_pass_nor_PULLS_A_HUMAN(self):
        """**THE LOAD-BEARING HALF.** `_needs_an_operator` returns True
        for ANY abstention and `degraded` collects every one, so a U5
        that abstains on every card would route EVERY card in the system
        to `triage_review`, make `pipeline_completed` unreachable, and
        publish an outage word (`not_dispatched` is in
        `card_triage_signals`' §5.1a(iv) set) in the record of every
        healthy pass.

        SABOTAGE DRIVEN: deleting the `_structurally_skipped` guard from
        `_needs_an_operator` REDS the route; deleting it from the
        `degraded` append REDS the literal and `steps_degraded`.
        """
        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step)

        out = self._run(call)
        self.assertEqual(out["route"], "continue")
        self.assertEqual(out["degraded"], [])
        self.assertEqual(out["causes"], [])
        payload = self._q(
            "SELECT payload FROM spine.event_staging WHERE card_id = %s "
            "AND literal = 'understand.pipeline_completed'", self.card)[0][0]
        self.assertEqual(payload["steps_degraded"], [])
        self.assertIs(payload["needs_operator"], False)
        # AND THE OUTAGE WORD IS NOT IN THE RECORD OF A HEALTHY PASS.
        # `card_triage_signals` floors an LEP card once four steps
        # degrade, so a free +1 on every card would push three real
        # failures over §5.1a(iv)'s line.
        self.assertNotIn("cause", payload)

    def test_a_REAL_not_dispatched_STILL_degrades_and_routes(self):
        """The NEGATIVE the exclusion owes. `not_dispatched` also means
        the OS refused a thread — a genuine failure that must still
        reach a human. The guard reads the (cause, failure_kind) PAIR
        for exactly this reason.

        SABOTAGE DRIVEN: widening `_structurally_skipped` to
        `claim.cause == "not_dispatched"` alone REDS this — the thread
        refusal is silently swallowed and the card sails through as
        `continue`.
        """
        real = C.Abstained(cause="not_dispatched")
        self.assertFalse(P._structurally_skipped(real))
        self.assertTrue(P._needs_an_operator({"u3": real}, {}))
        skip = C.Abstained(cause="not_dispatched",
                           failure_kind=P.NO_INPUT_KIND)
        self.assertTrue(P._structurally_skipped(skip))
        self.assertFalse(P._needs_an_operator({"u5": skip}, {}))

    def test_the_SKIP_is_decided_BEFORE_the_CIRCUIT_is_ASKED(self):
        """ORDER OF OPERATIONS, and what it decides is what the
        unerasable row SAYS. Placed after `health.admit()`, a skipped
        step takes the circuit's answer instead of its own: on a
        half-open round U5 seals `breaker_open` — a word in
        `card_triage_signals`' §5.1a(iv) OUTAGE set — for a step nobody
        was ever going to ask.

        **THE PROBE-ORPHAN HAZARD IS NOT WITNESSED HERE BECAUSE IT IS
        NOT CONSTRUCTIBLE, AND THIS DOCSTRING SAID OTHERWISE UNTIL IT
        WAS DRIVEN.** `admit` spends the single half-open token, and a
        stranded token is the harm `release_probe` undoes — but U5 is
        the LAST member of round 2, so `u2` always takes the probe
        first and U5 can never hold it. What this test drives is the
        CAUSE WORD, not the token.

        SABOTAGE DRIVEN: moving the `STEPS_WITHOUT_AN_INPUT` check below
        `health.admit()` REDS this — U5's row reads `breaker_open`.
        """
        health = P.ProviderHealth()
        health.opened_at = health.clock() - BREAKER_OPEN - 1
        before = health.probing
        self.assertFalse(before)

        def call(step, prompt, on_progress):
            on_progress()
            return _claim(step)

        # Round 2 is where U5 lives, and a half-open round refuses every
        # sibling after the one that takes the probe. U5 must not be
        # among them: it was never going to be asked.
        self._run(call, health=health)
        self.assertNotIn("u5", [r[0] for r in self._q(
            "SELECT step FROM spine.ai_runs WHERE card_id = %s AND "
            "output->>'cause' = 'breaker_open'", self.card)],
            "the skipped step sealed an OUTAGE word for a question the "
            "system was never going to ask")

    def test_RECALL_HAS_NO_PRODUCER_and_this_REDS_the_DAY_ONE_LANDS(self):
        """**THE PIN THAT MAKES THE SWITCH UN-ROTTABLE.** C5-5 ends *"It
        turns on when recall lands."* A constant cannot notice that
        happening, and a `recall=` seam with zero producers would be an
        invented shape guessing at a design nobody has ruled. So the
        measurement itself is the guard: §5.1 gives U5 *"pgvector recall
        over episodic store + rule keys"*, and the day any of that
        appears in a migration THIS test REDS and names the one line to
        change.

        Note the container image is already `pgvector/pgvector:pg18` —
        the extension is AVAILABLE and simply never created, so this
        scans for the migration that would use it, not for the image.
        """
        found = []
        for mig in sorted((pathlib.Path(__file__).resolve().parents[3]
                           / "db" / "migrations").glob("[0-9]*.sql")):
            body = strip_comments(mig.read_text()).lower()
            for token in ("extension vector", "extension if not exists vector",
                          "vector(", "episodic", "halfvec", "ivfflat", "hnsw"):
                if token in body:
                    found.append((mig.name, token))
        self.assertEqual(
            found, [],
            "A RECALL PRODUCER HAS LANDED — U5 has an input now. Delete "
            "'u5' from `pipeline.STEPS_WITHOUT_AN_INPUT` (and re-record "
            "the golden set), then delete this assertion's premise: "
            f"{found!r}")
        self.assertEqual(P.STEPS_WITHOUT_AN_INPUT, frozenset({"u5"}),
                         "the skip set changed without this pin moving")

    # ── C5-6 → COUNCIL 6 RULING 1 · THE QUESTION IS THE RESPONDER'S ───
    def test_a_CLARIFYING_QUESTION_under_a_DANGER_SIGNAL_is_KEPT_and_MARKED(self):
        """**RE-GRADED AS AN EVENT, 2026-08-20** — council 6 ruling 1 +
        `A46-RAT 2026-08-20` (vault records
        `2026-08-20-council-6-the-stop-resolved.md`,
        `2026-08-20-A46-two-sentences.md`).

        **THE OLD EXPECTATION, RECORDED RATHER THAN DELETED.** This test
        was `test_a_CLARIFYING_QUESTION_under_a_DANGER_SIGNAL_is_REFUSED`
        and it asserted, on each of the three danger signals: `u6` is
        `Abstained`, `cause == "invalid_output"`, `failure_kind ==
        "clarify_under_danger"`, the sealed `ai_runs` row carries that
        kind, and `route == "triage_review"`. It was C5-6's enforcement
        half (*"one question or none; and `null` — ask nothing — when the
        person may be in danger"*), and it was RIGHT for the ruling it
        was written under.

        **THE RULING THAT REPLACED IT**, his sentence, verbatim: *"Always
        draft the single most useful clarifying question for the
        responder's packet — even when danger means it must never be sent
        to the reporter. The question travels with the card to the human
        who is coming; it never goes back to the person who may be in
        danger."* So the refusal is gone and the assertions invert: the
        claim is KEPT WHOLE, and the pass seals the fact that this
        question is the responder's.

        Each of the three signals is still driven ALONE, so no one of
        them can be carrying the others.

        SABOTAGE DRIVEN: dropping any single term from
        `_may_be_in_danger` REDS that term's subTest and leaves the other
        two green; deleting the `clarify_responder_only` argument at the
        seal REDS all three.
        """
        cases = {
            "u1.emergency_like": ("u1", {"emergency_like": True}),
            "u4.urgency=urgent": ("u4", {"urgency": "urgent"}),
            "u4.urgency=critical": ("u4", {"urgency": "critical"}),
        }
        for name, (signal_step, over) in cases.items():
            with self.subTest(name):
                self.setUp()                     # a fresh card per case

                def call(step, prompt, on_progress, _s=signal_step, _o=over):
                    on_progress()
                    if step == "u6":
                        return _claim("u6", drafted_question=(
                            "Which floor are you on?"))
                    if step == _s:
                        return _claim(step, **_o)
                    return _claim(step)

                out = self._run(call)
                u6 = out["claims"]["u6"]
                self.assertIsInstance(
                    u6, C.U6MissingInfo,
                    "the responder's question was refused — council 6 "
                    "ruling 1 requires it to be drafted, and the step's "
                    "`missing` list died with it under the old law")
                self.assertEqual(u6.drafted_question,
                                 "Which floor are you on?",
                                 "the machine rewrote the mind's answer")
                # THE MACHINE-FACT, IN THE UNERASABLE ROW: this question
                # may never go back to the person who reported it.
                payload = self._pipeline_event()
                self.assertTrue(
                    payload.get("clarify_responder_only"),
                    "the pass drafted a question under a danger signal "
                    "and the record does not say it is the responder's")
                # AND THE PROSE STILL NEVER REACHES THE SEALED ROW (F-10,
                # untouched by this ruling): the question exists on the
                # claim, and `ai_runs` keeps none of it.
                row = self._q("SELECT output FROM spine.ai_runs WHERE "
                              "card_id = %s AND step = 'u6'", self.card)[0][0]
                self.assertNotIn("drafted_question", row)

    def test_a_pass_with_NO_DANGER_seals_NO_responder_only_FACT(self):
        """**THE NEGATIVE HALF, BORN WITH THE FACT IT GUARDS.** A key
        written on every pass would say nothing at all, and a
        `clarify_responder_only: false` on the ordinary majority of cards
        would read as a determination somebody made about them. The
        ordinary card carries a question and no danger signal, so the
        fact must be ABSENT — not false."""
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u6":
                return _claim("u6", drafted_question="Which light is it?")
            return _claim(step)

        self._run(call)
        payload = self._pipeline_event()
        self.assertNotIn("clarify_responder_only", payload)

    def test_NO_SEND_PATH_MAY_CONSUME_the_drafted_question(self):
        """**THE STRUCTURAL WITNESS COUNCIL 6's RULING 1 NEEDS, AND IT IS
        REAL TODAY RATHER THAN ASPIRATIONAL** (`A46-RAT 2026-08-20`).

        The ruling's forbidden act is one this repo cannot yet commit:
        *"it never goes back to the person who may be in danger"*, and
        no send, notify or compose path reads `drafted_question` at all —
        measured, not assumed. A law with nothing to enforce is a law
        that quietly stops existing, so the ABSENCE is pinned: the day a
        clarify send is built, this witness reds in the builder's face
        and they meet the boundary before the wire does. Then, and only
        then, is this test re-graded — against a send path that reads the
        machine-fact `clarify_responder_only` and refuses the reporter.

        THE SCAN IS NAMED, NOT GLOBBED, so it cannot go vacuous: every
        module below is asserted to EXIST before it is read. A renamed
        package would otherwise silently scan nothing and pass.
        — **RETIRED 2026-08-20. THE NAMED LIST WAS THE HOLE.** It named six
        directories and one of them, `send/`, HAS NEVER EXISTED — the loop
        skipped it silently, which is the exact vacuity the paragraph above
        claimed to prevent. Worse, the four it did read are not the surface:
        `statespec/model.py` is where `notice.clarify_sent` is DECLARED, and
        it was never scanned; nor were `triage/`, `intake/`, `store/`,
        `proof/`, `assign/`, `criteria/`, `worker.py` or `walk.py`. 36 files
        were read where 66 exist. The scan is now the SPINE, minus its own
        tests (which quote `drafted_question` to pin what they measure) and
        minus `understand/`, which is where the question is lawfully DRAFTED
        and therefore the one place it must appear. Vacuity is pinned by
        asserting the modules that were MISSING are now IN the scan — a
        named floor under a globbed sweep, which is what the first version
        should have been.
        """
        root = pathlib.Path(__file__).resolve().parents[1]
        #: `tests/` quotes the field to pin the law; `understand/` is where
        #: the mind lawfully drafts it. Everything else in the spine is a
        #: place this question must never reach.
        exempt = (root / "tests", root / "understand")
        scanned = [p for p in sorted(root.rglob("*.py"))
                   if not any(p.is_relative_to(d) for d in exempt)]
        # NOT VACUOUS, and named rather than counted: these are the modules
        # the old list MISSED. `statespec/model.py` declares
        # `notice.clarify_sent`; `worker.py` and `walk.py` drive the loops.
        # If any of them stops being scanned, this witness has narrowed and
        # says so here rather than passing quietly.
        rel = {str(p.relative_to(root)) for p in scanned}
        for must in ("statespec/model.py", "worker.py", "walk.py",
                     "notify/compose.py", "api/console_api.py",
                     "store/fold.py", "triage/order.py"):
            self.assertIn(must, rel,
                          "the spine moved; re-point this witness")
        self.assertGreater(len(scanned), 50)
        offenders = [str(p.relative_to(root)) for p in scanned
                     if "drafted_question" in p.read_text()]
        self.assertEqual(
            offenders, [],
            "A SEND-SIDE PATH NOW READS `drafted_question` — council 6 "
            "ruling 1 (A46-RAT 2026-08-20) forbids the question ever "
            "going back to the person who reported it when the card "
            "carries a danger signal. Read `clarify_responder_only` off "
            "the pass's sealed event and refuse the reporter, then "
            "re-grade this witness against that path: " + str(offenders))

    def test_SAFETY_ADJACENT_ALONE_is_NOT_DANGER_and_the_QUESTION_SURVIVES(self):
        """**THE NEGATIVE CONTROL, AND IT IS THE ONE THE GOLDEN CASE
        WROTE.** `safety_adjacent` was in the danger predicate for one
        run. It reads *"a person's safety is anywhere NEAR this"*, its
        own ratified instruction is "lean toward true", and it answers
        Q-38's question — may a notice override a routine opt-out — not
        this one.

        The shape below is `golden/aspen_elevator.json` exactly:
        `safety_adjacent: true`, `urgency: elevated`, and the drafted
        question *"How long has the elevator been out?"* — a kind and
        useful thing to ask a person waiting for a lift, who is not in a
        stairwell. The committed case routed `triage_review` against its
        expected `continue`, which is how the over-read was caught.

        SABOTAGE DRIVEN: putting `safety_adjacent` back into
        `_may_be_in_danger` REDS this AND reds
        `test_replay.GoldenSetTest`.

        **RE-GRADED AS AN EVENT, 2026-08-20 — council 6 ruling 1 +
        `A46-RAT 2026-08-20`.** The old expectations (the claim survives,
        `route == "continue"`) are unchanged and still asserted, but they
        stopped DISCRIMINATING the moment the question began surviving
        danger too: a negative control that cannot fail is decoration.
        What separates this card from a dangerous one now is the sealed
        machine-fact, so the assertion moved there — `safety_adjacent`
        ALONE must seal NO `clarify_responder_only`, because proximity to
        safety is still not danger and this question may still be sent.
        """
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u6":
                return _claim("u6", drafted_question=(
                    "How long has the elevator been out?"))
            if step == "u4":
                return _claim("u4", urgency="elevated", safety_adjacent=True)
            return _claim(step)

        out = self._run(call)
        u6 = out["claims"]["u6"]
        self.assertIsInstance(u6, C.U6MissingInfo)
        self.assertEqual(u6.drafted_question,
                         "How long has the elevator been out?")
        self.assertEqual(out["route"], "continue")
        payload = self._pipeline_event()
        self.assertNotIn("clarify_responder_only", payload,
                         "safety-adjacent ALONE was read as danger — the "
                         "over-read the golden case threw out, back "
                         "through the machine-fact instead of the refusal")

    def test_ASKING_NOTHING_under_danger_is_the_RULED_ANSWER_not_a_refusal(self):
        """`null` IS the ruling. A U6 that returns no question on a
        dangerous card must sail through as a lawful claim — refusing it
        too would punish the model for obeying.

        **STILL TRUE AFTER A46, AND WORTH SAYING WHY** (council 6 ruling
        1 + `A46-RAT 2026-08-20`). Under C5-6 `null` was the ORDERED
        answer on a dangerous card; under the new law the question is
        drafted for the responder instead. What did not change is that
        `null` stays LAWFUL — his U6 text keeps *"null if you have
        nothing worth asking"*, and `ds.nothing_missing.*` grades exactly
        that judgment. A pass with no question also seals no
        `clarify_responder_only`: there is no question to keep away from
        anyone."""
        def call(step, prompt, on_progress):
            on_progress()
            if step == "u1":
                return _claim("u1", emergency_like=True)
            if step == "u6":
                return _claim("u6", missing=["which lift"])
            return _claim(step)

        out = self._run(call)
        self.assertIsInstance(out["claims"]["u6"], C.U6MissingInfo)
        self.assertIsNone(out["claims"]["u6"].drafted_question)
        payload = self._pipeline_event()
        self.assertNotIn("clarify_responder_only", payload)


#: `BREAKER["open_seconds"]` at import time — read once so a test that
#: arms a half-open circuit cannot drift from the module's own value.
BREAKER_OPEN = P.BREAKER["open_seconds"]


class TheCardDeadlineIsTheCardsOwnClock(unittest.TestCase):
    """**D-135 — the per-card deadline, witnessed at the seam it cuts.**
    The AC-5 landing test above is the end-to-end witness; these two
    legs pin the mechanism: the wait returns HIS word when the card's
    promise comes due (even against a live, dribbling provider), and an
    abandoned step never feeds the breaker."""

    def test_the_CARD_promise_outranks_a_LIVE_provider(self):
        slot = P._Slot(started=time.monotonic())
        # dribble progress forever; the card deadline must still end it
        slot.last_progress_at = time.monotonic()
        t0 = time.monotonic()
        got = P._wait_alive(slot, t0, t0 + 30.0, wait_until=t0 + 0.2)
        self.assertEqual(got, "card_deadline")
        self.assertLess(time.monotonic() - t0, 2.0,
                        "the wait outlived the card deadline by seconds")

    def test_a_step_AT_the_deadline_is_HANDED_BACK_never_sampled(self):
        """TWO-PHASE (D-137): a step still on the wire at the card
        deadline is not abandoned — `_await_round` hands it back for the
        land-and-continue, and the breaker hears NOTHING at the sentinel
        (a witness caught D-135's sentinel-time silence-record
        double-sampling a hung slot — once at the sentinel, once at its
        own expiry). The slot's OWN resolution in the re-await is the
        one sample the window ever sees. Both shapes, silent and
        dribbling, hand back identically."""
        for progressed in (False, True):
            with self.subTest(progressed=progressed):
                health = P.ProviderHealth()
                slot = P._Slot(started=time.monotonic())
                t0 = time.monotonic()
                if progressed:
                    slot.last_progress_at = t0 + 0.05
                out, handed = P._await_round(
                    {"u1": slot}, health, t0, {}, wait_until=t0 + 0.1)
                self.assertIn("u1", handed)
                self.assertNotIn("u1", out)
                self.assertEqual(health.outcomes, [],
                                 "the sentinel sampled the breaker — "
                                 "the slot's own resolution would then "
                                 "be a second sample for one call")


if __name__ == "__main__":
    unittest.main()


class DegradedLandingTest(unittest.TestCase):
    """G-15 piece 2 leg 1 — AC-5's degraded landing. RED-FIRST.

    §5.8's degraded-mode row: "U-steps time out → cards to
    `triage_review` **raw within seconds**; intake unaffected". Until
    now `run_pipeline` COMPUTED `route: "triage_review"` and did nothing
    with it — **nothing in production has ever set `cards.base`**, so no
    card has ever left `received`, `triage_order` returns empty in
    production, and the §5.1a floor has never run on real data.

    The witness to protect is `test_the_move_and_its_seal_are_ATOMIC`:
    §5.7 requires the domain mutation and its proof-event staging row to
    commit in ONE transaction. A card that moved with no event, and an
    event for a move that did not happen, are both worse than neither.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _card(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (db_util.TENANT,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, content_text, "
                "provenance, intake_priority) VALUES (%s, %s, 'member_web', "
                "'unverified', 'the lift is stuck', '{}', 'normal')",
                (db_util.TENANT, card))
        return card

    def _run(self, card):
        """Every step abstains — the model is down, which is the exact
        condition §5.8's degraded row is written for."""
        def dead(step, prompt, on_progress):
            raise P.CallAborted("hard_timeout")
        return P.run_pipeline(
            self.conn, tenant_id=db_util.TENANT, card_id=card, call=dead,
            prompts={s: f"prompt for {s}" for s in C.STEPS},
            input_refs=["report:1"],
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

    def _base(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (db_util.TENANT, card))
            return cur.fetchone()[0]

    def _run_with(self, card, call):
        return P.run_pipeline(
            self.conn, tenant_id=db_util.TENANT, card_id=card, call=call,
            prompts={s: f"prompt for {s}" for s in C.STEPS},
            input_refs=["report:1"],
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

    def _row(self, card):
        from packages.spine.console.queue import read_queue
        page = read_queue(self.conn, tenant_id=db_util.TENANT)
        return next((r for r in page.rows if r.card_id == card), None), page

    def test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end(self):
        """**EVERY `understood` ASSERTION IN THE SUITE WAS A HAND-WRITTEN
        PAYLOAD THAT OMITTED THE KEY THAT DECIDES IT.** `test_console.py`
        seeds `understand.pipeline_completed` carrying only `_actor`, so
        `needs_operator` is absent and the `declined` branch cannot match
        however it is written. A door hardcoded
        `"needs_operator": True` in `_seal_pipeline` — making EVERY
        cleanly-understood card report that the model handed it back to a
        human — and the mutant **SURVIVED 0/2 against 316 green tests.**

        Nothing ran the real pipeline cleanly and read the state back.
        This does. The harm the mutant causes is the one
        `_needs_an_operator`'s own docstring names: "an inbox that cries
        wolf is how the real card gets missed."
        """
        card = self._card()

        def clean(step, prompt, on_progress):
            on_progress()
            return _claim(step)

        out = self._run_with(card, clean)
        self.assertEqual(out["route"], "continue",
                         "the fixture did not produce a clean pass, so "
                         "this cannot discriminate `understood`")
        self.assertFalse(out["degraded"])
        row, page = self._row(card)
        self.assertIsNotNone(row, "the card never reached the queue")
        self.assertEqual(
            row.assist_state, "understood",
            "the model read this card, resolved it, and asked for no "
            "human — and the console says otherwise")
        # NO BANNER ASSERTION HERE, deliberately. The banner is a
        # QUEUE-WIDE signal and this class shares one tenant across
        # fourteen tests, several of which land degraded cards on
        # purpose — so `assertIsNone(page.assist_banner)` cannot reach
        # its own condition and would be asserting the run order, not
        # the law. The clean-queue leg belongs where the tenant is
        # controlled, and `test_console.py` already carries it on T2.
        self.assertIsNotNone(page, "the queue read returned nothing")

    def test_a_DEGRADED_card_stays_DEGRADED_after_a_DECLINED_rerun(self):
        """**THE PRECEDENCE `0026` CREATES IS THE ONE IT DID NOT
        WITNESS.** Its own header argues "DECLINED beats UNDERSTOOD, for
        the same reason degraded beats completed" — and then the test
        written for it used a fully CLEAN re-run, which seals
        `needs_operator=false`, so the `declined` branch could not match
        whatever its position. It discriminated `raw_degraded` vs
        `understood` — **0025's** pair — while `0026's` own pair,
        `raw_degraded` vs `declined`, went unguarded and a door's
        `E1-LIVE-precedence-declined-beats-degraded` SURVIVED 0/2.

        **The harm is a SILENT SAFETY BANNER.** §5.8's banner is
        `raw_degraded`-only, so swapping the two branches makes this card
        read `declined` and the page go quiet while a raw card waits —
        exactly the failure the same commit cured one level up.

        The card is reachable through the real pipeline, not by seeding:
        a degraded run, then a re-run where every step answers but U3's
        top two candidates are inseparable — §5.1's "ambiguity above
        threshold → operator disambiguation task; never a guessed
        entity". The model ANSWERED and DECLINED to resolve. The earlier
        doubt still governs.
        """
        from packages.spine.console.queue import ASSIST_DEGRADED_BANNER

        card = self._card()
        self._run(card)                       # every step abstains
        self.assertEqual(self._base(card), "triage_review")

        def answers_but_declines(step, prompt, on_progress):
            on_progress()
            if step == "u3":
                # 0032's ids (F-3), and load-bearing HERE: this witness
                # needs U3 to ANSWER and decline to resolve. A phantom
                # pair makes it ABSTAIN instead, which degrades the
                # re-run and puts `assertFalse(out["degraded"])` on the
                # wrong pair entirely.
                return _claim("u3", candidates=[
                    {"entity_ref": "bldg-aspen", "rank": 1,
                     "score": 0.51},
                    {"entity_ref": "bldg-cedar", "rank": 2,
                     "score": 0.50}])
            return _claim(step)

        out = self._run_with(card, answers_but_declines)
        self.assertFalse(
            out["degraded"],
            "the re-run degraded, so it sealed `pipeline_degraded` and "
            "this witnesses the OLD pair again instead of the new one")
        self.assertEqual(
            out["route"], "triage_review",
            "the re-run did not DECLINE, so the `declined` branch cannot "
            "match and the precedence is untested")

        row, page = self._row(card)
        self.assertEqual(
            row.assist_state, "raw_degraded",
            "a card whose understanding is in doubt now reads as one the "
            "model merely handed back — the doubt is the fact that "
            "governs, and it has been overwritten")
        self.assertEqual(
            page.assist_banner, ASSIST_DEGRADED_BANNER,
            "§5.8's banner went SILENT while a raw card waits: the "
            "banner fires on `raw_degraded` alone, so losing this "
            "precedence costs the operator the warning entirely")

    def test_a_DEGRADED_run_lands_the_card_in_triage_review(self):
        """The transition AC-5 names, and the ONLY one this piece builds:
        the state machine's `pipeline_abstain`, §5.9 understanding →
        triage_review (abstention/timeout/breaker)."""
        card = self._card()
        self.assertEqual(self._base(card), "received")
        self._run(card)
        self.assertEqual(
            self._base(card), "triage_review",
            "the pipeline computed route='triage_review' and left the card "
            "in `received` — so the operator's triage queue, which filters "
            "on that state, is empty at exactly the hour §5.1a exists for")

    def test_the_move_and_its_seal_are_ATOMIC(self):
        """§5.7. A card that moved with no event is an unexplained state
        change in an append-only system; an event for a move that did not
        happen is a record of something that is not so."""
        card = self._card()
        self._run(card)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging WHERE "
                "tenant_id = %s AND card_id = %s AND literal = "
                "'understand.pipeline_degraded'", (db_util.TENANT, card))
            sealed = cur.fetchone()[0]
        self.assertEqual(sealed, 1)
        self.assertEqual(self._base(card), "triage_review")

    def test_a_FAILED_seal_rolls_the_card_move_BACK(self):
        """THE ACTUAL ATOMICITY WITNESS. The test above asserts both the
        move and the seal HAPPENED — which a non-atomic implementation
        also passes, because on the happy path two transactions look
        exactly like one. §5.7 is about the UNHAPPY path.

        **AND THE SECOND VERSION WAS BLIND BY CONSTRUCTION.** It failed
        the INSERT with an unknown literal — but `_seal_pipeline` does
        INSERT then UPDATE, so failing the first statement means the
        second never runs, transaction or no transaction. A door
        measured it: dropping `conn.transaction()` entirely SURVIVED the
        full 307-test suite 0/2, while the commit message claimed
        "caught 2/2". The property was real and guarded by nothing.

        **The failure has to be on the SECOND statement**, which is the
        direction where ordering makes atomicity load-bearing. A card
        that is NOT in `understanding` makes the CAS match zero rows and
        the landing raise — after the event is already staged. One
        transaction: the event is gone. Two: an event survives for a
        move that never happened, which is the corruption this docstring
        names."""
        card = self._card()          # base = 'received', not 'understanding'
        with self.assertRaises(ValueError):
            P._seal_pipeline(self.conn, db_util.TENANT, card,
                             "understand.pipeline_degraded", ["u1"], ["x"],
                             gated=False, route="triage_review")
        self.assertEqual(self._base(card), "received")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s",
                        (db_util.TENANT, card))
            self.assertEqual(
                cur.fetchone()[0], 0,
                "the proof event SURVIVED a landing that raised — a record "
                "of something that is not so, in an append-only store")

    def test_a_FAILED_EVENT_rolls_the_card_move_BACK_too(self):
        """**THE MIRROR LEG, and §5.7's FIRST-named failure — the one
        that had no witness at all.** §5.7 names two: *"A card that moved
        with no event is an unexplained state change in an append-only
        system; an event for a move that did not happen is a record of
        something that is not so."* The test above catches only the
        SECOND. A door proved the first was unguarded:
        `G2-move-BEFORE-seal-transaction-DROPPED` — reorder the two
        statements AND drop `conn.transaction()` — SURVIVED 0/2.

        **WHY ONE LEG CANNOT COVER BOTH, which is the whole lesson.**
        Whichever statement runs FIRST, failing it means the second never
        runs, and a witness aimed at that failure is blind whether the
        transaction is there or not. So the leg above fails the CAS
        (live while the order is INSERT-then-UPDATE) and this one fails
        the INSERT with a card that CAN move (live while the order is
        UPDATE-then-INSERT). **Each is trivially-true in the other's
        order — which is exactly why both must exist.** Reordering the
        production statements now moves the guard from one leg to the
        other instead of switching it off.

        The card is put in `understanding` on purpose: with a card in
        `received` the CAS would match nothing and this would degenerate
        into the leg above.
        """
        card = self._card()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = 'understanding' "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (db_util.TENANT, card))
        self.assertEqual(self._base(card), "understanding",
                         "the fixture did not reach the state where the "
                         "move CAN succeed, so nothing here is load-bearing")

        # An unknown literal fails the INSERT: `event_staging.literal`
        # is an FK onto `spine.event_literals` (0002). The move is the
        # statement that must not survive it.
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            P._seal_pipeline(self.conn, db_util.TENANT, card,
                             "understand.NOT_A_REAL_LITERAL", ["u1"], ["x"],
                             gated=False, route="triage_review")

        self.assertEqual(
            self._base(card), "understanding",
            "the card MOVED and its proof event did not — an unexplained "
            "state change in an append-only system, which is the first "
            "failure §5.7 names and the one nothing was watching")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s",
                        (db_util.TENANT, card))
            self.assertEqual(cur.fetchone()[0], 0)

    def test_TWO_CONCURRENT_passes_on_one_card_cannot_BOTH_run(self):
        """§5.3's create LEASE — **one writer per card, ever** — applied
        to the understand pass.

        A door measured its absence: two `run_pipeline` calls on one
        card, two threads on a barrier, separate connections, **both ran
        to completion**. Sixteen provider calls, TWO sealed
        `pipeline_completed` outcomes for one card, in a store that
        forbids repair. `enter_understanding`'s CAS is atomic for the
        TRANSITION and provides no mutual exclusion — and the
        `FOR UPDATE` it replaced at least serialised a transactional
        caller. The cure removed a lock without replacing what it did.

        This drives the REAL seam: two real connections, a real barrier,
        the real `run_pipeline`. Asserting the sealed record rather than
        the return values, because the record is what cannot be
        repaired: **eight `ai_runs` rows, not sixteen; one outcome, not
        two.**
        """
        card = self._card()
        other = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with other.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (db_util.TENANT,))

            barrier = threading.Barrier(2)
            outcomes: dict[int, BaseException | None] = {}

            def worker(idx, conn):
                def slow(step, prompt, on_progress):
                    on_progress()
                    time.sleep(0.05)     # wide enough to overlap for real
                    return _claim(step)
                barrier.wait(timeout=10)
                try:
                    P.run_pipeline(
                        conn, tenant_id=db_util.TENANT, card_id=card,
                        call=slow,
                        prompts={s: f"prompt for {s}" for s in C.STEPS},
                        input_refs=["report:1"],
                        taxonomy_release="issue-taxonomy/v0",
                        model_for=lambda s: ("claude-haiku-4-5", "20251001"))
                    outcomes[idx] = None
                except BaseException as exc:      # noqa: BLE001 — recorded
                    outcomes[idx] = exc

            threads = [threading.Thread(target=worker, args=(i, c))
                       for i, c in ((1, self.conn), (2, other))]
            for t in threads:
                t.start()
            for t in threads:
                t.join(timeout=60)

            refused = [e for e in outcomes.values() if e is not None]
            self.assertEqual(len(outcomes), 2, "a worker never finished")
            self.assertEqual(
                len(refused), 1,
                f"expected exactly one pass to be refused, got {outcomes!r} "
                "— two concurrent passes on one card BOTH ran, and the "
                "card now carries two competing sealed outcomes")

            with self.conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.ai_runs WHERE "
                            "tenant_id = %s AND card_id = %s",
                            (db_util.TENANT, card))
                runs = cur.fetchone()[0]
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging WHERE "
                    "tenant_id = %s AND card_id = %s AND literal LIKE "
                    "'understand.pipeline_%%'", (db_util.TENANT, card))
                sealed = cur.fetchone()[0]
            self.assertEqual(runs, 8,
                             f"{runs} `ai_runs` rows for one card — a second "
                             "pass spent the provider again and sealed the "
                             "result permanently")
            self.assertEqual(sealed, 1,
                             f"{sealed} pipeline outcomes sealed for one "
                             "card; nothing says which one governs")
        finally:
            other.close()

    def test_a_CALLER_HELD_TRANSACTION_is_refused_even_on_AUTOCOMMIT(self):
        """**THE CASE THE `autocommit` CHECK COULD NOT SEE.**

        The precondition's own comment named the hazard as "a
        caller-held transaction", and then tested `conn.autocommit`.
        A door measured the gap: an AUTOCOMMIT connection whose caller
        has opened a transaction passes that check, poisons on the first
        error, **leaks the lock (1 held), and refuses every later lawful
        pass on that card from any connection until it is closed** —
        verbatim the freeze the comment says the precondition prevents.

        The comment even cited the right model — "the way `read_queue`
        refuses a non-IDLE connection" — and `_refuse_a_busy_connection`
        had been factored out in the SAME COMMIT, one file over. **The
        lease copied the intent and not the check.** `transaction_status`
        is the property; `autocommit` is a proxy that is wrong in exactly
        the case that matters.
        """
        card = self._card()
        with self.conn.transaction():           # AUTOCOMMIT, but IN a txn
            self.assertTrue(self.conn.autocommit,
                            "this connection is not autocommit, so the "
                            "old check would have refused it anyway and "
                            "this witness proves nothing new")
            with self.assertRaises(ValueError) as caught:
                P.run_pipeline(
                    self.conn, tenant_id=db_util.TENANT, card_id=card,
                    call=lambda s, p, o: _claim(s),
                    prompts={s: f"prompt for {s}" for s in C.STEPS},
                    input_refs=["report:1"],
                    taxonomy_release="issue-taxonomy/v0",
                    model_for=lambda s: ("claude-haiku-4-5", "20251001"))
            self.assertIn("IDLE", str(caught.exception))

    def test_a_NON_AUTOCOMMIT_connection_is_REFUSED_at_the_lease(self):
        """**THE SUITE COULD NOT SEE THIS: every connection here uses
        autocommit and psycopg's DEFAULT is not.** A door measured the
        harm on a default connection — the lease's acquire opens an
        implicit transaction, any SQL error inside the pass poisons it,
        the `finally`'s unlock then raises, and **every later lawful pass
        on that card from any other connection is refused forever**,
        until the connection is closed. A pooled connection carries it.

        **The obvious cure does not work, and I measured that rather
        than assuming it.** Rolling back before the unlock raises
        `ProgrammingError: Explicit rollback() forbidden within a
        Transaction context` as the exception unwinds through
        `_seal_pipeline`'s own `conn.transaction()` — so the unlock still
        never runs and the lock still leaks (verified: 1 advisory lock
        held afterwards). Beating that with a raw `ROLLBACK` would
        desynchronise psycopg's bookkeeping on a connection the caller
        keeps.

        So the precondition is stated and enforced at the door, the way
        `read_queue` refuses a non-IDLE connection. This costs a caller
        nothing real — the pass manages its own transactions (§5.7), and
        every caller in this repo already connects autocommit."""
        card = self._card()
        plain = psycopg.connect(db_util.DSN)          # NOT autocommit
        try:
            with self.assertRaises(ValueError) as caught:
                P.run_pipeline(
                    plain, tenant_id=db_util.TENANT, card_id=card,
                    call=lambda s, p, o: _claim(s),
                    prompts={s: f"prompt for {s}" for s in C.STEPS},
                    input_refs=["report:1"],
                    taxonomy_release="issue-taxonomy/v0",
                    model_for=lambda s: ("claude-haiku-4-5", "20251001"))
            self.assertIn("AUTOCOMMIT", str(caught.exception))
            # AND IT REFUSED BEFORE TAKING ANYTHING: no lease may be left
            # behind by the refusal itself.
            with self.conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM pg_locks WHERE "
                            "locktype = 'advisory'")
                self.assertEqual(
                    cur.fetchone()[0], 0,
                    "the refusal itself left an advisory lock held")
        finally:
            plain.close()

    # acceptance-floor: AC-5 functional
    def test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS(self):
        """AC-5: "model-down degradation lands raw reports with the
        operator ≤ 5 s". Negative test, verbatim: "Breaker open, >5 s to
        operator is red."

        THE WHOLE PATH A MEMBER'S WORDS TRAVEL: `submit_report` (the
        damper's admitted path, the real member entry) → `run_pipeline`
        with the breaker OPEN → the card lands `triage_review` → an
        operator reads it in `console.queue`. Measured end to end.

        **THE BREAKER BEGINS CLOSED, BECAUSE THE LAW SAYS SO.**
        ARCHITECTURE §5.1, in the sentence that explains why: the
        breaker "opens the circuit *ahead of* per-step timeouts …
        **AC-5 must begin breaker-CLOSED and time the first failure.**"

        The previous version asserted the breaker OPEN and presented
        that as rigor. It inverted the law's own reasoning: breaker-open
        is the CHEAP path — `admit()` refuses at u1, the DAG gates, one
        row seals — and a door measured the consequences. The "model
        down" client was invoked **zero times**; the whole simulation of
        a dead provider never ran, and the test would have behaved
        identically with `call=None`. Elapsed was **0.024s against a
        5.0s literal** — 208x slack, which is not a bound.

        Closed-first-failure used to ride the 4s first-progress budget
        to a ~4.04s landing — 81% of AC-5's budget. **D-135 raised the
        budget to 6.0 and the landing now rides the CARD deadline**
        (`BUDGETS["card_landing_seconds"]`, 4.5s): since D-137 the card
        LANDS at the deadline while the pass runs on to its own budgets,
        so the operator reads the raw report inside 5s whatever the
        provider does — and the mind still gets to finish its sentence.

        **WHAT THIS DOES NOT PROVE, corrected after a blind arbiter
        ruled — and the two claims that stood here were both false:**

        It said *"production composes these two steps"*. **It does
        not.** `create_report` calls `submit_report` and returns; there
        was no production caller of `run_pipeline` when written (the deployed worker calls it every beat (worker.py organ 1 → walk.understand_and_route → run_pipeline)). This test
        composes them itself and then times its own composition.

        It said *"the budget is met"*. **It is not.** This is the
        CHEAPEST closed-breaker shape in the machine: the stub hangs at
        U1, `_gated` is true, and the loop breaks after ONE round, so
        exactly one 4s budget is paid. The floor names
        *healthy-to-blackhole* and asks for a MAXIMUM over 100 — and the
        arbiter measured the floor breaking at any healthy-U1 latency
        above **~0.9s** (0.90s → 4.989s; 0.95s → 5.027s), and **9.097s**
        in AC-5's literal one-shared-breaker scenario, because the
        healthy period's own banked successes hold the breaker shut for
        an extra round.

        So this measures the COST of an unwired path at its cheapest
        shape. **That is all it measures.** The shape the floor actually
        names (healthy-to-blackhole, MAX over 100) is still owed. The
        per-card deadline the arbiter demanded — "three rounds at 4s is
        12s against a 5s promise" — was BUILT 2026-08-26 (D-135, the
        D-082 docket ruled): the multi-round pile-up cannot breach the
        floor any more, because the card lands at 4.5s regardless of
        how many rounds are pending.
        """
        from packages.spine.console.queue import read_queue
        from packages.spine.intake.damper import submit_report

        health = P.ProviderHealth()
        self.assertFalse(
            health.is_open,
            "the breaker is already OPEN, so this times the cheap path — "
            "§5.1 requires AC-5 to begin breaker-CLOSED")

        # A provider that HANGS, not one that raises instantly. The
        # instant-raise client never exercised the budget at all.
        hung = []

        def hangs(step, prompt, on_progress):
            hung.append(step)
            time.sleep(30)          # bounded by the 4s first-progress budget
            return _claim(step)

        started = time.monotonic()
        out = submit_report(
            self.conn, tenant_id=db_util.TENANT,
            source_channel="member_web", reporter_ref="m@example.edu",
            verification_tier="unverified",
            content_text="the accessible entrance is blocked again",
            occurred_at=None,
            provenance={"source": "member_web", "chain": "direct",
                        "time": "t"})
        self.assertEqual(out["disposition"], "admitted",
                         "the damper overflowed this report, so this is "
                         "not the ADMITTED path AC-5 is about")
        # TWO-PHASE (D-137): the ≤5s promise is the LANDING, watched
        # from a second connection while the pass runs on to its own
        # budgets — the return time is the mind's, not the promise's.
        watch: dict = {}
        w = threading.Thread(target=_watch_for_landing,
                             args=(out["card_id"], watch))
        w.start()
        P.run_pipeline(
            self.conn, tenant_id=db_util.TENANT, card_id=out["card_id"],
            call=hangs, prompts={s: f"prompt for {s}" for s in C.STEPS},
            input_refs=["report:1"], health=health,
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))
        w.join()
        rows = read_queue(self.conn, tenant_id=db_util.TENANT).rows
        elapsed = time.monotonic() - started
        self.assertTrue(
            hung, "the provider stub was never called, so nothing about a "
                  "dead model was exercised — the old witness invoked it "
                  "ZERO times and still passed")

        row = next((r for r in rows if r.card_id == out["card_id"]), None)
        self.assertIsNotNone(
            row, "the report never reached the operator's queue at all")
        self.assertEqual(row.base, "triage_review")
        self.assertTrue(row.content_text,
                        "the card reached the operator with no content — "
                        "triage without content is not triage")
        # A BARE LITERAL. Phrased in terms of a constant, a mutation
        # moves both sides and walks through (the stream-cap lesson).
        # SINCE D-137 the promise is the LANDING the watcher saw from
        # its own connection — the pass's return (~the u1 budget) is
        # the mind's own clock, bounded only for sanity.
        self.assertIsNotNone(
            watch.get("landed_at"),
            "the card never became operator-visible while the pass ran "
            "— the two-phase landing did not fire")
        self.assertLess(
            watch["landed_at"], 5.0,
            f"{watch['landed_at']:.2f}s from the watcher's start to the "
            "operator seeing the card, with the model down — AC-5's "
            "negative test is >5s is RED")
        self.assertGreater(
            watch["landed_at"], 3.5,
            f"{watch['landed_at']:.2f}s — the card landed well before "
            "the deadline, so something OTHER than the card clock moved "
            "it and this test no longer measures the landing law")
        self.assertLess(elapsed, 12.0,
                        f"{elapsed:.2f}s — the pass outlived every "
                        "budget it owns")

    def test_every_production_caller_carries_a_breaker_the_surface_reads(self):
        """THE INTERSTITIAL DEBT IS PAID — this is its successor law.

        The old tripwire here failed the day a production caller of
        `run_pipeline` appeared, because a fresh per-call breaker made
        §5.1a(iii)'s "elevate the 911 line under an open breaker"
        structurally unbuildable. That day came: Q-14 was ruled (breaker
        state lives in the durable `spine.provider_health`, migration
        0066), the surface signal was built (`/api/intake/safety-posture`,
        fail-toward-open), and the LIVE end-to-end witness — walks against
        a dead provider open the durable breaker and the endpoint says
        elevate — is `test_walk_front`'s fires-test. A debt in prose is a
        debt nothing collects; a PAID debt keeps two guards so it cannot
        quietly re-open:

        (a) EVERY production caller of `run_pipeline` is enumerated WITH
            the reason its breaker posture is lawful. A new caller must
            hand the pipeline a DURABLE breaker (`DbProviderHealth` under
            `health_provider(conn)`, the routed key — D-094) or be added
            here with a reason that is true.
        (b) The orchestrator cannot re-grow a silent default: `walk.py`'s
            `understand_and_route` REQUIRES `health` — the exact
            `health=None` → fresh-breaker-per-call hole the old tripwire
            named cannot be re-introduced without failing this.
        (c) Walk's OWN callers are enumerated the same way (the piece-3
            door's F1): requiring `health` does not require the DURABLE
            one, so a production caller of `understand_and_route` is
            refused until it is named here — and at construction the AST
            key scan governs which breaker it may build. HONEST LIMIT:
            this enumerates and instructs; it cannot TYPE-check that an
            enumerated caller's breaker is durable — that is what each
            caller's own witness (the fires-test pattern) must prove."""
        known = {
            # the CI replay harness: DELIBERATELY no breaker — each replay
            # is hermetic and must not poison a shared circuit.
            "packages/spine/understand/replay.py",
            # the front-seam orchestrator: takes REQUIRED `health` from its
            # caller (asserted below) — the production caller hands the
            # durable breaker; test_walk_front proves the loop live.
            "packages/spine/walk.py",
        }
        root = pathlib.Path(__file__).resolve().parents[3]
        callers = []
        for path in (root / "packages").rglob("*.py"):
            if ("tests" in path.parts or "__pycache__" in path.parts
                    or path.name == "pipeline.py"):
                continue
            rel = path.relative_to(root).as_posix()
            if rel in known:
                continue
            if "run_pipeline(" in path.read_text():
                callers.append(rel)
        self.assertEqual(
            callers, [],
            f"{callers}: a NEW production caller of `run_pipeline`. It "
            "must hand the pipeline a DURABLE breaker (DbProviderHealth "
            "under health_provider(conn), the routed key) so outages "
            "accumulate where the §5.1a(iii) surface reads them — then add "
            "it to `known` with its reason.")
        # (b) — asked of the signature, not the prose.
        import inspect
        from packages.spine.walk import understand_and_route
        param = inspect.signature(understand_and_route).parameters["health"]
        self.assertIs(
            param.default, inspect.Parameter.empty,
            "walk.py's `health` grew a default again — a silent fresh "
            "breaker per call is the exact hole the interstitial-debt "
            "tripwire existed to catch")
        # (c) ONE LOOP UP — the piece-3 door's F1, closed the day it was
        # named: `understand_and_route` REQUIRES health, but nothing above
        # forced a CALLER to pass the DURABLE one — an in-memory
        # `ProviderHealth()` produces a fully "working" walk while
        # `spine.provider_health` stays empty and the interstitial never
        # fires (the door proved it live). So walk's callers are enumerated
        # exactly like run_pipeline's: a production caller must construct
        # the durable breaker (the AST key scan then governs its key) and
        # be named here with its reason.
        # **THE FIRST ONE ARRIVED (ARC-δ, 2026-08-13), AND IT IS NOT THE
        # CALLER THIS COMMENT PREDICTED.** The line above used to say "Today
        # there are NONE — 1c's api caller will be the first"; the first is
        # the HEARTBEAT, because the measured shape of understanding is that
        # it is driven by a card's own state and never by an HTTP request
        # (`worker.py`'s ROUTE QUESTION section carries that measurement).
        # The prediction is corrected rather than deleted: a guard whose
        # prose names the wrong caller teaches the next hand the wrong law.
        walk_known = {
            # THE HEARTBEAT (C2-1). It does not construct a breaker per call
            # and cannot: the breaker rides `worker.Understanding`, the seam
            # bundle a caller assembles, exactly as `walk.py` takes `health`
            # from ITS caller. The module's ONLY breaker constructor is
            # `worker.durable_health(dsn, conn)` — `DbProviderHealth` under
            # `health_provider(conn)`, the ROUTED key (D-094), which the AST
            # key scan governs — and it takes a DSN for its reconnects
            # rather than a live connection because `conn.info.dsn` omits
            # the password, which would have made the "durable" breaker fail
            # authentication and silently behave like the fresh per-call one
            # this whole tripwire exists to abolish.
            # `test_living_loop.py` holds both halves: the module offers no
            # in-memory fallback, and the constructor's key is the shared
            # symbol.
            #
            # **AND THE BUNDLE NOW HAS A PRODUCTION ASSEMBLER (ARC-ζ, founder
            # ruling C3-1a), WHICH IS WHAT THIS ENUMERATION WAS WAITING FOR.**
            # `worker.assemble_understanding` is the caller that builds the
            # seam `main()` runs on, and it calls `worker.durable_health` —
            # so the obligation this list can only *instruct* is discharged
            # by the path production actually takes. The type-check this
            # comment admits it cannot do lives in `test_living_loop.py`, in
            # the only form that cannot be faked: a DEAD provider driven
            # through the assembled bundle, and its outcomes read back out
            # of `spine.provider_health`. An in-memory breaker leaves that
            # table untouched, which is exactly what goes RED.
            "packages/spine/worker.py",
        }
        walk_callers = []
        for path in (root / "packages").rglob("*.py"):
            if ("tests" in path.parts or "__pycache__" in path.parts
                    or path.name == "walk.py"):
                continue
            rel = path.relative_to(root).as_posix()
            if rel in walk_known:
                continue
            if "understand_and_route(" in path.read_text():
                walk_callers.append(rel)
        self.assertEqual(
            walk_callers, [],
            f"{walk_callers}: a NEW production caller of "
            "`understand_and_route`. It must pass the DURABLE breaker "
            "(DbProviderHealth — the AST key scan in "
            "test_intake_interstitial then pins its key) or the §5.1a(iii) "
            "interstitial silently never fires; add it to `walk_known` "
            "with its reason.")

    def test_a_concurrent_move_is_NOT_dragged_back_out_of_triage(self):
        """A door measured `enter_understanding` pulling a card from
        `triage_review` BACK to `understanding` — out of `triage_order`,
        which is the §5.1a floor queue. `SELECT … FOR UPDATE` then an
        UNCONDITIONAL update: on an autocommit connection each statement
        is its own transaction, so the lock was released before the
        update ran.

        The compare-and-swap needs no lock. Simulated here by moving the
        card exactly as a concurrent writer would, between the read the
        old code did and the write it then made."""
        card = self._card()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = 'triage_review' "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (db_util.TENANT, card))
        P.enter_understanding(self.conn, tenant_id=db_util.TENANT,
                              card_id=card)
        self.assertEqual(
            self._base(card), "triage_review",
            "a card already in the operator's triage queue was dragged "
            "back to `understanding` — out of the §5.1a floor queue")

    def test_the_pipeline_REFUSES_a_card_past_the_start_states(self):
        """`_MAY_START` is the permitted start set, and a door found a
        mutant that WIDENED it (adding `active`, `resolved`, `merged`)
        surviving the full suite: one from/to pair was pinned, the SET
        was not. The docstring promises "any OTHER state means something
        else has taken the card and the pipeline must not quietly write
        over it"; nothing held it to that.

        **MEASURED, so the split is not left to be re-derived:** of the
        NINE excluded states, **five are exercised** — `triaged`,
        `routing_exception`, `active`, `closed_not_campus`, `merged`
        (two more than the old handpicked list) — and FOUR are
        unreachable by a bare fixture UPDATE because the schema's own
        terminal-proof law refuses them with a `CheckViolation`:
        `resolved_pending_proof`, `resolved`, `closed_unverified`,
        `reopened_for_correction`. Those four are NAMED by the loop
        rather than skipped: a state that never reaches the assertion is
        not covered, however the list reads."""
        # **THE SET, DERIVED — NOT A HANDPICKED THREE.** A door counted
        # the cost of the old list: `Base` has twelve states and
        # `_MAY_START` permits three, so NINE are excluded and this
        # tested only three of them. A hardcoded negative list is the
        # same drift the `roots` set had on the web guard: it stops
        # covering whatever is added next, silently.
        from packages.spine.statespec.model import Base
        excluded = [b.value for b in Base if b.value not in P._MAY_START]
        self.assertEqual(
            len(excluded), 9,
            f"the state set changed ({len(excluded)} excluded, expected 9) "
            "— this test's scope must be re-read against the statespec, "
            "not quietly re-derived around")

        exercised, unreachable = [], {}
        for state in excluded:
            with self.subTest(state=state):
                card = self._card()
                try:
                    with self.conn.cursor() as cur:
                        cur.execute("UPDATE spine.cards SET base = %s WHERE "
                                    "tenant_id = %s AND card_id = %s",
                                    (state, db_util.TENANT, card))
                except psycopg.Error as exc:
                    # **NAMED, NEVER SILENTLY SKIPPED.** Some states are
                    # unreachable by a bare UPDATE because the schema's
                    # own constraints refuse the fixture (a terminal
                    # needs its proof; an overlay blocks terminals). A
                    # door found one such case "caught" by the fixture
                    # failing rather than by the property — a pass for
                    # the wrong reason. Recording which is which is the
                    # difference between coverage and the look of it.
                    unreachable[state] = type(exc).__name__
                    continue
                with self.assertRaises(ValueError):
                    P.enter_understanding(self.conn,
                                          tenant_id=db_util.TENANT,
                                          card_id=card)
                self.assertEqual(self._base(card), state,
                                 "the refusal still wrote to the card")
                exercised.append(state)

        # **ALL FIVE MEASURED, NOT THE OLD THREE.** Pinning only the
        # three the handpicked list named left the widening this rewrite
        # existed to deliver unprotected: a schema change that made
        # `closed_not_campus` or `merged` raise a `CheckViolation` on the
        # fixture UPDATE would move them into `unreachable`, the totals
        # would still agree, the three would still be present, and the
        # test would go green having quietly narrowed back toward what it
        # replaced. A ratchet that only holds its own floor is not a
        # ratchet. If one of these genuinely becomes unreachable, that is
        # a real coverage loss and belongs in a decision, not in a silent
        # pass.
        for was_tested in ("triaged", "active", "routing_exception",
                           "closed_not_campus", "merged"):
            self.assertIn(was_tested, exercised,
                          f"{was_tested} was EXERCISED when this test was "
                          "written and is not now — coverage narrowed "
                          "while the suite stayed green")
        self.assertEqual(
            len(exercised) + len(unreachable), len(excluded),
            f"states fell through the loop entirely: exercised={exercised} "
            f"unreachable={unreachable}")
        # …and the permitted ones are permitted, or "refuses everything"
        # would pass the loop above.
        for state in P._MAY_START:
            with self.subTest(allowed=state):
                card = self._card()
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.cards SET base = %s WHERE "
                                "tenant_id = %s AND card_id = %s",
                                (state, db_util.TENANT, card))
                P.enter_understanding(self.conn, tenant_id=db_util.TENANT,
                                      card_id=card)

    def test_a_MISSING_card_is_refused(self):
        """The door's `P11-missing-card-not-refused` survived 0/2."""
        import uuid as _u
        with self.assertRaises(ValueError):
            P.enter_understanding(self.conn, tenant_id=db_util.TENANT,
                                  card_id=str(_u.uuid4()))

    def test_a_DECLINED_card_is_not_rendered_as_UNDERSTOOD(self):
        """A door drove three runs that all sealed
        `understand.pipeline_completed` with NOTHING degraded, and the
        console reported all three as `understood`:

          * U2 answered under the confidence floor,
          * U3 declared `no_match` — the model resolved nothing,
          * **U1 GATED the card, so u2–u8 never executed at all.**

        The third is the sharpest: seven of eight steps did not run and
        the operator was told the model understood it. That is presumed
        shown as confirmed — the lie this slice exists to refuse,
        reintroduced by the migration written to refuse it.

        Driven through the REAL pipeline, not by inserting literals: the
        console's claim is about what the pipeline did, so a hand-written
        event would be the copy §IX.10 forbids."""
        from packages.spine.console.queue import read_queue
        cases = {
            "low confidence": lambda step: _claim(step, confidence=0.1)
                              if step == "u2" else _claim(step),
            "no_match": lambda step: (
                _claim(step, candidates=[])
                if step == "u3" else _claim(step)),
            "u1 gated": lambda step: (
                _claim(step, campus_relevant=False)
                if step == "u1" else _claim(step)),
        }
        for name, respond in cases.items():
            with self.subTest(case=name):
                card = self._card()
                out = P.run_pipeline(
                    self.conn, tenant_id=db_util.TENANT, card_id=card,
                    call=lambda step, prompt, on_progress: respond(step),
                    prompts={s: f"prompt for {s}" for s in C.STEPS},
                    input_refs=["report:1"],
                    taxonomy_release="issue-taxonomy/v0",
                    model_for=lambda step: ("claude-haiku-4-5", "20251001"))
                self.assertEqual(out["route"], "triage_review",
                                 "this case does not reach the operator, "
                                 "so it cannot show the conflation")
                self.assertEqual(out["degraded"], [],
                                 "the run degraded, so `raw_degraded` "
                                 "would mask what is being tested")
                row = next(r for r in read_queue(
                    self.conn, tenant_id=db_util.TENANT).rows
                    if r.card_id == card)
                self.assertEqual(
                    row.assist_state, "declined",
                    "the model handed this card back to a human and the "
                    "console says it understood it")

    def test_a_DEGRADED_card_stays_degraded_after_a_CLEAN_rerun(self):
        """THE PRECEDENCE I ARGUED FOR AND NEVER WITNESSED. `94431a2`
        defended it at length — "the operator is looking at a card whose
        understanding is in doubt, and the doubt is the fact that
        governs" — and a door found the mutant that swaps the branches
        surviving 0/2, because no test ever created a card carrying BOTH
        literals. The vocabulary was witnessed; the ordering, which is
        the part I defended, was not."""
        from packages.spine.console.queue import read_queue
        card = self._card()
        P.run_pipeline(
            self.conn, tenant_id=db_util.TENANT, card_id=card,
            call=lambda step, prompt, on_progress: (_ for _ in ()).throw(
                P.CallAborted("hard_timeout")),
            prompts={s: f"prompt for {s}" for s in C.STEPS},
            input_refs=["report:1"], taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))
        first = next(r for r in read_queue(
            self.conn, tenant_id=db_util.TENANT).rows if r.card_id == card)
        self.assertEqual(first.assist_state, "raw_degraded")
        # …now a FULLY CLEAN re-run on the same card.
        out = P.run_pipeline(
            self.conn, tenant_id=db_util.TENANT, card_id=card,
            call=lambda step, prompt, on_progress: _claim(step),
            prompts={s: f"prompt for {s}" for s in C.STEPS},
            input_refs=["report:1"], taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))
        self.assertEqual(out["degraded"], [], "the re-run was not clean, "
                                              "so the precedence is not "
                                              "what is being tested")
        again = next(r for r in read_queue(
            self.conn, tenant_id=db_util.TENANT).rows if r.card_id == card)
        self.assertEqual(
            again.assist_state, "raw_degraded",
            "a clean re-run erased the record that this card's "
            "understanding was once in doubt")

    def test_the_transition_matches_the_STATE_MACHINE_model(self):
        """One truth about the machine. G-4 built an executable model;
        this asserts the from/to pair the pipeline uses is the pair the
        model rules, so the runtime cannot drift from the spec that was
        exhaustively explored before any schema existed."""
        from packages.spine.statespec import model as spec
        acts = {a.name: a for a in spec.actions()}
        start = spec.CardState()
        self.assertTrue(acts["u_pipeline_start"].guard(start),
                        "the model does not allow received → understanding")
        mid = acts["u_pipeline_start"].effect(start)
        self.assertIs(mid.base, spec.Base.UNDERSTANDING)
        self.assertTrue(acts["pipeline_abstain"].guard(mid),
                        "the model does not allow understanding → "
                        "triage_review")
        self.assertIs(acts["pipeline_abstain"].effect(mid).base,
                      spec.Base.TRIAGE_REVIEW)
