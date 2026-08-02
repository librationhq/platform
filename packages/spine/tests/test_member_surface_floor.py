# §5.1a LEG (i)'s STANDING 911 LINE — a DELETION GUARD, and it says so.
#
# A door measured the gap that makes this file necessary: **`web/` is
# outside every gate.** `GATES` is `check_pins` + the unittest suite +
# `db-apply`; CI runs only `python evals/run_evals.py`; `web/package.json`
# has no `test` script. Deleting `<SafetyLine />` — or `SafetyLine.tsx`
# entirely — keeps all three gates green. That is the floor the §5.1a(iii)
# deferral LEANS ON: the argument for declaring the interstitial owed was
# "the standing line is unconditional meanwhile", and nothing was holding
# it up.
#
# **THE REAL GATE IS NOT MINE TO WIRE, BY EITHER ROUTE.** Adding a web
# build to `.github/workflows/ai-code-gates.yml` diverges it from its
# source — the file is materialized from an `EXECUTABLE` block inside
# `3_Engineering.md` — and editing that block is editing the constitution.
# Adding to `evals/run_evals.py`'s `GATES` is anchor-branch (Q-10). So
# this follows the precedent the fictional-register check set: **when a
# gate you may not wire blocks a check, build the check where you may.**
# The suite IS gated, so a test here inherits the gate the web build
# cannot have. Raised for the founder as Q-15.
#
# **WHAT THIS CANNOT DO, stated so no one reads it as more.** It is a
# SOURCE scan. It proves the line has not been DELETED and that every
# route component references it; it cannot prove the line RENDERS, or
# renders first, or is announced. That needs a real render harness, which
# `web/` does not have and which piece 4 owes. A source pin is not a
# behaviour proof (§IX.11) — it is a tripwire against the one failure
# that has already happened once: a component quietly disappearing.
import pathlib
import re
import unittest

WEB = pathlib.Path(__file__).resolve().parents[3] / "web" / "src"

#: The fictional demo register — the number a member is told to call.
CAMPUS_SAFETY = "555-0199"


class MemberSurfaceFloorTest(unittest.TestCase):
    def test_the_safety_line_component_exists_and_carries_911(self):
        f = WEB / "SafetyLine.tsx"
        self.assertTrue(f.exists(), "SafetyLine.tsx is GONE and every gate "
                                    "stayed green")
        # COMMENTS STRIPPED FIRST. My own sabotage replaced the "911"
        # in this file's explanatory comment and the assertion stayed
        # green — the guard could not tell a sentence ABOUT the number
        # from the number a member is shown. Same class as the SQL
        # lint's `strip_comments`, learned again one language over.
        body = re.sub(r"//[^\n]*", "", f.read_text())
        self.assertIn("911", body,
                      "the standing line no longer shows 911 in anything "
                      "it RENDERS — only, at most, in a comment about it")
        self.assertIn(CAMPUS_SAFETY, body)

    def test_EVERY_route_component_reaches_the_standing_line(self):
        """A door found the branch where "every surface" was false: an
        unmatched path fell through to the router's built-in Not Found
        with no 911 line. The guarantee was four hand-repeated leaves,
        not a structural one."""
        roots = {"main.tsx", "ReportPage.tsx", "EmergencyHelp.tsx"}
        found = {p.name for p in WEB.glob("*.tsx")}
        self.assertTrue(roots <= found,
                        f"a surface file vanished: {roots - found}")
        for name in roots:
            with self.subTest(surface=name):
                # THE JSX USAGE, not the token. My own sabotage deleted
                # `<SafetyLine />` from the report page and this passed,
                # because the IMPORT still mentioned it — a guard that
                # accepts an unused import as proof of a rendered line.
                self.assertIn(
                    "<SafetyLine", (WEB / name).read_text(),
                    "an intake surface no longer RENDERS the standing "
                    "911 line — §5.1a leg (i) says EVERY surface, ALWAYS; "
                    "an import is not a render")

    def test_the_router_covers_the_UNMATCHED_and_CRASHED_paths(self):
        """Both fixed at the ROOT so a future route inherits it. A member
        who mistypes a link, or meets a crash, is exactly the person who
        should not lose the number."""
        body = (WEB / "main.tsx").read_text()
        for hook in ("notFoundComponent", "errorComponent"):
            with self.subTest(hook=hook):
                self.assertIn(hook, body,
                              "an unmatched or crashed path renders a page "
                              "nobody designed, with no 911 line on it")

    def test_this_guard_says_what_it_cannot_do(self):
        """The guard's own honesty, pinned. A source scan that let itself
        be read as a render proof would be the pin-on-prose failure in a
        new costume — and this file exists because a green tick was
        mistaken for a floor once already."""
        header = pathlib.Path(__file__).read_text()[:4000]
        self.assertIn("it cannot prove the line RENDERS", header)


if __name__ == "__main__":
    unittest.main()
