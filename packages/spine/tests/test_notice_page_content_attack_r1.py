"""#833 NP-1, slice one: the attacker's round one (pull request #870).

**WHO THIS IS FOR.** A person in harm's way opens the link her notice ends
with. The page must show her the exact words a named human signed and her
phone received, or say truly why not, and must keep its 911 line and its
record whatever fails underneath. A stranger with a forwarded link must
learn nothing about anyone else.

Every case here is built through the same public entries the change's own
witnesses use (`test_notice_page_content.py`: a member's report, the
worker's beat, the console's approve, instruction, corrections,
confessions and resolve routes as a signed-in seat, the beat's dispatch to
a fake wire, and `GET /n/{token}` with no session). Where a shape cannot be
produced by any route it is HAND-MINTED and says so where it is built. A
failure underneath the page is INJECTED (a lost grant, a statement
cancelled), never waited for.

**WHAT RAN GREEN, AND WHY IT IS KEPT.** Every case below but the last held
on the candidate (`12b7d696`). They are kept as witnesses. Several are the
only tests in the tree that die under a break the change's own module lets
through (the round's mutation table names them): the wire reporting a
refusal under a new type's name or a changed sentence, a correction filter
that drops the card, the "what changed" draft or a clock banner's clause on
a campus that is not fictional, a campus flag that fails open, and a read
failure that is not logged. The rest widen what the change's module drives:
every ordinary template, more hostile lines, and every state on a campus
that is not fictional.

**THE LAST CASE IS OPEN** (`HeldReleaseBesideARefusedSeal`): a fault in the
wire's release path that was on the base before this change, found while
driving its refused seals. It is marked as an expected failure and names
what it waits for.

Fictional data only: the living loop's campus, "Meridian Ridge University
(synthetic)", its residents and its 555-01xx numbers.
"""
import json
import os
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_journey_3_recipient_guided as j3
from packages.spine.tests import test_living_loop as loop
from packages.spine.tests import test_notice_page_content as npc

T1, EP = loop.T1, loop.EP
WREN, OKAFOR = loop.WREN, loop.OKAFOR
MARK, CORRECTED, CANNOT, WHAT_CHANGED = (
    npc.MARK, npc.CORRECTED, npc.CANNOT, npc.WHAT_CHANGED)
CLAUSE, APP_LOG = npc.CLAUSE, npc.APP_LOG
EMERGENCY = "If this is an emergency, call 911."


def _campus_noon():
    """The next noon on the living campus's clock (America/Los_Angeles,
    `test_living_loop.CAMPUS_TZ`), in UTC: a send clock no quiet-hours
    window holds, and a future one, so the expiry it stamps is ahead."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(loop.CAMPUS_TZ)
    noon = datetime.now(tz).replace(hour=12, minute=0, second=0,
                                    microsecond=0) + timedelta(days=1)
    return noon.astimezone(timezone.utc)


class _Attack(npc._Witness):
    """The change's own acts and reads (`_Witness`), plus the few this
    attack needs: a draft at a chosen urgency, the page fetched as the
    application's own login, and a campus made not fictional."""

    def _drafted_at(self, what, urgency):
        card = self._report(f"{what}: the east stair of Loop Hall is dark "
                            "and its exit sign is out "
                            f"({uuid.uuid4().hex[:6]}).")
        out = self._beat(sign=self.sign, urgency=urgency)
        self.assertEqual(out["errors"], {}, out)
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")
        return card, notice

    def _not_fictional(self):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic = false WHERE "
                        "tenant_id = %s", (T1,))
        self.addCleanup(self.conn.execute, "UPDATE spine.tenants SET "
                        "synthetic = true WHERE tenant_id = %s", (T1,))

    def _as_app(self):
        """The page as the application's own login (`spine_app`: no
        superuser, no row-security bypass), the way the change's A10
        witness makes it (`test_notice_page_content.py:476-501`)."""
        with self.conn.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD "
                        "'np1-attack-login'")
        self.addCleanup(self.conn.execute,
                        "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        dsn = (f"postgresql://spine_app:np1-attack-login@127.0.0.1:"
               f"{db_util.PORT}/postgres")
        before = os.environ["SPINE_DATABASE_URL"]
        os.environ["SPINE_DATABASE_URL"] = dsn
        self.addCleanup(os.environ.__setitem__, "SPINE_DATABASE_URL", before)

    def _fetches(self, delivery):
        with self.conn.cursor() as cur:
            cur.execute("SELECT fetch_count FROM spine.delivery_projections "
                        "WHERE delivery_id = %s", (delivery,))
            return cur.fetchone()[0]


