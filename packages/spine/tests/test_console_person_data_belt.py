"""No console act seals a real person's contact details (issue 1116; DD-024).

The contact attempt refused a reason holding a real-looking e-mail address or
telephone number; the handoff confirmation one row below it on the Holds panel
sealed the same text without asking, into the campus's append-only record and
every export of it. DD-024 (`DELEGATED_DECISIONS.md`): every operator-typed
text a console act seals passes the same guard, `pii.non_fictional_pii`,
before anything is written; a caught value is refused, never redacted; the
refusal is the contact attempt's sentence with only its subject changed, and
the subject is the field's label as the console shows it.

WHAT IS HELD HERE, each through the public doors:
  * THE TABLE: every field of every body of every non-GET console route the
    app serves has exactly one declared row, and every raw-body or bodiless
    route is declared; a route or field added later fails until its row is
    decided, and a row whose pair is gone fails too.
  * each BELTED field refuses an e-mail and a telephone number in several
    spellings, 422 with the whole sentence, nothing written anywhere in the
    campus, the route's connection never opened, and no piece of the value
    in the answer, a header or a log line; its clean fictional value is
    admitted and stored as typed;
  * every fictional spelling `pii.py` admits passes every belted field;
  * an unseen, missing or wrong-state target answers the same 422;
  * the refusals the routes made before this change keep their place;
  * a held card lock does not hold the refusal;
  * the receiving side: a web emergency and a texted one, the dirty
    confirmation refused, nothing in the export, the clean retype sealed once.

Rows marked OWED are the act-and-field pairs this change does not belt: no
console screen shows a label for them, so their refusal has no subject yet
(the orchestrator names it). They are declared so that the table stays whole.
Fictional data only: every real-looking probe is assembled at run time.
"""
import base64
import json
import logging
import os
import pathlib
import re
import secrets
import string
import sys
import threading
import typing
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import pii  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests.test_console_route_guard import _resolved  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
PANELS = REPO / "web" / "src" / "console"

#: The contact attempt's sentence with its subject and kinds as holes: this
#: file's own copy, so a sentence moved in the product turns these tests red.
SENTENCE = ("{subject} was refused: it holds non-fictional person-data "
            "({kinds}); this is a fictional-only system (@example.edu / "
            "555-01xx only), and a person's contact details must never be "
            "sealed into the record")


def _asm(*parts: str) -> str:
    """Join fragments so this source carries no literal person-data (the
    repo-wide register scans it); the value is real-looking at run time."""
    return "".join(parts)


def _mark() -> str:
    """A fresh letters-only marker: no piece of it can be hex in a log."""
    return "".join(secrets.choice(string.ascii_letters) for _ in range(14))


# ── THE TABLE ────────────────────────────────────────────────────────────
BELTED, OWED = "belted", "owed: no console label names this field"
LITERAL, UUID_ = "own screen: Literal", "own screen: UUID"
SEAT_REF = "own screen: RosterIn's addresses_a_person"
ENDPOINT = "own screen: ALLOWED_PHONE"
NOT_SEALED, NOT_TEXT = "not sealed", "not text"
INSTRUCTION = "belted: PersonDataInNotice's own sentence"

P = "POST /api/console"

