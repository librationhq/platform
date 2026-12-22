"""HR-2 — the confession's TOLD-FIRST record, and the fence that keeps our
own explanation of a confessed harm behind it (~~rulings 194 and 216~~ the
settlement's row `PR-194` and ruling 216, corrected 2026-11-04;
ARCHITECTURE.md:1157-1172, the ordering guard's first two bounds).

The ways this can go wrong, listed ahead of the build:
  F1  a person in a non-terminal shape (queued, sending, email dispatched at
      our own ESP, failed, outcome_ambiguous, suppressed, no row, never
      sent, a revoked declaration) is counted as told first;
  F2  an OPEN last-inch task is counted as walked: the named human dropped;
  F3  a harmed set the record cannot read (no notice, not a confession, no
      snapshot, no member resolves) reads as told first: the guard fails open;
  F4  a second copy of the terminal drifts from the card's return
      (`correction.py::correction_holds`): two laws for one promise;
  F5  a public route carries the correction's reason, the text of the
      guidance under correction, or the confession's text, while the
      harmed are not told first;
  F6  a public route is added that nothing has classified, so a later NP-1
      or RN-1 page ships unfenced;
  F7  the person with no reachable channel is silent: no row, no task, no
      human answering;
  F8  the guard holds the harmed person's OWN confession (the send path
      consults it), which canon's first bound forbids;
  F9  a refusal or a result names a person.
  F10 the guard holds the institution's own record (the card's notices,
      holds or export read under a witnessed seat), which canon's first
      bound forbids;
  F11 an ambiguous harmed person is never carried to a named human: the
      reconcile window, the one resend and the sweep leave them untasked.
      (Corrected 2026-11-04: W9 walks this on a live confession only, and
      `correction_holds` reads only ended ones. F12 is the half it missed.)
  F12 the machine has stopped working a person on an ENDED confession (their
      send lost, or their resend withdrawn by the end) and no human is asked:
      the card can never return and nothing lifts it;
  F13 such a person is tasked under a word that is not true of them: a
      withdrawal with no resend seal called `outcome_unknown`, or anyone
      called `unreached_timeout` with no clock that ran out;
  F14 the cure moves anything else: a live notice (ordinary or confession), a
      second task or seal, a person a human has already walked (updated by
      #872: an ended ordinary notice's lost row now closes under
      `outcome_unknown` too, matching confessions);
  F15 a walk or a reach on ANOTHER notice counts as told first on this one.
  (Added 2026-11-09, round 6, from doors 7332 and 7333, ahead of W18-W21:)
  F16 a confession still `dispatching` inside its own clock reads as ended:
      a person the machine is still working is tasked, and a name releases
      them while the machine still sends to them;
  F17 the ended-confession arm's stopped leg is read on a notice still in
      effect: a live leg closes beside a failed one, and that person is
      tasked and released while their email is still being worked;
  F18 a confession a named human recalled before it flew counts as
      confessed, so the same correction can never be confessed again and
      its card never returns; or, the other way, a real prior arming
      (armed, `dispatching`, `notice_active`, ended) stops refusing a
      second one, and the person is told twice.

Every person, endpoint and word here is fictional (example.edu,
212-555-01xx). Markers are built at run time.
"""
import json
import os
import re
import shutil
import tempfile
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg

from packages.spine import worker
from packages.spine.api import receipt_door
from packages.spine.notify import confession as confession_mod
from packages.spine.notify import send as send_mod
from packages.spine.notify.compose import record_approval
from packages.spine.notify.confession import (
    authorize_confession_send, confession_reach, confession_told_first)
from packages.spine.notify.correction import correction_holds, issue_correction
from packages.spine.notify.dispatch import _release, claim_for_send
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.freeze import set_freeze
from packages.spine.notify.lifecycle import expire_notice, resolve_notice
from packages.spine.notify.restore_reach import (
    derive_unreached, open_restore_reach_tasks, resolve_restore_reach_task)
from packages.spine.notify.send import (
    RECONCILIATION_WINDOW, email_stop_token, mark_ambiguous,
    reconcile_ambiguous, record_dlr, release_deferred, resume_send,
    run_send, signed_words)
from packages.spine.notify.sms import SendAmbiguous, SendRefused
from packages.spine.notify.token import issue_token
from packages.spine.store.anchor import checkpoint_card, local_tsa_signer
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util
from packages.spine.tests.local_tsa import _generate_local_tsa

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


def _route_table(app):
    """`(VERB path, gated)` for every route `app` SERVES: an included
    router answers through its resolved candidates (prefix and include
    dependencies applied), a mount through its own routes (corrected
    2026-11-04: a mount with child routes; a raw ASGI app or static mount shows
    none, and what middleware answers is no route, so neither is here). W3,
    W10 and W17 walk the table through this one function."""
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

    for route in app.routes:
        take(route, "")
    return rows


def _unclassified(public, known):
    """F6's rule, the one copy W3 and W10 both call: every public route
    that the table `known` does not classify by name."""
    return sorted(set(public) - set(known))


