*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import ast,subprocess,types,unittest,sys,json
from pathlib import Path
from uuid import UUID
W=Path('~/.codex/worktrees/records-part14/Libration AI Platform')
old=subprocess.check_output(['git','-C',str(W),'show','b7f67b8a6a5f91b23826306ae8e1ca43da71e095:packages/spine/notify/reassess.py'],timeout=30,text=True)
t=ast.parse(old);nodes=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('_approved_people','_candidate_people')];assert len(nodes)==2
scope={'UUID':UUID};exec(compile(ast.Module(body=nodes,type_ignores=[]),'<exact-old-git-helpers>','exec'),scope)
test=ast.parse((W/'packages/spine/tests/test_reassess_identity_visible.py').read_text());test.body=[n for n in test.body if not (isinstance(n,ast.ImportFrom) and n.module=='packages.spine.notify')];env={'product':types.SimpleNamespace(**{n.name:scope[n.name] for n in nodes}),'__name__':'old_exact_helpers_new_witness'};exec(compile(test,'<exact-new-witness-old-helpers>','exec'),env)
r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(env['ReassessIdentityVisible']));print(json.dumps({'scope':'exact old Git helpers AST extraction with unchanged new witness; no product module import or DB','run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors)}));assert r.testsRun==4 and len(r.failures)==8 and not r.errors
sys.exit(1)
