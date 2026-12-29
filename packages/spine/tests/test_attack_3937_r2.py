"""A connection to Docker that is cut before the first migration file starts must stop the build of the test database.

The Docker CLI then answers exit 0 and not a word: nothing has run in the container. Taken for success, that would keep a
template which lacks every file of the command. No database is needed to show it."""
import subprocess
import unittest
from unittest import mock

from packages.spine.tests import db_util


class CutBeforeTheFirstFile(unittest.TestCase):
    def test_exit_0_and_not_a_word_stops_the_build(self):
        cut = subprocess.CompletedProcess([], 0, b"", b"")
        with mock.patch.object(db_util, "_run", return_value=cut), self.assertRaises(RuntimeError):
            db_util._apply("a" * 64, [(b"CREATE TABLE public.t ();", "0047_x.sql failed: ")])


if __name__ == "__main__":
    unittest.main()
