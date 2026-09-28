*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
p=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_writer_order.py')
s=p.read_text().replace('''        # Raise at the real post-INSERT boundary to exercise transaction
        # rollback, not a replacement lock or fabricated SQL result.''','''        # Raise after the actual protect UPDATE to exercise rollback of both
        # writes, not a replacement lock or fabricated SQL result.''').replace('''            if query.startswith("INSERT INTO spine.audiences"):
                writer.after_sql = None
                raise RuntimeError("caller abandoned the seating act")''','''            if query.startswith("UPDATE spine.cards SET protect ="):
                writer.after_sql = None
                raise RuntimeError("caller abandoned the seating act")''').replace('"real_insert_then_exception"','"real_slot_and_move_then_exception"')
x='''    def test_reassessment_cannot_replace_a_newer_baseline_approval(self):
        notice, card, _ = self._drafted("res", routed=True)
        original = record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                   approver_ref="ops-lead", reason="the hall is dark")
        writer = self._conn()
        reached, release = self._pause(
            writer, "SELECT card_id, audience_idx, harm_correction FROM spine.notices")
        a, oa = self._start(lambda: reassess_notice(
            writer, tenant_id=T1, card_id=card, notice_id=notice,
            entities=["space-d6-res"], now=NOW, criteria_version="criteria/first-relook"))
        self.assertTrue(reached.wait(8))
        reassess_notice(self.conn, tenant_id=T1, card_id=card, notice_id=notice,
                        entities=["space-d6-res"], now=NOW,
                        criteria_version="criteria/newer-relook")
        newer = record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                approver_ref="ops-lead", reason="the new audience was reviewed")
        self.assertNotEqual(original, newer)
        before = self._readback(card)
        release.set()
        self._join(a)
        got = self._record("newer_baseline", "assessment_then_new_ceremony",
                           {"older_reassessment": oa}, card)
        self.assertIsInstance(oa.get("error"), ValueError)
        self.assertEqual(got, before)
        self.assertEqual(got["notices"], [("approved", newer)])
        self.assertEqual(got["approvals"], 2)
        self.assertEqual(got["snapshots"], 3)
        self.assertEqual(got["seals"].get("impact.reassessed"), 1)

'''
s=s.replace('if __name__ == "__main__":',x+'if __name__ == "__main__":');p.write_text(s)
