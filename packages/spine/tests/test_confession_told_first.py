"""HR-2 — the confession's TOLD-FIRST record, and the fence that keeps our
own explanation of a confessed harm behind it (rulings 194 and 216;
ARCHITECTURE.md:1157-1172, the ordering guard's first two bounds).

Failure modes, written before the code:
  F1  a person in a non-terminal shape (queued, sending, email dispatched at
      our own ESP, failed, outcome_ambiguous, suppressed, no row, never
      sent, a revoked declaration) is counted as told first;
  F2  an OPEN last-inch task is counted as walked: the named human dropped;
  F3  a harmed set the record cannot read (no notice, not a confession, no
      snapshot, no member resolves) reads as told first: the guard fails open;
  F4  a second copy of the terminal drifts from the card's return
      (`correction.py::correction_holds`): two laws for one promise;
  F5  a public route carries the correction's reason, the corrected notice's
      words or the confession's words while the harmed are not told first;
  F6  a public route is added that nothing has classified, so a later NP-1
      or RN-1 page ships unfenced;
  F7  the person with no reachable channel is silent: no row, no task, no
      human answering;
  F8  the guard holds the harmed person's OWN confession (the send path
      consults it), which canon's first bound forbids;
  F9  a refusal or a result names a person.

Every person, endpoint and word here is fictional (example.edu,
212-555-01xx). Markers are built at run time.
"""
import json
import os
import re
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg

from packages.spine.api import receipt_door
from packages.spine.notify import confession as confession_mod
from packages.spine.notify.compose import record_approval
from packages.spine.notify.confession import (
    authorize_confession_send, confession_reach, confession_told_first)
from packages.spine.notify.correction import issue_correction
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.lifecycle import resolve_notice
from packages.spine.notify.restore_reach import (
    open_restore_reach_tasks, resolve_restore_reach_task)
from packages.spine.notify.send import (
    email_stop_token, run_send, signed_words)
from packages.spine.notify.sms import SendAmbiguous, SendRefused
from packages.spine.notify.token import issue_token
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util

T = db_util.TENANT
#: past, so 0051's belief trigger accepts the membership rows
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
RELEASE = "told-first-graph/v1"
NODE = "space-told-first-1"
EXPIRY = datetime.now(timezone.utc) + timedelta(days=2)
NAMED = "dean-rivera"


def _phone(n: int) -> str:
    return f"+1212555{190 + n:04d}"  # 212-555-0190.. (fictional)


