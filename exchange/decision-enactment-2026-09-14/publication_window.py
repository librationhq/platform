"""Window for the already-applied isolated record; default is read-only preflight.

This verifies and applies only the publication overlay. It does not establish
review approval, authorize a landing, stage, commit, push, merge or run a gate.
Use --apply only when the accountable hand has checked the actual approvals.
"""
from pathlib import Path
import argparse
import difflib
import hashlib
import json
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
REPO = Path('/Users/deepankerseth/Work/libration-campaign/execution/buildout-decisions-20260914')
BASE = 'eb18e296d91b619dfa7359eb26694c789e6d84c7'
BRANCH = 'codex/buildout-decisions-20260914'
PATCH_SHA = '06dff002c682c648737f56b00fcc873f378b354823f1a8cea7ff41877ef5beaf'
SOURCE_PATCH_SHA = '1b7ca7046fb0b77cba718774563e804fb348e7a2c5097207afe70a58bc1ae4dc'
SOURCE_PATHS = {
    'fix_plan.md',
    'exchange/buildout-sequence-preparation-2026-09-14/contract-addendum.md',
    'exchange/buildout-sequence-preparation-2026-09-14/standing-addendum.md',
    'exchange/grading-accounting-2026-09-14/D11-DECISION.md',
    'exchange/source-minimization-preparation-2026-09-14/standing-minimization-candidate.txt',
    'exchange/qualification-outcome-amendment-2026-09-14/AMENDMENT-CANDIDATE.md',
    'exchange/untimed-confirmation-preparation-2026-09-14/design-addendum-candidate.md',
    'exchange/untimed-confirmation-preparation-2026-09-14/control-copy-candidate.md',
    'exchange/buildout-decisions-2026-09-14/wording-candidate.md',
    'exchange/buildout-decisions-2026-09-14/clause-10a-candidate.md',
    'exchange/buildout-decisions-2026-09-14/SELECTIONS.md',
}
ADDED_PATHS = {
    'evidence/briefs/buildout-decisions-2026-09-14/PREPARATION.md',
    'evidence/briefs/buildout-decisions-2026-09-14/01-public-selections.patch',
    'evidence/briefs/buildout-decisions-2026-09-14/record-verification.json',
    'evidence/doors/buildout-decisions-record-one-2026-09-14.md',
    'evidence/doors/buildout-decisions-record-two-2026-09-14.md',
    'evidence/captures/buildout-decisions-2026-09-14/record-web-tests.txt',
    'evidence/captures/buildout-decisions-2026-09-14/record-web-build.txt',
    'evidence/captures/buildout-decisions-2026-09-14/record-full-oracle.txt',
    'evidence/captures/buildout-decisions-2026-09-14/record-full-oracle-docker.txt',
    'evidence/captures/buildout-decisions-2026-09-14/record-command-results.json',
    'evidence/captures/buildout-decisions-2026-09-14/record-oracle-docker-result.json',
}


def run(args, cwd=REPO):
    return subprocess.check_output(args, cwd=cwd)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, reason):
    if not condition:
        raise SystemExit('REFUSE: ' + reason)


def lf_lines(data):
    parts = data.decode().split('\n')
    return [part + '\n' for part in parts[:-1]] + ([parts[-1]] if parts[-1] else [])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    require(run(['git', 'rev-parse', 'HEAD']).decode().strip() == BASE, 'HEAD moved')
    require(run(['git', 'branch', '--show-current']).decode().strip() == BRANCH, 'wrong branch')
    require(not run(['git', 'diff', '--cached', '--name-only']), 'index is not clean')
    before_status = run(['git', 'status', '--porcelain=v1', '-z', '-uall'])
    wanted_status = {(' M ' if p == 'fix_plan.md' else '?? ') + p for p in SOURCE_PATHS}
    require(set(before_status.decode().strip('\0').split('\0')) == wanted_status, 'unexpected dirty paths/status')

    source = json.loads((HERE / 'record-verification.json').read_text())
    final = json.loads((HERE / 'publication-verification.json').read_text())
    require(set(source['files']) == SOURCE_PATHS, 'source allowlist mismatch')
    require(set(final['files']) == SOURCE_PATHS | ADDED_PATHS, 'publication allowlist mismatch')
    require(source['base'] == final['base'] == BASE, 'manifest base mismatch')
    original_patch = (HERE / '01-public-selections.patch').read_bytes()
    patch = (HERE / '01-publication-candidate.patch').read_bytes()
    require(sha(original_patch) == SOURCE_PATCH_SHA, 'original patch moved')
    require(sha(patch) == PATCH_SHA == final['publication_patch_sha256'], 'publication patch moved')
    for name in ('record-banner.txt', 'record-land-msg.txt'):
        key = 'banner_sha256' if name == 'record-banner.txt' else 'landing_message_sha256'
        require(sha((HERE / name).read_bytes()) == final[key], name + ' moved')

    originals = {}
    for name in SOURCE_PATHS:
        data = (REPO / name).read_bytes()
        require(sha(data) == source['files'][name]['sha256'], name + ' differs from reviewed source')
        originals[name] = data
    for name in ADDED_PATHS:
        require(not (REPO / name).exists() and not (REPO / name).is_symlink(), name + ' already exists')
    old_fix = run(['git', 'show', BASE + ':fix_plan.md'])
    require(originals['fix_plan.md'].startswith(old_fix), 'prior ledger history changed')

    with tempfile.TemporaryDirectory(prefix='libration-publication-window-') as temp:
        scratch = Path(temp)
        (scratch / 'fix_plan.md').write_bytes(old_fix)
        run(['git', 'apply', str(HERE / '01-publication-candidate.patch')], cwd=scratch)
        actual_paths = {str(p.relative_to(scratch)) for p in scratch.rglob('*') if p.is_file()}
        require(actual_paths == set(final['files']), 'reconstructed publication has unexpected members')
        pieces = []
        for name in sorted(actual_paths):
            data = (scratch / name).read_bytes()
            require(sha(data) == final['files'][name]['sha256'], name + ' final digest mismatch')
            old = originals.get(name, b'')
            if old == data:
                continue
            pieces.append(f'diff --git a/{name} b/{name}\n')
            if name not in originals:
                pieces.append('new file mode 100644\n')
            for line in difflib.unified_diff(lf_lines(old), lf_lines(data),
                                            fromfile=f'a/{name}' if old else '/dev/null', tofile=f'b/{name}'):
                pieces.append(line if line.endswith('\n') else line + '\n\\ No newline at end of file\n')
        overlay = scratch / 'overlay.patch'
        overlay.write_bytes(''.join(pieces).encode())
        run(['git', 'apply', '--check', str(overlay)])
        # Recheck the source just before the optional write; a gate binds it again.
        require(run(['git', 'status', '--porcelain=v1', '-z', '-uall']) == before_status, 'source status changed')
        for name, data in originals.items():
            require((REPO / name).read_bytes() == data, name + ' moved during preflight')
        if args.apply:
            run(['git', 'apply', str(overlay)])
            for name, binding in final['files'].items():
                require(sha((REPO / name).read_bytes()) == binding['sha256'], name + ' failed read-back')
            print('APPLIED: exact publication candidate; uncommitted. Gate, CI and records door remain.')
        else:
            print('PREFLIGHT ONLY: exact source and overlay apply-check pass; no checkout/index/ref edit.')
        print('publication patch sha256 ' + PATCH_SHA)


if __name__ == '__main__':
    main()
