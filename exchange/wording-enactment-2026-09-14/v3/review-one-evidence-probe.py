"""Independent reconstruction of final evidence references; no live edits."""
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
REPO=HERE.parents[2]
FINAL=BASE/'evidence-candidate'
NODE=Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
os.environ['PATH']=str(NODE.parent)+os.pathsep+os.environ['PATH']
sys.dont_write_bytecode=True
def sha(data):return hashlib.sha256(data).hexdigest()
assert sha((FINAL/'candidate.patch').read_bytes())=='3aa43154130e874fc1f0d066bd09f09fe79dc847337c0974de593d19bd4de8cb'
manifest=json.loads((FINAL/'verification.json').read_text())
def blocks(path):
    result={}
    for body in re.split(r'(?=^--- )',path.read_text(),flags=re.M):
        match=re.search(r'^\+\+\+ b/(.+)$',body,re.M)
        if match:result[match[1]]=body
    return result
before=blocks(HERE/'candidate.patch');after=blocks(FINAL/'candidate.patch')
assert len(before)==6 and len(after)==8
for name in before:
    if name!='design/console/COPY_CATALOG.json':assert before[name]==after[name],name
for name,digest in manifest['inputs'].items():assert sha((BASE/name).read_bytes())==digest
result={'combined_patch_sha256':manifest['patch_sha256'],'unchanged_v3_patch_blocks':5}
with tempfile.TemporaryDirectory(prefix='libration-d10-evidence-review-one-') as temp:
    root=Path(temp)
    patches=[FINAL/'candidate.patch',BASE/'product-cure.patch']
    files=set(after)|set(blocks(patches[1]))
    files.update('web/src/console/'+p.name for p in (REPO/'web/src/console').glob('*.tsx') if not p.name.endswith(('.test.tsx','.spec.tsx')))
    files.update(('design/console/DESIGN.md','design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html'))
    for name in files:
        old=REPO/name;target=root/name;target.parent.mkdir(parents=True,exist_ok=True)
        if old.exists():target.write_bytes(old.read_bytes())
    for path in patches:
        applied=subprocess.run(['git','apply',str(path)],cwd=root,capture_output=True,text=True)
        assert applied.returncode==0,applied.stderr
    for name,values in manifest['targets'].items():
        assert sha((root/name).read_bytes())==values['candidate_sha256'],name
        assert (root/name).read_bytes()==(FINAL/'files'/name).read_bytes(),name
    dependencies=root/'web/node_modules';dependencies.mkdir()
    (dependencies/'typescript').symlink_to(REPO/'web/node_modules/typescript',target_is_directory=True)
    path=root/'packages/spine/tests/test_console_panel_sentences.py'
    spec=importlib.util.spec_from_file_location('independent_d10_evidence',path)
    guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)
    catalog=json.loads((root/'design/console/COPY_CATALOG.json').read_text())
    original=json.loads((BASE/'v2/COPY_CATALOG.json').read_text())
    assert catalog['version']==original['version']==2
    result['references']=[]
    for order in ('one','two'):
        relative=f'evidence/doors/d10-source-review-{order}-2026-09-14.md'
        copied=(root/relative).read_bytes();actual=(BASE/f'v2/independent-review-{order}.md').read_bytes()
        assert copied==actual
        assert b'REFUSED' in copied and b'D10-COPY-REVIEW' in copied
        body,inode,canonical=guard.read_review(relative)
        assert body==actual
        result['references'].append({'path':relative,'sha256':sha(actual),'device_inode':list(inode),'actual_original_bytes':True})
    assert result['references'][0]['device_inode']!=result['references'][1]['device_inode']
    reviewed=0
    for old,new in zip(original['entries'],catalog['entries'],strict=True):
        assert {k:v for k,v in old.items() if k!='reviews'}=={k:v for k,v in new.items() if k!='reviews'}
        assert guard.entry_digest(new)==manifest['unchanged_entry_digests'][new['key']]
        if new['authority']=='founder-adopted':assert new['reviews']==[]
        else:
            reviewed+=1
            assert new['reviews']==manifest['review_references']
        guard.validate_entry(new)
    assert reviewed==11
    log=io.StringIO()
    ran=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(guard))
    (HERE/'review-one-evidence-guard-output.txt').write_text(log.getvalue())
    assert ran.testsRun==27 and ran.wasSuccessful()
    result.update({'all_17_entry_contents_unchanged':True,'review_references_added_to':reviewed,
        'guard':{'methods':ran.testsRun,'failures':len(ran.failures),'errors':len(ran.errors)},
        'actual_evidence_opens_unmocked':True,'source_overlay':'explicit public file list; TypeScript dependency symlink only',
        'node':subprocess.check_output([str(NODE),'--version'],text=True).strip()})
(HERE/'review-one-evidence-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
