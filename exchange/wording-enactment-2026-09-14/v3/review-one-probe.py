"""Independent narrow v3 cure check; no candidate or actual evidence seating."""
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import types
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
V2=HERE.parent/'v2'
REPO=HERE.parents[2]
NODE=Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
os.environ['PATH']=str(NODE.parent)+os.pathsep+os.environ['PATH']
expected={HERE/'candidate.patch':'b752f3631fe681405662e821ae040bc75789aca191712fb95abd771a3a0be7b5',
          HERE/'cure.patch':'b1e035e1937a2ec48bba5e0276bf9200023c343cc7090b68c2b2ceae30495c83'}
for file,digest in expected.items(): assert hashlib.sha256(file.read_bytes()).hexdigest()==digest
assert (HERE/'COPY_CATALOG.json').read_bytes()==(V2/'COPY_CATALOG.json').read_bytes()

def module(directory):
    m=types.ModuleType('review_one_'+directory.name)
    m.__file__=str(REPO/'packages/spine/tests/test_console_panel_sentences.py')
    exec(compile((directory/'test_console_panel_sentences.py').read_text(),str(directory/'test_console_panel_sentences.py'),'exec'),m.__dict__)
    m._SCANNER=directory/'console_strings.cjs';m._CATALOG=directory/'COPY_CATALOG.json'
    return m

old=module(V2);new=module(HERE)
result={'patches':{file.name:digest for file,digest in expected.items()},'node':subprocess.check_output([str(NODE),'--version'],text=True).strip()}
fixture=json.loads((V2/'review-one-results.json').read_text())['syntax']['runtime_class_heritage']['source']
result['original_independent_fixture']={'source':fixture,'v2':old.human_strings(fixture),'v3':new.human_strings(fixture)}
assert result['original_independent_fixture']['v2']==[]
assert result['original_independent_fixture']['v3']==['Unreviewed words.']
js="const fs=require('node:fs'),vm=require('node:vm');const ts=require(require.resolve('typescript',{paths:[process.cwd()+'/web']}));const code=ts.transpileModule(fs.readFileSync(0,'utf8'),{compilerOptions:{target:ts.ScriptTarget.ES2022}}).outputText;const x={};vm.runInNewContext(code,x);process.stdout.write(JSON.stringify({typescript:ts.version,observed:x.observed}));"
result['executed']=json.loads(subprocess.check_output([str(NODE),'-e',js],input=fixture,text=True,cwd=REPO))
assert result['executed']['observed']=='Unreviewed words.'
type_control="interface Tag<T>{};interface Child extends Tag<'Type only'> {};class Parent<T>{};class C extends Parent<'Type only'> implements Tag<'Type only'> {}"
assert new.human_strings(type_control)==[]
result['type_only_control']=[]

with tempfile.TemporaryDirectory(prefix='libration-d10-v3-review-one-') as temp:
    root=Path(temp)
    folder=root/'evidence/doors';folder.mkdir(parents=True)
    entry={'key':'recheck:message','maker':'Synthetic Author','source_sha256':'0'*64,'reviews':[]}
    def observe(m,claims,purpose):
        approve=f'D10-COPY-REVIEW {entry["key"]} {m.entry_digest(entry)} APPROVE {purpose}\n'
        references=[]
        for filename,who,body in [('left.md','Synthetic Left',approve),('right.md','Synthetic Right',claims)]:
            text=f'SYNTHETIC TEST ONLY\nD10-REVIEWER {who}\n'+body
            (folder/filename).write_text(text)
            references.append({'path':'evidence/doors/'+filename,'reviewer':who,'sha256':hashlib.sha256(text.encode()).hexdigest()})
        entry['reviews']=references
        with patch.dict(m.__dict__,{'REPO':root}):
            try:m.validate_reviews(entry,purpose)
            except AssertionError as e:return {'accepted':False,'reason':str(e)}
            return {'accepted':True}
    result['scoped_records']=[]
    for purpose in ('classification-and-truthfulness','machine-classification-and-source-context'):
        prefix=f'D10-COPY-REVIEW {entry["key"]} {new.entry_digest(entry)}'
        approve=f'{prefix} APPROVE {purpose}\n';refuse=f'{prefix} REFUSE {purpose}\n'
        for name,claims,allowed in [
            ('approval_control',approve,True),
            ('refuse_after_approve',approve+refuse,False),
            ('approve_after_refuse',refuse+approve,False),
            ('whitespace_scoped_refusal',approve+'  '+refuse.replace(' REFUSE ','\tREFUSE\t'),False),
            ('duplicate_approval',approve+approve,False),
            ('unknown_scoped_word',approve+f'{prefix} WITHDRAW {purpose}\n',False),
            ('truncated_record',approve+f'{prefix} REFUSE\n',False),
            ('overall_refusal_scope_control',approve+'Overall mechanism REFUSED; copy approval remains.\n',True),
            ('other_digest_control',approve+f'D10-COPY-REVIEW {entry["key"]} {"1"*64} REFUSE {purpose}\n',True),
        ]:
            before=observe(old,claims,purpose);after=observe(new,claims,purpose)
            result['scoped_records'].append({'purpose':purpose,'case':name,'v2':before,'v3':after})
            assert after['accepted']==allowed,(purpose,name,after)
            if name in ('refuse_after_approve','approve_after_refuse'):assert before['accepted']

    # Reconstruct complete proposed bytes independently of maker load.py.
    for patchfile in (HERE/'candidate.patch',HERE.parent/'product-cure.patch'):
        for name in re.findall(r'^\+\+\+ b/(.+)$',patchfile.read_text(),re.M):
            source=REPO/name;target=root/name
            if not target.exists():
                target.parent.mkdir(parents=True,exist_ok=True)
                if source.exists():target.write_bytes(source.read_bytes())
        applied=subprocess.run(['git','apply',str(patchfile)],cwd=root,capture_output=True,text=True)
        assert applied.returncode==0,applied.stderr
    for name in ('Escalations.tsx','Quarantine.tsx'):
        target=root/'web/src/console'/name;target.write_bytes((REPO/'web/src/console'/name).read_bytes())
    sources={name:(root/'web/src/console'/name).read_text() for name in new.ruled_surfaces()}
    new.source=lambda name:sources[name]
    result['entry_digests']={}
    for before,after in zip(old.catalog(),new.catalog(),strict=True):
        assert old.entry_digest(before)==new.entry_digest(after)
        new.validate_instances(after)
        result['entry_digests'][after['key']]=new.entry_digest(after)
    result['census']={name:len(new.human_records(body)) for name,body in sources.items()}
    real_read=Path.read_text
    def authority_read(path,*args,**kwargs):
        if path in (REPO/'A43_PANEL_SENTENCES.md',REPO/'A44_PANEL_SENTENCES_2.md'):
            return real_read(root/path.name,*args,**kwargs)
        return real_read(path,*args,**kwargs)
    capture=io.StringIO()
    with patch.object(Path,'read_text',authority_read):
        ran=unittest.TextTestRunner(stream=capture,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(new))
    (HERE/'review-one-guard-output.txt').write_text(capture.getvalue())
    result['guard']={'methods':ran.testsRun,'failing_subcases':len(ran.failures),'errors':len(ran.errors)}
    assert ran.testsRun==27 and len(ran.failures)==11 and not ran.errors
    assert all('requires two independent semantic approvals' in trace for _,trace in ran.failures)

(HERE/'review-one-results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'executed':result['executed'],'original_independent_fixture':result['original_independent_fixture'],
                 'guard':result['guard'],'census':result['census'],'scoped_cases':len(result['scoped_records'])},indent=2))
