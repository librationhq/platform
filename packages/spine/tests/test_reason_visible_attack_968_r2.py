"""Attack on #968 round two at 00b80f97: the console reason check, driven from outside.

Each case is a fictional edit of a real acting panel, read by the check exactly
as the head's own witnesses read one (`_panel_source` patched). The reviewer
compiled every edited panel with the locked TypeScript 5.9.3 (strict,
noUnusedLocals), rendered it in jsdom with the panel's own Vitest file and held
its act: the findings comment on #968 records what each control did. An edit
that no longer finds its anchor raises LookupError, so no case can pass by
missing its text. Hand-run:
`python3 -m unittest packages.spine.tests.test_reason_visible_attack_968_r2 -v`.
"""
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_reason_visible as rv  # noqa: E402

TUPLE = "[string, (value: string) => void]"
REFUSE_DRAFT = "  const [reason, setReason] = useDraft(`reject:${n.notice_id}`)\n"
#: CaseRoom's second act, from its draft to its gate (the first act's gate
#: line is identical, so the anchor carries the act's own draft key).
REFUSE_GATE = (
    REFUSE_DRAFT
    + "  const answer = useAct(setReason)\n"
    "  const [holding, setHolding] = useState(false)\n"
    "  const [sending, setSending] = useState(false)\n"
    "  const [refused, setRefused] = useState<string | null>(null)\n"
    "  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n"
    "\n"
    "  const ready = hasVisibleCharacter(reason) && !sending\n")
#: Arms on any character at all: U+200B has length one.
REFUSE_ANY = REFUSE_GATE.replace(
    "hasVisibleCharacter(reason) && !sending", "String(reason).length > 0 && !sending")
REASSIGN_DRAFT = "  const [reason, setReason] = useDraft(`reassign:${a.assignment_id}`)\n"
REASSIGN_GATE = "const ready = hasVisibleCharacter(reason)\n    && hasVisibleCharacter(assignee)"
REASSIGN_ANY = "const ready = String(reason).length > 0\n    && hasVisibleCharacter(assignee)"


def _edited(panel, *edits):
    source = rv._panel_source(panel)
    for old, new in edits:
        if source.count(old) != 1:
            raise LookupError(f"{panel} no longer carries {old.strip()[:60]!r} once")
        source = source.replace(old, new)
    return source


def _check(panel, source):
    """Run the head's own arming tooth with `panel` read as `source`."""
    read = rv._panel_source
    with patch.object(rv, "_panel_source",
                      side_effect=lambda name: source if name == panel else read(name)):
        rv.ConsoleGateIsShared(
            "test_every_control_that_ARMS_an_act_routes_through_the_gate"
        ).test_every_control_that_ARMS_an_act_routes_through_the_gate()


def _asserted(draft, how):
    call = draft.split(" = ", 1)[1].rstrip("\n")
    return draft.replace(call, {"as": f"{call} as {TUPLE}", "non-null": f"{call}!",
                                "satisfies": f"{call} satisfies {TUPLE}",
                                "parenthesised": f"({call})"}[how])


class AnActWhoseReasonHookIsAssertedIsReadOrRefused(unittest.TestCase):
    def test_a_reason_hook_with_a_type_assertion_still_makes_an_act(self):
        """BLOCKING (00b80f97). `reasonBinding` counts an act only where the
        `[reason, set…]` initializer is itself the `useState`/`useDraft`
        call. Written `useDraft(…) as [string, (value: string) => void]`,
        `useDraft(…)!` or `useDraft(…) satisfies …`, the initializer is an
        assertion around that call, so the component holds no reason, it is
        not an act and its controls are never read; the panel's other act
        keeps the one-act floor met. `_REASON_STATE`, the census marker,
        still matches each line. Main (`42621c2a`) and round one
        (`250ace44`) read each act and refuse it. Compiled and held, each
        edited act arms on a zero-width space and posts it.
        """
        cases = {
            "CaseRoom refusal, as": ("CaseRoom.tsx", REFUSE_DRAFT, "as", (REFUSE_GATE, REFUSE_ANY)),
            "CaseRoom refusal, non-null": ("CaseRoom.tsx", REFUSE_DRAFT, "non-null", (REFUSE_GATE, REFUSE_ANY)),
            "CaseRoom refusal, satisfies": ("CaseRoom.tsx", REFUSE_DRAFT, "satisfies", (REFUSE_GATE, REFUSE_ANY)),
            "Dispatch reassignment, as": ("Dispatch.tsx", REASSIGN_DRAFT, "as", (REASSIGN_GATE, REASSIGN_ANY)),
        }
        for name, (panel, draft, how, ungate) in cases.items():
            with self.subTest(name):
                source = _edited(panel, ungate, (draft, _asserted(draft, how)))
                with self.assertRaises((AssertionError, ValueError)):
                    _check(panel, source)

    def test_the_same_ungated_acts_with_a_plain_hook_are_refused(self):
        """The control: the identical ungated gates with the hook written as
        the panels write it today are refused, so a pass above is about the
        assertion alone."""
        for panel, ungate in (("CaseRoom.tsx", (REFUSE_GATE, REFUSE_ANY)),
                              ("Dispatch.tsx", (REASSIGN_GATE, REASSIGN_ANY))):
            with self.subTest(panel):
                source = _edited(panel, ungate)
                with self.assertRaises(AssertionError):
                    _check(panel, source)

    @unittest.expectedFailure
    def test_OPEN_a_parenthesised_reason_hook_still_makes_an_act(self):
        """OPEN (pre-existing: main and round one miss it the same way, since
        `_REASON_STATE` needs `= use…` directly). The refusal act writes its
        hook `(useDraft(…))` and arms on any character; the act is not
        counted and the panel passes on its other act.
        EXPECTED_FAILURE: the reason check counts every `[reason, set…]` declaration initialized through `useState` or `useDraft`, whatever wraps the call, or refuses the panel.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_reason_visible.py
        """
        source = _edited("CaseRoom.tsx", (REFUSE_GATE, REFUSE_ANY),
                         (REFUSE_DRAFT, _asserted(REFUSE_DRAFT, "parenthesised")))
        with self.assertRaises((AssertionError, ValueError)):
            _check("CaseRoom.tsx", source)


if __name__ == "__main__":
    unittest.main()