class Wire:
    """The SMS seam: accepts, refuses or loses the bytes per endpoint."""

    wire = "fake"

    def __init__(self, refuse=(), lose=()):
        self.sent, self.refuse, self.lose = [], set(refuse), set(lose)

    def send(self, *, endpoint, body, client_ref):
        if endpoint in self.refuse:
            raise SendRefused("fixture: the provider refused")
        if endpoint in self.lose:
            raise SendAmbiguous("fixture: the transport died")
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class Mail:
    """The email seam: its id is our ESP's accept, `dispatched`."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"SES-{client_ref[:8]}"


class ConfessionToldFirst(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        cls.addClassCleanup(lambda: getattr(cls, "conn", None)
                            and cls.conn.close())
        cls.addClassCleanup(lambda: getattr(cls, "client", None)
                            and cls.client.close())
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "told-first-session-secret"
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
                "'2026-08-10','the told-first campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"hr2"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,%s,'space','Told First Hall',"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T, RELEASE, ontology, NODE))
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.app = app
        cls.client = TestClient(app)

    _n = 0

    # ── the real path, end to end ───────────────────────────────────────
    def _people(self, *tags):
        type(self)._n += 1
        return [f"tf-{self._n:03d}-{t}" for t in tags]

    def _member(self, ref, sms=None, email=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at)"
                " VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                (T, ref, NODE, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            for channel, endpoint in (("sms", sms), ("email", email)):
                if endpoint:
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at, opted_out) VALUES (%s,%s,%s,%s,"
                        "'sis.contacts',%s,%s,false)",
                        (T, ref, channel, endpoint,
                         NOW - timedelta(hours=1), NOW))

    def _stop(self, endpoint):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.channel_suppressions (tenant_id, channel, "
                "endpoint, suppressed, source, as_of) VALUES "
                "(%s,'sms',%s,true,'sms_stop',%s)",
                (T, endpoint, NOW - timedelta(hours=2)))

    def _signed_notice(self, card=None):
        """A real card walked to an APPROVED notice over the hall: the
        guidance a confession corrects. Every member seeded before this
        call is in its audience. `card`: a card intake already holds."""
        if card is None:
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                            "VALUES (%s,'triaged') RETURNING card_id::text",
                            (T,))
                card = cur.fetchone()[0]
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=[NODE], owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=T, notice_id=d["notice_id"],
                        approver_ref=NAMED,
                        reason="the outage affects Told First Hall")
        return card, str(d["notice_id"])

    def _armed(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT outbox_id::text FROM spine.outbox WHERE "
                        "tenant_id=%s AND payload_ref->>'notice_id'=%s",
                        (T, notice))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1)
        return rows[0][0]

    def _fly_ordinary(self, notice, wire, mail=None):
        """§5.7's authorization for the ORDINARY notice, then the worker."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT approval_id::text FROM spine.notices WHERE "
                        "tenant_id=%s AND notice_id=%s", (T, notice))
            approval = cur.fetchone()[0]
        issue_token(self.conn, tenant_id=T, approval_id=approval, kind="case")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s)",
                (T, json.dumps({"notice_id": notice})))
        return run_send(self.conn, tenant_id=T, outbox_id=self._armed(notice),
                        claimant="hr2-ordinary", adapter=wire,
                        email_adapter=mail)

    def _corrected(self, card, notice, harmed, reason):
        """Piece B's act, folded: a named human's `correction.issued`."""
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='notice.approved' ORDER BY seq LIMIT 1",
                        (T, card))
            corrected = cur.fetchone()[0]
        issue_correction(self.conn, tenant_id=T, card_id=card,
                         corrects_event_id=corrected, reason=reason,
                         actor_ref=NAMED, harmed_recipients=harmed,
                         corrects_notice_id=notice)
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='correction.issued' ORDER BY seq DESC "
                        "LIMIT 1", (T, card))
            return cur.fetchone()[0]

    def _confess(self, card, event):
        return str(authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=event,
            expiry=EXPIRY))

    def _fly(self, cnotice, wire, mail=None):
        return run_send(self.conn, tenant_id=T,
                        outbox_id=self._armed(cnotice), claimant="hr2-wire",
                        adapter=wire, email_adapter=mail)

    def _open_tasks(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT task_id::text FROM spine.restore_reach_tasks "
                        "WHERE tenant_id=%s AND notice_id=%s AND "
                        "resolved_at IS NULL ORDER BY task_id", (T, notice))
            return [t for (t,) in cur.fetchall()]

    def _resolve(self, task):
        resolve_restore_reach_task(
            self.conn, tenant_id=T, task_id=task, resolver_ref=NAMED,
            reason="walked to the resident and read them the correction")

    def _told(self, notice):
        state = confession_told_first(self.conn, tenant_id=T,
                                      notice_id=notice)
        self.assertEqual(state["told_first"], not state["holding"], state)
        return state

    def _names_nobody(self, state, people):
        text = repr(state)
        for ref in people:
            self.assertNotIn(ref, text, "the told-first record named a "
                             "person (F9): counts only")

    def _a_confession(self, people, reason="the guidance was wrong"):
        """`people` maps each harmed ref to (sms, email); one bystander is
        in the corrected notice's audience and outside the harmed set."""
        for ref, (sms, email) in people.items():
            self._member(ref, sms=sms, email=email)
        card, notice = self._signed_notice()
        event = self._corrected(card, notice, sorted(people), reason)
        return card, notice, event, self._confess(card, event)

    # ── W1 · the predicate, shape by shape, on the real send path ──────
    def test_w1_not_told_first_until_EVERY_harmed_person_is_reached_or_walked(
            self):
        a, n, s, f, u = self._people("reached", "noend", "stop", "fail",
                                     "lost")
        self._stop(_phone(2))
        people = {a: (_phone(1), None), n: (None, None), s: (_phone(2), None),
                  f: (_phone(3), None), u: (_phone(4), None)}
        _card, _notice, _event, cnotice = self._a_confession(people)
        # armed, nothing on the wire yet: no delivery row for anyone
        before = self._told(cnotice)
        self.assertEqual(before, {"told_first": False,
                                  "holding": {"no_last_inch": 5}})
        wire = Wire(refuse={_phone(3)}, lose={_phone(4)})
        self._fly(cnotice, wire)
        self.assertEqual(wire.sent, [_phone(1)])
        outcomes = {m: v["outcome"] for m, v in confession_reach(
            self.conn, tenant_id=T, notice_id=cnotice)["harmed"].items()}
        self.assertEqual(outcomes, {a: "reached", n: "suppressed",
                                    s: "suppressed", f: "failed",
                                    u: "unknown"})
        sent = self._told(cnotice)
        self.assertFalse(sent["told_first"], "an attempt recorded released "
                         "the guard (F1)")
        self.assertEqual(sum(sent["holding"].values()), 4, sent)
        # the machine's half: the sweep tasks everyone it can
        open_restore_reach_tasks(self.conn, tenant_id=T, notice_id=cnotice)
        tasks = self._open_tasks(cnotice)
        swept = self._told(cnotice)
        self.assertFalse(swept["told_first"])
        self.assertEqual(swept["holding"].get("last_inch_open"), len(tasks))
        self.assertEqual(sum(swept["holding"].values()), 4, swept)
        self._names_nobody(swept, people)
        # an ANONYMOUS resolve is refused, and moves nothing (0095)
        with self.assertRaises(ValueError):
            resolve_restore_reach_task(
                self.conn, tenant_id=T, task_id=tasks[0], resolver_ref="  ",
                reason="walked")
        self.assertEqual(self._told(cnotice), swept)
        # a named human walks every open last inch, one by one: the guard
        # holds until the last
        for i, task in enumerate(tasks):
            self.assertFalse(self._told(cnotice)["told_first"],
                             f"released with {len(tasks) - i} open task(s)")
            self._resolve(task)
        after = self._told(cnotice)
        untasked = sum(swept["holding"].values()) - len(tasks)
        self.assertEqual(after["told_first"], untasked == 0, after)
        self.assertEqual(sum(after["holding"].values()), untasked, after)
        self._names_nobody(after, people)
        self.__class__.measured_w1 = (outcomes, swept, len(tasks), after)

    def test_w1_email_DISPATCHED_at_our_own_ESP_is_not_told(self):
        (e,) = self._people("mail")
        _card, _notice, _event, cnotice = self._a_confession(
            {e: (None, "resident-told-first@example.edu")})
        mail = Mail()
        self._fly(cnotice, Wire(), mail)
        self.assertEqual(mail.sent, ["resident-told-first@example.edu"])
        self.assertEqual(
            confession_reach(self.conn, tenant_id=T,
                             notice_id=cnotice)["harmed"][e]["outcome"],
            "pending")
        self.assertEqual(self._told(cnotice),
                         {"told_first": False, "holding": {"unreached": 1}},
                         "our own ESP's accept released the guard (F1)")
        # measured: the sweep tasks this person at once (their SMS leg is
        # `no_endpoint`, an obligation that survives); still not told
        open_restore_reach_tasks(self.conn, tenant_id=T, notice_id=cnotice)
        self.assertEqual(self._told(cnotice),
                         {"told_first": False,
                          "holding": {"last_inch_open": 1}})

    def test_w1_the_two_shapes_no_sweep_tasks_HOLD_and_name_their_reason(self):
        """Withdrawn unsent at the confession's end (`never_sent`) and a
        revoked declaration (`no_last_inch`): ruling 100's open question,
        held, nothing decided."""
        p, q = self._people("reached", "queued")
        _card, _notice, _event, cnotice = self._a_confession(
            {p: (_phone(5), None), q: (None, None)})
        self._fly(cnotice, Wire())
        with self.conn.cursor() as cur:
            # a leg still WAITING at the end: `send.py:736`'s queued row
            # on q's email channel (no harm_correction leg is ever deferred
            # at this base, so the row is seated; its ENDING is the real
            # writer's below)
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state) "
                "VALUES (%s,%s,%s,'email','queued')", (T, cnotice, q))
        self.assertEqual(self._told(cnotice)["holding"], {"unreached": 1})
        # the confession's honest end by a named human: `lifecycle.py`'s
        # own writer withdraws the waiting leg, never sent
        resolve_notice(self.conn, tenant_id=T, notice_id=cnotice,
                       actor_ref=NAMED, reason="the confession's window ended")
        self.assertEqual(self._told(cnotice),
                         {"told_first": False, "holding": {"never_sent": 1}})
        open_restore_reach_tasks(self.conn, tenant_id=T, notice_id=cnotice)
        self.__class__.measured_never_sent = (self._open_tasks(cnotice),
                                              self._told(cnotice))
        self.assertFalse(self._told(cnotice)["told_first"])
        (r,) = self._people("revoked")
        _card, _notice, _event, revoked = self._a_confession(
            {r: (_phone(7), None)})
        with self.conn.cursor() as cur:
            # `send.py`'s INSERT-time row for a member's own withdrawal
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state, detail) VALUES "
                "(%s,%s,%s,'sms','endpoint_suppressed','declaration_revoked')",
                (T, revoked, r))
        open_restore_reach_tasks(self.conn, tenant_id=T, notice_id=revoked)
        self.assertEqual(self._open_tasks(revoked), [])
        self.assertEqual(self._told(revoked),
                         {"told_first": False,
                          "holding": {"no_last_inch": 1}})

    def test_w1_what_the_record_cannot_read_HOLDS_it_never_releases(self):
        """F3: every unreadable harmed set holds as `reach_unreadable`."""
        (p,) = self._people("ordinary")
        self._member(p, sms=_phone(7))
        card, ordinary = self._signed_notice()
        unknown = str(uuid.uuid4())
        held = {"told_first": False, "holding": {"reach_unreadable": 0}}
        # an ordinary notice has recipients, not harmed people
        self.assertEqual(self._told(ordinary), held)
        # a notice this tenant does not hold
        self.assertEqual(self._told(unknown), held)
        # a confession whose approval binds no snapshot, and one whose
        # sealed traces resolve to nobody: the shapes `test_terminal_organ`
        # seats for the card's return, seated here for the record itself
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces, "
                "harm_correction) VALUES (%s,%s,'criteria/v1',%s,%s,'{}',1,"
                "%s,true) RETURNING snapshot_id::text",
                (T, card, RELEASE, b"\x00" * 32, json.dumps(
                    [{"reason_refs": [str(uuid.uuid4())],
                      "high_need": False}])))
            nobody = cur.fetchone()[0]
            for artifact in ("{}", json.dumps({"snapshot_id": nobody})):
                cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                            "VALUES (%s,'active') RETURNING card_id::text",
                            (T,))
                bare = cur.fetchone()[0]
                cur.execute("INSERT INTO spine.audiences (tenant_id, "
                            "card_id, audience_idx, status) VALUES "
                            "(%s,%s,0,'served')", (T, bare))
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, "
                    "approver_ref, reason, rendering_hash, artifact) VALUES "
                    "(%s,%s,%s,'sorry','\\x00'::bytea,%s::jsonb) "
                    "RETURNING approval_id", (T, bare, NAMED, artifact))
                cur.execute(
                    "INSERT INTO spine.notices (tenant_id, card_id, "
                    "audience_idx, state, owner_ref, approval_id, expiry, "
                    "harm_correction) VALUES (%s,%s,0,'notice_active',"
                    "'facilities-day',%s,now() + interval '2 days',true) "
                    "RETURNING notice_id::text", (T, bare, cur.fetchone()[0]))
                self.assertEqual(self._told(cur.fetchone()[0]), held)

    # ── W3 · the fence over the served route table ──────────────────────
    #: EVERY public route the app serves — no `require_operator` anywhere
    #: in its dependant tree — classified BY NAME. `True`: driven against a
    #: card whose confession is not told first, and no response may carry
    #: the explanation. A string: not driven, and why. A public route this
    #: table does not know is red (F6), so a later NP-1 or RN-1 page is
    #: checked the day it is added.
    PUBLIC = {
        "GET /n/{token}": True,  # an outsider's page token; the harmed
        # person's own confession token is class P (canon's first bound)
        "POST /n/{token}/{word}": True,
        "GET /r/{receipt}": True,
        "POST /r/{receipt}": True,
        "GET /stop-email/{token}": True,
        "POST /stop-email/{token}": True,
        "POST /api/reports": True,
        "POST /api/reports/{report_id}/deflection-rendered": True,
        "POST /webhooks/sms/inbound": True,
        "POST /webhooks/email/events": True,
        "GET /healthz": True,
        "GET /api/intake/safety-posture": True,
        "GET /docs": True,
        "GET /docs/oauth2-redirect": True,
        "GET /openapi.json": True,
        "GET /redoc": True,
        "POST /api/console/session/login": True,
        "POST /api/console/session/logout": True,
        "GET /api/console/session/oidc/start": True,
        "GET /api/console/session/oidc/callback": True,
        "GET /api/console/queue": True,
        "GET /api/console/cards/{card_id}/evidence": True,
        "GET /api/console/send-posture": True,
        "GET /api/console/cards/{card_id}/notices": (
            "class R by canon's first bound: the console's case-room read "
            "of the institution's own record (each notice's signed words "
            "and approval). Unauthenticated at this base as a declared T0 "
            "posture; ruling 213's QG-1 puts it behind the operator "
            "session. It DOES carry the confession's words, so it is "
            "reported to root, never fenced or held here"),
    }

    def _served(self):
        """`(VERB path, gated)` for every route the app SERVES: an included
        router answers through its resolved candidates (prefix and include
        dependencies applied), a mount through its own routes."""
        from packages.spine.api.session import require_operator
        rows = []

        def take(route, mount):
            if hasattr(route, "effective_candidates"):
                for kid in (list(route.effective_candidates())
                            + list(route.effective_low_priority_routes())):
                    take(kid, mount)
                return
            path = mount + (getattr(route, "path", "") or "")
            dep = getattr(route, "dependant", None)
            if dep is None and getattr(route, "routes", None) is not None:
                for kid in route.routes:
                    take(kid, path)
                return
            gated, stack = False, [dep] if dep is not None else []
            while stack:
                d = stack.pop()
                gated = gated or d.call is require_operator
                stack.extend(d.dependencies)
            verbs = (set(getattr(route, "methods", None) or ())
                     - {"HEAD", "OPTIONS"}) or {"WS"}
            rows.extend((f"{v} {path}", gated) for v in sorted(verbs))

        for route in self.app.routes:
            take(route, "")
        return rows

    def _fence_fixture(self):
        """A card intake holds, its guidance corrected for harm, the
        confession flown and NOT told first (the harmed person has no
        channel and no human has walked them). Returns the capabilities a
        stranger, a bystander and the reporter really hold, and the words
        none of them may be shown."""
        marker = f"hr2-reason-{uuid.uuid4().hex}"
        r = self.client.post("/api/reports", json={
            "reporter_ref": "wren-told-first@example.edu",
            "content_text": "The hall lost power tonight and the outlets "
                            "in every room are dead."})
        self.assertEqual(r.status_code, 200, r.text)
        intake = r.json()
        harmed, outsider = self._people("harmed", "outsider")
        self._member(harmed)
        self._member(outsider, sms=_phone(9),
                     email="outsider-told-first@example.edu")
        card, notice = self._signed_notice(card=intake["card_id"])
        self._fly_ordinary(notice, Wire(), Mail())
        event = self._corrected(card, notice, [harmed],
                                f"the room range was wrong ({marker})")
        cnotice = self._confess(card, event)
        self._fly(cnotice, Wire())
        self.assertFalse(self._told(cnotice)["told_first"])
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT d.recipient_ref, d.channel, d.page_token::text, "
                "d.delivery_id::text, d.notice_id::text "
                "FROM spine.delivery_projections d WHERE d.tenant_id=%s "
                "AND d.notice_id = ANY(%s::uuid[])", (T, [notice, cnotice]))
            rows = cur.fetchall()
            words = []
            for n in (notice, cnotice):
                cur.execute("SELECT a.artifact FROM spine.notices x JOIN "
                            "spine.approvals a ON a.tenant_id=x.tenant_id "
                            "AND a.approval_id=x.approval_id WHERE "
                            "x.tenant_id=%s AND x.notice_id=%s", (T, n))
                words.append(signed_words(cur.fetchone()[0]))
        self.assertTrue(all(words), "a notice carries no signed words")
        page = {(m, ch, n): (tok, did) for m, ch, tok, did, n in rows}
        receipt = intake.get("receipt") or receipt_door.token(
            T, intake["report_id"])
        caps = {
            "token": page[(outsider, "sms", notice)][0],
            "stop": email_stop_token(
                T, page[(outsider, "email", notice)][1]),
            "receipt": receipt, "report_id": intake["report_id"],
            "card_id": card, "word": "yes",
            "own": page.get((harmed, "sms", cnotice), (None,))[0]}
        return caps, [marker, *words]

    def _drive(self, key, caps):
        verb, path = key.split(" ", 1)
        if path.startswith("/stop-email/"):
            path = path.replace("{token}", caps["stop"])
        filled = re.sub(r"\{(\w+)\}",
                        lambda m: str(caps.get(m.group(1), caps["card_id"])),
                        path)
        if verb == "GET":
            return self.client.get(filled, follow_redirects=False)
        bodies = {
            "/api/reports": {"json": {
                "reporter_ref": "nadia-told-first@example.edu",
                "content_text": "Is the hall still dark tonight?"}},
            "/webhooks/sms/inbound": {"data": {
                "From": _phone(9), "Body": "WHY", "MessageSid": "SM-fixture"}},
            "/webhooks/email/events": {"json": []},
            "/api/console/session/login": {"json": {
                "handle": "nobody-told-first", "password": "not-a-password"}},
        }
        return self.client.request(verb, filled, **bodies.get(path, {}))

    def test_w3_no_public_route_carries_the_explanation_before_told_first(
            self):
        caps, secrets = self._fence_fixture()
        public = [k for k, gated in self._served() if not gated]
        self.assertTrue(public)
        leaks, driven = [], []
        for key in public:
            how = self.PUBLIC.get(key, True)
            if how is not True:
                continue
            response = self._drive(key, caps)
            driven.append((key, response.status_code))
            body = response.text
            leaks += [key for s in secrets if s and s in body]
        # the harmed person's OWN confession page is class P: never held
        if caps["own"]:
            self.assertNotEqual(self.client.get(
                f"/n/{caps['own']}").status_code, 500)
        self.assertEqual(leaks, [], "a public route carried the "
                         "explanation of a confessed harm before the "
                         "harmed were told first (F5)")
        unknown = sorted(set(public) - set(self.PUBLIC))
        self.assertEqual(unknown, [], "a public route nothing has "
                         "classified (F6): drive it here or name why not")
        self.assertEqual(sorted(set(self.PUBLIC) - set(public)), [],
                         "the fence names a route the app no longer serves")
        self.__class__.measured_w3 = driven


    # ── W4 · the person with no reachable channel ───────────────────────
    def test_w4_no_endpoint_is_RECORDED_TASKED_and_released_only_by_a_name(
            self):
        (n,) = self._people("nochannel")
        _card, _notice, _event, cnotice = self._a_confession(
            {n: (None, None)})
        self._fly(cnotice, Wire())
        with self.conn.cursor() as cur:
            cur.execute("SELECT channel, state, detail FROM "
                        "spine.delivery_projections WHERE tenant_id=%s AND "
                        "notice_id=%s AND recipient_ref=%s",
                        (T, cnotice, n))
            rows = cur.fetchall()
        self.assertTrue(rows, "the no-channel person left no record (F7)")
        self.assertTrue(all(st == "endpoint_suppressed" and d == "no_endpoint"
                            for _ch, st, d in rows), rows)
        self.assertEqual(self._told(cnotice),
                         {"told_first": False, "holding": {"unreached": 1}})
        open_restore_reach_tasks(self.conn, tenant_id=T, notice_id=cnotice)
        tasks = self._open_tasks(cnotice)
        self.assertEqual(len(tasks), 1, "no human was tasked (F7)")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
                "AND literal='restore_reach.opened' AND payload->>'task_id'=%s",
                (T, tasks[0]))
            self.assertEqual(cur.fetchone()[0], 1, "the task is not sealed")
        self.assertEqual(self._told(cnotice),
                         {"told_first": False,
                          "holding": {"last_inch_open": 1}})
        self._resolve(tasks[0])
        self.assertEqual(self._told(cnotice),
                         {"told_first": True, "holding": {}})

    # ── W6 · never held: the harmed person's own confession ─────────────
    def test_w6_the_confession_flies_while_NOBODY_is_told_first(self):
        """Canon's first bound: the send path never consults the guard."""
        (h,) = self._people("own")
        _card, _notice, _event, cnotice = self._a_confession(
            {h: (_phone(8), None)})
        self.assertFalse(self._told(cnotice)["told_first"])
        wire = Wire()
        with mock.patch.object(confession_mod, "confession_told_first",
                               side_effect=AssertionError(
                                   "the send path consulted the guard")):
            out = self._fly(cnotice, wire)
        self.assertEqual(wire.sent, [_phone(8)])
        self.assertEqual(out["accepted"], 1)
        self.assertEqual(self._told(cnotice),
                         {"told_first": True, "holding": {}})


if __name__ == "__main__":
    unittest.main()
