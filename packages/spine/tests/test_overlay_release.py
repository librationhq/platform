"""M5a — THE RELEASE (ruling ④, THE THIRTEENTH COUNCIL, 2026-08-27).

§5.8's handoff sub-machine existed complete in the statespec and the
store's I2 CHECK since 0002/0003 — and had NO PERFORMERS past `engaged`,
so no emergency card in this platform's history had ever reached a
terminal. These witnesses hold the two new performers to the ruling:
the machine records exactly what it did (the rendered deflection IS the
contact attempt), and only a NAMED human's acknowledgment releases the
hold. The last witness is the first emergency card ever to terminate.
"""
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.errors import CheckViolation  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import dispose_not_campus  # noqa: E402
from packages.spine.triage.release import confirm_handoff  # noqa: E402

#: this module's own campus — claimed nowhere else in the suite.
T = "00000000-0000-4000-8000-0000000000ee"


class OverlayRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'overlay-release-campus', "
                "'Overlay Release Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING", (T,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _card(self, overlay: str, base: str = "triage_review") -> str:
        card = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, card_id, base, "
                "overlay) VALUES (%s, %s, %s, %s)",
                (T, card, base, overlay))
        return card

    def _overlay(self, card: str) -> str:
        with self.conn.cursor() as cur:
            cur.execute("SELECT overlay FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (T, card))
            return cur.fetchone()[0]

    # ── the wall, still a wall ────────────────────────────────────────
    def test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE(self):
        """I2 is untouched by this movement: an engaged card cannot be
        disposed — the wall this arc RELEASES lawfully, never removes.

        **R-1 (2026-09-24, door 4471 A3): TWO walls now, each pinned.** The
        engine reads the real card, so the statespec's own
        `terminals_unblocked` refuses the disposal first (a `ValueError`
        naming the overlay, where the CHECK's `CheckViolation` used to be
        the first refusal); and 0003's `overlay_blocks_terminals` still
        stands behind it, driven by a write that skips the engine."""
        for held in ("engaged", "contact_attempted"):
            card = self._card(held)
            # ~~with self.assertRaises(CheckViolation, msg=held):~~ (R-1)
            with self.assertRaises(ValueError, msg=held) as caught:
                dispose_not_campus(self.conn, tenant_id=T, card_id=card,
                                   actor_ref="op.reyes",
                                   reason="wrong campus entirely")
            self.assertIn(f"the emergency overlay ({held})",
                          str(caught.exception))
            with self.assertRaises(CheckViolation, msg=held):
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.cards SET base = "
                                "'closed_not_campus' WHERE tenant_id = %s "
                                "AND card_id = %s", (T, card))

    # ── the human release ─────────────────────────────────────────────
    def test_the_handoff_needs_a_NAME_and_a_REASON(self):
        card = self._card("contact_attempted")
        with self.assertRaises(ValueError):
            confirm_handoff(self.conn, tenant_id=T, card_id=card,
                            actor_ref="  ", reason="reached dispatch")
        with self.assertRaises(ValueError):
            confirm_handoff(self.conn, tenant_id=T, card_id=card,
                            actor_ref="op.reyes", reason="")
        self.assertEqual(self._overlay(card), "contact_attempted",
                         "a refused confirmation must move nothing")

    def test_the_handoff_refuses_every_WRONG_state_with_the_state_NAMED(self):
        """§5.8's order is engaged → contact_attempted →
        handoff_confirmed; confirming a handoff on a card whose
        deflection never rendered would record an acknowledgment of a
        contact that never happened."""
        for wrong in ("none", "engaged", "handoff_confirmed"):
            card = self._card(wrong)
            with self.assertRaises(ValueError) as ctx:
                confirm_handoff(self.conn, tenant_id=T, card_id=card,
                                actor_ref="op.reyes",
                                reason="person confirmed with dispatch")
            self.assertIn(wrong, str(ctx.exception),
                          "the refusal must name the ACTUAL state")
            self.assertEqual(self._overlay(card), wrong)

    def test_the_handoff_RELEASES_and_seals_the_operators_own_name(self):
        card = self._card("contact_attempted")
        confirm_handoff(self.conn, tenant_id=T, card_id=card,
                        actor_ref="op.reyes",
                        reason="member confirmed EMS arrived on scene")
        self.assertEqual(self._overlay(card), "handoff_confirmed")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE "
                "tenant_id = %s AND card_id = %s "
                "AND literal = 'redirect.handoff_confirmed'", (T, card))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1)
        payload = rows[0][0]
        self.assertEqual(payload["by"], "op.reyes")
        # "human" is 0002's ratified actor vocabulary — a first cut
        # staged (and this witness pinned!) "operator", and the row
        # quarantined at the fold; the through-the-fold witness below
        # holds the whole journey now.
        self.assertEqual(payload["_actor"],
                         {"type": "human", "ref": "op.reyes"})

    def test_a_SECOND_confirmation_is_refused_not_resealed(self):
        """The CAS is the dedup: handoff_confirmed is not
        contact_attempted, so a duplicate acknowledgment cannot enter
        the INSERT-only chain."""
        card = self._card("contact_attempted")
        confirm_handoff(self.conn, tenant_id=T, card_id=card,
                        actor_ref="op.reyes", reason="EMS confirmed")
        with self.assertRaises(ValueError):
            confirm_handoff(self.conn, tenant_id=T, card_id=card,
                            actor_ref="op.chen", reason="me too")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging WHERE "
                "tenant_id = %s AND card_id = %s "
                "AND literal = 'redirect.handoff_confirmed'", (T, card))
            self.assertEqual(cur.fetchone()[0], 1)

    def test_the_handoff_seal_REACHES_THE_PERMANENT_CHAIN(self):
        """**THE M5a DOOR'S BLOCKING 1, WITNESSED THROUGH THE FOLD.** The
        first cut staged `_actor.type = "operator"` — a word outside
        0002's ratified vocabulary — and the door DROVE the consequence:
        the row QUARANTINED at the fold ({'sealed': 0, 'quarantined': 1}),
        the hold released anyway, and the platform kept no sealed record
        of who released an emergency hold. Staging is not the record;
        the CHAIN is. This folds the real writer's real shape and reads
        the sealed row back. RED against the corpse."""
        from packages.spine.store.fold import fold_staging
        card = self._card("contact_attempted")
        confirm_handoff(self.conn, tenant_id=T, card_id=card,
                        actor_ref="op.reyes",
                        reason="dispatch confirmed the transfer")
        out = fold_staging(self.conn, tenant_id=T)
        self.assertEqual(out["quarantined"], 0,
                         "the handoff seal POISONED at the fold — the "
                         "release left no permanent record, the exact "
                         "corpse the door drove")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT actor_type, actor_ref FROM spine.events WHERE "
                "tenant_id = %s AND card_id = %s "
                "AND literal = 'redirect.handoff_confirmed'", (T, card))
            rows = cur.fetchall()
        self.assertEqual(rows, [("human", "op.reyes")],
                         "the chain must carry the releasing human's own "
                         "name under the ratified actor vocabulary")

    def test_a_blank_reason_dies_at_the_MODEL_edge(self):
        """The door's #4: a bare `str` let a blank reason past the model
        to come back as a mislabeled 409. The bound is the model's now."""
        from pydantic import ValidationError
        from packages.spine.api.console_api import HandoffIn
        with self.assertRaises(ValidationError):
            HandoffIn(reason="")
        with self.assertRaises(ValidationError):
            HandoffIn(reason="x" * 513)

    # ── the first emergency card ever to terminate ────────────────────
    def test_the_FIRST_emergency_card_EVER_to_TERMINATE(self):
        """Before M5a this sequence was IMPOSSIBLE at the store: every
        card that ever engaged the overlay was terminal-locked for life,
        because nothing moved the axis past `engaged`. The full lawful
        arc — held → rendered(machine) → handed off(human) → disposed
        (human) — now closes an emergency card with a name at every
        step."""
        card = self._card("engaged")
        # the machine's half is exercised end-to-end in test_api via the
        # member surface; here the axis value it produces is minted
        # directly so this witness stays one-process and store-focused.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards SET overlay = 'contact_attempted' "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND overlay = 'engaged'", (T, card))
            self.assertEqual(cur.rowcount, 1)
        confirm_handoff(self.conn, tenant_id=T, card_id=card,
                        actor_ref="op.reyes",
                        reason="member reached 911 while on the line")
        dispose_not_campus(self.conn, tenant_id=T, card_id=card,
                           actor_ref="op.reyes",
                           reason="city property — forwarded to the city")
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, overlay FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s", (T, card))
            base, overlay = cur.fetchone()
        self.assertEqual((base, overlay),
                         ("closed_not_campus", "handoff_confirmed"),
                         "the hold released and the card CLOSED — the "
                         "first emergency termination in the platform's "
                         "life")


# ═════════════════════════════════════════════════════════════════════════
# THE SMS DISTRESS CARD — PR-126 (4), PR-128, PR-131; plan 4683 as amended
# (Amendment 1), signed by door 4687. Written by maker 4691 on 2026-09-30,
# RED on the integrated tip 276fde73 before the arm that turns it.
#
# A person who texts a danger word to the campus number gets the standing
# reply (call 911 or campus safety) and her card sits `engaged`. The governed
# handoff discovered only cards whose web deflection rendered, and an SMS
# card never renders one: no episode, no page, no human on call told. Pass 1b
# (`triage/handoff.py`, `_SMS_ONLY_ENGAGED`) discovers an `engaged` card whose
# EVERY report is `member_sms` as a MANUAL obligation, and pass 5 pages the
# on-call human where a contact is configured (otherwise the episode reads
# `unconfigured_contact` and no page is fabricated: door 4695's A2, added
# 2026-09-30). Nothing is sent to the person, nothing is sealed, and the
# card stays unclosable ~~until the founder rules (FF-8)~~ until a named
# person logs an attempt and a named person confirms it — the founder's
# ruling 126 of 2026-09-30, which answered FF-8; corrected that day by EM-1's
# witness maker (4765), whose class at this file's foot witnesses that end.
#
# The imports sit beside the section they serve, which was appended whole
# after the incumbent class.
# Fictional campuses, contacts and 555-01xx numbers only.
# ═════════════════════════════════════════════════════════════════════════
import importlib  # noqa: E402
import json  # noqa: E402

from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402

#: the three redirect literals that SEAL a showing, a contact or a closure.
_SEALS = ("redirect.deflection_sealed", "redirect.contact_attempted",
          "redirect.handoff_confirmed")


def _young(case, card):
    """True while `card` is younger than pass 1c's provisional clock
    (`triage/release.py::UNRENDERED_MINUTES`), by the database's clock.
    (J6 round 2, door 4993's A2: four legs below hold only while their
    cards are young, and say so by name.)"""
    from packages.spine.triage.release import UNRENDERED_MINUTES
    return case.conn.execute(
        "SELECT clock_timestamp() - created_at < make_interval(mins => %s) "
        "FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
        (UNRENDERED_MINUTES, db_util.TENANT, card)).fetchone()[0]


def _label():
    """An alphabetic suffix, so no digit trips an unrelated input guard."""
    return uuid.uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))


