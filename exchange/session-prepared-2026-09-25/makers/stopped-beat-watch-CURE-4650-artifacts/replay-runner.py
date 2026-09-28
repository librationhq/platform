*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib
repo='~/.codex/worktrees/percard-sort-door/Libration AI Platform'
base='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
old_head='e956e6bea110c7aca1cac93701923a1b8abb0d2f'
branch='codex/stopped-beat-watch-cure-4650'
folder=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
def git(*args):
 return subprocess.check_output(['git','-C',repo,*args],text=True).strip()
assert git('status','--porcelain')==''
assert git('rev-parse','HEAD')==old_head
assert git('rev-parse','codex/stopped-beat-watch')==old_head
commits=git('rev-list','--reverse',base+'..'+old_head).splitlines()
assert len(commits)==5
reports=[folder/'makers/stopped-beat-watch-MAKER-4650.md',folder/'doors/stopped-beat-watch-DOOR-4651.md']
report_hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in reports}
print(git('switch','-c',branch,base),flush=True)
mapping=[]
for old in commits:
 git('cherry-pick','--no-commit',old)
 result=git('commit','-C',old,'--trailer','Landing-Basis: unattended · rulings 89 99 100 · PR-32 local source preparation pending independent review; declaration replay preserving prior source')
 new=git('rev-parse','HEAD')
 oldtree=git('rev-parse',old+'^{tree}')
 newtree=git('rev-parse',new+'^{tree}')
 assert oldtree==newtree,(old,new,oldtree,newtree)
 assert git('status','--porcelain')==''
 # -C must preserve author identity/date as well as existing attribution.
 assert git('show','-s','--format=%an%n%ae%n%aI',old)==git('show','-s','--format=%an%n%ae%n%aI',new)
 oldmessage=git('show','-s','--format=%B',old)
 newmessage=git('show','-s','--format=%B',new)
 parsed=subprocess.check_output(['git','-C',repo,'interpret-trailers','--parse'],input=newmessage,text=True)
 assert 'Co-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>' in parsed
 assert 'Codex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094' in parsed
 assert 'Landing-Basis: unattended' in parsed
 record=dict(original=old,replayed=new,original_tree=oldtree,replayed_tree=newtree,tree_equal=True,author_preserved=True,parsed_trailers=parsed,commit_output=result)
 mapping.append(record)
 Path('/private/tmp/worker4650-cure-replay.json').write_text(json.dumps(dict(base=base,original_head=old_head,branch=branch,mapping=mapping,preserved_report_hashes=report_hashes),indent=2))
 print(json.dumps(record),flush=True)
assert git('rev-parse','codex/stopped-beat-watch')==old_head
for p in reports:
 assert hashlib.sha256(p.read_bytes()).hexdigest()==report_hashes[str(p)]
print('ALL FIVE TREES IDENTICAL; ORIGINAL BRANCH AND REPORTS PRESERVED',flush=True)
