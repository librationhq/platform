"""Pinned no-DB dependency and actual contracts/parsing preflight; no provider."""
import hashlib
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
PYTHON = Path('/private/tmp/libration-pipeline-runtime-wvhm0djd/venv/bin/python')
PYTHON_SHA = '30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e'
MANIFEST = HERE / 'RUNTIME.json'
OUTPUT = HERE / 'run01'
VERSIONS = {'annotated-types': '0.8.0', 'psycopg': '3.3.4',
            'psycopg-binary': '3.3.4', 'pydantic': '2.13.5',
            'pydantic_core': '2.46.5', 'typing_extensions': '4.16.0',
            'typing-inspection': '0.4.4'}
PLUGIN_ENVIRONMENT = {'PYDANTIC_DISABLE_PLUGINS': '__all__'}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def drift(items):
    changed = []
    for item in items:
        try:
            observed, error = digest(item['path']), None
        except OSError as exc:
            observed, error = None, type(exc).__name__
        if observed != item['sha256']:
            changed.append({'path': item['path'], 'expected_sha256': item['sha256'],
                            'observed_sha256': observed, 'read_error': error})
    return changed


def pinned_items(runner_sha, manifest_sha, bound=None):
    items = [{'path': str(Path(__file__).resolve()), 'sha256': runner_sha},
             {'path': str(MANIFEST), 'sha256': manifest_sha},
             {'path': str(PYTHON), 'sha256': PYTHON_SHA}]
    if bound is not None:
        items += bound['files'] + bound['wheels']
    return items


def load_manifest(runner_sha, manifest_sha):
    if drift(pinned_items(runner_sha, manifest_sha)):
        raise RuntimeError('Runner, manifest or interpreter binding mismatch.')
    snapshot = MANIFEST.read_bytes()
    if hashlib.sha256(snapshot).hexdigest() != manifest_sha:
        raise RuntimeError('Manifest snapshot binding mismatch.')
    bound = json.loads(snapshot)
    if (bound['python'] != {'path': str(PYTHON), 'sha256': PYTHON_SHA}
            or bound['required_versions'] != VERSIONS):
        raise RuntimeError('Runtime selection differs from the reviewed interface.')
    for key in ('stdlib', 'site_packages', 'required_native', 'required_pydantic_native'):
        if not Path(bound[key]).is_absolute():
            raise RuntimeError('Runtime locations must be explicit absolute paths.')
    files = bound['files']
    paths = [str(Path(item['path']).resolve()) for item in files]
    if (not files or len(paths) != len(set(paths))
            or str(Path(bound['required_native']).resolve()) not in paths
            or str(Path(bound['required_pydantic_native']).resolve()) not in paths
            or str(PYTHON.parent.parent / 'pyvenv.cfg') not in paths):
        raise RuntimeError('Runtime file closure is incomplete or duplicates an origin.')
    if bound['plugin_environment'] != PLUGIN_ENVIRONMENT:
        raise RuntimeError('Plugin discovery differs from the reviewed no-plugin scope.')
    for module in bound['modules'].values():
        if (not Path(module['path']).is_absolute()
                or str(Path(module['path']).resolve()) not in paths):
            raise RuntimeError('A selected local module is outside bound files.')
    if drift(pinned_items(runner_sha, manifest_sha, bound)):
        raise RuntimeError('A selected installed file or wheel changed.')
    return bound


def require_flags(cache):
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise RuntimeError('Use -I -S -B for this preflight.')
    if sys.pycache_prefix != str(cache) or cache.exists():
        raise RuntimeError('The selected cache prefix must be fresh and absent.')


