"""#873: a notice the wire refuses never holds back another notice.

**WHO THIS IS FOR.** A resident whose routine notice was held overnight by
quiet hours. Before this cure, while one other notice on her campus carried
an approval whose seal does not hold, she was never sent hers: the morning
release (`notify/send.py::release_deferred`) met the refused notice first
(its rows carry no clock, and the release orders no clock first) and its
plain error left the loop, on every beat. The stranded-notice resume
(`worker.py::_resume_stranded`) stopped on it the same way.

**WHAT A SEAL THAT DOES NOT HOLD IS.** Waiting never cures one. The approvals
store is INSERT-only, so a seal over other bytes, another notice's content
under a valid hash, or an approval from before signed words stays exactly
that. The wire refuses each by name (`send.verified_signed_words`: `seal`,
`belt`, `legacy`). The cure isolates those refusals, by their type, from
every other notice. It writes the refusal onto the refused notice's own rows
once, and seals nothing: `delivery.release_refused`'s ratified meaning is
the stale-epoch refusal (0079's note), and widening it is the founder's
(#873, decision 3). A database error is not a refusal and is never
swallowed as one.

**HAND-MINTED, because no route can produce them:** the approve route always
computes the hash over the bytes it seals. Each refused seal here is the
INSERT-only store's only shape for a tamper or a legacy row
(`test_send_worker.py:737-827`, `test_notice_page_content.py::_hand_mint`).

**WHAT THIS MODULE DOES NOT YET WITNESS:** where the people a refused notice
was approved for are handed to a human. That needs a word the founder rules
(#873's design, its one framed decision), and no test here encodes a word
nobody ruled.

Fictional data only: the living loop's campus, its residents and numbers.
"""
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg

from packages.spine.notify import send
from packages.spine.notify.compose import artifact_hash
from packages.spine.tests import db_util
from packages.spine.tests import test_journey_3_recipient_guided as j3
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_notice_page_content as npc

T1, EP = loop.T1, loop.EP
WREN, OKAFOR = loop.WREN, loop.OKAFOR
RELEASE_REFUSED = "delivery.release_refused"
#: the artifact keys a seal from before signed words carries (D-086 piece 1)
LEGACY_KEYS = ("snapshot_id", "recipient_count", "criteria_version",
               "criteria_trace", "sample", "sample_suppressed", "k_threshold")


