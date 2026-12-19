"""Live PG18 regression witnesses for issue #2654: a folded, chain-sealed human
`appeal.answered` event whose `created_at` sits ahead of `clock_timestamp()`
(via 0143 monotonic drag from an ahead-of-clock prior appeal event, or an NTP
backward clock step after folding) remains visible on `GET /r/{receipt}` /
`appeal.receipt()` / `appeal.contests()` and keeps escalations closed across
`read_stale_tasks`, `sweep_appeal_clocks`, and `paging.sweep_pages`, while
forged `folded = true` rows without `spine.events` backing, `'infinity'`
timestamps, quarantined rows, and unfolded future rows remain strictly rejected.

Every identity, campus, seat, and endpoint here is fictional.
"""
from __future__ import annotations

import hashlib
import json
import unittest

import psycopg

from packages.spine import appeal, escalation
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util
from packages.spine.tests import test_appeal_clock as clock

T1 = clock.T1


class Escalation2654FoldedAheadOfClockLive(clock._Walks):
    """Live PG18 regression witnesses for #2654."""

    _app_login = clock.AppealClock._app_login

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        clock._open_campus(cls)

    def _insert_chain_event(self, *, card_id, actor_ref, payload):
        """Insert a sealed human `appeal.answered` row directly into
        `spine.events` (valid hash chain head) for adversarial probes."""
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.chain_state (tenant_id) VALUES (%s) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T1,),
            )
            cur.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s FOR UPDATE",
                (T1,),
            )
            head_seq, head_hash = cur.fetchone()
            prev = bytes(head_hash) if head_hash is not None else b""
            seq = head_seq + 1
            canonical = json.dumps(
                {
                    "tenant_id": T1,
                    "seq": seq,
                    "card_id": str(card_id) if card_id else None,
                    "literal": "appeal.answered",
                    "actor": {"type": "human", "ref": actor_ref},
                    "payload": payload,
                },
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=True,
            ).encode()
            row_hash = hashlib.sha256(prev + canonical).digest()
            cur.execute(
                "INSERT INTO spine.events (event_id, tenant_id, seq, card_id, "
                "literal, actor_type, actor_ref, payload, canonical_bytes, "
                "prev_hash, row_hash) VALUES (gen_random_uuid(), %s, %s, %s, "
                "'appeal.answered', 'human', %s, %s::jsonb, %s, %s, %s)",
                (
                    T1,
                    seq,
                    card_id,
                    actor_ref,
                    json.dumps(payload),
                    canonical,
                    prev if prev else None,
                    row_hash,
                ),
            )
            cur.execute(
                "UPDATE spine.chain_state SET head_seq = %s, head_hash = %s "
                "WHERE tenant_id = %s",
                (seq, row_hash, T1),
            )

    def test_0143_clamped_folded_answer_visible_on_receipt_and_not_falsely_escalated(self):  # noqa: E501
        """Primary #2654 witness (anchored + un-anchored): a human answer
        dragged ahead of the clock by 0143 (`+1 hour`), folded onto immutable
        `spine.events`, and then read when `clock_timestamp()` is ~1 hour
        behind `_ans.created_at` MUST stay visible on `GET /r/{receipt}`,
        `appeal.contests()`, and `appeal.receipt()`, stay closed in
        `GET /api/console/stale`, and NOT be escalated by
        `sweep_appeal_clocks()` or paged by `worker.beat()`."""
        self.addCleanup(db_util.reset_clock, self.conn)

        # (1) Anchored appeal on a report (drives `appeal.contests` + `/r/{receipt}`
        #     + `sweep_appeal_clocks` + `read_stale_tasks` + `paging.sweep_pages`)
        mine = self._report("2654-clamped-folded")
        contest = self._contest(
            mine, "Fictionally, my appeal was answered after a clock skew."
        )
        appeal_id = contest["appeal_id"]
        self._q(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'report.stale_escalated', "
            "%s::jsonb, now() + interval '1 hour')",
            T1,
            mine["card_id"],
            json.dumps(
                {
                    "kind": "appeal_unanswered",
                    "appeal_id": appeal_id,
                    "clock_minutes": 60,
                    "clock_version": "fictional",
                    "routed_to": clock.ONCALL,
                    "_actor": {"type": "system_job", "ref": "escalation.sweep"},
                }
            ),
        )
        r = self._answer(appeal_id, outcome="covered")
        self.assertEqual(r.status_code, 200, r.text)

        # (2) Un-anchored appeal (drives `appeal.receipt()` directly)
        unanchored = self._unanchored(
            "unanchored-2654@example.edu",
            "Fictionally, nobody warned Loop Hall Annex.",
            where="Loop Hall Annex",
            when="today",
        )
        unanchored_id = unanchored["appeal_id"]
        [(unanchored_card,)] = self._q(
            "SELECT card_id::text FROM spine.appeals "
            "WHERE tenant_id = %s AND appeal_id = %s",
            T1,
            unanchored_id,
        )
        self._q(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'report.stale_escalated', "
            "%s::jsonb, now() + interval '1 hour')",
            T1,
            unanchored_card,
            json.dumps(
                {
                    "kind": "appeal_unanswered",
                    "appeal_id": unanchored_id,
                    "clock_minutes": 60,
                    "clock_version": "fictional",
                    "routed_to": clock.ONCALL,
                    "_actor": {"type": "system_job", "ref": "escalation.sweep"},
                }
            ),
        )
        r_un = self._answer(unanchored_id, outcome="covered")
        self.assertEqual(r_un.status_code, 200, r_un.text)

        # Advance DB clock +2 hours so fold_staging seals both 0143-clamped
        # answers onto immutable `spine.events`, then reset clock back to real
        # time so `_ans.created_at > clock_timestamp()` by ~1 hour.
        db_util.step_clock(7200, self.conn)
        folded = fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(folded["quarantined"], 0, folded)
        db_util.reset_clock(self.conn)

        # Confirm both rows are genuinely folded, chain-sealed, AND ahead of
        # `clock_timestamp()` on the real DB clock.
        for aid in (appeal_id, unanchored_id):
            [(is_folded, is_ahead)] = self._q(
                "SELECT folded, created_at > clock_timestamp() "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'appeal.answered' "
                "AND payload->>'appeal_id' = %s",
                T1,
                aid,
            )
            self.assertTrue(is_folded, f"{aid}: expected folded=true")
            self.assertTrue(
                is_ahead,
                f"{aid}: expected created_at > clock_timestamp() after clock reset",
            )
            [(ev_count,)] = self._q(
                "SELECT count(*) FROM spine.events "
                "WHERE tenant_id = %s AND literal = 'appeal.answered' "
                "AND payload->>'appeal_id' = %s",
                T1,
                aid,
            )
            self.assertEqual(ev_count, 1, f"{aid}: expected sealed spine.events row")

        # Age both clocks past their threshold; sweep_appeal_clocks must NOT
        # falsely escalate either answered appeal.
        self._age(appeal_id)
        self._age(unanchored_id)
        sweep = escalation.sweep_appeal_clocks(self.conn, tenant_id=T1)
        self.assertEqual(sweep["escalated"], 0, sweep)

        wire = clock.FakeWire()
        beat = self._beat(wire)
        self.assertEqual(beat["errors"], {}, beat)
        self.assertEqual(self._mine(appeal_id), [])
        self.assertEqual(self._mine(unanchored_id), [])
        self.assertEqual(self._pages(appeal_id), [])
        self.assertEqual(self._pages(unanchored_id), [])

        # Both receipt surfaces (`appeal.contests` via `/r/{receipt}` and
        # `appeal.receipt()` directly + via `/r/{receipt}`) MUST show the
        # committed human answer.
        anchored_page = self._her_page(mine["receipt"])
        self.assertIn("Answered: you were covered.", anchored_page)

        unanchored_page = self._her_page(unanchored["receipt"])
        self.assertIn("Answered: you were covered.", unanchored_page)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            said = appeal.receipt(cur, tenant_id=T1, appeal_id=unanchored_id)
        self.assertIsNotNone(said)
        self.assertIn("Answered: you were covered.", said)

    def test_folded_answer_survives_ntp_clock_step_back_without_reopening_or_paging(self):  # noqa: E501
        """An already-folded normal human answer on an escalated appeal must
        stay closed on `GET /api/console/stale`, visible on `GET /r/{receipt}`,
        and never re-page after an NTP backward clock step (`-10 minutes`)."""
        self.addCleanup(db_util.reset_clock, self.conn)

        mine, contest, _ = self._escalated("2654-ntp-step-back")
        appeal_id = contest["appeal_id"]
        pages_before = list(self._pages(appeal_id))

        r = self._answer(appeal_id, outcome="covered")
        self.assertEqual(r.status_code, 200, r.text)
        beat1 = self._beat()
        self.assertEqual(beat1["errors"], {}, beat1)
        self.assertEqual(self._mine(appeal_id), [])

        # Step DB clock backward 10 minutes (NTP step-back).
        db_util.step_clock(-600, self.conn)
        [(is_folded, is_ahead)] = self._q(
            "SELECT folded, created_at > clock_timestamp() "
            "FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'appeal.answered' "
            "AND payload->>'appeal_id' = %s",
            T1,
            appeal_id,
        )
        self.assertTrue(is_folded)
        self.assertTrue(is_ahead)

        # Escalation stays closed, receipt still shows answer, after-hours beat
        # writes ZERO new pages.
        self.assertEqual(self._mine(appeal_id), [])
        page = self._her_page(mine["receipt"])
        self.assertIn("Answered: you were covered.", page)
        wire = clock.FakeWire()
        beat2 = self._beat(wire)
        self.assertEqual(beat2["errors"], {}, beat2)
        self.assertEqual(self._pages(appeal_id), pages_before)

    def test_forged_folded_without_chain_or_infinity_or_unfolded_future_still_rejected(self):  # noqa: E501
        """Security invariants under #2654:
        (a) a staged future-dated row flipped `folded = true` by `spine_app`
            without a matching `spine.events` row (0131 ceiling) is STILL
            rejected on both read predicates;
        (b) a quarantined `folded = true` row is STILL rejected even with a
            matching `spine.events` row;
        (c) an `'infinity'` `created_at` row is STILL rejected even if
            `folded = true` and backed by `spine.events`;
        (d) an unfolded standalone future-dated row remains refused by 0153
            and rejected on read."""
        app = self._app_login()

        # (a) 0143-dragged answer flipped `folded = true` WITHOUT folding into
        #     `spine.events` -> must STILL stay open and hide answer on receipt.
        mine_a, contest_a, _ = self._escalated("2654-forged-folded-no-chain")
        aid_a = contest_a["appeal_id"]
        self._q(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'report.stale_escalated', "
            "%s::jsonb, now() + interval '1 hour')",
            T1,
            mine_a["card_id"],
            json.dumps(
                {
                    "kind": "appeal_unanswered",
                    "appeal_id": aid_a,
                    "clock_minutes": 60,
                    "clock_version": "fictional",
                    "routed_to": clock.ONCALL,
                    "_actor": {"type": "system_job", "ref": "escalation.sweep"},
                }
            ),
        )
        r_a = self._answer(aid_a, outcome="covered")
        self.assertEqual(r_a.status_code, 200, r_a.text)
        # Flip folded=true without sealing into spine.events (0131 ceiling)
        app.execute(
            "UPDATE spine.event_staging SET folded = true "
            "WHERE tenant_id = %s AND literal = 'appeal.answered' "
            "AND payload->>'appeal_id' = %s AND NOT folded",
            (T1, aid_a),
        )
        self.assertEqual(len(self._mine(aid_a)), 1)
        page_a = self._her_page(mine_a["receipt"])
        self.assertNotIn("Answered:", page_a)

        # (b) Quarantined `folded = true` answer stays rejected even when a
        #     matching `spine.events` row exists.
        mine_b, contest_b, _ = self._escalated("2654-quarantined-folded")
        aid_b = contest_b["appeal_id"]
        r_b = self._answer(aid_b, outcome="covered")
        self.assertEqual(r_b.status_code, 200, r_b.text)
        self.assertEqual(self._beat()["errors"], {})
        [(sid_b,)] = self._q(
            "SELECT staging_id::text FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'appeal.answered' "
            "AND payload->>'appeal_id' = %s",
            T1,
            aid_b,
        )
        self._q(
            "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
            "VALUES (%s, %s::jsonb, %s)",
            T1,
            json.dumps({"staging_id": sid_b}),
            "Fictional: quarantined folded witness.",
        )
        self.assertEqual(len(self._mine(aid_b)), 1)
        page_b = self._her_page(mine_b["receipt"])
        self.assertNotIn("Answered:", page_b)

        # (c) Folded row with `created_at = 'infinity'` + chain event is STILL
        #     rejected by `isfinite(_ans.created_at)` on both predicates.
        mine_c, contest_c, _ = self._escalated("2654-folded-infinity")
        aid_c = contest_c["appeal_id"]
        payload_c = {
            "appeal_id": aid_c,
            "outcome": "covered",
            "reason": "Fictional: infinite timestamp probe.",
            "_actor": {"type": "human", "ref": clock.ONCALL},
        }
        self._insert_chain_event(
            card_id=mine_c["card_id"],
            actor_ref=clock.ONCALL,
            payload={
                "appeal_id": aid_c,
                "outcome": "covered",
                "reason": "Fictional: infinite timestamp probe.",
            },
        )
        self._q(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, folded, created_at) VALUES (%s, %s, 'appeal.answered', "
            "%s::jsonb, true, 'infinity')",
            T1,
            mine_c["card_id"],
            json.dumps(payload_c),
        )
        # Verify BOTH predicates evaluate False on the infinity staging row
        # (even when all appeal columns match via a CTE), and flip to True once
        # a finite ahead-of-clock folded row is present — proving `isfinite()`
        # is what rejects `'infinity'`.
        probe_sql = (
            "WITH a AS ("
            "  SELECT a0.tenant_id, a0.appeal_id, a0.card_id, "
            "         'answered'::text AS state, "
            "         'covered'::text AS answer_class, "
            "         %s::text AS answered_by "
            "  FROM spine.appeals a0 "
            "  WHERE a0.tenant_id = %s AND a0.appeal_id = %s"
            ") "
            "SELECT "
            "  EXISTS (SELECT 1 FROM a JOIN spine.event_staging _ans ON "
            + escalation._sealed_answer_row_sql("a", "_ans")
            + "), "
            "  EXISTS (SELECT 1 FROM a WHERE "
            + escalation.sealed_appeal_answer_sql("a")
            + ")"
        )
        [(row_inf, appeal_inf)] = self._q(probe_sql, clock.ONCALL, T1, aid_c)
        self.assertFalse(row_inf)
        self.assertFalse(appeal_inf)

        self._q(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, folded, created_at) VALUES (%s, %s, 'appeal.answered', "
            "%s::jsonb, true, clock_timestamp() + interval '1 hour')",
            T1,
            mine_c["card_id"],
            json.dumps(payload_c),
        )
        [(row_fin, appeal_fin)] = self._q(probe_sql, clock.ONCALL, T1, aid_c)
        self.assertTrue(row_fin)
        self.assertTrue(appeal_fin)

        # (d) Standalone forged unfolded future-dated answer is still refused
        #     by 0153 AND rejected by both read predicates.
        mine_d, contest_d, _ = self._escalated("2654-standalone-future")
        aid_d = contest_d["appeal_id"]
        app.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'appeal.answered', "
            "%s::jsonb, clock_timestamp() + interval '5 minutes')",
            (
                T1,
                mine_d["card_id"],
                json.dumps(
                    {
                        "appeal_id": aid_d,
                        "outcome": "covered",
                        "reason": "Fictional: forged standalone future answer.",
                        "_actor": {"type": "human", "ref": clock.ONCALL},
                    }
                ),
            ),
        )
        with self.assertRaises(psycopg.errors.CheckViolation) as ref:
            app.execute(
                "UPDATE spine.appeals SET state = 'answered', "
                "answer_class = 'covered', answered_by = %s "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (clock.ONCALL, T1, aid_d),
            )
        self.assertIn("appeal_answered_requires_sealed_event", str(ref.exception))
        self.assertEqual(len(self._mine(aid_d)), 1)
        self.assertNotIn("Answered:", self._her_page(mine_d["receipt"]))


if __name__ == "__main__":
    unittest.main()
