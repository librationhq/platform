"""THE ATTACK ON #865, ROUND THREE (updated for issue #814 / migration 0169):
A NON-`pg_read_all_stats` ROLE (`spine_app` / plain reader) ENFORCES THE
PER-CARD FENCE WITHOUT EVER READING `pg_stat_activity`.

Migration 0169 retires `appeal._POLL` (`pg_stat_activity` / `pg_locks`) and
replaces it with per-card advisory locks + `pg_trigger` verification. A plain
non-superuser role without `pg_read_all_stats`:
  1. verifies all three 0169 `ENABLE ALWAYS` triggers cleanly (`pg_trigger`);
  2. is NEVER blocked by another login's unrelated open transaction; and
  3. STILL fences another login's uncommitted pre-open write on her card
     (`503 card_busy`, then `403 contested` on commit).

Every identity is fictional."""
import json
import os
import unittest
import uuid
from unittest import mock

from packages.spine.tests import db_util
from packages.spine.tests import test_appeal_act_keeper as keeper

T1, OPS = keeper.T1, keeper.OPS
READER = "r3_fictional_plain_reader"


class TheFoldsReaderIsBlindNotRefused(keeper._Keeper):

    def _app_dsn(self):
        self._q("ALTER ROLE spine_app LOGIN PASSWORD 'r3-fence-test'")
        self.addCleanup(self._q, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        return (f"postgresql://spine_app:r3-fence-test@127.0.0.1:"
                f"{db_util.PORT}/postgres")

    def test_F1_a_reader_without_read_all_stats_waits_for_or_refuses_another_login_s_transaction(self):  # noqa: E501
        """Issue #814 / migration 0169: a plain role without `pg_read_all_stats`
        (1) verifies all three 0169 triggers via `_assert_card_fence_kept`,
        (2) answers 200 OK on `spine_app` while another login holds an
            unrelated open transaction, and
        (3) refuses `503 card_busy` (then `403 contested` on commit) against
            another login's uncommitted pre-open write on her card."""
        from packages.spine import appeal
        self._q(f"CREATE ROLE {READER} NOLOGIN")
        self.addCleanup(self._q, f"DROP ROLE {READER}")

        # 1. Plain role without pg_read_all_stats passes _assert_card_fence_kept
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            cur.execute(f"SET LOCAL ROLE {READER}")
            appeal._assert_card_fence_kept(cur)

        # 2. On spine_app (no pg_read_all_stats), unrelated owner tx never blocks
        self.enterContext(mock.patch.dict(
            os.environ, {"SPINE_DATABASE_URL": self._app_dsn()}))
        mine, aid = self._held("f1-app-unrelated")
        unrelated = keeper._owner_session(in_transaction=True)
        self.addCleanup(unrelated.close)
        unrelated.execute("SELECT now()")
        self.assertEqual(self._answer(OPS, aid).status_code, 200)
        unrelated.rollback()

        # 3. On spine_app, another login's uncommitted pre-open write IS fenced!
        self._on_call(OPS)
        mine2 = self._report("f1-app-fenced")
        act = keeper._owner_session(in_transaction=True)
        self.addCleanup(act.close)
        act.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, 'notice.approved', %s)",
            (T1, mine2["card_id"], json.dumps({
                "notice_id": str(uuid.uuid4()),
                "_actor": {"type": "human", "ref": OPS}})))
        aid2 = self._contest(mine2)["appeal_id"]
        r = self._answer(OPS, aid2)
        self.assertEqual((r.status_code, r.json()["detail"]["code"]),
                         (503, "card_busy"), r.text)
        act.commit()
        self._refused(self._answer(OPS, aid2), 403, "contested", OPS, False)
