"""U2g — THE TEXT BOUNDARY, EVERYWHERE (door 4466 B1, B2, A1, A2).

U2f put one validation handler at the app's root and one text rule on the
report, SMS and email models. Door 4466 drove the rest of the app. Driven on
U2f's tip (62644f37), each through its route on a card standing where the act
succeeds (the lawful body answered 200 on every one):

    field                                NUL                  lone surrogate
    LoginIn.handle, .password            500 psycopg          422 bound
    HandoffIn.reason                     500 jsonb fragment   422 bound
    RatifyIn.issue_class/entity_ref/reason  500 jsonb fragment   422 bound
    ManualRouteIn.owner_ref, .reason     500 jsonb fragment   422 bound
    DispositionIn.reason                 500 jsonb fragment   422 bound
    StaleResolveIn.reason                500 psycopg          422 bound
    AttestIn.reason_code                 409 quoting it       422 bound
    FreezeIn.reason                      422 in-handler twin  422 bound
    CorrectionIn.harmed_recipients[i]    500 jsonb fragment   500 jsonb fragment

"psycopg": the driver refused the NUL client-side (DataError). "jsonb
fragment": PostgreSQL refused the staged payload and its error text quoted the
payload up to the fault. "bound": pydantic-core refuses a lone surrogate on a
length-bounded str, never on a bare one — the list's elements were bare.

Each field now carries `session.storable_text`, the one rule, and every probe
below gets the handler's value-free 422 before the route's connection opens.
(2026-09-24, U2i: since U2h, harmed_recipients meets 0050's regex instead.)
"""
import json
import logging
import os
import pathlib
import secrets
import string
import sys
import typing
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from packages.spine.api import app as app_module  # noqa: E402
from packages.spine.api import console_api, session  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.correction import issue_correction  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approved_notice_seed import (  # noqa: E402
    seed_approved_notice_cur,
)
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

T = db_util.TENANT
LOGIN = "/api/console/session/login"
#: This file's own seat, seated below with 0092's crypt(). Its password is a
#: door-made ASCII marker, fictional, and every 6-character piece of it is
#: searched for in each refusal; WRONG is a second marker, never seated.
SEAT = "u2g-door-seat"
PW = "Kq7Zx4469WvTp"
WRONG = "Tp9Wv4469XzQk"
#: The marker every other probe carries, on both sides of its poison.
MARK = "u2gQz7Wx4469Kp"
POISONS = {"NUL": "\x00", "surrogate": "\ud800"}


def _pieces(mark: str) -> set[str]:
    return {mark[i:i + 6] for i in range(len(mark) - 5)}


def _mark() -> str:
    """A fresh random marker for a fictional member ref — letters only, so
    no piece of it is a hex run a UUID in a log line could match."""
    return "".join(secrets.choice(string.ascii_letters) for _ in range(14))


class TextBoundaryRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        cls.client = TestClient(app_module.app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name,"
                " password_hash) VALUES (%s, %s, 'U2g Door Seat', "
                "crypt(%s, gen_salt('bf')))", (T, SEAT, PW))
            seed_approver_cur(cur, T, SEAT)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── fixtures: each stands where its act succeeds ───────────────────────
    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else None

    def _card(self, base="triage_review", overlay="none", resolve="none"):
        return str(self._q(
            "INSERT INTO spine.cards (tenant_id, base, overlay, resolve) "
            "VALUES (%s, %s, %s, %s) RETURNING card_id",
            T, base, overlay, resolve)[0][0])

    def _stage_ratified(self, card):
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'claim.ratified', %s)",
                T, card, json.dumps({
                    "issue_class": "condition.security_hardware",
                    "entities": ["asset-x"], "urgency": "routine",
                    "safety_adjacent": False,
                    "ratification_reason": "the fixture's own",
                    "_actor": {"type": "human", "ref": SEAT}}))

    def _handoff(self):
        card = self._card(overlay="contact_attempted")
        return (f"/api/console/cards/{card}/handoff-confirmed",
                {"reason": "she reached 911 on the line"})

    def _ratify(self):
        return (f"/api/console/cards/{self._card()}/ratify",
                {"issue_class": "access.egress_blocked",
                 "entity_ref": "space-halvorsen-1", "urgency": "urgent",
                 "safety_adjacent": True,
                 "reason": "the stairwell is the only step-free route"})

    def _route(self):
        card = self._card(base="routing_exception")
        return (f"/api/console/cards/{card}/route",
                {"owner_ref": "seat-facilities-oncall",
                 "reason": "the night desk takes this until the rota is "
                           "fixed"})

    def _not_campus(self):
        return (f"/api/console/cards/{self._card()}/not-campus",
                {"reason": "the address is the city's, not the campus's"})

    def _stale(self):
        card = self._card(base="triaged")
        task = self._q("INSERT INTO spine.escalation_tasks (tenant_id, "
                       "card_id, kind) VALUES (%s, %s, 'waiting_card') "
                       "RETURNING task_id", T, card)[0][0]
        self._q("UPDATE spine.cards SET stale_pending = true WHERE "
                "tenant_id = %s AND card_id = %s", T, card)
        return (f"/api/console/stale/{task}/resolve",
                {"reason": "the desk picked it up at 07:00"})

    def _attest(self):
        card = self._card(base="active", resolve="work_done")
        self._stage_ratified(card)
        return (f"/api/console/cards/{card}/attest-verification",
                {"reason_code": "effect_requires_instrumented_or_regulated_"
                                "test",
                 "evidence": "functional test by the maintainer, record "
                             "FS-0001"})

    def _ensure_open_freeze(self):
        posture = self.client.get("/api/console/send-posture")
        if posture.status_code == 200 and posture.json().get("frozen_for_campus"):
            self.client.post(
                "/api/console/send-posture/freeze/lift",
                json={"reason": "reopening for the witness",
                      "freeze_episode": posture.json()["campus_episode"]})

    def _freeze(self):
        # Open the switch first; a 409 here only means it already was.
        self._ensure_open_freeze()
        return ("/api/console/send-posture/freeze",
                {"reason": "a drill: sends stop while the witness runs"})

    def _correction(self):
        card = self._card(base="triaged")
        self._stage_ratified(card)
        fold_staging(self.conn, tenant_id=T)
        event = self._q("SELECT event_id FROM spine.events WHERE tenant_id = "
                        "%s AND card_id = %s ORDER BY seq DESC LIMIT 1",
                        T, card)[0][0]
        with self.conn.cursor() as cur:
            notice = seed_approved_notice_cur(cur, T, card)
        return (f"/api/console/cards/{card}/corrections",
                {"reason": "the room range was wrong",
                 "corrects_event_id": str(event),
                 "corrects_notice_id": notice,
                 "harmed_recipients": ["member-zoe@example.edu"]})

    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post(LOGIN, json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, "the door seat did not sign in")

    def _confess(self, real, harmed):
        """Both confession routes, in order: an APPROVED notice that reached
        every `real` member (test_confession's `_a_signed_notice`, cut down),
        a correction naming `harmed` against it, folded, then the confession.
        Returns the confession's answer and every log line it wrote."""
        # In the past: 0051's belief trigger refuses a future `as_of`.
        past = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
        onto = self._q("SELECT release_id FROM spine.ontology_types WHERE "
                       "kind = 'edge' LIMIT 1")[0][0]
        self._q("INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES ('u2i-graph/v1', 'graph', "
                "'founder (U2i)', '2026-08-10', 'the door campus') "
                "ON CONFLICT DO NOTHING")
        self._q("INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, 'u2i-graph/v1', "
                "%s, '{\"source\": \"synthetic fixture\"}') "
                "ON CONFLICT DO NOTHING", T, onto)
        self._q("INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s, 'u2i-graph/v1', %s, "
                "'space-u2i-1', 'space', 'Door Hall', 'asserted_fact', "
                "'{\"source_document\": \"plan.pdf\"}') "
                "ON CONFLICT DO NOTHING", T, onto)
        card = self._card(base="triaged")
        for member in real:
            self._q("INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, 'space-u2i-1', 'residence', "
                    "%s, 'sis.housing', %s, %s)", T, member,
                    past - timedelta(days=30), past - timedelta(hours=1), past)
        notice = assess_and_draft(
            self.conn, tenant_id=T, card_id=card, entities=["space-u2i-1"],
            owner_ref="ops-lead", now=past)["notice_id"]
        record_approval(self.conn, tenant_id=T, notice_id=notice,
                        approver_ref="dean-rivera",
                        reason="the outage affects Door Hall")
        fold_staging(self.conn, tenant_id=T)
        approved = self._q("SELECT event_id FROM spine.events WHERE tenant_id "
                           "= %s AND card_id = %s AND literal = "
                           "'notice.approved'", T, card)[0][0]
        r = self.client.post(f"/api/console/cards/{card}/corrections",
                             json={"reason": "the notice named the wrong wing",
                                   "corrects_event_id": str(approved),
                                   "corrects_notice_id": str(notice),
                                   "harmed_recipients": harmed})
        self.assertEqual(r.status_code, 200, "the correction was refused")
        fold_staging(self.conn, tenant_id=T)
        correction = self._q("SELECT event_id FROM spine.events WHERE "
                             "tenant_id = %s AND card_id = %s AND literal = "
                             "'correction.issued'", T, card)[0][0]
        # The sweep below leaves the switch thrown; open it if frozen.
        self._ensure_open_freeze()
        with self.assertLogs(level="DEBUG") as logs:
            logging.getLogger(__name__).debug("probe")
            r = self.client.post(
                f"/api/console/cards/{card}/confessions",
                json={"correction_event_id": str(correction),
                      "expiry": (datetime.now(timezone.utc)
                                 + timedelta(days=2)).isoformat()})
        return r, logs.output

    # ── the two answers ────────────────────────────────────────────────────
    def _leaks(self, r, logs, *marks):
        seen = "\n".join([r.text, *(f"{k}: {v}" for k, v in
                                    r.headers.items()), *logs])
        return sorted(p for m in marks for p in _pieces(m) if p in seen)

    def _refused(self, path, body, *marks, opener=console_api):
        """A poisoned body gets the handler's 422: only the server's own
        type/loc/msg, no piece of any marker in the body, the headers or a
        log line, and the route's own connection never opened."""
        with mock.patch.object(opener, "_conn",
                               wraps=opener._conn) as opened, \
                self.assertLogs(level="DEBUG") as logs:
            logging.getLogger(__name__).debug("probe")
            r = self.client.post(path, content=json.dumps(body).encode(),
                                 headers={"content-type": "application/json"})
        self.assertEqual(r.status_code, 422, f"{path} answered "
                                             f"{r.status_code}")
        for err in r.json()["detail"]:
            self.assertEqual(set(err), {"type", "loc", "msg"})
        self.assertEqual(self._leaks(r, logs.output, *marks), [],
                         "a piece of the input came back")
        self.assertFalse(opened.called, "a refused body opened the route's "
                                        "connection")

    def _admitted(self, path, body, opener=console_api):
        """The lawful body still does what it did: 200, through the route's
        own connection (so the patch above can see one)."""
        with mock.patch.object(opener, "_conn",
                               wraps=opener._conn) as opened:
            r = self.client.post(path, json=body)
        self.assertEqual(r.status_code, 200, f"{path} answered "
                                             f"{r.status_code}")
        self.assertTrue(opened.called)
        return r

    # ── B1 ─────────────────────────────────────────────────────────────────
    def test_B1_the_SIGN_IN_route_refuses_a_NUL_or_a_surrogate_value_free(
            self):
        """Door 4466 B1: a NUL in the handle or the password reached
        `cur.execute` and psycopg refused it as a 500. The password is a
        marker; a wrong one is still the flat 401 and the right one still
        signs in, with the password in neither body nor headers."""
        self.client.cookies.clear()
        for field in ("handle", "password"):
            for name, poison in POISONS.items():
                with self.subTest(field=field, poison=name):
                    body = {"handle": SEAT, "password": PW}
                    body[field] = MARK + poison + MARK
                    if field == "password":
                        body[field] = PW + poison + PW
                    self._refused(LOGIN, body, PW, MARK, opener=session)
        with self.subTest(control="a wrong password"), \
                self.assertLogs(level="DEBUG") as logs:
            logging.getLogger(__name__).debug("probe")
            wrong = self.client.post(LOGIN, json={"handle": SEAT,
                                                  "password": WRONG})
            nobody = self.client.post(LOGIN, json={"handle": "u2g-no-seat",
                                                   "password": WRONG})
            self.assertEqual(wrong.status_code, 401)
            self.assertEqual(wrong.json(), nobody.json(),
                             "the refusal says which half was wrong")
            self.assertEqual(self._leaks(wrong, logs.output, WRONG), [])
        with self.subTest(control="the seat"), \
                self.assertLogs(level="DEBUG") as logs:
            logging.getLogger(__name__).debug("probe")
            r = self._admitted(LOGIN, {"handle": SEAT, "password": PW},
                               opener=session)
            self.assertIn(session.SESSION_COOKIE, r.cookies)
            self.assertEqual(self._leaks(r, logs.output, PW), [],
                             "the password came back in the answer")

    # ── B2 ─────────────────────────────────────────────────────────────────
    def test_B2_a_HARMED_REF_is_bounded_and_storable_or_refused_value_free(
            self):
        """Door 4466 B2: `harmed_recipients` was a bare `list[str]`, so a NUL
        or a lone surrogate element reached the staged payload as a 500, its
        text in PostgreSQL's error. Each element is now bounded like the
        file's other refs (200) and held to the text rule. A well-formed list,
        ~~the 200-character bound included~~ the column's 64-character bound
        included (U2h, door 4472 A4: 200 was the edge's bound, never the
        column's), is staged exactly as sent."""
        self._sign_in()
        probes = {"NUL": MARK + "\x00" + MARK,
                  "surrogate": MARK + "\ud800" + MARK,
                  "empty": "", "over-long": MARK + "x" * 200}
        for name, ref in probes.items():
            with self.subTest(element=name):
                path, body = self._correction()
                body["harmed_recipients"] = ["member-zoe@example.edu", ref]
                self._refused(path, body, MARK)
        with self.subTest(control="a well-formed list"):
            path, body = self._correction()
            body["harmed_recipients"] = refs = ["member-zoe@example.edu",
                                                "m" * 64]
            self._admitted(path, body)
            staged = self._q(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND literal = 'correction.issued' AND "
                "payload->>'corrects_event_id' = %s",
                T, body["corrects_event_id"])
            self.assertEqual([p["harmed_recipients"] for (p,) in staged],
                             [refs])

    # ── A4 (door 4472) ─────────────────────────────────────────────────────
    def test_A4_a_HARMED_REF_meets_the_MEMBER_REF_rule_at_the_edge(self):
        """Door 4472 A4: a harmed ref resolves only against
        `memberships.member_ref` (0050: `^[!-~]{1,64}$`), yet the edge took a
        65-character ref (refused later, loudly, at confession time) and
        filtered a whitespace-only ref among named ones away in silence. Each
        is now the model's value-free 422, before the connection opens; B2's
        control above stages a 64-character ref exactly as sent."""
        self._sign_in()
        probes = {"65 characters": MARK + "k" * (65 - len(MARK)),
                  "whitespace-only": "   ",
                  "a space inside": MARK + " " + MARK,
                  "not ASCII": MARK + "\u00e9" + MARK}
        for name, ref in probes.items():
            with self.subTest(element=name):
                path, body = self._correction()
                body["harmed_recipients"] = ["member-zoe@example.edu", ref]
                self._refused(path, body, MARK)

    # ── A1, A3 (door 4479) ─────────────────────────────────────────────────
    def test_A1_the_CONFESSION_refusal_counts_the_unresolvable_names_none(
            self):
        """Door 4479 A1: a harmed ref with no membership in this tenant came
        back in the confession route's 409 — the operator's own refs, which
        are person-data and often email-shaped. The refusal now says how
        many, and nothing else: no 6-character piece of any ref in the body,
        the headers or a log line. Every ref carries a fresh random marker;
        the control, where every named person resolves, still confesses."""
        self._sign_in()
        for ghosts in (1, 2):
            with self.subTest(ghosts=ghosts):
                marks = [_mark() for _ in range(ghosts + 1)]
                real, *ghost = [f"member-{m}@example.edu" for m in marks]
                r, logs = self._confess([real], [*ghost, real])
                self.assertEqual(r.status_code, 409)
                self.assertEqual(self._leaks(r, logs, *marks), [],
                                 "a piece of a harmed ref came back")
                self.assertTrue(r.json()["detail"].startswith(
                    f"{ghosts} of the named harmed members "),
                    "the refusal does not state the count")
        with self.subTest(control="every named person resolves"):
            real = [f"member-{_mark()}@example.edu" for _ in range(2)]
            r, _ = self._confess(real, real)
            self.assertEqual(r.status_code, 200, r.text)

    def test_A3_the_ACT_refuses_a_BLANK_ref_among_named_ones_value_free(
            self):
        """Door 4479 A3: the route refuses a blank ref among named ones at
        its model (U2h), but `issue_correction` itself filtered one away in
        silence for a direct caller. The act refuses it now, in a sentence
        that carries no value, and stages nothing; the same list without the
        blank still stages."""
        mark = _mark()
        real = f"member-{mark}@example.edu"
        path, body = self._correction()
        act = dict(tenant_id=T, card_id=path.split("/")[-2],
                   corrects_event_id=body["corrects_event_id"],
                   corrects_notice_id=body["corrects_notice_id"],
                   reason=body["reason"], actor_ref=SEAT)
        staged = ("SELECT count(*) FROM spine.event_staging WHERE tenant_id "
                  "= %s AND literal = 'correction.issued'")
        before = self._q(staged, T)[0][0]
        for blank in ("", "   ", "\u200b"):
            with self.subTest(blank=repr(blank)):
                with self.assertRaises(ValueError) as caught:
                    issue_correction(self.conn, **act,
                                     harmed_recipients=[real, blank])
                said = str(caught.exception)
                self.assertIn("a ref among them is empty", said)
                self.assertEqual([p for p in _pieces(mark) if p in said], [])
        self.assertEqual(self._q(staged, T)[0][0], before,
                         "a refused correction was staged")
        self.assertTrue(issue_correction(self.conn, harmed_recipients=[real],
                                         **act))

    # ── the sweep ──────────────────────────────────────────────────────────
    #: every field the door listed, the fixture for the route that reads it
    SWEEP = (
        ("HandoffIn.reason", "_handoff", "reason"),
        ("RatifyIn.issue_class", "_ratify", "issue_class"),
        ("RatifyIn.entity_ref", "_ratify", "entity_ref"),
        ("RatifyIn.reason", "_ratify", "reason"),
        ("ManualRouteIn.owner_ref", "_route", "owner_ref"),
        ("ManualRouteIn.reason", "_route", "reason"),
        ("DispositionIn.reason", "_not_campus", "reason"),
        ("StaleResolveIn.reason", "_stale", "reason"),
        ("AttestIn.reason_code", "_attest", "reason_code"),
        ("FreezeIn.reason", "_freeze", "reason"),
    )

    def test_every_console_TEXT_FIELD_refuses_a_NUL_or_a_surrogate_value_free(
            self):
        self._sign_in()
        for label, fixture, field in self.SWEEP:
            for name, poison in POISONS.items():
                with self.subTest(field=label, poison=name):
                    path, body = getattr(self, fixture)()
                    body[field] = MARK + poison + MARK
                    self._refused(path, body, MARK)
            with self.subTest(field=label, control="the lawful body"):
                self._admitted(*getattr(self, fixture)())


