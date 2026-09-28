*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
p=w/'packages/spine/notify/reassess.py';s=p.read_text().replace('SELECT card_id, harm_correction FROM spine.notices','SELECT card_id, harm_correction, audience_idx FROM spine.notices',1).replace('if (locked.card_id != str(card_id) or locked.harm_correction','if (locked.card_id != str(card_id) or locked.harm_correction\n                        or locked.audience_idx != bound[2]',1);p.write_text(s)
p=w/'packages/spine/tests/test_writer_order.py';s=p.read_text();a=s.index('    def test_changed_parent_after_locator');b=s.index('    def test_seat_and_protect',a);block=s[a:b].replace('for act in ("approve", "end"):','for act in ("approve", "end", "reassess"):').replace('''                _, new_card, _ = self._drafted("res", routed=True)
                writer''','''                _, new_card, _ = self._drafted("res", routed=True)
                if act == "reassess":
                    record_approval(self.conn, tenant_id=T1, notice_id=notice,
                                    approver_ref="ops-lead", reason="the hall is dark")
                writer''').replace('''                    return reject_notice(writer, tenant_id=T1, notice_id=notice,''','''                    if act == "reassess":
                        return reassess_notice(writer, tenant_id=T1, card_id=old_card,
                                               notice_id=notice, entities=["space-d6-res"],
                                               now=NOW, criteria_version="criteria/moved-parent")
                    return reject_notice(writer, tenant_id=T1, notice_id=notice,''').replace('''                self.assertTrue(reached.wait(8))
                # Ordinary''','''                self.assertTrue(reached.wait(8))
                # Reassessment has now committed its independent assessment.
                old_before, new_before = self._readback(old_card), self._readback(new_card)
                # Ordinary''').replace('''(notice,)).fetchone()[0], "draft")''','''(notice,)).fetchone()[0],
                                 "approved" if act == "reassess" else "draft")''');s=s[:a]+block+s[b:];p.write_text(s)
