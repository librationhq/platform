"""NA-1 — THE CONFESSION'S NAMED AUTHORIZER, SEALED: the seat that posts a
confession is sealed, by operator id and handle, with the expiry it chose,
inside that confession's hash-chained `notice.approved`, in the approval's own
transaction.

The founder's ruling C3-3 (`design/console/DESIGN.md:935`) lets any witnessed
seat set a confession's expiry, on the premise that the seat which set the
window is itself sealed. These witnesses hold that premise on the documented
flow: the route with two fictional seats (`dean-rivera` names the harm,
`ops-lead` posts the confession; both seeded by 0092), then `worker.beat`, the
export route, and the published verifier CLI in its own process.

The failure modes, written before the code, each with its witness:
  W1. the sealed authorizer is not the signed-in seat (a constant, or the
      handle of one seat with the id of another);
  W2. the approver is written into the authorizer slot;
  W3. failing the arming loses the committed approval's selected window,
      or the approval alone appears to have applied the expiry or sent;
  W4. the sealed expiry is not the window `notices.expiry` carries;
  W5. a stranger cannot read both names, or a rewrite of the authorizer's
      handle passes the verifier;
  W6. the route's response echoes the session instead of the record;
  W7. `record_approval` accepts a confession without its authority, an
      ordinary notice with one, or a malformed authority — or a refusal
      writes something;
  W8. an ordinary approval's payload gains a key;
  W9. a body names a person, or a cookieless POST writes;
  W10. one seat posting its own correction's confession is refused, or not
      sealed as both approver and authorizer (C3-3 allows it).
  W11. on the confession lineage, NA-1's refusal answers an approval that one
      of main's own refusals already refuses (no sealed assessment, the
      state, the freeze, or a refusal under the locks), so that refusal's
      sentence is lost, given the authority or not — or the refusal writes
      something.
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

import psycopg

from packages.spine import worker
from packages.spine.notify.compose import compose_notice, record_approval
from packages.spine.notify.confession import mint_correction_audience
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.freeze import set_freeze
from packages.spine.protect import discharge_audience
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_third_party_verifier as tpv
from packages.spine.tests.local_tsa import _generate_local_tsa

A = loop.SEAT          # names the harm; the approver (C1b)
B = loop.OTHER_SEAT    # posts the confession; the authorizer
T1 = loop.T1

#: Every table the confession route can write (W9's measure).
_WRITTEN = ("notices", "approvals", "audiences", "outbox",
            "impact_snapshots", "event_staging")


class ConfessionAuthorizerSealed(unittest.TestCase):
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _sign_in = loop.LivingLoop._sign_in
    _work_orders_of = loop.LivingLoop._work_orders_of
    _tuple_of = loop.LivingLoop._tuple_of
    _to_the_gate = loop.LivingLoop._to_the_gate
    _close_the_circuit = loop.LivingLoop._close_the_circuit

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)
        cls.tsa = tempfile.mkdtemp(prefix="libration-na1-tsa-")
        _generate_local_tsa(cls.tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls.tsa})
        cls.sign = staticmethod(sign)
        cls.ca_path = os.path.join(cls.tsa, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca = f.read()
        cls.stories = {}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tsa, True)
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self._close_the_circuit()

    # ── the story: every human act a route, every machine act a beat ────
    def _signed_beat(self, wire=None):
        out = worker.beat(self.conn, tenant_id=T1,
                          adapter=wire or loop.FakeWire(), sign=self.sign,
                          trusted_ca_pem=self.ca, now=loop.NOW)
        self.assertEqual(out["errors"], {})

    def _sealed(self, card, literal):
        return [e["event_id"] for e in self.client.get(
            f"/api/console/cards/{card}/ledger").json()["entries"]
            if e["literal"] == literal]

    def _corrected_card(self, text):
        card, notice = self._to_the_gate(text)
        self._signed_beat()
        self._sign_in(A)
        corrected = self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "the notice named the north stair, which was "
                            "dark; a resident was sent down it",
                  "corrects_event_id": self._sealed(card,
                                                    "notice.approved")[0],
                  "corrects_notice_id": notice,
                  "harmed_recipients": [loop.OKAFOR]})
        self.assertEqual(corrected.status_code, 200, corrected.text)
        reopened = self.client.post(
            f"/api/console/cards/{card}/reopen",
            json={"reason": "the notice sent a resident to the dark stair"})
        self.assertEqual(reopened.status_code, 200, reopened.text)
        self._signed_beat()
        [correction] = self._sealed(card, "correction.issued")
        return card, notice, correction

    def _post_confession(self, card, correction, poster, window):
        self._sign_in(poster)
        return self.client.post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": correction, "expiry": window.isoformat()},
        )

    def _tell(self, text, poster):
        card, notice, correction = self._corrected_card(text)
        expiry = datetime.now(timezone(timedelta(hours=5, minutes=30))) + timedelta(days=2)
        confessed = self._post_confession(card, correction, poster, expiry)
        self.assertEqual(confessed.status_code, 200, confessed.text)
        self._signed_beat()
        return {"card": card, "ordinary": notice, "correction": correction,
                "confession": confessed.json()["notice_id"],
                "response": confessed.json(), "expiry": expiry}

    def _story(self, poster=B):
        """One card per poster, told once per class. A failed telling is
        kept and re-raised, so every witness sees the same attempt."""
        if poster not in self.stories:
            try:
                self.stories[poster] = self._tell(
                    f"The north stair of Loop Hall is dark ({poster}).",
                    poster)
            except Exception as e:  # noqa: BLE001 — re-raised below
                self.stories[poster] = e
        told = self.stories[poster]
        if isinstance(told, Exception):
            raise told
        return told

    # ── reads ───────────────────────────────────────────────────────────
    def _operator_id(self, handle):
        with self.conn.cursor() as cur:
            cur.execute("SELECT operator_id::text FROM spine.operators "
                        "WHERE tenant_id = %s AND handle = %s", (T1, handle))
            return cur.fetchone()[0]

    def _folded_approval(self, notice_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT actor_type, actor_ref, payload "
                        "FROM spine.events WHERE tenant_id = %s "
                        "AND literal = 'notice.approved' "
                        "AND payload->>'notice_id' = %s", (T1, notice_id))
            [row] = cur.fetchall()
            return row

    def _counts(self):
        with self.conn.cursor() as cur:
            out = {}
            for table in _WRITTEN:
                cur.execute(f"SELECT count(*) FROM spine.{table} "
                            "WHERE tenant_id = %s", (T1,))
                out[table] = cur.fetchone()[0]
            return out

    # ── W1 ──────────────────────────────────────────────────────────────
    def test_w01_the_SEALED_AUTHORIZER_is_the_SIGNED_IN_SEAT(self):
        s = self._story()
        actor_type, actor_ref, payload = self._folded_approval(
            s["confession"])
        self.assertEqual((actor_type, actor_ref), ("human", A),
                         "the confession's approver is not the correction's "
                         "own human (C1b)")
        self.assertEqual(
            payload.get("authorized_by"),
            {"operator_id": self._operator_id(B), "handle": B},
            "the sealed authorizer is not exactly the seat that posted the "
            "confession, by its operator id and handle")

    # ── W2 ──────────────────────────────────────────────────────────────
    def test_w02_the_APPROVER_is_NOT_WRITTEN_AS_THE_AUTHORIZER(self):
        s = self._story()
        _, actor_ref, payload = self._folded_approval(s["confession"])
        self.assertIn("authorized_by", payload, "no authorizer is sealed")
        sealed = payload["authorized_by"]
        self.assertNotEqual(sealed.get("handle"), actor_ref,
                            "the approver's ref was sealed as the authorizer "
                            "of a confession another seat posted")
        self.assertNotEqual(sealed.get("operator_id"), self._operator_id(A))

    # ── W3 ──────────────────────────────────────────────────────────────
    def test_w03_the_APPROVAL_RECORD_SURVIVES_FAILED_ARMING(self):
        card, _, correction = self._corrected_card(
            "The stairway lights in Loop Hall went out before the last class.")
        window = datetime.now(timezone(timedelta(hours=5, minutes=30))) + timedelta(days=2)

        # Fail the dispatch insert inside the arming transaction, after the
        # approval's own transaction has committed. The existing told-first
        # strand fixture uses the same isolated DB trigger seam.
        with self.conn.cursor() as cur:
            cur.execute(
                "CREATE FUNCTION spine.strand_confession_window() RETURNS trigger "
                "LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION "
                "'the arming failed (fixture)'; END $$")
            cur.execute(
                "CREATE TRIGGER strand_confession_window BEFORE INSERT ON "
                "spine.outbox FOR EACH ROW "
                "WHEN (NEW.side_effect_type = 'notice.dispatch') "
                "EXECUTE FUNCTION spine.strand_confession_window()")
        try:
            with self.assertRaisesRegex(psycopg.errors.RaiseException, "arming failed"):
                self._post_confession(card, correction, B, window)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DROP TRIGGER strand_confession_window ON spine.outbox")
                cur.execute("DROP FUNCTION spine.strand_confession_window()")

        self._signed_beat()
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id::text, state, expiry FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s AND correction_event_id = %s",
                (T1, card, correction))
            [(notice, state, applied_expiry)] = cur.fetchall()
            self.assertEqual((state, applied_expiry), ("approved", None))
            cur.execute(
                "SELECT count(*) FROM spine.outbox WHERE tenant_id = %s "
                "AND side_effect_type = 'notice.dispatch' AND payload_ref->>'notice_id' = %s",
                (T1, notice))
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute(
                "SELECT count(*) FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            self.assertEqual(cur.fetchone()[0], 0)

        served, head = self._export(card)
        code, said = self._verifier(served.content, "unarmed.json", *head)
        self.assertEqual(code, 0, said)
        self.assertTrue(said.startswith("GREEN:"), said)
        event = self._exported_approval(served.json(), notice)
        self.assertEqual((event["actor_type"], event["actor_ref"]), ("human", A))
        self.assertEqual(event["payload"]["authorized_by"],
                         {"operator_id": self._operator_id(B), "handle": B})
        self.assertEqual(event["payload"]["expiry"],
                         window.astimezone(timezone.utc).isoformat(timespec="microseconds"))

    # ── W4 ──────────────────────────────────────────────────────────────
    def test_w04_ARMING_APPLIES_THE_SELECTED_WINDOW(self):
        s = self._story()
        _, _, payload = self._folded_approval(s["confession"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT expiry FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (T1, s["confession"]))
            seated = cur.fetchone()[0]
        self.assertIsNotNone(seated)
        self.assertIn("expiry", payload)
        self.assertEqual(datetime.fromisoformat(payload["expiry"]), seated,
                         "the window sealed with the authorizer is not the "
                         "window the notice carries")
        self.assertEqual(seated, s["expiry"])
        self.assertEqual(payload["expiry"], s["expiry"].astimezone(
            timezone.utc).isoformat(timespec="microseconds"))

    # ── W5 ──────────────────────────────────────────────────────────────
    def _verifier(self, bundle_bytes, name, *args):
        d = tempfile.mkdtemp(prefix="libration-na1-proof-")
        self.addCleanup(shutil.rmtree, d, True)
        target = os.path.join(d, name)
        with open(target, "wb") as f:
            f.write(bundle_bytes)
        r = subprocess.run(
            [sys.executable, tpv.VERIFIER, target, "--ca", self.ca_path,
             *args], capture_output=True, text=True, timeout=600)
        return r.returncode, r.stdout + r.stderr

    def _export(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT head_seq, head_hash FROM spine.chain_state "
                        "WHERE tenant_id = %s", (T1,))
            head_seq, head_hash = cur.fetchone()
        head = ("--head", f"{head_seq}:{bytes(head_hash).hex()}")
        self._sign_in(A)
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text[:400])
        return served, head

    def _exported_approval(self, bundle, notice):
        [approved] = [e for e in bundle["events"]
                      if e["literal"] == "notice.approved"
                      and e["payload"]["notice_id"] == notice]
        return approved

    def test_w05_a_STRANGER_VERIFIES_BOTH_NAMES(self):
        s = self._story()
        served, head = self._export(s["card"])
        code, said = self._verifier(served.content, "proof.json", *head)
        self.assertEqual(code, 0, said)
        self.assertTrue(said.startswith("GREEN:"), said)
        bundle = served.json()
        approved = self._exported_approval(bundle, s["confession"])
        self.assertEqual((approved["actor_type"], approved["actor_ref"]),
                         ("human", A))
        self.assertEqual(approved["payload"].get("authorized_by"),
                         {"operator_id": self._operator_id(B), "handle": B},
                         "the bundle a stranger verifies does not carry the "
                         "seat that authorized the apology")
        forged = copy.deepcopy(bundle)
        [e] = [e for e in forged["events"] if e["seq"] == approved["seq"]]
        h = e["payload"]["authorized_by"]["handle"]
        e["payload"]["authorized_by"]["handle"] = (
            h[:-1] + ("x" if h[-1] != "x" else "y"))
        code, said = self._verifier(json.dumps(forged).encode(),
                                    "forged.json", *head)
        self.assertEqual(code, 1, said)
        self.assertTrue(said.startswith(
            f"RED [canonical]: event seq {approved['seq']} "), said)
        print(f"\nW5 refusal: {said.splitlines()[0]}", file=sys.stderr)

    # ── W6 ──────────────────────────────────────────────────────────────
    def test_w06_the_RESPONSE_is_READ_FROM_THE_RECORD(self):
        s = self._story()
        _, _, payload = self._folded_approval(s["confession"])
        self.assertEqual(
            s["response"]["authorized_by"],
            (payload.get("authorized_by") or {}).get("handle"),
            "the route's authorized_by is not the handle the record seals")
        self.assertEqual(s["response"]["approved_by"], A)

    # ── W7 ──────────────────────────────────────────────────────────────
    def _drafts(self):
        """A harm_correction draft and an ordinary draft on a fresh card: an
        ordinary notice signed, the harmed sealed against it (C1a), a
        confession composed on a fresh slot, and a second ordinary draft."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        first = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                 entities=[loop.HALL], owner_ref=A,
                                 now=loop.NOW)["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=first,
                        approver_ref=A, reason="the hall must be told")
        mint_correction_audience(self.conn, tenant_id=T1, card_id=card,
                                 corrected_notice_id=first,
                                 harmed_recipients=[loop.OKAFOR])
        with self.conn.cursor() as cur:
            cur.execute("SELECT COALESCE(MAX(audience_idx), -1) + 1 FROM "
                        "spine.audiences WHERE tenant_id = %s AND "
                        "card_id = %s", (T1, card))
            idx = cur.fetchone()[0]
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,%s)", (T1, card, idx))
        harm = compose_notice(self.conn, tenant_id=T1, card_id=card,
                              audience_idx=idx, owner_ref=A, entities=[],
                              urgency="urgent", safety_adjacent=True,
                              harm_correction=True)
        ordinary = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                    entities=[loop.HALL], owner_ref=A,
                                    now=loop.NOW)["notice_id"]
        return harm, ordinary

    def _state(self, notice_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice_id))
            return cur.fetchone()[0]

    def test_w07_RECORD_APPROVAL_REFUSES_both_ways_and_WRITES_NOTHING(self):
        harm, ordinary = self._drafts()
        good = {"operator_id": "00000000-0000-4000-8000-0000000000b2",
                "handle": B}
        later = datetime.now(timezone.utc) + timedelta(days=2)
        cases = [
            (harm, {}, "must seal the seat that authorized it"),
            (ordinary, {"authorized_by": good, "expiry": later},
             "not a harm_correction"),
            (harm, {"authorized_by": {"handle": B}, "expiry": later},
             "operator_id"),
            (harm, {"authorized_by": {**good, "display_name": "Ops"},
                    "expiry": later}, "operator_id"),
            (harm, {"authorized_by": {**good, "handle": "  "},
                    "expiry": later}, "operator_id"),
            (harm, {"authorized_by": good,
                    "expiry": later.replace(tzinfo=None)}, "timezone"),
            (harm, {"authorized_by": good}, "together"),
            (harm, {"expiry": later}, "together"),
        ]
        for notice, extra, says in cases:
            before = (self._counts(), self._state(notice))
            with self.subTest(notice=notice, extra=sorted(extra)):
                with self.assertRaises(ValueError) as caught:
                    record_approval(self.conn, tenant_id=T1,
                                    notice_id=notice, approver_ref=A,
                                    reason="a refusal must sign nothing",
                                    **extra)
                self.assertIn(says, str(caught.exception))
                self.assertEqual((self._counts(), self._state(notice)),
                                 before, "a refusal wrote something")
        # The positive control: the same harm draft, given a well-formed
        # authority, is approved, so the draft reaches the lineage check and
        # the first case's refusal is NA-1's own.
        approval_id = record_approval(
            self.conn, tenant_id=T1, notice_id=harm, approver_ref=A,
            reason="the harmed must be told", authorized_by=good,
            expiry=later)
        self.assertTrue(approval_id)
        self.assertEqual(self._state(harm), "approved")

    # ── W8 ──────────────────────────────────────────────────────────────
    def test_w08_ORDINARY_APPROVALS_are_BYTE_UNCHANGED(self):
        s = self._story()
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = 'notice.approved' "
                        "AND payload->>'notice_id' = %s",
                        (T1, s["ordinary"]))
            [(payload,)] = cur.fetchall()
        self.assertEqual(sorted(payload),
                         ["_actor", "approval_id", "notice_id"],
                         "the ordinary approve route's notice.approved "
                         "gained or lost a key")

    # ── W9 ──────────────────────────────────────────────────────────────
    def test_w09_the_BODY_NAMES_NO_ONE_and_NO_SESSION_WRITES_NOTHING(self):
        s = self._story()
        later = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
        route = f"/api/console/cards/{s['card']}/confessions"
        self._sign_in(B)
        for smuggled in ("authorized_by", "authorizer", "approver_ref",
                         "operator", "operator_id"):
            before = self._counts()
            r = self.client.post(route, json={
                "correction_event_id": s["correction"], "expiry": later,
                smuggled: "somebody-else"})
            self.assertEqual(r.status_code, 422,
                             f"a body carrying {smuggled!r} was not refused")
            self.assertEqual(self._counts(), before)
        self.client.cookies.clear()
        before = self._counts()
        r = self.client.post(route, json={
            "correction_event_id": s["correction"], "expiry": later})
        self.assertEqual(r.status_code, 401, r.text)
        self.assertEqual(self._counts(), before)

    # ── W10 ─────────────────────────────────────────────────────────────
    def test_w10_ONE_SEAT_may_NAME_and_AUTHORIZE(self):
        s = self._story(poster=A)
        actor_type, actor_ref, payload = self._folded_approval(
            s["confession"])
        self.assertEqual((actor_type, actor_ref), ("human", A))
        self.assertEqual(payload.get("authorized_by"),
                         {"operator_id": self._operator_id(A), "handle": A})
        self.assertEqual(
            (s["response"]["approved_by"], s["response"]["authorized_by"]),
            (A, A))

    # ── W11 ─────────────────────────────────────────────────────────────
    #: A fragment only NA-1's harm-without-authority sentence carries.
    _NA1_SAYS = "must seal the seat that authorized it"
    _GOOD = {"operator_id": "00000000-0000-4000-8000-0000000000b2",
             "handle": B}

    def _harm_without_assessment(self):
        """A harm_correction draft with no sealed harm-lineage assessment.
        No lawful act composes one (`compose_notice` refuses it), so the
        lineage is flipped by a direct UPDATE, the fixture
        `packages/spine/tests/test_console_reject.py:538-560` uses."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        notice = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                  entities=[loop.HALL], owner_ref=A,
                                  now=loop.NOW)["notice_id"]
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET harm_correction = true "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
        return notice

    def _slot_of(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text, audience_idx FROM "
                        "spine.notices WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, notice))
            return cur.fetchone()

    def _refused_by_main(self, notice, says, route=False):
        """Without the authority and with a well-formed one, the refusal is
        main's own sentence, never NA-1's, and nothing is written."""
        later = datetime.now(timezone.utc) + timedelta(days=2)
        for extra in ({}, {"authorized_by": self._GOOD, "expiry": later}):
            before = (self._counts(), self._state(notice))
            with self.assertRaises(ValueError) as caught:
                record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                approver_ref=A,
                                reason="a refused draft keeps its own reason",
                                **extra)
            said = str(caught.exception)
            self.assertIn(says, said, f"given {sorted(extra)}")
            self.assertNotIn(self._NA1_SAYS, said, f"given {sorted(extra)}")
            self.assertEqual((self._counts(), self._state(notice)), before,
                             "a refusal wrote something")
        if route:
            self._sign_in(A)
            before = (self._counts(), self._state(notice))
            r = self.client.post(
                f"/api/console/notices/{notice}/approve",
                json={"reason": "a refused draft keeps its own reason"})
            self.assertEqual(r.status_code, 409, r.text)
            self.assertIn(says, r.json()["detail"])
            self.assertNotIn(self._NA1_SAYS, r.json()["detail"])
            self.assertEqual((self._counts(), self._state(notice)), before,
                             "the route's refusal wrote something")

    def test_w11_MAINS_REFUSALS_ANSWER_FIRST_on_the_CONFESSION_LINEAGE(self):
        """Each case is a harm_correction approval that one of main's own
        refusals refuses; that refusal answers with its own sentence."""
        later = datetime.now(timezone.utc) + timedelta(days=2)
        with self.subTest(case="a: no sealed harm-lineage assessment"):
            notice = self._harm_without_assessment()
            self._refused_by_main(notice, "no sealed assessment", route=True)
        with self.subTest(case="b: a state that cannot be approved"):
            harm, _ = self._drafts()
            record_approval(self.conn, tenant_id=T1, notice_id=harm,
                            approver_ref=A, reason="the harmed must be told",
                            authorized_by=self._GOOD, expiry=later)
            self._refused_by_main(harm, "an approval MOVES a draft")
        with self.subTest(case="c: a live campus freeze"):
            harm, _ = self._drafts()
            set_freeze(self.conn, actor_ref=A, frozen=True, tenant_id=T1,
                       reason="a channel hijack is suspected")
            try:
                self._refused_by_main(harm, "TWO-PERSON")
            finally:
                set_freeze(self.conn, actor_ref=A, frozen=False,
                           tenant_id=T1, reason="the hijack was ruled out")
        with self.subTest(case="d1: a discharged slot, under the locks"):
            harm_existing, _ = self._drafts()
            card, _ = self._slot_of(harm_existing)
            # #2849 forbids discharging a slot already carrying a
            # harm_correction draft; discharge a fresh unserved slot first,
            # then compose the harm_correction draft onto that discharged slot
            # so `record_approval`'s "was discharged" refusal ordering stays
            # tested verbatim.
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT COALESCE(MAX(audience_idx), -1) + 1 FROM "
                    "spine.audiences WHERE tenant_id = %s AND card_id = %s",
                    (T1, card))
                idx = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO spine.audiences (tenant_id, card_id, "
                    "audience_idx) VALUES (%s,%s,%s)", (T1, card, idx))
            discharge_audience(self.conn, tenant_id=T1, card_id=card,
                               audience_idx=idx, actor_ref=A,
                               reason="the wing emptied before anyone was "
                                      "told")
            harm = compose_notice(self.conn, tenant_id=T1, card_id=card,
                                  audience_idx=idx, owner_ref=A, entities=[],
                                  urgency="urgent", safety_adjacent=True,
                                  harm_correction=True)
            self._refused_by_main(harm, "was discharged", route=True)


if __name__ == "__main__":
    unittest.main()