def _strings(value):
    """Every string inside a decoded JSON value, so a witness matches
    words without depending on how the response escaped them."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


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
            cls._ontology = ontology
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
    _node_n = 0

    def setUp(self):
        self._tenant = T
        type(self)._node_n += 1
        self._node = f"{NODE}-t{self._node_n:03d}"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (self._tenant,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,%s,'space','Told First Hall',"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (self._tenant, RELEASE, self._ontology, self._node))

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
                (self._tenant, ref, self._node, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            for channel, endpoint in (("sms", sms), ("email", email)):
                if endpoint:
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at, opted_out) VALUES (%s,%s,%s,%s,"
                        "'sis.contacts',%s,%s,false)",
                        (self._tenant, ref, channel, endpoint,
                         NOW - timedelta(hours=1), NOW))

    def _stop(self, endpoint):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.channel_suppressions (tenant_id, channel, "
                "endpoint, suppressed, source, as_of) VALUES "
                "(%s,'sms',%s,true,'sms_stop',%s)",
                (self._tenant, endpoint, NOW - timedelta(hours=2)))

    def _signed_notice(self, card=None):
        """A real card walked to an APPROVED notice over the hall: the
        guidance a confession corrects. Every member seeded before this
        call is in its audience. `card`: a card intake already holds."""
        if card is None:
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                            "VALUES (%s,'triaged') RETURNING card_id::text",
                            (self._tenant,))
                card = cur.fetchone()[0]
        d = assess_and_draft(self.conn, tenant_id=self._tenant, card_id=card,
                             entities=[self._node], owner_ref="ops-lead",
                             now=NOW)
        record_approval(self.conn, tenant_id=self._tenant,
                        notice_id=d["notice_id"], approver_ref=NAMED,
                        reason="the outage affects Told First Hall")
        return card, str(d["notice_id"])

    def _armed(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT outbox_id::text FROM spine.outbox WHERE "
                        "tenant_id=%s AND payload_ref->>'notice_id'=%s",
                        (self._tenant, notice))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1)
        return rows[0][0]

    def _fly_ordinary(self, notice, wire, mail=None):
        """§5.7's authorization for the ORDINARY notice, then the worker."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT approval_id::text FROM spine.notices WHERE "
                        "tenant_id=%s AND notice_id=%s",
                        (self._tenant, notice))
            approval = cur.fetchone()[0]
        issue_token(self.conn, tenant_id=self._tenant, approval_id=approval,
                    kind="case")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s)",
                (self._tenant, json.dumps({"notice_id": notice})))
        return run_send(self.conn, tenant_id=self._tenant,
                        outbox_id=self._armed(notice),
                        claimant="hr2-ordinary", adapter=wire,
                        email_adapter=mail)

    def _corrected(self, card, notice, harmed, reason):
        """Piece B's act, folded: a named human's `correction.issued`."""
        fold_staging(self.conn, tenant_id=self._tenant)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='notice.approved' ORDER BY seq LIMIT 1",
                        (self._tenant, card))
            corrected = cur.fetchone()[0]
        issue_correction(self.conn, tenant_id=self._tenant, card_id=card,
                         corrects_event_id=corrected, reason=reason,
                         actor_ref=NAMED, harmed_recipients=harmed,
                         corrects_notice_id=notice)
        fold_staging(self.conn, tenant_id=self._tenant)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='correction.issued' ORDER BY seq DESC "
                        "LIMIT 1", (self._tenant, card))
            return cur.fetchone()[0]

    def _witnessed_selector(self):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s",
                (self._tenant, NAMED))
            return {"operator_id": cur.fetchone()[0], "handle": NAMED}

    def _confess(self, card, event):
        return str(authorize_confession_send(
            self.conn, tenant_id=self._tenant, card_id=card,
            correction_event_id=event, expiry=EXPIRY,
            authorizer=self._witnessed_selector()))

    def _fly(self, cnotice, wire, mail=None, carrier=True):
        """The confession's send, and — since #512 (founder ruling 161: only
        the carrier's delivery report earns `gateway_accepted` and counts as
        reached) — THE FAKE CARRIER'S REPORT AT THE STORE, said plainly:
        every text the provider accepted is reported delivered, because this
        module's subject is the told-first hold over people the record shows
        reached, and SMS-1 has no SMS carrier door (#512's next slice).
        `carrier=False` leaves the provider's accept alone, `dispatched`."""
        out = run_send(self.conn, tenant_id=self._tenant,
                       outbox_id=self._armed(cnotice), claimant="hr2-wire",
                       adapter=wire, email_adapter=mail)
        if carrier:
            self._carrier_delivers(cnotice)
        return out

    def _carrier_delivers(self, cnotice=None):
        """THE FAKE CARRIER, AT THE STORE (#512): "delivered" for every SMS a
        provider accepted on a confession (`cnotice`, or every confession on
        the campus), as a carrier would report it seconds after the send.
        Ordinary notices are left alone: their cascades are not this
        module's subject."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT d.receipt_ref FROM spine.delivery_projections d "
                        "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                        "AND n.notice_id = d.notice_id "
                        "WHERE d.tenant_id = %s AND n.harm_correction "
                        "AND (%s::uuid IS NULL OR d.notice_id = %s::uuid) "
                        "AND d.channel = 'sms' AND d.state = 'dispatched' "
                        "AND d.receipt_ref IS NOT NULL",
                        (self._tenant, cnotice, cnotice))
            receipts = [r for (r,) in cur.fetchall()]
        for receipt in receipts:
            record_dlr(self.conn, tenant_id=self._tenant, provider_ref=receipt,
                       status="delivered", channel="sms")

    def _open_tasks(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT task_id::text FROM spine.restore_reach_tasks "
                        "WHERE tenant_id=%s AND notice_id=%s AND "
                        "resolved_at IS NULL ORDER BY task_id",
                        (self._tenant, notice))
            return [t for (t,) in cur.fetchall()]

    def _resolve(self, task):
        resolve_restore_reach_task(
            self.conn, tenant_id=self._tenant, task_id=task,
            resolver_ref=NAMED,
            reason="walked to the resident and read them the correction")

    def _told(self, notice):
        state = confession_told_first(self.conn, tenant_id=self._tenant,
                                      notice_id=notice)
        self.assertEqual(state["told_first"], not state["holding"], state)
        return state

    def _names_nobody(self, state, people):
        text = repr(state)
        for ref in people:
            self.assertNotIn(ref, text, "the told-first record named a "
                             "person (F9): counts only")

    def _a_confession(self, people, reason="the guidance was wrong"):
        """`people` maps each harmed ref to (sms, email)."""
        for ref, (sms, email) in people.items():
            self._member(ref, sms=sms, email=email)
        card, notice = self._signed_notice()
        event = self._corrected(card, notice, sorted(people), reason)
        return card, notice, event, self._confess(card, event)

    def _task_reasons(self, notice, roles):
        """`{role: reason}` for every OPEN last-inch task on `notice`;
        `roles` maps each ref to a label, so no ref reaches a message."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT member_ref, reason FROM "
                        "spine.restore_reach_tasks WHERE tenant_id=%s AND "
                        "notice_id=%s AND resolved_at IS NULL", (T, notice))
            return {roles[m]: r for m, r in cur.fetchall()}

    def _legs(self, notice):
        """`[(delivery_id, channel, state, attempt_count)]` on `notice`."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT delivery_id::text, channel, state, "
                        "attempt_count FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND notice_id=%s "
                        "ORDER BY channel", (T, notice))
            return cur.fetchall()

    def _staged(self, literal, key, value):
        """The payloads of `literal` staged with `payload->>key = value`."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id=%s AND literal=%s AND payload->>%s=%s",
                        (T, literal, key, value))
            return [p for (p,) in cur.fetchall()]

    def _past_the_window(self, notice, wire):
        """The ambiguous road (ruling 131; 0130): the reconcile, at the
        rows' latest clock plus the product's own window, resends once,
        and the beat's release drives that resend through `wire`."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT max(updated_at) FROM "
                        "spine.delivery_projections WHERE tenant_id=%s AND "
                        "notice_id=%s", (T, notice))
            since = cur.fetchone()[0]
        counts = reconcile_ambiguous(self.conn, tenant_id=T, adapter=wire,
                                     now=since + RECONCILIATION_WINDOW)
        release_deferred(self.conn, tenant_id=T, adapter=wire)
        return counts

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
        # which reason each tasked person carries, measured: inside the
        # reconcile window the ambiguous person has no task yet
        roles = {a: "reached", n: "noend", s: "stop", f: "fail", u: "lost"}
        self.assertEqual(self._task_reasons(cnotice, roles),
                         {"noend": "endpoint_suppressed",
                          "stop": "endpoint_suppressed",
                          "fail": "channel_failed"})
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
        # exactly: the one untasked person is the ambiguous one, still live
        self.assertEqual(after, {"told_first": False,
                                 "holding": {"unreached": 1}})
        # the ladder's last rung: past the window and the one resend, the
        # ambiguous person is a closed channel and the sweep tasks them
        self._past_the_window(cnotice, wire)
        open_restore_reach_tasks(self.conn, tenant_id=T, notice_id=cnotice)
        self.assertEqual(self._task_reasons(cnotice, roles),
                         {"lost": "outcome_unknown"})
        last = self._told(cnotice)
        self.assertEqual(last, {"told_first": False,
                                "holding": {"last_inch_open": 1}})
        self._names_nobody(last, people)
        for task in self._open_tasks(cnotice):
            self._resolve(task)
        done = self._told(cnotice)
        self.assertEqual(done, {"told_first": True, "holding": {}})
        self._names_nobody(done, people)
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
        revoked declaration (`no_last_inch`): ~~ruling 100's open question,
        held, nothing decided~~ (corrected 2026-11-04: ruling 100 is the
        delegation boundary; the authority is ruling 183 and the settlement's
        row, whose first half is not built: held)."""
        p, q = self._people("reached", "queued")
        _card, _notice, _event, cnotice = self._a_confession(
            {p: (_phone(5), None), q: (None, None)})
        self._fly(cnotice, Wire())
        with self.conn.cursor() as cur:
            # a leg still WAITING at the end: `send.py:736`'s queued row
            # on q's email channel (no harm_correction leg is ever deferred
            # at this base, ~~so the row is seated~~; its ENDING is the real
            # writer's below). Corrected 2026-11-04: the resend does make a
            # real `queued` leg, W12 walks it, and that person is tasked. The
            # seat stays for what it reads, a leg with no send attempt, which
            # W15 measures has no worker road while the SMS seam is there;
            # this q's `no_endpoint` SMS leg is why the sweep tasks them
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
        # ~~"GET /api/console/queue": True, "GET /api/console/cards/
        # {card_id}/evidence": True, "GET /api/console/send-posture": True,
        # "GET /api/console/cards/{card_id}/notices": "class R … It needs no
        # session here, the T0 posture its docstring declares; ruling 213's
        # QG-1 gates it. It DOES serve the confession's text, so it is a
        # finding for root"~~ — ruling 213 landed (#534, 2026-11-24): all
        # four need a witnessed seat now, so they left the public routes and
        # this fence, and the finding the notices entry carried is closed by
        # the gate. A public route this table does not know is still red.
        # (2026-11-25, issue #528) the ask door: a person with no account
        # asks a named human what the campus holds or did about her. None
        # reads a card, a notice or a correction; each is driven. `POST
        # /ask` and `POST /ask/report` are driven with a question (bodies
        # in `_drive`), so the answers the fence reads are the filed
        # request's page and the filed report's receipt page, not a
        # refusal; `GET /ask/{token}` is driven with the outsider's page
        # token, which opens no request: the one refused page.
        "GET /ask": True,
        "POST /ask": True,
        "GET /ask/{token}": True,
        "POST /ask/report": True,
    }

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
            "/ask": {"data": {"words": "Was I told about the hall's power?"}},
            "/ask/report": {"data": {
                "words": "Is the hall still dark tonight?"}},
        }
        return self.client.request(verb, filled, **bodies.get(path, {}))

    def test_w3_no_public_route_carries_the_explanation_before_told_first(
            self):
        caps, secrets = self._fence_fixture()
        public = [k for k, gated in _route_table(self.app) if not gated]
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
        unknown = _unclassified(public, self.PUBLIC)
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

    # ── W7 · never held: the institution's record ───────────────────────
    #: the campus's fictional seat and the sandbox password migration 0092
    #: publishes for it (`test_console_holds.py` signs in the same way)
    SEAT = {"handle": NAMED, "password": "meridian-sandbox"}

    def _tuple(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect FROM spine.cards "
                        "WHERE tenant_id=%s AND card_id=%s",
                        (self._tenant, card))
            return cur.fetchone()

    def _record_fixture(self):
        """W7's card: it rests at a terminal, a named operator opens it
        again through the served route (§5.9's act), and it then carries a
        harm correction whose confession has ENDED (a named human's resolve,
        `lifecycle.py`'s writer) and is NOT told first: the harmed person
        has no channel and nobody walked them. Canon's order (§5.9): the
        terminal, the reopen, the correction, the confession, its end. A
        witnessed operator is signed in. Returns (card, the corrected
        notice, the confession notice, the correction's reason marker)."""
        (harmed,) = self._people("record")
        card, notice, cnotice, marker = self._reopened_confession(
            {harmed: (None, None)})
        self._fly(cnotice, Wire())
        resolve_notice(self.conn, tenant_id=self._tenant, notice_id=cnotice,
                       actor_ref=NAMED, reason="the confession's window ended")
        fold_staging(self.conn, tenant_id=self._tenant)
        with self.conn.cursor() as cur:
            cur.execute("SELECT actor_type, actor_ref FROM spine.events "
                        "WHERE tenant_id=%s AND card_id=%s AND "
                        "literal='card.reopened'", (self._tenant, card))
            self.assertEqual(cur.fetchall(), [("human", NAMED)])
        return card, notice, cnotice, marker

    def _reopened_confession(self, people, expiry=EXPIRY, ordinary=None,
                             strand=False):
        """W7's road up to the confession's authorization: `people` maps
        each harmed ref to (sms, email), `ordinary` is the seam the guidance
        flew on. Armed, not flown; a witnessed operator is signed in. With
        `strand`, the arming is broken as `_stranded` breaks it."""
        marker = f"hr2-record-{uuid.uuid4().hex}"
        for ref, (sms, email) in people.items():
            self._member(ref, sms=sms, email=email)
        with self.conn.cursor() as cur:
            # SEATED, the first of two written rows: the card's first row,
            # INSERTed as every card in this module is (`_signed_notice`),
            # but at the tuple routing leaves a card in (`test_lifecycle.py`'s
            # ROUTED) rather than `triaged`, so its protect track starts and
            # the real writers below complete it
            cur.execute("INSERT INTO spine.cards (tenant_id, base, resolve, "
                        "protect) VALUES (%s,'active','owner_assigned',"
                        "'impact_assessing') RETURNING card_id::text",
                        (self._tenant,))
            card = cur.fetchone()[0]
        card, notice = self._signed_notice(card=card)
        # the protect track, driven: the guidance flies and a named human
        # ends it, so `lifecycle.py::complete_protect` completes the track
        self._fly_ordinary(notice, ordinary or Wire(), Mail())
        resolve_notice(self.conn, tenant_id=self._tenant, notice_id=notice,
                       actor_ref=NAMED, reason="the outage is over")
        self.assertEqual(self._tuple(card)[2], "protect_complete",
                         self._tuple(card))
        with self.conn.cursor() as cur:
            # SEATED, the second written row: the terminal base, written with
            # the resolve track together (0003's I3), as `test_lifecycle.py`'s
            # `_leave_active` writes it. The terminal organ's writer
            # (`worker.py::_terminal`, `resolve_pending_proof`) needs the
            # resolve track at `verified_resolved`, which only the
            # attestation (`verification.py`, `resolve_verified`) commits,
            # from `work_done` on a card carrying a ratified leaf; that road
            # is not walked for this card.
            cur.execute("UPDATE spine.cards SET base='resolved', "
                        "resolve='verified_resolved' WHERE tenant_id=%s AND "
                        "card_id=%s", (self._tenant, card))
        self.client.cookies.clear()
        self.addCleanup(self.client.cookies.clear)
        r = self.client.post("/api/console/session/login", json=self.SEAT)
        self.assertEqual(r.status_code, 200, "the witnessed seat was refused")
        # the reopen is the real act (§5.9), served: the session's witnessed
        # operator is the name `card.reopened` seals
        r = self.client.post(f"/api/console/cards/{card}/reopen", json={
            "reason": "the guidance sent residents to the wrong floor"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual((r.json()["base"], r.json()["prior_terminal"],
                          r.json()["reopened_by"]),
                         ("reopened_for_correction", "resolved", NAMED))
        event = self._corrected(card, notice, sorted(people),
                                f"the floor range was wrong ({marker})")
        if isinstance(expiry, timedelta):
            # W20b counts its expiry from here, just before the act, so a
            # slow fixture cannot use the seconds up first
            expiry = datetime.now(timezone.utc) + expiry
        if strand:
            return card, notice, self._stranded(card, event, expiry), marker
        cnotice = str(authorize_confession_send(
            self.conn, tenant_id=self._tenant, card_id=card,
            correction_event_id=event, expiry=expiry,
            authorizer=self._witnessed_selector()))
        return card, notice, cnotice, marker

    def _stranded(self, card, event, expiry):
        """The arming broken after the approval, as
        `test_confession.py::_a_stranded_orphan` breaks it: a trigger on
        §5.7's rail raises, so the approval commits and the arming does not;
        the trigger is dropped whatever the call does. Returns the one
        notice carrying `event`."""
        with self.conn.cursor() as cur:
            cur.execute(
                "CREATE FUNCTION spine.strand_told_first() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION "
                "'the arming failed (fixture)'; END $$")
            cur.execute(
                "CREATE TRIGGER strand_told_first BEFORE INSERT ON "
                "spine.outbox FOR EACH ROW "
                "WHEN (NEW.side_effect_type = 'notice.dispatch') "
                "EXECUTE FUNCTION spine.strand_told_first()")
        try:
            with self.assertRaises(psycopg.errors.RaiseException):
                authorize_confession_send(
                    self.conn, tenant_id=self._tenant, card_id=card,
                    correction_event_id=event, expiry=expiry,
                    authorizer=self._witnessed_selector())
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DROP TRIGGER strand_told_first ON spine.outbox")
                cur.execute("DROP FUNCTION spine.strand_told_first()")
        with self.conn.cursor() as cur:
            cur.execute("SELECT notice_id::text FROM spine.notices WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "correction_event_id=%s", (self._tenant, card, event))
            (orphan,) = [n for (n,) in cur.fetchall()]
        return orphan

    def _words(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT a.artifact FROM spine.notices x JOIN "
                        "spine.approvals a ON a.tenant_id=x.tenant_id AND "
                        "a.approval_id=x.approval_id WHERE x.tenant_id=%s "
                        "AND x.notice_id=%s", (T, notice))
            words = signed_words(cur.fetchone()[0])
        self.assertTrue(words, "a notice carries no signed words")
        return words

    def test_w7_a_the_NOTICES_read_serves_the_confession_while_not_told(self):
        card, notice, cnotice, _marker = self._record_fixture()
        self.assertFalse(self._told(cnotice)["told_first"])
        r = self.client.get(f"/api/console/cards/{card}/notices")
        self.assertEqual(r.status_code, 200)
        served = list(_strings(r.json()))
        for n in (cnotice, notice):
            self.assertIn(n, served, "a notice is missing from the read")
            words = self._words(n)
            self.assertTrue(any(words in s for s in served),
                            "the read held back a notice's signed text")

    def test_w7_b_the_HOLDS_read_is_the_one_law_with_the_records_counts(self):
        card, _notice, cnotice, _marker = self._record_fixture()
        state = self._told(cnotice)
        self.assertFalse(state["told_first"])
        r = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(r.status_code, 200)
        keys = ("correction_event_id", "notice_id", "reason", "people")
        served = [tuple(str(h[k]) for k in keys)
                  for h in r.json()["correction_holds"]]
        law = [tuple(str(h[k]) for k in keys) for h in correction_holds(
            self.conn, tenant_id=T, card_id=card)[1]]
        self.assertEqual(served, law, "the holds read is not the one law")
        mine = {reason: int(people) for _c, n, reason, people in served
                if n == cnotice}
        self.assertTrue(mine, "the confession's holds were not served")
        self.assertEqual(mine, state["holding"])

    def _use_isolated_tenant(self):
        """Give the full-chain export witness a fresh synthetic tenant so
        `export_card`'s bulk-export subject count measures only this test's
        sealed chain rather than every sibling test's history on `T`."""
        fresh_t = str(uuid.uuid4())
        fresh_slug = f"told-first-export-{fresh_t[:8]}"
        self.client.cookies.clear()
        env = mock.patch.dict(os.environ, {"SPINE_TENANT_ID": fresh_t})
        env.start()

        def _restore():
            self.client.cookies.clear()
            env.stop()
            self._tenant = T
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T,))

        self.addCleanup(_restore)
        self._tenant = fresh_t
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (fresh_t,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,%s,'Told First Export Campus "
                "(synthetic)',true)", (fresh_t, fresh_slug))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name,"
                " password_hash, active) VALUES (%s,%s,'Dean Rivera',"
                "crypt(%s, gen_salt('bf')),true)",
                (fresh_t, NAMED, self.SEAT["password"]))
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                "zone, granted_by) VALUES (%s,%s,'approver',NULL,"
                "'test:told-first-export')", (fresh_t, NAMED))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (fresh_t, RELEASE, self._ontology,
                 '{"source":"synthetic fixture","ingestion_run":"hr2"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,%s,'space','Told First Hall',"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (fresh_t, RELEASE, self._ontology, self._node))

    def test_w7_c_the_EXPORT_carries_the_correction_and_the_confession(self):
        self._use_isolated_tenant()
        card, _notice, cnotice, marker = self._record_fixture()
        self.assertFalse(self._told(cnotice)["told_first"])
        tsa = tempfile.mkdtemp(prefix="hr2-told-first-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        checkpoint_card(self.conn, tenant_id=self._tenant, card_id=card,
                        sign=local_tsa_signer(tsa))
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200)
        mine = [e for e in r.json()["events"] if e["card_id"] == card]
        issued = [e for e in mine if e["literal"] == "correction.issued"
                  and marker in str((e["payload"] or {}).get("reason"))]
        self.assertEqual(len(issued), 1, "the export held the correction")
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "payload->>'notice_id'=%s",
                        (self._tenant, card, cnotice))
            sealed = {e for (e,) in cur.fetchall()}
        self.assertTrue(sealed, "the confession sealed nothing")
        self.assertLessEqual(sealed, {e["event_id"] for e in mine},
                             "the export held a confession seal")

    # ── W9 · the ambiguous harmed person, carried to a named human ──────
    def test_w9_an_AMBIGUOUS_harmed_person_is_walked_past_the_window_by_a_NAME(
            self):
        """L1, measured on the real road (ruling 131; 0130): a confession
        leg the transport loses reads `unknown` and has no task inside the
        reconcile window; past it, the reconcile resends once, the resend
        is lost too, the row is a closed channel, and the sweep tasks the
        person under the word `outcome_unknown`. Only a named resolve
        releases the guard."""
        (u,) = self._people("lost")
        lost = _phone(6)
        _card, _notice, _event, cnotice = self._a_confession(
            {u: (lost, None)})
        wire = Wire(lose={lost})
        self._fly(cnotice, wire)
        self.assertEqual(wire.sent, [])
        self.assertEqual(confession_reach(
            self.conn, tenant_id=T,
            notice_id=cnotice)["harmed"][u]["outcome"], "unknown")
        # inside the window: the reconcile still owns the row
        self.assertEqual(open_restore_reach_tasks(
            self.conn, tenant_id=T, notice_id=cnotice), [])
        self.assertEqual(self._open_tasks(cnotice), [])
        held = self._told(cnotice)
        self.assertEqual(held, {"told_first": False,
                                "holding": {"unreached": 1}})
        self._names_nobody(held, [u])
        # past the window: one resend, and the resend is lost as well
        counts = self._past_the_window(cnotice, wire)
        self.assertEqual(counts["resent"], 1, counts)
        ((delivery, channel, state, attempts),) = self._legs(cnotice)
        self.assertEqual((channel, state, attempts),
                         ("sms", "outcome_ambiguous", 2))
        self.assertEqual(len(self._staged(
            "delivery.resent_on_ambiguity", "delivery_id", delivery)), 1)
        self.assertEqual(wire.sent, [])
        exhausted = self._told(cnotice)
        self.assertEqual(exhausted, {"told_first": False,
                                     "holding": {"unreached": 1}})
        self._names_nobody(exhausted, [u])
        # the sweep: a closed channel, a named human's task, its own word
        swept = open_restore_reach_tasks(self.conn, tenant_id=T,
                                         notice_id=cnotice)
        self.assertEqual([(t["reason"], t["opened"]) for t in swept],
                         [("outcome_unknown", True)])
        (task,) = self._open_tasks(cnotice)
        self.assertEqual([p["reason"] for p in self._staged(
            "restore_reach.opened", "task_id", task)], ["outcome_unknown"])
        tasked = self._told(cnotice)
        self.assertEqual(tasked, {"told_first": False,
                                  "holding": {"last_inch_open": 1}})
        self._names_nobody(tasked, [u])
        # an ANONYMOUS resolve is refused, and moves nothing (0095)
        with self.assertRaises(ValueError):
            resolve_restore_reach_task(
                self.conn, tenant_id=T, task_id=task, resolver_ref="  ",
                reason="walked")
        self.assertEqual(self._told(cnotice), tasked)
        self._resolve(task)
        told = self._told(cnotice)
        self.assertEqual(told, {"told_first": True, "holding": {}})
        self._names_nobody(told, [u])

    # ── W11-W16 · the person the machine has STOPPED working (F12-F15) ──
    def _beat(self, **seams):
        """A real `worker.beat`, the terminal organ's two seams in place.
        The authority is the class's one: W7(c), which anchors under its
        own, sorts after every witness that beats."""
        cls = type(self)
        if "beat_ca" not in cls.__dict__:
            tsa = tempfile.mkdtemp(prefix="hr2-told-first-beat-")
            cls.addClassCleanup(shutil.rmtree, tsa, True)
            _generate_local_tsa(tsa)
            cls.beat_sign = staticmethod(local_tsa_signer(tsa))
            with open(os.path.join(tsa, "ca.crt"), "rb") as f:
                cls.beat_ca = f.read()
        out = worker.beat(self.conn, tenant_id=T, sign=cls.beat_sign,
                          trusted_ca_pem=cls.beat_ca, **seams)
        self.assertEqual(out["errors"], {})
        self._carrier_delivers()   # #512: the fake carrier reports after the beat
        return out

    def _since(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT max(updated_at) FROM "
                        "spine.delivery_projections WHERE tenant_id=%s AND "
                        "notice_id=%s", (T, notice))
            return cur.fetchone()[0]

    def _served_end(self, cnotice):
        """A named human ends the confession through the served route."""
        r = self.client.post(f"/api/console/notices/{cnotice}/resolve",
                             json={"reason": "the confession's window ended"})
        self.assertEqual(r.status_code, 200, r.text)

    def _shape(self, cnotice):
        return [(c, s, a) for _d, c, s, a in self._legs(cnotice)]

    def _end_state(self, card, cnotice):
        """One person's end, read through the sweep's return, the record and
        the card's one law, in that order."""
        fold_staging(self.conn, tenant_id=T)
        swept = [(t["reason"], t["opened"]) for t in open_restore_reach_tasks(
            self.conn, tenant_id=T, notice_id=cnotice)]
        return {"swept": swept, "record": self._told(cnotice), "holds": [
            (h["reason"], h["people"]) for h in correction_holds(
                self.conn, tenant_id=T, card_id=card)[1]
            if h["notice_id"] == cnotice]}

    def _walked_only_by_a_name(self, card, cnotice, **seams):
        """F12's end, the one road W11 and W12 share. A real beat tasks the
        person under `outcome_unknown` and seals it; the card holds; the
        operators' read names the notice; a second sweep adds nothing; an
        anonymous resolve is refused; the served resolve releases them; a
        real beat returns the card, and no fresh task follows."""
        self._beat(**seams)
        tasks = self._open_tasks(cnotice)
        self.assertEqual(len(tasks), 1, "the machine stopped and no human was "
                         "asked (F12)")
        task = tasks[0]
        self.assertEqual([p["reason"] for p in self._staged(
            "restore_reach.opened", "task_id", task)], ["outcome_unknown"])
        tasked = {"told_first": False, "holding": {"last_inch_open": 1}}
        self.assertEqual(self._end_state(card, cnotice), {
            "swept": [("outcome_unknown", False)], "record": tasked,
            "holds": [("last_inch_open", 1)]})
        self.assertEqual(self._open_tasks(cnotice), [task])
        self.assertEqual(len(self._staged(
            "restore_reach.opened", "task_id", task)), 1,
            "a second sweep sealed a second opening")
        self.assertNotIn(card, worker._corrected(self.conn, tenant_id=T))
        r = self.client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200)
        self.assertIn(cnotice, r.text, "the operators' read lost the notice")
        # an anonymous resolve, both ways, moves nothing
        with self.assertRaises(ValueError):
            resolve_restore_reach_task(
                self.conn, tenant_id=T, task_id=task, resolver_ref="  ",
                reason="walked")
        self.client.cookies.clear()
        path = f"/api/console/escalations/{task}/resolve"
        self.assertEqual(self.client.post(path, json={
            "reason": "walked"}).status_code, 401)
        self.assertEqual(self._told(cnotice), tasked)
        self.assertEqual(self.client.post(
            "/api/console/session/login", json=self.SEAT).status_code, 200)
        r = self.client.post(path, json={
            "reason": "walked to the resident and read them the correction"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["resolved_by"], NAMED)
        self.assertEqual(self._end_state(card, cnotice), {
            "swept": [], "record": {"told_first": True, "holding": {}},
            "holds": []})
        self.assertEqual(self._open_tasks(cnotice), [])
        self._beat(**seams)
        self.assertEqual(self._tuple(card)[0], "resolved",
                         "the card did not return after the named walk")
        self.assertEqual(open_restore_reach_tasks(
            self.conn, tenant_id=T, notice_id=cnotice), [])

    def test_w11_a_send_LOST_then_ENDED_inside_the_window_reaches_a_NAME(self):
        """F12, the ambiguous road: nothing is seated past W7's two rows."""
        (u,) = self._people("lost-ended")
        lost = _phone(6)
        wire = Wire(lose={lost})
        card, _notice, cnotice, _m = self._reopened_confession(
            {u: (lost, None)})
        self._fly(cnotice, wire)
        self.assertEqual(self._shape(cnotice),
                         [("sms", "outcome_ambiguous", 1)])
        self._served_end(cnotice)
        since = self._since(cnotice)
        for later in (RECONCILIATION_WINDOW, 2 * RECONCILIATION_WINDOW):
            counts = reconcile_ambiguous(self.conn, tenant_id=T, adapter=wire,
                                         now=since + later)
            self.assertGreaterEqual(counts["ended"], 1, counts)
            self.assertEqual(counts["resent"], 0, counts)
        self.assertEqual(self._shape(cnotice),
                         [("sms", "outcome_ambiguous", 1)])
        self._walked_only_by_a_name(card, cnotice)

    def test_w11b_the_same_by_the_EXPIRY_sweepers_clock_through_a_real_beat(
            self):
        """The clock a human set runs out on the worker's own lifecycle
        organ, whose wall clock is the one thing injected here."""
        (u,) = self._people("lost-expired")
        lost = _phone(6)
        expiry = datetime.now(timezone.utc) + timedelta(hours=1)
        card, _notice, cnotice, _m = self._reopened_confession(
            {u: (lost, None)}, expiry=expiry)
        self._fly(cnotice, Wire(lose={lost}))

        class AfterTheExpiry(datetime):
            @classmethod
            def now(cls, tz=None):
                return expiry + timedelta(minutes=1)

        with mock.patch.object(worker, "datetime", AfterTheExpiry):
            out = self._beat(now=datetime.now(timezone.utc))
        self.assertEqual(out["lifecycle"], {"expired": 1})
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s", (T, cnotice))
            self.assertEqual(cur.fetchone()[0], "expired")
        self.assertEqual(self._shape(cnotice),
                         [("sms", "outcome_ambiguous", 1)])
        self._walked_only_by_a_name(card, cnotice)

    def test_w11b_a_row_SENDING_at_the_end_stays_in_motion_until_it_is_swept(
            self):
        """The worker dies at the wire, a restart activates the notice, a
        named human ends it. `sending` may still answer, so no task; swept
        to ambiguous after the end, the machine has stopped, so the task."""
        (u,) = self._people("sending-ended")
        phone = _phone(7)
        card, _notice, cnotice, _m = self._reopened_confession(
            {u: (phone, None)})

        class DiesAtTheWire(Wire):
            def send(self, *, endpoint, body, client_ref):
                raise RuntimeError("fixture: the worker died at the wire")

        with self.assertRaises(RuntimeError):
            self._fly(cnotice, DiesAtTheWire())
        self.assertEqual(self._shape(cnotice), [("sms", "sending", 1)])
        resume_send(self.conn, tenant_id=T, notice_id=cnotice, adapter=Wire())
        self._served_end(cnotice)
        self.assertEqual(self._shape(cnotice), [("sms", "sending", 1)])
        self.assertEqual(self._end_state(card, cnotice), {
            "swept": [],
            "record": {"told_first": False, "holding": {"unreached": 1}},
            "holds": [("unreached", 1)]})
        self.assertGreaterEqual(
            mark_ambiguous(self.conn, tenant_id=T, older_than_seconds=0), 1)
        self.assertEqual(self._shape(cnotice),
                         [("sms", "outcome_ambiguous", 1)])
        self._walked_only_by_a_name(card, cnotice)

    def test_w12_a_RESEND_requeued_then_ENDED_before_the_next_drive(self):
        """F12, the withdrawn road: past the window the reconcile re-queues
        the row and seals why, and a named human ends the confession before
        the next drive. The person had a send whose outcome nobody knows."""
        (u,) = self._people("requeued")
        lost = _phone(5)
        wire = Wire(lose={lost})
        card, _notice, cnotice, _m = self._reopened_confession(
            {u: (lost, None)})
        self._fly(cnotice, wire)
        counts = reconcile_ambiguous(
            self.conn, tenant_id=T, adapter=wire,
            now=self._since(cnotice) + RECONCILIATION_WINDOW)
        self.assertGreaterEqual(counts["resent"], 1, counts)
        self.assertEqual(self._shape(cnotice), [("sms", "queued", 1)])
        self._served_end(cnotice)
        self.assertEqual(self._shape(cnotice),
                         [("sms", "endpoint_suppressed", 1)])
        ((delivery, *_),) = self._legs(cnotice)
        self.assertEqual(len(self._staged(
            "delivery.resent_on_ambiguity", "delivery_id", delivery)), 1)
        good = Wire()
        self._walked_only_by_a_name(card, cnotice, adapter=good)
        self.assertEqual(self._shape(cnotice),
                         [("sms", "endpoint_suppressed", 1)],
                         "something was resent after the end")
        self.assertNotIn(lost, good.sent)

    def test_w12_a_thrown_FREEZE_holds_the_gap_across_beats(self):
        """The same road with the gap held open: under a freeze the resend
        stays queued beat after beat, and the end lands under it."""
        (u,) = self._people("frozen")
        lost = _phone(4)
        wire = Wire(lose={lost})
        card, _notice, cnotice, _m = self._reopened_confession(
            {u: (lost, None)})
        self._fly(cnotice, wire)
        since = self._since(cnotice)
        good = Wire()
        set_freeze(self.conn, actor_ref=NAMED, reason="held", frozen=True)
        try:
            counts = reconcile_ambiguous(self.conn, tenant_id=T, adapter=wire,
                                         now=since + RECONCILIATION_WINDOW)
            self.assertGreaterEqual(counts["resent"], 1, counts)
            self._beat(adapter=good)
            self.assertEqual(self._shape(cnotice), [("sms", "queued", 1)])
            self._served_end(cnotice)
            self._beat(adapter=good)
        finally:
            set_freeze(self.conn, actor_ref=NAMED, reason="lifted",
                       frozen=False)
        self.assertEqual(self._shape(cnotice),
                         [("sms", "endpoint_suppressed", 1)])
        self._walked_only_by_a_name(card, cnotice, adapter=good)
        self.assertEqual(self._shape(cnotice),
                         [("sms", "endpoint_suppressed", 1)],
                         "something was resent after the end")
        self.assertNotIn(lost, good.sent)

    def test_w12_the_word_is_keyed_on_the_SEAL_never_on_the_COUNT(self):
        """F13. `attempt_count` is bookkeeping a writer may reset (0130's
        named ceiling; `test_ac10_crash_replay` resets it the same way), so
        BOTH counts here are SEATED, one UPDATE each, on rows the real
        writers made: a sealed resend counted 0 keeps the word, and an
        unsealed withdrawal counted 2 earns none."""
        (u, v) = self._people("reset", "counted")
        lost = _phone(3)
        wire = Wire(lose={lost})
        card, _notice, sealed, _m = self._reopened_confession(
            {u: (lost, None)})
        self._fly(sealed, wire)
        reconcile_ambiguous(self.conn, tenant_id=T, adapter=wire,
                            now=self._since(sealed) + RECONCILIATION_WINDOW)
        self._served_end(sealed)
        _card, _n, _e, unsealed = self._a_confession({v: (_phone(3), None)})
        self._fly(unsealed, None)  # not a worker road: W15 says so
        resolve_notice(self.conn, tenant_id=T, notice_id=unsealed,
                       actor_ref=NAMED, reason="the confession's window ended")
        with self.conn.cursor() as cur:
            for notice, count in ((sealed, 0), (unsealed, 2)):
                cur.execute("UPDATE spine.delivery_projections SET "
                            "attempt_count = %s WHERE tenant_id=%s AND "
                            "notice_id=%s", (count, T, notice))
        self.assertEqual(self._end_state(card, sealed)["swept"],
                         [("outcome_unknown", True)])
        self.assertEqual(derive_unreached(self.conn, tenant_id=T,
                                          notice_id=unsealed), [])
        self.assertEqual(self._told(unsealed),
                         {"told_first": False, "holding": {"never_sent": 1}})

    def _an_email_leg_left_queued(self, cnotice, wire):
        """Crash schedule (i): the worker dies between the mint and the
        drive, and a restart with no email seam (`resume_send`, the worker's
        own gate) drives SMS through `wire` and leaves the email leg queued,
        attempt 0. The crash is the one thing injected."""
        class Died(Exception):
            pass

        with mock.patch.object(send_mod, "_drive_queued", side_effect=Died):
            with self.assertRaises(Died):
                self._fly(cnotice, Wire(), Mail())
        resume_send(self.conn, tenant_id=T, notice_id=cnotice, adapter=wire)

    def test_w13_a_WITHDRAWN_leg_beside_a_closed_one_is_not_live(self):
        """F12, I3 on an ordinary person: a leg withdrawn at attempt 0 has no
        word of its own and does not hold them; the other leg's word does."""
        for word, wire_of, state in (
                ("channel_failed", lambda p: Wire(refuse={p}), "failed"),
                ("outcome_unknown", lambda p: Wire(lose={p}),
                 "outcome_ambiguous")):
            with self.subTest(word=word):
                (u,) = self._people("mixed")
                phone = _phone(1)
                card, _notice, cnotice, _m = self._reopened_confession(
                    {u: (phone, "mixed-told-first@example.edu")})
                self._an_email_leg_left_queued(cnotice, wire_of(phone))
                self.assertEqual(self._shape(cnotice),
                                 [("email", "queued", 0), ("sms", state, 1)])
                self._served_end(cnotice)
                self.assertEqual(self._shape(cnotice),
                                 [("email", "endpoint_suppressed", 0),
                                  ("sms", state, 1)])
                self.assertEqual(self._end_state(card, cnotice), {
                    "swept": [(word, True)],
                    "record": {"told_first": False,
                               "holding": {"last_inch_open": 1}},
                    "holds": [("last_inch_open", 1)]})

    def test_w14_an_ORDINARY_person_waits_for_a_live_email_window(self):
        """F12, I3, R5's ordinary clock. The live half is real (our ESP's
        accept, stamped now); `accepted_at` fills once (0089), so the windows
        either side of the 60 minutes are SEATED, `test_restore_reach`'s
        means, on rows beside a real lost send."""
        (live,) = self._people("live-mail")
        phone = _phone(8)
        card, _notice, cnotice, _m = self._reopened_confession(
            {live: (phone, "live-told-first@example.edu")})
        self._fly(cnotice, Wire(lose={phone}), Mail())
        self.assertEqual(self._shape(cnotice), [("email", "dispatched", 1),
                                                ("sms", "outcome_ambiguous", 1)])
        self._served_end(cnotice)
        waiting = {"swept": [],
                   "record": {"told_first": False, "holding": {"unreached": 1}},
                   "holds": [("unreached", 1)]}
        self.assertEqual(self._end_state(card, cnotice), waiting)
        early, late = self._people("window-59", "window-61")
        card, _notice, two, _m = self._reopened_confession(
            {early: (_phone(8), None), late: (_phone(8), None)})
        self._fly(two, Wire(lose={_phone(8)}))
        with self.conn.cursor() as cur:
            for ref, ago in ((early, 59), (late, 61)):
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, state, accepted_at) "
                    "VALUES (%s,%s,%s,'email','dispatched',"
                    "now() - make_interval(mins => %s))", (T, two, ref, ago))
        self._served_end(two)
        open_restore_reach_tasks(self.conn, tenant_id=T, notice_id=two)
        self.assertEqual(self._task_reasons(two, {early: "59", late: "61"}),
                         {"61": "outcome_unknown"})

    def test_w14_a_HIGH_NEED_person_does_not_wait(self):
        """F12, I3, R5's high-need clock. SEATED whole, confession and legs:
        no road marks a confession's person high-need
        (`mint_correction_audience` leaves it False;
        `test_confession.py` pins that), so this is the rule's branch alone.
        Only the end, the sweep and the reads are the real writers'."""
        (h,) = self._people("high-need")
        self._member(h, sms=_phone(8))
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'active') RETURNING card_id::text", (T,))
            card = cur.fetchone()[0]
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx, status) VALUES (%s,%s,0,'served')",
                        (T, card))
            cur.execute("SELECT membership_id::text FROM spine.memberships "
                        "WHERE tenant_id=%s AND member_ref=%s", (T, h))
            traces = [{"reason_refs": [cur.fetchone()[0]], "high_need": True}]
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count, inclusion_traces, "
                "harm_correction) VALUES (%s,%s,'criteria/v1',%s,%s,'{}',1,"
                "%s,true) RETURNING snapshot_id::text",
                (T, card, RELEASE, b"\x00" * 32, json.dumps(traces)))
            artifact = json.dumps({"snapshot_id": cur.fetchone()[0]})
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) VALUES "
                "(%s,%s,%s,'sorry','\\x00'::bytea,%s::jsonb) "
                "RETURNING approval_id", (T, card, NAMED, artifact))
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
                "state, owner_ref, approval_id, expiry, harm_correction) "
                "VALUES (%s,%s,0,'notice_active','facilities-day',%s,"
                "now() + interval '2 days',true) RETURNING notice_id::text",
                (T, card, cur.fetchone()[0]))
            cnotice = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id,"
                " recipient_ref, channel, state, accepted_at) VALUES "
                "(%s,%s,%s,'sms','outcome_ambiguous',NULL),"
                "(%s,%s,%s,'email','dispatched',now())",
                (T, cnotice, h, T, cnotice, h))
        # still live: the ambiguous row is the reconcile's, for anyone
        self.assertEqual(derive_unreached(self.conn, tenant_id=T,
                                          notice_id=cnotice), [])
        resolve_notice(self.conn, tenant_id=T, notice_id=cnotice,
                       actor_ref=NAMED, reason="the confession's window ended")
        self.assertEqual(
            [(row["reason"], row["high_need"]) for row in derive_unreached(
                self.conn, tenant_id=T, notice_id=cnotice)],
            [("outcome_unknown", True)])
        open_restore_reach_tasks(self.conn, tenant_id=T, notice_id=cnotice)
        self.assertEqual(self._told(cnotice),
                         {"told_first": False,
                          "holding": {"last_inch_open": 1}})

    # ── W15 · the controls: equal at the unit's base and at its head ────
    def test_w15_an_ORDINARY_notices_lost_row_at_its_end_opens_outcome_unknown(
            self):
        """Updated by #872 (formerly pinned HR-2's confinement to confessions
        as `test_w15_an_ORDINARY_notices_lost_row_at_its_end_opens_nothing`):
        while the ordinary notice is live, the lost row opens nothing (the
        reconcile still owns it); once the notice ends, nothing will resend it
        and the person gets a last-inch task under ruling 131's
        `outcome_unknown`."""
        (p,) = self._people("ordinary-lost")
        phone = _phone(1)
        self._member(p, sms=phone)
        _card, notice = self._signed_notice()
        self._fly_ordinary(notice, Wire(lose={phone}))
        live_mine = [u for u in derive_unreached(
            self.conn, tenant_id=T, notice_id=notice)
            if u["member_ref"] == p]
        self.assertEqual(
            live_mine, [],
            "a live ordinary notice's unresent ambiguous row opened early")
        resolve_notice(self.conn, tenant_id=T, notice_id=notice,
                       actor_ref=NAMED, reason="the outage is over")
        reconcile_ambiguous(self.conn, tenant_id=T, adapter=Wire(lose={phone}),
                            now=self._since(notice) + RECONCILIATION_WINDOW)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.delivery_projections WHERE "
                        "tenant_id=%s AND notice_id=%s AND recipient_ref=%s",
                        (T, notice, p))
            self.assertEqual(cur.fetchall(), [("outcome_ambiguous",)])
        mine = [u for u in open_restore_reach_tasks(
            self.conn, tenant_id=T, notice_id=notice)
            if u["member_ref"] == p]
        self.assertEqual(
            [(u["reason"], u["high_need"], u["opened"]) for u in mine],
            [("outcome_unknown", False, True)],
            "an ended ordinary notice's lost row did not open outcome_unknown")

    def test_w15_a_LIVE_confessions_ambiguous_row_opens_nothing(self):
        """F14: inside its window, on a confession not ended, the reconcile
        still owns the row (W9's first half, on the sweep's read)."""
        (u,) = self._people("live-lost")
        phone = _phone(1)
        _card, _notice, _event, cnotice = self._a_confession({u: (phone, None)})
        self._fly(cnotice, Wire(lose={phone}))
        self.assertEqual(derive_unreached(self.conn, tenant_id=T,
                                          notice_id=cnotice), [])
        self.assertEqual(open_restore_reach_tasks(
            self.conn, tenant_id=T, notice_id=cnotice), [])
        self.assertEqual(self._told(cnotice),
                         {"told_first": False, "holding": {"unreached": 1}})
        # the row may not stay live: a later witness's reconcile counts it
        resolve_notice(self.conn, tenant_id=T, notice_id=cnotice,
                       actor_ref=NAMED, reason="the confession's window ended")

    def test_w15_one_task_one_seal_and_none_after_the_walk(self):
        """F14: a channel dead before the end, the old road. Second sweep:
        nothing new. After the resolve: no fresh task."""
        (u,) = self._people("one-task")
        phone = _phone(1)
        _card, _notice, _event, cnotice = self._a_confession({u: (phone, None)})
        self._fly(cnotice, Wire(refuse={phone}))
        resolve_notice(self.conn, tenant_id=T, notice_id=cnotice,
                       actor_ref=NAMED, reason="the confession's window ended")
        first = open_restore_reach_tasks(self.conn, tenant_id=T,
                                         notice_id=cnotice)
        self.assertEqual([(t["reason"], t["opened"]) for t in first],
                         [("channel_failed", True)])
        (task,) = self._open_tasks(cnotice)
        second = open_restore_reach_tasks(self.conn, tenant_id=T,
                                          notice_id=cnotice)
        self.assertEqual([t["opened"] for t in second], [False])
        self.assertEqual(self._open_tasks(cnotice), [task])
        self.assertEqual(len(self._staged("restore_reach.opened", "notice_id",
                                          cnotice)), 1)
        self._resolve(task)
        self.assertEqual(open_restore_reach_tasks(
            self.conn, tenant_id=T, notice_id=cnotice), [])
        self.assertEqual(self._open_tasks(cnotice), [])
        self.assertEqual(len(self._staged("restore_reach.opened", "notice_id",
                                          cnotice)), 1)

    def test_w15_a_person_with_NO_ATTEMPT_has_no_worker_road_to_an_end(self):
        """The measurement of who stays held. With the SMS seam present the
        worker's road stops here: the crash leaves every leg queued and the
        notice `dispatching`, an end refuses that state, and the next real
        beat drives the leg. Only `run_send` called with no SMS seam reaches
        the shape, and the worker's dispatch organ is gated on that seam, so
        it is no worker road: there, and on W1's seated leg, the shape stays
        what it was.
        (Corrected 2026-11-09, door 7332's B1: "the next real beat drives
        the leg" is true only while the confession's own expiry has not
        passed. Past it, `dispatch.py`'s expiry refusal meets every drive
        and no end leaves `dispatching`, so that person stays held with no
        task; root's question, not built here.)"""
        class Died(Exception):
            pass

        (p,) = self._people("no-attempt")
        phone = _phone(7)
        _card, _notice, _event, cnotice = self._a_confession({p: (phone, None)})
        with mock.patch.object(send_mod, "_drive_queued", side_effect=Died):
            with self.assertRaises(Died):
                self._fly(cnotice, Wire())
        self.assertEqual(self._shape(cnotice), [("sms", "queued", 0)])
        with self.assertRaises(ValueError):
            resolve_notice(self.conn, tenant_id=T, notice_id=cnotice,
                           actor_ref=NAMED, reason="ended")
        good = Wire()
        self._beat(adapter=good)
        self.assertEqual(self._shape(cnotice), [("sms", "gateway_accepted", 1)])
        self.assertEqual(self._told(cnotice),
                         {"told_first": True, "holding": {}})
        # not a worker road: no SMS seam at all
        (q,) = self._people("no-seam")
        card, _notice, direct, _m = self._reopened_confession(
            {q: (_phone(7), None)})
        self._beat()
        self.assertEqual(self._shape(direct), [],
                         "a beat with no SMS seam dispatched")
        self._fly(direct, None)
        self.assertEqual(self._shape(direct), [("sms", "queued", 0)])
        self._served_end(direct)
        self.assertEqual(self._shape(direct),
                         [("sms", "endpoint_suppressed", 0)])
        held = {"swept": [],
                "record": {"told_first": False, "holding": {"never_sent": 1}},
                "holds": [("never_sent", 1)]}
        self.assertEqual(self._end_state(card, direct), held)
        # W1's seat: no SMS endpoint, a seated queued email leg
        (s,) = self._people("seated")
        _card, _notice, _event, seated = self._a_confession({s: (None, None)})
        self._fly(seated, Wire())
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state) "
                "VALUES (%s,%s,%s,'email','queued')", (T, seated, s))
        resolve_notice(self.conn, tenant_id=T, notice_id=seated,
                       actor_ref=NAMED, reason="the confession's window ended")
        self.assertEqual(self._told(seated),
                         {"told_first": False, "holding": {"never_sent": 1}})
        self.assertEqual(
            [t["reason"] for t in open_restore_reach_tasks(
                self.conn, tenant_id=T, notice_id=seated)],
            ["endpoint_suppressed"],
            "their SMS leg's no_endpoint is the suppression that survives")

    # ── W16 · a release is scoped to THIS confession (F15) ──────────────
    def _closed(self, notice, refs):
        """A named human closes the tasks on `notice` of `refs`, and only
        theirs (the hall's whole audience had the guidance)."""
        open_restore_reach_tasks(self.conn, tenant_id=T, notice_id=notice)
        with self.conn.cursor() as cur:
            cur.execute("SELECT task_id::text FROM spine.restore_reach_tasks "
                        "WHERE tenant_id=%s AND notice_id=%s AND "
                        "member_ref = ANY(%s) AND resolved_at IS NULL",
                        (T, notice, refs))
            tasks = [t for (t,) in cur.fetchall()]
        self.assertEqual(len(tasks), len(refs))
        for task in tasks:
            self._resolve(task)

    def test_w16_a_walk_on_ANOTHER_notice_never_tells_them_first(self):
        """The guidance fails at the wire, the sweep tasks the person, a
        named human closes THAT task; the confession to them fails too."""
        (p,) = self._people("other-walk")
        phone = _phone(1)
        card, notice, cnotice, _m = self._reopened_confession(
            {p: (phone, None)}, ordinary=Wire(refuse={phone}))
        self._closed(notice, [p])
        self._fly(cnotice, Wire(refuse={phone}))
        self.assertEqual(self._told(cnotice),
                         {"told_first": False, "holding": {"unreached": 1}},
                         "another notice's walk released this confession")
        self._served_end(cnotice)
        self.assertEqual(self._end_state(card, cnotice), {
            "swept": [("channel_failed", True)],
            "record": {"told_first": False, "holding": {"last_inch_open": 1}},
            "holds": [("last_inch_open", 1)]})

    def test_w16_reached_and_walked_on_the_CORRECTED_notice_count_for_nothing(
            self):
        """One person reached on the guidance, one walked on it; the
        confession reaches neither."""
        p, q = self._people("reached-there", "walked-there")
        phone = _phone(1)
        card, notice, cnotice, _m = self._reopened_confession(
            {p: (phone, None), q: (None, None)})
        self._closed(notice, [q])
        self._fly(cnotice, Wire(refuse={phone}))
        self.assertEqual(self._told(cnotice),
                         {"told_first": False, "holding": {"unreached": 2}},
                         "another notice's reach or task released this "
                         "confession")
        self._served_end(cnotice)
        fold_staging(self.conn, tenant_id=T)
        self.assertEqual(
            [(h["reason"], h["people"]) for h in correction_holds(
                self.conn, tenant_id=T, card_id=card)[1]
             if h["notice_id"] == cnotice], [("unreached", 2)])
        self.assertEqual(sorted(
            t["reason"] for t in open_restore_reach_tasks(
                self.conn, tenant_id=T, notice_id=cnotice)),
            ["channel_failed", "endpoint_suppressed"])

    # ── W18-W21 · round 6: doors 7332 and 7333 (F16-F18) ────────────────
    def _held_as(self, card, cnotice):
        """`(reason, people)` the card's one law holds on `cnotice`."""
        fold_staging(self.conn, tenant_id=T)
        return [(h["reason"], h["people"]) for h in correction_holds(
            self.conn, tenant_id=T, card_id=card)[1]
            if h["notice_id"] == cnotice]

    def _nobody_tasked(self, card, cnotice, record, held):
        """F16, F17: the sweep derives nothing, opens nothing, and the
        record and the card's one law read what the machine still owes."""
        self.assertEqual(derive_unreached(self.conn, tenant_id=T,
                                          notice_id=cnotice), [],
                         "the sweep derived a person the machine still works")
        self.assertEqual(open_restore_reach_tasks(
            self.conn, tenant_id=T, notice_id=cnotice), [])
        self.assertEqual(self._open_tasks(cnotice), [],
                         "a person the machine still works was tasked")
        self.assertEqual(self._told(cnotice), record)
        self.assertEqual(self._held_as(card, cnotice), held)

    def test_w18_a_DISPATCHING_confession_inside_its_clock_is_not_ended(self):
        """F16, door 7333's B1 on its road q. Person one's text is lost in
        transport; the worker then dies while sending to person two. The
        notice remains in `dispatching`, its lost row sits inside the
        reconcile window, and its expiry is two days away. Both people are
        still the machine's work: no task opens, and once the window has
        passed the lost row goes back on the wire and is driven, still with
        no task. Only W7's two rows are seated; the window is the
        product's own constant."""
        a, b = self._people("a-lost", "b-dies")  # `_drive_queued`'s order
        lost, dies = _phone(6), _phone(7)

        class LosesThenDies(Wire):
            def send(self, *, endpoint, body, client_ref):
                if endpoint == lost:
                    raise SendAmbiguous("fixture: the transport died")
                raise RuntimeError("fixture: the worker died at the wire")

        card, _notice, cnotice, _m = self._reopened_confession(
            {a: (lost, None), b: (dies, None)})
        with self.assertRaises(RuntimeError):
            self._fly(cnotice, LosesThenDies())
        self.assertEqual(sorted(self._shape(cnotice)), [
            ("sms", "outcome_ambiguous", 1), ("sms", "sending", 1)])
        held = {"told_first": False, "holding": {"unreached": 2}}
        self._nobody_tasked(card, cnotice, held,
                            [("awaiting_confession", 2)])
        counts = reconcile_ambiguous(
            self.conn, tenant_id=T, adapter=Wire(lose={lost}),
            now=self._since(cnotice) + RECONCILIATION_WINDOW)
        self.assertGreaterEqual(counts["resent"], 1, counts)
        self.assertEqual(sorted((c, s) for c, s, _a in self._shape(cnotice)),
                         [("sms", "queued"), ("sms", "sending")],
                         "past the window the machine did not resend")
        self._nobody_tasked(card, cnotice, held,
                            [("awaiting_confession", 2)])
        good = Wire()
        resume_send(self.conn, tenant_id=T, notice_id=cnotice, adapter=good)
        self.assertEqual(good.sent, [lost], "the resend was not driven")
        self._carrier_delivers(cnotice)   # #512: the carrier reports it
        self._nobody_tasked(card, cnotice, {
            "told_first": False, "holding": {"unreached": 1}},
            [("awaiting_confession", 2)])
        # the confession may not stay in effect: a later witness's
        # campus-wide reconcile would count its `sending` row
        self._served_end(cnotice)

    def test_w19_a_FAILED_leg_beside_a_LIVE_ambiguous_one_is_not_stopped(
            self):
        """F17, door 7333's B2 on its road r: a confession in effect, an
        ordinary person, their SMS refused (`failed`, closed) and their
        email lost inside its window. The ended-confession arm's stopped
        leg is not true of a live notice: R5's ordinary clock waits on the
        email, nobody is tasked, and past the window the email is resent.
        Nothing is seated past W7's two rows. (The ordinary-notice half
        door 7333 names, a failed SMS beside a leg a named human's end
        withdrew, is by reading: an end makes that notice not live.)"""
        (u,) = self._people("live-failed-and-lost")
        phone = _phone(3)

        class LostMail(Mail):
            def send(self, *, endpoint, subject, body, client_ref):
                raise SendAmbiguous("fixture: the transport died")

        card, _notice, cnotice, _m = self._reopened_confession(
            {u: (phone, "live-told-first@example.edu")})
        self._fly(cnotice, Wire(refuse={phone}), LostMail())
        self.assertEqual(self._shape(cnotice), [
            ("email", "outcome_ambiguous", 1), ("sms", "failed", 1)])
        held = {"told_first": False, "holding": {"unreached": 1}}
        self._nobody_tasked(card, cnotice, held,
                            [("awaiting_confession", 1)])
        mail = Mail()
        counts = reconcile_ambiguous(
            self.conn, tenant_id=T, adapter=Wire(), email_adapter=mail,
            now=self._since(cnotice) + RECONCILIATION_WINDOW)
        self.assertGreaterEqual(counts["resent"], 1, counts)
        self.assertEqual(self._shape(cnotice)[1], ("sms", "failed", 1))
        self.assertEqual(self._shape(cnotice)[0][:2], ("email", "queued"),
                         "past the window the machine did not resend")
        self._nobody_tasked(card, cnotice, held,
                            [("awaiting_confession", 1)])
        self._served_end(cnotice)

    def _rail(self, notice):
        """How many rail items (`spine.outbox` rows) name `notice`."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.outbox WHERE "
                        "tenant_id=%s AND payload_ref->>'notice_id'=%s",
                        (T, notice))
            return cur.fetchone()[0]

    def _recalled(self, cnotice, armed=True):
        """A named human recalls an armed, unflown confession through the
        served route (`withdraw_approved`); its rail item stays. With
        `armed` false the confession is a stranded one: it reads
        `withdrawn` and has no rail item."""
        r = self.client.post(f"/api/console/notices/{cnotice}/withdraw",
                             json={"reason": "recalled before it flew"})
        self.assertEqual(r.status_code, 200, r.text)
        if armed:
            self._armed(cnotice)
        else:
            self.assertEqual((r.json()["state"], self._rail(cnotice)),
                             ("withdrawn", 0))
        fold_staging(self.conn, tenant_id=T)

    def _confessed_again(self, card, cnotice, phone, served=False):
        """F18's end: the same correction confessed again flies once on a
        real beat, a named human ends it, and the card returns. `wire`
        counts every SMS a beat sends, so the recalled notice's rail item,
        driven by those beats, is counted too. With `served`, the witnessed
        operator confesses it again through the served confession route."""
        wire = Wire()
        self._beat(adapter=wire)
        self.assertEqual(self._legs(cnotice), [],
                         "the recalled confession was dispatched")
        self.assertNotIn(phone, wire.sent)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='correction.issued'", (T, card))
            (event,) = [e for (e,) in cur.fetchall()]
        self.assertEqual(self._held_as(card, cnotice),
                         [("awaiting_confession", 1)])
        if served:
            r = self.client.post(f"/api/console/cards/{card}/confessions",
                                 json={"correction_event_id": event,
                                       "expiry": EXPIRY.isoformat()})
            self.assertEqual(r.status_code, 200, r.text)
            again = str(r.json()["notice_id"])
        else:
            again = self._confess(card, event)
        self.assertNotEqual(again, cnotice)
        self._beat(adapter=wire)
        self.assertEqual(self._shape(again), [("sms", "gateway_accepted", 1)])
        self.assertEqual(self._legs(cnotice), [])
        self._served_end(again)
        self.assertEqual(self._told(again), {"told_first": True,
                                             "holding": {}})
        fold_staging(self.conn, tenant_id=T)
        self.assertEqual(correction_holds(self.conn, tenant_id=T,
                                          card_id=card)[1], [])
        self._beat(adapter=wire)
        self.assertEqual(self._tuple(card)[0], "resolved",
                         "the card did not return after the confession")
        self.assertEqual(wire.sent.count(phone), 1,
                         "the harmed person was not told exactly once")

    def test_w20_a_RECALLED_confession_does_not_hold_its_correction(self):
        """The prior is `withdrawn` and armed. On W7's road a named human
        recalls the armed, unflown confession through the served withdraw,
        and its rail item stays; a real beat dispatches nothing for it and
        the correction holds `awaiting_confession`; the same correction is
        confessed again by a direct call, flies once on a real beat, a
        named human ends it through the served route, it reads told first,
        the card's one law holds nothing, and a real beat returns the card."""
        (u,) = self._people("recalled")
        phone = _phone(0)
        card, _notice, cnotice, _m = self._reopened_confession(
            {u: (phone, None)})
        self._recalled(cnotice)
        self._confessed_again(card, cnotice, phone)

    def test_w20b_a_confession_PAST_ITS_CLOCK_unflown_is_recalled_too(self):
        """The prior is `withdrawn` and armed, and its expiry passed before
        any send. On W7's road the confession is authorized with an expiry
        45 seconds from the call, waited out against Postgres' `now()` (the
        clock `dispatch.py`'s fence compares); a real beat sends nothing for
        it and it stays `approved`. A named human recalls it through the
        served withdraw, its rail item staying, and the rest is W20's road:
        the same correction, confessed again by a direct call with a later
        expiry, flies once, ends, reads told first, and the card returns."""
        (u,) = self._people("recalled-late")
        phone = _phone(0)
        card, _notice, cnotice, _m = self._reopened_confession(
            {u: (phone, None)}, expiry=timedelta(seconds=45))
        with self.conn.cursor() as cur:
            cur.execute("SELECT expiry FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s", (T, cnotice))
            (expiry,) = cur.fetchone()
            while True:
                cur.execute("SELECT now() > %s", (expiry,))
                if cur.fetchone()[0]:
                    break
                time.sleep(2)
        wire = Wire()
        self._beat(adapter=wire)
        self.assertEqual((self._legs(cnotice), wire.sent), ([], []),
                         "a confession past its own clock flew")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s", (T, cnotice))
            self.assertEqual(cur.fetchone()[0], "approved")
        self._recalled(cnotice)
        self._confessed_again(card, cnotice, phone)

    def test_w20c_an_UNARMED_recalled_orphan_does_not_hold_its_correction(
            self):
        """The prior is `withdrawn` and unarmed. The confession's arming
        breaks after its approval (`_stranded`), leaving it `approved` with
        no expiry, no rail item and no delivery row. A named human recalls
        it through the served withdraw; a real beat dispatches nothing for
        it and the correction holds `awaiting_confession`; the witnessed
        operator confesses the same correction again through the served
        confession route (200, a new notice); a real beat flies it once, a
        named human ends it through the served route, it reads told first,
        the card's one law holds nothing, and a real beat returns the card."""
        (u,) = self._people("orphan-recalled")
        phone = _phone(0)
        card, _notice, orphan, _m = self._reopened_confession(
            {u: (phone, None)}, strand=True)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, expiry FROM spine.notices WHERE "
                        "tenant_id=%s AND notice_id=%s", (T, orphan))
            self.assertEqual(cur.fetchone(), ("approved", None),
                             "the broken arming did not leave the strand")
        self.assertEqual((self._rail(orphan), self._legs(orphan)), (0, []),
                         "the stranded confession was armed or flown")
        self._recalled(orphan, armed=False)
        self._confessed_again(card, orphan, phone, served=True)

    def test_w21_every_REAL_prior_arm_still_refuses_the_same_correction(
            self):
        """The prior is armed, on one notice in three states in turn:
        `dispatching`, `notice_active` (a restart drives it) and
        `notice_resolved` (a named human's `resolve_notice`). In each state a
        second arming of the same correction by a direct call is refused
        with its own words, naming the prior and its state; the phone has
        the one text the restart sent."""
        class Died(Exception):
            pass

        (p,) = self._people("armed-prior")
        phone = _phone(5)  # W1 STOPs `_phone(2)`; the count below needs a send
        card, _notice, event, cnotice = self._a_confession({p: (phone, None)})
        with mock.patch.object(send_mod, "_drive_queued", side_effect=Died):
            with self.assertRaises(Died):
                self._fly(cnotice, Wire())
        good = Wire()
        for state, step in (
                ("dispatching", lambda: None),
                ("notice_active", lambda: resume_send(
                    self.conn, tenant_id=T, notice_id=cnotice, adapter=good)),
                ("notice_resolved", lambda: resolve_notice(
                    self.conn, tenant_id=T, notice_id=cnotice,
                    actor_ref=NAMED, reason="the confession's window ended"))):
            with self.subTest(state=state):
                step()
                with self.conn.cursor() as cur:
                    cur.execute("SELECT state FROM spine.notices WHERE "
                                "tenant_id=%s AND notice_id=%s", (T, cnotice))
                    self.assertEqual(cur.fetchone()[0], state)
                with self.assertRaises(ValueError) as caught:
                    self._confess(card, event)
                said = str(caught.exception)
                self.assertIn("ALREADY been confessed", said)
                self.assertIn(f"{cnotice} ({state})", said)
        self.assertEqual(good.sent, [phone])

    def test_w21b_an_EXPIRED_prior_still_refuses_the_same_correction(self):
        """The prior is `expired` and armed. On W7's road (the guidance has
        flown on its own seam and ended), the confession flies on the real
        send path and is `notice_active`; a named human's `expire_notice`
        ends it (the end the expiry sweeper also takes). A second arming of
        the same correction by a direct call is refused with its own words,
        naming the prior and `expired`, and leaves one notice carrying the
        correction; a real beat after it sends nothing more. A first real
        beat, on a wire of its own, comes before the road."""
        # a real beat on its own wire first sends what earlier witnesses
        # left unsent (a beat arms and flies a card's approved guidance to
        # its members, who share these fictional numbers), so `wire` counts
        # this road alone
        self._beat(adapter=Wire())
        (p,) = self._people("expired-prior")
        phone = _phone(5)  # W1 STOPs `_phone(2)`; the count below needs a send
        card, _notice, cnotice, _m = self._reopened_confession(
            {p: (phone, None)})
        with self.conn.cursor() as cur:
            cur.execute("SELECT correction_event_id::text FROM spine.notices "
                        "WHERE tenant_id=%s AND notice_id=%s", (T, cnotice))
            (event,) = cur.fetchone()

        def state():
            with self.conn.cursor() as cur:
                cur.execute("SELECT state FROM spine.notices WHERE "
                            "tenant_id=%s AND notice_id=%s", (T, cnotice))
                return cur.fetchone()[0]

        wire = Wire()
        self._fly(cnotice, wire)
        self.assertEqual((state(), self._shape(cnotice)),
                         ("notice_active", [("sms", "gateway_accepted", 1)]))
        expire_notice(self.conn, tenant_id=T, notice_id=cnotice,
                      actor_ref=NAMED, reason="the confession's window ended")
        self.assertEqual(state(), "expired")
        with self.assertRaises(ValueError) as caught:
            self._confess(card, event)
        said = str(caught.exception)
        self.assertIn("ALREADY been confessed", said)
        self.assertIn(f"{cnotice} (expired)", said)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "correction_event_id=%s", (T, card, event))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the refused arming left a second confession")
        self._beat(adapter=wire)
        self.assertEqual(wire.sent.count(phone), 1,
                         "the harmed person was told twice")

    def test_w21c_a_CLAIMED_prior_still_refuses_the_same_correction(self):
        """The prior is `approved` and armed, its rail item `claimed`. On
        W7's road the confession is armed, and `dispatch.claim_for_send`
        (the first step of `run_send`) takes its rail item. A second arming
        of the same correction by a direct call is refused with its own
        words, naming the prior and `approved`, and leaves one notice
        carrying the correction. `dispatch._release` (the fence's
        fail-closed return to `pending`) gives the item back, a real beat
        flies the confession once, and a second real beat sends nothing
        more: the beats' wire carries one text to the phone. A first real
        beat, on a wire of its own, comes before the road. Seated: W7's two
        rows and the guidance's rail item."""
        self._beat(adapter=Wire())
        (p,) = self._people("claimed-prior")
        phone = _phone(6)
        card, _notice, cnotice, _m = self._reopened_confession(
            {p: (phone, None)})
        with self.conn.cursor() as cur:
            cur.execute("SELECT correction_event_id::text FROM spine.notices "
                        "WHERE tenant_id=%s AND notice_id=%s", (T, cnotice))
            (event,) = cur.fetchone()
        outbox = self._armed(cnotice)
        claim_for_send(self.conn, tenant_id=T, outbox_id=outbox,
                       claimant="hr2-claimed", lease_seconds=60)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s", (T, cnotice))
            notice_state = cur.fetchone()[0]
            cur.execute("SELECT state FROM spine.outbox WHERE tenant_id=%s "
                        "AND outbox_id=%s", (T, outbox))
            self.assertEqual((notice_state, cur.fetchone()[0]),
                             ("approved", "claimed"))
        with self.assertRaises(ValueError) as caught:
            self._confess(card, event)
        said = str(caught.exception)
        self.assertIn("ALREADY been confessed", said)
        self.assertIn(f"{cnotice} (approved)", said)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "correction_event_id=%s", (T, card, event))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the refused arming left a second confession")
        _release(self.conn, T, outbox, "hr2-claimed")
        wire = Wire()
        self._beat(adapter=wire)
        self.assertEqual(self._shape(cnotice),
                         [("sms", "gateway_accepted", 1)])
        self._beat(adapter=wire)
        self.assertEqual(wire.sent.count(phone), 1,
                         "the harmed person was not told exactly once")

    def test_w21d_an_EXECUTED_prior_still_refuses_the_same_correction(self):
        """The prior is `approved` and armed, its rail item `executed`:
        `dispatch.claim_for_send` + `dispatch.proceed_to_wire` have moved the
        rail item to `executed` while the notice stays `approved` (since
        `run_send` now commits `outbox -> executed` and `notices ->
        dispatching` atomically in one transaction). A second arming of the
        same correction by a direct call is refused with its own words, naming
        the prior and `approved`, and leaves one notice carrying the
        correction; a real beat on the stranded `('approved', 'executed')`
        item sends nothing. Recalling the unflown prior and confessing the
        same correction again then delivers one text to the harmed phone
        across two real beats (exactly once). A first real beat, on a wire of
        its own, comes before the road. Seated: W7's two rows and the
        guidance's rail item."""
        from packages.spine.notify.dispatch import proceed_to_wire
        self._beat(adapter=Wire())
        (p,) = self._people("executed-prior")
        phone = _phone(6)
        card, _notice, cnotice, _m = self._reopened_confession(
            {p: (phone, None)})
        with self.conn.cursor() as cur:
            cur.execute("SELECT correction_event_id::text FROM spine.notices "
                        "WHERE tenant_id=%s AND notice_id=%s", (T, cnotice))
            (event,) = cur.fetchone()
        outbox = self._armed(cnotice)
        claim_for_send(self.conn, tenant_id=T, outbox_id=outbox,
                       claimant="hr2-executed", lease_seconds=60)
        proceed_to_wire(self.conn, tenant_id=T, outbox_id=outbox,
                        claimant="hr2-executed")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE "
                        "tenant_id=%s AND outbox_id=%s", (T, outbox))
            item = cur.fetchone()[0]
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "tenant_id=%s AND notice_id=%s", (T, cnotice))
            self.assertEqual((cur.fetchone()[0], item),
                             ("approved", "executed"))
            cur.execute("SET statement_timeout = '60s'")
        try:
            with self.assertRaises(ValueError) as caught:
                self._confess(card, event)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SET statement_timeout = 0")
        said = str(caught.exception)
        self.assertIn("ALREADY been confessed", said)
        self.assertIn(f"{cnotice} (approved)", said)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "correction_event_id=%s", (T, card, event))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the refused arming left a second confession")
        wire = Wire()
        self._beat(adapter=wire)
        self.assertEqual((self._notice_and_item(cnotice),
                          self._legs(cnotice), wire.sent),
                         (("approved", "executed"), [], []))
        self._recalled(cnotice)
        again = self._admitted(card, cnotice, event)
        self._told_once(cnotice, again, phone, wire)

    def test_w21e_the_refusal_lists_each_prior_with_its_STATE_and_arming(
            self):
        """The prior is `notice_active` and armed. On W7's road the
        confession flies on the real send path. A second arming of the same
        correction by a direct call is refused with its own words, and the
        refusal's list of every notice carrying the correction names the
        prior as `{notice} (state=notice_active, armed=True)`; one notice
        carries the correction, and a real beat after it sends nothing more:
        the wire carries one text to the phone. A first real beat, on a wire
        of its own, comes before the road."""
        self._beat(adapter=Wire())
        (p,) = self._people("listed-prior")
        phone = _phone(6)
        card, _notice, cnotice, _m = self._reopened_confession(
            {p: (phone, None)})
        with self.conn.cursor() as cur:
            cur.execute("SELECT correction_event_id::text FROM spine.notices "
                        "WHERE tenant_id=%s AND notice_id=%s", (T, cnotice))
            (event,) = cur.fetchone()
        wire = Wire()
        self._fly(cnotice, wire)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s", (T, cnotice))
            self.assertEqual(cur.fetchone()[0], "notice_active")
        with self.assertRaises(ValueError) as caught:
            self._confess(card, event)
        said = str(caught.exception)
        self.assertIn("ALREADY been confessed", said)
        self.assertIn(f"{cnotice} (state=notice_active, armed=True)", said)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "correction_event_id=%s", (T, card, event))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the refused arming left a second confession")
        self._beat(adapter=wire)
        self.assertEqual(wire.sent.count(phone), 1,
                         "the harmed person was not told exactly once")

    def _recall_road(self, tag):
        """A first real beat on a wire of its own, then W7's road to an
        armed, unflown confession for one harmed person on `_phone(9)`.
        Returns (card, the confession, its correction event, the phone)."""
        self._beat(adapter=Wire())
        (p,) = self._people(tag)
        phone = _phone(9)
        card, _notice, cnotice, _m = self._reopened_confession(
            {p: (phone, None)})
        with self.conn.cursor() as cur:
            cur.execute("SELECT correction_event_id::text FROM spine.notices "
                        "WHERE tenant_id=%s AND notice_id=%s", (T, cnotice))
            (event,) = cur.fetchone()
        return card, cnotice, event, phone

    def _notice_and_item(self, cnotice):
        """`(notice state, rail item state)` of `cnotice` and its one item."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT n.state, o.state FROM spine.notices n JOIN "
                        "spine.outbox o ON o.tenant_id=n.tenant_id AND "
                        "o.payload_ref->>'notice_id'=n.notice_id::text "
                        "WHERE n.tenant_id=%s AND o.tenant_id=%s AND "
                        "n.notice_id=%s", (T, T, cnotice))
            return cur.fetchone()

    def _admitted(self, card, cnotice, event):
        """The same correction confessed again by a direct call: admitted,
        a new notice, and two notices carry the correction."""
        try:
            again = self._confess(card, event)
        except ValueError as exc:
            self.fail(f"the recalled prior walled its correction: {exc}")
        self.assertNotEqual(again, cnotice)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "correction_event_id=%s", (T, card, event))
            self.assertEqual(cur.fetchone()[0], 2)
        return again

    def _told_once(self, cnotice, again, phone, wire):
        """Two real beats on `wire`: `again` flies once, the recalled
        `cnotice` carries nothing, and the phone has one text."""
        self._beat(adapter=wire)
        self.assertEqual(self._shape(again), [("sms", "gateway_accepted", 1)])
        self._beat(adapter=wire)
        self.assertEqual(self._legs(cnotice), [],
                         "the recalled confession carried words")
        self.assertEqual(wire.sent.count(phone), 1,
                         "the harmed person was not told exactly once")

    def test_w21f_a_RECALLED_prior_with_a_PENDING_item_admits_the_correction(
            self):
        """The prior is `withdrawn`, its rail item `pending`. On W7's road
        the confession is armed, and a named human recalls it through the
        served withdraw before any beat. The same correction is confessed
        again by a direct call: admitted, a new notice. Two real beats fly
        the new notice once; the recalled one carries nothing, its item
        ends `dead_letter`, and the wire carries one text to the phone. A
        first real beat, on a wire of its own, comes before the road.
        Seated: W7's two rows and the guidance's rail item."""
        card, cnotice, event, phone = self._recall_road("recalled-pending")
        self._recalled(cnotice)
        self.assertEqual(self._notice_and_item(cnotice),
                         ("withdrawn", "pending"))
        again = self._admitted(card, cnotice, event)
        self._told_once(cnotice, again, phone, Wire())
        self.assertEqual(self._notice_and_item(cnotice),
                         ("withdrawn", "dead_letter"))

    def test_w21g_a_RECALLED_prior_with_a_CLAIMED_item_admits_the_correction(
            self):
        """The prior is `withdrawn`, its rail item `claimed`. On W7's road
        the confession is armed, `dispatch.claim_for_send` takes its rail
        item, and a named human recalls it through the served withdraw.
        The same correction is confessed again by a direct call: admitted,
        a new notice. The claimant's own `dispatch.proceed_to_wire` then
        fails closed (`EpochStale`): the item is `pending` again and the
        recalled confession carries nothing. Two real beats fly the new
        notice once; the recalled one carries nothing, its item ends
        `dead_letter`, and the wire carries one text to the phone. A first
        real beat, on a wire of its own, comes before the road. Seated:
        W7's two rows and the guidance's rail item."""
        from packages.spine.notify.dispatch import EpochStale, proceed_to_wire
        card, cnotice, event, phone = self._recall_road("recalled-claimed")
        outbox = self._armed(cnotice)
        claim_for_send(self.conn, tenant_id=T, outbox_id=outbox,
                       claimant="hr2-recalled-claim", lease_seconds=60)
        self._recalled(cnotice)
        self.assertEqual(self._notice_and_item(cnotice),
                         ("withdrawn", "claimed"))
        again = self._admitted(card, cnotice, event)
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T, outbox_id=outbox,
                            claimant="hr2-recalled-claim")
        self.assertEqual((self._notice_and_item(cnotice),
                          self._legs(cnotice)),
                         (("withdrawn", "pending"), []))
        self._told_once(cnotice, again, phone, Wire())
        self.assertEqual(self._notice_and_item(cnotice),
                         ("withdrawn", "dead_letter"))

    def test_w21h_a_RECALLED_prior_with_an_EXECUTED_item_admits_the_correction(
            self):
        """The prior is `withdrawn`, its rail item `executed`: direct
        `dispatch.claim_for_send` + `dispatch.proceed_to_wire` moved the rail
        item to `executed` while the notice stayed `approved`, reproducing
        `send.py`'s crash schedule (ii) prior state (which atomic `run_send`
        no longer produces). The notice stays `approved`, its item `executed`,
        and nothing is sent. A named human recalls it through the served
        withdraw, and after a real beat the item still reads `executed`. The
        same correction is confessed again by a direct call: admitted, a new
        notice. Two real beats fly the new notice once; the recalled one
        carries nothing, and the wire carries one text to the phone. A first
        real beat, on a wire of its own, comes before the road. Seated: W7's
        two rows and the guidance's rail item."""
        from packages.spine.notify.dispatch import proceed_to_wire
        card, cnotice, event, phone = self._recall_road("recalled-executed")
        outbox = self._armed(cnotice)
        claim_for_send(self.conn, tenant_id=T, outbox_id=outbox,
                       claimant="hr2-dies", lease_seconds=60)
        proceed_to_wire(self.conn, tenant_id=T, outbox_id=outbox,
                        claimant="hr2-dies")
        wire = Wire()
        self.assertEqual((self._notice_and_item(cnotice),
                          self._legs(cnotice), wire.sent),
                         (("approved", "executed"), [], []))
        self._recalled(cnotice)
        self._beat(adapter=wire)
        self.assertEqual(self._notice_and_item(cnotice),
                         ("withdrawn", "executed"))
        again = self._admitted(card, cnotice, event)
        self._told_once(cnotice, again, phone, wire)


