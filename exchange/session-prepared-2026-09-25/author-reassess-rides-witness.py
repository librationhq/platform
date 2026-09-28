*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import hashlib,json,subprocess
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');p=w/'packages/spine/tests/test_reassess_rides_order.py'
assert not p.exists();assert subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()=='425afb52904cb20c3d80e78440d21ded4b5e44f3'
p.write_text('''"""Rides records belong to the approval that still stands at recording.

Two real autocommit connections and actual SQL progress barriers establish the
orders. No query result, lock or producer is substituted. Independent assessment
is retained on a late refusal. Caller-owned transaction rollback is a separate
profile. Direct-SQL inconsistent parents and broad isolation claims are excluded.
"""
import json
import threading
import unittest
import uuid
from datetime import timedelta

import psycopg

from packages.spine.notify.compose import record_approval
from packages.spine.notify.lifecycle import complete_protect, withdraw_from_approved_notice
from packages.spine.notify.reassess import reassess_notice
from packages.spine.protect import discharge_audience
from packages.spine.tests import test_writer_order as fixture

T1, NOW = fixture.T1, fixture.NOW


class ReassessRidesOrder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture.WriterOrder.setUpClass.__func__(cls)

    # Reuse only existing helpers, never inherit/discover their test methods.
    setUp = fixture.WriterOrder.setUp
    _close = fixture.WriterOrder._close
    _conn = fixture.WriterOrder._conn
    _start = fixture.WriterOrder._start
    _pause = fixture.WriterOrder._pause
    _wait_or_done = fixture.WriterOrder._wait_or_done
    _join = fixture.WriterOrder._join
    _drafted = fixture.WriterOrder._drafted
    _record = fixture.WriterOrder._record

    def _case(self):
        notice, card, _ = self._drafted("res", routed=True)
        approval = record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                   approver_ref="ops-lead", reason="the fictional hall is dark")
        self.conn.execute(
            "INSERT INTO spine.memberships (tenant_id,member_ref,entity_ref,relation,"
            "valid_from,source,as_of,mirrored_at) VALUES "
            "(%s,%s,'space-d6-res','residence',%s,'sis.housing',%s,%s)",
            (T1, "rides-"+uuid.uuid4().hex, NOW-timedelta(days=30),
             NOW-timedelta(hours=1), NOW))
        return notice, card, str(approval)

    def _rides(self, conn, notice, card):
        return reassess_notice(conn, tenant_id=T1, card_id=card, notice_id=notice,
                               entities=["space-d6-res"], now=NOW)

    def _withdraw(self, conn, notice):
        return withdraw_from_approved_notice(
            conn, tenant_id=T1, notice_id=notice, actor_ref="ops-lead",
            reason="the fictional guidance is no longer approved")

    def _readback(self, card):
        got = fixture.WriterOrder._readback(self, card)
        got["deltas"] = self.conn.execute(
            "SELECT kind,direction,delta,cause,ratified_by FROM spine.impact_deltas "
            "WHERE tenant_id=%s AND card_id=%s ORDER BY delta_id", (T1, card)).fetchall()
        got["reassessments"] = self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id=%s "
            "AND card_id=%s AND literal='impact.reassessed' ORDER BY staging_seq",
            (T1, card)).fetchall()
        return got

    def _stale_loses(self, winner):
        notice, card, original = self._case()
        writer = self._conn()
        reached, release = self._pause(
            writer, "SELECT membership_id::text, member_ref FROM spine.memberships",
            when="after_sql")
        thread, result = self._start(lambda: self._rides(writer, notice, card))
        self.assertTrue(reached.wait(8), "real approved-people query was not reached")
        assessed = self._readback(card)
        self.assertEqual(assessed["snapshots"], 2)
        self.assertEqual(assessed["deltas"], [])
        self.assertEqual(assessed["reassessments"], [])
        if winner == "approval":
            reassess_notice(self.conn, tenant_id=T1, card_id=card, notice_id=notice,
                            entities=["space-d6-res"], now=NOW,
                            criteria_version="criteria/rides-new-ceremony")
            newer = record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                    approver_ref="ops-lead", reason="the newer audience was reviewed")
            self.assertNotEqual(original, str(newer))
        else:
            self._withdraw(self.conn, notice)
            if winner == "completion":
                discharge_audience(self.conn, tenant_id=T1, card_id=card,
                                   audience_idx=0, actor_ref="ops-lead",
                                   reason="no guidance remains owed for the fictional hall")
        before = self._readback(card)
        if winner == "approval":
            self.assertEqual(before["notices"], [("approved", str(newer))])
            self.assertEqual(len(before["reassessments"]), 1)
        else:
            self.assertEqual(before["notices"], [("withdrawn", None)])
        if winner == "completion":
            self.assertEqual(before["state"][1], "protect_complete")
            self.assertEqual(before["audiences"], [(0, "discharged")])
        release.set()
        self._join(thread)
        got = self._record("rides_loses_"+winner, "after_actual_identity_query",
                           {"older_rides": result}, card)
        self.assertIsInstance(result.get("error"), ValueError)
        self.assertIn("changed under this reassessment", str(result["error"]))
        self.assertEqual(got, before, "stale classification appended after the winner")

    def test_rides_cannot_record_against_a_replaced_approval(self):
        self._stale_loses("approval")

    def test_rides_cannot_record_after_a_named_withdrawal(self):
        self._stale_loses("withdrawal")

    def test_lawful_withdrawal_and_discharge_win_before_rides_recording(self):
        self._stale_loses("completion")

    def test_rides_holds_parent_before_later_withdrawal_then_both_commit(self):
        notice, card, _ = self._case()
        writer, later = self._conn(), self._conn()
        reached, release = self._pause(
            writer, "SELECT base, protect FROM spine.cards", when="after_sql")
        first, old = self._start(lambda: self._rides(writer, notice, card))
        self.assertTrue(reached.wait(8), "rides did not acquire the real parent lock")
        second, ended = self._start(lambda: self._withdraw(later, notice))
        progress = self._wait_or_done(later, writer, ended)
        release.set()
        self._join(first, second)
        got = self._record("rides_wins_then_withdrawal", progress,
                           {"rides": old, "withdrawal": ended}, card)
        self.assertEqual(progress, "blocked_by_first")
        self.assertNotIn("error", old)
        self.assertNotIn("error", ended)
        self.assertEqual(old["value"]["classification"], "rides")
        self.assertEqual(got["notices"], [("withdrawn", None)])
        self.assertEqual(len(got["deltas"]), 1)
        self.assertEqual(got["deltas"][0][:2], ("reassessed", "addition"))
        self.assertEqual(len(got["reassessments"]), 1)
        self.assertEqual(got["reassessments"][0][0]["classification"], "rides")

    def test_parent_evaluation_then_withdrawal_blocks_and_refuses_rides_in_both_roles(self):
        for role in ("postgres", "spine_app"):
            with self.subTest(role=role):
                notice, card, _ = self._case()
                writer, parent = self._conn(role), self._conn(role)
                reached, release = self._pause(
                    writer, "SELECT membership_id::text, member_ref FROM spine.memberships",
                    when="after_sql")
                a, older = self._start(lambda: self._rides(writer, notice, card))
                self.assertTrue(reached.wait(8))
                ready, go = threading.Event(), threading.Event()
                self.releases.append(go)

                def parent_first():
                    with parent.transaction(), parent.cursor() as cur:
                        self.assertFalse(complete_protect(cur, tenant_id=T1, card_id=card))
                        ready.set()
                        self.assertTrue(go.wait(10))
                        return self._withdraw(parent, notice)

                b, winner = self._start(parent_first)
                self.assertTrue(ready.wait(8))
                release.set()
                progress = self._wait_or_done(writer, parent, older)
                go.set()
                self._join(a, b)
                got = self._record("rides_parent_first_"+role, progress,
                                   {"rides": older, "parent": winner}, card)
                self.assertEqual(progress, "blocked_by_first")
                self.assertNotIn("error", winner)
                self.assertIsInstance(older.get("error"), ValueError)
                self.assertEqual(got["notices"], [("withdrawn", None)])
                self.assertEqual(got["snapshots"], 2)
                self.assertEqual(got["deltas"], [])
                self.assertEqual(got["reassessments"], [])

    def test_caller_owned_transaction_controls_commit_and_rollback(self):
        for commit in (False, True):
            with self.subTest(commit=commit):
                notice, card, approval = self._case()
                writer = self._conn()
                before = self._readback(card)
                with writer.transaction():
                    out = self._rides(writer, notice, card)
                    self.assertEqual(out["classification"], "rides")
                    # The other connection sees neither new record before commit.
                    self.assertEqual(self._readback(card), before)
                    self.assertEqual(writer.execute(
                        "SELECT count(*) FROM spine.impact_deltas WHERE tenant_id=%s "
                        "AND card_id=%s", (T1, card)).fetchone()[0], 1)
                    if not commit:
                        raise psycopg.Rollback()
                got = self._record("rides_outer_commit" if commit else "rides_outer_rollback",
                                   "caller_transaction", {"returned": {"value": out}}, card)
                if not commit:
                    self.assertEqual(got, before)
                else:
                    self.assertEqual(got["notices"], [("approved", approval)])
                    self.assertEqual(got["snapshots"], before["snapshots"]+1)
                    self.assertEqual(len(got["deltas"]), 1)
                    self.assertEqual(len(got["reassessments"]), 1)
                    self.assertEqual(got["deltas"][0][2]["snapshot_id"], out["snapshot_id"])
                    self.assertEqual(got["reassessments"][0][0]["snapshot_id"], out["snapshot_id"])
''')
compile(p.read_text(),str(p),'exec');print(json.dumps({'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'product_sha256':hashlib.sha256((w/'packages/spine/notify/reassess.py').read_bytes()).hexdigest()}))
s=Path(__file__).parent;wrapper=s/'run-reassess-rides-owned.py';assert not wrapper.exists()
text=(s/'run-reassess-identity-owned-r2.py').read_text().replace('/worktrees/records-part14/','/worktrees/platform-landing/').replace("w/'packages/spine/tests/test_reassess_identity.py'","w/'packages/spine/tests/test_reassess_rides_order.py'")
wrapper.write_text(text)
