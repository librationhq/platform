"""ATTACK, round 2, on the card that waits for its whole story.

A card now waits while an event of its own is staged and not folded, and the
fold stops at an event the database refuses. So one broken event of ANOTHER
card decides how long a person's warning waits. These cases ask how long, who
is told, whether anything can wait for good, and whether claims that a person
has replaced are ever routed.

These are the review's cases as it wrote them, and one more that says so. Those
of its findings that stay open, and its random run, are not here: the pull
request names them.

The fold's own clock (`time.monotonic`) is driven by hand; the database's is
not touched. Fictional data only.
"""
import json
import types
import unittest
import uuid
from unittest import mock

from packages.spine import worker
from packages.spine.notify.correction import issue_correction
from packages.spine.notify.lifecycle import resolve_notice
from packages.spine.notify.send import record_dlr
from packages.spine.store import fold
from packages.spine.tests import test_a_card_waits_for_its_whole_story as story
from packages.spine.tests._approver_seed import seed_approver_cur

BEAT_S = worker.BEAT_SECONDS


class TheCardThatWaits(story.ACardWaitsForItsWholeStory):
    def setUp(self):
        super().setUp()
        getattr(fold, "_STOPS", {}).clear()
        self.now = 1_000_000.0
        clock = mock.patch.object(
            fold, "time", types.SimpleNamespace(monotonic=lambda: self.now),
            create=True)
        clock.start()
        self.addCleanup(clock.stop)

        self.lane = []

    def _beat(self):
        out = super()._beat()
        self.lane.append(out.get("page"))
        return out

    def _paged(self):
        """What the page step did over all passes, and what is on record."""
        return {"filed events paged": sum(
                    (p or {}).get("quarantine_pages", 0) for p in self.lane),
                "last": self.lane[-1] if self.lane else None,
                "sent": self._q("SELECT count(*) FROM spine.event_staging "
                                "WHERE tenant_id = %s AND literal = "
                                "'page.sent'", self.campus)[0][0]}

    def _broken(self, card=None):
        """An event of the one kind the release cannot write."""
        self._stage(card or str(uuid.uuid4()), "notice.drafted", mark="bad")

    def _told(self):
        """What any person is shown or sent about it."""
        return {t: self._q(f"SELECT count(*) FROM spine.{t} WHERE "
                           "tenant_id = %s", self.campus)[0][0]
                for t in ("escalation_tasks", "pages", "oncall_pages")
                if self._q("SELECT to_regclass(%s) IS NOT NULL",
                           f"spine.{t}")[0][0]}

    # ── how long does a person's warning wait for somebody else's event? ──
    def test_a_critical_ratification_does_not_wait_for_another_cards_event(self):
        """The release cannot write ONE kind of event; one such event of some
        other card comes every six minutes. A person confirms six critical
        reports, eleven minutes apart. How many passes until each is routed?"""
        self._refuse(bad="42883")
        waits, open_ = [], {}
        for n in range(0, 160):
            if n % 12 == 0:
                self._broken()
            if n % 22 == 3 and len(waits) + len(open_) < 6:
                card = self._card("triaged")
                self._ratify(card, urgency="critical")
                open_[card] = n
            out = self._beat()
            for card, since in list(open_.items()):
                if self._base(card) != "triaged":
                    waits.append((n - since) * BEAT_S / 60)
                    del open_[card]
            self.now += BEAT_S
            if len(waits) == 6:
                break
        filed = self._q("SELECT count(*) FROM spine.staging_quarantine WHERE "
                        "tenant_id = %s", self.campus)[0][0]
        print(f"\npages: {self._paged()}", flush=True)
        print(f"\nminutes from the person's word to the route: {waits}, still "
              f"waiting after {n} passes: {len(open_)}; events filed {filed}; "
              f"told: {self._told()}; last pass: errors {out['errors']} "
              f"ratified {out['ratified']}", flush=True)
        self.assertLessEqual(max(waits + [n * 1.0 for _ in open_]), 1.0,
                             "a critical warning waited for another card's "
                             "broken event")

    # ── claims that a person has replaced ────────────────────────────────
    def _replaced(self, code):
        card = self._ratified()
        worker._seal(self.conn, tenant_id=self.campus, sign=None)
        self._stage(card, "claim.reratified", issue_class="access.elevator",
                    entities=["entr-fictional-west"], urgency="critical",
                    safety_adjacent=True, _actor=story.HUMAN, mark="again",
                    ratification_reason="Fictional: people are inside.")
        self._refuse(again=code)
        for _ in range(8):
            self._one_more(str(uuid.uuid4()))
            out = self._beat()
            self.now += 300
            if self._base(card) != "triaged":
                break
        routed = self._q(
            "SELECT payload->>'issue_class' FROM spine.event_staging WHERE "
            "card_id = %s AND literal IN ('route.exception', "
            "'route.resolved')", card)
        filed = self._q("SELECT staging_row->>'literal', reason FROM "
                        "spine.staging_quarantine WHERE tenant_id = %s",
                        self.campus)
        print(f"\n[{code}] routed on {routed}, filed {filed}, told "
              f"{self._told()}, last pass {out['errors']} "
              f"{out['ratified']}", flush=True)
        self.assertNotEqual(routed, [("access.entrance",)],
                            "the card was routed on the claims a named human "
                            "had replaced")

    def test_a_filed_ratification_never_brings_the_old_claims_back(self):
        for code in ("23514", "42883"):
            with self.subTest(code=code):
                self._new_campus()
                self._replaced(code)

    # ── the card's own bookkeeping ────────────────────────────────────────
    def test_bookkeeping_does_not_hold_a_warning(self):
        """The critical confirmation is IN the chain. After it, something is
        noted on the card that says nothing about the report, and another
        card's event is refused for good in front of it."""
        held = []
        for literal in ("access.export_generated", "delivery.page_fetched",
                        "page.sent", "page.delivery_attempted",
                        "retention.hold_placed", "retention.clock_paused"):
            self._new_campus()
            card = self._card("triaged")
            self._ratify(card, urgency="critical")
            worker._seal(self.conn, tenant_id=self.campus, sign=None)
            self._broken()
            self._stage(card, literal, _actor={
                "type": "system_job", "ref": "fictional.bookkeeper"})
            self._refuse(bad="57014")
            for _ in range(3):
                out = self._beat()
            if self._base(card) == "triaged":
                held.append(literal)
            print(f"\n{literal}: base {self._base(card)}, ratified "
                  f"{out['ratified']}", flush=True)
        self.assertEqual(held, [], "a warning waits for a note on its card")

    # ── an event dated ahead of the clock ────────────────────────────────
    def test_an_event_ahead_of_the_clock_does_not_hold_the_warning(self):
        self._ahead("triaged", self._ratified)

    def _ahead(self, base, make):
        """The database's clock stepped back (issue #877's road): an event of
        the card is dated an hour ahead. It folds in an hour."""
        card = make()
        self.admin.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, "
            "'understand.pipeline_completed', %s, now() + interval '1 hour')",
            (self.campus, card, json.dumps({"degraded": False, "_actor": {
                "type": "ai_run", "ref": "understand.pipeline"}})))
        out = self._beat()
        print(f"\nahead of the clock: base {self._base(card)}, errors "
              f"{out['errors']}, chain {out['chain']}, ratified "
              f"{out['ratified']}", flush=True)
        self.assertNotEqual(self._base(card), base)

    # ── what releases a card is in the proof that closes it ──────────────
    def _a_confession_by_email(self):
        """A card that was wrong to one person. The confession went out by
        email, a named person ended it, the mail provider has not answered."""
        with self.admin.cursor() as cur:
            seed_approver_cur(cur, self.campus, "dean-rivera")
        card = self._card("active", "verified_resolved", "guiding")
        worker._seal(self.conn, tenant_id=self.campus, sign=None)
        [(event,)] = self._q("SELECT event_id::text FROM spine.events WHERE "
                             "card_id = %s ORDER BY seq LIMIT 1", card)
        issue_correction(
            self.conn, tenant_id=self.campus, card_id=card,
            corrects_event_id=event, reason="Fictional: the wrong exit.",
            actor_ref="dean-rivera",
            harmed_recipients=["fictional-b@example.edu"])
        worker._seal(self.conn, tenant_id=self.campus, sign=None)
        [(correction,)] = self._q(
            "SELECT event_id::text FROM spine.events WHERE card_id = %s AND "
            "literal = 'correction.issued'", card)
        person = "fictional-b-" + uuid.uuid4().hex[:8]
        [(release,)] = self._q("SELECT release_id FROM spine.graph_releases "
                               "WHERE tenant_id = %s", self.campus)
        [(member,)] = self._q(
            "INSERT INTO spine.memberships (tenant_id, member_ref, "
            "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
            "VALUES (%s, %s, 'space-fictional', 'residence', now() - interval "
            "'30 days', 'sis.housing', now(), now()) RETURNING "
            "membership_id::text", self.campus, person)
        [(snapshot,)] = self._q(
            "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
            "criteria_version, graph_release_ref, memberships_digest, "
            "threshold_versions, recipient_count, inclusion_traces, "
            "harm_correction) VALUES (%s, %s, 'criteria/v1', %s, %s, '{}', 1, "
            "%s, true) RETURNING snapshot_id::text", self.campus, card,
            release, b"\x00" * 32,
            json.dumps([{"reason_refs": [member], "high_need": False}]))
        self.admin.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, "
            "status) VALUES (%s, %s, 0, 'unserved')", (self.campus, card))
        [(approval,)] = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera',"
            " 'confession approved', '\\x00'::bytea, %s::jsonb) RETURNING "
            "approval_id", self.campus, card,
            json.dumps({"snapshot_id": snapshot}))
        [(notice,)] = self._q(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry, harm_correction, "
            "correction_event_id) VALUES (%s, %s, 0, 'notice_active', "
            "'ops-lead', %s, now() + interval '2 days', true, %s) RETURNING "
            "notice_id::text", self.campus, card, approval, correction)
        receipt = "fictional-" + uuid.uuid4().hex
        self.admin.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, state, receipt_ref) VALUES (%s, %s, %s, "
            "'email', 'dispatched', %s)",
            (self.campus, notice, person, receipt))
        resolve_notice(self.conn, tenant_id=self.campus, notice_id=notice,
                       actor_ref="dean-rivera", reason="incident cleared")
        return card, receipt

    def test_the_proof_has_the_event_that_released_the_card(self):
        """The closing step holds the card until the wronged person was
        reached, and reads that off the delivery row. The act that writes the
        row stages `delivery.state_changed`. Is it in the proof?"""
        without = []
        for stands in (False, True):
            self._new_campus()
            card, receipt = self._a_confession_by_email()
            before = self._beat()
            self.assertEqual(self._base(card), "active", before["terminal"])
            step, make, seen = (worker._terminal,
                                worker.verify_export_for_terminal_seal, [])

            def the_provider_answers():
                record_dlr(self.conn, tenant_id=self.campus,
                           provider_ref=receipt, status="delivered",
                           channel="email")

            def answered_after_the_fold(*args, **kwargs):
                if not stands:
                    the_provider_answers()
                return step(*args, **kwargs)

            def exported(*args, **kwargs):
                seen.append(self._q(
                    "SELECT count(*) FROM spine.events WHERE card_id = %s "
                    "AND literal = 'delivery.state_changed'", card)[0][0])
                return make(*args, **kwargs)

            if stands:
                self._broken()
                the_provider_answers()
                self._refuse(bad="42883")
            with mock.patch.multiple(
                    worker, _terminal=answered_after_the_fold,
                    verify_export_for_terminal_seal=exported):
                out = self._beat()
            base = self._base(card)
            print(f"\nchain stands {stands}: held before "
                  f"{before['terminal']['held']}; after the receipt: base "
                  f"{base}, held {out['terminal']['held']}; receipts in the "
                  f"export the seal names: {seen}", flush=True)
            if base == "resolved" and seen[-1:] != [1]:
                without.append(stands)
        self.assertEqual(without, [], "a card is closed on a receipt that is "
                                      "not in the proof the closing names")

    def test_the_wait_for_the_receipt_ends_and_the_proof_has_it(self):
        """Not the review's, added with the cure: a card that never closed
        would pass the case above."""
        for stands in (False, True):
            with self.subTest(chain_stands=stands):
                self._new_campus()
                card, receipt = self._a_confession_by_email()
                step, make, seen = (worker._terminal,
                                    worker.verify_export_for_terminal_seal, [])

                def the_provider_answers(*args, **kwargs):
                    record_dlr(self.conn, tenant_id=self.campus,
                               provider_ref=receipt, status="delivered",
                               channel="email")
                    return step(*args, **kwargs)

                def exported(*args, **kwargs):
                    seen.append(self._q(
                        "SELECT count(*) FROM spine.events WHERE card_id = %s "
                        "AND literal = 'delivery.state_changed'", card)[0][0])
                    return make(*args, **kwargs)

                with mock.patch.object(worker,
                                       "verify_export_for_terminal_seal",
                                       exported):
                    if stands:
                        self._broken()
                        self._refuse(bad="42883")
                    with mock.patch.object(worker, "_terminal",
                                           the_provider_answers):
                        waits = [self._beat()]  # answered after its fold
                    if stands:
                        waits.append(self._beat())
                    for out in waits:
                        self.assertEqual(
                            [(h["card_id"], h["layer"])
                             for h in out["terminal"]["held"]],
                            [(card, "unfolded")])
                    self.assertEqual((self._base(card), seen), ("active", []))
                    self._refuse()
                    self._beat()
                self.assertEqual((self._base(card), seen[-1:]),
                                 ("resolved", [1]))

for _name in dir(story.ACardWaitsForItsWholeStory):
    if _name.startswith("test_"):   # the change's own tests stay in their file
        setattr(TheCardThatWaits, _name, None)

if __name__ == "__main__":
    unittest.main()
