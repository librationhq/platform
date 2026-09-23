"""Build only the two restore-reach API functions and ordinary fixture upkeep."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
base_path = ROOT / 'exchange/dispatch-session-integration-2026-09-15/source-manifest.json'
assert sha(base_path) == 'b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'
base = json.loads(base_path.read_text())
targets = ['packages/spine/api/console_api.py', 'packages/spine/tests/test_console_escalations.py',
           'packages/spine/tests/test_restore_reach_review.py']
texts = {}
for logical in targets:
    entry = base['files'][logical]
    src = ROOT / entry['candidate_path']
    assert sha(src) == entry['candidate_sha256']
    dest = HERE / 'originals' / logical
    dest.parent.mkdir(parents=True, exist_ok=True)
    assert not dest.exists()
    dest.write_bytes(src.read_bytes())
    texts[logical] = src.read_text()

logical = targets[0]
lines = texts[logical].splitlines(True)
tree = ast.parse(texts[logical])
functions = ['console_review_escalation_resolution', 'console_resolve_escalation']
for node in reversed([n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in functions]):
    block = lines[node.lineno-1:node.end_lineno]
    start = next(i for i, line in enumerate(block) if line == '    with _conn() as conn:\n')
    first_except = next(i for i in range(start, len(block)) if block[i] == '        except LookupError:\n')
    body = ['    ' + line if line.strip() else line for line in block[start+2:first_except]]
    body = [line.replace('_whoami(require_operator(session_cookie))',
                         '_whoami(_require_operator_in_transaction(conn, session_cookie))') for line in body]
    catches = [line[4:] if line.startswith('    ') else line for line in block[first_except:]]
    changed = block[:start] + ['    try:\n', '        with tenant_connection(tenant_id) as conn:\n',
        '            try:\n'] + body + [
        '            except (LookupError, PermissionError, ValueError):\n',
        '                # A target or directory refusal can precede the helper\'s\n',
        '                # normal callback after a wait. Its savepoint has unwound;\n',
        '                # recheck this cookie while the tenant owner is still held.\n',
        '                _require_operator_in_transaction(conn, session_cookie)\n',
        '                raise\n'] + catches
    lines[node.lineno-1:node.end_lineno] = changed
texts[logical] = ''.join(lines)

logical = targets[1]
source = texts[logical]
tree = ast.parse(source)
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Escalations')
setup = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'setUpClass')
lines = source.splitlines(True)
body = lines[setup.body[1].lineno-1:setup.end_lineno]
helper = ['def prepare_escalations_fixture(cls):\n'] + [line[4:] if line.startswith('    ') else line for line in body]
lines[setup.body[1].lineno-1:setup.end_lineno] = ['        prepare_escalations_fixture(cls)\n']
lines[cls.lineno-1:cls.lineno-1] = helper + ['\n\n']
texts[logical] = ''.join(lines)

logical = targets[2]
source = texts[logical].replace('from packages.spine.tests.test_console_escalations import Escalations, T1',
    'from packages.spine.tests import test_console_escalations as fixtures\nfrom packages.spine.tests.test_console_escalations import T1')
source = source.replace('    setUpClass = classmethod(Escalations.setUpClass.__func__)',
    '    @classmethod\n    def setUpClass(cls):\n        db_util.start_db()\n        fixtures.prepare_escalations_fixture(cls)')
source = source.replace('Escalations.', 'fixtures.Escalations.')
texts[logical] = source

for logical, source in texts.items():
    compile(source, logical, 'exec')
    dest = HERE / 'files' / logical
    dest.parent.mkdir(parents=True, exist_ok=True)
    assert not dest.exists()
    dest.write_text(source)
print(json.dumps({'maintained_targets': targets, 'runtime_functions': functions}))