#: (route, field) -> (row, the label the console shows, the panel showing it).
ROWS: dict[tuple[str, str], tuple[str, str | None, str | None]] = {
    (f"{P}/cards/{{card_id}}/contact-attempted", "reason"):
        (BELTED, None, None),
    (f"{P}/cards/{{card_id}}/handoff-confirmed", "reason"):
        (BELTED, "How you know the person was handed off, in your words",
         "Holds.tsx"),
    (f"{P}/cards/{{card_id}}/audiences/{{audience_idx}}/discharge", "reason"):
        (BELTED, "Why these people are no longer owed a notice, in your "
                 "words", "Holds.tsx"),
    (f"{P}/notices/{{notice_id}}/resolve", "reason"):
        (BELTED, "Why the matter is over, in your words", "Holds.tsx"),
    (f"{P}/notices/{{notice_id}}/approve", "reason"):
        (BELTED, "Why this notice, in your words", "CaseRoom.tsx"),
    (f"{P}/notices/{{notice_id}}/reject", "reason"):
        (BELTED, "Why you are refusing, in your words", "CaseRoom.tsx"),
    (f"{P}/escalations/{{task_id}}/resolve", "reason"):
        (BELTED, "How you reached them, in your words", "Escalations.tsx"),
    (f"{P}/quarantine/{{quarantine_id}}/readmit", "reason"):
        (BELTED, "Why this should not have been destroyed, in your words",
         "Quarantine.tsx"),
    (f"{P}/send-posture/freeze", "reason"):
        (BELTED, "Why this campus stops, in your words", "ConsoleShell.tsx"),
    (f"{P}/send-posture/freeze/lift", "reason"):
        (BELTED, "Why it is safe to send again, in your words",
         "ConsoleShell.tsx"),
    (f"{P}/cards/{{card_id}}/assign", "assignee_ref"):
        (BELTED, "The seat that takes it", "Dispatch.tsx"),
    (f"{P}/cards/{{card_id}}/assign", "ack_minutes"): (NOT_TEXT, None, None),
    (f"{P}/assignments/{{assignment_id}}/reassign", "assignee_ref"):
        (BELTED, "The seat that takes it now", "Dispatch.tsx"),
    (f"{P}/assignments/{{assignment_id}}/reassign", "ack_minutes"):
        (NOT_TEXT, None, None),
    (f"{P}/assignments/{{assignment_id}}/reassign", "reason"):
        (BELTED, "Why this passes to another seat, in your words",
         "Dispatch.tsx"),
    (f"{P}/notices/{{notice_id}}/instruction", "line"):
        (INSTRUCTION, None, None),
    # OWED: no screen shows these fields, or the one that does shows two
    # labels (the stale task's, by its kind) or a label holding a value
    # (the on-behalf close names the absent seat).
    (f"{P}/cards/{{card_id}}/ratify", "issue_class"): (OWED, None, None),
    (f"{P}/cards/{{card_id}}/ratify", "entity_ref"): (OWED, None, None),
    (f"{P}/cards/{{card_id}}/ratify", "urgency"): (LITERAL, None, None),
    (f"{P}/cards/{{card_id}}/ratify", "safety_adjacent"):
        (NOT_TEXT, None, None),
    (f"{P}/cards/{{card_id}}/ratify", "reason"): (OWED, None, None),
    (f"{P}/cards/{{card_id}}/route", "owner_ref"): (OWED, None, None),
    (f"{P}/cards/{{card_id}}/route", "reason"): (OWED, None, None),
    (f"{P}/cards/{{card_id}}/not-campus", "reason"): (OWED, None, None),
    (f"{P}/stale/{{task_id}}/resolve", "reason"): (OWED, None, None),
    (f"{P}/notices/{{notice_id}}/withdraw", "reason"): (OWED, None, None),
    (f"{P}/cards/{{card_id}}/corrections", "reason"): (OWED, None, None),
    (f"{P}/cards/{{card_id}}/corrections", "corrects_event_id"):
        (UUID_, None, None),
    (f"{P}/cards/{{card_id}}/corrections", "corrects_notice_id"):
        (UUID_, None, None),
    (f"{P}/cards/{{card_id}}/corrections", "harmed_recipients"):
        (OWED, None, None),
    (f"{P}/cards/{{card_id}}/confessions", "correction_event_id"):
        (UUID_, None, None),
    (f"{P}/cards/{{card_id}}/confessions", "expiry"): (NOT_TEXT, None, None),
    (f"{P}/cards/{{card_id}}/reopen", "reason"): (OWED, None, None),
    (f"{P}/appeals/{{appeal_id}}/answer", "outcome"): (LITERAL, None, None),
    (f"{P}/appeals/{{appeal_id}}/answer", "reason"): (OWED, None, None),
    (f"{P}/appeals/{{appeal_id}}/answer", "policy"): (OWED, None, None),
    (f"{P}/appeals/{{appeal_id}}/answer", "checked_cards"):
        (UUID_, None, None),
    (f"{P}/appeals/{{appeal_id}}/take-over", "reason"): (OWED, None, None),
    (f"{P}/assignments/{{assignment_id}}/acknowledge-on-behalf", "reason"):
        (OWED, None, None),
    (f"{P}/cards/{{card_id}}/attest-verification", "reason_code"):
        (OWED, None, None),
    (f"{P}/cards/{{card_id}}/attest-verification", "evidence"):
        (OWED, None, None),
    (f"{P}/cards/{{card_id}}/attest-verification", "override_reason"):
        (OWED, None, None),
    (f"{P}/cards/{{card_id}}/ride-back", "reason"): (OWED, None, None),
    (f"{P}/work-orders/{{wo_id}}/close", "cause"): (LITERAL, None, None),
    (f"{P}/work-orders/{{wo_id}}/close", "note"): (OWED, None, None),
    (f"{P}/session/login", "handle"): (NOT_SEALED, None, None),
    (f"{P}/session/login", "password"): (NOT_SEALED, None, None),
    ("PUT /api/console/oncall/roster", "primary_ref"): (SEAT_REF, None, None),
    ("PUT /api/console/oncall/roster", "primary_endpoint"):
        (ENDPOINT, None, None),
    ("PUT /api/console/oncall/roster", "backup_ref"): (SEAT_REF, None, None),
    ("PUT /api/console/oncall/roster", "backup_endpoint"):
        (ENDPOINT, None, None),
    (f"{P}/pages/{{page_id}}/manual-fallback", "outcome"):
        (LITERAL, None, None),
    (f"{P}/pages/{{page_id}}/manual-fallback", "reached_ref"):
        (SEAT_REF, None, None),
    (f"{P}/record-requests/{{request_id}}/answer", "answer_class"):
        (LITERAL, None, None),
    (f"{P}/record-requests/{{request_id}}/pass", "reason"):
        (LITERAL, None, None),
    (f"{P}/record-requests/floods/{{flood_id}}/end",
     "answer_all_not_a_record_request"): (NOT_TEXT, None, None),
}

#: Routes with no body model: what each reads instead.
BODILESS: dict[str, str] = {
    f"{P}/session/logout": "no body",
    f"{P}/pages/{{page_id}}/acknowledge": "an empty body model",
    f"{P}/assignments/{{assignment_id}}/acknowledge": "an empty body model",
    f"{P}/emergency-handoff/artifacts": "raw body: " + OWED,
    f"{P}/emergency-handoff/artifacts/{{artifact_id}}/revoke":
        "raw body: " + OWED,
    f"{P}/emergency-handoffs/{{episode_id}}/claim": "raw body: " + OWED,
}


