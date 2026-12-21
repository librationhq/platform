"""C4-3 — THE DEAD-LETTER GETS A READER AND A HAND, WITNESSED.

**FOUNDER RULING C4-3 (THE FOURTH COUNCIL, 2026-08-14):** *"THE QUARANTINE
GETS A READ SURFACE + HUMAN RE-ADMIT (behind require_operator; re-entry
respects the cap + the received_at law; the person UNTOUCHED; what the person
is TOLD stays a T1 question)."*

`0100` cured the P1 that DESTROYED a member's emergency SMS and measured the
hole underneath it: `spine.staging_quarantine` had THREE WRITERS AND ZERO
READERS. `console/quarantine_read.py` is the reader,
`intake/damper.py::readmit_quarantined` is the hand, and this file holds the
properties neither can hold for itself:

  1. **THE P1'S OWN SHAPE, END TO END** — a lawful report the machine
     destroyed under a reason false about it becomes VISIBLE, a NAMED HUMAN
     re-admits it through the route, and it LANDS as a report;
  2. the read serves NO PERSON-DATA — not the reporter's contact, not their
     words — and this is asserted against a payload that carries both;
  3. the read still shows the FOLD-shaped row (equally invisible today), and
     marks it un-readmittable rather than offering an act that would
     fabricate a report out of a staged event;
  4. the CAP decides again on re-entry: a full window answers `overflowed`,
     and the route says that word rather than smoothing it into success;
  5. **`received_at` IS NOT BACKDATED** — the desk-load clock is this
     moment, while the reporter's own `provenance.time` keeps the earlier
     one, which is intake.py's "two different facts cannot share one column"
     driven through the re-entry;
  6. the LEXICON decides again, floored upward — a report queued before the
     lexicon knew its words comes back in the emergency lane;
  7. every refusal is its own honest answer — 401 flat and naming nothing,
     422 for a body smuggling an operator, 422 for a blank reason, 409 for a
     second re-admit (naming the OPERATOR who already did it), 409 for a
     payload the arrival path refuses WITH THE ROW LEFT OPEN, and the FLAT
     404 for a row this seat cannot see, which leaves the other campus's row
     standing;
  8. the schema refuses a reconciliation with no human behind it (0101's
     CHECK), and the act refuses a caller-owned transaction;
  9. an UNSET tenant GUC REFUSES rather than reading the calm empty — the
     silent zero that would say "nothing was destroyed";
 10. the measured console-reader refusal: `spine_console_reader` is denied on
     `spine.staging_quarantine`, which is WHY this reads as the connected
     role with its tenant predicate written out.

These went RED against the tree before the modules existed (ImportError), and
each sabotage named below was run against the finished code and restored.

**EVERY SABOTAGE PREDICTION IN THIS FILE WAS RE-AUDITED AT C5-7, BECAUSE ONE
OF THEM WAS FALSE.** The door drove
`test_a_REFUSED_re_entry_leaves_NO_SEAL_IN_THE_CHAIN`'s named mutation — stage
the seal after `conn.transaction()` closes — and got 24/24 OK and a GREEN full
oracle: on that path `submit_report` RAISES, so a hoisted seal never executes
and the witness cannot tell inside from outside. **A prediction nobody drives
is decoration, and a docstring that claims a property its assertions cannot
reach is the vacuous-witness class wearing a proof.** The audit's result:

  * TWO were defective and BOTH were mine (C5-7's), both now corrected against
    driven output — the boundary claim above, and
    `test_a_SECOND_readmit_SEALS_NOTHING`'s (a mutation that is not
    constructible at all);
  * the boundary got the witness it never had —
    `test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK`, which makes the
    SEAL'S OWN write fail so everything before it runs for real;
  * the C4-3 predictions all hold. Three were re-driven rather than reasoned
    (`readmittable` hardcoded true → `True is not false`; `provenance.
    setdefault` dropped → `False is not true`; the CAS's `AND reconciled_at
    IS NULL` dropped → `200 != 409` on two tests), and the rest name
    mutations that provably execute on the path they are asserted against —
    which is exactly what the broken one did not. Two of them go further and
    name where they do NOT redden, naming the sibling that does; that is the
    shape the rest of this file should be read for.

**HOW A QUARANTINED ROW IS MINTED HERE, AND WHY IT IS THE HONEST SHAPE.** The
P1's exact instance — a lawful `member_sms` payload whose GENERATED
`source_channel` was NULL, destroyed by `sweep_unchanneled` — **cannot be
reproduced at this tip, because 0100 cured it**: the expression now covers
exactly the ratified set and `test_damper`'s totality witness referees all
four homes, so no ratified channel can produce a NULL again. What remains
reachable, and what the P1 actually WAS in shape, is `_drain_locked`'s poison
writer filing a payload nothing was wrong with under a reason that blames the
data — driven here through the production writer with `test_damper`'s own
established idiom (`mock.patch` on `damper.intake_report`, the
`test_world_shaped_failures_never_delete_a_good_row_door_r5a` pattern). The
sweep writer is exercised too, on the payload it can still legitimately reach.
"""
from datetime import datetime
import json
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.console_api import ReadmitIn  # noqa: E402
from packages.spine.console.quarantine_read import (  # noqa: E402
    read_quarantine)
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import (  # noqa: E402
    ADMISSION, readmit_quarantined, submit_report)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000000c4"
#: The seeded sandbox operator + password (migration 0092, in the open there).
OPERATOR = "dean-rivera"
PW = "meridian-sandbox"

#: The P1's own words, and its own lane. `member_sms` is the founder's Card-2
#: channel; the contact is the fictional register (555-01xx, no separators so
#: it is a handle and not a rendered number).
SMOKE = "There is smoke in the east stairwell."
REPORTER = "+12015550188"


