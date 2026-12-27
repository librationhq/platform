"""ATTACK, round 2, second part: what a card no longer waits for.

Closing waits for every event of a card but twenty-one kinds, routing only for
the words on its claims. What is left out is missing from the proof that the
closing names. These cases print, kind by kind, what the proof and the card's
page say while such an event waits, and whether it reaches a proof that a
person can check. Fictional data only.
"""
import json
import unittest
import uuid
from unittest import mock

from packages.spine import worker
from packages.spine.console.ledger import read_ledger
from packages.spine.notify.correction import issue_correction
from packages.spine.notify.lifecycle import resolve_notice
from packages.spine.notify.send import record_dlr
from packages.spine.proof.export import (export_card, parse_export_bytes,
                                         serialize_export_bytes)
from packages.spine.proof.verify import verify_export
from packages.spine.tests import test_a_card_waits_attack_r2 as r2
from packages.spine.tests import test_a_card_waits_for_its_whole_story as story
from packages.spine.tests._approver_seed import seed_approver_cur
from packages.spine.triage.ratify import dispose_not_campus

LEFT_OUT = """access.audience_viewed access.export_generated access.member_view
    assign.stale_escalated delivery.endpoint_suppressed delivery.page_fetched
    delivery.release_refused delivery.resent_on_ambiguity
    delivery.state_changed notice.stale_escalated page.acknowledged
    page.delivery_attempted page.manual_fallback_recorded page.sent
    page.stale_escalated report.stale_escalated retention.clock_paused
    retention.clock_resumed retention.hold_lifted retention.hold_placed
    retention.shredded""".split()


