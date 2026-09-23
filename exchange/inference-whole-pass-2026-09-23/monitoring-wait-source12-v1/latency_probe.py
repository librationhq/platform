"""Out-of-instrument host latency probe, run immediately before the one enabled source12 worker run.

Why: evidence/maps/worker-latency-analysis-2026-09-24.md (§3c, §4c, H3) established that this host's loopback
round trip to the Docker database moved 0.7 -> 7.8 ms within 100 minutes, and that the worker method's outcome
against its unchanged 10 s barrier is decided by that state, not by source12. A run is only interpretable with its
latency state recorded, so the launcher runs this first and launches only in a recorded fast state.

It starts ONE owned, loopback-only container of the instrument's pinned image with the instrument's resource
limits, times connection opens and one-statement round trips from the pinned runtime, removes the container by its
id, and prints one JSON line. It never touches a container it did not create. Exit 0 only if the median round trip
is at most THRESHOLD_MS and the container is gone; 3 if slower; 1 on any error.

Usage (pinned runtime, site enabled so psycopg imports):
    /private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python -I -B latency_probe.py <worker id> <port>
"""
import json
import statistics
import subprocess
import sys
import tempfile
import time
import uuid

import psycopg

DOCKER = '/usr/local/bin/docker'
DOCKER_HOST = 'unix:///Users/deepankerseth/.docker/run/docker.sock'
IMAGE = 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
# ponytail: one fixed gate. The analysis's model puts a healthy source12 pass at ~6.2 s here (clears 9.5 s at ~2.6 ms).
THRESHOLD_MS = 1.5
WARMUP, QUERIES, OPENS = 20, 300, 20


def docker(config, *args):
    return subprocess.run([DOCKER, '--host', DOCKER_HOST, *args], capture_output=True, text=True, timeout=60,
                          env={'PATH': '/usr/bin:/bin', 'DOCKER_CONFIG': config})


def ms(values):
    return {'p50': round(statistics.median(values) * 1000, 3),
            'p90': round(statistics.quantiles(values, n=10)[-1] * 1000, 3),
            'max': round(max(values) * 1000, 3)}


def measure(port):
    dsn = dict(host='127.0.0.1', port=port, user='postgres', password='test', dbname='postgres',
               connect_timeout=3, autocommit=True)
    deadline = time.monotonic() + 60
    while True:  # the image's init restarts the server once; wait for a stable TCP accept
        try:
            psycopg.connect(**dsn).close()
            break
        except psycopg.OperationalError:
            if time.monotonic() > deadline:
                raise
            time.sleep(0.25)
    opens = []
    for _ in range(OPENS):
        started = time.perf_counter()
        psycopg.connect(**dsn).close()
        opens.append(time.perf_counter() - started)
    trips = []
    with psycopg.connect(**dsn) as conn:
        for index in range(WARMUP + QUERIES):
            started = time.perf_counter()
            conn.execute('SELECT 1').fetchone()
            if index >= WARMUP:
                trips.append(time.perf_counter() - started)
    return ms(trips), ms(opens)


def main():
    worker, port = sys.argv[1], int(sys.argv[2])
    name = 'libration-latency-probe-' + worker
    result = {'name': name, 'port': port, 'image': IMAGE, 'threshold_ms': THRESHOLD_MS, 'queries': QUERIES,
              'opens': OPENS, 'started_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    cid = ''
    with tempfile.TemporaryDirectory(prefix='latency-probe-docker-') as config:
        if docker(config, 'ps', '-aq', '--filter', 'name=^/' + name + '$').stdout.strip():
            raise SystemExit(name + ' already exists; this probe touches only a container it created')
        try:
            run = docker(config, 'run', '-d', '--pull=never', '--name', name,
                         '--label', 'libration.latency-probe.owner=' + str(uuid.uuid4()),
                         '--memory=1g', '--cpus=2', '--pids-limit=256', '-e', 'POSTGRES_PASSWORD=test',
                         '-p', '127.0.0.1:%d:5432' % port, IMAGE)
            cid = run.stdout.strip()
            if run.returncode or not cid:
                raise RuntimeError('docker run failed: ' + run.stderr.strip()[:200])
            result['round_trip_ms'], result['connection_open_ms'] = measure(port)
        except Exception as exc:  # recorded, then the container is still removed
            result['error'] = '%s: %s' % (type(exc).__name__, exc)
        finally:
            if cid:
                result['removed'] = docker(config, 'rm', '-f', '-v', cid).returncode == 0
            result['container_absent'] = not docker(config, 'ps', '-aq', '--filter',
                                                     'name=^/' + name + '$').stdout.strip()
    result['passed'] = ('error' not in result and result['container_absent']
                        and result['round_trip_ms']['p50'] <= THRESHOLD_MS)
    print(json.dumps(result, sort_keys=True))
    if 'error' in result or not result['container_absent']:
        return 1
    return 0 if result['passed'] else 3


if __name__ == '__main__':
    raise SystemExit(main())
