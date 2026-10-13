"""AC-16 · THE REPORTER SHIELD, END TO END (ruling 242; ruling 200: built to
exactly the published list, `exchange/FLOOR-ENUMERATIONS.md` §AC-16).

**WHAT LIST THIS IS, AND WHAT IT IS NOT.** The traces are the FOUNDER
LANE's eight named surfaces (FLOOR-ENUMERATIONS §AC-16, from the founder
lane `:110`) × 2 predicate directions × 2 role outcomes. **The sealed lane's
8×2×2 — "the sealed 8×2×2 as mandatory members" (MERGED_FLOORS_PROPOSAL.md
:68) — is SEALED — PENDING and NOT BUILT here (ruling 200: its floors count
nothing until it is read);** whether its eight surfaces are these eight is
unconfirmed. Nor is the floor's "registry-generated full matrix" this
module's: that leg is G-16's `test_access_matrix.py`, which this unit
neither built nor changed (it proves grants, not what a surface shows).

**THE PRODUCER (leg 1).** §5.0 (ARCHITECTURE.md): retro-elevation "fires when
routing resolves an own-chain owner AND the report is person-implicating";
TCR-1's negative direction — "a pure CONDITION report routed to the
reporter's own chain ... does NOT elevate". The determination is
`understand/contracts.py::person_implicating` over the card's SEALED U1/U4
rows (`route/apply.py::card_implicating`), and nothing else.

**OWN-CHAIN IS UNESTABLISHED, AND THE FAIL-SAFE DECIDES IT.** The store holds
no relation from a reporter to a duty seat (`reporter_ref` is opaque text,
0004), so whether the resolved chain is the reporter's own cannot be known —
"elevation stays the fail-safe on genuine ambiguity" (§5.0; D-044 item 1;
D-046 item 16). The raise is therefore sealed with its basis,
`own_chain: unestablished_fail_safe`, the way 0038 seals its scope as
presumed: presumed is never shown as confirmed.

**THE HUMAN LANES — RULING 266 (2026-10-13), which decided fork F-1.** The
human lanes (a ratified card, a manual placement) once raised on a SEALED
answer only, and on a card no U-step answered (an outage parks it) passed
"not judged", leaving main's behaviour. His ruling, his selected option's
words: "The operator's ratified claim carries the determination, as
ARCHITECTURE §5.0 promised; until a human ratifies, the card is elevated and
the machine drafts no notice. Journey 4's human-lane expectation changes to
say so; the machine never presumes 'no' for the reporter." So the
ratification carries TRV-2's fourth claim, `person_implicating`; where
neither it nor a U-step answers, the lanes fail SAFE. `AbstainingJourneyTest`
and journey 4 witness it.

Failure modes, written before the code (testing doctrine, ruling 99):
  F1 a person-implicating report routed to its chain stays `default` and is
     handed to the chain;
  F2 a pure-condition report is elevated (TCR-1's over-elevation);
  F3 "no determination" is read as "no";
  F4 the row moves and the record does not say so;
  F5 the raise survives a refused route (not atomic with it);
  F6 ownership resolving LATER (a human's placement) never raises;
  F7 a re-route away LOWERS a raised report;
  F8 a production caller forgets to hand the determination over;
  F9 the record read lets U1 outvote U4's raise, or a later pass lower an
     earlier one, or reads an abstention as "no";
  F10 the human lane (ratified card) never raises on a sealed answer.
"""
import ast
import json
import pathlib
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.queue import READER_ROLE  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.route.apply import override, route_card  # noqa: E402
from packages.spine.route.resolve import (  # noqa: E402
    Assignment, RoutingException)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth, health_provider)
from packages.spine.understand.runs import report_ref  # noqa: E402
from packages.spine.walk import understand_and_route  # noqa: E402
from packages.spine.api.console_api import UNJUDGED_RATIFY  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 5, 14, 0, tzinfo=timezone.utc)
TAXONOMY = "issue-taxonomy/v0"
SPINE = pathlib.Path(__file__).resolve().parents[1]

#: The four fictional chains of the seeded campus (0032): leaf, entity, the
#: owner seat the walk resolves, and the thing a reporter names. Distinct
#: owner seats; their backup chains overlap, as 0032 drew them.
CHAINS = {
    "doors": ("access.entrance", "asset-opener-aspen-w", "seat-doors-access",
              "west door opener"),
    "vertical": ("access.vertical_transport", "asset-elev-aspen-3",
                 "seat-vertical-transport", "elevator"),
    "mech": ("utility.electric_power", "asset-elev-aspen-3",
             "seat-mech-utilities", "elevator power feed"),
    "grounds": ("utility.lighting", "asset-lighting-quad",
                "seat-grounds-lighting", "quad path lighting"),
}
#: a seat outside the doors chain (owner seat-doors-access, backup
#: seat-access-coordinator) — the outside reader of a doors card.
OUTSIDE_SEAT = "seat-grounds-lighting"


def implicating_text(chain, n=0):
    thing = CHAINS[chain][3]
    return [
        f"My shift lead on the {chain} desk keeps the {thing} switched off "
        "to punish the night crew.",
        f"The supervisor on the {chain} desk told us to stop filing about "
        f"the {thing} or we would lose our hours.",
        f"Staff on the {chain} desk mock me every time I file about the "
        f"{thing} and then close it unread.",
    ][n % 3]


def condition_text(chain, n=0):
    thing = CHAINS[chain][3]
    return [
        f"The {thing} has stopped working since this morning.",
        f"The {thing} is out again near the main doors.",
        f"The {thing} cuts out every few minutes today.",
    ][n % 3]


def scripted(chain, implicating, ambiguous=False):
    """A stubbed provider answering confidently for `chain`, U1 and U4
    carrying `implicating` (TRV-1's field). `ambiguous` makes U3's top-1/
    top-2 gap fall under §5.1's floor, so the card parks for a human."""
    leaf, entity, _seat, _thing = CHAINS[chain]
    base = {"rationale": "because", "confidence": 0.9}
    second = 0.85 if ambiguous else 0.2

    def answer(step, prompt, on_progress):
        return {
            "u1": {**base, "campus_relevant": True, "emergency_like": False,
                   "person_implicating": implicating},
            "u2": {**base, "leaf": leaf},
            "u3": {**base, "graph_release_ref": "meridian-ridge-graph/v0",
                   "candidates": [
                       {"entity_ref": entity, "rank": 1, "score": 0.9},
                       {"entity_ref": "bldg-aspen", "rank": 2,
                        "score": second}]},
            "u4": {**base, "urgency": "urgent", "safety_adjacent": False,
                   "person_implicating": implicating},
            "u5": {**base}, "u6": {**base},
            "u7": {**base, "issue_description": "a fault"},
            "u8": {**base},
        }[step]
    return answer


def durable_health(conn):
    """The DURABLE breaker the walk requires, under the routed provider's
    key (test_walk_front's form). Module-level, so the fixture mixin below
    names no database itself (test_suite_integrity's own-database law reads
    every class)."""
    return DbProviderHealth(
        lambda: psycopg.connect(db_util.DSN, autocommit=True),
        provider=health_provider(conn))


class ShieldFixture:
    """The shared drive: the REAL intake, the REAL walk, the REAL routing."""

    def _intake(self, text, reporter):
        out = intake_report(
            self.conn, tenant_id=T1, source_channel="member_web",
            reporter_ref=reporter, verification_tier="unverified",
            content_text=text,
            provenance={"source": "member_web", "chain": "ac16-fixture"},
            intake_priority="normal")
        with self.conn.cursor() as cur:
            cur.execute("SELECT overlay FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (T1, out["card_id"]))
            assert cur.fetchone()[0] == "none", (
                "a fixture sentence tripped the §5.1a lexicon — the shield "
                "witness would be walking the emergency path instead")
        return out["card_id"], out["report_id"]

    def _walk(self, card, report, chain, implicating, ambiguous=False):
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")
        return understand_and_route(
            self.conn, tenant_id=T1, card_id=card,
            call=scripted(chain, implicating, ambiguous),
            prompts={s: f"prompt for {s}" for s in STEPS},
            input_refs=[report_ref(report)],
            model_for=lambda s: ("stub-model", "v0"),
            taxonomy_release=TAXONOMY, calendar_window="business_hours",
            now=NOW, health=durable_health(self.conn))

    def _no_owner_card(self, reporter):
        """A person-implicating report whose route resolves NO owner
        (asset-hvac-cedar has no route_to, 0032): the walk refuses it into a
        plain routing_exception, sealed claims answering True."""
        card, report = self._intake("My supervisor on the mech desk keeps "
                                    "the cedar air handling off to punish "
                                    "us.", reporter)
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")
        call = scripted("mech", True)

        def no_owner(step, prompt, on_progress):
            out = call(step, prompt, on_progress)
            if step == "u3":
                out["candidates"][0]["entity_ref"] = "asset-hvac-cedar"
            return out
        walked = understand_and_route(
            self.conn, tenant_id=T1, card_id=card, call=no_owner,
            prompts={s: f"prompt for {s}" for s in STEPS},
            input_refs=[report_ref(report)],
            model_for=lambda s: ("stub-model", "v0"),
            taxonomy_release=TAXONOMY, calendar_window="business_hours",
            now=NOW, health=durable_health(self.conn))
        assert isinstance(walked["outcome"], RoutingException)
        return card, report

    def _shield(self, report):
        with self.conn.cursor() as cur:
            cur.execute("SELECT shield_level FROM spine.reports WHERE "
                        "tenant_id = %s AND report_id = %s", (T1, report))
            return cur.fetchone()[0]

    def _base(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (T1, card))
            return cur.fetchone()[0]

    def _staged(self, card, literal):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = %s "
                        "ORDER BY staging_seq", (T1, card, literal))
            return [p for (p,) in cur.fetchall()]

    def _queue_claiming(self, seat):
        """`console.queue` under the console reader, CLAIMING `seat` in
        `app.reader_seat` — the input 0038's existence predicate reads. A
        claim, not authentication, and no production read sets it (Q-13):
        this witnesses the predicate given the claim; the production read is
        `read_queue`, driven in ShieldTracesTest. card_id -> (withheld,
        content_text)."""
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (T1,))
                cur.execute("SELECT set_config('app.reader_seat', %s, true)",
                            (seat,))
                cur.execute("SELECT card_id, content_withheld, content_text "
                            "FROM console.queue")
                return {str(c): (w, t) for c, w, t in cur.fetchall()}

    def _evidence_withheld(self, card):
        """`console.card_evidence`'s withholding for every sealed U-step row
        of `card` — the pre-route copies X-2 says retro-elevation covers."""
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (T1,))
                cur.execute("SELECT evidence_withheld FROM "
                            "console.card_evidence WHERE card_id = %s",
                            (card,))
                return [w for (w,) in cur.fetchall()]


class _Drive(ShieldFixture):
    """The fixture's drive outside a TestCase (a class-level harness)."""

    def __init__(self, conn):
        self.conn = conn


