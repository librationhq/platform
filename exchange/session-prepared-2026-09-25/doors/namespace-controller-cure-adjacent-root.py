"""Independent finite predicates, AST-selected only; no controller import/acquisition."""
from pathlib import Path
import ast, hashlib, json, math, time

s = Path(__file__).parent.parent
p = s / 'run-namespace-pr57-qualification-4651-r2.py'
raw = p.read_bytes()
assert hashlib.sha256(raw).hexdigest() == '46ae08492df882373acb0935b7aef8d73943045a3606a62f9245cebdc524a174'
tree = ast.parse(raw)
names = {'need', 'canonical', 'strict', 'ready_in_budget', 'validate_positive_flags', 'validate_ready_suffix'}
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
assert len(nodes) == len(names)
scope = {'json': json, 'SOURCE_SHA': '8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88'}
exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), str(p)+'::pure-only', 'exec'), scope)
observations = []
started = time.monotonic()

def check(name, function, args, expected):
    try:
        scope[function](*args)
        accepted, error = True, None
    except (ValueError, TypeError, KeyError) as exc:
        accepted, error = False, str(exc)
    observations.append({'name': name, 'predicate': function, 'expected_accept': expected,
                         'accepted': accepted, 'matches': accepted is expected, 'error': error})

for name, now, expected in [('before', 9.999, True), ('equal', 10.0, False), ('after', 10.001, False), ('nonfinite', math.nan, False)]:
    check('deadline-'+name, 'ready_in_budget', (10.0, now), expected)

flags = {'bounded_record_consistent': True, 'runtime_qualified': False, 'ceremony_complete': False}
check('flags-lawful', 'validate_positive_flags', (json.dumps(flags),), True)
for key, value in flags.items():
    for replacement in [int(value), float(value)]:
        check('flags-'+key+'-'+type(replacement).__name__, 'validate_positive_flags',
              (json.dumps({**flags, key: replacement}),), False)
for name, value in [('missing', {k:v for k,v in flags.items() if k != 'ceremony_complete'}),
                    ('extra', {**flags, 'extra': False}), ('list', list(flags)),
                    ('wrong-boolean', {**flags, 'runtime_qualified': True})]:
    check('flags-'+name, 'validate_positive_flags', (json.dumps(value),), False)
check('flags-duplicate', 'validate_positive_flags', ('{"bounded_record_consistent":true,"runtime_qualified":false,"runtime_qualified":false,"ceremony_complete":false}',), False)

# Correlation-marker semantics are tested elsewhere. This helper is intentionally given
# a literal already-validated marker, solely to test exact suffix byte membership.
prefix = b'first\nsecond\nthird\n'
attempt = 'root-pure-fictional'
marker = {'phase': 'fixture-ready', 'nonce': 'c'*32}
expected = scope['canonical']({'seq':3,'kind':'ready','attempt':attempt,'source_sha256':scope['SOURCE_SHA'],'marker':marker})
for name, suffix, lawful in [('empty', b'', True), ('partial', expected[:17], True),
                            ('without-newline', expected[:-1], True), ('complete', expected, True),
                            ('corrupt-partial', b'CORRUPT', False), ('extra-byte', expected+b'x', False),
                            ('second-record', expected+expected, False),
                            ('foreign-attempt', expected.replace(attempt.encode(), b'foreign'), False)]:
    check('suffix-'+name, 'validate_ready_suffix', (prefix+suffix, prefix, attempt, marker), lawful)
check('suffix-prefix-mismatch', 'validate_ready_suffix', (b'changed\n'+expected, prefix, attempt, marker), False)

old_raw = (s/'run-namespace-pr57-qualification-4651.py').read_bytes()
assert hashlib.sha256(old_raw).hexdigest() == 'ddaa055f15263588724bb8641862326ef40cb6cf037038291bbb82c05b231917'
old_tree = ast.parse(old_raw)
def definitions(raw, tree):
    return {n.name: ast.get_source_segment(raw.decode(), n) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
old_defs, new_defs = definitions(old_raw, old_tree), definitions(raw, tree)
changed = [name for name in old_defs if old_defs[name] != new_defs.get(name)]
added = sorted(set(new_defs)-set(old_defs))
assert changed == ['ready_capture', 'case']
assert added == ['ready_in_budget', 'validate_positive_flags', 'validate_ready_suffix']
def outside_defs(tree):
    return ast.dump(ast.Module(body=[n for n in tree.body if not isinstance(n,(ast.FunctionDef,ast.ClassDef))],type_ignores=[]),include_attributes=False)
assert outside_defs(old_tree) == outside_defs(tree)
calls = [{'line': n.lineno, 'expression':ast.get_source_segment(raw.decode(),n)}
         for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id == 'ready_in_budget']
assert len(calls) == 6
result = {'scope':'Six selected pure predicates only; no imports/acquisition bodies, actual clocks/deadlines, CLI, processes, Docker, namespace or cleanup. Elapsed time measures this pure test process only.',
          'controller_sha256': hashlib.sha256(raw).hexdigest(), 'observations': observations,
          'count':len(observations), 'mismatches':[x['name'] for x in observations if not x['matches']],
          'elapsed_seconds':time.monotonic()-started, 'changed_existing_definitions':changed,
          'added_definitions':added,'remaining_definitions_byte_exact':True,'outside_definitions_AST_exact':True,
          'readiness_guard_calls':calls,'runtime_qualified':False,'ceremony_complete':False}
(s/'doors/namespace-controller-cure-adjacent-root-observations.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
raise SystemExit(bool(result['mismatches']))
