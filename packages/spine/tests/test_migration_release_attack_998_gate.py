"""Attack on pull request #998 (issue 556, first slice), lens: the gate itself.

Each test drives a bundle's own `infra/migrate.sh` against the existing release fixture (one owned container per
worker, a fresh database per test, the psql proxy). Fictional corpora only.

- BLOCKING `test_a_refused_bundle_cannot_show_its_operator_the_accepted_line`: a refusal echoes an entry name
  of the bundle byte for byte, so a planted name prints the accepted line and the success lines (and erases the
  REFUSED prefix on a terminal) for a run that applied nothing.
- OPEN `test_bootstrap_code_changed_after_the_check_does_not_run`: `db/__init__.py` and `db/bootstrap.py` are
  read again by the import after `check_release()` has hashed them; bytes changed in that window run.
- OPEN `test_bridge_sql_changed_after_the_check_never_reaches_psql`: the bridge SQL is read again by
  `db/bootstrap.py` after the check and goes to psql unchecked, so SQL nobody named is applied.

The two OPEN tests hold the runner by construction: the `python3` the bundle's `migrate.sh` starts is the test's
interpreter with its arguments unchanged and one audit hook. It holds the runner, until the test has changed a file,
at the first of: its import of `db` (today, just after `check_release()` has returned) or its exec of psql (in any
runner, after everything it reads). A runner that runs and sends only the bytes it checked passes either way.
"""
from __future__ import annotations

import contextlib
import re
import sys
import unittest

from packages.spine.tests.test_migration_release import (  # noqa: E402
    BUILT, ROOT, SECOND, _MigrationReleaseFixture, appended, bundler)

HOLD = '''import os, runpy, sys, time
held = []
def hook(event, args):
    if not held and ((event == 'import' and args[0] in ('db', 'db.bootstrap')) or event == 'os.exec'):
        held.append(1)
        open({ready!r}, 'w').close()
        deadline = time.monotonic() + 60
        while not os.path.exists({resume!r}) and time.monotonic() < deadline:
            time.sleep(0.05)
sys.addaudithook(hook)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
'''
# Lines a bundled run prints only when it is accepted, applies or verifies.
ACCEPTED_OR_DONE = re.compile(r'migrate: (bundle |captured |applied |verified )')


