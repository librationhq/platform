"""Prepare the coupled approved R1/R2 amendment in finite disposable copies.

The first record must actually land before this act cites it; patch context is
not ancestry. No source, authority, git state, gate or provider is changed here.
"""
import ast
import contextlib
import difflib
import hashlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
BASE = 'eb18e296d91b619dfa7359eb26694c789e6d84c7'
NAMES = ('fix_plan.md', 'CAMPAIGN_CONTRACT.md', 'exchange/STANDING_AUTHORITY.md',
         'evals/check_pins.py', 'DECISIONS.md')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def normalized_ast(source):
    tree = ast.parse(source)
    changed = 0
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'CONTRACT_SHA256' for t in node.targets):
            node.value = ast.Constant('normalized-contract-digest')
            changed += 1
    assert changed == 1
    return ast.dump(tree, include_attributes=False)


def main():
    base = {name: subprocess.check_output(['git', 'show', f'{BASE}:{name}'], cwd=ROOT) for name in NAMES}
    assert all((ROOT / name).read_bytes() == data for name, data in base.items())
    contract_fragment = (ROOT / 'exchange/buildout-sequence-preparation-2026-09-14/contract-addendum.md').read_bytes()
    standing_fragment = (ROOT / 'exchange/buildout-sequence-preparation-2026-09-14/standing-addendum.md').read_bytes()
    assert sha(contract_fragment) == 'c5de9facf4200cbd8f769e278acae2c41b2be13828f85d0c88394a51db7be395'
    assert sha(standing_fragment) == '18f25e79ea5bca873570ce0c64b6c268120a70f3b0217356a0ba00e9cc7f8b64'
    old_contract = sha(base['CAMPAIGN_CONTRACT.md'])
    assert old_contract == 'da40bbda9a43cdafac4cb6e9d34cf81df8fd77bcf2a83a45d1a1c3dacee08bf9'
    assert sha(base['evals/check_pins.py']) == '9d6764ac88e497425f2a2770a6fc0aa3e0e1b105c08d263b5e47e783e837f8bc'
    checks = []
    with tempfile.TemporaryDirectory(prefix='libration-coupled-amendment-') as tmp:
        fixture = Path(tmp)
        for name, data in base.items():
            path = fixture / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        first = subprocess.run(['git', 'apply', str(HERE / '01-public-selections.patch')], cwd=fixture, capture_output=True, text=True)
        assert first.returncode == 0, first.stderr
        before = {name: (fixture / name).read_bytes() for name in NAMES}
        after = dict(before)
        after['CAMPAIGN_CONTRACT.md'] += contract_fragment
        after['exchange/STANDING_AUTHORITY.md'] += standing_fragment
        contract_hash = sha(after['CAMPAIGN_CONTRACT.md'])
        assignment = f'CONTRACT_SHA256 = "{old_contract}"\n'.encode()
        assert before['evals/check_pins.py'].count(assignment) == 1
        replacement = (
            "# 2026-09-14 continuation: the history above's 'this value' was da40bbda…\n"
            "# (v1.21). The constant below now binds the software-sequence amendment;\n"
            "# D-078's appended continuation records this contract and final checker.\n"
            f'CONTRACT_SHA256 = "{contract_hash}"\n'
        ).encode()
        after['evals/check_pins.py'] = before['evals/check_pins.py'].replace(assignment, replacement)
        checker_hash = sha(after['evals/check_pins.py'])
        after['DECISIONS.md'] += f'''
---

## D-078 continuation — approved buildout sequence amendment (prepared 2026-09-14)

This continues D-078's START MANIFEST and pin-history discipline without replacing
an earlier value or creating a new D-series decision. The prior `fix_plan.md`
record, “Buildout sequence and execution — selections recorded 2026-09-14”,
records the selected sequence, execution bounds and exact approved addenda.
The contract and standing amendments are appended unchanged in this act.

**Prepared candidate bindings; enactment evidence remains separate.** The founder
has approved the exact text and directed continuation; Q11/Q12 are deliberately
deferred. His message does not fabricate an amended commit, actual authorship,
review, oracle or merge. The contract and its enforcement root move together
through the reserved founder act. Standing rule 36 requires the selections record
in the actual citing base or a permitted prior genuine founder-account artifact.

| Candidate artifact | SHA-256 of final prepared bytes |
|---|---|
| `CAMPAIGN_CONTRACT.md` | `{contract_hash}` |
| `evals/check_pins.py` | `{checker_hash}` |

The measured pre-amendment contract is `{old_contract}`;
the pre-amendment checker is `{sha(base['evals/check_pins.py'])}`.
Recompute these bindings after any candidate change. The pin checker checks the
contract; it does not check its own ledger digest. Record the actual base,
authorship, applicable review citation, oracle evidence and resulting commit in
the enactment record when they exist. This candidate does not supply them.
No Card, Vision, floors, §22 executable block or §22 manifest changes in R1/R2.
'''.encode()
        after['fix_plan.md'] += '''
---

## Buildout sequence amendment — current enactment candidate 2026-09-14

The founder approved both exact R1/R2 addenda in consolidated Q1 and subsequently
directed continuation while explicitly deferring Q11/Q12. The preceding selections
record states the actual message and its session-close/start interpretation.
That event is no longer an unanswered question. Human custody, staffing and access
remain dependencies only of the milestones that need them; Q9 is local now with
no new purchase, and Q10 retains pilot-first integration qualification.

The exact approved contract and standing fragments are appended unchanged, with
their coupled contract pin and D-078 byte record. **This entry describes the
enactment candidate, not a completed amendment or green gate.** The eventual act
changes scope/authority and an enforcement constant: it is a reserved semantic
act on cliff 6, T3, not an ordinary regression-test change or T0 record.

Before claiming enactment, establish the actual prior-base selections record,
genuine founder authorship of the standing amendment, applicable semantic review
and its truthful citation under E16.2, independent approving reviews, full oracle,
reserved merge and recomputed final digests. No maker may imitate the founder's
author identity. A merge click alone does not establish that authorship. Two
patches combined in one first squash do not establish the required prior base.

Continue independently authorized work while those acts are completed. The wider
execution grant takes effect through the ordered amendment; a prepared diff does
not enact itself. No appointment, activation, real-person/data crossing, provider
purchase, extra §18 class or parked-package advancement follows by implication.
Doctrine's §4.8b HOLD remains the founder's alone to lift. The next dependent act
is the finished, reviewed enactment with actual evidence, not another policy vote.
'''.encode()
        patch = ''.join(line for name in NAMES for line in difflib.unified_diff(
            before[name].decode().splitlines(keepends=True), after[name].decode().splitlines(keepends=True),
            fromfile=f'a/{name}', tofile=f'b/{name}'))
        patch_path = HERE / '02-approved-sequence-authority.patch'
        patch_path.write_text(patch)
        for args in (['--check'], []):
            result = subprocess.run(['git', 'apply', *args, str(patch_path)], cwd=fixture, text=True, capture_output=True)
            checks.append({'args': args, 'exit': result.returncode, 'stderr': result.stderr})
            assert result.returncode == 0, result.stderr
        assert all((fixture / name).read_bytes() == data for name, data in after.items())
        assert all(after[name].startswith(before[name]) for name in NAMES if name != 'evals/check_pins.py')
        assert normalized_ast(before['evals/check_pins.py']) == normalized_ast(after['evals/check_pins.py'])
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            checker = runpy.run_path(str(fixture / 'evals/check_pins.py'))
            positive = checker['_pin'](str(fixture / 'CAMPAIGN_CONTRACT.md'), contract_hash, 'candidate-contract', 'disposable candidate')
            changed = fixture / 'changed-contract.md'
            changed.write_bytes(after['CAMPAIGN_CONTRACT.md'] + b'changed fixture\n')
            negative = checker['_pin'](str(changed), contract_hash, 'changed-contract', 'expected negative witness')
        assert positive is True and negative is False
        # This witnesses required ledger context, not genuine prior commit ancestry.
        (fixture / 'fix_plan.md').write_bytes(base['fix_plan.md'])
        alone = subprocess.run(['git', 'apply', '--check', '--include=fix_plan.md', str(patch_path)], cwd=fixture, capture_output=True, text=True)
        assert alone.returncode != 0
    assert all((ROOT / name).read_bytes() == data for name, data in base.items())
    evidence = {'status': 'reserved amendment candidate; not enacted or full-oracle tested',
                'prepared_against': BASE, 'prior_record_patch_sha256': sha((HERE / '01-public-selections.patch').read_bytes()),
                'patch_sha256': sha(patch.encode()), 'files': {name: sha(data) for name, data in after.items()},
                'checks': checks, 'approved_fragments_unchanged': True,
                'markdown_append_only': True, 'checker_ast_identical_except_contract_constant': True,
                'pin_accepts_candidate': positive, 'pin_rejects_changed_contract': not negative,
                'ledger_hunk_refuses_without_first_record': True, 'pin_output': output.getvalue(),
                'actual_five_sources_unchanged': True,
                'limits': ['No full oracle, CI, actual prior ancestry, founder authorship or merge established.',
                           'No provider, vault, protected source, parked package or credential operation.']}
    (HERE / 'amendment-verification.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps({key: evidence[key] for key in ('patch_sha256', 'approved_fragments_unchanged',
          'markdown_append_only', 'checker_ast_identical_except_contract_constant',
          'pin_accepts_candidate', 'pin_rejects_changed_contract', 'actual_five_sources_unchanged')}, indent=2))


if __name__ == '__main__':
    main()
