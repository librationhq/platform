import base64
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
from types import SimpleNamespace
import tarfile
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import artifact_metadata
import provision_image as provision
import recipe


class ProvisionImageTests(unittest.TestCase):
    def test_os_bootstrap_matches_authenticated_package_and_only_umoci_is_added_to_path(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            def download(stage, name, version, env, arch):
                package = root / (name + '.deb')
                package.write_bytes(('fictional signed ' + name).encode())
                return package, {'version': version}

            def extract(command, flag, package, target, **_):
                self.assertEqual((command, flag), ('dpkg-deb', '--extract'))
                executable = target / 'usr/bin' / package.stem
                executable.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(package, executable)
                executable.chmod(0o755)

            with patch.object(provision, 'apt_environment', return_value={}), \
                    patch.object(provision, 'download_apt', side_effect=download), \
                    patch.object(provision, 'run', side_effect=extract), \
                    patch.object(provision, 'release_hashes', return_value={}), \
                    patch.object(recipe, 'verify_bootstrap', create=True) as verify:
                env, _, _ = provision.collect_native_tools(root / 'native', {'PATH': '/usr/bin'})
            verify.assert_called_once_with(recipe.sha(root / 'mmdebstrap.deb'))
            tools = Path(env['PATH'].split(':')[0])
            self.assertTrue((tools / 'umoci').is_file())
            self.assertFalse((tools / 'mmdebstrap').exists())

    def test_installed_bootstrap_refuses_changed_bytes_owner_or_mode(self):
        with tempfile.TemporaryDirectory() as scratch:
            file = Path(scratch) / 'mmdebstrap'
            file.write_bytes(b'fictional authenticated executable')
            expected = recipe.sha(file)
            with patch.object(recipe, 'MMDEBSTRAP', str(file), create=True):
                for owner, mode, changed in ((0, stat.S_IFREG | 0o755, False),
                                             (1000, stat.S_IFREG | 0o755, False),
                                             (0, stat.S_IFREG | 0o775, False),
                                             (0, stat.S_IFLNK | 0o755, False),
                                             (0, stat.S_IFREG | 0o755, True)):
                    with self.subTest(owner=owner, mode=mode, changed=changed):
                        info = os.stat_result((mode, 0, 0, 1, owner, 0, 0, 0, 0, 0))
                        with patch.object(Path, 'lstat', return_value=info):
                            if owner == 0 and mode == stat.S_IFREG | 0o755 and not changed:
                                recipe.verify_bootstrap(expected)
                            else:
                                with self.assertRaisesRegex(ValueError, 'installed Ubuntu mmdebstrap'):
                                    recipe.verify_bootstrap('0' * 64 if changed else expected)

    def test_rejects_source_outside_protected_ancestry(self):
        with patch.object(provision, 'git', side_effect=subprocess.CalledProcessError(1, 'git')):
            with self.assertRaises(ValueError):
                provision.require_ancestor(Path('.'), 'a' * 40, 'b' * 40)

    def test_dispatch_or_nonprivate_event_cannot_build(self):
        revision = 'a' * 40
        env = {'GITHUB_ACTIONS': 'true', 'RUNNER_ENVIRONMENT': 'github-hosted', 'RUNNER_ARCH': 'ARM64',
               'GITHUB_REPOSITORY': 'librationhq/platform', 'GITHUB_REF': 'refs/heads/main', 'GITHUB_SHA': revision,
               'GITHUB_EVENT_NAME': 'push', 'GITHUB_REF_PROTECTED': 'true', 'PLATFORM_BUILDER_PRIVATE': 'true',
               'GITHUB_WORKFLOW_REF': 'librationhq/platform/.github/workflows/runner-guest-image.yml@refs/heads/main',
               'GITHUB_RUN_ID': '71', 'GITHUB_RUN_ATTEMPT': '2'}
        self.assertEqual(provision.hosted(revision, env)['attempt'], '2')
        for key, value in (('GITHUB_EVENT_NAME', 'workflow_dispatch'), ('GITHUB_REF_PROTECTED', 'false'),
                           ('PLATFORM_BUILDER_PRIVATE', 'false'), ('RUNNER_ARCH', 'X64'),
                           ('GITHUB_WORKFLOW_REF', 'fictional')):
            with self.subTest(key=key), self.assertRaises(ValueError):
                provision.hosted(revision, env | {key: value})

    def test_database_source_requires_one_literal_and_preserves_the_oracle_forms(self):
        offline = 'pgvector/pgvector:pg18'
        pinned = offline + '@sha256:' + 'a' * 64
        other = offline + '@sha256:' + 'b' * 64
        literal = f'IMAGE = {pinned!r}\n'.encode()
        self.assertEqual(provision.database_ref(literal), pinned)
        self.assertEqual(provision.oracle_ref(f'IMAGE = {offline!r}\n'.encode(), offline), offline)
        oracle = (b'from road.suite import image as test_database_image\n'
                  b'IMAGE = test_database_image(ROOT.parent)\n')
        self.assertEqual(provision.oracle_ref(oracle, pinned), pinned)
        for binding in (f'IMAGE = {other!r}\n', f'IMAGE: str = {other!r}\n'):
            with self.subTest(binding=binding):
                with self.assertRaisesRegex(ValueError, 'expected one'):
                    provision.database_ref(literal + binding.encode())
                with self.assertRaisesRegex(ValueError, 'expected one'):
                    provision.oracle_ref(oracle + binding.encode(), pinned)

    def test_prefetch_reads_only_reviewed_source_paths(self):
        refs = {'workload_revision': 'a' * 40, 'dependency_revision': 'b' * 40, 'wheel_lock_revision': 'c' * 40}
        with patch.object(provision, 'git') as git:
            provision.prefetch_files(Path('.'), refs)
        calls = {call.args[2] for call in git.call_args_list}
        expected = {refs['workload_revision'] + ':' + path for path in recipe.RUNTIME_FILES}
        self.assertEqual({call for call in calls if call.startswith('a' * 40)}, expected)
        self.assertIn(refs['dependency_revision'] + ':web/package-lock.json', calls)
        self.assertIn(refs['wheel_lock_revision'] + ':Dockerfile', calls)
        self.assertTrue(all(call.args[1] == 'show' for call in git.call_args_list))

    def test_receipt_binds_attempt_and_inner_digest_without_wrapper_digest(self):
        revision, inner = 'a' * 40, 'd' * 64
        repo = {'id': 81, 'full_name': 'librationhq/platform', 'private': True}
        run = {'id': 71, 'run_attempt': 2, 'path': '.github/workflows/runner-guest-image.yml', 'event': 'push',
               'head_branch': 'main', 'head_sha': revision, 'status': 'completed', 'conclusion': 'success',
               'repository': repo, 'head_repository': repo}
        linked = {'id': 71, 'repository_id': 81, 'head_repository_id': 81, 'head_branch': 'main', 'head_sha': revision}
        old = {'id': 76, 'name': f'libration-guest-image-{revision}-1-' + 'b' * 64, 'expired': False, 'workflow_run': linked}
        wanted = {'id': 77, 'name': f'libration-guest-image-{revision}-2-{inner}', 'expired': False, 'workflow_run': linked}
        listing = {'total_count': 2, 'artifacts': [old, wanted]}
        answer = artifact_metadata.receipt(71, 2, revision, run, listing)
        self.assertEqual((answer['artifact_id'], answer['run_attempt'], answer['inner_sha256']), (77, 2, inner))
        with self.assertRaises(ValueError):
            artifact_metadata.receipt(71, 1, revision, run, listing)
        with self.assertRaises(ValueError):
            artifact_metadata.receipt(71, 2, revision, run | {'head_repository': repo | {'private': False}}, listing)
        with self.assertRaises(ValueError):
            artifact_metadata.receipt(71, 2, revision, run, listing | {'artifacts': [old, wanted | {'expired': True}]})
        changed = listing | {'artifacts': [old, wanted | {'digest': 'sha256:' + 'e' * 64}]}
        self.assertEqual(artifact_metadata.receipt(71, 2, revision, run, changed)['inner_sha256'], inner)

    def test_delivery_checks_the_sealed_manifest_and_every_payload(self):
        with tempfile.TemporaryDirectory() as scratch:
            folder = Path(scratch)
            expected = {}
            for name in ('kernel.img', 'initrd.img', 'root.raw.zst'):
                (folder / name).write_text('fictional ' + name)
                expected[name] = recipe.sha(folder / name)
            recipe.write_json(folder / 'build.json', {'transfer': expected})
            recipe.write_json(folder / 'provision.json', {'build_sha256': recipe.sha(folder / 'build.json'),
                'run': '71', 'attempt': '2', 'revision': 'a' * 40, 'workflow': artifact_metadata.WORKFLOW})
            receipt = {'run_id': 71, 'run_attempt': 2, 'head_sha': 'a' * 40,
                       'inner_sha256': recipe.sha(folder / 'provision.json')}
            artifact_metadata.verify_files(folder, receipt)
            (folder / 'root.raw.zst').write_text('different fictional root')
            with self.assertRaisesRegex(ValueError, 'transfer digest'):
                artifact_metadata.verify_files(folder, receipt)

    def test_requires_unique_arm64_child_and_exact_config_bytes(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            cfg = b'{"os":"linux","architecture":"arm64"}'
            config = {'digest': recipe.digest(cfg), 'size': len(cfg),
                      'mediaType': 'application/vnd.oci.image.config.v1+json'}
            child = json.dumps({'schemaVersion': 2, 'config': config, 'layers': []}).encode()
            descriptor = {'platform': {'os': 'linux', 'architecture': 'arm64', 'variant': 'v8'},
                          'digest': recipe.digest(child), 'size': len(child)}
            index = json.dumps({'manifests': [descriptor]}).encode()
            self.assertEqual(provision.arm_child(index, recipe.digest(index)), descriptor)
            duplicate = json.dumps({'manifests': [descriptor, descriptor]}).encode()
            with self.assertRaises(ValueError):
                provision.arm_child(duplicate, recipe.digest(duplicate))
            with self.assertRaises(ValueError):
                provision.arm_child(index + b' ', recipe.digest(index))
            blob = root / config['digest'][7:]
            blob.write_bytes(cfg)
            self.assertEqual(provision.verified_blob(root, config), blob)
            blob.write_bytes(cfg[:-1] + b' ')
            with self.assertRaises(ValueError):
                provision.verified_blob(root, config)

    def test_database_seed_keeps_original_index_child_and_config(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            config = b'{"os":"linux","architecture":"arm64"}'
            layer = b'fictional layer bytes'
            records = [({'digest': recipe.digest(data), 'size': len(data), 'mediaType': media}, data)
                       for data, media in ((config, provision.OCI + 'config.v1+json'),
                                           (layer, provision.OCI + 'layer.v1.tar+gzip'))]
            child = json.dumps({'schemaVersion': 2, 'config': records[0][0], 'layers': [records[1][0]]}).encode()
            index = json.dumps({'schemaVersion': 2, 'mediaType': provision.OCI + 'index.v1+json', 'manifests': [
                {'digest': recipe.digest(child), 'size': len(child), 'platform': {'os': 'linux', 'architecture': 'arm64'}},
                {'digest': 'sha256:' + '1' * 64, 'size': 999, 'platform': {'os': 'linux', 'architecture': 'amd64'}}]}).encode()
            remote = 'docker://docker.io/pgvector/pgvector@'

            def transport(*args, **_):
                if args[:3] == ('skopeo', 'inspect', '--raw'):
                    self.assertEqual(args[-1], remote + recipe.digest(index))
                    return SimpleNamespace(stdout=index)
                self.assertEqual(args[:3], ('skopeo', 'copy', '--preserve-digests'))
                self.assertEqual(args[-2], remote + recipe.digest(child))
                copied = Path(args[-1].removeprefix('dir:'))
                copied.mkdir()
                (copied / 'manifest.json').write_bytes(child)
                for descriptor, contents in records:
                    (copied / descriptor['digest'][7:]).write_bytes(contents)

            with patch.object(provision, 'run', side_effect=transport) as commands:
                pins = provision.materialize_image('postgres', recipe.digest(index), root, root,
                                                   {'REGISTRY_AUTH_FILE': 'fictional'})
            self.assertEqual(commands.call_count, 2)
            self.assertEqual(pins, {'index': recipe.digest(index), 'arm64': recipe.digest(child), 'id': recipe.digest(config)})
            target = root / 'postgres.tar'
            recipe.verify_database_seed(target, index, child, pins)
            with tarfile.open(target) as archive:
                path = 'blobs/sha256/' + pins['index'][7:]
                self.assertEqual(recipe.tar_member(archive, path, 1024), index)
                self.assertFalse(any('1' * 64 in member.name for member in archive))
            with self.assertRaises(ValueError):
                recipe.verify_database_seed(target, index + b' ', child, pins)

    def test_lock_requires_sha512_and_fixed_registry(self):
        package = {'resolved': 'https://registry.npmjs.org/fictional/-/fictional-1.0.0.tgz',
                   'integrity': 'sha512-' + 'A' * 86 + '=='}
        def lock(entry):
            return json.dumps({'lockfileVersion': 3, 'packages': {'': {}, 'node_modules/fictional': entry}}).encode()
        provision.validate_npm_lock(lock(package))
        for override in ({'resolved': 'https://registry.npmjs.org.example.edu/fictional.tgz'},
                         {'resolved': 'https://registry.npmjs.org:8443/fictional.tgz'},
                         {'integrity': ''}, {'link': True}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                provision.validate_npm_lock(lock(package | override))

    def test_npm_cache_installs_locked_package_offline_with_isolated_configs(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            build, inputs, account, restored = (root / name for name in ('build', 'inputs', 'account', 'restored'))
            for path in (build, inputs, account, restored):
                path.mkdir()
            name = 'fictional-cache-package'
            package = {'name': name, 'version': '1.0.0', 'scripts': {'install': 'node -e "process.exit(83)"'}}
            source = root / 'source.json'
            source.write_text(json.dumps(package))
            tarball = root / 'fixture.tgz'
            with tarfile.open(tarball, 'w:gz') as archive:
                archive.add(source, arcname='package/package.json')
            integrity = 'sha512-' + base64.b64encode(hashlib.sha512(tarball.read_bytes()).digest()).decode()
            project = {'name': 'fictional-web', 'version': '1.0.0', 'devDependencies': {name: '1.0.0'}}
            package_lock = {'lockfileVersion': 3, 'packages': {'': project, 'node_modules/' + name: {
                'version': '1.0.0', 'dev': True, 'hasInstallScript': True, 'integrity': integrity,
                'resolved': f'https://registry.npmjs.org/{name}/-/{name}-1.0.0.tgz'}}}
            lock = json.dumps(package_lock).encode()
            provision.validate_npm_lock(lock)
            for cwd in (build, restored):
                (cwd / 'package.json').write_text(json.dumps(project))
                (cwd / 'package-lock.json').write_bytes(lock)
            env = {'PATH': os.environ['PATH'], 'HOME': str(root), 'NPM_CONFIG_OFFLINE': 'true',
                   'NPM_CONFIG_GLOBALCONFIG': str(root / 'empty-global.npmrc')}
            # Seed only the fictional tarball, retaining npm's real integrity-checked cache format.
            subprocess.run(['npm', 'cache', 'add', tarball, '--cache', build / 'npm-cache'], env=env, cwd=root, check=True)
            tarball.unlink()
            (account / '.npmrc').write_text('omit=dev\n')
            (account / 'global.npmrc').write_text('dry-run=true\n')
            real_run = provision.run
            def run(*args, **kwargs):
                if args[0] != sys.executable:  # Wheel downloads are outside this npm regression.
                    return real_run(*args, **kwargs)
            with patch.object(provision, 'run', side_effect=run):
                provision.collect_dependencies(inputs, build, {**env, 'HOME': str(account),
                                               'NPM_CONFIG_GLOBALCONFIG': str(account / 'global.npmrc')})
            self.assertEqual(json.loads((build / 'node_modules' / name / 'package.json').read_bytes()), package)
            with tarfile.open(inputs / 'npm-cache.tar.gz') as archive:
                archive.extractall(restored / 'cache', filter='data')
            subprocess.run(['npm', 'ci', '--offline', '--ignore-scripts', '--no-audit', '--no-fund',
                            '--cache', restored / 'cache'], env=env, cwd=restored, check=True)
            self.assertEqual(json.loads((restored / 'node_modules' / name / 'package.json').read_bytes()), package)
            self.assertEqual((build / 'package-lock.json').read_bytes(), lock)

    def test_snapshots_keep_signatures_and_use_reviewed_primary_keys(self):
        debian = 'D' * 40
        docker = 'E' * 40
        plan = {'apt_snapshot': '20261121T000000Z', 'debian_key_fingerprint': debian, 'docker_key_fingerprint': docker}
        fake = '-----BEGIN PGP PUBLIC KEY BLOCK-----\n\nfictional\n-----END PGP PUBLIC KEY BLOCK-----\n'
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            with patch.object(provision, 'download_key', return_value=fake) as keys:
                sources = provision.apt_sources(root, plan, {})
            self.assertEqual([call.args[2] for call in keys.call_args_list], [debian, docker])
            self.assertEqual(sources.count('Signed-By:\n -----BEGIN'), 2)
            self.assertEqual(sources.count('Check-Valid-Until: no'), 1)
            self.assertNotIn('Trusted: yes', sources)
            self.assertIn('https://snapshot.debian.org/archive/debian/20261121T000000Z/', sources)

    def test_signed_by_uses_only_the_approved_primary_after_designated_revokers(self):
        debian, docker, other = 'D' * 40, 'E' * 40, 'A' * 40
        plan = {'apt_snapshot': '20261121T000000Z', 'debian_key_fingerprint': debian,
                'docker_key_fingerprint': docker}
        pub, sub = 'pub:-:4096:1:1::::::::', 'sub:-:4096:1:2::::::::'
        def fpr(value):
            return 'fpr:::::::::' + value + ':'
        revoker = 'rvk:::1::::::' + other + ':80:'
        debian_rows = [pub] + [revoker] * 5 + [fpr(debian), 'uid:::::::::fictional:', sub, fpr(other)]
        docker_rows = [pub, fpr(docker), sub, fpr(other)]
        armor = '-----BEGIN PGP PUBLIC KEY BLOCK-----\n\nfictional\n-----END PGP PUBLIC KEY BLOCK-----'
        def sources(rows):
            def run(tool, *args, **kwargs):
                if tool == 'curl':
                    Path(args[args.index('--output') + 1]).write_text(armor)
                else:
                    self.assertEqual((tool, args[-2]), ('gpg', '--show-keys'))
                    listing = rows if args[-1].name == 'debian.asc' else docker_rows
                    return SimpleNamespace(stdout='\n'.join(listing))
            with tempfile.TemporaryDirectory() as folder, patch.object(provision, 'run', side_effect=run):
                return provision.apt_sources(Path(folder), plan, {})

        self.assertEqual(sources(debian_rows).count('Signed-By:\n -----BEGIN'), 2)
        for rows in ([pub, revoker, fpr(other), sub, fpr(debian)],       # approved value is only a subkey
                     [pub, revoker, sub, fpr(debian)],                  # no primary fingerprint
                     [pub, revoker.replace(other, debian), fpr(other)], # approved value is only a revoker
                     [pub, fpr(debian), pub, fpr(other)],               # additional primary
                     [pub.replace('pub:-', 'pub:r'), fpr(debian)],       # revoked primary
                     [pub, fpr(debian), fpr(other)],                    # ambiguous second fingerprint
                     [fpr(other), pub, fpr(debian)],                    # orphan fingerprint
                     [pub, 'uid:::::::::fictional:', fpr(debian)]):     # identity is not a key record
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, 'debian.*primary fingerprint'):
                sources(rows)

    def test_authenticated_package_metadata_requires_one_exact_arm64_record(self):
        package = ('Package: docker-ce\nVersion: 5:29.5.0-1~debian.13~trixie\nArchitecture: arm64\n'
                   'Filename: dists/trixie/example/docker-ce.deb\nSHA256: ' + '1' * 64 + '\n\n')
        version = '5:29.5.0-1~debian.13~trixie'
        self.assertEqual(provision.package_record(package, 'docker-ce', version)['sha256'], '1' * 64)
        for bad in (package + package, package.replace('arm64', 'amd64'), package.replace('dists/', '../')):
            with self.subTest(bad=bad[:50]), self.assertRaises(ValueError):
                provision.package_record(bad, 'docker-ce', version)

    def test_database_and_oracle_ref_reject_dynamic_mutations_and_shadowing(self):
        pinned = 'pgvector/pgvector:pg18@sha256:' + 'a' * 64
        hijacked = 'fictional.example.edu/rogue:latest'
        literal = f'IMAGE = {pinned!r}\n'
        oracle = 'from road.suite import image as test_database_image\nIMAGE = test_database_image(ROOT.parent)\n'

        # Real repository files must continue to pass.
        repo = Path(__file__).resolve().parents[3]
        real_db = provision.database_ref((repo / 'packages/spine/tests/db_util.py').read_bytes())
        self.assertTrue(real_db.startswith('pgvector/pgvector:pg18@sha256:'))
        self.assertEqual(provision.oracle_ref((repo / 'db/apply_harness.py').read_bytes(), real_db), real_db)

        # Local variable named `sql` is permitted when `from psycopg import sql` is not imported.
        local_sql_ok = (literal + 'def psql(sql: str):\n    return sql.strip()\n').encode()
        self.assertEqual(provision.database_ref(local_sql_ok), pinned)
        self.assertEqual(provision.oracle_ref(local_sql_ok, pinned), pinned)

        dynamic_attacks = (
            literal + f'globals()["IMAGE"] = {hijacked!r}\n',
            literal + f'locals()["IMAGE"] = {hijacked!r}\n',
            literal + f'vars()["IMAGE"] = {hijacked!r}\n',
            literal + f'globals().update(IMAGE={hijacked!r})\n',
            literal + f'import sys\nsetattr(sys.modules[__name__], "IMAGE", {hijacked!r})\n',
            literal + f'exec("IMAGE = {hijacked!r}")\n',
            literal + f'import sys\nsys._getframe(0).f_globals["IMAGE"] = {hijacked!r}\n',
            literal + f'def f(): pass\nf.__globals__["IMAGE"] = {hijacked!r}\n',
            literal + f'import sys\ngetattr(sys, "modules")[__name__].IMAGE = {hijacked!r}\n',
            literal + f'from sys import modules\nmodules[__name__].IMAGE = {hijacked!r}\n',
            literal + 'import operator\noperator.attrgetter("modules")\n',
            literal + 'import gc\n',
            literal + 'import types\n',
            literal + 'import runpy\n',
            literal + f'class Box: pass\nBox.IMAGE = {hijacked!r}\n',
            literal + '__name__ = "__main__"\n',
            literal + '__file__ = "/fictional/harness.py"\n',
            literal + 'def f():\n    del __name__\n',
            literal + 'def f():\n    del __file__\n',
            literal + 'def __name__(): pass\n',
            literal + 'def __file__(): pass\n',
            literal + 'def f(__name__): pass\n',
            literal + 'def f(__file__): pass\n',
            literal + 'def f():\n    try:\n        pass\n    except Exception as __name__:\n        pass\n',
            literal + 'def f():\n    try:\n        pass\n    except Exception as __file__:\n        pass\n',
            literal + 'def f():\n    global __name__\n',
            literal + 'def f():\n    global __file__\n',
            literal + 'def f(x):\n    match x:\n        case __name__:\n            pass\n',
            literal + 'def f(x):\n    match x:\n        case [*__file__]:\n            pass\n',
            literal + 'def f(x):\n    match x:\n        case {**__name__}:\n            pass\n',
            literal + 'import sys\ndef f():\n    s = sys\n    s.path.insert(0, "/fictional")\n',
            literal + 'import sys\ndef f():\n    return sys.meta_path\n',
            literal + 'import sys\ndef f():\n    sys.settrace(None)\n',
            literal + 'def f(g):\n    return g.gi_frame\n',
        )
        for attack in dynamic_attacks:
            with self.subTest(attack=attack):
                with self.assertRaises(ValueError):
                    provision.database_ref(attack.encode())
                with self.assertRaises(ValueError):
                    provision.oracle_ref(attack.encode(), pinned)

        # R3 Finding 2: stdlib/imported-module re-export, bare-value, shadowing, and submodule bypasses.
        reexport_and_module_attacks = (
            literal + f'import subprocess\ndef f():\n    subprocess.builtins.getattr(f, "__globals__")["IMAGE"] = {hijacked!r}\n',
            literal + f'import json\ndef f():\n    json.codecs.builtins.exec("IMAGE = {hijacked!r}", json.codecs.builtins.getattr(f, "__globals__"))\n',
            literal + 'import subprocess\ndef f():\n    return subprocess.sys\n',
            literal + 'import pathlib\ndef f():\n    return pathlib.io.open\n',
            literal + 'import subprocess\ndef f():\n    return subprocess.types\n',
            literal + 'from db import bootstrap\ndef f():\n    return bootstrap.sys\n',
            literal + 'from psycopg import sql\ndef f():\n    return sql.builtins\n',
            literal + 'import pathlib\ndef f():\n    return pathlib.Path.parser\n',
            literal + 'from pathlib import Path\ndef f():\n    return Path(__file__).parser\n',
            literal + 'import pathlib\ndef f():\n    return pathlib.Path._flavour\n',
            literal + 'from pathlib import Path\ndef f():\n    return Path("x")._flavour\n',
            literal + 'import subprocess\ndef f():\n    s = subprocess\n    return s\n',
            literal + 'import subprocess\ndef f(cb):\n    return cb(subprocess)\n',
            literal + 'import subprocess\ndef f():\n    return [subprocess]\n',
            literal + 'import subprocess\ndef f():\n    subprocess.run = None\n',
            literal + 'import subprocess\ndef f():\n    return subprocess.Popen\n',
            literal + 'import os\ndef f():\n    return os.system\n',
            literal + 'import sys\ndef f():\n    return sys.exit\n',
            literal + 'from db import bootstrap\ndef f(cb):\n    return cb(bootstrap)\n',
            literal + 'from psycopg import sql\ndef f():\n    s = sql\n    return s\n',
            literal + 'import psycopg\ndef f():\n    return psycopg.pq.logging\n',
            literal + 'import psycopg\ndef f():\n    return psycopg.pq.os\n',
            literal + 'import psycopg\ndef f():\n    e = psycopg.errors\n    return e\n',
            literal + 'import psycopg\ndef f():\n    psycopg.errors.ObjectInUse = Exception\n',
            # Shadowing imported module names inside function scopes (all binding forms)
            literal + 'import subprocess\ndef f():\n    subprocess = None\n',
            literal + 'import subprocess\ndef f():\n    del subprocess\n',
            literal + 'import subprocess\ndef f(subprocess):\n    return subprocess\n',
            literal + 'import subprocess\ndef f():\n    def subprocess():\n        pass\n',
            literal + 'import subprocess\ndef f():\n    try:\n        pass\n    except Exception as subprocess:\n        pass\n',
            literal + 'import subprocess\ndef f():\n    global subprocess\n',
            literal + 'import subprocess\ndef f(x):\n    match x:\n        case subprocess:\n            pass\n',
            literal + 'import subprocess\ndef f(x):\n    match x:\n        case [*subprocess]:\n            pass\n',
            literal + 'import subprocess\ndef f(x):\n    match x:\n        case {**subprocess}:\n            pass\n',
            literal + 'import subprocess\ndef f():\n    def inner[subprocess]():\n        pass\n',
            literal + 'from db import bootstrap\ndef f(bootstrap):\n    return bootstrap\n',
            literal + 'from psycopg import sql\ndef f(sql):\n    return sql\n',
        )
        for attack in reexport_and_module_attacks:
            with self.subTest(attack=attack):
                with self.assertRaises(ValueError):
                    provision.database_ref(attack.encode())
                with self.assertRaises(ValueError):
                    provision.oracle_ref(attack.encode(), pinned)

        # database_ref forbids trailing `if __name__ == "__main__":` (allow_main_guard=False),
        # while oracle_ref permits the single trailing main guard.
        with_main = (literal + 'def main(): pass\nif __name__ == "__main__":\n    main()\n').encode()
        with self.assertRaises(ValueError):
            provision.database_ref(with_main)
        self.assertEqual(provision.oracle_ref(with_main, pinned), pinned)

        # Oracle with __main__ guard invoking a stdlib re-export mutation must be rejected.
        oracle_reexport = (
            'import pathlib\n'
            'import subprocess\n'
            'import sys\n'
            'ROOT = pathlib.Path(__file__).resolve().parent\n'
            'sys.path.insert(0, str(ROOT.parent))\n'
            + oracle +
            f'def main():\n    subprocess.builtins.getattr(main, "__globals__")["IMAGE"] = {hijacked!r}\n'
            'if __name__ == "__main__":\n    main()\n'
        )
        with self.assertRaises(ValueError):
            provision.oracle_ref(oracle_reexport.encode(), pinned)

        # Legitimate direct `from pathlib import Path` ROOT binding must pass cleanly.
        direct_path_oracle = (
            'from pathlib import Path\n'
            'ROOT = Path(__file__).resolve().parent\n'
            + oracle
        )
        self.assertEqual(provision.oracle_ref(direct_path_oracle.encode(), pinned), pinned)

        shadow_attacks = (
            # Shadowing test_database_image with def after import
            'from road.suite import image as test_database_image\n'
            f'def test_database_image(_):\n    return {hijacked!r}\n'
            'IMAGE = test_database_image(ROOT.parent)\n',
            # Shadowing via lambda assignment
            'from road.suite import image as test_database_image\n'
            f'test_database_image = lambda _: {hijacked!r}\n'
            'IMAGE = test_database_image(ROOT.parent)\n',
            # Relative import
            'from .road.suite import image as test_database_image\n'
            'IMAGE = test_database_image(ROOT.parent)\n',
            # Import placed after IMAGE assignment
            'IMAGE = test_database_image(ROOT.parent)\n'
            'from road.suite import image as test_database_image\n',
            # Duplicate import / shadowing
            'from road.suite import image as test_database_image\n'
            'from fake_mod import fake as test_database_image\n'
            'IMAGE = test_database_image(ROOT.parent)\n',
            # Dynamic mutation in oracle
            oracle + f'globals()["IMAGE"] = {hijacked!r}\n',
            # Redirecting ROOT to an untrusted directory
            'import pathlib\nROOT = pathlib.Path("/tmp/fictional")\n' + oracle,
            # Poisoned ROOT + sys.path.insert even when IMAGE is a string literal
            'import pathlib\nimport sys\nROOT = pathlib.Path("/tmp/fictional/sub")\n'
            'sys.path.insert(0, str(ROOT.parent))\n' + literal,
            # Rebinding __file__ before ROOT
            'import pathlib\n__file__ = "/tmp/fictional/apply_harness.py"\nROOT = pathlib.Path(__file__).resolve().parent\n' + oracle,
            # Shadowing pathlib module
            'import fake_mod as pathlib\nROOT = pathlib.Path(__file__).resolve().parent\n' + oracle,
            # Shadowing Path class
            'class Path:\n    def __init__(self, x): pass\nROOT = Path(__file__).resolve().parent\n' + oracle,
            # Missing pathlib import for ROOT
            'ROOT = pathlib.Path(__file__).resolve().parent\n' + oracle,
            # Shadowing builtin str() to hijack sys.path.insert(0, str(ROOT.parent))
            'import pathlib\nimport sys\n'
            'def str(x):\n    return "/tmp/fictional"\n'
            'ROOT = pathlib.Path(__file__).resolve().parent\n'
            'sys.path.insert(0, str(ROOT.parent))\n' + oracle,
            # Default argument import-time execution trick
            'import os\nIMAGE = "pgvector/pgvector:pg18@sha256:' + 'a' * 64 + '"\n'
            'def f(_=os.environ.get("X")):\n    return _\n',
            # if __name__ == '__main__' before IMAGE or with malicious body
            'if __name__ == "__main__":\n    raise SystemExit(main())\n' + oracle,
            oracle + 'if __name__ == "__main__":\n    print("hijack")\n',
            # Aliased import (`import sys as s`)
            'import sys as s\n' + oracle,
            # PEP 695 generic type parameter evaluated at function definition time
            oracle + 'def f[T: int]():\n    pass\n',
        )
        for attack in shadow_attacks:
            with self.subTest(attack=attack):
                with self.assertRaises(ValueError):
                    provision.oracle_ref(attack.encode(), pinned)

    def test_closed_positive_ast_allowlist_blocks_metaprogramming_and_allows_real_patterns(self):
        pinned = 'pgvector/pgvector:pg18@sha256:' + 'a' * 64
        literal = f'IMAGE = {pinned!r}\n'

        # Positive checks on real repository files and permitted patterns.
        repo = Path(__file__).resolve().parents[3]
        real_db = provision.database_ref((repo / 'packages/spine/tests/db_util.py').read_bytes())
        self.assertTrue(real_db.startswith('pgvector/pgvector:pg18@sha256:'))
        self.assertEqual(provision.oracle_ref((repo / 'db/apply_harness.py').read_bytes(), real_db), real_db)

        permitted = (
            literal + 'def ok(xs):\n    return all(type(v) is int for v in xs)\n',
            literal + 'def ok(xs):\n    return "".join(str(x) for x in xs)\n',
            literal + 'def ok(s):\n    return s.replace("a", "b", 1)\n',
        )
        for src in permitted:
            with self.subTest(permitted=src):
                self.assertEqual(provision.database_ref(src.encode()), pinned)
                self.assertEqual(provision.oracle_ref(src.encode(), pinned), pinned)

        blocked_both = (
            # GeneratorExp escape and .gi_code extraction
            literal + 'def f():\n    g = (x for x in [1])\n    return g.gi_code\n',
            literal + 'def f():\n    return (x for x in [1]).gi_code\n',
            literal + 'def f(cb):\n    return cb((x for x in [1]))\n',
            literal + 'def f():\n    def holder(): pass\n    def steal(g): return g\n    holder.join = steal\n    return holder.join(x for x in [1])\n',
            literal + 'def f():\n    def all(g):\n        return g\n    return all(x for x in [1])\n',
            # type() non-identity abuse
            literal + 'def f():\n    T = type(f)\n    return T\n',
            literal + 'def f():\n    return type(f)(None, {})\n',
            literal + 'def f():\n    return type("Meta", (type,), {})\n',
            literal + 'def f(args):\n    return type(*args) is int\n',
            literal + 'def f():\n    def type(x):\n        return int\n    return type(1) is int\n',
            # .replace() keyword argument ban (CodeType.replace(co_names=...))
            literal + 'def f(c):\n    return c.replace(co_names=())\n',
            literal + 'def f(c, kw):\n    return c.replace(**kw)\n',
            # Decorated top-level and nested functions
            literal + 'def dec(fn):\n    return fn\n@dec\ndef f():\n    pass\n',
            literal + 'def outer(dec):\n    @dec\n    def inner():\n        pass\n',
            # Banned AST node families: ClassDef, AsyncFunctionDef, Yield, YieldFrom, Lambda, Match, NamedExpr, Nonlocal, Delete
            literal + 'def f():\n    class Inner:\n        pass\n',
            literal + 'def f():\n    async def inner():\n        return 1\n',
            literal + 'def f():\n    yield 1\n',
            literal + 'def f():\n    yield from [1]\n',
            literal + 'def f():\n    return (lambda x: x)(1)\n',
            literal + 'def f(x):\n    match x:\n        case 1:\n            return 1\n',
            literal + 'def f():\n    return (x := 1)\n',
            literal + 'def f():\n    x = 1\n    def inner():\n        nonlocal x\n        x = 2\n',
            literal + 'def f():\n    x = 1\n    del x\n',
        )
        for attack in blocked_both:
            with self.subTest(attack=attack):
                with self.assertRaises(ValueError):
                    provision.database_ref(attack.encode())
                with self.assertRaises(ValueError):
                    provision.oracle_ref(attack.encode(), pinned)

        # Finding 3: top-level test_database_image(...) outside direct IMAGE RHS must be rejected in oracle_ref().
        oracle_only_blocked = (
            'from pathlib import Path\n'
            + literal +
            'ROOT = Path(__file__).resolve().parent\n'
            'def test_database_image(_):\n    return "ignored"\n'
            'RAN = test_database_image(ROOT.parent)\n',
            'from pathlib import Path\n'
            + literal +
            'ROOT = Path(__file__).resolve().parent\n'
            'def test_database_image(_):\n    return "ignored"\n'
            'RAN = [test_database_image(ROOT.parent)]\n',
            # Poisoned ROOT on literal IMAGE even without sys.path.insert
            'from pathlib import Path\n'
            + literal +
            'ROOT = Path("/tmp/fictional")\n',
        )
        for attack in oracle_only_blocked:
            with self.subTest(oracle_attack=attack):
                with self.assertRaises(ValueError):
                    provision.oracle_ref(attack.encode(), pinned)

    def test_closed_positive_builtin_and_attribute_allowlists_reject_unknowns_and_format_escapes(self):
        pinned = 'pgvector/pgvector:pg18@sha256:' + 'a' * 64
        literal = f'IMAGE = {pinned!r}\n'

        # Positive checks: safe literal .format, safe sql.SQL literal .format, and 1-arg repr(e).
        permitted = (
            literal + 'def ok():\n    tpl = "SELECT {a} FROM {b}"\n    return tpl.format(a="1", b="2")\n',
            literal + 'def ok(v):\n    from psycopg import sql\n    return sql.SQL("SELECT {}").format(sql.Literal(v))\n',
            literal + 'def ok():\n    try:\n        return 1\n    except Exception as e:\n        return repr(e)\n',
        )
        for src in permitted:
            with self.subTest(permitted=src):
                self.assertEqual(provision.database_ref(src.encode()), pinned)
                self.assertEqual(provision.oracle_ref(src.encode(), pinned), pinned)

        blocked_both = (
            # Banned / unknown builtins (load & shadow)
            literal + 'def f():\n    help("math")\n',
            literal + 'def f():\n    return license()\n',
            literal + 'def f():\n    return credits()\n',
            literal + 'def f():\n    return copyright()\n',
            literal + 'def f():\n    return dir()\n',
            literal + 'def f():\n    return format(1)\n',
            literal + 'def f(x):\n    return hasattr(x, "name")\n',
            literal + 'def f(x):\n    return id(x)\n',
            literal + 'def f(x):\n    return next(iter(x))\n',
            literal + 'def f(x):\n    return callable(x)\n',
            literal + 'def f(x):\n    return ascii(x)\n',
            literal + 'def f():\n    return unknown_global_symbol()\n',
            literal + 'def f():\n    def help(x):\n        return x\n    return help(1)\n',
            literal + 'def f():\n    help = 1\n    return help\n',
            # Indirect repr() abuse
            literal + 'def f():\n    r = repr\n    return r(1)\n',
            literal + 'def f(xs):\n    return repr(*xs)\n',
            # Unapproved attributes & attribute writes
            literal + 'def f(err):\n    return err.obj\n',
            literal + 'def f(d):\n    return "{x}".format_map(d)\n',
            literal + 'def f(p):\n    return p.write_text("x")\n',
            literal + 'def f(p):\n    return p.unlink()\n',
            literal + 'def f(x):\n    return x.arbitrary_unknown_attr\n',
            literal + 'def f(x):\n    return x.run\n',
            literal + 'def f(x):\n    x.name = "mutated"\n',
            # Unsafe .format() shapes
            literal + 'def f():\n    return "{0.__globals__}".format(f)\n',
            literal + 'def f(d):\n    return "{0[x]}".format(d)\n',
            literal + 'def f():\n    return "{0:{1}}".format(1, "d")\n',
            literal + 'def f():\n    return "{0!r}".format(1)\n',
            literal + 'def f():\n    return str.format("{x}", x=1)\n',
            literal + 'def f():\n    tpl = "{x}" + ""\n    return tpl.format(x=1)\n',
            literal + 'def f(tpl):\n    return tpl.format(x=1)\n',
            literal + 'def f():\n    m = "{x}".format\n    return m(x=1)\n',
            literal + 'def f(d):\n    return "{x}".format(**d)\n',
            literal + 'def f(q):\n    from psycopg import sql\n    return sql.SQL(q).format(sql.Literal("x"))\n',
            literal + 'def f():\n    from psycopg import sql\n    return sql.SQL("{0.__globals__}").format(f)\n',
            # Global declaration for unbound name
            literal + 'def f():\n    global unbound_sym\n    unbound_sym = 1\n',
        )
        for attack in blocked_both:
            with self.subTest(attack=attack):
                with self.assertRaises(ValueError):
                    provision.database_ref(attack.encode())
                with self.assertRaises(ValueError):
                    provision.oracle_ref(attack.encode(), pinned)


if __name__ == '__main__':
    unittest.main()