class SmsDistressCardIsSeenByTheHumanOnCall(unittest.TestCase):
    """PR-126 (4): an `engaged` card whose every report is `member_sms` is
    discovered as a manual obligation and its on-call human is paged.

    The class builds its own database. W1 runs on the seed campus (the one
    the living loop's stranger exports); W2 and W3 each run on a fresh
    isolated campus (`gh.handoff_isolated_store_fixture`). No sleep, no
    clock override, no trigger disablement, no skip.
    (2026-09-30, EM-1 plan v2 §5.3-§5.4: W-E28 runs on a fresh isolated
    campus too, and W1's leg 12 carries a positive control.)
    """
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic
    _second_tenant = gh.GovernedHandoffCutBRemaining._second_tenant

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _text(self, number, words):
        """One text through the real webhook: (its reply, its card id)."""
        response = self.client.post("/webhooks/sms/inbound", json={
            "from_number": number, "body": words})
        self.assertEqual(response.status_code, 200, response.text)
        rows = self.conn.execute(
            "SELECT card_id::text, source_channel FROM spine.reports "
            "WHERE tenant_id = %s AND content_text = %s",
            (db_util.TENANT, words)).fetchall()
        self.assertEqual([r[1] for r in rows], ["member_sms"],
                         "FIXTURE: the text was not uniquely admitted")
        return response.json(), rows[0][0]

    def _engaged_card(self, *channels):
        """Direct rows, never evidence for an intake producer: one `engaged`
        card carrying one report per channel named, in
        `test_deflection_channel`'s column shape."""
        card = str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id, overlay) VALUES (%s, 'engaged') "
            "RETURNING card_id", (db_util.TENANT,)).fetchone()[0])
        for channel in channels:
            self.conn.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "verification_tier, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, %s, 'unverified', 'Fictional channel fixture', "
                "'{}', 'tripwire_lexicon')", (db_util.TENANT, card, channel))
        return card

    def _overlay_of(self, card):
        return self.conn.execute(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card)).fetchone()[0]

    def _taken(self):
        return {r[0] for r in self.conn.execute(
            "SELECT card_id::text FROM spine.emergency_handoffs "
            "WHERE tenant_id = %s", (db_util.TENANT,)).fetchall()}

    def test_A_PERSON_WHO_TEXTS_A_DANGER_WORD_is_PAGED_and_OWNED_and_the_RECORD_says_she_CANNOT_yet_be_CLOSED(self):
        """W1 — end to end, fourteen legs (plan 4683 §5 W1, as amended).

        Failure mode: a person who texts a danger word is answered by a
        machine and seen by no human on call — her card sits `engaged` with
        no episode and no page; or, once seen, the record claims more than
        happened: a send, a seal, a closure, a time faster than the truth,
        or her number or her words inside a page.

        Construction: the seed campus (`gh.handoff_fixture`); one on-call
        row, written as C-W15's `_oncall` writes it (no route configures
        on-call); the local test TSA (`living.LivingLoop._authority`); a
        danger text through `POST /webhooks/sms/inbound` from a 555-01xx
        number; a web report never rendered, as the control; the worker's
        own beat, signed; the console routes as `dean-rivera`; a second
        fictional campus with a ratified `fake_auto` artifact and the
        concrete fake in the seam.

        Surfaces read: the webhook's reply; the console's handoff list, card
        read, holds, page acknowledgement, claim and confirmation; the
        store's report, episode, page, attempt, permit and
        delivery-projection rows and the staged payloads; the fake's own
        store; and the published verifier's verdict on the route-served
        export, in its own process (`living.LivingLoop._skeptic`).

        σ: delete the pass-1b loop in `sweep`. First assertion expected to
        fail before the build: leg 5, the list naming the SMS card
        (`[] != [card]`). A red before leg 5 is a fixture failure.
        """
        gh.handoff_fixture(self)
        seed = db_util.TENANT
        self.sign, _ca, ca_path = self._authority()
        # 1. the on-call row: the seat that answers the page (#547)
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s)", (seed, "dean-rivera"))
        # 2. a fictional person texts a danger word
        number, label = "+12015550147", _label()
        words = "There is smoke in the fictional stairwell " + label
        reply, sms = self._text(number, words)
        self.assertEqual(reply, {
            "reply": self.api.SMS_EMERGENCY_REDIRECT + " Your report was received.",
            "disposition": "admitted", "emergency_redirect": True})
        self.assertEqual(self._overlay_of(sms), "engaged")
        # 3. the control: a web danger report whose deflection never renders
        web = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional hall " + _label()})
        self.assertEqual(web.status_code, 200, web.text)
        web_card = web.json()["card_id"]
        self.assertEqual(self._overlay_of(web_card), "engaged")
        # 4. BEAT 1
        first = gh.cutc_beat(self, None, "fictional-sms-w1", sign=self.sign)
        self.assertEqual(first["errors"], {}, first["errors"])
        # (2026-10-11, J6 round 2, door 4993's A2: since ruling 246 the web
        # control stays off the list below only while its card is younger
        # than pass 1c's clock; asserted by name, so a clock change or a slow
        # run cannot flip leg 5 silently.)
        self.assertTrue(_young(self, web_card),
                        "the web control is past UNRENDERED_MINUTES: pass 1c may take it")
        # 5. the operator's list names EXACTLY the SMS card
        gh.handoff_login(self)
        listed = self.client.get("/api/console/emergency-handoffs")
        self.assertEqual(listed.status_code, 200, listed.text)
        items = listed.json()["items"]
        self.assertEqual([i["card_id"] for i in items], [sms],
                         "the person who texted is on no human's list")
        item = items[0]
        self.assertEqual(
            (item["phase"], item["manual_reason"], item["origin_basis"],
             item["first_due_at"], item["predecessor"], item["artifact_id"],
             item["owner_status"], item["attempts"], item["page_status"]),
            ("manual_required", "no_compatible_predecessor", "discovery_only",
             None, None, None, "unassigned", [], "recorded_seam"))
        episode = item["episode_id"]
        read = self.client.get(f"/api/console/cards/{sms}/emergency-handoff")
        self.assertEqual(read.status_code, 200, read.text)
        self.assertEqual((read.json()["episode"]["episode_id"], read.json()["eligibility"]),
                         (episode, "no_compatible_predecessor"))
        # 6. one page; neither her number nor her words inside it
        pages = gh.cutc_pages(self)
        self.assertEqual(len(pages), 1, pages)
        page = pages[0]
        self.assertEqual((page["subject_id"], page["card_id"], page["channel"]),
                         (episode, sms, "seam"))
        sent = [r[0] for r in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'page.sent'", (seed, sms)).fetchall()]
        self.assertEqual(len(sent), 1)
        for blob in [page, *sent, *gh.cutc_facts(self, sms)]:
            text = json.dumps(blob)
            for private in (number, number.lstrip("+"), label, words):
                self.assertNotIn(private, text, "a page or a progress fact "
                                 "carries the person's number or words")
        # 7. the on-call human answers the page
        ack = self.client.post(f"/api/console/pages/{page['page_id']}/acknowledge", json={})
        self.assertEqual(ack.status_code, 200, ack.text)
        self.assertEqual(ack.json()["acknowledged_by"], "dean-rivera")
        self.assertEqual(gh.cutc_episode(self, sms)["page_status"], "acknowledged_seam")
        # 8. a named human claims the episode
        claim = self.client.post(f"/api/console/emergency-handoffs/{episode}/claim", json={
            "request_id": str(uuid.uuid4()),
            "reason": "Fictional on-call takes the texted report."})
        self.assertEqual(claim.status_code, 200, claim.text)
        self.assertEqual((claim.json()["owner_handle"], claim.json()["owner_status"]),
                         ("dean-rivera", "active"))
        # 9. the human tries to close it: REFUSED ~~until the founder rules
        # (FF-8)~~ until a named human records an attempt (ruling 126, which
        # answered FF-8; corrected 2026-09-30 — no attempt is recorded here)
        confirm = self.client.post(f"/api/console/cards/{sms}/handoff-confirmed",
                                   json=gh.CUTC_CONFIRM)
        self.assertEqual(confirm.status_code, 409, confirm.text)
        self.assertIn("the overlay is 'engaged'", confirm.json()["detail"])
        holds = self.client.get(f"/api/console/cards/{sms}/holds")
        self.assertEqual(holds.status_code, 200, holds.text)
        self.assertEqual(holds.json()["overlay"], "engaged")
        after = gh.cutc_episode(self, sms)
        self.assertEqual((after["phase"], after["owner_operator_id"] is not None),
                         ("manual_required", True))
        staged = [r[0] for r in self.conn.execute(
            "SELECT literal FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s", (seed, sms)).fetchall()]
        self.assertFalse(set(staged) & set(_SEALS), staged)
        # 10. honest time: arrival ≤ first observed ≤ paged
        received, origin, paged = self.conn.execute(
            "SELECT r.received_at, h.origin_at, p.sent_at FROM spine.reports r "
            "JOIN spine.emergency_handoffs h ON (h.tenant_id, h.card_id) = (r.tenant_id, r.card_id) "
            "JOIN spine.pages p ON (p.tenant_id, p.page_id) = (h.tenant_id, h.page_id) "
            "WHERE r.tenant_id = %s AND r.card_id = %s", (seed, sms)).fetchone()
        self.assertTrue(received <= origin <= paged, (received, origin, paged))
        # 11. nothing was sent: no attempt, no permit, no delivery row
        self.assertEqual(gh.cutc_attempts(self, sms), [])
        for table in ("emergency_handoff_permits", "delivery_projections"):
            self.assertEqual(self.conn.execute(
                f"SELECT count(*) FROM spine.{table} WHERE tenant_id = %s",
                (seed,)).fetchone()[0], 0, table)
        # 12. a second campus: authority ratified, the fake in the seam — no send
        # (2026-09-30, door 4695's A4, EM-1 plan v2 §5.4: a rendered web card
        # beside the text is the POSITIVE CONTROL — the same beat and the same
        # fake send it, so the text's no-send is not a campus where nothing
        # sends; its one accepted call and one receipt are the web card's.)
        # (2026-10-12, door 5077's A2 and door 5079's A6: the text first runs
        # ALONE — one beat on this campus, the authority ratified and the
        # fake in the seam, and the fake's store must read empty — so a defect
        # that sends a texted card only when no other eligible card shares its
        # beat is refused too. Then the web control is added and the beat
        # runs again; the control's assertions below are unchanged.)
        other = self._second_tenant()
        with gh.cutc_on(self, other):
            gh.cutc_ratify(self)
            path, fake = gh.cutc_fake(self)
            _, other_sms = self._text("+12015550148",
                                      "There is smoke in the fictional annex " + _label())
            gh.cutc_beat(self, fake, "fictional-sms-w1")
            self.assertEqual((gh.cutc_episode(self, other_sms) or {}).get("phase"),
                             "manual_required", "FIXTURE: the lone beat did not take the text")
            self.assertEqual(gh.cutc_store(path, other), ([], {}),
                             "the text sent when it was alone on the campus")
            _, web_there = gh.cutc_card(self)
            gh.cutc_beat(self, fake, "fictional-sms-w1")
            there = gh.cutc_episode(self, other_sms) or {}
            self.assertEqual(
                (there.get("phase"), there.get("manual_reason"), there.get("artifact_id"),
                 there.get("owner_operator_id")),
                ("manual_required", "no_compatible_predecessor", None, None))
            self.assertEqual(gh.cutc_attempts(self, other_sms), [])
            control = gh.cutc_attempts(self, web_there)
            self.assertEqual([(a["status"], a["outcome"]) for a in control],
                             [("observed", "accepted")], "the positive control did not send")
            # ~~self.assertEqual(gh.cutc_store(path, other), ([], {}))~~ (A4)
            receipts, calls = gh.cutc_store(path, other)
            self.assertEqual([r["request"]["attempt_id"] for r in receipts],
                             [a["attempt_id"] for a in control])
            self.assertEqual(calls, {"accepted": 1})
        # 13. BEAT 2: nothing discovered or paged twice
        second = gh.cutc_beat(self, None, "fictional-sms-w1", sign=self.sign)
        self.assertEqual(second["errors"], {}, second["errors"])
        organ = gh.cutc_organ(second)
        self.assertEqual((organ["discovered"], organ["pages"]["sent"]), (0, 0), organ)
        self.assertEqual(gh.cutc_episodes(self), 1)
        self.assertEqual(gh.cutc_operations(self, sms).count("discovered"), 1)
        self.assertEqual(len(gh.cutc_pages(self)), 1)
        # 14. the stranger: the route's export, the published verifier, GREEN
        events = self._skeptic(sms, ca_path)
        chain = [e for e in events if e["card_id"] == sms]
        self.assertEqual([e["literal"] for e in chain], [
            "report.received", "redirect.handoff_progress", "page.sent",
            "page.acknowledged", "redirect.handoff_progress"])
        found, owned = [e for e in chain if e["literal"] == "redirect.handoff_progress"]
        self.assertEqual(
            (found["payload"]["operation"], found["payload"]["to_phase"],
             found["payload"]["reason_code"], found["payload"]["predecessor"]),
            ("discovered", "manual_required", "no_compatible_predecessor", None))
        self.assertEqual(
            (owned["payload"]["operation"], owned["actor_type"], owned["actor_ref"]),
            ("owner_claimed", "human", "dean-rivera"))

    def test_ONLY_an_engaged_card_whose_EVERY_report_is_SMS_is_TAKEN(self):
        """W2 — the arm's predicate, four cards (Amendment 1 §1).

        Failure mode: the arm takes a card it must not — ~~a web card that
        may still render,~~ a mixed card, a report-less card, or an ordinary
        text that named no danger — and makes of it a permanent emergency
        obligation with an immediate, window-blind page. (Struck 2026-09-30,
        door 4695's A3: W2 builds no pure web card; W1's step-3 web control,
        read at leg 5, and C-W3(d) witness that one.)

        Construction: one fresh isolated campus. (a) a danger text through
        the real webhook, `engaged`; (b) a mixed card, one `member_sms` and
        one `member_web` report, direct fixture; (c) a report-less `engaged`
        card, direct fixture; (d) an ordinary text that names no danger,
        through the real webhook — its overlay is read from the store and
        asserted `none` BEFORE the beat, as a FIXTURE assertion, so a text
        that tripped the wire fails as a fixture and never as the witness.
        Then one beat, no seam.

        Surface read: `spine.emergency_handoffs` for the campus — the set of
        card ids taken.

        σ (one hunk of the arm each): σ1 drops `NOT EXISTS(… source_channel
        <>'member_sms')` → (b) taken; σ2 drops `EXISTS(… source_channel=
        'member_sms')` → (c) taken; σ4 drops `AND c.overlay='engaged'` →
        (d) taken. First assertion expected to fail before the build: the
        WITNESS assertion on the taken set, `set() != {a}`.
        """
        gh.handoff_isolated_store_fixture(self)
        danger, a = self._text("+12015550149", "There is smoke in the fictional gym " + _label())
        self.assertIs(danger["emergency_redirect"], True, "FIXTURE (a): no danger word read")
        self.assertEqual(self._overlay_of(a), "engaged", "FIXTURE (a): the wire did not trip")
        b = self._engaged_card("member_sms", "member_web")
        c = self._engaged_card()
        ordinary, d = self._text("+12015550150",
                                 "The fictional study lamp needs a new shade " + _label())
        self.assertIs(ordinary["emergency_redirect"], False, "FIXTURE (d): read as danger")
        self.assertEqual(self._overlay_of(d), "none",
                         "FIXTURE (d): the ordinary text tripped the wire")
        gh.cutc_beat(self, None, "fictional-sms-w2")
        # (2026-10-11, J6 round 2, door 4993's A2: since ruling 246 pass 1c
        # leaves `b_mixed` untaken only while its card is younger than the
        # clock; asserted by name.)
        self.assertTrue(_young(self, b), "b_mixed is past UNRENDERED_MINUTES: pass 1c may take it")
        names = {a: "a_danger_sms", b: "b_mixed", c: "c_reportless", d: "d_ordinary_sms"}
        self.assertEqual(self._taken(), {a}, "WITNESS: the taken set is "
                         + repr(sorted(names.get(x, x) for x in self._taken())))

    def test_the_TWENTY_FIRST_sms_distress_card_is_TAKEN_on_the_NEXT_beat(self):
        """W3 — no self-starvation (plan 4683 §5 W3).

        Failure mode: the arm's LIMIT fills with cards it has already
        discovered, so a new person who texted is never paged — the batch
        starvation C-W29 witnesses for the other passes.

        Construction: one fresh isolated campus; twenty-one `engaged` cards,
        each with one `member_sms` report, by direct fixture (the damper's
        60-s admission window never meets them); beat 1, then beat 2, no
        seam. The performer's batch is twenty (`SETTINGS['batch_limit']`,
        read as a fixture assertion).

        Surface read: the campus's episode count after each beat, and the
        `discovered` progress facts staged per card.

        σ3 (one hunk of the arm): drop its `NOT EXISTS emergency_handoffs`
        clause — the same oldest twenty are renominated, ON CONFLICT creates
        nothing, and the twenty-first is never taken. First assertion
        expected to fail before the build: the count after beat 1,
        `0 != 20`.
        """
        from packages.spine.triage.handoff import SETTINGS
        self.assertEqual(SETTINGS["batch_limit"], 20, "FIXTURE: the batch moved")
        gh.handoff_isolated_store_fixture(self)
        cards = [self._engaged_card("member_sms") for _ in range(21)]
        gh.cutc_beat(self, None, "fictional-sms-w3")
        self.assertEqual(len(self._taken()), 20)
        gh.cutc_beat(self, None, "fictional-sms-w3")
        self.assertEqual(self._taken(), set(cards))
        self.assertEqual([gh.cutc_operations(self, c).count("discovered") for c in cards],
                         [1] * 21)

    def test_W_E28_the_OLDEST_texters_are_TAKEN_FIRST_when_more_than_a_batch_wait(self):
        """W-E28 — oldest texters go first in the arm (PR-140 item 2; door 4695's A1;
        EM-1 plan v2 §5.3). Added 2026-09-30 by witness maker 4765, green at
        birth: it witnesses incumbent bytes nothing else held.

        Failure mode: in a backlog larger than the batch (a deploy, a worker
        that was down), the arm takes the NEWEST texters first, and the
        person who texted earliest waits longest to be paged.

        Construction: one fresh isolated campus; twenty-one `engaged` cards,
        each with one `member_sms` report, by direct fixture; their
        `created_at` read back and asserted strictly increasing (FIXTURE);
        one beat, no seam.

        Surface read: the campus's taken set.

        σ d4 (one hunk of the arm): `_SMS_ONLY_ENGAGED`'s `ORDER BY
        c.created_at` made `DESC` — the newest twenty are taken, the oldest
        card is left, and the taken set is not the oldest twenty.
        """
        from packages.spine.triage.handoff import SETTINGS
        self.assertEqual(SETTINGS["batch_limit"], 20, "FIXTURE: the batch moved")
        gh.handoff_isolated_store_fixture(self)
        cards = [self._engaged_card("member_sms") for _ in range(21)]
        made = [self.conn.execute(
            "SELECT created_at FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card)).fetchone()[0] for card in cards]
        self.assertTrue(all(a < b for a, b in zip(made, made[1:])),
                        "FIXTURE: the cards were not made in a strict order")
        gh.cutc_beat(self, None, "fictional-sms-e28")
        self.assertEqual(self._taken(), set(cards[:20]),
                         "the arm did not take the oldest twenty texters first")


# ═════════════════════════════════════════════════════════════════════════
# A TEXTED EMERGENCY'S LAWFUL END — the founder's ruling 126 of 2026-09-30
# (`exchange/RULINGS_2026-09-30.md:37`); the option he selected there is
# cited by that line and not restated here. As built, and as the tests
# below drive it: an attempt a named person logs in their own name moves
# the hold out of `engaged`, and the existing confirmation follows.
#
# EM-1 plan v2 §5.1-§5.2 (investigator 4728) with its Errata 1, which governs
# where they differ; signed by plan door 4741. Written by EM-1's witness
# maker (4765) on 2026-09-30, RED at r17 `d3c31be4` before the act exists:
# no route `POST /api/console/cards/{card_id}/contact-attempted`, no
# `sms_only` in the holds read. The builder changes no line of this class.
#
# Fictional campuses, handles and 555-01xx numbers only. The two real-shaped
# probes are assembled at run time (the `_asm` precedent,
# `test_console_instruction.py`), and no assertion message carries one.
# ═════════════════════════════════════════════════════════════════════════
#: A human's own words for what was tried; no digit in either.
_R1 = "Fictional: rang back from the campus desk; no answer."
_R2 = "Fictional: second call-back from the desk; voicemail left."
#: The texted card's whole verified chain once it has ended lawfully.
_TEXTED_END = ["report.received", "redirect.handoff_progress", "page.sent",
               "redirect.contact_attempted", "redirect.contact_attempted",
               "redirect.handoff_confirmed", "redirect.handoff_progress"]


class TextedEmergencyEndsByANamedHumansOwnAttempt(unittest.TestCase):
    """Ruling 126: a texted emergency ends by a NAMED human's own recorded
    contact attempt, then the incumbent confirmation — and by nothing else.

    The class builds its own database. W-E1 runs on the seed campus (the
    one the living loop's stranger exports) beside a second campus; W-I1 on
    a fresh isolated campus beside a second one. No sleep, no clock
    override, no trigger disablement, no skip.
    (2026-10-12, round 2: W-L1 runs on a fresh isolated campus too. It
    synchronises its two connections by events and by polling the
    database's own `pg_stat_activity` under a bound — a poll, never a
    sleep that a result depends on.)
    (2026-10-12, round 2: W-B1 runs on a fresh isolated campus too.)
    """
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic
    _second_tenant = gh.GovernedHandoffCutBRemaining._second_tenant
    _text = SmsDistressCardIsSeenByTheHumanOnCall._text
    _engaged_card = SmsDistressCardIsSeenByTheHumanOnCall._engaged_card
    _overlay_of = SmsDistressCardIsSeenByTheHumanOnCall._overlay_of

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _attempt(self, card, reason=_R1):
        """The act, through its route, as the signed-in human."""
        return self.client.post(f"/api/console/cards/{card}/contact-attempted",
                                json={"reason": reason})

    def _attempts_staged(self, card):
        """Staged `redirect.contact_attempted` rows naming `card` in ANY
        campus: the owner DSN reads past RLS, which is the point."""
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE card_id = %s "
            "AND literal = 'redirect.contact_attempted'", (card,)).fetchone()[0]

    def test_a_TEXTED_EMERGENCY_reaches_its_LAWFUL_END_by_a_HUMANS_OWN_ATTEMPT_then_the_CONFIRMATION_and_a_STRANGER_VERIFIES_IT(self):
        """W-E1 — end to end (plan v2 §5.1).

        Failure mode: a person who texted a danger word holds a card that
        can never end lawfully; or it ends by a record that claims more than
        happened — a machine attempt, a send, a deflection, a reach; or a
        stranger holding the export cannot see who did what.

        Construction: campus O (`_second_tenant`, inside `gh.cutc_on`) with
        a ratified `fake_auto` artifact, the concrete fake in the seam, a
        rendered web card as the control and a texted card `osms`; then the
        seed campus (`gh.handoff_fixture`) with the local test TSA, one
        on-call row and a texted card `sms`. Every human act is a console
        route as `dean-rivera`; every machine act is the worker's own beat.

        Legs: O1 campus O's beat sends the web control and nothing for the
        text; L1 the seed beat discovers `sms` as a manual obligation; L2
        the confirmation is refused at `engaged`; L3 a named human records
        an attempt; L4 the holds read shows `contact_attempted` and
        `sms_only`; L5 on campus O the same act moves `osms` and still
        nothing sends; L6 the seed beat widens nothing; L7 a second attempt
        is sealed; L8 the incumbent confirmation applies; L9 the episode
        ends `human_confirmed`; L10 the stranger verifies the route's export
        GREEN, and the chain carries both attempts under the human's name
        and no deflection.

        σ (the builder's, once green): σ1 delete the act's overlay swap →
        L4; σ2 drop the payload's `_actor` → the seated fold quarantines both
        attempts → L10.

        First assertion expected to fail before the build: L3, `404 != 200`
        (`405 != 200` where the console build is mounted: app.py's catch-all
        is GET-only). A red before L3 is a fixture failure.
        """
        gh.handoff_fixture(self)
        seed = db_util.TENANT
        self.sign, _ca, ca_path = self._authority()
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s)", (seed, "fictional-em1-oncall"))
        # O1. campus O: the fake sends the web control, and nothing for the text
        other = self._second_tenant()
        with gh.cutc_on(self, other):
            gh.cutc_ratify(self)
            path, fake = gh.cutc_fake(self)
            _, web = gh.cutc_card(self)
            _, osms = self._text("+12015550152",
                                 "There is smoke in the fictional annex " + _label())
            beat = gh.cutc_beat(self, fake, "fictional-em1-o")
            self.assertEqual(beat["errors"], {}, beat["errors"])
            control = gh.cutc_attempts(self, web)
            self.assertEqual([(a["status"], a["outcome"]) for a in control],
                             [("observed", "accepted")], "the web control did not send")
            web_ids = [a["attempt_id"] for a in control]
            found = gh.cutc_episode(self, osms) or {}
            self.assertEqual(
                (found.get("phase"), found.get("manual_reason"), found.get("artifact_id")),
                ("manual_required", "no_compatible_predecessor", None))
            self.assertEqual(gh.cutc_attempts(self, osms), [])
            self.assertEqual([r["request"]["attempt_id"]
                              for r in gh.cutc_store(path, other)[0]], web_ids)
        # the seed campus: a fictional person texts a danger word
        _, sms = self._text("+12015550151",
                            "There is smoke in the fictional boathouse " + _label())
        self.assertEqual(self._overlay_of(sms), "engaged", "FIXTURE: the wire did not trip")
        # L1. the beat discovers her card as a manual obligation
        first = gh.cutc_beat(self, None, "fictional-em1", sign=self.sign)
        self.assertEqual(first["errors"], {}, first["errors"])
        discovered = gh.cutc_episode(self, sms) or {}
        self.assertEqual(
            (discovered.get("phase"), discovered.get("manual_reason"),
             discovered.get("origin_basis")),
            ("manual_required", "no_compatible_predecessor", "discovery_only"))
        # L2. before any attempt, the confirmation is refused, the state named
        gh.handoff_login(self)
        early = self.client.post(f"/api/console/cards/{sms}/handoff-confirmed",
                                 json=gh.CUTC_CONFIRM)
        self.assertEqual(early.status_code, 409, early.text)
        self.assertIn("the overlay is 'engaged'", early.json()["detail"])
        # L3. a named person logs an attempt of their own
        attempted = self._attempt(sms)
        self.assertEqual(attempted.status_code, 200, attempted.text)
        # L4. the hold moved by a human act, and the read says she texted
        holds = self.client.get(f"/api/console/cards/{sms}/holds")
        self.assertEqual(holds.status_code, 200, holds.text)
        self.assertEqual(holds.json()["overlay"], "contact_attempted")
        self.assertIs(holds.json().get("sms_only"), True)
        # L5. campus O: the same act moves `osms`, and still nothing is sent
        with gh.cutc_on(self, other):
            gh.handoff_login(self)
            there = self._attempt(osms)
            self.assertEqual(there.status_code, 200, there.text)
            beat = gh.cutc_beat(self, fake, "fictional-em1-o")
            self.assertEqual(beat["errors"], {}, beat["errors"])
            self.assertEqual(self._overlay_of(osms), "contact_attempted")
            self.assertEqual(gh.cutc_attempts(self, osms), [])
            self.assertEqual([r["request"]["attempt_id"]
                              for r in gh.cutc_store(path, other)[0]], web_ids)
            read = self.client.get(f"/api/console/cards/{osms}/emergency-handoff")
            self.assertEqual(read.status_code, 200, read.text)
            self.assertEqual(read.json()["eligibility"], "no_compatible_predecessor")
            after = gh.cutc_episode(self, osms) or {}
            self.assertEqual(
                (after.get("phase"), after.get("manual_reason"), after.get("revision")),
                (found.get("phase"), found.get("manual_reason"), found.get("revision")))
        # L6. the seed campus's next beat widens nothing and seals no deflection
        gh.handoff_login(self)
        second = gh.cutc_beat(self, None, "fictional-em1", sign=self.sign)
        self.assertEqual(second["errors"], {}, second["errors"])
        kept = gh.cutc_episode(self, sms) or {}
        self.assertEqual(
            (kept.get("phase"), kept.get("manual_reason"), kept.get("revision")),
            (discovered.get("phase"), discovered.get("manual_reason"),
             discovered.get("revision")))
        read = self.client.get(f"/api/console/cards/{sms}/emergency-handoff")
        self.assertEqual(read.status_code, 200, read.text)
        self.assertEqual(read.json()["eligibility"], "no_compatible_predecessor")
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'redirect.deflection_sealed'",
            (seed, sms)).fetchone()[0], 0)
        # L7. a second attempt is recorded; the hold does not move again
        again = self._attempt(sms, _R2)
        self.assertEqual(again.status_code, 200, again.text)
        self.assertEqual(self._overlay_of(sms), "contact_attempted")
        # L8. the incumbent confirmation, unchanged, now applies
        confirmed = self.client.post(f"/api/console/cards/{sms}/handoff-confirmed",
                                     json=gh.CUTC_CONFIRM)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        # L9. the beat ends the episode by the human's confirmation
        third = gh.cutc_beat(self, None, "fictional-em1", sign=self.sign)
        self.assertEqual(third["errors"], {}, third["errors"])
        self.assertEqual((gh.cutc_episode(self, sms) or {}).get("phase"), "human_confirmed")
        self.assertEqual(gh.cutc_operations(self, sms), ["discovered", "human_confirmed"])
        # L10. the stranger: the route's export, the published verifier, GREEN
        events = self._skeptic(sms, ca_path)
        chain = [e for e in events if e["card_id"] == sms]
        self.assertEqual([e["literal"] for e in chain], _TEXTED_END)
        self.assertEqual(
            [(e["actor_type"], e["actor_ref"], e["payload"]) for e in chain
             if e["literal"] == "redirect.contact_attempted"],
            [("human", "dean-rivera",
              {"variant": "human_recorded", "by": "dean-rivera", "reason": _R1}),
             ("human", "dean-rivera",
              {"variant": "human_recorded", "by": "dean-rivera", "reason": _R2})])
        self.assertEqual(
            [(e["actor_type"], e["actor_ref"]) for e in chain
             if e["literal"] == "redirect.handoff_confirmed"],
            [("human", "dean-rivera")])

    def test_a_TEXT_of_RESERVED_WORDS_ALONE_reaches_the_SAME_LAWFUL_END_and_a_STRANGER_VERIFIES_IT(self):
        """W-RW-END — end to end: a hold placed by a reserved word, walked to
        ruling 126's end. EM-2's W1 stops at the page and W-E1 walks a
        tripwire word, so neither walks this composition.

        Failure mode: a person who texts nothing but reserved words is held
        and paged (ruling 127), and the hold then cannot end, because the
        attempt, the holds read or the confirmation works only for a card a
        tripwire word engaged; or it ends and a stranger holding the export
        cannot see who acted, or sees a deflection nobody was shown.

        Construction: one fresh isolated campus
        (`gh.handoff_isolated_store_fixture`), because W-E1 has signed the
        seed campus's chain under an authority this method cannot pin; its
        on-call row; the local test authority; "URGENT" alone from a 555-01xx number through the real webhook. It
        is a reserved word and neither 911 nor SOS, so only the
        wholly-reserved branch of `reserved_word_hit` can hold it. Every
        human act is a console route as `dean-rivera`; every machine act is
        the worker's own signed beat.

        Legs: 1 the tripwire says no and the reserved-word rule says yes; 2
        the reply opens with the redirect; 3 the card reads `engaged`; 4 the
        beat records `manual_required` and pages the on-call contact; 5 the
        confirmation is refused at `engaged`; 6 a named human logs an attempt;
        7 the holds read says `contact_attempted` and `sms_only`; 8 the
        confirmation now applies; 9 the episode ends `human_confirmed`; 10 the
        published verifier reads the route's export GREEN, and the chain seals
        the reserved-word verdict, names the human on the attempt and holds
        no deflection.

        σ (once green): turn off the reserved verdict in `intake._verdicts`;
        make `triage/release.py::sms_only` return False.

        First failure expected before the build: the import of
        `reserved_word_hit`. With that import and leg 1 cut from a throwaway
        copy, leg 3, `'none' != 'engaged'`; a red before leg 3 there is a
        fixture failure.
        """
        from unittest.mock import patch

        from packages.spine.intake.tripwire import reserved_word_hit, tripwire_hit
        gh.handoff_isolated_store_fixture(self)
        self.sign, _ca, ca_path = self._authority()
        contact = "fictional-reserved-end-oncall"
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s)", (db_util.TENANT, contact))
        words = "URGENT"
        # 1. only the second verdict is exercised
        self.assertIs(tripwire_hit(words), False)
        self.assertIs(reserved_word_hit(words), True)
        reply, card = self._text("+12015550159", words)
        # 2. the reply opens with the redirect
        self.assertTrue(reply["reply"].startswith(self.api.SMS_EMERGENCY_REDIRECT), reply)
        self.assertIs(reply["emergency_redirect"], True)
        # 3. the hold
        self.assertEqual(self._overlay_of(card), "engaged",
                         "reserved words alone were answered and held by nobody")
        # 4. one signed beat: a manual obligation, and a page for the on-call contact
        first = gh.cutc_beat(self, None, "fictional-reserved-end", sign=self.sign)
        self.assertEqual(first["errors"], {}, first["errors"])
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual(
            (found.get("phase"), found.get("manual_reason"), found.get("origin_basis")),
            ("manual_required", "no_compatible_predecessor", "discovery_only"))
        self.assertEqual([(p["card_id"], p["contact_ref"]) for p in gh.cutc_pages(self)],
                         [(card, contact)])
        # 5. before any attempt, the confirmation is refused, the state named
        gh.handoff_login(self)
        early = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                                 json=gh.CUTC_CONFIRM)
        self.assertEqual(early.status_code, 409, early.text)
        self.assertIn("the overlay is 'engaged'", early.json()["detail"])
        # 6. a named person logs an attempt of their own
        attempted = self._attempt(card)
        self.assertEqual(attempted.status_code, 200, attempted.text)
        # 7. the hold moved by a human act, and the read says she texted
        holds = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(holds.status_code, 200, holds.text)
        self.assertEqual(holds.json()["overlay"], "contact_attempted")
        self.assertIs(holds.json().get("sms_only"), True)
        # 8. the incumbent confirmation now applies
        confirmed = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                                     json=gh.CUTC_CONFIRM)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        # 9. the next beat ends the episode by the human's confirmation
        second = gh.cutc_beat(self, None, "fictional-reserved-end", sign=self.sign)
        self.assertEqual(second["errors"], {}, second["errors"])
        self.assertEqual((gh.cutc_episode(self, card) or {}).get("phase"), "human_confirmed")
        # 10. the stranger: the route's export, the published verifier, GREEN
        # ponytail: `_skeptic` pins the head of `living.T1`, the seed campus, so
        # it is pointed at this campus for this one call. The upgrade is a tenant
        # argument on `_skeptic`, in a file the named replay binds.
        with patch.object(living, "T1", db_util.TENANT):
            chain = [e for e in self._skeptic(card, ca_path) if e["card_id"] == card]
        self.assertEqual([e["literal"] for e in chain], [
            "report.received", "redirect.handoff_progress", "page.sent",
            "redirect.contact_attempted", "redirect.handoff_confirmed",
            "redirect.handoff_progress"])
        self.assertEqual((chain[0]["payload"]["tripwire"]["hit"],
                          chain[0]["payload"]["reserved_word"]["hit"]), (False, True))
        self.assertEqual(
            [(e["actor_type"], e["actor_ref"], e["payload"]) for e in chain
             if e["literal"] == "redirect.contact_attempted"],
            [("human", "dean-rivera",
              {"variant": "human_recorded", "by": "dean-rivera", "reason": _R1})])
        self.assertNotIn("redirect.deflection_sealed", [e["literal"] for e in chain])

    def test_ONLY_a_TEXTED_card_whose_hold_is_LIVE_and_in_THIS_campus_takes_a_HUMANS_ATTEMPT(self):
        """W-I1 — the act's refusals (plan v2 §5.2; Errata 1 E1; the hand's
        A2 of 2026-09-30).

        Failure mode: the act moves or seals where it must not — a card that
        holds a report that did not arrive by text, a card with no report, a
        hold that is not live, a card of another campus — or it seals an
        invisible reason, or a real person's number typed into the reason.
        (2026-10-12, J6 round 3, door 5041's A6: ~~"a card that holds a
        report that did not arrive by text"~~ — since the founder's ruling
        246 an old web or mixed card with no render confirmation from its page
        takes the attempt, past `UNRENDERED_MINUTES`; (b) and (d) here are
        refused because they are young, which I2 now asserts by name, and
        `NeverRenderedWebCardIsOwnedAndEnds` witnesses the old ones.)

        Construction: one fresh isolated campus: (a) a danger text through
        the real webhook, `engaged`; (b) a mixed card and (c) a report-less
        `engaged` card, direct fixtures; (d) a web danger report never
        rendered, `engaged`; (e) an ordinary text, overlay `none` (FIXTURE);
        and (f) a REAL texted card on a second campus.

        Legs: I1 (a) takes the attempt; I2 (b), (c), (d) and (e) are refused
        409 with nothing staged, (e)'s sentence naming `'none'`; I3 an
        invisible reason is refused 422; I4 and I4b a reason holding a
        real-shaped number — dashed, then `+1` and ten digits written
        together, each assembled at run time — is refused 422, never echoed,
        and (a)'s staged count is unchanged by the refused call (never a
        literal zero: I1 staged one); I5 a card no campus holds, and I6 the
        real card of campus two, each read the flat 404 with nothing staged
        in any campus; I7 after the confirmation the act is refused, the
        state named.

        CEILING (Errata 1 E1): I4b is green only on a base that carries
        PII-1's cure of the person-data guard; on any other base, once
        built, it is red by that ceiling, not by a build defect.
        (2026-10-12, door 5077's A4 and door 5079's A4: after I7 the hold
        is not live, so I4b's "nothing staged" cannot fail there and only
        its 422 bites. I4b-live, beside I4, puts the same probe to the
        act while the hold is LIVE — the path where a missed number
        would be sealed. The after-I7 probe is kept.)
        (2026-11-04, bare-appeal-end, the hand's decision:
        (c) is refused now because no appeal stands behind it; the card an
        un-anchored appeal births takes the act, and
        `BareAppealCardEndsByANamedHumansOwnAttempt` witnesses it. No assertion
        here moved. σ: widening `bare_appeal` to "no report" alone → (c) 200.)

        σ (the builder's, once green): σ1 drop `NOT EXISTS(… <> 'member_sms')`
        → (b) 200; σ2 drop `EXISTS` → (c) 200; σ3 drop the state check → (e)
        200 and I7 200; σ4 drop the visible-reason belt → I3 409; σ5 drop the
        person-data belt → I4 and I4b 200; σ6 drop `tenant_id` from the act's
        card lock → I6 409.

        First assertion expected to fail before the build: I1, `404 != 200`.
        """
        from packages.spine.api import console_api
        gh.handoff_isolated_store_fixture(self)
        danger, a = self._text("+12015550155", "There is smoke in the fictional gym " + _label())
        self.assertIs(danger["emergency_redirect"], True, "FIXTURE (a): no danger word read")
        self.assertEqual(self._overlay_of(a), "engaged", "FIXTURE (a): the wire did not trip")
        b = self._engaged_card("member_sms", "member_web")
        c = self._engaged_card()
        web = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional hall " + _label()})
        self.assertEqual(web.status_code, 200, web.text)
        d = web.json()["card_id"]
        self.assertEqual(self._overlay_of(d), "engaged", "FIXTURE (d): the wire did not trip")
        ordinary, e = self._text("+12015550156",
                                 "The fictional study lamp needs a new shade " + _label())
        self.assertIs(ordinary["emergency_redirect"], False, "FIXTURE (e): read as danger")
        self.assertEqual(self._overlay_of(e), "none",
                         "FIXTURE (e): the ordinary text tripped the wire")
        with gh.cutc_on(self, self._second_tenant()):
            _, f = self._text("+12015550157", "There is smoke in the fictional barn " + _label())
            self.assertEqual(self._overlay_of(f), "engaged", "FIXTURE (f): the wire did not trip")
        gh.handoff_login(self)
        # I1. the texted card whose hold is live takes the attempt
        first = self._attempt(a)
        self.assertEqual(first.status_code, 200, first.text)
        # (2026-10-11, J6 round 2, door 4993's A2: since ruling 246 (b) and
        # (d) are refused below only because their cards are younger than
        # the clock; asserted by name here, and their refusal is the
        # young-card one, after the loop.)
        for name, card in (("b mixed", b), ("d web", d)):
            self.assertTrue(_young(self, card), name + " is past UNRENDERED_MINUTES")
        # I2. a card that is not wholly texted, or whose hold is not live
        for name, card in (("b mixed", b), ("c report-less", c), ("d web", d)):
            refused = self._attempt(card)
            self.assertEqual(refused.status_code, 409, name)
            self.assertEqual(self._attempts_staged(card), 0, name)
        for name, card in (("b mixed", b), ("d web", d)):
            self.assertIn("may still do so", self._attempt(card).json()["detail"], name)
            self.assertEqual(self._attempts_staged(card), 0, name)
        not_live = self._attempt(e)
        self.assertEqual(not_live.status_code, 409, "e ordinary text")
        self.assertEqual(self._attempts_staged(e), 0, "e ordinary text")
        self.assertIn("'none'", not_live.json()["detail"])
        # I3. an invisible reason is no reason
        staged = self._attempts_staged(a)
        blank = self._attempt(a, "​")
        self.assertEqual(blank.status_code, 422)
        self.assertEqual(self._attempts_staged(a), staged)
        def refuses(leg, number):
            dirty = self._attempt(a, "Rang " + number + " from the desk; no answer.")
            self.assertEqual(dirty.status_code, 422, leg)
            self.assertFalse(number in dirty.text, leg + ": the refusal echoes the number")
            self.assertEqual(self._attempts_staged(a), staged, leg)

        # I4. a real-shaped number in the reason: refused, never echoed (I4b,
        # the same probe written `+1` and ten digits together, is LAST: see
        # its dated note at this method's foot)
        refuses("I4", "".join(("212", "-", "555", "-", "4242")))
        # I4b-live (2026-10-12, door 5077's A4, door 5079's A4): the `+1`
        # and ten digits written together, while the hold is LIVE —
        # refused 422, never echoed, and (a)'s staged count unchanged
        refuses("I4b-live", "".join(("+1", "212", "555", "4242")))
        # I5. a card no campus holds: the flat miss
        missing = self._attempt(str(uuid.uuid4()))
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json().get("detail"), console_api._FLAT_MISS)
        # I6. a REAL texted card of another campus: the same flat miss, and
        # nothing staged for it in any campus
        foreign = self._attempt(f)
        self.assertEqual(foreign.status_code, 404)
        self.assertEqual(foreign.json().get("detail"), console_api._FLAT_MISS)
        self.assertEqual(self._attempts_staged(f), 0)
        # I7. after the confirmation the hold is not live: refused, the state named
        confirmed = self.client.post(f"/api/console/cards/{a}/handoff-confirmed",
                                     json=gh.CUTC_CONFIRM)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        late = self._attempt(a)
        self.assertEqual(late.status_code, 409, late.text)
        self.assertIn("'handoff_confirmed'", late.json()["detail"])
        self.assertEqual(self._attempts_staged(a), staged)
        # I4b, LAST. Moved here from beside I4 on 2026-09-30 by EM-1's
        # witness maker (4765), on the coordinator's word, for Errata 1 E1's
        # PII-1 ceiling: on a base without PII-1 the guard for person data
        # misses `+1` and ten digits written together, so once the act is
        # built I4b is red there by that ceiling, not by a build defect.
        # Placed last, it lets the builder observe I5-I7 on r17 before PII-1
        # lands. The assertions and the run-time assembly are I4's.
        refuses("I4b", "".join(("+1", "212", "555", "4242")))

    def test_W_L1_the_act_HOLDS_its_card_lock_so_a_CONFIRMATION_waits_for_the_ATTEMPT(self):
        """W-L1 — the act's card lock (plan D-5's second option; door 5079's
        A2, door 4801's A2; added 2026-10-12, round 2).

        Failure mode: an attempt reads the hold live, a confirmation commits
        on another connection meanwhile, and the attempt then seals onto a
        card whose hold is already released — the state I7 says must refuse
        — while the chain, read clock-first, cannot show the misorder.

        Construction: one fresh isolated campus; one texted `engaged` card by
        direct fixture, attempted once by the act (now `contact_attempted`).
        Connection A runs a second attempt through a test-only seam — a
        cursor that stops right after the act's card read (its first
        `SELECT overlay FROM spine.cards`) until the test releases it; the
        product path is unchanged. Connection B then runs `confirm_handoff`.
        The observer reads B's backend in `pg_stat_activity`.

        Legs: L1 B waits on a lock while A holds its read, and never
        finishes first; L2 released, both acts succeed; L3 the attempt is
        staged before the confirmation (`staging_seq`, assigned at insert)
        and the card ends `handoff_confirmed`.

        σ: drop `FOR UPDATE` from the act's card read → B commits while A
        holds its stale read → L1.
        """
        import threading
        import time
        from packages.spine.triage.release import record_contact_attempt
        gh.handoff_isolated_store_fixture(self)
        t = db_util.TENANT
        card = self._engaged_card("member_sms")
        record_contact_attempt(self.conn, tenant_id=t, card_id=card,
                               actor_ref="dean-rivera", reason=_R1)
        self.assertEqual(self._overlay_of(card), "contact_attempted", "FIXTURE")
        read, go = threading.Event(), threading.Event()
        done, errors = {}, {}

        class _Paused:
            """The seam: a cursor that pauses after the act's card read."""
            def __init__(self, cur):
                self._cur = cur

            def __enter__(self):
                self._cur.__enter__()
                return self

            def __exit__(self, *exc):
                return self._cur.__exit__(*exc)

            def __getattr__(self, name):
                return getattr(self._cur, name)

            def execute(self, sql, *args, **kwargs):
                result = self._cur.execute(sql, *args, **kwargs)
                if sql.startswith("SELECT overlay FROM spine.cards") and not read.is_set():
                    read.set()
                    go.wait(60)
                return result

        class _Seam:
            def __init__(self, conn):
                self._conn = conn

            def cursor(self, *args, **kwargs):
                return _Paused(self._conn.cursor(*args, **kwargs))

            def __getattr__(self, name):
                return getattr(self._conn, name)

        def connect():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            self.addCleanup(conn.close)
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
            return conn

        a_conn, b_conn = connect(), connect()
        b_pid = b_conn.info.backend_pid

        def run(name, act):
            try:
                act()
                done[name] = True
            except Exception as exc:  # recorded and asserted below
                errors[name] = repr(exc)

        attempt = threading.Thread(target=run, args=("attempt", lambda: record_contact_attempt(
            _Seam(a_conn), tenant_id=t, card_id=card, actor_ref="dean-rivera", reason=_R2)))
        confirm = threading.Thread(target=run, args=("confirm", lambda: confirm_handoff(
            b_conn, tenant_id=t, card_id=card, actor_ref="dean-rivera",
            reason=gh.CUTC_CONFIRM["reason"])))
        attempt.start()
        try:
            self.assertTrue(read.wait(30), "FIXTURE: the attempt never reached its card read")
            confirm.start()
            # L1. B waits on the lock A holds, and never finishes first
            deadline, blocked = time.monotonic() + 30, False
            while confirm.is_alive() and time.monotonic() < deadline:
                row = self.conn.execute("SELECT wait_event_type FROM pg_stat_activity "
                                        "WHERE pid = %s", (b_pid,)).fetchone()
                if row and row[0] == "Lock":
                    blocked = True
                    break
                time.sleep(0.01)
            self.assertTrue(blocked, "the confirmation committed while the attempt held its "
                            "read of the hold" if not confirm.is_alive()
                            else "bound reached: the confirmation neither waited nor finished")
        finally:
            go.set()
            attempt.join(60)
            confirm.join(60)
        # L2. released, both acts succeed
        self.assertEqual((errors, done), ({}, {"attempt": True, "confirm": True}))
        # L3. the lawful order: the attempt staged before the confirmation
        self.assertEqual([r[0] for r in self.conn.execute(
            "SELECT literal FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY staging_seq", (t, card)).fetchall()],
            ["redirect.contact_attempted", "redirect.contact_attempted",
             "redirect.handoff_confirmed"])
        self.assertEqual(self._overlay_of(card), "handoff_confirmed")

    def test_W_B1_the_act_ITSELF_refuses_NOBODY_and_an_INVISIBLE_reason_beneath_the_route(self):
        """W-B1 — the act's own two belts, called directly, no route (door
        5079's A3; added 2026-10-12, round 2).

        Failure mode: a caller other than the route records an attempt by
        nobody, or with no visible reason, and it is sealed. Today the
        route's operator handle and its 422 belt mask both.

        Construction: one fresh isolated campus; one texted `engaged` card
        by direct fixture, which the act would otherwise take.

        Legs: B1 a blank `actor_ref` is a `ValueError` naming nobody's
        attempt; B2 an invisible reason is `ValueError(ATTEMPT_WITHOUT_REASON)`;
        B3 the card is still `engaged` and nothing is staged.

        σ: drop the act's name belt → B1; drop its reason belt → B2.
        """
        from packages.spine.triage.release import (
            ATTEMPT_WITHOUT_REASON, record_contact_attempt)
        gh.handoff_isolated_store_fixture(self)
        t = db_util.TENANT
        card = self._engaged_card("member_sms")
        # B1. nobody's attempt
        with self.assertRaises(ValueError) as nobody:
            record_contact_attempt(self.conn, tenant_id=t, card_id=card,
                                   actor_ref="  ", reason=_R1)
        self.assertIn("nobody's attempt", str(nobody.exception))
        # B2. an invisible reason is no reason
        with self.assertRaises(ValueError) as blank:
            record_contact_attempt(self.conn, tenant_id=t, card_id=card,
                                   actor_ref="dean-rivera", reason="\u200b")
        self.assertEqual(str(blank.exception), ATTEMPT_WITHOUT_REASON)
        # B3. nothing moved, nothing staged
        self.assertEqual(self._overlay_of(card), "engaged")
        self.assertEqual(self._attempts_staged(card), 0)


