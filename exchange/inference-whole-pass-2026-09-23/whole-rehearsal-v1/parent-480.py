def parent(runner_sha, prerequisite_sha):
    OUTPUT.mkdir(exist_ok=False)
    (OUTPUT / 'docker-config').mkdir()
    started, label = time.monotonic(), uuid.uuid4().hex
    deadline = started + 600
    name = 'libration-source-fence-' + label
    record = {'passed': False, 'container': name, 'owner_label': label,
        'image': IMAGE, 'interrupted_by': [], 'child_spawned': False, 'child_reaped': False,
        'runner_sha256': runner_sha, 'preflight_result_sha256': prerequisite_sha,
        'selection_sha256': SELECTION_SHA, 'runtime_sha256': RUNTIME_SHA,
        'applied_sql': [], 'commands': []}
    helper, selection, items, may_own, cid = None, None, [], False, None

    def interrupted(signum, frame):
        record['interrupted_by'].append(signal.Signals(signum).name)

    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, interrupted)

    def docker(*args, data=None, cleanup=False, check=True, timeout=30):
        if record['interrupted_by'] and not cleanup:
            raise InterruptedError('Owned parent interrupted.')
        remaining = 20 if cleanup else deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError('Parent main-work deadline exceeded.')
        snapshot(DOCKER, DOCKER_SHA)
        command = [DOCKER, '--host', DOCKER_HOST, *args]
        try:
            result = subprocess.run(command, input=data, capture_output=True,
                timeout=min(timeout, remaining), check=False, cwd=OUTPUT,
                env={'PATH': '/usr/bin:/bin', 'DOCKER_CONFIG': str(OUTPUT / 'docker-config')})
        except subprocess.TimeoutExpired:
            record['commands'].append({'arguments': list(args), 'timed_out': True})
            raise
        entry = {'arguments': list(args), 'returncode': result.returncode,
            'stdout': result.stdout.decode(errors='replace'), 'stderr': result.stderr.decode(errors='replace')}
        record['commands'].append(entry)
        if check and result.returncode:
            raise RuntimeError('Docker command failed: ' + ' '.join(args) + '\n' + entry['stderr'])
        if record['interrupted_by'] and not cleanup:
            raise InterruptedError('Owned parent interrupted.')
        return result

    def owned_info(cleanup=False):
        listing = docker('ps', '-a', '--filter', 'name=^/' + name + '$', '--format', '{{.ID}}', cleanup=cleanup).stdout.splitlines()
        if not listing:
            return None
        if len(listing) != 1:
            raise RuntimeError('Container identity is ambiguous.')
        info = json.loads(docker('inspect', name, cleanup=cleanup).stdout)[0]
        if (info['Name'] != '/' + name or info['Config']['Labels'].get('libration.source-fence.owner') != label
                or info['Image'] != IMAGE or (cid is not None and info['Id'] != cid)):
            raise RuntimeError('Container ownership changed; refusing to use or remove it.')
        return info

    try:
        helper, runtime, selection, items = bindings(runner_sha, prerequisite_sha)
        helper.require_flags(HERE / 'parent-pycache-absent')
        record['scope'] = selection['scope']
        record['selected_imports'] = selection['imports']
        if Path(sys.executable).absolute() != PYTHON:
            raise RuntimeError('Use the selected interpreter path.')
        if docker('ps', '-a', '--filter', 'name=^/' + name + '$', '--format', '{{.ID}}').stdout.strip():
            raise RuntimeError('Selected container name already exists.')
        image = json.loads(docker('image', 'inspect', IMAGE).stdout)[0]
        if image['Id'] != IMAGE or image['Architecture'] != 'arm64' or image['Os'] != 'linux':
            raise RuntimeError('Exact cached image/platform mismatch; no pull is permitted.')
        may_own = True
        result = docker('run', '-d', '--pull=never', '--name', name,
            '--label', 'libration.source-fence.owner=' + label, '--memory=1g', '--cpus=2', '--pids-limit=256',
            '-e', 'POSTGRES_PASSWORD=test', '-p', f"127.0.0.1:{selection['port']}:5432", IMAGE)
        cid = result.stdout.decode().strip()
        info = owned_info()
        ports = info['NetworkSettings']['Ports']['5432/tcp']
        if len(ports) != 1 or ports[0]['HostIp'] != '127.0.0.1':
            raise RuntimeError('Only one explicit loopback PostgreSQL binding is permitted.')
        port = int(ports[0]['HostPort'])
        if port != selection['port']:
            raise RuntimeError('Published PostgreSQL port differs from the frozen tests.')
        record.update(container_id=cid, database_binding=f'127.0.0.1:{port}')
        ready_by = min(deadline, time.monotonic() + 30)
        while time.monotonic() < ready_by:
            if docker('exec', cid, 'pg_isready', '-h', '127.0.0.1', '-U', 'postgres', check=False, timeout=3).returncode == 0:
                break
            time.sleep(.2)
        else:
            raise TimeoutError('Owned database did not become ready.')
        for item in selection['sql']:
            data = snapshot(item['path'], item['sha256'])
            docker('exec', '-i', cid, 'psql', '-X', '-U', 'postgres', '-d', 'postgres', '-v', 'ON_ERROR_STOP=1', '-q', data=data)
            record['applied_sql'].append(item)
        source = snapshot(__file__, runner_sha)
        bootstrap = ("import hashlib,sys; source=sys.stdin.buffer.read(); "
            "assert hashlib.sha256(source).hexdigest()==sys.argv[-3]; "
            "exec(compile(source," + repr(str(Path(__file__).resolve())) + ",'exec'),"
            "{'__name__':'__main__','__file__':" + repr(str(Path(__file__).resolve())) + "})")
        with (OUTPUT / 'child-terminal.txt').open('xb') as stream:
            process = subprocess.Popen([str(PYTHON), '-I', '-S', '-B', '-X',
                'pycache_prefix=' + str(OUTPUT / 'child-pycache-absent'), '-c', bootstrap,
                '--child', str(port), '--runner-sha', runner_sha, '--preflight-result-sha', prerequisite_sha],
                stdin=subprocess.PIPE, stdout=stream, stderr=subprocess.STDOUT, cwd=OUTPUT,
                env={'PATH': '/usr/bin:/bin', 'PSYCOPG_IMPL': 'binary', 'TZ': 'UTC'}, start_new_session=True)
            record['child_spawned'] = True
            try:
                child_deadline = min(deadline, time.monotonic() + 480)
                pending = source
                while True:
                    if record['interrupted_by']:
                        raise InterruptedError('Owned parent interrupted.')
                    remaining = child_deadline - time.monotonic()
                    if remaining <= 0:
                        raise TimeoutError('Test child exceeded its deadline.')
                    try:
                        process.communicate(input=pending, timeout=min(.25, remaining))
                        break
                    except subprocess.TimeoutExpired:
                        pending = None
            finally:
                if process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                    try:
                        process.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                process.wait(timeout=5)
                record.update(child_reaped=process.returncode is not None, child_exit_code=process.returncode)
        result = json.loads((OUTPUT / 'child-results.json').read_text())
        record['passed'] = process.returncode == 0 and result.get('passed') is True
    except BaseException as exc:
        record['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        record['input_drift'] = helper.drift(items) if helper is not None else ['Bindings incomplete.']
        try:
            if may_own:
                info = owned_info(cleanup=True)
                if info is not None:
                    docker('rm', '-f', '-v', info['Id'], cleanup=True)
                record['owned_container_absent'] = owned_info(cleanup=True) is None
            else:
                record['owned_container_absent'] = True
        except BaseException as exc:
            record['owned_container_absent'] = False
            record['cleanup_error'] = {'type': type(exc).__name__, 'message': str(exc)}
        record['output_hashes'] = {}
        for name in ('child-terminal.txt', 'tests.txt', 'child-results.json'):
            try:
                record['output_hashes'][name] = hashlib.sha256((OUTPUT / name).read_bytes()).hexdigest()
            except OSError:
                record['output_hashes'][name] = None
        record['cache_created'] = any(p.exists() for p in (HERE / 'parent-pycache-absent', OUTPUT / 'child-pycache-absent'))
        signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM})
        record['finalization_signal_cutoff'] = True
        record['elapsed_seconds'] = time.monotonic() - started
        record['passed'] = bool(record['passed'] and not record['input_drift'] and not record['interrupted_by']
            and not record['cache_created'] and record['child_reaped'] and record['owned_container_absent']
            and selection is not None and len(record['applied_sql']) == selection['expected_sql_count']
            and all(record['output_hashes'].values()))
        (OUTPUT / 'parent-results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({key: record.get(key) for key in ('passed', 'error', 'child_exit_code',
        'child_reaped', 'owned_container_absent', 'input_drift', 'elapsed_seconds')}))
    return 0 if record['passed'] else 1
