*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib,subprocess
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path(__file__).parent; B='3a1c4021734d4eb02f7c47e78657bf5be7237631'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def sha(b):return hashlib.sha256(b).hexdigest()
changes=json.loads((E.parent/'stranger-stage1-artifacts/plumbing-edits.json').read_text())
rows=[]
for change in changes:
 n=change['path'];old=git('show',B+':'+n);new=(W/n).read_bytes();assert old==new;rows.append({'path':n,'sha256':sha(new),'unchanged_from_original_stage1':True})
old=json.loads(git('show',B+':tools/stranger_sources.json'));new=json.loads((W/'tools/stranger_sources.json').read_bytes());changed=[k for k,v in old['files'].items() if new['files'][k]!=v];assert set(changed)=={'tools/stranger.py','packages/spine/tests/stranger_capture.py'}
assert old['required_ids']==new['required_ids']
for n,h in new['files'].items():assert sha((W/n).read_bytes())==h
(E/'source-boundaries.json').write_text(json.dumps({'six_fixtures':rows,'contract_changed_keys':changed,'all_14_contract_sources_match':True},indent=2)+'\n')
(E/'cure.diff').write_bytes(git('diff',B,'--'))
(E/'cure-numstat.txt').write_bytes(git('diff','--numstat',B,'--'))
for name in git('diff','--name-only',B,'--').decode().splitlines():
 p=E/'final-source'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((W/name).read_bytes())
for n in ('focused','python312','source-preservation','archmap','diff-check'):
 b=(E/(n+'.log')).read_text();assert b.endswith('exit=0\n'),n
print(json.dumps({'changed':git('diff','--name-only',B,'--').decode().splitlines(),'contract_changed_keys':changed,'fixtures_unchanged':len(rows)},indent=2))
