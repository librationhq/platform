*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
p=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/tests/test_writer_order.py')
x=Path(__file__).with_name('extra_tests.txt').read_text()
s=p.read_text();s=s.replace('\n\nif __name__ == "__main__":','\n\n'+x+'\nif __name__ == "__main__":');p.write_text(s)
