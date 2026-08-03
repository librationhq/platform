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
# **THE REAL GATE IS NOT MINE TO WIRE.** Adding a web build to
# `.github/workflows/ai-code-gates.yml` diverges it from its source — the
# file is materialized from an `EXECUTABLE` block inside
# `3_Engineering.md` — and editing that block is editing the
# constitution. Adding to `evals/run_evals.py`'s `GATES` is anchor-branch
# (Q-10). Both routes require a DISCLOSED anchor-branch act; I have taken
# that act twice before, with disclosure, and chose to escalate rather
# than take it for a web gate. So this follows the precedent the
# fictional-register check set: **when a gate you may not wire blocks a
# check, build the check where you may.** The suite IS gated. Raised for
# the founder as Q-15.
#
# **WHAT THIS CANNOT DO, stated so no one reads it as more.** It is a
# SOURCE scan. It proves the line has not been DELETED and that the root
# route renders it live; it cannot prove the line RENDERS, or renders
# first, or is announced. That needs a real render harness, which `web/`
# does not have and which piece 4 owes. A source pin is not a behaviour
# proof (§IX.11) — it is a tripwire against the one failure that has
# already happened once: a component quietly disappearing.
#
# ── WHY THE PER-LEAF CHECK CHANGED SHAPE, said loudly so a door can
#    refuse the reasoning (v1.20: nothing here is weakened) ────────────
# The old guard asserted that each of three named files contained the
# token `<SafetyLine`. A door then walked SEVEN sabotages straight
# through it: `{/* <SafetyLine /> */}` and `{false && <SafetyLine />}`
# both passed (a token is not a render); `911` kept only in a JSX comment
# passed (only `//` was stripped); a gutted `notFoundComponent` passed
# (the identifier was still there); and a NEW matched route with a form
# and no line passed (`roots` was a hardcoded 3-set). Worst of all,
# `main.tsx` satisfied its own check VIA the 404 component — so the file
# passed even though no matched route in it rendered the line.
#
# The cure made the line STRUCTURAL: the root route renders it, so every
# matched route inherits it by construction, and the two leaf copies came
# out rather than double-render. That makes "each leaf file contains the
# token" FALSE BY DESIGN — the old assertion cannot survive the fix that
# makes its property true everywhere. It is replaced by a strictly
# stronger pair: the ROOT must render it LIVE (kills the comment and
# dead-code sabotages, and the 404-satisfies-the-file hole), and EVERY
# route must parent to the root (kills the new-route sabotage without a
# hardcoded list). Nothing that was checked is now unchecked.
#
# ── AND THE ARTIFACT MOVED, 2026-08-03 ───────────────────────────────
# The route tree now lives in `router.tsx`. `main.tsx` mounts at import
# time, so a RENDER test could only ever have rebuilt an equivalent
# router — a copy that happens to agree, which §IX.10 forbids. Piece 4
# needed to assert the real one, so the tree was split out and this
# scan follows it. A re-aim, not a relaxation: every assertion below is
# the same assertion, pointed at the file that now holds the property.
import pathlib
import re
import unittest

WEB = pathlib.Path(__file__).resolve().parents[3] / "web" / "src"

#: The fictional demo register — the number a member is told to call.
CAMPUS_SAFETY = "555-0199"


def _strip_comments(src: str) -> str:
    """Every comment form this file can hide in — `{/* … */}` FIRST,
    because it wraps a `/* … */` and removing the inner one first would
    strand the braces. A sabotage that hid the rendered `911` inside a
    JSX comment walked through a guard that stripped only `//`."""
    src = re.sub(r"\{\s*/\*.*?\*/\s*\}", "", src, flags=re.S)
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"//[^\n]*", "", src)


