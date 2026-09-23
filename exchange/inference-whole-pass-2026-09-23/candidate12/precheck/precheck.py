"""Read-only pre-invocation check for the enabled source12 dispatch11 instrument (phase-rehearsal-v2).

Answers one question before the one authorized run: would the instrument's own bindings() and the runtime
helper's load_manifest() pass right now, and is the machine quiet? It re-derives their demands from the bound
JSON and hashes; it never imports or executes the runner, the helper or any selected module. Writes one report
(exclusive create) beside this file and exits 0 only if every check passes.

Run with the pinned interpreter so the public-CA observation matches the one the runner makes:
    /opt/homebrew/Cellar/python@3.12/3.12.14/Frameworks/Python.framework/Versions/3.12/bin/python3.12 -I -B \
        exchange/inference-whole-pass-2026-09-23/candidate12/precheck/precheck.py
"""
import datetime
import hashlib
import json
import os
import plistlib
import ssl
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
V2 = HERE.parent / 'phase-rehearsal-v2'
RUNNER_SHA = '2310a3dc80dc630880502ccd5499493e6f8fdcad7af3dca6019f94c69e040ed7'
SELECTION_SHA = 'e9bca1377353e25f4420f931136f132386ef4e3768640f085d83430cf7848e4f'
# The runtime constants the runner and the helper pin (run_db.py and preflight-v5.py).
RUNTIME_SHA = '9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946'
PREFLIGHT_SHA = '82a8d306769d4f47f44a381a6c31096b1910e2daac12a1e4374dd5db8a4355ec'
PYTHON = '/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python'
PYTHON_SHA = '30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e'
DOCKER = '/usr/local/bin/docker'
DOCKER_SHA = 'e3d9f77f123981d274c1d8d37376ac857b84997a77d40d7d2ec25d99df8b5743'
DOCKER_HOST = 'unix:///Users/deepankerseth/.docker/run/docker.sock'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
PORTS = (9878, 9890, 9891)

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))


def digest(path):
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError as exc:
        return type(exc).__name__


def bound(items, label):
    """Every item must exist with its recorded sha256 (and byte count where recorded)."""
    bad = []
    for item in items:
        path = Path(item['path']) if Path(item['path']).is_absolute() else ROOT / item['path']
        observed = digest(path)
        if observed != item['sha256'] or ('bytes' in item and path.is_file() and path.stat().st_size != item['bytes']):
            bad.append(f"{item['path']}: {observed[:16]}")
    check(f'{label}: {len(items)} bound items present and exact', not bad, '; '.join(bad[:8]))


def references(value, out):
    if isinstance(value, dict):
        if 'path' in value and 'sha256' in value:
            out.append(value)
        for child in value.values():
            references(child, out)
    elif isinstance(value, list):
        for child in value:
            references(child, out)
    return out


def docker(*args):
    # An empty private config directory, as the runner's parent uses, and never one inside the repository.
    with tempfile.TemporaryDirectory(prefix='precheck-docker-config-') as config:
        return subprocess.run([DOCKER, '--host', DOCKER_HOST, *args], capture_output=True, text=True, timeout=30,
                              env={'PATH': '/usr/bin:/bin', 'DOCKER_CONFIG': config})


