*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import subprocess,json,ast,hashlib,shutil
s=Path(__file__).parent;w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923');out=s/'living-candidate-root';prefix=Path('exchange/session-prepared-2026-09-25')
base='4379743df39a9f14cfa2013693ec40c57912a896'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
def mutate(*a):return subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]',*a],check=True,capture_output=True,text=True)
assert git('rev-parse','HEAD').strip()==base and not git('status','--porcelain')
path='packages/spine/tests/test_living_candidate.py';p=w/path;before=p.read_text()
old='''        cls.addClassCleanup(db_util.stop_db)
        fixture.SendWorker.setUpClass.__func__(cls)
        cls.addClassCleanup(cls.conn.close)
'''
new='''        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id',%s,false), "
                         "set_config('app.freeze_actor','candidate-fixture',false), "
                         "set_config('app.freeze_reason','fictional fixture',false)", (T1,))
        cls.ontology = cls.conn.execute(
            "SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1").fetchone()[0]
        cls.conn.execute(
            "INSERT INTO spine.releases (release_id,kind,ratified_by,ratified_at,note) "
            "VALUES (%s,'graph','fixture-owner','2026-08-06','fictional candidate fixture')",
            (RELEASE,))
        cls.conn.execute(
            "INSERT INTO spine.graph_releases (tenant_id,release_id,ontology_release,compiled_from) "
            "VALUES (%s,%s,%s,'{\\\"source\\\":\\\"fictional candidate fixture\\\"}')",
            (T1,RELEASE,cls.ontology))
'''
assert before.count(old)==1;after=before.replace(old,new)
def methods(text):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(text)) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}
assert methods(before)==methods(after) and len(methods(after))==20
p.write_text(after)
message=out/'fixture-ownership-commit-message.txt';message.write_text('test: give candidate witnesses explicit database ownership\n\nReplace reflected SendWorker class initialization with explicit owned start_db and the minimum equivalent fictional graph setup. Keep all20 test methods and assertions identical. The existing suite ownership guard can now see the actual fixture boundary; no guard change, skip or dummy startup is used. Runtime remains separately leased.\n\nLanding-Basis: unattended · ruling100, PR70 · witness-only fixture setup, product absent\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
mutate('add','--',path);r=mutate('commit','-F',str(message));(out/'fixture-ownership-commit.stdout').write_text(r.stdout)
head=git('rev-parse','HEAD').strip();assert not git('status','--porcelain')
receipt={'base':base,'head':head,'tree':git('rev-parse','HEAD^{tree}').strip(),'test_methods_ast_identical':True,'test_methods':20,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'numstat':git('diff','--numstat',base,head),'at':datetime.now(timezone.utc).isoformat(),'runtime':'not run; product absent'}
(out/'fixture-ownership.json').write_text(json.dumps(receipt,indent=2)+'\n')
closure=json.loads((s/'reviewed-local-integration-r12-red-parent-closure-audit.json').read_text());assert closure['source']=='ee39139f7518002d002ef31a820c6a086024d850' and closure['oracle_exit']==1 and closure['ports_free'] and closure['all_observed_absent']
release={'r12_lease_closed':True,'worker':81,'name':'spine-intake-test-pg-81','port':5582,'source':head,'at':datetime.now(timezone.utc).isoformat(),'scope':'One root historical predecessor collision; local existing image,600s child, immediate observed ID/Created/volume journal and owned cleanup only. No competing DB. No production implementation until actual semantic failure; no test missing-import RED credit.'}
q=s/'living-candidate-runtime-release.json';assert not q.exists();q.write_text(json.dumps(release,indent=2)+'\n')
for p in [Path(__file__),q,*[p for p in out.iterdir() if p.is_file()]]:subprocess.run(['python3',str(s/'copy-report.py'),str(p),str(prefix/p.relative_to(s)),str(c)],check=True,capture_output=True)
t=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S IST');d=c/'exchange/DOCKET-2026-09-26.md'
with d.open('a') as f:f.write(f'- ({t}) **PR70 explicit owned fixture and bounded predecessor runtime released**. Source{head}/tree{receipt["tree"]}; only reflected startup replaced by real explicit start_db/minimum fictional graph setup;20test-methodASTs identical. Both witness commits preserved. Exact R12 captured-resource closure checked; rootworker81/5582 localimage600s lease granted for actual old-assess conservation collision only. Controller persists observedID/Created/volumes and reaps own child/cleans owned resources. Invocation/result not yet claimed; product absent and all holds remain.\n')
with (s/'cost-ledger-2026-09-26.md').open('a') as f:f.write(f'|root · candidate predecessor runtime release|{t}|GPT-6 Astra xhigh|unavailable|unavailable|20witness methods conserved; explicit actual DB ownership; one finite old-writer incompatibility attempt|No child delegation or concurrent database; not yet invoked|\n')
shutil.copyfile(s/'cost-ledger-2026-09-26.md',c/prefix/'scripts/cost-ledger-2026-09-26.md')
print(json.dumps(dict(receipt,docket_lines=len(d.read_text().splitlines()),cost_lines=len((s/'cost-ledger-2026-09-26.md').read_text().splitlines()))))
