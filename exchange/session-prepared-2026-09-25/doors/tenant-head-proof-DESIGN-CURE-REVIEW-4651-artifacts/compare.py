*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import hashlib,json,subprocess
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
A=S/'doors/tenant-head-proof-DESIGN-CURE-REVIEW-4651-artifacts'
W='~/.codex/worktrees/percard-sort-door/Libration AI Platform'
W2='~/.codex/worktrees/platform-landing/Libration AI Platform'
BASE='2e140b58cd1e5432bf1260c780740799262f2356'; R10='25b48aef2bdf9ff39e5f97ef9dab211c354ff136'
def git(*argv,where=W): return subprocess.check_output(['git','-C',where,*argv])
def sha(b):return hashlib.sha256(b).hexdigest()
def meta(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def dump(name,value):(A/name).write_text(json.dumps(value,indent=2)+'\n')
m=S/'makers/tenant-head-proof-DESIGN-CURE-4650-artifacts/manifest.json'
assert sha(m.read_bytes())=='ba1457f281fc1a0ce5d6d2169b84f32582b2c3daf581bf688f8275a7836af1c1'
ents=json.loads(m.read_text())['entries'];assert len(ents)==10
for e in ents:assert meta(Path(e['path']))==e
seams=['packages/spine/store/anchor.py','packages/spine/proof/export.py','packages/spine/proof/verify.py','verifier/verify_libration_export.py','verifier/EXPORT_FORMAT.md','packages/spine/tests/test_migrations.py','packages/spine/tests/test_tenant_coherence.py','packages/spine/tests/test_schema_immutability.py','packages/spine/tests/test_proof_verify.py','packages/spine/tests/test_third_party_verifier.py','packages/spine/tests/test_worker_seams.py','packages/spine/worker.py','tools/stranger_sources.json']
def migrations(ref):return [p for p in git('ls-tree','-r','--name-only',ref,'--','db/migrations/').decode().splitlines() if p.endswith('.sql')]
bm=migrations(BASE);rm=migrations(R10);assert bm==rm and len(rm)==126
pairs=[]
for p in seams+rm:
 b=git('show',BASE+':'+p);r=git('show',R10+':'+p)
 assert b==r,p
 pairs.append({'path':p,'base_blob':git('rev-parse',BASE+':'+p).decode().strip(),'R10_blob':git('rev-parse',R10+':'+p).decode().strip(),'bytes':len(r),'sha256':sha(r),'equal':b==r})
binding=git('show',R10+':tools/stranger_sources.json');d=json.loads(binding);old=json.loads(git('show',BASE+':tools/stranger_sources.json'))
assert len(d['files'])==14 and len(d['required_ids'])==6 and d==old
actual=[]
for p,h in d['files'].items():
 b=git('show',R10+':'+p);assert sha(b)==h
 actual.append({'path':p,'bytes':len(b),'sha256':sha(b),'declared_sha256':h,'match':True})
(A/'R10-stranger_sources.json').write_bytes(binding)
(A/'R10-full-numstat.txt').write_bytes(git('diff','--numstat',BASE,R10))
(A/'R10-seam-diff.patch').write_bytes(git('diff',BASE,R10,'--',*seams,'db/migrations/'))
assert (A/'R10-seam-diff.patch').stat().st_size==0
head2=git('rev-parse','HEAD',where=W2).decode().strip();status=git('status','--porcelain=v1',where=W2).decode()
assert head2=='452bc9c79443b44a71e70373ec014683884e6b08' and status==''
originals=[S/'makers/tenant-head-proof-DESIGN-4650.md',S/'doors/tenant-head-proof-DESIGN-REVIEW-4651.md']
assert sha(originals[0].read_bytes())=='6aa4c7350a63440867fa58d913c9eea61dea8ae15ae1d578ab3621f98509a03e'
assert sha(originals[1].read_bytes())=='1329f76f0c9a7f3b1a73c5272de6d2f17f60445b9e94095f181e6feb1e211f77'
# Read-only snapshots of critical current seams; exact source, no imports.
for p in seams[:4]+['packages/spine/worker.py','packages/spine/tests/test_worker_seams.py']:
 (A/(p.replace('/','__')+'.source')).write_bytes(git('show',R10+':'+p))
report={'base':BASE,'R10':R10,'R10_tree':git('rev-parse',R10+'^{tree}').decode().strip(),'maker_manifest':meta(m),'maker_entries_verified':ents,'originals_preserved':[meta(p) for p in originals],'proof_seam_count':len(seams),'migration_count':len(rm),'comparisons':pairs,'bindings':actual,'required_ids':d['required_ids'],'reviewed_base':d['reviewed_base'],'bindings_document_equal':d==old,'W2_head':head2,'W2_porcelain':status,'scope':'Git/file reads and stdlib hashing only; no project imports, implementation or runtime suite'}
assert report['R10_tree']=='15bb061cb1a7ac63765df02cffec658fdf252f5b'
dump('independent-R10-receipts.json',report)
print(json.dumps({'maker_entries':len(ents),'unchanged_proof_seams':len(seams),'unchanged_migrations':len(rm),'actual_bindings_matched':len(actual),'selectors_unchanged':len(d['required_ids']),'W2_clean':status=='','R10_tree':report['R10_tree']},indent=2))