class EveryTemplate(_Attack, unittest.TestCase):
    """Each class here builds its own campus database: the intake damper
    admits twenty unverified reports a minute (`damper.ADMISSION`), and a
    class that reports more than that would be throttled by the law, not
    by anything under test."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    # ── 1. every ordinary template, with and without the typed line ────
    def test_EVERY_ordinary_template_shows_the_bytes_her_phone_got(self):
        """Point 1. Each urgency the understanding can class selects its
        own ratified body (0106); with and without the operator's line. The
        quotation equals the phone's bytes before the link, and the stored
        artifact's `rendered_body`."""
        for urgency in ("critical", "urgent", "elevated", "routine"):
            for line in (None, "Use the west stair until the east is lit."):
                with self.subTest(urgency=urgency, line=bool(line)):
                    card, notice = self._drafted_at(f"t-{urgency}", urgency)
                    self._approve(notice, line)
                    phones, rows = self._send(notice)
                    if EP[OKAFOR] not in phones.got:
                        # a routine notice is held by the campus's clock
                        # (Q-31/Q-32); release it at the campus's noon.
                        out = loop.worker.beat(
                            self.conn, tenant_id=T1, adapter=phones,
                            sign=self.sign, now=loop.NOW,
                            send_clock=_campus_noon())
                        self.assertIn(EP[OKAFOR], phones.got, out)
                    said, link = phones.got[EP[OKAFOR]].rsplit("\n", 1)
                    body, _ = self._signed(notice)
                    self.assertEqual(said, body)
                    if line:
                        self.assertIn(line, body)
                    r, page = self._page(rows[OKAFOR][0])
                    self._shown(r, page, said)