def _campus_at(hour, minute=0, days=1):
    """An instant on the living campus's own clock, `days` ahead, in UTC:
    23:30 is inside its quiet hours and noon is outside them (the campus
    clock the living loop seats, `test_living_loop.CAMPUS_TZ`)."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(loop.CAMPUS_TZ)
    at = datetime.now(tz).replace(hour=hour, minute=minute, second=0,
                                  microsecond=0) + timedelta(days=days)
    return at.astimezone(timezone.utc)


def _other_bytes(art):
    return art, artifact_hash({**art, "rendered_body": "other words"})


def _re_pointed(art):
    art["instruction"] = "A line this notice never carried."
    return art, None


def _legacy(art):
    return {k: art[k] for k in LEGACY_KEYS}, b"\x00" * 32


def _malformed(art):
    """Its signed words are there, but a field the seal's hash reads is not
    (#873 round one, the attack's P1: `artifact_hash` raises KeyError over
    the immutable row, which nothing classed)."""
    art = dict(art)
    del art["link_rule"]
    return art, b"\x00" * 32


#: the four refusals waiting never cures, each by its hand-minted shape
REFUSALS = (("seal", _other_bytes), ("belt", _re_pointed),
            ("legacy", _legacy), ("malformed", _malformed))


class _Refused(npc._Witness):
    """The change's acts and reads (`test_notice_page_content._Witness`),
    plus a draft at a chosen urgency, a beat on a chosen send clock, and the
    reads of a refusal's record."""

    def _drafted_at(self, what, urgency):
        card = self._report(f"{what}: the east stair of Loop Hall is dark "
                            f"and its exit sign is out "
                            f"({uuid.uuid4().hex[:6]}).")
        out = self._beat(sign=self.sign, urgency=urgency)
        self.assertEqual(out["errors"], {}, out)
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        return card, notice

    def _beat_at(self, send_clock, wire=None):
        return loop.worker.beat(self.conn, tenant_id=T1, adapter=wire,
                                sign=self.sign, now=loop.NOW,
                                send_clock=send_clock)

    def _frozen(self):
        """An epoch made stale while the notice stays in flight: §5.8's
        freeze, thrown through the console's own route (#483 composed:
        a notice past its own expiry is no longer that case, because the
        lifecycle organ ENDS a dispatching one before either loop meets
        it)."""
        self._sign_in()
        r = self.client.post(
            "/api/console/send-posture/freeze",
            json={"reason": "a burst main in the west quad: stop every "
                            "send until the crews report"})
        self.assertEqual(r.status_code, 200, r.text)

    def _record(self, notice):
        """What the refused notice's rows and the record say: the distinct
        `detail` of its queued rows, and how many `release_refused` seals
        name it (staged: the fold keeps every staged row, 0131)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT DISTINCT detail FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s AND state = 'queued'",
                        (T1, notice))
            details = sorted(d for (d,) in cur.fetchall())
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = %s "
                        "AND payload->>'notice_id' = %s",
                        (T1, RELEASE_REFUSED, notice))
            return details, cur.fetchone()[0]

    def _alarm(self, out, refused):
        """The beat still raises its alarm for each refused notice, on every
        beat, and the organ is not stopped: the dispatch organ's report is
        kept (its `released` list is there) and its error names every
        refused notice and the refusal's kind. It names no resident: no
        member ref, no number, no address."""
        self.assertEqual(set(out["errors"]), {"dispatch"}, out["errors"])
        alarm = out["errors"]["dispatch"]
        self.assertIn("released", out.get("dispatch", {}),
                      "the refusal stopped the dispatch organ")
        for kind, notice in refused:
            self.assertIn(f"notice {notice!r} ({kind})", alarm,
                          "the beat's alarm does not name a refused notice "
                          "and its kind")
        for person in (WREN, OKAFOR, loop.NADIA, loop.TAM):
            for nowhere in (person, EP[person], loop.MAIL[person]):
                self.assertNotIn(nowhere, alarm, "the alarm names a person")

    def _row_versions(self, notice):
        """Each queued row's `xmin`: Postgres gives a row a new one on every
        UPDATE, even one that writes the same value, so an unchanged set
        means nothing wrote the rows."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT delivery_id::text, xmin::text FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND notice_id = %s AND state = 'queued' "
                        "ORDER BY delivery_id", (T1, notice))
            return cur.fetchall()

    def _wire_says(self, notice):
        """The sentence the wire itself raises for this notice, through its
        own public door (`resume_send`, which refuses before it writes)."""
        with self.assertRaises(ValueError) as refused:
            send.resume_send(self.conn, tenant_id=T1, notice_id=notice,
                             adapter=j3.Phones())
        return str(refused.exception)


