"""Resolve and build one guest image on the protected hosted ARM64 builder."""

import argparse
import ast
import base64
from email.parser import Parser
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import urlsplit

import recipe
from artifact_metadata import REPOSITORY, WORKFLOW
from database_image import SYS_PATH_INSERT_DUMP, database_ref, image_assignment, module_bindings
from recipe import GIT_ENV, checked, digest, git, sha, write_json


SELECTION = 'road/runner/guest-image/selection.json'
KEYS = {'debian': 'https://ftp-master.debian.org/keys/archive-key-13.asc',
        'docker': 'https://download.docker.com/linux/debian/gpg'}
IMAGES = {'python': 'docker.io/library/python', 'node': 'docker.io/library/node',
          'postgres': 'docker.io/pgvector/pgvector'}
TOOLS = (*recipe.TOOLS, 'apt-get', 'apt-cache', 'dpkg-deb',
         'curl', 'gpg', 'node', 'npm', 'skopeo', 'tar', 'newuidmap', 'newgidmap')
NATIVE_PACKAGES = {'mmdebstrap': ('1.5.7-3', 'all'), 'umoci': ('0.4.7+ds-4', 'arm64')}
DB_FILES = ('packages/spine/tests/db_util.py', 'db/apply_harness.py')
PACKAGE_FIELDS = {'workload_revision', 'dependency_revision', 'wheel_lock_revision',
                  'apt_snapshot', 'debian_key_fingerprint', 'docker_key_fingerprint', 'docker_ce_version',
                  'containerd_version'}
OCI = 'application/vnd.oci.image.'
DOCKER = 'application/vnd.docker.'
BLOBS = {OCI + 'config.v1+json': OCI + 'config.v1+json',
         DOCKER + 'container.image.v1+json': OCI + 'config.v1+json',
         OCI + 'layer.v1.tar+gzip': OCI + 'layer.v1.tar+gzip',
         OCI + 'layer.v1.tar+zstd': OCI + 'layer.v1.tar+zstd',
         OCI + 'layer.v1.tar': OCI + 'layer.v1.tar',
         DOCKER + 'image.rootfs.diff.tar.gzip': OCI + 'layer.v1.tar+gzip'}


def run(*args, env, **kwargs):
    return subprocess.run(args, check=True, env=env, **kwargs)


def hosted(revision, env):
    expected = {'GITHUB_ACTIONS': 'true', 'RUNNER_ENVIRONMENT': 'github-hosted', 'RUNNER_ARCH': 'ARM64',
                'GITHUB_REPOSITORY': REPOSITORY, 'GITHUB_REF': 'refs/heads/main', 'GITHUB_SHA': revision,
                'GITHUB_EVENT_NAME': 'push', 'GITHUB_REF_PROTECTED': 'true', 'PLATFORM_BUILDER_PRIVATE': 'true',
                'GITHUB_WORKFLOW_REF': REPOSITORY + '/' + WORKFLOW + '@refs/heads/main'}
    checked(all(env.get(key) == value for key, value in expected.items()) and
            all(re.fullmatch(r'[1-9][0-9]*', env.get(key, '')) for key in ('GITHUB_RUN_ID', 'GITHUB_RUN_ATTEMPT')),
            'protected platform main on a GitHub-hosted runner is required')
    return {'run': env['GITHUB_RUN_ID'], 'attempt': env['GITHUB_RUN_ATTEMPT'], 'revision': revision, 'workflow': WORKFLOW}


def require_ancestor(repo, ref, head):
    try:
        git(repo, 'merge-base', '--is-ancestor', ref, head)
    except subprocess.CalledProcessError as error:
        raise ValueError('selected source is outside protected main ancestry') from error