def _served():
    """{route: [(field, annotation)] or 'raw' or 'none'} for every non-GET
    route under /api/console the app serves, read from the route guard's
    own walk of the resolved table."""
    os.environ.setdefault("SPINE_SESSION_SECRET", "test-session-secret")
    rows, unknown = _resolved()
    out = {}
    for key, dep, _shape in rows:
        verb, path = key.split(" ", 1)
        if verb == "GET" or not path.startswith("/api/console"):
            continue
        fields = []
        for param in dep.body_params:
            model = param.field_info.annotation
            fields += [(n, f.annotation)
                       for n, f in getattr(model, "model_fields", {}).items()]
        if dep.body_params:
            out[key] = fields
        else:
            out[key] = "raw" if dep.request_param_name else "none"
    return out, unknown


def _holds_text(annotation) -> bool:
    """Can a value of this annotation carry typed text?"""
    if annotation is str:
        return True
    if typing.get_origin(annotation) is typing.Literal:
        return any(isinstance(a, str) for a in typing.get_args(annotation))
    return any(_holds_text(a) for a in typing.get_args(annotation)
               if a is not type(None))


def _is_uuid(annotation) -> bool:
    return annotation is uuid.UUID or any(
        _is_uuid(a) for a in typing.get_args(annotation))


class TheTable(unittest.TestCase):
    """No database: the table against the app's own served routes."""

    def test_every_served_route_and_field_has_exactly_ONE_declared_row(self):
        served, unknown = _served()
        self.assertEqual(unknown, [])
        pairs = {(r, f): a for r, fs in served.items() if isinstance(fs, list)
                 for f, a in fs}
        self.assertEqual(sorted(set(pairs) - set(ROWS)), [],
                         "a served field has no row: decide it here")
        self.assertEqual(sorted(set(ROWS) - set(pairs)), [],
                         "a declared row names a pair the app no longer serves")
        bare = {r for r, fs in served.items() if not isinstance(fs, list)}
        empty = {r for r, fs in served.items() if fs == []}
        self.assertEqual(sorted(bare | empty), sorted(BODILESS),
                         "a bodiless or raw-body route is undeclared")
        for r in bare:
            self.assertEqual(served[r] == "raw",
                             BODILESS[r].startswith("raw body"), r)
        for (route, field), (row, _label, _panel) in ROWS.items():
            a = pairs[(route, field)]
            with self.subTest(route=route, field=field):
                if row == NOT_TEXT:
                    self.assertFalse(_holds_text(a) or _is_uuid(a))
                elif row == LITERAL:
                    self.assertIs(typing.get_origin(a), typing.Literal)
                elif row == UUID_:
                    self.assertTrue(_is_uuid(a))
                    self.assertFalse(_holds_text(a))
                else:
                    self.assertTrue(_holds_text(a))

    def test_each_SUBJECT_is_the_label_its_panel_shows(self):
        """The subject is never invented: each is read in the web console's
        own source, on the panel that posts the act."""
        for (route, field), (row, label, panel) in ROWS.items():
            if row != BELTED or label is None:
                continue
            with self.subTest(route=route, field=field):
                source = (PANELS / panel).read_text(encoding="utf-8")
                self.assertIn(label, source)
                self.assertIn(route.split(" ", 1)[1]
                              .split("/api/console", 1)[1]
                              .rsplit("/", 1)[-1], source)


# ── probes ───────────────────────────────────────────────────────────────
def _phones():
    """Real-looking numbers in the spellings the guard sees, each assembled
    here: {name: value}. All share one area, exchange and line, so one set
    of pieces finds a leak of any of them."""
    a, e, ln = "415", "867", "5309"
    return {"dashed": _asm(a, "-", e, "-", ln),
            "parenthesised": _asm("(", a, ") ", e, "-", ln),
            "dotted": _asm(a, ".", e, ".", ln),
            "long-distance": _asm("1-", a, "-", e, "-", ln),
            "+1 grouped": _asm("+1 ", a, " ", e, " ", ln),
            "E.164": _asm("+1", a, e, ln),
            "bare ten": _asm(a, e, ln)}


PHONE_PIECES = (_asm("867", "-", "5309"), _asm("867", "5309"),
                _asm("867", ".", "5309"), _asm("867", " ", "5309"),
                _asm("415", "867"))


def _email(mark):
    return _asm(mark, "@", "realu", ".edu")


def _fiction():
    """Every fictional spelling `pii.py` admits, assembled: e-mail at each
    allowed domain (read from the register) and a subdomain of each, and the
    555-01xx number in each separator form `ALLOWED_PHONE` accepts."""
    out = {}
    for d in pii.ALLOWED_DOMAINS:
        d = d.decode()
        out["email " + d] = "night.desk@" + d
        out["email dept." + d] = "night.desk@dept." + d
        out["email upper " + d] = "Night.Desk@" + d.upper()
    a, x, ln = "201", "555", "01" + "42"
    for name, v in {"dashed": _asm(a, "-", x, "-", ln),
                    "parenthesised": _asm("(", a, ") ", x, "-", ln),
                    "parenthesised tight": _asm("(", a, ")", x, "-", ln),
                    "dotted": _asm(a, ".", x, ".", ln),
                    "spaced": _asm(a, " ", x, " ", ln),
                    "bare ten": _asm(a, x, ln),
                    "long-distance": _asm("1-", a, "-", x, "-", ln),
                    "+1 dashed": _asm("+1 ", a, "-", x, "-", ln),
                    "+1-dashed": _asm("+1-", a, "-", x, "-", ln),
                    "+1 dotted": _asm("+1.", a, ".", x, ".", ln),
                    "E.164": _asm("+1", a, x, ln),
                    "local": _asm(x, "-", ln),
                    "local bare": _asm(x, ln)}.items():
        assert pii.non_fictional_pii(v) == [], name
        out["phone " + name] = v
    return out