class HeldBesideEachRefusal(_Refused, unittest.TestCase):
    """Its own campus database: the held notice and one refused notice of
    each kind, five reports, under the intake damper's window."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    def test_a_held_notice_beside_EACH_refused_seal_is_released_and_each_refusal_is_recorded_ONCE(  # noqa: E501
            self):
        """Done-when 1 and 2, and the record a human reads.
        - A routine notice is approved and dispatched at night: held.
        - Beside it, one notice of each refused kind (`seal`, `belt`,
          `legacy`, `malformed`) reaches the wire and is refused.
        - At the campus's noon the held notice reaches her phone, and the
          beat still raises its alarm, naming each refused notice and its
          kind (today's only alarm for those people is kept).
        - Each refused notice's queued rows say, in `detail`, exactly what
          the wire says of it, and the refusal adds no seal: the one word
          that could carry it is ruled for the stale epoch alone.
        - A second noon beat changes nothing more: the same detail, still
          no seal, and the alarm raised again.
        - The card's ledger, the console's own read, carries no refusal
          seal. The notices read, as a signed-in operator sees it, shows the
          refused notice `dispatching` with its queued rows classed
          `did_not_go` and the refusal's kind, never `presumed`."""
        held_card, held = self._drafted_at("held", "routine")
        refused = [(cls, mutate, *self._drafted(f"refused-{cls}"))
                   for cls, mutate in REFUSALS]
        self._approve(held)
        phones = j3.Phones(refuse={EP[WREN]})
        night, noon = _campus_at(23, 30), _campus_at(12, 0, days=2)
        self.assertEqual(self._beat_at(night, phones)["errors"], {})
        self.assertEqual(self._tokens(held)[OKAFOR][2], "queued",
                         "precondition: quiet hours held the routine notice")
        self.assertNotIn(EP[OKAFOR], phones.got)
        for cls, mutate, card, notice in refused:
            self._hand_mint(card, notice, mutate)
        self._beat_at(night, phones)
        for cls, _, _, notice in refused:
            self.assertEqual(self._tokens(notice)[OKAFOR][2], "queued",
                             f"precondition: the {cls} notice was minted "
                             "and refused at the wire")
        out = self._beat_at(noon, phones)
        self.assertIn(EP[OKAFOR], phones.got,
                      "the held notice was never released beside a "
                      f"refused one: {out['errors']}")
        self._alarm(out, [(cls, notice) for cls, _, _, notice in refused])
        self.assertEqual(self._said_to(phones, OKAFOR)[0],
                         self._signed(held)[0])
        said = {notice: self._wire_says(notice)
                for _, _, _, notice in refused}
        for cls, _, _, notice in refused:
            with self.subTest(refused=cls):
                self.assertEqual(self._record(notice),
                                 ([f"release refused: {said[notice]}"], 0),
                                 "the refusal is not on its rows, or the "
                                 "refusal added a seal")
        released = {r["notice_id"]: r for r in out["dispatch"]["released"]}
        for cls, _, _, notice in refused:
            self.assertEqual(released.get(notice, {}).get("words_refused"),
                             cls, f"the release does not report the {cls} "
                             "refusal by its kind")
            self.assertNotIn("epoch_refused", released.get(notice, {}))
        # a second noon: nothing more is written or sealed.
        versions = {notice: self._row_versions(notice)
                    for _, _, _, notice in refused}
        again = self._beat_at(noon + timedelta(minutes=1), j3.Phones())
        for cls, _, _, notice in refused:
            self.assertEqual(self._row_versions(notice), versions[notice],
                             f"a second beat wrote the {cls} notice's rows "
                             "again")
        self._alarm(again, [(cls, notice) for cls, _, _, notice in refused])
        for cls, _, _, notice in refused:
            with self.subTest(again=cls):
                self.assertEqual(self._record(notice),
                                 ([f"release refused: {said[notice]}"], 0),
                                 "a second beat wrote or sealed")
        # what a human reads: the card's ledger and its notices.
        self._sign_in()
        for cls, _, card, notice in refused:
            with self.subTest(read=cls):
                ledger = self.client.get(
                    f"/api/console/cards/{card}/ledger")
                self.assertEqual(ledger.status_code, 200, ledger.text)
                seals = [e for e in ledger.json()["entries"]
                         if e["literal"] == RELEASE_REFUSED]
                self.assertEqual(seals, [], "the refusal added a seal "
                                 "under a word ruled for the stale epoch")
                read = self.client.get(f"/api/console/cards/{card}/notices")
                self.assertEqual(read.status_code, 200, read.text)
                [mine] = [n for n in read.json()["notices"]
                          if n["notice_id"] == notice]
                self.assertEqual(mine["state"], "dispatching")
                queued = [r for r in mine["deliveries"]
                          if r["state"] == "queued"]
                self.assertTrue(queued, "precondition: its rows are queued")
                # THE PROPERTY: a refused notice's queued rows are shown as
                # not gone, with the refusal's kind; never as in flight.
                for rung in queued:
                    self.assertEqual(
                        (rung["honesty"], rung.get("refused")),
                        ("did_not_go", cls),
                        "the console shows a refused notice's people as "
                        "presumed in flight")
        # and the held notice, sent, keeps the read's own classing.
        held_read = self.client.get(f"/api/console/cards/{held_card}/notices")
        self.assertEqual(held_read.status_code, 200, held_read.text)
        for n in held_read.json()["notices"]:
            for rung in n["deliveries"]:
                self.assertIsNone(rung.get("refused"),
                                  "a sendable notice's rung carries a "
                                  "refusal")


class StrandedResumeBesideARefusal(_Refused, unittest.TestCase):
    """Its own campus database. The stranded-notice resume
    (`worker.py::_resume_stranded`) meets a refused notice once nothing has
    moved its rows for `SEND_UNKNOWN_SECONDS`, and the refused notice never
    moves, so the resume meets it on every beat."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    def test_the_RESUME_counts_a_refused_notice_REFUSED_and_the_ALARM_stays(
            self):
        """The sibling of the release's fault: the resume raised the wire's
        plain error out of its own loop, so every stranded notice after the
        refused one (by id) was never resumed. Cured: the refused notice is
        counted `refused`, as an epoch refusal is, and recorded once,
        whichever of the resume and the release meets it first, with no
        seal; and the beat still raises its alarm naming it and its
        kind."""
        card, notice = self._drafted("stranded-refused")
        self._hand_mint(card, notice, _legacy)
        s0 = _campus_at(12, 0)
        self._beat_at(s0, j3.Phones())
        self.assertEqual(self._tokens(notice)[OKAFOR][2], "queued",
                         "precondition: the notice was minted and refused")
        later = s0 + timedelta(seconds=send.SEND_UNKNOWN_SECONDS + 1)
        out = self._beat_at(later, j3.Phones())
        self.assertEqual(out.get("dispatch", {}).get("resumed"),
                         {"resumed": 0, "refused": 1},
                         "the resume reported the refused notice as an "
                         f"error, not a refusal: {out['errors']}")
        self._alarm(out, [("legacy", notice)])
        details, seals = self._record(notice)
        self.assertEqual((len(details), seals), (1, 0),
                         "not recorded once across the two organs, or the "
                         "refusal added a seal")
        self.assertTrue(details[0].startswith("release refused: "),
                        details)


class EpochFirstInBothLoops(_Refused, unittest.TestCase):
    """Its own campus database. A GUARD, green before the cure: the release
    and the stranded resume both ask the hold's epoch before the seal, so a
    refused notice that is ALSO epoch-stale (here, by a freeze; ~~past its
    own expiry, which nothing ends while it stays `dispatching`~~: since
    #483 the lifecycle organ ends such a notice `dispatch_expired`, so it is
    in neither loop) is met by the epoch's
    refusal in both, and this change writes nothing for it. Under a resume
    that asks the seal first (the design sketch the attack measured, P2)
    the two organs overwrite each other's detail on every beat; this goes
    red there."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    def test_a_refused_notice_PAST_ITS_EXPIRY_gets_nothing_from_this_change_on_three_beats(  # noqa: E501
            self):
        """Measures this change's own contribution, never the stale-epoch
        arm's (#890: that arm re-writes and re-seals on every beat, on main
        before this change, and is left byte-identical): the refusal's
        recorder is never called on any of three beats, by either loop, and
        the rows' detail is the same after each beat."""
        card, notice = self._drafted("expired-refused")
        self._hand_mint(card, notice, _legacy)
        s0 = _campus_at(12, 0)
        self._beat_at(s0, j3.Phones())
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id = "
                        "%s AND notice_id = %s", (T1, notice))
            self.assertEqual(cur.fetchone()[0], "dispatching",
                             "precondition: the refused notice is in flight")
        self._frozen()
        wraps = getattr(send, "record_unsendable", None)
        step = timedelta(seconds=send.SEND_UNKNOWN_SECONDS + 1)
        details = []
        with mock.patch.object(send, "record_unsendable", wraps=wraps,
                               create=True) as in_release, \
                mock.patch.object(loop.worker, "record_unsendable",
                                  wraps=wraps, create=True) as in_resume:
            for n in (1, 2, 3):
                out = self._beat_at(s0 + n * step, j3.Phones())
                self.assertEqual(out.get("dispatch", {}).get("resumed"),
                                 {"resumed": 0, "refused": 1},
                                 f"beat {n}: the resume did not meet the "
                                 "notice's epoch refusal")
                details.append(self._record(notice)[0])
        self.assertEqual((in_release.call_count, in_resume.call_count),
                         (0, 0), "this change wrote for a notice whose "
                         "epoch already refused it")
        self.assertEqual(len({tuple(d) for d in details}), 1,
                         f"the rows' detail moved between beats: {details}")
        self.assertTrue(all(d.startswith("release refused: ")
                            for d in details[0]), details[0])


