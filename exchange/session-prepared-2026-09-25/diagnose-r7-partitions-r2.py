*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""PR47: retain unchanged shard-function outputs, without an oracle verdict."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
import re
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True
S = Path(__file__).parent
W = Path('~/.codex/worktrees/tripwire-anchor/Libration AI Platform')
HEAD = 'dedb9b2348e1ca6d21e257206b641fc69df990c0'
OUT = S / 'reviewed-r7-partition-diagnostic'
assert subprocess.check_output(['git', '-C', str(W), 'rev-parse', 'HEAD'], text=True).strip() == HEAD
status = subprocess.check_output(['git', '-C', str(W), 'status', '--porcelain'], text=True)
link = W / 'web/node_modules'
target = Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
assert status == '?? web/node_modules\n', repr(status)
assert link.is_symlink() and link.resolve() == target and target.is_dir() and not target.is_symlink()
for name in ('package.json', 'package-lock.json'):
    assert (W / 'web' / name).read_bytes() == (target.parent / name).read_bytes()
assert os.environ.get('SPINE_SHARD_INDEX') is None and os.environ.get('SPINE_TESTS_ROOT') is None
assert os.environ.get('SPINE_SHARD_LOCK') is None
release = json.loads((S / 'r7-diagnostic-lease-release.json').read_text())
assert release['source'] == HEAD and release['worker4650_released'] is True
runner = W / 'evals/statespec_shards.py'
spec = importlib.util.spec_from_file_location('r7_unchanged_shards', runner)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
assert mod.REAL_SUITE and mod.ROOT == W.resolve()
modules = mod.discover()
assert len(modules) == 141 and not (set(mod.HEAVY) - set(modules))
shards = mod.partition(modules, 6)
assert not mod.check_complete(modules, shards)
OUT.mkdir(exist_ok=False)
(OUT / 'partition.json').write_text(json.dumps({'source': HEAD, 'runner_sha256': hashlib.sha256(runner.read_bytes()).hexdigest(), 'modules': modules, 'shards': shards}, indent=2) + '\n')
for sig in (signal.SIGTERM, signal.SIGINT):
    signal.signal(sig, mod._die)
mod.take_the_lock()
results = []
started = time.monotonic()
try:
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(mod.run_shard, worker, shard) for worker, shard in enumerate(shards, 1)]
        for future in as_completed(futures):
            worker, names, proc, seconds = future.result()
            (OUT / f'shard-{worker}.stdout.txt').write_text(proc.stdout)
            (OUT / f'shard-{worker}.stderr.txt').write_text(proc.stderr)
            combined = proc.stdout + proc.stderr
            row = {'worker': worker, 'modules': names, 'argv': proc.args,
                   'exit': proc.returncode, 'elapsed_seconds': seconds,
                   'tests_reported': sum(int(x) for x in mod._RAN.findall(combined)),
                   'error_headers': re.findall(r'^(?:ERROR|FAIL): .+$', combined, re.M)}
            (OUT / f'shard-{worker}.json').write_text(json.dumps(row, indent=2) + '\n')
            results.append(row)
            print(json.dumps({'worker': worker, 'exit': proc.returncode,
                              'tests': row['tests_reported'], 'errors': row['error_headers']}), flush=True)
finally:
    mod.sweep()
    summary = {'source': HEAD, 'kind': 'diagnostic ordinary partition execution, not full oracle',
               'results': sorted(results, key=lambda r: r['worker']),
               'completed_partitions': len(results),
               'elapsed_seconds': time.monotonic() - started,
               'finished': datetime.now(timezone.utc).isoformat()}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
raise SystemExit(0 if len(results) == 6 and all(r['exit'] == 0 for r in results) else 1)