def _tables(conn):
    return [r[0] for r in conn.execute(
        "SELECT c.relname FROM pg_class c JOIN pg_attribute a ON "
        "a.attrelid = c.oid WHERE c.relnamespace = 'spine'::regnamespace "
        "AND c.relkind = 'r' AND a.attname = 'tenant_id' AND NOT "
        "a.attisdropped ORDER BY c.relname").fetchall()]


class Belt(unittest.TestCase):
    """Each test on a fresh fictional campus with the seed's graph and its
    seat `dean-rivera` (`gh.handoff_isolated_store_fixture`)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        import importlib
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)
        self.T = db_util.TENANT
        self.tables = _tables(self.conn)
        gh.handoff_login(self)

    # ── the campus, whole ────────────────────────────────────────────────
    def _snapshot(self):
        """Every row of every tenant-scoped table of this campus, and the
        staging and chain rows of every campus: what 'nothing written' means."""
        out = {}
        for t in self.tables:
            out[t] = self.conn.execute(
                f'SELECT md5(coalesce(string_agg(to_jsonb(x)::text, \',\' '
                f'ORDER BY to_jsonb(x)::text), \'\')) FROM spine."{t}" x '
                f'WHERE tenant_id = %s', (self.T,)).fetchone()[0]
        out["*staging"] = self.conn.execute(
            "SELECT count(*) FROM spine.event_staging").fetchone()[0]
        out["*events"] = self.conn.execute(
            "SELECT count(*) FROM spine.events").fetchone()[0]
        return out

    def _seat(self, handle):
        self.conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, 'A Fictional Seat', "
            "crypt(%s, gen_salt('bf')))", (self.T, handle, secrets.token_hex(8)))
        return handle

    def _card(self, base="triaged", overlay="none"):
        return str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id, base, overlay) VALUES "
            "(%s, %s, %s) RETURNING card_id",
            (self.T, base, overlay)).fetchone()[0])

    def _space(self):
        return self.conn.execute(
            "SELECT node_id FROM spine.graph_nodes WHERE tenant_id = %s AND "
            "node_type = 'space' ORDER BY node_id LIMIT 1",
            (self.T,)).fetchone()[0]

    def _drafted(self):
        from packages.spine.notify.draft import assess_and_draft
        now = datetime.now(timezone.utc)
        card, space = self._card(), self._space()
        for i in range(2):
            self.conn.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at)"
                " VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (self.T, f"pd-{card[:8]}-{i}", space, now - timedelta(days=30),
                 now - timedelta(hours=1), now - timedelta(minutes=5)))
        return assess_and_draft(self.conn, tenant_id=self.T, card_id=card,
                                entities=[space], owner_ref="ops-lead",
                                now=now - timedelta(minutes=1))["notice_id"]

    def _live_notice(self, card):
        self.conn.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                          "audience_idx) VALUES (%s, %s, 0)", (self.T, card))
        approval = self.conn.execute(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera',"
            " 'the wing is dark', '\\x00'::bytea, '{}'::jsonb) "
            "RETURNING approval_id", (self.T, card)).fetchone()[0]
        return str(self.conn.execute(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry) VALUES (%s, %s, 0, "
            "'notice_active', 'facilities-day', %s, now() + interval "
            "'2 days') RETURNING notice_id", (self.T, card, approval)
        ).fetchone()[0])

    # ── fixtures: each stands where its act succeeds; (path, body, where)
    def _fx_attempt(self):
        card = self._card(base="received", overlay="engaged")
        self.conn.execute(
            "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
            "verification_tier, content_text, provenance, intake_priority) "
            "VALUES (%s, %s, 'member_sms', 'unverified', 'Fictional channel "
            "fixture', '{}', 'tripwire_lexicon')", (self.T, card))
        return (f"/api/console/cards/{card}/contact-attempted",
                {"reason": "Rang the desk line from the lodge"}, "staging")

    def _fx_handoff(self):
        card = self._card(base="triage_review", overlay="contact_attempted")
        return (f"/api/console/cards/{card}/handoff-confirmed",
                {"reason": "She reached the emergency line herself"},
                "staging")

    def _fx_discharge(self):
        card = self._card()
        self.conn.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                          "audience_idx) VALUES (%s, %s, 0)", (self.T, card))
        return (f"/api/console/cards/{card}/audiences/0/discharge",
                {"reason": "The wing was empty the whole window"}, "staging")

    def _fx_notice_resolve(self):
        notice = self._live_notice(self._card())
        return (f"/api/console/notices/{notice}/resolve",
                {"reason": "The water is back on"}, "staging")

    def _fx_approve(self):
        return (f"/api/console/notices/{self._drafted()}/approve",
                {"reason": "The outage reaches the hall"}, "approval")

    def _fx_reject(self):
        return (f"/api/console/notices/{self._drafted()}/reject",
                {"reason": "The wrong wing is named"}, "staging")

    def _fx_escalation(self):
        card = self._card()
        notice = self._live_notice(card)
        task = self.conn.execute(
            "INSERT INTO spine.restore_reach_tasks (tenant_id, member_ref, "
            "notice_id, reason, high_need) VALUES (%s, 'pd-member-1', %s, "
            "'unreached_timeout', true) RETURNING task_id",
            (self.T, notice)).fetchone()[0]
        return (f"/api/console/escalations/{task}/resolve",
                {"reason": "Walked to her door and spoke with her"},
                "staging")

    def _fx_readmit(self):
        from packages.spine.intake import damper
        envelope = {"source": damper.INTAKE_SOURCE, "payload": {
            "source_channel": "campus_email",
            "reporter_ref": "lamp@example.edu",
            "verification_tier": "unverified",
            "provenance": {"source": "campus_email", "chain": "direct"},
            "content_text": "A fictional studio lamp is dim " + _mark()}}
        qid = self.conn.execute(
            "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, "
            "reason, created_at) VALUES (%s, %s, 'fictional transfer "
            "failure', now() - interval '2 days') RETURNING quarantine_id",
            (self.T, json.dumps(envelope))).fetchone()[0]
        return (f"/api/console/quarantine/{qid}/readmit",
                {"reason": "The transfer failure is cured"}, "staging")

    def _fx_freeze(self):
        self.client.post("/api/console/send-posture/freeze/lift",
                         json={"reason": "open for the witness"})
        return ("/api/console/send-posture/freeze",
                {"reason": "A drill: sends stop while the witness runs"},
                "freeze")

    def _fx_lift(self):
        self.client.post("/api/console/send-posture/freeze",
                         json={"reason": "closed for the witness"})
        return ("/api/console/send-posture/freeze/lift",
                {"reason": "The drill is over"}, "freeze")

    def _fx_assign(self):
        return (f"/api/console/cards/{self._card()}/assign",
                {"assignee_ref": self._seat("night-desk-" + _mark().lower()),
                 "ack_minutes": 30}, "staging")

    def _fx_reassign(self):
        card = self._card()
        first = self.client.post(f"/api/console/cards/{card}/assign", json={
            "assignee_ref": self._seat("day-desk-" + _mark().lower()),
            "ack_minutes": 30})
        self.assertEqual(first.status_code, 200, "FIXTURE: " + first.text)
        return (f"/api/console/assignments/"
                f"{first.json()['assignment_id']}/reassign",
                {"assignee_ref": self._seat("night-desk-" + _mark().lower()),
                 "ack_minutes": 30, "reason": "The day desk has gone home"},
                "staging")

    FIXTURES = {
        "contact-attempted": "_fx_attempt", "handoff-confirmed": "_fx_handoff",
        "discharge": "_fx_discharge", "notices/{notice_id}/resolve":
        "_fx_notice_resolve", "approve": "_fx_approve", "reject": "_fx_reject",
        "escalations/{task_id}/resolve": "_fx_escalation",
        "readmit": "_fx_readmit", "freeze": "_fx_freeze",
        "freeze/lift": "_fx_lift", "assign": "_fx_assign",
        "reassign": "_fx_reassign"}

    def _fixture(self, route):
        for tail, name in self.FIXTURES.items():
            if route.endswith("/" + tail):
                return getattr(self, name)()
        raise AssertionError(f"no fixture for {route}")

    @staticmethod
    def _subject(label):
        return "the attempt's reason" if label is None else f"'{label}'"

    def _belted(self):
        return [(r, f, label) for (r, f), (row, label, _p) in ROWS.items()
                if row == BELTED]

    # ── the two answers ──────────────────────────────────────────────────
    def _post(self, path, body):
        with mock.patch.object(console_api, "_conn",
                               wraps=console_api._conn) as opened, \
                self.assertLogs(level="DEBUG") as logs:
            logging.getLogger(__name__).debug("probe")
            r = self.client.post(path, json=body)
        return r, opened.called, logs.output

    def _leaks(self, r, logs, pieces):
        seen = "\n".join([r.text, *(f"{k}: {v}" for k, v in
                                    r.headers.items()), *logs])
        return sorted(p for p in pieces if p in seen)

    def _refused(self, path, body, sentence, pieces, before):
        r, opened, logs = self._post(path, body)
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(r.json(), {"detail": sentence})
        self.assertFalse(opened, "a refused body opened the route's "
                                 "connection")
        self.assertEqual(self._leaks(r, logs, pieces), [],
                         "a piece of the value came back")
        self.assertEqual(self._snapshot(), before, "a refused act wrote")

    def _stored(self, where, value):
        """Where the clean value landed, exactly as typed."""
        if where == "approval":
            return [r[0] for r in self.conn.execute(
                "SELECT approval_id FROM spine.approvals WHERE tenant_id = %s "
                "AND reason = %s", (self.T, value))]
        if where == "freeze":
            return [r[0] for r in self.conn.execute(
                "SELECT reason FROM spine.tenant_send_freeze WHERE "
                "tenant_id = %s AND reason = %s", (self.T, value))]
        return [r[0] for r in self.conn.execute(
            "SELECT literal FROM spine.event_staging s, "
            "jsonb_each_text(s.payload) kv WHERE s.tenant_id = %s AND "
            "kv.value = %s", (self.T, value))]

    # ── the belt ─────────────────────────────────────────────────────────
    def test_every_BELTED_field_refuses_a_real_address_or_number_WHOLE_and_writes_NOTHING(self):
        """Failure modes: a field left unchecked; the refusal opens the
        route's connection, stages or moves anything; the value or a piece
        or a reformatting of it comes back; the sentence names the wrong
        field or kinds; the clean fictional value is refused or stored
        changed."""
        for route, field, label in self._belted():
            path, body, where = self._fixture(route)
            subject = self._subject(label)
            before = self._snapshot()
            mark = _mark()
            probes = {"email": (_email(mark), "email")}
            for name, number in _phones().items():
                probes[name] = (number, "phone")
            probes["both"] = (_email(mark) + "/" + _phones()["dashed"],
                              "email, phone")
            if field == "assignee_ref":
                # the model's own shape refuses white space before any act
                probes = {n: v for n, v in probes.items() if " " not in v[0]}
            pieces = (*[mark[i:i + 6] for i in range(len(mark) - 5)],
                      "realu", *PHONE_PIECES)
            for name, (value, kinds) in probes.items():
                typed = (value if field == "assignee_ref"
                         else f"Called her back on {value} at the lodge")
                with self.subTest(route=route, field=field, probe=name):
                    self._refused(path, {**body, field: typed},
                                  SENTENCE.format(subject=subject,
                                                  kinds=kinds),
                                  pieces, before)
            with self.subTest(route=route, field=field, probe="clean"):
                clean = dict(body)
                if field != "assignee_ref":
                    clean[field] = (body[field] + ", then rang "
                                    + _asm("+1", "201", "555", "01", "42")
                                    + " and wrote to desk@example.edu")
                r, opened, _ = self._post(path, clean)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertTrue(opened)
                self.assertTrue(self._stored(where, clean[field]),
                                "the clean value was not stored as typed")

    def test_the_ATTEMPTS_and_the_INSTRUCTIONS_sentences_are_UNMOVED(self):
        """The contact attempt keeps its sentence byte for byte; the
        instruction line keeps `PersonDataInNotice`'s, and both refuse
        before their connection opens."""
        path, body, _ = self._fx_attempt()
        before = self._snapshot()
        number = _phones()["dashed"]
        self._refused(
            path, {"reason": "Rang " + number + " from the desk"},
            "the attempt's reason was refused: it holds non-fictional "
            "person-data (phone); this is a fictional-only system "
            "(@example.edu / 555-01xx only), and a person's contact details "
            "must never be sealed into the record", PHONE_PIECES, before)
        notice = self._drafted()
        before = self._snapshot()
        self._refused(
            f"/api/console/notices/{notice}/instruction",
            {"line": "Call " + number + " for the key"},
            "non-fictional person-data (phone) in the operator's typed line "
            "of a member-facing notice; this is a fictional-only system "
            "(@example.edu / 555-01xx only) and a real person's contact "
            "details must never be sent to a campus as campus news",
            PHONE_PIECES, before)

    def test_EVERY_fictional_spelling_passes_EVERY_belted_field(self):
        """The register's own fiction is admitted: the act reaches its
        connection (an unknown target then answers whatever it answered
        before), never the belt's 422."""
        spellings = _fiction()
        for route, field, label in self._belted():
            path, body, _ = self._fixture(route)
            path = re.sub(r"[0-9a-f]{8}-[0-9a-f-]{27}", str(uuid.uuid4()),
                          path)
            for name, value in spellings.items():
                if field == "assignee_ref" and " " in value:
                    continue  # the model's own shape refuses a space first
                typed = (value if field == "assignee_ref"
                         else f"Rang {value} from the desk")
                with self.subTest(route=route, field=field, spelling=name):
                    r, opened, _ = self._post(path, {**body, field: typed})
                    self.assertTrue(opened, r.text)
                    self.assertNotIn("non-fictional person-data", r.text)

    def test_an_UNSEEN_MISSING_or_WRONG_STATE_target_answers_the_SAME_422(self):
        """A dirty value says nothing about where it was aimed."""
        other = str(uuid.uuid4())
        with psycopg.connect(db_util.DSN, autocommit=True) as setup:
            setup.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (other,))
            setup.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                          "display_name, synthetic) VALUES (%s, %s, "
                          "'Fictional Other Campus', true)",
                          (other, "pd-other-" + _mark().lower()))
            foreign = str(setup.execute(
                "INSERT INTO spine.cards (tenant_id, base, overlay) VALUES "
                "(%s, 'triage_review', 'contact_attempted') RETURNING "
                "card_id", (other,)).fetchone()[0])
        engaged = self._card(base="triage_review", overlay="engaged")
        handed = self._card(base="triage_review", overlay="contact_attempted")
        done = self.client.post(f"/api/console/cards/{handed}/handoff-confirmed",
                                json={"reason": "She reached the line"})
        self.assertEqual(done.status_code, 200, "FIXTURE: " + done.text)
        number = _phones()["E.164"]
        label = ROWS[(f"{P}/cards/{{card_id}}/handoff-confirmed",
                      "reason")][1]
        sentence = SENTENCE.format(subject=f"'{label}'", kinds="phone")
        before = self._snapshot()
        for name, card in (("another campus", foreign),
                           ("no such card", str(uuid.uuid4())),
                           ("engaged", engaged),
                           ("already confirmed", handed)):
            with self.subTest(target=name):
                self._refused(f"/api/console/cards/{card}/handoff-confirmed",
                              {"reason": "Rang " + number}, sentence,
                              PHONE_PIECES, before)
        for route, field, label in self._belted():
            path, body, _ = self._fixture(route)
            path = re.sub(r"[0-9a-f]{8}-[0-9a-f-]{27}", str(uuid.uuid4()),
                          path)
            before = self._snapshot()
            with self.subTest(route=route, target="no such row"):
                typed = (number if field == "assignee_ref"
                         else "Rang " + number)
                self._refused(path, {**body, field: typed},
                              SENTENCE.format(subject=self._subject(label),
                                              kinds="phone"),
                              PHONE_PIECES, before)

    def test_the_FIRST_dirty_field_in_DECLARED_ORDER_is_named_with_ITS_OWN_kinds(self):
        """Two fields in one body: each judged on its own value."""
        path, body, _ = self._fx_reassign()
        seat = ROWS[(f"{P}/assignments/{{assignment_id}}/reassign",
                     "assignee_ref")][1]
        why = ROWS[(f"{P}/assignments/{{assignment_id}}/reassign",
                    "reason")][1]
        mark = _mark()
        email, phone = _email(mark), _phones()["dotted"]
        pieces = (mark[:6], "realu", *PHONE_PIECES)
        before = self._snapshot()
        for name, ref, reason, subject, kinds in (
                ("the seat alone", email, body["reason"], seat, "email"),
                ("the reason alone", body["assignee_ref"],
                 "Rang " + phone, why, "phone"),
                ("both, an email then a number", email, "Rang " + phone,
                 seat, "email"),
                ("both, a number then both", phone,
                 "Rang " + phone + " or " + email, seat, "phone")):
            with self.subTest(case=name):
                self._refused(path, {**body, "assignee_ref": ref,
                                     "reason": reason},
                              SENTENCE.format(subject=f"'{subject}'",
                                              kinds=kinds), pieces, before)

    def test_the_refusals_made_BEFORE_this_belt_keep_their_place(self):
        """A body the route refused before is refused by the same sentence,
        not by the person-data check."""
        number = _phones()["dashed"]
        path, body, _ = self._fx_reassign()
        r = self.client.post(path, json={**body, "assignee_ref": number,
                                         "reason": "\u200b"})
        self.assertEqual((r.status_code, r.json()["detail"]), (
            422, "a reassignment carries its typed reason — the old "
                 "assignee's closure is part of the record, and a closure "
                 "nobody can explain is one nobody can answer for"))
        path, body, _ = self._fx_freeze()
        r = self.client.post(path, json={
            "reason": "Stop now\u202a, call " + number})
        self.assertEqual((r.status_code, r.json()["detail"]), (
            422, "the recorded reason is one line of plain text — 0083 "
                 "refuses control characters at the schema, and this reason "
                 "is read back on a standing row beside the human who "
                 "typed it"))
        r = self.client.post(path, json={"reason": " \u00a0"})
        self.assertEqual((r.status_code, r.json()["detail"]), (
            422, "the gravest switch is never unexplained — say what is "
                 "happening on this campus. A freeze with no account of "
                 "itself is every send stopped on nobody's stated grounds, "
                 "and a lift with none is a campus un-silenced the same way"))
        path, _body, _ = self._fx_handoff()
        r = self.client.post(path, json={"reason": number, "by": "x"})
        self.assertEqual(r.status_code, 422)
        self.assertIsInstance(r.json()["detail"], list,
                              "the model's own refusal moved")

    def test_a_HELD_card_lock_does_not_hold_the_refusal(self):
        """The refusal answers while another connection holds the card's
        row FOR UPDATE: it never waits on a lock."""
        path, _body, _ = self._fx_handoff()
        card = path.split("/")[4]
        label = ROWS[(f"{P}/cards/{{card_id}}/handoff-confirmed",
                      "reason")][1]
        answered = {}
        with psycopg.connect(db_util.DSN) as holder:
            holder.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                           "AND card_id = %s FOR UPDATE", (self.T, card))

            def call():
                answered["r"] = self.client.post(path, json={
                    "reason": "Rang " + _phones()["dashed"]})
            t = threading.Thread(target=call)
            t.start()
            t.join(timeout=60)
            held = t.is_alive()
            holder.rollback()
        t.join()
        self.assertFalse(held, "the refusal waited on the card's lock")
        self.assertEqual(answered["r"].status_code, 422)
        self.assertEqual(answered["r"].json()["detail"], SENTENCE.format(
            subject=f"'{label}'", kinds="phone"))

    def test_the_SIGN_IN_body_is_never_read_by_the_belt(self):
        """`not sealed`: the sign-in's handle and password reach no
        person-data check, and a password shaped like an address is the
        flat 401 like any wrong one."""
        seen = []
        real = console_api.non_fictional_pii

        def spy(text):
            seen.append(text)
            return real(text)
        password = _email(_mark())
        with mock.patch.object(console_api, "non_fictional_pii", spy):
            self.client.cookies.clear()
            r = self.client.post("/api/console/session/login", json={
                "handle": "dean-rivera", "password": password})
        self.assertEqual(r.status_code, 401, r.text)
        self.assertEqual(seen, [])

    def test_each_OWN_SCREEN_refuses_the_probes_and_admits_its_shape(self):
        """The fields this belt does not read because a screen of their own
        already refuses any free text: the roster's refs and endpoints and
        the manual path's reached seat."""
        email, phone = _email(_mark()), _phones()["E.164"]
        lawful = {"primary_ref": "pd-seat-a",
                  "primary_endpoint": _asm("+1", "201", "555", "01", "43"),
                  "backup_ref": "pd-seat-b",
                  "backup_endpoint": _asm("+1", "201", "555", "01", "44")}
        for field in lawful:
            for name, probe in (("email", email), ("phone", phone)):
                with self.subTest(field=field, probe=name):
                    r = self.client.put("/api/console/oncall/roster",
                                        json={**lawful, field: probe})
                    self.assertEqual(r.status_code, 422, r.text)
                    self.assertIsInstance(r.json()["detail"], list)
        r = self.client.put("/api/console/oncall/roster", json=lawful)
        self.assertEqual(r.status_code, 200, r.text)
        page = str(uuid.uuid4())
        for name, probe in (("email", email), ("phone", phone)):
            with self.subTest(field="reached_ref", probe=name):
                r = self.client.post(
                    f"/api/console/pages/{page}/manual-fallback",
                    json={"outcome": "reached", "reached_ref": probe})
                self.assertEqual(r.status_code, 422, r.text)
                self.assertIsInstance(r.json()["detail"], list)
        r = self.client.post(f"/api/console/pages/{page}/manual-fallback",
                             json={"outcome": "reached",
                                   "reached_ref": "pd-seat-a"})
        self.assertEqual(r.status_code, 404, r.text)


