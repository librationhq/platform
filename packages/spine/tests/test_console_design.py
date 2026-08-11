# PILOT ARC A · phase 1 — THE DESIGN LAW, MACHINE-PROVEN.
#
# `design/console/DESIGN.md` is the law extracted from the founder's locked
# candidate. This is the half of it a machine can hold: the contrast ledger,
# the one-home-of-colour rule, the two voices, and the closed type ladder.
#
# **WHY THIS IS PYTHON AND NOT VITEST.** `web/` sits outside every gate — CI
# runs `python evals/run_evals.py`, whose GATES are three python commands, and
# `web/src/a11y.test.tsx:25-29` says so in its own words: "`npm test` is a
# command a human must remember." A module under `packages/spine/tests/` is
# AUTO-DISCOVERED by `evals/statespec_shards.py` (`GLOB = "test*.py"`,
# round-robin partition, and `check_complete` REFUSES to run if any discovered
# module is unassigned), so this witness rides the existing gate today with
# zero edits to `evals/` — which pilot arc B owns.
#
# **AND IT CLOSES A HOLE NOTHING ELSE CAN REACH.** `a11y.test.tsx:141-144`
# records that under jsdom, colour-contrast comes back `incomplete`, not a
# pass: axe cannot measure contrast in that harness at all. A token-level
# proof is the only layer that can.
#
# No container, no network, stdlib only — it costs its shard nothing.
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

REPO = pathlib.Path(__file__).resolve().parents[3]
CONSOLE_CSS = REPO / "web" / "src" / "console" / "console-tokens.css"
CONSOLE_DIR = REPO / "web" / "src" / "console"

#: DESIGN.md §3.1 — Switzer speaks every human word, JetBrains Mono speaks
#: only what the machine produced. There is no third face.
THE_TWO_VOICES = ("Switzer", "JetBrains Mono")

#: DESIGN.md §3.2 — the ladder is a CLOSED SET. A builder uses a rung, never
#: a new value. Recorded as-drawn from the candidate (19 rungs; the seven
#: ±0.5px clusters are flagged §11-A3, not collapsed).
THE_LADDER = {
    "21px", "19px", "18px", "17px", "16.5px", "16px", "15.5px", "15px",
    "14.5px", "14px", "13.5px", "13px", "12.5px", "12px", "11.5px", "11px",
    "10.5px", "10px", "9px",
}


# ── WCAG 2.x sRGB relative luminance — the same math the sister repo's
#    pulse-brand-check.mjs uses. Textbook; written out so nothing is taken on
#    faith from a dependency this repo does not have. ───────────────────────
def _channel_lin(v: float) -> float:
    c = v / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def _rel_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    return (0.2126 * _channel_lin(r)
            + 0.7152 * _channel_lin(g)
            + 0.0722 * _channel_lin(b))


def contrast_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    lf, lb = _rel_luminance(fg), _rel_luminance(bg)
    hi, lo = max(lf, lb), min(lf, lb)
    return (hi + 0.05) / (lo + 0.05)


def _hex_rgb(text: str) -> tuple[int, int, int]:
    h = text.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def resolve(value: str, over: tuple[int, int, int] | None):
    """A token's value as RGB, alpha-composited over `over` when translucent.

    **COMPOSITING IS THE POINT, NOT A NICETY.** The one defect this file was
    written to catch (`--on-acc-soft`, DESIGN.md §11-A1) is a *translucent*
    ink whose failure is invisible to any check that only reads solid hexes:
    `rgba(16,18,20,.72)` looks like a dark ink and is one — over a dark
    button it composites to 1.08:1 and the signer's name disappears.
    """
    value = value.strip()
    if value.startswith("#"):
        return _hex_rgb(value)
    m = re.match(r"rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)"
                 r"(?:[,/\s]+([\d.]+))?\s*\)", value)
    if not m:
        return None
    r, g, b = (float(m.group(i)) for i in (1, 2, 3))
    a = float(m.group(4)) if m.group(4) is not None else 1.0
    if a >= 1.0:
        return round(r), round(g), round(b)
    if over is None:
        return None
    return tuple(round(c * a + o * (1 - a)) for c, o in zip((r, g, b), over))


_LIGHT_SCOPE = "@media (prefers-color-scheme: light)"
_DECL = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+);")
_PAIR = re.compile(
    r"@contrast-(dark|light)\s+(--[a-z0-9-]+)\s+on\s+(--[a-z0-9-]+)"
    r"\s*>=\s*([\d.]+)\s*--\s*(.+)")


