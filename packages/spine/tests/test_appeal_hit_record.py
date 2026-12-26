"""F-AP1: an anchored true hit cannot inherit an earlier false verdict.

The two acts have the same receipt and damper content key, but different
tripwire verdicts. A true hit needs its own appeal.opened record and the
existing legal none-to-engaged transition. The first human act remains
immutable. Fictional campus and identities only; no send or paging claim.
"""
import os
import pathlib
import re
import sys
import tempfile
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import content_key  # noqa: E402
from packages.spine.intake.tripwire import (  # noqa: E402
    TRIPWIRE_VERSION, tripwire_hit)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402


TENANT = db_util.TENANT
EXPORT_TENANT = "00000000-0000-4000-8000-000000009003"
SEAT = "dean-rivera"  # 0092's fictional seeded seat
#: (2026-11-22, issue #651) the seeded on-call this module seats: her
#: contests are routed to it, and only the seat that holds a contest answers
#: it, so the answers below are its (~~SEAT's~~)
HOLDER = "ops-lead"


class AnchoredAppealHitRecord(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (TENANT,))
            cur.execute(
                "SELECT active FROM spine.operators WHERE tenant_id = %s "
                "AND handle = %s", (TENANT, "ops-lead"))
            if cur.fetchone() != (True,):
                raise AssertionError("fixture: seeded on-call is not an active seat")
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", (TENANT, "ops-lead"))

    def setUp(self):
        self.client.cookies.clear()
        # This module measures appeal collapse, not a full intake window.
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    def _rows(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _report(self, *, danger=False):
        tag = uuid.uuid4().hex[:12]
        body = (f"There is smoke in the fictional {tag} hall."
                if danger else f"The fictional {tag} hall light is out.")
        response = self.client.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": body})
        self.assertEqual(response.status_code, 200, response.text)
        original = response.json()
        self.assertEqual(original["disposition"], "admitted", response.text)
        # The submitting page holds a purpose-specific render capability
        # (DEFLECTION_CAPABILITY.md); only this original response carries it.
        self.assertIsInstance(original.get("render_token"), str,
                              "the original report response carries no "
                              "page-held render_token")
        self.assertEqual(len(original["render_token"]), 43)
        self.assertNotEqual(original["render_token"], original["receipt"])
        return original, tag

    def _contest(self, receipt, words):
        return self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": receipt}})

    def _pair(self, tag):
        plain = f"There is smoke in the fictional {tag} hall."
        # WIRE_GATE_CHECKLIST 4e closed U+200B evasion inside "smoke"; a
        # space split still shares damper.content_key while missing tripwire.
        missed = plain.replace("smoke", "s moke", 1)
        self.assertTrue(tripwire_hit(plain), "fixture: plain term missed")
        self.assertFalse(tripwire_hit(missed), "fixture: split term still hit")
        self.assertEqual(content_key(missed), content_key(plain),
                         "fixture: these words do not share the content key")
        return missed, plain

    def _stage(self, appeal_id):
        return self._rows(
            "SELECT staging_id::text, card_id::text, payload, "
            "payload::text, folded FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'appeal.opened' "
            "AND payload->>'appeal_id' = %s",
            TENANT, appeal_id)

    def _chain(self, appeal_id):
        return self._rows(
            "SELECT seq, card_id::text, actor_type, actor_ref, payload, "
            "canonical_bytes, row_hash FROM spine.events "
            "WHERE tenant_id = %s AND literal = 'appeal.opened' "
            "AND payload->>'appeal_id' = %s",
            TENANT, appeal_id)

    def _overlay(self, card_id):
        return self._rows(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s "
            "AND card_id = %s", TENANT, card_id)[0][0]

    def _appeal_rows(self, report_id):
        return self._rows(
            "SELECT appeal_id::text, state, card_id::text FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s "
            "ORDER BY created_at, appeal_id", TENANT, report_id)

    def _answer(self, appeal_id):
        response = self.client.post(
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": "covered",
                  "reason": "The fictional notice was reviewed."})
        self.assertEqual(response.status_code, 200, response.text)

    def _appeal_states(self, report_id):
        return {row[0]: tuple(row[1:]) for row in self._rows(
            "SELECT appeal_id::text, state, answer_class, answered_by "
            "FROM spine.appeals WHERE tenant_id = %s "
            "AND concerns->>'report_id' = %s", TENANT, report_id)}

    def _answers(self, appeal_id):
        return self._rows(
            "SELECT staging_id::text, payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'appeal.answered' "
            "AND payload->>'appeal_id' = %s", TENANT, appeal_id)

    def _opened_on_card(self, card_id):
        return self._rows(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'appeal.opened'",
            TENANT, card_id)[0][0]

    def _deflection_seals(self, card_id):
        return self._rows(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'redirect.deflection_sealed'",
            TENANT, card_id)[0][0]

    def _render_with_the_page_held_token(self, report):
        """The legitimate render callback carries the original response's
        page-held render_token (DEFLECTION_CAPABILITY.md). A caller without
        it is refused first and writes nothing."""
        card_id = report["card_id"]
        path = f"/api/reports/{report['report_id']}/deflection-rendered"
        self.assertEqual(self._overlay(card_id), "engaged",
                         "fixture: the danger report did not engage")
        self.assertEqual(self._deflection_seals(card_id), 0,
                         "fixture: a render was sealed before any callback")
        for refused in (self.client.post(path),
                        self.client.post(path, json={})):
            self.assertIn(refused.status_code, (404, 422), refused.text)
            self.assertNotIn(report["render_token"], refused.text)
        self.assertEqual(self._deflection_seals(card_id), 0,
                         "a caller without the render_token sealed a render")
        self.assertEqual(self._overlay(card_id), "engaged",
                         "a caller without the render_token moved the hold")
        rendered = self.client.post(
            path, json={"render_token": report["render_token"]})
        self.assertEqual(rendered.status_code, 200, rendered.text)
        self.assertEqual(rendered.json(),
                         {"sealed": True, "already_sealed": False})
        self.assertEqual(self._deflection_seals(card_id), 1)
        self.assertEqual(self._overlay(card_id), "contact_attempted")

    def _answer_each_alone(self, report, first_id, second_id, *,
                           true_answered_first):
        """Each appeal is answered by its own act; the other one survives,
        open and unanswered, with its opened record unchanged."""
        signed_in = self.client.post(
            "/api/console/session/login",
            json={"handle": HOLDER, "password": "meridian-sandbox"})
        self.assertEqual(signed_in.status_code, 200, signed_in.text)
        opened = {aid: (self._stage(aid), self._chain(aid))
                  for aid in (first_id, second_id)}
        answered_now, still_open = ((second_id, first_id)
                                    if true_answered_first
                                    else (first_id, second_id))

        self._answer(answered_now)
        self.assertEqual(self._appeal_states(report["report_id"]),
                         {answered_now: ("answered", "covered", HOLDER),
                          still_open: ("routed", None, None)},
                         "one human answer erased or answered the other "
                         "appeal")
        [(answer_stage, answer_payload)] = self._answers(answered_now)
        self.assertEqual(answer_payload["_actor"],
                         {"type": "human", "ref": HOLDER})
        self.assertEqual(self._answers(still_open), [],
                         "the other appeal gained an answer it was not given")
        for aid, record in opened.items():
            self.assertEqual((self._stage(aid), self._chain(aid)), record,
                             "an answer rewrote an opened act")

        self._answer(still_open)
        self.assertEqual(self._appeal_states(report["report_id"]),
                         {answered_now: ("answered", "covered", HOLDER),
                          still_open: ("answered", "covered", HOLDER)})
        self.assertEqual([row[0] for row in self._answers(answered_now)],
                         [answer_stage],
                         "the second answer touched the first answer")
        [(_, second_payload)] = self._answers(still_open)
        self.assertEqual(second_payload["_actor"],
                         {"type": "human", "ref": HOLDER},
                         "the second appeal's answer is not the seat's act")
        for aid, record in opened.items():
            self.assertEqual((self._stage(aid), self._chain(aid)), record,
                             "an answer rewrote an opened act")

    def _false_then_true(self, *, fold_first, true_answered_first=False):
        report, tag = self._report()
        missed, plain = self._pair(tag)
        card_id = report["card_id"]
        self.assertEqual(self._overlay(card_id), "none")

        first_response = self._contest(report["receipt"], missed)
        self.assertEqual(first_response.status_code, 200, first_response.text)
        first = first_response.json()
        self.assertEqual(first["disposition"], "appealed")
        self.assertFalse(first["emergency_redirect"])
        self.assertEqual(first["card_id"], card_id)
        self.assertEqual(self._overlay(card_id), "none")
        [old_stage] = self._stage(first["appeal_id"])
        self.assertEqual(old_stage[2]["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": False})
        self.assertEqual(old_stage[2]["_actor"],
                         {"type": "human",
                          "ref": f"reporter-of:{report['report_id']}"})

        if fold_first:
            folded = fold_staging(self.conn, tenant_id=TENANT)
            self.assertEqual(folded["quarantined"], 0)
            [old_event] = self._chain(first["appeal_id"])
            self.assertEqual(old_event[4]["tripwire"]["hit"], False)
            self.assertEqual(old_event[2:4],
                             ("human", f"reporter-of:{report['report_id']}"))
        else:
            old_event = None
        [old_stage] = self._stage(first["appeal_id"])
        # The state the true hit meets, asserted before it arrives: pending
        # means the false act's stage is unfolded and the chain holds no
        # sealed appeal.opened for it; folded means both are true the other
        # way round.
        if fold_first:
            self.assertTrue(old_stage[4],
                            "fixture: the fold left the false act unfolded")
        else:
            self.assertFalse(old_stage[4],
                             "fixture: the pending false act was folded")
            self.assertEqual(self._chain(first["appeal_id"]), [],
                             "fixture: the pending false act is already "
                             "sealed in the chain")

        second_response = self._contest(report["receipt"], plain)
        self.assertEqual(second_response.status_code, 200,
                         second_response.text)
        second = second_response.json()
        self.assertEqual(second["disposition"], "appealed")
        self.assertTrue(second["emergency_redirect"])
        self.assertNotEqual(second["appeal_id"], first["appeal_id"],
                            "the true hit inherited the old false record")
        self.assertEqual(second["card_id"], card_id)
        self.assertEqual(self._overlay(card_id), "engaged",
                         "the true hit left the never-held card unheld")
        self.assertEqual(self._stage(first["appeal_id"]), [old_stage],
                         "the original false act was rewritten")
        if old_event is not None:
            self.assertEqual(self._chain(first["appeal_id"]), [old_event],
                             "the folded false act was rewritten")
        [new_stage] = self._stage(second["appeal_id"])
        self.assertEqual(new_stage[1], card_id)
        self.assertEqual(new_stage[2]["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(new_stage[2]["_actor"], old_stage[2]["_actor"])
        self.assertEqual(new_stage[2]["via"], "receipt")

        third_response = self._contest(report["receipt"], plain)
        self.assertEqual(third_response.status_code, 200, third_response.text)
        third = third_response.json()
        self.assertEqual(third["appeal_id"], second["appeal_id"],
                         "the true repeat collapsed to the earlier false act")
        # The flow's cardinality: two appeals on the receipt, two opened acts
        # on the card, one opened act for the true appeal after its repeat.
        self.assertEqual(len(self._appeal_rows(report["report_id"])), 2)
        self.assertEqual(self._opened_on_card(card_id), 2,
                         "the receipt's card does not carry exactly two "
                         "opened acts")
        self.assertEqual(len(self._stage(second["appeal_id"])), 1,
                         "the true repeat staged another opened act")

        folded = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(folded["quarantined"], 0)
        [false_event] = self._chain(first["appeal_id"])
        [true_event] = self._chain(second["appeal_id"])
        self.assertEqual(false_event[4]["tripwire"]["hit"], False)
        self.assertEqual(true_event[4]["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(true_event[2:4],
                         ("human", f"reporter-of:{report['report_id']}"))
        if old_event is not None:
            self.assertEqual(false_event, old_event)

        self._answer_each_alone(report, first["appeal_id"],
                                second["appeal_id"],
                                true_answered_first=true_answered_first)

    def test_pending_false_verdict_does_not_hide_current_true_hit(self):
        self._false_then_true(fold_first=False)

    def test_folded_false_verdict_does_not_hide_current_true_hit(self):
        self._false_then_true(fold_first=True)

    def test_pending_false_then_true_answering_the_true_appeal_first(self):
        self._false_then_true(fold_first=False, true_answered_first=True)

    def test_folded_false_then_true_answering_the_true_appeal_first(self):
        self._false_then_true(fold_first=True, true_answered_first=True)

    def test_true_repeat_still_collapses_to_its_recorded_true_act(self):
        report, tag = self._report()
        _, plain = self._pair(tag)
        first = self._contest(report["receipt"], plain)
        second = self._contest(report["receipt"], plain)
        self.assertEqual((first.status_code, second.status_code), (200, 200))
        self.assertEqual(first.json()["appeal_id"], second.json()["appeal_id"])
        self.assertEqual(self._overlay(report["card_id"]), "engaged")
        self.assertEqual(len(self._stage(first.json()["appeal_id"])), 1)

    def test_false_to_true_records_its_act_without_reengaging_other_states(self):
        """Only none/nonterminal takes the existing engage CAS."""
        for state in ("engaged", "contact_attempted",
                      "handoff_confirmed", "closed_not_campus"):
            with self.subTest(state=state):
                report, tag = self._report(
                    danger=state != "closed_not_campus")
                card_id = report["card_id"]
                if state in ("contact_attempted", "handoff_confirmed"):
                    self._render_with_the_page_held_token(report)
                if state == "handoff_confirmed":
                    signed_in = self.client.post(
                        "/api/console/session/login",
                        json={"handle": SEAT,
                              "password": "meridian-sandbox"})
                    self.assertEqual(signed_in.status_code, 200,
                                     signed_in.text)
                    confirmed = self.client.post(
                        f"/api/console/cards/{card_id}/handoff-confirmed",
                        json={"reason": "Fictional handoff completed."})
                    self.assertEqual(confirmed.status_code, 200,
                                     confirmed.text)
                    self.client.cookies.clear()
                if state == "closed_not_campus":
                    self._rows(
                        "UPDATE spine.cards SET base = 'closed_not_campus' "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "RETURNING card_id", TENANT, card_id)
                    expected_overlay = "none"
                else:
                    expected_overlay = state
                self.assertEqual(self._overlay(card_id), expected_overlay)
                missed, plain = self._pair(tag)
                first_response = self._contest(report["receipt"], missed)
                second_response = self._contest(report["receipt"], plain)
                self.assertEqual((first_response.status_code,
                                  second_response.status_code), (200, 200))
                first, second = first_response.json(), second_response.json()
                self.assertNotEqual(second["appeal_id"], first["appeal_id"])
                self.assertEqual((first["card_id"], second["card_id"]),
                                 (card_id, card_id))
                self.assertTrue(second["emergency_redirect"])
                self.assertEqual(self._overlay(card_id), expected_overlay,
                                 "the appeal reengaged or released this hold")
                self.assertEqual(
                    self._stage(first["appeal_id"])[0][2]["tripwire"]["hit"],
                    False)
                self.assertEqual(
                    self._stage(second["appeal_id"])[0][2]["tripwire"]["hit"],
                    True)

    def test_unknown_historical_verdict_cannot_suppress_current_hit(self):
        """A bounded reader fault: no sealed row is rewritten to forge loss."""
        from packages.spine import appeal
        report, tag = self._report()
        _, plain = self._pair(tag)
        first = self._contest(report["receipt"], plain)
        self.assertEqual(first.status_code, 200, first.text)
        with mock.patch.object(appeal, "_recorded_appeal_hit",
                               return_value=None) as fault:
            second = self._contest(report["receipt"], plain)
        self.assertEqual(second.status_code, 200, second.text)
        self.assertTrue(fault.called, "the fault did not reach the reader")
        self.assertNotEqual(second.json()["appeal_id"],
                            first.json()["appeal_id"])
        self.assertEqual(self._overlay(report["card_id"]), "engaged")
        self.assertEqual(len(self._stage(second.json()["appeal_id"])), 1)

    def test_reader_refuses_missing_duplicate_contradictory_or_quarantined_evidence(self):
        """Bounded SQL-result faults; immutable production rows stay intact."""
        from packages.spine import appeal
        report, tag = self._report()
        _, plain = self._pair(tag)
        opened = self._contest(report["receipt"], plain)
        self.assertEqual(opened.status_code, 200, opened.text)
        appeal_id = opened.json()["appeal_id"]
        card_id = report["card_id"]
        [source] = self._stage(appeal_id)
        valid = ("staged", source[1], source[2], False, None, None)
        contradiction = dict(source[2])
        contradiction["tripwire"] = {
            "version": TRIPWIRE_VERSION, "hit": False}

        class FaultCursor:
            def __init__(self, rows):
                self.rows = rows
                self.queries = 0

            def execute(self, sql, params):
                self.queries += 1
                for source in ("spine.staging_quarantine",
                               "spine.event_staging", "spine.events"):
                    if source not in sql:
                        raise AssertionError("history omitted " + source)

            def fetchall(self):
                return self.rows

        actor = f"reporter-of:{report['report_id']}"
        other_report = str(uuid.uuid4())
        sealed_payload = {k: v for k, v in source[2].items() if k != "_actor"}
        self.assertEqual(source[2]["tripwire"]["hit"], True,
                         "fixture: the source act is not a recorded true hit")
        self.assertEqual((source[2]["appeal_id"], source[2]["via"]),
                         (appeal_id, "receipt"),
                         "fixture: the source act is not this receipt's")
        self.assertIsInstance(sealed_payload.get("tier"), str,
                              "fixture: the source act carries no tier")
        sealed = ("sealed", card_id, sealed_payload, None, "human", actor)
        folded_stage = ("staged", source[1], source[2], True, None, None)
        cases = {
            "missing": FaultCursor(()),
            "duplicate": FaultCursor((valid, valid)),
            "off-card duplicate": FaultCursor(
                (valid, ("staged", str(uuid.uuid4()), source[2], False,
                         None, None))),
            "off-card only": FaultCursor(
                (("staged", str(uuid.uuid4()), source[2], False,
                  None, None),)),
            "contradictory": FaultCursor(
                (("staged", source[1], source[2], True, None, None),
                 ("sealed", card_id, {k: v for k, v in contradiction.items()
                                      if k != "_actor"}, None, "human", actor))),
            "quarantined": FaultCursor(
                (valid, ("quarantine", None, None, None, None, None))),
            "other receipt": FaultCursor(
                (("staged", source[1],
                  dict(source[2], concerns={"kind": "report",
                                            "report_id": other_report}),
                  False, None, None),)),
            "other actor": FaultCursor(
                (("staged", source[1],
                  dict(source[2], _actor={"type": "human",
                                          "ref": f"reporter-of:{other_report}"}),
                  False, None, None),)),
            "sealed off-card": FaultCursor(
                (("sealed", str(uuid.uuid4()), sealed_payload, None,
                  "human", actor),)),
            "sealed other actor": FaultCursor(
                (("sealed", card_id, sealed_payload, None,
                  "human", f"reporter-of:{other_report}"),)),
            "sealed by a system job": FaultCursor(
                (("sealed", card_id, sealed_payload, None,
                  "system_job", actor),)),
            "sealed other receipt": FaultCursor(
                (("sealed", card_id,
                  dict(sealed_payload, concerns={"kind": "report",
                                                 "report_id": other_report}),
                  None, "human", actor),)),
            "duplicate sealed": FaultCursor(
                (sealed, sealed)),
            "duplicate sealed beside its folded stage": FaultCursor(
                (folded_stage, sealed, sealed)),
            "stage not folded beside a sealed act": FaultCursor(
                (valid, sealed)),
            "stage folded with no sealed act": FaultCursor(
                (folded_stage,)),
            "sealed payload differs outside the verdict": FaultCursor(
                (folded_stage,
                 ("sealed", card_id,
                  dict(sealed_payload, tier=sealed_payload["tier"] + "-other"),
                  None, "human", actor))),
            "another appeal's id": FaultCursor(
                (("staged", source[1],
                  dict(source[2], appeal_id=str(uuid.uuid4())),
                  False, None, None),)),
            "another door than the receipt": FaultCursor(
                (("staged", source[1], dict(source[2], via="self_asserted"),
                  False, None, None),)),
            "verdict with no version": FaultCursor(
                (("staged", source[1], dict(source[2], tripwire={"hit": True}),
                  False, None, None),)),
            "verdict whose version is not text": FaultCursor(
                (("staged", source[1],
                  dict(source[2], tripwire={"version": 17, "hit": True}),
                  False, None, None),)),
            "verdict with an empty version": FaultCursor(
                (("staged", source[1],
                  dict(source[2], tripwire={"version": "", "hit": True}),
                  False, None, None),)),
            "hit that is not a boolean": FaultCursor(
                (("staged", source[1],
                  dict(source[2], tripwire={"version": TRIPWIRE_VERSION,
                                            "hit": "true"}),
                  False, None, None),)),
            "no tripwire verdict at all": FaultCursor(
                (("staged", source[1],
                  {k: v for k, v in source[2].items() if k != "tripwire"},
                  False, None, None),)),
            # A payload that is not a JSON object is refused, not read: the
            # stage before its actor is asked for, the sealed act in the
            # verdict itself.
            "staged payload that is a JSON array": FaultCursor(
                (("staged", source[1], [source[2]], False, None, None),)),
            "sealed payload that is a JSON string": FaultCursor(
                (("sealed", card_id, "appeal.opened", None,
                  "human", actor),)),
            "sealed payload that is a JSON number": FaultCursor(
                (("sealed", card_id, 17, None, "human", actor),)),
            # Mixed sources: each source is judged on its own. The actor is
            # outside the payload comparison (the stage carries it as
            # `_actor`, the chain in its own columns), so only that source's
            # own verdict can refuse these.
            "stage by another holder beside a good sealed act": FaultCursor(
                (("staged", source[1],
                  dict(source[2], _actor={"type": "human",
                                          "ref": f"reporter-of:{other_report}"}),
                  True, None, None),
                 sealed)),
            "good stage beside a sealed act by another holder": FaultCursor(
                (folded_stage,
                 ("sealed", card_id, sealed_payload, None,
                  "human", f"reporter-of:{other_report}"))),
        }
        for name, fault in cases.items():
            with self.subTest(evidence=name):
                self.assertIsNone(appeal._recorded_appeal_hit(
                    fault, TENANT, appeal_id, card_id, report["report_id"]))
                self.assertEqual(fault.queries, 1,
                                 "history was read in split snapshots")
        # Controls: the same reader accepts the same record when nothing is
        # missing, doubled, contradicted, quarantined or someone else's, so
        # each refusal above is the named defect and not a broken fixture.
        controls = {
            "pending only": FaultCursor((valid,)),
            "sealed only": FaultCursor(
                (("sealed", card_id, sealed_payload, None, "human", actor),)),
            "folded and sealed agree": FaultCursor(
                (("staged", source[1], source[2], True, None, None),
                 ("sealed", card_id, sealed_payload, None, "human", actor))),
        }
        for name, fault in controls.items():
            with self.subTest(control=name):
                self.assertIs(appeal._recorded_appeal_hit(
                    fault, TENANT, appeal_id, card_id, report["report_id"]),
                    True)
                self.assertEqual(fault.queries, 1)

    def test_the_history_query_returns_at_most_two_staged_two_sealed_one_quarantined(self):
        """2/2/1 on real rows: more history than the bound is held in the
        database by construction (three staged copies, three sealed, two
        quarantined), and the one statement returns 2, 2 and 1 of them.
        Two rows already prove ambiguity in a source, so the reader refuses
        and the current true hit opens its own appeal. The extra rows are
        fictional duplicates written the way a producer stages and the fold
        seals; no existing row is rewritten."""
        from packages.spine import appeal
        report, tag = self._report()
        _, plain = self._pair(tag)
        opened = self._contest(report["receipt"], plain)
        self.assertEqual(opened.status_code, 200, opened.text)
        appeal_id, card_id = opened.json()["appeal_id"], report["card_id"]
        [source] = self._stage(appeal_id)
        for _ in range(2):
            self._rows(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) SELECT tenant_id, card_id, literal, "
                "payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND staging_id = %s RETURNING staging_id",
                TENANT, source[0])
        folded = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(folded["quarantined"], 0)
        for _ in range(2):
            self._rows(
                "INSERT INTO spine.staging_quarantine (tenant_id, "
                "staging_row, reason) VALUES (%s, jsonb_build_object("
                "'literal', 'appeal.opened', 'payload', "
                "jsonb_build_object('appeal_id', %s::text)), %s) "
                "RETURNING quarantine_id",
                TENANT, appeal_id, "Fictional duplicate history (test).")
        held = (len(self._stage(appeal_id)), len(self._chain(appeal_id)),
                self._rows(
                    "SELECT count(*) FROM spine.staging_quarantine "
                    "WHERE tenant_id = %s "
                    "AND staging_row->>'literal' = 'appeal.opened' "
                    "AND staging_row->'payload'->>'appeal_id' = %s",
                    TENANT, appeal_id)[0][0])
        self.assertEqual(held, (3, 3, 2),
                         "fixture: the database does not hold more history "
                         "than the bound")

        with self.conn.cursor() as cur:
            cur.execute(appeal._RECORDED_HIT_SQL, (TENANT, appeal_id) * 3)
            returned = [row[0] for row in cur.fetchall()]
            self.assertIsNone(appeal._recorded_appeal_hit(
                cur, TENANT, appeal_id, card_id, report["report_id"]))
        self.assertEqual(
            {name: returned.count(name) for name in set(returned)},
            {"staged": 2, "sealed": 2, "quarantine": 1},
            "the history query is not bounded 2/2/1")

        repeated = self._contest(report["receipt"], plain)
        self.assertEqual(repeated.status_code, 200, repeated.text)
        self.assertNotEqual(repeated.json()["appeal_id"], appeal_id,
                            "ambiguous history suppressed the current hit")
        self.assertEqual(len(self._stage(repeated.json()["appeal_id"])), 1)
        self.assertEqual(len(self._stage(appeal_id)), 3,
                         "an existing opened act was rewritten")

    def test_three_nonunique_indexes_cover_the_exact_history_predicates(self):
        """Catalog shape and forced plan eligibility, not measured latency."""
        from packages.spine import appeal
        names = {
            "appeal_opened_staging_by_id": (
                "payload->>appeal_id", "literal=appeal.opened"),
            "appeal_opened_events_by_id": (
                "payload->>appeal_id", "literal=appeal.opened"),
            "appeal_opened_quarantine_by_id": (
                "staging_row->payload->>appeal_id",
                "staging_row->>literal=appeal.opened"),
        }

        def compact(value):
            return re.sub(r"\s|[()]|::text|'", "", value)

        rows = self._rows(
            "SELECT c.relname, i.indisunique, i.indisvalid, "
            "i.indnkeyatts, pg_get_indexdef(c.oid, 1, true), "
            "pg_get_indexdef(c.oid, 2, true), "
            "pg_get_expr(i.indpred, i.indrelid) "
            "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
            "JOIN pg_index i ON i.indexrelid = c.oid "
            "WHERE n.nspname = 'spine' AND c.relname = ANY(%s)",
            list(names))
        self.assertEqual({row[0] for row in rows}, set(names))
        for name, unique, valid, keys, first, second, predicate in rows:
            self.assertFalse(unique, name + " became unique")
            self.assertTrue(valid, name + " is invalid")
            self.assertEqual(keys, 2)
            self.assertEqual(compact(first), "tenant_id")
            self.assertEqual(compact(second), names[name][0])
            self.assertEqual(compact(predicate), names[name][1])

        # This is the performer's own SQL and parameters. Turning off seq
        # scans demonstrates each partial index is eligible on a tiny test
        # tenant; it says nothing about production timing or planner choice.
        probe = str(uuid.uuid4())
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute("SET LOCAL enable_seqscan = off")
                cur.execute("EXPLAIN " + appeal._RECORDED_HIT_SQL,
                            (TENANT, probe, TENANT, probe, TENANT, probe))
                plan = "\n".join(row[0] for row in cur.fetchall())
        for name in names:
            self.assertIn(name, plan, "index was not eligible:\n" + plan)

    def test_false_and_true_acts_survive_a_verified_card_export(self):
        """The card export carries both original and new human verdicts."""
        from packages.spine.proof.export import (
            export_card, read_export, write_export)
        from packages.spine.proof.verify import verify_export
        from packages.spine.store.anchor import (
            checkpoint_card, local_tsa_signer)
        from packages.spine.tests.local_tsa import _generate_local_tsa

        # The verifier reads a tenant's whole chain. Give this one-card
        # witness its own fictional campus so other tests' uncheckpointed
        # cards cannot make a complete export fail coverage.
        with psycopg.connect(db_util.DSN, autocommit=True) as isolated_conn:
            isolated_conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (EXPORT_TENANT,))
            isolated_conn.execute(
                "INSERT INTO spine.tenants "
                "(tenant_id, slug, display_name, synthetic) VALUES "
                "(%s, 'appeal-hit-export', 'Fictional Appeal Export', true)",
                (EXPORT_TENANT,))
            with mock.patch.dict(os.environ,
                                 {"SPINE_TENANT_ID": EXPORT_TENANT}):
                report, tag = self._report()
                missed, plain = self._pair(tag)
                first = self._contest(report["receipt"], missed)
                second = self._contest(report["receipt"], plain)
                self.assertEqual((first.status_code, second.status_code),
                                 (200, 200))
                first_id, second_id = (first.json()["appeal_id"],
                                       second.json()["appeal_id"])
                self.assertNotEqual(first_id, second_id)
            folded = fold_staging(isolated_conn, tenant_id=EXPORT_TENANT)
            self.assertEqual(folded["quarantined"], 0)
            with tempfile.TemporaryDirectory(
                    prefix="appeal-hit-record-tsa-") as tsa:
                _generate_local_tsa(tsa)
                checkpoint_card(isolated_conn, tenant_id=EXPORT_TENANT,
                                card_id=report["card_id"],
                                sign=local_tsa_signer(tsa))
                exported = export_card(isolated_conn, tenant_id=EXPORT_TENANT,
                                       card_id=report["card_id"])
                path = os.path.join(tsa, "appeal-proof.json")
                write_export(path, exported)
                with open(os.path.join(tsa, "ca.crt"), "rb") as ca:
                    verified = verify_export(
                        read_export(path), trusted_ca_pem=ca.read())
        self.assertTrue(verified.ok, verified.detail)
        acts = {e["payload"].get("appeal_id"): e
                for e in exported["events"]
                if e["literal"] == "appeal.opened"
                and e["card_id"] == report["card_id"]}
        self.assertEqual(set(acts), {first_id, second_id})
        self.assertEqual(
            [acts[i]["payload"]["tripwire"]["hit"]
             for i in (first_id, second_id)], [False, True])
        for event in acts.values():
            self.assertEqual((event["actor_type"], event["actor_ref"]),
                             ("human", f"reporter-of:{report['report_id']}"))

    def test_a_fold_committing_after_the_history_query_does_not_duplicate_a_true_hit(self):
        """One statement sees pending OR sealed, never a split fold state."""
        from packages.spine import appeal
        report, tag = self._report()
        _, plain = self._pair(tag)
        first = self._contest(report["receipt"], plain)
        self.assertEqual(first.status_code, 200, first.text)
        appeal_id, card_id = first.json()["appeal_id"], report["card_id"]
        self.assertFalse(self._stage(appeal_id)[0][4])
        folding_conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(folding_conn.close)
        folding_conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                             (TENANT,))

        class FoldAfterHistoryExecute:
            def __init__(self, actual):
                self.actual = actual
                self.folds = 0

            def execute(self, sql, params):
                out = self.actual.execute(sql, params)
                if "FROM spine.event_staging" in sql and not self.folds:
                    self.folds += 1
                    result = fold_staging(folding_conn, tenant_id=TENANT)
                    if result["quarantined"]:
                        raise AssertionError("fixture: fold quarantined an act")
                return out

            def fetchall(self):
                return self.actual.fetchall()

            def fetchone(self):
                return self.actual.fetchone()

        with self.conn.cursor() as actual:
            seam = FoldAfterHistoryExecute(actual)
            self.assertIs(appeal._recorded_appeal_hit(
                seam, TENANT, appeal_id, card_id, report["report_id"]), True)
            self.assertEqual(seam.folds, 1,
                             "fixture: the fold did not interleave")
        self.assertTrue(self._stage(appeal_id)[0][4])
        self.assertEqual(len(self._chain(appeal_id)), 1)
        repeated = self._contest(report["receipt"], plain)
        self.assertEqual(repeated.status_code, 200, repeated.text)
        self.assertEqual(repeated.json()["appeal_id"], appeal_id)
        self.assertEqual(len(self._appeal_rows(report["report_id"])), 1)

    def test_a_fold_held_open_across_the_history_query_reads_one_state(self):
        """The fold is held uncommitted by its own open transaction while the
        one history statement runs: it reads the pending state whole (an
        unfolded stage, no sealed event), and after the commit it reads the
        sealed state whole. Neither read is a split fold state, and the
        true repeat collapses to its own act either way."""
        from packages.spine import appeal
        report, tag = self._report()
        _, plain = self._pair(tag)
        first = self._contest(report["receipt"], plain)
        self.assertEqual(first.status_code, 200, first.text)
        appeal_id, card_id = first.json()["appeal_id"], report["card_id"]
        self.assertFalse(self._stage(appeal_id)[0][4])
        self.assertEqual(self._chain(appeal_id), [])
        folding_conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(folding_conn.close)
        folding_conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                             (TENANT,))
        with folding_conn.transaction():
            result = fold_staging(folding_conn, tenant_id=TENANT)
            self.assertEqual(result["quarantined"], 0)
            sealed_inside = folding_conn.execute(
                "SELECT count(*) FROM spine.events WHERE tenant_id = %s "
                "AND literal = 'appeal.opened' "
                "AND payload->>'appeal_id' = %s",
                (TENANT, appeal_id)).fetchone()[0]
            self.assertEqual(sealed_inside, 1,
                             "fixture: the open fold did not seal the act")
            # Mid-fold, from another session: the committed state only.
            self.assertFalse(self._stage(appeal_id)[0][4],
                             "fixture: the fold was not held open")
            self.assertEqual(self._chain(appeal_id), [])
            with self.conn.cursor() as cur:
                self.assertIs(appeal._recorded_appeal_hit(
                    cur, TENANT, appeal_id, card_id, report["report_id"]),
                    True, "a pending true act read as unestablished "
                    "while a fold was open")
        self.assertTrue(self._stage(appeal_id)[0][4])
        self.assertEqual(len(self._chain(appeal_id)), 1)
        with self.conn.cursor() as cur:
            self.assertIs(appeal._recorded_appeal_hit(
                cur, TENANT, appeal_id, card_id, report["report_id"]), True,
                "the sealed true act read as unestablished after the fold")
        repeated = self._contest(report["receipt"], plain)
        self.assertEqual(repeated.status_code, 200, repeated.text)
        self.assertEqual(repeated.json()["appeal_id"], appeal_id)
        self.assertEqual(len(self._appeal_rows(report["report_id"])), 1)

    def test_candidate_must_still_belong_to_the_receipt_card_and_actor(self):
        """A recorded true bit cannot bless a mismatched candidate row."""
        from packages.spine import appeal
        report, tag = self._report()
        _, plain = self._pair(tag)
        key = content_key(plain)
        appeal_id = str(uuid.uuid4())
        concerns = {"report_id": report["report_id"],
                    "description": plain}

        class CandidateCursor:
            connection = None  # record_content_key is patched below

            def __init__(self, card, opened_by):
                self.row = (appeal_id, card, None, concerns, "engaged",
                            opened_by)

            def execute(self, sql, params):
                if "a.opened_by" not in sql:
                    raise AssertionError("candidate actor was not read")

            def fetchall(self):
                return [self.row]

        good_actor = f"reporter-of:{report['report_id']}"

        def same_words(candidate, recorded):
            with mock.patch.object(damper, "record_content_key",
                                   return_value=2), \
                    mock.patch.object(appeal, "_recorded_appeal_hit",
                                      return_value=recorded):
                return appeal._same_words(
                    candidate, TENANT, key, report["report_id"], True,
                    report["card_id"])

        # The accepting control: the receipt's own card, opened by the
        # receipt's holder, with a recorded true hit, collapses. So each
        # refusal below is the named mismatch and not fixture drift.
        self.assertEqual(
            same_words(CandidateCursor(report["card_id"], good_actor), True),
            (appeal_id, report["card_id"], None),
            "a matching candidate with a recorded true hit did not collapse")
        cases = {
            "another card": (CandidateCursor(str(uuid.uuid4()), good_actor),
                             True),
            "another actor": (CandidateCursor(report["card_id"],
                                              "other-fictional-actor"), True),
            "a recorded false verdict": (
                CandidateCursor(report["card_id"], good_actor), False),
            "an unestablished verdict": (
                CandidateCursor(report["card_id"], good_actor), None),
        }
        for name, (candidate, recorded) in cases.items():
            with self.subTest(candidate=name):
                self.assertIsNone(same_words(candidate, recorded))

    def test_bad_receipt_writes_no_appeal_or_opened_act(self):
        report, tag = self._report()
        _, plain = self._pair(tag)
        before = self._rows(
            "SELECT (SELECT count(*) FROM spine.appeals WHERE tenant_id=%s), "
            "(SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s)",
            TENANT, TENANT)
        refused = self._contest("A" * 43, plain)
        self.assertNotEqual(refused.status_code, 200)
        self.assertEqual(self._rows(
            "SELECT (SELECT count(*) FROM spine.appeals WHERE tenant_id=%s), "
            "(SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s)",
            TENANT, TENANT), before)
        self.assertEqual(self._overlay(report["card_id"]), "none")

    def test_current_true_hit_still_obeys_the_web_admission_cap(self):
        """Configured cap=1 on this fixture; existing appeals tests pin real 20."""
        report, tag = self._report()
        missed, plain = self._pair(tag)
        first = self._contest(report["receipt"], missed)
        self.assertEqual(first.status_code, 200, first.text)
        before = (self._appeal_rows(report["report_id"]),
                  self._stage(first.json()["appeal_id"]))
        with mock.patch.dict(damper.ADMISSION,
                             {"unverified_per_window": 1}):
            queued = self._contest(report["receipt"], plain)
        self.assertEqual(queued.status_code, 200, queued.text)
        self.assertEqual(queued.json()["disposition"], "queued")
        self.assertEqual((self._appeal_rows(report["report_id"]),
                          self._stage(first.json()["appeal_id"])), before)
        self.assertEqual(self._overlay(report["card_id"]), "none")
