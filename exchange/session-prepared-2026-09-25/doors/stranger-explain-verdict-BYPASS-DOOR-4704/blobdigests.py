"""Door 4704: sha256 of each bound file AT A COMMIT (git blobs), against the contract AT A COMMIT."""
import hashlib, json, subprocess, sys
repo, files_at, contract_at = sys.argv[1], sys.argv[2], sys.argv[3]
def show(rev, path):
    return subprocess.run(['git', '-C', repo, 'show', f'{rev}:{path}'], capture_output=True, check=True).stdout
contract = json.loads(show(contract_at, 'tools/stranger_sources.json'))
bad = 0
for name, expected in contract['files'].items():
    actual = hashlib.sha256(show(files_at, name)).hexdigest()
    bad += actual != expected
    print('MATCH ' if actual == expected else 'DIFFER', actual, name, '' if actual == expected else 'bound=' + expected)
print(f'files@{files_at} vs contract@{contract_at}: files', len(contract['files']), 'differ', bad,
      'required_ids', len(contract['required_ids']), 'reviewed_base', contract['reviewed_base'])
sys.exit(1 if bad else 0)
