"""Unexecuted native-rehearsal preparation; root must review and assign worker.

Owned fictional record-enabled PostgreSQL/API, cached static build and finite loopback routes.
No browser driver, cookie bridge, TLS change, install, provider or admin endpoint.
"""
import argparse
from collections import Counter
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import threading
import time
import traceback
from uuid import uuid4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IMAGE = "sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a"
MANIFEST = HERE / "runtime-sources.json"
NODE = Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node')
PYTHON = Path('/private/tmp/libration-r6-py312-olh27u7l/bin/python')
DEPENDENCIES = ROOT / 'web/node_modules'
sys.dont_write_bytecode = True


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unchanged(path, expected):
    try:
        return digest(path) == expected
    except OSError:
        return False


def inputs():
    if Path(sys.executable).absolute() != PYTHON:
        raise RuntimeError('Use the exact reviewed cached Python environment')
    manifest = json.loads(MANIFEST.read_text())
    if digest(Path(__file__)) != manifest["harness_sha256"]:
        raise RuntimeError("Harness differs from its reviewed manifest")
    for name, entry in manifest["inputs"].items():
        path = (ROOT / entry["path"]).resolve()
        if not path.is_relative_to(ROOT) or digest(path) != entry["sha256"]:
            raise RuntimeError("Source differs from its reviewed binding: " + name)
    for name, entry in manifest["external_inputs"].items():
        if digest(Path(entry["path"])) != entry["sha256"]:
            raise RuntimeError("Cached dependency differs: " + name)
    return manifest