class ReadFails(_Attack, unittest.TestCase):
    """Point 2: a failure under the page, injected; and point 3 read as
    the application's own login."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    # ── 2. the read fails underneath the page ──────────────────────────
    def test_a_LOST_GRANT_on_the_staged_corrections_withholds_and_keeps_the_page(  # noqa: E501
            self):
        """Point 2, INJECTED: the application's login loses SELECT on
        `spine.event_staging` (the one table the slice newly reads). The
        page is still 200 with its 911 line and its record; no words; the
        "cannot be shown" draft; one ERROR line naming the class and no
        value."""
        _, notice, said, _, rows = self._sent("lost-grant")
        token, delivery, _ = rows[WREN]
        self._as_app()
        self.conn.execute("REVOKE SELECT ON spine.event_staging FROM "
                          "spine_app")
        self.addCleanup(self.conn.execute, "GRANT SELECT ON "
                        "spine.event_staging TO spine_app")
        with self.assertLogs(APP_LOG, "ERROR") as logged:
            r, page = self._page(token)
        self._withheld(r, page, CANNOT)
        self.assertIn(EMERGENCY, page.said)
        self.assertNotIn(said, r.text)
        [line] = [m for m in logged.output if "withheld" in m]
        self.assertIn("(read)", line)
        for nowhere in ("Campus notice about", WREN, EP[WREN], token):
            self.assertNotIn(nowhere, "\n".join(logged.output))
        self.assertEqual(self._fetches(delivery), 1,
                         "the fetch was not recorded beside a failed read")

    def test_a_CANCELLED_content_read_withholds_and_keeps_the_page(self):
        """Point 2, INJECTED: the read of the approval and the staged
        corrections is cancelled (a statement timeout under the open-burst,
        `QueryCanceled`), on the connection the page itself opened."""
        _, notice, said, _, rows = self._sent("cancelled")
        token, delivery, _ = rows[WREN]
        real = psycopg.Cursor.execute

        def cancelled(cur, query, *a, **k):
            q = str(query)
            if q.lstrip().startswith("SELECT") and "event_staging" in q:
                raise psycopg.errors.QueryCanceled(
                    "canceling statement due to statement timeout")
            return real(cur, query, *a, **k)
        with mock.patch.object(psycopg.Cursor, "execute", cancelled), \
                self.assertLogs(APP_LOG, "ERROR") as logged:
            r, page = self._page(token)
        self._withheld(r, page, CANNOT)
        self.assertIn(EMERGENCY, page.said)
        [line] = [m for m in logged.output if "withheld" in m]
        self.assertIn("(read)", line)
        self.assertEqual(self._fetches(delivery), 1)

    def test_a_FAILED_campus_flag_read_renders_no_draft_and_no_label(self):
        """Point 2/4, INJECTED: the campus's fictional flag cannot be read.
        Nothing unseated may render on a campus not known to be fictional:
        the words show with no label and no mark, and the page is 200."""
        _, notice, said, token, rows = self._sent("flag")
        card2, notice2, said2, token2, _ = self._sent("flag-corrected")
        self._correct(card2, notice2)
        real = psycopg.Cursor.execute

        def lost(cur, query, *a, **k):
            if "synthetic FROM spine.tenants" in str(query):
                raise psycopg.errors.InsufficientPrivilege(
                    "permission denied for table tenants")
            return real(cur, query, *a, **k)
        for t, words in ((token, said), (token2, None)):
            self.client.cookies.clear()
            with mock.patch.object(psycopg.Cursor, "execute", lost), \
                    self.assertLogs(APP_LOG, "ERROR"):
                r = self.client.get(f"/n/{t}")
            self.assertEqual(r.status_code, 200, r.text)
            page = npc.Page(r.text)
            self.assertNotIn(MARK, r.text)
            for d in npc.DRAFTS:
                self.assertNotIn(d, r.text)
            self.assertIn(EMERGENCY, page.said)
            if words is None:
                self.assertIsNone(page.quote)
            else:
                self.assertEqual(page.quote[1], words)
                self.assertNotIn("aria-labelledby", page.quote[2])

    # ── 3. a correction, as the application's own login ────────────────
    def test_a_correction_WITHHOLDS_as_the_APPLICATIONS_OWN_LOGIN(self):
        """Point 3 and the charge's "the application's real database role":
        the change's A10 witness reads a page with NO correction as
        `spine_app`; row security filters silently, so a correction the
        owner sees and the application does not would show the corrected
        words. Read the corrected page as `spine_app`."""
        card, notice, said, token, _ = self._sent("app-corrected")
        self._correct(card, notice, harmed=[OKAFOR])
        self._as_app()
        r, page = self._page(token)
        self._withheld(r, page, CORRECTED)
        self.assertNotIn(said, r.text)
        self._ok_beat()
        r, page = self._page(token)
        self._withheld(r, page, CORRECTED)


class NotFictional(_Attack, unittest.TestCase):
    """Point 4: the drafts and ruling 201 in every state."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    # ── 4. a campus that is not fictional, in every state it can serve ──
    def test_NOT_FICTIONAL_no_draft_no_mark_no_label_in_ANY_state(self):
        """Point 4. The change's W6 reads a live notice and a corrected
        one. Here: resolved, corrected then resolved, and a correction's
        own page. `_page` refuses any draft, the mark and the retired
        sentence on such a campus, and the banner's clause beside
        nothing."""
        card, notice, said, token, _ = self._sent("nf-resolved")
        card2, notice2, said2, token2, _ = self._sent("nf-corr-resolved")
        self._correct(card2, notice2)
        card3, notice3, said3, token3, _ = self._sent("nf-confessed")
        self._correct(card3, notice3, harmed=[OKAFOR])
        self._ok_beat()
        first = self._event(card3, "correction.issued",
                            corrects_notice_id=notice3)
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card3}/confessions", json={
            "correction_event_id": first,
            "expiry": (datetime.now(timezone.utc)
                       + timedelta(days=2)).isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        apology, _ = self._notice_of(card3, harm=True)
        phones, mail = j3.Phones(), j3.Mailbox()
        self._ok_beat(phones, mail)
        apology_said = phones.got[EP[OKAFOR]].rsplit("\n", 1)[0]
        apology_token = self._tokens(apology)[OKAFOR][0]
        for n in (notice, notice2):
            self._sign_in()
            r = self.client.post(f"/api/console/notices/{n}/resolve",
                                 json={"reason": "the stair is lit again"})
            self.assertEqual(r.status_code, 200, r.text)
        self._not_fictional()
        r, page = self._page(token)
        self._shown(r, page, said)
        self.assertEqual(page.units[1][1], "This notice has been resolved. "
                         + CLAUSE)
        r, page = self._page(token2)
        self._withheld(r, page, CORRECTED)
        self.assertEqual(page.units[1][1], "This notice has been resolved.")
        r, page = self._page(apology_token)
        self._shown(r, page, apology_said, correction=True)
        self.assertNotIn(WHAT_CHANGED, r.text)

    def test_a_CORRECTED_notice_past_its_CLOCK_keeps_the_banner_first_sentence_alone(  # noqa: E501
            self):
        """Point 4 (A2, the clock's banner). HAND-SET clock, the tree's own
        way (`test_notice_page.py`'s closed-state fixtures write the row):
        a live notice whose expiry has passed, then corrected. The clock's
        banner may not say the record is shown beside nothing."""
        card, notice, said, token, _ = self._sent("clock-corrected")
        self._correct(card, notice)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = now() - "
                        "interval '1 minute' WHERE notice_id = %s", (notice,))
        r, page = self._page(token)
        self._withheld(r, page, CORRECTED)
        self.assertTrue(page.units[1][1].startswith(
            "This notice has expired — it expired on "), page.units[1])
        self.assertNotIn(CLAUSE, r.text)
        self._not_fictional()
        r, page = self._page(token)
        self._withheld(r, page, CORRECTED)
        self.assertNotIn(CLAUSE, r.text)


