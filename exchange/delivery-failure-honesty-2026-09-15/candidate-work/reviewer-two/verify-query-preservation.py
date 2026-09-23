from pathlib import Path
import ast,copy,hashlib,json
root=Path.cwd();packet=root/'exchange/delivery-failure-honesty-2026-09-15/candidate-work';out=packet/'reviewer-two'
m=json.loads((packet/'source-manifest.json').read_text());rel='packages/spine/console/notice_read.py'
old=(root/m['submitted_files'][rel]['predecessor_path']).read_text();new=(packet/'candidate'/rel).read_text()
a,b=ast.parse(old),ast.parse(new)
def assigned(module,name):
 return next(n for n in module.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
assert ast.literal_eval(assigned(a,'_DID_NOT_GO').value.args[0])=={'failed','endpoint_suppressed'}
assert ast.literal_eval(assigned(b,'_DID_NOT_GO').value.args[0])=={'endpoint_suppressed'}
normalized=copy.deepcopy(b)
assigned(normalized,'_DID_NOT_GO').value=copy.deepcopy(assigned(a,'_DID_NOT_GO').value)
a.body=a.body[1:];normalized.body=normalized.body[1:]
assert ast.dump(a,include_attributes=False)==ast.dump(normalized,include_attributes=False)
info={'old_reader_sha256':hashlib.sha256(old.encode()).hexdigest(),'new_reader_sha256':hashlib.sha256(new.encode()).hexdigest(),'AST_difference':'module documentation plus _DID_NOT_GO removal of failed only; every other runtime AST node unchanged','limits':'Structural comparison only; no new database, query performance, origin-writer or production-load qualification.'}
(out/'query-preservation.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info))
