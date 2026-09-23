"""Finite maker witnesses; no patch application or actual review evidence seating."""
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import types
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
V2 = HERE.parent/'v2'
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
os.environ['PATH'] = str(NODE.parent) + os.pathsep + os.environ['PATH']
loaded = runpy.run_path(str(HERE/'load.py'))
guard, repo = loaded['candidate'], loaded['REPO']
old = runpy.run_path(str(V2/'load.py'))['candidate']
result = {'node':subprocess.check_output([str(NODE), '--version'], text=True).strip(),
          'candidate_sha256':hashlib.sha256((HERE/'candidate.patch').read_bytes()).hexdigest()}

# The two new regression methods are evaluated under v2's original globals.
# This is a failing old-code witness, not a fabricated candidate refusal.
methods = {
    'test_runtime_type_argument_expressions_are_seen_but_types_are_not':
        guard.TheSyntaxBoundaryIsHeld.test_runtime_type_argument_expressions_are_seen_but_types_are_not,
    'test_scoped_dispositions_require_one_unambiguous_approval':
        guard.TheSourceAndReviewBindingsAreHeld.test_scoped_dispositions_require_one_unambiguous_approval,
}
legacy_class = type('FrozenV2RegressionWitness', (unittest.TestCase,), {
    name:types.FunctionType(method.__code__, old.__dict__, name)
    for name, method in methods.items()})
stream = io.StringIO()
legacy = unittest.TextTestRunner(stream=stream, verbosity=2).run(
    unittest.defaultTestLoader.loadTestsFromTestCase(legacy_class))
(HERE/'old-red-output.txt').write_text(stream.getvalue())
result['old_red'] = {'methods':legacy.testsRun, 'failing_subcases':len(legacy.failures), 'errors':len(legacy.errors)}
assert legacy.testsRun == 2 and legacy.failures and not legacy.errors
for name in methods:
    assert any(name in str(test) for test, _ in legacy.failures), name

fixture = ("function makeLabel(value:string){return class{render(){return value}}};"
    "class Message extends makeLabel('Unreviewed words.') {};"
    "globalThis.observed = new Message().render();")
js = ("const fs=require('node:fs'),vm=require('node:vm');"
    "const ts=require(require.resolve('typescript',{paths:[process.cwd()+'/web']}));"
    "const source=fs.readFileSync(0,'utf8');const compiled=ts.transpileModule(source,"
    "{compilerOptions:{target:ts.ScriptTarget.ES2022}}).outputText;const sandbox={};"
    "vm.runInNewContext(compiled,sandbox);process.stdout.write(JSON.stringify("
    "{typescript:ts.version,compiled,observed:sandbox.observed}));")
runtime = json.loads(subprocess.check_output([str(NODE), '-e', js], input=fixture, text=True, cwd=repo))
result['runtime_heritage'] = {'source':fixture, 'v2_census':old.human_strings(fixture),
                            'v3_census':guard.human_strings(fixture), **runtime}
assert result['runtime_heritage']['v2_census'] == []
assert result['runtime_heritage']['v3_census'] == ['Unreviewed words.']
assert runtime['observed'] == 'Unreviewed words.'

# All unchanged sources/entry digests must agree, before any real evidence seating.
assert (HERE/'COPY_CATALOG.json').read_bytes() == (V2/'COPY_CATALOG.json').read_bytes()
result['catalog_sha256'] = hashlib.sha256((HERE/'COPY_CATALOG.json').read_bytes()).hexdigest()
result['source_counts'] = {name:len(guard.human_records(guard.source(name))) for name in guard.ruled_surfaces()}
result['source_hashes'] = {name:guard.source_digest(name) for name in guard.ruled_surfaces()}
result['entry_digests'] = {}
for before, after in zip(old.catalog(), guard.catalog(), strict=True):
    assert old.entry_digest(before) == guard.entry_digest(after)
    guard.validate_instances(after)
    assert after['reviews'] == []
    result['entry_digests'][after['key']] = guard.entry_digest(after)

# The authority appendices are a read overlay only. Actual evidence remains unseated.
real_read_text = Path.read_text
def authority_read(path, *args, **kwargs):
    if path == repo/'A43_PANEL_SENTENCES.md':
        return real_read_text(path, *args, **kwargs) + real_read_text(V2/'authority-addendum.md')
    return real_read_text(path, *args, **kwargs)
stream = io.StringIO()
with patch.object(Path, 'read_text', authority_read):
    ran = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromModule(guard))
(HERE/'guard-output.txt').write_text(stream.getvalue())
expected = (ran.testsRun == 27 and not ran.errors and len(ran.failures) == 11
    and all('requires two independent semantic approvals' in trace for _,trace in ran.failures))
result['candidate_guard'] = {'methods':ran.testsRun, 'failing_subcases':len(ran.failures),
    'errors':len(ran.errors), 'expected_pending_review_refusals_only':expected}
(HERE/'probe-output.json').write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
print(json.dumps(result, indent=2, ensure_ascii=False))
assert expected, 'Unexpected guard outcome: inspect guard-output.txt; wrapper success is not a green gate'