def read_selection(repo, revision):
    recipe.require_clean_builder(repo)
    raw = git(repo, 'show', f'{revision}:{SELECTION}')
    plan = json.loads(raw)
    checked(recipe.set_keys(plan, PACKAGE_FIELDS), 'invalid protected image selection')
    for key in ('workload_revision', 'dependency_revision', 'wheel_lock_revision'):
        checked(re.fullmatch(recipe.COMMIT, plan[key]), 'expected full protected source commit')
        require_ancestor(repo, plan[key], revision)
    checked(re.fullmatch(r'[0-9]{8}T[0-9]{6}Z', plan['apt_snapshot']), 'expected exact Debian snapshot')
    checked(all(re.fullmatch(r'[0-9A-F]{40}', plan[name + '_key_fingerprint']) for name in KEYS),
            'expected approved full APT primary key fingerprints')
    checked(all(re.fullmatch(r'[0-9a-zA-Z.:+~_-]+', plan[key]) for key in ('docker_ce_version', 'containerd_version')),
            'expected exact Debian package versions')
    version = re.match(r'^(?:\d+:)?(\d+)\.(\d+)\.\d+', plan['docker_ce_version'])
    checked(version and tuple(map(int, version.groups())) >= (29, 5), 'rootless engine requires Docker 29.5+')
    return plan, digest(raw)[7:]


def prefetch_files(repo, plan, env=GIT_ENV):
    sources = {'workload_revision': recipe.RUNTIME_FILES, 'dependency_revision': (*recipe.DEPENDENCIES.values(), *DB_FILES),
               'wheel_lock_revision': ('road/requirements.txt', 'Dockerfile', *DB_FILES)}
    for key, paths in sources.items():
        for path in paths:
            git(repo, 'show', f'{plan[key]}:{path}', env=env)


def prefetch(repo):
    revision = git(repo, 'rev-parse', 'HEAD').decode().strip()
    hosted(revision, os.environ)
    plan, _ = read_selection(repo, revision)
    origin = git(repo, 'remote', 'get-url', 'origin').decode().strip()
    checked(origin in {'https://github.com/' + REPOSITORY, 'https://github.com/' + REPOSITORY + '.git'},
            'protected prefetch requires the platform GitHub origin')
    access = os.environ.pop('PLATFORM_BUILDER_GIT_ACCESS', '')
    checked(access, 'prefetch requires the protected checkout step credential')
    header = base64.b64encode(('x-access-token:' + access).encode()).decode()
    env = {**GIT_ENV, 'GIT_NO_LAZY_FETCH': '0', 'GIT_CONFIG_COUNT': '2',
           'GIT_CONFIG_KEY_0': 'http.https://github.com/.extraheader', 'GIT_CONFIG_VALUE_0': 'AUTHORIZATION: basic ' + header,
           'GIT_CONFIG_KEY_1': 'http.followRedirects', 'GIT_CONFIG_VALUE_1': 'false'}
    prefetch_files(repo, plan, env)


