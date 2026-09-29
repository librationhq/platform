*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import ast,difflib,hashlib,json,subprocess
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');P=S/'makers/governed-handoff-cut-b-4650-r3';W='~/.codex/worktrees/platform-landing/Libration AI Platform';B='14b3fe70a8834d972f98f9b32bd65a2f547e73bd'
def git(p):return subprocess.check_output(['git','--no-optional-locks','-C',W,'show',B+':'+p])
paths=[('db/migrations/0127_governed_emergency_handoff.sql','0127_governed_emergency_handoff.sql',True),('packages/spine/triage/handoff.py','handoff.py',True),('packages/spine/api/console_api.py','console_api.candidate.py.txt',False),('packages/spine/statespec/model.py','statespec-model.candidate.py.txt',False),('packages/spine/store/fold.py','fold.candidate.py.txt',False),('verifier/EXPORT_FORMAT.md','EXPORT_FORMAT.candidate.md',False)]
patches=[];ast_checks=[]
for path,candidate,newfile in paths:
 old='' if newfile else git(path).decode();new=(P/candidate).read_text()
 patches.append(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='/dev/null' if newfile else 'a/'+path,tofile='b/'+path)))
 if path.endswith('.py') and not newfile:
  oldnodes={x.name:ast.dump(x,include_attributes=False) for x in ast.parse(old).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
  newnodes={x.name:ast.dump(x,include_attributes=False) for x in ast.parse(new).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
  ast_checks.append({'path':path,'incumbent_top_level_definitions':len(oldnodes),'all_equal':all(newnodes.get(k)==v for k,v in oldnodes.items())})
p='db/migrations/0002_sealed_store.sql';raw=git(p)
result={'base':B,'whole_patch_equal':''.join(patches)==(P/'product.patch').read_text(),'ast_conservation':ast_checks,'corrected_source_receipt':{'path':p,'git':B,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'substantive_read':'events/staging definitions lines107-172; recorded_at exists'},'first_audit_error':'Optional additional source receipt used a wrong guessed 0002 basename; git show refused. All 147 declared input identities had already matched, including the correct 0002. Original audit unchanged. This continuation supplies the accurate additional receipt.'}
out=S/'doors/governed-cut-b-frozen-sql-ORDINARY-4645.conservation.json';out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