class TheFenceRuleAlone(unittest.TestCase):
    """W10 (no database): F6's unknown-route rule on its own. A public
    route that carries nothing on the day it is added (an NP-1 page, say)
    gives the leak check nothing to find, so this rule alone catches it."""

    def test_w10_the_rule_names_an_UNCLASSIFIED_public_route_and_only_it(
            self):
        from fastapi import Depends, FastAPI

        from packages.spine.api.app import app as served_app
        from packages.spine.api.session import require_operator
        known = ConfessionToldFirst.PUBLIC
        app = FastAPI()

        @app.get("/hr2-planted-page")
        def planted():
            return {}

        @app.get("/hr2-planted-gated")
        def planted_gated(operator=Depends(require_operator)):
            return {}

        table = _route_table(app)
        self.assertIn(("GET /hr2-planted-page", False), table)
        self.assertIn(("GET /hr2-planted-gated", True), table)
        public = [k for k, gated in table if not gated]
        self.assertEqual(_unclassified(public, known),
                         ["GET /hr2-planted-page"],
                         "the unknown-route rule missed an unclassified "
                         "public route (F6)")
        # the served app, through the same walk and the same rule
        served = [k for k, gated in _route_table(served_app) if not gated]
        self.assertTrue(served)
        self.assertEqual(_unclassified(served, known), [])

    def test_w17_only_REQUIRE_OPERATOR_gates_however_deep_it_sits(self):
        """F6's other half. A route behind any other dependency is PUBLIC
        and named unclassified; a nested `require_operator` and a
        router-level guard read gated, by the same walk."""
        from fastapi import APIRouter, Depends, FastAPI

        from packages.spine.api.session import require_operator

        def some_other_guard():
            return None

        def a_guard_over_the_operator(operator=Depends(require_operator)):
            return operator

        app = FastAPI()

        @app.get("/hr2-other-guard")
        def other_guard(guard=Depends(some_other_guard)):
            return {}

        @app.get("/hr2-nested-guard")
        def nested_guard(guard=Depends(a_guard_over_the_operator)):
            return {}

        router = APIRouter(dependencies=[Depends(require_operator)])

        @router.get("/hr2-router-guard")
        def router_guard():
            return {}

        app.include_router(router)
        table = _route_table(app)
        self.assertIn(("GET /hr2-other-guard", False), table)
        self.assertIn(("GET /hr2-nested-guard", True), table)
        self.assertIn(("GET /hr2-router-guard", True), table)
        public = [k for k, gated in table if not gated]
        self.assertIn("GET /hr2-other-guard", _unclassified(
            public, ConfessionToldFirst.PUBLIC),
            "a route behind another guard escaped the unknown-route rule (F6)")


if __name__ == "__main__":
    unittest.main()