def oracle_ref(contents, shared):
    node, tree = image_assignment(
        contents,
        allow_sys_path_insert=True,
        allow_caller_frame=False,
        allow_oracle_call=True,
        allow_main_guard=True,
    )
    sys_path_index = next(
        (i for i, stmt in enumerate(tree.body)
         if isinstance(stmt, ast.Expr) and ast.dump(stmt.value) == SYS_PATH_INSERT_DUMP),
        None,
    )
    is_literal = isinstance(node, ast.Constant) and isinstance(node.value, str)
    if is_literal and sys_path_index is None:
        return node.value
    assign_index = next(
        i for i, stmt in enumerate(tree.body)
        if (isinstance(stmt, ast.Assign) and stmt.value is node) or
           (isinstance(stmt, ast.AnnAssign) and stmt.value is node)
    )
    import_index = None
    if not is_literal:
        call = ast.parse('test_database_image(ROOT.parent)', mode='eval').body
        checked(ast.dump(node) == ast.dump(call),
                'expected the oracle to use the shared database reference reader')
        helper_bindings, helper_global = module_bindings(tree, 'test_database_image')
        checked(len(helper_bindings) == 1 and not helper_global,
                'expected one unshadowed shared database reference reader import')
        alias, = helper_bindings
        import_index = next(
            (i for i, stmt in enumerate(tree.body)
             if isinstance(stmt, ast.ImportFrom) and stmt.level == 0 and stmt.module == 'road.suite' and
             alias in stmt.names and alias.name == 'image' and alias.asname == 'test_database_image'),
            None,
        )
        checked(import_index is not None and import_index < assign_index,
                'expected the oracle to use the shared database reference reader')
    root_bindings, root_global = module_bindings(tree, 'ROOT')
    checked(not root_global and len(root_bindings) <= 1, 'unexpected ROOT rebinding in oracle')
    root_index = None
    if root_bindings:
        checked(module_bindings(tree, '__file__') == ([], False), 'unexpected __file__ rebinding in oracle')
        root_target, = root_bindings
        qualified_root = ast.dump(ast.parse('pathlib.Path(__file__).resolve().parent', mode='eval').body)
        direct_root = ast.dump(ast.parse('Path(__file__).resolve().parent', mode='eval').body)
        root_match = next(
            ((i, ast.dump(stmt.value)) for i, stmt in enumerate(tree.body)
             if ((isinstance(stmt, ast.Assign) and stmt.targets == [root_target]) or
                 (isinstance(stmt, ast.AnnAssign) and stmt.target is root_target and stmt.value is not None))
             and ast.dump(stmt.value) in {qualified_root, direct_root}),
            None,
        )
        checked(root_match is not None and (is_literal or root_match[0] < assign_index),
                'expected ROOT to be bound to the oracle file parent before IMAGE')
        root_index, root_expr = root_match
        if root_expr == qualified_root:
            mod_bindings, mod_global = module_bindings(tree, 'pathlib')
            checked(len(mod_bindings) == 1 and not mod_global, 'unexpected pathlib rebinding in oracle')
            mod_alias, = mod_bindings
            mod_index = next(
                (i for i, stmt in enumerate(tree.body)
                 if isinstance(stmt, ast.Import) and mod_alias in stmt.names and
                 mod_alias.name == 'pathlib' and mod_alias.asname is None),
                None,
            )
            checked(mod_index is not None and mod_index < root_index,
                    'expected unshadowed import pathlib before ROOT')
        else:
            path_bindings, path_global = module_bindings(tree, 'Path')
            checked(len(path_bindings) == 1 and not path_global, 'unexpected Path rebinding in oracle')
            path_alias, = path_bindings
            path_index = next(
                (i for i, stmt in enumerate(tree.body)
                 if isinstance(stmt, ast.ImportFrom) and stmt.level == 0 and stmt.module == 'pathlib' and
                 path_alias in stmt.names and path_alias.name == 'Path' and path_alias.asname is None),
                None,
            )
            checked(path_index is not None and path_index < root_index,
                    'expected unshadowed from pathlib import Path before ROOT')
    if sys_path_index is not None:
        checked(root_index is not None and root_index < sys_path_index and
                (import_index is None or sys_path_index < import_index),
                'expected sys.path.insert(0, str(ROOT.parent)) between ROOT and test_database_image import')
        sys_bindings, sys_global = module_bindings(tree, 'sys')
        checked(len(sys_bindings) == 1 and not sys_global, 'unexpected sys rebinding in oracle')
        sys_alias, = sys_bindings
        sys_import_index = next(
            (i for i, stmt in enumerate(tree.body)
             if isinstance(stmt, ast.Import) and sys_alias in stmt.names and
             sys_alias.name == 'sys' and sys_alias.asname is None),
            None,
        )
        checked(sys_import_index is not None and sys_import_index < sys_path_index,
                'expected unshadowed import sys before sys.path.insert')
    return node.value if is_literal else shared


def protected_inputs(repo, plan, build):
    dependency = plan['dependency_revision']
    lock_revision = plan['wheel_lock_revision']
    def pinned(ref, path):
        return git(repo, 'show', f'{ref}:{path}')

    wheels = pinned(lock_revision, 'road/requirements.txt')
    recipe.verify_ci_lock(pinned(dependency, 'road/requirements.txt'), wheels)
    (build / 'requirements.txt').write_bytes(wheels)
    for name in ('package.json', 'package-lock.json'):
        data = pinned(dependency, 'web/' + name)
        if name == 'package-lock.json':
            validate_npm_lock(data)
        (build / name).write_bytes(data)
    dockerfile = pinned(lock_revision, 'Dockerfile').decode()
    indexes = {}
    for name, tag in (('python', r'python:3\.14-slim'), ('node', 'node:26-slim')):
        hits = re.findall(rf'^FROM (?:docker\.io/library/)?{tag}@({recipe.DIGEST})(?: AS [\w-]+)?$', dockerfile, re.M)
        checked(len(hits) == 1, f'approved lock must pin the official {name} index')
        indexes[name] = hits[0]
    helper, oracle = DB_FILES
    approved_db = database_ref(pinned(lock_revision, helper))
    checked(oracle_ref(pinned(lock_revision, oracle), approved_db) == approved_db,
            'approved lock has conflicting database references')
    postgres = re.fullmatch(rf'{re.escape(recipe.DATABASE)}@({recipe.DIGEST})', approved_db)
    checked(postgres, 'approved lock must pin the official pgvector index')
    indexes['postgres'] = postgres[1]
    reference = database_ref(pinned(dependency, helper))
    checked(reference in {recipe.DATABASE, approved_db} and oracle_ref(pinned(dependency, oracle), reference) == reference,
            'candidate database reference differs from the approved index or offline tag')
    return indexes, reference