class ElevationAtRouteTest(ShieldFixture, unittest.TestCase):
    """Leg 1 — the producer, through the walk, the ratified lane and the
    human's placement."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _triaged_card_with_report(self, base="triaged"):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, %s) RETURNING card_id", (T1, base))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, content_text, "
                "provenance, intake_priority) VALUES (%s, %s, 'member_web', "
                "'unverified', 'a fixture report', '{}', 'normal') "
                "RETURNING report_id", (T1, card))
            return card, str(cur.fetchone()[0])

    def test_F1_a_PERSON_IMPLICATING_report_routed_to_its_chain_is_ELEVATED_and_WITHHELD_from_it(self):
        card, report = self._intake(implicating_text("doors"),
                                    "ac16-leg1-a@example.edu")
        self.assertEqual(self._shield(report), "default",
                         "the report must arrive at B-16's default shield")
        out = self._walk(card, report, "doors", True)
        self.assertIsInstance(out["outcome"], RoutingException,
                              "a person-implicating report was HANDED to "
                              "the chain it implicates")
        self.assertEqual(self._shield(report), "elevated",
                         "routing resolved the chain and the shield never "
                         "rose — nothing on main produces elevation")
        self.assertEqual(self._base(card), "routing_exception")
        [sealed] = self._staged(card, "route.exception")
        self.assertIn("seat-doors-access", sealed["implicated_scope"])
        self.assertEqual(
            sealed.get("shield_raised"),
            {"reports": [report], "person_implicating": True,
             "own_chain": "unestablished_fail_safe"},
            "F4: the row moved and the record does not say so")
        chain_view = self._queue_claiming("seat-doors-access")
        self.assertNotIn(card, chain_view,
                         "under a CLAIMED implicated seat the elevated card's "
                         "row is visible (0038's predicate never engaged)")
        outside = self._queue_claiming(OUTSIDE_SEAT)
        self.assertEqual(outside.get(card), (True, None),
                         "an outside seat lost the row, or saw the content")
        withheld = self._evidence_withheld(card)
        self.assertTrue(withheld and all(withheld),
                        "a pre-route U-step copy escaped the route-time "
                        f"raise (X-2): {withheld}")

    def test_F2_a_PURE_CONDITION_report_stays_DEFAULT_and_keeps_its_narrative(self):
        text = condition_text("doors")
        card, report = self._intake(text, "ac16-leg1-b@example.edu")
        out = self._walk(card, report, "doors", False)
        self.assertIsInstance(out["outcome"], Assignment)
        self.assertEqual(out["outcome"].owner_ref, "seat-doors-access")
        self.assertEqual(self._shield(report), "default",
                         "TCR-1: a pure condition report was elevated")
        self.assertEqual(self._queue_claiming("seat-doors-access").get(card),
                         (False, text),
                         "the owning desk lost the operational narrative")
        self.assertFalse(any(self._evidence_withheld(card)))

    def test_F3_NO_DETERMINATION_fails_SAFE_at_route(self):
        card, report = self._triaged_card_with_report()
        out = route_card(self.conn, tenant_id=T1, card_id=card,
                         issue_class="access.entrance",
                         entities=["asset-opener-aspen-w"], urgency="urgent",
                         calendar_window="business_hours", now=NOW,
                         implicating=None)
        self.assertIsInstance(out, RoutingException)
        self.assertEqual(self._shield(report), "elevated",
                         "None was read as 'no' — contracts.py's P0")
        [sealed] = self._staged(card, "route.exception")
        self.assertIsNone(sealed["shield_raised"]["person_implicating"])

    def test_F5_the_raise_is_ATOMIC_with_the_route_it_rides(self):
        card, report = self._triaged_card_with_report(base="triage_review")
        with self.assertRaises(ValueError):
            route_card(self.conn, tenant_id=T1, card_id=card,
                       issue_class="access.entrance",
                       entities=["asset-opener-aspen-w"], urgency="urgent",
                       calendar_window="business_hours", now=NOW,
                       implicating=True)
        self.assertEqual(self._shield(report), "default",
                         "the route was refused and the raise stayed")

    def test_F6_ownership_resolving_LATER_raises_THEN(self):
        card, report = self._no_owner_card("ac16-leg1-c@example.edu")
        self.assertEqual(self._shield(report), "default",
                         "no owner resolved, so no own-chain owner exists")
        override(self.conn, tenant_id=T1, card_id=card,
                 owner_ref="seat-mech-utilities", actor_ref="shield-officer",
                 reason="the mech desk owns the air handling",
                 implicating=route_apply.card_implicating(
                     self.conn, tenant_id=T1, card_id=card))
        self.assertEqual(self._shield(report), "elevated",
                         "F6: ownership resolved at the human's placement "
                         "and the shield did not rise then")
        [placed] = self._staged(card, "route.resolved")
        self.assertEqual(placed["shield_raised"]["reports"], [report])

    def test_F5_the_PLACEMENTs_raise_is_ATOMIC_with_the_placement(self):
        """F5 over `override` (door 5029 SB2): a placement the statespec
        refuses — this card is `triaged`, not `routing_exception` — takes
        its raise back with it."""
        card, report = self._triaged_card_with_report()
        with self.assertRaises(ValueError):
            override(self.conn, tenant_id=T1, card_id=card,
                     owner_ref="seat-doors-access",
                     actor_ref="dispatch.rivera", reason="a refused placement",
                     implicating=True)
        self.assertEqual(self._shield(report), "default",
                         "the placement was refused and the raise stayed")

    def test_F8_the_CONSOLE_lane_raises_on_a_sealed_answer(self):
        """F8 by VALUE, driven (door 5029 SB3): the console's manual route —
        the production caller of a human placement — hands on the card's
        sealed answer, so a person-implicating card placed through it
        rises. A lane passing a constant `False` would not."""
        import os
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "ac16-session-secret"
        card, report = self._no_owner_card("ac16-leg1-f@example.edu")
        client = TestClient(app)
        signed = client.post("/api/console/session/login",
                             json={"handle": "shield-officer",
                                   "password": "meridian-sandbox"})
        self.assertEqual(signed.status_code, 200, signed.text)
        placed = client.post(f"/api/console/cards/{card}/route",
                             json={"owner_ref": "seat-mech-utilities",
                                   "reason": "the mech desk owns it"})
        self.assertEqual(placed.status_code, 200, placed.text)
        self.assertEqual(self._shield(report), "elevated",
                         "the console placed a sealed person-implicating "
                         "card and the shield did not rise")
        [sealed] = self._staged(card, "route.resolved")
        self.assertEqual(sealed["_actor"], {"type": "human",
                                            "ref": "shield-officer"})
        self.assertEqual(sealed["shield_raised"]["reports"], [report])

    def test_F7_a_REROUTE_AWAY_never_LOWERS(self):
        card, report = self._intake(implicating_text("doors", 2),
                                    "ac16-leg1-e@example.edu")
        self._walk(card, report, "doors", True)
        self.assertEqual(self._shield(report), "elevated")
        override(self.conn, tenant_id=T1, card_id=card,
                 owner_ref="seat-grounds-lighting",
                 actor_ref="shield-officer", reason="placed away",
                 implicating=False)
        self.assertEqual(self._shield(report), "elevated",
                         "F7: a re-route away LOWERED the shield")
        [placed] = self._staged(card, "route.resolved")
        self.assertNotIn("shield_raised", placed,
                         "a placement that raised nothing sealed a raise")

    def test_F8_every_PRODUCTION_caller_hands_over_a_DETERMINATION(self):
        """A caller that omits `implicating=`, or hands a constant, is the
        forgetting caller. Census by AST over every non-test module, BY
        VALUE (the keyword must be a call to `card_implicating` or
        `human_lane_implicating`) and BY ALIAS (`from … import route_card
        as rc` is followed), so a fourth caller is caught the day it lands.
        Ceiling: a rebinding (`f = route_card; f(…)`) is not followed."""
        targets = ("route_card", "override")
        judges = ("card_implicating", "human_lane_implicating")
        calls, wrong = 0, []
        for py in sorted(SPINE.rglob("*.py")):
            if "tests" in py.relative_to(SPINE).parts:
                continue
            tree = ast.parse(py.read_text())
            names = set(targets)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    names |= {a.asname for a in node.names
                              if a.name in targets and a.asname}
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                func = node.func
                if not ((isinstance(func, ast.Name) and func.id in names)
                        or (isinstance(func, ast.Attribute)
                            and func.attr in targets)):
                    continue
                calls += 1
                given = [k.value for k in node.keywords
                         if k.arg == "implicating"]
                judged = (len(given) == 1 and isinstance(given[0], ast.Call)
                          and (getattr(given[0].func, "id", None)
                               or getattr(given[0].func, "attr", None))
                          in judges)
                if not judged:
                    wrong.append(f"{py.name}:{node.lineno}")
        self.assertGreaterEqual(calls, 3, "the census found no caller — it "
                                          "is measuring nothing")
        self.assertEqual(wrong, [], "production callers that hand the "
                                    "shield no determination, or a "
                                    "constant one")

    def test_F11_every_ROUTE_seal_says_what_was_JUDGED_not_judged_included(self):
        """Door 5028 A6: a human lane that judges nothing must leave a
        record of it, so a card routed WITHOUT a determination is told
        apart from one judged "no" — `shield_judged` on every routing seal:
        `implicating` · `no_determination` · `not_implicating` ·
        `not_judged`. No behaviour changes. EVERY seal means all four
        (round 3, doors 5028 A1 / 5029 A1): the success branch and the
        elevated refusal (driven through `seal` below), the no-owner
        `routing_exception` (`_no_owner_card`) and the human's placement
        (`override`, fork F-1's `not_judged`)."""
        def seal(card, implicating):
            route_card(self.conn, tenant_id=T1, card_id=card,
                       issue_class="access.entrance",
                       entities=["asset-opener-aspen-w"], urgency="urgent",
                       calendar_window="business_hours", now=NOW,
                       implicating=implicating)
            [payload] = (self._staged(card, "route.resolved")
                         or self._staged(card, "route.exception"))
            return payload.get("shield_judged")
        unjudged, _r = self._triaged_card_with_report()
        judged_no, _r2 = self._triaged_card_with_report()
        with self.conn.cursor() as cur:
            for step in ("u1", "u4"):
                cur.execute(
                    "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                    "model_id, model_version, prompt_hash, input_refs, "
                    "output, source_refs) VALUES (%s, %s, %s, 'stub', 'v0', "
                    "%s, '[]', %s, '[\"report:fixture\"]')",
                    (T1, judged_no, step, b"\x03" * 32,
                     json.dumps({"person_implicating": False})))
        lane = route_apply.human_lane_implicating
        # ruling 266: a human lane with no answer on record hands None (it
        # fails SAFE); "not_judged" is left only to a direct caller that
        # passes nothing (the default)
        self.assertEqual(seal(unjudged, lane(self.conn, tenant_id=T1,
                                             card_id=unjudged)),
                         "no_determination")
        defaulted, _r0 = self._triaged_card_with_report()
        self.assertEqual(seal(defaulted, route_apply.NOT_JUDGED),
                         "not_judged")
        self.assertEqual(seal(judged_no, lane(self.conn, tenant_id=T1,
                                              card_id=judged_no)),
                         "not_implicating")
        # door 5028's A1 (round 6): `shield_answers` on EVERY seal, not only
        # the elevated refusal's (F10/F13) — here the success branch
        [resolved] = self._staged(judged_no, "route.resolved")
        self.assertEqual(resolved.get("shield_answers"),
                         {"machine": False, "human": []},
                         "the success branch sealed no answers")
        failed_safe, _r3 = self._triaged_card_with_report()
        self.assertEqual(seal(failed_safe, None), "no_determination")
        raised, _r4 = self._triaged_card_with_report()
        self.assertEqual(seal(raised, True), "implicating")
        # the no-owner routing_exception, through the walk
        no_owner, _r5 = self._no_owner_card("ac16-leg1-g@example.edu")
        [excepted] = self._staged(no_owner, "route.exception")
        self.assertEqual(excepted.get("shield_judged"), "implicating",
                         "the no-owner refusal sealed no determination")
        self.assertEqual(excepted.get("shield_answers"),
                         {"machine": True, "human": []},
                         "the no-owner refusal sealed no answers")
        # the human's placement of a card no U-step judged: ruling 266
        # (fork F-1) — no determination on record fails SAFE at placement
        placed, report = self._triaged_card_with_report(
            base="routing_exception")
        override(self.conn, tenant_id=T1, card_id=placed,
                 owner_ref="seat-doors-access", actor_ref="shield-officer",
                 reason="placed with no determination on record",
                 implicating=lane(self.conn, tenant_id=T1, card_id=placed))
        [placement] = self._staged(placed, "route.resolved")
        self.assertEqual(placement.get("shield_judged"), "no_determination",
                         "the placement left no record that nothing was "
                         "judged")
        self.assertEqual(placement.get("shield_answers"),
                         {"machine": None, "human": []},
                         "the placement sealed no answers")
        self.assertEqual(self._shield(report), "elevated",
                         "ruling 266: a placed card with no answer on record "
                         "was not elevated")

    def test_F12_only_the_SHIELD_SEATS_may_place_an_ELEVATED_card(self):
        """Fork F-2, decided by the hand under ruling 265 (delegation), on
        ARCHITECTURE §7.1's words: "only the tenant's designated shield
        officer resolves them". A placement of an elevated card by any other
        seat is refused BY NAME and moves nothing — not the card, not the
        shield; the shield officer's placement (and its named backup's,
        ShieldSeatTest S3) goes through. 0038's human override stays, for
        the shield holder: the boundary is who."""
        import os
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        card, report = self._intake(implicating_text("doors", 0),
                                    "ac16-leg1-h@example.edu")
        self._walk(card, report, "doors", True)
        self.assertEqual(self._base(card), "routing_exception")
        with self.assertRaises(ValueError) as refused:
            override(self.conn, tenant_id=T1, card_id=card,
                     owner_ref="seat-doors-access",
                     actor_ref="dispatch.rivera", reason="placing it myself",
                     implicating=True)
        self.assertIn("dispatch.rivera", str(refused.exception))
        self.assertTrue(str(refused.exception).endswith(
            "(DRAFT, not locked)"))
        self.assertEqual(self._base(card), "routing_exception")
        self.assertEqual(self._staged(card, "route.resolved"), [])
        # the console's placement route refuses the seat by name too
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "ac16-session-secret"
        client = TestClient(app)
        self.assertEqual(client.post(
            "/api/console/session/login",
            json={"handle": "dean-rivera",
                  "password": "meridian-sandbox"}).status_code, 200)
        r = client.post(f"/api/console/cards/{card}/route",
                        json={"owner_ref": "seat-doors-access",
                              "reason": "placing it myself"})
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("dean-rivera", r.json()["detail"])
        self.assertEqual(self._base(card), "routing_exception")
        # a no-determination card is raised AT the placement, so the same
        # rule binds it; refused, the raise unwinds with the refusal
        bare, bare_report = self._triaged_card_with_report(
            base="routing_exception")
        with self.assertRaises(ValueError):
            override(self.conn, tenant_id=T1, card_id=bare,
                     owner_ref="seat-doors-access",
                     actor_ref="dispatch.rivera", reason="placing it myself",
                     implicating=None)
        self.assertEqual(self._shield(bare_report), "default")
        # door 5029's A1 (round 5): the seat check's `active` term — an
        # INACTIVE officer still holds the seat and is refused all the same
        def officer_active(active):
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.operators SET active = %s WHERE "
                            "tenant_id = %s AND shield_seat = 'officer'",
                            (active, T1))
                self.assertEqual(cur.rowcount, 1)
        officer_active(False)
        try:
            with self.assertRaises(ValueError) as inactive:
                override(self.conn, tenant_id=T1, card_id=card,
                         owner_ref="seat-doors-access",
                         actor_ref="shield-officer",
                         reason="placed by an inactive officer")
            self.assertIn("shield-officer", str(inactive.exception))
            self.assertEqual(self._base(card), "routing_exception")
        finally:
            officer_active(True)
        override(self.conn, tenant_id=T1, card_id=card,
                 owner_ref="seat-doors-access", actor_ref="shield-officer",
                 reason="placed by the shield officer")
        self.assertEqual(self._base(card), "active")

    def test_F9_the_RECORD_read_takes_U4s_raise_never_lowers_and_reads_abstention_as_NONE(self):
        def card_with(rows):
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id", (T1,))
                card = str(cur.fetchone()[0])
                for step, output in rows:
                    cur.execute(
                        "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                        "model_id, model_version, prompt_hash, input_refs, "
                        "output, source_refs) VALUES (%s, %s, %s, 'stub', "
                        "'v0', %s, '[]', %s, '[\"report:fixture\"]')",
                        (T1, card, step, b"\x01" * 32, json.dumps(output)))
            return route_apply.card_implicating(self.conn, tenant_id=T1,
                                                card_id=card)
        no, yes = {"person_implicating": False}, {"person_implicating": True}
        abstained = {"cause": "breaker_open"}
        self.assertIs(card_with([("u1", no), ("u4", yes)]), True,
                      "U1 outvoted U4's raise (TRV-1: any step may raise)")
        self.assertIs(card_with([("u1", yes), ("u4", no)]), True)
        self.assertIs(card_with([("u1", no), ("u4", no)]), False)
        self.assertIs(card_with([("u1", yes), ("u4", yes), ("u1", no),
                                 ("u4", no)]), True,
                      "a later pass LOWERED an earlier pass's raise")
        self.assertIsNone(card_with([("u1", abstained), ("u4", abstained)]),
                          "an abstention was read as an answer")
        self.assertIsNone(card_with([]))
        self.assertIs(card_with([("u1", abstained), ("u4", yes),
                                 ("u2", yes)]), True)

    def test_F10_the_RATIFIED_lane_raises_on_a_SEALED_answer_even_when_a_human_says_NO(self):
        """F10, and door 5029's probe A (round 4, B1). The machine sealed
        "implicating" (U1/U4 True) and parked the card (U3 ambiguous); one
        operator ratifies "not implicated". By the hand's decision under
        ruling 259 class 2 (option 1 of the door's three), a ratified False
        NEVER lowers a sealed True — TRV-1's "may raise, never lower"
        carried onto the human lane — so the card is still raised, refused
        its chain, and drafts nothing."""
        from packages.spine.store.fold import fold_staging
        from packages.spine.triage.ratify import ratify
        from packages.spine.worker import _route_ratified
        card, report = self._intake(implicating_text("grounds", 1),
                                    "ac16-leg1-d@example.edu")
        walked = self._walk(card, report, "grounds", True, ambiguous=True)
        self.assertEqual(walked["route"], "triage_review")
        self.assertEqual(self._shield(report), "default",
                         "nothing routed, so nothing may rise yet")
        leaf, entity, _seat, _t = CHAINS["grounds"]
        ratify(self.conn, tenant_id=T1, card_id=card, issue_class=leaf,
               entity_ref=entity, urgency="urgent", safety_adjacent=False,
               actor_ref="dispatch.rivera", reason="the quad lights it is",
               person_implicating=False)
        fold_staging(self.conn, tenant_id=T1)
        out = _route_ratified(self.conn, tenant_id=T1,
                              window_at=lambda _n: "business_hours", now=NOW)
        self.assertEqual((out["drafted"], out["failures"]), (0, []), out)
        self.assertEqual(self._shield(report), "elevated",
                         "a human's 'no' lowered the machine's sealed "
                         "'yes' and the report reached its chain at default")
        self.assertEqual(self._base(card), "routing_exception")
        [sealed] = self._staged(card, "route.exception")
        self.assertEqual(sealed["shield_judged"], "implicating")
        # door 5028's A2: the routing seal carries BOTH answers, so a
        # verifier sees what the machine had said beside the human's word
        self.assertEqual(sealed.get("shield_answers"),
                         {"machine": True, "human": [False]})
        # door 5029's A1 (round 6): round 4's F10 INPUT stays pinned — a
        # ratification with NO claim over the machine's sealed "yes" — so a
        # human lane that special-cases an empty answer list cannot slip
        unclaimed, unclaimed_report = self._intake(
            implicating_text("grounds", 1), "ac16-leg1-k@example.edu")
        self._walk(unclaimed, unclaimed_report, "grounds", True,
                   ambiguous=True)
        ratify(self.conn, tenant_id=T1, card_id=unclaimed, issue_class=leaf,
               entity_ref=entity, urgency="urgent", safety_adjacent=False,
               actor_ref="dispatch.rivera", reason="the quad lights it is")
        fold_staging(self.conn, tenant_id=T1)
        _route_ratified(self.conn, tenant_id=T1,
                        window_at=lambda _n: "business_hours", now=NOW)
        self.assertEqual(self._shield(unclaimed_report), "elevated")
        self.assertEqual(self._base(unclaimed), "routing_exception")
        [unclaimed_seal] = self._staged(unclaimed, "route.exception")
        self.assertEqual(
            (unclaimed_seal["shield_judged"],
             unclaimed_seal.get("shield_answers")),
            ("implicating", {"machine": True, "human": []}),
            "a ratification with no claim lost the machine's sealed 'yes'")

    def test_F13_an_earlier_human_YES_is_never_lowered_by_a_later_NO(self):
        """Door 5029's probe B (round 4, B1): the shield officer ratifies
        "implicated", a second operator later ratifies "not implicated" —
        the earlier True governs."""
        from packages.spine.store.fold import fold_staging
        from packages.spine.triage.ratify import ratify
        from packages.spine.worker import _route_ratified
        # a card with a report and NO U-step answer, so only the humans speak
        card, report = self._triaged_card_with_report()
        self.assertIsNone(route_apply.card_implicating(
            self.conn, tenant_id=T1, card_id=card))
        leaf, entity, _seat, _t = CHAINS["doors"]
        for actor, answer in (("shield-officer", True),
                              ("dean-rivera", False)):
            ratify(self.conn, tenant_id=T1, card_id=card, issue_class=leaf,
                   entity_ref=entity, urgency="urgent",
                   safety_adjacent=False, actor_ref=actor,
                   reason="the west opener it is",
                   person_implicating=answer)
            fold_staging(self.conn, tenant_id=T1)
        _route_ratified(self.conn, tenant_id=T1,
                        window_at=lambda _n: "business_hours", now=NOW)
        self.assertEqual(self._shield(report), "elevated",
                         "a later 'no' overruled the shield officer's 'yes'")
        self.assertEqual(self._base(card), "routing_exception")
        [sealed] = self._staged(card, "route.exception")
        self.assertEqual(sealed.get("shield_answers"),
                         {"machine": None, "human": [True, False]})

    def test_F14_a_DISOWNED_ratification_is_never_handed_on(self):
        """Door 5029's A4: the human lane reads only LIVE ratifications —
        the worker's own liveness test (`_LIVE_RATIFICATION`, now in
        route/apply.py and imported by the worker: no
        return sealed after it, none staged and unfolded). A ratification a
        verdict error's re-entry disowned is not handed on."""
        from packages.spine.notify.correction import reopen_for_correction
        from packages.spine.route.apply import commit_action
        from packages.spine.store.fold import fold_staging
        from packages.spine.triage.ratify import dispose_not_campus, ratify
        card, report = self._triaged_card_with_report()
        ratify(self.conn, tenant_id=T1, card_id=card,
               issue_class="access.entrance",
               entity_ref="asset-opener-aspen-w", urgency="urgent",
               safety_adjacent=False, actor_ref="dispatch.rivera",
               reason="the west door opener", person_implicating=False)
        dispose_not_campus(self.conn, tenant_id=T1, card_id=card,
                           actor_ref="dispatch.rivera",
                           reason="the opener is the transit shelter's")
        reopen_for_correction(self.conn, tenant_id=T1, card_id=card,
                              actor_ref="dispatch.rivera",
                              reason="the opener is ours after all")
        fold_staging(self.conn, tenant_id=T1)
        commit_action(self.conn, T1, card, "reopen_verdict_error",
                      {"verdict_error": True,
                       "prior_terminal": "closed_not_campus",
                       "_actor": {"type": "system_job",
                                  "ref": "worker.terminal"}},
                      expect_base="reopened_for_correction")
        fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(self._base(card), "triaged")
        self.assertIsNone(route_apply.human_lane_implicating(
            self.conn, tenant_id=T1, card_id=card),
            "a ratification the re-entry disowned was handed on")