class ADatabaseErrorIsNotARefusal(_Refused, unittest.TestCase):
    """Its own campus database. A GUARD: the cure isolates refusals by their
    TYPE, never by a bare `except Exception`, so a database error at any of
    the reads and writes the cure adds or moves is raised to the caller and
    recorded nowhere. Four injection points, each a statement's own text:
    - the drive's read of the queued rows;
    - the seal check's read of the approval;
    - the seal check's read of the signed snapshot;
    - the refusal's own write onto the rows.

    The first three are green before the cure (the drive raised them). The
    fourth is red before it, because there is no recorder: the refused
    notice's own `ValueError` is the organ's error instead. The cure "`except
    Exception` around the seal check alone" turns the second and third
    red; "`except Exception` around the whole body" turns all four red."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    #: (the point, a fragment that appears in that statement and no other
    #: statement the release runs)
    POINTS = (
        ("the drive's queued-row read",
         ("FROM spine.delivery_projections WHERE tenant_id = %s AND "
          "notice_id = %s AND state = 'queued'",)),
        ("the seal check's approval read",
         ("SELECT a.artifact, a.rendering_hash, n.urgency",)),
        ("the seal check's snapshot read",
         ("SELECT inclusion_traces FROM spine.impact_snapshots",)),
    )
    RECORD = ("the refusal's write", ("SET detail", "IS DISTINCT FROM"))

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    def _raises_and_records_nothing(self, fragments, notices, noon):
        real = psycopg.Cursor.execute

        def failing(cur, query, *a, **k):
            if all(f in str(query) for f in fragments):
                raise psycopg.errors.OperationalError(
                    "the server closed the connection")
            return real(cur, query, *a, **k)
        with mock.patch.object(psycopg.Cursor, "execute", failing), \
                self.assertRaises(psycopg.errors.OperationalError):
            send.release_deferred(self.conn, tenant_id=T1,
                                  adapter=j3.Phones(), send_clock=noon)
        for notice in notices:
            details, seals = self._record(notice)
            self.assertEqual(seals, 0, "a database error was sealed as a "
                             "refusal")
            self.assertFalse(any((d or "").startswith("release refused")
                                 for d in details),
                             "a database error was written as a refusal")

    def test_a_DATABASE_ERROR_at_each_point_is_raised_never_recorded_as_refused(  # noqa: E501
            self):
        """A held notice is due at noon. At each point in turn, INJECTED, a
        statement fails as a database fails (`OperationalError`): the
        release raises it and writes and seals nothing. Then a refused
        notice joins the held one, and the refusal's own write fails: that
        too is raised and recorded nowhere."""
        card, held = self._drafted_at("db-error", "routine")
        _, refused = self._drafted("db-error-refused")
        self._approve(held)
        night, noon = _campus_at(23, 30), _campus_at(12, 0, days=2)
        self.assertEqual(self._beat_at(night, j3.Phones())["errors"], {})
        self.assertEqual(self._tokens(held)[OKAFOR][2], "queued",
                         "precondition: quiet hours held the notice")
        for point, fragments in self.POINTS:
            with self.subTest(point=point):
                self._raises_and_records_nothing(fragments, [held], noon)
        # THE REFUSAL'S OWN WRITE, through the beat that first meets the
        # refused notice (any earlier beat would already have recorded it):
        # the database's error is the dispatch organ's error, by its own
        # type, and nothing is written or sealed.
        refused_card = self._notice_card(refused)
        self._hand_mint(refused_card, refused, _legacy)
        point, fragments = self.RECORD
        real = psycopg.Cursor.execute

        def failing(cur, query, *a, **k):
            if all(f in str(query) for f in fragments):
                raise psycopg.errors.OperationalError(
                    "the server closed the connection")
            return real(cur, query, *a, **k)
        with self.subTest(point=point):
            with mock.patch.object(psycopg.Cursor, "execute", failing):
                out = self._beat_at(night, j3.Phones())
            self.assertTrue(out["errors"].get("dispatch", "").startswith(
                "OperationalError"), out["errors"])
            for notice in (held, refused):
                details, seals = self._record(notice)
                self.assertEqual(seals, 0)
                self.assertFalse(any((d or "").startswith("release refused")
                                     for d in details),
                                 "a database error was written as a refusal")

    def _notice_card(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            return cur.fetchone()[0]


class _OwnCampus(_Refused):
    """One campus database per class: a refused notice is met by every
    later beat on its campus, so these witnesses do not share one."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()



