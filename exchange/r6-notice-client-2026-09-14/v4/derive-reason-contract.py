"""Offline Python3.12 characterization; selected public predicate only, no API import."""
from pathlib import Path
import ast, hashlib, json, re, sys, unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
source_path = ROOT / 'packages/spine/api/console_api.py'
source = source_path.read_text()
tree = ast.parse(source)
control = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '_CONTROL' for t in n.targets))
plain = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == '_a_reason_is_one_plain_line')
selected = ast.Module(body=[control, plain], type_ignores=[])
namespace = {'re': re}
exec(compile(ast.fix_missing_locations(selected), str(source_path), 'exec'), namespace)
predicate = namespace['_a_reason_is_one_plain_line']
def admitted(raw):
    try:
        predicate(raw)
        return 1 <= len(raw) <= 2000 and any(unicodedata.category(c)[0] not in ('C', 'Z') for c in raw)
    except ValueError:
        return False

space = [chr(i) for i in range(sys.maxunicode + 1) if chr(i).isspace()]
allowed = [c for c in space if admitted(c + 'A visible reason.' + c)]
forbidden = [chr(i) for i in range(sys.maxunicode + 1) if namespace['_CONTROL'].fullmatch(chr(i))]
rows = []
def add(name, raw):
    rows.append({'name': name, 'raw': raw, 'recorded': raw.strip(), 'admitted': admitted(raw)})
for c in allowed:
    add(f'edge-U+{ord(c):04X}', c + 'A visible reason.' + c)
    add(f'internal-U+{ord(c):04X}', 'A' + c + 'visible reason.')
for c in forbidden:
    add(f'forbidden-U+{ord(c):04X}', c + 'A visible reason.' + c)
add('BOM-retained', '\ufeffA visible reason.\ufeff')
add('spaces-around-BOM-retained', ' \ufeffA visible reason.\u00a0 ')
add('BOM-stops-edge-stripping', '\ufeff  A visible reason.  \ufeff')
add('zero-width-space-retained', '\u200bA visible reason.\u200b')
add('all-admitted-edge-spaces', ''.join(allowed) + 'A visible reason.' + ''.join(reversed(allowed)))
basis = {'runtime': sys.executable, 'python_version': sys.version,
    'unicode_version': unicodedata.unidata_version,
    'source': str(source_path), 'source_sha256': hashlib.sha256(source.encode()).hexdigest(),
    'selected_predicate': '_CONTROL + _a_reason_is_one_plain_line; visible criterion measured on constructed reasons',
    'python_space_codepoints': [f'U+{ord(c):04X}' for c in space],
    'admitted_strip_codepoints': [f'U+{ord(c):04X}' for c in allowed],
    'forbidden_control_count': len(forbidden), 'case_count': len(rows),
    'admitted_case_count': sum(r['admitted'] for r in rows)}
assert sys.version_info[:2] == (3, 12)
assert len(allowed) == 17
(HERE / 'python-reason-contract.json').write_text(json.dumps({'basis': basis, 'cases': rows}, ensure_ascii=True, indent=2) + '\n')
fixture = HERE / 'candidate/web/src/console/noticeReview.fixtures.ts'
with fixture.open('a') as f:
    f.write('\n// Generated once by v4/derive-reason-contract.py using the exact recorded Python3.12 runtime.\n')
    f.write('export const PYTHON_REASON_BASIS = ' + json.dumps(basis, ensure_ascii=True, indent=2) + ' as const\n')
    f.write('export const PYTHON_REASON_CASES = ' + json.dumps(rows, ensure_ascii=True, indent=2) + ' as const\n')
print(json.dumps(basis, indent=2))
