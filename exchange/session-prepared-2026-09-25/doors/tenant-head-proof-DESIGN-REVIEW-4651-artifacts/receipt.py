*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import hashlib,json,subprocess,uuid
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
A=S/'doors/tenant-head-proof-DESIGN-REVIEW-4651-artifacts'
W='~/.codex/worktrees/percard-sort-door/Libration AI Platform'
W2='~/.codex/worktrees/platform-landing/Libration AI Platform'
H='2e140b58cd1e5432bf1260c780740799262f2356'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*args,where=W):return subprocess.check_output(['git','-C',where,*args])
def meta(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
def dump(name,obj): (A/name).write_text(json.dumps(obj,indent=2)+'\n')
m=S/'makers/tenant-head-proof-DESIGN-4650-artifacts/manifest.json'
entries=json.loads(m.read_text())['entries']; receipts=[]
for e in entries:
 r=meta(Path(e['path'])); assert r==e,(r,e);receipts.append(r)
idx=S/'makers/member-appeal-INVESTIGATE-4650-artifacts/source-index.json'
i=json.loads(idx.read_text()); checked=[]
for e in i['sources']:
 b=git('show',H+':'+e['path']); a=Path(e['artifact']).read_bytes()
 assert b==a and len(b)==e['bytes'] and sha(b)==e['sha256']
 assert git('rev-parse',H+':'+e['path']).decode().strip()==e['git_blob']
 checked.append({'path':e['path'],'bytes':len(b),'sha256':sha(b),'git_blob':e['git_blob']})
f=S/'makers/tenant-head-proof-DESIGN-4650-artifacts/source-identities.json';extra=[]
for e in json.loads(f.read_text())['sources']:
 b=git('show',H+':'+e['path']); assert len(b)==e['bytes'] and sha(b)==e['sha256']
 assert git('rev-parse',H+':'+e['path']).decode().strip()==e['blob'];extra.append(e)
for p in ['packages/spine/store/anchor.py','packages/spine/proof/verify.py','verifier/verify_libration_export.py','packages/spine/worker.py','packages/spine/tests/test_worker_seams.py','packages/spine/tests/test_migrations.py','packages/spine/tests/test_tenant_coherence.py','db/migrations/0002_sealed_store.sql','db/migrations/0006_approvals_and_projections.sql']:
 (A/(p.replace('/','__')+'.source')).write_bytes(git('show',H+':'+p))
status=git('status','--porcelain=v1',where=W2).decode(); head2=git('rev-parse','HEAD',where=W2).decode().strip()
assert status=='' and head2=='452bc9c79443b44a71e70373ec014683884e6b08',(status,head2)
assert git('rev-parse',H+'^{tree}').decode().strip()==i['tree']
dump('receipts.json',{'scope':'source reads and stdlib byte calculations only; no imports of product, tests, crypto or DB runtime','head':H,'tree':i['tree'],'design_manifest':meta(m),'design_entries_verified':receipts,'prior_source_index':meta(idx),'prior_report':meta(S/'makers/member-appeal-INVESTIGATE-4650.md'),'snapshot_count':len(checked),'snapshots_verified':checked,'design_source_count':len(extra),'design_sources_verified':extra,'W2_head':head2,'W2_status_porcelain':status})
t='00000000-0000-4000-8000-000000000001';h=7;rh=bytes(range(32));domain=b'Libration:tenant-head:v1\0';pre=domain+uuid.UUID(t).bytes+(1).to_bytes(8,'big')+h.to_bytes(8,'big')+rh
assert len(domain)==25 and len(pre)==89
dump('unsigned-digest-vector.json',{'qualification':'independent stdlib byte-layout arithmetic only, not a signed token or proof witness','tenant_id':t,'seq_from':1,'seq_to':h,'head_row_hash_hex':rh.hex(),'domain_hex':domain.hex(),'preimage_hex':pre.hex(),'preimage_bytes':len(pre),'sha256_D':sha(pre),'old_card_preimage_bytes':48})
print(json.dumps({'design_entries_verified':len(receipts),'snapshots_verified':len(checked),'additional_source_identities_verified':len(extra),'W2':head2,'clean':status=='','vector_preimage_bytes':len(pre),'vector_D':sha(pre)},indent=2))
