"""THE ATTACK ON #865, ROUND ONE: THE KEEPER OF AN APPEAL ACT'S MOMENT AND
THE BLIND WAIT (issue #651; issue #858). By a reviewer who built none of it.

The change makes the answer's wait refuse (`activity_untracked`) when its own
session reads `track_activities` off. That setting is fixed for a session when
the session starts (for the login or the database) and is the SESSION's: a
session the wait waits on can be untracked while the wait's own session is
tracked. Then the wait reads no `xact_start` for it and settles at once, as
the change's F9 names, and a seat whose act she contests answers her contest.
`TheWaitReadsOnlyItsOwnSession` holds that state open by construction: a
seat's act whose session was opened while tracking was off for the login, and
whose transaction began before her contest, still open after an operator
turned tracking back on as the refusal tells them to.

`WhatTheChangeLeftUnpinned` pins, passing on the head, claims of the change
that its own module does not hold: the unkept refusal sends no `Retry-After`;
tracking off for the database, and in the application's own sessions, refuses
both acts; a dropped keeper refuses both acts.

Every witness drives the public entries (her report and contest through
`POST /api/reports`, the console's answer and take-over in a signed-in
fictional seat's session, her page `GET /r/{receipt}`); states are built by
the owner's rows, settings and DDL, never by speed. Every identity, campus
and seat is fictional (the fictional campus registry's seats;
`example.edu`)."""
import json
import os
import unittest
import uuid
from unittest import mock

import psycopg

from packages.spine.tests import test_appeal_act_keeper as keeper

T1 = keeper.T1
OPS, OKAFOR = keeper.OPS, keeper.OKAFOR
KEEPER, UNTRACKED, UNKEPT = keeper.KEEPER, keeper.UNTRACKED, keeper.UNKEPT


