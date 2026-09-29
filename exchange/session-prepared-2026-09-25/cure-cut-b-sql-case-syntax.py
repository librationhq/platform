*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');prefix='exchange/session-prepared-2026-09-25/'
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
assert g('rev-parse','HEAD')=='54bc56e439d6750bd77798d73f83479792bb66cc' and not g('status','--porcelain')
run=s/'cut-b-first-runtime-20260929';result=json.loads((run/'result.json').read_text())
assert result['child_returncode']==1 and result['group_gone'] and result['source_unchanged'] and not result['timeout'] and not result['observer_errors']
assert len(result['observed'])==1 and len(result['cleanup'])==2 and all(x['absent'] for x in result['cleanup'])
for p in run.iterdir():assert p.is_file();cp(p)
t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-100 — '''+t+''' — fix the actual new-migration IF-expression parse failure

- **Question:** What minimal correction addresses the first actual127-migration application failure?
- **Assumed decision:** Parenthesize the CASE expression used as the RHS of IS DISTINCT FROM in eh_episode_guard's outer PL/pgSQL IF predicate. Keep every branch, literal and refusal unchanged; one line in new unlanded0127 only. Existing committed prerequisite test reruns after independent cure review.
- **Reasoning and evidence:** T2 isolated fictional schema correction, no production/real-use cliff. Owned54bc runtime failed setUpClass at0127 with syntax error at end of input, pointing to THEN within the unparenthesized CASE. The enclosing IF parser can delimit at that token; grouping the SQL CASE removes that ambiguity. This is a root cause hypothesis grounded in exact engine error, not a claimed runtime cure until reapplication succeeds. Zero tests ran; no behavioral RED or app success is claimed.
- **Reversal cost:** Two parentheses only, existing126 migrations/tests/guards/values/authority behavior unchanged. Frozen r4 and failed runtime remain preserved. No resource is active: child91899 reaped/group absent, one container/one volume positively absent, port5586 free and source unchanged.
- **Undo path:** Additive reviewed revert/cure only. Nonbuilder reviews exact diff; rerun the same finite prerequisite on new exact clean source. Preserve any next failure honestly. Full B/C and all held actions remain unchanged.\n''')
name='db/migrations/0127_governed_emergency_handoff.sql';old=(w/name).read_text()
needle="OR NEW.page_status IS DISTINCT FROM CASE WHEN page_row.acked_at IS NULL THEN 'recorded_seam' ELSE 'acknowledged_seam' END"
replacement="OR NEW.page_status IS DISTINCT FROM (CASE WHEN page_row.acked_at IS NULL THEN 'recorded_seam' ELSE 'acknowledged_seam' END)"
assert old.count(needle)==1;new=old.replace(needle,replacement);(w/name).write_text(new)
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
p=s/'cut-b-sql-case-syntax.patch';p.write_bytes(subprocess.check_output(['git','-C',str(w),'diff','--',name]));cp(p)
subprocess.run(['git','-C',str(w),'add','--',name],check=True,capture_output=True)
p=s/'cut-b-sql-case-syntax.commit';p.write_text('fix: group CASE inside handoff episode IF predicate\n\nThe actual migration run stopped at the CASE THEN token before any test ran. Parenthesize its expression without changing branch semantics. Reapplication remains required.\n\nWork manifest: one line in db/migrations/0127_governed_emergency_handoff.sql.\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · PR100 local syntax cure\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True)
assert not g('status','--porcelain')
out={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'bytes':len(new.encode()),'sha256':hashlib.sha256(new.encode()).hexdigest(),'clean':True,'runtime_cure_unverified':True}
p=s/'cut-b-sql-case-syntax-result.json';p.write_text(json.dumps(out,indent=2)+'\n');cp(p);cp(Path(__file__))
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+out['at']+' — **First B runtime prerequisite failed; isolated SQL syntax cure committed.**54bc run02:12:20.342828Z to02:12:36.437120Z, childexit1, elapsed15.954590416979045s, unittest0tests/15.362s/setUpClassERROR at0127 CASE. Whole streams/observations/receipt retained; one container/volume and child positively closed, clean source. PR100 W2'+out['head']+'/tree'+out['tree']+' changes one line/two parentheses only. Independent source recheck and exact rerun pending; no behavioral/application verdict.\n')
print(json.dumps(out,indent=2))