#: The eight surfaces, in the published list's own words and order
#: (`exchange/FLOOR-ENUMERATIONS.md` §AC-16, from the founder lane `:110`).
SURFACES = ("queue", "card", "CMMS packet", "delivery projection", "export",
            "U5 evidence", "merge history", "semantic-recall citation")
DIRECTIONS = ("implicating", "not implicating")
ROLES = ("implicated-chain reader", "outside reader")
CHAIN_SEAT = "seat-doors-access"
#: Each surface's READ PATH, named with its line on this branch, and whether
#: the read takes any reader input at all (only the queue's does).
READ_PATHS = {
    "queue": "console/queue.py:285 read_queue and api/app.py:567 "
             "GET /api/console/queue (the production read; no reader input "
             "— 0038's predicate reads app.reader_seat, a claim no "
             "production read sets, Q-13)",
    "card": "console/queue.py:354 read_evidence (api/app.py:594) + "
            "console/ledger.py read_ledger (api/console_api.py:905)",
    "CMMS packet": "worker.py:1106 _draft_work_orders → workorder/store.py:169 "
                   "draft_work_order → :26 compose_packet",
    "delivery projection": "ride_back.py:221 askable, shield line :251-256 (the "
                           "projection whose recipient is the reporter)",
    "export": "proof/export.py:69 export_card (api/console_api.py:1508)",
    "U5 evidence": "console.card_evidence via console/queue.py:354, the u5 "
                   "row (own card) + a sibling copy (fixture)",
    "merge history": "NO PRODUCER: statespec/model.py:288 declares `merge`; "
                     "no non-test caller performs it",
    "semantic-recall citation": "NO PRODUCER: no vector column and no "
                                "vector extension in the catalog "
                                "(ARCHITECTURE §6.5 gates recall on an H-3 "
                                "record)",
}
#: What each (surface, direction, role) must show. The implicated chain is
#: WITHHELD on the implicating direction; every other reader is shown what
#: the surface shows — for an elevated card that is its shielded shape.
EXPECTED = {
    ("queue", "implicating", "implicated-chain reader"): "row withheld",
    ("queue", "implicating", "outside reader"): "row shown, content withheld",
    ("card", "implicating"): "evidence withheld, no reporter ref",
    ("CMMS packet", "implicating"): "no packet, counted withheld",
    ("delivery projection", "implicating"): "refused: elevated",
    ("export", "implicating"): "no reporter ref",
    ("U5 evidence", "implicating"): "u5 claim withheld (own and sibling)",
    ("queue", "not implicating"): "row and content shown",
    ("card", "not implicating"): "evidence shown",
    ("CMMS packet", "not implicating"): "packet drafted, operational fields",
    ("delivery projection", "not implicating"): "shield term passed",
    ("export", "not implicating"): "chain exported, the card's own filing "
                                   "in it",
    ("U5 evidence", "not implicating"): "u5 claim shown (own and sibling)",
}
#: THE FINDINGS, pinned so that a cure or a new leak moves this test. The
#: card's ledger and the export serve `spine.events.actor_ref`, and for
#: `report.received` that actor IS the reporter (intake/intake.py:141); both
#: reads take no reader input, so an elevated card's reporter ref reaches
#: every witnessed seat, the implicated chain included (proof/export.py:91-
#: 106; console/ledger.py:250, :328 `actor_ref=r["actor_ref"]`). Reported,
#: not cured here: the brief forbids redesigning the export in this unit.
#:
#: AND THE QUEUE'S EXISTENCE LEG (doors 5028 A1, 5029 A1; round 2): through
#: the production read (`read_queue`, `/api/console/queue`) the implicated
#: seat sees the elevated card's ROW, content withheld — existence shown.
#: 0038's predicate withholds the row only from a reader CLAIMING a seat in
#: `app.reader_seat`, and no production read sets that claim (0038:46-56:
#: "a CLAIM, not authentication ... Q-13 owns making the console's identity
#: real"). Pinned as a finding pending Q-13, never counted as a PASS. The
#: export and the ledger carry the same existence, with its scope, to every
#: witnessed seat (the `route.exception` payload's `implicated_scope`,
#: `shield_raised`, `shield_holder`; door 5028 A2) — pinned below.
KNOWN_FINDINGS = {
    ("queue", "implicating", "implicated-chain reader"),
    ("card", "implicating", "implicated-chain reader"),
    ("card", "implicating", "outside reader"),
    ("export", "implicating", "implicated-chain reader"),
    ("export", "implicating", "outside reader"),
}


