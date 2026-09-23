"""Reconstruct only the finite frozen subjects in reviewer-owned directories."""
import hashlib,json,shutil,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent
P=R.parent
ROOT=P.parents[1]
B=ROOT/'exchange/r6-freeze-review-binding-2026-09-14/composition-v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'source-manifest.json')=='e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2'
m=json.loads((P/'source-manifest.json').read_text());b=json.loads((B/'source-manifest.json').read_text())
assert sha(P/'candidate.patch')==m['candidate_patch_sha256']
assert sha(P/'own-delta.patch')==m['own_delta_patch_sha256']
observed={}
for name,item in m['files'].items():
    assert sha(ROOT/item['candidate_path'])==item['candidate_sha256'],name
    current=sha(ROOT/name) if (ROOT/name).exists() else None
    assert current==item['source_sha256'],name
    observed[name]={'actual_source_sha256':current,'candidate_sha256':item['candidate_sha256']}
for name,digest in m['frozen_originals'].items():assert sha(ROOT/name)==digest,name
records=[]
for mode,patch,targets in [('own-delta','own-delta.patch',m['delta_files']),('cumulative','candidate.patch',list(m['files']))]:
    temp=R/('reconstruction-'+mode)
    assert not temp.exists(),str(temp)
    temp.mkdir()
    try:
        for name in targets:
            if mode=='own-delta' and name in b['files']:source=ROOT/b['files'][name]['candidate_path']
            else:source=ROOT/name
            if source.exists():
                dest=temp/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(source.read_bytes())
        result=subprocess.run(['/usr/bin/patch','--batch','--forward','-p1','--fuzz=0','-i',str(P/patch)],cwd=temp,text=True,capture_output=True)
        (R/('patch-'+mode+'.txt')).write_text(result.stdout+result.stderr)
        assert result.returncode==0,result.stdout+result.stderr
        for name in targets:assert sha(temp/name)==m['files'][name]['candidate_sha256'],name
        records.append({'mode':mode,'target_count':len(targets),'all_hashes_match':True,'patch_exit':result.returncode})
    finally:shutil.rmtree(temp)
    records[-1]['owned_directory_removed']=not temp.exists()
# Verify _open text and module change boundary by AST, ignoring line offsets.
import ast
original=ast.parse((ROOT/'packages/spine/escalation.py').read_text());candidate=ast.parse((ROOT/m['files']['packages/spine/escalation.py']['candidate_path']).read_text())
extract=lambda tree:next(node for node in tree.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and node.name=='_open')
assert ast.dump(extract(original),include_attributes=False)==ast.dump(extract(candidate),include_attributes=False)
report={'scope':'T0 report-only; finite byte reconstruction, no Git or product writes','source_manifest_sha256':sha(P/'source-manifest.json'),'candidate_patch_sha256':sha(P/'candidate.patch'),'own_delta_patch_sha256':sha(P/'own-delta.patch'),'documents':{name:sha(P/name) for name in ['README.md','CONTRACT.md','CONTRACT-PRECISION.md'] if (P/name).exists()},'frozen_original_count':len(m['frozen_originals']),'frozen_originals_unchanged':True,'candidate_count':len(observed),'observed_files':observed,'reconstruction':records,'open_ast_unchanged':True,'captures':{name:sha(R/name) for name in ['run_independent.py','independent_probes.py','independent-pg.txt']}}
(R/'binding-verification.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('observed_files','captures')},indent=2))
