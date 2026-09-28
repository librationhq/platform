*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast, hashlib, json, pathlib, subprocess
W=pathlib.Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
A=pathlib.Path(__file__).parent
BASE='0ae8471493caf1601b450aa4cb9a6fc67549a374'
def git(*args): return subprocess.check_output(['git','-C',str(W),*args])
def sha(b): return hashlib.sha256(b).hexdigest()
oldledger=git('show',BASE+':packages/spine/console/ledger.py')
assert (W/'packages/spine/console/ledger.py').read_bytes().startswith(oldledger)
result={'base':BASE,'head':git('rev-parse','HEAD').decode().strip(),'old_ledger_exact_prefix':True,'old_api_definitions':[],'conserved_files':[],'source_hashes':{}}
api='packages/spine/api/console_api.py'
before=git('show',BASE+':'+api).decode();after=(W/api).read_text()
a=ast.parse(before);b=ast.parse(after)
def defs(tree): return {n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
for name,node in defs(a).items():
 new=defs(b)[name]
 assert ast.dump(node)==ast.dump(new),name
 start=min([node.lineno]+[x.lineno for x in getattr(node,'decorator_list',[])])
 newstart=min([new.lineno]+[x.lineno for x in getattr(new,'decorator_list',[])])
 assert before.splitlines(keepends=True)[start-1:node.end_lineno]==after.splitlines(keepends=True)[newstart-1:new.end_lineno],name
 result['old_api_definitions'].append(name)
paths=git('ls-tree','-r','--name-only',BASE,'packages/spine/tests','packages/spine/proof','packages/spine/chain','db','tools/stranger_reproduce.py','tools/stranger_contract.py').decode().splitlines()
for path in paths:
 old=git('show',BASE+':'+path);new=(W/path).read_bytes()
 assert old==new,path
 result['conserved_files'].append({'path':path,'sha256':sha(new)})
for path in ('packages/spine/console/ledger.py',api,'packages/spine/tests/test_ledger_as_recorded.py','ARCHITECTURE_MAP.md'):
 new=(W/path).read_bytes(); old=git('show',BASE+':'+path) if path!='packages/spine/tests/test_ledger_as_recorded.py' else None
 result['source_hashes'][path]={'bytes':len(new),'sha256':sha(new),'base_sha256':sha(old) if old is not None else None}
assert (W/'web/node_modules').is_dir() and not (W/'web/node_modules').is_symlink()
result['real_node_modules_preserved']=True
(A/'source-conservation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'conserved_file_count':len(paths),'old_api_definitions':len(result['old_api_definitions']),'old_ledger_exact_prefix':True,'head':result['head']},indent=2))