class Quarantine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        # A FIXED signing secret so sign-in is deterministic — unset,
        # `session.py` signs with an ephemeral per-run key and no cookie
        # survives its own request (`test_console_approve.py`'s protocol).
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s,%s,%s,true) "
                        "ON CONFLICT DO NOTHING",
                        (T2, "rival-quarantine", "Rival Ridge"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.client.cookies.clear()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # A CLEAN WINDOW PER TEST — the cap is a 60-second count and the
            # burst store a 60-second memory, and a suite runs many tests
            # inside one second (`test_damper.setUp`'s own reasoning).
            cur.execute("DELETE FROM intake_meta.content_keys")
            cur.execute("DELETE FROM spine.intake_overflow")
            cur.execute("DELETE FROM spine.staging_quarantine")
            # NOT `spine.event_staging` (2026-10-12, STAGING-1, maker 5100):
            # 0131 keeps every staged event, the owner's DELETE included.
            # Nothing here needs it empty — the cap counts reports, and
            # every staging read (`_staged_readmit`) keys on the test's own
            # quarantine_id; `_sealed_readmit` and the chain reads key on
            # the quarantine_id or the test's own card.
            cur.execute("DELETE FROM spine.reports")
            cur.execute("DELETE FROM spine.dek_registry")
            cur.execute("DELETE FROM spine.cards")

    # ── fixtures ─────────────────────────────────────────────────────────
    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _the_window_rolls(self):
        """SIXTY SECONDS PASS — the cap counts `received_at` inside a
        60-second window, so the reports that filled it stop pressing on the
        door once the window moves past them. Simulated by clearing them
        rather than by sleeping a minute per witness.

        It is made EXPLICIT rather than left as fixture leftovers, because
        whether the window has room is the whole subject of
        `test_the_CAP_still_BINDS_on_re_entry_and_the_word_is_OVERFLOWED` —
        a witness that re-admits into a window it did not deliberately
        choose is measuring the fixture's timing, not the law.
        """
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM intake_meta.content_keys")
            # (staged events are kept by 0131 and never counted by the cap;
            # see `setUp`)
            cur.execute("DELETE FROM spine.reports")
            cur.execute("DELETE FROM spine.dek_registry")
            cur.execute("DELETE FROM spine.cards")

    def _fill_the_window(self, channel="member_web"):
        """Take the channel to its cap, so the next arrival OVERFLOWS."""
        for i in range(ADMISSION["unverified_per_window"]):
            submit_report(self.conn, tenant_id=T1, source_channel=channel,
                          reporter_ref="filler-a@example.edu",
                          verification_tier="unverified",
                          content_text=f"A quiet report about corridor {i}.",
                          provenance={"source": channel, "chain": "direct"})

    def _destroyed_lawful_report(self, *, channel="member_sms",
                                 text=SMOKE, reporter=REPORTER,
                                 provenance=None):
        """**THE P1'S SHAPE, THROUGH THE PRODUCTION WRITER.** A lawful report
        is queued past the cap, and the drain's poison writer files it under a
        reason that blames the data — while nothing is wrong with the data.

        The `mock.patch` reaches ONLY `intake_report`, so
        `damper._drain_locked`'s real `except` arm, its real quarantine
        INSERT and its real DELETE all run: what is faked is the failure, not
        the destruction. Returns the quarantine_id.
        """
        self._fill_the_window(channel)
        out = submit_report(
            self.conn, tenant_id=T1, source_channel=channel,
            reporter_ref=reporter, verification_tier="unverified",
            content_text=text,
            provenance=provenance or {"source": channel, "chain": "twilio"})
        self.assertEqual(out["disposition"], "overflowed",
                         "the fixture's report was not queued, so the drain "
                         "has nothing to destroy")
        with mock.patch("packages.spine.intake.damper.intake_report",
                        side_effect=ValueError("the store refused it")):
            damper.drain_overflow(self.conn, tenant_id=T1,
                                  source_channel=channel, limit=5)
        rows = self._q("SELECT quarantine_id, reason FROM "
                       "spine.staging_quarantine WHERE tenant_id = %s", T1)
        self.assertEqual(len(rows), 1,
                         "the production writer did not dead-letter the "
                         "report, so this witness measures nothing")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.reports WHERE "
                    "content_text = %s", text)[0][0], 0,
            "the report survived the destruction, so there is nothing to "
            "put back")
        # …and then the operator comes to look, a window later.
        self._the_window_rolls()
        return str(rows[0][0]), rows[0][1]

    def _sign_in(self, handle=OPERATOR):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _readmit(self, quarantine_id, **body):
        return self.client.post(
            f"/api/console/quarantine/{quarantine_id}/readmit", json=body)

    def _read(self):
        return read_quarantine(self.conn, tenant_id=T1).quarantined

    # ── 1 · THE ARC'S OWN WITNESS ────────────────────────────────────────
    def test_a_DESTROYED_report_is_SEEN_and_a_NAMED_HUMAN_LANDS_it(self):
        """**THE WHOLE ARC, END TO END.** A member's emergency report is
        destroyed by the machine under a reason false about it; it is
        INVISIBLE to everything in the repo; the operator surface now shows
        it; a NAMED HUMAN puts it back through the route; and it becomes a
        real report on the desk.

        RED-first (before this arc): `read_quarantine` did not exist —
        nothing in `packages/` or `web/` could SELECT this table at all — and
        `POST /api/console/quarantine/{id}/readmit` answered 404 from
        FastAPI's router, so a destroyed emergency report could only be
        recovered by a hand-written UPDATE nobody would know to write.

        SABOTAGE (`_OPEN`'s `reconciled_at IS NULL` dropped): the row still
        appears here — this witness cannot see that one, and
        `test_a_SECOND_readmit_REFUSES_409_and_the_row_LEAVES_the_surface`
        is where it reddens. SABOTAGE (the act calls `intake_report` instead
        of `submit_report`): green here and RED in the cap witness, which is
        why both exist."""
        qid, reason = self._destroyed_lawful_report()
        self.assertEqual(reason, "undrainable intake_overflow row: ValueError")

        # (a) IT IS VISIBLE, and it carries what an operator judges by.
        seen = {r.quarantine_id: r for r in self._read()}
        self.assertIn(qid, seen, "the destroyed report is invisible — the "
                                 "table still has no reader")
        row = seen[qid]
        self.assertEqual(row.reason, reason,
                         "the machine's own recorded reason was re-worded; "
                         "an operator can only catch a FALSE reason by "
                         "reading what the machine actually claimed")
        self.assertEqual(row.claimed_channel, "member_sms")
        self.assertEqual(row.claimed_tier, "unverified")
        self.assertEqual(row.claimed_lane, "tripwire_lexicon",
                         "the destroyed report is not shown in the EMERGENCY "
                         "lane — the loudest fact on this surface")
        self.assertTrue(row.readmittable)

        # (b) A NAMED HUMAN PUTS IT BACK, THROUGH THE ROUTE.
        self._sign_in()
        r = self._readmit(qid, reason="0100 destroyed it; the reason is false")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        self.assertEqual(r.json()["readmitted_by"], OPERATOR,
                         "the record does not name the SESSION's operator")

        # (c) IT IS A REPORT — on the desk, in the emergency lane.
        landed = self._q(
            "SELECT source_channel, verification_tier, intake_priority, "
            "reporter_ref FROM spine.reports WHERE content_text = %s", SMOKE)
        self.assertEqual(len(landed), 1,
                         "the re-admitted report never became a report")
        self.assertEqual(landed[0], ("member_sms", "unverified",
                                     "tripwire_lexicon", REPORTER))

        # (d) …and the row leaves the surface, with the human on it.
        self.assertNotIn(qid, {q.quarantine_id for q in self._read()})
        self.assertEqual(
            self._q("SELECT reconciled_by, reconciled_reason FROM "
                    "spine.staging_quarantine WHERE quarantine_id = %s",
                    qid)[0],
            (OPERATOR, "0100 destroyed it; the reason is false"))

    # ── 2 · THE PERSON-DATA DECISION, ASSERTED ───────────────────────────
    def test_the_READ_serves_NO_person_data_though_the_PAYLOAD_holds_it(self):
        """**THE DECLARED DECISION, HELD BY A TEST.** The quarantine payload
        holds the reporter's own words and their contact — the read is proven
        to carry NEITHER, and the assertion is not vacuous because the same
        test reads both straight out of the row it is about.

        WHY: 0015 denies `spine_console_reader` the `reporter_ref` column so
        a reporter-identifying field is unreachable from a console
        projection, and `console.queue` shows content only under
        `content_withheld` — a judgment a row that never became a report has
        no way to make.

        SABOTAGE (add `content_text` or `reporter_ref` to `QuarantinedRow`
        and populate it): RED here on both legs. SABOTAGE (`extra="forbid"`
        removed from the model): still RED, because this asserts the serialized
        answer and not the schema."""
        qid, _ = self._destroyed_lawful_report()
        stored = self._q("SELECT staging_row FROM spine.staging_quarantine "
                         "WHERE quarantine_id = %s", qid)[0][0]
        self.assertEqual(stored["payload"]["content_text"], SMOKE,
                         "the payload does not hold the words, so this "
                         "witness cannot prove they are withheld")
        self.assertEqual(stored["payload"]["reporter_ref"], REPORTER,
                         "the payload does not hold the contact, so this "
                         "witness cannot prove it is withheld")

        served = read_quarantine(self.conn, tenant_id=T1).model_dump_json()
        self.assertNotIn(SMOKE, served,
                         "the reporter's own words are served to the seat — "
                         "unshielded, on a row that never got a shield level")
        self.assertNotIn(REPORTER, served,
                         "the reporter's contact is served to the seat — the "
                         "field 0015 denies the console's own role")
        self.assertNotIn("content_text", served)
        self.assertNotIn("reporter_ref", served)
        # …and the lane, which IS derived from those words, still arrives:
        # the words are read into the process and never leave it.
        self.assertEqual(self._read()[0].claimed_lane, "tripwire_lexicon")

    # ── 3 · THE FOLD'S ROW IS SEEN AND IS NOT A REPORT ───────────────────
    def test_a_FOLD_shaped_row_is_VISIBLE_and_REFUSES_re_admission(self):
        """`store/fold.py` quarantines an UNFOLDABLE STAGED EVENT — a
        different shape entirely, with no `source` key. It is equally
        invisible in the repo today, so the read SHOWS it; it is not a
        report, so the act REFUSES it rather than fabricating one out of an
        event.

        SABOTAGE (`readmittable` hardcoded true / the act's `source` check
        deleted): the act runs `submit_report` on `{staging_id, card_id,
        literal, payload}` — `_validate` refuses the missing channel, so the
        visible symptom is a 409 either way, but the SENTENCE stops naming
        the shape and the surface starts offering an act that can never
        work. Both legs below go RED."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, "
                "staging_row, reason) VALUES (%s, %s, %s) "
                "RETURNING quarantine_id",
                (T1, json.dumps({
                    "staging_id": str(uuid.uuid4()), "card_id": None,
                    "literal": "report.received", "payload": {"channel": "x"}}),
                 "unfoldable staging row: DataError"))
            qid = str(cur.fetchone()[0])
        row = {r.quarantine_id: r for r in self._read()}[qid]
        self.assertIsNone(row.source,
                          "a fold-shaped row is claiming an intake source")
        self.assertFalse(row.readmittable,
                         "the surface would offer a re-admission that can "
                         "only fabricate a report out of a staged event")
        self._sign_in()
        r = self._readmit(qid, reason="worth a try")
        self.assertEqual(r.status_code, 409, r.text)
        self.assertIn("not a queued report", r.json()["detail"])
        self.assertIsNone(
            self._q("SELECT reconciled_at FROM spine.staging_quarantine "
                    "WHERE quarantine_id = %s", qid)[0][0],
            "a refused re-admission left the row marked handled")

    # ── 4 · THE CAP DECIDES AGAIN ────────────────────────────────────────
    def test_the_CAP_still_BINDS_on_re_entry_and_the_word_is_OVERFLOWED(self):
        """**A RE-ADMITTED REPORT DOES NOT JUMP THE QUEUE** (C4-3: *"re-entry
        respects the cap"*). The window is refilled between the destruction
        and the re-admission, so the payload goes back through the door with
        no headroom — and the honest answer is `overflowed`, which the route
        RETURNS rather than smoothing into success.

        RED-first: an act that called `intake_report` directly — the obvious
        shortcut, one function lower — lands this report on the desk past a
        full window, which is the cap multiplied by however many rows an
        operator re-admits.

        SABOTAGE (`submit_report` → `intake_report` in the act): the
        disposition reads `admitted` and the overflow row is absent. RED on
        both."""
        qid, _ = self._destroyed_lawful_report(channel="member_web",
                                               text="The east door is stuck.",
                                               reporter="m-a@example.edu")
        # the window that had room is full again by the time the human acts
        self._fill_the_window("member_web")
        self._sign_in()
        r = self._readmit(qid, reason="the reason recorded was false")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "overflowed", r.text)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.reports WHERE "
                    "content_text = %s", "The east door is stuck.")[0][0], 0,
            "the re-admitted report landed past a full window — the cap "
            "does not bind on re-entry")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.intake_overflow WHERE "
                    "payload->>'content_text' = %s",
                    "The east door is stuck.")[0][0], 1,
            "it is not visibly queued either, so it was lost twice")

    # ── 5 · THE received_at LAW ──────────────────────────────────────────
    def test_received_at_is_NOT_BACKDATED_and_the_REPORTERS_time_survives(
            self):
        """**0010's OWN LAW, DRIVEN THROUGH THE RE-ENTRY.** `intake.py`:
        *"Two different facts (when a person reported / when work reached the
        desk) cannot share one column."* `received_at` is the DESK-LOAD clock
        the rate limiter counts, so a re-admitted report's is THIS moment;
        the earlier moment lives in `provenance.time`, which is what §5.0
        asks that field to be.

        The original queue receipt is three days old and quarantine is two
        days old, so a backdate would be unmistakable.

        SABOTAGE (pass the quarantine clock as `received_at`): the first
        assertion goes RED, and the cap silently reopens at full rate for
        every re-admitted report — door F1's own measured failure.
        SABOTAGE (`provenance.setdefault` dropped from the act): the second
        goes RED and the entire dwell is erased."""
        qid, _ = self._destroyed_lawful_report()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.staging_quarantine SET created_at = "
                        "now() - interval '2 days' WHERE quarantine_id = %s",
                        (qid,))
            cur.execute("UPDATE spine.intake_overflow o SET enqueued_at = o.enqueued_at - interval '3 days', "
                        "drained_at = o.drained_at - interval '2 days' FROM spine.staging_quarantine q "
                        "WHERE q.tenant_id = %s AND q.quarantine_id = %s AND o.tenant_id = q.tenant_id "
                        "AND o.overflow_id = (q.staging_row->>'overflow_id')::uuid", (T1, qid))
        readmit_quarantined(self.conn, tenant_id=T1, quarantine_id=qid,
                            operator_ref=OPERATOR, reason="put it back")
        fresh, prov_old = self._q(
            "SELECT received_at > now() - interval '5 minutes', "
            "       (provenance->>'time')::timestamptz "
            "         < now() - interval '1 day' "
            "FROM spine.reports WHERE content_text = %s", SMOKE)[0]
        self.assertTrue(fresh,
                        "`received_at` was BACKDATED — the desk-load window "
                        "the cap counts now excludes this report, which is "
                        "the door that reopens at full rate")
        self.assertTrue(prov_old,
                        "the earlier moment was thrown away: `provenance.time` "
                        "reads as now, so the record says this report was "
                        "made the instant an operator happened to look")

    def test_readmit_uses_the_finished_queues_receipt_and_keeps_both_operator_clocks(self):
        qid, _ = self._destroyed_lawful_report()
        [(locator, quarantined_at)] = self._q(
            "SELECT staging_row->>'overflow_id', created_at FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND quarantine_id = %s", T1, qid)
        [(enqueued_at,)] = self._q(
            "UPDATE spine.intake_overflow SET enqueued_at = enqueued_at - interval '3 hours' "
            "WHERE tenant_id = %s AND overflow_id = %s AND drained_at IS NOT NULL "
            "RETURNING enqueued_at", T1, locator)

        self._sign_in()
        listing = self.client.get("/api/console/quarantine")
        self.assertEqual(listing.status_code, 200, listing.text)
        [entry] = [q for q in listing.json()["quarantined"] if q["quarantine_id"] == qid]
        self.assertEqual(datetime.fromisoformat(entry["quarantined_at"]), quarantined_at)
        [(started,)] = self._q("SELECT clock_timestamp()")
        result = self._readmit(qid, reason="Restore the fictional report")
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json()["disposition"], "admitted")
        [(received_at, origin)] = self._q(
            "SELECT received_at, (provenance->>'time')::timestamptz FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s", T1, result.json()["report_id"])
        self.assertGreaterEqual(received_at, started)
        self.assertEqual(origin, enqueued_at)
        [reversal] = self._staged_readmit(qid)
        self.assertEqual(datetime.fromisoformat(reversal["quarantined_at"]), quarantined_at)

    def _assert_readmitted_origin(self, qid, expected):
        self._sign_in()
        result = self._readmit(str(qid), reason="Restore the fictional report")
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json()["disposition"], "admitted")
        self.assertEqual(self._q(
            "SELECT (provenance->>'time')::timestamptz FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s", T1, result.json()["report_id"]), [(expected,)])

    def test_null_channel_time_uses_the_finished_queue_receipt(self):
        qid, _ = self._destroyed_lawful_report(
            provenance={"source": "member_sms", "chain": "twilio", "time": None})
        [(enqueued_at,)] = self._q(
            "SELECT o.enqueued_at FROM spine.staging_quarantine q JOIN spine.intake_overflow o "
            "ON o.tenant_id = q.tenant_id AND o.overflow_id = (q.staging_row->>'overflow_id')::uuid "
            "WHERE q.tenant_id = %s AND q.quarantine_id = %s AND o.drained_at IS NOT NULL", T1, qid)
        self._assert_readmitted_origin(qid, enqueued_at)

    def test_queue_receipt_survives_a_drain_transaction_that_started_before_enqueue(self):
        channel = "campus_email"
        self._fill_the_window(channel)
        with self.conn.transaction():
            [(started,)] = self._q("SELECT transaction_timestamp()")
            with psycopg.connect(db_util.DSN, autocommit=True) as writer:
                writer.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                queued = submit_report(
                    writer, tenant_id=T1, source_channel=channel, verification_tier="unverified",
                    reporter_ref="clock@example.edu", content_text="The fictional reading lamp is dim.",
                    provenance={"source": channel, "chain": "direct"})
            self.assertEqual(queued["disposition"], "overflowed")
            with mock.patch.object(damper, "intake_report", side_effect=ValueError("fictional transfer failure")):
                damper.drain_overflow(self.conn, tenant_id=T1, source_channel=channel, limit=1)
        [(qid, quarantined_at, enqueued_at)] = self._q(
            "SELECT q.quarantine_id, q.created_at, o.enqueued_at "
            "FROM spine.staging_quarantine q JOIN spine.intake_overflow o ON o.tenant_id = q.tenant_id "
            "AND o.overflow_id = (q.staging_row->>'overflow_id')::uuid "
            "WHERE q.tenant_id = %s AND o.overflow_id = %s AND o.drained_at IS NOT NULL",
            T1, queued["overflow_id"])
        self.assertEqual(quarantined_at, started)
        self.assertGreater(enqueued_at, quarantined_at)
        self._the_window_rolls()
        self._assert_readmitted_origin(qid, enqueued_at)

    def test_old_quarantine_envelopes_without_a_usable_queue_receipt_keep_their_time(self):
        self._sign_in()
        payload = dict(source_channel="campus_email", reporter_ref="clock@example.edu",
                       verification_tier="unverified",
                       provenance={"source": "campus_email", "chain": "direct"})
        [(removed,)] = self._q(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, drained_at) "
            "VALUES (%s, %s, now()) RETURNING overflow_id", T1,
            json.dumps({"source_channel": "campus_email"}))
        self.conn.execute("DELETE FROM spine.intake_overflow WHERE tenant_id = %s AND overflow_id = %s",
                          (T1, removed))
        for label, locator in (("no locator", {}), ("unusable old locator", {"overflow_id": "retired"}),
                               ("removed queue row", {"overflow_id": str(removed)})):
            with self.subTest(label=label):
                # Each envelope represents a distinct report, outside the repeat-text damper.
                words = f"A fictional studio lamp is dim. Fixture {label}."
                envelope = {"source": damper.INTAKE_SOURCE, "payload": {**payload, "content_text": words},
                            **locator}
                [(qid, quarantined_at)] = self._q(
                    "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason, created_at) "
                    "VALUES (%s, %s, 'fictional transfer failure', now() - interval '2 days') "
                    "RETURNING quarantine_id, created_at", T1, json.dumps(envelope))
                result = self._readmit(str(qid), reason="Restore the fictional report")
                self.assertEqual(result.status_code, 200, result.text)
                self.assertEqual(result.json()["disposition"], "admitted")
                self.assertEqual(self._q(
                    "SELECT (provenance->>'time')::timestamptz FROM spine.reports "
                    "WHERE tenant_id = %s AND report_id = %s", T1, result.json()["report_id"]),
                    [(quarantined_at,)])

    def test_the_REPORTERS_OWN_provenance_time_is_NEVER_OVERWRITTEN(self):
        """Where the channel gave a `time` of its own, §5.0 says it IS the
        time. The origin receipt fills only an absent or null channel time.

        SABOTAGE (`setdefault` → `[...] =`): RED — a relay's own timing is
        replaced by the moment we destroyed the report."""
        theirs = "2026-08-14T09:15:00+00:00"
        qid, _ = self._destroyed_lawful_report(
            provenance={"source": "member_sms", "chain": "twilio",
                        "time": theirs})
        readmit_quarantined(self.conn, tenant_id=T1, quarantine_id=qid,
                            operator_ref=OPERATOR, reason="put it back")
        self.assertEqual(
            self._q("SELECT provenance->>'time' FROM spine.reports "
                    "WHERE content_text = %s", SMOKE)[0][0], theirs)

    # ── 6 · THE LEXICON DECIDES AGAIN ────────────────────────────────────
    def test_the_LEXICON_decides_AGAIN_and_FLOORS_the_lane_UPWARD(self):
        """A row queued under an older lexicon carries an older lane. On
        re-entry `submit_report` recomputes it and `intake_report` FLOORS it
        upward against a fresh tripwire check — so a report the lexicon has
        since learned about comes back in the emergency lane, never in the
        one it was filed under.

        Driven the only honest way: the queued row's `priority` column says
        `normal` (the lane it was given), and the payload's words are
        emergency words. That is exactly the state a lexicon bump produces.

        **~~SABOTAGE (the act passes a stored priority through instead of
        letting the arrival path recompute): RED~~ — RETIRED 2026-08-21 (the
        re-door's quarantine F-8), because that mutation is VACUOUS and the
        door drove it.** It is not even constructible as written:
        `readmit_quarantined` passes `submit_report` no priority at all, so
        there is nothing to pass through. And if one were forced through, the
        lane still lands `tripwire_lexicon`, because the property has TWO
        independent legs on this path — `submit_report` recomputes
        `priority_of(content_text)` from the words, and `intake_report` then
        floors upward whatever it was handed (`intake.py`: `if hit and
        intake_priority != "tripwire_lexicon"`). Blinding either leg alone
        leaves the other, and this test stays green.

        **WHAT THIS TEST ACTUALLY HOLDS, then, is the end-to-end property and
        not a claim about which leg holds it**: a row filed under a stale lane
        comes back in the emergency lane. THE MUTATION THAT REDDENS IT is
        blinding BOTH legs — drop `intake.py`'s floor AND make `submit_report`
        carry the stored `normal` through — at which point the re-admitted
        emergency lands at the bottom of §5.1a(iv)'s ordering. A one-leg
        mutation belongs to whichever leg's own module owns it."""
        self._fill_the_window("member_web")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, 'normal') RETURNING overflow_id",
                (T1, json.dumps({
                    "source_channel": "member_web",
                    "reporter_ref": "m-b@example.edu",
                    "verification_tier": "unverified",
                    "content_text": SMOKE,
                    "provenance": {"source": "member_web",
                                   "chain": "direct"}})))
        with mock.patch("packages.spine.intake.damper.intake_report",
                        side_effect=ValueError("the store refused it")):
            damper.drain_overflow(self.conn, tenant_id=T1,
                                  source_channel="member_web", limit=5)
        qid = str(self._q("SELECT quarantine_id FROM "
                          "spine.staging_quarantine")[0][0])
        self._the_window_rolls()
        self.assertEqual(self._read()[0].claimed_lane, "tripwire_lexicon",
                         "the read shows the lane the row was FILED under "
                         "rather than the lane today's lexicon reads")
        readmit_quarantined(self.conn, tenant_id=T1, quarantine_id=qid,
                            operator_ref=OPERATOR, reason="put it back")
        self.assertEqual(
            self._q("SELECT intake_priority FROM spine.reports WHERE "
                    "content_text = %s", SMOKE)[0][0], "tripwire_lexicon")

    # ── 7 · THE REFUSALS ─────────────────────────────────────────────────
    def test_the_ROUTES_REFUSE_without_a_session_and_NAME_NOTHING(self):
        """**C4-3: *"behind require_operator"*.** Both the read and the act.
        The refusal is the acting plane's own flat sentence, and the body is
        checked for everything the surface exists to hold: the words, the
        contact, the reason, the channel. A 401 that leaked any of them would
        be the whole defect wearing a refusal.

        The assertion is not vacuous — the same fixture puts that exact
        payload behind the seat, and
        `test_a_DESTROYED_report_is_SEEN_and_a_NAMED_HUMAN_LANDS_it` reads it
        back with a cookie.

        RED-first: without `Depends(require_operator)` the read answers 200
        and publishes this campus's destroyed reports to a caller with no
        session."""
        qid, reason = self._destroyed_lawful_report()
        self.client.cookies.clear()
        r = self.client.get("/api/console/quarantine")
        self.assertEqual(r.status_code, 401, r.text)
        self.assertIn("no witnessed session", r.json()["detail"],
                      "a second refusal string here is a second contract to "
                      "keep in sync with the guard")
        for leak in (SMOKE, REPORTER, reason, "member_sms", qid):
            self.assertNotIn(leak, r.text,
                             f"the 401 carries {leak!r} — an unwitnessed "
                             "caller learns what this campus destroyed")
        a = self._readmit(qid, reason="let me in")
        self.assertEqual(a.status_code, 401, a.text)
        self.assertIsNone(
            self._q("SELECT reconciled_at FROM spine.staging_quarantine "
                    "WHERE quarantine_id = %s", qid)[0][0],
            "an unwitnessed caller re-admitted a report")

    def test_a_body_that_NAMES_AN_OPERATOR_is_REFUSED_not_reinterpreted(self):
        """`extra="forbid"` → 422, never a silent re-attribution: on the act
        whose whole accountability is WHO overruled the machine, quietly
        discarding the client's stated actor and recording the cookie-holder
        is the reinterpretation the covenant distrusts.

        SABOTAGE (`extra="forbid"` removed): the request SUCCEEDS and the
        smuggled name is dropped in silence — RED here."""
        qid, _ = self._destroyed_lawful_report()
        self._sign_in()
        r = self._readmit(qid, reason="put it back",
                          readmitted_by="somebody-else")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertIsNone(
            self._q("SELECT reconciled_at FROM spine.staging_quarantine "
                    "WHERE quarantine_id = %s", qid)[0][0])
        # …and the model itself refuses it, not merely this route's wiring.
        with self.assertRaises(Exception):
            ReadmitIn(reason="x", readmitted_by="somebody-else")

    def test_a_BLANK_reason_refuses_422_and_the_row_STAYS_ON_THE_SURFACE(
            self):
        """A whitespace-only reason is the same false record one space over
        from empty, and `Field(min_length=1)` cannot see it. Refused at the
        edge before the connection opens, and refused again by the act for
        any caller that does not come through the route.

        SABOTAGE (the `.strip()` guard removed from the route): a
        single-space reason reaches the act, which refuses it — so the
        SYMPTOM moves from 422 to 409 and the row still stands. Both legs
        below are asserted."""
        qid, _ = self._destroyed_lawful_report()
        self._sign_in()
        r = self._readmit(qid, reason="   ")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertIn(qid, {q.quarantine_id for q in self._read()})
        with self.assertRaises(ValueError):
            readmit_quarantined(self.conn, tenant_id=T1, quarantine_id=qid,
                                operator_ref=OPERATOR, reason=" ")

    def test_a_SECOND_readmit_REFUSES_409_and_NAMES_THE_FIRST_HUMAN(self):
        """**ONE ROW, ONE RE-ADMISSION.** A second attempt would mint a
        DUPLICATE report out of one person's one report — the harm this
        queue exists to end, doubled — so the CAS refuses it and the sentence
        names the OPERATOR who already acted, never the person.

        SABOTAGE (`AND reconciled_at IS NULL` dropped from the CAS): the
        second call SUCCEEDS, two reports carry one person's words, and the
        row's `reconciled_by` is silently overwritten. RED on all three legs
        below."""
        qid, _ = self._destroyed_lawful_report()
        self._sign_in()
        self.assertEqual(self._readmit(qid, reason="first").status_code, 200)
        again = self._readmit(qid, reason="second")
        self.assertEqual(again.status_code, 409, again.text)
        detail = again.json()["detail"]
        self.assertIn(OPERATOR, detail,
                      "the second operator is not told a colleague already "
                      "did this, so they record a judgment nobody needed")
        self.assertNotIn(SMOKE, detail,
                         "the 409 published the person's words")
        self.assertNotIn(REPORTER, detail,
                         "the 409 published the person's contact")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.reports WHERE "
                    "content_text = %s", SMOKE)[0][0], 1,
            "one person's one report became two reports")
        self.assertEqual(
            self._q("SELECT reconciled_reason FROM spine.staging_quarantine "
                    "WHERE quarantine_id = %s", qid)[0][0], "first",
            "the second attempt overwrote the first human's account")

    def test_a_CROSS_TENANT_row_is_the_FLAT_404_and_the_RIVAL_row_STANDS(
            self):
        """A witnessed seat at one campus must not learn that another campus
        is destroying member reports — so an absent id and a rival's id are
        ONE answer, and the rival's row is untouched by the attempt.

        SABOTAGE (the act's `tenant_id` predicate dropped from the CAS): the
        rival's row is re-admitted INTO THIS CAMPUS and the 404 becomes a
        200 — RED on both legs."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T2,))
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, "
                "staging_row, reason) VALUES (%s,%s,%s) RETURNING "
                "quarantine_id",
                (T2, json.dumps({
                    "source": "spine.intake_overflow",
                    "overflow_id": str(uuid.uuid4()),
                    "payload": {"source_channel": "member_web",
                                "reporter_ref": "rival-a@example.edu",
                                "verification_tier": "unverified",
                                "content_text": "A rival campus report.",
                                "provenance": {"source": "member_web",
                                               "chain": "direct"}}}),
                 "queue row names no usable source_channel"))
            rival = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

        self.assertNotIn(rival, {q.quarantine_id for q in self._read()},
                         "another campus's destroyed report is on this seat")
        self._sign_in()
        for target, label in ((rival, "the rival's row"),
                              (str(uuid.uuid4()), "an id that never existed")):
            with self.subTest(label):
                r = self._readmit(target, reason="put it back")
                self.assertEqual(r.status_code, 404, r.text)
                self.assertIn("does not say which", r.json()["detail"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T2,))
            cur.execute("SELECT reconciled_at FROM spine.staging_quarantine "
                        "WHERE quarantine_id = %s", (rival,))
            self.assertIsNone(cur.fetchone()[0],
                              "this campus's seat re-admitted another "
                              "campus's report")
            cur.execute("SELECT count(*) FROM spine.reports WHERE "
                        "content_text = %s", ("A rival campus report.",))
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    def test_a_payload_the_ARRIVAL_PATH_REFUSES_LEAVES_THE_ROW_OPEN(self):
        """**THE ONE THING WORSE THAN A DESTROYED REPORT IS A DESTROYED
        REPORT MARKED HANDLED.** A payload naming a channel this repo does
        not ratify cannot land, so `_validate` refuses it — and because the
        CAS and the re-entry share ONE transaction, the refusal rolls the
        mark back and the row stays visible.

        The row is minted through the real `sweep_unchanneled` writer, which
        is the only path that can still legitimately produce an
        unratifiable-channel row now that 0100 has covered the ratified set.

        SABOTAGE (the CAS committed before `submit_report` — two
        transactions instead of one): the row reads RECONCILED with no report
        behind it and vanishes from the surface forever. RED on the last two
        assertions."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, 'normal')",
                (T1, json.dumps({
                    "source_channel": "carrier_pigeon",
                    "reporter_ref": "m-c@example.edu",
                    "verification_tier": "unverified",
                    "content_text": "The pigeon route report.",
                    "provenance": {"source": "pigeon", "chain": "direct"}})))
        self.assertEqual(damper.sweep_unchanneled(self.conn, tenant_id=T1), 1)
        qid = str(self._q("SELECT quarantine_id FROM "
                          "spine.staging_quarantine")[0][0])
        self.assertEqual(self._read()[0].reason,
                         "queue row names no usable source_channel")
        self._sign_in()
        r = self._readmit(qid, reason="I think this is recoverable")
        self.assertEqual(r.status_code, 409, r.text)
        # Post-#3716: refusal names the offending field (`unknown source_channel`)
        # without echoing untrusted payload values (blocking PII / HostileRepr echo).
        self.assertIn("unknown source_channel", r.json()["detail"],
                      "the refusal does not say what is wrong with the "
                      "payload, so the operator cannot act on it")
        self.assertNotIn("carrier_pigeon", r.json()["detail"],
                         "the refusal must not echo untrusted source_channel values")
        self.assertIsNone(
            self._q("SELECT reconciled_at FROM spine.staging_quarantine "
                    "WHERE quarantine_id = %s", qid)[0][0],
            "a report that could not land was marked handled")
        self.assertIn(qid, {q.quarantine_id for q in self._read()},
                      "a report that could not land left the surface")

    # ── 8 · THE SCHEMA AND THE TRANSACTION ───────────────────────────────
    def test_the_SCHEMA_refuses_a_RECONCILE_with_NO_HUMAN_behind_it(self):
        """0101's `staging_quarantine_reconciled_together`. The Python
        refusal binds ONE caller; `reconciled_at` is a column any future
        sweeper, backfill or hand-run UPDATE can set, and a row that reads
        RECONCILED with nobody behind it takes a destroyed report off the
        surface with no one accountable.

        SABOTAGE (the CHECK dropped from 0101): every leg below succeeds and
        the table silently accepts an anonymous reconciliation."""
        qid, _ = self._destroyed_lawful_report()
        for label, sql in (
            ("no human at all",
             "UPDATE spine.staging_quarantine SET reconciled_at = now() "
             "WHERE quarantine_id = %s"),
            ("a name with no reason",
             "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
             "reconciled_by = 'ghost' WHERE quarantine_id = %s"),
            ("a whitespace name",
             "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
             "reconciled_by = '  ', reconciled_reason = 'why' "
             "WHERE quarantine_id = %s"),
            ("a whitespace reason",
             "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
             "reconciled_by = 'dean-rivera', reconciled_reason = ' ' "
             "WHERE quarantine_id = %s"),
            ("a human with no clock",
             "UPDATE spine.staging_quarantine SET reconciled_by = 'x', "
             "reconciled_reason = 'y' WHERE quarantine_id = %s"),
        ):
            with self.subTest(label), self.assertRaises(
                    psycopg.errors.CheckViolation):
                with self.conn.cursor() as cur:
                    cur.execute(sql, (qid,))

    def test_the_act_REFUSES_a_CALLER_OWNED_TRANSACTION(self):
        """ARC-β door P2-1's law, taken from `resolve_restore_reach_task`:
        inside a caller-owned transaction the CAS and the re-entry collapse
        to savepoints under somebody else's commit, and a rollback there
        leaves a row marked reconciled by a report that never landed.

        SABOTAGE (the autocommit guard deleted): the call proceeds and the
        atomicity this act claims is a property of whoever called it."""
        qid, _ = self._destroyed_lawful_report()
        owned = psycopg.connect(db_util.DSN, autocommit=False)
        try:
            with owned.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
            with self.assertRaises(ValueError) as caught:
                readmit_quarantined(owned, tenant_id=T1, quarantine_id=qid,
                                    operator_ref=OPERATOR, reason="put back")
            self.assertIn("AUTOCOMMIT", str(caught.exception))
        finally:
            owned.rollback()
            owned.close()
        self.assertIn(qid, {q.quarantine_id for q in self._read()})

    # ── 9 · THE SILENT ZERO ──────────────────────────────────────────────
    def test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY(self):
        """The table is FORCE-RLS. With `app.tenant_id` unset, a role that
        RLS binds returns EMPTY — and empty on THIS surface reads as *nothing
        was destroyed*, which is the most dangerous possible lie about a
        dead-letter. Both the read and the act refuse loudly, naming the GUC.

        SABOTAGE (`assert_session_tenant` removed from either): the read
        answers a calm empty list and the act answers a flat 404 for a row
        that is right there."""
        qid, _ = self._destroyed_lawful_report()
        blind = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            for label, call in (
                ("the read", lambda: read_quarantine(blind, tenant_id=T1)),
                ("the act", lambda: readmit_quarantined(
                    blind, tenant_id=T1, quarantine_id=qid,
                    operator_ref=OPERATOR, reason="put it back")),
            ):
                with self.subTest(label), self.assertRaises(ValueError) as c:
                    call()
                self.assertIn("app.tenant_id", str(c.exception))
        finally:
            blind.close()

    # ── 10 · THE ROLE WALL, MEASURED ─────────────────────────────────────
    def test_spine_console_reader_is_DENIED_on_the_quarantine_table(self):
        """WHY this read runs as the connected role with its tenant predicate
        written out, rather than through a `console.` DEFINER view: the
        console reader has no grant on this base table, and minting a view
        over it is a migration this arc may not write.

        Recorded as a MEASUREMENT so the next hand does not assume a grant
        exists — and so the day one is added, this witness says so."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT has_table_privilege('spine_console_reader', "
                        "'spine.staging_quarantine', 'SELECT')")
            self.assertFalse(
                cur.fetchone()[0],
                "spine_console_reader now holds SELECT on the quarantine — "
                "the read's own docstring says it does not, and a false "
                "measurement in a docstring is how the next reader builds on "
                "a grant nobody reviewed")

    # ── 11 · THE SEAT SEES IT ────────────────────────────────────────────
    def test_a_SIGNED_IN_seat_SEES_the_dead_letter(self):
        """THE POSITIVE CONTROL, and it is load-bearing: a route that refused
        EVERYONE would pass the 401 witness green while the dead-letter
        stayed exactly as unreadable as it was before this arc — which is
        worse than the leak the gate closes."""
        qid, _ = self._destroyed_lawful_report()
        self._sign_in()
        r = self.client.get("/api/console/quarantine")
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()["quarantined"]
        self.assertEqual([q["quarantine_id"] for q in body], [qid])
        self.assertEqual(body[0]["claimed_lane"], "tripwire_lexicon")
        self.assertNotIn(SMOKE, r.text)
        self.assertNotIn(REPORTER, r.text)

    def test_the_read_is_NEWEST_FIRST_and_an_EMPTY_read_is_NOT_a_miss(self):
        """Newest first (the founder's own word), because this queue's
        subject is a DEFECT: the rows arriving now are the ones a live bug is
        producing. And an empty answer is §7.1's calm best-state, never a
        LookupError — the machine has destroyed nothing.

        SABOTAGE (`DESC` dropped): the order inverts and RED."""
        self.assertEqual(self._read(), [],
                         "an empty quarantine did not read as empty")
        ids = []
        with self.conn.cursor() as cur:
            for n in range(3):
                cur.execute(
                    "INSERT INTO spine.staging_quarantine (tenant_id, "
                    "staging_row, reason, created_at) VALUES "
                    "(%s,%s,%s, now() - make_interval(mins => %s)) "
                    "RETURNING quarantine_id",
                    (T1, json.dumps({"source": "x"}),
                     f"row {n}", n * 10))
                ids.append(str(cur.fetchone()[0]))
        self.assertEqual([q.quarantine_id for q in self._read()], ids,
                         "the dead-letter is not newest-first")

    # ── 11 · C5-7 · THE REVERSAL ENTERS THE SEALED CHAIN ─────────────────
    #
    # **FOUNDER RULING C5-7 (THE FIFTH COUNCIL, 2026-08-14), verbatim:** *"MINT
    # `quarantine.readmitted` — a named human's reversal of the machine's
    # destruction belongs in the sealed chain, not only on the row."*
    #
    # 0101 predicted this migration's exact shape and refused to write it
    # ("minting it is his act, not this migration's"). He has said it, so
    # these are the witnesses for the word: it exists with his ruling on it,
    # a re-admission seals it ONCE, it FOLDS as a HUMAN's act on the card the
    # re-entry minted, a refused re-entry seals NOTHING, and the one branch
    # that still cannot seal is pinned as a declared limit rather than left
    # to be discovered.

    def _staged_readmit(self, quarantine_id):
        return [r[0] for r in self._q(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'quarantine.readmitted' AND "
            "payload->>'quarantine_id' = %s", T1, str(quarantine_id))]

    def _sealed_readmit(self, quarantine_id):
        """The FOLDED record — the chain's own rows, never staging. Staging
        proves the act wrote something; only this proves it became the
        sealed record a verifier reads."""
        return self._q(
            "SELECT actor_type, actor_ref, payload, card_id FROM "
            "spine.events WHERE tenant_id = %s AND "
            "literal = 'quarantine.readmitted' AND "
            "payload->>'quarantine_id' = %s", T1, str(quarantine_id))

    def test_the_MINTED_WORD_exists_and_carries_HIS_RULING(self):
        """The word is in the closed vocabulary, in its own namespace, and
        its note names the sitting that authorised it — the 0084/0094/0095
        precedent (`test_assignment_words.py`'s own first assertion).

        A literal minted with no ruling recorded beside it is vocabulary a
        build granted itself, and this table is INSERT-only: there is no
        second chance to say who asked for the word.

        RED-first: before 0102 the SELECT returned no row at all."""
        rows = self._q(
            "SELECT namespace, added_version, note FROM spine.event_literals "
            "WHERE literal = 'quarantine.readmitted'")
        self.assertEqual(len(rows), 1,
                         "quarantine.readmitted is not in the closed literal "
                         "table — the seal below can only be quarantined")
        namespace, version, note = rows[0]
        self.assertEqual(namespace, "quarantine",
                         "the word is filed under another namespace, so "
                         "0002's card_scope would judge it by the wrong name")
        self.assertEqual(version, "v1-c5-7")
        self.assertIn("C5-7 ratified 2026-08-14", note,
                      "the minted word carries no record of the ruling that "
                      "authorised it")
        # THE NAMESPACE IS EXACTLY ONE WORD WIDE. A second quarantine literal
        # arriving unnoticed would mean an act nobody ruled on got a seal.
        self.assertEqual(
            [r[0] for r in self._q(
                "SELECT literal FROM spine.event_literals WHERE "
                "namespace = 'quarantine' ORDER BY literal")],
            ["quarantine.readmitted"])

    def test_the_REVERSAL_SEALS_and_the_chain_shows_the_HUMAN_beside_the_REPORTER(
            self):
        """**THE WITNESS C5-7 EXISTS FOR.** A named human puts a destroyed
        report back, and the permanent record says a HUMAN did it — beside
        the `report.received` whose actor is the REPORTER, on the SAME card.

        Before this arc the chain held only that second row, so a report the
        machine destroyed and an operator rescued was indistinguishable from
        an ordinary arrival, and the human's judgment lived only on
        `reconciled_by` — a column on a mutable table that no verifier reads
        and no export carries.

        **AND IT FOLDS.** Staging proves the act wrote something; only
        `fold_staging` proves it became the sealed record. It folds
        `actor_type = 'human'` (never `system_job`, never the reporter) and
        CARD-SCOPED against the card the re-entry minted — `quarantine` is
        not one of 0002's four system-scoped namespaces, so a card-free seal
        would be REFUSED by `card_scope` and quarantined instead of sealed.

        The seal also carries THE MACHINE'S OWN RECORDED REASON unchanged,
        which is the whole point of the pair: the chain holds what the
        machine CLAIMED beside the human's overruling of it.

        RED-first (before 0102 + the act's staging INSERT): no
        `quarantine.readmitted` row exists in `spine.event_literals`, so the
        staging INSERT is refused by `event_staging_literal_fkey`; with the
        INSERT itself absent, `_sealed_readmit` returns [] and the chain is
        SILENT about the reversal.

        SABOTAGE (drop the staging INSERT): driven — `AssertionError: 0 !=
        1 : the re-admission staged no seal … the chain says only that a
        report arrived`. It stops at the FIRST assertion below the
        disposition, which is what unittest does; the claim is not that
        every later line is separately exercised."""
        qid, machine_reason = self._destroyed_lawful_report()
        self._sign_in()
        r = self._readmit(qid, reason="the recorded reason was false about "
                                      "this payload — it is an emergency")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        card_id = str(self._q(
            "SELECT card_id FROM spine.reports WHERE content_text = %s",
            SMOKE)[0][0])

        # ONE seal, staged by the act itself.
        staged = self._staged_readmit(qid)
        self.assertEqual(len(staged), 1,
                         "the re-admission staged no seal — a named human "
                         "reversed the machine's destruction and the chain "
                         "says only that a report arrived")

        from packages.spine.store.fold import fold_staging
        fold_staging(self.conn, tenant_id=T1)
        sealed = self._sealed_readmit(qid)
        self.assertEqual(len(sealed), 1,
                         "the seal did not fold into the chain — it was "
                         "refused and quarantined, or it never landed")
        actor_type, actor_ref, payload, sealed_card = sealed[0]
        # **⚑ AND THIS ASSERTION IS LOAD-BEARING BEYOND THIS TEST — the
        # C5-7 door's finding, docketed at `store/fold.py`'s own line.** The
        # fold DEFAULTS a missing `_actor` to `system_job`/`unattributed`
        # rather than refusing it, so dropping the key at any producer of a
        # HUMAN-act literal re-attributes that act to the machine and folds
        # green. This catches it for one literal; nothing structural forces
        # the class, and the cure is a production change with its own door.
        self.assertEqual(actor_type, "human",
                         "the reversal folded as something other than a "
                         "human's act — the whole subject of the word is "
                         "that a PERSON overruled the machine")
        self.assertEqual(actor_ref, OPERATOR,
                         "the seal names somebody other than the operator "
                         "the session witnessed")
        self.assertEqual(str(sealed_card), card_id,
                         "the seal is not on the card the re-entry minted, "
                         "so the reversal and the arrival it produced are "
                         "on two different chains")
        self.assertEqual(payload["readmitted_by"], OPERATOR)
        self.assertIn("emergency", payload["readmitted_reason"],
                      "the human's own words are not in the record, so the "
                      "judgment cannot be reviewed from the chain")
        self.assertEqual(payload["reason"], machine_reason,
                         "the MACHINE's recorded reason is not carried "
                         "through — the chain cannot show what was "
                         "overruled")
        self.assertEqual(payload["quarantine_id"], str(qid))

        # THE HUMAN STANDS BESIDE THE REPORTER, ON ONE CARD. This is the
        # ruling's own sentence as an assertion: before it, this card's chain
        # named only the person who reported.
        received = self._q(
            "SELECT actor_type, actor_ref FROM spine.events WHERE "
            "tenant_id = %s AND card_id = %s AND literal = 'report.received'",
            T1, card_id)
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0], ("human", REPORTER),
                         "report.received no longer names the reporter — the "
                         "two acts would then be indistinguishable again, "
                         "from the other direction")

        # NO PERSON-DATA IN THE PERMANENT RECORD (§5.7's envelope law).
        blob = json.dumps(payload)
        self.assertNotIn(SMOKE, blob,
                         "the reporter's WORDS are in the sealed payload — "
                         "person-data by ref only, and this is the one "
                         "record that cannot be unwritten")
        self.assertNotIn(REPORTER, blob,
                         "the reporter's CONTACT is in the sealed payload")

    def test_a_SECOND_readmit_SEALS_NOTHING(self):
        """The CAS refuses the second attempt, so the seal is written ONCE —
        the `restore_reach.resolved` property ("a second resolve moves
        nothing and seals nothing"), which matters more here: two seals would
        record two reversals of one destruction, on a card that holds one
        person's one report.

        **TWO SABOTAGES, EACH NAMED WHERE IT ACTUALLY LANDS — corrected
        after the C5-7 door.** The first draft said *"stage the seal outside
        `if row is None`'s guard — i.e. before the CAS: two seals, and
        RED"*, which is not constructible (the seal needs the card
        `submit_report` returns, so nothing can put it before the CAS
        decides) — the same unfalsifiable class the door caught one test
        down. Both replacements below were DRIVEN in a clone, and they
        redden DIFFERENT lines, which is the whole point of naming them
        separately:

          * drop `AND reconciled_at IS NULL` from the CAS → the second
            attempt SUCCEEDS and this stops at its FIRST assertion:
            `AssertionError: 200 != 409`. The seal count is never reached,
            so that mutation does NOT exercise this test's seal claim —
            said out loud rather than left to be assumed.
          * stage the seal before `submit_report` (card-free, the shape a
            builder covering the overflow branch would write) → the second
            attempt still 409s, so the seal line IS reached, and the FIRST
            re-admission has left two:
            `AssertionError: 2 != 1 : a refused second re-admission still
            sealed — the chain records a reversal that did not happen`.

        (The sibling `test_a_SECOND_readmit_REFUSES_409_and_NAMES_THE_FIRST_
        HUMAN` owns the CAS mutation properly, on the row's half.)"""
        qid, _ = self._destroyed_lawful_report()
        self._sign_in()
        self.assertEqual(self._readmit(qid, reason="put it back").status_code,
                         200)
        second = self._readmit(qid, reason="putting it back again")
        self.assertEqual(second.status_code, 409, second.text)
        self.assertEqual(len(self._staged_readmit(qid)), 1,
                         "a refused second re-admission still sealed — the "
                         "chain records a reversal that did not happen")

    def test_a_REFUSED_re_entry_leaves_NO_SEAL_IN_THE_CHAIN(self):
        """A payload the arrival path refuses reaches no seal at all: the
        chain must carry no reversal for a report that never re-entered,
        which would be the record asserting an act the world never saw.

        **WHAT THIS DOES *NOT* PROVE, corrected after the C5-7 door caught
        it claiming otherwise.** Its first draft said *"THE SEAL IS INSIDE
        THE ACT'S TRANSACTION, and this is what proves it"* and predicted
        *"SABOTAGE: stage the seal after `conn.transaction()` closes — the
        seal survives the rollback and RED"*. **Both sentences were false,
        and the door ran the sabotage to show it: 24/24 OK and the full
        oracle GREEN.** On this path `submit_report` RAISES, the exception
        leaves the `with` block, and a hoisted seal NEVER EXECUTES — so
        this witness cannot tell inside from outside. It measures the
        REFUSAL, not the boundary. That is the vacuous-witness class: a true
        assertion sold as proof of a property it cannot reach.

        The boundary has its own witness now —
        `test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK` — which makes
        the SEAL'S OWN write fail so everything before it runs for real.
        This one keeps the narrower claim it can actually hold.

        SABOTAGE, and it is one somebody would really reach for — stage the
        seal BEFORE `submit_report` instead of after it (card-free, since no
        card exists yet), which is the shape a builder trying to cover the
        overflow branch would write: the seal then records the operator's
        INTENT rather than the act's completion, a report that never landed
        carries a reversal, and this goes RED. Driven, not predicted:
        `AssertionError: Lists differ: [{'quarantine_id': …,
        'readmitted_by': 'dean-rivera'}] != []`."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "priority) VALUES (%s, %s, 'normal')",
                (T1, json.dumps({
                    "source_channel": "carrier_pigeon",
                    "reporter_ref": "m-d@example.edu",
                    "verification_tier": "unverified",
                    "content_text": "The second pigeon report.",
                    "provenance": {"source": "pigeon", "chain": "direct"}})))
        self.assertEqual(damper.sweep_unchanneled(self.conn, tenant_id=T1), 1)
        qid = str(self._q("SELECT quarantine_id FROM "
                          "spine.staging_quarantine")[0][0])
        self._sign_in()
        self.assertEqual(self._readmit(qid, reason="worth a try").status_code,
                         409)
        self.assertEqual(self._staged_readmit(qid), [],
                         "a re-entry that never landed left a seal claiming "
                         "a named human put a report back")

    def test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK(self):
        """**THE TRANSACTION BOUNDARY, WITNESSED WHERE IT CAN ACTUALLY BE
        SEEN** — the C5-7 door's cure for the vacuous witness above.

        To measure whether the seal shares the act's transaction, the seal
        itself has to be the thing that FAILS. Every other failure on this
        path aborts before the seal is reached, so no assertion about it can
        tell inside from outside. Here `json.dumps` refuses THIS payload and
        only this payload — matched on `readmitted_by`, a key no other dict
        in the module carries — so the CAS, `submit_report`, the card, the
        report and `report.received` all execute FOR REAL, and the only
        thing that breaks is the writing of the seal.

        Then the question is simply: what survived?

          * **INSIDE the transaction** (the built form): everything rolls
            back together. The row is still OPEN and still on the operator's
            surface, no report reached the desk, no card was minted, and the
            human can try again.
          * **OUTSIDE it** (the seal hoisted past `conn.transaction()`): the
            CAS and the re-entry are ALREADY COMMITTED. The row reads
            RECONCILED, the report is on the desk, and the chain is
            PERMANENTLY silent about the reversal — the human cannot even
            retry, because the CAS now answers 409 naming them. That is the
            torn state C5-7 exists to make impossible, and it is strictly
            worse than never having sealed at all.

        RED-first, driven in a clone: with the seal hoisted out of the
        `with` block this fails on the first assertion —
        `AssertionError: … != None : the CAS COMMITTED without its seal`.
        """
        qid, _ = self._destroyed_lawful_report()
        real_dumps = damper.json.dumps

        def refuse_the_seal(obj, *a, **k):
            # ONLY the seal. `readmitted_by` appears in no other payload
            # this module serialises, so nothing before the seal is touched
            # and the act runs to its last statement.
            if isinstance(obj, dict) and "readmitted_by" in obj:
                raise RuntimeError("the seal could not be written")
            return real_dumps(obj, *a, **k)

        with mock.patch.object(damper.json, "dumps", refuse_the_seal):
            with self.assertRaises(RuntimeError):
                readmit_quarantined(
                    self.conn, tenant_id=T1, quarantine_id=qid,
                    operator_ref=OPERATOR,
                    reason="the recorded reason was false about this payload")

        self.assertIsNone(
            self._q("SELECT reconciled_at FROM spine.staging_quarantine "
                    "WHERE quarantine_id = %s", qid)[0][0],
            "the CAS COMMITTED without its seal — the row says a named "
            "human put this report back and the chain will never say so, "
            "and the CAS now refuses the retry that would fix it")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.reports WHERE "
                    "content_text = %s", SMOKE)[0][0], 0,
            "the report reached the desk without the record of who put it "
            "there — the reversal is torn in the direction that cannot be "
            "undone")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.cards")[0][0], 0,
            "a card was minted and kept by a re-admission that failed — the "
            "re-entry did not roll back with the seal")
        self.assertEqual(self._staged_readmit(qid), [])
        # AND THE HUMAN CAN TRY AGAIN, which is the whole value of atomicity
        # here: the row is open, on the surface, and the CAS will take it.
        self.assertIn(qid, {q.quarantine_id for q in self._read()},
                      "the destroyed report left the operator's surface "
                      "without ever being re-admitted")

    def test_an_OVERFLOWED_re_entry_SEALS_NOTHING_and_the_LIMIT_IS_DECLARED(
            self):
        """**THE ONE BRANCH C5-7 DOES NOT REACH, PINNED AS A LIMIT RATHER
        THAN LEFT TO BE FOUND.**

        C4-3 ruled that a re-admitted report does not jump the queue: a full
        window answers `overflowed`, and that branch mints NO CARD — the card
        is born later, in whichever drain lands the row. `quarantine` is not
        one of 0002's four card-free namespaces, so `card_scope` refuses a
        card-free `quarantine.*` seal, and staging one anyway would be worse
        than silence: the fold would refuse it and QUARANTINE it — a
        dead-letter row about a dead-letter row, the re-admission's own
        record destroyed by the machinery it was recording.

        So the human's act on this branch stays on the row (0101), exactly as
        it did before 0102 — no worse than yesterday, and not yet what the
        ruling asks for. **⚑ HIS:** either `quarantine` joins 0002's
        card-free namespaces, or the seal rides the drain that mints the
        card. 0102's header carries both; neither is invented here.

        This test exists so that limit cannot be quietly closed OR quietly
        forgotten: it goes RED the day the overflow branch starts sealing,
        and whoever sees it should be reading a ruling."""
        qid, _ = self._destroyed_lawful_report(
            channel="member_web", text="The west stair light is out.",
            reporter="m-e@example.edu")
        self._fill_the_window("member_web")
        self._sign_in()
        r = self._readmit(qid, reason="the reason recorded was false")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "overflowed", r.text)
        self.assertEqual(
            self._staged_readmit(qid), [],
            "the overflow branch sealed — which is either the ruling this "
            "limit is waiting for (say so, and delete this test with it) or "
            "a card-free quarantine.* seal the fold will destroy")
        # THE ACT IS NOT LOST — it is on the row, which is the whole reason
        # this limit is survivable rather than a hole.
        reconciled_by, reconciled_reason = self._q(
            "SELECT reconciled_by, reconciled_reason FROM "
            "spine.staging_quarantine WHERE quarantine_id = %s", qid)[0]
        self.assertEqual(reconciled_by, OPERATOR)
        self.assertIn("false", reconciled_reason)


if __name__ == "__main__":
    unittest.main()
