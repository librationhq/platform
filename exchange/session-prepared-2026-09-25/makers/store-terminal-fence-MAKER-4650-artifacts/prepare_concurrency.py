*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
p=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_store_terminal_holds.py')
s=p.read_text();extra=Path(__file__).with_name('concurrency_tests.txt').read_text();assert 'def _thread(' not in s;s=s.replace('if __name__ == "__main__":',extra+'if __name__ == "__main__":');p.write_text(s)
