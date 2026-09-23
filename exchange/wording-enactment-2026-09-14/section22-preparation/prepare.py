"""Finite §22 coupling proposal. Never edits live canon or seats authority."""
import ast
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BASE = HERE.parent
REPO = BASE.parents[1]
DERIVED = json.loads((BASE/'evidence-candidate/section22-derivation.json').read_text())
WORKFLOW = '.github/workflows/ai-code-gates.yml'
APPROVED_PATCH = BASE/'evidence-candidate/candidate.patch'

def sha(body):
    return hashlib.sha256(body).hexdigest()

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def blocks(text):
    result = {}
    for name, body in re.findall(r'^<!-- EXECUTABLE: (\S+) BEGIN -->\n(.*?)^<!-- EXECUTABLE: \S+ END -->$', text, re.M|re.S):
        assert name not in result
        result[name] = ''.join(line+'\n' for line in body.splitlines() if not line.startswith('```'))
    return result

assert sha(APPROVED_PATCH.read_bytes()) == '3aa43154130e874fc1f0d066bd09f09fe79dc847337c0974de593d19bd4de8cb'
original = {name:(REPO/name).read_bytes() for name in ('3_Engineering.md', 'evals/check_pins.py')}
assert sha(original['3_Engineering.md']) == DERIVED['baseline_constitution_sha256']
assert sha(original['evals/check_pins.py']) == DERIVED['baseline_checker_sha256']
canon = original['3_Engineering.md'].decode()
checker = original['evals/check_pins.py'].decode()
old = load(REPO/'evals/check_pins.py', 'section22_current_pins')
assert old.CANON_SECTION22_MANIFEST == DERIVED['old_manifest']
assert old.CANON_SECTION22_SHA256 == DERIVED['old_seal']
before = blocks(canon)
assert len(before) == 5
for name, body in before.items():
    assert (REPO/name).read_bytes() == body.encode(), name
workflow = (BASE/'evidence-candidate/files'/WORKFLOW).read_text()
assert sha(workflow.encode()) == DERIVED['proposed_block_sha256']
assert before[WORKFLOW] != workflow
marker = f'<!-- EXECUTABLE: {WORKFLOW} BEGIN -->\n```\n'
needle = marker+before[WORKFLOW]+'```\n'
assert canon.count(needle) == 1
canon = canon.replace(needle, marker+workflow+'```\n', 1)

# Preserve the old registry record verbatim inside an explicitly dated quotation.
# Its historical "value above" references keep their original 631793ab subject.
rows = [line for line in canon.splitlines() if line.startswith('- **§22 executable manifest —')]
assert len(rows) == 1
old_row = rows[0]
registry = (
    '**D10 coupling proposal — 2026-09-14; prepared by Codex, not enacted.** '
    'The following blockquote preserves the complete pre-proposal registry row verbatim '
    '(apart from its Markdown quote prefix). Its historical “value above” references '
    'refer to the pre-proposal seal `'+DERIVED['old_seal']+'`; its dated authority '
    'and vault observations are historical claims, not newly verified events. '
    'The unquoted proposal row below is a mechanical review target, not a founder seal.\n\n'
    '> '+old_row+'\n\n'
    '- **§22 executable manifest — D10 COUPLING PROPOSAL, NOT ENACTED (2026-09-14).** '
    'Repo **`librationhq/platform`** — proposed canonical-manifest sha256 **`'
    +DERIVED['proposed_seal']+'`**, paired with the proposed constants in '
    '`evals/check_pins.py`. The currently enacted seal remains `'+DERIVED['old_seal']+'`. '
    'Only `.github/workflows/ai-code-gates.yml` changes: its block hash moves from `'
    +DERIVED['old_block_sha256']+'` to `'+DERIVED['proposed_block_sha256']+'`. '
    'The exact candidate adds the existing Node 22/npm toolchain to each oracle job '
    'for the single TypeScript copy extractor; it changes no oracle selection, '
    'threshold, waiver, role or guard logic. The other four executable blocks and '
    'the Card are unchanged. The five proposed machine pairs are: '
    +' · '.join('`'+line.split('  ',1)[0][:8]+'…  '+line.split('  ',1)[1]+'`'
                for line in DERIVED['proposed_manifest'].splitlines())+'. '
    'Derived by the repository’s extraction and SHA-256 rules from the exact D10 '
    'workflow candidate, not chosen or founder-seated. E4.2, E17.1 and E19.7 require '
    'the written founder amendment, applicable formal review and same-act reseal '
    'before enactment. Actual prior authority and completion evidence remain to be '
    'recorded; this proposal creates no ancestry or delegation. The complete prior '
    'registry record above retains its old hashes, attribution and disclosed debts. '
    'This preparation neither reads nor updates the vault and establishes no current '
    'vault synchronization. Prepared candidate and mechanical evidence: '
    '`exchange/wording-enactment-2026-09-14/section22-preparation/README.md`.'
)
canon = canon.replace(old_row, registry, 1)

