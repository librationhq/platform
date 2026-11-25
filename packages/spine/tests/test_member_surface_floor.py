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
# ── WHAT THE TWO PINS ESTABLISH, AND WHAT THEY DO NOT, 2026-10-11 ────
# (Cure 7. This adds to WHAT THIS CANNOT DO above, which predates both
# the served header and the web render harness.) `web/index.html` and
# `web/src/main.tsx` are pinned whole by their bytes (`_INDEX_SHA256`,
# `_MAIN_SHA256`). The pins establish one thing: the served source is the
# reviewed source. Door rounds over cures 3 to 6 kept finding seams
# between the standard library's reading of the page and a browser's, and
# the page is ours, so no reading is kept:
# every edit of either file, a lawful one too, is red by name and is
# re-pinned only by a checker change reviewed under ruling 64.
# What the reviewed `index.html` carries, read from its 1,742 bytes:
# `<header id="standing-safety">` first in `<body>`, holding `tel:911`,
# Campus Safety's `tel:555-0199` and `/emergency-help`; then `#root`,
# whose served fallback names 911, 555-0199 and Campus Facilities'
# 555-0100; then the one script, `<script type="module"
# src="/src/main.tsx">`, last in `<body>`. FD-PF, FD-PM and FD-PE import
# `./main` directly and never load that tag, so its `src` is held by the
# byte pin alone (door 4905, Zc3).
# The build moves that tag. vite (`tsc -b && vite build`; `web/vite.config.ts`
# holds the React plugin and a dev proxy, no HTML plugin) writes a
# `dist/index.html` whose body module script is replaced by a hashed module
# script and a stylesheet link in `<head>`. It still runs after the header
# because a module script runs once parsing ends, not because of where it sits.
# `web/vite.config.ts` is not pinned, and the mode rule below reads it; what
# its plugins and inputs make of the page is read from the build itself (the
# 2026-11-02 section below).
# The teeth at (1) below are byte searches that hold a re-pin to the
# page's shape; they parse nothing, and say nothing more of a page that
# passes them. Both pins compare bytes, so both are newline-sensitive: a
# checkout that turns LF into CRLF reads a false red, never a pass (door
# 4919, A5).
# Past the two pinned files the floor reads `SafetyLine.tsx` and `router.tsx`
# for the frame and the routes, the `.ts/.tsx/.js/.jsx` files under `web/src`
# but `*.test.tsx` for the census, and, for one more rule, EVERY script file
# under `web/` (suffix `.ts .tsx .js .jsx .mts .cts .mjs .cjs`, tests and
# config included) but `web/node_modules`, `web/dist` and `web/.cache`: none
# may name `import.meta.env` or `process.env.NODE_ENV`, because a source that
# branches on the mode makes the gate test a different app than the one served
# (door 4905, Zc1, Zc2; door 4917, Zc6, Zc7; door 4918, C2). Not caught: a mode
# branch spelled another way (`import.meta['env']`, `globalThis`, a vite
# `define`, `.env*` files, or a config's `mode` or `define`), and a file
# outside `web/` (reached by a relative import or an alias; door 4917, Zc10).
# Nor are a source under the pruned `web/dist` or `web/.cache` reached by a
# relative import (door 4918, ND), which needs a tracked file there (`git
# ls-files web/dist web/.cache` prints nothing at 8f45b8306), or a symlinked
# folder under `web/`, which `os.walk` does not follow (door 4918, SL).
# Outside both pins and the built read below: nothing in the gate runs the
# page's own scripts, loads a linked stylesheet or measures layout. The web
# suite (FD-PF, FD-PM, FD-PE, W-SH) reaches the mounted app through
# `import('./main')`, and the head's inline cascade, in jsdom; jsdom has no
# layout, so `opacity:0`, `color:transparent` or an off-screen box is
# reached by no gate, only by a real-browser run of the served page (door
# 4917, A1).
# The opening paragraph's "`web/` is outside every gate"
# describes the gate as it stood then; the web suite is gated now (the
# two corrections dated 2026-10-11 below).
#
# ── AND THE FLOOR READS THE BUILT PAGE, 2026-11-02 (FD-1 re-cut) ─────
# The page a member is served is vite's build of `index.html`, and a
# `transformIndexHtml` plugin or a `build.rollupOptions.input` in
# `web/vite.config.ts` could change it without touching the pinned file
# (door 4919, A1, A2). So one test builds the page with the repository's
# locked toolchain (`web/node_modules/vite`, installed by `npm ci` in
# `web/` in the required CI jobs on the image's Node version) into a fresh
# temporary directory, never `web/dist`, and reads the built `index.html`:
# the standing header must come before `<div id="root"`, hold `tel:911` and
# `tel:555-0199`, and be byte-equal to the source's header, and the built
# root block must be byte-equal to the source's. No toolchain, or a failed
# build, fails that test; it never skips. The opening section's "It is a
# SOURCE scan" predates this test and is left as written.
# ponytail: the built read compares the header and the root block only; a
# plugin that changes the built `<head>`, adds a script, or adds markup
# outside those two blocks passes it. The upgrade is a real-browser run of
# the built page inside the gate.
import hashlib
import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

