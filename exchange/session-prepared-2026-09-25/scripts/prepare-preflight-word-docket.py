*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess,os,sys,json,ast,hashlib
s=Path(__file__).parent;w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');base='ae19132e9342c684167a677b56b9b5387204d11e';p='packages/spine/tests/test_console_panel_sentences.py'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True).strip()
def run(name,args,expected):
 r=subprocess.run(args,cwd=w,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
 (s/name).write_text(r.stdout+r.stderr);assert r.returncode==expected,(name,r.returncode);return r.stdout+r.stderr
assert not git('status','--porcelain');assert git('rev-parse','HEAD')=='c56d148b758566e0b74798f7722cb38a9351adc3'
subprocess.run(['git','-C',str(w),'switch','-c','codex/preflight-pending-word-docket',base],check=True)
old=(w/p).read_text();old_ast=ast.parse(old)
red=run('preflight-word-docket-red.log',['python3','-m','unittest','packages.spine.tests.test_console_panel_sentences','-v'],1)
assert 'Ran 15 tests' in red and 'FAILED (failures=2)' in red
sys.path.insert(0,str(w));from packages.spine.tests.test_console_panel_sentences import human_strings
body=(w/'web/src/console/LateDisposition.tsx').read_text();words=human_strings(body);assert words
now=datetime.now(ZoneInfo('Asia/Kolkata'));date=now.strftime('%Y-%m-%d');timestamp=now.strftime('%Y-%m-%d %H:%M:%S IST')
marker='    "Holds.tsx":\n';assert old.count(marker)==1
entry='    "LateDisposition.tsx":\n        "facts-only preflight prepared '+date+' under PR-30; not yet "\n        "landed or sentence-ratified. Exact scanned strings are bounded "\n        "by LATE_DISPOSITION_PENDING below; no founder wording authority "\n        "is claimed",\n'
new=old.replace(marker,entry+marker,1)
marker='\n\ndef console_surfaces() -> list[str]:\n';assert new.count(marker)==1
pending='\n\n# '+date+' PR-35: this pending queue entry is not ratification. Unlike\n# an unbounded file exemption, its exact ordered scan remains pinned below.\n# The existing scanner\'s declared residuals still apply; no product word\n# or prior ratified surface/count/cite changes. Retire only with a reviewed\n# replacement docket/ratification, or removal of the matching surface.\nLATE_DISPOSITION_PENDING: tuple[str, ...] = (\n'+''.join('    '+repr(word)+',\n' for word in words)+')\n'
new=new.replace(marker,pending+marker,1)
marker='    def test_the_SCAN_would_SEE_a_sentence_nobody_ratified(self):\n';assert new.count(marker)==1
method='''    def test_pending_LateDisposition_words_match_the_exact_docket(self):
        """Pending words stay bounded; this supplies no ratification cite."""
        self.assertEqual(
            LATE_DISPOSITION_PENDING,
            tuple(human_strings(source("LateDisposition.tsx"))),
            "LateDisposition pending wording changed. Review and update its "
            "explicit docket; pending words are never founder-ratified words")

'''
new=new.replace(marker,method+marker,1)
(w/p).write_text(new)
new_ast=ast.parse(new)
def functions(tree):return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
a,b=functions(old_ast),functions(new_ast);assert all(b[k]==v for k,v in a.items());assert set(b)-set(a)=={'test_pending_LateDisposition_words_match_the_exact_docket'}
final=run('preflight-word-docket-final.log',['python3','-m','unittest','packages.spine.tests.test_console_panel_sentences','-v'],0)
assert 'Ran 16 tests' in final
run('preflight-word-docket-map.log',['python3','tools/archmap.py','--check'],0)
msg=s/'preflight-word-docket.commit';msg.write_text('test: bound pending preflight wording in its explicit docket\n\nRecord the newly prepared facts-only surface in the existing pending queue without claiming sentence ratification. Pin its exact ordered scanner output in an additional check; preserve all prior functions, ratification rows, counts, cites and product bytes. Existing two-failure red retained; local preparation pending ordinary and distinct bypass review.\n\nLanding-Basis: unattended · rulings 64 89 100 112 · PR-35 local source preparation; independent instrument reviews and register owed\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'add','--',p],check=True)
subprocess.run(['git','-C',str(w),'commit','-F',str(msg)],check=True)
checks=run('preflight-word-docket-all-five.log',['python3','evals/check_landing.py','--base',base,'--head','HEAD'],0)
head=git('rev-parse','HEAD');diff=git('diff',base,head,'--',p);numstat=git('diff','--numstat',base,head)
packet=s/'makers/preflight-pending-words-source.txt';packet.write_text('Prepared '+timestamp+'. Exact preflight source for pending wording review; not a ratification, landing, approval or promised capability. The source is copied whole to avoid omitting branch-built wording that the existing scanner does not see.\n\n'+body)
report=s/'makers/preflight-word-docket-MAKER-HAND.md';assert not report.exists()
report.write_text(f'''# PR-35 pending preflight wording — parent instrument preparation

{timestamp}. T2 near authority/truth boundaries. Base {base}; final {head}. Existing unchanged module red was run before edit:15 tests,2 failures naming the new undocketed surface and its first unratified phrase. PR-35 was recorded before edits. Not a product copy change or a claim of the founder's ratification. Ordinary and distinct bypass review, register/revert, combined oracle and any external landing remain owed.

The existing guard explicitly permits dated UNRULED_SURFACES entries with a reason. This one says prepared, not landed, and not ratified. To avoid a new whole-file blind spot, the additional tuple pins {len(words)} exact ordered units from the existing human_strings scanner. Every prior function/test AST is identical; only the dict gained one entry, one literal tuple and one new check were added. All ratification tables, shell docket, scanner, count110 and existing assertions remain unchanged. Product source and sheet/locked reference bytes are untouched. No forbidden file was directly opened. The unchanged test's normal reads remain its existing behavior.

Scanner limitations remain: variable/branch-assembled words and unsupported attributes retain the module's declared residuals. Exact full LateDisposition source is also saved as makers/preflight-pending-words-source.txt for eventual wording review. The tuple is an explicit snapshot, not a runtime self-generated expectation; future addition, loss, duplication or rewording of scanned strings should fail. The independent doors must assess that claim, existing guard coverage, and promise-preserving language. No new broad fault/security exercise is authorized.

Revert: ordinary git revert of this source commit restores the original pending-surface refusal while preflight exists; coordinated removal of preflight plus this docket returns prior source after review. Do not lower count, forge citations, leave stale docket, alter source words merely to satisfy the metric or remove original tests. No source SAFE/ratification/ledger/E*/register or full oracle claim. No DB/browser acquired; no dependency change needed. Original c56 integration branch retained. Clean status after commit: {git('status','--porcelain')!r}.

## Exact numstat

```text
{numstat}
```

## Exact diff

```diff
{diff}
```
''')
for name in ['preflight-word-docket-red.log','preflight-word-docket-final.log','preflight-word-docket-map.log','preflight-word-docket-all-five.log']:report.write_text(report.read_text()+f'\n## Complete output: {name}\n\n```text\n'+(s/name).read_text()+'\n```\n')
(s/'preflight-word-docket-identity.json').write_text(json.dumps({'base':base,'head':head,'path':p,'pending_units':len(words),'original_functions_identical':sorted(a),'new_function':sorted(set(b)-set(a)),'numstat':numstat},indent=2)+'\n')
print('Source',head,'pending scan units',len(words));print(numstat);print(final[-150:]);print(checks)
