"""Live-database regression witnesses for issue #696: an appeal is answered
only together with its sealed `appeal.answered` act by a named human seat.

Drives every bypass vector as `spine_app` (the application's own non-superuser
role) through the public entries (`POST /api/reports`, `worker.beat`,
`GET /api/console/stale`, `GET /r/{receipt}`, `POST /api/console/appeals/{id}/
answer`):
  - bare row write (`UPDATE spine.appeals SET state = 'answered', ...`)
    BEFORE her clock runs out still escalates, lists, pages, and keeps her
    receipt page 200 without claiming she was answered;
  - bare row write AFTER daylight escalation still pages her at night;
  - forged or mismatched `event_staging` rows (wrong literal, wrong card,
    wrong appeal_id, mismatched outcome, system_job actor, mismatched actor
    ref, non-operator handle, invisible or non-string reason, record_expired
    omitting policy, quarantined staging row) never close her escalation and
    never show a forged answer on her receipt page;
  - a legitimate seat answer through `/api/console/appeals/{id}/answer`
    stages `appeal.answered` together with the row update, closes her
    escalation cleanly (including after `fold_staging`), and renders her
    answer on her receipt page.

Every identity, campus, seat and endpoint here is fictional.
"""
from __future__ import annotations

import json
import unittest
import uuid

from packages.spine import appeal
from packages.spine.tests import db_util
from packages.spine.tests import test_appeal_clock as clock

T1 = clock.T1


