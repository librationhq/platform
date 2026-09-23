"""Exact import identities for the interacting runtime and fixture modules."""
import importlib,json,sys
from pathlib import Path
sys.argv.append('--child')
import run_env as env
m=json.loads((env.PACKET/'source-manifest.json').read_text())
records={}
for logical in ('packages/spine/api/console_api.py','packages/spine/api/session.py','packages/spine/api/db.py','packages/spine/tenancy.py','packages/spine/console/dispatch_review.py','packages/spine/tests/test_console_dispatch.py','packages/spine/tests/test_dispatch_transactions.py'):
    module=importlib.import_module(logical.removesuffix('.py').replace('/','.'))
    actual=Path(module.__file__).resolve();expected=(env.ROOT/m['files'][logical]['candidate_path']).resolve()
    assert actual==expected and env.sha(actual)==m['files'][logical]['candidate_sha256']
    records[logical]={'path':str(actual.relative_to(env.ROOT)),'sha256':env.sha(actual)}
(env.HERE/'import-check.json').write_text(json.dumps({'imports':records,'scope':'Seven explicit modules; no test discovery, DB or repository scanner.'},indent=2)+'\n')
print(json.dumps({'exact_selected_module_imports':len(records)}))
