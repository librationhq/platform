"""Live-database regression witnesses for issue #696: an appeal is answered
only together with its sealed `appeal.answered` act by a named human seat.

Drives every bypass vector as `spine_app` (the application's own non-superuser
role) through the public entries (`POST /api/reports`, `worker.beat`,
`GET /api/console/stale`, `GET /r/{receipt}`, `POST /api/console/appeals/{id}/
answer`):
  - D1: bare row write (`UPDATE spine.appeals SET state = 'answered', ...` or
    `INSERT ... state = 'answered'`) is REFUSED AT THE SCHEMA LAYER by 0153
    (`appeal_answered_requires_sealed_event`, ENABLE ALWAYS including replica
    mode), leaving the appeal un-zombied so it still escalates, lists, pages,
    keeps her receipt honest, AND can still be lawfully answered via `/answer`;
  - D2 & D5: forged, non-due, non-foldable, or mismatched `event_staging` /
    `spine.events` rows (wrong literal, wrong card, wrong appeal_id,
    mismatched outcome, system_job actor, mismatched actor ref, unknown
    operator, invisible or non-string reason, record_expired omitting policy,
    quarantined staging row, folded without chain event, future `created_at`
    / `'infinity'`, poison `_actor` extra key, card-less missing `scope`, and
    folded `spine.events` missing/mismatched `policy` or mismatched `reason`)
    are refused by 0153 at write time;
  - Defense-in-depth: even if a staged answer is subsequently hidden via
    0131's `folded = true` ceiling (or paired with a tampered `spine.events`
    row), `sealed_appeal_answer_sql` and `_RECEIPT_HOLDER_SQL` keep her
    escalation open, report `UNHELD` for an inactive holder, and withhold any
    unverified answer from her receipt page;
  - D4: non-canonical UUID `appeal_id` (uppercase / braced) passed to
    `appeal.answer_appeal` and `appeal.take_over_appeal` canonicalizes cleanly
    so 0153 admits it, escalation closes, `fold_staging` seals it, and her
    receipt renders the answer;
  - Two-sided positive proof: a legitimate seat answer through
    `/api/console/appeals/{id}/answer` stages `appeal.answered` before
    updating `spine.appeals`, closes her escalation cleanly (including under
    concurrent `paging._page` and after `fold_staging`), and renders her
    answer on her receipt page.

Every identity, campus, seat and endpoint here is fictional.
"""
from __future__ import annotations

import hashlib
import json
import threading
import unittest
import uuid

import psycopg

from packages.spine import appeal, escalation, paging
from packages.spine.tests import db_util
from packages.spine.tests import test_appeal_clock as clock

T1 = clock.T1