class HostileLines(_Attack, unittest.TestCase):
    """Point 6: what the typed line may lawfully carry."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    # ── 6. hostile content through the public instruction route ────────
    def test_HOSTILE_lines_round_trip_as_text_and_nothing_escapes_the_block(
            self):
        """Point 6, beyond the change's four lines: tag characters, private
        use, the bidi MARKS the route admits (its overrides and isolates
        are refused), entity-shaped text, every element a page must never
        carry, comment and section markers, both quote marks."""
        for name, line in (
                ("tags-pua", "Use the west stair\U000E0041\U000E0042 "
                             "\uE000now\U000F0000."),
                ("bidi-marks", "\u200FUse the west stair \u05e9\u05dc"
                               "\u05d5\u05dd \u0645\u0631\u062d\u0628"
                               "\u0627\u061C now\u200E."),
                ("entities", "Type &lt;b&gt; &#60;i&#62; &amp;amp; &#x26; "
                             "&nbsp; &quot;x&quot;"),
                ("elements", '<a href="https://example.edu/x?a=1&b=2">tap'
                             '</a> <img src=x onerror=alert(1)> <iframe '
                             'src=//example.edu></iframe> <form action=//'
                             'example.edu><input></form> <style>*'
                             '</style> <!-- c --> ]]> </p></blockquote>'
                             '</main><p>'),
                ("quotes", 'She said "go" and \'now\' `then` '
                           'javascript:alert(1) data:text/html,x'),
                ("attr-break", "\" onmouseover=\"x()\" ' x='y")):
            with self.subTest(line=name):
                if name in ("tags-pua", "bidi-marks"):
                    # #863 may refuse these classes at the instruction
                    # route; a refused line cannot reach the page, which
                    # is the other lawful outcome.
                    card, notice = self._drafted(f"hx-{name}")
                    self._sign_in()
                    r = self.client.post(
                        f"/api/console/notices/{notice}/instruction",
                        json={"line": line})
                    if r.status_code == 422:
                        continue
                    self.assertEqual(r.status_code, 200, r.text)
                    self._approve(notice)
                    phones, rows = self._send(notice)
                    said = phones.got[EP[OKAFOR]].rsplit("\n", 1)[0]
                    token = rows[OKAFOR][0]
                else:
                    _, notice, said, token, _ = self._sent(f"hx-{name}",
                                                           line)
                self.assertIn(line, said, "precondition: the line is in "
                              "the signed bytes")
                r, page = self._page(token)
                self._shown(r, page, said)
                kinds = [t for t, _ in page.tags]
                self.assertEqual(kinds.count("blockquote"), 1)
                self.assertEqual(kinds.count("p"), len(page.said) + 1,
                                 "a paragraph the page did not write")
                for never in ("a", "img", "iframe", "form", "input",
                              "style", "script"):
                    self.assertNotIn(never, kinds)


class CorrectionShapes(_Attack, unittest.TestCase):
    """Point 3: corrections that must not withhold, and their shapes."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    # ── 3. corrections that do not name the notice, and their shapes ───
    def test_a_correction_that_names_ANOTHER_notice_or_another_card_leaves_the_words(  # noqa: E501
            self):
        """Point 3, negative. HAND-MINTED staged rows (the route refuses a
        notice on another card, and writes the id canonically): a
        correction on THIS notice's card naming another notice; one on
        ANOTHER card naming this notice; SQL-shaped, padded, and very long
        values. None names this notice on its own card, so none
        withholds, and the page does not fail."""
        card, notice, said, token, _ = self._sent("names-other")
        other_card, other_notice, _, _, _ = self._sent("names-other-2")
        rows = [(card, {"corrects_notice_id": other_notice}),
                (other_card, {"corrects_notice_id": notice}),
                (card, {"corrects_notice_id":
                        f"x' OR s.card_id = n.card_id OR '{notice}'='"}),
                (card, {"corrects_notice_id": f" {notice} "}),
                (card, {"corrects_notice_id": "9" * 200000}),
                (card, {"corrects_notice_id": [notice]}),
                (card, {"corrects_notice_id": {"notice_id": notice}}),
                (card, {"notice_id": notice})]
        with self.conn.cursor() as cur:
            for on_card, payload in rows:
                cur.execute("INSERT INTO spine.event_staging (tenant_id, "
                            "card_id, literal, payload) VALUES "
                            "(%s,%s,'correction.issued',%s)",
                            (T1, on_card, json.dumps(payload)))
        r, page = self._page(token)
        self._shown(r, page, said)


