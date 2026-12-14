"""Automated witnesses for #2547 (CSS color-scheme + <option> dark-mode contrast)
and #2548 (WCAG 2.2 AA SC 1.4.11 >= 3.0:1 non-text contrast on active form
controls and .quiet bordered buttons across member and console surfaces).

Stdlib only — no database, no container, no network. Evaluates the real CSS
stylesheets served by the web app (`web/src/tokens.css`,
`web/src/console/console-tokens.css`, `web/src/console/console-shell.css`)
with exact WCAG 2.x sRGB relative luminance, alpha compositing, cascade order,
and negative kill-table fixtures so no check can pass vacuously.
"""
from __future__ import annotations

import pathlib
import re
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
TOKENS_CSS = REPO / "web" / "src" / "tokens.css"
CONSOLE_TOKENS_CSS = REPO / "web" / "src" / "console" / "console-tokens.css"
CONSOLE_SHELL_CSS = REPO / "web" / "src" / "console" / "console-shell.css"

LIGHT_MEDIA = "(prefers-color-scheme: light)"
WCAG_NON_TEXT_MIN = 3.0
WCAG_TEXT_AA_MIN = 4.5


def _strip_comments(css: str) -> str:
    return re.sub(r"/\*[\s\S]*?\*/", "", css)


def _parse_rules(css: str) -> list[tuple[list[str], dict[str, str], str | None]]:
    """Parse CSS into `(selectors, declarations, media)` tuples in source order."""
    clean = _strip_comments(css)
    rules: list[tuple[list[str], dict[str, str], str | None]] = []

    def walk(src: str, media: str | None) -> None:
        i = 0
        n = len(src)
        while i < n:
            while i < n and src[i].isspace():
                i += 1
            if i >= n:
                break
            if src[i] == "@":
                semi = src.find(";", i)
                brace = src.find("{", i)
                if semi != -1 and (brace == -1 or semi < brace):
                    i = semi + 1
                    continue
            brace = src.find("{", i)
            if brace == -1:
                break
            prelude = src[i:brace].strip()
            depth = 1
            j = brace + 1
            while j < n and depth > 0:
                if src[j] == "{":
                    depth += 1
                elif src[j] == "}":
                    depth -= 1
                j += 1
            body = src[brace + 1 : j - 1]
            i = j

            if re.match(r"^@(?:-webkit-|-moz-)?keyframes\b|^@font-face\b", prelude, re.I):
                continue
            if prelude.lower().startswith("@media"):
                cond = re.sub(r"\s+", " ", prelude[6:]).strip()
                combined = f"{media} and {cond}" if media else cond
                walk(body, combined)
                continue
            if prelude.startswith("@"):
                walk(body, media)
                continue

            decls: dict[str, str] = {}
            for part in body.split(";"):
                if ":" not in part:
                    continue
                prop, val = part.split(":", 1)
                prop = prop.strip().lower()
                val = val.strip()
                if prop and val:
                    decls[prop] = val
            sels = [re.sub(r"\s+", " ", s.strip()) for s in prelude.split(",") if s.strip()]
            if sels and decls:
                rules.append((sels, decls, media))

    walk(clean, None)
    return rules


def _active_rules(
    css_list: list[str], *, light: bool = False
) -> list[tuple[list[str], dict[str, str]]]:
    """Return rules active in dark (`light=False`) or light (`light=True`) mode,
    preserving exact CSS source order so later rules override earlier ones."""
    out: list[tuple[list[str], dict[str, str]]] = []
    for css in css_list:
        for sels, decls, media in _parse_rules(css):
            if media is None or (light and media == LIGHT_MEDIA):
                out.append((sels, decls))
    return out


def _custom_props(css_list: list[str], scope_selector: str, *, light: bool = False) -> dict[str, str]:
    """Resolve `--*` custom properties declared on `scope_selector` in cascade order."""
    props: dict[str, str] = {}
    for sels, decls in _active_rules(css_list, light=light):
        if scope_selector in sels:
            for k, v in decls.items():
                if k.startswith("--"):
                    props[k] = v
    return props


