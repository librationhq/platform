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
#
# ── AND THE "ALWAYS" LINE MOVED OUT OF REACT, 2026-10-11 (FD-1) ──────
# The line a member sees is now the STATIC header in `web/index.html`:
# served HTML, there before any script runs, a direct child of <body> and
# so outside `#root`, where no React render, crash or unmount can remove
# it. The React line became a FALLBACK FRAME (`SafetyFrame`) that the root
# route and `Stranded` render, and that draws the line unless one is
# already on the page (`main.tsx` reports the static header; a parent
# frame reports its own). `<SafetyLine` in the root component and in
# `Stranded` is therefore false by design, and the scan follows the
# property, not the token: (1) the served header is the unguarded
# "always" line; (2) the root and `Stranded` render the frame
# unconditionally; (3) the frame's ONLY guard is "a line is already
# present", and nothing else may claim one is. Accepting `<SafetyFrame` by
# name alone would be a weakening; (1) and (3) are what make it not one.
# A checker change under ruling 64.
#
# ── WHAT A SCAN OF THE SERVED PAGE STILL CANNOT SEE, 2026-10-11 ──────
# (Cure 3. This adds to WHAT THIS CANNOT DO above, which predates both
# the served header and the web render harness.) `_Served` reads the
# page's markup with the standard library's parser and nothing else, so
# these stay outside it:
#  - the CSS CASCADE: a `<style>` block or a stylesheet that hides the
#    header or a line in it (door 4858, H11). Only inline `style` is read,
#    and only for `display:none` and `visibility:hidden`.
#  - SCRIPTS AFTER THE HEADER, which can hide or remove it once parsing
#    passes it (H18). Only scripts before it are examined.
#  - `<base href>` and `<meta http-equiv="refresh">`, which send the
#    native links, or the whole page, elsewhere (H08, H09).
#  - the TREE: no model of HTML's tree builder is kept. The tag sequence
#    through `<div id="root">` is pinned (`_SKELETON`), so the three above
#    are red there (cure 6) and stay outside only after it; attributes are
#    read by the stdlib, which may tokenize malformed attribute text otherwise.
# FD-PM (`web/src/FrontDoor.production-mount.test.tsx`) is the verdict on
# what it can reach. It loads the real `index.html` through jsdom's spec
# parser, with the head's `<style>` applied (H11 is red there), requires
# the header to be a direct child of <body>, and, through `lineContract`,
# requires the line and its three links to be shown: no hiding attribute
# on them or any ancestor, no computed `display:none` or
# `visibility:hidden`. It runs no script, follows no refresh, loads no
# linked stylesheet (vitest also stubs the app's own CSS), and jsdom has
# no layout; so H09 or H18 placed after `#root` is seen by nothing in the
# gate, and neither are `opacity:0`, `font-size:0`, `color:transparent`,
# `displ\61y:none` (a CSS escape) or `display:var(--h)` inline, or an
# off-screen box: FD-PM and FD-PE pass them (door 4892, Qs2, Qs3), and only
# a real-browser run of the served page reaches them. (An off-origin
# `<base>`, H08, is red in FD-PM only because the fixture's own
# `replaceState('/')` then throws: an accident.)
# The opening paragraph's "`web/` is outside every gate"
# describes the gate as it stood then; the web suite is gated now (the
# two corrections dated 2026-10-11 below).
import hashlib
import pathlib
import re
import unittest
from html.parser import HTMLParser

WEB = pathlib.Path(__file__).resolve().parents[3] / "web" / "src"
INDEX = WEB.parent / "index.html"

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

    (Corrected 2026-10-11, the sentence above left as written: "ungated
    (Q-15)" was true then and is not now. `scripts/land.sh` has run
    `npm --prefix web test` since c7449d63a (2026-08-19), and CI's
    `web-tests` job has run `npx vitest run` since 050027139 (#66,
    2026-08-29), so the render witness is gated.)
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


def _body(src: str, name: str) -> str:
    """`function name(...)`'s BODY, not its destructured PARAMETER: the
    parameter list `({ what }: { what: string })` opens with a brace that
    is not the body."""
    i = src.index(f"function {name}")
    params = _group(src, src.index("(", i))
    return _group(src, src.index("{", src.index(params, i) + len(params)))


_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
         "link", "meta", "source", "track", "wbr"}