# ═════════════════════════════════════════════════════════════════════════
# A WEB DISTRESS CARD WITH NO RENDER CONFIRMATION FROM ITS PAGE — the
# founder's ruling 246 (`exchange/RULINGS_2026-10-11.md:49`) and the option
# he chose, cited by that line alone. In code, pass 1c takes and pages a card
# whose age exceeds the PROVISIONAL minutes (PS-108, under ruling 72; its
# 2 minutes equal ruling 189's cadence); from then on, the act of ruling 126
# applies as on a texted card. Investigator 4955 (INV-J6) found that a crash,
# a shut tab, a stale bundle or a queued report leaves it `engaged`: no episode, page, clock,
# no human. Written by maker 4956 on 2026-10-11, RED on EM-1's tip
# `df4ffa79` before pass 1c, the widened act and the claimed owner's clock.
#
# THE CLOCKS, AND HOW EACH IS CONTROLLED. A card's age is
# `spine.cards.created_at`, which no trigger guards; these witnesses
# backdate it (`test_paging`'s and `test_stale_clock`'s precedent) — three
# minutes for a card past the provisional two, nothing for a young one. The
# claimed owner's clock starts at the claim, a staged fact the 0127 guard
# keeps immutable, so W-J6-3 waits on the DATABASE clock instead
# (`gh.cutc_until`, test_governed_handoff's own way). No trigger disabled,
# no skip. Fictional campuses, handles and wording only.
# ═════════════════════════════════════════════════════════════════════════
_R3 = "Fictional: third call-back from the desk; line busy."
_R4 = "Fictional: fourth call-back from the desk; no answer."
_R5 = "Fictional: fifth call-back from the desk; voicemail left."
#: The never-rendered web card's whole verified chain once it has ended.
_WEB_END = ["report.received", "redirect.handoff_progress", "page.sent",
            "redirect.handoff_progress", "redirect.contact_attempted",
            "redirect.handoff_confirmed", "redirect.handoff_progress"]

