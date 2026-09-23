"""Finite pure strings and extracted ReportIn validation. No API import/service."""
from pathlib import Path
import ast
from datetime import datetime
import hashlib
import json
import subprocess
import sys
import unicodedata
import uuid

import pydantic
from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator, ValidationError

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
NODE=Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
paths={
 'client':'exchange/r3-intake-client-2026-09-15/v4/files/web/src/reportSubmission.ts',
 'page':'exchange/r3-intake-client-2026-09-15/v4/files/web/src/ReportPage.tsx',
 'console':'web/src/console/reason.ts',
 'reasons':'packages/spine/reasons.py',
 'api':'exchange/r3-intake-engagement-2026-09-15/iterations/iteration-06/files/packages/spine/api/app.py',
}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bound={name:{'path':path,'sha256':sha(ROOT/path)} for name,path in paths.items()}
assert bound['client']['sha256']=='4ce3bae29a97273319b9a95783af33ba5659007da43022b07c60546d51e07767'
assert bound['page']['sha256']=='a5063a45eadb49107079d9e17117f83038a178089b48824ce9d440bec94ee585'
api_source=(ROOT/paths['api']).read_text()
model_node=next(n for n in ast.parse(api_source).body if isinstance(n,ast.ClassDef) and n.name=='ReportIn')
model_source=ast.get_source_segment(api_source,model_node)
reason_source=(ROOT/paths['reasons']).read_text()
predicate=next(n for n in ast.parse(reason_source).body if isinstance(n,ast.FunctionDef) and n.name=='has_visible_character')
removed=0
for n in model_node.body:
    if isinstance(n,ast.FunctionDef):
        kept=[]
        for statement in n.body:
            if isinstance(statement,ast.ImportFrom) and statement.module=='packages.spine.reasons': removed+=1
            else: kept.append(statement)
        n.body=kept
assert removed==1
namespace={'BaseModel':BaseModel,'ConfigDict':ConfigDict,'Field':Field,'StrictBool':StrictBool,
           'model_validator':model_validator,'uuid':uuid,'datetime':datetime,'__name__':'independent_extracted_model'}
compiled=ast.fix_missing_locations(ast.Module(body=[predicate,model_node],type_ignores=[]))
exec(compile(compiled,'<exact extracted predicate and ReportIn; one import replaced>', 'exec'),namespace)
ReportIn=namespace['ReportIn'];has_visible=namespace['has_visible_character']

def parts(*codepoints): return [{'cp':x} for x in codepoints]
specs=[
 {'name':'empty','parts':[]},
 {'name':'space','parts':parts(0x20)},
 {'name':'tab_newline','parts':parts(9,10)},
 {'name':'nbsp','parts':parts(0xa0)},
 {'name':'bom','parts':parts(0xfeff)},
 {'name':'zero_width_space','parts':parts(0x200b)},
 {'name':'zero_width_joiner','parts':parts(0x200d)},
 {'name':'private_use_e000','parts':parts(0xe000)},
 {'name':'combining_acute','parts':parts(0x301)},
 {'name':'variation_selector','parts':parts(0xfe0f)},
 {'name':'unassigned_0378','parts':parts(0x378)},
 {'name':'codepoint_105c0','parts':parts(0x105c0)},
 {'name':'codepoint_1cc00','parts':parts(0x1cc00)},
 {'name':'astral_smile','parts':parts(0x1f642)},
 {'name':'visible_plus_zwsp','parts':parts(0x41,0x200b)},
 {'name':'visible_plus_nul','parts':parts(0x41,0)},
 {'name':'lone_high_surrogate','parts':parts(0xd800)},
 {'name':'visible_plus_high_surrogate','parts':parts(0x41,0xd800)},
 *[{'name':f'ascii_{n}','parts':[{'cp':0x41,'count':n}]} for n in (20000,20001)],
 *[{'name':f'astral_{n}','parts':[{'cp':0x1f642,'count':n}]} for n in (10000,10001,20000,20001)],
 {'name':'mixed_19999_ascii_plus_astral','parts':[{'cp':0x41,'count':19999},{'cp':0x1f642}]},
]
(HERE/'cases.json').write_text(json.dumps(specs,indent=2)+'\n')
client=json.loads(subprocess.check_output([str(NODE),str(HERE/'measure_client.cjs')],cwd=HERE,text=True,timeout=60))
def validation(text, affirmative):
    payload={'content_text':text,'affirmative_emergency_request':affirmative}
    answer={}
    for mode in ('object','json'):
        try:
            model=(ReportIn.model_validate(payload) if mode=='object'
                   else ReportIn.model_validate_json(json.dumps(payload,ensure_ascii=True)))
            answer[mode]={'accepted':True,'unchanged':model.content_text==text}
        except ValidationError as exc:
            answer[mode]={'accepted':False,'error_types':[e['type'] for e in exc.errors(include_input=False)]}
    return answer
by_name={s['name']:s for s in specs}
for row in client['cases']:
    spec=by_name[row['name']]
    text=''.join(chr(p['cp'])*p.get('count',1) for p in spec['parts'])
    row['python_length']=len(text)
    row['python_visible']=has_visible(text)
    row['python_categories']={f"U+{p['cp']:04X}":unicodedata.category(chr(p['cp'])) for p in spec['parts']}
    row['model_original']=validation(text,row['affirmative'])
    row['model_client_body']=(validation('' if row['body_empty'] else text,row['affirmative']) if row['client_sent'] else None)
assert all(sha(ROOT/x['path'])==x['sha256'] for x in bound.values())
own={p.name:sha(p) for p in (Path(__file__),HERE/'measure_client.cjs',HERE/'cases.json')}
record={'scope':'25 named pure-string cases at two affirmative settings; two stubbed controller response histories. No API import, endpoint, connection or persistence.',
 'runtime':{**client['runtime'],'python':sys.version,'python_unicode':unicodedata.unidata_version,'pydantic':pydantic.__version__},
 'inputs':bound,'own_inputs':own,'extraction':{'class_start_line':model_node.lineno,'class_end_line':model_node.end_lineno,
   'class_source_sha256':hashlib.sha256(model_source.encode()).hexdigest(),
   'change':'Only the local predicate import was replaced by the unchanged extracted actual predicate; no validation rule changed.'},
 'cases':client['cases'],'histories':client['histories'],'bound_inputs_unchanged':True}
out=HERE/'measurement.json';assert not out.exists();out.write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'case_rows':len(client['cases']),'histories':client['histories'],'runtime':record['runtime'],'input_count':len(bound),'inputs_unchanged':True},indent=2))