#: THE SERVED PAGE'S SKELETON, PINNED (cure 6): every tag and declaration,
#: by name and in order, through `<div id="root">`, copied from the served
#: `web/index.html`. Each door round found a new seam in a model of HTML's
#: tree builder; the page is ours, so this pins its shape and models
#: nothing. A changed skeleton is red by name, reviewed under ruling 64.
_SKELETON = [
    "!doctype html", "html", "head", "meta", "meta", "title", "/title",
    "/head", "body", "header", "div", "strong", "/strong", "strong", "a",
    "/a", "/strong", "strong", "a", "/a", "/strong", "a", "/a", "/div",
    "small", "/small", "span", "/span", "/header", "div"]

#: `web/src/main.tsx`, PINNED by its bytes (cure 6): it wires the presence
#: value, and every spelling of "a line is present" passed a regex (S-D, G03,
#: X05, D30) or a behavioural test (door 4892's F1 detects the test).
_MAIN_SHA256 = "8f20baeda094060fb4b62a0b1274cf4b8f2485f993f8066ccf659486ac314c14"

#: Where a declaration this floor pins must END: its line ends there (one
#: optional `;`) and the next code does not continue the expression. JS
#: inserts no semicolon before an operator, so `|| true` on the same line
#: OR the next would pass a prefix match (door 4858, G02, G03); the word
#: operators are `in` and `instanceof` (and TypeScript's `as`, `satisfies`).
_STATEMENT_ENDS = (r"[ \t]*;?[ \t]*$"
                   r"(?!\s*(?:[^\s\w$]|(?:in|instanceof|as|satisfies)\b))")