class AppealSealedAnswerLive(clock._Walks):
    """Live PG18 regression witnesses for #696."""

    _app_login = clock.AppealClock._app_login

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        clock._open_campus(cls)

    def _insert_chain_event(self, *, card_id, actor_ref, payload):
        """Insert a sealed human `appeal.answered` row directly into
        `spine.events` (valid hash chain head) for D5 chain-binding probes."""
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.chain_state (tenant_id) VALUES (%s) "
                "ON CONFLICT (tenant_id) DO NOTHING", (T1,))
            cur.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s FOR UPDATE", (T1,))
            head_seq, head_hash = cur.fetchone()
            prev = bytes(head_hash) if head_hash is not None else b""
            seq = head_seq + 1
            canonical = json.dumps({
                "tenant_id": T1, "seq": seq,
                "card_id": str(card_id) if card_id else None,
                "literal": "appeal.answered",
                "actor": {"type": "human", "ref": actor_ref},
                "payload": payload,
            }, sort_keys=True, separators=(",", ":"),
                ensure_ascii=True).encode()
            row_hash = hashlib.sha256(prev + canonical).digest()
            cur.execute(
                "INSERT INTO spine.events (event_id, tenant_id, seq, card_id, "
                "literal, actor_type, actor_ref, payload, canonical_bytes, "
                "prev_hash, row_hash) VALUES (gen_random_uuid(), %s, %s, %s, "
                "'appeal.answered', 'human', %s, %s::jsonb, %s, %s, %s)",
                (T1, seq, card_id, actor_ref, json.dumps(payload), canonical,
                 prev if prev else None, row_hash))
            cur.execute(
                "UPDATE spine.chain_state SET head_seq = %s, head_hash = %s "
                "WHERE tenant_id = %s", (seq, row_hash, T1))

    def test_forged_row_write_before_clock_expiry_refused_by_schema_and_still_answerable(self):  # noqa: E501
        """D1: A bare row write (`UPDATE` or `INSERT`) by `spine_app` BEFORE
        the appeal's clock expires is refused by 0153's schema trigger rather
        than trapping the appeal as a zombie; the appeal stays `routed`, still
        escalates, lists, pages, keeps her receipt honest, and can still be
        lawfully answered via `/api/console/appeals/{id}/answer`."""
        app = self._app_login()
        mine = self._report("forged-pre-clock")
        contest = self._contest(
            mine, "Fictionally, nobody answered my pre-clock contest.")
        appeal_id = contest["appeal_id"]

        with self.assertRaises(psycopg.errors.CheckViolation) as refused:
            app.execute(
                "UPDATE spine.appeals SET state = 'answered', "
                "answer_class = 'covered', answered_by = %s "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (clock.ONCALL, T1, appeal_id))
        self.assertIn("appeal_answered_requires_sealed_event",
                      str(refused.exception))

        # Direct INSERT with state='answered' is also refused by 0153.
        with self.assertRaises(psycopg.errors.CheckViolation) as ins_refused:
            app.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
                "concerns, state, routed_to, answer_class, answered_by) "
                "VALUES (%s, %s, 'fictional-ins@example.edu', "
                "'{\"uncovered_claim\": {}}'::jsonb, 'answered', %s, "
                "'covered', %s)",
                (T1, mine["card_id"], clock.ONCALL, clock.ONCALL))
        self.assertIn("appeal_answered_requires_sealed_event",
                      str(ins_refused.exception))

        # Row was NOT zombie-locked: state is still routed, clock still runs.
        [(state,)] = self._q(
            "SELECT state FROM spine.appeals "
            "WHERE tenant_id = %s AND appeal_id = %s", T1, appeal_id)
        self.assertEqual(state, "routed")
        self._age(appeal_id)
        wire = clock.FakeWire()
        out = self._beat(wire)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(len(self._mine(appeal_id)), 1)
        self.assertEqual(len(self._seals(appeal_id)), 1)
        self.assertEqual(len(self._pages(appeal_id)), 1)
        page = self._her_page(mine["receipt"])
        self.assertIn(appeal.HELD, page)
        self.assertNotIn("Answered:", page)

        # Because 0153 prevented the zombie write, `/answer` still succeeds!
        r = self._answer(appeal_id, outcome="covered")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._mine(appeal_id), [])

    def test_forged_row_write_in_daylight_refused_by_schema_and_still_pages_at_night(self):  # noqa: E501
        """D1: A bare row write by `spine_app` after daylight escalation is
        refused by 0153, so the appeal stays listed, gets paged at night, and
        remains lawfully answerable."""
        app = self._app_login()
        daylight = lambda _now: "business_hours"  # noqa: E731
        mine = self._report("forged-daylight")
        contest = self._contest(
            mine, "Fictionally, escalated in daylight and forged before night.")
        appeal_id = contest["appeal_id"]
        self._age(appeal_id)
        self.assertEqual(self._beat(window=daylight)["errors"], {})
        self.assertEqual(len(self._mine(appeal_id)), 1)
        self.assertEqual(self._pages(appeal_id), [])

        with self.assertRaises(psycopg.errors.CheckViolation) as refused:
            app.execute(
                "UPDATE spine.appeals SET state = 'answered', "
                "answer_class = 'covered', answered_by = %s "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (clock.ONCALL, T1, appeal_id))
        self.assertIn("appeal_answered_requires_sealed_event",
                      str(refused.exception))

        wire = clock.FakeWire()
        out = self._beat(wire)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(len(self._mine(appeal_id)), 1)
        self.assertEqual(len(self._pages(appeal_id)), 1)

    def test_replica_mode_does_not_bypass_0153_trigger(self):
        """D1: `ENABLE ALWAYS` keeps 0153 active even under
        `session_replication_role = replica`."""
        mine, contest, _ = self._escalated("forged-replica-mode")
        appeal_id = contest["appeal_id"]
        with psycopg.connect(db_util.DSN) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.tenant_id', %s, true)", (T1,))
                cur.execute("SET LOCAL session_replication_role = replica")
                with self.assertRaises(
                        psycopg.errors.CheckViolation) as refused:
                    cur.execute(
                        "UPDATE spine.appeals SET state = 'answered', "
                        "answer_class = 'covered', answered_by = %s "
                        "WHERE tenant_id = %s AND appeal_id = %s",
                        (clock.ONCALL, T1, appeal_id))
                self.assertIn("appeal_answered_requires_sealed_event",
                              str(refused.exception))
            conn.rollback()

    def test_bogus_or_mismatched_staged_events_are_refused_by_0153(self):
        """D1/D2/D5: Forged, non-due, non-foldable, or mismatched
        `event_staging` / `spine.events` rows are refused at the schema layer
        by 0153 and never close her escalation or forge her receipt."""
        app = self._app_login()
        other_card = self._report("forged-other-card")["card_id"]

        cases = (
            ("wrong_literal", "covered", clock.ONCALL, "appeal.routed",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: wrong literal.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, False, False, None),
            ("wrong_card", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: wrong card.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, other_card, None, False, False, None),
            ("wrong_appeal_id", "covered", clock.ONCALL, "appeal.answered",
             lambda _aid, _cid: {
                 "appeal_id": str(uuid.uuid4()), "outcome": "covered",
                 "reason": "Fictional: wrong appeal id.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, False, False, None),
            ("mismatched_outcome", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "should_have_been",
                 "reason": "Fictional: outcome disagrees with row.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, False, False, None),
            ("system_job_actor", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: machine actor.",
                 "_actor": {"type": "system_job", "ref": clock.ONCALL},
             }, None, None, False, False, None),
            ("poison_actor_extra_key", "covered", clock.ONCALL,
             "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: extra key in _actor poisons fold.",
                 "_actor": {"type": "human", "ref": clock.ONCALL, "extra": 1},
             }, None, None, False, False, None),
            ("mismatched_actor_ref", "covered", clock.ONCALL,
             "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: different actor ref.",
                 "_actor": {"type": "human", "ref": clock.SEAT},
             }, None, None, False, False, None),
            ("unknown_operator", "covered", "ghost-seat", "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: not a seat in spine.operators.",
                 "_actor": {"type": "human", "ref": "ghost-seat"},
             }, None, None, False, False, None),
            ("invisible_reason", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "\u200b",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, False, False, None),
            ("non_string_reason", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": ["not-a-string"],
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, False, False, None),
            ("record_expired_without_policy", "record_expired", clock.ONCALL,
             "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "record_expired",
                 "reason": "Fictional: missing retention policy.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, False, False, None),
            ("future_created_at_infinity", "covered", clock.ONCALL,
             "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: infinite created_at never folds.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, "infinity", False, False, None),
            ("future_created_at_ahead", "covered", clock.ONCALL,
             "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: far-future created_at not due.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, "future_ten_minutes", False, False, None),
            ("quarantined_answer", "covered", clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: quarantined by fold.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, True, False, None),
            ("folded_without_chain_event", "covered", clock.ONCALL,
             "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: marked folded without chain event.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, False, True, None),
            ("folded_chain_mismatched_reason", "covered", clock.ONCALL,
             "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: staged reason A.",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, False, True,
             lambda aid: {
                 "appeal_id": aid, "outcome": "covered",
                 "reason": "Fictional: different chain reason B.",
             }),
            ("folded_record_expired_chain_missing_policy", "record_expired",
             clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "record_expired",
                 "reason": "Fictional: expired under policy.",
                 "policy": "90-day-retention",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, False, True,
             lambda aid: {
                 "appeal_id": aid, "outcome": "record_expired",
                 "reason": "Fictional: expired under policy.",
             }),
            ("folded_record_expired_chain_mismatched_policy", "record_expired",
             clock.ONCALL, "appeal.answered",
             lambda aid, _cid: {
                 "appeal_id": aid, "outcome": "record_expired",
                 "reason": "Fictional: expired under policy.",
                 "policy": "90-day-retention",
                 "_actor": {"type": "human", "ref": clock.ONCALL},
             }, None, None, False, True,
             lambda aid: {
                 "appeal_id": aid, "outcome": "record_expired",
                 "reason": "Fictional: expired under policy.",
                 "policy": "30-day-retention",
             }),
        )

        for (label, answer_class, answered_by, literal, make_payload,
             override_card, created_mode, quarantine, mark_folded,
             make_chain_payload) in cases:
            with self.subTest(case=label):
                mine, contest, _ = self._escalated(f"forged-{label}")
                appeal_id = contest["appeal_id"]
                card_id = override_card or mine["card_id"]
                payload = make_payload(appeal_id, card_id)
                if created_mode == "infinity":
                    [(sid,)] = app.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload, folded, created_at) "
                        "VALUES (%s, %s, %s, %s::jsonb, %s, 'infinity') "
                        "RETURNING staging_id::text",
                        (T1, card_id, literal, json.dumps(payload),
                         mark_folded)).fetchall()
                elif created_mode == "future_ten_minutes":
                    [(sid,)] = app.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload, folded, created_at) "
                        "VALUES (%s, %s, %s, %s::jsonb, %s, "
                        "clock_timestamp() + interval '10 minutes') "
                        "RETURNING staging_id::text",
                        (T1, card_id, literal, json.dumps(payload),
                         mark_folded)).fetchall()
                else:
                    [(sid,)] = app.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload, folded) VALUES (%s, %s, %s, "
                        "%s::jsonb, %s) RETURNING staging_id::text",
                        (T1, card_id, literal, json.dumps(payload),
                         mark_folded)).fetchall()
                if quarantine:
                    self._q(
                        "INSERT INTO spine.staging_quarantine "
                        "(tenant_id, staging_row, reason) "
                        "VALUES (%s, %s::jsonb, %s)",
                        T1, json.dumps({"staging_id": sid}),
                        "Fictional: quarantined answer witness.")
                if make_chain_payload is not None:
                    self._insert_chain_event(
                        card_id=card_id, actor_ref=answered_by,
                        payload=make_chain_payload(appeal_id))
                with self.assertRaises(
                        psycopg.errors.CheckViolation) as refused:
                    app.execute(
                        "UPDATE spine.appeals SET state = 'answered', "
                        "answer_class = %s, answered_by = %s "
                        "WHERE tenant_id = %s AND appeal_id = %s",
                        (answer_class, answered_by, T1, appeal_id))
                self.assertIn("appeal_answered_requires_sealed_event",
                              str(refused.exception),
                              f"{label}: 0153 did not refuse forged write")
                self.assertEqual(len(self._mine(appeal_id)), 1)
                page = self._her_page(mine["receipt"])
                self.assertIn(appeal.HELD, page)
                self.assertNotIn("Answered:", page)

        # D2: card-less appeal with staged event omitting `scope` (unfoldable
        # under `card_scope`) is also refused by 0153.
        [(cardless_id,)] = self._q(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
            "concerns, state, routed_to) VALUES (%s, NULL, "
            "'fictional-cardless@example.edu', "
            "'{\"uncovered_claim\": {\"description\": \"Fictional.\"}}'::jsonb, "
            "'routed', %s) RETURNING appeal_id::text",
            T1, clock.ONCALL)
        app.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, NULL, 'appeal.answered', %s::jsonb)",
            (T1, json.dumps({
                "appeal_id": cardless_id, "outcome": "covered",
                "reason": "Fictional: card-less missing scope.",
                "_actor": {"type": "human", "ref": clock.ONCALL},
            })))
        with self.assertRaises(psycopg.errors.CheckViolation) as cardless_ref:
            app.execute(
                "UPDATE spine.appeals SET state = 'answered', "
                "answer_class = 'covered', answered_by = %s "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (clock.ONCALL, T1, cardless_id))
        self.assertIn("appeal_answered_requires_sealed_event",
                      str(cardless_ref.exception))

    def test_post_commit_folded_hide_and_inactive_holder_keep_escalation_open_and_receipt_unheld(self):  # noqa: E501
        """Defense-in-depth on `sealed_appeal_answer_sql` and
        `_RECEIPT_HOLDER_SQL`: even after a lawful answer commits (`0153`
        admits it), if `spine_app` exercises 0131's `folded = true` ceiling
        without folding onto `spine.events` and the holder is deactivated,
        her escalation re-opens (`held_by = None`) and her receipt shows
        `UNHELD` with no `"Answered:"`."""
        app = self._app_login()
        mine, contest, _ = self._escalated("post-commit-hide-inactive")
        appeal_id = contest["appeal_id"]
        r = self._answer(appeal_id, outcome="covered")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._mine(appeal_id), [])

        self.addCleanup(
            self._q,
            "UPDATE spine.operators SET active = true "
            "WHERE tenant_id = %s AND handle = %s", T1, clock.ONCALL)
        self._q(
            "UPDATE spine.operators SET active = false "
            "WHERE tenant_id = %s AND handle = %s", T1, clock.ONCALL)
        # Exercise 0131 ceiling: flip folded=true without folding into events.
        app.execute(
            "UPDATE spine.event_staging SET folded = true "
            "WHERE tenant_id = %s AND literal = 'appeal.answered' "
            "AND payload->>'appeal_id' = %s AND NOT folded",
            (T1, appeal_id))

        [task] = self._mine(appeal_id)
        self.assertIsNone(task["held_by"])
        page = self._her_page(mine["receipt"])
        self.assertIn(appeal.UNHELD, page)
        self.assertNotIn(appeal.HELD, page)
        self.assertNotIn("Answered:", page)

    def test_0143_dragged_future_answer_stays_open_while_standalone_future_is_refused(self):  # noqa: E501
        """D2 + 0143 drag: (a) a standalone `appeal.answered` dated even 20s
        ahead with no earlier ahead-of-clock event on that appeal is strictly
        refused by 0153; (b) when a prior finite non-quarantined event on the
        same appeal (`report.stale_escalated` at `now() + 1 day`, matching
        `test_K6`/`test_K13`) triggers 0143 monotonic drag on `answer_appeal`,
        0153 admits the write while `escalation.sealed_appeal_answer_sql` and
        `appeal.contests` keep STRICT `<= clock_timestamp()` so escalation
        stays open and her receipt withholds `"Answered:"` until due."""
        app = self._app_login()
        # (a) Standalone +20s appeal.answered without prior 0143 drag -> REFUSED
        mine_bad, contest_bad, _ = self._escalated("standalone-future-20s")
        bad_id = contest_bad["appeal_id"]
        app.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'appeal.answered', "
            "%s::jsonb, clock_timestamp() + interval '20 seconds')",
            (T1, mine_bad["card_id"], json.dumps({
                "appeal_id": bad_id, "outcome": "covered",
                "reason": "Fictional: forged standalone +20s answer.",
                "_actor": {"type": "human", "ref": clock.ONCALL},
            })))
        with self.assertRaises(psycopg.errors.CheckViolation) as ref:
            app.execute(
                "UPDATE spine.appeals SET state = 'answered', "
                "answer_class = 'covered', answered_by = %s "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (clock.ONCALL, T1, bad_id))
        self.assertIn("appeal_answered_requires_sealed_event",
                      str(ref.exception))

        # (b) Real 0143 drag from an earlier ahead-of-clock event -> 0153 admits
        #     write, while strict read-side <= clock_timestamp() keeps
        #     escalation open and receipt withheld until due.
        mine, contest, _ = self._escalated("0143-dragged-future")
        appeal_id = contest["appeal_id"]
        self._q(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'report.stale_escalated', "
            "%s::jsonb, now() + interval '1 day')",
            T1, mine["card_id"], json.dumps({
                "kind": "appeal_unanswered", "appeal_id": appeal_id,
                "clock_minutes": 60, "clock_version": "fictional",
                "routed_to": clock.ONCALL,
                "_actor": {"type": "system_job", "ref": "escalation.sweep"},
            }))
        r = self._answer(appeal_id, outcome="covered")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(len(self._mine(appeal_id)), 1)
        page = self._her_page(mine["receipt"])
        self.assertIn(appeal.HELD, page)
        self.assertNotIn("Answered:", page)

    def test_decoy_and_far_future_prior_staging_rows_cannot_bypass_0153(self):
        """F1: Side-Kick L1 decoy (`card_id=NULL`, `literal='appeal.routed'`,
        `folded=true`, `created_at='294276-01-01 00:00:00+00'`) and every
        other invalid `_prior` drag row (wrong card, folded, non-appeal
        literal, or `> clock_timestamp() + interval '2 days'`) are strictly
        refused by 0153 with CheckViolation."""
        app = self._app_login()
        decoy_cases = (
            # Side-Kick L1 verbatim exploit
            ("l1_folded_null_card_294276", None, "appeal.routed", True,
             "'294276-01-01 00:00:00+00'::timestamptz"),
            # Far-future unfolded row on same card (> 2 days)
            ("unfolded_far_future_10_days", "same", "appeal.routed", False,
             "clock_timestamp() + interval '10 days'"),
            # Folded row on same card within 2 days
            ("folded_same_card_1_hour", "same", "appeal.routed", True,
             "clock_timestamp() + interval '1 hour'"),
            # Wrong card (card_id=NULL) unfolded within 2 days
            ("wrong_card_unfolded_1_hour", None, "appeal.routed", False,
             "clock_timestamp() + interval '1 hour'"),
            # Non-appeal literal on same card unfolded within 2 days
            ("non_appeal_literal_1_hour", "same", "report.received", False,
             "clock_timestamp() + interval '1 hour'"),
        )
        for label, card_mode, prior_lit, prior_folded, ts_expr in decoy_cases:
            with self.subTest(case=label):
                mine, contest, _ = self._escalated(f"f1-{label}")
                appeal_id = contest["appeal_id"]
                prior_card = mine["card_id"] if card_mode == "same" else None
                prior_payload = {"appeal_id": appeal_id}
                if prior_card is None:
                    prior_payload["scope"] = "tenant"
                [(dragged_ts,)] = app.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload, folded, created_at) "
                    f"VALUES (%s, %s, %s, %s::jsonb, %s, {ts_expr}) "
                    "RETURNING created_at::text",
                    (T1, prior_card, prior_lit, json.dumps(prior_payload),
                     prior_folded)).fetchall()
                app.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload, created_at) "
                    "VALUES (%s, %s, 'appeal.answered', %s::jsonb, "
                    "%s::timestamptz)",
                    (T1, mine["card_id"], json.dumps({
                        "appeal_id": appeal_id, "outcome": "covered",
                        "reason": f"Fictional: decoy drag ({label}).",
                        "_actor": {"type": "human", "ref": clock.ONCALL},
                    }), dragged_ts))
                with self.assertRaises(
                        psycopg.errors.CheckViolation) as refused:
                    app.execute(
                        "UPDATE spine.appeals SET state = 'answered', "
                        "answer_class = 'covered', answered_by = %s "
                        "WHERE tenant_id = %s AND appeal_id = %s",
                        (clock.ONCALL, T1, appeal_id))
                self.assertIn("appeal_answered_requires_sealed_event",
                              str(refused.exception),
                              f"{label}: 0153 failed to refuse decoy drag")
                [(state,)] = self._q(
                    "SELECT state FROM spine.appeals "
                    "WHERE tenant_id = %s AND appeal_id = %s", T1, appeal_id)
                self.assertEqual(state, "routed")
                self.assertEqual(len(self._mine(appeal_id)), 1)

    def test_cardless_escalated_appeal_can_be_taken_over_answered_and_folded(self):  # noqa: E501
        """F2: A legacy card-less appeal (`card_id IS NULL`) that escalates
        can be taken over via `take_over_appeal`, answered via `answer_appeal`
        with `checked_cards=[]` (carrying `"scope": "tenant"`), admitted by
        0153, closed in `read_stale_tasks`, and folded onto `spine.events`."""
        [(cardless_id,)] = self._q(
            "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
            "concerns, state, routed_to, created_at) VALUES (%s, NULL, "
            "'fictional-cardless-f2@example.edu', "
            "'{\"uncovered_claim\": {\"description\": \"Fictional.\"}}'::jsonb, "
            "'routed', %s, now() - interval '6 hours') "
            "RETURNING appeal_id::text",
            T1, clock.ONCALL)
        out = self._beat()
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(len(self._mine(cardless_id)), 1)

        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,))
            taken = appeal.take_over_appeal(
                conn, tenant_id=T1, appeal_id=cardless_id, by=clock.SEAT,
                reason="Fictional: taking over card-less appeal.")
            self.assertEqual(taken["held_by"], clock.SEAT)
            ans = appeal.answer_appeal(
                conn, tenant_id=T1, appeal_id=cardless_id, by=clock.SEAT,
                outcome="covered",
                reason="Fictional: answered card-less appeal.",
                checked_cards=[])
            self.assertEqual(ans["appeal_id"], cardless_id)

        self.assertEqual(self._mine(cardless_id), [])
        beat2 = self._beat()
        self.assertEqual(beat2["errors"], {}, beat2)
        self.assertEqual(self._mine(cardless_id), [])
        events = self._q(
            "SELECT literal, payload->>'scope' FROM spine.events "
            "WHERE tenant_id = %s AND card_id IS NULL "
            "AND payload->>'appeal_id' = %s ORDER BY seq",
            T1, cardless_id)
        self.assertEqual(
            events,
            [("appeal.routed", "tenant"), ("appeal.answered", "tenant")])

    def test_invisible_record_expired_policy_refused_with_value_error_not_500(self):  # noqa: E501
        """F4: Even if `spine.retention_clocks` holds an invisible or
        bidi-control `policy_ref`, `answer_appeal(..., outcome='record_expired')`
        refuses cleanly with `ValueError` (HTTP 409) instead of tripping
        0153's `CheckViolation` (HTTP 500)."""
        mine, contest, _ = self._escalated("f4-invisible-policy")
        appeal_id = contest["appeal_id"]
        for bad_policy in ("\u200b", "90-day\u202e"):
            self._q(
                "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, "
                "data_class, policy_ref, expires_at) VALUES (%s, %s, "
                "'notice_delivery', %s, now() + interval '1 day')",
                T1, f"fictional-f4-{uuid.uuid4()}", bad_policy)
            with psycopg.connect(db_util.DSN, autocommit=True) as conn:
                conn.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertRaises(ValueError):
                    appeal.answer_appeal(
                        conn, tenant_id=T1, appeal_id=appeal_id,
                        by=clock.ONCALL, outcome="record_expired",
                        reason="Fictional: expired under bad policy.",
                        policy=bad_policy)
        [(state,)] = self._q(
            "SELECT state FROM spine.appeals "
            "WHERE tenant_id = %s AND appeal_id = %s", T1, appeal_id)
        self.assertEqual(state, "routed")
        self.assertEqual(len(self._mine(appeal_id)), 1)

    def test_non_canonical_uuid_appeal_id_closes_escalation_and_renders_receipt(self):  # noqa: E501
        """D4: Calling `appeal.answer_appeal` with a non-canonical UUID
        representation (`{UPPERCASE}`) canonicalizes `appeal_id` so 0153
        admits the answer, escalation closes, `fold_staging` seals it, and
        her receipt renders the answer."""
        mine, contest, _ = self._escalated("non-canonical-uuid")
        appeal_id = contest["appeal_id"]
        non_canonical = "{" + appeal_id.upper() + "}"
        self.assertNotEqual(non_canonical, appeal_id)

        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,))
            out = appeal.answer_appeal(
                conn, tenant_id=T1, appeal_id=non_canonical, by=clock.ONCALL,
                outcome="covered",
                reason="Fictional: answered via non-canonical UUID.")
        self.assertEqual(out["appeal_id"], appeal_id)
        self.assertEqual(self._mine(appeal_id), [])
        beat = self._beat()
        self.assertEqual(beat["errors"], {}, beat)
        self.assertEqual(self._mine(appeal_id), [])
        page = self._her_page(mine["receipt"])
        self.assertIn("Answered: you were covered.", page)

    def test_answer_appeal_racing_paging_page_writes_no_page_after_answer_commits(self):  # noqa: E501
        """PG18 READ COMMITTED EvalPlanQual witness (#696): when `paging._page`
        waits on `FOR SHARE OF a` behind a racing `answer_appeal` (`FOR
        UPDATE`), its fresh-snapshot re-check sees the committed
        `appeal.answered` event and writes no page."""
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app as api_app

        daylight = lambda _now: "business_hours"  # noqa: E731
        mine = self._report("epq-page-race")
        contest = self._contest(
            mine, "Fictionally, answered while a page waited on my appeal.")
        appeal_id = contest["appeal_id"]
        self._age(appeal_id)
        self.assertEqual(self._beat(window=daylight)["errors"], {})
        self.assertEqual(len(self._mine(appeal_id)), 1)
        self.assertEqual(self._pages(appeal_id), [])

        seat = TestClient(api_app)
        self.addCleanup(seat.close)
        r = seat.post("/api/console/session/login",
                      json={"handle": clock.ONCALL, "password": clock.PW})
        self.assertEqual(r.status_code, 200, r.text)

        answered, results = {}, {}

        def do_answer():
            answered["r"] = seat.post(
                f"/api/console/appeals/{appeal_id}/answer",
                json={"outcome": "covered",
                      "reason": "Fictional: verified before page."})

        def do_page():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                conn.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (T1,))
                results["paged"] = paging._page(
                    conn, tenant_id=T1, subject_kind=escalation.APPEAL_KIND,
                    subject_id=appeal_id, card_id=mine["card_id"],
                    contact_ref=clock.ONCALL, channel="seam", ack_minutes=15,
                    extra={"kind": escalation.APPEAL_KIND})
            except BaseException as exc:  # noqa: BLE001 — surfaced below
                results["paged"] = exc
            finally:
                conn.close()

        with psycopg.connect(db_util.DSN, autocommit=True) as blocker:
            blocker.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (T1,))
            with blocker.transaction():
                blocker.execute(
                    "SELECT 1 FROM spine.appeals WHERE appeal_id = %s "
                    "FOR UPDATE", (appeal_id,))
                t_ans = threading.Thread(target=do_answer)
                t_ans.start()
                clock._waiting_on_a_lock(self.conn, 1, "%FOR UPDATE%")
                t_page = threading.Thread(target=do_page)
                t_page.start()
                clock._waiting_on_a_lock(self.conn, 1, "%FOR SHARE%")
            t_ans.join(60)
            t_page.join(60)

        self.assertEqual(answered["r"].status_code, 200, answered["r"].text)
        self.assertEqual(
            results["paged"], 0,
            "paging._page wrote a page after answer_appeal committed "
            "(EvalPlanQual stale snapshot on event_staging)")
        self.assertEqual(self._pages(appeal_id), [])
        self.assertEqual(self._mine(appeal_id), [])

    def test_legitimate_seat_answer_through_console_closes_escalation_and_updates_her_page(self):  # noqa: E501
        """Two-sided positive proof: a real seat answer through
        `POST /api/console/appeals/{id}/answer` closes her escalation,
        survives `fold_staging`, does not re-escalate on later beats, and
        renders her answer on her receipt page."""
        mine, contest, _ = self._escalated("legit-sealed-close")
        appeal_id = contest["appeal_id"]
        r = self._answer(appeal_id, outcome="covered")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            self._mine(appeal_id), [],
            "a legitimate sealed seat answer did not close her escalation")
        out = self._beat()
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(
            self._mine(appeal_id), [],
            "her escalation re-opened after fold_staging ran")
        page = self._her_page(mine["receipt"])
        self.assertIn("Answered: you were covered.", page)


if __name__ == "__main__":
    unittest.main()
