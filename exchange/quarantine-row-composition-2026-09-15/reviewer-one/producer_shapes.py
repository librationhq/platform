"""Serialize actual named producer models, not SQL/API/DB execution."""
from pathlib import Path
import ast
from datetime import datetime, timezone, timedelta
import hashlib
import json
from uuid import UUID
from pydantic import BaseModel, ConfigDict

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SELECTED = {
    'packages/spine/console/dispatch_read.py': ['DispatchPage','DispatchAssignment','OpenDispatch'],
    'packages/spine/console/escalation_read.py': ['Escalation','OpenEscalations'],
}
ns = {'__name__':'independent_producer_shapes', 'BaseModel':BaseModel, 'ConfigDict':ConfigDict, 'datetime':datetime}
sources = {}
for rel, names in SELECTED.items():
    src = (ROOT/rel).read_text()
    parsed = ast.parse(src, filename=rel)
    classes = [node for node in parsed.body if isinstance(node,ast.ClassDef) and node.name in names]
    assert [node.name for node in classes] == names
    exec(compile(ast.Module(body=classes,type_ignores=[]),rel,'exec'),ns)
    sources[rel] = {'sha256':hashlib.sha256(src.encode()).hexdigest(),'executed_classes':names}

stamp = datetime(2024,2,29,23,59,59,123456,tzinfo=timezone(timedelta(hours=5,minutes=45)))
a = str(UUID('ABCDEFAB-0000-4000-8000-000000000001'))
b = str(UUID('BCDEFABC-0000-4000-8000-000000000002'))
c = str(UUID('CDEFABCD-0000-4000-8000-000000000003'))
page = dict(page_id=a,subject_kind='fold_quarantine',subject_id=b,card_id=None,
            contact_ref='',channel='seam',sent_at=stamp,ack_deadline=stamp,stale_sealed_at=None)
assignment = dict(assignment_id=a,card_id=c,assignee_ref='',assigned_at=stamp,ack_deadline=stamp)
dispatch = ns['OpenDispatch'](pages=[ns['DispatchPage'](**page),ns['DispatchPage'](**(page|{'page_id':b,'card_id':c,'stale_sealed_at':stamp,'subject_kind':'restore_reach_high_need'}))],assignments=[ns['DispatchAssignment'](**assignment)])
task = dict(member_ref='fictional-member',notice_id=c,reason='endpoint_suppressed',high_need=False,opened_at=stamp,
            notice_owner_ref=None,notice_urgency=None,notice_harm_correction=None,notice_state=None)
contexts = ['notice_owner_ref','notice_urgency','notice_harm_correction','notice_state']
tasks = []
for mask in range(16):
    values = task | {'task_id':str(UUID(int=mask+1))}
    for index,key in enumerate(contexts):
        if mask & (1<<index):
            values[key] = False if key=='notice_harm_correction' else ''
    tasks.append(ns['Escalation'](**values))
escalations = ns['OpenEscalations'](escalations=tasks)
output = {'dispatch':dispatch.model_dump(mode='json'), 'escalations':escalations.model_dump(mode='json')}
(OUT/'runtime/web/src/console/reviewerOneProducerShapes.ts').write_text('export const producerShapes = '+json.dumps(output,indent=2)+' as const\n')
(OUT/'producer-shapes.json').write_text(json.dumps({'scope':'actual class bodies, fictional model instances and model_dump only; no DB, SQL, HTTP, authentication or producer function execution','sources':sources,'output':output},indent=2)+'\n')
print(json.dumps({'dispatch_rows':3,'escalation_context_combinations':16,'sources':sources},indent=2))