def install_import_gate(bound, runner_sha):
    stdlib = Path(bound['stdlib']).resolve()
    site = Path(bound['site_packages']).resolve()
    expected = {Path(item['path']).resolve(): item['sha256'] for item in bound['files']}
    expected[Path(__file__).resolve()] = runner_sha
    observed_files = {}
    # No selected dependency supplies Pydantic plugins. Disable its optional
    # entry-point discovery before model construction, without replacing validation.
    os.environ.update(PLUGIN_ENVIRONMENT)

    def check(path):
        path = Path(path).resolve()
        if path.suffix in ('.pyc', '.pyo'):
            raise RuntimeError('Cached-bytecode imports are outside this preflight.')
        value = digest(path)
        if path in expected:
            if value != expected[path]:
                raise RuntimeError('A selected import origin changed before loading.')
        elif not (path.is_relative_to(stdlib)
                  and not path.is_relative_to(stdlib / 'site-packages')):
            raise RuntimeError('An import originated outside selected files and stdlib.')
        previous = observed_files.setdefault(str(path), value)
        if previous != value:
            raise RuntimeError('An observed import file changed during the preflight.')
        return str(path), value

    class SourceOnly(importlib.machinery.SourceFileLoader):
        def get_code(self, fullname):
            source = Path(self.path).read_bytes()
            path, observed = check(self.path)
            if hashlib.sha256(source).hexdigest() != observed:
                raise RuntimeError('Source changed while its import snapshot was read.')
            return compile(source, path, 'exec', dont_inherit=True)

    class Gate:
        @staticmethod
        def find_distributions(context=None):
            return importlib.machinery.PathFinder.find_distributions(context)

        @staticmethod
        def find_spec(fullname, path=None, target=None):
            selected = bound['modules'].get(fullname)
            if selected is not None:
                origin = selected['path']
                check(origin)
                return importlib.util.spec_from_file_location(
                    fullname, origin, loader=SourceOnly(fullname, origin),
                    submodule_search_locations=[] if selected['package'] else None)
            for finder in (importlib.machinery.BuiltinImporter,
                           importlib.machinery.FrozenImporter):
                spec = finder.find_spec(fullname, path, target)
                if spec is not None:
                    return spec
            spec = importlib.machinery.PathFinder.find_spec(fullname, path, target)
            if spec is None:
                return None
            if not spec.origin or spec.origin in ('built-in', 'frozen'):
                raise RuntimeError('Unbound namespace or unexpected file import.')
            check(spec.origin)
            if isinstance(spec.loader, importlib.machinery.SourceFileLoader):
                spec.loader = SourceOnly(fullname, spec.origin)
            elif not isinstance(spec.loader, importlib.machinery.ExtensionFileLoader):
                raise RuntimeError('Only verified source or native-extension imports are allowed.')
            return spec

    # No site startup, .pth execution, user packages, zip path or ambient search.
    sys.path[:] = [str(stdlib), str(stdlib / 'lib-dynload'), str(site)]
    sys.meta_path[:] = [Gate]
    check.observed_files = observed_files
    return check


def module_origins(check):
    result = {}
    for name, module in tuple(sys.modules.items()):
        file = getattr(module, '__file__', None)
        spec = getattr(module, '__spec__', None)
        item = {'origin': getattr(spec, 'origin', None)}
        if file is not None:
            item['file'], item['sha256'] = check(file)
        result[name] = item
    return result


def forbid_external_actions(event, args):
    if event in {'socket.connect', 'socket.bind', 'socket.getaddrinfo',
                 'subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.fork',
                 'os.forkpty', 'os.exec', 'pty.spawn'}:
        raise RuntimeError('Network and child-process actions are forbidden in this preflight.')
    if event == 'ctypes.dlopen' and args[0] is not None:
        raise RuntimeError('This preflight only enumerates already loaded native images.')


def native_images(bound):
    import ctypes
    process = ctypes.CDLL(None)
    count = process._dyld_image_count
    count.restype = ctypes.c_uint32
    name = process._dyld_get_image_name
    name.argtypes = [ctypes.c_uint32]
    name.restype = ctypes.c_char_p
    images = {Path(os.fsdecode(name(i))).resolve() for i in range(count())}
    site = Path(bound['site_packages']).resolve()
    required = Path(bound['required_native']).resolve()
    expected = {Path(item['path']).resolve(): item['sha256'] for item in bound['files']}
    selected = {path for path in images if path.is_relative_to(site)}
    if required not in selected:
        raise RuntimeError('The selected bundled libpq is not actually loaded.')
    if any('libpq' in path.name and path != required for path in images):
        raise RuntimeError('A different libpq image is loaded.')
    for path in selected:
        if path not in expected or digest(path) != expected[path]:
            raise RuntimeError('A packaged native image is unbound or changed.')
    return [{'path': str(path), 'sha256': digest(path)} for path in sorted(selected)]