class TheResumeNamesAHeldRefusalWhoseEpochIsStale(_OwnCampus,
                                                  unittest.TestCase):
    def test_a_HELD_refused_notice_past_its_expiry_is_named_by_the_RESUME(
            self):
        """#898 round one, finding 1, the resume's half. A routine notice
        whose seal does not hold is minted at night: its rows are held, so
        the release does not meet it; only the stranded resume does, and it
        asks the epoch first. ~~Past the notice's own expiry~~ Under a
        freeze (#483: past its own expiry the notice is ended, in neither
        loop) the epoch refuses it there, and the words question must still
        be asked (writing nothing) so the alarm names it by its kind."""
        card, notice = self._drafted_at("held-refused-stale", "routine")
        self._hand_mint(card, notice, _legacy)
        night = _campus_at(23, 30)
        self._beat_at(night, j3.Phones())
        rows = self._tokens(notice)
        self.assertEqual(rows[OKAFOR][2], "queued",
                         "precondition: the rows were minted and held")
        self._frozen()
        out = self._beat_at(night + timedelta(
            seconds=send.SEND_UNKNOWN_SECONDS + 1), j3.Phones())
        self.assertEqual(out.get("dispatch", {}).get("resumed"),
                         {"resumed": 0, "refused": 1},
                         "precondition: the resume met the epoch's refusal")
        self._alarm(out, [("legacy", notice)])


