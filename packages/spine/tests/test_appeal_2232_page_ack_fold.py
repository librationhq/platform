"""Journey A <-> B #2232: acknowledging or recording manual fallback on an
`appeal_unanswered` pager is appeal-queue coordination, never a substantive
handling act on the member's report.

Before this fix, `appeal._acted_after_appeal_sql()` and
`appeal._contested_sql()` treated `page.acknowledged` and
`page.manual_fallback_recorded` on an `appeal_unanswered` pager as ordinary
report-handling acts on her card:
  1. It broke #809 calm burst folding: a follow-up calm contest minted a
     duplicate `appeal_2` instead of folding into the open `appeal_1`.
  2. It permanently self-poisoned the uncontested seat that answered the pager
     as `contested` (403) on any subsequent appeal on that card.

Non-appeal card pages (`escalation_task`, `emergency_handoff`,
`restore_reach_high_need`) and substantive report-handling acts remain
contested and fold-breaking (#651 D5 `test_C10`/`test_C13` and #809).

Every identity, campus, seat, and endpoint here is fictional (the fictional
campus registry's seats; `example.edu`; `555-01xx`).
"""
from __future__ import annotations

import ast
import os
import pathlib
import re
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_appeal_holder_answers as base  # noqa: E402

T1, PW = base.T1, base.PW
DEAN, OPS, OKAFOR = base.DEAN, base.OPS, base.OKAFOR
BETA = "seat-beta"
FIXED_NOW = datetime(2026, 12, 7, 2, 0, tzinfo=timezone.utc)
REPO = pathlib.Path(__file__).resolve().parents[3]
_NAMED_PARAM = re.compile(r"%\(([^)]+)\)s")


