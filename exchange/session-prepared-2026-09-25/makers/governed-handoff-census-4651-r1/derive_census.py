*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Source-only census. Executes only the exact pure strip_comments definition.
No project module import, tests, database, fixture or network. Writes own scratch.
"""
from pathlib import Path
import ast
import collections
import difflib
import hashlib
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parent
REPO = '~/.codex/worktrees/platform-landing/Libration AI Platform'
BASE = '76ba356a48290a665aaa9a988f574b219e00e9ba'
HEAD = 'ccd25e88178378d6798e1eaaeea8b18924870f19'
TARGET = 'packages/spine/tests/test_migrations.py'
HELPER = 'packages/spine/tests/sqltext.py'

def git(*args):
    return subprocess.check_output(['git', '-C', REPO, *args])

def digest(data):
    return hashlib.sha256(data).hexdigest()

helper = git('show', HEAD + ':' + HELPER)
assert helper == git('show', BASE + ':' + HELPER)
parsed = ast.parse(helper)
# Extract only the exact re-dependent pure helper and its literal regex binding.
selected = [n for n in parsed.body if
            isinstance(n, ast.FunctionDef) and n.name == 'strip_comments'
            or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '_DOLLAR' for t in n.targets)]
assert len(selected) == 2
scope = {'re': re}
exec(compile(ast.Module(body=selected, type_ignores=[]), HELPER + ':pure-extraction', 'exec'), scope)
strip_comments = scope['strip_comments']
patterns = {
    'always': r'ENABLE\s+ALWAYS\s+TRIGGER',
    'enable_rls': r'ENABLE\s+ROW\s+LEVEL\s+SECURITY',
    'force_rls': r'FORCE\s+ROW\s+LEVEL\s+SECURITY',
}
literal_always = re.compile(r'ALTER\s+TABLE\s+([a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*)\s+ENABLE\s+ALWAYS\s+TRIGGER\s+([a-z_][a-z0-9_]*)', re.I)
rls_table = re.compile(r'ALTER\s+TABLE\s+([a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*)\s+ENABLE\s+ROW\s+LEVEL\s+SECURITY', re.I)
create_table = re.compile(r'CREATE TABLE\s+(?P<name>[a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*)\s*\((?P<body>.*?)\);', re.I | re.S)
drop_table = re.compile(r'DROP\s+TABLE\s+([a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*)', re.I)

def census(revision):
    paths = [p for p in git('ls-tree', '-r', '--name-only', revision, '--', 'db/migrations').decode().splitlines() if p.endswith('.sql')]
    rows, pairs, tables, created, dropped, dynamic = [], [], [], [], [], []
    for path in paths:
        data = git('show', revision + ':' + path)
        raw = data.decode()
        text = strip_comments(raw)
        measures = {name: {'raw': len(re.findall(rx, raw, re.I)), 'stripped': len(re.findall(rx, text, re.I))} for name, rx in patterns.items()}
        found = [tuple(x.lower() for x in pair) for pair in literal_always.findall(text)]
        row_tables = [x.lower() for x in rls_table.findall(text)]
        pairs.extend(found); tables.extend(row_tables)
        created.extend(m.group('name').lower() for m in create_table.finditer(text))
        dropped.extend(x.lower() for x in drop_table.findall(text))
        delta = measures['always']['stripped'] - len(found)
        if delta:
            dynamic.append({'path': path, 'occurrences': delta, 'lines': [ln.strip() for ln in text.splitlines() if re.search(patterns['always'], ln, re.I)]})
        rows.append({'path': path, 'bytes': len(data), 'sha256': digest(data), 'counts': measures, 'literal_always_pairs': found, 'enable_rls_tables': row_tables})
    counts = {name: {kind: sum(row['counts'][name][kind] for row in rows) for kind in ['raw','stripped']} for name in patterns}
    return {'revision': revision, 'migration_count': len(paths), 'counts': counts,
            'literal_always_statements': len(pairs), 'distinct_literal_always_pairs': len(set(pairs)),
            'repeated_literal_always_pairs': [{'pair': list(k), 'count': v} for k,v in collections.Counter(pairs).items() if v > 1],
            'dynamic_spellings': dynamic, 'enable_rls_literal_statements': len(tables),
            'enable_rls_distinct_tables': len(set(tables)),
            'outside_spine_rls_tables': sorted(t for t in tables if not t.startswith('spine.')),
            'dropped_source_tables': dropped,
            'spine_rls_tables_after_literal_drops': sorted(set(t for t in tables if t.startswith('spine.')) - set(dropped)),
            'spine_created_tables_after_literal_drops': sorted(set(t for t in created if t.startswith('spine.')) - set(dropped)),
            'migration_receipts': rows}

old, new = census(BASE), census(HEAD)
assert old['migration_count'] == 126 and new['migration_count'] == 127
assert old['migration_receipts'] == new['migration_receipts'][:126]
source = git('show', HEAD + ':' + TARGET).decode()
# Confirm the two governing regex literals are exactly those used by the test.
target_node = next(n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name == 'test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING')
strings = [n.value for n in ast.walk(target_node) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
assert patterns['always'] in strings and patterns['enable_rls'] in strings
assert new['counts']['always']['stripped'] == 103 and new['counts']['enable_rls']['stripped'] == 63
annotation = '''
        **RE-MEASURED 2026-09-29 (PR83 / Cut-B):** at ccd25e881783,
        127 migrations contain 103 comment-stripped ALWAYS occurrences,
        110 raw, 99 literal statements naming 98 distinct pairs, and the
        same four dynamic RI-hardening spellings. 0127 adds 36 literal
        statements/pairs and seven ENABLE/FORCE RLS statements. ENABLE RLS
        is 63 stripped/raw; FORCE RLS is 63 stripped and 65 raw.
        The four dynamic spellings are not four catalogue triggers: they
        iterate internal RI triggers, excluded by the live query above.
        The repeated literal pair remains delivery_projections /
        delivery_moves_are_lawful. Of 63 source RLS tables, two are in
        intake_meta and two spine tables were retired (assignments in0049,
        deliveries in0070), leaving 59 live spine RLS tables.
        The recorded three-selector Cut-B run on PostgreSQL18.6 printed
        98 noninternal spine ALWAYS triggers and 59 ENABLE/59 FORCE among
        74 ordinary spine tables. It ended two PASS / one ERROR: later
        receipt recovery hit an ambiguous a.tenant_id in eh_episode_guard.
        That error remains; this census is not a successful suite verdict.
        Count agreement is not a live pair-set or internal-trigger audit.
        The intact PR48 paragraph and older numbers above are dated
        history; these measurements govern the current numeric anchors.
'''
anchor = '        this paragraph and the assertions below describe the current corpus.\n'
assert source.count(anchor) == 1
candidate = source.replace(anchor, anchor + annotation)
note_anchor = '    # dated earlier measurements remain in the docstring below.\n'
note = ('    # Re-measured 2026-09-29 (PR83 / 0127): current stripped anchors\n'
        '    # are 103 ALWAYS and 63 ENABLE RLS; the prior dated prose above\n'
        '    # is historical. Exact source/live distinctions are appended below.\n')
assert candidate.count(note_anchor) == 1
candidate = candidate.replace(note_anchor, note_anchor + note)
assert candidate.count('for s in stripped), 67,') == 1
assert candidate.count('re.IGNORECASE)) for s in stripped), 56,') == 1
candidate = candidate.replace('for s in stripped), 67,', 'for s in stripped), 103,').replace('re.IGNORECASE)) for s in stripped), 56,', 're.IGNORECASE)) for s in stripped), 63,')
# Remove only the additive annotations and exact two expected-value changes:
# reversal must restore every original byte, not just ASTs.
restored = candidate.replace(annotation, '').replace(note, '').replace('for s in stripped), 103,','for s in stripped), 67,').replace('re.IGNORECASE)) for s in stripped), 63,','re.IGNORECASE)) for s in stripped), 56,')
assert restored == source
history_start = source.index('        **RE-MEASURED 2026-09-28 (PR48):**')
history_end = source.index(anchor, history_start) + len(anchor)
assert source[history_start:history_end] in candidate
ast.parse(candidate)
patch = ''.join(difflib.unified_diff(source.splitlines(True), candidate.splitlines(True), fromfile='a/'+TARGET, tofile='b/'+TARGET))
(ROOT/'test_migrations.candidate.py.txt').write_text(candidate)
(ROOT/'anchor-update.patch').write_text(patch)
report = {'scope': 'read-only immutable source census; pure helper extraction, no test/module/runtime execution',
          'helper': {'path':HELPER,'bytes':len(helper),'sha256':digest(helper),'same_at_both_refs':True},
          'patterns':patterns,'baseline':old,'candidate_corpus':new,
          'all126_prior_migration_identities_unchanged':True,
          'candidate_conservation':{'entire_original_restored_by_removing_only_annotations_and_two_anchor_changes':True,'PR48_paragraph_byte_preserved':True,'candidate_bytes':len(candidate.encode()),'candidate_sha256':digest(candidate.encode()),'patch_bytes':len(patch.encode()),'patch_sha256':digest(patch.encode())}}
(ROOT/'census.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'old':old['counts'],'new':new['counts'],'new_pairs':new['distinct_literal_always_pairs'],'new_spine_rls_after_drops':len(new['spine_rls_tables_after_literal_drops']),'new_spine_tables_after_drops':len(new['spine_created_tables_after_literal_drops']),'candidate':report['candidate_conservation']},indent=2))
