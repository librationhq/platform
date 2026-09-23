"""Build finite v2 exchange copies. Never write the product or v1 packet."""
from pathlib import Path
import difflib
import hashlib
import json

HERE = Path(__file__).resolve().parent
V1 = HERE.parent
ROOT = HERE.parents[3]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(V1 / 'source-manifest.json') == 'bf48a0c324f941c625232e9f951e20b1d6e56d77d6e103e31cfc3cee59f8871a'
assert sha(V1 / 'candidate.patch') == '51e51368f8f1fe7b2d3be78e4aba0d8ce5e41f8dec745be949580bb46a18c768'
prior = json.loads((V1 / 'source-manifest.json').read_text())
inputs = {}
for rel, item in prior['candidate_files'].items():
    source = V1 / 'files' / rel
    assert sha(source) == item['sha256'], rel
    target = HERE / 'files' / rel
    if target.exists():
        raise RuntimeError('Candidate already exists; do not overwrite: ' + str(target))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source.read_bytes())
    inputs[str(source)] = sha(source)
    if item['baseline_sha256'] is not None:
        source = V1 / 'baseline' / rel
        assert sha(source) == item['baseline_sha256'], rel
        target = HERE / 'baseline' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
        inputs[str(source)] = sha(source)

reader = HERE / 'files/packages/spine/console/notice_read.py'
text = reader.read_text()
old = """), classified AS (
    SELECT d.notice_id, d.channel, d.state,
        CASE WHEN d.state <> 'endpoint_suppressed' THEN NULL
             WHEN evidence.n <> 1 THEN 'unavailable'
             WHEN evidence.why = 'declaration_revoked' THEN 'audience_withdrawal'
             WHEN evidence.why IN ('no_endpoint', 'opted_out',
                    'notice_resolved', 'notice_expired', 'sibling_delivered')
                  THEN evidence.why
             ELSE 'unavailable' END AS cause
    FROM deliveries d
    LEFT JOIN LATERAL (
        SELECT count(*) AS n,
               min(CASE WHEN jsonb_typeof(r.payload->'why') = 'string'
                        THEN r.payload->>'why' END) AS why
        FROM records r
        WHERE d.state = 'endpoint_suppressed' AND r.card_id = d.card_id
          AND jsonb_typeof(r.payload->'notice_id') = 'string'
          AND lower(r.payload->>'notice_id') = d.notice_id::text
          AND jsonb_typeof(r.payload->'member_ref') = 'string'
          AND r.payload->>'member_ref' = d.recipient_ref
          AND jsonb_typeof(r.payload->'channel') = 'string'
          AND r.payload->>'channel' = d.channel
    ) evidence ON true
"""
new = """), evidence AS MATERIALIZED (
    SELECT r.card_id, lower(r.payload->>'notice_id') AS notice_id,
           r.payload->>'member_ref' AS member_ref,
           r.payload->>'channel' AS channel, count(*) AS n,
           min(CASE WHEN jsonb_typeof(r.payload->'why') = 'string'
                    THEN r.payload->>'why' END) AS why
    FROM records r
    WHERE jsonb_typeof(r.payload->'notice_id') = 'string'
      AND jsonb_typeof(r.payload->'member_ref') = 'string'
      AND jsonb_typeof(r.payload->'channel') = 'string'
    GROUP BY r.card_id, lower(r.payload->>'notice_id'),
             r.payload->>'member_ref', r.payload->>'channel'
), classified AS (
    SELECT d.notice_id, d.channel, d.state,
        CASE WHEN d.state <> 'endpoint_suppressed' THEN NULL
             WHEN evidence.n IS DISTINCT FROM 1 THEN 'unavailable'
             WHEN evidence.why = 'declaration_revoked' THEN 'audience_withdrawal'
             WHEN evidence.why IN ('no_endpoint', 'opted_out',
                    'notice_resolved', 'notice_expired', 'sibling_delivered')
                  THEN evidence.why
             ELSE 'unavailable' END AS cause
    FROM deliveries d
    LEFT JOIN evidence
      ON d.state = 'endpoint_suppressed' AND evidence.card_id = d.card_id
     AND evidence.notice_id = d.notice_id::text
     AND evidence.member_ref = d.recipient_ref
     AND evidence.channel = d.channel
"""
assert text.count(old) == 1
text = text.replace(old, new)
old_comment = '# One statement sees the row and its exact-grain record at one snapshot.\n'
new_comment = (
    '# Evidence is aggregated once at the immutable delivery grain before the\n'
    '# set-based join. Count every matching record, including malformed why;\n'
    '# absence is NULL after the join and is unavailable just like duplicates.\n'
    '# One statement sees the row and its exact-grain record at one snapshot.\n'
)
assert text.count(old_comment) == 1
reader.write_text(text.replace(old_comment, new_comment))

for name in ['base-manifest.json']:
    (HERE / name).write_bytes((V1 / name).read_bytes())
runner = (V1 / 'run_pg.py').read_text()
runner = runner.replace('worker4291', 'worker4296').replace('WORKER=4291;PORT=9792', 'WORKER=4296;PORT=9797')
runner = runner.replace('spine-intake-test-pg-4291', 'spine-intake-test-pg-4296').replace('localhost9792', 'localhost9797')
runner = runner.replace('suppression-cause-candidate-2026-09-15', 'suppression-cause-v2-candidate-2026-09-15')
runner = runner.replace('ROOT=HERE.parents[2]', 'ROOT=HERE.parents[3]')
runner = runner.replace("print('Image already local:',image,flush=True)", "assert image=='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'\nprint('Image already local:',image,flush=True)")
(HERE / 'run_pg.py').write_text(runner)

def diff(before, after, rel, missing=False):
    return ''.join(difflib.unified_diff(before.splitlines(keepends=True),
        after.splitlines(keepends=True), fromfile='/dev/null' if missing else 'a/' + rel,
        tofile='b/' + rel))

cumulative = []
narrow = []
for rel, item in prior['candidate_files'].items():
    after = (HERE / 'files' / rel).read_text()
    missing = item['baseline_sha256'] is None
    before = '' if missing else (HERE / 'baseline' / rel).read_text()
    cumulative.append(diff(before, after, rel, missing))
    narrow.append(diff((V1 / 'files' / rel).read_text(), after, rel))
(HERE / 'candidate.patch').write_text(''.join(cumulative))
(HERE / 'performance-only.patch').write_text(''.join(narrow))
(HERE / 'preparation-inputs.json').write_text(json.dumps({
    'scope': 'T0 off-cliff exchange-only preparation; v1 refused for quadratic growth',
    'v1_manifest_sha256': sha(V1 / 'source-manifest.json'),
    'v1_patch_sha256': sha(V1 / 'candidate.patch'),
    'copied_input_hashes': inputs,
    'unchanged_targets': [rel for rel in prior['candidate_files'] if rel != 'packages/spine/console/notice_read.py'],
    'changed_target': 'packages/spine/console/notice_read.py',
    'candidate_patch_sha256': sha(HERE / 'candidate.patch'),
    'performance_patch_sha256': sha(HERE / 'performance-only.patch'),
}, indent=2) + '\n')
print(json.dumps({'candidate_patch': sha(HERE / 'candidate.patch'),
                  'performance_only_patch': sha(HERE / 'performance-only.patch'),
                  'reader': sha(reader)}, indent=2))