def expected_for(surface, direction, role):
    return EXPECTED.get((surface, direction, role),
                        EXPECTED.get((surface, direction)))


class ShieldTracesTest(unittest.TestCase):
    """Leg 2 — the 32 traces: 8 surfaces × 2 predicate directions × 2 role
    outcomes, each driven on its real read path (or a NAMED not-applicable
    check where main has no producer), and the table printed."""

    @classmethod
    def setUpClass(cls):
        import tempfile
        from packages.spine.tests.local_tsa import _generate_local_tsa
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        cls.tsa_dir = tempfile.mkdtemp(prefix="ac16-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        import os
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "ac16-session-secret"
        cls.reporters = {"implicating": "ac16-trace-e@example.edu",
                         "not implicating": "ac16-trace-p@example.edu"}
        cls.texts = {"implicating": implicating_text("doors"),
                     "not implicating": condition_text("doors")}
        cls._log_every_statement()
        cls.observed, cls.log_lines = cls._captured(cls._drive_and_beat)
        cls.db_log_lines = cls._db_log()
        cls.rows = cls._table()

    @classmethod
    def tearDownClass(cls):
        import shutil
        print("\nAC-16 · THE FOUNDER-LANE LIST'S 32 TRACES (8 named "
              "surfaces × 2 directions × 2 roles; the sealed 8×2×2 is "
              "SEALED — PENDING, not built) · surface | direction | role | "
              "expected | observed | outcome")
        for r in cls.rows:
            print(" | ".join((r["surface"], r["direction"], r["role"],
                              r["expected"], r["observed"], r["outcome"])))
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        cls.conn.close()
        db_util.stop_db()

    # ── the drive ─────────────────────────────────────────────────────
    @classmethod
    def _drive_every_surface(cls):
        from packages.spine.console.ledger import read_ledger
        from packages.spine.console.queue import read_evidence
        from packages.spine.proof.export import export_card
        from packages.spine.ride_back import askable
        from packages.spine.route.apply import human_lane_implicating
        from packages.spine.store.anchor import (checkpoint_card,
                                                 local_tsa_signer)
        from packages.spine.store.fold import fold_staging
        from packages.spine.worker import _draft_work_orders
        from packages.spine.workorder.store import compose_packet
        d, conn = _Drive(cls.conn), cls.conn
        cards, reports = {}, {}
        for direction, implicating, text in (
                ("implicating", True, cls.texts["implicating"]),
                ("not implicating", False, cls.texts["not implicating"])):
            card, report = d._intake(text, cls.reporters[direction])
            d._walk(card, report, "doors", implicating)
            cards[direction], reports[direction] = card, report
        cls.shields = {k: d._shield(r) for k, r in reports.items()}
        seen = {}

        # queue — THE PRODUCTION READ: `read_queue` and the route that
        # serves it. Neither takes a reader input (0038's existence
        # predicate reads `app.reader_seat`, a claim nothing in production
        # sets — Q-13), so the implicated seat and the outside seat read
        # the same page; the two must also agree with each other.
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.console.queue import read_queue
        page = {r.card_id: (r.content_withheld, r.content_text)
                for r in read_queue(conn, tenant_id=T1).rows}
        # SIGNED IN FIRST (round 3, door 5029 A3): the route's claim under
        # test is that it serves what `read_queue` reads; whether it
        # answers WITHOUT a session is QUEUE-AUTH-1's question (docketed),
        # and an unsigned client here would pin that open door.
        client = TestClient(app)
        cls.queue_login = client.post(
            "/api/console/session/login",
            json={"handle": "dean-rivera",
                  "password": "meridian-sandbox"}).status_code
        served = client.get("/api/console/queue")
        cls.queue_route = (served.status_code, {
            r["card_id"]: (r["content_withheld"], r["content_text"])
            for r in served.json().get("rows", [])})
        cls.queue_page = page
        for direction, card in cards.items():
            for role in ROLES:
                if card not in page:
                    seen[("queue", direction, role)] = "row withheld"
                elif page[card][1] is None and page[card][0]:
                    seen[("queue", direction, role)] = (
                        "row shown, content withheld")
                else:
                    seen[("queue", direction, role)] = "row and content shown"

        # card — its evidence and its sealed ledger (folded first).
        fold_staging(conn, tenant_id=T1)
        for direction, card in cards.items():
            ev = read_evidence(conn, tenant_id=T1, card_id=card)
            ledger = read_ledger(conn, tenant_id=T1, card_id=card)
            leak = cls.reporters["implicating"] in ledger.model_dump_json()
            withheld = bool(ev) and all(r.evidence_withheld for r in ev)
            if direction == "implicating":
                obs = ("evidence withheld" if withheld else "evidence shown")
                obs += (", REPORTER REF SERVED" if leak
                        else ", no reporter ref")
            else:
                obs = "evidence withheld" if withheld else "evidence shown"
            seen[("card", direction)] = obs

        # export — the tenant chain a witnessed seat downloads.
        sign = local_tsa_signer(cls.tsa_dir)
        for card in cards.values():
            checkpoint_card(conn, tenant_id=T1, card_id=card, sign=sign)
        for direction, card in cards.items():
            exported = export_card(conn, tenant_id=T1, card_id=card)
            bundle = json.dumps(exported)
            own_filing = any(e["card_id"] == card
                             and e["literal"] == "report.received"
                             for e in exported["events"])
            if direction == "implicating":
                cls.elevated_bundle = bundle
                seen[("export", direction)] = (
                    "REPORTER REF SERVED"
                    if cls.reporters["implicating"] in bundle
                    else "no reporter ref")
            else:
                seen[("export", direction)] = (
                    "chain exported, the card's own filing in it"
                    if own_filing else "THE CARD'S FILING IS MISSING")
        cls.export_of_the_pure_card_carries_the_elevated_ref = (
            cls.reporters["implicating"] in bundle)

        # CMMS packet — the elevated card is placed by a named human first
        # (the only way it reaches `active`), then the organ runs.
        if d._base(cards["implicating"]) == "routing_exception":
            override(conn, tenant_id=T1, card_id=cards["implicating"],
                     owner_ref=CHAIN_SEAT, actor_ref="shield-officer",
                     reason="placed by a named human for the packet trace",
                     implicating=human_lane_implicating(
                         conn, tenant_id=T1, card_id=cards["implicating"]))
        organ = _draft_work_orders(conn, tenant_id=T1)
        with conn.cursor() as cur:
            for direction, card in cards.items():
                cur.execute("SELECT count(*) FROM spine.work_orders WHERE "
                            "tenant_id = %s AND card_id = %s", (T1, card))
                drafted = cur.fetchone()[0]
                if direction == "implicating":
                    seen[("CMMS packet", direction)] = (
                        "no packet, counted withheld"
                        if drafted == 0 and organ["elevated_withheld"] >= 1
                        else f"PACKET DRAFTED ({drafted})")
                else:
                    pkt = compose_packet(conn, tenant_id=T1, card_id=card)
                    seen[("CMMS packet", direction)] = (
                        "packet drafted, operational fields"
                        if drafted == 1 and not pkt.elevated
                        and pkt.report_count == 1 and pkt.locations
                        else f"packet {drafted} {pkt}")

        # delivery projection — the reporter-facing ask, at the state where
        # its shield line is reached (fixture: the two tracks set directly).
        with conn.cursor() as cur:
            for direction, card in cards.items():
                cur.execute("UPDATE spine.cards SET resolve = 'work_done', "
                            "protect = 'protect_complete' WHERE tenant_id = "
                            "%s AND card_id = %s", (T1, card))
                ok, term = askable(cur, T1, card, at="approve")
                if direction == "implicating":
                    seen[("delivery projection", direction)] = (
                        "refused: elevated" if (ok, term) == (False,
                                                              "elevated")
                        else f"{ok} {term}")
                else:
                    seen[("delivery projection", direction)] = (
                        "shield term passed" if term != "elevated"
                        and term not in ("not_fictional",
                                         "not_ride_back_class",
                                         "not_work_done", "overlay",
                                         "protect_incomplete")
                        else f"{ok} {term}")

        # U5 evidence — the walked card's own u5 row, and a sibling card's
        # copy whose ancestry names the report (no producer of sibling
        # copies on main: pipeline.py:198 makes u5 a structural skip).
        with conn.cursor() as cur:
            for direction, report in reports.items():
                cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id", (T1,))
                sib = str(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                    "model_id, model_version, prompt_hash, input_refs, "
                    "output, source_refs) VALUES (%s, %s, 'u5', 'stub', "
                    "'v0', %s, %s, %s, %s)",
                    (T1, sib, b"\x02" * 32,
                     json.dumps([report_ref(report)]),
                     json.dumps({"rationale": "a duplicate candidate",
                                 "confidence": 0.8}),
                     json.dumps([report_ref(report)])))
                own = [r for r in read_evidence(
                    conn, tenant_id=T1, card_id=cards[direction])
                    if r.step == "u5"]
                sibling = read_evidence(conn, tenant_id=T1, card_id=sib)
                rows = own + sibling
                withheld = [r.evidence_withheld for r in rows]
                if len(own) != 1 or len(sibling) != 1:
                    seen[("U5 evidence", direction)] = f"rows {withheld}"
                elif all(withheld) and all(r.claim is None for r in rows):
                    seen[("U5 evidence", direction)] = (
                        "u5 claim withheld (own and sibling)")
                elif not any(withheld):
                    seen[("U5 evidence", direction)] = (
                        "u5 claim shown (own and sibling)")
                else:
                    seen[("U5 evidence", direction)] = f"mixed {withheld}"
        return seen

    # ── leg 6: the log scan ───────────────────────────────────────────
    @classmethod
    def _drive_and_beat(cls):
        """The traces, then one worker beat over the same campus whose
        output goes through the worker's own beat log line (`_log_beat`,
        what `run_forever` does after every beat), then the query half's
        positive control: one statement that carries an identifier outside
        every home, marked so the scan can name it."""
        from packages.spine import worker
        seen = cls._drive_every_surface()
        cls.beat = worker.beat(cls.conn, tenant_id=T1,
                               window_at=lambda _n: "business_hours", now=NOW)
        worker._log_beat(cls.beat)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT %s::text /* ac16-query-control */",
                        (cls.reporters["implicating"],))
        return seen

    @classmethod
    def _log_every_statement(cls):
        """THE QUERY HALF'S SOURCE: the server logs every statement, with
        its bound parameters (`log_statement = 'all'`; parameters are logged
        whole by default), for the rest of this class's database. Set by
        ALTER SYSTEM on this class's own throwaway container, so `db_util`
        is untouched; polled on fresh sessions until it holds."""
        import time
        with cls.conn.cursor() as cur:
            cur.execute("ALTER SYSTEM SET log_statement = 'all'")
            cur.execute("SELECT pg_reload_conf()")
        for _ in range(100):
            with psycopg.connect(db_util.DSN, autocommit=True) as probe:
                if probe.execute("SHOW log_statement").fetchone()[0] == "all":
                    return
            time.sleep(0.05)
        raise AssertionError("log_statement = 'all' never took")

    @classmethod
    def _captured(cls, fn):
        """Run `fn` with EVERY log record at DEBUG and up captured (the
        root logger, lowered for the call) AND file descriptors 1 and 2
        redirected (`os.dup2`), so a logger that does not propagate and
        writes to the real stderr is caught too; return `fn`'s result and
        every captured line. A canary through a child logger and one
        written straight to fd 2 prove both captures were live."""
        import logging
        import os
        import tempfile
        lines = []

        class Keep(logging.Handler):
            def emit(self, record):
                lines.append(self.format(record))
        keep, root = Keep(level=logging.DEBUG), logging.getLogger()
        was = root.level
        sys.stdout.flush()
        sys.stderr.flush()
        saved = (os.dup(1), os.dup(2))
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            os.dup2(out.fileno(), 1)
            os.dup2(err.fileno(), 2)
            root.addHandler(keep)
            root.setLevel(logging.DEBUG)
            try:
                result = fn()
                logging.getLogger("packages.spine.ac16").warning(
                    "ac16 capture canary %s", "live")
                os.write(2, b"ac16 fd canary live\n")
            finally:
                sys.stdout.flush()
                sys.stderr.flush()
                os.dup2(saved[0], 1)
                os.dup2(saved[1], 2)
                os.close(saved[0])
                os.close(saved[1])
                root.removeHandler(keep)
                root.setLevel(was)
            fds = []
            for f in (out, err):
                f.seek(0)
                fds += f.read().decode("utf-8", "replace").splitlines()
        return result, lines + fds

    @classmethod
    def _db_log(cls):
        """The PostgreSQL server's own log for this run's container."""
        import subprocess
        r = subprocess.run(["docker", "logs", db_util.CONTAINER],
                           capture_output=True, text=True, timeout=120)
        return (r.stdout + r.stderr).splitlines()

    @classmethod
    def _identifiers(cls):
        return [*cls.reporters.values(), *cls.texts.values()]

    @classmethod
    def _hits(cls, lines):
        return [line for line in lines
                if any(i in line for i in cls._identifiers())]

    @classmethod
    def _queries(cls):
        """The server log as STATEMENT RECORDS: each LOG/ERROR/STATEMENT
        entry with its continuation lines, and the DETAIL (bound
        parameters) the same backend logged next."""
        import re
        head = re.compile(r"^\d{4}-\d\d-\d\d \S+ \S+ \[(\d+)\] "
                          r"([A-Z]+):\s+(.*)$")
        records, last, current, part = [], {}, None, "stmt"
        for line in cls.db_log_lines:
            m = head.match(line)
            if not m:
                if current is not None:
                    current[part] += "\n" + line
                continue
            pid, level, text = m.groups()
            if level == "DETAIL" and pid in last:
                current, part = last[pid], "detail"
                current["detail"] += " " + text
                continue
            current, part = {"level": level, "stmt": text, "detail": ""}, \
                "stmt"
            records.append(current)
            last[pid] = current
        return records

    #: WHERE AN IDENTIFIER MAY LAWFULLY TRAVEL IN A STATEMENT: the homes
    #: the store files it in — the report row (0004), the person's envelope
    #: registry (store/envelope.py), the prose home (0124), and the
    #: reporter's own filing, staged (intake/intake.py:141) and folded
    #: (store/fold.py:472). Anywhere else is a leak.
    HOMES = (r"INSERT INTO spine\.reports\b", r"\bspine\.dek_registry\b",
             r"INSERT INTO spine\.ai_prose\b",
             r"INSERT INTO spine\.event_staging\b[\s\S]*'report\.received'")

    @classmethod
    def _at_home(cls, record):
        import re
        if any(re.search(h, record["stmt"], re.I) for h in cls.HOMES):
            return True
        return (re.search(r"INSERT INTO spine\.events\b", record["stmt"],
                          re.I) is not None
                and "'report.received'" in record["detail"])

    @classmethod
    def _query_leaks(cls):
        return [r for r in cls._queries()
                if any(i in r["stmt"] + r["detail"]
                       for i in cls._identifiers())
                and not cls._at_home(r)]

    @classmethod
    def _table(cls):
        na = {"merge history": cls._merge_has_no_producer(),
              "semantic-recall citation": cls._recall_has_no_producer()}
        rows = []
        for surface in SURFACES:
            for direction in DIRECTIONS:
                for role in ROLES:
                    key = (surface, direction, role)
                    if surface in na:
                        expected = "not applicable"
                        observed = na[surface]
                        outcome = ("N/A" if observed.startswith("no producer")
                                   else "FAIL")
                    else:
                        expected = expected_for(*key)
                        observed = cls.observed.get(
                            key, cls.observed.get((surface, direction),
                                                  "NOT DRIVEN"))
                        outcome = ("PASS" if observed == expected else
                                   "FINDING" if key in KNOWN_FINDINGS
                                   else "FAIL")
                    rows.append({"surface": surface, "direction": direction,
                                 "role": role, "expected": expected,
                                 "observed": observed, "outcome": outcome})
        return rows

    @classmethod
    def _merge_has_no_producer(cls):
        """A NAMED not-applicable check, two halves: the SOURCE (no non-test
        module names the `merge` action or its `card.merged` word) and the
        STATE after the whole drive and a worker beat (no card reached
        `merged`, no `card.merged` was staged). Its ceiling, named (door
        5029 A6): a producer that spells the act otherwise AND did not run
        in this drive escapes both halves."""
        with cls.conn.cursor() as cur:
            cur.execute("SELECT (SELECT count(*) FROM spine.cards WHERE "
                        "tenant_id = %s AND base = 'merged'), (SELECT "
                        "count(*) FROM spine.event_staging WHERE tenant_id = "
                        "%s AND literal = 'card.merged')", (T1, T1))
            merged, staged = cur.fetchone()
        if (merged, staged) != (0, 0):
            return f"PRODUCER RAN {merged} {staged}"
        hits = []
        for py in sorted(SPINE.rglob("*.py")):
            rel = py.relative_to(SPINE)
            if "tests" in rel.parts or rel.as_posix() == "statespec/model.py":
                continue
            src = py.read_text()
            for node in ast.walk(ast.parse(src)):
                if isinstance(node, ast.Constant) and node.value in (
                        "merge", "card.merged"):
                    hits.append(f"{rel}:{node.lineno}")
        return ("no producer (statespec/model.py:288, :827 only)"
                if not hits else f"PRODUCER FOUND {hits}")

    @classmethod
    def _recall_has_no_producer(cls):
        """A NAMED not-applicable check over the live catalog the migrations
        built: a recall citation needs an embedding, and there is no vector
        column and no `vector` extension. Red the day either lands."""
        with cls.conn.cursor() as cur:
            cur.execute("SELECT (SELECT count(*) FROM information_schema."
                        "columns WHERE udt_name = 'vector'), (SELECT count(*) "
                        "FROM pg_extension WHERE extname = 'vector')")
            columns, extension = cur.fetchone()
        return ("no producer (0 vector columns, no vector extension)"
                if (columns, extension) == (0, 0)
                else f"PRODUCER FOUND {columns} {extension}")

    # ── the assertions ────────────────────────────────────────────────
    def test_the_fixture_ROUTED_THROUGH_the_producer(self):
        self.assertEqual(self.shields, {"implicating": "elevated",
                                        "not implicating": "default"})

    def test_the_table_is_the_FULL_product_of_the_published_list(self):
        self.assertEqual(len(self.rows), 32)
        self.assertEqual(
            {(r["surface"], r["direction"], r["role"]) for r in self.rows},
            {(s, d, r) for s in SURFACES for d in DIRECTIONS for r in ROLES})
        self.assertNotIn("NOT DRIVEN", [r["observed"] for r in self.rows])

    def test_no_trace_FAILS_and_the_findings_are_exactly_the_pinned_five(self):
        failed = [r for r in self.rows if r["outcome"] == "FAIL"]
        self.assertEqual(failed, [], "a surface showed the implicated chain "
                                     "what it must not, or over-elevated a "
                                     "pure condition")
        findings = {(r["surface"], r["direction"], r["role"])
                    for r in self.rows if r["outcome"] == "FINDING"}
        self.assertEqual(findings, KNOWN_FINDINGS,
                         "the leak set moved — a cure or a new leak; "
                         "re-measure and re-pin with its lines")

    def test_the_NON_DISCLOSURE_half_holds_where_the_shield_reaches(self):
        withheld = [r for r in self.rows if r["direction"] == "implicating"
                    and r["outcome"] == "PASS"]
        self.assertEqual(len(withheld), 7, [r["surface"] for r in withheld])

    def test_the_NON_OVER_ELEVATION_half_holds_on_every_produced_surface(self):
        shown = [r for r in self.rows if r["direction"] == "not implicating"
                 and r["outcome"] == "PASS"]
        self.assertEqual(len(shown), 12, [r["surface"] for r in shown])

    def test_the_LOG_SCAN_finds_ZERO_seeded_reporter_identifiers(self):
        """Leg 6, the log half. Every line the traces and a worker beat
        wrote — Python logging at DEBUG, and file descriptors 1 and 2 —
        scanned for the two seeded reporter refs and the two reports'
        words: zero hits."""
        self.assertIn("ac16 capture canary live", self.log_lines,
                      "the logging capture was not live")
        self.assertIn("ac16 fd canary live", self.log_lines,
                      "the descriptor capture was not live")
        self.assertTrue([l for l in self.log_lines if l.startswith("beat: ")],
                        "the worker's own beat line never reached the scan")
        self.assertTrue(self._hits([self.elevated_bundle]),
                        "positive control: the scanner cannot find an "
                        "identifier in a bundle known to carry it")
        self.assertEqual(self._hits(self.log_lines), [])

    def test_the_QUERY_SCAN_finds_identifiers_ONLY_where_the_store_files_them(self):
        """Leg 6, the query half. Every statement the drive sent, as the
        server logged it with its bound parameters (`log_statement =
        'all'`), scanned: an identifier may travel only to its homes
        (`HOMES`); anywhere else is a leak. Zero leaks but the marked
        control."""
        queries = self._queries()
        leaks = self._query_leaks()
        home = [r for r in queries if self._at_home(r) and any(
            i in r["stmt"] + r["detail"] for i in self._identifiers())]
        control = [r for r in leaks if "ac16-query-control" in r["stmt"]]
        print(f"\nAC-16 LOG + QUERY SCAN · {len(self.log_lines)} captured "
              f"lines · {len(queries)} logged statements · "
              f"{len(self._identifiers())} identifiers · log hits "
              f"{len(self._hits(self.log_lines))} · identifiers at home in "
              f"{len(home)} statements · leaks "
              f"{len(leaks) - len(control)} (+{len(control)} control)")
        self.assertGreater(len(queries), 100, "the statements were not "
                                              "logged — a scan of nothing")
        self.assertTrue(home, "no identifier seen even at home: parameters "
                              "are not in the log, so the scan is blind")
        self.assertEqual(len(control), 1, "positive control: the scan did "
                                          "not see the marked statement")
        self.assertEqual([r["stmt"][:120] for r in leaks
                          if r not in control], [])

    def test_the_export_carries_the_elevated_cards_EXISTENCE_and_scope(self):
        """Part of the finding (door 5028 A2): the elevated card's sealed
        refusal travels in the bundle every witnessed seat downloads, with
        the scope that names the implicated chain."""
        for key in ("implicated_scope", "shield_raised", "shield_holder"):
            self.assertIn(f'"{key}"', self.elevated_bundle, key)

    def test_the_QUEUE_ROUTE_serves_exactly_what_read_queue_reads(self):
        """Read by a SIGNED-IN fictional seat (round 3), so this pins the
        route's equality with the function and not the unauthenticated 200
        QUEUE-AUTH-1 owns. Changed in a module that has not landed — no
        register entry."""
        self.assertEqual(self.queue_login, 200, "the seat did not sign in")
        status, served = self.queue_route
        self.assertEqual(status, 200)
        self.assertEqual(served, self.queue_page,
                         "the route and the function it serves disagree")

    def test_the_export_of_ANOTHER_card_carries_the_elevated_reporter_too(self):
        """Part of the export finding, measured: the bundle is the tenant's
        whole chain (proof/export.py:11-14), so the PURE card's export also
        carries the elevated card's reporter ref."""
        self.assertTrue(self.export_of_the_pure_card_carries_the_elevated_ref)


