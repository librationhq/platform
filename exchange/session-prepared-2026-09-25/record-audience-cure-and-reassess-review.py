*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,json,hashlib,shutil
s=Path(__file__).parent;c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');prefix=Path('exchange/session-prepared-2026-09-25')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=s/'doors/approved-reassess-identity-FEASIBILITY-4651.manifest.json';artifacts=json.loads(m.read_text())['artifacts'];assert len(artifacts)==27
for a in artifacts:
 p=Path(a['path']);assert p.stat().st_size==a['bytes'] and sha(p)==a['sha256']
folder=s/'audience-diagnostic-cure-r1';files=sorted(folder.iterdir());manifest=s/'audience-diagnostic-cure-r1-manifest.json';assert not manifest.exists()
manifest.write_text(json.dumps({'kind':'raw-original-identities-not-redacted-copy-identities','artifacts':[{'path':str(p.relative_to(s)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]},indent=2)+'\n')
r=json.loads((folder/'result.json').read_text());red=json.loads((folder/'red-result.json').read_text());assert red['expected_red'] and r['runtime']['expected_green']
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST')
p=s/'makers/audience-diagnostic-root-MAKER.md';label='PR65 additive correction of independent AD64-1 and AD64-2'
assert label not in p.read_text()
with p.open('a') as f:
 f.write('\n## '+label+' — '+t+'\n\n')
 f.write(f'Original52e3 remains REFUSED. Root added two failure methods and ran them against unchanged96f1 product at{red["started"]}:2methods/4assertion failures/0errors,exit1,{red["elapsed_seconds"]}seconds. Tests-only commit{r["commits"][0]["head"]} preceded source edit. Final source commit{r["head"]},tree{r["tree"]}; actual diff:\n\n```\n{r["numstat"]}```\n\n')
 f.write(f'Partial H now returns unevaluated complete-history binding without replacing caller declarations; unknown accounting generation retains its prior reason. Both opaque returned types reject normal deletion and stay usable. All14 methods passed at{r["runtime"]["started"]},0.312s unittest time,{r["runtime"]["elapsed_seconds"]}seconds child wall. Both red/green direct owned children reaped; pure lease released. No DB/E*/fulloracle or global descendant claim. Map unchanged/check passes, all-five for the two correction commits and whitespace pass. Clean at completion{r["completed"]}. Source SHA256{r["source_sha256"]}; witness SHA256{r["test_sha256"]}.\n\nRoot does not sign the cure; different-hand recheck was dispatched. Original12 methods remain unchanged; no old platform source, caller, migration or binding changed. No integration, SIGNAL admission, G-A14-a completion or external authority follows.\n')
files=[*[Path(a['path']) for a in artifacts],m,*files,manifest,s/'audience-diagnostic-cure-red.py',s/'audience-diagnostic-cure-green.py',p,s/'briefs/audience-diagnostic-cure-recheck-4645.md',s/'briefs/approved-reassess-identity-design-review-4650.md',Path(__file__)]
for p in files:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
d=c/'exchange/DOCKET-2026-09-26.md';label='PR65 actual red first and corrected14-method green preserved'
assert label not in d.read_text()
with d.open('a') as f:
 f.write(f'- ({t}) **{label}**. Two new methods on refused52e3 produced4 assertion failures/0errors,exit1,{red["elapsed_seconds"]}seconds; product96f1 unchanged. Tests commita7c9fb0459c94dd180d309213f3d2ad7daab0820 before8-line source correction; final{r["head"]},tree{r["tree"]}. Actual git shortstat:{r["shortstat"]};14methods passed,0.312s unittest,{r["runtime"]["elapsed_seconds"]}seconds wall. Both owned children reaped, pure lease released; map unchanged, all-five and whitespace clean. Full raw cure receipts and additive maker account copied, original refusal retained. No E*/fulloracle or current caller claim.\n')
 f.write(f'- ({t}) **Independent PR65 cure recheck dispatched to reused4645**. Actual followup delivered; exact9c875 candidate frozen. Reviewer made neither cure nor new witnesses; re-drive relevant own counterexamples and verify all prior method bodies/old-path conservation, same bounded pure permissions. No repeated old-mutant campaign, DB, source/ref or held/external actions. Whole verdict owed before integration.\n')
 f.write(f'- ({t}) **Existing approved-reassessment identity feasibility preserved whole**.16993-byte report67f719b4 and27-entry manifest80fd8ad0 read/verified/copied. Ready for narrow maker brief only, not runtime or implementation: exact historical membership/declaration reference resolution, any missing baseline identity retouches, unknown identity refuses; no new floor/token/fence/caller. Source-derived real-producer witnesses and malformed-boundary limits retained. Separate rides concurrency issue remains unmeasured/uncured. Original broad brief old-file claim corrected by dated append excluding changed generated map.\n')
 f.write(f'- ({t}) **Independent approved-reassessment identity design review dispatched to reused4650**. Actual separate read-only followup delivered; blocked PR63 is not resumed or proxied. ExactR10 source/spec and proposed root scope:reassess.py,new test_reassess_identity.py,map only. All incumbent tests unchanged; no source/snippets/imports/runtime/resources/refs/held reads or external acts. Ask verdict on historical reference sufficiency, tenant/completeness/criteria boundaries and lawful finite failure witnesses; no source authority follows.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:
 for who,work in [('root','PR65 actual2-method red/14-method green and additive commits'),('door4645','PR65 pure cure recheck dispatch'),('door4651','Existing reassessment identity feasibility hand-back;27 receipts'),('maker4650','Unrelated read-only identity design review;PR63 remains blocked')]:
  f.write(f'|{who} · audience/reassess|{t}|GPT-6 Astra '+('xhigh' if who=='root' else 'high')+f'(requested/inherited)|unavailable|unavailable|{work}|20 distinct children unchanged; no external/admission or fulloracle|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps({'recorded':t,'docket_lines':len(d.read_text().splitlines()),'cost_lines':len((s/'cost-ledger-2026-09-26.md').read_text().splitlines()),'cure_manifest_sha256':sha(manifest)}))
