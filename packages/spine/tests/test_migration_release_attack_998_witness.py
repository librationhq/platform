"""The attack on pull request #998 (issue 556, first slice), round one; lens: the witnesses and the operator.

Every finding drives the public entries an operator uses: the builder's command line
(`infra/release_bundle.py build`) and the bundle's own `infra/migrate.sh`, against the release module's
fresh fixture database. The state is held by construction (a bundle built by the change's own builder,
then one of its migrations changed on disk after the build), never by the machine's speed. The
fixture, its psql proxy and the change's own `bundle()` and `refused()` helpers are reused, not
copied: `refused()` asserts the refusal's words on stderr, a nonzero exit, no psql dispatched and
nothing applied.

Every name, version and value here is fictional.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_migration_release as release  # noqa: E402


class BundledMigrationEditedAfterTheBuild(release._MigrationReleaseFixture):
    """A bundled migration whose bytes change after the build, through the bundle's own runner."""

    bundle = release.ReleaseBundleRefusals.bundle
    refused = release.ReleaseBundleRefusals.refused

    @unittest.expectedFailure
    def test_an_edit_that_breaks_the_sql_is_refused_as_differing_from_the_manifest_by_name(self):
        """OPEN (attack on #998, round one): a real defect that leaves nobody
        worse off than main. The bundle is still refused before psql starts
        and nothing is applied; what fails is the refusal she reads. A
        bundled migration edited after the build, by one byte, so that its
        SQL no longer lexes (its last semicolon made a colon) or its bytes
        no longer decode (one byte made 0xff), is refused with the SQL
        lexer's or the codec's words: `SQL statement missing terminal
        semicolon`, or `'utf-8' codec can't decode byte 0xff in position 0:
        invalid start byte`. Neither names the file, and neither says that
        the bundle differs from its manifest. With the real corpus in the
        bundle, she cannot tell which file to look at, and the words point
        her at the reviewed SQL rather than at the copy in front of her.
        The runner held the answer: the manifest names every migration's
        SHA-256. The fault is the order in `check_release()`
        (infra/migrate.py): step 8 hands the files to `capture()`, which
        lexes each before the captured digests are compared with the
        manifest. The pull request's own description says that through
        the runner `changed` is reached by "bytes changed under a listed
        name"; for these edits it is not. The same order turns an unreadable
        bundled migration into `[Errno 13] Permission denied: '<absolute
        path>'`, where the description promises `bundle file <path> cannot
        be read` (not witnessed here: it depends on the user running the
        suite).
        EXPECTED_FAILURE: issue 556, the bundle check compares each listed migration's SHA-256 with the manifest before capture() lexes it, so an edited migration is refused as changed, by name, whatever the edit does to its SQL
        EXPECTED_FAILURE_PATH: infra/migrate.py
        """
        def colon(data):
            last = data.rindex(b';')
            return data[:last] + b':' + data[last + 1:]

        for label, edit in (('its last semicolon made a colon', colon),
                            ('its first byte made invalid UTF-8', lambda data: b'\xff' + data[1:])):
            with self.subTest(label):
                bundle, named = self.bundle(label.replace(' ', '-'))
                migration = bundle / 'db/migrations/0002_fixture.sql'
                migration.write_bytes(edit(migration.read_bytes()))
                self.refused('bundle migrations differ from the manifest (changed: 0002_fixture.sql)',
                             bundle, named)


class RepositoryRunnerPointedAtABundle(release._MigrationReleaseFixture):
    """The repository's own runner, its MIGRATIONS_DIR at a built bundle's corpus: the road the README names."""

    bundle = release.ReleaseBundleRefusals.bundle

    @unittest.expectedFailure
    def test_a_bundle_corpus_run_by_another_runner_without_its_name_is_not_applied_unchecked(self):
        """OPEN (attack on #998, round one): a real defect that leaves nobody
        worse off than main, where every run is unchecked. The README's
        prerequisites tell her to "point `MIGRATIONS_DIR` at that release's
        corpus", then to build the release as a bundle, and say that "runs
        without `RELEASE_BUNDLE` and without a manifest are unchanged". She
        builds a bundle and runs the runner she already has, the
        repository's `infra/migrate.sh`, with `MIGRATIONS_DIR` at the
        bundle's `db/migrations` and no `RELEASE_BUNDLE`. A manifest stands
        at the root of the bundle she is applying, but the runner looks for
        one only at its own root (`main()` in infra/migrate.py), so the
        bundle's corpus is applied with no check and the output never
        mentions the bundle: no `checked before connecting` line, no
        refusal. The change's own safety net, a bundle run without its name
        is refused, is bypassed on the road the README itself names. With
        `RELEASE_BUNDLE` set on the same road the run is refused, but with
        `RELEASE_BUNDLE is set but no RELEASE_MANIFEST.json stands at the
        bundle root`, while one does stand at the root of the bundle she
        named; the README never says that the bundle's own
        `infra/migrate.sh` must run it.
        EXPECTED_FAILURE: issue 556, a run whose MIGRATIONS_DIR is a release bundle's corpus is refused before psql starts unless that bundle's own runner runs it, named and checked (or the bundle is made mandatory, slice five)
        EXPECTED_FAILURE_PATH: infra/migrate.py
        EXPECTED_FAILURE_PATH: infra/README.md
        """
        bundle, _ = self.bundle('beside-the-repository')
        proc, _, trace = self.start(migrations_dir=bundle / 'db/migrations')
        out, err = proc.communicate(timeout=90)
        self.assertFalse(trace.exists(), "the repository's runner applied a bundle's corpus unchecked:\n" + out)
        self.assertNotEqual(proc.returncode, 0, out + err)
        self.assertEqual(self.sql(self.db, "SELECT to_regnamespace('spine') IS NULL"), 't')


if __name__ == '__main__':
    unittest.main()