class ReceivingSide(unittest.TestCase):
    """The issue's own walk, through the public doors, read back from the
    campus's export (the WHOLE chain of the campus)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        import importlib
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        from packages.spine.tests import test_living_loop as living
        gh.handoff_isolated_store_fixture(self)
        self.T = db_util.TENANT
        self.sign = living.LivingLoop._authority(self)[0]

    def _overlay(self, card):
        return self.conn.execute(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND "
            "card_id = %s", (self.T, card)).fetchone()[0]

    def _confirmations(self, table, card):
        return self.conn.execute(
            f"SELECT payload FROM spine.{table} WHERE tenant_id = %s AND "
            f"card_id = %s AND literal = 'redirect.handoff_confirmed'",
            (self.T, card)).fetchall()

    def _beat(self):
        beat = gh.cutc_beat(self, None, "fictional-1116", sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

    def _export(self, card):
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, r.text)
        texts = []
        for e in r.json()["events"]:
            texts.append(json.dumps(e["payload"]))
            texts.append(base64.b64decode(e["canonical_bytes"]).decode(
                "utf-8", "replace"))
        return r.json(), "\n".join(texts)

    def test_a_WEB_emergency_refuses_the_dirty_confirmation_and_SEALS_the_clean_one_ONCE(self):
        label = "".join(c for c in uuid.uuid4().hex if c.isalpha())
        made = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional hall " + label})
        self.assertEqual(made.status_code, 200, made.text)
        data = made.json()
        card = data["card_id"]
        rendered = self.client.post(
            f"/api/reports/{data['report_id']}/deflection-rendered",
            json={"render_token": data["render_token"]})
        self.assertIn(rendered.status_code, (200, 204), rendered.text)
        self.assertEqual(self._overlay(card), "contact_attempted")
        gh.handoff_login(self)
        number = _phones()["dashed"]
        dirty = "Called her back on " + number + " and she was safe"
        attempt = self.client.post(
            f"/api/console/cards/{card}/contact-attempted",
            json={"reason": dirty})
        self.assertEqual(attempt.status_code, 422, attempt.text)
        refused = self.client.post(
            f"/api/console/cards/{card}/handoff-confirmed",
            json={"reason": dirty})
        self.assertEqual((refused.status_code, refused.json()), (422, {
            "detail": SENTENCE.format(
                subject="'How you know the person was handed off, in your "
                        "words'", kinds="phone")}))
        self.assertEqual(self._overlay(card), "contact_attempted")
        self.assertEqual(self._confirmations("event_staging", card), [])
        self._beat()
        self.assertEqual(self._confirmations("events", card), [])
        _bundle, text = self._export(card)
        self.assertEqual([p for p in PHONE_PIECES if p in text], [],
                         "a piece of the number is in the campus's export")
        clean = "She reached the emergency line herself at the lodge"
        ok = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                              json={"reason": clean})
        self.assertEqual(ok.status_code, 200, ok.text)
        self._beat()
        bundle, _text = self._export(card)
        sealed = [e["payload"] for e in bundle["events"]
                  if e["card_id"] == card
                  and e["literal"] == "redirect.handoff_confirmed"]
        self.assertEqual(len(sealed), 1, sealed)
        self.assertEqual(sealed[0]["reason"], clean)

    def test_a_TEXTED_emergency_refuses_the_dirty_confirmation_and_takes_the_clean_one(self):
        label = "".join(c for c in uuid.uuid4().hex if c.isalpha())
        words = "There is smoke in the fictional boathouse " + label
        r = self.client.post("/webhooks/sms/inbound", json={
            "from_number": _asm("+1", "201", "555", "01", "59"),
            "body": words})
        self.assertEqual(r.status_code, 200, r.text)
        card = self.conn.execute(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s", (self.T, words)).fetchone()[0]
        self.assertEqual(self._overlay(card), "engaged")
        gh.handoff_login(self)
        tried = self.client.post(
            f"/api/console/cards/{card}/contact-attempted",
            json={"reason": "Texted her back from the desk"})
        self.assertEqual(tried.status_code, 200, tried.text)
        staged = self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s",
            (self.T,)).fetchone()[0]
        refused = self.client.post(
            f"/api/console/cards/{card}/handoff-confirmed",
            json={"reason": "Reached her on " + _phones()["E.164"]})
        self.assertEqual(refused.status_code, 422, refused.text)
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s",
            (self.T,)).fetchone()[0], staged)
        self.assertEqual(self._overlay(card), "contact_attempted")
        ok = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                              json={"reason": "She is with the night desk"})
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertEqual(self._overlay(card), "handoff_confirmed")


if __name__ == "__main__":
    unittest.main()
