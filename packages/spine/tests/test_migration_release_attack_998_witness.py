"""The attack on pull request #998 (issue 556, first slice), rounds one and two; lens: the witnesses and the operator.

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

    def test_an_edit_that_breaks_the_sql_is_refused_as_differing_from_the_manifest_by_name(self):
        """CURED in round two (OPEN in round one; attack on #998). A bundled
        migration edited after the build, by one byte, so that its SQL no
        longer lexes (its last semicolon made a colon) or its bytes no
        longer decode (its first byte made 0xff), is refused before psql
        starts as differing from the manifest, by name: `bundle migrations
        differ from the manifest (changed: 0002_fixture.sql)`. In round one
        it was refused with the SQL lexer's or the codec's words (`SQL
        statement missing terminal semicolon`; `'utf-8' codec can't decode
        byte 0xff in position 0: invalid start byte`), naming neither the
        file nor the manifest, because `check_release()` (infra/migrate.py)
        handed the corpus to `capture()` before comparing the digests. Round
        two compares each listed migration's SHA-256 with the manifest
        before `capture()` lexes it; this test is that comparison's witness
        (with the comparison removed, both subtests fail with round one's
        words). `refused()` also asserts a nonzero exit, no psql started and
        nothing applied.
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
        """OPEN (attack on #998, round one; still open in round two): a real
        defect that leaves nobody worse off than main, where every run is
        unchecked. The README's prerequisites tell her to "point `MIGRATIONS_DIR` at that release's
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
        `RELEASE_BUNDLE` set on the same road the run is refused, with
        `RELEASE_BUNDLE is set but no RELEASE_MANIFEST.json stands at the
        bundle root`. Round two's README says to run a bundle with its own
        `infra/migrate.sh` and `MIGRATIONS_DIR` unset, and that the
        repository's runner pointed at a bundle's corpus checks none of it;
        the description lists that as a limit. Still open in round two: on
        that road the corpus is applied with no check and no word about the
        bundle.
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
