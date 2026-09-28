*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,subprocess,socket
s=Path(__file__).parent;r=json.loads((s/'reviewed-local-integration-r13-closure.json').read_text());assert r['source']=='88f9603a54e100d2bef1a866c34fa8f033d4a50b';assert r['oracle_exit']==0 and not r['errors'] and r['source_clean'];assert all(x['absent'] for x in r['closures'])
ids={x['id'] for x in r['observed']};volumes={v for x in r['observed'] for v in x['volumes']};closed={(x['type'],x['id']) for x in r['closures']};assert closed=={('container',x) for x in ids}|{('volume',x) for x in volumes}
for port in [5501,*range(5502,5508),12501]:
 with socket.socket() as so:so.bind(('127.0.0.1',port))
w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');target=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules');assert not (w/'web/node_modules').is_symlink() and not (w/'web/node_modules').exists();assert target.is_dir() and not target.is_symlink();assert not subprocess.check_output(['git','-C',str(w),'status','--porcelain']).strip()
a={'source':r['source'],'oracle_exit':0,'finished':r['finished'],'observed_containers':len(ids),'unique_volumes':len(volumes),'absence_checks':len(closed),'all_observed_absent':True,'ports_free':True,'source_clean':True,'owned_dependency_link_removed_real_target_preserved':True,'parent_preliminary_errors': [],'limits':'350ms exact-name observations; no universal missed-resource/descendant/host-loss guarantee'};(s/'reviewed-local-integration-r13-green-parent-closure-audit.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a))