def _themes(css: str) -> dict[str, dict[str, str]]:
    """{'dark': {...}, 'light': {...}} — light DERIVES from dark (L20, L249).

    The split is positional: everything before the light media query is the
    primary theme; the block inside it overrides. A light theme parsed as its
    own independent map would silently pass every pair it forgot to
    redeclare, which is the exact leak the lineage's guard closes by excising
    dark scopes from the light text.

    **COMMENTS ARE STRIPPED FIRST, and the first run of this file is why.**
    The token sheet documents each cure in prose that necessarily QUOTES the
    values it is about ("--acc:#1b1d20"), so an uncommented parse read a
    paragraph as a declaration and lost every token after it. Stripped here,
    in the one function every theme read goes through — the ledger itself
    lives inside a comment and is parsed separately, off the raw text.
    """
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    head, _, tail = css.partition(_LIGHT_SCOPE)
    dark = dict(_DECL.findall(head))
    light = dict(dark)
    depth, end = 0, None
    for i, ch in enumerate(tail):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = i
                break
    self_test_block = tail[:end] if end is not None else tail
    light.update(dict(_DECL.findall(self_test_block)))
    return {"dark": dark, "light": light}


class ConsoleContrastLedgerTest(unittest.TestCase):
    """DESIGN.md §2.5 / §12."""

    @classmethod
    def setUpClass(cls):
        cls.css = CONSOLE_CSS.read_text(encoding="utf-8")
        cls.themes = _themes(cls.css)
        cls.pairs = _PAIR.findall(cls.css)

    def test_the_ledger_is_wired_at_all(self):
        # SILENCE IS NEVER A PASS. An unwired guard reports exactly what a
        # guard over a perfect palette reports, and this file's whole value
        # is that it cannot be quoted as a floor it never checked.
        self.assertTrue(self.pairs, "no @contrast pairs declared — the AA "
                                    "guard is unwired and must not look green")
        themes = {p[0] for p in self.pairs}
        self.assertEqual(themes, {"dark", "light"},
                         f"both themes must be proven; declared: {themes}")

    def test_both_themes_actually_redeclare_tokens(self):
        # A theme with pairs but no tokens of its own has nothing to check
        # against — the pairs would silently re-prove the other theme.
        self.assertIn(_LIGHT_SCOPE, self.css)
        overrides = {k for k, v in self.themes["light"].items()
                     if self.themes["dark"].get(k) != v}
        self.assertGreater(len(overrides), 10,
                           "the light theme barely overrides anything — the "
                           "light ledger has nothing of its own to check")

    def test_every_light_pair_is_mirrored_in_dark(self):
        # Every pair proven in one theme must be re-proven in the other, or a
        # palette can regress in exactly the theme nobody declared. Both
        # directions: a dark-only pair is the same hole facing the other way.
        dark = {(fg, bg) for t, fg, bg, _, _ in self.pairs if t == "dark"}
        light = {(fg, bg) for t, fg, bg, _, _ in self.pairs if t == "light"}
        self.assertEqual(light - dark, set(),
                         "declared in light but never proven in dark")
        self.assertEqual(dark - light, set(),
                         "declared in dark but never proven in light")

    def test_every_declared_pair_meets_its_floor(self):
        failures = []
        for theme, fg_tok, bg_tok, minimum, why in self.pairs:
            tokens = self.themes[theme]
            self.assertIn(fg_tok, tokens, f"{fg_tok} undefined in {theme}")
            self.assertIn(bg_tok, tokens, f"{bg_tok} undefined in {theme}")
            bg = resolve(tokens[bg_tok], None)
            self.assertIsNotNone(
                bg, f"{bg_tok} is not a solid colour in {theme} — a "
                    f"translucent background cannot anchor a contrast proof")
            fg = resolve(tokens[fg_tok], bg)
            self.assertIsNotNone(fg, f"cannot resolve {fg_tok} in {theme}")
            ratio = contrast_ratio(fg, bg)
            if ratio < float(minimum):
                failures.append(
                    f"{theme.upper()}: {fg_tok} on {bg_tok} is "
                    f"{ratio:.2f}:1 — under AA {minimum}:1  ({why.strip()})")
        self.assertEqual(failures, [], "\n  " + "\n  ".join(failures))

    def test_the_two_CURED_defects_are_still_CATCHABLE(self):
        # **THE DOOR.** Every assertion above passes because the palette was
        # cured before the file was written — which is precisely the shape of
        # a witness that proves nothing. This runs the same math on the
        # candidate's ORIGINAL values and asserts they are BELOW the floor.
        # If someone weakens the compositing, the parser, or the threshold,
        # this test goes red even though the live palette is fine.
        #
        # A1 (L71): `.fill small` hardcodes rgba(16,18,20,.72). In LIGHT the
        # fill face is dark (--acc:#1b1d20 / --acc-hi:#26282c) with white
        # text, so the caption naming the signer becomes invisible.
        original = "rgba(16,18,20,.72)"
        for face in ("#1b1d20", "#26282c"):
            bg = _hex_rgb(face)
            ratio = contrast_ratio(resolve(original, bg), bg)
            self.assertLess(ratio, 4.5,
                            f"the A1 defect no longer reproduces on {face} — "
                            f"this guard has stopped discriminating")
            self.assertLess(ratio, 1.5, "A1 was INVISIBLE, not merely dim")
        # …and the cure passes on the same faces.
        cured = self.themes["light"]["--on-acc-soft"]
        for face in ("#1b1d20", "#26282c"):
            bg = _hex_rgb(face)
            self.assertGreaterEqual(
                contrast_ratio(resolve(cured, bg), bg), 4.5)

        # A2 (L51 vs L266): the light theme re-darkens the sandbox strip but
        # not the amber inside it, so the word "SANDBOX" — the
        # non-production marker itself — falls under AA.
        strip = _hex_rgb("#1b1d20")
        self.assertLess(contrast_ratio(_hex_rgb("#7d590f"), strip), 4.5,
                        "the A2 defect no longer reproduces")
        self.assertGreaterEqual(
            contrast_ratio(_hex_rgb("#e2ab55"), strip), 4.5)


