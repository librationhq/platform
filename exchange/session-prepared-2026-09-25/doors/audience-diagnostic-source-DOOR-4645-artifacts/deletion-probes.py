*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
spec=importlib.util.spec_from_file_location('reviewed_audience_delta',ROOT/'packages/spine/notify/audience_delta.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
request=json.loads((HERE/'literal-probes.stdout').read_text())['cases'][0]['request']
observations=[]
for name in ('Diagnostic','_OpaqueSequence'):
    result=mod.evaluate(request)
    obj=result if name=='Diagnostic' else result['delta']['value']['retained']
    before=len(obj)
    try:
        if name=='Diagnostic': del obj._data
        else: del obj._items
        deletion='accepted'
    except Exception as e: deletion=type(e).__name__
    try: after=dict(length=len(obj))
    except Exception as e: after=dict(error_type=type(e).__name__,error_message=str(e))
    observations.append(dict(type=name,before_length=before,deletion=deletion,after=after,immutable_contract_preserved=deletion!='accepted'))
print(json.dumps(observations,indent=2))
