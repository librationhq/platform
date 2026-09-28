"""Retain a counted index into full ordinary unittest diagnostics."""
from pathlib import Path
import hashlib
import json
import re

S = Path(__file__).parent
A = S / 'reviewed-r7-partition-diagnostic'
summary = json.loads((A / 'summary.json').read_text())
assert summary['completed_partitions'] == 6
rows = []
for result in summary['results']:
    worker = result['worker']
    path = A / f'shard-{worker}.stderr.txt'
    stderr = path.read_text()
    stdout = (A / f'shard-{worker}.stdout.txt').read_text()
    summaries = re.findall(r'^Ran (\d+) tests? in ([\d.]+)s\s*\n\s*\n(OK|FAILED \([^\n]+\))\s*$', stderr, re.M)
    assert summaries, ('no final ordinary summary', worker)
    count, seconds, final = summaries[-1]
    headers = re.findall(r'^={60,}\n((?:ERROR|FAIL): [^\n]+)\n(?:[^\n]*\n)*?-{60,}\n', stderr, re.M)
    counts = dict((k, int(v)) for k, v in re.findall(r'(errors|failures|skipped|expected failures|unexpected successes)=(\d+)', final))
    expected = counts.get('errors', 0) + counts.get('failures', 0)
    assert len(headers) == expected, (worker, final, len(headers), expected)
    assert (result['exit'] == 0) == (final == 'OK'), (worker, final, result['exit'])
    rows.append({'worker': worker, 'exit': result['exit'], 'tests': int(count),
                 'ordinary_seconds': float(seconds), 'ordinary_summary': final,
                 'error_or_failure_headers': headers,
                 'stderr_path': str(path), 'stderr_sha256': hashlib.sha256(stderr.encode()).hexdigest(),
                 'stdout_path': str(A / f'shard-{worker}.stdout.txt'),
                 'stdout_sha256': hashlib.sha256(stdout.encode()).hexdigest()})
report = {'source': summary['source'], 'kind': summary['kind'], 'shards': rows,
          'total_tests': sum(r['tests'] for r in rows),
          'total_error_or_failure_headers': sum(len(r['error_or_failure_headers']) for r in rows),
          'limits': 'A diagnostic execution of the same frozen partitions; original oracle remains RED. Complete raw streams retained; this index does not substitute for the tracebacks.'}
(S / 'reviewed-r7-diagnostic-error-census.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
