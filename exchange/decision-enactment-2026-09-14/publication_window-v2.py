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
import stat
import tempfile

HERE = Path(__file__).resolve().parent
REPO = Path('/Users/deepankerseth/Work/libration-campaign/execution/buildout-decisions-20260914')
BASE = 'eb18e296d91b619dfa7359eb26694c789e6d84c7'
BRANCH = 'codex/buildout-decisions-20260914'
PATCH_SHA = '06dff002c682c648737f56b00fcc873f378b354823f1a8cea7ff41877ef5beaf'
SOURCE_PATCH_SHA = '1b7ca7046fb0b77cba718774563e804fb348e7a2c5097207afe70a58bc1ae4dc'
SOURCE_MANIFEST_SHA = '8428284ccda32c2ddbc94e748f6dc3346d394f6f28d9faf64bab104938d821a7'
FINAL_MANIFEST_SHA = '4ee6239edeb6719db6ee9f6fbb66232648b61e9f578220d611d62c998bdc01de'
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



def check_parents(base, name):
    current = base
    require(not current.is_symlink() and current.is_dir(), 'invalid root ' + str(base))
    for part in Path(name).parts[:-1]:
        current /= part
        require(not current.is_symlink(), 'symlinked parent ' + str(current))
        require(not current.exists() or current.is_dir(), 'non-directory parent ' + str(current))


def read_regular(base, name):
    check_parents(base, name)
    path = base / name
    mode = path.lstat().st_mode
    require(stat.S_ISREG(mode) and not mode & 0o111, 'not regular 100644 content: ' + name)
    return path.read_bytes()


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

    source_bytes = read_regular(HERE, 'record-verification.json')
    final_bytes = read_regular(HERE, 'publication-verification.json')
    require(sha(source_bytes) == SOURCE_MANIFEST_SHA, 'source manifest moved')
    require(sha(final_bytes) == FINAL_MANIFEST_SHA, 'publication manifest moved')
    source = json.loads(source_bytes)
    final = json.loads(final_bytes)
    require(set(source['files']) == SOURCE_PATHS, 'source allowlist mismatch')
    require(set(final['files']) == SOURCE_PATHS | ADDED_PATHS, 'publication allowlist mismatch')
    require(source['base'] == final['base'] == BASE, 'manifest base mismatch')
    original_patch = read_regular(HERE, '01-public-selections.patch')
    patch = read_regular(HERE, '01-publication-candidate.patch')
    require(sha(original_patch) == SOURCE_PATCH_SHA, 'original patch moved')
    require(sha(patch) == PATCH_SHA == final['publication_patch_sha256'], 'publication patch moved')
    for name in ('record-banner.txt', 'record-land-msg.txt'):
        key = 'banner_sha256' if name == 'record-banner.txt' else 'landing_message_sha256'
        require(sha(read_regular(HERE, name)) == final[key], name + ' moved')

    originals = {}
    for name in SOURCE_PATHS:
        data = read_regular(REPO, name)
        require(sha(data) == source['files'][name]['sha256'], name + ' differs from reviewed source')
        originals[name] = data
    for name in ADDED_PATHS:
        check_parents(REPO, name)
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
            require(read_regular(REPO, name) == data, name + ' moved during preflight')
        if args.apply:
            opened = json.loads(run(['gh', 'pr', 'list', '--repo', 'librationhq/platform',
                                     '--state', 'open', '--json', 'number']))
            require(isinstance(opened, list) and not opened, 'an open PR exists or query shape is invalid')
            require(run(['git', 'rev-parse', 'HEAD']).decode().strip() == BASE, 'HEAD moved before apply')
            require(run(['git', 'branch', '--show-current']).decode().strip() == BRANCH, 'branch moved before apply')
            require(not run(['git', 'diff', '--cached', '--name-only']), 'index moved before apply')
            require(run(['git', 'status', '--porcelain=v1', '-z', '-uall']) == before_status, 'status moved before apply')
            for name, data in originals.items():
                require(read_regular(REPO, name) == data, name + ' moved before apply')
            for name in ADDED_PATHS:
                check_parents(REPO, name)
                require(not (REPO / name).exists() and not (REPO / name).is_symlink(), name + ' appeared before apply')
            run(['git', 'apply', str(overlay)])
            for name, binding in final['files'].items():
                require(sha(read_regular(REPO, name)) == binding['sha256'], name + ' failed read-back')
            expected_after = {(' M ' if p == 'fix_plan.md' else '?? ') + p for p in final['files']}
            actual_after = run(['git', 'status', '--porcelain=v1', '-z', '-uall']).decode().strip('\0').split('\0')
            require(set(actual_after) == expected_after, 'unexpected status after apply')
            require(run(['git', 'rev-parse', 'HEAD']).decode().strip() == BASE, 'HEAD moved during apply')
            require(run(['git', 'branch', '--show-current']).decode().strip() == BRANCH, 'branch moved during apply')
            require(not run(['git', 'diff', '--cached', '--name-only']), 'index moved during apply')
            print('APPLIED: exact publication candidate; uncommitted. Gate, CI and records door remain.')
        else:
            print('PREFLIGHT ONLY: exact source and overlay apply-check pass; no checkout/index/ref edit.')
        print('publication patch sha256 ' + PATCH_SHA)


if __name__ == '__main__':
    main()