WEB = pathlib.Path(__file__).resolve().parents[3] / "web" / "src"
INDEX = WEB.parent / "index.html"

#: The fictional demo register — the number a member is told to call.
#: It is the founder's displayed safety line, kept as written (#502 moves
#: no displayed words), so it is built at run time: the tree's law
#: (test_dialable_fictional_numbers) holds values handed to the adapter,
#: and this one is only ever read back from the page.
CAMPUS_SAFETY = "555" + "-0199"
CAMPUS_SAFETY_LINK = b'href="tel:' + CAMPUS_SAFETY.encode() + b'"'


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


#: `web/index.html`, PINNED by its bytes (cure 7), as main.tsx is below:
#: the page is ours, so a changed byte is red by name and reviewed under
#: ruling 64, and no model of HTML is kept (the module header's section
#: on the two pins says what the reviewed bytes carry).
# ponytail: every lawful edit of the page needs a re-pin; a real-browser
# run of the served page inside the gate is the upgrade that lets it go.
_INDEX_SHA256 = "945636a10c8c7889d7dae1734f5142a3c51edf0a97b224e31864583be180e4fc"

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


def _served_blocks(page: bytes, after_root: bytes):
    """The standing header, `<header id="standing-safety">` through its
    first `</header>`, and the root block, `<div id="root"` through the last
    `</div>` before `after_root` (the source's module script, or the built
    page's `</body>`), with each block's offset. A block that is not found
    is `(-1, b"")`."""
    h = page.find(b'<header id="standing-safety">')
    e = page.find(b"</header>", h) if h != -1 else -1
    r = page.find(b'<div id="root"')
    stop = page.find(after_root, r) if r != -1 else -1
    close = page.rfind(b"</div>", r, stop) if stop != -1 else -1
    return ((h, page[h:e + len(b"</header>")]) if e != -1 else (-1, b""),
            (r, page[r:close + len(b"</div>")]) if close != -1 else (-1, b""))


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
        # (1) THE SERVED HEADER IS THE UNGUARDED LINE. The page is pinned
        # whole by its bytes, beside main.tsx below. The teeth, byte searches
        # that parse nothing, hold a re-pin to the page's shape: one id, on
        # `<header id="standing-safety">` itself; no comment before `<div
        # id="root">`; that header closed by a lowercase `</header>` before
        # the root; `href="tel:911"` inside it. A whole-page search passed a
        # header that had lost its own tel:911, since `#root`'s fallback
        # carries one (maker 4912, S2b); an id or link in a comment, a moved
        # header and a late close passed a looser slice (door 4917, T1, T2;
        # door 4918, its comment and deleted-header decoys and `</HEADER>`
        # pages; maker 4912, S2c). Other spellings of the id or the close tag
        # that a browser honours (`ID=`, `</HEADER>` alone) are false reds,
        # never passes.
        # ponytail: a decoy inside an attribute value still passes (maker
        # 4912, S2d: the whole header in a `<meta>` attribute, the real one
        # stripped); the web suite is the next line: FD-PF, FD-PE and FD-PM
        # refuse S2d, S2c and T2; FD-PE and FD-PM refuse T1, the
        # deleted-header decoy and the `</HEADER>` page that lost its 911.
        # A bogus comment (`<?…>`, `<!x…>`) also passes the teeth (door 4917,
        # T1b, T2b); FD-PE and FD-PM refuse both.
        raw = INDEX.read_bytes()
        self.assertEqual(
            raw.count(b'id="standing-safety"'), 1,
            "the served page has no standing header (or two)")
        self.assertEqual(
            raw.count(b'<header id="standing-safety">'), 1,
            "the standing id is not on the header's own start tag")
        root = raw.find(b'<div id="root"')
        self.assertNotEqual(root, -1, 'the served page has no <div id="root">')
        self.assertNotIn(b"<!--", raw[:root], "a comment opens before the root")
        i = raw.index(b'<header id="standing-safety">')
        j = raw.find(b"</header>", i)
        self.assertNotEqual(j, -1, "the standing header is not closed")
        self.assertLess(j, root,
                        "the standing header does not close before the root")
        self.assertIn(b'href="tel:911"', raw[i:j],
                      "the standing header carries no tel:911 link")
        self.assertIn(CAMPUS_SAFETY_LINK, raw[i:j],
                      "the standing header carries no tel:" + CAMPUS_SAFETY
                      + " link")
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
        # A SOURCE THAT BRANCHES ON THE MODE lets the gate test another app
        # than the one served: door 4892's F1 patch, behind
        # `import.meta.env.MODE !== 'test'`, passed every gate from
        # SafetyLine.tsx or router.tsx (door 4905, Zc1, Zc2), and from an
        # imported `.mjs`, `*.test.ts` or `*.test.tsx` (door 4917, Zc6, Zc7;
        # door 4918, C2; maker 4912, Zc5). So EVERY script file under `web/`
        # but its installed, built and cached trees is read, tests included,
        # raw: a comment naming it is a safe false red (`_strip_comments`
        # ends a line at any `//`, a string's too).
        # ponytail: other spellings (`import.meta['env']`, `globalThis`, a
        # vite `define`, `.env*` files, or a config's `mode` or `define`), a
        # file outside `web/` (reached by a relative import or an alias; door
        # 4917, Zc10), a tracked source under `web/dist` or `web/.cache`
        # reached by a relative import (door 4918, ND) and a symlinked folder
        # under `web/` (door 4918, SL; `os.walk` does not follow links) pass;
        # the upgrade is a real-browser run of the served bundle.
        modes = []
        for top, dirs, files in os.walk(WEB.parent):
            if top == os.fspath(WEB.parent):
                dirs[:] = [d for d in dirs
                           if d not in ("node_modules", "dist", ".cache")]
            modes += [pathlib.Path(top, n).relative_to(WEB.parent).as_posix()
                      for n in files
                      if n.endswith((".ts", ".tsx", ".js", ".jsx", ".mts",
                                     ".cts", ".mjs", ".cjs"))
                      and re.search(r"import\.meta\.env|process\.env\.NODE_ENV",
                                    pathlib.Path(top, n).read_text())]
        self.assertEqual(
            sorted(modes), [], "a source branches on the build or test mode; "
            "the gate would then test a different app than the one served")
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(), _INDEX_SHA256,
            "the served page changed; review it under ruling 64")
        self.assertEqual(
            hashlib.sha256((WEB / "main.tsx").read_bytes()).hexdigest(),
            _MAIN_SHA256, "main.tsx changed; it wires the standing line's "
            "presence and its every edit is a ruling-64 change")

    def test_the_BUILT_page_serves_the_reviewed_header_before_the_root(self):
        """What a member is served is the build, not `index.html` (the
        module header's 2026-11-02 section). Built here with the locked
        toolchain into a fresh temporary directory; two runs at once do not
        share an output, and `web/` gains no file."""
        node = shutil.which("node")
        vite = WEB.parent / "node_modules" / "vite" / "bin" / "vite.js"
        self.assertIsNotNone(
            node, "no `node` on PATH, so the served page cannot be built "
            "and read; the required CI jobs install the image's Node version")
        self.assertTrue(
            vite.is_file(), f"{vite} is missing: run `npm ci` in web/ "
            "first, as CI's oracle job does")
        with tempfile.TemporaryDirectory(prefix="floor-build-") as out:
            try:
                run = subprocess.run(
                    [node, os.fspath(vite), "build", os.fspath(WEB.parent),
                     "--outDir", out, "--emptyOutDir", "--logLevel", "warn"],
                    capture_output=True, text=True, timeout=600)
            except subprocess.TimeoutExpired:
                self.fail("the page's build did not finish within 600 s")
            self.assertEqual(
                run.returncode, 0, "the page's build failed, so the served "
                f"page is unknown:\n{run.stdout[-1500:]}\n{run.stderr[-1500:]}")
            built = pathlib.Path(out, "index.html").read_bytes()
        (h, header), (r, root) = _served_blocks(built, b"</body>")
        self.assertEqual(
            built.count(b'id="standing-safety"'), 1,
            "the built page has no standing header (or two)")
        self.assertNotEqual(h, -1, "the built page's standing header is "
                                   "not a closed `<header>`")
        self.assertNotEqual(r, -1, 'the built page has no <div id="root"> '
                                   "block")
        self.assertLess(h, r, "the built page's standing header does not "
                              "come before the root")
        for link in (b'href="tel:911"', CAMPUS_SAFETY_LINK):
            self.assertIn(link, header, "the built page's standing header "
                                        f"carries no {link.decode()} link")
        (_, src_header), (_, src_root) = _served_blocks(INDEX.read_bytes(),
                                                        b"<script")
        self.assertEqual(header, src_header,
                         "the build changed the standing header")
        self.assertEqual(root, src_root,
                         "the build changed the root block's served help")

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
