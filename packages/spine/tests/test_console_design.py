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
#
# **AND "STDLIB ONLY" IS AGAIN TRUE, HAVING BRIEFLY STOPPED BEING.** For one
# afternoon this module imported `acting_panels` from `test_reason_visible`,
# which imports `psycopg` and fourteen spine modules at module scope — so a
# pure source scan that had imported fine at `4f4da5e` could no longer be
# imported without a database driver installed, while this line went on
# claiming otherwise. The shared definition was the right instinct and the
# direction was backwards: the census of acting panels needs a directory
# listing and a regex, and it now lives HERE, in the module with no
# dependencies, and `test_reason_visible` imports it from this side. **The
# coupling is fixed, not the sentence** — a comment edited to match a
# regression is how a claim becomes a lie slowly.
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

REPO = pathlib.Path(__file__).resolve().parents[3]
CONSOLE_CSS = REPO / "web" / "src" / "console" / "console-tokens.css"
CONSOLE_DIR = REPO / "web" / "src" / "console"

#: **THE ACTING PANELS, KEYED ON FILE IDENTITY — WHICH A FORMATTER CANNOT
#: CHANGE.** This is the ONE definition, shared with
#: `test_reason_visible.py`'s arming gate, which imports it from here.
#:
#: ~~Derived alone, from `const [reason, setReason] = useState('')`.~~ —
#: RETIRED 2026-08-30, the same afternoon it landed, because a door drove it
#: and it was a REGRESSION against the `ACT_CLOCK_SITES` dict it replaced.
#: The retired dict keyed on the FILE NAME. The derivation keyed on the
#: SOURCE SHAPE. Re-driven at this tip, against a copy of the console under
#: `/tmp`:
#:
#:   · `useState('')` → `React.useState('')` in `Holds.tsx` — one token,
#:     behaviour-preserving, what any formatter or codemod does — and the
#:     subject silently drops from six panels to five.
#:   · Then `setTimeout(commit, HOLD_MS)` → `commit()` on that same panel: a
#:     §7.5 hold ceremony that seals the INSTANT a finger lands, on a screen
#:     that ends people's claim on being told. **`Ran 1 test · OK`.**
#:   · The retired dict, keyed on the name, catches the second edit whatever
#:     the first one spells.
#:
#: **SO THE LIST IS THE SUBJECT AGAIN AND THE DERIVATION IS A COMPLETENESS
#: CHECK OVER IT, NEVER A REPLACEMENT FOR IT** — the shape
#: `test_human_act_actor.py`'s tooth two already uses, and the shape
#: `test_tenancy_guard.py` states as *"the list below is the exemptions, not
#: the subjects."* Both directions are checked below, so the list cannot go
#: stale in either: a panel that starts collecting a reason and is not here
#: is RED, and a name here whose panel no longer matches the marker is RED
#: too — which is exactly the reformat, caught loudly instead of silently
#: shrinking the subject.
ACT_PANELS = frozenset({
    "CaseRoom.tsx", "ConsoleShell.tsx", "Dispatch.tsx",
    "Escalations.tsx", "Holds.tsx", "Quarantine.tsx",
    # (2026-11-26, issue #528) the shield seats' record requests: each act
    # seals a seat's answer, pass or bulk answer in that seat's name, and the
    # pass carries a reason (a closed choice), so it is an acting panel and
    # every act is the house's hold ceremony on `HOLD_MS`
    "RecordRequests.tsx",
    # (2026-12-13, issue #652) the open appeals operator panel: answering an
    # appeal and taking an appeal over both collect a typed reason via
    # `useDraft` and commit through the house's hold ceremony on `HOLD_MS`
    "Appeals.tsx",
    # (2026-12-14, Phase 3B PR-2) bounded serious-event mode panel: activate,
    # renew, and stand-down each require a visible reason and the house's hold
    # ceremony on `HOLD_MS`
    "SeriousEvent.tsx",
    # (2026-12-22, Wave J #3747 PR B1) notice action controls panel: withdraw
    # approved notice collects a typed reason via `useDraft` and commits
    # through the shared house hold ceremony on `HOLD_MS`
    "CardNoticeActions.tsx",
    # (2026-12-20, Wave K #3748 Group 1) card work actions panel: triage
    # ratification, manual route override, not-campus close, and ride-back
    # approval collect a typed reason via `useDraft`, and all six card/work-order
    # acts commit through the house's hold ceremony on `HOLD_MS`
    "CardWorkActions.tsx",
    # (2026-12-20, Wave O #3748 Group 3) governed emergency-handoff panel:
    # artifact ratify, artifact revoke, and episode claim each collect a typed
    # reason via `useDraft` and commit through the house's hold ceremony on
    # `HOLD_MS`
    "EmergencyHandoff.tsx",
    # (2026-12-20, Wave P / #3748 Group 4) campus-wide stale tasks panel:
    # resolving a stale escalation task collects a typed reason via `useDraft`
    # and commits through the house's hold ceremony on `HOLD_MS`
    "StaleTasks.tsx",
    # (2026-12-20, issue #3743 / Founder Ruling B3) institutional retention
    # policy two-human proposals, legal holds, and clock pauses: every act
    # requires a visible reason via `useDraft` and the house's hold ceremony
    # on `HOLD_MS`
    "Retention.tsx",
})

#: THE HOUSE'S OWN MARKER for a panel that collects an operator's typed
#: reason. Uniform across all six today. It is the COMPLETENESS instrument,
#: never the census — see `ACT_PANELS`. (Issue 534, round two: a panel's
#: reason may live in `session.ts::useDraft`, the page-memory store that
#: outlives a session that ended, so the marker reads `useDraft` too — the
#: lawful change this marker's own test says to make here.)
_REASON_STATE = re.compile(r"const\s*\[\s*reason\s*,\s*set\w+\s*\]"
                           r"\s*=\s*use(?:State|Draft)\b")
_JS_COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.S)


def panel_source(name: str) -> str:
    return (CONSOLE_DIR / name).read_text()


def console_surfaces() -> list[str]:
    """Every operator surface the tree HAS — derived, so a file added
    tomorrow is in this list the day it exists."""
    return sorted(p.name for p in CONSOLE_DIR.glob("*.tsx")
                  if not p.name.endswith((".test.tsx", ".spec.tsx")))


def derived_act_panels() -> list[str]:
    """The SHAPE half: every console surface whose source carries the house's
    reason-state marker. Checked AGAINST `ACT_PANELS`, never used instead of
    it."""
    return sorted(n for n in console_surfaces()
                  if _REASON_STATE.search(_JS_COMMENT.sub(" ", panel_source(n))))


def acting_panels() -> list[str]:
    """The subject every acting-panel guard iterates: the DECLARED list."""
    return sorted(ACT_PANELS)


#: DESIGN.md §3.1 — Switzer speaks every human word, JetBrains Mono speaks
#: only what the machine produced. There is no third face.
THE_TWO_VOICES = ("Switzer", "JetBrains Mono")

#: DESIGN.md §3.2 — the ladder is a CLOSED SET. A builder uses a rung, never
#: a new value. Recorded as-drawn from the candidate (the seven ±0.5px
#: clusters are flagged §11-A3, not collapsed).
#:
#: **19 RUNGS, AND THE CANDIDATE DRAWS 20 — the one exclusion, named.** The
#: twentieth is `22px`, used exactly once, at L60 on `.screenhead h2`: the
#: per-screen title of the six-screen presentation page, which §7.6 lists as
#: artifact scaffolding that MUST NOT be built. A bare "19" here read as a
#: miscount of his drawing; it is a product ladder with one excluded value.
THE_LADDER = {
    "21px", "19px", "18px", "17px", "16.5px", "16px", "15.5px", "15px",
    "14.5px", "14px", "13.5px", "13px", "12.5px", "12px", "11.5px", "11px",
    "10.5px", "10px", "9px",
}

#: DESIGN.md §2.5 — the ledger's SIZE is part of the law. A pair that
#: disappears takes its floor with it silently, so the count is pinned and
#: the narrative in DESIGN.md §2.5 quotes these same numbers.
LEDGER_PAIRS_PER_THEME = 34

#: DESIGN.md §7.5 — the two durations that are DELIBERATION TIME, not
#: decoration, and therefore survive `prefers-reduced-motion` (§11-A10).
SAFETY_DURATIONS = {"--dur-hold-sign": "900ms", "--dur-freeze-throw": "3000ms"}
SAFETY_MARKER = "[data-safety-motion]"
_REDUCED_SCOPE = "@media (prefers-reduced-motion: reduce)"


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


#: DESIGN.md §2.0/§12 — "the palette has exactly one home". The forms a
#: builder can actually write a colour in, ALL of them: the first cut knew
#: only `#hex`, `rgb()` and `hsl()`, so `oklch(.7 .1 160)` — which every
#: current browser renders and every design tool now exports — walked
#: straight past a guard whose whole claim is that nothing gets past it.
#: `color-mix` before `color`, and every leg word-anchored, so `oklch` is
#: not read as an `lch` inside it.
_COLOUR_FN = re.compile(
    r"\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color-mix|color|light-dark)"
    r"\s*\(", re.I)
_HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
_VALUE = re.compile(r":\s*([^;{}]+)")
#: The CSS named set — the other way to write a colour without a function
#: or a hash. Kept to the unambiguous basics: these are colours in a value
#: and nothing else, so a false positive costs a rename and a miss costs
#: an unprovable, unthemeable literal.
NAMED_COLOURS = frozenset(
    "aqua black blue fuchsia gray grey green lime maroon navy olive orange "
    "purple red silver teal white yellow".split())


def _colour_literals(text: str) -> list[str]:
    """Every raw colour in `text` — the one function both callers use.

    A named colour counts when it is the WHOLE value (`color: 'white'`) or a
    bare word in an unquoted one (`border: 1px solid red`). Inside a quoted
    string of prose it does not: this console names real buildings, and a
    guard that fails on `"Silver Creek Hall"` is a guard someone turns off.
    """
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    found = [m.group(0) for m in _HEX.finditer(text)]
    found += [m.group(0) for m in _COLOUR_FN.finditer(text)]
    for value in _VALUE.findall(text):
        bare = value.strip().strip("'\"").strip()
        if bare.lower() in NAMED_COLOURS:
            found.append(bare)
            continue
        unquoted = re.sub(r"'[^']*'|\"[^\"]*\"", " ", value)
        found += [w for w in re.findall(r"[a-zA-Z-]+", unquoted)
                  if w.lower() in NAMED_COLOURS]
    return found


#: **JSX WRITES CSS IN camelCase, AND BOTH FONT GUARDS WERE BLIND TO IT.**
#: They match `font-family:` / `font-size:` — CSS syntax — while a React
#: builder writes `style={{ fontSize: '21.3px' }}`, which is the same
#: declaration with the hyphen spelled as a capital letter. **The candidate's
#: own L352 carries `style="font-size:12px"`**, so faithful transcription of
#: the rail's `AI spend` row walks a twentieth size into the closed ladder
#: through the one door neither guard was watching. Normalising here rather
#: than adding two more regexes: an inline style IS CSS, and the two laws
#: about what a builder writes should not have to be stated twice per syntax.
_JSX_CSS_PROP = re.compile(r"\bfont(Family|Size)\b")


def _as_css(text: str) -> str:
    return _JSX_CSS_PROP.sub(
        lambda m: "font-" + m.group(1).lower(), text)


def _voice_offenders(text: str) -> list[str]:
    """Every font declaration in `text` that is not one of the two voices.

    Split out of the file loop so a door can feed it the exact strings a
    builder could write — the `_colour_literals` precedent, and the reason
    is the same one that test states: a scan is only ever as good as its
    regex, and an untested regex that matches nothing is indistinguishable
    from a clean tree.
    """
    text = _as_css(text)
    out = []
    for stack in re.findall(r"--(?:ui|mono)\s*:\s*([^;]+);", text):
        lead = stack.strip().split(",")[0].strip().strip("'\"")
        if lead not in THE_TWO_VOICES:
            out.append(f"a voice stack leads with {lead!r} — it must lead "
                       f"with one of {THE_TWO_VOICES}")
    # Every other font declaration must go through those two tokens.
    for decl in re.findall(r"font-family\s*:\s*([^;}]+)", text):
        if not re.fullmatch(r"var\(--(?:ui|mono)\)|inherit", decl.strip()):
            out.append(f"font-family {decl.strip()!r} is not a voice — use "
                       f"var(--ui) or var(--mono)")
    for decl in re.findall(r"[^-]font\s*:\s*([^;}]+)", text):
        for family in re.findall(r"var\(--([a-z0-9-]+)\)", decl):
            if family not in ("ui", "mono") and not family.startswith("fs-"):
                out.append(f"font shorthand pulls --{family}")
        # **F8 — THE SLOT THE SHORTHAND CHECK ABOVE COULD NOT SEE.** It only
        # ever inspected `var()`s, so a shorthand carrying a LITERAL family
        # — `font: 500 var(--fs-meta)/1.7 "Comic Sans MS"` — offered it
        # nothing to iterate and passed clean, while the ladder guard saw no
        # raw px and passed too. The comment above that loop named this exact
        # sneak ("the `font:` shorthand, which is where a third face would
        # actually sneak in") and then did not catch it. The shorthand's
        # family is its LAST component, so that is what gets asserted.
        if not re.search(r"var\(--(?:ui|mono)\)\s*$", decl.strip()):
            out.append(f"font shorthand {decl.strip()!r} does not end in a "
                       f"voice — its family slot must be var(--ui) or "
                       f"var(--mono)")
    return out


def _raw_sizes(text: str) -> list[str]:
    """Every font size in `text` that is not a `var(--fs-*)` rung."""
    text = _as_css(text)
    out = [decl.strip()
           for decl in re.findall(r"font-size\s*:\s*([^;}]+)", text)
           if not decl.strip().startswith("var(--fs-")]
    for decl in re.findall(r"[^-]font\s*:\s*([^;}]+)", text):
        out += re.findall(r"(?<![\w.-])(\d+(?:\.\d+)?px)", decl)
    return out


_LIGHT_SCOPE = "@media (prefers-color-scheme: light)"
_DECL = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+);")
_PAIR = re.compile(
    r"@contrast-(dark|light)\s+(--[a-z0-9-]+)\s+on\s+(--[a-z0-9-]+)"
    r"\s*>=\s*([\d.]+)\s*--\s*(.+)")


def _brace_block(css: str, marker: str) -> str | None:
    """The brace-matched `{…}` that follows `marker`; None when absent.

    One matcher for the two at-rule blocks this file reads — the light
    theme's and the reduced-motion override's. `None` is a real answer and
    every caller must treat it as one: a block that is not there is not a
    block that is empty.
    """
    _, sep, tail = css.partition(marker)
    if not sep:
        return None
    depth = 0
    for i, ch in enumerate(tail):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return tail[:i]
    return tail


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
    head, _, _ = css.partition(_LIGHT_SCOPE)
    dark = dict(_DECL.findall(head))
    light = dict(dark)
    light.update(dict(_DECL.findall(_brace_block(css, _LIGHT_SCOPE) or "")))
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
        # AND THE COUNT IS PINNED. DESIGN.md §2.5 narrates this ledger by
        # its size ("32 pairs per theme, 64 assertions") and a narrated
        # number that no machine holds is a number that drifts. A pair
        # deleted here takes its floor with it in silence; this is what
        # makes that deletion loud.
        for theme in ("dark", "light"):
            n = sum(1 for p in self.pairs if p[0] == theme)
            self.assertEqual(
                n, LEDGER_PAIRS_PER_THEME,
                f"the {theme} ledger declares {n} pairs, not "
                f"{LEDGER_PAIRS_PER_THEME} — if that is intended, DESIGN.md "
                f"§2.5's narrative numbers move in the same commit")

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

    def test_the_THREE_CURED_defects_are_still_CATCHABLE(self):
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

        # A9 (L208/L268): the export button's caption — and **the pair A1's
        # own argument cited as its exculpating evidence.** A1 reasoned that
        # `.fill small` was an oversight *because its sibling `.sealbtn
        # small` IS cured at L268*; the sibling's light cure,
        # rgba(255,255,255,.75), is itself 4.18:1 on the gradient's TOP stop.
        # The audit found two defects of three and used the third as proof of
        # the first.
        top = _hex_rgb("#0f6f5c")
        self.assertLess(contrast_ratio(resolve("rgba(255,255,255,.75)", top),
                                       top), 4.5,
                        "the A9 defect no longer reproduces — this guard has "
                        "stopped discriminating")
        for stop in ("--seal", "--seal-deep"):
            for theme in ("dark", "light"):
                bg = _hex_rgb(self.themes[theme][stop])
                self.assertGreaterEqual(
                    contrast_ratio(
                        resolve(self.themes[theme]["--on-seal-soft"], bg), bg),
                    4.5, f"the A9 cure fails on {stop} in {theme}")

    def test_the_TIGHTEST_translucent_pair_is_pinned_to_its_VALUE(self):
        # **EVERY OTHER ASSERTION IN THIS FILE IS AN INEQUALITY, AND AN
        # INEQUALITY SURVIVES THE COMPOSITING BEING DELETED.** Drop the alpha
        # blend and `--on-seal-soft` dark stops being the ink that renders
        # and becomes flat #04140f, which reads 7.79:1 — a BIGGER number,
        # comfortably over every `>=` in this file, describing a caption
        # nobody will ever see. A floor cannot catch that; a value can. This
        # pins the number itself, on the tightest pair in the ledger — so the
        # one pair whose margin is worth watching is also the one holding the
        # compositing in place. (Mutation-verified: neutering `resolve`'s
        # compositing line moves this to 7.79 and turns it red.)
        seal = _hex_rgb(self.themes["dark"]["--seal"])
        self.assertAlmostEqual(
            contrast_ratio(resolve(self.themes["dark"]["--on-seal-soft"],
                                   seal), seal),
            4.64, delta=0.05,
            msg="--on-seal-soft on --seal (dark) is no longer 4.64:1 — either "
                "the token moved or the alpha compositing stopped happening")


