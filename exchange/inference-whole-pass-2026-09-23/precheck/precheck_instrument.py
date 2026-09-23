"""Read-only pre-invocation check for any enabled runner of the parent-300/parent-480 lifecycle family.

Successor, generalized, of candidate12/precheck/precheck.py (kept unchanged with its reports). Answers one question
before an authorized run: would the runner's bindings() and the runtime helper's load_manifest() pass right now,
and is the machine quiet? It never imports or executes the runner, the helper or any selected module.

Why it can be generic without replaying each runner's own reference walk: every repository-relative input a
runner binds is a tracked file, so "no tracked file differs from HEAD" plus the named SHAs covers them all; the
volatile inputs — the /private/tmp runtime, the host, docker, the image, the public CA files, the ports — are
re-measured here exactly as the helper and the parent demand them.

Usage (from the repository root, with the pinned interpreter so the public-CA observation matches the runner's):
    /opt/homebrew/Cellar/python@3.12/3.12.14/Frameworks/Python.framework/Versions/3.12/bin/python3.12 -I -B \
      exchange/inference-whole-pass-2026-09-23/precheck/precheck_instrument.py \
      <instrument dir> <runner file> <runner sha256> <selection file> <selection sha256>
Writes one report (exclusive create) beside this file; exits 0 only if every check passes.
"""
import datetime
import hashlib
import json
import os
import plistlib
import ssl
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
# The runtime/tool constants every runner of this family pins (and preflight-v5.py pins).
RUNTIME_SHA = '9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946'
PREFLIGHT_SHA = '82a8d306769d4f47f44a381a6c31096b1910e2daac12a1e4374dd5db8a4355ec'
PYTHON = '/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python'
PYTHON_SHA = '30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e'
DOCKER = '/usr/local/bin/docker'
DOCKER_SHA = 'e3d9f77f123981d274c1d8d37376ac857b84997a77d40d7d2ec25d99df8b5743'
DOCKER_HOST = 'unix:///Users/deepankerseth/.docker/run/docker.sock'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))


def digest(path):
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError as exc:
        return type(exc).__name__


def bound(items, label):
    bad = []
    for item in items:
        path = Path(item['path']) if Path(item['path']).is_absolute() else ROOT / item['path']
        observed = digest(path)
        if observed != item['sha256'] or ('bytes' in item and path.is_file() and path.stat().st_size != item['bytes']):
            bad.append(f"{item['path']}: {observed[:16]}")
    check(f'{label}: {len(items)} items present and exact', not bad, '; '.join(bad[:8]))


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


def run(argv, **kw):
    return subprocess.run(argv, capture_output=True, text=True, timeout=60, **kw)


def docker(*args):
    with tempfile.TemporaryDirectory(prefix='precheck-docker-config-') as config:
        return run([DOCKER, '--host', DOCKER_HOST, *args], env={'PATH': '/usr/bin:/bin', 'DOCKER_CONFIG': config})


def main():
    if len(sys.argv) != 6:
        raise SystemExit(__doc__)
    instrument, runner, runner_sha, selection_name, selection_sha = sys.argv[1:]
    inst = (ROOT / instrument).resolve()
    # 1. The subject bytes and the untouched run slot.
    check('runner sha', digest(inst / runner) == runner_sha)
    check('selection sha', digest(inst / selection_name) == selection_sha)
    check('run01 absent (the run has not happened)', not (inst / 'run01').exists())
    check('parent-pycache-absent absent', not (inst / 'parent-pycache-absent').exists())
    selection = json.loads((inst / selection_name).read_bytes())
    check('execution enabled with exactly three reviews',
          selection.get('execution_enabled') is True and len(selection.get('required_reviews', [])) == 3)
    # 2. Every committed input is exactly as committed, and the walked references match.
    dirty = run(['git', '-C', str(ROOT), 'diff', '--name-only', 'HEAD']).stdout.split()
    check('no tracked file differs from HEAD', not dirty, ', '.join(dirty[:8]))
    prep = json.loads((ROOT / selection['preparation']['path']).read_bytes())
    bound(references(selection, []) + references(prep, []), 'selection + preparation references')
    # 3. load_manifest(): the helper, the manifest, the interpreter and the runtime closure.
    runtime = selection['runtime']
    check('helper sha', digest(ROOT / runtime['helper']['path']) == PREFLIGHT_SHA)
    manifest_bytes = (ROOT / runtime['manifest']['path']).read_bytes()
    check('manifest sha', hashlib.sha256(manifest_bytes).hexdigest() == RUNTIME_SHA)
    manifest = json.loads(manifest_bytes)
    check('interpreter sha', digest(PYTHON) == PYTHON_SHA)
    bound(manifest['files'] + manifest['wheels'] + manifest['installation_evidence'] + manifest['host_system']['evidence'],
          'RUNTIME-v2 closure (files + wheels + installation and host evidence)')
    paths = {str(Path(item['path']).resolve()) for item in manifest['files']}
    check('pyvenv.cfg and required natives are bound',
          str(Path(PYTHON).parent.parent / 'pyvenv.cfg') in paths
          and all(str(Path(manifest[k]).resolve()) in paths for k in ('required_native', 'required_pydantic_native')))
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
        check(f"prerequisite passed: {Path(prereq['path']).name}",
              json.loads((ROOT / prereq['path']).read_bytes()).get('passed') is True)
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
    # 5. A quiet machine: no oracle, no other rehearsal, the selection's ports free.
    names = docker('ps', '--format', '{{.Names}}').stdout.split()
    busy = [n for n in names if n.startswith(('spine-intake-test-pg', 'spine-scratch-pg', 'libration-source-fence-'))]
    check('no oracle or rehearsal container running', not busy, ', '.join(busy))
    procs = run(['/bin/ps', '-axo', 'command=']).stdout.splitlines()
    running = [p[:80] for p in procs if 'run_evals.py' in p or 'statespec_shards.py' in p]
    check('no oracle process running', not running, '; '.join(running))
    ports = sorted({selection[k] for k in ('port', 'http_port', 'relay_port') if k in selection})
    listening = run(['/usr/sbin/lsof', '-nP', '-iTCP', '-sTCP:LISTEN']).stdout
    taken = [p for p in ports if f':{p} ' in listening]
    check(f'ports {ports} free', not taken, str(taken))
    passed = all(ok for _, ok, _ in results)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    lines = [f'precheck {inst.name} {stamp} — {"CLEAN" if passed else "NOT CLEAN"} — '
             f'{sum(ok for _, ok, _ in results)}/{len(results)} checks']
    lines += [f"{'PASS' if ok else 'FAIL'}  {name}" + (f'  [{detail}]' if detail and not ok else '')
              for name, ok, detail in results]
    report = HERE / f'precheck-{inst.name}-{stamp}.txt'
    with report.open('x') as out:
        out.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print('report:', report)
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
