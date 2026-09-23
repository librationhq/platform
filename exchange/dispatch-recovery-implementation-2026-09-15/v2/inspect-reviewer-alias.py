"""Import-only check of the reviewer ONE probe closure; no test/DB startup."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
packet = here.parent
root = here.parents[2]
sys.argv = [str(__file__), '--candidate', '--child']
runner = packet / 'reviewer-one/run_env.py'
spec = importlib.util.spec_from_file_location('run_env', runner)
env = importlib.util.module_from_spec(spec)
sys.modules['run_env'] = env
spec.loader.exec_module(env)
# Execute the same module-level imports, not probe output writers or tests.
probes = packet / 'reviewer-one/probes.py'
tree = ast.parse(probes.read_text())
imports = ast.Module(body=[node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))], type_ignores=[])
exec(compile(imports, str(probes), 'exec'), {})
logical = 'packages/spine/tests/test_approval_review.py'
module = sys.modules.get(logical[:-3].replace('/', '.'))
record = {
    'runner': str(runner.relative_to(root)),
    'runner_sha256': env.sha(runner),
    'probe_sha256': env.sha(probes),
    'configured_source': str(env.sources[logical].relative_to(root)),
    'configured_sha256': env.sha(env.sources[logical]),
    'actually_imported': getattr(module, '__file__', None),
    'probe_subjects': {name: {'path': str(Path(sys.modules[name].__file__).relative_to(root)),
                             'sha256': env.sha(Path(sys.modules[name].__file__))}
                       for name in ('packages.spine.notify.send', 'packages.spine.notify.dispatch',
                                    'packages.spine.worker', 'packages.spine.tests.test_dispatch_recovery')},
    'scope': 'Current import-only replay of exact reviewer imports; historical logs did not separately record loaded-module provenance. No database/test execution.',
}
out = here / 'reviewer-alias-inspection.json'
assert not out.exists()
out.write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record, indent=2))
