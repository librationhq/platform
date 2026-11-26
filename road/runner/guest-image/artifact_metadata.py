"""Verify a protected guest-image attempt and its independently sealed files."""

import argparse
import hashlib
import json
from pathlib import Path
import re


REPOSITORY = 'librationhq/platform'
WORKFLOW = '.github/workflows/runner-guest-image.yml'
ARTIFACT = 'libration-guest-image'
PAYLOADS = {'kernel.img', 'initrd.img', 'root.raw.zst'}
SHA = r'[0-9a-f]{64}'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def positive_id(value):
    return type(value) is int and value > 0


def receipt(run_id, attempt, squash, run, listing):
    require(positive_id(run_id) and positive_id(attempt) and re.fullmatch(r'[0-9a-f]{40}', squash),
            'expected exact run ID, attempt and protected squash SHA')
    repo, head = run['repository'], run['head_repository']
    repo_id = repo['id']
    require(run['id'] == run_id and run['run_attempt'] == attempt and positive_id(repo_id) and head['id'] == repo_id and
            all(project['full_name'] == REPOSITORY and project['private'] is True for project in (repo, head)) and
            (run['event'], run['path'], run['head_branch'], run['head_sha'], run['status'], run['conclusion']) ==
            ('push', WORKFLOW, 'main', squash, 'completed', 'success'),
            'run is not the exact completed private protected provisioning attempt')
    artifacts = listing['artifacts']
    require(isinstance(artifacts, list) and type(listing['total_count']) is int and listing['total_count'] == len(artifacts),
            'expected a complete artifact listing for the run')
    prefix = f'{ARTIFACT}-{squash}-{attempt}-'
    choices = [item for item in artifacts if item['name'].startswith(prefix)]
    require(len(choices) == 1, 'expected exactly one artifact for the protected squash and attempt')
    artifact = choices[0]
    inner = artifact['name'].removeprefix(prefix)
    linked = artifact['workflow_run']
    require(re.fullmatch(SHA, inner) and positive_id(artifact['id']) and artifact['expired'] is False and
            (linked['id'], linked['repository_id'], linked['head_repository_id'], linked['head_branch'], linked['head_sha']) ==
            (run_id, repo_id, repo_id, 'main', squash), 'artifact does not name the inner SHA or identify the protected run')
    result = {'artifact_id': artifact['id'], 'artifact_name': artifact['name'], 'head_sha': squash,
              'run_id': run_id, 'run_attempt': attempt, 'inner_sha256': inner}
    if re.fullmatch('sha256:' + SHA, artifact.get('digest') or ''):
        result['wrapper_digest'] = artifact['digest']
    return result


def file_sha(path):
    with path.open('rb') as reader:
        return hashlib.file_digest(reader, 'sha256').hexdigest()


def verify_files(folder, accepted):
    require({item.name for item in folder.iterdir()} == PAYLOADS | {'provision.json', 'build.json'},
            'expected the five inner files in a dedicated directory')
    for item in folder.iterdir():
        require(item.is_file() and not item.is_symlink(), 'expected an ordinary delivered file')
    manifest, build = folder / 'provision.json', folder / 'build.json'
    require(manifest.stat().st_size <= 1024**2 and build.stat().st_size <= 8 * 1024**2 and
            file_sha(manifest) == accepted['inner_sha256'], 'provision manifest differs from the approved inner digest')
    provision = json.loads(manifest.read_bytes())
    require((provision['run'], provision['attempt'], provision['revision'], provision['workflow']) ==
            (str(accepted['run_id']), str(accepted['run_attempt']), accepted['head_sha'], WORKFLOW) and
            file_sha(build) == provision['build_sha256'], 'provision manifest does not bind this attempt and build receipt')
    hashes = json.loads(build.read_bytes())['transfer']
    require(set(hashes) == PAYLOADS and sum((folder / name).stat().st_size for name in PAYLOADS) <= 3 * 1024**3,
            'unexpected transfer manifest or size')
    for name in sorted(PAYLOADS):
        require(file_sha(folder / name) == hashes[name], f'transfer digest differs for {name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest='mode', required=True)
    metadata = subcommands.add_parser('receipt')
    metadata.add_argument('run_id', type=int)
    metadata.add_argument('attempt', type=int)
    metadata.add_argument('squash')
    metadata.add_argument('run_metadata', type=Path)
    metadata.add_argument('artifact_listing', type=Path)
    files = subcommands.add_parser('verify-files')
    files.add_argument('delivery', type=Path)
    files.add_argument('metadata_receipt', type=Path)
    args = parser.parse_args()
    try:
        if args.mode == 'receipt':
            result = receipt(args.run_id, args.attempt, args.squash, json.loads(args.run_metadata.read_bytes()),
                             json.loads(args.artifact_listing.read_bytes()))
            print(json.dumps(result, sort_keys=True))
        else:
            verify_files(args.delivery, json.loads(args.metadata_receipt.read_bytes()))
            print('Guest image payload and protected attempt verified')
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as error:
        parser.exit(1, f'guest image delivery: {error}\n')


if __name__ == '__main__':
    main()