#: DESIGN.md §7.5's two DRAWN clocks, by the names
#: `test_the_CLOCK_THAT_COMMITS_matches_the_ring_it_draws` pins to
#: `--dur-hold-sign` and `--dur-freeze-throw`. A console act's timer takes one
#: of these two identifiers and nothing else — that is what makes the clock
#: guard's hold on the CONSTANT a hold on the ACT.
DRAWN_CLOCKS = ("HOLD_MS", "FREEZE_HOLD_MS")

#: **THE SUBJECT IS `ACT_PANELS`; THIS DICT ONLY RAISES A FLOOR IT CANNOT
#: LOWER.**
#:
#: ~~`ACT_CLOCK_SITES = {"CaseRoom.tsx": 2, …}`~~ — RETIRED 2026-08-30. It
#: was a per-file dict that was BOTH the census and the floor, and its own
#: comment carried the instruction *"If a lawful new act arrives, raise its
#: floor in the same commit"* directly above the record that this had been
#: written and then not kept, twice. ~~*"The cure applied nine days ago was
#: to type two more names"*~~ — that sentence was wrong and is corrected
#: here rather than deleted: `git log -S` puts the dict's creation at
#: `4d41ebc`, **2026-08-21**, with FOUR names — `Dispatch.tsx` and
#: `Holds.tsx` did not exist yet. The two extra names were typed **today**.
#: Nine days ago nobody failed to keep it; today somebody did, once.
#:
#: **WHAT SPLITS FROM WHAT.** The census moved to `ACT_PANELS` above, keyed
#: on file identity with the derivation checking it in both directions. This
#: dict is now ONLY the per-file floor, and it CAN ONLY RAISE — `max(1, …)`,
#: which is what the sentence below always claimed and what `.get(name, 1)`
#: did not do: `.get` reads a typed `0` as a full exemption, and one was
#: driven green. A panel missing from this dict still floors at 1, so
#: forgetting to add a new one costs a slightly loose floor and never a
#: hole.
#:
#: **THE VACUITY CASE IS THE ONE THIS FLOOR CATCHES, AND IT IS THE WORSE
#: ONE.** The sweep below is derived (`rglob`), so a BAD clock reds on its
#: own; what only a floor can see is a clock that is not there at all. One
#: planted acting panel, one run, two states:
#:
#:   · `setTimeout(commit, 250)` — a BAD clock — RED, named file:line.
#:   · `commit()` — NO CLOCK AT ALL, a hold ceremony that seals the instant
#:     a finger lands — `Ran 17 tests · OK`.
_MORE_THAN_ONE_CEREMONY = {
    # Two separate hold components — `sign` and `refuse` — where every other
    # panel shares one. Measured, not assumed.
    "CaseRoom.tsx": 2,
}


def _mask_noncode(src: str) -> str:
    """`src` with every comment, string, template literal and regex literal
    replaced by SPACES of the same length (newlines kept, so offsets and line
    numbers both survive).

    **WHY A LEXER AND NOT A PAREN-WALK.** The guard below has to find the
    matching `)` of a `setTimeout(` call and split its arguments on top-level
    commas. Over raw text, a single string argument carrying `,` or `)` —
    `setTimeout(() => log('a, b)'), 1)` — closes the call early and hands the
    guard the wrong token, which is a kill switch that reads green. Blanking
    the non-code first makes the walk a walk over CODE, and a string delay
    (`setTimeout(commit, '900')`) collapses to nothing, which the guard then
    refuses by name rather than mistaking for a constant.

    Two deliberate ceilings, stated rather than glossed: a `${…}` hole in a
    template literal is blanked WITH its template (no console act's clock
    lives in one, and the site floors above go RED if one ever hides there),
    and `/` after `<` is read as a JSX closing tag rather than a regex, which
    is what `.tsx` actually means by it.
    """
    out = list(src)
    n = len(src)

    def blank(a: int, b: int) -> None:
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    i, prev = 0, ""
    while i < n:
        c = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "/":
            j = src.find("\n", i)
            j = n if j < 0 else j
            blank(i, j); i = j; continue
        if c == "/" and nxt == "*":
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            blank(i, j); i = j; continue
        if c in "'\"":
            j = i + 1
            while j < n and src[j] != c and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            j = min(j + 1, n)
            blank(i, j); i, prev = j, c; continue
        if c == "`":
            j, depth = i + 1, 0
            while j < n:
                ch = src[j]
                if ch == "\\":
                    j += 2; continue
                if ch == "$" and j + 1 < n and src[j + 1] == "{":
                    depth += 1; j += 2; continue
                if ch == "}" and depth:
                    depth -= 1; j += 1; continue
                if ch == "`" and not depth:
                    break
                j += 1
            j = min(j + 1, n)
            blank(i, j); i, prev = j, c; continue
        # A regex literal can only START where a value can — never after an
        # identifier, a literal, a closing bracket, or a JSX `<`.
        if (c == "/" and prev not in ")]}`'\"<"
                and not (prev.isalnum() or prev in "_$")):
            j, in_class = i + 1, False
            while j < n:
                ch = src[j]
                if ch == "\\":
                    j += 2; continue
                if ch == "\n":
                    j = -1; break          # unterminated: it was division
                if ch == "[":
                    in_class = True
                elif ch == "]":
                    in_class = False
                elif ch == "/" and not in_class:
                    break
                j += 1
            if j > 0 and j < n:
                blank(i, j + 1); i, prev = j + 1, "/"; continue
        if not c.isspace():
            prev = c
        i += 1
    return "".join(out)


def _settimeout_delays(src: str):
    """`(line_number, delay_source)` for every real `setTimeout(` call in
    `src` — the delay being the call's SECOND argument, which is what
    `setTimeout` means by a delay (a third argument is passed on to the
    callback and is not a clock at all). `None` where the call names no
    second argument, which is a clock of zero written as an omission."""
    masked = _mask_noncode(src)
    for m in re.finditer(r"\bsetTimeout\s*\(", masked):
        i, depth = m.end(), 1
        while i < len(masked) and depth:
            depth += {"(": 1, ")": -1}.get(masked[i], 0)
            i += 1
        call = masked[m.end():i - 1]
        args, depth, start = [], 0, 0
        for j, ch in enumerate(call):
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                depth -= 1
            elif ch == "," and depth == 0:
                args.append(call[start:j]); start = j + 1
        args.append(call[start:])
        delay = args[1].strip() if len(args) > 1 else None
        yield src.count("\n", 0, m.start()) + 1, delay


_IMPORT_FROM_PREFIX = re.compile(r"\bimport\s+(?!type\b)\{([^}]*)\}\s*from\b", re.S)
_HOLD_TO_SIGN_SPEC = re.compile(r"\s*(['\"])\./holdToSign\1(?![\w./-])")


def _match_balanced(text: str, open_idx: int, open_ch: str, close_ch: str) -> int:
    """Return index of matching `close_ch` for `text[open_idx] == open_ch`,
    or -1 if unbalanced."""
    depth = 0
    for idx in range(open_idx, len(text)):
        ch = text[idx]
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return idx
    return -1