old_pair = '    "'+DERIVED['old_manifest'].splitlines()[0]+'\\n"'
new_pair = '    "'+DERIVED['proposed_manifest'].splitlines()[0]+'\\n"'
assert checker.count(old_pair) == 1
checker = checker.replace(old_pair, new_pair, 1)
seal = 'CANON_SECTION22_SHA256 = "'+DERIVED['old_seal']+'"'
assert checker.count(seal) == 1
checker = checker.replace(seal, 'CANON_SECTION22_SHA256 = "'+DERIVED['proposed_seal']+'"', 1)
law = '# A §22 change re-seals by his hand, in the same act, or it is a fork.\n'
disclosure = (
    '#   2026-09-14 — D10 COUPLING PROPOSAL, NOT ENACTED.\n'
    '#              The preceding IN FORCE/below references describe the\n'
    '#              pre-proposal state, whose full seal remains preserved:\n'
    '#              '+DERIVED['old_seal']+'\n'
    '#              The candidate constants derive ae2e290f… from only the\n'
    '#              workflow change 8212386c… -> 694d3454…; all other blocks\n'
    '#              and the Card stay fixed. Codex prepared the bytes; no\n'
    '#              founder seating, amendment ancestry, authorship or formal\n'
    '#              review completion is established by this preparation.\n'
    '#              See the proposed traveler registry disclosure and\n'
    '#              exchange/wording-enactment-2026-09-14/section22-preparation/.\n'
    '#              CONTRACT_SHA256 is deliberately unchanged here; combine\n'
    '#              and re-verify the separately reserved R1/R2 amendment.\n'
)
assert checker.count(law) == 1
checker = checker.replace(law, disclosure+law, 1)

# The only executable checker changes are the manifest and its seal constants.
def without_seal_constants(source):
    tree = ast.parse(source)
    tree.body = [node for node in tree.body if not (
        isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id in
        {'CANON_SECTION22_MANIFEST','CANON_SECTION22_SHA256'} for target in node.targets))]
    return ast.dump(tree, include_attributes=False)
assert without_seal_constants(checker) == without_seal_constants(original['evals/check_pins.py'].decode())
after = blocks(canon)
assert {name for name in before if before[name] != after[name]} == {WORKFLOW}
assert set(before) == set(after)
card = lambda text:text.split('<!-- CARD:BEGIN -->')[1].split('<!-- CARD:END -->')[0]
assert card(canon) == card(original['3_Engineering.md'].decode())
assert sha(card(canon).encode()) == 'e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a'
assert canon.count('> '+old_row) == 1

candidate = {'3_Engineering.md':canon.encode(), 'evals/check_pins.py':checker.encode()}
patch = []
for name, body in candidate.items():
    path = HERE/'files'/name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    patch.extend(difflib.unified_diff(original[name].decode().splitlines(True), body.decode().splitlines(True),
                 fromfile='a/'+name, tofile='b/'+name))
(HERE/'candidate.patch').write_text(''.join(patch))
proposed = load(HERE/'files/evals/check_pins.py', 'section22_proposed_pins')
manifest = proposed.section22_manifest(str(HERE/'files/3_Engineering.md'))
assert manifest == DERIVED['proposed_manifest'] == proposed.CANON_SECTION22_MANIFEST
assert sha(manifest.encode()) == proposed.CANON_SECTION22_SHA256 == DERIVED['proposed_seal']
assert proposed.CONTRACT_SHA256 == old.CONTRACT_SHA256
data = {'status':'MECHANICAL PROPOSAL ONLY; no authority or enactment established',
        'inputs':{name:sha(body) for name,body in original.items()},
        'outputs':{name:sha(body) for name,body in candidate.items()},
        'candidate_patch_sha256':sha((HERE/'candidate.patch').read_bytes()),
        'guard_candidate_sha256':sha(APPROVED_PATCH.read_bytes()),
        'old_manifest':DERIVED['old_manifest'], 'proposed_manifest':manifest,
        'old_seal':old.CANON_SECTION22_SHA256, 'proposed_seal':proposed.CANON_SECTION22_SHA256,
        'unchanged_card_sha256':sha(card(canon).encode()),
        'unchanged_contract_pin':proposed.CONTRACT_SHA256,
        'old_registry_row_sha256':sha(old_row.encode()),
        'only_changed_executable_block':WORKFLOW,
        'checker_ast_unchanged_except_two_seal_constants':True,
        'old_registry_preserved_verbatim_under_quote_prefix':True}
(HERE/'derivation.json').write_text(json.dumps(data, indent=2)+'\n')
print(json.dumps(data, indent=2))
