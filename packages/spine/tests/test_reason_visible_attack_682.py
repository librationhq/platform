"""Attack on #682 at ce81c0db: the console reason check, driven from outside.

Each case below is a fictional edit of the real Quarantine panel, read by the
check exactly as the head's own witnesses read one (`_panel_source` patched).
The reviewer compiled every edited panel with the locked TypeScript 5.9.3
(strict, noUnusedLocals), rendered it in jsdom and held its act: the findings
comment on #682 records what each control did and what the route answered.
Hand-run: `python3 -m unittest packages.spine.tests.test_reason_visible_attack_682 -v`.
"""
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_reason_visible as rv  # noqa: E402

PANEL = "Quarantine.tsx"
GATE = "  const ready = hasVisibleCharacter(reason) && !sending\n"
#: Arms on any character at all: U+200B has length one.
ANY_CHARACTER = "  let ready = String(reason).length > 0 && !sending\n"
SENT = "          body: JSON.stringify({ reason }),\n"


def _effect(declaration, use):
    return ("  useEffect(() => {\n    %s\n    if (%s) setRefused(null)\n"
            "  }, [reason])\n" % (declaration, use))


def _edited(old, new):
    source = rv._panel_source(PANEL)
    if source.count(old) != 1:
        raise AssertionError(f"{PANEL} no longer carries {old.strip()!r} once")
    return source.replace(old, new)


def _check(source):
    """Run the head's own arming tooth with PANEL read as `source`."""
    read = rv._panel_source
    with patch.object(rv, "_panel_source",
                      side_effect=lambda name: source if name == PANEL else read(name)):
        rv.ConsoleGateIsShared(
            "test_every_control_that_ARMS_an_act_routes_through_the_gate"
        ).test_every_control_that_ARMS_an_act_routes_through_the_gate()


class TheReadIsResolvedInItsOwnScope(unittest.TestCase):
    def test_a_const_in_an_inner_scope_never_gates_the_control_outside_it(self):
        """BLOCKING (round three, ce81c0db). `disabled={!ready}` reads the
        outer `let ready`, which arms on any character; a `const ready` of
        the same name inside an effect asks the shared predicate and gates
        nothing. The check inlines the inner const at the outer read and
        certifies the act. Compiled and held, each edited panel arms on a
        zero-width space and posts it; the route answers 422.
        The typed and two-declarator spellings are refused on main
        (`1355cf00`) and certified at the head, because the TypeScript
        reader now records every `const` in the block, at any depth. The
        plain spelling is certified on main too: the same fault, kept.
        Issue 462's done: an atom it cannot read is refused, not certified.
        """
        cases = {
            "typed const (refused on main)": "const ready: boolean = hasVisibleCharacter(reason)",
            "two declarators (refused on main)": "const seen = 0, ready = hasVisibleCharacter(reason)",
            "plain const (certified on main too)": "const ready = hasVisibleCharacter(reason)",
        }
        for name, declaration in cases.items():
            use = "ready && seen === 0" if "seen" in declaration else "ready"
            with self.subTest(name):
                with self.assertRaises(AssertionError):
                    _check(_edited(GATE, ANY_CHARACTER + _effect(declaration, use)))

    def test_the_same_effect_beside_the_real_gate_is_still_certified(self):
        """The control for the case above: the identical effect, its const
        named apart, beside the panel's real gate. The edit parses and the
        gate is read, so a refusal above is about the shadowed read alone."""
        _check(_edited(GATE, GATE + _effect(
            "const shown: boolean = hasVisibleCharacter(reason)", "shown")))


class ThePostedReasonIsTheOperatorsBinding(unittest.TestCase):
    @unittest.expectedFailure
    def test_OPEN_a_posted_reason_from_another_binding_is_not_certified(self):
        """OPEN (pre-existing: main certifies it the same way, and this
        change does not touch `sent_reasons`). The act posts the row's own
        machine sentence through an arrow whose parameter is named `reason`;
        the gate asks about the operator's typed `reason`. `_SENT_REASON`
        reads the key's spelling and certifies the act. Rendered and held
        with a typed reason, the panel posted `q.reason`, so the route would
        seal the machine's sentence as the operator's explanation.
        EXPECTED_FAILURE: the reason check reads which binding a posted `reason` property carries, not only the spelling of its key.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_reason_visible.py
        """
        with self.assertRaises(AssertionError):
            _check(_edited(SENT, "          body: JSON.stringify("
                                 "(({ reason }: Quarantined) => ({ reason }))(q)),\n"))


class AMetaPropertyIsNotAValueReference(unittest.TestCase):
    @unittest.expectedFailure
    def test_OPEN_import_meta_beside_a_const_named_meta_is_read_as_written(self):
        """OPEN (no console panel reads `import.meta`; main certifies this
        panel). The gate is the real one, and a local `const meta` sits
        beside a read of `import.meta.url`. The resolver counts the
        meta-property's name as a read of the local and inlines it, then
        refuses its own output as invalid TypeScript. The edited panel
        compiles, renders and arms only on a visible reason.
        EXPECTED_FAILURE: the reason check stops reading a meta-property name (`import.meta`, `new.target`) as a reference to a local const of the same name.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_reason_visible.py
        """
        _check(_edited(GATE, "  const meta = q.claimed_lane\n"
                             "  const ready = hasVisibleCharacter(reason) && !sending"
                             " && (meta !== 'x' || import.meta.url !== '')\n"))


if __name__ == "__main__":
    unittest.main()