class WhatACardNoLongerWaitsFor(r2.TheCardThatWaits):
    def _in_chain(self, card, literal):
        return self._q("SELECT count(*) FROM spine.events WHERE card_id = %s "
                       "AND literal = %s", card, literal)[0][0]

    def _proof(self, card):
        """The proof a person downloads now: is it valid, what does it name?"""
        export = parse_export_bytes(serialize_export_bytes(export_card(
            self.admin, tenant_id=self.campus, card_id=card)))
        verdict = verify_export(export, trusted_ca_pem=self.ca)
        if not verdict.ok:
            print("REFUSED:", verdict.failed_layer, verdict.detail[:300],
                  flush=True)
        return verdict.ok, [
            (e["literal"], (e["payload"] or {}).get("to"))
            for e in export["events"] if str(e["card_id"]) == card]

    # ── 1. the list, kind by kind ────────────────────────────────────────
    def test_every_kind_left_out_reaches_a_proof_a_person_can_check(self):
        lost = []
        for stands in (False, True):
            self._new_campus()
            cards = {k: self._served("resolved_pending_proof",
                                     "verified_resolved") for k in LEFT_OUT}
            worker._seal(self.conn, tenant_id=self.campus, sign=self.sign,
                         trusted_ca_pem=self.ca)
            step, make, at = (worker._terminal,
                              worker.verify_export_for_terminal_seal, {})

            def they_come():
                for kind, card in cards.items():
                    self._stage(card, kind, _actor=story.HUMAN)

            def terminal_(*args, **kwargs):
                if not stands:
                    they_come()
                return step(*args, **kwargs)

            def exported(*args, **kwargs):
                at.update({k: self._in_chain(c, k) for k, c in cards.items()})
                return make(*args, **kwargs)

            if stands:
                self._broken()
                they_come()
                self._refuse(bad="57014")
            with mock.patch.multiple(worker, _terminal=terminal_,
                                     verify_export_for_terminal_seal=exported):
                out = self._beat()
            closed = {k: self._base(c) for k, c in cards.items()}
            self._refuse()
            self._beat()
            for kind, card in cards.items():
                valid, named = self._proof(card)
                page = [e.literal for e in read_ledger(
                    self.admin, tenant_id=self.campus, card_id=card).entries]
                later = kind in [n for n, _ in named]
                print(f"stands {stands} {kind}: {closed[kind]}, in the proof "
                      f"of the closing {at.get(kind)}, one pass later: valid "
                      f"{valid}, in it {later}, on the card's page "
                      f"{kind in page}", flush=True)
                if closed[kind] != "resolved" or not (
                        valid and later and kind in page):
                    lost.append((stands, kind))
            print(f"errors {out['errors']}", flush=True)
        self.assertEqual(lost, [])

    # ── 2. a person was NOT reached ──────────────────────────────────────
    def _an_ordinary_email(self):
        """A warning by email to one person, accepted by the mail server, the
        notice ended by a name, everything sealed. The mail bounces later."""
        with self.admin.cursor() as cur:
            seed_approver_cur(cur, self.campus, "dean-rivera")
        card = self._card("active", "verified_resolved", "guiding")
        person = "fictional-c-" + uuid.uuid4().hex[:8]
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
            "threshold_versions, recipient_count, inclusion_traces) VALUES "
            "(%s, %s, 'criteria/v1', %s, %s, '{}', 1, %s) RETURNING "
            "snapshot_id::text", self.campus, card, release, b"\x00" * 32,
            json.dumps([{"reason_refs": [member], "high_need": False}]))
        self.admin.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, "
            "status) VALUES (%s, %s, 0, 'unserved')", (self.campus, card))
        [(approval,)] = self._q(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact) VALUES (%s, %s, 'dean-rivera',"
            " 'approved', '\\x00'::bytea, %s::jsonb) RETURNING approval_id",
            self.campus, card, json.dumps({"snapshot_id": snapshot}))
        [(notice,)] = self._q(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref, approval_id, expiry) VALUES (%s, %s, 0, "
            "'notice_active', 'ops-lead', %s, now() + interval '2 days') "
            "RETURNING notice_id::text", self.campus, card, approval)
        receipt = "fictional-" + uuid.uuid4().hex
        self.admin.execute(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, state, receipt_ref) VALUES (%s, %s, %s, "
            "'email', 'dispatched', %s)",
            (self.campus, notice, person, receipt))
        self._answer(receipt, "delivered")
        return card, notice, receipt

    def _answer(self, receipt, word):
        record_dlr(self.conn, tenant_id=self.campus, provider_ref=receipt,
                   status=word, channel="email")

    def test_a_bounce_is_not_hidden_by_the_closing(self):
        for when in ("before the pass, the chain stands",
                     "inside the pass, after the fold"):
            self._new_campus()
            card, notice, receipt = self._an_ordinary_email()
            resolve_notice(self.conn, tenant_id=self.campus, notice_id=notice,
                           actor_ref="dean-rivera", reason="over")
            worker._seal(self.conn, tenant_id=self.campus, sign=self.sign,
                         trusted_ca_pem=self.ca)
            step = worker._terminal

            def terminal_(*args, **kwargs):
                if when.startswith("inside"):
                    self._answer(receipt, "failed")
                return step(*args, **kwargs)

            if when.startswith("before"):
                self._broken()
                self._answer(receipt, "failed")
                self._refuse(bad="42883")
            with mock.patch.object(worker, "_terminal", terminal_):
                out = self._beat()
            base = self._base(card)
            row = self._q("SELECT state FROM spine.delivery_projections WHERE "
                          "notice_id = %s", notice)
            try:
                now = self._proof(card)
            except ValueError as exc:
                now = repr(exc)
            tasks = self._q("SELECT reason, resolved_at IS NULL FROM "
                            "spine.restore_reach_tasks WHERE notice_id = %s",
                            notice)
            self._refuse()
            for _ in range(2):
                self._beat()
            print(f"\n{when}: base {base}, held {out['terminal']['held']}, "
                  f"delivery {row}, last inch {tasks}\n  proof now {now}\n  "
                  f"two passes later {self._base(card)}, proof "
                  f"{self._proof(card)}, last inch "
                  + str(self._q("SELECT reason, resolved_at IS NULL FROM "
                                "spine.restore_reach_tasks WHERE notice_id = "
                                "%s", notice)), flush=True)
            self.assertIn(("delivery.state_changed", "failed"),
                          self._proof(card)[1])

    # ── 3. routing on half a story ───────────────────────────────────────
    def test_what_waits_beside_a_confirmed_card_when_it_is_routed(self):
        """The ratification is in the chain, the chain stands, and then: a
        report that speaks of danger, a correction of the ratification, a
        named person who says that it is not ours."""
        seen = {}
        for what in ("distress", "correction", "not ours", "returned"):
            self._new_campus()
            with self.admin.cursor() as cur:
                seed_approver_cur(cur, self.campus, "dean-rivera")
            card = self._ratified()
            worker._seal(self.conn, tenant_id=self.campus, sign=None)
            self._broken()
            real, done = worker._ratified_claims, []

            def between(*args, **kwargs):
                claims = real(*args, **kwargs)
                if not done:
                    done.append(1)
                    self._happens(what, card)
                return claims

            self._refuse(bad="57014")
            with mock.patch.object(worker, "_ratified_claims", between):
                out = self._beat()
            route = self._q(
                "SELECT literal, payload->>'urgency', payload->>"
                "'intake_distress' FROM spine.event_staging WHERE card_id = "
                "%s AND literal LIKE 'route.%%'", card)
            waits = [w for (w,) in self._q(
                "SELECT literal FROM spine.event_staging WHERE card_id = %s "
                "AND NOT folded ORDER BY staging_seq", card)]
            seen[what] = (self._base(card), bool(route))
            print(f"\n{what}: base {self._base(card)}, route {route}, waits "
                  f"{waits}, ratified {out['ratified']}, errors "
                  f"{out['errors']}", flush=True)
        self.assertEqual(seen["not ours"], ("closed_not_campus", False))
        self.assertTrue(seen["distress"][1])
        self.assertFalse(seen["returned"][1], "routed on a word that is "
                                              "disowned")

    def _happens(self, what, card):
        if what == "distress":
            self._q("INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, reporter_ref, verification_tier, "
                    "shield_level, content_text, provenance, intake_priority)"
                    " VALUES (%s, %s, 'member_web', 'fictional.d@example.edu',"
                    " 'unverified', 'default', 'fictional danger', '{}', "
                    "'tripwire_lexicon') RETURNING report_id",
                    self.campus, card)
            self._stage(card, "report.received", _actor=story.HUMAN)
        elif what == "correction":
            [(event,)] = self._q(
                "SELECT event_id::text FROM spine.events WHERE card_id = %s "
                "AND literal = 'claim.ratified'", card)
            issue_correction(
                self.conn, tenant_id=self.campus, card_id=card,
                corrects_event_id=event, reason="Fictional: the wrong door.",
                actor_ref="dean-rivera")
        elif what == "not ours":
            dispose_not_campus(self.conn, tenant_id=self.campus, card_id=card,
                               actor_ref="dean-rivera",
                               reason="Fictional: the city's street.")
        else:
            self._stage(card, "card.reterminalized", _actor=story.HUMAN,
                        verdict_error=True)

for _name in dir(r2.TheCardThatWaits):
    if _name.startswith("test_") and _name not in WhatACardNoLongerWaitsFor.__dict__:
        setattr(WhatACardNoLongerWaitsFor, _name, None)

if __name__ == "__main__":
    unittest.main()