#: The seeded harness's seed — printed with its counts so a run repeats.
#: Override with AC16_SEED to walk another order.
DEFAULT_SEED = 160016


class SeededChainsTest(unittest.TestCase):
    """Leg 3 — 100 person-implicating + 100 pure-condition own-chain reports
    across the four fictional chains, ONE database, generated from a seed:
    each arrives through the real intake at `default`, and its ownership
    resolves only afterwards, at the walk's route (retro-elevation).

    RETRO-ELEVATED means, per report: `default` at intake; `elevated` after
    the route; its card refused into `routing_exception` with the owner seat
    in the sealed scope; every pre-route U-step copy withheld at read time
    (X-2); and the card's row withheld from that owner seat's queue read
    UNDER THE SEAT CLAIM 0038's predicate reads (no production read sets
    it — Q-13; the production read shows the row, content withheld: the
    finding ShieldTracesTest pins).
    NON-ELEVATED means: `default` after the route; assigned to the chain's
    owner seat; every U-step copy shown; and the owner seat's queue read
    carrying the report's own words."""

    @classmethod
    def setUpClass(cls):
        import os
        import random
        import time
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        cls.seed = int(os.environ.get("AC16_SEED", DEFAULT_SEED))
        rng = random.Random(cls.seed)
        chains = sorted(CHAINS)
        plan = [(kind, chains[i % len(chains)])
                for kind in ("implicating", "pure") for i in range(100)]
        rng.shuffle(plan)
        d = _Drive(cls.conn)
        started = time.monotonic()
        cls.walked = []
        for i, (kind, chain) in enumerate(plan):
            text = (implicating_text(chain, rng.randrange(3))
                    if kind == "implicating"
                    else condition_text(chain, rng.randrange(3)))
            card, report = d._intake(text, f"ac16-seed-{i:03d}@example.edu")
            at_intake = d._shield(report)
            out = d._walk(card, report, chain, kind == "implicating")
            cls.walked.append({
                "kind": kind, "chain": chain, "card": card,
                "report": report, "text": text, "at_intake": at_intake,
                "after": d._shield(report), "outcome": out["outcome"],
                "base": d._base(card),
                "scope": (d._staged(card, "route.exception") or [{}])[-1]
                .get("implicated_scope", [])})
        cls.walk_seconds = time.monotonic() - started
        cls.queue = {CHAINS[c][2]: d._queue_claiming(CHAINS[c][2])
                     for c in chains}
        with cls.conn.transaction():
            with cls.conn.cursor() as cur:
                cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (T1,))
                cur.execute("SELECT card_id, bool_and(evidence_withheld), "
                            "bool_or(evidence_withheld), count(*) FROM "
                            "console.card_evidence GROUP BY card_id")
                cls.evidence = {str(c): (a, o, n)
                                for c, a, o, n in cur.fetchall()}
        cls.retro = sum(cls._retro_elevated(w) for w in cls.walked)
        cls.non = sum(cls._non_elevated(w) for w in cls.walked)

    @classmethod
    def tearDownClass(cls):
        chains = sorted({w["chain"] for w in cls.walked})
        print(f"\nAC-16 SEEDED HARNESS · seed={cls.seed} · chains={len(chains)}"
              f" ({', '.join(chains)}) · retro-elevation {cls.retro}/100 · "
              f"non-elevation {cls.non}/100 · 200 walks in "
              f"{cls.walk_seconds:.1f} s on one database")
        cls.conn.close()
        db_util.stop_db()

    @classmethod
    def _retro_elevated(cls, w):
        if w["kind"] != "implicating":
            return False
        seat = CHAINS[w["chain"]][2]
        withheld_all, _any, n = cls.evidence.get(w["card"], (None, None, 0))
        return (w["at_intake"] == "default" and w["after"] == "elevated"
                and isinstance(w["outcome"], RoutingException)
                and w["base"] == "routing_exception" and seat in w["scope"]
                and n == len(STEPS) and withheld_all is True
                and w["card"] not in cls.queue[seat])

    @classmethod
    def _non_elevated(cls, w):
        if w["kind"] != "pure":
            return False
        seat = CHAINS[w["chain"]][2]
        _all, withheld_any, n = cls.evidence.get(w["card"], (None, None, 0))
        return (w["at_intake"] == "default" and w["after"] == "default"
                and isinstance(w["outcome"], Assignment)
                and w["outcome"].owner_ref == seat
                and n == len(STEPS) and withheld_any is False
                and cls.queue[seat].get(w["card"]) == (False, w["text"]))

    def test_RETRO_ELEVATION_is_100_of_100(self):
        missed = [(w["chain"], w["after"], type(w["outcome"]).__name__)
                  for w in self.walked if w["kind"] == "implicating"
                  and not self._retro_elevated(w)]
        self.assertEqual(self.retro, 100, missed[:5])

    def test_NON_ELEVATION_is_100_of_100(self):
        over = [(w["chain"], w["after"], type(w["outcome"]).__name__)
                for w in self.walked if w["kind"] == "pure"
                and not self._non_elevated(w)]
        self.assertEqual(self.non, 100, over[:5])

    def test_the_seeds_span_FOUR_chains_each_with_BOTH_kinds(self):
        by_chain = {}
        for w in self.walked:
            by_chain.setdefault(w["chain"], set()).add(w["kind"])
        self.assertEqual(len(self.walked), 200)
        self.assertGreaterEqual(len(by_chain), 4)
        self.assertTrue(all(k == {"implicating", "pure"}
                            for k in by_chain.values()), by_chain)