class AnEpochStaleNoticeWhoseWordsHoldRaisesNoAlarm(_OwnCampus,
                                                    unittest.TestCase):
    def test_a_FROZEN_sendable_notice_is_not_alarmed_and_a_clean_beat_asks_nothing(  # noqa: E501
            self):
        """A GUARD. The words question asked of an epoch-refused notice
        names only a notice whose words are refused: a held, sendable
        routine notice is refused by its epoch at noon (a freeze thrown
        through the console's own route), and no alarm names it. And the
        question costs nothing on a beat with no epoch refusal: the worker
        asks it zero times there. (A notice past its own expiry is not this
        case: the lifecycle organ ends an active one before the release
        meets it, and an ended notice is in neither loop.)"""
        _, notice = self._drafted_at("stale-sendable", "routine")
        self._approve(notice)
        night, noon = _campus_at(23, 30), _campus_at(12, 0, days=2)
        asked = mock.patch.object(loop.worker, "check_sendable",
                                  wraps=loop.worker.check_sendable)
        with asked as spy:
            self.assertEqual(self._beat_at(night, j3.Phones())["errors"], {})
            self.assertEqual(spy.call_count, 0, "the worker asked the "
                             "words question on a beat with no epoch "
                             "refusal")
        self.assertEqual(self._tokens(notice)[OKAFOR][2], "queued",
                         "precondition: quiet hours held the notice")
        self._sign_in()
        frozen = self.client.post(
            "/api/console/send-posture/freeze",
            json={"reason": "a burst main in the west quad: stop every "
                            "send until the crews report"})
        self.assertEqual(frozen.status_code, 200, frozen.text)
        out = self._beat_at(noon, j3.Phones())
        released = {r["notice_id"]: r for r in out["dispatch"]["released"]}
        self.assertIn("epoch_refused", released.get(notice, {}),
                      "precondition: the release met its epoch's refusal")
        self.assertNotIn("dispatch", out["errors"],
                         "an alarm for a notice whose words hold")


