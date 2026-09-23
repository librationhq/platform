from pathlib import Path
import ast,re,json,sys,unicodedata,hashlib
HERE=Path(__file__).resolve().parent;REPO=HERE.parents[3]
source=REPO/'packages/spine/api/console_api.py';tree=ast.parse(source.read_text())
node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_CONTROL' for t in n.targets))
control=re.compile(ast.literal_eval(node.value.args[0]))
spaces=[chr(n) for n in range(0x110000) if chr(n).isspace()]
cases=[]
for c in spaces:
 for raw in [c+'Original  reason.'+c,'Original'+c+'reason.',c+'\ufeffOriginal  reason.\ufeff'+c]:
  cases.append({'raw':raw,'recorded':raw.strip(),'admitted':not bool(control.search(raw))})
for raw in ['\ufeff Original reason. \ufeff','\u200b Original reason. \u200b']:
 cases.append({'raw':raw,'recorded':raw.strip(),'admitted':True})
(HERE/'snapshot/web/src/console/independent-reason-cases.ts').write_text('export const cases = '+json.dumps(cases,ensure_ascii=True)+' as const\n')
(HERE/'independent-python-basis.json').write_text(json.dumps({'python':sys.version,'unicode':unicodedata.unidata_version,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'control':control.pattern,'space_count':len(spaces),'case_count':len(cases),'admitted_case_count':sum(c['admitted'] for c in cases)},indent=2)+'\n')
print(len(cases))