def _spine_app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _open_spine_app(dsn: str):
    conn = psycopg.connect(dsn, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
    return conn


class AppealPageCoordContract(unittest.TestCase):
    """Zero-DB contract witnesses for #2232: SQL helper exclusions across BOTH
    `spine.event_staging` and `spine.events` (#813), parameter compatibility
    for `paging.py` / `page_delivery.py`, NULL-safe fail-closed structure,
    tenancy scoping, and zero new `.strip()` gates."""

    def test_contested_sql_excludes_only_appeal_unanswered_page_coordination(
            self):
        """`_contested_sql` excludes `page.acknowledged` and
        `page.manual_fallback_recorded` ONLY when bound to an
        `appeal_unanswered` row of `spine.pages` for the same tenant and card,
        covering BOTH `spine.event_staging` (staged + clock-ahead open snapshot)
        AND `spine.events` (#813 sealed chain) without widening
        `READ_ACCESS_ACTS`, `_NON_CONTESTED_ACTS`, or `_NON_FOLD_BREAKING_ACTS`,
        and without adding any SQL named parameter that `paging.py` /
        `page_delivery.py` callers do not pass."""
        sql = appeal._contested_sql(
            "ap.card_id", "ap.created_at",
            appeal._opened_seq_sql("ap.appeal_id::text"))

        self.assertIn("page.acknowledged", sql)
        self.assertIn("page.manual_fallback_recorded", sql)
        self.assertIn("spine.pages", sql)
        self.assertIn("subject_kind = 'appeal_unanswered'", sql)
        self.assertIn("payload->>'page_id'", sql)
        self.assertIn("payload->>'subject_kind' = 'appeal_unanswered'", sql)
        self.assertIn("payload->>'subject_id'", sql)
        # Both staging (`s`) and sealed-chain (`e`, #813) branches carry the
        # card-bound `appeal_unanswered` page-coordination exclusion.
        self.assertIn("card_id = s.card_id", sql)
        self.assertIn("card_id = e.card_id", sql)
        self.assertIn("e.literal IN ('page.acknowledged', 'page.manual_fallback_recorded')", sql)
        self.assertIn("s.literal IN ('page.acknowledged', 'page.manual_fallback_recorded')", sql)
        self.assertEqual(sql.count("page.manual_fallback_recorded"), 3,
                         "staged, sealed-chain (spine.events), and open-snapshot "
                         "human-act branches must all exclude appeal_unanswered "
                         "page coordination")
        self.assertEqual(sql.count("subject_kind = 'appeal_unanswered'"), 3)

        # `_clock_ahead_staging_ids_sql` also excludes appeal_unanswered page
        # coordination so clock-ahead pager acts cannot poison opening snapshots.
        clock_ahead_sql = appeal._clock_ahead_staging_ids_sql("ap.card_id")
        self.assertIn("page.manual_fallback_recorded", clock_ahead_sql)
        self.assertIn("subject_kind = 'appeal_unanswered'", clock_ahead_sql)
        self.assertIn("card_id = s.card_id", clock_ahead_sql)

        # Named parameters stay strictly compatible with `paging.py` and
        # `page_delivery.py` callers (which pass only `t` and `non_contested`).
        self.assertTrue(
            set(_NAMED_PARAM.findall(sql)).issubset({"t", "non_contested"}),
            set(_NAMED_PARAM.findall(sql)),
        )

        # #651 D5 (`test_C10`, `test_C13`) & #1889 R4 pins stay untouched:
        # non-appeal card pages are never blanket-excluded.
        self.assertEqual(
            appeal.READ_ACCESS_ACTS,
            frozenset({"access.export_generated", "access.member_view"}))
        self.assertNotIn("page.acknowledged", appeal._NON_CONTESTED_ACTS)
        self.assertNotIn("page.manual_fallback_recorded",
                         appeal._NON_CONTESTED_ACTS)
        self.assertEqual(appeal._NON_FOLD_BREAKING_ACTS,
                         frozenset({"card.reopened"}))

    def test_acted_after_appeal_sql_and_fold_paths_exclude_appeal_page_coord(
            self):
        """`_acted_after_appeal_sql` excludes `appeal_unanswered`
        `page.acknowledged` and `page.manual_fallback_recorded` in BOTH its
        `spine.event_staging` and `spine.events` (#813) post-appeal legs AND
        its inner `already_contested` read, while preserving #669's
        emergency-repeat path in `_same_words(hit=True)`."""
        from packages.spine.intake import damper

        sql = appeal._acted_after_appeal_sql(
            "a.card_id", "a.created_at",
            appeal._opened_seq_sql("a.appeal_id::text"),
            "a.appeal_id::text")

        # 2 post-appeal human legs (spine.event_staging s + spine.events e)
        # + 3 inner already_contested human legs (staged + sealed + snapshot) = 5.
        self.assertEqual(sql.count("page.manual_fallback_recorded"), 5,
                         "all post-appeal (staging + events) and already_contested "
                         "legs must exclude appeal_unanswered page coordination")
        self.assertEqual(sql.count("subject_kind = 'appeal_unanswered'"), 5)
        self.assertEqual(sql.count("e.literal IN ('page.acknowledged', 'page.manual_fallback_recorded')"), 2,
                         "both post-appeal and already_contested spine.events legs "
                         "must exclude appeal_unanswered page coordination")
        self.assertTrue(
            set(_NAMED_PARAM.findall(sql)).issubset(
                {"t", "non_contested", "fold_ignored"}),
            set(_NAMED_PARAM.findall(sql)),
        )

        # `_SAME_IDENTITY_OPEN` carries the same exclusion.
        self.assertIn("page.manual_fallback_recorded",
                      appeal._SAME_IDENTITY_OPEN)
        self.assertIn("subject_kind = 'appeal_unanswered'",
                      appeal._SAME_IDENTITY_OPEN)
        self.assertIn("e.literal IN ('page.acknowledged', 'page.manual_fallback_recorded')",
                      appeal._SAME_IDENTITY_OPEN)

        class _Cur:
            connection = None

            def __init__(self):
                self.calls = []

            def execute(self, query, params=None):
                self.calls.append((query, params))

            def fetchall(self):
                return []

        tenant = "00000000-0000-4000-8000-000000000001"
        rep = str(uuid.uuid4())
        card = str(uuid.uuid4())
        with mock.patch.object(damper, "record_content_key", return_value=2):
            calm_cur = _Cur()
            appeal._same_words(calm_cur, tenant, "k", rep, False, card, False)
            calm_sql, calm_params = calm_cur.calls[0]
            self.assertIn("page.manual_fallback_recorded", calm_sql)
            self.assertIn("subject_kind = 'appeal_unanswered'", calm_sql)
            self.assertTrue(
                set(_NAMED_PARAM.findall(calm_sql)).issubset(
                    {"t", "report", "window", "non_contested", "fold_ignored"}),
                set(_NAMED_PARAM.findall(calm_sql)),
            )
            self.assertNotIn("page.acknowledged",
                             calm_params["fold_ignored"])
            self.assertNotIn("page.manual_fallback_recorded",
                             calm_params["fold_ignored"])

            hit_cur = _Cur()
            appeal._same_words(hit_cur, tenant, "k", rep, True, card, False)
            hit_sql, hit_params = hit_cur.calls[0]
            self.assertNotIn("fold_ignored", hit_sql)
            self.assertNotIn("non_contested", hit_params)

    def test_predicate_is_null_safe_tenancy_scoped_and_strip_free(self):
        """The helper keeps every nullable JSONB extraction inside `EXISTS`
        (preventing SQL 3-valued `NOT (UNKNOWN)` from failing open), avoids
        unsafe `::uuid` casts on JSON text, passes `test_tenancy_guard`, and
        introduces zero new `.strip()` gates in `packages/spine/appeal.py`."""
        for alias in ("s", "e"):
            with self.subTest(alias=alias):
                pred = appeal._is_appeal_page_coord_sql(alias)
                exists_idx = pred.index("EXISTS (")
                before_exists = pred[:exists_idx]
                after_exists = pred[exists_idx:]

                # Before EXISTS: only NOT-NULL `literal` check, no nullable JSONB reads.
                self.assertNotIn("payload", before_exists)
                # Inside EXISTS: tenant scoping, safe text comparison (no ::uuid cast
                # on payload), card binding, and subject_kind = 'appeal_unanswered'.
                self.assertIn("tenant_id = %(t)s", after_exists)
                self.assertIn(f"page_id::text = {alias}.payload->>'page_id'", after_exists)
                self.assertNotIn("payload->>'page_id')::uuid", after_exists)
                self.assertNotIn("payload->>'page_id'::uuid", after_exists)
                self.assertIn(f"card_id = {alias}.card_id", after_exists)
                self.assertIn("subject_kind = 'appeal_unanswered'", after_exists)

        # Tenancy guard census on `packages/spine/appeal.py`.
        from packages.spine.tests import test_tenancy_guard
        src = (REPO / "packages" / "spine" / "appeal.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            test_tenancy_guard._unscoped_statements(
                src, "packages/spine/appeal.py"),
            [])

        # Zero new `.strip()` gates in `appeal.py` (checked by AST, not regex).
        tree = ast.parse(src, filename="packages/spine/appeal.py")
        strip_calls = [
            node.lineno for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "strip"
        ]
        self.assertLessEqual(
            len(strip_calls), 2,
            f"unexpected .strip() calls in appeal.py at lines {strip_calls}")