def _renders_unconditionally(region: str, tag: str) -> bool:
    """Does `tag` appear as a PLAIN JSX CHILD of `region` — not inside
    any `{...}` expression?

    **THIS REPLACES A LIST OF FORBIDDEN SPELLINGS, BECAUSE THE LIST WAS
    NOT A PROOF AND A DOOR WALKED THROUGH IT FIVE WAYS.** The old guard
    rejected `false &&`, `null &&` and `undefined &&`. It admitted
    `{0 && <SafetyLine />}` (React then renders a bare "0" where the 911
    number should be), `{'' && ...}`, `{false ? <SafetyLine /> : null}`,
    a const indirection, and — one character from the cured spelling —
    **`{false && (<SafetyLine />)}`**. You cannot enumerate your way to
    a proof (§IX.11); each new spelling needed a new pattern, forever.

    The property is not "which falsy guards are absent". It is **"the
    element is rendered unconditionally"**, and in JSX that has a
    structural form: an unconditional child sits at brace depth 0 inside
    its parent element, while EVERY conditional form — `&&`, ternary,
    a variable, a function call — must open a `{`. Depth is the property;
    the spelling list was a proxy for it.

    **WHAT THIS STILL CANNOT DO:** it proves the source renders the tag
    unconditionally, never that the tag itself renders anything. A
    `SafetyLine` whose own body became empty passes here — which is why
    the render witness in `web/src/a11y.test.tsx` exists, and why its
    being ungated (Q-15) is worth saying out loud rather than resting on
    this.
    """
    # **COUNT FROM WHERE THE JSX STARTS, NOT FROM THE REGION'S FIRST
    # CHARACTER.** A function BODY arrives wrapped in its own `{ ... }`,
    # so every child sat at depth 1 and the first version of this helper
    # called a perfectly unconditional `<SafetyLine />` conditional. The
    # brace that opens a function body is JS syntax; only a brace inside
    # the JSX is an expression container, and those are the ones that can
    # hide a condition.
    m = re.search(r"<[A-Za-z>/]", region)
    if m is None:
        return False
    depth = 0
    for i in range(m.start(), len(region)):
        ch = region[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif ch == "<" and depth == 0 and region.startswith(tag, i):
            return True
    return False


def _group(src: str, start: int) -> str:
    """The bracketed group whose OPENER is at `start`, to its match."""
    depth = 0
    for i in range(start, len(src)):
        if src[i] in "([{":
            depth += 1
        elif src[i] in ")]}":
            depth -= 1
            if depth == 0:
                return src[start:i + 1]
    return src[start:]


def _value(src: str, start: int) -> str:
    """A key's VALUE, from `start` to the next top-level comma or the end
    of the enclosing group — so sibling ORDER is never pinned, and an
    arrow function's own `()` does not end it early. (It did, in the
    first draft: `defaultErrorComponent: () => <Stranded />` read as the
    two characters `()`, and every leg of this guard failed at once.
    A helper that ends a value at the first balanced bracket cannot read
    the language this file is written in.)"""
    depth = 0
    for i in range(start, len(src)):
        c = src[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            if depth == 0:
                return src[start:i]
            depth -= 1
        elif c == "," and depth == 0:
            return src[start:i]
    return src[start:]


def _root_component(src: str) -> str:
    """The root route's `component` value, and nothing else. `\\bcomponent`
    cannot match inside `notFoundComponent`/`errorComponent` — the
    preceding character is a word character in both."""
    m = re.search(r"createRootRoute\s*\(", src)
    assert m, "createRootRoute is gone"
    root = _group(src, m.end() - 1)
    c = re.search(r"\bcomponent\s*:\s*", root)
    assert c, "the root route has no `component`"
    return _value(root, c.end())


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
        body = _strip_comments(f.read_text())
        self.assertIn("911", body,
                      "the standing line no longer shows 911 in anything "
                      "it RENDERS — only, at most, in a comment about it")
        self.assertIn(CAMPUS_SAFETY, body)

    def test_the_ROOT_ROUTE_itself_renders_the_standing_line(self):
        """**THE STRUCTURAL PROPERTY, and the one that was falsely
        claimed.** The root's component used to be `() => <Outlet />`,
        which renders nothing — so "fixed at the ROOT so a future route
        inherits it" was true only of the two failure paths. A door's
        `W8-NEW-intake-route-with-no-standing-line` survived 0/2.

        Asserting it HERE, on the root's own component expression rather
        than anywhere in the file, is what kills the hole where
        `main.tsx` satisfied its own check via the 404 component."""
        comp = _root_component(_strip_comments((WEB / "router.tsx").read_text()))
        self.assertIn(
            "<SafetyLine", comp,
            "the ROOT route no longer renders the standing 911 line, so "
            "no matched route inherits it — §5.1a leg (i) says EVERY "
            "surface, ALWAYS, and a per-leaf habit is not 'always'")
        # A DEAD RENDER IS NOT A RENDER — and a LIST of dead spellings
        # is not a proof. See `_renders_unconditionally`: a door walked
        # through the old three-pattern list five ways, one of them a
        # single paren from the cured form.
        self.assertTrue(
            _renders_unconditionally(comp, "<SafetyLine"),
            "the ROOT renders the standing line only behind a `{...}` "
            "expression — a condition, a ternary or a variable — so it "
            "is in the source and may never be on the page. §5.1a leg "
            "(i) says ALWAYS, and 'always' has no guard in front of it")

    def test_EVERY_route_PARENTS_to_the_root_so_it_inherits_the_line(self):
        """The replacement for the hardcoded three-file list. A new route
        is safe **because** it hangs off the root that renders the line;
        one that parents elsewhere silently opts out of the floor. This
        needs no list, so it cannot go stale the way `roots` did."""
        src = _strip_comments((WEB / "router.tsx").read_text())
        routes = re.findall(r"createRoute\s*\(", src)
        self.assertTrue(routes, "no child routes at all — the surface is "
                                "gone, or this guard stopped finding them")
        parents = re.findall(r"getParentRoute\s*:\s*\(\)\s*=>\s*(\w+)", src)
        self.assertEqual(
            len(parents), len(routes),
            "a route declares no parent, so what it inherits is unknown")
        self.assertEqual(
            set(parents), {"rootRoute"},
            f"a route parents to something other than the root ({set(parents)})"
            " — it does not inherit the standing 911 line, and §5.1a leg "
            "(i) has no exception for a route someone was in a hurry with")

    def test_the_router_covers_the_UNMATCHED_and_CRASHED_paths(self):
        """A member who mistypes a link, or meets a crash, is exactly the
        person who should not lose the number.

        **THE HOOK MUST RENDER SOMETHING THAT CARRIES THE LINE.** Naming
        the hook proved nothing: a door gutted `notFoundComponent` to
        `<p>Not Found</p>` and to a bare error message, keeping the
        identifier, and both survived 0/2."""
        src = _strip_comments((WEB / "router.tsx").read_text())
        for hook in ("notFoundComponent", "errorComponent",
                     "defaultNotFoundComponent", "defaultErrorComponent"):
            with self.subTest(hook=hook):
                m = re.search(rf"\b{hook}\s*:\s*", src)
                self.assertIsNotNone(
                    m, "an unmatched or crashed path renders a page nobody "
                       "designed, with no 911 line on it")
                self.assertIn(
                    "Stranded", _value(src, m.end()),
                    f"{hook} no longer renders the page that carries the "
                    "911 line — the hook is present and hollow")
        # …and the page those hooks name must itself carry the number,
        # **SCANNED WITHIN ITS OWN BODY.** The first version was
        # `function Stranded[\s\S]*?<SafetyLine` — non-greedy across the
        # WHOLE FILE, so it matched the ROOT component's `<SafetyLine`
        # further down and passed with `Stranded`'s own line deleted. A
        # door measured that: removing it survived 0/2 here AND 0/2 in
        # the render harness. **It is the mirror image of the hole this
        # file's own header says it cured** — main.tsx satisfying its
        # check via the 404 component — re-created one commit later, in
        # the guard written to prevent it.
        #
        # The failure it lets through: a ROOT-level crash, where
        # `errorComponent` REPLACES the root component (router.tsx says
        # so in its own comment), so `Stranded` renders alone — with no
        # 911 number — while every gate stays green.
        # THE BODY, not the destructured PARAMETER. `function
        # Stranded({ what }: { what: string })` opens with a brace that
        # is not the body — the first attempt at this bound grabbed
        # `{ what }` and failed, which is the check refusing to pass on
        # the wrong text rather than quietly measuring it.
        i = src.index("function Stranded")
        params = _group(src, src.index("(", i))
        body = _group(src, src.index("{", src.index(params, i) + len(params)))
        self.assertIn(
            "<SafetyLine", body,
            "`Stranded` no longer renders the standing line, so every "
            "failure path is a dead end for a frightened person — and a "
            "root-level crash replaces the root component entirely, so "
            "this is the ONLY line left on that path")
        # **A DEAD RENDER IS NOT A RENDER — AND I WROTE THAT RULE FORTY
        # LINES UP AND DID NOT APPLY IT HERE.** A door measured the gap:
        # `{false && <SafetyLine />}` inside this body passes the
        # substring check at exit 0, while
        # `test_the_ROOT_ROUTE_itself_renders_the_standing_line` rejects
        # exactly that shape. The web render test DOES catch it — and
        # `npm test` is wired into no gate (Q-15), so the only GATED scan
        # of this life-safety line was the one that could be fooled.
        self.assertTrue(
            _renders_unconditionally(body, "<SafetyLine"),
            "`Stranded` renders the standing line only behind a `{...}` "
            "expression, so on the one path where it is the ONLY number "
            "left it may never appear. CURE THE CLASS, WALK EVERY "
            "SIBLING: the root scan carried the identical hole and is "
            "fixed in the same commit")

    def test_this_guard_DISCLOSES_its_own_limit(self):
        """**This guards a DISCLOSURE, not a behaviour, and that is the
        whole of its claim.** A door called the earlier version a pin on
        prose about prose. It is — deliberately. The caveat is
        load-bearing because a green tick was mistaken for a floor once
        already, and deleting it would let this file be quoted as a
        render proof it can never be. Kept, renamed to say so, and not
        dressed up as more."""
        header = pathlib.Path(__file__).read_text()[:4000]
        self.assertIn("it cannot prove the line RENDERS", header)


if __name__ == "__main__":
    unittest.main()
