"""AC-16 · THE REPORTER SHIELD, END TO END (ruling 242; ruling 200: built to
exactly the published list, `exchange/FLOOR-ENUMERATIONS.md` §AC-16).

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

**WHAT THIS MODULE DOES NOT CLAIM.** The human lanes (a ratified card, a
manual placement) raise on a SEALED answer only: where no U-step answered
(an outage-parked card), TRV-2's source — "the triage operator's ratified
claims" — has no field in `triage/ratify.py::ratify`, and both readings of
that gap narrow somebody's promise. That case is the founder's fork, named in
the maker's report, and nothing here pins it either way.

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
            now=NOW, health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True),
                provider=health_provider(self.conn)))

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

    def _queue_as(self, seat):
        """`console.queue` under the console reader, claiming `seat` — the
        input 0038's existence predicate reads. card_id -> (withheld,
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
        chain_view = self._queue_as("seat-doors-access")
        self.assertNotIn(card, chain_view,
                         "the implicated seat can see the elevated card "
                         "exists (0038's predicate never engaged)")
        outside = self._queue_as(OUTSIDE_SEAT)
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
        self.assertEqual(self._queue_as("seat-doors-access").get(card),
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
        # asset-hvac-cedar has no route_to (0032): no owner resolves, so
        # there is no chain yet and nothing rises.
        card, report = self._intake("My supervisor on the mech desk keeps "
                                    "the cedar air handling off to punish "
                                    "us.", "ac16-leg1-c@example.edu")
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
            now=NOW, health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True),
                provider=health_provider(self.conn)))
        self.assertIsInstance(walked["outcome"], RoutingException)
        self.assertEqual(self._shield(report), "default",
                         "no owner resolved, so no own-chain owner exists")
        override(self.conn, tenant_id=T1, card_id=card,
                 owner_ref="seat-mech-utilities", actor_ref="dispatch.rivera",
                 reason="the mech desk owns the air handling",
                 implicating=route_apply.card_implicating(
                     self.conn, tenant_id=T1, card_id=card))
        self.assertEqual(self._shield(report), "elevated",
                         "F6: ownership resolved at the human's placement "
                         "and the shield did not rise then")
        [placed] = self._staged(card, "route.resolved")
        self.assertEqual(placed["shield_raised"]["reports"], [report])

    def test_F7_a_REROUTE_AWAY_never_LOWERS(self):
        card, report = self._intake(implicating_text("doors", 2),
                                    "ac16-leg1-e@example.edu")
        self._walk(card, report, "doors", True)
        self.assertEqual(self._shield(report), "elevated")
        override(self.conn, tenant_id=T1, card_id=card,
                 owner_ref="seat-grounds-lighting",
                 actor_ref="dispatch.rivera", reason="placed away",
                 implicating=False)
        self.assertEqual(self._shield(report), "elevated",
                         "F7: a re-route away LOWERED the shield")
        [placed] = self._staged(card, "route.resolved")
        self.assertNotIn("shield_raised", placed,
                         "a placement that raised nothing sealed a raise")

    def test_F8_every_PRODUCTION_caller_hands_over_a_DETERMINATION(self):
        """A caller that omits `implicating=` is the forgetting caller: the
        default judges nothing and nothing rises. Census by AST over every
        non-test module, so a fourth caller is caught the day it lands."""
        calls, missing = 0, []
        for path in sorted(SPINE.rglob("*.py")):
            if "tests" in path.relative_to(SPINE).parts:
                continue
            for node in ast.walk(ast.parse(path.read_text())):
                if not isinstance(node, ast.Call):
                    continue
                name = getattr(node.func, "id", None) or getattr(
                    node.func, "attr", None)
                if name not in ("route_card", "override"):
                    continue
                calls += 1
                if not any(k.arg == "implicating" for k in node.keywords):
                    missing.append(f"{path.name}:{node.lineno} {name}")
        self.assertGreaterEqual(calls, 3, "the census found no caller — it "
                                          "is measuring nothing")
        self.assertEqual(missing, [], "production callers that hand the "
                                      "shield no determination")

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

    def test_F10_the_RATIFIED_lane_raises_on_a_SEALED_answer(self):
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
               actor_ref="dispatch.rivera", reason="the quad lights it is")
        fold_staging(self.conn, tenant_id=T1)
        out = _route_ratified(self.conn, tenant_id=T1,
                              window_at=lambda _n: "business_hours", now=NOW)
        self.assertEqual(out["failures"], [], out)
        self.assertEqual(self._shield(report), "elevated",
                         "the human lane routed a sealed person-implicating "
                         "report to its chain without raising the shield")
        self.assertEqual(self._base(card), "routing_exception")


if __name__ == "__main__":
    unittest.main()
