*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast
p=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_store_terminal_holds.py');s=p.read_text();i=s.index('    def test_serializable_old_snapshot');a=s[:i];b=s[i:].replace('''                with fresh.transaction():
                    self._aud(fresh, card)''','''                with fresh.transaction():
                    fresh.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
                    self._aud(fresh, card)''',1);p.write_text(a+b);ast.parse(a+b)
Path(__file__).with_name('baseline-test-source.py').write_text(a+b)