def validate_npm_lock(raw):
    lock = json.loads(raw)
    packages = lock['packages']
    checked(lock['lockfileVersion'] == 3 and '' in packages and len(packages) > 1,
            'expected the protected npm v3 lockfile')
    for name, package in packages.items():
        if not name:
            continue
        url = urlsplit(package.get('resolved', ''))
        checked(not package.get('link') and url.scheme == 'https' and url.netloc == 'registry.npmjs.org' and
                url.path.endswith('.tgz') and not url.query and not url.fragment and
                re.fullmatch(r'sha512-[A-Za-z0-9+/]{86}==', package.get('integrity', '')),
                'npm lock includes an unverified package or registry')


def arm_child(raw, expected):
    checked(digest(raw) == expected, 'upstream OCI index digest differs')
    candidates = [item for item in json.loads(raw)['manifests'] if
                  all(item.get('platform', {}).get(k) == v for k, v in {'os': 'linux', 'architecture': 'arm64'}.items())
                  and item['platform'].get('variant', 'v8') == 'v8']
    checked(len(candidates) == 1 and re.fullmatch(recipe.DIGEST, candidates[0]['digest']) and
            0 < candidates[0]['size'] <= 1024**2, 'expected one bounded Linux ARM64 child')
    return candidates[0]


def verified_blob(root, descriptor):
    ident, size = descriptor['digest'], descriptor['size']
    checked(re.fullmatch(recipe.DIGEST, ident) and type(size) is int and 0 < size <= recipe.GIB,
            'unsupported image blob descriptor')
    file = root / ident[7:]
    checked(file.is_file() and not file.is_symlink() and file.stat().st_size == size and sha(file) == ident[7:],
            'OCI blob bytes differ from the authenticated descriptor')
    return file


def local_layout(source, raw, layout):
    # Docker schema 2 and OCI use the same config/layer bytes. Adapt only the media-type wrappers for umoci.
    child = json.loads(raw)
    checked(child['schemaVersion'] == 2 and 0 < len(child['layers']) <= 32, 'unsupported OCI image shape')
    config, *layers = [verified_blob(source, item) for item in (child['config'], *child['layers'])]
    checked(sum(item.stat().st_size for item in (config, *layers)) <= 2 * recipe.GIB, 'image exceeds blob budget')
    metadata = json.loads(config.read_bytes())
    checked((metadata['os'], metadata['architecture']) == ('linux', 'arm64'), 'OCI configuration is not Linux ARM64')
    blobs = layout / 'blobs/sha256'
    blobs.mkdir(parents=True)

    def convert(file, descriptor):
        if not (blobs / file.name).exists():
            os.link(file, blobs / file.name)
        return {**descriptor, 'mediaType': BLOBS[descriptor['mediaType']]}

    media_type = OCI + 'manifest.v1+json'
    manifest = {'schemaVersion': 2, 'mediaType': media_type, 'config': convert(config, child['config']),
                'layers': [convert(file, item) for file, item in zip(layers, child['layers'], strict=True)]}
    encoded = json.dumps(manifest, sort_keys=True, separators=(',', ':')).encode()
    ident = digest(encoded)
    (blobs / ident[7:]).write_bytes(encoded)
    write_json(layout / 'oci-layout', {'imageLayoutVersion': '1.0.0'})
    write_json(layout / 'index.json', {'schemaVersion': 2, 'manifests': [{
        'digest': ident, 'size': len(encoded), 'mediaType': media_type,
        'annotations': {'org.opencontainers.image.ref.name': 'source'}}]})
    return child['config']['digest']


