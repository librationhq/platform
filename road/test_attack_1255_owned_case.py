#!/usr/bin/env python3
"""Attack witness for PR #1255: road/test_checks.py `owned()` omits `-c core.ignorecase=false`.

GitHub evaluates `.github/CODEOWNERS` in exact letter case (as `codeowners_reading` at
`road/test_checks.py:2631` and `owned_by_codeowners` at `road/test_road.py:218` enforce).
Because PR #1255's new helper `owned()` (`road/test_checks.py:95-103`) runs `git check-ignore`
without `-c core.ignorecase=false`, any environment where `core.ignorecase=true` (the default
written by `git init` on macOS APFS, the agents' own folding filesystem) matches CODEOWNERS
patterns case-insensitively:
1. `owned()` falsely reports unowned case-twins of founder wall paths as owned by CODEOWNERS.
2. PR #1255's new `#721` wall-folder regression test fails open on a wrong-case CODEOWNERS
   pattern (`/SHEETS` instead of `/sheets`), silently passing when GitHub would not ask the
   founder for review.
"""
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import codeowners  # noqa: E402
import test_checks  # noqa: E402


class OwnedCaseSensitivityAttack(unittest.TestCase):
    """Witnesses for `test_checks.owned()` under `core.ignorecase=true` (macOS APFS default)."""

    def _ignorecase_env(self):
        env = dict(os.environ)
        env["GIT_CONFIG_COUNT"] = "1"
        env["GIT_CONFIG_KEY_0"] = "core.ignorecase"
        env["GIT_CONFIG_VALUE_0"] = "true"
        return env

    def test_owned_matches_codeowners_in_exact_letter_case_even_when_core_ignorecase_is_true(self):
        exact = ["sheets", "road/tier.py", "CLAUDE.md", "3_Engineering.md", "x/MY_DOSSIER.md"]
        twins = ["Sheets", "Road/tier.py", "claude.md", "3_engineering.md", "x/my_dossier.md"]
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, self._ignorecase_env(), clear=True):
            got = test_checks.owned(os.path.join(tmp, "owners"), exact + twins)
        self.assertEqual(
            got,
            set(exact),
            "owned() must match CODEOWNERS in exact letter case as GitHub does; "
            f"case-twins falsely treated as owned: {sorted(got - set(exact))}",
        )

    def test_wall_folder_regression_catches_wrong_case_codeowners_pattern_under_ignorecase(self):
        real_render = codeowners.render

        def broken_case_render(m):
            rendered = real_render(m)
            broken = rendered.replace("/sheets ", "/SHEETS ", 1)
            assert broken != rendered, "expected `/sheets ` entry in rendered CODEOWNERS"
            return broken

        suite = unittest.TestSuite([
            test_checks.Fast(
                "test_a_file_named_like_a_folder_that_holds_a_wall_is_weighed_as_that_wall_and_its_twin_refused"
            )
        ])
        result = unittest.TestResult()
        with patch.dict(os.environ, self._ignorecase_env(), clear=True), \
                patch.object(codeowners, "render", side_effect=broken_case_render):
            suite.run(result)
        self.assertFalse(
            result.wasSuccessful(),
            "PR #1255's wall-folder regression test silently passed under core.ignorecase=true "
            "even though codeowners.render() emitted `/SHEETS` instead of `/sheets`.",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