def _is_shadowed_name(masked_no_imports: str, name: str) -> bool:
    """Return True if `name` is declared or bound locally (variable,
    destructuring, function/class/interface/type, parameter, arrow parameter,
    or catch clause) anywhere outside the import statements."""
    esc = re.escape(name)
    if re.search(rf"\b(?:function|const|let|var|class|interface|type|enum)\s+{esc}\b", masked_no_imports):
        return True
    # Destructuring declarations: `const { ... } =`, `const [ ... ] =`, etc.
    for m in re.finditer(r"\b(?:const|let|var)\s+([{\[])", masked_no_imports):
        open_ch = m.group(1)
        close_ch = "}" if open_ch == "{" else "]"
        close_idx = _match_balanced(masked_no_imports, m.start(1), open_ch, close_ch)
        if close_idx != -1 and re.search(rf"\b{esc}\b", masked_no_imports[m.start(1):close_idx + 1]):
            return True
    # Function / catch parameter lists: `function Foo(...)`, `function(...)`, `catch (...)`.
    for m in re.finditer(r"\b(?:function(?:\s+[A-Za-z_$]\w*)?|catch)\s*\(", masked_no_imports):
        open_idx = m.end() - 1
        close_idx = _match_balanced(masked_no_imports, open_idx, "(", ")")
        if close_idx != -1 and re.search(rf"\b{esc}\b", masked_no_imports[open_idx:close_idx + 1]):
            return True
    # Bare single-param arrow: `name =>`
    if re.search(rf"(?<![\w.$]){esc}\s*=>", masked_no_imports):
        return True
    # Parenthesized arrow parameter lists: `(...) =>` or `(...): Type =>`.
    for m in re.finditer(r"=>", masked_no_imports):
        # Walk backwards skipping optional `: ReturnType` to find closing `)`.
        j = m.start() - 1
        while j >= 0 and masked_no_imports[j].isspace():
            j -= 1
        if j >= 0 and masked_no_imports[j] != ")":
            # Walk backwards across a return type annotation `): RetType =>`,
            # tracking nested `{}`, `[]`, `()`, `<>`, and stop at the first `:`
            # at depth 0 whose preceding non-space character is `)`.
            depth_brace = depth_bracket = depth_paren = depth_angle = 0
            k = j
            found_paren = -1
            while k >= 0:
                ch = masked_no_imports[k]
                if ch == "}":
                    depth_brace += 1
                elif ch == "{":
                    if depth_brace == 0:
                        break
                    depth_brace -= 1
                elif ch == "]":
                    depth_bracket += 1
                elif ch == "[":
                    if depth_bracket == 0:
                        break
                    depth_bracket -= 1
                elif ch == ")":
                    depth_paren += 1
                elif ch == "(":
                    if depth_paren == 0:
                        break
                    depth_paren -= 1
                elif ch == ">":
                    depth_angle += 1
                elif ch == "<":
                    if depth_angle == 0:
                        break
                    depth_angle -= 1
                elif ch == ";" and depth_brace == 0 and depth_bracket == 0 and depth_paren == 0 and depth_angle == 0:
                    break
                elif ch == ":" and depth_brace == 0 and depth_bracket == 0 and depth_paren == 0 and depth_angle == 0:
                    p = k - 1
                    while p >= 0 and masked_no_imports[p].isspace():
                        p -= 1
                    if p >= 0 and masked_no_imports[p] == ")":
                        found_paren = p
                        break
                k -= 1
            j = found_paren
        if j >= 0 and masked_no_imports[j] == ")":
            depth = 0
            open_idx = -1
            for k in range(j, -1, -1):
                ch = masked_no_imports[k]
                if ch == ")":
                    depth += 1
                elif ch == "(":
                    depth -= 1
                    if depth == 0:
                        open_idx = k
                        break
            if open_idx != -1 and re.search(rf"\b{esc}\b", masked_no_imports[open_idx:j + 1]):
                return True
    return False


_METHOD_LEAD_KW = re.compile(
    r"(?:^|[\s{;,])(?:async|static|public|private|protected|readonly|override|abstract|get|set|function)\s*$"
)


def _shared_ceremony_calls(src: str) -> int:
    """Count direct calls to `useHoldToSignCeremony(...)` imported strictly as
    a value binding from `./holdToSign`.

    Matching the `import { ... } from` head over `_mask_noncode(src)` guarantees
    commented-out or string-quoted imports never count; verifying the exact
    module specifier on the raw slice guarantees `./fake` or `./holdToSign2`
    never counts; rejecting `import type`, per-specifier `type`, local/
    destructuring/parameter shadows, object/class/interface method declarations,
    and property-access calls (`obj.useHoldToSignCeremony(`) guarantees only
    genuine calls to the shared ceremony hook satisfy the floor.
    """
    masked = _mask_noncode(src)
    local_names: set[str] = set()
    no_imports_chars = list(masked)
    for m in _IMPORT_FROM_PREFIX.finditer(masked):
        spec_match = _HOLD_TO_SIGN_SPEC.match(src[m.end():])
        if not spec_match:
            continue
        end_pos = m.end() + spec_match.end()
        for k in range(m.start(), min(end_pos, len(no_imports_chars))):
            if no_imports_chars[k] != "\n":
                no_imports_chars[k] = " "
        for raw_spec in m.group(1).split(","):
            spec = raw_spec.strip()
            if not spec or re.match(r"^type\s+", spec):
                continue
            as_match = re.fullmatch(
                r"useHoldToSignCeremony(?:\s+as\s+([A-Za-z_$]\w*))?",
                spec,
            )
            if as_match:
                local_names.add(as_match.group(1) or "useHoldToSignCeremony")
    if not local_names:
        return 0
    masked_no_imports = "".join(no_imports_chars)
    total = 0
    for name in sorted(local_names):
        if _is_shadowed_name(masked_no_imports, name):
            continue
        for call_m in re.finditer(rf"(?<![\w.$]){re.escape(name)}\s*\(", masked_no_imports):
            # Reject method/function definitions preceded by modifier keywords.
            prefix_slice = masked_no_imports[max(0, call_m.start() - 24):call_m.start()]
            if _METHOD_LEAD_KW.search(prefix_slice):
                continue
            open_idx = call_m.end() - 1
            close_idx = _match_balanced(masked_no_imports, open_idx, "(", ")")
            if close_idx == -1:
                continue
            # Reject object/class/interface method signatures (`name() {` or `name(): Type`).
            after = masked_no_imports[close_idx + 1:].lstrip()
            if after.startswith("{"):
                continue
            if after.startswith(":"):
                # Only allow `:` if this call is the truthy branch of a ternary
                # `? ... :` in the current expression (after the last `;` or `{`
                # on this line, ignoring optional-property `?:` and optional-
                # chaining `?.`).
                line_start = masked_no_imports.rfind("\n", 0, call_m.start()) + 1
                line_prefix = masked_no_imports[line_start:call_m.start()]
                expr_start = max(line_prefix.rfind(";"), line_prefix.rfind("{")) + 1
                if not re.search(r"\?(?![:.])", line_prefix[expr_start:]):
                    continue
            total += 1
    return total


def _panel_ceremony_count(src: str) -> int:
    """Total drawn-clock ceremonies in a console surface: direct `setTimeout`
    calls plus direct calls to `useHoldToSignCeremony` imported from
    `./holdToSign`."""
    return sum(1 for _ in _settimeout_delays(src)) + _shared_ceremony_calls(src)