def database_seed(source, index, child, layout, target):
    # Keep the original OCI bytes, including descriptors for the variants deliberately missing from this seed.
    media_type = json.loads(index)['mediaType']
    checked(media_type in {OCI + 'index.v1+json', DOCKER + 'manifest.list.v2+json'}, 'unsupported upstream OCI index')
    blobs = layout / 'blobs/sha256'
    blobs.mkdir(parents=True)
    for raw in (index, child):
        (blobs / digest(raw)[7:]).write_bytes(raw)
    manifest = json.loads(child)
    for item in (manifest['config'], *manifest['layers']):
        file = verified_blob(source, item)
        if not (blobs / file.name).exists():
            os.link(file, blobs / file.name)
    recipe.write_layout(layout, {'mediaType': media_type, 'digest': digest(index), 'size': len(index)},
                        'docker.io/' + recipe.DATABASE)
    recipe.tar_layout(layout, target)


def materialize_image(role, index_id, inputs, storage, env):
    remote = 'docker://' + IMAGES[role] + '@'
    index = run('skopeo', 'inspect', '--raw', '--authfile', env['REGISTRY_AUTH_FILE'], remote + index_id, env=env, stdout=subprocess.PIPE).stdout
    child = arm_child(index, index_id)
    with tempfile.TemporaryDirectory(prefix=role + '-', dir=storage) as scratch:
        stage = Path(scratch)
        copied = stage / 'copy'
        run('skopeo', 'copy', '--preserve-digests', '--src-authfile', env['REGISTRY_AUTH_FILE'], remote + child['digest'], f'dir:{copied}', env=env)
        manifest = copied / 'manifest.json'
        checked(manifest.is_file() and not manifest.is_symlink() and manifest.stat().st_size == child['size'] and
                sha(manifest) == child['digest'][7:], 'local manifest differs from the authenticated OCI child')
        raw = manifest.read_bytes()
        layout = stage / 'oci'
        config_id = local_layout(copied, raw, layout)
        pins = {'index': index_id, 'arm64': child['digest'], 'id': config_id}
        recipe.verify_oci(index, raw, pins)
        (inputs / f'{role}.index.json').write_bytes(index)
        (inputs / f'{role}.arm64.json').write_bytes(raw)
        image = f'{layout}:source'
        if role == 'postgres':
            archive = inputs / 'postgres.tar'
            database_seed(copied, index, raw, stage / 'database-oci', archive)
            recipe.verify_database_seed(archive, index, raw, pins)
        else:
            bundle = stage / 'bundle'
            run('umoci', 'unpack', '--rootless', '--image', image, bundle, env=env)
            root = bundle / 'rootfs'
            archive = inputs / f'{role}-prefix.tar.gz'
            paths = ('usr/local',) if role == 'python' else ('usr/local/bin/node', 'usr/local/bin/npm',
                    'usr/local/bin/npx', 'usr/local/lib/node_modules/npm')
            checked(all((root / name).exists() and (root / name).parent.resolve().is_relative_to(root)
                        for name in paths), 'upstream toolchain prefix is missing or redirected')
            run('tar', '--hard-dereference', '-czf', archive, '-C', root, '--', *paths, env=env)
            recipe.verify_payload(archive, 'prefix')
    return pins


def download_key(url, scratch, fingerprint, env):
    label = next(name for name, fixed in KEYS.items() if fixed == url)
    destination = scratch / (label + '.asc')
    run('curl', '-q', '--fail', '--silent', '--show-error', '--proto', '=https', '--max-filesize', '262144',
        '--max-time', '90', '--output', destination, url, env=env)
    gpg = scratch / 'gpg'
    gpg.mkdir(mode=0o700, exist_ok=True)
    listing = run('gpg', '--batch', '--no-options', '--homedir', gpg, '--with-colons', '--show-keys', destination,
                  env=env, text=True, stdout=subprocess.PIPE).stdout.splitlines()
    error = f'{label} APT key differs from the approved primary fingerprint'
    checked(sum(line.startswith('pub:') for line in listing) == 1, error)
    primary_verified = False
    previous = None
    for line in listing:
        record = line.split(':')
        kind = record[0]
        # GnuPG emits designated revokers between a primary key and its fingerprint.
        if kind == 'rvk' and previous == 'pub':
            continue
        if kind == 'pub':
            checked(len(record) > 1 and record[1] != 'r', error)
        elif kind == 'sub':
            checked(primary_verified, error)
        elif kind == 'fpr':
            checked(previous in ('pub', 'sub') and len(record) > 9 and record[9], error)
            if previous == 'pub':
                checked(record[9] == fingerprint, error)
                primary_verified = True
        previous = kind
    checked(primary_verified, error)
    armor = destination.read_text(encoding='ascii').strip()
    checked(armor.startswith('-----BEGIN PGP PUBLIC KEY BLOCK-----\n') and
            armor.endswith('\n-----END PGP PUBLIC KEY BLOCK-----'), 'expected one armored APT public key')
    return armor