# ═════════════════════════════════════════════════════════════════════════
# THE EIGHT WAIT TOGETHER (maker 7076, 2026-11-03, root 6319's ruling of that
# day on investigator 7072's measure). Eight witnesses of the class below wait
# on the DATABASE clock while ruling 189's real cadence passes: about seventeen
# minutes one after another, and CI's statespec shard holding this module ran
# past its cap. Each already builds its own isolated campus, so their clocks
# are independent, and they now wait TOGETHER: the module waits about as long
# as the longest chain (W-J6-17's), not the sum.
#
# How. The first of the eight that unittest runs starts all eight bodies, each
# in its own thread on its own instance of the class. They take TURNS: one lock
# is held by whichever body is acting and is handed over only inside a wait
# (`_until`, which calls `gh.cutc_until` itself, with the same condition, bound
# and message). No two bodies act at once; only their waits overlap. Each test
# then raises its OWN body's failure, so a red names its scenario.
#
# How this could go wrong, each named first, and what holds it:
#  1. a test reports green though its body never ran or never ended: every
#     outcome starts as an error, and only a body that returns having passed
#     at least one of its waits clears it (each of the eight has one or more);
#  2. a failure reported under another test's name, or hidden by an earlier
#     one: one outcome per test name, each raised by its own test;
#  3. a body acting on another body's campus: the campus lives in two process
#     globals (`db_util.TENANT`, and `SPINE_TENANT_ID` in the environment), so
#     each turn restores its own, and every fixture starts from the base, so
#     each patch a fixture starts restores the base, in whatever order;
#  4. a bound loosened or a wait shortened: the wait is `gh.cutc_until`,
#     entered at the same point with the same arguments;
#  5. two bodies acting at once on the one app: the turn lock;
#  6. the last body's campus leaking into the tests after the eight: the base
#     is restored once all eight have ended.
# ponytail: threads taking turns in one process. Ceiling: a FIXTURE window (an
# attempt or a render "still under two minutes old") also absorbs the turns of
# the other bodies acting meanwhile, seconds against windows of about a minute;
# if turns ever grow near a window, run each body in its own process instead.
import os  # noqa: E402
import threading  # noqa: E402


def _campus():
    """The two process globals a campus lives in (failure mode 3)."""
    return db_util.TENANT, dict(os.environ)


def _enter(campus):
    """Make a campus from `_campus()` the process's own again."""
    tenant, env = campus
    db_util.TENANT = tenant
    for key in set(os.environ) - set(env):
        del os.environ[key]
    os.environ.update(env)


def _run_together(cls):
    """Run the bodies of `cls._TOGETHER` TOGETHER (above): {test name: the
    failure its body raised, or None once its body returned}."""
    turn, base = threading.Lock(), _campus()
    outcomes = {name: RuntimeError(f"{name}: its body never ended beside the other waiting witnesses")
                for name in cls._TOGETHER}

    def body(case):
        name = case._testMethodName
        with turn:
            _enter(base)
            try:
                getattr(case, name)()
                outcomes[name] = None if case._waits else RuntimeError(
                    f"{name}: its body returned without passing a single wait")
            except Exception as failure:  # noqa: BLE001 — raised again by its own test
                outcomes[name] = failure
            if not case.doCleanups() and outcomes[name] is None:
                outcomes[name] = RuntimeError(f"{name}: a cleanup failed")

    threads = []
    for name in cls._TOGETHER:
        case = cls(name)
        case._turn = turn
        threads.append(threading.Thread(target=body, args=(case,), name=name, daemon=True))
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    _enter(base)
    return outcomes


