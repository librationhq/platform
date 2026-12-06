"""#871's attack, round one: a fallback withdrawn at the notice's end, when the
FIRST leg's outcome is unknown.

#868's outcome: "a person the record does not show reached is followed up by a
named human whether or not she had a second channel waiting. Having a fallback
that was withdrawn when her notice ended never leaves her with less protection
than a person who had no fallback at all." #871 cures that for a first leg that
CLOSED (refused at the wire, or a window that ran out). It leaves, and names as
its N1 (issue #872), a first leg whose outcome nobody knows: on an ended
ordinary notice an `outcome_ambiguous` row is never resent (the reconcile counts
it `ended`) and never closed (`_ENDED_UNKNOWN` is confession-only), so nothing
tasks her.

These witnesses measure what N1 is on the campus #868 is about, where every
person carries an SMS row and an email row (`run_send` mints one per channel,
`no_endpoint` where she has no address):

  * a neighbour with NO email address on file, in the same shape, IS tasked
    (her `no_endpoint` leg's obligation survives), so the gap is exactly
    #868's parity and not "the same for a one-channel person";
  * a HIGH-NEED person in the same shape is not tasked either (no task, no
    page): an ambiguous leg is not a closed channel, so her earliest-lapse
    clock never starts;
  * the same holds when the resend on ambiguity was queued and then withdrawn
    by the end (a freeze held it): that leg is `endpoint_suppressed` with a
    resend seal, a different row state from `outcome_ambiguous`.

Widening `_ENDED_UNKNOWN` alone (#871's "Known limits") tasks the high-need
people and the withdrawn resend, and leaves Amy: the ordinary clock also needs
the ambiguous half of `_ENDED_STOPPED` for every ended notice. HR-2's control
`test_confession_told_first.py::test_w15_an_ORDINARY_notices_lost_row_at_its_end_opens_nothing`
pins today's confinement for an SMS-only send; #872's cure changes it.

Every act is a public entry: a signed-in seat approves, freezes, resolves and
lifts through the console's routes; `worker.beat` sends through the fake wire
(which answers ambiguously, as a transport that died after the bytes left
does) and sweeps; the signed escalations list is what a stranger reads. The
shapes are built once, in `setUpClass`, and their preconditions are pinned by
plain tests, so an expected failure below can only fail for its own reason.

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "withdrawn-fallback-attack/v1"
NOW = datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc)
SEAT, PW = "dean-rivera", "meridian-sandbox"   # 0092's seeded fictional seat
OWNER = "ops-lead"


class Phones:
    """The SMS seam's fake: refuses some numbers, and for others the
    transport dies after the bytes left (the outcome is unknown)."""

    wire = "fake"

    def __init__(self, refuse=(), ambiguous=()):
        self.refuse, self.ambiguous, self.sent = set(refuse), set(ambiguous), []

    def send(self, *, endpoint, body, client_ref):
        if endpoint in self.refuse:
            raise SendRefused("the carrier refused this number")
        if endpoint in self.ambiguous:
            raise SendAmbiguous("the transport died after the bytes left")
        self.sent.append(endpoint)
        return f"SM-wfa-{client_ref[:8]}"


class Mail:
    wire = "fake"

    def send(self, *, endpoint, subject, body, client_ref):
        return f"EM-wfa-{client_ref[:8]}"


def _letters():
    return uuid.uuid4().hex[:8].translate(str.maketrans("0123456789",
                                                        "ghijklmnop"))


class UnknownFirstLegAtTheEnd(unittest.TestCase):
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
                "'2026-11-24','the withdrawn-fallback attack campus')",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"wfa"}'))
            # the page lane needs its one on-call human to page at all
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (T1, OWNER))
        cls._phone = iter(range(100, 200))
        cls._ambiguous_then_resolved()
        cls._resend_held_by_a_freeze_then_resolved()

    # ── fixture ──────────────────────────────────────────────────────
    @classmethod
    def _number(cls):
        return f"+1201555{next(cls._phone):04d}"

    @classmethod
    def _drafted(cls, people):
        """One hall's elevated notice (SMS now, email 15 minutes behind,
        `cascade.py`). `people`: {ref: {"high_need": bool, "email": bool}}."""
        tag = _letters()
        space = f"space-wfa-{tag}"
        phones = {}
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, cls.ontology, space, f"Attack Hall {tag}"))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for ref, how in people.items():
                if how.get("high_need"):
                    cur.execute(
                        "INSERT INTO spine.declared_dependencies (tenant_id, "
                        "member_ref, target_ref, target_kind, relation, "
                        "placed_at) VALUES (%s,%s,%s,'space','depends on it',"
                        "%s)", (T1, ref, space, NOW - timedelta(days=5)))
                else:
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, "
                        "member_ref, entity_ref, relation, valid_from, "
                        "source, as_of, mirrored_at) VALUES (%s,%s,%s,"
                        "'residence',%s,'sis.housing',%s,%s)",
                        (T1, ref, space, NOW - timedelta(days=30),
                         NOW - timedelta(hours=1), NOW))
                phones[ref] = cls._number()
                contacts = [("sms", phones[ref])]
                if how.get("email", True):
                    contacts.append(("email", f"{ref}@example.edu"))
                for channel, endpoint in contacts:
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',"
                        "%s,%s)", (T1, ref, channel, endpoint,
                                   NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(cls.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref=OWNER,
                                   now=NOW, urgency="elevated")
        assert drafted["recipient_count"] == len(people), drafted
        return drafted["notice_id"], phones

    @classmethod
    def _post(cls, path, reason):
        cls.client.cookies.clear()
        r = cls.client.post("/api/console/session/login",
                            json={"handle": SEAT, "password": PW})
        assert r.status_code == 200, r.text
        body = {"reason": reason}
        if path.endswith("/approve"):
            notice_id = path.split("/")[-2]
            with cls.conn.cursor() as cur:
                cur.execute(
                    "SELECT card_id::text FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T1, notice_id),
                )
                (card_id,) = cur.fetchone()
            [shown] = [n for n in cls.client.get(
                f"/api/console/cards/{card_id}/notices").json()["notices"]
                if n["notice_id"] == notice_id]
            body["words_sha256"] = shown["words"]["words_sha256"]
        r = cls.client.post(path, json=body)
        assert r.status_code == 200, (path, r.status_code, r.text)

    @classmethod
    def _beat(cls, phones=None, **kw):
        out = worker.beat(cls.conn, tenant_id=T1, adapter=phones or Phones(),
                          email_adapter=Mail(), now=NOW,
                          window_at=lambda now: "after_hours", **kw)
        for organ in ("lifecycle", "dispatch", "last_inch", "page"):
            assert organ not in out["errors"], out["errors"]
        return out

    @classmethod
    def _db_now(cls):
        with cls.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    @classmethod
    def _ambiguous_then_resolved(cls):
        """S1. Every text's transport dies after the bytes left, except
        Fay's, which the carrier refuses (#871's cured shape, the control). A
        seat resolves the notice inside the reconciliation window, while every
        email is still held: the emails are withdrawn by the end, the
        ambiguous texts are never resent (the notice has ended)."""
        t = _letters()
        cls.s1 = {"amy": f"wfa-amy-{t}", "abe": f"wfa-abe-{t}",
                  "hana": f"wfa-hana-{t}", "hugo": f"wfa-hugo-{t}",
                  "fay": f"wfa-fay-{t}"}
        p = cls.s1
        cls.s1_notice, phone = cls._drafted({
            p["amy"]: {},                                  # ordinary, email
            p["abe"]: {"email": False},                    # ordinary, none
            p["hana"]: {"high_need": True},                # high-need, email
            p["hugo"]: {"high_need": True, "email": False},  # high-need, none
            p["fay"]: {}})                                 # control: refused
        notice = cls.s1_notice
        cls._post(f"/api/console/notices/{notice}/approve",
                  "the outage affects this hall")
        cls._beat(Phones(refuse={phone[p["fay"]]},
                         ambiguous={phone[p[k]] for k in
                                    ("amy", "abe", "hana", "hugo")}))
        cls._post(f"/api/console/notices/{notice}/resolve",
                  "the power is back on")
        cls._beat()
        cls.s1_last = cls._beat()

    @classmethod
    def _resend_held_by_a_freeze_then_resolved(cls):
        """S2. Ivy's and Hal's texts answer ambiguously. A seat freezes every
        send; the next beat, past the reconciliation window, resends both
        texts (`outcome_ambiguous -> queued`, the resend sealed), and the
        freeze holds them and the emails. A seat resolves the notice, which
        withdraws every held row, then lifts the freeze."""
        t = _letters()
        cls.s2 = {"ivy": f"wfa-ivy-{t}", "hal": f"wfa-hal-{t}"}
        p = cls.s2
        cls.s2_notice, phone = cls._drafted({
            p["ivy"]: {}, p["hal"]: {"high_need": True}})
        notice = cls.s2_notice
        cls._post(f"/api/console/notices/{notice}/approve",
                  "the outage affects this hall")
        cls._beat(Phones(ambiguous={phone[p["ivy"]], phone[p["hal"]]}))
        cls._post("/api/console/send-posture/freeze", "drill: hold every send")
        cls.s2_held = cls._beat(send_clock=cls._db_now()
                                + timedelta(minutes=16))
        cls._post(f"/api/console/notices/{notice}/resolve",
                  "the power is back on")
        cls._post("/api/console/send-posture/freeze/lift", "drill over")
        cls._beat()
        cls.s2_last = cls._beat()

    def _rows(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, channel, state, coalesce(detail,''), "
                "attempt_count FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            return {(m, c): (s, d, a) for m, c, s, d, a in cur.fetchall()}

    def _notice_state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            return cur.fetchone()[0]

    def _listed(self, notice):
        """The signed escalations list for this notice: {member: (reason,
        high_need)}; and the unsigned read's status."""
        self.client.cookies.clear()
        unsigned = self.client.get("/api/console/escalations").status_code
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        r = self.client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        return unsigned, {e["member_ref"]: (e["reason"], e["high_need"])
                          for e in r.json()["escalations"]
                          if e["notice_id"] == notice}

    def _resend_sealed(self, notice, member):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.delivery_projections d "
                "WHERE d.tenant_id = %s AND d.notice_id = %s "
                "AND d.recipient_ref = %s AND d.channel = 'sms' AND ("
                "EXISTS (SELECT 1 FROM spine.event_staging s WHERE "
                "s.tenant_id = d.tenant_id AND s.literal = "
                "'delivery.resent_on_ambiguity' AND s.payload->>'delivery_id'"
                " = d.delivery_id::text) OR EXISTS (SELECT 1 FROM "
                "spine.events e WHERE e.tenant_id = d.tenant_id AND "
                "e.literal = 'delivery.resent_on_ambiguity' AND "
                "e.payload->>'delivery_id' = d.delivery_id::text))",
                (T1, notice, member))
            return cur.fetchone()[0] == 1

    # ── the shapes, pinned (plain tests: these must hold) ─────────────

    def test_S1_shape_the_texts_are_unknown_and_the_emails_withdrawn(self):
        p, rows = self.s1, self._rows(self.s1_notice)
        self.assertEqual(self._notice_state(self.s1_notice), "notice_resolved")
        for who in ("amy", "abe", "hana", "hugo"):
            state, _, attempts = rows[(p[who], "sms")]
            self.assertEqual((state, attempts), ("outcome_ambiguous", 1),
                             f"{who}'s text is not an unresent unknown")
        for who in ("amy", "hana", "fay"):
            state, detail, _ = rows[(p[who], "email")]
            self.assertEqual(state, "endpoint_suppressed")
            self.assertIn("notice resolved: never sent", detail)
        for who in ("abe", "hugo"):
            self.assertEqual(rows[(p[who], "email")][:2],
                             ("endpoint_suppressed", "no_endpoint"))
        self.assertEqual(rows[(p["fay"], "sms")][0], "failed")

    def test_S1_who_is_followed_up_without_a_fallback_and_the_cure(self):
        """The comparison #868's outcome names: Abe and Hugo have no email on
        file and are followed up (their `no_endpoint` leg survives); Fay, whose
        text was refused, is followed up by #871's cure. The list is signed:
        unsigned it answers 401."""
        p = self.s1
        unsigned, listed = self._listed(self.s1_notice)
        self.assertEqual(unsigned, 401)
        self.assertEqual(listed.get(p["abe"]), ("endpoint_suppressed", False))
        self.assertEqual(listed.get(p["hugo"]), ("endpoint_suppressed", True))
        self.assertEqual(listed.get(p["fay"]), ("channel_failed", False))
        self.assertEqual(self.s1_last["last_inch"]["refused"], 0)

    def test_S2_shape_the_resends_were_queued_then_withdrawn_by_the_end(self):
        p, rows = self.s2, self._rows(self.s2_notice)
        self.assertEqual(self._notice_state(self.s2_notice), "notice_resolved")
        self.assertEqual(self.s2_held["dispatch"]["reconcile"]["resent"], 2,
                         self.s2_held["dispatch"])
        for who in ("ivy", "hal"):
            for channel in ("sms", "email"):
                state, detail, _ = rows[(p[who], channel)]
                self.assertEqual(state, "endpoint_suppressed")
                self.assertIn("notice resolved: never sent", detail)
            # the refused release overwrote the resend's own detail
            # ("release refused: …"); the seal is the resend's record
            self.assertTrue(self._resend_sealed(self.s2_notice, p[who]),
                            f"{who}'s resend carries no seal")

    # ── the findings (#872): expected failures until it lands ─────────

    @unittest.expectedFailure
    def test_F1a_an_ORDINARY_person_whose_text_is_UNKNOWN_and_whose_email_the_end_withdrew(self):
        """EXPECTED_FAILURE: #872, an ended notice's ambiguous leg closes under ruling 131's word for EVERY notice (today `_ENDED_UNKNOWN` and the ambiguous half of `_ENDED_STOPPED` read only an ended confession), so Amy is followed up as Abe, who has no email, already is; HR-2's control test_w15_an_ORDINARY_notices_lost_row_at_its_end_opens_nothing pins the opposite for an SMS-only send and changes with that cure
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_confession_told_first.py
        """
        _, listed = self._listed(self.s1_notice)
        self.assertEqual(
            listed.get(self.s1["amy"]), ("outcome_unknown", False),
            "Amy's text may or may not have reached her and her email was "
            "withdrawn by the end: nobody is asked to reach her, while Abe, "
            "who had no email at all, is followed up")

    @unittest.expectedFailure
    def test_F1b_a_HIGH_NEED_person_whose_text_is_UNKNOWN_and_whose_email_the_end_withdrew(self):
        """EXPECTED_FAILURE: #872, an ended notice's ambiguous leg is a closed channel for EVERY notice, so a high-need person's earliest-lapse clock starts on it (today it starts only on an ended confession)
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        """
        _, listed = self._listed(self.s1_notice)
        self.assertEqual(
            listed.get(self.s1["hana"]), ("outcome_unknown", True),
            "Hana is high-need, her text's outcome is unknown and her email "
            "was withdrawn by the end: no task opens and the page lane pages "
            "nobody, while Hugo, who had no email, is followed up")

    @unittest.expectedFailure
    def test_F2a_an_ORDINARY_person_whose_RESEND_the_end_withdrew(self):
        """EXPECTED_FAILURE: #872, a leg withdrawn by an ordinary notice's end whose resend seal stands closes as outcome_unknown, as HR-2 closes it for a confession (the row is `endpoint_suppressed`, not `outcome_ambiguous`, so a cure keyed on the state alone misses it)
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        """
        _, listed = self._listed(self.s2_notice)
        self.assertEqual(
            listed.get(self.s2["ivy"]), ("outcome_unknown", False),
            "Ivy's first text may have reached her, its resend and her email "
            "were withdrawn by the end, and nobody is asked to reach her")

    @unittest.expectedFailure
    def test_F2b_a_HIGH_NEED_person_whose_RESEND_the_end_withdrew(self):
        """EXPECTED_FAILURE: #872, a leg withdrawn by any notice's end whose resend seal stands is a closed channel under ruling 131's word, so a high-need person's clock starts on it
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        """
        _, listed = self._listed(self.s2_notice)
        self.assertEqual(
            listed.get(self.s2["hal"]), ("outcome_unknown", True),
            "Hal is high-need, his text's outcome is unknown, its resend and "
            "his email were withdrawn by the end: no task, no page")


if __name__ == "__main__":
    unittest.main()