def apt_sources(scratch, plan, env):
    debian, docker = (download_key(url, scratch, plan[name + '_key_fingerprint'], env) for name, url in KEYS.items())

    def signed_by(key):
        return 'Signed-By:\n' + ''.join(' ' + (line or '.') + '\n' for line in key.strip().splitlines())

    return (f"Types: deb\nURIs: https://snapshot.debian.org/archive/debian/{plan['apt_snapshot']}/\n"
            'Suites: trixie\nComponents: main\nArchitectures: arm64\nCheck-Valid-Until: no\n' + signed_by(debian) + '\n' +
            'Types: deb\nURIs: https://download.docker.com/linux/debian\nSuites: trixie\nComponents: stable\n'
            'Architectures: arm64\n' + signed_by(docker))


def package_record(text, name, version, architecture='arm64'):
    records = [Parser().parsestr(part) for part in text.strip().split('\n\n')]
    checked(len(records) == 1, 'APT must return one exact signed package record')
    record = records[0]
    checked(all(len(record.get_all(key, [])) == 1 for key in ('Package', 'Version', 'Architecture', 'Filename', 'SHA256')) and
            (record['Package'], record['Version'], record['Architecture']) == (name, version, architecture) and
            re.fullmatch(r'(?:pool|dists)/[A-Za-z0-9.+~_/-]+\.deb', record['Filename']) and
            not {'..', '.', ''}.intersection(record['Filename'].split('/')) and
            re.fullmatch(recipe.SHA, record['SHA256']), 'invalid signed ARM64 package record')
    return {'version': version, 'filename': record['Filename'], 'sha256': record['SHA256']}


def apt_environment(stage, sources, env):
    (stage / 'lists/partial').mkdir(parents=True)
    options = {'Dir::Etc::sourcelist': sources, 'Dir::Etc::sourceparts': '-', 'Dir::Etc::main': '/dev/null',
               'Dir::Etc::parts': '-', 'Dir::State::lists': stage / 'lists', 'Dir::State::status': '/dev/null',
               'Dir::Cache::pkgcache': stage / 'binary-cache', 'Dir::Cache::srcpkgcache': stage / 'source-cache',
               'APT::Architecture': 'arm64', 'APT::Update::Error-Mode': 'any', 'Acquire::Languages': 'none',
               'Acquire::AllowInsecureRepositories': 'false', 'APT::Get::AllowUnauthenticated': 'false'}
    # APT_CONFIG redirects host hooks and caches before APT loads its normal config.
    conf = stage / 'apt.conf'
    conf.write_text(''.join(f'{key} {json.dumps(str(value))};\n' for key, value in options.items()))
    apt_env = {**env, 'APT_CONFIG': str(conf)}
    run('apt-get', 'update', env=apt_env)
    return apt_env


def download_apt(stage, name, version, env, architecture='arm64'):
    work = stage / name
    work.mkdir(mode=0o700)
    spec = f'{name}={version}'
    control = run('apt-cache', 'show', spec, env=env, text=True, stdout=subprocess.PIPE).stdout
    item = package_record(control, name, version, architecture)
    run('apt-get', 'download', spec, env=env, cwd=work)
    files = list(work.iterdir())
    checked(len(files) == 1 and files[0].is_file() and not files[0].is_symlink() and
            files[0].stat().st_size <= recipe.GIB and sha(files[0]) == item['sha256'],
            'downloaded package differs from the signed APT index')
    return files[0], item


def release_hashes(stage):
    return {path.name: sha(path) for path in sorted((stage / 'lists').iterdir())
            if path.is_file() and path.name.endswith(('_InRelease', '_Release', '_Release.gpg'))}