class NeverRenderedWebCardIsOwnedAndEnds(unittest.TestCase):
    """Ruling 246: a web distress card with no render confirmation from its
    page is taken and paged once past PS-108's provisional minutes, and
    a named human may then record their own attempt exactly as on a texted
    card, and a claimed owner's silence escalates on ruling 189's cadence.

    The class builds its own database. W-J6-1 runs on the seed campus (the
    one the living loop's stranger exports); W-J6-2 and W-J6-3 each on a
    fresh isolated campus.
    """
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic
    _overlay_of = SmsDistressCardIsSeenByTheHumanOnCall._overlay_of
    _attempt = TextedEmergencyEndsByANamedHumansOwnAttempt._attempt
    #: THE EIGHT WAIT TOGETHER (above), the longest chain first.
    _TOGETHER = ("test_W_J6_17_a_previous_owners_attempts_do_not_spend_the_new_owners_rung",
                 "test_W_J6_14_a_claimed_owner_SILENT_on_a_still_ENGAGED_card_is_escalated",
                 "test_W_J6_16_a_RE_CLAIM_restarts_the_rung",
                 "test_a_CLAIMED_owners_silence_ESCALATES_on_the_CADENCE",
                 "test_W_J6_8_an_attempt_AFTER_the_claim_restarts_the_owners_two_minutes",
                 "test_W_J6_12_neither_a_RENDER_nor_another_clocks_TASK_mutes_the_claimed_owners_clock",
                 "test_W_J6_13_an_owner_acting_on_the_SECOND_attempt_is_not_escalated",
                 "test_W_J6_15_a_SECOND_seats_attempt_resets_the_claimed_owners_clock")
    _turn = None      # the turn lock, on a body's own instance only
    _waits = 0        # the waits a body's own instance has passed
    _outcomes = None  # {test name: failure or None}, once per class run

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        cls._outcomes = None

    def _ran_together(self):
        """On the instance unittest runs: run the eight bodies together once
        per class run, raise this test's own failure if its body failed, and
        return True (its body has run). On a body's own instance: False, so
        the body runs now (THE EIGHT WAIT TOGETHER, above)."""
        if self._turn is not None:
            return False
        cls = type(self)
        if cls._outcomes is None:
            cls._outcomes = _run_together(cls)
        failure = cls._outcomes[self._testMethodName]
        if failure is not None:
            raise failure
        return True

    def _until(self, sql, args, bound, what):
        """`gh.cutc_until` itself, the turn handed to the other bodies while
        this one waits, and this body's campus restored when it acts again."""
        mine = _campus()
        self._turn.release()
        try:
            gh.cutc_until(self, sql, args, bound, what)
        finally:
            self._turn.acquire()
            _enter(mine)
        self._waits += 1

    def _web(self, place):
        """One web danger report through the real intake, never rendered:
        (its report id, its card id)."""
        response = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional " + place + " " + _label()})
        self.assertEqual(response.status_code, 200, response.text)
        data = response.json()
        self.assertIs(data["emergency_redirect"], True, "FIXTURE: no danger word read")
        self.assertEqual(self._overlay_of(data["card_id"]), "engaged",
                         "FIXTURE: the wire did not trip")
        self._web_render_tokens = getattr(self, "_web_render_tokens", {})
        self._web_render_tokens[data["report_id"]] = data["render_token"]
        return data["report_id"], data["card_id"]

    def _render(self, report):
        """Confirm this real web intake using its original receipt."""
        return self.client.post(
            f"/api/reports/{report}/deflection-rendered",
            json={"render_token": self._web_render_tokens[report]})

    def _age(self, card, minutes=3):
        """Backdate a card's birth: the clock this unit reads (FIXTURE)."""
        self.conn.execute(
            "UPDATE spine.cards SET created_at = now() - make_interval(mins => %s) "
            "WHERE tenant_id = %s AND card_id = %s", (minutes, db_util.TENANT, card))

    def _staged(self, card, literal):
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = %s", (db_util.TENANT, card, literal)).fetchone()[0]

    def _clock_tasks(self, card):
        return [r[0] for r in self.conn.execute(
            "SELECT kind FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s ORDER BY opened_at", (db_util.TENANT, card)).fetchall()]

    @staticmethod
    def _longest_sentence(text):
        """Words in the longest sentence of `text` (whitespace tokens; a
        sentence ends at `.`, `!` or `?` followed by a space) — AC-7's bar
        is 20 (J6 round 4, door 5042's round-3 A4)."""
        import re
        return max(len(part.split()) for part in re.split(r"(?<=[.!?])\s+", text.strip()))

    def _claim(self, episode):
        claim = self.client.post(f"/api/console/emergency-handoffs/{episode}/claim", json={
            "request_id": str(uuid.uuid4()),
            "reason": "Fictional on-call takes the web report."})
        self.assertEqual(claim.status_code, 200, claim.text)
        self.assertEqual((claim.json()["owner_handle"], claim.json()["owner_status"]),
                         ("dean-rivera", "active"))

    def test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT(self):
        """W-J6-1 — end to end (ruling 246; INV-J6 §1's drive, reproduced),
        witnesses (a), (b) and (c) of the unit.

        Failure mode: a person reports danger on the web and her page never
        confirms the guidance; her card sits `engaged` with no episode, no
        page and no human — or, once seen, it can never end lawfully; or it
        is taken, or its act opened, before its page could still render; or
        the record claims a render, a send or a reach.

        Construction: the seed campus (`gh.handoff_fixture`), one on-call
        row, the local test TSA; two web danger reports through
        `POST /api/reports`, neither rendered — `old`, its card backdated
        three minutes, and `young`, not backdated; the worker's own beat,
        signed; every human act a console route as `dean-rivera`.

        Legs: 1 beat 1; 2 the operator's list names exactly `old`, manual /
        `no_compatible_predecessor` / `discovery_only`, paged; `young` has no
        episode; 3 one page, for `old`; 4 a named human claims it; 5 the
        young card's attempt is refused 409, the sentence naming the moment
        it becomes eligible, nothing staged; 6 the holds read opens the act
        on `old` (`attempt_open`) and not on `young`; 7 the seated operator
        enters an attempt of their own on `old` → contact_attempted; 8:
        incumbent confirmation applies; 9 the beat ends the episode
        `human_confirmed`; 10 the stranger verifies the route's export GREEN:
        the human's attempt in their name, and no deflection.

        σ (the builder's, once green): σ1 delete pass 1c's loop → leg 2;
        σ2 drop pass 1c's age clause → leg 2 (`young` listed too); σ3 drop
        the act's web branch → leg 5 (the young card's sentence names no
        moment; leg 7 would 409 after it); σ4 drop the act's age check →
        leg 5 (200).

        First assertion expected to fail before the build: leg 2, the list
        naming `old` (`[] != [old]`). A red before leg 2 is a fixture failure.
        """
        gh.handoff_fixture(self)
        seed = db_util.TENANT
        self.sign, _ca, ca_path = self._authority()
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s)", (seed, "fictional-web-oncall"))
        _, old = self._web("hall")
        _, young = self._web("annex")
        self._age(old)
        # 1. BEAT 1
        first = gh.cutc_beat(self, None, "fictional-j6-w1", sign=self.sign)
        self.assertEqual(first["errors"], {}, first["errors"])
        # 2. the operator's list names exactly the card past the clock
        gh.handoff_login(self)
        listed = self.client.get("/api/console/emergency-handoffs")
        self.assertEqual(listed.status_code, 200, listed.text)
        items = listed.json()["items"]
        self.assertEqual([i["card_id"] for i in items], [old],
                         "the web report whose page never confirmed is on no human's list")
        item = items[0]
        self.assertEqual(
            (item["phase"], item["manual_reason"], item["origin_basis"],
             item["first_due_at"], item["predecessor"], item["artifact_id"],
             item["owner_status"], item["attempts"], item["page_status"]),
            ("manual_required", "no_compatible_predecessor", "discovery_only",
             None, None, None, "unassigned", [], "recorded_seam"))
        episode = item["episode_id"]
        self.assertIsNone(gh.cutc_episode(self, young), "a card whose page may still render was taken")
        # 3. one page, for the old card
        pages = gh.cutc_pages(self)
        self.assertEqual([(p["subject_id"], p["card_id"]) for p in pages], [(episode, old)])
        # 4. a named human claims it
        self._claim(episode)
        # 5. the young card: refused, the sentence naming when it opens
        opens = self.conn.execute(
            "SELECT to_char((created_at + interval '2 minutes') AT TIME ZONE 'UTC', "
            "'YYYY-MM-DD HH24:MI:SS') FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (seed, young)).fetchone()[0]
        early = self._attempt(young)
        self.assertEqual(early.status_code, 409, early.text)
        self.assertIn(opens + " UTC", early.json()["detail"])
        # (J6 round 4, door 5042's round-3 A5, doors 5040's and 5041's
        # round-3 A3 and A2: one clock, one phrasing — the row's and the
        # refusal's anchor is "after this case opened", his Ledger word; and
        # no sentence over 20 words.)
        self.assertIn("minutes after this case opened", early.json()["detail"])
        self.assertLessEqual(self._longest_sentence(early.json()["detail"]), 20)
        self.assertEqual(self._staged(young, "redirect.contact_attempted"), 0)
        self.assertEqual(self._overlay_of(young), "engaged")
        # 6. the holds read opens the act on the old card only
        for card, open_ in ((old, True), (young, False)):
            holds = self.client.get(f"/api/console/cards/{card}/holds")
            self.assertEqual(holds.status_code, 200, holds.text)
            self.assertEqual((holds.json().get("attempt_open"), holds.json().get("sms_only")),
                             (open_, False), card)
            # (J6 round 2, doors 4992 A3 and 4993 A7: the read says the card
            # is a web report whose page has not confirmed, so the row may
            # promise the attempt; a card of another channel is told none.)
            self.assertIs(holds.json().get("unrendered_web"), True, card)
            # (J6 round 2, door 4992's A5: the row's minutes come from the
            # read, PS-108's own value, never a literal in the page.)
            from packages.spine.triage.release import UNRENDERED_MINUTES
            self.assertEqual(holds.json().get("unrendered_minutes"), UNRENDERED_MINUTES, card)
        # 7. the seated operator enters an attempt of their own
        attempted = self._attempt(old)
        self.assertEqual(attempted.status_code, 200, attempted.text)
        self.assertEqual(self._overlay_of(old), "contact_attempted")
        # 8. the incumbent confirmation applies
        confirmed = self.client.post(f"/api/console/cards/{old}/handoff-confirmed",
                                     json=gh.CUTC_CONFIRM)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual(self._overlay_of(old), "handoff_confirmed")
        # 9. the beat ends the episode by the human's confirmation
        second = gh.cutc_beat(self, None, "fictional-j6-w1", sign=self.sign)
        self.assertEqual(second["errors"], {}, second["errors"])
        self.assertEqual((gh.cutc_episode(self, old) or {}).get("phase"), "human_confirmed")
        self.assertEqual(gh.cutc_operations(self, old),
                         ["discovered", "owner_claimed", "human_confirmed"])
        self.assertEqual(self._clock_tasks(old), [], "the claimed owner's clock fired early")
        # 10. the stranger: the route's export, the published verifier, GREEN
        events = self._skeptic(old, ca_path)
        chain = [e for e in events if e["card_id"] == old]
        self.assertEqual([e["literal"] for e in chain], _WEB_END)
        self.assertEqual(
            [(e["actor_type"], e["actor_ref"], e["payload"]) for e in chain
             if e["literal"] == "redirect.contact_attempted"],
            [("human", "dean-rivera",
              {"variant": "human_recorded", "by": "dean-rivera", "reason": _R1})])

    def test_a_LATE_render_after_the_MANUAL_episode_still_ends_by_the_HUMANS_confirmation(self):
        """W-J6-2 — witness (d) of the unit.

        Failure mode: a web card taken as a manual obligation past the clock
        and then rendered late (the tab came back) is stranded — the episode
        never closes, the render's own advance is refused, or the late
        render re-arms an automatic ladder that the episode can no longer
        enter; or an attempt a human recorded is accepted on a card the
        surface did render, claiming a second, invented contact.

        Construction: one fresh isolated campus; one web danger report,
        never rendered, its card backdated three minutes; beat 1 takes it;
        then the surface's late `POST …/deflection-rendered`; a beat; the
        console as `dean-rivera`.

        Legs: D1 beat 1 → manual / `no_compatible_predecessor`; D2 the late
        render seals and advances the card to `contact_attempted`; D3 a beat
        leaves the episode manual (the card lost the automatic ladder, said
        plainly); D4 the human's attempt is refused 409 — the render is this
        card's contact — with nothing staged; D5 the confirmation applies and
        the episode reads `human_confirmed` (0127's `eh_existing_fact_mirror`).

        σ: drop the act's render check (the `surface` clause in
        `web_unrendered`) → D4 200. First assertion expected to fail before
        the build: D1, no episode.
        """
        gh.handoff_isolated_store_fixture(self)
        report, card = self._web("library")
        self._age(card)
        # D1
        gh.cutc_beat(self, None, "fictional-j6-w2")
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual((found.get("phase"), found.get("manual_reason")),
                         ("manual_required", "no_compatible_predecessor"))
        # D2. the page comes back and confirms the guidance, late
        late = self._render(report)
        self.assertEqual(late.status_code, 200, late.text)
        self.assertEqual(late.json(), {"sealed": True, "already_sealed": False})
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        # D3. the episode stays the manual obligation it was
        gh.cutc_beat(self, None, "fictional-j6-w2")
        kept = gh.cutc_episode(self, card) or {}
        self.assertEqual((kept.get("phase"), kept.get("manual_reason")),
                         ("manual_required", "no_compatible_predecessor"))
        # D4. the render is this card's contact: a recorded one is refused
        gh.handoff_login(self)
        # (J6 round 4, door 5041's round-3 A1, σA2: a render with no recorded
        # attempt never reads as coming "after the attempt was recorded".)
        self.assertIs(self._holds(card).get("rendered_after_attempt"), False,
                      "a render with no recorded attempt read as following one")
        refused = self._attempt(card)
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted' AND payload->>'variant' = 'human_recorded'",
            (db_util.TENANT, card)).fetchone()[0], 0)
        # D5. the confirmation closes the episode
        confirmed = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                                     json=gh.CUTC_CONFIRM)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        gh.cutc_beat(self, None, "fictional-j6-w2")
        self.assertEqual((gh.cutc_episode(self, card) or {}).get("phase"), "human_confirmed")
        self.assertEqual(gh.cutc_operations(self, card), ["discovered", "human_confirmed"])

    def test_a_CLAIMED_owners_silence_ESCALATES_on_the_CADENCE(self):
        """W-J6-3 — witness (f) of the unit: ruling 189 (`exchange/RULINGS_2026-09-30.md:428`)
        sets 2 minutes a contact and 3 attempts, then the next rung; here on a claimed manual episode.

        Failure mode: a named human claims the emergency and then nothing
        happens — no attempt, no confirmation — and no clock notices; or the
        clock fires before the owner had their two minutes; or an owner who
        keeps recording attempts and never confirms holds it forever.

        Construction: one fresh isolated campus; one web danger report,
        never rendered, its card backdated three minutes; beat 1 takes it;
        `dean-rivera` claims it and records three attempts; then a wait on
        the DATABASE clock until the third attempt is two minutes old
        (bound 150 s); a fourth attempt; the worker's beat.

        Legs: F1 a beat right after the claim and three attempts opens no
        clock task; F2 past the cadence, with a fourth attempt just made, one
        beat opens ONE `handoff_unconfirmed` task on floor 4's own engine —
        its seal `report.stale_escalated` names the episode, and the card's
        `stale_pending` is set; F3 a further beat opens nothing more.

        σ (the builder's, once green): σf1 delete the clock's arm → F2;
        σf2 the cadence's minutes to 0 → F1; σf3 count every attempt, not the
        first three (drop the `LIMIT`) → F2. First assertion expected to
        fail before the build: the episode (no pass 1c), before any wait.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        _, card = self._web("gym")
        self._age(card)
        gh.cutc_beat(self, None, "fictional-j6-w3")
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual(found.get("phase"), "manual_required")
        gh.handoff_login(self)
        self._claim(found["episode_id"])
        for reason in (_R1, _R2, _R3):
            self.assertEqual(self._attempt(card, reason).status_code, 200, reason)
        # F1. within the owner's two minutes: no clock (the beat's errors
        # first, J6 round 2: an absence is no witness over a failed organ)
        quiet = gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(quiet["errors"], {}, quiet["errors"])
        self.assertEqual(self._clock_tasks(card), [])
        # F2. past the third attempt's two minutes, a fourth does not reset it
        self._until("SELECT clock_timestamp() > max(created_at) + interval '2 minutes' "
                      "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                      "AND literal = 'redirect.contact_attempted'",
                      (db_util.TENANT, card), 150, "the third attempt two minutes old")
        self.assertEqual(self._attempt(card, _R4).status_code, 200)
        gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"])
        seals = [r[0] for r in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'report.stale_escalated'", (db_util.TENANT, card)).fetchall()]
        self.assertEqual([(s["kind"], s["episode_id"]) for s in seals],
                         [("handoff_unconfirmed", found["episode_id"])])
        # (J6 round 3, door 5042's A1: the seal names what the clock measured
        # — the third attempt's moment, not the fourth's, and never "the
        # owner's last act".)
        third = self.conn.execute(
            "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted' ORDER BY created_at OFFSET 2 LIMIT 1",
            (db_util.TENANT, card)).fetchone()[0]
        self.assertEqual((seals[0].get("cadence_from"), "owner_last_acted_at" in seals[0]),
                         (third.isoformat(), False))
        self.assertIs(self.conn.execute(
            "SELECT stale_pending FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card)).fetchone()[0], True)
        # F3. told once
        gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"])
        self.assertEqual(self._staged(card, "report.stale_escalated"), 1)
        # F4 (J6 round 2, door 4993's A5). A named human answers the clock;
        # the next beat does not undo the answer while no attempt is new.
        task = self.conn.execute(
            "SELECT task_id::text FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s AND resolved_at IS NULL", (db_util.TENANT, card)).fetchone()[0]
        answered = self.client.post(f"/api/console/stale/{task}/resolve", json={
            "reason": "Fictional: the on-call desk took over the call-backs."})
        self.assertEqual(answered.status_code, 200, answered.text)
        after = gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(after["errors"], {}, after["errors"])
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"],
                         "a named human's answer was undone by the next sweep")
        self.assertEqual(self._staged(card, "report.stale_escalated"), 1)
        # F5. a new attempt, the cadence still spent: one new task
        self.assertEqual(self._attempt(card, _R5).status_code, 200)
        rearmed = gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(rearmed["errors"], {}, rearmed["errors"])
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed", "handoff_unconfirmed"])
        self.assertEqual(self._staged(card, "report.stale_escalated"), 2)
        # F6 (J6 round 5, door 5041's round-4 A1, its probe PS2, σS2: the
        # hand's ruling-189 reading holds for the re-arm too). The second task
        # is answered; a second fictional seat (a copy of the fixture's
        # operator row, DIRECT FIXTURE) records an attempt; the next beat
        # opens one new task.
        task = self.conn.execute(
            "SELECT task_id::text FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s AND resolved_at IS NULL", (db_util.TENANT, card)).fetchone()[0]
        answered = self.client.post(f"/api/console/stale/{task}/resolve", json={
            "reason": "Fictional: the desk handed the call-backs to a colleague."})
        self.assertEqual(answered.status_code, 200, answered.text)
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) "
            "SELECT %s,'fictional-second-seat','Fictional Second Seat',password_hash,true "
            "FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",
            (db_util.TENANT, db_util.TENANT))
        second = self.client.post("/api/console/session/login", json={
            "handle": "fictional-second-seat", "password": "meridian-sandbox"})
        self.assertEqual(second.status_code, 200, second.text)
        self.assertEqual(self._attempt(card, _R2).status_code, 200)
        rearmed = gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(rearmed["errors"], {}, rearmed["errors"])
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"] * 3,
                         "a second seat's attempt after an answer did not re-arm the clock")

    def test_W_J6_4_a_YOUNG_web_card_with_NO_live_hold_is_refused_for_its_STATE_never_promised_a_TIME(self):
        """W-J6-4 — the act's order of refusals (door 4992's A2).

        Failure mode: a web report that tripped no wire (overlay `none`) is
        told, while young, that "a named human may record their own attempt
        here from" a moment — a promise the act will break, because at that
        moment it refuses the state instead.

        Construction: one fresh isolated campus; one ordinary web report
        through `POST /api/reports` whose overlay is read `none` (FIXTURE),
        not backdated; the console as `dean-rivera`.

        Leg: the attempt is refused 409 naming the state `'none'`, with no
        moment in it, and nothing is staged.

        σ: the live-hold check moved back below the age check (`release.py`)
        → the refusal names a moment. First assertion expected to fail
        before the cure: `"'none'" not found in` the young-card sentence.
        """
        gh.handoff_isolated_store_fixture(self)
        response = self.client.post("/api/reports", json={
            "content_text": "The fictional study lamp needs a new shade " + _label()})
        self.assertEqual(response.status_code, 200, response.text)
        card = response.json()["card_id"]
        self.assertEqual(self._overlay_of(card), "none", "FIXTURE: the text tripped the wire")
        gh.handoff_login(self)
        refused = self._attempt(card)
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertIn("'none'", refused.json()["detail"])
        self.assertNotIn(" UTC", refused.json()["detail"])
        self.assertEqual(self._staged(card, "redirect.contact_attempted"), 0)

    def _holds(self, card):
        holds = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(holds.status_code, 200, holds.text)
        return holds.json()

    def test_W_J6_5_a_render_AFTER_the_humans_attempt_closes_the_attempt_and_the_row_SAYS_so(self):
        """W-J6-5 — the attempt, then a late render (door 4992's A1, its P5
        order; the hand's decision that both predicates read the seal).

        Failure mode: the page confirms the guidance after a named human
        recorded an attempt, and the record cannot tell — the act stays open
        on a card the surface did render, inviting a second, invented
        contact, and the operator is never told the guidance landed.

        Construction: one fresh isolated campus; one web danger report,
        never rendered, its card backdated three minutes; beat 1 takes it;
        `dean-rivera` records an attempt; then the surface's late
        `POST …/deflection-rendered`; the console's holds read.

        Legs: R1 the attempt moves the card; R2 the late render seals only
        its deflection (the card is already `contact_attempted`); R3 the
        holds read closes the act and says the render came after the
        attempt (`attempt_open` false, `rendered_after_attempt` true); R4 a
        second attempt is refused 409 as on a rendered card, nothing staged;
        R5 the confirmation still closes the episode.

        σ: `web_unrendered` stops reading `redirect.deflection_sealed` → R3.
        First assertion expected to fail before the cure: R3,
        `(True, None) != (False, True)`.
        """
        gh.handoff_isolated_store_fixture(self)
        report, card = self._web("chapel")
        self._age(card)
        gh.cutc_beat(self, None, "fictional-j6-w5")
        self.assertEqual((gh.cutc_episode(self, card) or {}).get("phase"), "manual_required")
        gh.handoff_login(self)
        # R1
        self.assertEqual(self._attempt(card).status_code, 200)
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        # R2
        late = self._render(report)
        self.assertEqual(late.status_code, 200, late.text)
        self.assertEqual(late.json(), {"sealed": True, "already_sealed": False})
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        # R3
        holds = self._holds(card)
        self.assertEqual((holds.get("attempt_open"), holds.get("rendered_after_attempt")),
                         (False, True))
        # R4
        again = self._attempt(card, _R2)
        self.assertEqual(again.status_code, 409, again.text)
        # (re-pinned 2026-10-12, J6 round 5, door 5042's round-4 A1: the
        # refusal says it in the panel's words; ~~"rendered deflection"~~.)
        # (re-pinned 2026-10-13, J6 round 6, door 5042's round-5 B1:
        # ~~"that showing is the contact attempt"~~ was false on THIS card —
        # the human's attempt is its one recorded contact; the render, coming
        # after, staged only its seal. The refusal now says only what holds
        # on every rendered shape, and the record is read beside it.)
        self.assertIn("no further attempt is recorded here", again.json()["detail"])
        self.assertNotIn("is the contact attempt", again.json()["detail"])
        self.assertEqual(self._staged(card, "redirect.contact_attempted"), 1)
        self.assertEqual([r[0] for r in self.conn.execute(
            "SELECT literal || coalesce(':' || (payload->>'variant'), '') FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal IN "
            "('redirect.contact_attempted', 'redirect.deflection_sealed') ORDER BY staging_seq",
            (db_util.TENANT, card)).fetchall()],
            ["redirect.contact_attempted:human_recorded", "redirect.deflection_sealed"],
            "the record is not: the human's attempt, then the page's seal")
        # R5
        confirmed = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                                     json=gh.CUTC_CONFIRM)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual((gh.cutc_episode(self, card) or {}).get("phase"), "human_confirmed")

    def test_W_J6_6_a_card_SEALED_before_M5a_is_NOT_treated_as_never_rendered(self):
        """W-J6-6 — the pre-M5a shape (door 4993's A4; the hand's decision).

        Failure mode: a web card whose deflection was sealed before M5a (the
        seal staged, the overlay still `engaged`: `api/app.py`'s own
        deploy-boundary case, "no backfill") is read as never rendered —
        paged as a manual obligation and opened to a recorded attempt, as
        if the guidance had never reached the person.

        Construction: one fresh isolated campus; one web danger report;
        its `redirect.deflection_sealed` staged directly, in the render
        route's own payload (DIRECT FIXTURE — no product path writes the
        seal without the advance since M5a); the card backdated three
        minutes; one beat; the console as `dean-rivera`.

        Legs: M1 the beat takes no episode; M2 the attempt is refused 409 as
        on a rendered card, nothing staged; M3 the holds read opens no act.

        σ: pass 1c stops reading the seal → M1; `web_unrendered` stops
        reading it → M2. First assertion expected to fail before the cure:
        M1, an episode where none is owed.
        """
        gh.handoff_isolated_store_fixture(self)
        report, card = self._web("boathouse")
        self.conn.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
            "VALUES (%s, %s, 'redirect.deflection_sealed', %s)",
            (db_util.TENANT, card, json.dumps({
                "surface": "member_web", "report_ref": report,
                "_actor": {"type": "system_job", "ref": "member_web_surface"}})))
        self.assertEqual(self._overlay_of(card), "engaged", "FIXTURE: the seal moved the card")
        self._age(card)
        # M1 (the beat's own errors first: an absence is no witness over a
        # pass that failed)
        beat = gh.cutc_beat(self, None, "fictional-j6-w6")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertIsNone(gh.cutc_episode(self, card), "a sealed card was paged as never rendered")
        # M2
        gh.handoff_login(self)
        refused = self._attempt(card)
        self.assertEqual(refused.status_code, 409, refused.text)
        # (re-pinned 2026-10-12, J6 round 5, door 5042's round-4 A1: the
        # refusal says it in the panel's words; ~~"rendered deflection"~~.)
        # (re-pinned 2026-10-13, J6 round 6, door 5042's round-5 B1;
        # ~~"that showing is the contact attempt"~~.)
        self.assertIn("no further attempt is recorded here", refused.json()["detail"])
        self.assertEqual(self._staged(card, "redirect.contact_attempted"), 0)
        # M3
        holds = self._holds(card)
        self.assertEqual((holds.get("attempt_open"), holds.get("rendered_after_attempt")),
                         (False, False))

    def _taken(self):
        return {r[0] for r in self.conn.execute(
            "SELECT card_id::text FROM spine.emergency_handoffs WHERE tenant_id = %s",
            (db_util.TENANT,)).fetchall()}

    def test_W_J6_7_the_TWENTY_FIRST_never_rendered_web_card_is_TAKEN_on_the_NEXT_beat(self):
        """W-J6-7 — pass 1c does not starve itself (door 4993's A1(b); pass
        1b's W3 for pass 1c).

        Failure mode: in a backlog larger than the batch (a deploy, a worker
        that was down), pass 1c's LIMIT fills with cards it already took,
        ON CONFLICT creates nothing, and the twenty-first person whose page
        never confirmed is never paged.

        Construction: one fresh isolated campus; twenty-one `engaged` cards,
        each with one `member_web` report (direct fixture, the SMS class's
        `_engaged_card`), each backdated three minutes in creation order;
        beat 1, then beat 2, no seam. The batch is twenty
        (`SETTINGS['batch_limit']`, a FIXTURE assertion).

        Legs: S1 beat 1 takes the oldest twenty; S2 beat 2 takes the
        twenty-first, each beat with no organ error.

        σ: drop pass 1c's `NOT EXISTS emergency_handoffs` clause → S2
        (twenty, never twenty-one).
        """
        from packages.spine.triage.handoff import SETTINGS
        self.assertEqual(SETTINGS["batch_limit"], 20, "FIXTURE: the batch moved")
        gh.handoff_isolated_store_fixture(self)
        cards = [SmsDistressCardIsSeenByTheHumanOnCall._engaged_card(self, "member_web")
                 for _ in range(21)]
        for card in cards:
            self._age(card)
        first = gh.cutc_beat(self, None, "fictional-j6-w7")
        self.assertEqual(first["errors"], {}, first["errors"])
        self.assertEqual(self._taken(), set(cards[:20]))
        second = gh.cutc_beat(self, None, "fictional-j6-w7")
        self.assertEqual(second["errors"], {}, second["errors"])
        self.assertEqual(self._taken(), set(cards), "the twenty-first was never taken")

    def test_W_J6_8_an_attempt_AFTER_the_claim_restarts_the_owners_two_minutes(self):
        """W-J6-8 — the attempt resets the claimed owner's clock (door
        4993's A1(c)).

        Failure mode: the owner records an attempt a minute after claiming
        and the clock still fires two minutes after the claim, escalating an
        owner who is acting — the clock reads the claim alone.

        Construction: one fresh isolated campus; one web danger report,
        never rendered, its card backdated three minutes; beat 1 takes it;
        `dean-rivera` claims it; a wait on the DATABASE clock until the
        claim is sixty seconds old (bound 90 s); one attempt; a wait until
        the claim is past two minutes (bound 90 s), the attempt still under
        two minutes old (FIXTURE); one beat.

        Leg: the beat, with no organ error, opens no clock task.

        σ: `HANDOFF_ATTEMPTS_PER_RUNG = 0` (no attempt counts) → the leg
        (`['handoff_unconfirmed'] != []`).
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        _, card = self._web("annex")
        self._age(card)
        gh.cutc_beat(self, None, "fictional-j6-w8")
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual(found.get("phase"), "manual_required")
        gh.handoff_login(self)
        self._claim(found["episode_id"])
        claimed = ("SELECT clock_timestamp() > max(created_at) + interval '{}' "
                   "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                   "AND literal = 'redirect.handoff_progress' "
                   "AND payload->>'operation' = 'owner_claimed'")
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        self.assertEqual(self._attempt(card).status_code, 200)
        self._until(claimed.format("2 minutes"), (db_util.TENANT, card), 90,
                      "the claim two minutes old")
        self.assertTrue(self.conn.execute(
            "SELECT clock_timestamp() < max(created_at) + interval '2 minutes' "
            "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted'",
            (db_util.TENANT, card)).fetchone()[0], "FIXTURE: the attempt is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w8")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), [], "an acting owner was escalated")

    def test_W_J6_9_a_card_with_NO_web_report_is_neither_TAKEN_nor_ATTEMPTED_at_any_age(self):
        """W-J6-9 — the `member_web` clauses carry weight (door 4993's
        A1(d)).

        Failure mode: an old `engaged` card that holds no web report — no
        report at all, or one from the operator console or the campus email
        intake — is paged as a web report whose page never confirmed, and
        takes a recorded attempt by a path ruling 246 never opened.

        Construction: one fresh isolated campus; three `engaged` cards by
        direct fixture (the SMS class's `_engaged_card`): report-less, one
        `operator_console` report, one `campus_email` report; each backdated
        three minutes; one beat; the console as `dean-rivera`.

        Legs: C1 the beat, with no organ error, takes none of them; C2 each
        attempt is refused 409 with no moment in it, nothing staged, and the
        holds read opens no act.

        σ: drop pass 1c's `member_web` EXISTS → C1; drop `web_unrendered`'s
        → C2 (200).

        (2026-11-04, bare-appeal-end, the hand's decision:
        the report-less card is refused now because no appeal stands behind
        it; the refusal's "holds no report" stays true of it, and no assertion
        here moved. `BareAppealCardEndsByANamedHumansOwnAttempt` witnesses the
        card with an appeal. σ: widening `bare_appeal` to "no report" alone →
        C2 (200).)
        """
        gh.handoff_isolated_store_fixture(self)
        engaged = SmsDistressCardIsSeenByTheHumanOnCall._engaged_card
        cards = {"report-less": engaged(self), "operator_console": engaged(self, "operator_console"),
                 "campus_email": engaged(self, "campus_email")}
        for card in cards.values():
            self._age(card)
        # C1
        beat = gh.cutc_beat(self, None, "fictional-j6-w9")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._taken() & set(cards.values()), set(),
                         "a card with no web report was paged as never rendered")
        # C2
        gh.handoff_login(self)
        for name, card in cards.items():
            refused = self._attempt(card)
            self.assertEqual(refused.status_code, 409, name + ": " + refused.text)
            self.assertNotIn(" UTC", refused.json()["detail"], name)
            # (J6 round 3, door 5042's A4: the refusal is true of each card —
            # no report, or a report from another channel.)
            self.assertIn("holds no report" if name == "report-less" else "another channel",
                          refused.json()["detail"], name)
            # (J6 round 4, door 5042's round-3 A4: no sentence over 20 words.)
            self.assertLessEqual(self._longest_sentence(refused.json()["detail"]), 20, name)
            # (J6 round 5, door 5042's round-4 A1: no sentence false alone —
            # no "only" before the second kind — and the panel's words, not
            # the machine's.)
            self.assertNotIn("only for", refused.json()["detail"], name)
            self.assertNotIn("member surface", refused.json()["detail"], name)
            self.assertEqual(self._staged(card, "redirect.contact_attempted"), 0, name)
            self.assertIs(self._holds(card).get("attempt_open"), False, name)
            self.assertIs(self._holds(card).get("unrendered_web"), False, name)

    def test_W_J6_10_CEILING_an_attempt_before_ANY_beat_is_taken_by_pass_1_as_a_manual_obligation(self):
        """W-J6-10 — a named ceiling, held (door 4992's A7; EM-1's comment
        at pass 1 says the same of texted cards, "held by no witness").

        Failure mode: an old web card whose page never confirmed is attempted
        by a named human before any beat has found it; the beat then loses
        it (no pass takes a `contact_attempted` card with no web render) —
        or takes it as if the surface had rendered, with a predecessor and
        the automatic ladder.

        THE CEILING, stated: pass 1 takes it as `manual_required /
        no_compatible_predecessor / discovery_only`. The human's attempt is
        not a web render, so the guard derives no predecessor; the card has
        lost the automatic ladder for good. The product is not changed here.

        Construction: one fresh isolated campus; one web danger report,
        never rendered, its card backdated three minutes; `dean-rivera`
        records an attempt before any beat; one beat, no seam.

        Leg: the beat, with no organ error, discovers the card once, manual,
        `no_compatible_predecessor`, `discovery_only`, no predecessor.

        σ: delete pass 1's loop (`_UNDISCOVERED`) → no episode.
        """
        gh.handoff_isolated_store_fixture(self)
        _, card = self._web("forge")
        self._age(card)
        gh.handoff_login(self)
        self.assertEqual(self._attempt(card).status_code, 200)
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        beat = gh.cutc_beat(self, None, "fictional-j6-w10")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual(
            (found.get("phase"), found.get("manual_reason"), found.get("origin_basis"),
             found.get("predecessor")),
            ("manual_required", "no_compatible_predecessor", "discovery_only", None))
        self.assertEqual(gh.cutc_operations(self, card), ["discovered"])

    def _claimed_episode(self, place, beat_name):
        """An old never-rendered web card, taken by one beat and claimed by
        `dean-rivera`: (report id, card id, the claim's staged moment SQL)."""
        report, card = self._web(place)
        self._age(card)
        beat = gh.cutc_beat(self, None, beat_name)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual(found.get("phase"), "manual_required")
        gh.handoff_login(self)
        self._claim(found["episode_id"])
        claimed = ("SELECT clock_timestamp() > max(created_at) + interval '{}' "
                   "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                   "AND literal = 'redirect.handoff_progress' "
                   "AND payload->>'operation' = 'owner_claimed'")
        return report, card, claimed

    def test_W_J6_11_two_attempts_and_NO_render_never_read_as_the_page_confirming(self):
        """W-J6-11 — `rendered_after_attempt` is held false where no render
        followed (door 5041's A1, its probe PA, σA).

        Failure mode: the holds read takes any `redirect.*` seal after a
        recorded attempt — the human's own second attempt included — for the
        member surface's render, and the row tells the operator "The page
        showed a better door after the attempt was recorded." about a page
        that never confirmed: false reassurance.

        Construction: one fresh isolated campus; one old never-rendered web
        card, taken by one beat; `dean-rivera` records two attempts; the
        holds read.

        Leg: `(attempt_open, rendered_after_attempt)` reads `(True, False)`.

        σA: the read counts any `redirect.%` staged after the attempt →
        `(True, True) != (True, False)`.
        """
        gh.handoff_isolated_store_fixture(self)
        _, card = self._web("quad")
        self._age(card)
        beat = gh.cutc_beat(self, None, "fictional-j6-w11")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        gh.handoff_login(self)
        for reason in (_R1, _R2):
            self.assertEqual(self._attempt(card, reason).status_code, 200, reason)
        holds = self._holds(card)
        self.assertEqual((holds.get("attempt_open"), holds.get("rendered_after_attempt")),
                         (True, False), "two attempts and no render read as the page confirming")

    def test_W_J6_12_neither_a_RENDER_nor_another_clocks_TASK_mutes_the_claimed_owners_clock(self):
        """W-J6-12 — only an attempt a seated operator recorded restarts the two
        minutes, and only a `handoff_unconfirmed` task stands (door 5041's
        A1, its probes PC and PF, σC and σF).

        Failure mode: the claimed owner does nothing, and the clock that
        should notice is delayed by a late render (a staged event that is no
        human's act), or silenced by an open task of another clock on the
        same card — the person waits with no one told.

        Construction: one fresh isolated campus; one old never-rendered web
        card, taken by one beat and claimed by `dean-rivera`; a
        `card_waiting_owner_assigned` task inserted on the card after the
        claim (DIRECT FIXTURE: whether a product producer opens one on a
        claimed emergency card is not established); at the claim's sixty
        seconds (database clock, bound 90 s) the surface's late render; at
        the claim's two minutes (bound 90 s), the render still under two
        minutes old (FIXTURE), one beat. No human attempt is recorded.

        Leg: the beat, with no organ error, opens the claimed owner's
        `handoff_unconfirmed` task beside the other clock's.

        σC: the clock's attempt read keeps any staged event after the claim
        → the render restarts it, no task. σF: the re-open check counts a
        task of any kind → the other clock's task mutes it, no task.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        report, card, claimed = self._claimed_episode("terrace", "fictional-j6-w12")
        self.conn.execute("INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                          "VALUES (%s, %s, 'card_waiting_owner_assigned')", (db_util.TENANT, card))
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        late = self._render(report)
        self.assertEqual(late.status_code, 200, late.text)
        self._until(claimed.format("2 minutes"), (db_util.TENANT, card), 90,
                      "the claim two minutes old")
        self.assertTrue(self.conn.execute(
            "SELECT clock_timestamp() < max(created_at) + interval '2 minutes' "
            "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.deflection_sealed'",
            (db_util.TENANT, card)).fetchone()[0], "FIXTURE: the render is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w12")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), ["card_waiting_owner_assigned", "handoff_unconfirmed"],
                         "the claimed owner's clock was muted by something no human recorded")

    def test_W_J6_13_an_owner_acting_on_the_SECOND_attempt_is_not_escalated(self):
        """W-J6-13 — the three-attempt count held in the middle (door 5041's
        A1, its probe PH, σH).

        Failure mode: the rung counts only the first attempt, so an owner
        who records a second attempt within their two minutes is escalated
        two minutes after the first, while acting.

        Construction: one fresh isolated campus; one old never-rendered web
        card, taken by one beat and claimed by `dean-rivera`; attempt 1 at
        once; attempt 2 at the claim's sixty seconds (database clock, bound
        90 s); a wait until attempt 1 is past two minutes (bound 90 s),
        attempt 2 still under two minutes old (FIXTURE); one beat.

        Leg: the beat, with no organ error, opens no clock task.

        σH: `HANDOFF_ATTEMPTS_PER_RUNG = 1` → `['handoff_unconfirmed'] != []`.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        _, card, claimed = self._claimed_episode("orchard", "fictional-j6-w13")
        self.assertEqual(self._attempt(card, _R1).status_code, 200)
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        self.assertEqual(self._attempt(card, _R2).status_code, 200)
        attempts = ("SELECT clock_timestamp() {} min(created_at) + interval '2 minutes', "
                    "clock_timestamp() < max(created_at) + interval '2 minutes' "
                    "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'redirect.contact_attempted'")
        self._until(attempts.format(">"), (db_util.TENANT, card), 90,
                      "the first attempt two minutes old")
        self.assertTrue(self.conn.execute(attempts.format(">"), (db_util.TENANT, card)).fetchone()[1],
                        "FIXTURE: the second attempt is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w13")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), [], "an owner acting on attempt 2 was escalated")

    def test_W_J6_14_a_claimed_owner_SILENT_on_a_still_ENGAGED_card_is_escalated(self):
        """W-J6-14 — the case at the centre of rulings 246 and 189 (door
        5041's round-3 A1, its probe PK, σK).

        Failure mode: a named human claims the never-rendered card and then
        does nothing — no attempt, no render, no confirmation — and the
        clock that should notice keys on `contact_attempted`, so the card
        that is still `engaged` waits with no one told.

        Construction: one fresh isolated campus; one old never-rendered web
        card, taken by one beat and claimed by `dean-rivera`; nothing else
        happens; a wait on the DATABASE clock until the claim is two minutes
        and five seconds old (bound 160 s); one beat.

        Leg: the card is still `engaged` (FIXTURE), and the beat, with no
        organ error, opens one `handoff_unconfirmed` task.

        σK: the clock's overlay clause reads `contact_attempted` alone →
        `[] != ['handoff_unconfirmed']`.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        report, card, claimed = self._claimed_episode("cloister", "fictional-j6-w14")
        self._until(claimed.format("125 seconds"), (db_util.TENANT, card), 160,
                      "the claim two minutes and five seconds old")
        self.assertEqual(self._overlay_of(card), "engaged", "FIXTURE: something moved the card")
        beat = gh.cutc_beat(self, None, "fictional-j6-w14")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"],
                         "a silent owner on a still-engaged card was not escalated")
        # (J6 round 6, door 5041's round-5 A1, its probe PV, σV: a render is
        # no human's act, so it does not re-arm a clock a named human
        # answered.) The task is answered; the page renders late; one beat.
        task = self.conn.execute(
            "SELECT task_id::text FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s AND resolved_at IS NULL", (db_util.TENANT, card)).fetchone()[0]
        answered = self.client.post(f"/api/console/stale/{task}/resolve", json={
            "reason": "Fictional: the desk is still trying the campus line."})
        self.assertEqual(answered.status_code, 200, answered.text)
        late = self._render(report)
        self.assertEqual(late.status_code, 200, late.text)
        after = gh.cutc_beat(self, None, "fictional-j6-w14")
        self.assertEqual(after["errors"], {}, after["errors"])
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"],
                         "a late render re-armed a clock a named human answered")

    def test_W_J6_15_a_SECOND_seats_attempt_resets_the_claimed_owners_clock(self):
        """W-J6-15 — ruling 189 (`exchange/RULINGS_2026-09-30.md:428`) as the hand reads it, held (door 5041's
        round-3 A1, its probe PS, σS; `exchange/CHECKER_CHANGES.md`'s round-3
        addendum cites the reading as the hand's: "any named human's attempt
        resets the clock and counts").

        Failure mode: only the claimed owner's own attempts count, so a
        second named human reaching for the person does not restart the two
        minutes, and the clock escalates while people are acting.

        Construction: one fresh isolated campus with a second fictional
        operator, `fictional-second-seat` (a copy of the fixture's operator
        row, DIRECT FIXTURE); one old never-rendered web card, taken by one
        beat and claimed by `dean-rivera`, who records an attempt at once;
        at the claim's sixty seconds (database clock, bound 90 s) the second
        seat signs in and records an attempt; a wait until the first attempt
        is past two minutes (bound 90 s), the second still under two minutes
        old (FIXTURE); one beat.

        Leg: the beat, with no organ error, opens no clock task, and the two
        attempts are sealed in two names.

        σS: the attempt read keeps the claimed owner's attempts alone →
        `['handoff_unconfirmed'] != []`.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) "
            "SELECT %s,'fictional-second-seat','Fictional Second Seat',password_hash,true "
            "FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",
            (db_util.TENANT, db_util.TENANT))
        _, card, claimed = self._claimed_episode("refectory", "fictional-j6-w15")
        self.assertEqual(self._attempt(card, _R1).status_code, 200)
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        second = self.client.post("/api/console/session/login", json={
            "handle": "fictional-second-seat", "password": "meridian-sandbox"})
        self.assertEqual(second.status_code, 200, second.text)
        self.assertEqual(self._attempt(card, _R2).status_code, 200)
        attempts = ("SELECT clock_timestamp() > min(created_at) + interval '2 minutes', "
                    "clock_timestamp() < max(created_at) + interval '2 minutes' "
                    "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'redirect.contact_attempted'")
        self._until(attempts, (db_util.TENANT, card), 90, "the first attempt two minutes old")
        self.assertTrue(self.conn.execute(attempts, (db_util.TENANT, card)).fetchone()[1],
                        "FIXTURE: the second attempt is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w15")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), [], "a second seat's attempt did not reset the clock")
        self.assertEqual([r[0] for r in self.conn.execute(
            "SELECT payload->>'by' FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted' ORDER BY staging_seq",
            (db_util.TENANT, card)).fetchall()], ["dean-rivera", "fictional-second-seat"])

    def test_W_J6_16_a_RE_CLAIM_restarts_the_rung(self):
        """W-J6-16 — "a re-claim restarts the rung", held (door 5041's
        round-4 A1, its probe PM, σM).

        Failure mode: the first owner goes inactive and a second named human
        re-claims the episode, and the clock still runs from the first claim
        — the new owner is escalated on the previous owner's minutes.

        Construction: one fresh isolated campus with a second fictional
        operator, `fictional-second-seat` (a copy of the fixture's operator
        row, DIRECT FIXTURE); one old never-rendered web card, taken by one
        beat and claimed by `dean-rivera`; at the claim's sixty seconds
        (database clock, bound 90 s) `dean-rivera` is deactivated (DIRECT
        FIXTURE) and the second seat signs in and re-claims; a wait until
        the first claim is two minutes and five seconds old (bound 90 s),
        the second still under two minutes (FIXTURE); one beat.

        Leg: the beat, with no organ error, opens no clock task.

        σM: the clock reads the first claim, not the newest
        (`max(s.created_at)` → `min(…)`) → `['handoff_unconfirmed'] != []`.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) "
            "SELECT %s,'fictional-second-seat','Fictional Second Seat',password_hash,true "
            "FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",
            (db_util.TENANT, db_util.TENANT))
        _, card, claimed = self._claimed_episode("chapterhouse", "fictional-j6-w16")
        episode = gh.cutc_episode(self, card)["episode_id"]
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        self.conn.execute("UPDATE spine.operators SET active = false WHERE tenant_id = %s "
                          "AND handle = 'dean-rivera'", (db_util.TENANT,))
        second = self.client.post("/api/console/session/login", json={
            "handle": "fictional-second-seat", "password": "meridian-sandbox"})
        self.assertEqual(second.status_code, 200, second.text)
        reclaim = self.client.post(f"/api/console/emergency-handoffs/{episode}/claim", json={
            "request_id": str(uuid.uuid4()),
            "reason": "Fictional second seat takes the web report over."})
        self.assertEqual(reclaim.status_code, 200, reclaim.text)
        self.assertEqual(reclaim.json()["owner_handle"], "fictional-second-seat")
        claims = ("SELECT clock_timestamp() > min(created_at) + interval '125 seconds', "
                  "clock_timestamp() < max(created_at) + interval '2 minutes' "
                  "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                  "AND literal = 'redirect.handoff_progress' "
                  "AND payload->>'operation' = 'owner_claimed'")
        self._until(claims, (db_util.TENANT, card), 90,
                      "the first claim two minutes and five seconds old")
        self.assertTrue(self.conn.execute(claims, (db_util.TENANT, card)).fetchone()[1],
                        "FIXTURE: the re-claim is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w16")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), [], "a new owner was escalated on the old owner's clock")

    def test_W_J6_17_a_previous_owners_attempts_do_not_spend_the_new_owners_rung(self):
        """W-J6-17 — after a re-claim the rung counts the new claim's attempts
        only (door 5041's round-5 A1, its probe PR2, σR2).

        Failure mode: the first owner records three attempts and goes
        inactive; a second named human re-claims and acts; the clock still
        counts the old owner's three, so the new owner's attempt does not
        reset it and they are escalated while acting.

        Construction: one fresh isolated campus with a second fictional
        operator, `fictional-second-seat` (a copy of the fixture's operator
        row, DIRECT FIXTURE); one old never-rendered web card, taken by one
        beat and claimed by `dean-rivera`, who records three attempts at
        once; at the claim's sixty seconds (database clock, bound 90 s)
        `dean-rivera` is deactivated (DIRECT FIXTURE) and the second seat
        signs in and re-claims; at the re-claim's sixty seconds (bound 90 s)
        the seat records one attempt; a wait until the re-claim is two
        minutes and five seconds old (bound 90 s), the seat's attempt still
        under two minutes (FIXTURE); one beat.

        Leg: the beat, with no organ error, opens no clock task.

        σR2: the attempt read drops `AND s.created_at >= k.at` →
        `['handoff_unconfirmed'] != []`.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) "
            "SELECT %s,'fictional-second-seat','Fictional Second Seat',password_hash,true "
            "FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",
            (db_util.TENANT, db_util.TENANT))
        _, card, claimed = self._claimed_episode("scriptorium", "fictional-j6-w17")
        episode = gh.cutc_episode(self, card)["episode_id"]
        for reason in (_R1, _R2, _R3):
            self.assertEqual(self._attempt(card, reason).status_code, 200, reason)
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        self.conn.execute("UPDATE spine.operators SET active = false WHERE tenant_id = %s "
                          "AND handle = 'dean-rivera'", (db_util.TENANT,))
        second = self.client.post("/api/console/session/login", json={
            "handle": "fictional-second-seat", "password": "meridian-sandbox"})
        self.assertEqual(second.status_code, 200, second.text)
        reclaim = self.client.post(f"/api/console/emergency-handoffs/{episode}/claim", json={
            "request_id": str(uuid.uuid4()),
            "reason": "Fictional second seat takes the web report over."})
        self.assertEqual(reclaim.status_code, 200, reclaim.text)
        reclaimed = ("SELECT clock_timestamp() > max(created_at) + interval '{}' "
                     "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                     "AND literal = 'redirect.handoff_progress' "
                     "AND payload->>'operation' = 'owner_claimed'")
        self._until(reclaimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the re-claim sixty seconds old")
        self.assertEqual(self._attempt(card, _R4).status_code, 200)
        self._until(reclaimed.format("125 seconds"), (db_util.TENANT, card), 90,
                      "the re-claim two minutes and five seconds old")
        self.assertTrue(self.conn.execute(
            "SELECT clock_timestamp() < max(created_at) + interval '2 minutes' "
            "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted'",
            (db_util.TENANT, card)).fetchone()[0], "FIXTURE: the seat's attempt is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w17")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), [],
                         "the old owner's attempts spent the new owner's rung")