class ConsoleTokenDisciplineTest(unittest.TestCase):
    """DESIGN.md §2 (one home of colour), §3.1 (two voices), §3.2 (ladder)."""

    def _console_sources(self):
        for path in sorted(CONSOLE_DIR.rglob("*")):
            if path.suffix in (".css", ".ts", ".tsx") and path != CONSOLE_CSS:
                yield path

    def _every_console_file(self):
        """`(path, comment-stripped text)` for the sheet AND every file beside it.

        **THE SHEET IS NOT THE SURFACE, and two of the three witnesses below
        were reading only the sheet.** The colour guard has scanned the whole
        directory since it was written; the voices guard and the ladder guard
        had been reading `console-tokens.css` alone — so
        `font-family:"Comic Sans MS"` and a raw `21.3px` in
        `console-shell.css` sat under a fully green run of this file. Both laws are about what a BUILDER writes (§3.1: there is
        no third face; §3.2: the ladder is a closed set), and a builder does
        not write in the token sheet — the sheet is the one file where the
        rungs are *declared*. The guards had been pointed at the one place
        the violation cannot occur.

        Comments are stripped by the same rule `_themes` uses and for the
        same reason: this file's own prose quotes the values it is about.
        """
        for path in (CONSOLE_CSS, *self._console_sources()):
            yield path, re.sub(r"/\*.*?\*/", "",
                               path.read_text(encoding="utf-8"), flags=re.S)

    def test_colour_literals_live_ONLY_in_the_token_sheet(self):
        # "The palette has exactly one home." A raw hex in a component is how
        # a design system stops being one — it is invisible to the ledger
        # above, so it can never be proven and never be re-themed.
        offenders = []
        for path in self._console_sources():
            rel = path.relative_to(REPO)
            offenders += [
                f"{rel}: raw {lit} — colour comes from a --token in "
                f"console-tokens.css"
                for lit in _colour_literals(path.read_text(encoding="utf-8"))]
        self.assertEqual(offenders, [], "\n  " + "\n  ".join(offenders))

    def test_the_literal_guard_CATCHES_every_form_it_claims_to(self):
        # **THE DOOR ON THE GUARD ABOVE, and it is not optional here.**
        # Written when `web/src/console/` held exactly ONE file — the token
        # sheet, which that scan excludes — so the scan ran over ZERO files
        # and reported green either way. Phase 1b ended that: it reads
        # `console-shell.css`, `ConsoleShell.tsx` and `ConsoleShell.test.tsx`
        # today, and it caught the test file's own prose on first contact.
        # The door stays, and not out of sentiment — three files are not a
        # proof of the twenty forms below. A scan is only ever as good as its
        # regex, and an untested regex that matches nothing is
        # indistinguishable from a clean tree.
        for literal in ("#0d0e10", "#0d0e10ff", "#abc", "rgb(1,2,3)",
                        "rgba(1,2,3,.5)", "hsl(1 2% 3%)", "hsla(1,2%,3%,.5)",
                        "hwb(90 10% 20%)", "lab(52% 40 60)", "lch(52% 60 40)",
                        "oklab(.5 .1 .1)", "oklch(.5 .1 200)",
                        "color(display-p3 1 0 0)",
                        "color-mix(in oklch, #fff, #000)",
                        "light-dark(#fff, #000)", "white", "red",
                        "1px solid teal"):
            self.assertTrue(
                _colour_literals(".x { color: %s; }" % literal),
                f"a builder could write `{literal}` in a component and this "
                f"guard would not see it")
        self.assertTrue(_colour_literals("const s = { color: 'white' }"),
                        "a named colour as a whole JS value is still a colour")
        # …and it does not cry wolf on what a console legitimately writes.
        for innocent in ('{ "aria-label": "Silver Creek Hall" }',
                         ".x { white-space: nowrap; }",
                         ".x { color: var(--ink); }",
                         ".x { font: 500 13px/1.7 var(--mono); }",
                         "/* the amber kicker, on white paper */"):
            self.assertEqual(_colour_literals(innocent), [],
                             f"the guard fires on {innocent!r} — a guard that "
                             f"cries wolf is a guard someone turns off")

    def test_the_two_SAFETY_durations_survive_REDUCED_MOTION(self):
        # **DESIGN.md §7.5 IS A SAFETY LAW, AND THE SHEET WAS BREAKING IT IN
        # THE PARAGRAPH THAT STATED IT.** The comment above the block said
        # the sign-hold and the freeze throw keep their duration because they
        # are deliberation, not decoration — and the block underneath it set
        # `.console *` to 1ms !important, which cuts exactly those two. The
        # 900ms that makes a signature deliberate and the 3000ms that makes a
        # freeze a decision were deleted for the operator with a vestibular
        # disorder: the one least able to afford a signature landing by
        # accident. A comment is not a rule; the exemption is in the selector
        # and this is what holds it there.
        css = re.sub(r"/\*.*?\*/", "",
                     CONSOLE_CSS.read_text(encoding="utf-8"), flags=re.S)
        tokens = _themes(css)["dark"]
        for name, value in SAFETY_DURATIONS.items():
            self.assertEqual(tokens.get(name, "").strip(), value,
                             f"{name} is deliberation time drawn by the "
                             f"founder (L500-507) — it is not tunable here")
        block = _brace_block(css, _REDUCED_SCOPE)
        self.assertIsNotNone(
            block, "no prefers-reduced-motion block at all — the sheet "
                   "stopped honouring reduced motion rather than exempting "
                   "two things from it")
        self.assertNotIn(
            "--dur", block, "the reduced-motion block redeclares a duration "
                            "token; the two safety durations are reachable "
                            "that way and must not be")
        rules = re.findall(r"([^{}]+)\{([^{}]*)\}", block)
        self.assertTrue(rules, "the reduced-motion block declares nothing")
        for selectors, body in rules:
            if not re.search(r"(animation|transition)-duration", body):
                continue
            for sel in selectors.split(","):
                self.assertIn(
                    SAFETY_MARKER, sel,
                    f"`{sel.strip()}` cuts durations under reduced motion and "
                    f"does not exempt {SAFETY_MARKER} — it reaches the "
                    f"sign-hold and the freeze throw, which DESIGN.md §7.5 "
                    f"says survive intact")

    def test_the_CLOCK_THAT_COMMITS_matches_the_ring_it_draws(self):
        # **THE SHEET'S 900ms IS THE RING; THE COMPONENT'S IS THE SIGNATURE.**
        # The test above pins the token, so the ink ring can be trusted to take
        # 900ms — and a `setTimeout` in the .tsx is what actually COMMITS the
        # approval. Cut that to 1ms and the ring still crawls for 900ms while
        # the signature has already landed: the ceremony becomes theatre over
        # an act that happened on the twitch, which is precisely §7.5's law
        # broken in the layer the CSS guard cannot see. One number, two
        # spellings, held equal here.
        # **AND IT IS PART OF THIS FILE BECAUSE `web/` SITS OUTSIDE EVERY
        # GATE** (§12's own reason): `CaseRoom.test.tsx` asserts the same
        # constant, but "npm test is a command a human must remember".
        # **AND IT COVERS BOTH DRAWN CLOCKS SINCE R2.** §7.5's motion table
        # gives the freeze its OWN row — the throw face holds 3000ms — beside
        # the 900ms sign-hold. Two acts, two deliberation times, and the
        # gravest of the two would have been the UNGUARDED one if this guard
        # had kept reading a single name: a `FREEZE_HOLD_MS` cut to 1ms ships
        # a kill switch with no deliberation at all, on the surface `web/`'s
        # missing gate cannot catch. One map, both names, each bound to the
        # token its own ring spends.
        expected = {
            "HOLD_MS": int(
                SAFETY_DURATIONS["--dur-hold-sign"].removesuffix("ms")),
            "FREEZE_HOLD_MS": int(
                SAFETY_DURATIONS["--dur-freeze-throw"].removesuffix("ms")),
        }
        token_of = {"HOLD_MS": "--dur-hold-sign",
                    "FREEZE_HOLD_MS": "--dur-freeze-throw"}
        declared = {}
        # `.ts` TOO, not `.tsx` alone (the cargo-1 door's non-blocking N):
        # a `const HOLD_MS = 1` in a plain `.ts` helper is the same 1ms act
        # this guard exists to refuse, and the setTimeout guard below already
        # reads both. One glob, both suffixes, no documented way around it.
        for path in sorted(set(list(CONSOLE_DIR.rglob("*.ts"))
                               + list(CONSOLE_DIR.rglob("*.tsx")))):
            for name, value in re.findall(
                    r"\bconst\s+(FREEZE_HOLD_MS|HOLD_MS)\s*=\s*(\d+)\b",
                    path.read_text(encoding="utf-8")):
                declared[f"{path.name}:{name}"] = (name, int(value))
        # EACH name must be found, not merely one of them: a guard that finds
        # nothing to check passes exactly like one that checked, and after R2
        # "nothing" includes "the freeze face was deleted or renamed".
        for name in expected:
            self.assertTrue(
                any(n == name for n, _ in declared.values()),
                f"no {name} constant in any console component — the act "
                f"declares the clock that commits it, and this guard would "
                f"have nothing to hold it to")
        for where, (name, value) in declared.items():
            self.assertEqual(
                value, expected[name],
                f"{where} commits after {value}ms while the ring drawn beside "
                f"it fills over {expected[name]}ms ({token_of[name]}). §7.5's "
                f"hold is deliberation time — it is not tunable in the "
                f"component")

    def test_font_family_is_only_ever_one_of_the_two_voices(self):
        # OVER EVERY FILE IN THE DIRECTORY, not the token sheet alone — see
        # `_every_console_file`. A third face can only enter where a builder
        # writes, and until phase 1b there was nowhere else to look.
        offenders = [f"{path.relative_to(REPO)}: {o}"
                     for path, css in self._every_console_file()
                     for o in _voice_offenders(css)]
        self.assertEqual(offenders, [], "\n  " + "\n  ".join(offenders))

    def test_the_font_guards_CATCH_the_three_sneaks_they_now_claim_to(self):
        """**THE DOOR ON THE TWO GUARDS ABOVE AND BELOW, and it is not
        optional here either.** Both scanned files and neither had a witness
        of its own, so three mutations sat under a fully green run of this
        module: a LITERAL family in the `font:` shorthand's slot (F8, whose
        sneak the shorthand loop's own comment had named), and the same two
        laws written in React's camelCase (F2) — which is not hypothetical,
        the candidate's L352 carries `style="font-size:12px"` on the rail's
        `AI spend` row, so transcribing his drawing walks it in.
        """
        # F8 — a third face in the shorthand's family slot, with no raw px
        # and no `var()` for the old loop to inspect.
        self.assertTrue(
            _voice_offenders('.x { font: 500 var(--fs-meta)/1.7 '
                             '"Comic Sans MS"; }'),
            "a literal family in the `font:` shorthand is a third face and "
            "this guard would not see it")
        # F2 — the same two laws, in JSX.
        self.assertTrue(
            _voice_offenders("style={{ fontFamily: 'Comic Sans MS' }}"),
            "a camelCase font-family in a component is a third face")
        self.assertTrue(
            _raw_sizes("style={{ fontSize: '12px' }}"),
            "the candidate's own L352 inline size, transcribed — a twentieth "
            "rung through the one door neither guard was watching")
        # …and none of them cries wolf on what the console legitimately
        # writes. A guard that fires on a lawful declaration is a guard
        # someone turns off.
        for innocent in (".x { font: 500 var(--fs-meta) / 1.7 var(--mono); }",
                         ".x { font-family: var(--ui); }",
                         ".x { font-family: inherit; }",
                         "--ui: 'Switzer', system-ui, sans-serif;"):
            self.assertEqual(_voice_offenders(innocent), [],
                             f"the voice guard fires on {innocent!r}")
        for innocent in (".x { font-size: var(--fs-body); }",
                         ".x { font: 600 var(--fs-entry) / 1.2 var(--ui); }"):
            self.assertEqual(_raw_sizes(innocent), [],
                             f"the ladder guard fires on {innocent!r}")

    def test_a_console_COMPONENT_never_carries_an_inline_style(self):
        """§2.0's "the palette has exactly one home", and §3.2's closed
        ladder, both end at the same door: `style={{…}}`.

        The three guards in this class read CSS *files*. An inline style is
        CSS that never becomes one — it is invisible to the contrast ledger,
        it cannot be re-themed, and it is where a raw px or an off-token
        colour arrives looking like ordinary JSX. `_as_css` now teaches the
        font guards to read camelCase, and the colour guard already reads a
        named colour as a whole JS value — but a guard per property is a race
        the properties win. **The whole attribute is refused instead: the
        console's clothes come from the sheet, with no exceptions to
        remember.** (`className` is how a component reaches them.)
        """
        offenders = []
        for path, text in self._every_console_file():
            if path.suffix != ".tsx":
                continue
            if re.search(r"\bstyle\s*=", text):
                offenders.append(
                    f"{path.relative_to(REPO)}: carries an inline `style=` — "
                    f"the palette and the ladder both live in the sheet "
                    f"(DESIGN.md §2.0, §3.2); use a className")
        self.assertEqual(offenders, [], "\n  " + "\n  ".join(offenders))

    def test_every_font_size_comes_from_the_closed_ladder(self):
        # The candidate uses 19 distinct sizes and the ladder names all 19
        # (DESIGN.md §3.2). The point of a closed set is that a TWENTIETH
        # cannot appear — a scale that grows by one value per screen is not a
        # scale.
        #
        # THE RUNGS ARE DECLARED IN THE SHEET; THEY ARE USED EVERYWHERE ELSE.
        # So the declared set is read from the sheet and the raw-value scan
        # runs over every file in the directory — `console-shell.css:14-16`
        # claims "no font size that is not a rung" about ITSELF, and until
        # this scan reached it that claim was a sentence, not a fact.
        files = dict(self._every_console_file())
        declared = {v.strip() for k, v in _DECL.findall(files[CONSOLE_CSS])
                    if k.startswith("--fs-")}
        self.assertEqual(declared, THE_LADDER,
                         "the --fs-* rungs drifted from the ladder "
                         "DESIGN.md §3.2 records as-drawn")
        # **F1 — THE SHEET IS NOT THE ONLY PLACE A RUNG CAN BE MINTED.** The
        # assertion above pins the sheet's set, and the scan below accepts
        # anything spelled `var(--fs-…)`. So `--fs-huge: 44px` declared in a
        # component sheet and used as `font-size: var(--fs-huge)` satisfies
        # both: a twentieth rung, off-sheet, invisible to a guard whose whole
        # claim is that the set is closed. A rung is DECLARED in exactly one
        # file — that is what makes it a ladder rather than a habit.
        raw = [f"{path.relative_to(REPO)}: mints {k} outside the token sheet "
               f"— the ladder is declared in one file (DESIGN.md §3.2)"
               for path, css in files.items() if path != CONSOLE_CSS
               for k, _ in _DECL.findall(css) if k.startswith("--fs-")]
        raw += [f"{path.relative_to(REPO)}: {size}"
                for path, css in files.items() for size in _raw_sizes(css)]
        self.assertEqual(raw, [], f"raw font-size(s) outside the ladder: "
                                  f"{raw} — use a var(--fs-*) rung")

    def test_the_UNREACHED_row_is_amber_attention_NEVER_alarm(self):
        # **DESIGN.md §2.3 / §7.3 — a person unreached is the gravest
        # ATTENTION, and attention is AMBER; ALARM is truth-of-breakage ONLY**
        # (L2/§2.3: the chain broke, tamper shows). Nothing broke when the
        # machine did not reach a person — a human is owed a walk, not a
        # klaxon — so the escalation surface's loud row (`.esc.high`) earns
        # `--warn-*` and NOTHING from the `--alarm-` register.
        #
        # **AND ONLY A TOKEN READ CAN HOLD THIS.** `a11y.test.tsx:141-144`
        # records that jsdom loads no CSS, so flipping `.esc.high`'s amber to
        # `--alarm-line` passes every jsdom test green while painting a safety
        # row the one colour §2.3 reserves for breakage. This reads the rule
        # itself.
        #
        # SABOTAGE (flip `.esc.high`'s `border-left` to `var(--alarm-line)`,
        # or its `.esckick` colour to `var(--alarm-text)`): this goes RED.
        #
        # **WHAT THIS DOES NOT HOLD, MEASURED AND SAID RATHER THAN LEFT TO BE
        # FOUND (the re-door's escalation R-3, 2026-08-21).** The filter below
        # is a SELECTOR-STRING test — `".esc" in sel` — so it reads every rule
        # that spells `.esc` and no other rule at all. The high-need row is
        # `<div className={`esc${loud ? ' high' : ''}`}>` inside `.esccard`
        # (`.card esccard`), so `.console .card .high { border-left:
        # var(--alarm-line) }` paints exactly this row — same specificity
        # (0,3,0) as `.console .esc.high`, later in the sheet, so it WINS the
        # cascade — and never spells `.esc`. This guard stays green through it.
        # A wider selector-string filter is the same defect one word out; the
        # honest cure is a CASCADE read (computed style on the rendered row),
        # which is a design and a headless browser, not a limb. **Docketed as
        # design**; what is claimed here is the scope this actually has: no
        # rule that NAMES `.esc` may carry an `--alarm-` token.
        shell = re.sub(
            r"/\*.*?\*/", "",
            (CONSOLE_DIR / "console-shell.css").read_text(encoding="utf-8"),
            flags=re.S)
        # silence is never a pass: if the guarded row is gone or renamed, this
        # fails loudly rather than green over nothing to check.
        self.assertRegex(
            shell, r"\.esc\.high\b",
            "no `.esc.high` rule in console-shell.css — the high-need row this "
            "guard protects was removed or renamed; re-point the guard")
        offenders = [
            f"`{sel.strip()}` carries an --alarm- token: {body.strip()}"
            for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", shell)
            if ".esc" in sel and "--alarm-" in body]
        self.assertEqual(
            offenders, [], "\n  " + "\n  ".join(offenders) + "\n  — §2.3: "
            "alarm is truth-of-breakage only; an unreached person is amber "
            "attention, never alarm")


    def test_no_console_act_commits_on_an_INLINED_setTimeout_literal(self):
        """R2 door F1: the hold guards bind the CONSTANT, but the act commits
        in a setTimeout the CSS scan never reads — `setTimeout(commit, 1)`
        beside an untouched FREEZE_HOLD_MS shipped a 1ms kill switch fully
        green. LAW: a console act's timer takes a NAMED constant, never a
        numeric literal (the constant is what the drawn-clock guards hold).

        **RE-GRADED 2026-08-21, NEVER LOOSENED (E19.7). THE OLD EXPECTATION
        WAS `delay.isdigit()`** — a bare decimal, over a raw-text paren-walk,
        over a NON-RECURSIVE `*.tsx` glob. The 2026-08-21 re-door's F1 drove
        ten spellings of one millisecond straight through it: `1e0`, `0x1`,
        `1_0`, `1.0`, `+1`, `FREEZE_HOLD_MS * 0`, a `const FAST = 1` two lines
        up, a trailing comma, and a string argument carrying `,` or `)` that
        closed the call early and handed the walk the wrong token. Ten green
        kill switches on the gravest control in the product, and none of them
        is exotic — `1.0` is what a hand writes without thinking.

        A denylist of spellings is exactly as current as the last person who
        remembered to extend it, so the law is now the one this guard's own
        message always stated, held STRUCTURALLY: **the delay must BE one of
        the drawn clocks by name.** `setTimeout(commit, X)` where X is not
        `HOLD_MS` or `FREEZE_HOLD_MS` goes RED naming file:line, whatever X
        spells — arithmetic on a real constant included, because
        `FREEZE_HOLD_MS * 0` is a 0ms act wearing the drawn clock's name.

        **AND OVER `.ts` AND SUBDIRECTORIES TOO** (`rglob`), because a
        non-recursive `*.tsx` glob is a guard with a documented way around it.

        THE ONE TIER, NAMED RATHER THAN SLIPPED IN: a `*.test.tsx` file may
        write `HOLD_MS + 120` — a harness WAIT measured off the drawn clock,
        not an act's clock, and nothing it does ships. It is still held to
        REFERENCING a drawn clock, so `setTimeout(r, 50)` in a test — a wait
        that would silently stop tracking the ceremony it is waiting for — is
        as RED as it is in a component.
        """
        seen = {}
        for path in sorted(set(list(CONSOLE_DIR.rglob("*.ts"))
                               + list(CONSOLE_DIR.rglob("*.tsx")))):
            act = not path.name.endswith((".test.ts", ".test.tsx"))
            for line, delay in _settimeout_delays(path.read_text()):
                seen[path.name] = seen.get(path.name, 0) + 1
                where = f"{path.relative_to(REPO)}:{line}"
                if act:
                    self.assertIn(
                        delay, DRAWN_CLOCKS,
                        f"{where}: setTimeout commits after {delay!r} — an "
                        f"act's clock must be a named constant the "
                        f"drawn-clock guards hold, spelled EXACTLY as one of "
                        f"{DRAWN_CLOCKS} and never computed from one")
                else:
                    self.assertRegex(
                        delay or "", r"\b(?:%s)\b" % "|".join(DRAWN_CLOCKS),
                        f"{where}: a harness wait of {delay!r} names no drawn "
                        f"clock — a test that waits on a hard number stops "
                        f"tracking the ceremony it is waiting for")
        # The shared ceremony module itself must declare its drawn clocks so
        # counting `useHoldToSignCeremony(...)` calls in acting panels never
        # certifies a clockless helper.
        self.assertGreaterEqual(
            seen.get("holdToSign.ts", 0), 2,
            "holdToSign.ts must keep both drawn-clock setTimeout calls "
            "(HOLD_MS and FREEZE_HOLD_MS) — acting panels delegating to "
            "useHoldToSignCeremony rely on this module holding both clocks")
        # A scan that matched nothing passes exactly like one that matched,
        # and the lexer above is exactly the kind of code that goes quietly
        # deaf. Each act surface's call count is FLOORED at what it writes.
        for name in acting_panels():
            # `max`, NOT `.get`'s default. The comment above always said this
            # dict "can only raise"; `.get(name, 1)` made that prose, and a
            # typed `"Panel.tsx": 0` was a full exemption driven green.
            floor = max(1, _MORE_THAN_ONE_CEREMONY.get(name, 1))
            ceremonies = seen.get(name, 0) + _shared_ceremony_calls(panel_source(name))
            self.assertGreaterEqual(
                ceremonies, floor,
                f"{name} collects an operator's typed reason — it is an "
                f"ACTING panel — and this guard sees {ceremonies} "
                f"ceremony clock call(s) (setTimeout + useHoldToSignCeremony "
                f"from './holdToSign') where it needs {floor}. Either the act "
                f"has NO CLOCK (a hold ceremony that seals the instant a "
                f"finger lands, which is what DESIGN.md §7.5's drawn "
                f"'Hold to sign' — ink ring over 900ms — and §9 DON'T 9 "
                f"'no commit without ceremony' exist to prevent) or the "
                f"lexer stopped seeing one. Both read GREEN here until "
                f"2026-08-30")
        # AND THE REFINEMENT MUST NOT OUTLIVE ITS SUBJECT: a raised floor for
        # a panel that is gone is a number nobody will ever check again.
        self.assertEqual(
            [], sorted(set(_MORE_THAN_ONE_CEREMONY) - set(acting_panels())),
            "_MORE_THAN_ONE_CEREMONY raises the floor for a file that is no "
            "longer an acting panel; delete the entry")

    def test_shared_ceremony_hook_counts_only_strict_holdToSign_imports_and_calls(self):
        """Sabotage door for `_shared_ceremony_calls` / `_panel_ceremony_count`:
        a panel importing `useHoldToSignCeremony` strictly from `./holdToSign`
        and calling it meets the drawn-clock floor, while importing from
        `./fake`, importing without calling, type-only imports, comments,
        strings, property calls, and local shadows all count as 0."""
        hold_src = (CONSOLE_DIR / "holdToSign.ts").read_text(encoding="utf-8")
        hold_delays = [d for _, d in _settimeout_delays(hold_src)]
        self.assertEqual(set(hold_delays), set(DRAWN_CLOCKS))

        valid_direct = (
            "import { useHoldToSignCeremony } from './holdToSign'\n"
            "function Panel() { const c = useHoldToSignCeremony({ ready, busy, draftKey, seatEpoch, onCommit }); return <button {...c.holdButtonProps} /> }\n"
        )
        self.assertEqual(_panel_ceremony_count(valid_direct), 1)

        valid_aliased = (
            'import { type HoldToSignStore, useHoldToSignCeremony as useHold } from "./holdToSign"\n'
            "function Panel() { const c = useHold({ ready, busy, draftKey, seatEpoch, onCommit }); return <button {...c.holdButtonProps} /> }\n"
        )
        self.assertEqual(_panel_ceremony_count(valid_aliased), 1)

        sabotages = {
            "wrong_module": (
                "import { useHoldToSignCeremony } from './fake'\n"
                "function Panel() { return useHoldToSignCeremony({ ready, onCommit }) }\n"
            ),
            "prefix_spoof_module": (
                "import { useHoldToSignCeremony } from './holdToSignFake'\n"
                "function Panel() { return useHoldToSignCeremony({ ready, onCommit }) }\n"
            ),
            "imported_not_called": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "function Panel() { return <button onClick={commit} /> }\n"
            ),
            "type_only_import": (
                "import type { useHoldToSignCeremony } from './holdToSign'\n"
                "function Panel() { return useHoldToSignCeremony({ ready, onCommit }) }\n"
            ),
            "specifier_type_only": (
                "import { type useHoldToSignCeremony } from './holdToSign'\n"
                "function Panel() { return useHoldToSignCeremony({ ready, onCommit }) }\n"
            ),
            "commented_import": (
                "// import { useHoldToSignCeremony } from './holdToSign'\n"
                "function Panel() { return useHoldToSignCeremony({ ready, onCommit }) }\n"
            ),
            "string_quoted_import": (
                "const fake = \"import { useHoldToSignCeremony } from './holdToSign'\"\n"
                "function Panel() { return useHoldToSignCeremony({ ready, onCommit }) }\n"
            ),
            "property_access_call": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "function Panel() { return fake.useHoldToSignCeremony({ ready, onCommit }) }\n"
            ),
            "local_shadow": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "function useHoldToSignCeremony() { return {} }\n"
                "function Panel() { return useHoldToSignCeremony({ ready, onCommit }) }\n"
            ),
            "object_method_literal": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "const obj = { useHoldToSignCeremony() {} }\n"
            ),
            "class_method": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "class X { useHoldToSignCeremony() {} }\n"
            ),
            "interface_method": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "interface X { useHoldToSignCeremony(): void }\n"
            ),
            "destructuring_shadow": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "function Panel(fake: any) {\n"
                "  const { useHoldToSignCeremony } = fake\n"
                "  return useHoldToSignCeremony({ ready, onCommit })\n"
                "}\n"
            ),
            "parameter_destructured_shadow": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "function Panel({ useHoldToSignCeremony }: any) {\n"
                "  return useHoldToSignCeremony({ ready, onCommit })\n"
                "}\n"
            ),
            "parameter_direct_shadow": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "function Panel(useHoldToSignCeremony: any) {\n"
                "  return useHoldToSignCeremony({ ready, onCommit })\n"
                "}\n"
            ),
            "arrow_parameter_shadow": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "const Panel = ({ useHoldToSignCeremony }: any) => useHoldToSignCeremony({ ready, onCommit })\n"
            ),
            "interface_method_after_optional_prop": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "interface X { a?: number; useHoldToSignCeremony(): void }\n"
            ),
            "arrow_parameter_shadow_object_return_type": (
                "import { useHoldToSignCeremony } from './holdToSign'\n"
                "const Panel = (useHoldToSignCeremony: any): { a: number; b: number } => useHoldToSignCeremony()\n"
            ),
        }
        for label, bad_src in sabotages.items():
            with self.subTest(label):
                self.assertEqual(
                    _panel_ceremony_count(bad_src), 0,
                    f"sabotage {label!r} must not satisfy the drawn-clock floor")

    def test_ACT_PANELS_names_only_files_the_console_HAS(self):
        """A census entry for a file that is gone is a floor nobody will ever
        check again, and a name waiting to be inherited by whatever lands at
        that path next."""
        self.assertEqual(
            [], sorted(ACT_PANELS - set(console_surfaces())),
            "ACT_PANELS names a console surface that does not exist")

    def test_NO_PANEL_COLLECTS_A_TYPED_REASON_WITHOUT_BEING_DECLARED(self):
        """**THE COMPLETENESS HALF, DIRECTION ONE — the reason the list is
        safe to key on file identity.**

        A list alone can only cover what somebody remembered to type, and
        that is exactly how `ACT_CLOCK_SITES` came to miss `Dispatch.tsx`
        and `Holds.tsx` from the hour each landed. The derivation runs over
        the whole tree, so a NEW panel that collects an operator's typed
        reason is RED here on the day it exists — it is ruled onto the list
        or it is not merely new.
        """
        self.assertEqual(
            [], sorted(set(derived_act_panels()) - ACT_PANELS),
            "a console surface collects an operator's typed reason "
            "(`const [reason, setReason] = useState`) and is not in "
            "ACT_PANELS. It is an ACTING panel: its button arms an act, and "
            "every acting-panel guard — the shared arming gate and the drawn "
            "clock — is silent about it until its name is written here")

    def test_NO_DECLARED_PANEL_HAS_STOPPED_MATCHING_THE_MARKER(self):
        """**COMPLETENESS, DIRECTION TWO — and this is the direction the
        derivation-only cure lost.**

        Keying the census on SOURCE SHAPE let one behaviour-preserving token
        delete a panel from it. Driven at this tip against a `/tmp` copy:
        `useState('')` → `React.useState('')` in `Holds.tsx` shrinks the
        derived set 6 → 5 silently, and the hold on that panel can then be
        deleted outright — `setTimeout(commit, HOLD_MS)` → `commit()`, a
        ceremony that seals the instant a finger lands — for `Ran 1 test ·
        OK`.

        `ACT_PANELS` keys on file identity, which no formatter can touch, so
        the guards above never lose the panel. This tooth is what keeps the
        MARKER honest as well: the day a lawful reformat lands, this reds and
        names the panel, and the hand fixes `_REASON_STATE` or removes the
        name — deliberately, in that commit. Silence was the defect; a loud
        red on a lawful edit is the price of not having it.
        """
        self.assertEqual(
            [], sorted(ACT_PANELS - set(derived_act_panels())),
            "a panel declared in ACT_PANELS no longer carries the house's "
            "reason-state marker. EITHER the panel genuinely stopped "
            "collecting a typed reason — then delete its name here, in this "
            "commit — OR `_REASON_STATE` has gone deaf to a lawful "
            "reformat, in which case fix the regex. What must NOT happen is "
            "the subject quietly shrinking, which is what happened when this "
            "census was the derivation alone")

    def test_the_MACHINE_COMPOSED_reason_stays_in_the_MACHINE_VOICE(self):
        """**C5-8's ONE REAL DECISION, MADE MACHINE-CHECKABLE** (the fifth
        council, 2026-08-14: *"§11-A42: the quarantine gets a card in the
        escalations grammar"*).

        `spine.staging_quarantine.reason` is FREE TEXT THE MACHINE COMPOSES
        at the moment of destruction. **THE ARGUMENT IS ABOUT EVIDENCE, and
        the ordering matters — an earlier draft led with totality, which is
        the weaker premise and cannot carry the claim alone.**

        The operator's whole job on this card is judging whether the
        machine's sentence is TRUE about the payload it filed. That is the
        P1 itself: a lawful emergency dead-lettered under a reason false
        about it, catchable only by reading what the machine actually
        claimed. A mapped sentence REPLACES the evidence that judgment rests
        on — `console/quarantine_read.py` refuses to re-word it for exactly
        this reason, and a surface that re-worded it would undo that refusal
        one layer up.

        The totality premise is real but secondary, and it is MEASURED
        rather than asserted: there are exactly FIVE composition sites —
        `damper.py`'s `undrainable intake_overflow row: <ExceptionType>` and
        `store/fold.py`'s `unfoldable staging row: <Type>`, both with an
        UNBOUNDED `type(exc).__name__` tail; `damper.py`'s fixed `queue
        row names no usable source_channel`; and `store/fold.py`'s `human-act
        literal without its human: <literal>` and `_actor is not {type,
        ref}: <literal>` (the F5 cure, 2026-08-15), whose tails are BOUNDED
        by 0002's closed literal table. A map over the
        two PREFIXES, the fixed string and the bounded family IS buildable,
        so "no lexicon can be total" does not close this by itself. What it
        does establish is what such a map would drop: the TAIL — the
        exception class, or the literal naming WHICH act lost its human, the
        most diagnostic token on the row — while the stem reads
        authoritative.
        (`test_console_lexicon.py` cannot reach this string either way: its
        claim is totality over a CLOSED set, and this is not one.)

        So the law for it is §3.1's own: *"JetBrains Mono speaks only what
        the machine produced."* It is rendered VERBATIM in `.escwho`, the
        MONO atom the last inch gives the member ref, and it is never routed
        through the lexicon. Both halves are held here:

          1. the mono slot — because jsdom loads no CSS, the class name is
             the only place the voice can be checked at all, and
             `Quarantine.test.tsx` asserts the same pair from the DOM side;
          2. NO LEXICON READ on this surface — a map here would be partial by
             construction, and a partial map is worse than none: the misses
             render bare anyway while the hits look authoritative.

        **AND WHY IT MATTERS RATHER THAN BEING TIDY:** the P1 this whole arc
        exists for was a reason that was FALSE about the report it filed. The
        operator's entire job on this card is to judge that sentence, so a
        surface that re-worded, mapped or glossed it would destroy the only
        evidence the judgment rests on.

        SABOTAGE (move the reason out of `.escwho`, or import `sentence`
        into `Quarantine.tsx`): RED on the matching leg."""
        surface = CONSOLE_DIR / "Quarantine.tsx"
        # silence is never a pass: if the surface is gone or renamed, this
        # fails loudly rather than green over nothing to check.
        self.assertTrue(
            surface.exists(),
            "web/src/console/Quarantine.tsx is missing — C5-8's card was "
            "removed or renamed, and this guard would pass over nothing")
        src = surface.read_text(encoding="utf-8")
        # `assertRegex` prints the whole HAYSTACK on failure, and this one is
        # a 400-line component: the message that matters would arrive under a
        # wall of source. Searched here, asserted on the boolean.
        in_mono = re.search(r'className="escwho">\s*\{[a-z]+\.reason\}', src)
        self.assertTrue(
            in_mono,
            "the machine-composed quarantine reason is not rendered in the "
            "`.escwho` MONO slot — §3.1 gives the machine's own words the "
            "machine's voice, and this is the one string on that card the "
            "machine wrote itself")
        # Same reason as above — `assertNotIn` prints the haystack too, and
        # the door caught this one still doing it two lines under a comment
        # claiming it had been avoided.
        self.assertFalse(
            "from './lexicon'" in src,
            "Quarantine.tsx reads the lexicon. The reason it renders is free "
            "text composed from an exception class name — outside all six of "
            "R8's registries, so no map can be TOTAL over it. A partial map "
            "here renders the misses bare while making the hits look "
            "authoritative (§11-A42's own measurement)")


