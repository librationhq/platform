"""Attack on #968 round three at 2ff994f2: the console reason check, driven from outside.

Each case is a fictional edit of CaseRoom's refusal act, read by the check
exactly as the head's own witnesses read one (`_panel_source` patched). The
reviewer compiled every edited panel with the locked TypeScript 5.9.3 (strict,
noUnusedLocals), rendered it in jsdom with CaseRoom's own Vitest file and held
the act: the findings comment on #968 records what the control did. An edit
that no longer finds its anchor raises LookupError, so no case can pass by
missing its text. Hand-run:
`python3 -m unittest packages.spine.tests.test_reason_visible_attack_968_r3 -v`.
"""
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_reason_visible as rv  # noqa: E402

PANEL = "CaseRoom.tsx"
DRAFT = "  const [reason, setReason] = useDraft(`reject:${n.notice_id}`)\n"
GATE = "  const ready = hasVisibleCharacter(reason) && !sending\n"
#: Arms on any character at all: U+200B has length one.
ANY = "  const ready = String(reason).length > 0 && !sending\n"
END = "\nexport function CaseRoom("


def _refusal(rewrite):
    """CaseRoom with its refusal act (from its draft to the page component)
    rewritten by `rewrite`, and that act's gate made to arm on any character."""
    source = rv._panel_source(PANEL)
    start = source.find(DRAFT)
    end = source.find(END, start)
    if source.count(DRAFT) != 1 or end < 0 or source[start:end].count(GATE) != 1:
        raise LookupError(f"{PANEL} no longer has one refusal draft and gate")
    act = rewrite(source[start:end]).replace(GATE, ANY)
    if act.count(ANY) != 1:
        raise LookupError("the rewrite moved the refusal's gate")
    return source[:start] + act + source[end:]


def _check(source):
    """Run the head's own arming tooth with the panel read as `source`."""
    read = rv._panel_source
    with patch.object(rv, "_panel_source",
                      side_effect=lambda name: source if name == PANEL else read(name)):
        rv.ConsoleGateIsShared(
            "test_every_control_that_ARMS_an_act_routes_through_the_gate"
        ).test_every_control_that_ARMS_an_act_routes_through_the_gate()


class TheActInventoryIsKeyedOnASpelling(unittest.TestCase):
    def test_the_refusal_as_written_today_is_refused_when_ungated(self):
        """The control: the same ungated gate in the act as written today is
        refused, so a pass below is about the rewrite alone."""
        source = _refusal(lambda act: act)
        with self.assertRaises(AssertionError):
            _check(source)

    @unittest.expectedFailure
    def test_OPEN_a_reason_state_whose_setter_is_named_otherwise_is_still_an_act(self):
        """OPEN (pre-existing: main `052ad8b9` and round two `00b80f97` pass it
        the same way; the census marker `_REASON_STATE` needs `set…` too). The
        refusal act names its setter `changeReason`. The inventory counts a
        reason state only as `[reason, set…]`, so the act is not counted, its
        control is never read, and CaseRoom passes on its other act. Rendered,
        the refusal arms on U+200B and the hold posts it.
        EXPECTED_FAILURE: the reason check counts every act that holds a typed `reason` in state, whatever its setter is named, or refuses the panel.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_reason_visible.py
        """
        source = _refusal(lambda act: act.replace("setReason", "changeReason"))
        with self.assertRaises((AssertionError, ValueError)):
            _check(source)

    @unittest.expectedFailure
    def test_OPEN_a_reason_state_destructured_as_an_object_is_still_an_act(self):
        """OPEN (pre-existing, as above). The refusal act writes
        `const { 0: reason, 1: setReason } = useDraft(…)`. The inventory reads
        only an array pattern, so the act is not counted and CaseRoom passes
        on its other act. Rendered, the refusal arms on U+200B and the hold
        posts it.
        EXPECTED_FAILURE: the reason check counts every act that holds a typed `reason` in state, whatever pattern destructures it, or refuses the panel.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_reason_visible.py
        """
        source = _refusal(lambda act: act.replace(
            "const [reason, setReason] = useDraft(", "const { 0: reason, 1: setReason } = useDraft("))
        with self.assertRaises((AssertionError, ValueError)):
            _check(source)


if __name__ == "__main__":
    unittest.main()