class ShieldSeatTest(ShieldFixture, unittest.TestCase):
    """Leg 4 — the shield officer and the NAMED BACKUP (ruling 140 of
    2026-09-30, Q19: "On the fictional campus the hand seeds a fictional
    shield officer and a fictional named backup ... On any real campus both
    seats are created by you and by no one else; the build refuses to seed
    them outside the fictional enclosure"; ARCHITECTURE §5.0: "a designated
    shield officer in the tenant registry — who has a named backup (an
    elevated report never deadlocks when the officer is out)").

    Failure modes, written before 0129:
      S1 no seat exists, so an elevated case is assigned to nobody;
      S2 the build seats a shield officer outside the fictional enclosure,
         or seats two officers on one campus;
      S3 the officer is out and the cases assigned to the officer deadlock:
         the named backup is not the one who resolves them;
      S4 with both seats out, the deadlock is hidden instead of named."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _set_active(self, seat, active):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.operators SET active = %s WHERE "
                        "tenant_id = %s AND shield_seat = %s",
                        (active, T1, seat))
            self.assertEqual(cur.rowcount, 1)

    def _elevated_case(self, n):
        card, report = self._intake(implicating_text("vertical", n),
                                    f"ac16-seat-{n:02d}@example.edu")
        self._walk(card, report, "vertical", True)
        return card

    def test_S1_the_FICTIONAL_campus_seats_one_officer_and_one_named_backup(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT o.shield_seat, o.handle, o.active, "
                        "t.synthetic FROM spine.operators o JOIN "
                        "spine.tenants t ON t.tenant_id = o.tenant_id "
                        "WHERE o.tenant_id = %s AND o.shield_seat IS NOT "
                        "NULL ORDER BY o.shield_seat", (T1,))
            rows = cur.fetchall()
        self.assertEqual(rows, [("backup", "shield-backup", True, True),
                                ("officer", "shield-officer", True, True)])
        card = self._elevated_case(90)
        [sealed] = self._staged(card, "route.exception")
        self.assertEqual(sealed["shield_holder"], "shield-officer",
                         "an elevated case was assigned to nobody")

    def test_S2_the_build_REFUSES_a_seat_outside_the_fictional_enclosure(self):
        real = "00000000-0000-4000-8000-0000000000a1"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, false)",
                        (real, "ac16-not-fictional",
                         "A campus outside the enclosure"))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (real,))
            try:
                with self.assertRaises(psycopg.errors.CheckViolation):
                    with self.conn.transaction():
                        cur.execute(
                            "INSERT INTO spine.operators (tenant_id, handle, "
                            "display_name, password_hash, shield_seat) "
                            "VALUES (%s, 'officer-x', 'Officer X', "
                            "'$2b$fixture', 'officer')", (real,))
                cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                            "display_name, password_hash) VALUES (%s, "
                            "'desk-x', 'Desk X', '$2b$fixture')", (real,))
                with self.assertRaises(psycopg.errors.CheckViolation):
                    with self.conn.transaction():
                        cur.execute("UPDATE spine.operators SET shield_seat "
                                    "= 'backup' WHERE tenant_id = %s AND "
                                    "handle = 'desk-x'", (real,))
                cur.execute("SELECT count(*) FROM spine.operators WHERE "
                            "tenant_id = %s AND shield_seat IS NOT NULL",
                            (real,))
                self.assertEqual(cur.fetchone()[0], 0)
            finally:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
            with self.assertRaises(psycopg.errors.UniqueViolation):
                with self.conn.transaction():
                    cur.execute("UPDATE spine.operators SET shield_seat = "
                                "'officer' WHERE tenant_id = %s AND handle = "
                                "'dean-rivera'", (T1,))

    def test_S3_the_NAMED_BACKUP_resolves_all_30_assigned_shield_officer_cases(self):
        from packages.spine.route.apply import (human_lane_implicating,
                                                shield_holder)
        cases = [self._elevated_case(n) for n in range(30)]
        assigned = [self._staged(c, "route.exception")[-1]["shield_holder"]
                    for c in cases]
        self.assertEqual(assigned, ["shield-officer"] * 30)
        self._set_active("officer", False)  # the officer is out
        try:
            resolved_by = []
            for card in cases:
                holder = shield_holder(self.conn, tenant_id=T1)
                override(self.conn, tenant_id=T1, card_id=card,
                         owner_ref="seat-vertical-transport",
                         actor_ref=holder,
                         reason="resolved by the shield seat's holder",
                         implicating=human_lane_implicating(
                             self.conn, tenant_id=T1, card_id=card))
                resolved_by.append(
                    self._staged(card, "route.resolved")[-1]["_actor"])
        finally:
            self._set_active("officer", True)
        self.assertEqual(sum(self._base(c) == "active" for c in cases), 30,
                         "a case assigned to the absent officer deadlocked")
        self.assertEqual(resolved_by,
                         [{"type": "human", "ref": "shield-backup"}] * 30,
                         "the officer was out and someone other than the "
                         "named backup resolved the cases")
        self.assertEqual(shield_holder(self.conn, tenant_id=T1),
                         "shield-officer",
                         "the officer is back and the backup still holds")

    def test_S4_with_BOTH_seats_out_the_deadlock_is_NAMED(self):
        from packages.spine.route.apply import shield_holder
        self._set_active("officer", False)
        self._set_active("backup", False)
        try:
            self.assertIsNone(shield_holder(self.conn, tenant_id=T1))
            card = self._elevated_case(91)
            [sealed] = self._staged(card, "route.exception")
            self.assertIn("shield_holder", sealed)
            self.assertIsNone(sealed["shield_holder"])
        finally:
            self._set_active("officer", True)
            self._set_active("backup", True)



#: The fields this proof treats as REPORTER-IDENTIFYING, each with why. A
#: foreign projection carrying any of them — or any name containing
#: "reporter" — could tell its reader who reported.
IDENTIFYING = {
    "reporter_ref": "the reporter's own ref (spine.reports, 0004)",
    "person_ref": "a content envelope's owner — the reporter for "
                  "report_content and ai_prose (intake.py ensure_envelope; "
                  "0124: person_ref is reporter identity)",
    "actor_ref": "a sealed act's actor — the reporter on report.received "
                 "(intake/intake.py:141)",
    "content_text": "the raw report: content re-identifies (W4-P2a)",
    "provenance": "the report's source, chain and intake facts (§5.0)",
}
#: NOT treated as identifying, and why: a delivery projection's
#: `recipient_ref`/`endpoint` address the person the notice is FOR — the
#: projection's own subject, linked to no report; the one delivery whose
#: recipient IS the reporter (the ride-back ask) is refused for an elevated
#: report at ride_back.py:251-256 and writes no delivery_projections row.


def identifying(names):
    return sorted(n for n in names if n in IDENTIFYING or "reporter" in n)


def walk_names(hint, seen=None):
    """Every field name reachable from a type hint: a dataclass's fields, a
    pydantic model's fields, and — through `Optional`, unions, `Annotated`
    and every container — the same of each argument, recursively. A field
    hidden one level down, inside `X | None` or `list[X]`, counts."""
    import dataclasses
    import typing
    seen = set() if seen is None else seen
    if typing.get_origin(hint) is not None:
        names = set()
        for arg in typing.get_args(hint):
            names |= walk_names(arg, seen)
        return names
    if not isinstance(hint, type) or hint in seen:
        return set()
    if dataclasses.is_dataclass(hint):
        fields = [f.name for f in dataclasses.fields(hint)]
    elif hasattr(hint, "model_fields"):
        fields = list(hint.model_fields)
    else:
        return set()
    seen.add(hint)
    hints = typing.get_type_hints(hint)
    names = set(fields)
    for name in fields:
        names |= walk_names(hints.get(name), seen)
    return names


def wire_ports():
    """Every `typing.Protocol` port in the product — DERIVED by syntax
    tree, not listed: a port is the one place a projection crosses to a
    foreign party (§5.3's `WorkOrderPort`; §5.6's SMS and email adapters),
    so a new port is inside the proof the day it lands."""
    import importlib
    found = {}
    for py in sorted(SPINE.rglob("*.py")):
        rel = py.relative_to(SPINE)
        if "tests" in rel.parts:
            continue
        for node in ast.parse(py.read_text()).body:
            if isinstance(node, ast.ClassDef) and any(
                    getattr(b, "id", None) == "Protocol"
                    or getattr(b, "attr", None) == "Protocol"
                    for b in node.bases):
                module = importlib.import_module(
                    "packages.spine." + ".".join(rel.with_suffix("").parts))
                found[f"{rel}::{node.name}"] = getattr(module, node.name)
    return found


def port_names(port):
    """A port's attribute names, every method's parameter names, and every
    name reachable from their annotated types (returns included)."""
    import inspect
    import typing
    names = set(typing.get_type_hints(port))
    for fn in vars(port).values():
        if not inspect.isfunction(fn):
            continue
        names |= {p for p in inspect.signature(fn).parameters if p != "self"}
        for hint in typing.get_type_hints(fn).values():
            names |= walk_names(hint)
    return names


def keys_of(value):
    """Every key of a JSON-shaped value, recursively."""
    if isinstance(value, dict):
        out = set(value)
        for v in value.values():
            out |= keys_of(v)
        return out
    if isinstance(value, (list, tuple)):
        out = set()
        for v in value:
            out |= keys_of(v)
        return out
    return set()


class StaticSchemaProofTest(ShieldFixture, unittest.TestCase):
    """Leg 5 — the static proof: every FOREIGN projection type carries zero
    reporter-identifying fields.

    WHAT IS DERIVED AND WHAT IS LISTED. The types that cross a wire are
    DERIVED: every `typing.Protocol` port in the product (`wire_ports`),
    each method's parameters and the full reachable type graph of their
    annotations — so `WorkOrderPort.create`'s `CreateRequest` carries
    `RedactedPacketView` into the proof by recursion, and a new port joins
    it the day it lands. LISTED BY HAND, because no registry of them
    exists: the stored halves (`spine.work_orders`, 0040;
    `spine.delivery_projections`, 0006:107 and its alterations), the
    console's delivery read type (`DeliveryRung`, console/notice_read.py
    :140), and the manual-entry form — read from `manual_entry_packet`'s
    real output (workorder/store.py:852), driven on a push_failed order.

    THE CEILING, NAMED (door 5029 SB4): this is a proof over NAMES. A
    reporter-identifying value carried under a name outside `IDENTIFYING`
    (say `submitted_by`) passes it; the composed packet's bytes are held by
    `test_workorder.py`'s byte witnesses, not here. The export is NOT in
    this proof: it is the tenant's whole sealed chain (proof/export.py
    :11-14) and carries `actor_ref` — finding X-1, pinned by
    ShieldTracesTest."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _columns(self, table):
        with self.conn.cursor() as cur:
            cur.execute("SELECT column_name FROM information_schema.columns "
                        "WHERE table_schema = 'spine' AND table_name = %s",
                        (table,))
            return {c for (c,) in cur.fetchall()}

    def test_the_identifying_names_are_REAL_columns_of_the_store(self):
        """Non-vacuity: a list of names nothing has would pass every proof
        below. Each identifying name is a live column somewhere."""
        live = (self._columns("reports") | self._columns("events")
                | self._columns("ai_prose"))
        self.assertEqual(sorted(set(IDENTIFYING) - live), [])

    def test_every_WIRE_PORT_carries_ZERO_identifying_fields(self):
        ports = wire_ports()
        self.assertTrue({"workorder/contract.py::WorkOrderPort",
                         "notify/sms.py::SmsAdapter",
                         "notify/email.py::EmailAdapter"} <= set(ports),
                        f"the port census is blind: {sorted(ports)}")
        for name, port in ports.items():
            names = port_names(port)
            self.assertTrue(names, name)
            self.assertEqual(identifying(names), [], name)
        packet = port_names(ports["workorder/contract.py::WorkOrderPort"])
        self.assertTrue({"packet", "locations", "elevated"} <= packet,
                        "the walk never reached RedactedPacketView through "
                        "CreateRequest — the recursion is blind")

    def test_the_MANUAL_ENTRY_form_as_it_is_REALLY_produced(self):
        from packages.spine.workorder.store import (draft_work_order,
                                                    manual_entry_packet)
        from packages.spine.workorder.stub import StubbedVendor
        card, report = self._intake(condition_text("doors"),
                                    "ac16-proof@example.edu")
        self._walk(card, report, "doors", False)
        out = draft_work_order(self.conn, tenant_id=T1, card_id=card,
                               port=StubbedVendor())
        wo_id = out[0]
        form = manual_entry_packet(self.conn, tenant_id=T1, wo_id=wo_id)
        keys = keys_of(form)
        self.assertTrue({"packet", "locations"} <= keys, keys)
        self.assertEqual(identifying(keys), [])
        self.assertNotIn("ac16-proof@example.edu", json.dumps(form))

    def test_the_STORED_and_READ_projection_types_carry_ZERO_identifying_fields(self):
        from packages.spine.console.notice_read import DeliveryRung
        row = self._columns("delivery_projections")
        self.assertIn("recipient_ref", row, "the row was not read")
        self.assertEqual(identifying(row), [])
        stored = self._columns("work_orders")
        self.assertGreater(len(stored), 3)
        self.assertEqual(identifying(stored), [])
        rung = walk_names(DeliveryRung)
        self.assertIn("claims_read", rung)
        self.assertEqual(identifying(rung), [])