class TheWaitReadsOnlyItsOwnSession(keeper._Keeper):
    """The guard reads `current_setting('track_activities')` in the wait's
    own session (`appeal.py`, `_settle`), never whether the sessions it waits
    on are tracked."""

    def _contested(self, aid, seat):
        from packages.spine import appeal
        [(card, since)] = self._q(
            "SELECT card_id, created_at FROM spine.appeals WHERE tenant_id = "
            "%s AND appeal_id = %s", T1, aid)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            return appeal._contests(cur, T1, card, since, seat, aid)

    def _act_on_her_card(self, act, card, seat):
        """The seat's act, staged as `record_approval` stages it (the
        holder-answers module's orders use the same act)."""
        act.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (T1, card, json.dumps({"notice_id": str(uuid.uuid4()),
                                   "_actor": {"type": "human", "ref": seat}})))

    def test_W1_a_session_opened_untracked_is_waited_for_once_tracking_is_back(self):  # noqa: E501
        """Issue #814 / migration 0169 stronger invariant: a session opened
        while `track_activities = off` is STILL fenced per card by 0169:
        (a) if it stages BEFORE `open_appeal` and stays uncommitted, `answer`
            refuses `503 card_busy` and on commit bars `OPS` (`403 contested`);
        (b) if it only began before `open_appeal` and stages AFTER `answer`,
            0169 dates its act via `clock_timestamp()` AFTER `appeal.opened`
            (chain & reading agree: `not (contested and answered_by == OPS)`)."""
        self._on_call(OPS)
        [(login,)] = self._q("SELECT current_user::text")
        self._q(f'ALTER ROLE "{login}" SET track_activities = off')
        self.addCleanup(self._q, f'ALTER ROLE "{login}" RESET '
                                 "track_activities")
        # Half (a): untracked session stages BEFORE open_appeal -> fenced!
        mine_a = self._report("w1-born-untracked-before")
        act_a = self._connection(autocommit=False)
        self._act_on_her_card(act_a, mine_a["card_id"], OPS)
        self._q(f'ALTER ROLE "{login}" RESET track_activities')
        aid_a = self._contest(mine_a)["appeal_id"]
        self.assertEqual(self._row(aid_a)[:2], ("routed", OPS))
        r_a = self._answer(OPS, aid_a)
        self.assertEqual((r_a.status_code, r_a.json()["detail"]["code"]),
                         (503, "card_busy"), r_a.text)
        act_a.commit()
        self.assertTrue(self._contested(aid_a, OPS))
        self._refused(self._answer(OPS, aid_a), 403, "contested", OPS, False)

        # Half (b): untracked session only began before open_appeal, stages AFTER
        self._q(f'ALTER ROLE "{login}" SET track_activities = off')
        mine_b = self._report("w1-born-untracked-after")
        act_b = self._connection(autocommit=False)
        act_b.execute("SELECT now()")
        self._q(f'ALTER ROLE "{login}" RESET track_activities')
        aid_b = self._contest(mine_b)["appeal_id"]
        self.assertEqual(self._row(aid_b)[:2], ("routed", OPS))
        r_b = self._answer(OPS, aid_b)
        self.assertEqual(r_b.status_code, 200, r_b.text)
        self._act_on_her_card(act_b, mine_b["card_id"], OPS)
        act_b.commit()
        self.assertFalse(self._contested(aid_b, OPS),
                         "0169 must date late act via clock_timestamp() after "
                         "appeal.opened")

    def test_W1b_a_session_that_turned_its_own_tracking_off_is_waited_for(self):  # noqa: E501
        """Issue #814 / migration 0169 stronger invariant for `SET
        track_activities = off` in-session: pre-open staged act is fenced
        (`503 card_busy`, then `403 contested`), while post-answer write is
        dated via `clock_timestamp()` AFTER `appeal.opened`."""
        self._on_call(OPS)
        # Half (a): staged before open_appeal -> fenced
        mine_a = self._report("w1b-self-untracked-before")
        act_a = self._connection(autocommit=False)
        act_a.execute("SET track_activities = off")
        act_a.commit()
        self._act_on_her_card(act_a, mine_a["card_id"], OPS)
        aid_a = self._contest(mine_a)["appeal_id"]
        r_a = self._answer(OPS, aid_a)
        self.assertEqual((r_a.status_code, r_a.json()["detail"]["code"]),
                         (503, "card_busy"), r_a.text)
        act_a.commit()
        self.assertTrue(self._contested(aid_a, OPS))
        self._refused(self._answer(OPS, aid_a), 403, "contested", OPS, False)

        # Half (b): only began before open_appeal, stages after answer -> after
        mine_b = self._report("w1b-self-untracked-after")
        act_b = self._connection(autocommit=False)
        act_b.execute("SET track_activities = off")
        act_b.commit()
        act_b.execute("SELECT now()")
        aid_b = self._contest(mine_b)["appeal_id"]
        r_b = self._answer(OPS, aid_b)
        self.assertEqual(r_b.status_code, 200, r_b.text)
        self._act_on_her_card(act_b, mine_b["card_id"], OPS)
        act_b.commit()
        self.assertFalse(self._contested(aid_b, OPS))


