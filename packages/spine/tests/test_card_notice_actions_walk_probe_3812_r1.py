"""PR #3812 Round 1 standing-mark new-road probe (#812 test_0s).

PR #3812 edits `packages/spine/tests/test_completion_walk.py` (`SCREENS`),
which is named in `EXPECTED_FAILURE_PATH` of standing mark
`test_0s_a_route_named_only_in_a_display_prop` (#812). Under `REVIEW.md`
line 111 and `3_Engineering.md` section 4, this probe drives the mark's
exact condition through the new `CardNoticeActions.tsx` door added to
`SCREENS`: a display-only `url={...}` prop on a component that never
fetches it is falsely counted as a `POST` call because `CardNoticeActions.tsx`
defines `postAction(url, ...)` and calls `postAction(url, ...)`.
"""
import pathlib
import sys
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine.tests import walk_case as case  # noqa: E402


class CardNoticeActionsStandingMarkProbe(unittest.TestCase):
    def test_display_only_url_prop_on_CardNoticeActions_is_not_counted_as_post_call(self):
        cna_path = case.REPO / "web" / "src" / "console" / "CardNoticeActions.tsx"
        src = cna_path.read_text(encoding="utf-8")
        target = "const url = `/api/console/cards/${encodeURIComponent(cardId)}/corrections`"
        self.assertIn(target, src)
        mutated = src.replace(
            target,
            "const url = `/api/console/cards/${encodeURIComponent(cardId)}/reopen`",
            1,
        ).replace(
            "<RecordCorrectionAct",
            "<DisplayOnly url={`/api/console/cards/${encodeURIComponent(cardId)}/corrections`} />\n"
            "          <RecordCorrectionAct",
            1,
        )
        calls = {f"{m} {t}" for m, t in case.screen_calls(mutated)}
        self.assertNotIn(
            "POST /api/console/cards/{}/corrections",
            calls,
            "#812 step 0s display-prop bypass reached through CardNoticeActions.tsx",
        )


if __name__ == "__main__":
    unittest.main()