def _merged_decls(
    css_list: list[str],
    selector_chain: list[str],
    *,
    light: bool = False,
) -> dict[str, str]:
    """Merge declarations for a single element matching `selector_chain` in exact
    source order (within equal-specificity matching rules) and selector priority."""
    rules = _active_rules(css_list, light=light)
    wanted = set(selector_chain)
    merged: dict[str, str] = {}
    for sels, decls in rules:
        if any(s in wanted for s in sels):
            merged.update(decls)
    return merged


def _resolve_vars(raw: str, tokens: dict[str, str]) -> str:
    out = raw.strip()
    for _ in range(6):
        nxt = re.sub(
            r"var\(\s*(--[a-z0-9-]+)\s*(?:,\s*([^)]+))?\)",
            lambda m: tokens.get(m.group(1), m.group(2).strip() if m.group(2) else m.group(0)),
            out,
            flags=re.I,
        )
        if nxt == out:
            break
        out = nxt
    return out


def _extract_border_color(decls: dict[str, str], tokens: dict[str, str]) -> str | None:
    if "border-color" in decls:
        return _resolve_vars(decls["border-color"], tokens)
    border = decls.get("border")
    if not border:
        return None
    resolved = _resolve_vars(border, tokens)
    if re.search(r"\b(?:none|hidden)\b", resolved, re.I):
        return None
    m = re.search(r"(rgba?\([^)]+\)|#[0-9a-fA-F]{3,8})", resolved)
    return m.group(1) if m else None


def _channel_lin(v: float) -> float:
    c = v / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def _rel_luminance(rgb: tuple[int, int, int]) -> float:
    return (
        0.2126 * _channel_lin(rgb[0])
        + 0.7152 * _channel_lin(rgb[1])
        + 0.0722 * _channel_lin(rgb[2])
    )


