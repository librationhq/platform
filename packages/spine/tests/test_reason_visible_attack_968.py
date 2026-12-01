"""Attack on #968 at 250ace44: the console reason check, driven from outside.

Each case is a fictional edit of a real acting panel, read by the check exactly
as the head's own witnesses read one (`_panel_source` patched). The reviewer
compiled every edited panel with the locked TypeScript 5.9.3 (strict,
noUnusedLocals), rendered it in jsdom with the panel's own Vitest file and held
its act: the findings comment on #968 records what each control did. An edit
that no longer finds its anchor raises LookupError, so no case can pass by
missing its text. Hand-run:
`python3 -m unittest packages.spine.tests.test_reason_visible_attack_968 -v`.
"""
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_reason_visible as rv  # noqa: E402

REACT = "import { useCallback, useEffect, useRef, useState } from 'react'"
REACT_MEMO = "import { memo, useCallback, useEffect, useRef, useState } from 'react'"
REFUSE_DRAFT = "  const [reason, setReason] = useDraft(`reject:${n.notice_id}`)\n"


def _refuse_gate():
    """Find the refusal's gate by its draft key across pending-state changes."""
    source = rv._panel_source("CaseRoom.tsx")
    _, draft, tail = source.partition(REFUSE_DRAFT)
    panel, boundary, _ = tail.partition("\nexport function CaseRoom(")
    gate = "  const ready = hasVisibleCharacter(reason) && !sending\n"
    if source.count(REFUSE_DRAFT) != 1 or not boundary or panel.count(gate) != 1:
        raise LookupError("CaseRoom.tsx no longer has one ready gate after the refusal draft")
    return draft + panel[:panel.index(gate) + len(gate)]


REFUSE_GATE = _refuse_gate()
#: Arms on any character at all: U+200B has length one.
REFUSE_ANY = REFUSE_GATE.replace(
    "hasVisibleCharacter(reason) && !sending", "String(reason).length > 0 && !sending")
REFUSE_HEAD = ("function RefusePanel(\n  { n, seat, onRefused }:\n"
               "  { n: CardNotice; seat: Seat | null; onRefused: () => void },\n) {")
REFUSE_TAIL = "    </div>\n  )\n}\n\nexport function CaseRoom("
REASSIGN_HEAD = ("function ReassignAct(\n  { a, seat, onActed }:\n"
                 "  { a: DispatchAssignment; seat: Seat; onActed: () => void },\n) {")
REASSIGN_TAIL = "    </div>\n  )\n}\n\n/** THE WORK CLOCK STARTS"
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


class AnActTheReaderCannotSeeIsNotCertified(unittest.TestCase):
    def test_an_act_declared_outside_the_readers_two_shapes_is_read_or_refused(self):
        """BLOCKING (250ace44). `panelArming` registers a component only for a
        top-level function declaration or a top-level `const` whose
        initializer is an arrow or function expression. An act wrapped in
        `memo(...)` or declared with `let` is not a component to it, so its
        controls are never read; the panel's other act keeps `acts` above
        zero and the panel passes. Main (`0b85c7d4`) reads each of these
        blocks and refuses it. Compiled and held, each edited act arms on a
        zero-width space and posts it as the operator's reason.
        Issue 462's done: an atom it cannot read is refused, not certified.
        """
        cases = {
            "CaseRoom refusal in memo()": ("CaseRoom.tsx", (
                (REACT, REACT_MEMO),
                (REFUSE_HEAD, REFUSE_HEAD.replace("function RefusePanel(",
                                                  "const RefusePanel = memo(function RefusePanel(")),
                (REFUSE_TAIL, REFUSE_TAIL.replace("  )\n}\n", "  )\n})\n")),
                (REFUSE_GATE, REFUSE_ANY))),
            "CaseRoom refusal as a let": ("CaseRoom.tsx", (
                (REFUSE_HEAD, REFUSE_HEAD.replace("function RefusePanel(",
                                                  "let RefusePanel = function RefusePanel(")),
                (REFUSE_GATE, REFUSE_ANY))),
            "Dispatch reassignment in memo()": ("Dispatch.tsx", (
                (REACT, REACT_MEMO),
                (REASSIGN_HEAD, REASSIGN_HEAD.replace("function ReassignAct(",
                                                      "const ReassignAct = memo(function ReassignAct(")),
                (REASSIGN_TAIL, REASSIGN_TAIL.replace("  )\n}\n", "  )\n})\n")),
                (REASSIGN_GATE, REASSIGN_ANY))),
        }
        for name, (panel, edits) in cases.items():
            with self.subTest(name):
                source = _edited(panel, *edits)
                with self.assertRaises((AssertionError, ValueError)):
                    _check(panel, source)

    def test_the_same_ungated_act_as_a_plain_function_is_refused(self):
        """The control: the identical ungated gate in the act as it is written
        today is refused, so a pass above is about the wrapper alone."""
        source = _edited("CaseRoom.tsx", (REFUSE_GATE, REFUSE_ANY))
        with self.assertRaises(AssertionError):
            _check("CaseRoom.tsx", source)