#: The wire's three refusals as the BASE commit (420c4fe0) raised them, held
#: here (never read from the product): the beat reports
#: `f"{type(exc).__name__}: {exc}"` (`worker.py`'s dispatch organ), so both
#: the type's name and the sentence are what the wire has always reported.
LEGACY_TAIL = (
    "'s approval carries no signed rendered body (a seal from before D-086 "
    "piece 2): its words were never signed, so it does not send — "
    "re-approval through the fresh gate is the lawful path, never a generic "
    "line")
SEAL_TAIL = (
    "'s stored artifact does not match its sealed rendering_hash: the "
    "content moved after approval, and §5.6 makes that an INVALID approval "
    "— nothing sends under a broken seal")
BELT_TAIL = (
    "'s approval carries another notice's signed content: the artifact's "
    "selection and instruction do not match this notice's own frozen "
    "columns — a re-pointed approval is a forged seal made of two real "
    "ones, and nothing sends under it")


class SealRefusedAttack(_Attack, unittest.TestCase):
    """Points 1 and 4 for the three refused seals, on their OWN campus
    database (a refused notice is driven again by every later beat, as the
    change's `SealRefused` says). HAND-MINTED seals, as there: no route can
    produce one."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    def test_the_WIRE_reports_each_refused_seal_as_it_ALWAYS_did_and_the_page_on_a_campus_NOT_FICTIONAL_says_nothing_unseated(  # noqa: E501
            self):
        """Point 1: the extraction moved the three checks into one function
        with typed refusals; the beat's report must still name a plain
        `ValueError` with the same sentence for each (a typed subclass
        would read `BrokenSeal: …` there). Point 4: on a campus that is not
        fictional each refused page shows no draft, no mark, no label."""
        from packages.spine.notify.compose import artifact_hash

        def other_bytes(art):
            return art, artifact_hash(
                {**art, "rendered_body": "the words that WERE signed"})

        def re_pointed(art):
            art["instruction"] = "A line this notice never carried."
            return art, None

        keep = ("snapshot_id", "recipient_count", "criteria_version",
                "criteria_trace", "sample", "sample_suppressed",
                "k_threshold")

        def legacy(art):
            return {k: art[k] for k in keep}, b"\x00" * 32
        cases = [("seal", other_bytes, SEAL_TAIL),
                 ("belt", re_pointed, BELT_TAIL),
                 ("legacy", legacy, LEGACY_TAIL)]
        drafted = [(cls, tail, *self._drafted(f"wire-{cls}"))
                   for cls, mutate, tail in cases]
        for (cls, mutate, _), (_, _, card, notice) in zip(cases, drafted):
            self._hand_mint(card, notice, mutate)
        phones = j3.Phones()
        out = self._beat(wire=phones, sign=self.sign)
        self.assertEqual(phones.sent, [])
        # the beat's own report: its dispatch organ names the first refusal
        # its release meets (`release_deferred` isolates only EpochStale).
        first = out["errors"].get("dispatch", "")
        self.assertTrue(any(first == f"ValueError: notice {n!r}{tail}"
                            for _, tail, _, n in drafted), first)
        # and the wire itself, for each: a PLAIN ValueError, the sentence
        # the wire has always raised, through its public resume.
        from packages.spine.notify.send import resume_send
        for cls, tail, _, notice in drafted:
            with self.subTest(wire=cls):
                with self.assertRaises(ValueError) as raised:
                    resume_send(self.conn, tenant_id=T1, notice_id=notice,
                                adapter=phones)
                self.assertIs(type(raised.exception), ValueError,
                              "the beat would report the refusal under a "
                              "new type's name")
                self.assertEqual(str(raised.exception),
                                 f"notice {notice!r}{tail}")
                self.assertEqual(phones.sent, [])
        self._not_fictional()
        for cls, _, _, notice in drafted:
            with self.subTest(page=cls):
                token = self._tokens(notice)[OKAFOR][0]
                with self.assertLogs(APP_LOG, "ERROR"):
                    r, page = self._page(token)
                self._withheld(r, page, CANNOT)
                self.assertEqual([k for k, _, _, _ in page.units],
                                 ["h1", "p", "p", "p", "p", "p"])


class HandSetStates(_Attack, unittest.TestCase):
    """Point 4 for the states no route reaches with a delivery row on it
    (withdrawn and rejected are draft-side terminals; an unknown state is
    refused by 0003's CHECK). HAND-SET, the way `test_notice_page.py`'s
    closed-state and unknown-state fixtures write the row, on a campus that
    is fictional and on one that is not."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    def _in_state(self, notice, state, token):
        with self.conn.cursor() as cur:
            if state == "notice_superseded":
                cur.execute("ALTER TABLE spine.notices DROP CONSTRAINT "
                            "notices_state_check")
            try:
                cur.execute("UPDATE spine.notices SET state = %s WHERE "
                            "notice_id = %s", (state, notice))
                return self._page(token)
            finally:
                cur.execute("UPDATE spine.notices SET state = "
                            "'notice_active' WHERE notice_id = %s", (notice,))
                if state == "notice_superseded":
                    cur.execute(
                        "ALTER TABLE spine.notices ADD CONSTRAINT "
                        "notices_state_check CHECK (state IN ('draft',"
                        "'pending_approval','approved','dispatching',"
                        "'notice_active','withdrawn','rejected','expired',"
                        "'notice_resolved'))")

    def test_WITHDRAWN_REJECTED_UNKNOWN_show_no_words_and_nothing_unseated_off_a_fictional_campus(  # noqa: E501
            self):
        _, notice, said, token, _ = self._sent("hand-set")
        for fictional in (True, False):
            if not fictional:
                self._not_fictional()
            for state in ("withdrawn", "rejected", "notice_superseded"):
                with self.subTest(state=state, fictional=fictional):
                    r, page = self._in_state(notice, state, token)
                    self._withheld(r, page, CANNOT)
                    self.assertNotIn(said, r.text)
                    self.assertNotIn(CLAUSE, r.text)
                    self.assertIn(EMERGENCY, page.said)


def _campus_at(hour, minute=0, days=1):
    """An instant on the living campus's clock, `days` ahead, in UTC."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(loop.CAMPUS_TZ)
    at = datetime.now(tz).replace(hour=hour, minute=minute, second=0,
                                  microsecond=0) + timedelta(days=days)
    return at.astimezone(timezone.utc)


class HeldReleaseBesideARefusedSeal(_Attack, unittest.TestCase):
    """OUTSIDE THIS CHANGE'S HUNKS, FOUND WHILE DRIVING ITS REFUSED SEALS
    (OPEN). `send.release_deferred` re-verifies each held notice and says
    of itself "one notice's stop order must not silence another notice's
    morning release" — but it isolates only `EpochStale`. A notice whose
    seal does not hold raises the wire's plain `ValueError` out of its loop;
    its rows stay `queued` with no clock, so `ORDER BY due_since ASC NULLS
    FIRST` puts it first on every beat, and every held notice behind it on
    the campus is never released. The base (`420c4fe0`) behaves the same:
    the change neither causes nor cures it. HAND-MINTED refused seal (no
    route can produce one: the condition nobody has said we support)."""
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    def setUp(self):
        self.sign, _, _ = self._authority()

    @unittest.expectedFailure
    def test_a_REFUSED_seal_does_not_hold_back_another_notices_MORNING_release(  # noqa: E501
            self):
        """EXPECTED_FAILURE: #TBD-release-isolates-a-refused-seal: release_deferred isolates every per-notice refusal of the wire, not only EpochStale, so one notice whose seal does not hold cannot keep another notice's held rows from their release.
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        """
        # a routine notice, approved and dispatched at night: held.
        card, notice = self._drafted_at("held-routine", "routine")
        self._approve(notice)
        phones = j3.Phones(refuse={EP[WREN]})
        night, noon = _campus_at(23, 30), _campus_at(12, 0, days=2)
        loop.worker.beat(self.conn, tenant_id=T1, adapter=phones,
                         sign=self.sign, now=loop.NOW, send_clock=night)
        held = self._tokens(notice)[OKAFOR]
        self.assertEqual(held[2], "queued")
        self.assertNotIn(EP[OKAFOR], phones.got)
        # another notice on the campus whose seal does not hold.
        card2, notice2 = self._drafted("refused-seal")
        keep = ("snapshot_id", "recipient_count", "criteria_version",
                "criteria_trace", "sample", "sample_suppressed",
                "k_threshold")
        self._hand_mint(card2, notice2,
                        lambda art: ({k: art[k] for k in keep}, b"\x00" * 32))
        loop.worker.beat(self.conn, tenant_id=T1, adapter=phones,
                         sign=self.sign, now=loop.NOW, send_clock=night)
        # the morning: the held notice's rows are due.
        out = loop.worker.beat(self.conn, tenant_id=T1, adapter=phones,
                               sign=self.sign, now=loop.NOW, send_clock=noon)
        self.assertIn(EP[OKAFOR], phones.got,
                      "a held notice was never released because ANOTHER "
                      f"notice's seal does not hold: {out['errors']}")