class ConsoleTokenDisciplineTest(unittest.TestCase):
    """DESIGN.md §2 (one home of colour), §3.1 (two voices), §3.2 (ladder)."""

    def _console_sources(self):
        for path in sorted(CONSOLE_DIR.rglob("*")):
            if path.suffix in (".css", ".ts", ".tsx") and path != CONSOLE_CSS:
                yield path

    def test_colour_literals_live_ONLY_in_the_token_sheet(self):
        # "The palette has exactly one home." A raw hex in a component is how
        # a design system stops being one — it is invisible to the ledger
        # above, so it can never be proven and never be re-themed.
        hexes = re.compile(r"#[0-9a-fA-F]{3,8}\b")
        funcs = re.compile(r"\b(?:rgba?|hsla?)\s*\(")
        offenders = []
        for path in self._console_sources():
            text = re.sub(r"/\*.*?\*/", "", path.read_text(encoding="utf-8"),
                          flags=re.S)
            rel = path.relative_to(REPO)
            offenders += [f"{rel}: raw {m.group(0)} — colour comes from a "
                          f"--token in console-tokens.css"
                          for m in hexes.finditer(text)]
            offenders += [f"{rel}: raw {m.group(0)} colour literal — move it "
                          f"into a token" for m in funcs.finditer(text)]
        self.assertEqual(offenders, [], "\n  " + "\n  ".join(offenders))

    def test_font_family_is_only_ever_one_of_the_two_voices(self):
        css = CONSOLE_CSS.read_text(encoding="utf-8")
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        offenders = []
        for stack in re.findall(r"--(?:ui|mono)\s*:\s*([^;]+);", css):
            lead = stack.strip().split(",")[0].strip().strip("'\"")
            if lead not in THE_TWO_VOICES:
                offenders.append(f"a voice stack leads with {lead!r} — it "
                                 f"must lead with one of {THE_TWO_VOICES}")
        # Every other font declaration must go through those two tokens.
        for decl in re.findall(r"font-family\s*:\s*([^;}]+)", css):
            if not re.fullmatch(r"var\(--(?:ui|mono)\)|inherit", decl.strip()):
                offenders.append(f"font-family {decl.strip()!r} is not a "
                                 f"voice — use var(--ui) or var(--mono)")
        # …including the `font:` shorthand, which is where a third face would
        # actually sneak in.
        for decl in re.findall(r"[^-]font\s*:\s*([^;}]+)", css):
            for family in re.findall(r"var\(--([a-z0-9-]+)\)", decl):
                if family not in ("ui", "mono") and not family.startswith("fs-"):
                    offenders.append(f"font shorthand pulls --{family}")
        self.assertEqual(offenders, [], "\n  " + "\n  ".join(offenders))

    def test_every_font_size_comes_from_the_closed_ladder(self):
        # The candidate uses 19 distinct sizes and the ladder names all 19
        # (DESIGN.md §3.2). The point of a closed set is that a TWENTIETH
        # cannot appear — a scale that grows by one value per screen is not a
        # scale.
        css = re.sub(r"/\*.*?\*/", "",
                     CONSOLE_CSS.read_text(encoding="utf-8"), flags=re.S)
        declared = {v.strip() for k, v in _DECL.findall(css)
                    if k.startswith("--fs-")}
        self.assertEqual(declared, THE_LADDER,
                         "the --fs-* rungs drifted from the ladder "
                         "DESIGN.md §3.2 records as-drawn")
        raw = []
        for decl in re.findall(r"font-size\s*:\s*([^;}]+)", css):
            if not decl.strip().startswith("var(--fs-"):
                raw.append(decl.strip())
        for decl in re.findall(r"[^-]font\s*:\s*([^;}]+)", css):
            for lit in re.findall(r"(?<![\w.-])(\d+(?:\.\d+)?px)", decl):
                raw.append(lit)
        self.assertEqual(raw, [], f"raw font-size(s) outside the ladder: "
                                  f"{raw} — use a var(--fs-*) rung")


if __name__ == "__main__":
    unittest.main()