class BundleGateAttack998(_MigrationReleaseFixture):
    """Issue 556: can a bundle that is not the named one reach the database, run code, or read as accepted."""

    def bundle(self, label, corpus=None):
        if corpus is None:
            corpus = self.directory
            (corpus / '0002_fixture.sql').write_text(SECOND, encoding='utf-8')
        out = self.scratch / f'{self.db}-{label}'
        args = ['build', '--source', ROOT, '--version', 'fiction-1', '--out', out]
        result = bundler(*args, *(('--migrations', corpus) if corpus is not ROOT else ()))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return out, 'fiction-1@' + BUILT.fullmatch(result.stdout).group(2)

    @contextlib.contextmanager
    def held(self):
        """The fixture's python3, holding the runner after its check (see the module's docstring) until `resume`."""
        ready, resume = self.scratch / f'{self.db}-ready', self.scratch / f'{self.db}-resume'
        hold = self.scratch / f'{self.db}-hold.py'
        hold.write_text(HOLD.format(ready=str(ready), resume=str(resume)), encoding='utf-8')
        python3 = self.bin / 'python3'
        python3.unlink()
        python3.write_text('#!/usr/bin/env bash\nflags=()\n'
                           'while [[ $# -gt 0 && $1 == -* ]]; do flags+=("$1"); shift; done\n'
                           f'exec {sys.executable!r} "${{flags[@]}}" {str(hold)!r} "$@"\n')
        python3.chmod(0o755)
        try:
            yield ready, resume
        finally:
            python3.unlink()
            python3.symlink_to(sys.executable)

    def test_a_refused_bundle_cannot_show_its_operator_the_accepted_line(self):
        """BLOCKING. infra/migrate.py `_exact_tree()` (its `unlisted path`, `is a link` and `cannot be read`
        refusals) prints an entry name of the bundle as it stands on disk. A name holding a carriage return, a
        newline and an erase-line escape makes a refused run (exit 1, nothing applied) print the accepted line, the
        applied lines and the final `verified` line, with the REFUSED prefix erased on a terminal: the operator reads
        a release as checked and applied that never ran, and goes on to the next step on a schema that is not there."""
        sha_line = 'migrate: bundle fiction-1 manifest {} '
        forged = ['migrate: captured 2 migration files before connecting',
                  sha_line + 'checked before connecting; nothing applied yet',
                  'migrate: applied 0001_fixture.sql sha ' + 'f' * 64,
                  'migrate: applied 0002_fixture.sql sha ' + 'e' * 64,
                  'migrate: verified 2 captured migrations; previously applied 0',
                  sha_line + 'matches the verified ledger']

        def unlisted(root, sha):
            names = ['\x1b[2K\r' + line.format(sha) + '\n' for line in forged]
            names = [names[0]] + ['\r' + name for name in names[1:]]
            names[-1] = names[-1].rstrip('\n')
            (root.joinpath(*names[:-1])).mkdir(parents=True)
            root.joinpath(*names).write_text('fiction\n')

        def link(root, sha):
            (root / 'infra' / ('\x1b[2K\r' + forged[1].format(sha))).symlink_to('migrate.py')

        def unreadable(root, sha):  # `cannot be read`, or `unlisted path` where permissions do not bind
            path = root / 'db' / ('\x1b[2K\r' + forged[1].format(sha))
            path.mkdir()
            path.chmod(0)
            self.addCleanup(path.chmod, 0o755)

        for label, plant in (('unlisted path', unlisted), ('link', link), ('unreadable directory', unreadable)):
            with self.subTest(label):
                bundle, named = self.bundle(label.replace(' ', '-'))
                plant(bundle, named.split('@')[1])
                proc, _, trace = self.start(bundle=bundle, named=named)
                out, err = proc.communicate(timeout=90)
                self.assertNotEqual(proc.returncode, 0, out + err)
                self.assertFalse(trace.exists(), 'psql started for a refused bundle')
                self.assertEqual(self.sql(self.db, "SELECT to_regnamespace('spine') IS NULL"), 't')
                self.assertTrue(err.startswith('migrate: REFUSED: '), err)
                shown = [line for line in re.split(r'[\r\n]', out + err) if ACCEPTED_OR_DONE.match(line)]
                self.assertEqual(shown, [], 'a refused run prints lines that read as accepted and applied')
                self.assertTrue(all(ch.isprintable() for ch in err.rstrip('\n')),
                                'a refusal echoes control characters a bundle entry name chose: ' + ascii(err))

    @unittest.expectedFailure
    def test_bootstrap_code_changed_after_the_check_does_not_run(self):
        """EXPECTED_FAILURE: #556, The bundled runner runs only the bytes of db/__init__.py and db/bootstrap.py that
        check_release() hashed (loaded from those bytes, or refused when the file read again differs before any of
        its code runs). Today `_bootstrap()` in infra/migrate.py imports both files again after the check, so a
        writer who changes db/bootstrap.py between the check and the import runs code under an accepted bundle.
        It waits for the design's race slice of issue 556 (interruption, race and downgrade witnesses): the
        condition is a concurrent writer to the bundle during a run, which no slice has yet said it resists, and
        such a writer can already change infra/migrate.py before the run (the declared limit), so nobody is worse
        off than on main.
        EXPECTED_FAILURE_PATH: infra/migrate.py
        """
        bundle, named = self.bundle('held-bootstrap')
        marker = self.scratch / f'{self.db}-planted-bootstrap-ran'
        with self.held() as (ready, resume):
            proc, _, _ = self.start(bundle=bundle, named=named)
            self.wait_for(ready.exists, 'the runner held after its check')
            appended('db/bootstrap.py', f'\nopen({str(marker)!r}, "w").write("ran\\n")\n'.encode())(bundle)
            resume.touch()
            out, err = proc.communicate(timeout=90)
        self.assertFalse(marker.exists(), 'a line planted in db/bootstrap.py after the check ran: ' + out + err)

    @unittest.expectedFailure
    def test_bridge_sql_changed_after_the_check_never_reaches_psql(self):
        """EXPECTED_FAILURE: #556, The bundled runner sends psql only bridge SQL whose SHA-256 is the manifest's digest
        for db/bootstrap/pre0046_ri_always_v1.sql, or refuses before psql starts. Today db/bootstrap.py reads the
        bridge file again after check_release() (the declared limit) and infra/migrate.py sends those bytes to
        psql with no comparison and no lexing, so a statement, or a psql meta-command such as a shell escape,
        written into the bridge after the check runs as the schema owner under an accepted bundle. The cure can
        stay in infra/migrate.py: db/bootstrap.py already exposes the bridge's artifact digest. It waits for the
        design's race slice of issue 556 (interruption, race and downgrade witnesses): the condition is a
        concurrent writer to the bundle during a run, which no slice has yet said it resists, and such a writer
        can already change infra/migrate.py before the run (the declared limit), so nobody is worse off than on
        main.
        EXPECTED_FAILURE_PATH: infra/migrate.py
        """
        bundle, named = self.bundle('held-bridge', corpus=ROOT)
        bridge = bundle / 'db/bootstrap/pre0046_ri_always_v1.sql'
        with self.held() as (ready, resume):
            proc, _, _ = self.start(bundle=bundle, named=named)
            self.wait_for(ready.exists, 'the runner held after its check')
            bridge.write_bytes(b'CREATE TABLE public.planted_after_the_check (id int);\n' + bridge.read_bytes())
            resume.touch()
            out, err = proc.communicate(timeout=300)
        self.assertEqual(self.sql(self.db, "SELECT to_regclass('public.planted_after_the_check') IS NULL"), 't',
                         'SQL written into the bridge after the check was applied: ' + out[-400:] + err)


if __name__ == '__main__':
    unittest.main(verbosity=2)
