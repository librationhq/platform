"""#868 — A WITHDRAWN FALLBACK NEVER LEAVES AN UNREACHED PERSON WITHOUT HER
FOLLOW-UP.

An ordinary person is tasked only when every one of her channels has closed
(`notify/restore_reach.py`, ruling R5). Her staggered email, still held when a
named human resolves the notice (or its own clock ends it), is withdrawn by
that end (`lifecycle.py`, "notice resolved: never sent"). That withdrawn leg is
neither closed nor live, and until #868 it held her clock open for ever: her
SMS failed, nothing would ever send her email, and no human was asked to reach
her. A high-need person in the same shape is tasked (earliest lapse), and so is
an ordinary person who had only the SMS. #868 gives her that same protection
and nothing more: on ANY ended notice, a leg withdrawn by the end stops holding
an ordinary person's clock open. It does not make anyone reached, and it does
not open a task for a person who has no closed channel.

Every act is a public entry: a signed-in seat approves and resolves through the
console's routes; `worker.beat` sends through the fake wire and sweeps; the
signed escalations read is what a stranger checks. The draft itself is the
fixture (`assess_and_draft`, the machine's own drafting step), as in
`test_send_clock`. Two shapes no product door can make on this tree are seated
directly and say so: an SMS row at `dispatched` (the accept rung after #512)
beside a held email, and a failed SMS beside an email withheld `opted_out`.

The failure modes these witness are `FAILURE-MODES` of #868's design: M1 the
ordinary person left untasked; M2 a person with nothing attempted tasked; M3 a
person shown reached tasked; M4 a person tasked twice; M5 a notice that sent
nothing tasks anyone; M6 a leg withdrawn for another reason (a suppression, an
opt-out) read as the end's withdrawal; M7 the high-need path moved.
The confession's own ended-and-unknown rule is `test_confession_told_first`'s.

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import SendRefused, record_dlr  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "withdrawn-fallback/v1"
NOW = datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc)
SEAT, PW = "dean-rivera", "meridian-sandbox"   # 0092's seeded fictional seat
OWNER = "ops-lead"


class Phones:
    """The SMS seam's fake: no provider, no network. Refuses the numbers it
    is told to, as a carrier refusing at the wire does."""

    wire = "fake"

    def __init__(self, refuse=()):
        self.refuse, self.sent = set(refuse), []

    def send(self, *, endpoint, body, client_ref):
        if endpoint in self.refuse:
            raise SendRefused("the carrier refused this number")
        self.sent.append(endpoint)
        return f"SM-wf-{client_ref[:8]}"


class Mail:
    """The email seam's fake: it records and accepts."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"EM-wf-{client_ref[:8]}"


def _letters():
    """An id fragment with no digits: a digit run is phone-shaped, and 0111's
    guard refuses a graph node id that could reach a person."""
    return uuid.uuid4().hex[:8].translate(str.maketrans("0123456789",
                                                        "ghijklmnop"))