class _Served(HTMLParser):
    """The served page as `tokens` (tags, `/`-prefixed end tags and
    declarations, in order) and as elements with ancestors and text. An end
    tag closes the nearest open element of its name: exact over the pin."""

    def __init__(self, html: str):
        super().__init__(convert_charrefs=True)
        self.stack: list[dict] = []
        self.elements: list[dict] = []
        self.tokens: list[str] = []
        self.starts = [0] + [m.end() for m in re.finditer("\n", html)]
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        line, col = self.getpos()
        self.tokens.append(tag)
        el = {"tag": tag, "attrs": dict(attrs), "up": list(self.stack),
              "text": [], "at": self.starts[line - 1] + col,
              "tok": len(self.tokens),
              # A browser keeps the FIRST of a repeated attribute and `dict`
              # keeps the last (door 4858, H13), so a repeat is refused.
              "repeats": len(attrs) != len(dict(attrs)),
              "selfclosed": False}
        self.elements.append(el)
        if tag not in _VOID:
            self.stack.append(el)

    def handle_startendtag(self, tag, attrs):
        # A browser leaves a self-closed non-void element open (H12).
        self.handle_starttag(tag, attrs)
        self.elements[-1]["selfclosed"] = tag not in _VOID

    def handle_endtag(self, tag):
        self.tokens.append("/" + tag)
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]["tag"] == tag:
                del self.stack[i:]
                return

    def handle_decl(self, decl):
        self.tokens.append("!" + decl.lower())

    unknown_decl = handle_pi = handle_decl

    def handle_data(self, data):
        for el in self.stack:
            el["text"].append(data)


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
    def _assert_the_always_line(self):
        """§5.1a leg (i)'s ALWAYS as the bytes now hold it (the header's
        2026-10-11 section). Called by both tests whose `<SafetyLine` token
        it replaces, so neither passes on the frame's name alone. (2), the
        frame rendered unconditionally, is each calling test's own check."""
        # (1) THE SERVED HEADER IS THE UNGUARDED LINE.
        raw = INDEX.read_text()
        page = _Served(raw)
        found = [e for e in page.elements
                 if e["attrs"].get("id") == "standing-safety"]
        # A page with no header fails by name (door 4877, A5).
        self.assertTrue(
            found, "the served page has no standing header: before any "
            "script runs there is no 911 line at all")
        # PINNED, NOT MODELLED. Before `<div id="root">`: the skeleton, no
        # comment (parsers disagree on where one ends, door 4858 H03), one
        # doctype; anywhere, no second html/head/body (door 4893 B1).
        roots = [e for e in page.elements if e["attrs"].get("id") == "root"]
        self.assertEqual(
            page.tokens[:min([e["tok"] for e in roots], default=None)],
            _SKELETON,
            "the served page's skeleton changed; review it under ruling 64")
        self.assertNotIn("<!--", raw[:roots[0]["at"]],
                         "a comment opens before <div id=\"root\">")
        self.assertEqual(raw.lower().count("<!doctype"), 1, "two doctypes")
        self.assertEqual(
            [t for t in page.tokens if t in ("html", "head", "body")],
            ["html", "head", "body"],
            "a second <html>, <head> or <body> start tag")
        self.assertEqual(
            [e["tag"] for e in page.elements if e["repeats"]], [],
            "an element repeats an attribute: a browser keeps the first, "
            "this scan the last, so they would read different pages")
        self.assertEqual(
            [e["tag"] for e in page.elements if e["selfclosed"]], [],
            "a non-void element is self-closed: a browser ignores the `/` "
            "and leaves it open around what follows")
        self.assertEqual(
            len(found), 1, "the served page has no standing header (or "
            "two): before any script runs there is no 911 line at all")
        header = found[0]
        # The id sits on the pinned header, a direct child of <body>.
        self.assertEqual(
            (header["tag"], [e["tag"] for e in header["up"]]),
            ("header", ["html", "body"]),
            "`standing-safety` is not on the pinned header")
        # THE WALK COVERS EVERYTHING INSIDE THE HEADER, not the header and
        # its ancestors alone: the numbers a member reads sit BELOW it, and
        # `hidden` on the inner `.safety-line` passed here, and every web
        # test, while the same attribute on main's React line was red (door
        # 4856, B1). A style is read with every whitespace character
        # removed, and one that holds `/*` at all is refused: CSS skips a
        # comment but not a `/*` inside a string or `url(`, so stripping
        # comments let `--a:'/*';display:none;--b:'*/'` vanish (door 4879,
        # C1, C1b), and keeping them let `display:/**/none` through (H16).
        # ponytail: two declarations are named; the rest of CSS is not (the
        # module header's list, which nothing in the gate sees). Upgrade:
        # refuse any `style` in the header.
        inside = [e for e in page.elements
                  if any(u is header for u in e["up"])]
        for el in (*header["up"], header, *inside):
            a = el["attrs"]
            style = re.sub(r"\s", "", a.get("style") or "").lower()
            self.assertFalse(
                "hidden" in a or "inert" in a or "popover" in a
                or (a.get("aria-hidden") or "").strip().lower() == "true"
                or "/*" in style
                or "display:none" in style or "visibility:hidden" in style,
                f"<{el['tag']}> hides the standing header or a line in it")
        # Implied by the pin, which holds no script before `<div
        # id="root">`; kept so the rule survives a reviewed skeleton change.
        before = page.elements[:page.elements.index(header)]
        self.assertEqual(
            [e for e in before if e["tag"] == "script"
             and e["attrs"].get("type") != "module"
             and not ("defer" in e["attrs"] and "src" in e["attrs"])], [],
            "a blocking script runs before the standing header exists (a "
            "browser ignores `defer` on a script with no `src`)")
        self.assertEqual(
            [e["attrs"].get("href") for e in inside if e["tag"] == "a"],
            ["tel:911", f"tel:{CAMPUS_SAFETY}", "/emergency-help"],
            "the standing header's three links changed")
        text = " ".join(header["text"])
        self.assertIn("911", text)
        self.assertIn(CAMPUS_SAFETY, text)
        # (3) THE FRAME'S ONE GUARD IS "A LINE IS ALREADY PRESENT".
        line = _strip_comments((WEB / "SafetyLine.tsx").read_text())
        self.assertRegex(
            line, r"StandingSafetyPresence\s*=\s*createContext\(\s*false\s*\)",
            "with no provider the frame must assume NO line is present; "
            "a default of true silences every standalone render")
        frame = _body(line, "SafetyFrame")
        self.assertRegex(
            frame,
            r"(?m)const\s+present\s*=\s*useContext\(\s*StandingSafetyPresence"
            r"\s*\)" + _STATEMENT_ENDS)
        g = re.search(r"\{\s*!present\s*&&\s*\(", frame)
        self.assertIsNotNone(
            g, "the frame's line is not behind `{!present && (`, the one "
            "guard this floor admits")
        group = _group(frame, g.start())
        inner = re.fullmatch(r"\{\s*!present\s*&&\s*\((.*)\)\s*\}", group, re.S)
        self.assertIsNotNone(inner, "the frame's guard says more than "
                                    "`!present`")
        self.assertTrue(
            _renders_unconditionally(
                frame[:g.start()] + inner.group(1)
                + frame[g.start() + len(group):], "<SafetyLine"),
            "past its one guard the frame renders the line only behind "
            "another `{...}`, so it may never appear")
        # EVERY FILE THAT CAN SHIP, keyed by its path under `src/`: vitest
        # collects `src/**/*.test.tsx` and nothing else (`vitest.config.ts`),
        # so only that name is a test (door 4858: `.test.` anywhere in the
        # name exempted a production file, G05; a basename key let one file's
        # count replace another's, G07; `.ts`, React 19's bare `<Context
        # value>` and `createElement` were unread, G01, G10). A whole path is
        # unique, so no count replaces another. `.Provider` is counted at ANY
        # depth: React 19 makes `Context.Provider` the context itself, so
        # `<X.Provider.Provider value>` provides too (door 4877, D38).
        claims, named = {}, set()
        for f in sorted(WEB.rglob("*")):
            rel = f.relative_to(WEB).as_posix()
            if f.suffix not in (".ts", ".tsx", ".js", ".jsx") \
                    or rel.endswith(".test.tsx"):
                continue
            src = _strip_comments(f.read_text())
            if "StandingSafetyPresence" in src:
                named.add(rel)
            n = len(re.findall(
                r"(?:<|createElement\(\s*)StandingSafetyPresence"
                r"(?:\.Provider)*\b(?!\.)", src))
            if n:
                claims[rel] = n
        self.assertEqual(
            claims, {"SafetyLine.tsx": 1, "main.tsx": 1},
            "something new claims a standing line is present; the frame "
            "would hide its line with none on the page")
        # …and nothing else may even NAME the context, which is what refuses
        # an alias (`const Claim = StandingSafetyPresence.Provider`, G04).
        # ponytail: a file that only reads it with `useContext` is refused
        # too; exempting one exactly means also refusing `as` aliases,
        # namespace imports and re-exports. No such file exists today.
        self.assertEqual(
            named, {"SafetyLine.tsx", "main.tsx"},
            "a file other than the frame's and main.tsx names the presence "
            "context, so it can provide it under another name")
        self.assertEqual(
            hashlib.sha256((WEB / "main.tsx").read_bytes()).hexdigest(),
            _MAIN_SHA256, "main.tsx changed; it wires the standing line's "
            "presence and its every edit is a ruling-64 change")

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
        `main.tsx` satisfied its own check via the 404 component.

        **Since 2026-10-11 the root renders the FALLBACK FRAME** and the
        "always" line is the served header (the module header's section
        of that date); `_assert_the_always_line` holds both halves."""
        self._assert_the_always_line()
        comp = _root_component(_strip_comments((WEB / "router.tsx").read_text()))
        self.assertIn(
            "<SafetyFrame", comp,
            "the ROOT route no longer renders the fallback frame, so "
            "a matched route rendered without the served header shows no "
            "911 line — §5.1a leg (i) says EVERY surface, ALWAYS, and a "
            "per-leaf habit is not 'always'")
        # A DEAD RENDER IS NOT A RENDER — and a LIST of dead spellings
        # is not a proof. See `_renders_unconditionally`: a door walked
        # through the old three-pattern list five ways, one of them a
        # single paren from the cured form.
        self.assertTrue(
            _renders_unconditionally(comp, "<SafetyFrame"),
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
        #
        # **Since 2026-10-11 `Stranded` renders the FALLBACK FRAME**, which
        # draws the line when no served header is on the page; with one,
        # the header sits outside `#root` and a root-level crash cannot
        # take it. `_assert_the_always_line` holds both halves.
        self._assert_the_always_line()
        body = _body(src, "Stranded")
        self.assertIn(
            "<SafetyFrame", body,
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
        # (Corrected 2026-10-11, the two lines above left as written: "wired
        # into no gate (Q-15)" was true then. `scripts/land.sh` has run `npm
        # --prefix web test` since c7449d63a (2026-08-19) and CI's
        # `web-tests` job `npx vitest run` since 050027139 (#66,
        # 2026-08-29), so the render test is gated too.)
        self.assertTrue(
            _renders_unconditionally(body, "<SafetyFrame"),
            "`Stranded` renders the standing line only behind a `{...}` "
            "expression, so on the one path where it is the ONLY number "
            "left it may never appear. CURE THE CLASS, WALK EVERY "
            "SIBLING: the root scan carried the identical hole and is "
            "fixed in the same commit")


if __name__ == "__main__":
    unittest.main()