#: A DRAFT NEVER OUTLIVES THE ACT IT WAS TYPED FOR (issue 534, round three).
#: `session.ts::useDraft` keeps her typed words in the page's memory so a
#: session that ends does not lose them; `session.ts::useAct(...setters)` is
#: the one place an act's answer empties them, the moment the server accepts
#: the act. Round two's blocking finding was a form whose draft no success
#: emptied: a sealed attempt to reach a person offered again as unsent. The
#: web witness (`ConsoleDrafts.test.tsx`) drives every form the shell mounts
#: in its world; this is the half that sees a form that world does not mount.
_DRAFT_SETTER = re.compile(
    r"const\s*\[\s*\w+\s*,\s*(\w+)\s*\]\s*=\s*useDraft\s*\(")
_ACT_WORDS = re.compile(r"\buseAct\s*\(([^)]*)\)")
_COMPONENT = re.compile(r"^(?:export\s+)?(?:async\s+)?function\s+(\w+)", re.M)


def drafts_no_act_empties(source: str) -> list[str]:
    """`Component: setter` for every `useDraft` setter that the same
    component does not hand to its `useAct(...)`."""
    code = _JS_COMMENT.sub(" ", source)
    starts = [(m.start(), m.group(1)) for m in _COMPONENT.finditer(code)]
    out = []
    for i, (at, name) in enumerate(starts):
        body = code[at:starts[i + 1][0] if i + 1 < len(starts) else len(code)]
        setters = _DRAFT_SETTER.findall(body)
        if not setters:
            continue
        handed = {w.strip() for m in _ACT_WORDS.finditer(body)
                  for w in m.group(1).split(",") if w.strip()}
        out += [f"{name}: {s}" for s in setters if s not in handed]
    return out


