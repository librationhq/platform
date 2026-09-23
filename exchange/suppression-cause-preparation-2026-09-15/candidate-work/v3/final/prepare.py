"""Prospective second formulation. Preserve the complete first v3 attempt."""
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST = HERE.parent
V1 = HERE.parents[1]
V2 = V1 / 'v2'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = json.loads((V2 / 'source-manifest.json').read_text())
assert sha(FIRST / 'files/packages/spine/console/notice_read.py') == '20e7b8fcc842fdb23ac2123c773f9de928111b87ca23a6f7fdfb344728dabb03'
assert sha(V2 / 'source-manifest.json') == '00e91882db78962e1ad21f17b83dbfd5a58dd2282eeb928e5afba3bdeb03bfcf'
for rel, item in manifest['candidate_files'].items():
    target = HERE / 'files' / rel
    assert not target.exists()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((FIRST / 'files' / rel).read_bytes())
    if item['baseline_sha256'] is not None:
        source = FIRST / 'baseline' / rel
        assert sha(source) == item['baseline_sha256']
        target = HERE / 'baseline' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
reader = HERE / 'files/packages/spine/console/notice_read.py'
text = reader.read_text()
for alias in ('e', 's'):
    for field, key, expression in (
        ('notice_id', 'notice_id', f"lower({alias}.payload->>'notice_id')"),
        ('member_ref', 'member_ref', f"{alias}.payload->>'member_ref'"),
        ('channel', 'channel', f"{alias}.payload->>'channel'"),
    ):
        old = f"      AND jsonb_typeof({alias}.payload->'{field}') = 'string'\n      AND {expression} = g.{key}"
        new = f"      AND g.{key} = CASE WHEN jsonb_typeof({alias}.payload->'{field}') = 'string'\n                                THEN {expression} END"
        assert text.count(old) == 1
        text = text.replace(old, new)
before = '# Count every matching record, including malformed why; absent evidence\n'
after = ('# Type guards live in the join keys so invalid JSON identity types cannot\n'
         '# match; they are not independent selectivity filters on history scans.\n'
         '# Count every matching record, including malformed why; absent evidence\n')
assert text.count(before) == 1
reader.write_text(text.replace(before, after))

def diff(a, b, rel, absent=False):
    return ''.join(difflib.unified_diff(a.splitlines(keepends=True), b.splitlines(keepends=True),
        fromfile='/dev/null' if absent else 'a/' + rel, tofile='b/' + rel))
cumulative, narrow = [], []
for rel, item in manifest['candidate_files'].items():
    after = (HERE / 'files' / rel).read_text()
    absent = item['baseline_sha256'] is None
    before = '' if absent else (HERE / 'baseline' / rel).read_text()
    cumulative.append(diff(before, after, rel, absent))
    narrow.append(diff((V2 / 'files' / rel).read_text(), after, rel))
(HERE / 'candidate.patch').write_text(''.join(cumulative))
(HERE / 'needed-grains-only.patch').write_text(''.join(narrow))
(HERE / 'base-manifest.json').write_bytes((FIRST / 'base-manifest.json').read_bytes())
runner = (FIRST / 'run_pg.py').read_text().replace('ROOT=HERE.parents[3]', 'ROOT=HERE.parents[4]')
runner = runner.replace('suppression-cause-v3-candidate-2026-09-15', 'suppression-cause-v3-final-candidate-2026-09-15')
(HERE / 'run_pg.py').write_text(runner)
probe = (FIRST / 'performance_probe.py').read_text()
probe = probe.replace('V1 = HERE.parent', 'V1 = HERE.parents[1]').replace('ROOT = HERE.parents[3]', 'ROOT = HERE.parents[4]')
probe = probe.replace('suppression-v3-isolated-performance-20260915', 'suppression-v3-final-performance-20260915')
old = "    return {'history': history, 'evidence': evidence, 'regression_failures': failures,\n"
new = """    if suppressed > 1:
        if any(n.get('CTE Name') == 'needed' and n.get('Actual Loops', 0) > 1 for n in all_nodes):
            failures.append('repeated needed-grain scan on multi-grain profile')
        for n in all_nodes:
            if n.get('Node Type') == 'Materialize' and n.get('Actual Loops', 0) > 1:
                if any(c.get('CTE Name') == 'needed' and c.get('Actual Rows', 0) > 1 for c in nodes(n)):
                    failures.append('repeated materialized multi-grain needed set')
    return {'history': history, 'evidence': evidence, 'regression_failures': failures,
"""
assert probe.count(old) == 1
probe = probe.replace(old, new)
(HERE / 'performance_probe.py').write_text(probe)
record = {'status': 'T0 off-cliff second v3 formulation; first attempt preserved and rejected for dense nested-loop regression',
    'reader': sha(reader), 'candidate_patch': sha(HERE / 'candidate.patch'),
    'needed_grains_delta': sha(HERE / 'needed-grains-only.patch'),
    'v2_manifest': sha(V2 / 'source-manifest.json'),
    'first_attempt': {name: sha(FIRST / name) for name in ['files/packages/spine/console/notice_read.py', 'candidate.patch', 'needed-grains-only.patch', 'preparation-inputs.json', 'performance_probe.py', 'performance-results.json', 'performance-probe.txt', 'semantic-01.txt', 'semantic-01-bindings.json']}}
(HERE / 'preparation-inputs.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record, indent=2))
