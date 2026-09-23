"""Compose finite reviewed server changes against their exact shared ancestor."""
import ast
import difflib
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
parents = {
    'exchange/r6-holds-review-binding-2026-09-14/source-manifest.json':
        'e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2',
    'exchange/correction-audience-anchor-2026-09-15/source-manifest.json':
        'e34dae782e1b070b3b4c80ed0dab7b03f9a9c2c7c2584725f8c041651c4b41d1',
    'exchange/quarantine-review-binding-2026-09-15/server-v2/source-manifest.json':
        '8323a84b0a47c4fde47ffaa6052e601105b2b6570e2da8bbb3f1fe7634b01e7c',
    'exchange/quarantine-proposed-reason-2026-09-15/source-manifest.json':
        '0eeef8b12599fd8f383dfe048c4afec841079122bffd1126f687809369e40ed6',
}
loaded = []
for name,digest in parents.items():
    assert sha(ROOT/name) == digest,name
    loaded.append(json.loads((ROOT/name).read_text()))
base, correction, quarantine, client = loaded
api = 'packages/spine/api/console_api.py'
chosen = {n:dict(e,owner='correction') for n,e in correction['files'].items()}
superseded = []
for name,item in quarantine['files'].items():
    if name not in chosen:
        chosen[name] = dict(item,owner='quarantine')
    elif chosen[name]['candidate_sha256'] != item['candidate_sha256'] and name != api:
        assert item['candidate_sha256'] == base['files'][name]['candidate_sha256'],name
        superseded.append(name)
assert len(chosen) == 50 and len(superseded) == 5
for name,item in client['submitted_files'].items():
    if name.startswith('packages/'):
        assert name not in chosen,name
        chosen[name] = {'candidate_path':'exchange/quarantine-proposed-reason-2026-09-15/candidate/'+name,
                        'candidate_sha256':item['candidate_sha256'],
                        'source_sha256':item['actual_original_sha256'],'owner':'reader'}
assert len(chosen) == 54


def preserve(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        assert path.read_bytes() == data,path
    else:
        path.write_bytes(data)


for subject in (base,correction,quarantine):
    for name,item in subject['files'].items():
        assert sha(ROOT/item['candidate_path']) == item['candidate_sha256'],name
texts = {label:(ROOT/subject['files'][api]['candidate_path']).read_text()
         for label,subject in [('left',correction),('base',base),('right',quarantine)]}


def unit(text,kind):
    nodes = [n for n in ast.parse(text).body if
             (kind=='function' and isinstance(n,ast.FunctionDef) and n.name=='_notice_review_or_act') or
             (kind=='import' and isinstance(n,ast.ImportFrom) and n.module=='packages.spine.notify.notice_action_review')]
    assert len(nodes)==1
    node=nodes[0]
    start=min([node.lineno]+[d.lineno for d in getattr(node,'decorator_list',[])])-1
    return ''.join(text.splitlines(True)[start:node.end_lineno])


merged_text=texts['right']
correction_rebuilt=texts['base']
for kind in ('function','import'):
    old,new=unit(texts['base'],kind),unit(texts['left'],kind)
    assert old!=new and unit(texts['right'],kind)==old,kind
    assert merged_text.count(old)==correction_rebuilt.count(old)==1,kind
    merged_text=merged_text.replace(old,new)
    correction_rebuilt=correction_rebuilt.replace(old,new)
assert correction_rebuilt==texts['left'],'Correction has changes outside the two declared units'
inverse=merged_text
for kind in ('function','import'):
    old,new=unit(texts['base'],kind),unit(texts['left'],kind)
    assert inverse.count(new)==1
    inverse=inverse.replace(new,old)
assert inverse==texts['right'],'Quarantine changed outside the two declared units'
merged=merged_text.encode()
ast.parse(merged)
preserve(HERE/'api-merge.json',(json.dumps({'instrument':'exact parsed function/import substitution with bidirectional byte checks',
    'prior_diff3_failure':'history/diff3-first/merged-api.txt',
    'basis':{k:base['files'][api]['candidate_sha256'] if k=='base' else s['files'][api]['candidate_sha256']
                         for k,s in [('base',base),('left',correction),('right',quarantine)]},
    'merged_sha256':hashlib.sha256(merged).hexdigest(),'superseded_unchanged_ancestor_sources':sorted(superseded)},indent=2)+'\n').encode())
original, before, after, records = {},{},{},{}
for name,item in chosen.items():
    source = ROOT/item['candidate_path']
    assert sha(source) == item['candidate_sha256'],name
    actual = ROOT/name
    original[name] = actual.read_bytes() if actual.exists() else None
    assert (hashlib.sha256(original[name]).hexdigest() if original[name] is not None else None) == item['source_sha256'],name
    before[name] = (ROOT/correction['files'][name]['candidate_path']).read_bytes() if name in correction['files'] else original[name]
    body = merged if name == api else source.read_bytes()
    after[name] = body
    if name.endswith('.py'):
        compile(body,name,'exec')
    preserve(HERE/'files'/name,body)
    records[name] = {'candidate_path':str((HERE/'files'/name).relative_to(ROOT)),
        'candidate_sha256':hashlib.sha256(body).hexdigest(),'source_sha256':item['source_sha256'],
        'selected_parent_path':item['candidate_path'],'selected_parent_sha256':item['candidate_sha256'],
        'composition':'exact disjoint function/import merge' if name==api else item['owner']}
patches = {}
for filename,basis in [('own-delta.patch',before),('candidate.patch',original)]:
    patch = ''.join(''.join(difflib.unified_diff((basis[n] or b'').decode().splitlines(True),after[n].decode().splitlines(True),
        fromfile='a/'+n if basis[n] is not None else '/dev/null',tofile='b/'+n)) for n in records).encode()
    with tempfile.TemporaryDirectory(prefix='libration-console-server-reconstruction-') as temp:
        directory=Path(temp)
        for n,body in basis.items():
            if body is not None:
                p=directory/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
        result=subprocess.run(['/usr/bin/patch','-p1','--batch','--fuzz=0'],cwd=directory,input=patch,capture_output=True)
        output=result.stdout+result.stderr
        assert result.returncode==0 and b'offset' not in output and b'fuzz' not in output,output
        assert all((directory/n).read_bytes()==after[n] for n in records)
    preserve(HERE/filename,patch)
    patches[filename]={'sha256':hashlib.sha256(patch).hexdigest(),'changed_targets':sum(basis[n]!=after[n] for n in records)}
out={'status':'frozen exact server composition; integrated tests and independent review owed',
     'parents':parents,'files':records,'merged_target':api,'patches':patches,
     'prepare_sha256':sha(Path(__file__)),'merge_evidence_sha256':sha(HERE/'api-merge.json')}
preserve(HERE/'source-manifest.json',(json.dumps(out,indent=2)+'\n').encode())
print(json.dumps({'manifest':sha(HERE/'source-manifest.json'),'sources':len(records),
                  'api':hashlib.sha256(merged).hexdigest(),'patches':patches},indent=2))