def collect_native_tools(stage, env):
    stage.mkdir(mode=0o700)
    source = stage / 'ubuntu.sources'
    source.write_text('Types: deb\nURIs: https://ports.ubuntu.com/ubuntu-ports\nSuites: resolute\n'
                      'Components: universe\nArchitectures: arm64\n'
                      'Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg\n')
    apt_env = apt_environment(stage, source, env)
    tools, records = stage / 'tools', {}
    for name, (version, architecture) in NATIVE_PACKAGES.items():
        package, records[name] = download_apt(stage, name, version, apt_env, architecture)
        destination = stage / 'bootstrap-package' if name == 'mmdebstrap' else tools
        run('dpkg-deb', '--extract', package, destination, env=env)
        executable = destination / 'usr/bin' / name
        checked(executable.is_file() and not executable.is_symlink() and os.access(executable, os.X_OK),
                'verified Ubuntu package lacks its builder executable')
        if name == 'mmdebstrap':
            recipe.verify_bootstrap(sha(executable))
    return {**env, 'PATH': str(tools / 'usr/bin') + ':' + env['PATH']}, records, release_hashes(stage)


def collect_apt(inputs, stage, plan, env):
    stage.mkdir(mode=0o700)
    sources = inputs / 'apt.sources'
    sources.write_text(apt_sources(stage, plan, env), encoding='ascii')
    apt_env = apt_environment(stage, sources, env)
    meta = run('apt-cache', '--no-all-versions', 'show', 'linux-image-cloud-arm64', env=apt_env,
               text=True, stdout=subprocess.PIPE).stdout
    dependencies = Parser().parsestr(meta)['Depends']
    hits = re.findall(r'(?:^|,\s*)linux-image-([0-9][0-9.a-z+~-]+-arm64) \(= ([0-9A-Za-z.:+~_-]+)\)',
                      ' '.join(dependencies.split()))
    checked(len(hits) == 1, 'snapshot must name one exact Debian ARM64 cloud kernel package')
    kernel, version = hits[0]
    packages = {name: plan['docker_ce_version'] for name in recipe.ENGINE - {'containerd.io'}}
    packages.update({'containerd.io': plan['containerd_version'], 'linux-image-' + kernel: version})
    receipt = {}
    with tarfile.open(inputs / 'apt-debs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for name, version in sorted(packages.items()):
            file, receipt[name] = download_apt(stage, name, version, apt_env)
            archive.add(file, arcname=name + '.deb', recursive=False)
    write_json(inputs / 'apt-packages.json', receipt)
    return kernel, packages, release_hashes(stage)


def collect_dependencies(inputs, build, env):
    wheels, cache = build / 'wheels', build / 'npm-cache'
    wheels.mkdir()
    run(sys.executable, '-I', '-m', 'pip', '--isolated', 'download', '--index-url', 'https://pypi.org/simple',
        '--no-cache-dir', '--disable-pip-version-check', '--only-binary=:all:', '--require-hashes',
        '--dest', wheels, '-r', build / 'requirements.txt', env={**env, 'PIP_CONFIG_FILE': '/dev/null'})
    # npm loads the user and global configs separately and rejects the same path for both.
    user_config, global_config = build / 'npm-user.rc', build / 'npm-global.rc'
    for config in (user_config, global_config):
        config.touch(mode=0o600, exist_ok=False)
    run('npm', 'ci', '--ignore-scripts', '--no-audit', '--no-fund', '--registry=https://registry.npmjs.org/',
        '--cache', cache, env={**env, 'NPM_CONFIG_USERCONFIG': str(user_config),
                               'NPM_CONFIG_GLOBALCONFIG': str(global_config)}, cwd=build)
    run('tar', '-czf', inputs / 'wheelhouse.tar.gz', '-C', wheels, '.', env=env)
    run('tar', '-czf', inputs / 'npm-cache.tar.gz', '-C', cache, '_cacache', env=env)


def build(repo, output):
    checked(platform.system() == 'Linux' and platform.machine() == 'aarch64' and os.geteuid() != 0,
            'provisioning requires unprivileged native ARM64 Linux')
    checked(sys.version_info[:2] == (3, 14), 'provisioning requires protected Python 3.14')
    revision = git(repo, 'rev-parse', 'HEAD').decode().strip()
    context = hosted(revision, os.environ)
    plan, plan_hash = read_selection(repo, revision)
    checked(not output.resolve().is_relative_to(repo.resolve()) and not output.exists() and not output.is_symlink() and
            shutil.disk_usage(output.parent).free >= 12 * recipe.GIB,
            'provisioning needs a fresh output path and 12 GiB of free builder disk')
    # Retain the Node setup action's tool directory and use the hosted system paths for everything else.
    node_tool = shutil.which('node', path=os.environ['PATH'])
    checked(node_tool and Path(node_tool).is_absolute(), 'protected Node setup action is required')
    path = str(Path(node_tool).parent) + ':' + recipe.BUILD_ENV['PATH']
    missing = [name for name in TOOLS if not shutil.which(name, path=path)]
    checked(not missing, 'protected native builder tools unavailable: ' + ', '.join(missing))
    with tempfile.TemporaryDirectory(prefix='guest-provision-', dir=output.parent) as scratch:
        stage = Path(scratch)
        recipe.filesystem_preflight(stage)
        isolated = stage / 'home'
        isolated.mkdir(mode=0o700)
        auth = isolated / 'registry-auth.json'
        write_json(auth, {'auths': {}})
        registries = isolated / 'registries.conf'
        registries.write_text('unqualified-search-registries = []\n')
        env = {'PATH': path, 'HOME': str(isolated), 'XDG_RUNTIME_DIR': str(isolated), 'LC_ALL': 'C',
               'REGISTRY_AUTH_FILE': str(auth), 'CONTAINERS_REGISTRIES_CONF': str(registries)}
        node = run('node', '-p', 'process.version + " " + process.arch', env=env, text=True, stdout=subprocess.PIPE).stdout
        checked(re.fullmatch(r'v26\.[0-9]+\.[0-9]+ arm64\n', node), 'provisioning requires protected native Node 26')
        inputs, definitions = stage / 'inputs', stage / 'definitions'
        inputs.mkdir()
        definitions.mkdir()
        indexes, reference = protected_inputs(repo, plan, definitions)
        env, tool_packages, tool_releases = collect_native_tools(stage / 'native', env)
        release, apt_packages, guest_releases = collect_apt(inputs, stage / 'apt', plan, env)
        images = {role: materialize_image(role, index_id, inputs, stage, env) for role, index_id in indexes.items()}
        collect_dependencies(inputs, definitions, env)
        shutil.rmtree(stage / 'apt')
        shutil.rmtree(definitions)
        pins = {'version': 2, 'recipe_revision': revision, 'apt_snapshot': plan['apt_snapshot'], 'kernel_release': release,
                'apt_packages': apt_packages, 'images': images, 'database_reference': reference, 'assets': {name: sha(inputs / name) for name in recipe.ASSETS},
                **{key: plan[key] for key in plan if key.endswith('_revision')}}
        pin_file = inputs / 'pins.json'
        write_json(pin_file, pins)
        wanted = sha(pin_file)
        deliverable = stage / 'deliverable'
        recipe.build(repo, inputs, wanted, deliverable, execute=lambda *args, **kwargs: run(*args, env=env, **kwargs))
        tool_versions = {name: run(name, '--version', env=env, text=True, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT).stdout.strip() for name in ('skopeo', 'umoci', 'npm')}
        write_json(deliverable / 'provision.json', {**context, 'selection_sha256': plan_hash, 'input_pins_sha256': wanted,
                   'build_sha256': sha(deliverable / 'build.json'), 'native_tool_packages': tool_packages,
                   'native_releases': tool_releases, 'guest_releases': guest_releases, 'tool_versions': tool_versions,
                   'builder_image': os.environ.get('ImageVersion'), 'builder_python': platform.python_version(),
                   'builder_node': node.strip(), 'database_seed': 'original-index-linux-arm64',
                   'apt_packages': json.loads((inputs / 'apt-packages.json').read_bytes())})
        (deliverable / 'provision.json').chmod(0o444)
        deliverable.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('prefetch', 'build'))
    parser.add_argument('output', type=Path, nargs='?')
    args = parser.parse_args()
    repo = recipe.HERE.parents[2]
    try:
        if args.mode == 'prefetch':
            checked(args.output is None, 'prefetch takes no output argument')
            prefetch(repo)
        else:
            checked(args.output and 'PLATFORM_BUILDER_GIT_ACCESS' not in os.environ,
                    'build requires an output directory and a separate credential-free step')
            build(repo, args.output.absolute())
    except (OSError, TypeError, KeyError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'guest provisioning: {error}\n')


if __name__ == '__main__':
    main()
