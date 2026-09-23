"""Package settled selections without changing canon or fabricating enactment.

Only explicit public source paths are read. Apply checks use disposable copies.
This is preparation tooling, not a gate or replacement for the landing ceremony.
"""
from pathlib import Path
import difflib
import hashlib
import json
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CHOICES = Path('/Users/deepankerseth/Work/libration-campaign/BUILDOUT-CHOICES-2026-09-14.md')
WORDING = Path('/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md')
PUBLIC = 'exchange/buildout-decisions-2026-09-14'
HEADING = '## Buildout sequence and execution — selections recorded 2026-09-14'
BASE = 'eb18e296d91b619dfa7359eb26694c789e6d84c7'
FRAGMENTS = {
    'exchange/buildout-sequence-preparation-2026-09-14/contract-addendum.md': 'c5de9facf4200cbd8f769e278acae2c41b2be13828f85d0c88394a51db7be395',
    'exchange/buildout-sequence-preparation-2026-09-14/standing-addendum.md': '18f25e79ea5bca873570ce0c64b6c268120a70f3b0217356a0ba00e9cc7f8b64',
    'exchange/grading-accounting-2026-09-14/D11-DECISION.md': '840421c81bee3f6a56650c6be95a0f807ee916e7e06d32641f04f8f779f2ab50',
    'exchange/source-minimization-preparation-2026-09-14/standing-minimization-candidate.txt': '66e8a9745eea9cae7e4f0f88268f9462acd1904815cef927a2eeb9af0ca119d9',
    'exchange/qualification-outcome-amendment-2026-09-14/AMENDMENT-CANDIDATE.md': '9968ea755940f834fcc76e04eadcb82899f4bd7e19a4931ccf01e6bc5f873676',
    'exchange/untimed-confirmation-preparation-2026-09-14/design-addendum-candidate.md': '1b6823a48bf159ce35ac6f0955bcd5383ae711fe2cb8abca025f5e1ef6a0be58',
    'exchange/untimed-confirmation-preparation-2026-09-14/control-copy-candidate.md': 'be3b45296e778e5b0f603959070d2a5883e8f9c61e32bede90ecb594a54b6d54',
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    assert subprocess.check_output(['git', 'rev-parse', 'main'], cwd=ROOT, text=True).strip() == BASE
    old = subprocess.check_output(['git', 'show', f'{BASE}:fix_plan.md'], cwd=ROOT)
    assert (ROOT / 'fix_plan.md').read_bytes() == old
    assert HEADING.encode() not in old
    source = CHOICES.read_text()
    assert '**Founder continuation and deliberate resource deferral — 2026-09-14.**' in source
    headers = list(re.finditer(r'^\*\*[^\n]+\*\*', source, re.M))
    answers = {}
    for i, match in enumerate(headers):
        number = re.match(r'\*\*Answer (\d+) —', match.group())
        if number:
            end = headers[i + 1].start() if i + 1 < len(headers) else len(source)
            n = int(number[1])
            assert n not in answers
            answers[n] = source[match.start():end].strip()
    assert set(answers) == set(range(1, 41))
    carried = {}
    for name, expected in FRAGMENTS.items():
        data = (ROOT / name).read_bytes()
        assert sha(data) == expected, name
        assert not subprocess.check_output(['git', 'ls-tree', BASE, '--', name], cwd=ROOT)
        carried[name] = data
    wording = WORDING.read_bytes()
    assert sha(wording) == '2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9'
    carried[f'{PUBLIC}/wording-candidate.md'] = wording
    handoff_name = 'exchange/handoff-event-preparation-2026-09-14/HANDOFF-CONTRACT-CANDIDATE.md'
    handoff = (ROOT / handoff_name).read_bytes()
    assert sha(handoff) == '9990b0dae7fb47870c10faa6a7cf528e66f2f87585fdf4734129a64f117311ed'
    clause = handoff.decode().split('**10a. A migration-only release', 1)[1].split('\nThe coupled amendment changes', 1)[0]
    clause = '**10a. A migration-only release' + clause
    carried[f'{PUBLIC}/clause-10a-candidate.md'] = clause.encode()

    introduction = '''# Buildout selections — 14 September 2026

This is a public record of explicit founder answers in the decision session.
It packages the selected policy and exact approved material for future citations;
it is not an amendment enactment, appointment, completed feature or gate verdict.
The accountable hand records these selections and does not claim authorship in
the founder's identity. Answer numbers preserve the session's event identifiers,
not a count of distinct policies. Answer 38 requested hosting research; answer 40
records the resulting hosting selection. Q1–Q10 consolidate earlier decisions.

The answer blocks below retain their wording from the contemporaneous record.
Any reference in an earlier block or carried candidate to an open session or
pending question describes its original preparation time. The continuation below
supplies the subsequent state. A candidate's options, investigative claims and
proposed follow-on work are not all ratified merely because that file is carried.
Only the proposition selected in its question/answer is approved. Implementation
acceptance, applicable semantic review, full oracle, true founder authorship and
reserved merges remain distinct acts. Silence supplies none of them.

The exact fragments at their listed repository paths are members of this record.
Q1 binds both addenda unchanged; Q2 chooses the bounded wording delegation and
W1–W6; Q3 adopts the paired-gate proposal and accounting, not individual labels
or final confidence thresholds; Q4 binds the source fragment; Q5 binds the twelve
governing clauses; Q6 binds the design and control labels; Q7 selects a seat and
trigger direction, not an appointment or enacted Vision text. Q8 adopts only
clause 10a's first-best bounded disposition. Its exact excerpt is carried below;
the containing draft's hash identifies the original context, which is not adopted
wholesale. The excerpt includes its historical alternative without selecting it.

## Settled selections

'''
    blocks = '\n\n'.join(answers[n] for n in range(1, 41) if n != 38)
    blocks = blocks.replace(str(ROOT) + '/', '')
    blocks = blocks.replace(str(WORDING), f'{PUBLIC}/wording-candidate.md')
    # Retain the full original containing-draft binding; make the adopted excerpt
    # retrievable without carrying unrelated, unadopted handoff clauses.
    blocks += f'\n\nQ8 adopted excerpt: `{PUBLIC}/clause-10a-candidate.md`, SHA-256 `{sha(clause.encode())}`.\n'
    continuation = '''
## Continuation and deferred resources

The founder subsequently wrote in this live session:

> I have given all my responses. I have not responded to Q11 and Q12. That will come in later.
> I hope that does not become a blocker or a fork in the road in your development of the complete, comprehensive Libration AI Platform. You have my blessings.

In the context of the settled selections and his instruction to continue after
choosing, the accountable hand takes this as closing the decision session and
directing continuation within those choices. This is the stated interpretation
of his actual message, not a fabricated quotation saying “session closed.”
The broader execution grant still takes effect through the approved R1/R2
enactment. Preparation and existing independently authorized engineering proceed.

Q11 (independent hidden-evaluation custody) and Q12 (people, access, review windows
and procurement constraints) are deliberately deferred. No person, access,
credential, deadline, budget or activation is inferred. Actual custody, qualified
human review, vendor/campus access and staffing constrain their dependent
qualification and acceptance milestones. They do not hold all independent work.
The outside governance reader is still required before Gate A. Q10 retains
pilot-first qualification and its dependency before the complete claimed
pre-examination integration result. Q9 is local development now, future AWS/ECS,
no new purchase now. No narrowed subset is substituted for the full platform.

All four parked campaign packages remain excluded. Their real capability
dependencies must remain explicit without duplicating or advancing those packages.
Doctrine's §4.8b HOLD remains the founder's alone to lift. No new consequential
authority is inferred from this continuation. New consequential findings go to
the founder while independent work continues; settled choices are not reopened
without new evidence. Ordinary testing, independent review, security verification
and known-defect repair continue throughout; the later comprehensive adversarial
examination remains separate.
'''
    carried[f'{PUBLIC}/SELECTIONS.md'] = (introduction + blocks + '\n' + continuation).encode()
    record = f'''
---

{HEADING}

**Context.** The founder completed the buildout decision session, selected the full
committed functional platform before its separate comprehensive adversarial pass,
and directed continuation while deliberately deferring Q11/Q12 resource answers.
The current phase contract and standing authority need the selected R1/R2 acts.

**Options.** The session compared full functional software before the pass with
serial phase-first development; bounded feature/cure autonomy with founder merging
every test change; broader automatic notices with retained R0; and the respective
policy, qualification, stewardship, interface and resource alternatives. Q9 was
reconsidered after free-hosting research; Q10's proposed reference-before-pilot
exception was declined. The selected conditions are recorded with each answer.

**Decision.** The explicit answers and exact selected material are carried in
`{PUBLIC}/SELECTIONS.md` and its named members.
Answers 1, 2, 28 and 29 remain the specific D1/D2/D9 basis cited by the approved
contract and standing addenda. Consolidated Q1–Q10 are settled. The founder's
actual continuation is quoted there; the hand records its session-close/start
interpretation. Q11/Q12 remain deliberately deferred and unanswered.

**Consequences.** Independent preparation and already authorized engineering
continue. Broader scope/authority takes effect through actual R1/R2 enactment.
People, access, human acceptance and pilot-first qualification remain dependencies
of their own milestones. No full-completion, integration, appointment, purchase,
activation, new §18 class or parked-package permission is inferred.

**Gate check.** This is an append-only T0/off-cliff recording act under existing
standing-authority rule 36. It does not cite itself as its own authority. A later
enactment must have this record in its actual base or use the permitted genuine
prior founder-account artifact. Paired patches in one first squash do not supply
that ancestry. Applicable reviews, full oracle, genuine founder authorship of the
standing amendment and reserved merge remain required. This entry asserts none
of those acts already performed and reports no gate result.

**Prime Directive trace.** Deliver the coherent platform people need while
preserving accountable human authority, honest evidence and protection. Remove
avoidable development interruptions without concealing dependencies or taking
reserved decisions in the founder's name. The next work is the ordered approved
enactment and independent local engineering, with actual evidence recorded as it
is earned. The four packages remain parked and doctrine's HOLD remains his.
'''.encode()
    after = {'fix_plan.md': old + record, **carried}
    patch = ''.join(line for name, data in after.items()
                    for line in difflib.unified_diff(
                        (old if name == 'fix_plan.md' else b'').decode().splitlines(keepends=True),
                        data.decode().splitlines(keepends=True),
                        fromfile=f'a/{name}' if name == 'fix_plan.md' else '/dev/null',
                        tofile=f'b/{name}'))
    patch_path = HERE / '01-public-selections.patch'
    patch_path.write_text(patch)
    (HERE / 'public-selections-preview.md').write_bytes(carried[f'{PUBLIC}/SELECTIONS.md'])
    with tempfile.TemporaryDirectory(prefix='libration-public-selections-') as tmp:
        fixture = Path(tmp)
        (fixture / 'fix_plan.md').write_bytes(old)
        checks = []
        for args in (['--check'], []):
            run = subprocess.run(['git', 'apply', *args, str(patch_path)], cwd=fixture, text=True, capture_output=True)
            checks.append({'argv': ['git', 'apply', *args, patch_path.name], 'exit': run.returncode, 'stderr': run.stderr})
            assert run.returncode == 0, run.stderr
        assert all((fixture / name).read_bytes() == data for name, data in after.items())
        assert (fixture / 'fix_plan.md').read_bytes().startswith(old)
    assert (ROOT / 'fix_plan.md').read_bytes() == old
    for name in FRAGMENTS:
        assert sha((ROOT / name).read_bytes()) == FRAGMENTS[name]
    evidence = {'status': 'prepared patch; no canon edit, gate, commit, ancestry, founder authorship or landing',
                'base': BASE, 'patch_sha256': sha(patch.encode()),
                'files': {name: {'sha256': sha(data), 'bytes': len(data)} for name, data in after.items()},
                'checks': checks, 'applied_bytes_match': True, 'prior_fix_plan_bytes_preserved': True,
                'actual_fix_plan_and_approved_fragments_unchanged': True,
                'limits': ['Disposable apply is not the full oracle or prior commit ancestry.',
                           'Candidate files retain historical pending status; SELECTIONS records later approvals.',
                           'No protected source, vault, parked package, provider or credentials read.']}
    (HERE / 'record-verification.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps({'patch_sha256': evidence['patch_sha256'], 'candidate_file_count': len(after),
                      'apply_checks': checks, 'actual_source_unchanged': True}, indent=2))


if __name__ == '__main__':
    main()