def contrast_ratio(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1, l2 = _rel_luminance(c1), _rel_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def parse_color(value: str, over: tuple[int, int, int] | None = None) -> tuple[int, int, int]:
    """Parse hex or rgb/rgba color, alpha-compositing over `over` when translucent."""
    val = value.strip()
    if val.startswith("#"):
        h = val[1:]
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        if len(h) != 6:
            raise ValueError(f"Unsupported hex color: {value!r}")
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    m = re.fullmatch(
        r"rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,/\s]+([\d.]+))?\s*\)",
        val,
        re.I,
    )
    if not m:
        raise ValueError(f"Unsupported color syntax: {value!r}")
    r, g, b = float(m.group(1)), float(m.group(2)), float(m.group(3))
    a = float(m.group(4)) if m.group(4) is not None else 1.0
    if a >= 1.0:
        return round(r), round(g), round(b)
    if over is None:
        raise ValueError(f"Translucent color {value!r} requires a solid compositing surface")
    return tuple(round(c * a + o * (1.0 - a)) for c, o in zip((r, g, b), over))


def audit_color_scheme(
    css_list: list[str],
    scope_selector: str,
    *,
    light: bool = False,
) -> str | None:
    """Resolve effective `color-scheme` on `scope_selector` in cascade order."""
    decls = _merged_decls(css_list, [scope_selector], light=light)
    val = decls.get("color-scheme")
    return val.strip().lower() if val else None


def audit_border_contrast(
    css_list: list[str],
    scope_selector: str,
    control_selectors: list[str],
    adjacent_surface_tokens: list[str],
    *,
    fill_token: str | None,
    light: bool = False,
) -> dict[str, float]:
    """Compute exact SC 1.4.11 contrast of a control's border against its own fill
    (when solid) AND every surrounding surface token.

    For translucent borders, CSS paints the border over the control's own
    background (`fill_token`) when present, or over the surrounding surface when
    `background: none` (e.g. `.quiet`), so compositing uses the true paint layer.
    """
    tokens = _custom_props(css_list, scope_selector, light=light)
    decls = _merged_decls(css_list, control_selectors, light=light)
    raw_border = _extract_border_color(decls, tokens)
    if raw_border is None:
        raise AssertionError(
            f"No resolvable border color found on {control_selectors} "
            f"(light={light}); decls={decls}"
        )

    ratios: dict[str, float] = {}
    if fill_token is not None:
        fill_rgb = parse_color(tokens[fill_token])
        border_rgb = parse_color(raw_border, over=fill_rgb)
        ratios[f"fill:{fill_token}"] = contrast_ratio(border_rgb, fill_rgb)
        for surf_tok in adjacent_surface_tokens:
            surf_rgb = parse_color(tokens[surf_tok])
            ratios[f"surface:{surf_tok}"] = contrast_ratio(border_rgb, surf_rgb)
    else:
        for surf_tok in adjacent_surface_tokens:
            surf_rgb = parse_color(tokens[surf_tok])
            border_rgb = parse_color(raw_border, over=surf_rgb)
            ratios[f"surface:{surf_tok}"] = contrast_ratio(border_rgb, surf_rgb)
    return ratios


def audit_option_contrast(
    css_list: list[str],
    scope_selector: str,
    option_selectors: list[str],
    *,
    light: bool = False,
) -> tuple[float, str, str]:
    """Verify `<option>` explicitly sets both `background` and `color` and
    return `(ratio, resolved_fg, resolved_bg)`."""
    tokens = _custom_props(css_list, scope_selector, light=light)
    decls = _merged_decls(css_list, option_selectors, light=light)
    raw_bg = decls.get("background") or decls.get("background-color")
    raw_fg = decls.get("color")
    if not raw_bg or not raw_fg:
        raise AssertionError(
            f"Missing explicit background/color on {option_selectors} "
            f"(light={light}); decls={decls}"
        )
    res_bg = _resolve_vars(raw_bg, tokens)
    res_fg = _resolve_vars(raw_fg, tokens)
    bg_rgb = parse_color(res_bg)
    fg_rgb = parse_color(res_fg, over=bg_rgb)
    return contrast_ratio(fg_rgb, bg_rgb), res_fg, res_bg


class Web2547ColorSchemeAndOptionContrastTest(unittest.TestCase):
    """#2547 [P1]: CSS color-scheme declarations and <option> contrast."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tokens_css = TOKENS_CSS.read_text(encoding="utf-8")
        cls.console_tokens_css = CONSOLE_TOKENS_CSS.read_text(encoding="utf-8")
        cls.console_shell_css = CONSOLE_SHELL_CSS.read_text(encoding="utf-8")

    def test_member_root_declares_dark_color_scheme(self) -> None:
        self.assertEqual(
            audit_color_scheme([self.tokens_css], ":root", light=False),
            "dark",
            "web/src/tokens.css :root must declare `color-scheme: dark;`",
        )

    def test_console_declares_dark_and_light_color_scheme_in_cascade_order(self) -> None:
        sheets = [self.console_tokens_css, self.console_shell_css]
        self.assertEqual(
            audit_color_scheme(sheets, ".console", light=False),
            "dark",
            ".console must declare `color-scheme: dark;` in dark mode",
        )
        self.assertEqual(
            audit_color_scheme(sheets, ".console", light=True),
            "light",
            ".console must override to `color-scheme: light;` under "
            "@media (prefers-color-scheme: light) without a later base rule overwriting it",
        )

    def test_member_select_and_option_have_explicit_aa_contrast(self) -> None:
        ratio, fg, bg = audit_option_contrast(
            [self.tokens_css], ":root", ["select option"], light=False
        )
        self.assertGreaterEqual(
            ratio,
            WCAG_TEXT_AA_MIN,
            f"member `select option` ({fg} on {bg}) = {ratio:.2f}:1 < {WCAG_TEXT_AA_MIN}:1",
        )
        sel_ratio, sel_fg, sel_bg = audit_option_contrast(
            [self.tokens_css], ":root", ["select"], light=False
        )
        self.assertGreaterEqual(
            sel_ratio,
            WCAG_TEXT_AA_MIN,
            f"member `select` ({sel_fg} on {sel_bg}) = {sel_ratio:.2f}:1 < {WCAG_TEXT_AA_MIN}:1",
        )

    def test_console_select_and_option_have_explicit_aa_contrast_in_both_themes(self) -> None:
        sheets = [self.console_tokens_css, self.console_shell_css]
        for light in (False, True):
            theme = "light" if light else "dark"
            for selectors in (
                [".console select.reasonin option"],
                [".console select option"],
                [".console select"],
                [".console .reasonin"],
            ):
                ratio, fg, bg = audit_option_contrast(
                    sheets, ".console", selectors, light=light
                )
                self.assertGreaterEqual(
                    ratio,
                    WCAG_TEXT_AA_MIN,
                    f"console {theme} {selectors} ({fg} on {bg}) = {ratio:.2f}:1 < {WCAG_TEXT_AA_MIN}:1",
                )

    def test_kill_table_catches_missing_and_cascade_overwritten_color_scheme_and_options(self) -> None:
        # 1. Missing color-scheme
        self.assertIsNone(audit_color_scheme([":root { --lb-bg: #0f1115; }"], ":root"))

        # 2. Cascade bug: a later base `.console { color-scheme: dark; }` overwrites light media query!
        broken_cascade = """
        @media (prefers-color-scheme: light) {
          .console { color-scheme: light; }
        }
        .console { color-scheme: dark; }
        """
        self.assertNotEqual(
            audit_color_scheme([broken_cascade], ".console", light=True),
            "light",
            "cascade audit must catch a later base `.console` rule clobbering light mode",
        )

        # 3. Missing <option> styling fails loudly
        with self.assertRaises(AssertionError):
            audit_option_contrast(
                [".console { --raised: #17181b; --ink: #e8eaed; }"],
                ".console",
                [".console select.reasonin option"],
            )

        # 4. Dark-on-dark unreadable <option> fails < 4.5:1
        ratio, _, _ = audit_option_contrast(
            [
                ".console { --raised: #17181b; --bad-ink: #33353b; } "
                ".console select.reasonin option { background: var(--raised); color: var(--bad-ink); }"
            ],
            ".console",
            [".console select.reasonin option"],
        )
        self.assertLess(ratio, WCAG_TEXT_AA_MIN)


class Web2548NonTextControlBorderContrastTest(unittest.TestCase):
    """#2548 [P1]: WCAG 2.2 AA SC 1.4.11 (>= 3.0:1) active control & .quiet borders."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.tokens_css = TOKENS_CSS.read_text(encoding="utf-8")
        cls.console_tokens_css = CONSOLE_TOKENS_CSS.read_text(encoding="utf-8")
        cls.console_shell_css = CONSOLE_SHELL_CSS.read_text(encoding="utf-8")

    def test_member_active_controls_meet_sc_1_4_11_against_bg_and_fill(self) -> None:
        for control_sels in (["textarea", "input"], ["select"]):
            ratios = audit_border_contrast(
                [self.tokens_css],
                ":root",
                control_sels,
                ["--lb-bg", "--lb-surface"],
                fill_token="--lb-surface",
                light=False,
            )
            for label, ratio in ratios.items():
                self.assertGreaterEqual(
                    ratio,
                    WCAG_NON_TEXT_MIN,
                    f"member {control_sels} border vs {label} = {ratio:.2f}:1 < {WCAG_NON_TEXT_MIN}:1",
                )

    def test_console_active_controls_and_quiet_buttons_meet_sc_1_4_11_in_both_themes(self) -> None:
        sheets = [self.console_tokens_css, self.console_shell_css]
        subjects = [
            (".console .quiet", [".console .quiet"], ["--field", "--raised", "--raised-hi"], None),
            (".console select", [".console select"], ["--field", "--raised", "--raised-hi"], "--sunk"),
            (".console .reasonin", [".console .reasonin"], ["--field", "--raised", "--raised-hi"], "--sunk"),
            (".console .signin input", [".console .signin input"], ["--raised", "--raised-hi"], "--sunk"),
            (".console .ledger-cutoff input", [".console .ledger-cutoff input"], ["--field"], "--sunk"),
        ]
        for light in (False, True):
            theme = "light" if light else "dark"
            for name, sels, surfaces, fill in subjects:
                ratios = audit_border_contrast(
                    sheets,
                    ".console",
                    sels,
                    surfaces,
                    fill_token=fill,
                    light=light,
                )
                for label, ratio in ratios.items():
                    self.assertGreaterEqual(
                        ratio,
                        WCAG_NON_TEXT_MIN,
                        f"console {theme} {name} border vs {label} = {ratio:.2f}:1 < {WCAG_NON_TEXT_MIN}:1",
                    )

    def test_kill_table_reproduces_original_2548_failures_and_alpha_compositing(self) -> None:
        # 1. Original member `--lb-hair: #2a2f3a` fails against both `--lb-bg` and `--lb-surface`
        orig_member = """
        :root { --lb-bg: #0f1115; --lb-surface: #171a21; --lb-hair: #2a2f3a; }
        textarea, input { background: var(--lb-surface); border: 1px solid var(--lb-hair); }
        """
        m_ratios = audit_border_contrast(
            [orig_member], ":root", ["textarea", "input"], ["--lb-bg", "--lb-surface"],
            fill_token="--lb-surface", light=False,
        )
        for label, ratio in m_ratios.items():
            self.assertLess(
                ratio, WCAG_NON_TEXT_MIN,
                f"original member --lb-hair should fail SC 1.4.11 against {label}, got {ratio:.2f}:1",
            )

        # 2. Original console `--hair-strong` fails in BOTH dark (.18) and light (.20)
        orig_console = """
        .console {
          --field: #0d0e10; --raised: #17181b; --raised-hi: #1b1c20; --sunk: #08090b;
          --hair-strong: rgba(235, 237, 240, .18);
        }
        @media (prefers-color-scheme: light) {
          .console {
            --field: #f1f2f4; --raised: #ffffff; --raised-hi: #ffffff; --sunk: #e5e7ea;
            --hair-strong: rgba(23, 25, 28, .2);
          }
        }
        .console .reasonin { background: var(--sunk); border: 1px solid var(--hair-strong); }
        .console .quiet { background: none; border: 1px solid var(--hair-strong); }
        """
        for light in (False, True):
            r_reason = audit_border_contrast(
                [orig_console], ".console", [".console .reasonin"],
                ["--field", "--raised", "--raised-hi"], fill_token="--sunk", light=light,
            )
            for label, ratio in r_reason.items():
                self.assertLess(ratio, WCAG_NON_TEXT_MIN)
            r_quiet = audit_border_contrast(
                [orig_console], ".console", [".console .quiet"],
                ["--field", "--raised", "--raised-hi"], fill_token=None, light=light,
            )
            for label, ratio in r_quiet.items():
                self.assertLess(ratio, WCAG_NON_TEXT_MIN)

        # 3. Alpha-compositing witness: rgba(235, 237, 240, 0.25) would look bright if
        #    alpha were ignored (>15:1), but composited over #08090b it is < 2.2:1!
        sunk = parse_color("#08090b")
        comp = parse_color("rgba(235, 237, 240, 0.25)", over=sunk)
        self.assertLess(contrast_ratio(comp, sunk), 2.5)


if __name__ == "__main__":
    unittest.main()