# ═════════════════════════════════════════════════════════════════════════
# The bare appeal card's end (the hand's decision): an
# un-anchored appeal carrying a danger word births an `engaged` card with no
# report; pass 1d discovers it and pass 5 pages. This class holds what comes
# next: ruling 126's act on a third kind of card, the incumbent confirmation
# and the seat's own existing exit, and nothing else. Fictional campuses,
# handles and 555-01xx numbers only; the one real-shaped probe is assembled
# at run time, and no body is printed or carried in a failure message.
# ═════════════════════════════════════════════════════════════════════════
#: The bare appeal card's whole verified chain once it has ended (measured
#: on this branch's own run, then declared). Nothing the worker staged here
#: claims a send, a reach or a deflection.
# (2026-11-22, issue #651: ~~[…, "report.dispositioned", "appeal.answered"]
# with no route~~: on the seed campus the registry's campus-wide on-call
# holds her question (the machine's `appeal.routed`, sealed with her
# opening), and the seat that worked her card takes it over by its own
# recorded act, the second `appeal.routed`, before it answers.)
_BARE_APPEAL_END = ["appeal.opened", "appeal.routed",
                    "redirect.handoff_progress", "page.sent",
                    "redirect.contact_attempted", "redirect.contact_attempted",
                    "redirect.handoff_confirmed", "redirect.handoff_progress",
                    "report.dispositioned", "appeal.routed", "appeal.answered"]
