*Landed copy: 4 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import subprocess,json,hashlib,os
s=Path(__file__).parent;w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform');c=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
base='ac26388c7d8173a6d0942dbbfb351a58ace913b3';r9='66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1';old='77475881def7f3594806c7e94623d0ab50b100c8'
units=[{'unit':'bounded_synthetic_ceremony_cure','base':old,'source_tip':'b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d'},
       {'unit':'bounded_namespace_source_cure','base':old,'source_tip':'452bc9c79443b44a71e70373ec014683884e6b08'},
       {'unit':'delivery_receipt_recovery','base':r9,'source_tip':'2e140b58cd1e5432bf1260c780740799262f2356'}]
def run(*a,check=True):return subprocess.run(['git','-C',str(w),*a],capture_output=True,text=True,check=check)
def git(*a):return run(*a).stdout.strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert '## PR-62 ' in (c/'exchange/PRESUMED_RULINGS.md').read_text()
assert git('rev-parse','HEAD')==r9 and not git('status','--porcelain') and git('rev-parse','origin/main')==base
assert not git('branch','--list','codex/reviewed-local-integration-r10')
report_pins={'doors/stranger-stage2-cure-DOOR-4645.md':'bd17ff6cc906f4ec3f3e71b9aff398cd2abf941e5d217883b691993215763ffd',
 'doors/stranger-stage2-cure-BYPASS-root.md':'9dded18cea07138fc07a1d4ce1966c1e74dc5eb7290b39859b4b10d743b81cfa',
 'doors/stranger-namespace-cure-DOOR-4645.md':'2123a78c418c4cdc03d0414505feaa95d6b1c5c24f1c76b756830e74e643dc8d',
 'doors/delivery-receipt-recovery-DOOR-4645.md':'ebbd3eab7c5335c9c35d3d2d54d9f3209c7d58c809bf16256b7104a51954f37e'}
for name,value in report_pins.items():assert sha(s/name)==value,name
out=s/'local-integration-r10-composition';out.mkdir(exist_ok=False)
run('switch','-c','codex/reviewed-local-integration-r10')
picks=[];maps=[];guards=[]
for unit in units:
    commits=git('rev-list','--reverse',unit['base']+'..'+unit['source_tip']).splitlines();assert len(commits)==3
    unit['picks']=commits
    for source in commits:
        before=git('rev-parse','HEAD')
        q=run('-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','cherry-pick','-x',source,check=False)
        (out/(source+'-pick.log')).write_text(q.stdout+q.stderr)
        if q.returncode:
            conflicts=git('diff','--name-only','--diff-filter=U').splitlines()
            assert conflicts==['ARCHITECTURE_MAP.md'],(source,conflicts,q.stderr)
            (out/(source+'-map-conflict.txt')).write_bytes((w/'ARCHITECTURE_MAP.md').read_bytes())
            generated=subprocess.check_output(['python3',str(w/'tools/archmap.py')],cwd=w,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
            (w/'ARCHITECTURE_MAP.md').write_bytes(generated);run('add','--','ARCHITECTURE_MAP.md')
            (out/(source+'-resolved-index.patch')).write_text(git('diff','--cached')+'\n')
            q=subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','cherry-pick','--continue'],env=dict(os.environ,GIT_EDITOR='true'),capture_output=True,text=True)
            (out/(source+'-continue.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            maps.append({'source':source,'resolution':'unchanged generator on combined tree','sha256':hashlib.sha256(generated).hexdigest(),'not_external_landing_hunk_guard':True})
        head=git('rev-parse','HEAD');assert git('rev-parse',head+'^')==before
        assert 'cherry picked from commit '+source in git('show','-s','--format=%B',head)
        assert git('show','-s','--format=%an%n%ae%n%cn%n%ce',head)=='Codex\[an address-shaped token the person-data guard refuses, redacted]\nCodex\[an address-shaped token the person-data guard refuses, redacted]'
        for path in git('diff','--name-only',source+'^',source).splitlines():
            if path=='ARCHITECTURE_MAP.md':continue
            maker_blob=git('rev-parse',source+':'+path);integrated_blob=git('rev-parse',head+':'+path)
            assert maker_blob==integrated_blob,(source,path)
            a=run('diff',source+'^',source,'--',path).stdout;b=run('diff',before,head,'--',path).stdout
            assert a==b,(source,path,'diff differs')
            guards.append({'source':source,'integrated':head,'path':path,'maker_blob':maker_blob,'integrated_blob':integrated_blob,'whole_diff_equal':True})
        picks.append({'source':source,'integrated':head})
head=git('rev-parse','HEAD');assert not git('status','--porcelain')
expected={'ARCHITECTURE_MAP.md'}
for unit in units:
    for path in git('diff','--name-only',unit['base'],unit['source_tip']).splitlines():
        expected.add(path)
        if path!='ARCHITECTURE_MAP.md':assert git('rev-parse',head+':'+path)==git('rev-parse',unit['source_tip']+':'+path)
assert set(git('diff','--name-only',r9,head).splitlines())==expected
# In particular, retain R9's newer query unit absent from the two older source bases.
for path in git('diff','--name-only',old,r9).splitlines():
    if path!='ARCHITECTURE_MAP.md':assert git('rev-parse',r9+':'+path)==git('rev-parse',head+':'+path)
for path in ['exchange/CAPABILITY_LEDGER.md','exchange/TESTING_DOCTRINE.md','exchange/CHECKER_CHANGES.md','tools/stranger_sources.json']:
    assert git('rev-parse',r9+':'+path)==git('rev-parse',head+':'+path)
checks=[]
for name,argv in [('map',['python3',str(w/'tools/archmap.py'),'--check']),('all-five',['python3',str(w/'evals/check_landing.py'),'--base',base,'--head',head]),('diff',['git','-C',str(w),'diff','--check',r9,head])]:
    q=subprocess.run(argv,cwd=w,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),capture_output=True,text=True)
    (out/(name+'.log')).write_text(q.stdout+q.stderr);checks.append({'name':name,'argv':argv,'exit':q.returncode});assert q.returncode==0,(name,q.stdout,q.stderr)
inv=json.loads((s/'local-integration-inventory-r9.json').read_text());inv['units']+=units;inv['source_boundary']='Preserved R9 plus reviewed PR56/PR57/PR59 source histories, explicit generated combined map; no fresh remote cut, external landing or admission.';inv['preserved_integration_parent']=r9;inv['verification_head']=head
all_picks=[p for u in inv['units'] for p in u['picks']];assert len(all_picks)==len(set(all_picks))==63 and len(inv['units'])==25
assert int(git('rev-list','--count',base+'..'+head))==64
(s/'local-integration-inventory-r10.json').write_text(json.dumps(inv,indent=2)+'\n')
proof={'head':head,'tree':git('rev-parse','HEAD^{tree}'),'preserved_R9':r9,'recorded_remote_base':base,'units':units,'new_picks':picks,'non_map_guards':guards,'generated_map_resolutions':maps,'delta_numstat':git('diff','--numstat',r9,head),'delta_shortstat':git('diff','--shortstat',r9,head),'new_paths':sorted(expected),'checks':checks,'source_clean':not git('status','--porcelain'),'new_runtime_not_started':True,'composition_review_owed':True,'completed':datetime.now(timezone.utc).isoformat()}
(s/'local-integration-r10-ancestry-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
(s/'local-integration-r10-head.txt').write_text(head+'\n');print(json.dumps(proof))