class AppealSealedAnswerLive(clock._Walks):
    """Live PG18 regression witnesses for #696."""

    _app_login = clock.AppealClock._app_login

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        clock._open_campus(cls)

    def test_forged_row_write_before_clock_expiry_still_escalates_lists_pages_and_keeps_her_page_honest(self):  # noqa: E501
        """A bare row write by `spine_app` BEFORE the appeal's clock expires
        cannot prevent escalation, listing, or after-hours paging, and never
        crashes or forges her receipt page."""
        app = self._app_login()
        mine = self._report("forged-pre-clock")
        contest = self._contest(
            mine, "Fictionally, nobody answered my pre-clock contest.")
        appeal_id = contest["appeal_id"]
        app.execute(
            "UPDATE spine.appeals SET state = 'answered', "
            "answer_class = 'covered', answered_by = %s "
            "WHERE tenant_id = %s AND appeal_id = %s",
            (clock.ONCALL, T1, appeal_id))
        self._age(appeal_id)
        wire = clock.FakeWire()
        out = self._beat(wire)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(
            len(self._mine(appeal_id)), 1,
            "a bare row write before clock expiry prevented escalation or "
            "hid her from GET /api/console/stale")
        self.assertEqual(len(self._seals(appeal_id)), 1)
        self.assertEqual(
            len(self._pages(appeal_id)), 1,
            "a bare row write before clock expiry silenced the page lane")
        page = self._her_page(mine["receipt"])
        self.assertIn(appeal.HELD, page)
        self.assertNotIn("Answered:", page)

    def test_forged_row_write_in_daylight_still_pages_at_night(self):
        """An appeal escalated during business hours and then hit with a bare
        row write by `spine_app` before nightfall still stays listed AND gets
        paged after hours."""
        app = self._app_login()
        daylight = lambda _now: "business_hours"  # noqa: E731
        mine = self._report("forged-daylight")
        contest = self._contest(
            mine, "Fictionally, escalated in daylight and forged before night.")
        appeal_id = contest["appeal_id"]
        self._age(appeal_id)
        self.assertEqual(self._beat(window=daylight)["errors"], {})
        self.assertEqual(len(self._mine(appeal_id)), 1)
        self.assertEqual(self._pages(appeal_id), [])

        app.execute(
            "UPDATE spine.appeals SET state = 'answered', "
            "answer_class = 'covered', answered_by = %s "
            "WHERE tenant_id = %s AND appeal_id = %s",
            (clock.ONCALL, T1, appeal_id))
        wire = clock.FakeWire()
        out = self._beat(wire)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(len(self._mine(appeal_id)), 1)
        self.assertEqual(
            len(self._pages(appeal_id)), 1,
            "a bare row write after daylight escalation silenced night paging")

    def test_bogus_or_mismatched_staged_events_never_close_her_escalation(self):  # noqa: E501
        """Forged `spine.event_staging` rows that break any binding (literal,
        card, appeal_id, outcome, actor type/ref, campus operator membership,
        visible reason, record_expired policy, or quarantine) never close her
        escalation and never forge an answer on her receipt page."""
        app = self._app_login()
        other_card = self._report("forged-other-card")["card_id"]

        cases = (
            ("wrong_literal", "covered", clock.ONCALL, "appeal.routed",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: wrong literal.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, False),
            ("wrong_card", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: wrong card.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, other_card, False),
            ("wrong_appeal_id", "covered", clock.ONCALL, "appeal.answered",
             lambda _aid, _cid: {
                 "appeal_id": str(uuid.uuid4()), "outcome": "covered",
                 "reason": "Fictional: wrong appeal id.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, False),
            ("mismatched_outcome", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "should_have_been",
                 "reason": "Fictional: outcome disagrees with row.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, False),
            ("system_job_actor", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: machine actor.",
                 "_actor": {"type": "system_job", "ref": clock.ONCALL},
             }, None, False),
            ("mismatched_actor_ref", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: different actor ref.",
                 "_actor": {"type": "human", "ref": clock.SEAT},
             }, None, False),
            ("unknown_operator", "covered", "ghost-seat", "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: not a seat in spine.operators.",
                 "_actor": {"type": "human", "ref": "ghost-seat"},
             }, None, False),
            ("invisible_reason", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "\u200b",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, False),
            ("non_string_reason", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": ["not-a-string"],
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, False),
            ("record_expired_without_policy", "record_expired", clock.ONCALL,
             "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "record_expired",
                 "reason": "Fictional: missing retention policy.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, False),
            ("quarantined_answer", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: quarantined by fold.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, True),
        )

        for (label, answer_class, answered_by, literal, make_payload,
             override_card, quarantine) in cases:
            with self.subTest(case=label):
                mine, contest, _ = self._escalated(f"forged-{label}")
                appeal_id = contest["appeal_id"]
                card_id = override_card or mine["card_id"]
                payload = make_payload(appeal_id, card_id)
                [(sid,)] = app.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, %s, %s::jsonb) "
                    "RETURNING staging_id::text",
                    (T1, card_id, literal, json.dumps(payload))).fetchall()
                if quarantine:
                    self._q(
                        "INSERT INTO spine.staging_quarantine "
                        "(tenant_id, staging_row, reason) "
                        "VALUES (%s, %s::jsonb, %s)",
                        T1, json.dumps({"staging_id": sid}),
                        "Fictional: quarantined answer witness.")
                app.execute(
                    "UPDATE spine.appeals SET state = 'answered', "
                    "answer_class = %s, answered_by = %s "
                    "WHERE tenant_id = %s AND appeal_id = %s",
                    (answer_class, answered_by, T1, appeal_id))
                self.assertEqual(
                    len(self._mine(appeal_id)), 1,
                    f"{label}: forged staging row closed her escalation")
                page = self._her_page(mine["receipt"])
                self.assertIn(appeal.HELD, page)
                self.assertNotIn(
                    "Answered:", page,
                    f"{label}: forged staging row appeared on her receipt")

    def test_legitimate_seat_answer_through_console_closes_escalation_and_updates_her_page(self):  # noqa: E501
        """Two-sided positive proof: a real seat answer through
        `POST /api/console/appeals/{id}/answer` closes her escalation,
        survives `fold_staging`, does not re-escalate on later beats, and
        renders her answer on her receipt page."""
        mine, contest, _ = self._escalated("legit-sealed-close")
        appeal_id = contest["appeal_id"]
        r = self._answer(appeal_id, outcome="covered")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            self._mine(appeal_id), [],
            "a legitimate sealed seat answer did not close her escalation")
        out = self._beat()
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(
            self._mine(appeal_id), [],
            "her escalation re-opened after fold_staging ran")
        page = self._her_page(mine["receipt"])
        self.assertIn("Answered: you were covered.", page)


if __name__ == "__main__":
    unittest.main()
