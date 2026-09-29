*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');prefix='exchange/session-prepared-2026-09-25/'
def g(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
def cp(p):subprocess.run(['python3',str(s/'copy-report.py'),str(p),prefix+str(p.relative_to(s)),str(c)],check=True,capture_output=True)
assert g('rev-parse','HEAD')=='8385862289c4b180aaf97ff4b7f3c4de830e6ff7' and not g('status','--porcelain')
run=s/'cut-b-core-runtime-20260929';v=json.loads((run/'result.json').read_text())
assert v['child_returncode']==1 and v['group_gone'] and v['source_unchanged'] and not v['timeout'] and not v['observer_errors'] and all(x['absent'] for x in v['cleanup'])
for p in run.iterdir():cp(p)
m=s/'doors/governed-cut-b-second-case-ORDINARY-4645.manifest.json'
for x in json.loads(m.read_text())['artifacts']:
 p=Path(x['path']);b=p.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];cp(p)
cp(m);t=datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:f.write('''\n\n## PR-103 — '''+t+''' — group extracted JSON before projection-key subtraction

- **Question:** What corrects the common commit-time error reached by three genuine handoff discovery fixtures?
- **Assumed decision:** Change only snap->'episode_after'-ARRAY[...] to (snap->'episode_after')-ARRAY[...] in eh_validate_capture. Preserve key exclusions, comparison and refusal. Independently review the exact edit while rerunning the same three failed cases under the existing600s worker85 lease; do not repeat the passed artifact-fold case.
- **Reasoning and evidence:** T2 isolated fictional proof correction, no real-use cliff. Actual four-case run passed folded artifact proof and errored three times at outer episode commit with invalid JSON token episode_after. SQL minus binds before extraction; explicit grouping gives the intended JSON object to subtraction. Root searched all extraction/arithmetic contexts; this is the one same-shaped subtraction. No successful quarantine/actor/catalogue claim was reached.
- **Reversal cost:** Two parentheses, one new0127 line; all tests, old126 migrations, keys, guards and permissions exact. Both observed class containers/volumes and child/group are positively closed, source unchanged.
- **Undo path:** Additive reviewed cure/revert. Preserve full prior streams, retest actual commit, retain all remaining B/C/clock/oracle/admission/real-use and specific holds. No landing before independent review.\n''')
name='db/migrations/0127_governed_emergency_handoff.sql';old=(w/name).read_text();needle="snap->'episode_after'-ARRAY['page_id','page_status']";replacement="(snap->'episode_after')-ARRAY['page_id','page_status']"
assert old.count(needle)==1;new=old.replace(needle,replacement);(w/name).write_text(new)
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
p=s/'cut-b-json-precedence.patch';p.write_bytes(subprocess.check_output(['git','-C',str(w),'diff','--',name]));cp(p)
subprocess.run(['git','-C',str(w),'add','--',name],check=True,capture_output=True)
p=s/'cut-b-json-precedence.commit';p.write_text('fix: extract handoff projection before subtracting mutable page keys\n\nThe actual episode commit raised an invalid-JSON error because subtraction bound before extraction. Group the extracted object and keep the full consistency comparison.\n\nWork manifest: one line in db/migrations/0127_governed_emergency_handoff.sql.\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · PR103 local runtime regression cure\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True);assert not g('status','--porcelain')
out={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'bytes':len(new.encode()),'sha256':hashlib.sha256(new.encode()).hexdigest(),'clean':True,'runtime_cure_unverified':True}
p=s/'cut-b-json-precedence-result.json';p.write_text(json.dumps(out,indent=2)+'\n');cp(p);cp(Path(__file__))
release=json.loads((s/'cut-b-core-runtime-release.json').read_text());release['source']=out['head'];release['selectors']=release['selectors'][1:];release['scope']='PR103 three previously errored core cases after JSON grouping cure; independent review in parallel.'
p=s/'cut-b-json-runtime-release.json';assert not p.exists();p.write_text(json.dumps(release,indent=2)+'\n');cp(p)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:f.write('- '+out['at']+' — **Four-case run preserved:1pass/3errors; JSON cure committed.**838586 ran02:23:01.052652Z to02:23:33.230352Z, exit1/31.965582749980967s; unittest4tests/31.415s. Fold/load proof passed; all three episode constructors reached same outer-commit JSON precedence error, no later branch/census credit. Two containers/two volumes and group positively closed. Whole second syntax review6625/8ce4af21 read and bound accounts preserved, including one-selector positive. PR103 W2'+out['head']+'/tree'+out['tree']+' one-line grouping cure; exact three cases released, no source assertions weakened.\n')
print(json.dumps(out,indent=2))