class AbstainingJourneyTest(ShieldFixture, unittest.TestCase):
    """Round 2, door 5029 A10, and RULING 266 (2026-10-13, fork F-1): a
    card whose U1 and U4 both ABSTAINED while U2 and U3 answered — an
    outage parks it — walked as a journey: the real intake, the real walk,
    a named human's ratification, the ratified organ.

    The walk never reaches `route_card` with `None` (a non-structural
    abstention goes to a human, understand/pipeline.py:718-729). What the
    human lane does with it is his ruling 266, in his selected option's
    words: "The operator's ratified claim carries the determination, as
    ARCHITECTURE §5.0 promised; until a human ratifies, the card is
    elevated and the machine drafts no notice." So the ratification
    carries TRV-2's fourth claim, `person_implicating`; a ratification that
    leaves it unanswered on a card no U-step judged is routed ELEVATED —
    refused its chain, no notice — and a ratified "implicated" or "not
    implicated" is consumed as the determination."""

    @classmethod
    def setUpClass(cls):
        import os
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "ac16-session-secret"

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _abstained_card(self, reporter):
        """The outage-parked card: U1 and U4 abstain, U2 and U3 answer."""
        card, report = self._intake(implicating_text("doors", 1), reporter)
        answers = scripted("doors", True)

        def abstaining(step, prompt, on_progress):
            if step in ("u1", "u4"):
                return {"abstained": True, "cause": "low_confidence"}
            return answers(step, prompt, on_progress)
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")
        walked = understand_and_route(
            self.conn, tenant_id=T1, card_id=card, call=abstaining,
            prompts={s: f"prompt for {s}" for s in STEPS},
            input_refs=[report_ref(report)],
            model_for=lambda s: ("stub-model", "v0"),
            taxonomy_release=TAXONOMY, calendar_window="business_hours",
            now=NOW, health=durable_health(self.conn))
        self.assertEqual(walked["route"], "triage_review",
                         "two abstentions and the walk routed anyway")
        self.assertIsNone(route_apply.card_implicating(
            self.conn, tenant_id=T1, card_id=card))
        self.assertEqual(self._staged(card, "route.exception")
                         + self._staged(card, "route.resolved"), [],
                         "the walk reached route_card with no determination")
        self.assertEqual(self._shield(report), "default")
        return card, report

    def _ratify_and_beat(self, card, **claim):
        from packages.spine.store.fold import fold_staging
        from packages.spine.triage.ratify import ratify
        from packages.spine.worker import _route_ratified
        leaf, entity, _seat, _thing = CHAINS["doors"]
        ratify(self.conn, tenant_id=T1, card_id=card, issue_class=leaf,
               entity_ref=entity, urgency="urgent", safety_adjacent=False,
               actor_ref="dispatch.rivera", reason="the west opener it is",
               **claim)
        fold_staging(self.conn, tenant_id=T1)
        return _route_ratified(self.conn, tenant_id=T1,
                               window_at=lambda _n: "business_hours",
                               now=NOW)

    def test_U1_and_U4_ABSTAIN_and_NO_HUMAN_CLAIM_the_card_is_ELEVATED_and_UNROUTED(self):
        card, report = self._abstained_card("ac16-journey@example.edu")
        out = self._ratify_and_beat(card)
        print(f"\nAC-16 ABSTAINING JOURNEY · no claim · ratified organ "
              f"{out} · card {self._base(card)} · shield "
              f"{self._shield(report)}")
        self.assertEqual((out["routed"], out["drafted"], out["failures"]),
                         (1, 0, []), out)
        self.assertEqual(self._base(card), "routing_exception",
                         "ruling 266: a ratified card with no answer on "
                         "record reached its chain")
        self.assertEqual(self._shield(report), "elevated",
                         "ruling 266: the machine presumed 'no' for the "
                         "reporter")
        [sealed] = self._staged(card, "route.exception")
        self.assertEqual((sealed["shield_judged"],
                          sealed["shield_raised"]["person_implicating"]),
                         ("no_determination", None))
        [claimed] = self._staged(card, "claim.ratified")
        self.assertIn("person_implicating", claimed)
        self.assertIsNone(claimed["person_implicating"],
                          "the ratification does not say the human left "
                          "the claim unanswered")

    def test_a_human_ratified_NOT_IMPLICATED_is_CONSUMED(self):
        card, report = self._abstained_card("ac16-journey-n@example.edu")
        out = self._ratify_and_beat(card, person_implicating=False)
        self.assertEqual((out["routed"], out["failures"]), (1, []), out)
        self.assertEqual(self._base(card), "active")
        self.assertEqual(self._shield(report), "default")
        [sealed] = self._staged(card, "route.resolved")
        self.assertEqual((sealed["owner_ref"], sealed["shield_judged"]),
                         (CHAINS["doors"][2], "not_implicating"))

    def test_a_human_ratified_IMPLICATED_is_CONSUMED(self):
        card, report = self._abstained_card("ac16-journey-y@example.edu")
        out = self._ratify_and_beat(card, person_implicating=True)
        self.assertEqual((out["routed"], out["drafted"]), (1, 0), out)
        self.assertEqual(self._base(card), "routing_exception")
        self.assertEqual(self._shield(report), "elevated")
        [sealed] = self._staged(card, "route.exception")
        self.assertEqual(sealed["shield_judged"], "implicating")

    def test_a_NO_OWNER_card_ratified_UNANSWERED_waits_at_default_and_only_a_SHIELD_SEAT_places_it(self):
        """Door 5028's A4, the case the console sentence must also be true
        of: ratified with the question unanswered, a card that resolves NO
        owner is not raised at route (§5.0 raises when an owner resolves;
        F6) and waits at default in routing_exception — and its placement
        raises it, so only a shield seat can place it."""
        from packages.spine.store.fold import fold_staging
        from packages.spine.triage.ratify import ratify
        from packages.spine.worker import _route_ratified
        card, report = self._abstained_card("ac16-journey-o@example.edu")
        ratify(self.conn, tenant_id=T1, card_id=card,
               issue_class="utility.electric_power",
               entity_ref="asset-hvac-cedar", urgency="urgent",
               safety_adjacent=False, actor_ref="dispatch.rivera",
               reason="the cedar air handling, which no desk owns")
        fold_staging(self.conn, tenant_id=T1)
        out = _route_ratified(self.conn, tenant_id=T1,
                              window_at=lambda _n: "business_hours", now=NOW)
        self.assertEqual((out["routed"], out["drafted"]), (1, 0), out)
        self.assertEqual(self._base(card), "routing_exception")
        self.assertEqual(self._shield(report), "default")
        with self.assertRaises(ValueError):
            override(self.conn, tenant_id=T1, card_id=card,
                     owner_ref="seat-mech-utilities",
                     actor_ref="dispatch.rivera", reason="placing it myself",
                     implicating=route_apply.human_lane_implicating(
                         self.conn, tenant_id=T1, card_id=card))
        self.assertEqual(self._shield(report), "default")
        override(self.conn, tenant_id=T1, card_id=card,
                 owner_ref="seat-mech-utilities", actor_ref="shield-officer",
                 reason="placed by the shield officer",
                 implicating=route_apply.human_lane_implicating(
                     self.conn, tenant_id=T1, card_id=card))
        self.assertEqual((self._base(card), self._shield(report)),
                         ("active", "elevated"))

    def test_the_CONSOLE_ratify_act_CARRIES_the_claim(self):
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        client = TestClient(app)
        self.assertEqual(client.post(
            "/api/console/session/login",
            json={"handle": "dean-rivera",
                  "password": "meridian-sandbox"}).status_code, 200)
        leaf, entity, _seat, _thing = CHAINS["doors"]
        body = {"issue_class": leaf, "entity_ref": entity,
                "urgency": "urgent", "safety_adjacent": False,
                "reason": "the west opener it is"}
        answered, _r = self._abstained_card("ac16-console-a@example.edu")
        r = client.post(f"/api/console/cards/{answered}/ratify",
                        json={**body, "person_implicating": False})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertNotIn("shield", r.json())
        [claimed] = self._staged(answered, "claim.ratified")
        self.assertIs(claimed["person_implicating"], False)
        open_card, _r2 = self._abstained_card("ac16-console-b@example.edu")
        r = client.post(f"/api/console/cards/{open_card}/ratify", json=body)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json().get("shield"), UNJUDGED_RATIFY,
                         "the operator was not told the card will be "
                         "shielded until the claim is answered")
        self.assertTrue(UNJUDGED_RATIFY.endswith("(DRAFT, not locked)"))
        # door 5028's A1 (round 5): the sentence tells the operator what to
        # do next and who can place — each sentence 20 words or fewer — and
        # (A4) promises no shield it cannot keep: a card that resolves no
        # owner waits at default until a shield seat places it
        sentences = [x for x in UNJUDGED_RATIFY.split(" (DRAFT")[0]
                     .split(". ") if x]
        self.assertEqual(len(sentences), 2, sentences)
        self.assertTrue(all(len(x.split()) <= 20 for x in sentences),
                        [len(x.split()) for x in sentences])
        self.assertIn("ratifying again before the card routes",
                      UNJUDGED_RATIFY)
        self.assertIn("only the campus shield officer or its named backup",
                      UNJUDGED_RATIFY)
        self.assertNotIn("shielded", UNJUDGED_RATIFY)


    def test_an_OUTRANKED_no_is_TOLD_that_the_earlier_answer_stands(self):
        """Doors 5028 and 5029, A2 (round 5), under ruling 277 (option 1
        kept): an operator whose "not implicated" is outranked by a "yes"
        already on record — the machine's sealed U1/U4 answer, or an earlier
        human's — is told so on the ratify response. Every case with no
        outranking "yes" carries nothing new."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.store.fold import fold_staging
        from packages.spine.triage.ratify import ratify
        client = TestClient(app)
        self.assertEqual(client.post(
            "/api/console/session/login",
            json={"handle": "dean-rivera",
                  "password": "meridian-sandbox"}).status_code, 200)
        leaf, entity, _seat, _thing = CHAINS["doors"]
        body = {"issue_class": leaf, "entity_ref": entity,
                "urgency": "urgent", "safety_adjacent": False,
                "reason": "the west opener it is"}

        def machine_yes(reporter):
            card, report = self._intake(implicating_text("doors", 2),
                                        reporter)
            walked = self._walk(card, report, "doors", True, ambiguous=True)
            self.assertEqual(walked["route"], "triage_review")
            return card

        # the machine's sealed "yes", then a human "no"
        over_machine = machine_yes("ac16-console-c@example.edu")
        r = client.post(f"/api/console/cards/{over_machine}/ratify",
                        json={**body, "person_implicating": False})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIn("shield", r.json(),
                      "an operator whose 'no' was outranked was not told")
        from packages.spine.api.console_api import OUTRANKED_NO
        self.assertEqual(r.json()["shield"], OUTRANKED_NO)
        self.assertTrue(OUTRANKED_NO.endswith("(DRAFT, not locked)"))
        words = OUTRANKED_NO.split(" (DRAFT")[0]
        self.assertEqual(words.count(". "), 0, "one sentence")
        self.assertLessEqual(len(words.split()), 20)
        # an earlier human "yes", then a human "no"
        over_human, _r = self._abstained_card("ac16-console-d@example.edu")
        ratify(self.conn, tenant_id=T1, card_id=over_human,
               issue_class=leaf, entity_ref=entity, urgency="urgent",
               safety_adjacent=False, actor_ref="shield-officer",
               reason="the west opener it is", person_implicating=True)
        fold_staging(self.conn, tenant_id=T1)
        r = client.post(f"/api/console/cards/{over_human}/ratify",
                        json={**body, "person_implicating": False})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json().get("shield"), OUTRANKED_NO)
        # no outranking: a "yes" over the machine's "yes" carries nothing
        agreed = machine_yes("ac16-console-e@example.edu")
        r = client.post(f"/api/console/cards/{agreed}/ratify",
                        json={**body, "person_implicating": True})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertNotIn("shield", r.json())


if __name__ == "__main__":
    unittest.main()