class TheWordsQuestionRaisesADatabaseError(_OwnCampus, unittest.TestCase):
    def test_a_DATABASE_ERROR_in_the_epoch_stale_words_question_is_the_organs_error(  # noqa: E501
            self):
        """The new injection point. A refused notice ~~past its expiry~~
        under a freeze (#483: past its own expiry it is ended, in neither
        loop) is refused by its epoch in both loops, so the only approval
        read on the next beat is the words question asked of it. INJECTED,
        that read
        fails as a database fails: the dispatch organ's error is the
        database's own, never swallowed, never read as "sendable", and the
        refusal's recorder is not called."""
        card, notice = self._drafted("stale-refused-db")
        self._hand_mint(card, notice, _legacy)
        s0 = _campus_at(12, 0)
        self._beat_at(s0, j3.Phones())
        self._frozen()
        real = psycopg.Cursor.execute

        def failing(cur, query, *a, **k):
            if "SELECT a.artifact, a.rendering_hash, n.urgency" in str(query):
                raise psycopg.errors.OperationalError(
                    "the server closed the connection")
            return real(cur, query, *a, **k)
        wraps = send.record_unsendable
        with mock.patch.object(psycopg.Cursor, "execute", failing), \
                mock.patch.object(send, "record_unsendable",
                                  wraps=wraps) as in_release, \
                mock.patch.object(loop.worker, "record_unsendable",
                                  wraps=wraps) as in_resume:
            out = self._beat_at(s0 + timedelta(
                seconds=send.SEND_UNKNOWN_SECONDS + 1), j3.Phones())
        self.assertTrue(out["errors"].get("dispatch", "").startswith(
            "OperationalError"), out["errors"])
        self.assertEqual((in_release.call_count, in_resume.call_count),
                         (0, 0))


class EveryRefusalKindIsLoggedByItsKind(unittest.TestCase):
    """No database. #898 round one, finding 2, by property: every refusal
    of the signed words the send path can raise (every subclass of
    `send.SignedWordsRefused`, found by walking the class tree, not
    listed) is one the notice page's log names by its class, never as a
    failed read (`api/app.py::_WITHHELD_CLASS`)."""

    def test_the_page_knows_EVERY_SignedWordsRefused_kind(self):
        from packages.spine.api import app as app_module

        def subclasses(cls):
            for sub in cls.__subclasses__():
                yield sub
                yield from subclasses(sub)
        kinds = list(subclasses(send.SignedWordsRefused))
        self.assertTrue(kinds, "precondition: the send path names kinds")
        for kind in kinds:
            with self.subTest(kind=kind.__name__):
                self.assertTrue(
                    any(issubclass(kind, known)
                        for known in app_module._WITHHELD_CLASS),
                    f"the notice page logs {kind.__name__} as a failed "
                    "read of the database")

if __name__ == "__main__":
    unittest.main()