class ConsoleDraftsEndWithTheirActTest(unittest.TestCase):
    def test_every_draft_is_emptied_by_its_acts_answer(self):
        offenders = [f"{n}: {o}" for n in console_surfaces()
                     for o in drafts_no_act_empties(panel_source(n))]
        self.assertEqual(
            [], offenders,
            "a console form keeps a draft (`useDraft`) whose setter it does not "
            "hand to its `useAct(...)`: nothing empties those words when the "
            "act succeeds, so the words just sealed come back as unsent (issue "
            "534, round two's blocking finding)")

    def test_the_draft_guard_CATCHES_a_form_that_forgets(self):
        forgets = (
            "function ReleaseAct() {\n"
            "  const answer = useAct()\n"
            "  const [reason, setReason] = useDraft(`release:${id}`)\n"
            "}\n"
            "function Other() {\n"
            "  const [reason, setReason] = useDraft('x')\n"
            "  const answer = useAct(setReason)\n"
            "}\n")
        self.assertEqual(["ReleaseAct: setReason"],
                         drafts_no_act_empties(forgets))
        self.assertEqual(
            ["Two: setTo"], drafts_no_act_empties(
                "function Two() {\n"
                "  const [why, setWhy] = useDraft('a')\n"
                "  const [to, setTo] = useDraft('b')\n"
                "  const answer = useAct(setWhy)\n"
                "}\n"))
        self.assertTrue(
            [n for n in console_surfaces()
             if _DRAFT_SETTER.search(_JS_COMMENT.sub(" ", panel_source(n)))],
            "no console surface keeps a draft: this guard would pass over "
            "nothing")


if __name__ == "__main__":
    unittest.main()