#: (issue #651) the signed-in seat's take-over, and the answer to a question
#: with no object, which names the card it was checked against
_TAKE_OVER = {"reason": "Fictional: the seat that worked her card answers."}
_NOT_OURS = "Fictional: a named seat closed this card after the confirmation."
_ANSWER = {"outcome": "correctly_not_covered",
           "reason": "Fictional: a named human read this appeal and answered it."}


def _appeal_bodies():
    """Run-time danger bodies, as (a name that may be printed, the words,
    which never are): always a fire-word body held on main, then one from
    each grave list `intake/tripwire.py` holds when this tree holds it, so
    the witness asserts over those lists the day they land with no edit; and
    on a wire that reads this form, a multi-word term of `_STEMS` with its
    first space a newline. W-BA-END asserts the names, so none leaves quietly."""
    from packages.spine.intake import tripwire
    bodies = [("fire words", "There is smoke in the fictional annex " + _label())]
    for name in ("_SELF_HARM_STEMS", "_SEXUAL_VIOLENCE_STEMS"):
        stems = getattr(tripwire, name, ())
        if stems:
            stem = next(s for s in stems if s.isascii() and len(s) >= 8 and " " in s)
            bodies.append((name, stem + " fictional " + _label()))
    term = next(t for t in tripwire._STEMS if t.isascii() and " " in t)
    newline = term.replace(" ", "\n", 1) + " fictional " + _label()
    if tripwire.tripwire_hit(newline):
        bodies.append(("_STEMS with a newline", newline))
    return bodies