class TheTextRuleAndEverySentence(unittest.TestCase):
    """No database: the rule and the validators themselves."""

    def test_A1_the_explicit_SURROGATE_check_refuses_on_its_own(self):
        # Every field it guards is length-bounded, so pydantic refuses first
        # and this branch had no witness (door 4466 A1).
        with self.assertRaisesRegex(ValueError, "not encodable as UTF-8"):
            app_module.ReportIn.storable_text("x\ud800")

    def test_A2_no_validator_sentence_carries_the_value_it_refused(self):
        """Door 4466 A2: the handler passes a validator's own sentence to the
        caller, so a sentence that interpolated its value would echo it. Every
        field validator on a model in the three API modules is run against
        marked probes (a NUL, a lone surrogate, a TAB, a space); each must
        refuse at least one, and no refusal may carry a piece of the mark."""
        probes = [MARK + c + MARK for c in ("\x00", "\ud800", "\t", " ")]
        walked = set()
        for module in (app_module, session, console_api):
            for model in vars(module).values():
                if not (isinstance(model, type)
                        and issubclass(model, BaseModel)
                        and model.__module__ == module.__name__):
                    continue
                decorators = model.__pydantic_decorators__.field_validators
                for name, dec in decorators.items():
                    field = model.model_fields[dec.info.fields[0]]
                    listed = typing.get_origin(field.annotation) is list
                    sentences = []
                    for probe in probes:
                        try:
                            dec.func([probe] if listed else probe)
                        except ValueError as exc:
                            sentences.append(str(exc))
                    with self.subTest(validator=f"{model.__name__}.{name}"):
                        self.assertTrue(sentences, "no probe reached a "
                                        "refusal, so none was read")
                        leaked = [s for s in sentences
                                  if any(p in s for p in _pieces(MARK))]
                        self.assertEqual(leaked, [])
                    walked.add(module.__name__)
        self.assertEqual(walked, {app_module.__name__, session.__name__,
                                  console_api.__name__})


if __name__ == "__main__":
    unittest.main()
