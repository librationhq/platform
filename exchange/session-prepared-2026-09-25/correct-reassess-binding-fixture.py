*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
p=Path('~/.codex/worktrees/records-part14/Libration AI Platform/packages/spine/tests/test_reassess_identity.py')
a=p.read_text()
old='''        case, other = self._make(), self._make()
        self.conn.execute("UPDATE spine.notices SET approval_id=%s WHERE "
                          "tenant_id=%s AND notice_id=%s",
                          (other["approval"], T1, case["notice"]))'''
new='''        import psycopg
        signed, other = self._make(), self._make()
        # The immutable-content guard forbids replacing an existing signature.
        # Keep that measured protection; never disable it to forge the fixture.
        with self.assertRaises(psycopg.errors.RaiseException):
            self.conn.execute("UPDATE spine.notices SET approval_id=%s WHERE "
                              "tenant_id=%s AND notice_id=%s",
                              (other["approval"], T1, signed["notice"]))
        # Malformed association at the mutable draft boundary, using an actual
        # other-card approval. This SQL fixture is not a normal approval act.
        case = self._make(approve=False)
        self.conn.execute("UPDATE spine.notices SET state='approved', approval_id=%s "
                          "WHERE tenant_id=%s AND notice_id=%s",
                          (other["approval"], T1, case["notice"]))'''
assert a.count(old)==1;p.write_text(a.replace(old,new));compile(p.read_text(),str(p),'exec')
print('Preserved signed-notice guard as an assertion; malformed mutable-draft association separately labeled. No immutable data or guard edit.')
