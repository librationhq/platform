*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, subprocess
s = Path(__file__).parent
c = Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w = Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
prefix = 'exchange/session-prepared-2026-09-25/'
def g(*args):
    return subprocess.check_output(['git', '-C', str(w), *args], text=True).strip()
def cp(p):
    subprocess.run(['python3', str(s/'copy-report.py'), str(p), prefix+str(p.relative_to(s)), str(c)], check=True, capture_output=True)
assert g('rev-parse','HEAD') == '11f708f5282a7914d208aa7a7e85a491bedba10e' and not g('status','--porcelain')
run = s/'cut-b-json-runtime-20260929'
r = json.loads((run/'result.json').read_text())
assert r['child_returncode'] == 1 and r['group_gone'] and r['source_unchanged'] and r['port_free_after'] and not r['timeout'] and not r['observer_errors'] and all(x['absent'] for x in r['cleanup'])
for p in sorted(run.iterdir()): cp(p)
t = datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:
    f.write('''\n\n## PR-104 — '''+t+''' — type-specific deferred capture fields

- **Question:** How should the shared deferred capture trigger avoid binding attempt-only fields for episode rows?
- **Assumed decision:** Nest the existing lookup-observation predicate and its unchanged consistency guard inside the table-name/UPDATE branch. Commit this local correction and rerun the same three selectors under worker85/600s while a distinct hand reviews it.
- **Reasoning and evidence:** T2 isolated fictional proof correction, no real-use cliff. The PR103 run reached UndefinedColumn for NEW.lookup_observations in eh_validate_capture on all three episode commits. Combining a table discriminator with a field reference in one SQL expression still binds the absent field. A PL/pgSQL branch prevents compiling that expression for other row types. The field checks and not_seen proof/cancelled-outbox requirements remain identical.
- **Reversal cost:** One branch boundary in new0127 only; old126 migrations, tests, worker, permissions and all other product files remain exact. Actual3tests/16.154s errored; no later case or catalogue credit. One container, one volume and child/group positively closed.
- **Undo path:** Additive reviewed correction/revert, with full failure evidence retained. Independent source review and actual runtime remain required. Full B/C/clock/oracle/admission/real-use and all specific holds persist.\n''')
name = 'db/migrations/0127_governed_emergency_handoff.sql'
old = (w/name).read_text()
start = " IF TG_TABLE_NAME='emergency_handoff_attempts' AND TG_OP='UPDATE'\n  AND NEW.lookup_observations IS DISTINCT FROM OLD.lookup_observations AND NEW.lookup_observations->-1->>'kind'='not_seen' THEN\n"
assert old.count(start) == 1
begin = old.index(start)
end = old.index('\n RETURN NULL;\nEND $$;', begin)
block = old[begin:end]
tail = block[len(start):]
new_block = " IF TG_TABLE_NAME='emergency_handoff_attempts' AND TG_OP='UPDATE' THEN\n  IF NEW.lookup_observations IS DISTINCT FROM OLD.lookup_observations AND NEW.lookup_observations->-1->>'kind'='not_seen' THEN\n" + '\n'.join(' '+line for line in tail.splitlines()) + '\n END IF;'
new = old[:begin] + new_block + old[end:]
(w/name).write_text(new)
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
p=s/'cut-b-record-field.patch';p.write_bytes(subprocess.check_output(['git','-C',str(w),'diff','--',name]));cp(p)
subprocess.run(['git','-C',str(w),'add','--',name],check=True,capture_output=True)
p=s/'cut-b-record-field.commit';p.write_text('fix: bind attempt fields only within their trigger branch\n\nKeep the not-seen consistency check intact while preventing its attempt-only field expressions from binding on episode rows. The three unchanged regression cases exposed the shared trigger failure.\n\nWork manifest: one conditional block in db/migrations/0127_governed_emergency_handoff.sql.\n\nLanding-Basis: founder 2026-09-29 · PR104 local runtime regression cure\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(p)],check=True,capture_output=True)
assert not g('status','--porcelain')
out={'at':datetime.now(timezone.utc).isoformat(),'head':g('rev-parse','HEAD'),'tree':g('rev-parse','HEAD^{tree}'),'bytes':len(new.encode()),'sha256':hashlib.sha256(new.encode()).hexdigest(),'clean':True,'runtime_cure_unverified':True}
p=s/'cut-b-record-field-result.json';p.write_text(json.dumps(out,indent=2)+'\n');cp(p);cp(Path(__file__))
release=json.loads((s/'cut-b-json-runtime-release.json').read_text());release['source']=out['head'];release['scope']='PR104 same three core selectors after row-type branch cure; independent review in parallel.'
p=s/'cut-b-record-runtime-release.json';assert not p.exists();p.write_text(json.dumps(release,indent=2)+'\n');cp(p)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+out['at']+' — **PR103 runtime preserved; PR104 source cure committed.** The three cases now pass the JSON projection expression but all error at an attempt-only field bound on an episode record. Same guards nested inside row-type branch; W2 '+out['head']+'/tree '+out['tree']+'. Runtime source clean,16.70193849998759s outer/16.154s unittest,3errors; exact owned process/container/volume positively closed. Same three selectors released for actual verification.\n')
print(json.dumps(out,indent=2))
