*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,hashlib,subprocess,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
r=s/'doors/namespace-qualification-controller-DOOR-4645.md';assert r.stat().st_size==18668 and hashlib.sha256(r.read_bytes()).hexdigest()=='f1e381d8d96576aab5c6951113d6f12c84d5a9592ee2ac9fa424066f0010f987'
m=s/'doors/namespace-qualification-controller-DOOR-4645-artifacts/manifest.json';assert hashlib.sha256(m.read_bytes()).hexdigest()=='24fa9653f2781d422a8017295fdd59ffaad621330b65ff05acfa799224c80088';rows=json.loads(m.read_text());assert len(rows)==9;files=[r,m]
for e in rows:
 p=Path(e['path']);assert p.is_relative_to(s) and p.stat().st_size==e['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];files.append(p)
own=[s/'doors'/x for x in ['namespace-controller-BYPASS-root.md','namespace-controller-bypass-root.py','namespace-controller-bypass-root.log','namespace-controller-bypass-root-observations.json']]
om=s/'doors/namespace-controller-BYPASS-root-manifest.json';assert not om.exists();om.write_text(json.dumps([{'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in own],indent=2)+'\n')
files+=own+[om,s/'briefs/namespace-qualification-controller-cure-MAKER-4651.md',Path(__file__)]
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');pr=c/'exchange/PRESUMED_RULINGS.md';assert '## PR-60 ' not in pr.read_text()
with pr.open('a') as f:f.write(f'''
## PR-60 — {t} — truthful finite qualification controller predicates

- **Question:** Which source corrections are required before the six-case namespace procedure can be considered for execution?
- **Assumed decision:** Preserve refused original controller/plan and create a new scratch r2 candidate. Anchor and enforce readiness at original start invocation, require exact boolean validator flags, refuse closure confirmation with any unresolved owned CLI even before container create, and constrain a partial fourth journal row to the exact expected ready-event byte prefix. Focused pure red controls precede each correction; no actual runtime or frozen supervisor edit.
- **Reasoning and evidence:** Whole18668-byte independent ordinary REFUSAL with nine companions read;60 AST-only observations identify four P2 finite-procedure/evidence defects. Separate root ten prefix controls pass and one inert case reproduces false closure while cli_unclosed. Overall case remains failed; no actual Linux safety failure or false complete ceremony was demonstrated. T2 instrument near proof truth under ruling100; exact existing timing/type/ownership/loss-attribution contract, no new policy or expanded backend.
- **Reversal cost:** New scratch filename/plan/manifest only; original ddaa055f controller and final452bc9 supervisor preserved byte-for-byte. All six-case scope, image/namespace/security/ownership/wall limits remain; no relaxation for runtime compatibility.
- **Undo path:** Preserve originals and every probe, additive source correction only. Same ordinary and root recheck exact r2 before any separate runtime release. Current4650/10151 lease remains exclusive; no Docker/image probe, whole-controller import/execution, frozen source/canon/sealed/ledger/register/admission or external action. Unresolved original partial/closure evidence stays refused.
''')
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
 f.write(f'- ({t}) **Whole controller ordinary and root REFUSAL preserved; PR60 before edits**. Exactddaa055f original remains unexecuted/refused. Whole18668-byte ordinary plus nine companions verified/copied;35 prefix/expression and25 scope observations, no whole controller or acquisition execution. Root ten prefix cases pass and one inert case proves false closure_confirmed with cli_unclosed; no real process. Four corrections accepted: start-anchored/final-checked readiness, exact booleans, truthful pre-create CLI closure, exact allowed partial ready prefix. New scratch r2 brief prepared; dispatch not yet claimed. Supervisor452 bounded source signature remains separate.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 f.write(f'|4645 · complete controller refusal|{t}|GPT-6 Astra high(requested)|unavailable|unavailable|18668bytes9companions;35/0.003379667003173381s plus25/0.00045724998926743865s AST-only observations|20distinct children unchanged; no runtime|\n')
 f.write(f'|root · separate controller bypass|{t}|GPT-6 Astra xhigh(requested)|unavailable|unavailable|10 literal prefix cases and1 inert case fault model; original REFUSED, PR60 recorded|No actual CLI or container; no admission|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md');print(json.dumps({'recorded':t,'whole_copies':len(files),'docket_lines':len((c/'exchange/DOCKET-2026-09-26.md').read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines())}))