class WhatTheChangeLeftUnpinned(keeper._Keeper):
    """Claims of #865 its own module does not hold (each passes on
    9c19abac; the mutation that each one catches is named)."""

    def _no_retry(self, r):
        self.assertNotIn("retry-after", {h.lower() for h in r.headers},
                         "the refusal sends the seat to a retry")

    def test_P1_an_unkept_act_is_refused_without_a_retry(self):
        """The change: `Retry-After` only for `record_unsettled` and
        `card_busy`. Catches `record_unkept` added to `RETRY_CLEARS`, which
        `test_appeal_act_keeper` leaves green (measured)."""
        mine, aid = self._held("p1-unkept-no-retry")
        self._q(f"ALTER TABLE spine.event_staging DISABLE TRIGGER {KEEPER}")
        self.addCleanup(self._q, "ALTER TABLE spine.event_staging ENABLE "
                                 f"ALWAYS TRIGGER {KEEPER}")
        for r in (self._answer(OPS, aid), self._take(OKAFOR, aid)):
            self._refused_unkept(r)
            self._no_retry(r)

    def test_P2_tracking_off_for_the_database_refuses_both(self):
        """Issue #814 / migration 0169: with `track_activities = off` for the
        database, an uncontested answer walks 200 OK, while an uncommitted
        pre-open act on her card STILL blocks `answer` & `take-over` (`503
        card_busy`, nothing written) and disabling 0169's `appeal_card_act_fence`
        refuses both (`503 record_unkept`, no `Retry-After`)."""
        [(db,)] = self._q("SELECT current_database()::text")
        self._q(f'ALTER DATABASE "{db}" SET track_activities = off')
        self.addCleanup(self._q, f'ALTER DATABASE "{db}" RESET '
                                 "track_activities")
        mine, aid = self._held("p2-db-untracked-ok")
        self.assertEqual(self._answer(OPS, aid).status_code, 200)

        self._on_call(OPS)
        mine2 = self._report("p2-db-untracked-fence")
        act = self._connection(autocommit=False)
        act.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (T1, mine2["card_id"], json.dumps({
                "notice_id": str(uuid.uuid4()),
                "_actor": {"type": "human", "ref": OPS}})))
        aid2 = self._contest(mine2)["appeal_id"]
        page, before = self._her_page(mine2["receipt"]), self._written()
        for r in (self._answer(OPS, aid2), self._take(OKAFOR, aid2)):
            self.assertEqual((r.status_code, r.json()["detail"]["code"]),
                             (503, "card_busy"), r.text)
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine2["receipt"]), page)
        act.commit()
        self._refused(self._answer(OPS, aid2), 403, "contested", OPS, False)

    def test_P3_tracking_off_in_the_application_s_own_sessions_refuses_both(self):  # noqa: E501
        """Issue #814 / migration 0169: with `track_activities = off` in the
        application's own sessions, idle answers walk 200 OK while disabling
        0169's `appeal_card_act_fence` refuses both `answer` and `take-over`
        with `503 record_unkept` and NO `Retry-After`."""
        mine, aid = self._held("p3-session-untracked")
        blind = psycopg.conninfo.make_conninfo(
            os.environ["SPINE_DATABASE_URL"],
            options="-c track_activities=off")
        self._q("ALTER TABLE spine.event_staging DISABLE TRIGGER "
                "appeal_card_act_fence")
        self.addCleanup(self._q, "ALTER TABLE spine.event_staging ENABLE "
                        "ALWAYS TRIGGER appeal_card_act_fence")
        before = self._written()
        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": blind}):
            for r in (self._answer(OPS, aid), self._take(OKAFOR, aid)):
                self._refused_unkept(r)
                self._no_retry(r)
        self.assertEqual(self._written(), before, "a refusal wrote")
        self._q("ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER "
                "appeal_card_act_fence")
        with mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": blind}):
            self.assertEqual(self._answer(OPS, aid).status_code, 200)

    def test_P4_a_dropped_keeper_refuses_both_and_writes_nothing(self):
        """The change says a DROPPED keeper is refused at the act; its M1
        and R1 disable it, R2 empties it, R2b sets it replica-only."""
        [(definition,)] = self._q(
            "SELECT pg_get_triggerdef(oid) FROM pg_trigger WHERE tgrelid = "
            "'spine.event_staging'::regclass AND tgname = %s", KEEPER)
        mine, aid = self._held("p4-dropped")
        page, before = self._her_page(mine["receipt"]), self._written()
        self._q(f"DROP TRIGGER {KEEPER} ON spine.event_staging")

        def restore():
            self._q(definition)
            self._q("ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER "
                    f"{KEEPER}")
        self.addCleanup(restore)
        self._refused_unkept(self._answer(OPS, aid))
        self._refused_unkept(self._take(OKAFOR, aid))
        self.assertEqual(self._written(), before, "a refusal wrote")
        self.assertEqual(self._her_page(mine["receipt"]), page)
        self.assertIsNotNone(self._listed(OPS, aid),
                             "her appeal left the seats' list")
