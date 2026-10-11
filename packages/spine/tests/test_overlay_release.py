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
# on-call human. Nothing is sent to the person, nothing is sealed, and the
# card stays unclosable until the founder rules (FF-8).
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
        # 1. the on-call row, naming the seat that answers at leg 7 (OP-2,
        # ruling 248: only the seat a page names may answer it)
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s)", (seed, "dean-rivera"))
        # 2. a fictional person texts a danger word
        number, label = "+15550147", _label()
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
        # 9. the human tries to close it: REFUSED until the founder rules (FF-8)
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
        other = self._second_tenant()
        with gh.cutc_on(self, other):
            gh.cutc_ratify(self)
            path, fake = gh.cutc_fake(self)
            _, other_sms = self._text("+15550148",
                                      "There is smoke in the fictional annex " + _label())
            gh.cutc_beat(self, fake, "fictional-sms-w1")
            there = gh.cutc_episode(self, other_sms) or {}
            self.assertEqual(
                (there.get("phase"), there.get("manual_reason"), there.get("artifact_id"),
                 there.get("owner_operator_id")),
                ("manual_required", "no_compatible_predecessor", None, None))
            self.assertEqual(gh.cutc_attempts(self, other_sms), [])
            self.assertEqual(gh.cutc_store(path, other), ([], {}))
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

        Failure mode: the arm takes a card it must not — a web card that may
        still render, a mixed card, a report-less card, or an ordinary text
        that named no danger — and makes of it a permanent emergency
        obligation with an immediate, window-blind page.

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
        danger, a = self._text("+15550149", "There is smoke in the fictional gym " + _label())
        self.assertIs(danger["emergency_redirect"], True, "FIXTURE (a): no danger word read")
        self.assertEqual(self._overlay_of(a), "engaged", "FIXTURE (a): the wire did not trip")
        b = self._engaged_card("member_sms", "member_web")
        c = self._engaged_card()
        ordinary, d = self._text("+15550150",
                                 "The fictional study lamp needs a new shade " + _label())
        self.assertIs(ordinary["emergency_redirect"], False, "FIXTURE (d): read as danger")
        self.assertEqual(self._overlay_of(d), "none",
                         "FIXTURE (d): the ordinary text tripped the wire")
        gh.cutc_beat(self, None, "fictional-sms-w2")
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


if __name__ == "__main__":
    unittest.main()
