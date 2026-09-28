*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import ast,hashlib,json,re,shutil,subprocess
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');out=s/'living-candidate-root';prefix=Path('exchange/session-prepared-2026-09-25')
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
old='747d4ba5dd28e7706e37ebc7aa15bd8ef3b0c958';assert git('rev-parse','HEAD').strip()==old and not git('status','--porcelain')
folder=s/'living-candidate-acquisition-green-attempt-r1';r=json.loads((folder/'result.json').read_text())
assert r['child_returncode']==1 and r['reaped'] and not r['observer_errors'] and r['port_free_after'] and all(e['absent'] for e in r['cleanup'])
err=(folder/'stderr.txt').read_text();assert 'FAILED (errors=1)' in err and err.count(' ... ok')==19
bad='space-d1-candidate-f06b0354e89747759186762ab45b861a';match=re.search(r'[2-9]\d{9}',bad);assert match
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');p=c/'exchange/PRESUMED_RULINGS.md';assert '## PR-73 ' not in p.read_text()
with p.open('a') as f:f.write(f'''\n## PR-73 — {t} — candidate fixture labels obey the existing contact guard\n\n- **Question:** How should the actual PR70 runtime failure from a random fixture label be repaired without changing the guard or any acquisition assertion?\n- **Assumed decision:** In only the new candidate test module, translate UUID hex digits bijectively into letters for its six random label suffix sites through one helper. Preserve actual UUID identifiers, entropy/length, every assertion, scenario and product byte. Regenerate the map if its unchanged generator changes it. Commit additively, then release one new20-method runtime attempt on the exact corrected source.\n- **Reasoning and evidence:** T0 fictional fixture repair under the existing T2 candidate scope; no actual cliff. Original attempt at{r["started"]} ran20methods16.328s:19PASS,one setup ERROR before reader. Exact failed graph node contains a ten-digit sequence matching unchanged0111 CHECK [2-9]\\d{{9}}. This is not a product precision failure and not grounds to loosen the contact guard. No blind rerun; eliminate digit runs in generated labels.\n- **Reversal cost:** New local helper and six call substitutions in root-authored fixture only. Original747d4ba5 source and actualRED preserved; inverse substitution and assertion-AST conservation recorded. No incumbent test/schema/instrument changes.\n- **Undo path:** Additive correction only, no reset/amend/history rewrite. Failed child reaped;one observedcontainer/volume absent,5582free,zeroobservererrors. A new suffixed runtime receipt/controller preserves the prior grant and result; root alone owns worker81,600s limit and observed-ID cleanup. Independent source/runtime review remains owed, and all external/status/real-use/sealed/vault/PR63/token holds remain.\n''')
source=w/'packages/spine/tests/test_living_candidate.py';before=source.read_text();assert before.count('uuid4().hex')==6
helper='def _fixture_suffix():\n    """Unique label entropy without accidental phone-shaped digit runs."""\n    return uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))\n\n\n'
after=before.replace('uuid4().hex','_fixture_suffix()').replace('def api():\n',helper+'def api():\n')
assert after.replace(helper,'').replace('_fixture_suffix()','uuid4().hex')==before
def assertions(text):return [ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(text)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr.startswith('assert')]
assert assertions(before)==assertions(after)
table=str.maketrans('0123456789','ghijklmnop');alphabet='0123456789abcdef'.translate(table);assert len(set(alphabet))==16 and alphabet.isalpha()
mapped=bad.translate(table);assert not re.search(r'[2-9]\d{9}',mapped)
product_before=hashlib.sha256((w/'packages/spine/notify/living_candidate.py').read_bytes()).hexdigest()
source.write_text(after)
(w/'ARCHITECTURE_MAP.md').write_bytes(subprocess.check_output(['python3','-B',str(w/'tools/archmap.py')],cwd=w))
msg=out/'fixture-label-commit-message.txt';msg.write_text('test: keep random candidate fixture labels outside contact shapes\n\nPreserve the original runtime failure and every acquisition assertion. Translate random hex digits bijectively to letters for labels; actual UUID identifiers and production code remain unchanged.\n\nLanding-Basis: unattended · ruling100, PR73 · local fixture repair, independent review owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
for args in [('diff','--check'),('add','--','packages/spine/tests/test_living_candidate.py','ARCHITECTURE_MAP.md'),('commit','-F',str(msg))]:
    q=subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]',*args],check=True,capture_output=True,text=True)
    if args[0]=='commit':(out/'fixture-label-commit.stdout').write_text(q.stdout)
head=git('rev-parse','HEAD').strip();assert not git('status','--porcelain')
assert product_before==hashlib.sha256((w/'packages/spine/notify/living_candidate.py').read_bytes()).hexdigest()
result={'at':datetime.now(timezone.utc).isoformat(),'original':old,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'numstat':git('diff','--numstat',old,head),'original_failing_label':bad,'matched_phone_shape':match.group(),'mapped_label':mapped,'bijective_alphabet':alphabet,'inverse_exact':True,'assertion_AST_unchanged':True,'product_unchanged_sha256':product_before}
(out/'fixture-label-correction.json').write_text(json.dumps(result,indent=2)+'\n')
release=s/'living-candidate-runtime-release-r3.json';assert not release.exists();grant=json.loads((s/'living-candidate-runtime-release-r2.json').read_text());grant.update(source=head,at=datetime.now(timezone.utc).isoformat(),prior_attempt_closed=True,scope='One new20-method run after actual root-cause fixture repair; originalRED unchanged; independent review owed');release.write_text(json.dumps(grant,indent=2)+'\n')
controller=s/'run-living-candidate-owned-r3.py';assert not controller.exists();controller.write_text((s/'run-living-candidate-owned-r2.py').read_text().replace('runtime-release-r2.json','runtime-release-r3.json'))
files=[Path(__file__),release,controller,s/'root-usage-candidate-r1.json',*folder.iterdir(),out/'fixture-label-correction.json',msg,out/'fixture-label-commit.stdout']
for f in files:subprocess.run(['python3',str(s/'copy-report.py'),str(f),str(prefix/f.relative_to(s)),str(c)],check=True,capture_output=True)
d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:
    f.write(f'- ({t}) **PR70 first acquisition runtime RED preserved and closed**. Exact747d4ba5,20methods16.328s,19PASS/oneERROR before acquisition in random graphfixture label; unchanged0111 phone-shaped node CHECK correctly refused generated ten-digit run. Child1reaped,16.69746095899609s wrapper,zeroobservererrors;onecapturedID/volume2absencechecksalltrue/5582free. It is not precision product failure or a20-methodGREEN.\n')
    f.write(f'- ({t}) **PR73 candidate label correction committed and fresh runtime released**. Actual{head}/tree{result["tree"]};allassertionASTs and productSHA unchanged, exactinverse substitution,16-symbol bijective letter alphabet retains entropy/length. Original source/run retained. Newr3 grant for20methods after rootcause correction; outcome not yet claimed.\n')
usage=json.loads((s/'root-usage-candidate-r1.json').read_text())
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|root · candidate actualRED and PR73 fixture cure|{t}|GPT-6 Astra xhigh|{usage["usage"]["input_tokens"]} cumulative input incl{usage["usage"]["cached_input_tokens"]} cached|{usage["usage"]["output_tokens"]} cumulative output|Latest event{usage["timestamp"]};not additive;20children unchanged|Combined dollars/childusage unavailable;one setupERROR preserved, new runtime separately released|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps(result,indent=2));print({'docket':len(d.read_text().splitlines()),'presumed':len(p.read_text().splitlines())})
