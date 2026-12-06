"""Zero-DB unit and subprocess witnesses for issues #556 and #998 on infra/migrate.py.

Drives the bundle builder (`infra/release_bundle.py`) and the release runner
(`infra/migrate.sh` / `infra/migrate.py`) with a fake `psql` on PATH and an
audit-hook holder (no Docker or PostgreSQL required), plus in-process race
witnesses for post-exec and post-capture digest verification.

Fictional corpora and versions only.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib._bootstrap_external
import importlib.util
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
BUNDLER = ROOT / 'infra/release_bundle.py'
BUILT = re.compile(r'release-bundle: built (\S+) manifest ([0-9a-f]{64}) \(([0-9]+) migrations\)\n')
PLACEHOLDER = '(computed by the apply harness at apply time)'

FIXTURE = f"""BEGIN;
CREATE SCHEMA spine;
CREATE TABLE spine.schema_migrations (
 version text PRIMARY KEY, file_sha256 text NOT NULL,
 applied_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE spine.release_effects (id int NOT NULL);
INSERT INTO spine.release_effects VALUES (1);
INSERT INTO spine.schema_migrations (version,file_sha256)
 VALUES ('0001','{PLACEHOLDER}');
COMMIT;
"""

SECOND = f"""BEGIN;
INSERT INTO spine.release_effects VALUES (2);
INSERT INTO spine.schema_migrations (version,file_sha256)
 VALUES ('0002','{PLACEHOLDER}');
COMMIT;
"""

HOLD = '''import os, runpy, sys, time
held = []
def hook(event, args):
    if not held and ((event == 'import' and args[0] in ('db', 'db.bootstrap')) or event == 'os.exec'):
        held.append(1)
        open({ready!r}, 'w').close()
        deadline = time.monotonic() + 30
        while not os.path.exists({resume!r}) and time.monotonic() < deadline:
            time.sleep(0.02)
sys.addaudithook(hook)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
'''


def _load_migrate_module():
    spec = importlib.util.spec_from_file_location('migrate_unit_under_test', ROOT / 'infra/migrate.py')
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.modules.pop(spec.name, None)
    return mod


class _FakePsqlHarness(unittest.TestCase):
    """Drives infra/migrate.sh with a fake psql that records dispatch and stdin."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='spine-migrate-unit-')
        self.addCleanup(self.temp.cleanup)
        self.scratch = Path(self.temp.name)
        self.bin = self.scratch / 'bin'
        self.bin.mkdir()
        self.bash = shutil.which('bash')
        self.assertTrue(self.bash, 'bash is required')
        (self.bin / 'python3').symlink_to(sys.executable)
        fake_psql = self.bin / 'psql'
        fake_psql.write_text(
            '#!/usr/bin/env bash\n'
            'set -euo pipefail\n'
            'echo "dispatched" > "$FAKE_PSQL_TRACE"\n'
            'cat > "$FAKE_PSQL_STDIN"\n',
            encoding='utf-8',
        )
        fake_psql.chmod(0o755)
        self.corpus = self.scratch / 'plain-corpus'
        self.corpus.mkdir()
        (self.corpus / '0001_fixture.sql').write_text(FIXTURE, encoding='utf-8')
        (self.corpus / '0002_fixture.sql').write_text(SECOND, encoding='utf-8')
        self._counter = 0

    def build_bundle(self, label: str, *, corpus: Path | None = None, version: str = 'fiction-1'):
        out = self.scratch / f'bundle-{label}'
        args = [sys.executable, str(BUNDLER), 'build', '--source', str(ROOT),
                '--version', version, '--out', str(out)]
        if corpus is not ROOT:
            args.extend(['--migrations', str(corpus or self.corpus)])
        result = subprocess.run(args, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        match = BUILT.fullmatch(result.stdout)
        self.assertTrue(match, result.stdout)
        return out, f'{version}@{match.group(2)}'

    def _run_env(self, *, migrations_dir=None, named=None, bundle=None):
        self._counter += 1
        trace = self.scratch / f'psql-trace-{self._counter}'
        stdin_cap = self.scratch / f'psql-stdin-{self._counter}'
        env = {k: v for k, v in os.environ.items()
               if not k.startswith('PG') and k not in ('RELEASE_BUNDLE', 'MIGRATIONS_DIR')}
        env.update(
            PATH=str(self.bin) + os.pathsep + os.environ.get('PATH', os.defpath),
            RUN_GATED_MIGRATE='I-AM-THE-GATED-RELEASE-STEP',
            SPINE_MIGRATE_DATABASE_URL='postgresql://postgres@/fiction_zero_db',
            FAKE_PSQL_TRACE=str(trace),
            FAKE_PSQL_STDIN=str(stdin_cap),
            PYTHONDONTWRITEBYTECODE='1',
        )
        if migrations_dir is not None:
            env['MIGRATIONS_DIR'] = str(migrations_dir)
        elif bundle is None:
            env['MIGRATIONS_DIR'] = str(self.corpus)
        if named is not None:
            env['RELEASE_BUNDLE'] = named
        return env, trace, stdin_cap

    def start(self, *, bundle=None, named=None, migrations_dir=None):
        env, trace, stdin_cap = self._run_env(
            migrations_dir=migrations_dir, named=named, bundle=bundle)
        script_path = (bundle or ROOT) / 'infra/migrate.sh'
        proc = subprocess.Popen(
            [self.bash, str(script_path)],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        return proc, trace, stdin_cap

    def run_runner(self, *, bundle=None, named=None, migrations_dir=None):
        proc, trace, stdin_cap = self.start(
            bundle=bundle, named=named, migrations_dir=migrations_dir)
        out, err = proc.communicate(timeout=60)
        return proc.returncode, out, err, trace, stdin_cap

    @contextlib.contextmanager
    def held(self, label: str):
        ready = self.scratch / f'hold-{label}-ready'
        resume = self.scratch / f'hold-{label}-resume'
        hold = self.scratch / f'hold-{label}.py'
        hold.write_text(HOLD.format(ready=str(ready), resume=str(resume)), encoding='utf-8')
        python3 = self.bin / 'python3'
        python3.unlink()
        python3.write_text(
            '#!/usr/bin/env bash\n'
            'flags=()\n'
            'while [[ $# -gt 0 && $1 == -* ]]; do flags+=("$1"); shift; done\n'
            f'exec {sys.executable!r} "${{flags[@]}}" {str(hold)!r} "$@"\n',
            encoding='utf-8',
        )
        python3.chmod(0o755)
        try:
            yield ready, resume
        finally:
            python3.unlink()
            python3.symlink_to(sys.executable)

    def wait_for(self, predicate, description: str):
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if predicate():
                return
            time.sleep(0.02)
        self.fail('Timed out waiting for ' + description)

    def assertNoScratchLeak(self, text: str):
        for absolute in {str(self.scratch), str(self.scratch.resolve())}:
            self.assertNotIn(absolute, text, 'refusal leaked an absolute path')


class BootstrapCodeToctouTests(_FakePsqlHarness):
    """#556: db/__init__.py and db/bootstrap.py changed after check_release() never execute."""

    def test_bootstrap_py_tampered_after_check_never_runs(self):
        bundle, named = self.build_bundle('boot-tamper')
        marker = self.scratch / 'boot-marker'
        with self.held('boot-tamper') as (ready, resume):
            proc, trace, _ = self.start(bundle=bundle, named=named)
            self.wait_for(ready.exists, 'runner held after check_release')
            target = bundle / 'db/bootstrap.py'
            target.write_bytes(target.read_bytes() + f'\nopen({str(marker)!r}, "w").write("ran\\n")\n'.encode())
            resume.touch()
            out, err = proc.communicate(timeout=60)
        self.assertFalse(marker.exists(), 'tampered db/bootstrap.py ran: ' + out + err)
        self.assertNotEqual(proc.returncode, 0, out + err)
        self.assertFalse(trace.exists(), 'psql started after db/bootstrap.py changed')
        self.assertIn('migrate: REFUSED: bundle file db/bootstrap.py differs from its manifest digest\n', err)
        self.assertNoScratchLeak(err)

    def test_db_init_py_tampered_after_check_never_runs(self):
        bundle, named = self.build_bundle('init-tamper')
        marker = self.scratch / 'init-marker'
        with self.held('init-tamper') as (ready, resume):
            proc, trace, _ = self.start(bundle=bundle, named=named)
            self.wait_for(ready.exists, 'runner held after check_release')
            target = bundle / 'db/__init__.py'
            target.write_bytes(target.read_bytes() + f'\nopen({str(marker)!r}, "w").write("ran\\n")\n'.encode())
            resume.touch()
            out, err = proc.communicate(timeout=60)
        self.assertFalse(marker.exists(), 'tampered db/__init__.py ran: ' + out + err)
        self.assertNotEqual(proc.returncode, 0, out + err)
        self.assertFalse(trace.exists(), 'psql started after db/__init__.py changed')
        self.assertIn('migrate: REFUSED: bundle file db/__init__.py differs from its manifest digest\n', err)
        self.assertNoScratchLeak(err)

    def test_bootstrap_py_replaced_with_symlink_after_check_refuses(self):
        bundle, named = self.build_bundle('boot-symlink')
        marker = self.scratch / 'boot-link-marker'
        outside = self.scratch / 'outside-bootstrap.py'
        outside.write_bytes((bundle / 'db/bootstrap.py').read_bytes()
                            + f'\nopen({str(marker)!r}, "w").write("ran\\n")\n'.encode())
        with self.held('boot-symlink') as (ready, resume):
            proc, trace, _ = self.start(bundle=bundle, named=named)
            self.wait_for(ready.exists, 'runner held after check_release')
            (bundle / 'db/bootstrap.py').unlink()
            (bundle / 'db/bootstrap.py').symlink_to(outside)
            resume.touch()
            out, err = proc.communicate(timeout=60)
        self.assertFalse(marker.exists(), 'symlinked db/bootstrap.py ran: ' + out + err)
        self.assertNotEqual(proc.returncode, 0, out + err)
        self.assertFalse(trace.exists(), 'psql started after db/bootstrap.py became a link')
        self.assertIn('migrate: REFUSED: bundle path db/bootstrap.py is a link\n', err)
        self.assertNoScratchLeak(err)

    def test_db_dir_replaced_with_symlink_after_check_refuses(self):
        bundle, named = self.build_bundle('db-dir-symlink')
        marker = self.scratch / 'db-dir-marker'
        evil_db = self.scratch / 'evil-db'
        shutil.copytree(bundle / 'db', evil_db)
        (evil_db / 'bootstrap.py').write_bytes(
            (evil_db / 'bootstrap.py').read_bytes() + f'\nopen({str(marker)!r}, "w").write("ran\\n")\n'.encode()
        )
        with self.held('db-dir-symlink') as (ready, resume):
            proc, trace, _ = self.start(bundle=bundle, named=named)
            self.wait_for(ready.exists, 'runner held after check_release')
            shutil.rmtree(bundle / 'db')
            (bundle / 'db').symlink_to(evil_db)
            resume.touch()
            out, err = proc.communicate(timeout=60)
        self.assertFalse(marker.exists(), 'symlinked db/ ran: ' + out + err)
        self.assertNotEqual(proc.returncode, 0, out + err)
        self.assertFalse(trace.exists(), 'psql started after db/ became a link')
        self.assertIn('migrate: REFUSED: bundle path db is a link\n', err)
        self.assertNoScratchLeak(err)

    def test_planted_pycache_after_check_is_ignored(self):
        bundle, named = self.build_bundle('pycache-planted')
        marker = self.scratch / 'pyc-marker'
        with self.held('pycache-planted') as (ready, resume):
            proc, trace, _ = self.start(bundle=bundle, named=named)
            self.wait_for(ready.exists, 'runner held after check_release')
            cache_dir = bundle / 'db/__pycache__'
            cache_dir.mkdir()
            tag = sys.implementation.cache_tag
            st = (bundle / 'db/bootstrap.py').stat()
            evil_code = compile(f'open({str(marker)!r}, "w").write("pyc-ran\\n")\n',
                                str(bundle / 'db/bootstrap.py'), 'exec')
            pyc = importlib._bootstrap_external._code_to_timestamp_pyc(evil_code, int(st.st_mtime), st.st_size)
            (cache_dir / f'bootstrap.{tag}.pyc').write_bytes(pyc)
            resume.touch()
            out, err = proc.communicate(timeout=60)
        self.assertFalse(marker.exists(), 'planted pyc ran instead of verified bytes: ' + out + err)
        self.assertEqual(proc.returncode, 0, out + err)
        self.assertTrue(trace.exists(), 'valid bundle should run even if pyc was planted after check')

    def test_post_exec_loaded_code_mismatch_still_refuses_without_running_tampered_bytes(self):
        """Even if disk changes between pre-read and db/bootstrap.py's own read_bytes(), tampered code
        never executes and the post-exec checks on _LOADED_CODE / _LOADED_PACKAGE refuse."""
        migrate = _load_migrate_module()
        for rel in ('db/bootstrap.py', 'db/__init__.py'):
            with self.subTest(rel=rel):
                bundle, named = self.build_bundle('mid-exec-' + rel.replace('/', '-').replace('.', '-'))
                marker = self.scratch / ('mid-exec-marker-' + rel.replace('/', '-'))
                _, _, _, verified = migrate._check_release(bundle, named, bundle / 'db/migrations')
                real_read = migrate._read

                def racy_read(root, target_rel, *, _rel=rel, _bundle=bundle, _marker=marker):
                    data = real_read(root, target_rel)
                    if target_rel == _rel:
                        (_bundle / _rel).write_bytes(
                            data + f'\nopen({str(_marker)!r}, "w").write("ran\\n")\n'.encode()
                        )
                    return data

                with mock.patch.object(migrate, '_read', side_effect=racy_read):
                    with self.assertRaisesRegex(ValueError, re.escape(f'bundle file {rel} differs from its manifest digest')):
                        migrate._bootstrap(root=bundle, verified_files=verified)
                self.assertFalse(marker.exists(), f'tampered {rel} code executed during mid-exec race')

    def test_read_rejects_fifo_and_non_relative_paths(self):
        migrate = _load_migrate_module()
        bundle, _ = self.build_bundle('fifo-and-paths')
        fifo = bundle / 'db/bootstrap.py'
        fifo.unlink()
        os.mkfifo(fifo)
        with self.assertRaisesRegex(ValueError, r'bundle file db/bootstrap\.py cannot be read'):
            migrate._read(bundle, 'db/bootstrap.py')
        for bad in ('', '../escape', 'db/../db/bootstrap.py', 'db//bootstrap.py', '/etc/passwd'):
            with self.subTest(bad=bad):
                with self.assertRaisesRegex(ValueError, r'cannot be read'):
                    migrate._read(bundle, bad)


class BridgeSqlToctouTests(_FakePsqlHarness):
    """#556: db/bootstrap/pre0046_ri_always_v1.sql changed after check_release() never reaches psql."""

    def test_bridge_sql_tampered_after_check_never_reaches_psql(self):
        for label, prefix in (
            ('sql statement', b'CREATE TABLE public.planted_after_the_check (id int);\n'),
            ('psql shell escape', b'\\! echo pwned\n'),
        ):
            with self.subTest(label):
                slug = label.replace(' ', '-')
                bundle, named = self.build_bundle('bridge-' + slug, corpus=ROOT)
                bridge = bundle / 'db/bootstrap/pre0046_ri_always_v1.sql'
                with self.held('bridge-' + slug) as (ready, resume):
                    proc, trace, stdin_cap = self.start(bundle=bundle, named=named)
                    self.wait_for(ready.exists, 'runner held after check_release')
                    bridge.write_bytes(prefix + bridge.read_bytes())
                    resume.touch()
                    out, err = proc.communicate(timeout=90)
                self.assertNotEqual(proc.returncode, 0, out + err)
                self.assertFalse(trace.exists(), 'psql started after bridge SQL changed')
                self.assertFalse(stdin_cap.exists(), 'tampered bridge SQL reached psql stdin')
                self.assertIn(
                    'migrate: REFUSED: bundle file db/bootstrap/pre0046_ri_always_v1.sql differs from its manifest digest\n',
                    err,
                )
                self.assertNoScratchLeak(err)

    def test_bridge_sql_replaced_with_symlink_after_check_refuses(self):
        for label in ('file', 'dir'):
            with self.subTest(label=label):
                bundle, named = self.build_bundle('bridge-symlink-' + label, corpus=ROOT)
                bridge = bundle / 'db/bootstrap/pre0046_ri_always_v1.sql'
                outside_dir = self.scratch / ('outside-bridge-dir-' + label)
                outside_dir.mkdir()
                outside_file = outside_dir / 'pre0046_ri_always_v1.sql'
                outside_file.write_bytes(bridge.read_bytes())
                with self.held('bridge-symlink-' + label) as (ready, resume):
                    proc, trace, _ = self.start(bundle=bundle, named=named)
                    self.wait_for(ready.exists, 'runner held after check_release')
                    if label == 'file':
                        bridge.unlink()
                        bridge.symlink_to(outside_file)
                        expected_path = 'db/bootstrap/pre0046_ri_always_v1.sql'
                    else:
                        shutil.rmtree(bundle / 'db/bootstrap')
                        (bundle / 'db/bootstrap').symlink_to(outside_dir)
                        expected_path = 'db/bootstrap'
                    resume.touch()
                    out, err = proc.communicate(timeout=90)
                self.assertNotEqual(proc.returncode, 0, out + err)
                self.assertFalse(trace.exists(), 'psql started after bridge path became a link')
                self.assertIn(f'migrate: REFUSED: bundle path {expected_path} is a link\n', err)
                self.assertNoScratchLeak(err)

    def test_post_from_sources_bridge_digest_checks_refuse_tampered_metadata(self):
        migrate = _load_migrate_module()
        bundle, named = self.build_bundle('bridge-meta-checks', corpus=ROOT)
        _, _, migrations, verified = migrate._check_release(bundle, named, bundle / 'db/migrations')
        real_bootstrap = migrate._bootstrap(root=bundle, verified_files=verified)
        real_captured = real_bootstrap.from_sources(
            tuple(real_bootstrap.Source(m.name, m.version, m.source, m.sha) for m in migrations),
            ledger_mode='reconciled',
        )
        b = real_captured.bridge
        self.assertIsNotNone(b)
        bad_impl = real_bootstrap.Bridge(b.identity, b.source, b.sha, b.artifact_sha, '0' * 64, b.mode)
        bad_source = real_bootstrap.Bridge(b.identity, b.source + b'-- tampered\n', b.sha, b.artifact_sha,
                                           b.implementation_sha, b.mode)
        for label, fake_bridge, pattern in (
            ('implementation_sha mismatch', bad_impl, r'bundle file db/bootstrap\.py differs from its manifest digest'),
            ('source/sha mismatch', bad_source, r'bundle file db/bootstrap/pre0046_ri_always_v1\.sql differs from its manifest digest'),
        ):
            with self.subTest(label):
                fake_capture = real_bootstrap.Capture(real_captured.migrations, fake_bridge, real_captured.digest)
                fake_mod = mock.Mock(Source=real_bootstrap.Source, PRE47=real_bootstrap.PRE47,
                                     ledger_guard=real_bootstrap.ledger_guard)
                fake_mod.from_sources.return_value = fake_capture
                with mock.patch.object(migrate, '_bootstrap', return_value=fake_mod):
                    with self.assertRaisesRegex(ValueError, pattern):
                        migrate.script(migrations, root=bundle, verified_files=verified)

    def test_post_from_sources_artifact_sha_check_catches_mid_capture_bridge_race(self):
        """Even if the bridge file changes AFTER the pre-read check and BEFORE db/bootstrap.py's
        BRIDGE_PATH.read_bytes(), script() checks captured.bridge.artifact_sha against the manifest."""
        migrate = _load_migrate_module()
        bundle, named = self.build_bundle('bridge-mid-race', corpus=ROOT)
        _, _, migrations, verified = migrate._check_release(bundle, named, bundle / 'db/migrations')
        real_read = migrate._read

        def racy_read(root, rel):
            data = real_read(root, rel)
            if rel == 'db/bootstrap/pre0046_ri_always_v1.sql':
                (bundle / rel).write_bytes(b'CREATE TABLE public.mid_race_planted (id int);\n' + data)
            return data

        with mock.patch.object(migrate, '_read', side_effect=racy_read):
            with self.assertRaisesRegex(
                ValueError,
                r'bundle file db/bootstrap/pre0046_ri_always_v1\.sql differs from its manifest digest',
            ):
                migrate.script(migrations, root=bundle, verified_files=verified)

    def test_valid_full_corpus_bundle_passes_and_emits_verified_bridge_sql(self):
        bundle, named = self.build_bundle('valid-full', corpus=ROOT)
        version, sha = named.split('@')
        code, out, err, trace, stdin_cap = self.run_runner(bundle=bundle, named=named)
        self.assertEqual(code, 0, out + err)
        self.assertTrue(trace.exists(), 'valid bundle must dispatch psql')
        self.assertIn(f'migrate: bundle {version} manifest {sha} checked before connecting; nothing applied yet', out)
        payload = stdin_cap.read_bytes()
        expected_bridge_sha = hashlib.sha256((bundle / 'db/bootstrap/pre0046_ri_always_v1.sql').read_bytes()).hexdigest()
        self.assertIn(b'migrate: bootstrap captured ', payload)
        self.assertIn(expected_bridge_sha.encode('ascii'), payload)
        self.assertIn(f'migrate: bundle {version} manifest {sha} matches the verified ledger'.encode('ascii'), payload)


class BundleCorpusOtherRunnerTests(_FakePsqlHarness):
    """#998: another runner pointed at a bundle's corpus refuses before psql starts."""

    def test_repo_runner_pointed_at_bundle_corpus_without_release_bundle_refuses(self):
        bundle, _ = self.build_bundle('other-runner-no-name')
        code, out, err, trace, _ = self.run_runner(migrations_dir=bundle / 'db/migrations')
        self.assertNotEqual(code, 0, out + err)
        self.assertFalse(trace.exists(), 'repo runner dispatched psql on a bundle corpus without its name')
        self.assertTrue(err.startswith('migrate: REFUSED: '), err)
        self.assertIn("bundle's own infra/migrate.sh", err)
        self.assertNoScratchLeak(err)

    def test_repo_runner_pointed_at_bundle_corpus_with_release_bundle_refuses_clearly(self):
        bundle, named = self.build_bundle('other-runner-with-name')
        code, out, err, trace, _ = self.run_runner(
            migrations_dir=bundle / 'db/migrations', named=named)
        self.assertNotEqual(code, 0, out + err)
        self.assertFalse(trace.exists(), 'repo runner dispatched psql on a bundle corpus with RELEASE_BUNDLE')
        self.assertIn('MIGRATIONS_DIR is inside a release bundle', err)
        self.assertNotIn('no RELEASE_MANIFEST.json stands at the bundle root', err)
        self.assertNoScratchLeak(err)

    def test_repo_runner_pointed_at_bundle_via_symlinks_and_dotdot_refuses(self):
        bundle, _ = self.build_bundle('symlink-and-dotdot')
        link_migrations = self.scratch / 'link-to-bundle-migrations'
        link_migrations.symlink_to(bundle / 'db/migrations')
        link_db = self.scratch / 'link-to-bundle-db'
        link_db.symlink_to(bundle / 'db')
        broken_bundle, _ = self.build_bundle('broken-manifest-link')
        (broken_bundle / 'RELEASE_MANIFEST.json').unlink()
        (broken_bundle / 'RELEASE_MANIFEST.json').symlink_to(self.scratch / 'nonexistent-manifest')
        cases = (
            ('symlink to db/migrations', link_migrations),
            ('symlink to db + /migrations', link_db / 'migrations'),
            ('dotdot path', bundle / 'infra/../db/migrations'),
            ('dot suffix', bundle / 'db/migrations/.'),
            ('bundle db dir', bundle / 'db'),
            ('bundle root itself', bundle),
            ('dangling manifest symlink', broken_bundle / 'db/migrations'),
        )
        for label, target in cases:
            with self.subTest(label):
                code, out, err, trace, _ = self.run_runner(migrations_dir=target)
                self.assertNotEqual(code, 0, out + err)
                self.assertFalse(trace.exists(), f'repo runner applied bundle corpus via {label}')
                self.assertIn('MIGRATIONS_DIR is inside a release bundle', err)
                self.assertNoScratchLeak(err)

    def test_copied_runner_without_manifest_pointed_at_bundle_corpus_refuses(self):
        bundle, _ = self.build_bundle('copied-runner-target')
        standalone = self.scratch / 'standalone-runner'
        for rel in ('infra/migrate.sh', 'infra/migrate.py', 'db/__init__.py',
                    'db/bootstrap.py', 'db/bootstrap/pre0046_ri_always_v1.sql'):
            dst = standalone / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes((ROOT / rel).read_bytes())
        (standalone / 'infra/migrate.sh').chmod(0o755)
        code, out, err, trace, _ = self.run_runner(
            bundle=standalone, migrations_dir=bundle / 'db/migrations')
        self.assertNotEqual(code, 0, out + err)
        self.assertFalse(trace.exists(), 'standalone runner applied a bundle corpus unchecked')
        self.assertIn('MIGRATIONS_DIR is inside a release bundle', err)
        self.assertNoScratchLeak(err)

    def test_repo_runner_with_release_bundle_on_non_bundle_corpus_keeps_existing_refusal(self):
        _, named = self.build_bundle('for-name-only')
        for label, value in (('named', named), ('empty', '')):
            with self.subTest(label):
                code, out, err, trace, _ = self.run_runner(migrations_dir=self.corpus, named=value)
                self.assertNotEqual(code, 0, out + err)
                self.assertFalse(trace.exists())
                self.assertIn(
                    'migrate: REFUSED: RELEASE_BUNDLE is set but no RELEASE_MANIFEST.json stands at the bundle root\n',
                    err,
                )

    def test_repo_runner_on_plain_non_bundle_corpus_without_release_bundle_still_works(self):
        code, out, err, trace, stdin_cap = self.run_runner(migrations_dir=self.corpus)
        self.assertEqual(code, 0, out + err)
        self.assertTrue(trace.exists(), 'unbundled run on plain corpus must dispatch psql')
        self.assertIn('migrate: captured 2 migration files before connecting', out)
        self.assertIn(b'CREATE SCHEMA spine;', stdin_cap.read_bytes())

    def test_readme_documents_refusal_for_other_runner_pointed_at_bundle(self):
        readme = (ROOT / 'infra/README.md').read_text(encoding='utf-8')
        self.assertNotIn("The repository's runner pointed at\n  a bundle's corpus checks none of this.", readme)
        self.assertNotIn("The repository's runner pointed at a bundle's corpus checks none of this.", readme)
        self.assertIn('MIGRATIONS_DIR', readme)
        self.assertIn('refuses before connecting', readme)


if __name__ == '__main__':
    unittest.main(verbosity=2)
