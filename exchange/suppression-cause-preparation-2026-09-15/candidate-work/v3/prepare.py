"""Create finite v3 copies only; all predecessor files remain immutable."""
import ast
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE.parent
V2 = V1 / 'v2'
ROOT = HERE.parents[3]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(V2 / 'source-manifest.json') == '00e91882db78962e1ad21f17b83dbfd5a58dd2282eeb928e5afba3bdeb03bfcf'
assert sha(V2 / 'reviewer-one/independent-review.md') == 'b758a3f5e859aa09ac0e2cce85963719c50d6320290a9a3878027712307871cc'
assert sha(V2 / 'reviewer-two/independent-review.md') == '26eee841ca3559372265f0008a04775af54377580f176b60ebf9e8ad70a5f7d1'
manifest = json.loads((V2 / 'source-manifest.json').read_text())
for rel, item in manifest['candidate_files'].items():
    original = V2 / 'files' / rel
    assert sha(original) == item['sha256'], rel
    target = HERE / 'files' / rel
    assert not target.exists(), 'Preserve existing candidate'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(original.read_bytes())
    if item['baseline_sha256'] is not None:
        original = V2 / 'baseline' / rel
        assert sha(original) == item['baseline_sha256'], rel
        target = HERE / 'baseline' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(original.read_bytes())

query = '''
WITH deliveries AS MATERIALIZED (
    SELECT d.notice_id, d.channel, d.state, d.recipient_ref, n.card_id
    FROM spine.delivery_projections d
    JOIN spine.notices n
      ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id
    WHERE d.tenant_id = %(t)s AND n.card_id = %(c)s
), needed AS MATERIALIZED (
    SELECT DISTINCT card_id, notice_id::text AS notice_id,
                    recipient_ref AS member_ref, channel
    FROM deliveries WHERE state = 'endpoint_suppressed'
), records AS MATERIALIZED (
    SELECT g.card_id, g.notice_id, g.member_ref, g.channel,
           CASE WHEN jsonb_typeof(e.payload->'why') = 'string'
                THEN e.payload->>'why' END AS why
    FROM spine.events e
    JOIN needed g ON g.card_id = e.card_id
      AND jsonb_typeof(e.payload->'notice_id') = 'string'
      AND lower(e.payload->>'notice_id') = g.notice_id
      AND jsonb_typeof(e.payload->'member_ref') = 'string'
      AND e.payload->>'member_ref' = g.member_ref
      AND jsonb_typeof(e.payload->'channel') = 'string'
      AND e.payload->>'channel' = g.channel
    WHERE e.tenant_id = %(t)s AND e.card_id = %(c)s
      AND e.literal = 'delivery.endpoint_suppressed'
      AND EXISTS (SELECT 1 FROM needed)
    UNION ALL
    SELECT g.card_id, g.notice_id, g.member_ref, g.channel,
           CASE WHEN jsonb_typeof(s.payload->'why') = 'string'
                THEN s.payload->>'why' END AS why
    FROM spine.event_staging s
    JOIN needed g ON g.card_id = s.card_id
      AND jsonb_typeof(s.payload->'notice_id') = 'string'
      AND lower(s.payload->>'notice_id') = g.notice_id
      AND jsonb_typeof(s.payload->'member_ref') = 'string'
      AND s.payload->>'member_ref' = g.member_ref
      AND jsonb_typeof(s.payload->'channel') = 'string'
      AND s.payload->>'channel' = g.channel
    WHERE s.tenant_id = %(t)s AND s.card_id = %(c)s
      AND s.literal = 'delivery.endpoint_suppressed' AND NOT s.folded
      AND EXISTS (SELECT 1 FROM needed)
), evidence AS MATERIALIZED (
    SELECT card_id, notice_id, member_ref, channel,
           count(*) AS n, min(why) AS why
    FROM records GROUP BY card_id, notice_id, member_ref, channel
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
), groups AS (
    SELECT notice_id, channel, state, cause, count(*) AS n
    FROM classified GROUP BY notice_id, channel, state, cause
)
SELECT notice_id, channel, state, sum(n)::bigint AS n,
       COALESCE(jsonb_agg(jsonb_build_object('cause', cause, 'count', n)
                         ORDER BY cause) FILTER (WHERE cause IS NOT NULL),
                '[]'::jsonb) AS suppression_causes
FROM groups GROUP BY notice_id, channel, state
ORDER BY notice_id, channel, state
'''
reader = HERE / 'files/packages/spine/console/notice_read.py'
text = reader.read_text()
nodes = [n for n in ast.parse(text).body if isinstance(n, ast.Assign)
         and any(isinstance(t, ast.Name) and t.id == '_DELIVERIES' for t in n.targets)]
assert len(nodes) == 1
old_literal = ast.get_source_segment(text, nodes[0].value)
assert text.count(old_literal) == 1
text = text.replace(old_literal, '"""' + query + '"""')
old_comment = (
    '# Evidence is aggregated once at the immutable delivery grain before the\n'
    '# set-based join. Count every matching record, including malformed why;\n'
    '# absence is NULL after the join and is unavailable just like duplicates.\n'
)
new_comment = (
    '# Distinct suppressed delivery grains bound the evidence we need. Join\n'
    '# history to that set before aggregation; the uncorrelated EXISTS guards\n'
    '# let an empty set skip both history branches. No per-delivery scan.\n'
    '# Count every matching record, including malformed why; absent evidence\n'
    '# is NULL after the final join and is unavailable just like duplicates.\n'
)
assert text.count(old_comment) == 1
reader.write_text(text.replace(old_comment, new_comment))

def diff(before, after, rel, absent=False):
    return ''.join(difflib.unified_diff(before.splitlines(keepends=True), after.splitlines(keepends=True),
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
(HERE / 'base-manifest.json').write_bytes((V2 / 'base-manifest.json').read_bytes())
runner = (V2 / 'run_pg.py').read_text().replace('suppression-cause-v2-candidate-2026-09-15', 'suppression-cause-v3-candidate-2026-09-15')
(HERE / 'run_pg.py').write_text(runner)
bindings = {
    'scope': 'T0 off-cliff exchange-only v3; v2 P2 refusal and both reviews preserved',
    'v2_manifest': sha(V2 / 'source-manifest.json'),
    'v2_patch': sha(V2 / 'candidate.patch'),
    'v2_reviews': {name: sha(V2 / name) for name in ['reviewer-one/independent-review.md', 'reviewer-two/independent-review.md']},
    'candidate_patch': sha(HERE / 'candidate.patch'),
    'needed_grains_delta': sha(HERE / 'needed-grains-only.patch'),
    'reader': sha(reader),
    'unchanged_six_targets': [rel for rel in manifest['candidate_files'] if rel != 'packages/spine/console/notice_read.py'],
}
(HERE / 'preparation-inputs.json').write_text(json.dumps(bindings, indent=2) + '\n')
print(json.dumps(bindings, indent=2))