class BareAppealCardEndsByANamedHumansOwnAttempt(unittest.TestCase):
    """The hand's decision: ruling 126's act, extended to
    a third kind of card.

    Failure mode: a person whose un-anchored appeal carries a danger word
    holds a card no lawful act can move past `engaged`; or the card ends by
    a record that claims more than happened, a machine attempt, a send, a
    deflection or a reach; or the end is read as answering her appeal; or a
    stranger holding the export cannot see who did what.

    The class builds its own database. W-BA-END runs on the seed campus (the
    one the living loop's stranger exports) beside a second campus; each
    other method on a fresh isolated campus. No sleep, no clock override, no
    trigger disablement, no skip. Every human act is a console route as the
    signed-in seat, every machine act the worker's own beat. Each card comes
    through the real door, `POST /api/reports` with an `appeal` body; no
    fixture row stands in for one; W-BA-9's goes on through the real overflow
    queue and the real `damper.drain_overflow`.

    Methods: W-BA-END the walk; W-BA-1 no seat (no on-call contact, no
    session); W-BA-2 refused attempts; W-BA-3 an unreachable person; W-BA-4
    a non-danger appeal stays as it is; W-BA-5 an attempt before any beat;
    W-BA-6 two people, the same words; W-BA-7 the anchored control; W-BA-8 a
    hit joining a card whose hold has ended; W-BA-9 the second door, every
    body queued and drained.

    First assertion expected to fail before the build: W-BA-END's leg 4, the
    attempt, `409 != 200`. A red before it is a fixture failure.
    """
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic
    _second_tenant = gh.GovernedHandoffCutBRemaining._second_tenant
    _overlay_of = SmsDistressCardIsSeenByTheHumanOnCall._overlay_of
    _attempt = TextedEmergencyEndsByANamedHumansOwnAttempt._attempt
    _attempts_staged = TextedEmergencyEndsByANamedHumansOwnAttempt._attempts_staged

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _appeal(self, words, by):
        """One un-anchored appeal through the real door: its reply."""
        response = self.client.post("/api/reports", json={
            "reporter_ref": by, "content_text": words,
            "appeal": {"where": "Fictional Annex", "when": "today"}})
        self.assertEqual(response.status_code, 200, "the door refused the appeal")
        return response.json()

    def _danger(self, words=None, by=None):
        """A danger appeal, fixture-checked: (its reply, its card id)."""
        from packages.spine.intake.tripwire import tripwire_hit
        words = words or "There is smoke in the fictional annex " + _label()
        self.assertTrue(tripwire_hit(words), "FIXTURE: the body holds no danger word")
        out = self._appeal(words, by or f"bae-{_label()}@example.edu")
        self.assertEqual((out["disposition"], out["emergency_redirect"]),
                         ("appealed", True), "FIXTURE: not a danger appeal")
        self.assertEqual(self._overlay_of(out["card_id"]), "engaged",
                         "FIXTURE: the wire did not trip")
        return out, out["card_id"]

    def _beat(self, claimant="fictional-bae", adapter=None):
        beat = gh.cutc_beat(self, adapter, claimant, sign=getattr(self, "sign", None))
        self.assertEqual(beat["errors"], {}, beat["errors"])
        return beat

    def _base_of(self, card):
        return self.conn.execute(
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card)).fetchone()[0]

    def _reports_on(self, card):
        return self.conn.execute(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card)).fetchone()[0]

    def _pages(self, card):
        return [p["contact_ref"] for p in gh.cutc_pages(self) if p["card_id"] == card]

    def _oncall(self, contact):
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s)", (db_util.TENANT, contact))

    def _confirm(self, card):
        return self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                                json=gh.CUTC_CONFIRM)

    def _not_campus(self, card):
        return self.client.post(f"/api/console/cards/{card}/not-campus",
                                json={"reason": _NOT_OURS})

    def _holds(self, card):
        read = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(read.status_code, 200, read.text)
        return read.json()

    def _listed(self):
        read = self.client.get("/api/console/appeals")
        self.assertEqual(read.status_code, 200, "the seat's list refused")
        return read.json()["appeals"]

    def _her_page(self, receipt):
        page = self.client.get(f"/r/{receipt}")
        self.assertEqual(page.status_code, 200, "her page refused")
        return page.text

    def _staged(self, card, *literals):
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE card_id = %s "
            "AND literal = ANY(%s)", (card, list(literals))).fetchone()[0]

    def _manual(self, card):
        found = gh.cutc_episode(self, card) or {}
        return (found.get("phase"), found.get("manual_reason"), found.get("origin_basis"))

    def _kept(self, card):
        found = gh.cutc_episode(self, card) or {}
        return (found.get("phase"), found.get("manual_reason"), found.get("revision"))

    def test_W_BA_END_a_BARE_APPEAL_CARD_reaches_an_END_by_a_HUMANS_OWN_ATTEMPT_and_a_STRANGER_VERIFIES_IT(self):
        """W-BA-END — end to end, one subTest per danger body.

        Failure mode: the class's; and a body list that fails open, so its
        first assertions name the bodies got: on `v1.6`, whose wire reads no
        whitespace form and holds no grave list, the first alone; on any other
        version the first, both lists and the whitespace form. A rename, an
        emptied loop or a dropped form is red there. Construction: the seed campus, the local
        test TSA, one on-call row and a calm appeal older than every card
        (so "live first" can bite); campus O (`_second_tenant`, inside
        `gh.cutc_on`) with a ratified `fake_auto` artifact, the concrete fake
        in the seam and a rendered web card as the control that the fake
        sends.

        Legs, per body: 1 the door; 2 the beat discovers and pages once; 3
        the confirmation and the terminal refuse at `engaged`; 4 a named
        attempt moves the card, the holds read says so, and the seat's list
        leads with it; 5 on campus O the same act moves the card and the beat
        sends nothing to anyone; 6 the next beat widens nothing; 7 a second
        attempt seals, the overlay stays, the terminal still refuses; 8 the
        incumbent confirmation, and the beat ends the episode; 9 not-campus,
        the seat's name and reason sealed; 10 none of that answered her
        appeal, then a named answer does, and her page shows it; 11 the
        stranger: the route's export, the published verifier, GREEN.

        σ (the builder's, once green): σ1 the act drops `bare` → leg 4; σ4
        `attempt_open` drops `bare` → leg 4's holds read; σ7 the attempt's
        `_actor` dropped → leg 11.

        First assertion expected to fail before the build: leg 4, `409 !=
        200`. A red before it is a fixture failure.
        """
        bodies = _appeal_bodies()
        from packages.spine.intake.tripwire import TRIPWIRE_VERSION, tripwire_hit
        self.assertEqual((bodies[0][0], tripwire_hit(bodies[0][1])), ("fire words", True),
                         "the fire body did not run")
        names = [name for name, _ in bodies]
        self.assertEqual(names, names[:1] if TRIPWIRE_VERSION == "v1.6" else names[:1] + [
            "_SELF_HARM_STEMS", "_SEXUAL_VIOLENCE_STEMS", "_STEMS with a newline"],
            "the body list changed: a rename, an emptied loop or a dropped form")
        from packages.spine import appeal
        gh.handoff_fixture(self)
        self.sign, _ca, ca_path = self._authority()
        oncall = "fictional-bae-oncall"
        self._oncall(oncall)
        calm = self._appeal("I should have been told about the fictional annex " + _label(),
                            "bae-calm@example.edu")
        self.assertIs(calm["emergency_redirect"], False, "FIXTURE: the calm appeal tripped the wire")
        # campus O: the fake sends the web control
        other = self._second_tenant()
        with gh.cutc_on(self, other):
            gh.cutc_ratify(self)
            path, fake = gh.cutc_fake(self)
            _, web = gh.cutc_card(self)
            beat = gh.cutc_beat(self, fake, "fictional-bae-o")
            self.assertEqual(beat["errors"], {}, beat["errors"])
            control = gh.cutc_attempts(self, web)
            self.assertEqual([(a["status"], a["outcome"]) for a in control],
                             [("observed", "accepted")], "the web control did not send")
            web_ids = [a["attempt_id"] for a in control]
        for name, words in bodies:
            with self.subTest(body=name):
                self._walk(words, oncall, other, path, fake, web_ids, ca_path,
                           TRIPWIRE_VERSION, appeal)

    def _walk(self, words, oncall, other, path, fake, web_ids, ca_path, version, appeal):
        # 1. the real door
        out, card = self._danger(words)
        self.assertEqual(self._base_of(card), "received")
        self.assertEqual(self._reports_on(card), 0, "FIXTURE: not a bare card")
        [(opened,)] = self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'appeal.opened'", (db_util.TENANT, card)).fetchall()
        self.assertEqual(opened["tripwire"], {"version": version, "hit": True})
        page_before = self._her_page(out["receipt"])
        # 2. the beat: discovered, manual, one page
        self._beat()
        self.assertEqual(self._manual(card),
                         ("manual_required", "no_compatible_predecessor", "discovery_only"))
        self.assertEqual(self._pages(card), [oncall], "exactly one page to the on-call")
        discovered = self._kept(card)
        # 3. before any attempt, the confirmation names the state; no terminal
        gh.handoff_login(self)
        early = self._confirm(card)
        self.assertEqual(early.status_code, 409, early.text)
        self.assertIn("the overlay is 'engaged'", early.json()["detail"])
        self.assertEqual(self._not_campus(card).status_code, 409)
        # 4. a named seat's own attempt
        attempted = self._attempt(card)
        self.assertEqual(attempted.status_code, 200, attempted.text)
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        holds = self._holds(card)
        self.assertEqual((holds["overlay"], holds["attempt_open"], holds["sms_only"],
                          holds["unrendered_web"]),
                         ("contact_attempted", True, False, False))
        self.assertEqual(self._listed()[0]["card_id"], card, "the live hold does not lead the list")
        # 5. campus O: the same act moves its card, and the beat sends nothing
        with gh.cutc_on(self, other):
            _, there = self._danger(words)
            self._beat_there(fake)
            found = self._kept(there)
            self.assertEqual(found[:2], ("manual_required", "no_compatible_predecessor"))
            gh.handoff_login(self)
            self.assertEqual(self._attempt(there).status_code, 200)
            self._beat_there(fake)
            self.assertEqual(self._overlay_of(there), "contact_attempted")
            self.assertEqual(gh.cutc_attempts(self, there), [])
            self.assertEqual([r["request"]["attempt_id"]
                              for r in gh.cutc_store(path, other)[0]], web_ids,
                             "the seam's store moved")
            self.assertEqual(self._kept(there), found)
        # 6. the seed campus's next beat widens nothing, seals no deflection
        gh.handoff_login(self)
        self._beat()
        self.assertEqual(self._kept(card), discovered)
        read = self.client.get(f"/api/console/cards/{card}/emergency-handoff")
        self.assertEqual(read.status_code, 200, read.text)
        self.assertEqual(read.json()["eligibility"], "no_compatible_predecessor")
        self.assertEqual(self._staged(card, "redirect.deflection_sealed"), 0)
        # 7. a second attempt seals; the hold does not move; still no terminal
        self.assertEqual(self._attempt(card, _R2).status_code, 200)
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        self.assertEqual(self._attempts_staged(card), 2)
        self.assertEqual(self._not_campus(card).status_code, 409)
        # 8. the incumbent confirmation; the beat ends the episode
        confirmed = self._confirm(card)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self._beat()
        self.assertEqual(self._kept(card)[0], "human_confirmed")
        self.assertEqual(gh.cutc_operations(self, card), ["discovered", "human_confirmed"])
        # 9. the terminal, the seat's own existing act
        closed = self._not_campus(card)
        self.assertEqual(closed.status_code, 200, closed.text)
        self.assertEqual(self._base_of(card), "closed_not_campus")
        # 10. nothing above answered her appeal; a named answer does
        appeal_id = out["appeal_id"]
        self.assertIn(appeal_id, [a["appeal_id"] for a in self._listed()], "a card's end answered her")
        self.assertEqual(self._her_page(out["receipt"]), page_before, "her page moved before an answer")
        # (issue #651: ~~a seat answers what another holds~~: the seat takes
        # it over first, by its own recorded act, then answers, naming the
        # card it checked; its acts on that card came after she asked)
        taken = self.client.post(f"/api/console/appeals/{appeal_id}/take-over", json=_TAKE_OVER)
        self.assertEqual(taken.status_code, 200, taken.text)
        answered = self.client.post(f"/api/console/appeals/{appeal_id}/answer",
                                    json={**_ANSWER, "checked_cards": [card]})
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertNotIn(appeal_id, [a["appeal_id"] for a in self._listed()])
        self.assertIn(appeal.ANSWERED.format(outcome=appeal.OUTCOME_WORDS[_ANSWER["outcome"]]),
                      self._her_page(out["receipt"]))
        # 11. the stranger: the route's export, the published verifier, GREEN
        self._beat()
        events = self._skeptic(card, ca_path)
        chain = [e for e in events if e["card_id"] == card]
        self.assertEqual([e["literal"] for e in chain], _BARE_APPEAL_END)
        self.assertEqual(
            [(e["actor_type"], e["actor_ref"], e["payload"]) for e in chain
             if e["literal"] == "redirect.contact_attempted"],
            [("human", "dean-rivera",
              {"variant": "human_recorded", "by": "dean-rivera", "reason": _R1}),
             ("human", "dean-rivera",
              {"variant": "human_recorded", "by": "dean-rivera", "reason": _R2})])
        self.assertEqual(
            [(e["actor_type"], e["actor_ref"]) for e in chain
             if e["literal"] == "redirect.handoff_confirmed"],
            [("human", "dean-rivera")])
        self.assertEqual(
            [(e["actor_type"], e["actor_ref"], e["payload"].get("disposition_reason")) for e in chain
             if e["literal"] == "report.dispositioned"],
            [("human", "dean-rivera", _NOT_OURS)])
        self.assertEqual([e["payload"]["tripwire"]["hit"] for e in chain
                          if e["literal"] == "appeal.opened"], [True])

    def _beat_there(self, fake):
        beat = gh.cutc_beat(self, fake, "fictional-bae-o")
        self.assertEqual(beat["errors"], {}, beat["errors"])

    def test_W_BA_1_NO_SEAT_no_contact_fabricates_no_page_and_no_session_moves_nothing(self):
        """W-BA-1 — no seat. Failure mode: a campus with no on-call contact
        gets a fabricated page or loses the card; an unsigned caller moves
        it. Legs: the episode reads `unconfigured_contact` (pass 1b's comment),
        no page; attempt, confirmation and not-campus each 401, nothing
        staged; the card heads the appeals list. Then a named seat's attempt
        still moves it: no contact is no reason to shut the act."""
        gh.handoff_isolated_store_fixture(self)
        self._appeal("I should have been told about the fictional annex " + _label(),
                     "bae-calm@example.edu")
        _, card = self._danger()
        self._beat()
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual((found.get("phase"), found.get("page_status")),
                         ("manual_required", "unconfigured_contact"))
        self.assertEqual(self._pages(card), [], "a page was fabricated")
        for name, act in (("attempt", self._attempt), ("confirmation", self._confirm),
                          ("not-campus", self._not_campus)):
            self.assertEqual(act(card).status_code, 401, name)
        self.assertEqual(self._staged(card, "redirect.contact_attempted",
                                      "redirect.handoff_confirmed"), 0)
        self.assertEqual((self._overlay_of(card), self._base_of(card)), ("engaged", "received"))
        gh.handoff_login(self)
        self.assertEqual(self._listed()[0]["card_id"], card, "the live hold does not lead the list")
        attempted = self._attempt(card)
        self.assertEqual(attempted.status_code, 200, attempted.text)

    def test_W_BA_2_a_REFUSED_attempt_stages_nothing_and_names_what_refused_it(self):
        """W-BA-2 — refused attempts. Failure mode: the act seals an invisible
        reason or a real number, reaches another campus's bare card, or
        accepts a hold that is over. Legs: 422 invisible; 422 for a
        real-shaped number assembled at run time, never echoed, count
        unchanged; the flat 404 for another campus's bare card, nothing
        staged anywhere; a card no campus holds, 404; after the confirmation,
        409 naming the state.

        σ3: `bare_appeal` drops `tenant_id` → here or at the act's lock
        (the builder's run names which)."""
        from packages.spine.api import console_api
        gh.handoff_isolated_store_fixture(self)
        _, card = self._danger()
        other = self._second_tenant()
        with gh.cutc_on(self, other):
            _, foreign = self._danger()
        gh.handoff_login(self)
        self.assertEqual(self._attempt(card, "\u200b").status_code, 422)
        number = "".join(("212", "-", "555", "-", "4242"))
        dirty = self._attempt(card, "Rang " + number + " from the desk; no answer.")
        self.assertEqual(dirty.status_code, 422)
        self.assertFalse(number in dirty.text, "the refusal echoes the number")
        self.assertEqual(self._attempts_staged(card), 0)
        self.assertEqual(self._overlay_of(card), "engaged")
        for name, target in (("foreign", foreign), ("no campus", str(uuid.uuid4()))):
            missing = self._attempt(target)
            self.assertEqual(missing.status_code, 404, name)
            self.assertEqual(missing.json().get("detail"), console_api._FLAT_MISS, name)
            self.assertEqual(self._attempts_staged(target), 0, name)
        attempted = self._attempt(card)
        self.assertEqual(attempted.status_code, 200, attempted.text)
        self.assertEqual(self._confirm(card).status_code, 200)
        late = self._attempt(card)
        self.assertEqual(late.status_code, 409, late.text)
        self.assertIn("'handoff_confirmed'", late.json()["detail"])
        self.assertEqual(self._attempts_staged(card), 1)

    def test_W_BA_3_an_UNREACHABLE_person_stays_LIVE_until_a_NAMED_HUMAN_confirms(self):
        """W-BA-3 — an unreachable person. Failure mode: repeated attempts or
        the beats' passing end her hold, or a card nobody reached goes
        terminal. Legs: three attempts sealed, each saying nobody answered;
        the card stays `contact_attempted`; two more beats move nothing;
        not-campus 409; the holds read and the list still say live."""
        gh.handoff_isolated_store_fixture(self)
        self._oncall("fictional-bae-oncall")
        self._appeal("I should have been told about the fictional annex " + _label(),
                     "bae-calm@example.edu")
        _, card = self._danger()
        self._beat()
        kept = self._kept(card)
        gh.handoff_login(self)
        said = ["Fictional: rang the desk line; nobody answered.",
                "Fictional: rang again at noon; nobody answered.",
                "Fictional: walked to the annex; nobody answered."]
        for reason in said:
            self.assertEqual(self._attempt(card, reason).status_code, 200, reason)
            self.assertEqual(self._overlay_of(card), "contact_attempted", reason)
        self.assertEqual([r[0] for r in self.conn.execute(
            "SELECT payload->>'reason' FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'redirect.contact_attempted' ORDER BY staging_seq",
            (db_util.TENANT, card)).fetchall()], said)
        for _ in range(2):
            self._beat()
            self.assertEqual(self._overlay_of(card), "contact_attempted")
            self.assertEqual(self._kept(card), kept)
        self.assertEqual(self._not_campus(card).status_code, 409)
        self.assertEqual(self._base_of(card), "received")
        self.assertEqual((self._holds(card)["overlay"], self._holds(card)["attempt_open"]),
                         ("contact_attempted", True))
        self.assertEqual(self._listed()[0]["card_id"], card, "the live hold does not lead the list")
        self.assertEqual(self._staged(card, "redirect.handoff_confirmed"), 0)

    def test_W_BA_4_a_NON_DANGER_appeal_stays_as_it_is(self):
        """W-BA-4 — a calm appeal. Failure mode: the third kind opens a hold,
        a page or a closing act on a card with no danger in it. Legs: overlay
        `none`, no episode, no page; attempt 409 naming `'none'`, nothing
        staged (its refusal was the kinds sentence, and is the state now: the
        card is the act's kind and no hold is live); not-campus 200 with no
        attempt."""
        gh.handoff_isolated_store_fixture(self)
        self._oncall("fictional-bae-oncall")
        out = self._appeal("I should have been told about the fictional annex " + _label(),
                           "bae-calm@example.edu")
        card = out["card_id"]
        self.assertIs(out["emergency_redirect"], False, "FIXTURE: read as danger")
        self.assertEqual(self._overlay_of(card), "none")
        self._beat()
        self.assertIsNone(gh.cutc_episode(self, card))
        self.assertEqual(self._pages(card), [])
        gh.handoff_login(self)
        refused = self._attempt(card)
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertIn("'none'", refused.json()["detail"])
        self.assertEqual(self._attempts_staged(card), 0)
        closed = self._not_campus(card)
        self.assertEqual(closed.status_code, 200, closed.text)
        self.assertEqual(self._base_of(card), "closed_not_campus")

    def test_W_BA_5_an_attempt_before_ANY_beat_is_taken_by_pass_1_as_a_manual_obligation(self):
        """W-BA-5 — W-J6-10's twin. Failure mode: a bare card attempted before
        any beat is lost to discovery, or taken with a predecessor. Leg: the
        beat, with no organ error, takes it manual,
        `no_compatible_predecessor`, `discovery_only`, no predecessor, and
        pages."""
        gh.handoff_isolated_store_fixture(self)
        self._oncall("fictional-bae-oncall")
        _, card = self._danger()
        gh.handoff_login(self)
        attempted = self._attempt(card)
        self.assertEqual(attempted.status_code, 200, attempted.text)
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        self._beat()
        self.assertEqual(self._manual(card),
                         ("manual_required", "no_compatible_predecessor", "discovery_only"))
        self.assertIsNone((gh.cutc_episode(self, card) or {}).get("predecessor"))
        self.assertEqual(gh.cutc_operations(self, card), ["discovered"])
        self.assertEqual(self._pages(card), ["fictional-bae-oncall"])

    def test_W_BA_6_two_people_the_same_words_share_ONE_card_and_each_appeal_is_ANSWERED_alone(self):
        """W-BA-6 — the hand's interim on the same words, kept. Failure mode: a second person
        with the same words gets a second card or page while the hold is
        live, or one answer answers both. Legs: the second joins the one
        card, one episode, one page; one attempt and confirmation moves it;
        each appeal is answered on its own."""
        gh.handoff_isolated_store_fixture(self)
        self._oncall("fictional-bae-oncall")
        words = "There is smoke in the fictional annex " + _label()
        first, card = self._danger(words, "bae-one@example.edu")
        second, joined = self._danger(words, "bae-two@example.edu")
        self.assertEqual(joined, card, "the live hold's same words took a second card")
        self.assertNotEqual(second["appeal_id"], first["appeal_id"])
        self._beat()
        self.assertEqual(self._pages(card), ["fictional-bae-oncall"])
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card)).fetchone()[0], 1)
        gh.handoff_login(self)
        attempted = self._attempt(card)
        self.assertEqual(attempted.status_code, 200, attempted.text)
        self.assertEqual(self._confirm(card).status_code, 200)
        self.assertEqual(self._overlay_of(card), "handoff_confirmed")
        for ask, left in ((first, second), (second, None)):
            # (issue #651: ~~a seat answers what nobody holds~~: it takes
            # each over first, then answers, naming the card it checked)
            taken = self.client.post(f"/api/console/appeals/{ask['appeal_id']}/take-over",
                                     json=_TAKE_OVER)
            self.assertEqual(taken.status_code, 200, taken.text)
            answered = self.client.post(f"/api/console/appeals/{ask['appeal_id']}/answer",
                                        json={**_ANSWER, "checked_cards": [card]})
            self.assertEqual(answered.status_code, 200, answered.text)
            open_ids = [a["appeal_id"] for a in self._listed()]
            self.assertNotIn(ask["appeal_id"], open_ids)
            if left:
                self.assertIn(left["appeal_id"], open_ids, "one answer answered both")

    def test_W_BA_7_an_ANCHORED_appeal_on_a_reports_card_is_NOT_a_bare_card(self):
        """W-BA-7 — the anchored control. Failure mode: the third kind reaches
        a card J6 and ruling 126 already set. Legs: the young web card
        refuses the attempt with its moment, as J6 sets; the holds read opens
        no act; render, confirmation and not-campus end it; `bare_appeal` false. Past the confirmation (under
        founder ruling Q1 A and Sitting 3 S3-B2-4, issue #678), an anchored
        repeat opens a new appeal and births its own engaged emergency card,
        leaving her report card's overlay at `handoff_confirmed`.
        (Aligned under S3-B1-2 / R6 A; red before the build at the import alone: its legs are main's.)"""
        gh.handoff_isolated_store_fixture(self)
        filed = self.client.post("/api/reports", json={
            "content_text": "The fictional annex door sticks " + _label()})
        self.assertEqual(filed.status_code, 200, "the door refused the report")
        mine = filed.json()
        card = mine["card_id"]
        self.assertEqual(self._overlay_of(card), "none", "FIXTURE: the report tripped the wire")
        words = "There is smoke in the fictional annex " + _label()
        contest = self.client.post("/api/reports", json={
            "content_text": words,
            "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(contest.status_code, 200, "the door refused the contest")
        self.assertEqual(self._overlay_of(card), "engaged", "FIXTURE: the wire did not trip")
        gh.handoff_login(self)
        self.assertTrue(_young(self, card), "FIXTURE: past UNRENDERED_MINUTES")
        refused = self._attempt(card)
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertIn("may still do so", refused.json()["detail"])
        self.assertEqual(self._attempts_staged(card), 0)
        self.assertIs(self._holds(card)["attempt_open"], False)
        rendered = self.client.post(
            f"/api/reports/{mine['report_id']}/deflection-rendered",
            json={"render_token": mine["render_token"]})
        self.assertEqual(rendered.status_code, 200, rendered.text)
        self.assertEqual(self._confirm(card).status_code, 200)
        repeat = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(repeat.status_code, 200, "the anchored repeat was refused")
        self.assertNotEqual(
            repeat.json()["appeal_id"], contest.json()["appeal_id"],
            "an anchored repeat past its ended hold did not open a new appeal")
        self.assertEqual(repeat.json()["card_id"], card)
        self.assertIs(repeat.json()["emergency_redirect"], True)
        pair = repeat.json().get("emergency_report")
        self.assertIsInstance(
            pair, dict,
            "an anchored repeat past its ended hold birthed no emergency card")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
                "AND report_id = %s", (db_util.TENANT, pair["report_id"]))
            [(born,)] = cur.fetchall()
        self.assertNotEqual(born, card)
        self.assertEqual(self._overlay_of(born), "engaged")
        self.assertEqual(self._overlay_of(card), "handoff_confirmed")
        self.assertEqual(self._not_campus(card).status_code, 200)
        # last, so the legs above show the control's behaviour before the build
        from packages.spine.triage.release import bare_appeal
        with self.conn.cursor() as cur:
            self.assertIs(bare_appeal(cur, db_util.TENANT, card), False)

    def test_W_BA_8_a_HIT_joining_a_card_whose_HOLD_has_ENDED_gets_its_OWN_card_and_its_OWN_page(self):
        """W-BA-8 — a state the act makes reachable. Failure mode: once a bare
        card can be released, a second frightened person with the same words
        joins it and gets the 911 reply, no hold and no page. Legs, at
        `handoff_confirmed` and at a terminal: the hit births its own engaged
        card, its own episode and its own page; the earlier card is
        untouched; a third person with the same words joins the live one. A hit
        at `contact_attempted` joins that card, its hold being live, with no
        second page.
        Control: calm words join an ended card as they do today.

        σ6: the clause removed → the join, red at `assertNotEqual`. σa:
        `"contact_attempted"` dropped from the clause → that join, red at its
        `assertEqual`."""
        gh.handoff_isolated_store_fixture(self)
        oncall = "fictional-bae-oncall"
        self._oncall(oncall)
        gh.handoff_login(self)
        for stage in ("handoff_confirmed", "closed_not_campus"):
            with self.subTest(stage=stage):
                words = "There is smoke in the fictional annex " + _label()
                _, card = self._danger(words, f"bae-first-{_label()}@example.edu")
                self._beat()
                self.assertEqual(self._pages(card), [oncall])
                attempted = self._attempt(card)
                self.assertEqual(attempted.status_code, 200, attempted.text)
                self.assertEqual(self._confirm(card).status_code, 200)
                self._beat()
                if stage == "closed_not_campus":
                    self.assertEqual(self._not_campus(card).status_code, 200)
                before = (self._overlay_of(card), self._base_of(card),
                          gh.cutc_operations(self, card), self._attempts_staged(card))
                second = self._appeal(words, f"bae-second-{_label()}@example.edu")
                own = second["card_id"]
                self.assertIs(second["emergency_redirect"], True)
                self.assertNotEqual(own, card, "the hit joined a card whose hold has ended")
                self.assertEqual(self._overlay_of(own), "engaged", "her own card is not held")
                self._beat()
                self.assertEqual(self._manual(own),
                                 ("manual_required", "no_compatible_predecessor", "discovery_only"))
                self.assertEqual(self._pages(own), [oncall], "her own page")
                self.assertEqual(self._pages(card), [oncall], "the earlier card was paged again")
                self.assertEqual((self._overlay_of(card), self._base_of(card),
                                  gh.cutc_operations(self, card), self._attempts_staged(card)),
                                 before, "the earlier card moved")
                # a third person joins the card whose hold is live: no third page
                third = self._appeal(words, f"bae-third-{_label()}@example.edu")
                self.assertEqual(third["card_id"], own, "the hit passed over a live hold")
                self._beat()
                self.assertEqual(self._pages(own), [oncall], "a live hold was paged twice")
        # a hit at `contact_attempted` joins that card: its hold is live
        words = _appeal_bodies()[0][1]
        _, live = self._danger(words, f"attempted-first-{_label()}@example.edu")
        self._beat()
        attempted = self._attempt(live)
        self.assertEqual(attempted.status_code, 200, attempted.text)
        joined = self._appeal(words, f"attempted-second-{_label()}@example.edu")
        self.assertEqual(joined["card_id"], live, "a hit at contact_attempted took another card")
        self.assertEqual(self._overlay_of(live), "contact_attempted")
        self._beat()
        self.assertEqual(self._pages(live), [oncall], "the join took a second page")
        # the control: calm words join an ended card, as on main
        words = "I should have been told about the fictional annex " + _label()
        first = self._appeal(words, "bae-calm-one@example.edu")
        self.assertEqual(self._not_campus(first["card_id"]).status_code, 200)
        second = self._appeal(words, "bae-calm-two@example.edu")
        self.assertEqual(second["card_id"], first["card_id"], "calm words stopped joining")

    def _drained(self, words):
        from packages.spine.intake import damper
        # ponytail: the real cap on the real clock, so the fill must beat its
        # window; a runner that slow reads a FIXTURE red here, and a clock seam
        # at the door is the upgrade.
        for _ in range(80):
            filled = self.client.post("/api/reports", json={
                "reporter_ref": f"cap-{_label()}@example.edu",
                "content_text": f"Room {_label()} in Fictional Hall is cold."})
            self.assertEqual(filled.status_code, 200, "FIXTURE: the fill refused")
            if filled.json()["disposition"] == "queued":
                break
        else:
            self.fail("FIXTURE: the cap never filled")
        out = self._appeal(words, f"queued-{_label()}@example.edu")
        self.assertEqual((out["disposition"], out["emergency_redirect"]), ("queued", True),
                         "FIXTURE: the door did not queue it")
        [first] = damper.drain_overflow(self.conn, tenant_id=db_util.TENANT,
                                        source_channel="member_web", limit=1)
        self.assertIn("appeal_id", first, "FIXTURE: the drain took a report first")
        [(card,)] = self.conn.execute(
            "SELECT card_id::text FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
            (db_util.TENANT, first["appeal_id"])).fetchall()
        return card

    def test_W_BA_9_a_DRAINED_danger_appeal_reaches_the_SAME_END_by_the_same_ACTS(self):
        """W-BA-9 — the second door, one subTest per danger body. Failure
        mode: a danger appeal queued past the cap and drained holds a card that
        ends otherwise than W-BA-END's, or not at all. Construction: real
        reports fill the cap, the real door queues the appeal and the real
        `damper.drain_overflow` opens it; no row written by hand. Legs: the
        door's state, the beat's page, the early confirmation refused, the
        attempt, the confirmation, not-campus. W-BA-END carries the other
        campus and the stranger, so they are not repeated here.

        σd: the words `damper._open_queued_appeal` passes on replaced → the
        first body's door state, red here and in no other method of the class."""
        gh.handoff_isolated_store_fixture(self)
        oncall = "fictional-bae-oncall"
        self._oncall(oncall)
        gh.handoff_login(self)
        for name, words in _appeal_bodies():
            with self.subTest(body=name):
                card = self._drained(words)
                self.assertEqual((self._overlay_of(card), self._base_of(card), self._reports_on(card)),
                                 ("engaged", "received", 0))
                self._beat()
                self.assertEqual(self._manual(card)[0], "manual_required")
                self.assertEqual(self._pages(card), [oncall], "one page")
                self.assertEqual(self._confirm(card).status_code, 409)
                attempted = self._attempt(card)
                self.assertEqual(attempted.status_code, 200, attempted.text)
                self.assertEqual(self._overlay_of(card), "contact_attempted")
                confirmed = self._confirm(card)
                self.assertEqual(confirmed.status_code, 200, confirmed.text)
                closed = self._not_campus(card)
                self.assertEqual(closed.status_code, 200, closed.text)
                self.assertEqual(self._base_of(card), "closed_not_campus")


if __name__ == "__main__":
    unittest.main()
