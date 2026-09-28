*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,hashlib,json,ast
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
base='7acd5fd66d79cf45c97e04146c090835837ce603'
assert g('rev-parse','HEAD')==base and not g('status','--porcelain')
p=w/'packages/spine/tests/test_governed_handoff_races.py';old=p.read_bytes()
addition=r'''
    def test_corrupt_original_entry_digest_refuses_lookup_and_accept(self):
        # This owned-file fault injection tests inconsistent evidence, not an
        # application writer's ability to bypass immutable-history triggers.
        lawful = self.accept()
        self.assertEqual(lawful.status, "accepted")
        self.assertEqual(self.lookup().receipt, lawful.receipt)
        corrupted = json.loads(encoded(lawful.receipt))
        corrupted["entry"]["entry_at_db"] = "2026-01-01T00:00:30Z"
        self.assertEqual(corrupted["receipt_sha256"],
                         lawful.receipt["receipt_sha256"])
        self.assertNotEqual(corrupted["entry"], lawful.receipt["entry"])
        with closing(sqlite3.Connection(self.path)) as conn:
            trigger_sql = conn.execute(
                "SELECT sql FROM sqlite_master WHERE type='trigger' "
                "AND name='receipts_update_refused'").fetchone()[0]
            conn.execute("DROP TRIGGER receipts_update_refused")
            conn.execute("UPDATE receipts SET receipt=? WHERE attempt_id=?",
                         (encoded(corrupted), self.request["attempt_id"]))
            conn.execute(trigger_sql)
            conn.commit()
            self.assertEqual(conn.execute(
                "SELECT sql FROM sqlite_master WHERE type='trigger' "
                "AND name='receipts_update_refused'").fetchone()[0], trigger_sql)
        before = self.rows()
        for name, operation in (("lookup", self.lookup), ("accept", self.accept)):
            with self.subTest(operation=name):
                result = operation()
                self.assertEqual(result.status, "conflict")
                self.assertIsNone(result.receipt)
                self.assertEqual(self.rows(), before)
'''
new=old+addition.encode();ast.parse(new);assert new.startswith(old);p.write_bytes(new)
maptext=subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w);(w/'ARCHITECTURE_MAP.md').write_bytes(maptext)
assert set(g('diff','--name-only').splitlines())=={'packages/spine/tests/test_governed_handoff_races.py','ARCHITECTURE_MAP.md'}
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
subprocess.run(['git','-C',str(w),'add','--','packages/spine/tests/test_governed_handoff_races.py','ARCHITECTURE_MAP.md'],check=True,capture_output=True)
num=g('diff','--cached','--numstat');msg=s/'governed-fake-digest-witness.commit'
msg.write_text('test: refuse corrupted handoff receipt metadata on recovery\n\nPR86 adds a lawful receipt control and canonical metadata corruption with its original stale digest. Public lookup and accept must both refuse and conserve the owned store. All earlier tests and product bytes remain exact; finite runtime and independent rechecks follow.\n\nWork manifest (Git numstat):\n'+num+'\n\nLanding-Basis: founder 2026-09-29 · live continuation, PR86 bounded fictional receipt witness\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not g('status','--porcelain')
r={'source':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'base':base,'old_test_prefix_bytes':len(old),'prefix_exact':True,'test_sha256':hashlib.sha256(new).hexdigest(),'numstat':num,'product_unchanged':not g('diff','--name-only',base,'HEAD','--','packages/spine/triage/handoff_fake.py'),'runtime':'unrun'}
(s/'governed-fake-digest-witness-source.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
