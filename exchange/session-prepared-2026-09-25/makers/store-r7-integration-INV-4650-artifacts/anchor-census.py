*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Source-only measurement using the unchanged production comment scanner."""
import ast,hashlib,json,pathlib,re,sys
W=pathlib.Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform');A=pathlib.Path(__file__).parent
sys.path.insert(0,str(W))
from packages.spine.tests.sqltext import strip_comments
files=sorted((W/'db/migrations').glob('*.sql'))
pattern=r'ENABLE\s+ALWAYS\s+TRIGGER';literal=r'ALTER\s+TABLE\s+([a-z_][\w.]+)\s+ENABLE\s+ALWAYS\s+TRIGGER\s+([a-z_][\w]*)'
records=[];pairs=[]
for p in files:
 raw=p.read_text();s=strip_comments(raw);ls=re.findall(literal,s,re.I);pairs+=ls
 records.append({'path':str(p.relative_to(W)),'raw_always':len(re.findall(pattern,raw,re.I)),'stripped_always':len(re.findall(pattern,s,re.I)),'literal_pairs':ls,'rls_raw':len(re.findall(r'ENABLE\s+ROW\s+LEVEL\s+SECURITY',raw,re.I)),'rls_stripped':len(re.findall(r'ENABLE\s+ROW\s+LEVEL\s+SECURITY',s,re.I))})
source=(W/'packages/spine/tests/test_migrations.py').read_text();t=ast.parse(source);scope={'re':re}
for n in t.body:
 if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id in ('_WEAKENING','_SELECT_INTO') for x in n.targets):exec(compile(ast.Module(body=[n],type_ignores=[]),'<existing pattern>','exec'),scope)
selector=scope['_SELECT_INTO'];bad=[{'path':r['path'],'match':selector.search(strip_comments((W/r['path']).read_text())).group(0)} for r in records if selector.search(strip_comments((W/r['path']).read_text()))]
weakening=scope['_WEAKENING'];w='ALTER TABLE spine.events ENABLE REPLICA TRIGGER events_insert_only;';strong=['ALTER TABLE spine.events ENABLE ALWAYS TRIGGER events_insert_only;','ALTER TABLE spine.reports ENABLE ROW LEVEL SECURITY;']
result={'source':'dedb9b2348e1ca6d21e257206b641fc69df990c0','migration_count':len(records),'raw_always':sum(r['raw_always'] for r in records),'stripped_always':sum(r['stripped_always'] for r in records),'literal_always':len(pairs),'distinct_literal_pairs':len(set(pairs)),'dynamic_always':sum(r['stripped_always'] for r in records)-len(pairs),'rls_raw':sum(r['rls_raw'] for r in records),'rls_stripped':sum(r['rls_stripped'] for r in records),'replica_matches':weakening.findall(w),'strengthening_matches':[weakening.findall(s) for s in strong],'select_into_matches':bad,'records':records,'live_catalogue_measured_in_this_followup':False}
assert result['stripped_always']==67 and result['literal_always']==63 and result['distinct_literal_pairs']==62 and result['dynamic_always']==4 and result['rls_stripped']==56
assert result['replica_matches']==['ENABLE REPLICA TRIGGER'] and result['strengthening_matches']==[[],[]]
(A/'anchor-census.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))
