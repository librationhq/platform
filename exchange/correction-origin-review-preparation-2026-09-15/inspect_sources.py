"""Finite source binding and projection witness; no application imports or PG."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_once(name, data):
    with (OUT / name).open('x') as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write('\n')


parents = {
    'exchange/correction-audience-anchor-2026-09-15/source-manifest.json':
        'e34dae782e1b070b3b4c80ed0dab7b03f9a9c2c7c2584725f8c041651c4b41d1',
    'exchange/quarantine-row-composition-v2-2026-09-15/source-manifest.json':
        '1542910b541fc1d799b60017733365ea2488fffcde8bf1a6d9fbb3ef18e0f176',
    'exchange/quarantine-proposed-reason-2026-09-15/source-manifest.json':
        '0eeef8b12599fd8f383dfe048c4afec841079122bffd1126f687809369e40ed6',
}
loaded = {}
for name, expected in parents.items():
    assert sha(ROOT / name) == expected, name
    loaded[name] = json.loads((ROOT / name).read_text())
origin, client, successor = loaded.values()
bindings = {}


def bind(target, path, expected=None, basis='measured named public dependency'):
    measured = sha(ROOT / path)
    if expected is not None:
        assert measured == expected, (target, path)
    bindings[target] = dict(path=path, sha256=measured, basis=basis)


for target in (
    'packages/spine/notify/compose.py',
    'packages/spine/notify/confession.py',
    'packages/spine/correction_origin.py',
    'packages/spine/notify/send.py',
    'packages/spine/api/console_api.py',
    'packages/spine/notify/notice_action_review.py',
    'packages/spine/console/holds_review.py',
    'packages/spine/notify/lifecycle.py',
):
    r = origin['files'][target]
    bind(target, r['candidate_path'], r['candidate_sha256'], 'correction45 frozen files record')
for target in ('packages/spine/notify/approval_review.py', 'packages/spine/approval_lock.py',
               'packages/spine/notify/templates.py'):
    bind(target, target, origin['dependencies'][target], 'correction45 frozen dependency record')
for target in (
    'web/src/console/CaseRoom.tsx', 'web/src/console/noticeReview.ts',
    'packages/spine/console/notice_read.py',
):
    r = client['submitted_files'][target]
    n = successor['submitted_files'][target]
    assert r['candidate_sha256'] == n['candidate_sha256'], target
    bind(target, r['source_path'], r['candidate_sha256'], 'client70 frozen record, unchanged in Quarantine wording successor')
for path in (
    'exchange/correction-audience-anchor-2026-09-15/README.md',
    'exchange/correction-audience-anchor-2026-09-15/CONTRACT-IMPLEMENTATION.md',
    'db/migrations/0015_console_read_path.sql',
    'exchange/untimed-confirmation-preparation-2026-09-14/design-addendum-candidate.md',
    'exchange/untimed-confirmation-preparation-2026-09-14/control-copy-candidate.md',
):
    bind(path, path)

# Execute only the exact pure function AST. No application module import,
# database, template registry or current session is constructed by this witness.
review_path = ROOT / bindings['packages/spine/notify/approval_review.py']['path']
tree = ast.parse(review_path.read_text())
safe_view = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'safe_view')
namespace = {}
exec(compile(ast.Module(body=[safe_view], type_ignores=[]), str(review_path), 'exec'), namespace)
nine = dict(snapshot_id='10000000-0000-4000-8000-000000000001', recipient_count=2,
            criteria_version='fictional-criteria', template_release='fictional-release',
            template_id='fictional-template', template_slots={}, instruction=None,
            rendered_body='Fictional rendered body.', link_rule='fictional-link-rule')
first = dict(nine, artifact_format='notice-rendering-artifact/correction-origin-v1',
             correction_origin=dict(source_notice_id='10000000-0000-4000-8000-000000000002',
                source_approval_id='10000000-0000-4000-8000-000000000003',
                source_snapshot_id='10000000-0000-4000-8000-000000000004',
                source_audience_idx=-1, anchor_card_id='10000000-0000-4000-8000-000000000005',
                anchor_audience_idx=-1), private_trace_canary='fictional private marker')
second = dict(first, correction_origin={**first['correction_origin'],
    'source_notice_id':'10000000-0000-4000-8000-000000000006',
    'source_approval_id':'10000000-0000-4000-8000-000000000007',
    'source_audience_idx':2, 'anchor_audience_idx':4})
a, b = namespace['safe_view'](first), namespace['safe_view'](second)
assert a == b == nine
assert len(a) == 9 and 'correction_origin' not in a and 'private_trace_canary' not in a
write_once('source-bindings.json', dict(
    scope='finite source inspection only; not whole-parent verification',
    manifests=parents, files=bindings))
write_once('inspection-evidence.json', dict(
    scope='one pure-function projection witness, not runtime binding/concurrency/access qualification',
    source=bindings['packages/spine/notify/approval_review.py'],
    function='safe_view', first_origin=first['correction_origin'], second_origin=second['correction_origin'],
    returned_keys=list(a), distinct_origins=True, identical_nine_field_views=True,
    omitted_private_canary=True, application_imports=False, pg=False, runtime_edits=False))
print(json.dumps(dict(manifests_verified=len(parents), finite_sources_verified=len(bindings),
    pure_projection_witness='distinct origins omitted; identical nine-field views',
    source_bindings_sha256=sha(OUT/'source-bindings.json'),
    inspection_evidence_sha256=sha(OUT/'inspection-evidence.json')), indent=2))
