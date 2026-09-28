*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,hashlib
s=Path(__file__).parent;w=Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform')
base='25b48aef2bdf9ff39e5f97ef9dab211c354ff136';head='b7f67b8a6a5f91b23826306ae8e1ca43da71e095'
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],text=True)
assert git('rev-parse','HEAD').strip()==head and not git('status','--porcelain')
inventory=json.loads((s/'local-integration-inventory-r10.json').read_text())
newunits=[('audience-diagnostic-pr64-65','local-integration-r11-diagnostic'),('approved-reassess-identity-pr66','local-integration-r11-identity'),('reassess-rides-order-pr67','local-integration-r11-rides')]
proof=[]
for label,folder in newunits:
    r=json.loads((s/folder/'result.json').read_text())
    sources=[]
    for pick in r['picks']:
        src,dst=pick['source'],pick['head'];sources.append(src)
        paths=git('diff-tree','--no-commit-id','--name-only','-r',src).splitlines()
        for p in paths:
            if p=='ARCHITECTURE_MAP.md':continue
            source_patch=git('diff','--binary','--no-ext-diff',src+'^',src,'--',p)
            picked_patch=git('diff','--binary','--no-ext-diff',dst+'^',dst,'--',p)
            assert source_patch==picked_patch,(src,dst,p)
            assert git('rev-parse',src+':'+p)==git('rev-parse',dst+':'+p)
            proof.append({'source':src,'picked':dst,'path':p,'patch_sha256':hashlib.sha256(source_patch.encode()).hexdigest(),'end_blob':git('rev-parse',dst+':'+p).strip()})
    inventory['units'].append({'unit':label,'source_tip':sources[-1],'picks':sources})
inventory.update({'preserved_integration_parent':base,'verification_head':head,'source_boundary':'Preserved reviewed R10 plus independently reviewed PR64/65, PR66 and PR67. Two retained intermediate census failures corrected by unchanged generator in separate additive map commits. No remote cut or admission.'})
(s/'local-integration-inventory-r11.json').write_text(json.dumps(inventory,indent=2)+'\n')
def tree(ref):return {e.split('\t',1)[1]:e.split('\t',1)[0] for e in git('ls-tree','-r',ref).splitlines()}
old,new=tree(base),tree(head)
unchanged=[]
for p,blob in old.items():
    if p not in {'ARCHITECTURE_MAP.md','packages/spine/notify/reassess.py'}:assert new.get(p)==blob,p;unchanged.append(p)
bindings=json.loads((w/'tools/stranger_sources.json').read_text())
report={'base':base,'head':head,'tree':git('rev-parse',head+'^{tree}').strip(),'nonmap_whole_diff_and_end_blob_proofs':proof,'new_unit_count':len(newunits),'total_units':len(inventory['units']),'source_pick_count':len({p for u in inventory['units'] for p in u['picks']}),'commits_over_recorded_origin':int(git('rev-list','--count',inventory['base']+'..'+head)),'unchanged_old_paths':len(unchanged),'old_recursive_test_paths':len([p for p in old if p.startswith('packages/spine/tests/')]),'old_migration_paths':len([p for p in old if p.startswith('db/migrations/')]),'changed_paths':git('diff','--name-status',base,head),'numstat':git('diff','--numstat',base,head),'shortstat':git('diff','--shortstat',base,head).strip(),'clean':True,'recorded':datetime.now(timezone.utc).isoformat(),'scope':'Root source-composition claims for independent review; no new runtime or admission.'}
(s/'local-integration-r11-ancestry-proof.json').write_text(json.dumps(report,indent=2)+'\n')
(s/'local-integration-r11-head.txt').write_text(head+'\n')
brief=f'''# R11 independent source-composition review before full oracle

You spawn no agents. Reused4645, GPT-6 Astra high. T2 notification/proof-adjacent local composition review; no actual real-use act. You made none of this source composition. Root authored new product/witness changes; your PR64/65 and PR66 signatures and 4651's separate PR67 signature are whole below. Source-first review; no oracle/test/DB/container/server/resource lease. Pure map/check_landing and Git/hash analysis allowed, bounded60 seconds per child. No source/ref/index/map/canon/register/ledger/status/admission or held action. W3 remains clean425afb; inspect W4 or immutable Git objects only.

W4={w}, clean exact {head}, tree {report['tree']}, branch codex/reviewed-local-integration-r11. Preserved R10={base}, recorded remote ac26388c7d8173a6d0942dbbfb351a58ace913b3; no fresh remote cut claimed. S={s}. Read S/local-integration-inventory-r11.json, S/local-integration-r11-ancestry-proof.json and all three local-integration-r11-{{diagnostic,identity,rides}} receipts. The two stale intermediate map censuses are retained and later fixed in separate commits; no history rewrite or intermediate-source admission. Final source-map generator is unchanged.

Whole unit reviews: doors/audience-diagnostic-cure-RECHECK-4645.md (461c609120da192ced824b7ba1d4afd459ddb9a5c7d60989bea8d72f4dd9d4bf), doors/approved-reassess-identity-source-DOOR-4645.md (ebaf52a9f233d5d34827d08640248e4a45d8d96f3632fe8f2365ea0a5488f795), doors/reassess-rides-order-source-DOOR-4651.md (3cf345421c5f0538c22eb1bb08a3fdd56afb263a433baf8fc69281dc37252192). Reuse exact first two semantic reviews; read the third whole with its source scope and controller/transaction limits. Review this combined artifact, not your own reports as artifacts. No additional bypass required by a new instrument: product units change no instrument; prior R10 instrument review history remains unchanged.

Independently verify nine source picks and {len(proof)} non-map complete-diff/end-blob equalities; derive counts rather than trusting root's {report['total_units']} units/{report['source_pick_count']} distinct sources/{report['commits_over_recorded_origin']} ancestor commits. Verify final new unit files equal exact reviewed bytes, no lost older source, existing tests/migrations/14 actual stranger bindings and sealed/claim/status files unchanged. Map old entries conserved and actual final regeneration, all-five over R10 and recorded-origin ranges, diff clean. Check interaction seams: pure diagnostic remains unused, identity behavior retained when common record lock moves, default/caller transaction distinctions, unchanged exact sending refusal. No full living-audience, broader isolation or parent-state claim.

Scope a final bounded source-composition SAFE/REFUSED only. Prior R10 runtime covers only R10; fresh fulloracle on final R11 remains owed. No reviewer runtime lease; root may prepare an unchanged-mechanism runner but no invocation until your complete account and all resource closures are checked. Preserve checker errors/corrections, intermediate map failures, original unit refusals, sampled resource limitations and every held action. Save complete S/doors/local-integration-r11-COMPOSITION-4645.md plus concise independent source audit/manifest. If report writing fails, return whole text. End with exact clean state and no resources; stop after handback.
'''
(s/'briefs/local-integration-r11-COMPOSITION-4645.md').write_text(brief)
print(json.dumps({k:v for k,v in report.items() if k!='nonmap_whole_diff_and_end_blob_proofs'},indent=2))