class AppealPageCoordLive(base._Campus):
    """Live PG18 witnesses under restricted `spine_app` (non-superuser,
    `rolbypassrls = false`, RLS enforced) proving #2232 end-to-end through
    the public HTTP doors, worker beat, and `fold_staging`."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s, %s, 'Beta Reviewer', "
            "crypt(%s, gen_salt('bf')))", (T1, BETA, PW))
        cls.app_dsn = _spine_app_dsn()
        app_env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": cls.app_dsn,
        })
        app_env.start()
        cls.addClassCleanup(app_env.stop)
        cls.app_conn = _open_spine_app(cls.app_dsn)
        cls.addClassCleanup(cls.app_conn.close)

    def _assert_restricted_spine_app(self):
        row = self.app_conn.execute(
            "SELECT current_user, current_setting('is_superuser'), "
            "(SELECT rolbypassrls FROM pg_roles WHERE rolname = current_user)"
        ).fetchone()
        self.assertEqual(row, ("spine_app", "off", False),
                         f"expected restricted spine_app session, got {row}")

    def _fold_as_app(self):
        from packages.spine.store.fold import fold_staging
        self.app_conn.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return fold_staging(self.app_conn, tenant_id=T1)

    def _clock_runs_out_after_hours_as_app(self, aid):
        from packages.spine import worker
        self._q(
            "UPDATE spine.appeal_clocks SET started_at = started_at - "
            "interval '300 minutes' WHERE tenant_id = %s AND appeal_id = %s",
            T1, aid)
        wire = base.FakeWire()
        self.app_conn.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (T1,))
        out = worker.beat(
            self.app_conn, tenant_id=T1, adapter=wire,
            window_at=lambda _now: "after_hours", now=FIXED_NOW)
        for organ in ("appeal_clock", "page", "page_delivery"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return wire

    def _pages_for(self, aid, seat=DEAN):
        r = self._as(seat, "GET", "/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return [p for p in r.json()["pages"]
                if p["subject_kind"] == "appeal_unanswered"
                and p["subject_id"] == aid]

    def _sealed_events(self, card_id, literal):
        return self._q(
            "SELECT actor_type, actor_ref, payload FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = %s "
            "ORDER BY seq",
            T1, card_id, literal)

    def _appeal_ids_for_card(self, card_id):
        return [aid for (aid,) in self._q(
            "SELECT appeal_id::text FROM spine.appeals "
            "WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY created_at, appeal_id",
            T1, card_id)]

    def test_page_acknowledged_folded_preserves_burst_fold_and_reviewer_eligibility(
            self):
        """Uncontested `BETA` acknowledges an `appeal_unanswered` pager
        (`page.acknowledged`, folded into `spine.events`) -> a follow-up calm
        burst contest folds cleanly into `appeal_1` (NO duplicate `appeal_2`)
        AND `BETA` is NOT self-poisoned as contested on `appeal_1` or on a
        subsequent `appeal_2`."""
        self._assert_restricted_spine_app()
        self._on_call(OPS, BETA)
        mine = self._report("ack-2232")
        self._not_campus(OPS, mine["card_id"])

        appeal_1 = self._contest(mine, "First calm contest before pager ack.")
        aid_1 = appeal_1["appeal_id"]
        self.assertEqual(self._row(aid_1)[:2], ("routed", BETA))

        self._clock_runs_out_after_hours_as_app(aid_1)
        [paged] = self._pages_for(aid_1, seat=BETA)
        self.assertEqual(paged["contact_ref"], BETA)

        ack = self._as(
            BETA, "POST",
            f"/api/console/pages/{paged['page_id']}/acknowledge", {})
        self.assertEqual(ack.status_code, 200, ack.text)

        fold_out = self._fold_as_app()
        self.assertEqual(fold_out["quarantined"], 0, fold_out)
        sealed_ack = self._sealed_events(mine["card_id"], "page.acknowledged")
        self.assertEqual(len(sealed_ack), 1, sealed_ack)
        self.assertEqual((sealed_ack[0][0], sealed_ack[0][1]),
                         ("human", BETA))

        # 1. #809 burst folding stays intact: follow-up calm report folds into
        # `appeal_1` and mints NO duplicate `appeal_2`.
        with self.app_conn.cursor() as cur:
            self.assertTrue(appeal.folds_her_next_contest(
                cur, tenant_id=T1, report_id=mine["report_id"]))
        follow_up = self._contest(
            mine, "Follow-up calm contest after BETA acknowledged the pager.")
        self.assertEqual(follow_up["appeal_id"], aid_1)
        self.assertEqual(self._appeal_ids_for_card(mine["card_id"]), [aid_1])

        # 2. `BETA` is NOT contested on `appeal_1` and stays eligible to answer.
        listed_1 = self._listed(BETA, aid_1)
        self.assertTrue(listed_1["this_seat"]["may_answer"], listed_1)

        # 3. Even once a subsequent `appeal_2` opens on the same card (after
        # `OKAFOR` takes over and answers `appeal_1`), `BETA` is NOT marked
        # contested merely for acknowledging `appeal_1`'s pager: `BETA` is
        # routed `appeal_2` and answers it cleanly (200).
        self.assertEqual(self._take(OKAFOR, aid_1).status_code, 200)
        self.assertEqual(
            self._answer(OKAFOR, aid_1, "correctly_not_covered").status_code,
            200)
        appeal_2 = self._contest(
            mine, "Second contest after first appeal was answered.")
        aid_2 = appeal_2["appeal_id"]
        self.assertNotEqual(aid_2, aid_1)
        self.assertEqual(self._row(aid_2)[:2], ("routed", BETA))
        listed_2 = self._listed(BETA, aid_2)
        self.assertTrue(listed_2["this_seat"]["may_answer"], listed_2)
        self.assertEqual(
            self._answer(BETA, aid_2, "correctly_not_covered").status_code,
            200)

    def test_manual_fallback_folded_preserves_burst_fold_and_reviewer_eligibility(
            self):
        """Uncontested `BETA` records `page.manual_fallback_recorded` on an
        `appeal_unanswered` pager (folded into `spine.events`) -> follow-up
        calm burst report folds cleanly into `appeal_1` (NO duplicate
        `appeal_2`) AND `BETA` is NOT self-poisoned on a subsequent appeal."""
        self._assert_restricted_spine_app()
        self._on_call(OPS)
        mine = self._report("fallback-2232")
        self._not_campus(OPS, mine["card_id"])
        for seat in (OKAFOR, DEAN):
            self._stage_act(mine["card_id"], "notice.approved",
                            {"notice_id": str(uuid.uuid4()),
                             "approval_id": str(uuid.uuid4())},
                            {"type": "human", "ref": seat})

        appeal_1 = self._contest(mine, "Initial unheld contest for fallback.")
        aid_1 = appeal_1["appeal_id"]
        self.assertEqual(self._row(aid_1)[:2], ("opened", None))

        self._clock_runs_out_after_hours_as_app(aid_1)
        [paged] = self._pages_for(aid_1, seat=BETA)
        self.assertEqual(paged["contact_ref"], BETA)
        self.assertEqual(
            self._q("SELECT phase FROM spine.page_deliveries "
                    "WHERE tenant_id = %s AND page_id = %s",
                    T1, paged["page_id"]),
            [("manual_required",)])

        rec = self._as(
            BETA, "POST",
            f"/api/console/pages/{paged['page_id']}/manual-fallback",
            {"outcome": "attempted"})
        self.assertEqual(rec.status_code, 200, rec.text)

        fold_out = self._fold_as_app()
        self.assertEqual(fold_out["quarantined"], 0, fold_out)
        sealed_fb = self._sealed_events(
            mine["card_id"], "page.manual_fallback_recorded")
        self.assertEqual(len(sealed_fb), 1, sealed_fb)
        self.assertEqual((sealed_fb[0][0], sealed_fb[0][1]),
                         ("human", BETA))

        # 1. #809 burst folding stays intact: follow-up calm report folds into
        # `appeal_1` and mints NO duplicate `appeal_2`.
        with self.app_conn.cursor() as cur:
            self.assertTrue(appeal.folds_her_next_contest(
                cur, tenant_id=T1, report_id=mine["report_id"]))
        follow_up = self._contest(
            mine, "Follow-up calm contest after BETA recorded manual fallback.")
        self.assertEqual(follow_up["appeal_id"], aid_1)
        self.assertEqual(self._appeal_ids_for_card(mine["card_id"]), [aid_1])

        # 2. A subsequent anchored appeal (`appeal_2`, opened by a tripwire hit
        # that steps the identity leg aside) STILL sees `BETA` as uncontested:
        # `BETA` can take over and answer `appeal_2` (200), never 403 contested.
        alarm_words = "I smell gas in the hallway and nobody answered."
        self.assertTrue(tripwire_hit(alarm_words))
        self.client.cookies.clear()
        r_alarm = self.client.post("/api/reports", json={
            "content_text": alarm_words,
            "appeal": {"receipt": mine["receipt"]}})
        self.assertEqual(r_alarm.status_code, 200, r_alarm.text)
        aid_2 = r_alarm.json()["appeal_id"]
        self.assertNotEqual(aid_2, aid_1)

        listed_2 = self._listed(BETA, aid_2)
        self.assertEqual(listed_2["this_seat"]["code"], "not_held", listed_2)
        self.assertTrue(listed_2["this_seat"]["may_take_over"], listed_2)
        self.assertEqual(self._take(BETA, aid_2).status_code, 200)
        self.assertEqual(
            self._answer(BETA, aid_2, "correctly_not_covered").status_code,
            200)

    def test_substantive_handling_act_after_appeal_still_stops_fold_and_contests(
            self):
        """Control: a substantive handling act (e.g. closing the card as
        `not-campus`, or `triage.assessed` / `notice.sent`) by an uncontested
        seat AFTER `appeal_1` STILL stops #809 burst folding AND STILL marks
        that actor contested on the new `appeal_2`."""
        self._assert_restricted_spine_app()
        self._on_call(OPS, OKAFOR)

        with self.subTest(case="public_not_campus_closure"):
            mine = self._report("control-close-2232")
            appeal_1 = self._contest(mine, "Initial contest on open card.")
            aid_1 = appeal_1["appeal_id"]
            self.assertEqual(self._row(aid_1)[:2], ("routed", OPS))

            self._not_campus(BETA, mine["card_id"])
            fold_out = self._fold_as_app()
            self.assertEqual(fold_out["quarantined"], 0, fold_out)

            with self.app_conn.cursor() as cur:
                self.assertFalse(appeal.folds_her_next_contest(
                    cur, tenant_id=T1, report_id=mine["report_id"]))
            appeal_2 = self._contest(
                mine, "Contesting BETA's closure after appeal_1.")
            aid_2 = appeal_2["appeal_id"]
            self.assertNotEqual(aid_2, aid_1)
            self.assertEqual(
                self._listed(BETA, aid_2)["this_seat"]["code"], "contested")
            self._refused(self._take(BETA, aid_2), 403, "contested",
                          OPS, False)

        with self.subTest(case="non_appeal_escalation_page_ack_stays_contested"):
            from packages.spine import paging
            mine = self._report("control-esc-page-2232")
            appeal_1 = self._contest(
                mine, "Initial contest before escalation_task page ack.")
            aid_1 = appeal_1["appeal_id"]
            self.assertEqual(self._row(aid_1)[:2], ("routed", OPS))

            self.assertEqual(paging._page(
                self.app_conn, tenant_id=T1, subject_kind="escalation_task",
                subject_id=str(uuid.uuid4()), card_id=mine["card_id"],
                contact_ref=BETA, channel="seam", ack_minutes=15, extra={}),
                1)
            [(page_id,)] = self._q(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND subject_kind = 'escalation_task'",
                T1, mine["card_id"])
            ack = self._as(
                BETA, "POST", f"/api/console/pages/{page_id}/acknowledge", {})
            self.assertEqual(ack.status_code, 200, ack.text)
            fold_out = self._fold_as_app()
            self.assertEqual(fold_out["quarantined"], 0, fold_out)

            # Non-appeal escalation_task page ack STILL stops folding and
            # marks BETA contested on appeal_2 (#651 D5 `test_C13`).
            with self.app_conn.cursor() as cur:
                self.assertFalse(appeal.folds_her_next_contest(
                    cur, tenant_id=T1, report_id=mine["report_id"]))
            appeal_2 = self._contest(
                mine, "Contest after BETA acknowledged escalation_task page.")
            aid_2 = appeal_2["appeal_id"]
            self.assertNotEqual(aid_2, aid_1)
            self.assertEqual(
                self._listed(BETA, aid_2)["this_seat"]["code"], "contested")
            self._refused(self._take(BETA, aid_2), 403, "contested",
                          OPS, False)

        with self.subTest(case="forged_appeal_page_id_fails_closed"):
            mine = self._report("control-forged-page-2232")
            appeal_1 = self._contest(
                mine, "Initial contest before forged page ack.")
            aid_1 = appeal_1["appeal_id"]
            self.assertEqual(self._row(aid_1)[:2], ("routed", OPS))

            # Staged `page.acknowledged` claiming `appeal_unanswered` without
            # a matching `spine.pages` row must fail CLOSED (not excluded).
            self._stage_act(
                mine["card_id"], "page.acknowledged",
                {"page_id": str(uuid.uuid4()),
                 "subject_kind": "appeal_unanswered",
                 "subject_id": aid_1},
                {"type": "human", "ref": BETA})
            fold_out = self._fold_as_app()
            self.assertEqual(fold_out["quarantined"], 0, fold_out)

            with self.app_conn.cursor() as cur:
                self.assertFalse(appeal.folds_her_next_contest(
                    cur, tenant_id=T1, report_id=mine["report_id"]))
            appeal_2 = self._contest(
                mine, "Contest after forged appeal page ack.")
            aid_2 = appeal_2["appeal_id"]
            self.assertNotEqual(aid_2, aid_1)
            self.assertEqual(
                self._listed(BETA, aid_2)["this_seat"]["code"], "contested")
            self._refused(self._take(BETA, aid_2), 403, "contested",
                          OPS, False)


if __name__ == "__main__":
    unittest.main()