def validate_contracts():
    """Exercise actual local schemas/parser with fixed fictional inputs, no SQL."""
    import pydantic
    import pydantic_core
    from pydantic.plugin._loader import get_plugins
    from packages.spine.understand import contracts, runs

    def require(condition, message):
        if not condition:
            raise RuntimeError(message)

    require(pydantic.__version__ == VERSIONS['pydantic']
            and pydantic_core.__version__ == VERSIONS['pydantic_core'],
            'Imported Pydantic/core versions differ from the selected metadata.')
    require(os.environ.get('PYDANTIC_DISABLE_PLUGINS') == '__all__'
            and not tuple(get_plugins()), 'Pydantic plugin discovery was not disabled.')
    require(runs.Abstained is contracts.Abstained
            and runs.CLAIM_TYPES is contracts.CLAIM_TYPES,
            'The actual parser and schemas do not share their type identities.')
    require(tuple(contracts.CLAIM_TYPES) == contracts.STEPS,
            'The selected contracts do not construct all eight claim types.')
    for model in (*contracts.CLAIM_TYPES.values(), contracts.Abstained):
        require(model.model_config.get('extra') == 'forbid'
                and model.model_config.get('frozen') is True,
                'The actual contract lost its extra-field or frozen configuration.')

    body = {'rationale': 'Fictional preflight input.', 'confidence': 0.75,
            'campus_relevant': True, 'emergency_like': False,
            'person_implicating': False}
    claim = runs.parse_response('u1', body)
    require(type(claim) is contracts.U1Relevance
            and claim.model_dump(mode='json') == dict(body, category_hint=None),
            'The actual parser did not preserve a valid fictional U1 claim.')
    try:
        claim.confidence = 0.1
    except pydantic.ValidationError as exc:
        require(any(error['type'] == 'frozen_instance' for error in exc.errors()),
                'Mutation failed for an unexpected reason.')
    else:
        raise RuntimeError('The selected Pydantic model accepted mutation.')
    require(claim.confidence == 0.75, 'Refused mutation changed the claim.')
    try:
        contracts.U1Relevance.model_validate('fictional invalid raw U1 output')
    except pydantic.ValidationError as exc:
        require(any(error['type'] == 'model_type' for error in exc.errors()),
                'Raw-input validation failed for an unexpected reason.')
    else:
        raise RuntimeError('Actual Pydantic accepted a raw string as a U1 model.')
    invalid = runs.parse_response('u1', 'fictional invalid raw U1 output')
    extra = runs.parse_response('u1', dict(body, unexpected='fictional'))
    for output in (invalid, extra):
        require(type(output) is contracts.Abstained and output.cause == 'invalid_output',
                'Actual parsing did not classify an off-contract answer.')
    declined = runs.parse_response('u1', {'abstained': True, 'cause': 'low_confidence'})
    forged = runs.parse_response('u1', {'abstained': True, 'cause': 'card_deadline'})
    require(type(declined) is contracts.Abstained and declined.cause == 'low_confidence'
            and type(forged) is contracts.Abstained and forged.cause == 'invalid_output',
            'Actual parser did not distinguish model decline from a runner cause.')
    struck = runs.parse_response('u7', {'rationale': 'Fictional preflight input.',
        'confidence': 0.75, 'issue_description': 'Fictional doorway is obstructed.',
        'responsible_team': 'Fictional team'})
    addressed = runs.parse_response('u8', {'rationale': 'Fictional preflight input.',
        'confidence': 0.75, 'suggested_recipient_groups': ['reader@example.edu']})
    require(type(struck) is contracts.Abstained and struck.cause == 'invalid_output'
            and type(addressed) is contracts.Abstained and addressed.cause == 'invalid_output'
            and addressed.failure_kind == 'recipient_list_in_a_claim',
            'The actual U7/U8 field validators did not refuse the selected inputs.')
    return {'claim_type_count': len(contracts.CLAIM_TYPES),
            'checks': ['valid_U1_round_trip', 'frozen_instance', 'real_ValidationError',
                       'invalid_raw_U1', 'extra_field_refused', 'model_decline',
                       'runner_cause_refused', 'U7_struck_field', 'U8_addressed_group'],
            'pydantic_core_version': pydantic_core.__version__,
            'no_plugins': True,
            'limits': 'Fixed source/runtime smoke checks, not model quality or complete contract qualification.'}


