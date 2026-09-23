from pathlib import Path
import ast,hashlib,json,re,sys,unicodedata
H=Path(__file__).resolve().parent;ROOT=H.parents[3]
source=ROOT/'packages/spine/api/console_api.py';text=source.read_text();tree=ast.parse(text)
node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_CONTROL' for t in n.targets))
control=re.compile(ast.literal_eval(node.value.args[0]))
spaces=[chr(cp) for cp in range(sys.maxunicode+1) if chr(cp).isspace() and not control.search(chr(cp))]
forbidden=[chr(cp) for cp in range(sys.maxunicode+1) if control.fullmatch(chr(cp))]
raws=[a+'Keep\u00a0internal  spacing.😀'+b for a in spaces for b in spaces]
raws += [a+'\ufeff  Keep\u00a0internal  spacing.😀  \ufeff'+b for a,b in zip(spaces,reversed(spaces))]
raws += [c+'Keep reason.😀'+c for c in ('\ufeff','\u180e','\u200b','\u200d','\u2060')]
raws += [c+'Keep reason.😀'+c for c in forbidden]
cases=[dict(raw=s,recorded=s.strip(),allowed=not bool(control.search(s))) for s in raws]
record=dict(python=sys.version,unicode=unicodedata.unidata_version,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),admitted_spaces=[f'U+{ord(c):04X}' for c in spaces],forbidden_count=len(forbidden),case_count=len(cases),cases=cases)
assert sys.version_info[:2]==(3,12)
(H/'runtime/web/src/console/reviewer-python-cases.json').write_text(json.dumps(record,ensure_ascii=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k!='cases'},indent=2))