def child(args):
    manifest = inputs()
    output = HERE / args.run
    if not output.is_dir():
        raise RuntimeError("Only the reviewed parent creates the output directory")
    port = 5501 + args.worker
    expected_dsns = {
        "MEMBER_REPORT_ADMIN_DSN": f"postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3",
        "MEMBER_REPORT_APP_DSN": f"postgresql://member_report_candidate:test@127.0.0.1:{port}/postgres?connect_timeout=3",
    }
    if any(os.environ.get(key) != value for key, value in expected_dsns.items()):
        raise RuntimeError("Child database bindings must be the parent's assigned loopback fixture")
    bindings = {name: (ROOT / manifest["inputs"][key]["path"]).resolve()
                for name, key in manifest["imports"].items()}

    class BoundedImports(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            if fullname == "packages" or fullname.startswith("packages.") or fullname in bindings:
                if fullname not in bindings:
                    raise ImportError("Unbound repository import: " + fullname)
                source = bindings[fullname]
                entry = manifest["inputs"][manifest["imports"][fullname]]
                if digest(source) != entry["sha256"]:
                    raise ImportError("Repository import changed: " + fullname)
                return importlib.util.spec_from_file_location(
                    fullname, source,
                    submodule_search_locations=[] if source.name == "__init__.py" else None)

    # No repository path is added to sys.path; the finder is the only package door.
    sys.meta_path.insert(0, BoundedImports())
    # The application sees only this run's explicit nonsuperuser DSN. No API,
    # authentication, receipt acceptance/admission, or context response is mocked.
    import psycopg
    import uvicorn
    from packages.spine.api import app as api
    from member_record_http_fixture import prepare

    run_id, tenant = str(uuid4()), str(uuid4())
    fixture = {"tenant": tenant, "password": "fictional-member-password", "members": {
        label: {"handle": "fictional-" + label, "id": str(uuid4())}
        for label in ('alpha', 'beta', 'session', 'notice', 'notice_other')
    }}
    os.environ["SPINE_TENANT_ID"] = tenant
    if os.environ.get("SPINE_DATABASE_URL") != expected_dsns["MEMBER_REPORT_APP_DSN"]:
        raise RuntimeError("Application DSN is not the assigned nonsuperuser fixture")
    web = output / "web"
    web.mkdir()
    for target, key in manifest["web"].items():
        destination = web / target
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((ROOT / manifest["inputs"][key]["path"]).read_bytes())
    (web / "node_modules").symlink_to(DEPENDENCIES, target_is_directory=True)

    # Build before exposing HTTP. The build receives no DSN, bearer or provider
    # environment and uses only the finite copied entry and cached dependencies.
    temporary = output / 'tmp'
    temporary.mkdir()
    node_env = {'PATH': str(NODE.parent) + os.pathsep + os.environ.get('PATH', ''),
                'LANG': 'en_US.UTF-8', 'NODE_ENV': 'production', 'NO_COLOR': '1',
                'TMPDIR': str(temporary), 'NODE_COMPILE_CACHE': str(output / 'node-compile-cache')}
    server = thread = listener = None
    record = {'successful': False, 'qualification_inferred': False, 'run_id': run_id,
              'transport': 'Unmodified native browser -> owned loopback HTTP -> fictional PostgreSQL',
              'tenant_id': tenant, 'processes': {}, 'python': sys.version,
              'native_cookie_qualification': 'Unestablished; no cookie bridge or browser-policy changes',
              'browser_observations': 'Recorded separately by root; lifecycle success is not test acceptance'}
    observations = []
    assets = {}
    try:
        commands = (
            ('types', [str(NODE), str(DEPENDENCIES / 'typescript/bin/tsc'), '--project', str(web / 'tsconfig.json')], 25),
            ('build', [str(NODE), str(DEPENDENCIES / 'vite/bin/vite.js'), 'build',
                       '--configLoader', 'runner', '--config', str(web / 'vite.config.mts')], 50),
        )
        for name, command, timeout in commands:
            before = time.monotonic()
            with (output / (name + '.log')).open('x') as log:
                process = subprocess.run(command, cwd=web, env=node_env, stdout=log,
                                         stderr=subprocess.STDOUT, timeout=timeout)
            record['processes'][name] = {'command': command, 'exit_code': process.returncode,
                                       'seconds': time.monotonic() - before}
            assert process.returncode == 0, name + ' failed; inspect preserved log'
        # Only manifest-enumerated build files are readable over HTTP. Source,
        # node_modules, manifests, readiness/evidence and directories are not.
        dist = web / 'dist'
        built = json.loads((dist / '.vite/manifest.json').read_text())
        assert isinstance(built, dict) and 0 < len(built) <= 32 and 'index.html' in built
        names = {'index.html'}
        for entry in built.values():
            assert isinstance(entry, dict) and isinstance(entry.get('file'), str)
            names.add(entry['file'])
            for key in ('css', 'assets'):
                values = entry.get(key, [])
                assert isinstance(values, list) and len(values) <= 32 and all(isinstance(v, str) for v in values)
                names.update(values)
            for key in ('imports', 'dynamicImports'):
                assert all(value in built for value in entry.get(key, []))
        assert len(names) <= 32
        media = {'.html': b'text/html; charset=utf-8', '.js': b'text/javascript; charset=utf-8',
                 '.css': b'text/css; charset=utf-8', '.svg': b'image/svg+xml',
                 '.png': b'image/png', '.woff2': b'font/woff2'}
        total = 0
        for name in sorted(names):
            relative = Path(name)
            assert not relative.is_absolute() and '..' not in relative.parts and relative.suffix in media
            source = dist / relative
            assert not source.is_symlink() and source.resolve().is_relative_to(dist.resolve())
            assert source.stat().st_size <= 4 * 1024 * 1024
            body = source.read_bytes()
            total += len(body)
            assert total <= 10 * 1024 * 1024
            assets['/' + name] = (body, media[relative.suffix])
        assets['/'] = assets.pop('/index.html')
        assets['/emergency-help'] = assets['/']
        assets['/record'] = assets['/']
        record['built_assets'] = {path: {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest()}
                                  for path, (body, _) in assets.items()}
        record['build_manifest_sha256'] = digest(dist / '.vite/manifest.json')
        with psycopg.connect(expected_dsns['MEMBER_REPORT_APP_DSN'], autocommit=True) as app_conn:
            role = app_conn.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
            assert role == ('member_report_candidate', False, False)
            record['application_role'] = {'name': role[0], 'superuser': role[1], 'bypassrls': role[2]}
        with psycopg.connect(expected_dsns['MEMBER_REPORT_ADMIN_DSN'], autocommit=True) as admin:
            # Exact inherited setup only: these notice rows are synthetic read
            # fixtures, not an exercised notice producer or a send.
            prepare(admin, fixture)
        listener = socket.socket()
        listener.bind(('127.0.0.1', 0))
        listener.listen(16)
        http_port = listener.getsockname()[1]
        host = f'127.0.0.1:{http_port}'.encode()
        security_headers = [(b'cache-control', b'no-store'), (b'x-content-type-options', b'nosniff'),
                            (b'referrer-policy', b'no-referrer'),
                            (b'content-security-policy', b"default-src 'none'; script-src 'self'; style-src 'self'; "
                             b"connect-src 'self'; img-src 'self'; font-src 'self'; base-uri 'none'; "
                             b"form-action 'self'; frame-ancestors 'none'; object-src 'none'")]

        class FixtureBoundary:
            """Finite built assets and existing API only; no admin/control route."""
            async def __call__(self, scope, receive, send):
                if scope['type'] != 'http':
                    raise RuntimeError('Only rehearsal HTTP is supported')
                headers = scope.get('headers', [])
                valid_host = [v for k, v in headers if k.lower() == b'host'] == [host]
                route = (scope['method'], scope['path'])
                marker = route == ('GET', '/__member_http_identity')
                static = assets.get(scope['path']) if scope['method'] in ('GET', 'HEAD') else None
                allowed = route in {('GET', '/api/member/session/context'),
                                    ('POST', '/api/member/session/login'), ('POST', '/api/member/session/logout'),
                                    ('POST', '/api/reports'), ('GET', '/api/member/record')}
                if not valid_host or marker or static is not None or not allowed or len(observations) >= 200:
                    if not valid_host:
                        status, body, content_type = 421, b'Invalid rehearsal host', b'text/plain'
                    elif len(observations) >= 200:
                        status, body, content_type = 429, b'Rehearsal request budget exhausted', b'text/plain'
                    elif static is not None:
                        status, (body, content_type) = 200, static
                    elif marker:
                        status, body, content_type = 200, json.dumps({'run_id': run_id}).encode(), b'application/json'
                    else:
                        status, body, content_type = 404, b'Rehearsal route unavailable', b'text/plain'
                    await send({'type': 'http.response.start', 'status': status,
                                'headers': [(b'content-type', content_type), *security_headers]})
                    await send({'type': 'http.response.body', 'body': b'' if scope['method'] == 'HEAD' else body})
                    return
                observation = {'method': route[0], 'path': route[1], 'status': None,
                               'cookie_present': any(k.lower() == b'cookie' for k, _ in headers)}
                observations.append(observation)
                parts = bytearray()
                async def witnessed_send(message):
                    if message['type'] == 'http.response.start':
                        observation['status'] = message['status']
                    elif message['type'] == 'http.response.body' and route[1] in ('/api/reports', '/api/member/session/context', '/api/member/record'):
                        body = message.get('body', b'')
                        if len(parts) + len(body) <= 65536:
                            parts.extend(body)
                        else:
                            observation['projection_overflow'] = True
                        if not message.get('more_body', False) and observation['status'] == 200 and not observation.get('projection_overflow'):
                            try:
                                payload = json.loads(parts)
                                if route[1] == '/api/reports':
                                    observation['receipt_id'] = str(payload['receipt_id'])
                                elif route[1] == '/api/member/record':
                                    kind = payload['kind']
                                    if kind not in ('reports', 'notices'):
                                        raise ValueError('Unknown record kind')
                                    prefix, key = ('report', 'report_id') if kind == 'reports' else ('notice', 'notice_id')
                                    observation['record_view'] = {
                                        'scope': {key: payload['scope'][key] for key in ('tenant_id', 'member_id', 'session_id')},
                                        'view_kind': kind,
                                        'object_refs': [prefix + ':' + item[key] for item in payload['items']],
                                        'pagination_cutoff': payload['pagination_cutoff'],
                                        'read_started_at': payload['read_started_at']}
                                else:
                                    member = payload.get('member')
                                    observation['context_member'] = None if member is None else {
                                        key: member.get(key) for key in ('tenant_id', 'member_id', 'session_id')}
                            except (ValueError, KeyError, TypeError, AttributeError):
                                observation['projection_unavailable'] = True
                    await send(message)
                await api.app(scope, receive, witnessed_send)

        config = uvicorn.Config(FixtureBoundary(), host='127.0.0.1', port=http_port,
                                loop='asyncio', http='h11', lifespan='off', access_log=False,
                                log_level='warning', limit_concurrency=8, timeout_keep_alive=2,
                                timeout_graceful_shutdown=5)
        server = uvicorn.Server(config)
        thread = threading.Thread(target=server.run, kwargs={'sockets': [listener]}, daemon=True)
        thread.start()
        ready_by = time.monotonic() + 10
        while not server.started:
            assert thread.is_alive() and time.monotonic() < ready_by, 'Owned HTTP listener did not start'
            time.sleep(.01)
        record['http_binding'] = f'127.0.0.1:{http_port}'
        browser_until = time.monotonic() + 480
        ready = {'run_id': run_id, 'url': f'http://127.0.0.1:{http_port}/',
                 'window_seconds': 480, 'ready_unix': time.time(),
                 'stop_file': str(output / 'STOP'), 'fictional_fixture': fixture,
                 'start': 'Unverified reporting in an isolated native browser context',
                 'limits': 'No TLS/cookie override, external calls, real data or AT qualification; inspect unchanged native behavior'}
        (output / 'ready.json').write_text(json.dumps(ready, indent=2) + '\n')
        print(json.dumps({'ready': True, 'url': ready['url'], 'run_id': run_id}), flush=True)
        while time.monotonic() < browser_until and not (output / 'STOP').exists():
            assert thread.is_alive(), 'Owned HTTP listener stopped unexpectedly'
            time.sleep(.1)
        record['stop_reason'] = 'root_stop_file' if (output / 'STOP').exists() else 'browser_window_elapsed'
        server.should_exit = True
        thread.join(10)
        assert not thread.is_alive(), 'Owned HTTP listener did not stop'
        record['observations'] = observations
        # Read only pseudonymous fixture references and the existing receipt
        # ownership witness after HTTP stops; never narrative, password or token.
        with psycopg.connect(expected_dsns['MEMBER_REPORT_ADMIN_DSN'], autocommit=True) as admin:
            admin.execute("SET statement_timeout='8s'")
            admin.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            rows = admin.execute("SELECT r.receipt_id,r.request_id,i.reporter_ref,i.verification_tier,"
                                 "i.provenance->>'report_session_scope' FROM spine.intake_receipts r "
                                 "JOIN spine.intake_receipt_input i ON i.tenant_id=r.tenant_id AND i.receipt_id=r.receipt_id "
                                 "WHERE r.tenant_id=%s", (tenant,)).fetchall()
            actual = {str(r[0]): {'request_id': str(r[1]), 'reporter_ref': r[2], 'tier': r[3], 'scope': r[4]} for r in rows}
            count = admin.execute('SELECT count(*) FROM spine.intake_receipts WHERE tenant_id=%s', (tenant,)).fetchone()[0]
            accepted = {o['receipt_id'] for o in observations if o.get('receipt_id') and o['status'] == 200}
            record['database'] = {'receipts': actual, 'receipt_count': count,
                                  'returned_receipts_present': accepted.issubset(actual),
                                  'unobserved_receipts': sorted(set(actual) - accepted)}
            assert len(actual) == count and accepted.issubset(actual), 'Returned receipts must exist in the owned fixture'
            # Match only bounded response metadata observed at the API boundary.
            # Cancellation may leave staged rows without an observed response;
            # report any surplus without attributing its cause or claiming a read.
            reads = [o['record_view'] for o in observations if o.get('record_view') and o['status'] == 200]
            fixture_members = {member['id'] for member in fixture['members'].values()}
            assert all(o['scope']['tenant_id'] == tenant and o['scope']['member_id'] in fixture_members for o in reads)
            expected = [{'_actor': {'type': 'human', 'ref': o['scope']['member_id']},
                         'scope': {'kind': 'member_record', 'member_ref': o['scope']['member_id']},
                         'view_kind': o['view_kind'], 'object_refs': o['object_refs'],
                         'pagination_cutoff': o['pagination_cutoff'], 'read_started_at': o['read_started_at']} for o in reads]
            audits = [row[0] for row in admin.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s "
                                                     "AND literal='access.member_view'", (tenant,)).fetchall()]
            canonical = lambda values: Counter(json.dumps(value, sort_keys=True, separators=(',', ':')) for value in values)
            observed, durable = canonical(expected), canonical(audits)
            missing, surplus = observed - durable, durable - observed
            successful_reads = sum(o['path'] == '/api/member/record' and o['status'] == 200 for o in observations)
            record['database']['record_access'] = {
                'http_successes': successful_reads, 'metadata_observed': len(reads),
                'metadata_unavailable': successful_reads - len(reads),
                'staged_rows': len(audits), 'unobserved_staged_rows': sum(surplus.values()),
                'observed_metadata_staged': not missing,
                'comparison': 'Exact actor, member scope, view kind, ordered object references and timestamps; staged, not sealed',
                'limit': 'Server-observed metadata is not browser receipt, rendering or comprehension; zero reads establish no journey',
                'notice_producer': 'Direct synthetic read fixtures only'}
            assert not missing, 'Every observed successful record view must have its durable access-staging row'
            assert successful_reads == len(reads), 'Successful record metadata must fit the bounded witness'
        record['successful'] = True  # Harness lifecycle only, never browser acceptance.
    except BaseException:
        record['run_error'] = traceback.format_exc()
    finally:
        if server is not None:
            server.should_exit = True
        if thread is not None:
            thread.join(10)
            record['http_thread_stopped'] = not thread.is_alive()
        else:
            record['http_thread_stopped'] = True
        if listener is not None:
            listener.close()
        record['web_copy_changes'] = [name for name, key in manifest['web'].items()
                                      if not unchanged(web / name, manifest['inputs'][key]['sha256'])]
        record['observations'] = observations
        record['successful'] = bool(record['successful'] and record['http_thread_stopped'] and not record['web_copy_changes'])
    runtime = {}
    for name, module in tuple(sys.modules.items()):
        filename = getattr(module, '__file__', None)
        if not filename:
            continue
        actual = Path(filename).resolve()
        if actual.is_relative_to(ROOT) and actual != Path(__file__).resolve():
            if name not in bindings or actual != bindings[name]:
                raise RuntimeError('Unbound loaded repository module: ' + name)
            runtime[name] = {'path': str(actual.relative_to(ROOT)), 'sha256': digest(actual)}
    record['loaded_modules'] = runtime
    (output / 'child-results.json').write_text(json.dumps(record, indent=2) + '\n')
    return 0 if record['successful'] else 1


