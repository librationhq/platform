"""Root-reviewed-only focus-candidate02/member-binding HTTP witness on fictional data.

No helper import, migration discovery, image pull, volume mount or live service.
The parent controls PostgreSQL and cleanup; a bounded child imports only named
repository modules and runs three actual client/jsdom-to-HTTP regressions.
"""
import argparse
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
MANIFEST = HERE / "focus-v3-runtime-sources.json"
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
            if fullname == "packages" or fullname.startswith("packages."):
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

    run_id, tenant = str(uuid4()), str(uuid4())
    fixture = {"tenant": tenant, "password": "fictional-member-password", "members": {
        "alpha": {"handle": "fictional-alpha", "id": str(uuid4())},
        "beta": {"handle": "fictional-beta", "id": str(uuid4())},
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

    class FixtureBoundary:
        """No admin endpoint or other app route is reachable on this listener."""
        async def __call__(self, scope, receive, send):
            if scope['type'] != 'http':
                raise RuntimeError('Only test HTTP is supported')
            route = (scope['method'], scope['path'])
            marker = route == ('GET', '/__member_http_identity')
            allowed = route in {
                ('GET', '/api/member/session/context'),
                ('POST', '/api/member/session/login'), ('POST', '/api/member/session/logout'),
                ('POST', '/api/reports'),
            }
            if marker or not allowed:
                body = json.dumps({'run_id': run_id} if marker else {'detail': 'Fixture route unavailable'}).encode()
                await send({'type': 'http.response.start', 'status': 200 if marker else 404,
                            'headers': [(b'content-type', b'application/json'), (b'cache-control', b'no-store')]})
                await send({'type': 'http.response.body', 'body': body})
                return
            await api.app(scope, receive, send)

    server = thread = listener = None
    record = {"successful": False, "tests_run": 0, "failures": 0, "errors": 0, "skipped": 0,
              "transport": "jsdom UI -> explicit synthetic Node cookie bridge -> actual loopback HTTP -> PostgreSQL",
              "native_browser_cookie_enforcement": False, "run_id": run_id, "tenant_id": tenant,
              "processes": {}, "python": sys.version}
    try:
        with psycopg.connect(expected_dsns["MEMBER_REPORT_APP_DSN"], autocommit=True) as app_conn:
            role = app_conn.execute("SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user").fetchone()
            assert role == ('member_report_candidate', False, False), "Application role must not bypass RLS"
            record["application_role"] = {"name": role[0], "superuser": role[1], "bypassrls": role[2]}
        with psycopg.connect(expected_dsns["MEMBER_REPORT_ADMIN_DSN"], autocommit=True) as admin:
            admin.execute("SET statement_timeout='8s'")
            admin.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                          "VALUES(%s,%s,'Fictional member HTTP campus',true)", (tenant, 'member-http-' + tenant))
            for label, member in fixture['members'].items():
                admin.execute("INSERT INTO spine.members(tenant_id,member_id,identity_namespace,subject,handle,"
                              "display_name,password_hash) VALUES(%s,%s,'synthetic-local',%s,%s,%s,crypt(%s,gen_salt('bf')))",
                              (tenant, member['id'], member['id'], member['handle'], 'Fictional ' + label.title(), fixture['password']))
        listener = socket.socket()
        listener.bind(('127.0.0.1', 0))
        listener.listen(16)
        http_port = listener.getsockname()[1]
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
        temporary = output / 'tmp'
        temporary.mkdir()
        # JS receives only fictional public fixture identities/password and the
        # run marker. No DSN, signing secret, provider setting or bearer is exported.
        node_env = {'PATH': str(NODE.parent) + os.pathsep + os.environ.get('PATH', ''),
                    'LANG': 'en_US.UTF-8', 'NODE_ENV': 'test', 'NO_COLOR': '1',
                    'TMPDIR': str(temporary), 'NODE_COMPILE_CACHE': str(output / 'node-compile-cache'),
                    'LIBRATION_MEMBER_HTTP_ORIGIN': f'http://127.0.0.1:{http_port}/',
                    'LIBRATION_MEMBER_HTTP_RUN_ID': run_id,
                    'LIBRATION_MEMBER_HTTP_FIXTURE': json.dumps(fixture)}
        commands = (
            ('types', [str(NODE), str(DEPENDENCIES / 'typescript/bin/tsc'), '--project', str(web / 'tsconfig.json')]),
            ('tests', [str(NODE), str(DEPENDENCIES / 'vitest/vitest.mjs'), 'run', '--configLoader', 'runner',
                       '--config', str(web / 'vitest.config.mts'), '--root', str(web),
                       '--reporter=verbose', '--reporter=json', '--outputFile=' + str(output / 'vitest.json')]),
        )
        for name, command in commands:
            before = time.monotonic()
            with (output / (name + '.log')).open('x') as log:
                process = subprocess.run(command, cwd=web, env=node_env, stdout=log,
                                         stderr=subprocess.STDOUT, timeout=50 if name == 'tests' else 25)
            record['processes'][name] = {'exit_code': process.returncode, 'seconds': time.monotonic() - before}
            if name == 'tests' and (output / 'vitest.json').is_file():
                vitest = json.loads((output / 'vitest.json').read_text())
                record.update(tests_run=vitest['numTotalTests'], failures=vitest['numFailedTests'],
                              skipped=vitest['numPendingTests'] + vitest['numTodoTests'])
            assert process.returncode == 0, name + ' failed; inspect preserved log'
        assert record['tests_run'] == 3 and record['failures'] == record['skipped'] == 0, 'All three scenarios must run'
        observations = [json.loads(line.split('MEMBER_HTTP_OBSERVATION ', 1)[1])
                        for line in (output / 'tests.log').read_text().splitlines()
                        if 'MEMBER_HTTP_OBSERVATION ' in line]
        assert all(o['run_id'] == run_id for o in observations)
        record['observations'] = observations
        reports = [o for o in observations if o['kind'] == 'report']
        accepted = [o for o in reports if o['status'] == 200]
        assert len(reports) == 8 and len(accepted) == 4
        assert sorted(o['status'] for o in reports) == [200, 200, 200, 200, 401, 409, 409, 409]
        assert all(o['reporter_ref'] is None for o in reports)
        logins = [o['identity'] for o in observations if o['kind'] == 'login']
        logout = [o for o in observations if o['kind'] == 'logout']
        assert len(logins) == 4 and len(logout) == 1
        scope_principals = {o['tenant_id'] + '/' + o['session_id']: o['member_id'] for o in logins}
        with psycopg.connect(expected_dsns['MEMBER_REPORT_ADMIN_DSN'], autocommit=True) as admin:
            admin.execute("SET statement_timeout='8s'")
            admin.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            rows = admin.execute("SELECT r.receipt_id,r.request_id,i.reporter_ref,i.verification_tier,i.provenance "
                                 "FROM spine.intake_receipts r JOIN spine.intake_receipt_input i "
                                 "ON i.tenant_id=r.tenant_id AND i.receipt_id=r.receipt_id WHERE r.tenant_id=%s", (tenant,)).fetchall()
            actual = {str(r[0]): {'request_id': str(r[1]), 'reporter_ref': r[2], 'tier': r[3], 'provenance': r[4]} for r in rows}
            count = admin.execute("SELECT count(*) FROM spine.intake_receipts WHERE tenant_id=%s", (tenant,)).fetchone()[0]
            assert len(actual) == count == 4, 'Refused attempts must create no extra receipt'
            assert set(actual) == {o['receipt_id'] for o in accepted}
            for o in accepted:
                stored = actual[o['receipt_id']]
                expected_member = scope_principals.get(o['scope'])
                assert stored['request_id'] == o['request_id']
                assert stored['reporter_ref'] == expected_member
                assert stored['tier'] == ('authenticated_member' if expected_member else 'unverified')
                assert stored['provenance']['report_session_scope'] == o['scope']
                assert o['cookie_present'] == (expected_member is not None)
                if expected_member is None:
                    assert o['scope'] == tenant + '/unverified' and o['label'] == 'unverified'
            sessions = admin.execute("SELECT session_id,member_id,revoked_at IS NOT NULL FROM spine.member_sessions "
                                     "WHERE tenant_id=%s", (tenant,)).fetchall()
            actual_sessions = {str(s[0]): {'member_id': str(s[1]), 'revoked': s[2]} for s in sessions}
            assert set(actual_sessions) == {o['session_id'] for o in logins}
            for identity in logins:
                assert actual_sessions[identity['session_id']]['member_id'] == identity['member_id']
            assert actual_sessions[logout[0]['session_id']]['revoked'] is True, 'Logout must commit durable revocation'
            assert sum(s['revoked'] for s in actual_sessions.values()) == 1
            record['database'] = {'receipts': actual, 'receipt_count': count, 'sessions': actual_sessions}
        record['successful'] = True
    except BaseException:
        record['errors'] += 1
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
        record['successful'] = bool(record['successful'] and record['http_thread_stopped'] and not record['web_copy_changes'])
    runtime = {}
    for name, module in tuple(sys.modules.items()):
        filename = getattr(module, "__file__", None)
        if not filename:
            continue
        actual = Path(filename).resolve()
        if actual.is_relative_to(ROOT) and actual != Path(__file__).resolve():
            if name not in bindings or actual != bindings[name]:
                raise RuntimeError("Unbound loaded repository module: " + name)
            runtime[name] = {"path": str(actual.relative_to(ROOT)), "sha256": digest(actual)}
    record['loaded_modules'] = runtime
    (output / "child-results.json").write_text(json.dumps(record, indent=2) + "\n")
    return 0 if record["successful"] else 1


def parent(args):
    manifest = inputs()
    manifest_hash = digest(MANIFEST)
    output = HERE / args.run
    output.mkdir(exist_ok=False)
    (output / "inputs.json").write_text(json.dumps(manifest, indent=2) + "\n")
    name = f"spine-member-http-pg-{args.worker}"
    label = "member-http-" + str(uuid4())
    port = 5501 + args.worker
    started = time.monotonic()
    deadline = started + 210
    may_own = False
    record = {"worker": args.worker, "container": name, "label": label, "image": IMAGE,
              "suite": args.suite, "successful": False,
              "schema": "Historical130 source fixture + member prospective SQL + fixture grants + insert-time test witness; not current migrations",
              "database_binding": "127.0.0.1:" + str(port), "public_http_listener": False,
              "loopback_http_listener": True}

    def docker(*command, data=None, timeout=30, cleanup=False, check=True):
        remaining = 30 if cleanup else deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Fixture exceeded its 210-second wall budget")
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
                process.wait(timeout=min(110, max(0.1, deadline - time.monotonic())))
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
            record["tests"] = {k: child_record[k] for k in
                               ("tests_run", "failures", "errors", "skipped", "successful")}
            record["successful"] = process.returncode == 0 and child_record["successful"]
    except BaseException as exc:
        record["run_error"] = type(exc).__name__
        record["error_detail"] = str(exc)
    finally:
        drift = [key for key, entry in manifest["inputs"].items()
                 if not unchanged(ROOT / entry["path"], entry["sha256"])]
        if not unchanged(Path(__file__), manifest["harness_sha256"]):
            drift.append("run.py")
        if not unchanged(MANIFEST, manifest_hash):
            drift.append("focus-v3-runtime-sources.json")
        for key, entry in manifest['external_inputs'].items():
            if not unchanged(Path(entry['path']), entry['sha256']):
                drift.append('external:' + key)
        record["input_changes"] = drift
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
        record["seconds"] = time.monotonic() - started
        record["successful"] = bool(record["successful"] and not drift and record["owned_worker_absent"])
        (output / "results.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({k: record[k] for k in ("successful", "suite", "seconds", "input_changes", "owned_worker_absent")}))
    return 0 if record["successful"] else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", type=int, required=True)
    parser.add_argument("--run", required=True)
    parser.add_argument("--suite", choices=("http",), required=True)
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not 4000 <= args.worker <= 5000 or not args.run.isascii() or not args.run.isalnum():
        raise SystemExit("A root-assigned worker and simple run name are required")
    return child(args) if args.child else parent(args)


if __name__ == "__main__":
    raise SystemExit(main())
