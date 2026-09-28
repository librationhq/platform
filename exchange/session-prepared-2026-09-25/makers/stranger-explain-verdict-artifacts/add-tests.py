*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
E=Path(__file__).parent;W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');p=W/'packages/spine/tests/test_stranger.py';s=p.read_text();marker="if __name__ == '__main__':";assert s.count(marker)==1;p.write_text(s.replace(marker,(E/'additive-tests.txt').read_text()+'\n'+marker))
