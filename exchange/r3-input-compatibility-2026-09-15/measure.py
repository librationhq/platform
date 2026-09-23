"""Finite input-model characterization. No API import, connection or service."""
import ast
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unicodedata
import uuid

from pydantic import BaseModel, ConfigDict, Field, StrictBool, ValidationError, model_validator

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from packages.spine.reasons import has_visible_character

source = ROOT / 'exchange/r3-intake-engagement-2026-09-15/iterations/iteration-06/files/packages/spine/api/app.py'
model_node = next(n for n in ast.parse(source.read_text()).body
                  if isinstance(n, ast.ClassDef) and n.name == 'ReportIn')
namespace = dict(BaseModel=BaseModel, ConfigDict=ConfigDict, Field=Field,
                 StrictBool=StrictBool, model_validator=model_validator,
                 uuid=uuid, datetime=datetime, __name__='characterized_report_input')
exec(compile(ast.Module(body=[model_node], type_ignores=[]), str(source), 'exec'), namespace)
ReportIn = namespace['ReportIn']

cases = {
    'empty': '', 'space': ' ', 'zero_width_space': '\u200b',
    'joiner': '\u200d', 'bom': '\ufeff', 'combining_mark': '\u0301',
    'unicode16_todhri_letter': '\U000105c0', 'emoji': '\U0001f642',
    'visible_with_nul': 'Fictional\0text',
    'visible_with_lone_surrogate': 'Fictional\ud800text',
    'emoji_10001': '\U0001f642' * 10001,
    'emoji_20000': '\U0001f642' * 20000,
    'ascii_20001': 'A' * 20001,
}
observed = []
for label, text in cases.items():
    for affirmative in (False, True):
        payload = dict(content_text=text, affirmative_emergency_request=affirmative)
        row = dict(case=label, affirmative=affirmative, code_points=len(text),
                   python_visible=has_visible_character(text))
        for mode, validate in [('object', ReportIn.model_validate),
                               ('json', ReportIn.model_validate_json)]:
            try:
                validate(payload if mode == 'object' else json.dumps(payload))
                row[mode] = 'accepted'
            except ValidationError as exc:
                row[mode] = sorted({error['type'] for error in exc.errors()})
        observed.append(row)

# Characterize the two language predicates, not the UI or an actual endpoint.
node = '/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node'
script = """
let text = ''; for await (const chunk of process.stdin) text += chunk;
const cases = JSON.parse(text);
console.log(JSON.stringify({node:process.versions.node, unicode:process.versions.unicode,
 cases:Object.fromEntries(Object.entries(cases).map(([key,value])=>[key, {
   utf16_units:value.length, trim_visible:!!value.trim(),
   category_visible:/[^\\p{C}\\p{Z}]/u.test(value)
 }]))}));
"""
javascript = json.loads(subprocess.check_output(
    [node, '--input-type=module', '-e', script], input=json.dumps(cases), text=True))
bindings = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (Path(__file__), source, ROOT/'packages/spine/reasons.py',
                      ROOT/'web/src/console/reason.ts', ROOT/'packages/__init__.py',
                      ROOT/'packages/spine/__init__.py')}
result = dict(scope='Extracted unchanged ReportIn class, actual reasons predicate; no endpoint or persistence',
              python=sys.version, unicode=unicodedata.unidata_version,
              bindings=bindings, model_cases=observed, javascript=javascript)
output = HERE/'measurement.json'
assert not output.exists()
output.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({k: result[k] for k in ('scope','unicode','model_cases','javascript')}, indent=2))