def main():
    # 1. The subject bytes the invocation will name.
    check('v2 runner sha', digest(V2 / 'run_db.py') == RUNNER_SHA)
    check('v2 selection sha', digest(V2 / 'SELECTION.json') == SELECTION_SHA)
    check('v2 run01 absent (the run has not happened)', not (V2 / 'run01').exists())
    for name in ('parent-pycache-absent', 'run01/child-pycache-absent'):
        check(f'v2 {name} absent', not (V2 / name).exists())
    selection = json.loads((V2 / 'SELECTION.json').read_bytes())
    check('execution enabled with exactly three reviews',
          selection['execution_enabled'] is True and len(selection['required_reviews']) == 3)
    # 2. bindings(): every path/sha reference in the selection, the preparation and the source12 basis.
    prep = json.loads((ROOT / selection['preparation']['path']).read_bytes())
    basis = json.loads((ROOT / prep['source_bindings'][0]['path']).read_bytes())
    refs = references(selection, []) + references(prep, []) + references(basis, [])
    unique = {}
    for item in refs:
        key = str((ROOT / item['path']).resolve()) if not Path(item['path']).is_absolute() else item['path']
        if unique.setdefault(key, item['sha256']) != item['sha256']:
            check('no conflicting bindings', False, key)
    bound(refs, f'bindings() references ({len(unique)} unique paths)')
    # 3. load_manifest(): the helper, the manifest, the interpreter and the whole runtime closure.
    runtime = selection['runtime']
    check('helper sha', digest(ROOT / runtime['helper']['path']) == PREFLIGHT_SHA)
    manifest_bytes = (ROOT / runtime['manifest']['path']).read_bytes()
    check('manifest sha', hashlib.sha256(manifest_bytes).hexdigest() == RUNTIME_SHA)
    manifest = json.loads(manifest_bytes)
    check('interpreter sha', digest(PYTHON) == PYTHON_SHA)
    closure = manifest['files'] + manifest['wheels'] + manifest['installation_evidence'] + manifest['host_system']['evidence']
    bound(closure, 'RUNTIME-v2 closure (files + wheels + installation and host evidence)')
    paths = {str(Path(item['path']).resolve()) for item in manifest['files']}
    check('pyvenv.cfg is in the bound files', str(Path(PYTHON).parent.parent / 'pyvenv.cfg') in paths)
    for key in ('required_native', 'required_pydantic_native'):
        check(f'{key} is bound', str(Path(manifest[key]).resolve()) in paths)
    host = manifest['host_system']
    version = host['version_file']
    check('macOS version file sha', digest(version['path']) == version['sha256'])
    product = plistlib.loads(Path(version['path']).read_bytes())
    check('macOS product/build identity', {k: product.get(k) for k in host['product']} == host['product'])
    uname = os.uname()
    check('kernel identity', {k: getattr(uname, k) for k in host['kernel']} == host['kernel'])
    check('cache-backed host images have no standalone origin',
          not any(Path(p).exists() for p in host['required_image_paths']))
    for prereq in runtime['prerequisites'][:2]:
        result = json.loads((ROOT / prereq['path']).read_bytes())
        check(f"prerequisite passed: {Path(prereq['path']).name}", result.get('passed') is True)
    # 4. Tools, image and the public CA observation the runner makes.
    check('docker CLI sha', digest(DOCKER) == DOCKER_SHA)
    inspect = docker('image', 'inspect', IMAGE)
    info = json.loads(inspect.stdout)[0] if inspect.returncode == 0 else {}
    check('exact image cached (arm64/linux)', info.get('Id') == IMAGE and info.get('Architecture') == 'arm64'
          and info.get('Os') == 'linux', inspect.stderr.strip()[:200])
    defaults = ssl.get_default_verify_paths()
    files = [{'path': str(Path(defaults.cafile).resolve()),
              'sha256': digest(Path(defaults.cafile).resolve())}] if defaults.cafile else []
    expected = [{'path': str(Path(i['path']).resolve()), 'sha256': i['sha256']} for i in selection['public_ca_files']]
    check('public default CA inputs as selected', files == expected
          and (str(Path(defaults.capath).resolve()) if defaults.capath else None) == selection['public_ca_directory'])
    # 5. A quiet machine: no oracle, no other rehearsal, free ports.
    names = docker('ps', '--format', '{{.Names}}').stdout.split()
    busy = [n for n in names if n.startswith(('spine-intake-test-pg', 'spine-scratch-pg', 'libration-source-fence-'))]
    check('no oracle or rehearsal container running', not busy, ', '.join(busy))
    procs = subprocess.run(['/bin/ps', '-axo', 'command='], capture_output=True, text=True).stdout.splitlines()
    running = [p[:80] for p in procs if 'run_evals.py' in p or 'statespec_shards.py' in p]
    check('no oracle process running', not running, '; '.join(running))
    listening = subprocess.run(['/usr/sbin/lsof', '-nP', '-iTCP', '-sTCP:LISTEN'], capture_output=True, text=True).stdout
    taken = [p for p in PORTS if f':{p} ' in listening]
    check('ports 9878/9890/9891 free', not taken, str(taken))
    passed = all(ok for _, ok, _ in results)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    lines = [f'precheck {stamp} — {"CLEAN" if passed else "NOT CLEAN"} — {sum(ok for _, ok, _ in results)}/{len(results)} checks']
    lines += [f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  [{detail}]' if detail and not ok else '')
              for name, ok, detail in results]
    report = HERE / f'precheck-{stamp}.txt'
    with report.open('x') as out:
        out.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print('report:', report)
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