def parent(args):
    manifest = inputs()
    manifest_hash = digest(MANIFEST)
    output = HERE / args.run
    output.mkdir(exist_ok=False)
    (output / "inputs.json").write_text(json.dumps(manifest, indent=2) + "\n")
    name = f"spine-member-native-pg-{args.worker}"
    label = "member-native-" + str(uuid4())
    port = 5501 + args.worker
    started = time.monotonic()
    deadline = started + 660
    may_own = False
    record = {"worker": args.worker, "container": name, "label": label, "image": IMAGE,
              "suite": args.suite, "successful": False,
              "schema": "135 exact inherited SQL inputs: historical130 + member SQL + fixture grants + insert-time witness + record read grants + audit fault fixture; not current migrations",
              "database_binding": "127.0.0.1:" + str(port), "public_http_listener": False,
              "loopback_http_listener": True}

    def docker(*command, data=None, timeout=30, cleanup=False, check=True):
        remaining = 30 if cleanup else deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Fixture exceeded its 660-second main-work budget")
        return subprocess.run(["docker", *command], input=data, text=True,
                              capture_output=True, check=check, timeout=min(timeout, remaining))

    def present(cleanup=False):
        return name in docker("ps", "-a", "--format", "{{.Names}}", cleanup=cleanup).stdout.splitlines()

    try:
        if present():
            raise RuntimeError("Assigned worker already exists; refusing to touch it")
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", port))
        if docker("image", "inspect", IMAGE, "--format", "{{.Id}}").stdout.strip() != IMAGE:
            raise RuntimeError("The exact approved image is not cached")
        may_own = True  # Cleanup still checks the unique label after an uncertain create.
        docker("run", "-d", "--pull=never", "--name", name,
               "--label", "libration.candidate=" + label, "--memory=1g", "--cpus=2",
               "--pids-limit=256", "-e", "POSTGRES_PASSWORD=test",
               "-p", f"127.0.0.1:{port}:5432", IMAGE)
        readiness = time.monotonic() + 30
        while time.monotonic() < readiness:
            ready = docker("exec", name, "pg_isready", "-h", "127.0.0.1", "-U", "postgres",
                           timeout=3, check=False)
            if ready.returncode == 0:
                break
            time.sleep(0.2)
        else:
            raise TimeoutError("Owned fictional PostgreSQL did not become ready")
        applied = []
        for key in manifest["sql_order"]:
            entry = manifest["inputs"][key]
            sql = (ROOT / entry["path"]).read_text()
            docker("exec", "-i", name, "psql", "-X", "-U", "postgres", "-v", "ON_ERROR_STOP=1", "-q",
                   data=sql, timeout=30)
            applied.append(key)
        record["applied_sql"] = applied
        admin = f"postgresql://postgres:test@127.0.0.1:{port}/postgres?connect_timeout=3"
        app = f"postgresql://member_report_candidate:test@127.0.0.1:{port}/postgres?connect_timeout=3"
        child_env = {"PATH": os.environ.get("PATH", ""), "LANG": "en_US.UTF-8",
                     "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1", "PYTHONUNBUFFERED": "1",
                     "MEMBER_REPORT_ADMIN_DSN": admin, "MEMBER_REPORT_APP_DSN": app,
                     "SPINE_DATABASE_URL": app, "SPINE_SESSION_SECRET": "fictional-session-key-only"}
        with (output / "child-terminal.txt").open("x") as stream:
            process = subprocess.Popen([sys.executable, str(Path(__file__)), "--child",
                                        "--worker", str(args.worker), "--run", args.run,
                                        "--suite", args.suite], cwd=HERE, env=child_env,
                                       stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
            # This exact child's new session owns any Node/Vite grandchildren.
            # A parent timeout must not strand them after Python is terminated.
            try:
                process.wait(timeout=min(600, max(0.1, deadline - time.monotonic())))
            finally:
                # Also dispose any helper left behind when a failed Node command
                # returns normally. No process listing or foreign group is used.
                for sig in (signal.SIGTERM, signal.SIGKILL):
                    try:
                        os.killpg(process.pid, sig)
                    except ProcessLookupError:
                        break
                    if sig == signal.SIGTERM:
                        try:
                            process.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            pass
                process.wait(timeout=5)
                record['child_reaped'] = process.returncode is not None
        record["child_exit_code"] = process.returncode
        if (output / "child-results.json").is_file():
            child_record = json.loads((output / "child-results.json").read_text())
            record['native_qualification_inferred'] = False
            record['rehearsal'] = {key: child_record.get(key) for key in
                                   ('stop_reason', 'http_thread_stopped', 'successful')}
            record["successful"] = process.returncode == 0 and child_record["successful"]
    except BaseException as exc:
        record["run_error"] = type(exc).__name__
        record["error_detail"] = str(exc)
    finally:
        drift = []
        record["input_changes"] = drift
        record["drift_check_complete"] = False
        try:
            for key, entry in manifest["inputs"].items():
                if not unchanged(ROOT / entry["path"], entry["sha256"]):
                    drift.append(key)
            if not unchanged(Path(__file__), manifest["harness_sha256"]):
                drift.append("run.py")
            if not unchanged(MANIFEST, manifest_hash):
                drift.append("runtime-sources.json")
            for key, entry in manifest['external_inputs'].items():
                if not unchanged(Path(entry['path']), entry['sha256']):
                    drift.append('external:' + key)
            record["drift_check_complete"] = True
        except BaseException as exc:
            record["drift_error"] = type(exc).__name__ + ": " + str(exc)
        finally:
            # Drift failure or the first TERM/INT during hashing cannot skip
            # labelled disposal or the final failure record.
            record["owned_worker_absent"] = not may_own
            try:
                if may_own:
                    if present(cleanup=True):
                        actual = docker("inspect", "--format", "{{index .Config.Labels \"libration.candidate\"}}",
                                        name, cleanup=True).stdout.strip()
                        if actual != label:
                            raise RuntimeError("Worker ownership changed; refusing removal")
                        docker("rm", "-f", "-v", name, cleanup=True)
                    record["owned_worker_absent"] = not present(cleanup=True)
            except BaseException as exc:
                record["cleanup_error"] = type(exc).__name__ + ": " + str(exc)
            finally:
                record["seconds"] = time.monotonic() - started
                record["successful"] = bool(record["successful"] and record["drift_check_complete"]
                                            and not drift and record["owned_worker_absent"])
                (output / "results.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({k: record[k] for k in ("successful", "suite", "seconds", "input_changes", "owned_worker_absent")}))
    return 0 if record["successful"] else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", type=int, required=True)
    parser.add_argument("--run", required=True)
    parser.add_argument("--suite", choices=("native",), required=True)
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not 4000 <= args.worker <= 5000 or not args.run.isascii() or not args.run.isalnum():
        raise SystemExit("A root-assigned worker and simple run name are required")
    if not args.child:
        # Make ordinary TERM/INT interruption enter the owned-parent cleanup.
        def interrupted(signum, frame):
            raise KeyboardInterrupt('Parent interrupted by signal ' + str(signum))
        signal.signal(signal.SIGTERM, interrupted)
        signal.signal(signal.SIGINT, interrupted)
    return child(args) if args.child else parent(args)


if __name__ == "__main__":
    raise SystemExit(main())