class ThePredicateCallIsReadInItsOwnScope(unittest.TestCase):
    def test_a_hold_components_own_reason_is_not_the_acts_posted_reason(self):
        """BLOCKING (250ace44). Holds' hold component takes a `reason` prop and
        arms on `hasVisibleCharacter(reason)`; the act passes it `label`, a
        build-authored string that is never empty. `condition` records the
        predicate's argument by its spelling in the hold component's scope,
        so it is taken for the act's posted `reason`. Main resolves the prop
        to `label` and refuses. Holds' own 'a ZWSP is not a reason' test
        fails on this panel: the button arms on U+200B and posts it."""
        source = _edited(
            "Holds.tsx",
            ("  { ready, label, small, weightId, onCommit, children }:\n"
             "  { ready: boolean; label: string; small: string; weightId: string\n",
             "  { reason, label, small, weightId, onCommit, children }:\n"
             "  { reason: string; label: string; small: string; weightId: string\n"),
            ("    if (!ready || timer.current !== null) return\n",
             "    if (!hasVisibleCharacter(reason) || timer.current !== null) return\n"),
            ("        disabled={!ready}\n        aria-describedby={weightId}",
             "        disabled={!hasVisibleCharacter(reason)}\n        aria-describedby={weightId}"),
            ("  const ready = hasVisibleCharacter(reason) && !sending\n", ""),
            ("      <HoldToSign\n        ready={ready}\n        label={label}",
             "      <HoldToSign\n        reason={label}\n        label={label}"))
        with self.assertRaises((AssertionError, ValueError)):
            _check("Holds.tsx", source)

    def test_a_local_function_named_like_the_predicate_is_not_the_predicate(self):
        """BLOCKING (250ace44), the same fault on the callee. The refusal act
        declares `const hasVisibleCharacter = (s: string) => s.length > 0`
        and gates on it. `predicateName` matches the spelling and certifies
        it; main substitutes the local `const` and refuses. Compiled and held,
        the refusal arms on U+200B and posts it."""
        source = _edited("CaseRoom.tsx", (REFUSE_GATE, REFUSE_GATE.replace(
            "  const ready = ",
            "  const hasVisibleCharacter = (s: string) => s.length > 0\n  const ready = ")))
        with self.assertRaises((AssertionError, ValueError)):
            _check("CaseRoom.tsx", source)


class OpenLimitsOfTheArmingRead(unittest.TestCase):
    @unittest.expectedFailure
    def test_OPEN_a_hold_component_that_assigns_its_prop_is_not_certified(self):
        """OPEN (pre-existing: main certifies it the same way). Holds' hold
        component runs `ready ||= label !== ''` before rendering, so its
        button arms on any reason; the check maps the prop to the act's
        gated `ready` as if a parameter could not be assigned. Holds' own
        'a ZWSP is not a reason' test fails on this panel.
        EXPECTED_FAILURE: #1192, the reason check refuses or resolves a hold component's prop that the component assigns.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_reason_visible.py
        """
        source = _edited("Holds.tsx", (
            "  const [holding, setHolding] = useState(false)\n"
            "  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n",
            "  ready ||= label !== ''\n"
            "  const [holding, setHolding] = useState(false)\n"
            "  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)\n"))
        with self.assertRaises((AssertionError, ValueError)):
            _check("Holds.tsx", source)

    @unittest.expectedFailure
    def test_OPEN_a_second_control_that_commits_without_the_gate_is_not_certified(self):
        """OPEN (pre-existing: main certifies it the same way, and named it a
        ceiling). Quarantine's act gains a second button, `disabled={sending}`,
        whose click runs the same commit. An act passes when any one control
        is gated, so the ungated one is never asked about. Rendered, it is
        armed on U+200B and posts it.
        EXPECTED_FAILURE: #1193, the reason check requires every control that can commit an act to be armed only through the gate.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_reason_visible.py
        """
        old = ('          <span className="holdring" data-safety-motion aria-hidden="true" />\n'
               '        </button>\n')
        source = _edited("Quarantine.tsx", (old, old
            + '        <button type="button" className="quiet" disabled={sending} onClick={commit}>\n'
              '          Put it back now\n        </button>\n'))
        with self.assertRaises((AssertionError, ValueError)):
            _check("Quarantine.tsx", source)


if __name__ == "__main__":
    unittest.main()