def child(runner_sha, manifest_sha):
    started = time.monotonic()
    evidence = {'passed': False, 'scope': 'No-DB selected dependency and authentic contracts/parsing preflight.'}
    bound, check = None, None
    try:
        require_flags(OUTPUT / 'child-pycache-absent')
        bound = load_manifest(runner_sha, manifest_sha)
        sys.addaudithook(forbid_external_actions)
        check = install_import_gate(bound, runner_sha)
        before = module_origins(check)
        import psycopg
        import psycopg.pq as pq
        import typing_extensions
        import importlib.metadata as metadata
        if (os.environ.get('PSYCOPG_IMPL') != 'binary' or pq.__impl__ != 'binary'
                or psycopg.__version__ != VERSIONS['psycopg']):
            raise RuntimeError('The selected binary psycopg implementation/version is not active.')
        versions = {}
        bound_paths = {Path(item['path']).resolve() for item in bound['files']}
        for distribution, version in VERSIONS.items():
            installed = metadata.distribution(distribution)
            meta = Path(installed._path) / 'METADATA'
            if meta.resolve() not in bound_paths:
                raise RuntimeError('Distribution metadata is outside the selected closure.')
            check(meta)
            versions[distribution] = installed.version
            if installed.version != version:
                raise RuntimeError('An installed distribution version differs from its pin.')
        libpq_version = pq.version()
        if type(libpq_version) is not int or libpq_version <= 0:
            raise RuntimeError('The actual libpq version is not readable.')
        validation = validate_contracts()
        images = native_images(bound)
        if bound['required_pydantic_native'] not in {item['path'] for item in images}:
            raise RuntimeError('The selected Pydantic-core native image is not loaded.')
        evidence.update(versions=versions, psycopg_implementation=pq.__impl__,
                        libpq_version=libpq_version, native_images=images,
                        validation=validation, plugin_environment=dict(PLUGIN_ENVIRONMENT))
        after = module_origins(check)
        evidence['module_origins'] = after
        evidence['startup_module_drift'] = [name for name in before if before[name] != after.get(name)]
        evidence['module_file_drift'] = drift([
            {'path': item['file'], 'sha256': item['sha256']}
            for item in after.values() if 'file' in item])
        if evidence['startup_module_drift'] or evidence['module_file_drift']:
            raise RuntimeError('Imported runtime files changed during the preflight.')
        evidence['passed'] = True
    except Exception as exc:
        evidence['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if check is not None and 'module_origins' not in evidence:
            try:
                evidence['module_origins'] = module_origins(check)
            except Exception as exc:
                evidence['module_origin_error'] = type(exc).__name__
        evidence['observed_runtime_files'] = check.observed_files if check is not None else {}
        evidence['runtime_file_drift'] = drift([
            {'path': path, 'sha256': value}
            for path, value in evidence['observed_runtime_files'].items()])
        evidence['input_drift'] = drift(pinned_items(runner_sha, manifest_sha, bound))
        evidence['cache_directory_created'] = (OUTPUT / 'child-pycache-absent').exists()
        evidence['passed'] = (evidence['passed'] and not evidence['input_drift']
                              and not evidence['runtime_file_drift']
                              and not evidence['cache_directory_created'])
        evidence['python'] = sys.version
        evidence['elapsed_seconds'] = time.monotonic() - started
        (OUTPUT / 'child-results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    return 0 if evidence['passed'] else 1


def parent(runner_sha, manifest_sha):
    started = time.monotonic()
    bound = None
    evidence = {'passed': False, 'child_spawned': False, 'child_reaped': False,
                'timed_out': False, 'returncode': None,
                'interrupted_by': [],
                'runner_sha256': runner_sha, 'manifest_sha256': manifest_sha,
                'interpreter_sha256': PYTHON_SHA}

    def remember_interruption(signum, frame):
        # Recording only: the existing 30-second child lifetime still bounds
        # completion/reaping, and natural child output remains intact.
        evidence['interrupted_by'].append(signal.Signals(signum).name)
        evidence['passed'] = False

    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, remember_interruption)
    OUTPUT.mkdir(exist_ok=False)
    with (OUTPUT / 'stdout.txt').open('x') as stdout, (OUTPUT / 'stderr.txt').open('x') as stderr:
        try:
            require_flags(HERE / 'parent-pycache-absent')
            bound = load_manifest(runner_sha, manifest_sha)
            runner = Path(__file__).resolve()
            source = runner.read_bytes()
            if hashlib.sha256(source).hexdigest() != runner_sha:
                raise RuntimeError('Reviewed runner snapshot changed.')
            bootstrap = (
                "import hashlib,sys; source=sys.stdin.buffer.read(); "
                "assert hashlib.sha256(source).hexdigest()==sys.argv[-3]; "
                "exec(compile(source," + repr(str(runner)) + ",'exec'),"
                "{'__name__':'__main__','__file__':" + repr(str(runner)) + "})")
            if evidence['interrupted_by']:
                raise RuntimeError('Preflight interrupted before child launch.')
            try:
                completed = subprocess.run([
                    str(PYTHON), '-I', '-S', '-B', '-X',
                    'pycache_prefix=' + str(OUTPUT / 'child-pycache-absent'),
                    '-c', bootstrap, '--child', '--runner-sha', runner_sha,
                    '--manifest-sha', manifest_sha], input=source, cwd=OUTPUT,
                    env={'PATH': '/usr/bin:/bin', 'PSYCOPG_IMPL': 'binary'},
                    stdout=stdout, stderr=stderr, timeout=30, check=False)
                evidence.update(returncode=completed.returncode, child_spawned=True, child_reaped=True)
            except subprocess.TimeoutExpired:
                # subprocess.run kills and reaps its own child before raising.
                evidence.update(timed_out=True, child_spawned=True, child_reaped=True)
            except OSError as exc:
                evidence.update(child_spawned=None, child_reaped=None,
                                spawn_error=type(exc).__name__)
        except Exception as exc:
            evidence['error'] = {'type': type(exc).__name__, 'message': str(exc)}
    evidence['input_drift'] = drift(pinned_items(runner_sha, manifest_sha, bound))
    for name in ('stdout.txt', 'stderr.txt', 'child-results.json'):
        path = OUTPUT / name
        try:
            evidence[name] = {'present': True, 'sha256': digest(path), 'read_error': None}
        except OSError as exc:
            evidence[name] = {'present': False if isinstance(exc, FileNotFoundError) else None,
                              'sha256': None, 'read_error': type(exc).__name__}
    try:
        child_result = json.loads((OUTPUT / 'child-results.json').read_text())
        if not isinstance(child_result, dict):
            raise ValueError('The child record must be an object.')
        evidence['child_passed'] = child_result.get('passed') is True
    except (OSError, ValueError) as exc:
        evidence['child_passed'] = False
        evidence['child_result_error'] = type(exc).__name__
    evidence['cache_directory_created'] = any(
        path.exists() for path in (HERE / 'parent-pycache-absent', OUTPUT / 'child-pycache-absent'))
    # Completion cutoff: the child is finished and observations are complete.
    # Signals received during serialization remain blocked through process exit,
    # so the persisted verdict cannot race the recording-only signal handler.
    signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM})
    evidence['finalization_signal_cutoff'] = True
    evidence['elapsed_seconds'] = time.monotonic() - started
    evidence['passed'] = (evidence['returncode'] == 0 and evidence['child_passed']
                          and not evidence['timed_out'] and not evidence['input_drift']
                          and not evidence['interrupted_by']
                          and not evidence['cache_directory_created']
                          and all(evidence[name]['read_error'] is None
                                  for name in ('stdout.txt', 'stderr.txt', 'child-results.json')))
    (OUTPUT / 'parent-results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps(evidence))
    return 0 if evidence['passed'] else 1


if __name__ == '__main__':
    args = sys.argv[1:]
    is_child = args[:1] == ['--child']
    if is_child:
        args = args[1:]
    if (len(args) != 4 or args[0] != '--runner-sha' or args[2] != '--manifest-sha'
            or any(len(value) != 64 or any(c not in '0123456789abcdef' for c in value)
                   for value in (args[1], args[3]))):
        raise SystemExit('Both externally pinned --runner-sha and --manifest-sha are required.')
    raise SystemExit((child if is_child else parent)(args[1], args[3]))