class WithdrawnFallback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (#868)',"
                "'2026-11-24','the withdrawn-fallback campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"wf"}'))
        cls._phone = iter(range(100, 200))

    # ── fixture ──────────────────────────────────────────────────────
    def _number(self):
        return f"+1201555{next(self._phone):04d}"

    def _person(self, cur, ref, space, *, high_need=False, email=True):
        """A resident of `space` with an SMS (and, by default, an email)
        contact. High-need is §5.5's declared class: a standing declared
        dependency on the space (R6 flag 6)."""
        if high_need:
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T1, ref, space, NOW - timedelta(days=5)))
        else:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                "'sis.housing',%s,%s)",
                (T1, ref, space, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
        phone = self._number()
        contacts = [("sms", phone)]
        if email:
            contacts.append(("email", f"{ref}@example.edu"))
        for channel, endpoint in contacts:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,%s,%s,'sis.contacts',%s,%s)",
                (T1, ref, channel, endpoint, NOW - timedelta(hours=1), NOW))
        return phone

    def _drafted(self, urgency, people):
        """A card and its drafted notice for one hall whose residents are
        `people` (`{ref: {"high_need": bool, "email": bool}}`). Returns the
        notice id and each person's phone."""
        tag = _letters()
        space = f"space-wf-{tag}"
        phones = {}
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, self.ontology, space, f"Fallback Hall {tag}"))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for ref, how in people.items():
                phones[ref] = self._person(cur, ref, space, **how)
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref=OWNER,
                                   now=NOW, urgency=urgency)
        self.assertEqual(drafted["recipient_count"], len(people), drafted)
        return drafted["notice_id"], phones

    def _sign_in(self):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _approve(self, notice):
        self._sign_in()
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text FROM spine.notices "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
            (card,) = cur.fetchone()
        digest = next(
            n["rendering_hash"]
            for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == str(notice)
        )
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the outage affects this hall",
                                   "rendering_hash": digest})
        self.assertEqual(r.status_code, 200, r.text)

    def _resolve(self, notice):
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/resolve",
                             json={"reason": "the power is back on"})
        self.assertEqual(r.status_code, 200, r.text)

    def _beat(self, phones=None, **kw):
        out = worker.beat(self.conn, tenant_id=T1, adapter=phones or Phones(),
                          email_adapter=Mail(), now=NOW, **kw)
        for organ in ("lifecycle", "dispatch", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _db_now(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _rows(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, channel, state, coalesce(detail,'') "
                "FROM spine.delivery_projections WHERE tenant_id = %s "
                "AND notice_id = %s", (T1, notice))
            return {(m, c): (s, d) for m, c, s, d in cur.fetchall()}

    def _notice_state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            return cur.fetchone()[0]

    def _tasks(self, notice):
        """Every task row on this notice, open or not: `{member: [(reason,
        high_need, open)]}`. A list per person, so a second row shows."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT member_ref, reason, high_need, resolved_at IS NULL "
                "FROM spine.restore_reach_tasks WHERE tenant_id = %s "
                "AND notice_id = %s ORDER BY opened_at", (T1, notice))
            out = {}
            for m, reason, high, open_ in cur.fetchall():
                out.setdefault(m, []).append((reason, high, open_))
            return out

    def _escalations(self, notice):
        """What a signed-in seat reads on the escalations list for this
        notice, and the unsigned read's status (R3: 401)."""
        self.client.cookies.clear()
        unsigned = self.client.get("/api/console/escalations").status_code
        self._sign_in()
        r = self.client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        mine = {e["member_ref"]: (e["reason"], e["high_need"],
                                  e["notice_owner_ref"], e["notice_state"])
                for e in r.json()["escalations"] if e["notice_id"] == notice}
        return unsigned, mine

    def _quiet_over(self, instant):
        """A quiet window covering `instant` (the campus clock and the
        global policy row restored afterwards) — `test_send_clock`'s own."""
        # A zone without daylight saving: the window is written and read as
        # wall-clock time, and on two days of the year Los Angeles skips or
        # repeats an hour of it, so the same arithmetic named another moment.
        tz = "America/Phoenix"
        with self.conn.cursor() as cur:
            cur.execute("SELECT timezone FROM spine.tenants "
                        "WHERE tenant_id = %s", (T1,))
            old_tz = cur.fetchone()[0]
            cur.execute("SELECT value FROM spine.send_policy "
                        "WHERE policy_key = 'quiet_hours'")
            old = cur.fetchone()[0]
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", (tz, T1))

        def restore():
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenants SET timezone = %s "
                            "WHERE tenant_id = %s", (old_tz, T1))
                cur.execute("UPDATE spine.send_policy SET value = %s "
                            "WHERE policy_key = 'quiet_hours'",
                            (json.dumps(old),))
        self.addCleanup(restore)
        local = instant.astimezone(ZoneInfo(tz))
        window = {"start": (local - timedelta(minutes=30)).strftime("%H:%M"),
                  "end": (local + timedelta(minutes=60)).strftime("%H:%M")}
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'quiet_hours'",
                        (json.dumps(window),))

    # ── the witnesses ────────────────────────────────────────────────

    def test_a_a_RESOLVED_notice_leaves_her_FOLLOW_UP_on_the_list(self):
        """M1, M3, M4, M7. An elevated notice cascades: SMS now, email
        fifteen minutes behind (`cascade.py`). Ada's SMS is refused at the
        wire; Hal (high-need) likewise; Bea's is accepted, and after the end
        her carrier reports it delivered (since #512 that report, not the
        provider's accept, is reach). A seat resolves the notice while the
        emails are held, and they are withdrawn.

        Ada is ordinary and her one closed channel is the dead SMS: she is
        owed a human, as she would be had she had no email at all.
        Property: the escalations list holds one row per open task
        (`escalation_read.py`, `resolved_at IS NULL`)."""
        ada, hal, bea = (f"wf-ada-{_letters()}", f"wf-hal-{_letters()}",
                         f"wf-bea-{_letters()}")
        notice, phone = self._drafted("elevated", {
            ada: {}, hal: {"high_need": True}, bea: {}})
        self._approve(notice)
        wire = Phones(refuse={phone[ada], phone[hal]})
        self._beat(wire)
        self.assertEqual(wire.sent, [phone[bea]])
        rows = self._rows(notice)
        self.assertEqual({k: v[0] for k, v in rows.items()}, {
            (ada, "sms"): "failed", (hal, "sms"): "failed",
            (bea, "sms"): "dispatched",
            (ada, "email"): "queued", (hal, "email"): "queued",
            (bea, "email"): "queued"},
            "the cascade did not hold the emails behind the SMS")
        # R5 before the end: Hal (high-need) at his first lapse, Ada not yet —
        # her email may still reach her.
        self.assertEqual(self._tasks(notice),
                         {hal: [("channel_failed", True, True)]})

        self._resolve(notice)
        rows = self._rows(notice)
        for who in (ada, hal, bea):
            state, detail = rows[(who, "email")]
            self.assertEqual(state, "endpoint_suppressed")
            self.assertIn("notice resolved: never sent", detail)
        # Bea is shown reached by her carrier's report — at the store, said
        # plainly: since #512 (ruling 161) only that report counts as reach,
        # and SMS-1 has no SMS carrier door.
        with self.conn.cursor() as cur:
            cur.execute("SELECT receipt_ref FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s AND "
                        "recipient_ref = %s AND channel = 'sms'",
                        (T1, notice, bea))
            receipt = cur.fetchone()[0]
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered", channel="sms")
        self._beat()

        self.assertEqual(self._tasks(notice), {
            ada: [("channel_failed", False, True)],
            hal: [("channel_failed", True, True)]},
            "M1: Ada's SMS failed and her email will never be sent, and no "
            "human is asked to reach her — or M3/M4: Bea (reached) was "
            "tasked, or Hal was tasked twice")
        unsigned, listed = self._escalations(notice)
        self.assertEqual(unsigned, 401)
        self.assertEqual(listed, {
            ada: ("channel_failed", False, OWNER, "notice_resolved"),
            hal: ("channel_failed", True, OWNER, "notice_resolved")})
        # a second sweep opens nothing more (0091's one-open-task index)
        self._beat()
        self.assertEqual(len(self._tasks(notice)[ada]), 1)

    def test_b_the_notice_s_OWN_CLOCK_ends_it_and_she_is_still_followed_up(
            self):
        """M1, by the clock instead of a hand. ~~The send clock is set eight
        days back, so the notice's expiry (set at dispatch, seven days on —
        `test_send_clock`'s test_b) has passed by the next beat~~ The
        dispatch finishes and activates; then the notice's own expiry is
        brought to the database's clock, so the next beat's lifecycle organ
        ends it before the dispatch organ can release her email
        (`worker.beat`'s organ order). (Composed with #483: a send clock
        eight days back sets an expiry that has ALREADY passed when the
        dispatch tries to activate, and EX1's activation refuses past its
        own expiry, so that notice ends `dispatch_expired` and she is
        followed up under that reason, once: EX1's
        `test_dispatch_expiry_serves.py` holds that shape. This witness keeps
        #871's own path, an active notice ended `expired` by its clock.)"""
        cy = f"wf-cy-{_letters()}"
        notice, phone = self._drafted("elevated", {cy: {}})
        self._approve(notice)
        self._beat(Phones(refuse={phone[cy]}))
        self.assertEqual(self._notice_state(notice), "notice_active")
        self.assertEqual(self._rows(notice)[(cy, "email")][0], "queued")
        self.assertEqual(self._tasks(notice), {})
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = clock_timestamp() "
                        "- interval '1 second' WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, notice))
        self._beat()
        self.assertEqual(self._notice_state(notice), "expired")
        state, detail = self._rows(notice)[(cy, "email")]
        self.assertEqual(state, "endpoint_suppressed")
        self.assertIn("notice expired: never sent", detail)
        self.assertEqual(self._tasks(notice),
                         {cy: [("channel_failed", False, True)]},
                         "M1: the clock ended her notice, her SMS is dead, "
                         "her email will never be sent, and nobody is asked "
                         "to reach her")
        _, listed = self._escalations(notice)
        self.assertEqual(listed, {cy: ("channel_failed", False, OWNER,
                                       "expired")})

    def test_c_a_notice_that_SENT_NOTHING_tasks_NOBODY_when_it_ends(self):
        """M2, M5. A routine notice under a quiet window holds every leg; a
        seat resolves it before the window ends. Every leg is withdrawn,
        none was ever attempted, nobody has a closed channel: nobody is
        tasked (R5's `any_closed`, kept for both legs)."""
        dot = f"wf-dot-{_letters()}"
        notice, phone = self._drafted("routine", {dot: {}})
        self._quiet_over(self._db_now())
        self._approve(notice)
        wire = Phones()
        self._beat(wire)
        self.assertEqual(wire.sent, [])
        self.assertEqual({k: v[0] for k, v in self._rows(notice).items()},
                         {(dot, "sms"): "queued", (dot, "email"): "queued"})
        self._resolve(notice)
        self._beat()
        self.assertEqual({k: v[0] for k, v in self._rows(notice).items()},
                         {(dot, "sms"): "endpoint_suppressed",
                          (dot, "email"): "endpoint_suppressed"})
        self.assertEqual(self._tasks(notice), {},
                         "M2/M5: a person for whom nothing was ever "
                         "attempted was tasked by the notice's end")
        self.assertEqual(self._escalations(notice)[1], {})

    # ── two shapes no door makes on this tree, seated and said so ─────

    def _active_with_rows(self, rows):
        """A notice signed for its people and set `notice_active` directly
        (the `test_cascade_cancel` fixture's move), carrying the delivery
        rows given: `[(ref, channel, state, detail, accepted_minutes_ago)]`.
        INSERT at any state is the table's ratified grain (0070)."""
        people = {}
        for ref, *_ in rows:
            people[ref] = {}
        notice, _ = self._drafted("elevated", people)
        self._approve(notice)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'notice_active', "
                        "expiry = now() + interval '1 day' "
                        "WHERE notice_id = %s", (notice,))
            for ref, channel, state, detail, ago in rows:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "detail, accepted_at) VALUES (%s,%s,%s,%s,%s,%s,%s,"
                    + ("NULL" if ago is None
                       else f"now() - interval '{int(ago)} minutes'") + ")",
                    (T1, notice, ref, channel,
                     self._number() if channel == "sms"
                     else f"{ref}@example.edu", state, detail))
        return notice

    def test_d_after_512_a_PROVIDER_ACCEPTED_text_whose_window_closed(self):
        """M1 in #512's shape (seated: on this tree an SMS accept is
        `gateway_accepted`, which is reach). Her SMS sits at `dispatched`
        with its accept moment 31 minutes old, her email is held; a seat
        resolves the notice. Her window closed and nothing will ever send
        her email: `unreached_timeout`."""
        eve = f"wf-eve-{_letters()}"
        notice = self._active_with_rows([
            (eve, "sms", "dispatched", None, 31),
            (eve, "email", "queued", None, None)])
        self._resolve(notice)
        self._beat()
        self.assertEqual(self._tasks(notice),
                         {eve: [("unreached_timeout", False, True)]})

    def test_e_a_leg_withdrawn_for_ANOTHER_reason_is_not_read_as_ended(self):
        """M6. On an ended notice, Gil's SMS failed and his email was
        withheld `opted_out` at the mint (seated). That leg is not the end's
        withdrawal, so #868 does not read it as one. Since #512's round one
        an opt-out that survives never sends, so it no longer holds his last
        channel open: his dead SMS closes it and he is tasked under
        `channel_failed`. That word no longer tells this reading apart from
        the end's; `test_sms_accept_is_dispatched`'s W23 holds the property
        with a withheld word that ends the obligation.

        (A sibling cancelled "delivered first" beside a failed SMS is #512's
        shape and its decision; #868 reads only the end's own mark and pins
        nothing about it.)"""
        gil = f"wf-gil-{_letters()}"
        notice = self._active_with_rows([
            (gil, "sms", "failed", "the carrier refused this number", None),
            (gil, "email", "endpoint_suppressed", "opted_out", None)])
        self._resolve(notice)
        self._beat()
        self.assertEqual(self._tasks(notice), {
            gil: [("channel_failed", False, True)]},
            "M6: a leg withheld for a reason that is not the notice's end "
            "was read as the end's withdrawal")

if __name__ == "__main__":
    unittest.main()
