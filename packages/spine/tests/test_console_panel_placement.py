"""Fictional screen census and panel placement cases from the #575 review."""
import atexit
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[3]
PANEL = Path("packages/spine/tests/test_console_panel_sentences.py")
PARSER = PANEL.with_name("console_panel_text.cjs")
CONSOLE = Path("web/src/console")
DESIGN = Path("design/console")
CENSUS = DESIGN / "SCREEN_CENSUS.md"


class _NodeStreamWorker:
    """Persistent `--stream` Node worker reused across panel placement checks."""

    def __init__(self, parser_path: Path) -> None:
        self._parser_path = parser_path
        self._lock = threading.Lock()
        self._proc: subprocess.Popen[str] | None = None

    def _start(self) -> subprocess.Popen[str]:
        proc = subprocess.Popen(
            ["node", str(self._parser_path), "--stream"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self._proc = proc
        return proc

    def _ensure(self) -> subprocess.Popen[str]:
        if self._proc is None or self._proc.poll() is not None:
            return self._start()
        return self._proc

    def close(self) -> None:
        with self._lock:
            proc = self._proc
            self._proc = None
            if proc is None:
                return
            try:
                if proc.stdin is not None and not proc.stdin.closed:
                    proc.stdin.close()
            except OSError:
                pass
            try:
                proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                proc.terminate()
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=2)
            for stream in (proc.stdout, proc.stderr):
                if stream is not None and not stream.closed:
                    try:
                        stream.close()
                    except OSError:
                        pass

    def run(self, payload: dict, *, max_branches: str | None = None) -> subprocess.CompletedProcess[str]:
        req = dict(payload)
        if max_branches is not None:
            req["maxBranches"] = max_branches
        wire = json.dumps(req) + "\n"
        cmd = ["node", str(self._parser_path), "--stream"]
        with self._lock:
            last_err = ""
            for attempt in range(2):
                proc = self._ensure()
                assert proc.stdin is not None and proc.stdout is not None
                try:
                    proc.stdin.write(wire)
                    proc.stdin.flush()
                    line = proc.stdout.readline()
                except (BrokenPipeError, OSError) as exc:
                    last_err = str(exc)
                    line = ""
                if line:
                    resp = json.loads(line)
                    if resp.get("ok"):
                        return subprocess.CompletedProcess(
                            cmd, 0, json.dumps(resp["result"], ensure_ascii=False, separators=(",", ":")) + "\n", ""
                        )
                    return subprocess.CompletedProcess(cmd, 1, "", str(resp.get("error", "")))
                # Worker exited unexpectedly; capture stderr and restart once cleanly.
                stderr_text = ""
                if proc.stderr is not None and not proc.stderr.closed:
                    try:
                        stderr_text = proc.stderr.read()
                    except OSError:
                        pass
                last_err = stderr_text or last_err or "console_panel_text.cjs stream worker exited unexpectedly"
                try:
                    proc.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=1)
                self._proc = None
                if attempt == 1:
                    return subprocess.CompletedProcess(cmd, 1, "", last_err)
            return subprocess.CompletedProcess(cmd, 1, "", last_err)


_NODE_WORKER = _NodeStreamWorker(ROOT / PARSER)
atexit.register(_NODE_WORKER.close)

_PANEL_LOCK = threading.Lock()
_PANEL_MODULE = None
_SURFACE_FRAGMENTS_CACHE = None
_HUMAN_STRINGS_CACHE: dict[str, tuple[str, ...]] = {}
_MARKERS_IN_CACHE: dict[str, tuple[tuple[str, str, int], ...]] = {}
_PURE_CACHE_MAX = 256


def _bounded_cache_put(cache: dict, key: str, value) -> None:
    if len(cache) >= _PURE_CACHE_MAX and key not in cache:
        cache.pop(next(iter(cache)))
    cache[key] = value


def _get_panel_module():
    global _PANEL_MODULE
    if _PANEL_MODULE is None:
        spec = importlib.util.spec_from_file_location("_console_panel_sentences_inproc", ROOT / PANEL)
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _PANEL_MODULE = mod
    return _PANEL_MODULE


class _SubprocessProxy:
    def __init__(self, real_mod, run_fn):
        self._real = real_mod
        self.run = run_fn

    def __getattr__(self, name):
        return getattr(self._real, name)


class PanelPlacement(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.tree = Path(temporary.name)
        shutil.copytree(ROOT / CONSOLE, self.tree / CONSOLE)
        (self.tree / PANEL.parent).mkdir(parents=True)
        shutil.copyfile(ROOT / PANEL, self.tree / PANEL)
        shutil.copyfile(ROOT / PARSER, self.tree / PARSER)
        (self.tree / "web/node_modules").symlink_to(ROOT / "web/node_modules", target_is_directory=True)
        for path in (CENSUS, DESIGN / "DESIGN.md",
                     DESIGN / "variants/LOCK-CANDIDATE-the-quiet-cockpit.html"):
            (self.tree / path.parent).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, self.tree / path)

    def new_screen(self, name, body, dated=True):
        screen = self.tree / CONSOLE / name
        screen.parent.mkdir(parents=True, exist_ok=True)
        screen.write_text(body)
        if dated:
            with (self.tree / CENSUS).open("a") as census:
                census.write(f"\n| `{name}` | 2026-11-22 | Fictional layout preview. |\n")

    def check_panel(self, expected=None, *, env=None):
        max_branches = None
        if env and "CONSOLE_PANEL_MAX_BRANCHES" in env:
            max_branches = env["CONSOLE_PANEL_MAX_BRANCHES"]
        elif "CONSOLE_PANEL_MAX_BRANCHES" in os.environ:
            max_branches = os.environ["CONSOLE_PANEL_MAX_BRANCHES"]

        def _intercept_run(args, *pargs, **kwargs):
            if (
                isinstance(args, (list, tuple))
                and len(args) >= 2
                and args[0] == "node"
                and Path(args[1]).name == PARSER.name
                and "input" in kwargs
            ):
                return _NODE_WORKER.run(json.loads(kwargs["input"]), max_branches=max_branches)
            return subprocess.run(args, *pargs, **kwargs)

        with _PANEL_LOCK:
            global _SURFACE_FRAGMENTS_CACHE
            mod = _get_panel_module()
            orig_source = mod.source
            orig_rendered_source = mod.rendered_source
            orig_markers_in = mod.markers_in
            orig_human_strings = mod.human_strings
            orig_surface_fragments = mod.surface_fragments
            saved = (
                mod.__file__,
                mod.REPO,
                mod.CONSOLE,
                mod.DESIGN_MD,
                mod.CANDIDATE,
                mod.subprocess,
                orig_source,
                orig_rendered_source,
                orig_markers_in,
                orig_human_strings,
                orig_surface_fragments,
            )
            per_run_source: dict[str, str] = {}
            per_run_rendered: dict[str, str] = {}

            def _cached_source(name: str) -> str:
                text = per_run_source.get(name)
                if text is None:
                    text = orig_source(name)
                    per_run_source[name] = text
                return text

            def _cached_rendered_source(name: str) -> str:
                text = per_run_rendered.get(name)
                if text is None:
                    text = orig_rendered_source(name)
                    per_run_rendered[name] = text
                return text

            def _cached_markers_in(text: str):
                cached = _MARKERS_IN_CACHE.get(text)
                if cached is None:
                    cached = tuple(orig_markers_in(text))
                    _bounded_cache_put(_MARKERS_IN_CACHE, text, cached)
                return list(cached)

            def _cached_human_strings(text: str):
                cached = _HUMAN_STRINGS_CACHE.get(text)
                if cached is None:
                    cached = tuple(orig_human_strings(text))
                    _bounded_cache_put(_HUMAN_STRINGS_CACHE, text, cached)
                return list(cached)

            def _cached_surface_fragments():
                global _SURFACE_FRAGMENTS_CACHE
                if _SURFACE_FRAGMENTS_CACHE is None:
                    _SURFACE_FRAGMENTS_CACHE = orig_surface_fragments()
                return dict(_SURFACE_FRAGMENTS_CACHE)

            try:
                mod.__file__ = str(self.tree / PANEL)
                mod.REPO = self.tree
                mod.CONSOLE = self.tree / CONSOLE
                mod.DESIGN_MD = self.tree / DESIGN / "DESIGN.md"
                mod.CANDIDATE = self.tree / DESIGN / "variants/LOCK-CANDIDATE-the-quiet-cockpit.html"
                mod.subprocess = _SubprocessProxy(subprocess, _intercept_run)
                mod.source = _cached_source
                mod.rendered_source = _cached_rendered_source
                mod.markers_in = _cached_markers_in
                mod.human_strings = _cached_human_strings
                mod.surface_fragments = _cached_surface_fragments
                suite = unittest.defaultTestLoader.loadTestsFromModule(mod)
                buf = io.StringIO()
                run_result = unittest.TextTestRunner(stream=buf, verbosity=1).run(suite)
            finally:
                (
                    mod.__file__,
                    mod.REPO,
                    mod.CONSOLE,
                    mod.DESIGN_MD,
                    mod.CANDIDATE,
                    mod.subprocess,
                    mod.source,
                    mod.rendered_source,
                    mod.markers_in,
                    mod.human_strings,
                    mod.surface_fragments,
                ) = saved
        result = subprocess.CompletedProcess(
            [sys.executable, "-B", str(PANEL)],
            0 if run_result.wasSuccessful() else 1,
            "",
            buf.getvalue(),
        )
        if expected is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0,
                                "the panel checks unexpectedly passed:\n" + result.stderr)
            self.assertIn(expected, result.stderr)
        return result

    def test_existing_shared_sentences_still_pass(self):
        self.check_panel()

    def test_a_new_top_level_screen_requires_wall_words_docket_not_prose_census_alone(self):
        self.new_screen("Example.tsx",
                        'export const Example = () => <p>Queue overview</p>\n',
                        dated=True)
        self.check_panel("test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW")

    def test_a_dated_nested_screen_with_ordinary_attributes_passes(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <section title="Queue overview" aria-description="Layout preview">
    <input aria-label="Search entries" placeholder="Enter a search term" />
    <img src="/example.png" alt="Example chart" />
  </section>
}
""")
        self.check_panel()

    def test_an_undocketed_top_level_screen_is_rejected(self):
        self.new_screen("Example.tsx",
                        'export const Example = () => <p>Queue overview</p>\n',
                        dated=False)
        self.check_panel("an operator surface exists that no ratified sheet governs and no docket names")

    def test_placing_an_existing_ruled_read_message_on_a_new_screen(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <p>the read answered with no record</p>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_emphasis_inside_a_ruled_read_warning_on_a_new_screen(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <p>the read answered with <strong>no record</strong></p>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_a_ruled_read_warning_inside_a_fragment_on_a_new_screen(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <><p>the read answered with no record</p></>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_guarded_emphasis_can_complete_a_ruled_warning(self):
        self.new_screen("fixtures/Example.tsx", """export function Example({show}: {show: boolean}) {
  return <p>the read answered with {show && (<strong>no record</strong>)}</p>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_separate_paragraphs_keep_their_text_boundaries(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <><p>the read answered with{' '}</p><p>no record</p></>
}
""")
        self.check_panel()

    def test_bracing_a_guard_clause_does_not_allow_more_dispatch_warnings(self):
        dispatch = self.tree / CONSOLE / "Dispatch.tsx"
        original = dispatch.read_text()
        guard = 'if (!seat) return <Unsigned act="acknowledge this page" />'
        braced = """if (!seat) {
    return <Unsigned act="acknowledge this page" />
  }"""
        section = ('<section className="dispatch"\n'
                   '             aria-label="Dispatch — pages, assignments and follow-ups">')
        extra = section + '\n      <p>The hold is the weight.</p>'
        self.assertEqual(original.count(guard), 1)
        self.assertEqual(original.count(section), 1)

        dispatch.write_text(original.replace(section, extra))
        self.check_panel("repeats wording ruled for another surface")
        dispatch.write_text(original.replace(guard, braced))
        self.check_panel()
        dispatch.write_text(original.replace(guard, braced).replace(section, extra))
        self.check_panel("repeats wording ruled for another surface")

    def test_placing_a_ruled_prompt_on_a_new_screen(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <p>Why this notice, in your words</p>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_placing_an_existing_ruled_read_message_as_an_attribute(self):
        self.new_screen("fixtures/Example.tsx", """export function Example() {
  return <section title="the read answered with no record">Queue overview</section>
}
""")
        self.check_panel("repeats wording ruled for another surface")

    def test_an_existing_hold_sentence_with_equivalent_spacing(self):
        for body in ("<p>The hold is the weight.</p>", '<p>{" "}The hold is the weight.</p>'):
            with self.subTest(body=body):
                screen = self.tree / CONSOLE / "fixtures/Example.tsx"
                self.new_screen("fixtures/Example.tsx",
                                f"export const Example = () => {body}\n",
                                dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_ledger_warning_in_a_cutoff_input_handler(self):
        ledger = self.tree / CONSOLE / "Ledger.tsx"
        original = ledger.read_text()
        clear_error = "setDraft(event.target.value); setInputError(null)"
        apply = "  function apply(event:"
        warn = "setRefused('the read answered with no record')"
        self.assertEqual(original.count(clear_error), 1)
        self.assertEqual(original.count(apply), 1)
        cases = {
            "inline": original.replace(clear_error, f"{clear_error}; {warn}"),
            "named": original.replace(apply, f"  function warn() {{ {warn} }}\n{apply}")
                             .replace(clear_error, f"{clear_error}; warn()"),
        }
        for form, source in cases.items():
            with self.subTest(handler=form):
                ledger.write_text(source)
                self.check_panel("repeats wording ruled for another surface")

    def test_ledger_cutoff_can_use_a_named_handler_without_a_warning(self):
        ledger = self.tree / CONSOLE / "Ledger.tsx"
        original = ledger.read_text()
        clear_error = "setDraft(event.target.value); setInputError(null)"
        apply = "  function apply(event:"
        self.assertEqual(original.count(clear_error), 1)
        self.assertEqual(original.count(apply), 1)
        named = "  function updateCutoff(value: string) { setDraft(value); setInputError(null) }\n"
        ledger.write_text(original.replace(apply, named + apply)
                                  .replace(clear_error, "updateCutoff(event.target.value)"))
        self.check_panel()

    def test_an_additional_use_on_a_screen_that_already_shares_the_read(self):
        with (self.tree / CONSOLE / "Ledger.tsx").open("a") as ledger:
            ledger.write('\nexport const Example = () => <p>the read answered with no record</p>\n')
        self.check_panel("repeats wording ruled for another surface")

    def test_a_ruled_sentence_before_a_clause_mark_or_detail_is_refused(self):
        cases = {
            "template ending em-dash detail": (
                "fixtures/Example.tsx",
                "export function Example({ detail }: { detail: string }) {\n"
                "  return <p>{`the read answered with no record — ${detail}`}</p>\n}\n",
            ),
            "template ending colon detail": (
                "fixtures/Example.tsx",
                "export function Example({ who }: { who: string }) {\n"
                "  return <label>{`Why this notice, in your words: ${who}`}</label>\n}\n",
            ),
            "jsx text with em-dash": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>the read answered with no record — retry later</p>\n",
            ),
            "jsx text with en-dash": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>Why this notice, in your words – required</p>\n",
            ),
            "jsx text with semicolon": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>Hold to stop every send; confirm first</p>\n",
            ),
            "between two clause marks": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>Note: Why this notice, in your words — required</p>\n",
            ),
            "parenthetical detail": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>Why this notice, in your words (optional)</p>\n",
            ),
            "template parenthetical detail": (
                "fixtures/Example.tsx",
                "export function Example({ code }: { code: number }) {\n"
                "  return <p>{`the read answered with no record (${code})`}</p>\n}\n",
            ),
            "inside parentheses": (
                "fixtures/Example.tsx",
                "export const Example = () => <p>Warning (Hold to stop every send)</p>\n",
            ),
        }
        for label, (name, body) in cases.items():
            with self.subTest(case=label):
                screen = self.tree / CONSOLE / name
                self.new_screen(name, body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_a_second_read_warning_with_dash_detail_on_Ledger_is_refused(self):
        ledger = self.tree / CONSOLE / "Ledger.tsx"
        original = ledger.read_text()
        cases = {
            "jsx template": (
                original + "\nexport function Example({ d }: { d: string }) {\n"
                "  return <p>{`the read answered with no record — ${d}`}</p>\n}\n"
            ),
            "setRefused template": (
                original + "\nexport function Example({ d }: { d: string }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(`the read answered with no record — ${d}`)}>Retry</button>\n}\n"
            ),
        }
        for label, source in cases.items():
            with self.subTest(form=label):
                ledger.write_text(source)
                self.check_panel("repeats wording ruled for another surface")
        ledger.write_text(original)
        self.check_panel()

    def test_branch_and_fallback_operands_join_adjacent_text(self):
        cases = {
            "ternary false branch": (
                "export function Example({ fast }: { fast: boolean }) {\n"
                "  return <p>the read answered with {fast ? 'nothing' : 'no record'}</p>\n}\n"
            ),
            "ternary true branch with suffix": (
                "export function Example({ fast }: { fast: boolean }) {\n"
                "  return <p>{fast ? 'the read answered with ' : 'ordinary '}no record</p>\n}\n"
            ),
            "ternary false inline element": (
                "export function Example({ fast }: { fast: boolean }) {\n"
                "  return <p>the read answered with {fast ? <strong>nothing</strong> : <strong>no record</strong>}</p>\n}\n"
            ),
            "|| right operand": (
                "export function Example({ detail }: { detail: string }) {\n"
                "  return <p>the read answered with {detail || 'no record'}</p>\n}\n"
            ),
            "?? right operand": (
                "export function Example({ detail }: { detail: string | null }) {\n"
                "  return <p>the read answered with {detail ?? 'no record'}</p>\n}\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")
        self.new_screen(
            "fixtures/Example.tsx",
            "export function Example({ fast }: { fast: boolean }) {\n"
            "  return <p>the read answered with {fast ? 'nothing' : 'a summary'}</p>\n}\n",
            dated=False,
        )
        self.check_panel()

    def test_conditional_and_fallback_refusals_errors_and_attributes_are_refused(self):
        cases = {
            "setRefused ternary": (
                "export function Example({ x }: { x: boolean }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(x ? 'the read answered with no record' : null)}>Retry</button>\n}\n"
            ),
            "setRefused &&": (
                "export function Example({ show }: { show: boolean }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(show && 'Why this notice, in your words')}>Ask</button>\n}\n"
            ),
            "setRefused template ternary": (
                "export function Example({ fast }: { fast: boolean }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(`the read answered with ${fast ? 'nothing' : 'no record'}`)}>Retry</button>\n}\n"
            ),
            "new Error ||": (
                "export function Example({ detail }: { detail: string }) {\n"
                "  function fail() { throw new Error(detail || 'the read answered with no record') }\n"
                "  return <button onClick={fail}>Retry</button>\n}\n"
            ),
            "new Error ??": (
                "export function Example({ detail }: { detail: string | null }) {\n"
                "  function fail() { throw new Error(detail ?? 'Hold to stop every send') }\n"
                "  return <button onClick={fail}>Stop</button>\n}\n"
            ),
            "attribute ternary": (
                "export function Example({ flag }: { flag: boolean }) {\n"
                "  return <section title={flag ? 'Queue overview' : 'the read answered with no record'}>Queue overview</section>\n}\n"
            ),
            "attribute ||": (
                "export function Example({ note }: { note: string }) {\n"
                "  return <input placeholder={note || 'Why this notice, in your words'} />\n}\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_exceeding_the_branch_budget_fails_closed_instead_of_truncating(self):
        choices = "{' · '}".join((
            "{p.a ? 'one' : 'two'}",
            "{p.b ? 'three' : 'four'}",
            "{p.c ? 'five' : 'six'}",
            "{p.d ? 'seven' : 'eight'}",
            "{p.e ? 'nine' : 'ten'}",
            "{p.f ? 'eleven' : 'twelve'}",
        ))
        planted = (
            "export const Example = (p: Record<string, boolean>) => "
            "<p>{p.loaded ? 'loaded' : 'Why this notice, in your words'}{' · '}"
            f"{choices}</p>\n"
        )
        ordinary = (
            "export const Example = (p: Record<string, boolean>) => "
            "<p>{p.loaded ? 'loaded' : 'ready'}{' · '}"
            f"{choices}</p>\n"
        )
        self.new_screen("fixtures/Example.tsx", planted)
        # Under the default budget (4096), all 128 branches are evaluated and
        # the planted sentence is refused by name.
        full = self.check_panel("repeats wording ruled for another surface")
        self.assertIn("Why this notice, in your words", full.stderr)
        # Lowering the budget below 128 must fail closed (naming file, line,
        # and branch cap) rather than silently truncating branches and passing.
        for label, body in (("ordinary 128-branch expression", ordinary),
                            ("planted 128-branch expression", planted)):
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=False)
                budget = self.check_panel(
                    "exceeds 32 text branches",
                    env={"CONSOLE_PANEL_MAX_BRANCHES": "32"},
                )
                self.assertIn("fixtures/Example.tsx:", budget.stderr)

    def test_in_file_jsx_pragmas_fail_closed(self):
        cases = {
            "jsdoc jsxRuntime automatic": (
                "/** @jsxRuntime automatic */\n"
                "export const E = () => <p>the read answered with <strong>no record</strong></p>\n"
            ),
            "block jsxRuntime automatic": (
                "/* @jsxRuntime automatic */\n"
                "export const E = () => <p>the read answered with <strong>no record</strong></p>\n"
            ),
            "jsxImportSource": (
                "/** @jsxImportSource react */\n"
                "export const E = () => <p>the read answered with <strong>no record</strong></p>\n"
            ),
            "jsxFrag": (
                "/** @jsxFrag React.Fragment */\n"
                "export const E = () => <><p>the read answered with no record</p></>\n"
            ),
            "jsx factory pragma": (
                "/** @jsx h */\n"
                "export const E = () => <p>the read answered with <strong>no record</strong></p>\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(pragma=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("JSX pragma")

    def test_joined_concatenated_ratified_sentences_are_protected(self):
        cases = {
            "confession:sealed L410": (
                "export const E = () => "
                "<p>The correction reaches the same audience through the same machinery.</p>\n"
            ),
            "confession:unreadable": (
                "export const E = () => "
                "<p>— the corrected event is not readable from this seat. "
                "The tie is recorded; the body waits on the event.</p>\n"
            ),
            "quarantine:401": (
                "export const E = () => "
                "<p>no operator is signed in — what a campus "
                "destroyed answers only to a witnessed seat</p>\n"
            ),
            "esc:401": (
                "export const E = () => "
                "<p>no operator is signed in — the last inch names "
                "an unreached person, so it answers only to a witnessed seat</p>\n"
            ),
            "quarantine:overflowed": (
                "export const E = () => "
                "<p>— the window was full, so it waits its turn in the law’s own "
                "order. It is not lost and it did not jump the queue.</p>\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(row=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_plus_concatenation_with_non_literals_is_refused(self):
        cases = {
            "jsx literal plus var": (
                "export const E = ({ d }: { d: string }) => "
                "<p>{'Why this notice, in your words — ' + d}</p>\n"
            ),
            "jsx template plus literal": (
                "export const E = ({ n }: { n: number }) => "
                "<p>{`${n} phones will ring. ` + 'The hold is the weight.'}</p>\n"
            ),
            "setRefused plus var": (
                "export function E({ d }: { d: string }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused('the read answered with no record — ' + d)}>Retry</button>\n"
                "}\n"
            ),
            "new Error plus var": (
                "export function E({ d }: { d: string }) {\n"
                "  function fail() { throw new Error('Why this notice, in your words — ' + d) }\n"
                "  return <button onClick={fail}>Retry</button>\n"
                "}\n"
            ),
            "title prop plus var": (
                "export const E = ({ d }: { d: string }) => "
                "<section title={'Why this notice, in your words — ' + d}>x</section>\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(shape=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_two_sentence_ratified_rows_with_adjacent_text_are_refused(self):
        cases = {
            "refuse:terms with trailing detail": (
                "export const E = ({ d }: { d: string }) => "
                "<p>{`A refusal ends this notice. It can never be signed or sent afterwards. — ${d}`}</p>\n"
            ),
            "noseat with leading note": (
                "export const E = () => "
                "<p>Note: Asking is free; acting signs your name. Sign in to approve this notice.</p>\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(shape=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_non_tsx_and_spec_console_sources_are_scanned(self):
        cases = {
            "spec.tsx": (
                "fixtures/Example.spec.tsx",
                "export const E = () => <p>Why this notice, in your words</p>\n",
            ),
            "jsx": (
                "fixtures/Example.jsx",
                "export const E = () => <p>Why this notice, in your words</p>\n",
            ),
            "js": (
                "fixtures/Example.js",
                "export const E = () => <p>Why this notice, in your words</p>\n",
            ),
            "ts": (
                "fixtures/Example.ts",
                "export function fail() { throw new Error('Why this notice, in your words') }\n",
            ),
        }
        for label, (name, body) in cases.items():
            with self.subTest(ext=label):
                screen = self.tree / CONSOLE / name
                self.new_screen(name, body, dated=True)
                try:
                    self.check_panel("repeats wording ruled for another surface")
                finally:
                    screen.unlink(missing_ok=True)

    def test_children_default_value_spreads_computed_keys_and_html_props_are_refused(self):
        cases = {
            "children string prop": (
                "export const E = () => <p children='Why this notice, in your words' />\n"
            ),
            "inline children prop join": (
                "export const E = () => <p>the read answered with <strong children='no record' /></p>\n"
            ),
            "defaultValue prop": (
                "export const E = () => <input defaultValue='Why this notice, in your words' />\n"
            ),
            "conditional parenthesised spread": (
                "export const E = ({ f }: { f: boolean }) => "
                "<section {...(f ? { title: 'Why this notice, in your words' } : {})}>x</section>\n"
            ),
            "computed property key": (
                "export const E = () => "
                "<section {...{ ['title']: 'Why this notice, in your words' }}>x</section>\n"
            ),
            "dangerouslySetInnerHTML static": (
                "export const E = () => "
                "<div dangerouslySetInnerHTML={{ __html: '<p>Why this notice, in your words</p>' }} />\n"
            ),
            "dangerouslySetInnerHTML template": (
                "export const E = ({ d }: { d: string }) => "
                "<div dangerouslySetInnerHTML={{ __html: `<span>${d}: Why this notice, in your words</span>` }} />\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(prop=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_handler_call_shapes_br_join_and_clause_separators_are_refused(self):
        cases = {
            "Error without new": (
                "export function E() {\n"
                "  function fail() { throw Error('Why this notice, in your words') }\n"
                "  return <button onClick={fail}>Retry</button>\n}\n"
            ),
            "parenthesised setRefused": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => (setRefused)('Why this notice, in your words')}>Retry</button>\n}\n"
            ),
            "parenthesised new Error": (
                "export function E() {\n"
                "  function fail() { throw new (Error)('Why this notice, in your words') }\n"
                "  return <button onClick={fail}>Retry</button>\n}\n"
            ),
            "setInputError": (
                "export function E() {\n"
                "  const [, setInputError] = useState<string | null>(null)\n"
                "  return <button onClick={() => setInputError('Why this notice, in your words')}>Apply</button>\n}\n"
            ),
            "br whitespace join": (
                "export const E = () => <p>the read answered with<br />no record</p>\n"
            ),
            "middle dot separator": (
                "export const E = () => <p>Status · Why this notice, in your words · extra</p>\n"
            ),
            "curly quotes separator": (
                "export const E = () => <p>Note “Why this notice, in your words” here</p>\n"
            ),
            "question mark separator": (
                "export const E = () => <p>Why this notice, in your words? Confirm</p>\n"
            ),
            "exclamation mark separator": (
                "export const E = () => <p>Hold to stop every send! Confirm</p>\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(shape=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_direct_and_aliased_react_element_factories_are_refused(self):
        cases = {
            "ts createElement": (
                "fixtures/Factory.ts",
                "import { createElement } from 'react'\n"
                "export const E = () => createElement('p', null, 'Why this notice, in your words')\n",
            ),
            "ts aliased createElement inline join": (
                "fixtures/Factory.ts",
                "import { createElement as h } from 'react'\n"
                "export const E = () => h('p', null, 'the read answered with ', h('strong', null, 'no record'))\n",
            ),
            "ts bracket React.createElement": (
                "fixtures/Factory.ts",
                "import * as R from 'react'\n"
                "export const E = () => R['createElement']('p', null, 'Why this notice, in your words')\n",
            ),
            "ts jsx-runtime jsxs and jsx": (
                "fixtures/Factory.ts",
                "import { jsx as _j, jsxs as _js } from 'react/jsx-runtime'\n"
                "export const E = () => _js('p', { children: ['the read answered with ', _j('strong', { children: 'no record' })] })\n",
            ),
            "tsx cloneElement child": (
                "fixtures/Example.tsx",
                "import { cloneElement } from 'react'\n"
                "export const E = () => cloneElement(<p />, null, 'Why this notice, in your words')\n",
            ),
            "tsx aliased cloneElement inline join": (
                "fixtures/Example.tsx",
                "import { cloneElement as ce } from 'react'\n"
                "export const E = () => <p>the read answered with {ce(<strong />, null, 'no record')}</p>\n",
            ),
            "tsx cloneElement title prop": (
                "fixtures/Example.tsx",
                "import { cloneElement } from 'react'\n"
                "export const E = () => cloneElement(<p />, { title: 'Why this notice, in your words' })\n",
            ),
        }
        for label, (name, body) in cases.items():
            with self.subTest(factory=label):
                screen = self.tree / CONSOLE / name
                self.new_screen(name, body, dated=not screen.exists())
                try:
                    self.check_panel("repeats wording ruled for another surface")
                finally:
                    screen.unlink(missing_ok=True)

    def test_html_inline_attributes_getters_assign_and_computed_keys_are_refused(self):
        cases = {
            "inline dangerouslySetInnerHTML join": (
                "export const E = () => "
                "<p>the read answered with <strong dangerouslySetInnerHTML={{ __html: 'no record' }} /></p>\n"
            ),
            "dangerouslySetInnerHTML input value attr": (
                "export const E = () => "
                "<div dangerouslySetInnerHTML={{ __html: '<input value=\"Why this notice, in your words\" />' }} />\n"
            ),
            "dangerouslySetInnerHTML title attr": (
                "export const E = () => "
                "<div dangerouslySetInnerHTML={{ __html: '<span title=\"Why this notice, in your words\"></span>' }} />\n"
            ),
            "getter title prop": (
                "export const E = () => "
                "<section {...{ get title() { return 'Why this notice, in your words' } }}>x</section>\n"
            ),
            "getter children prop": (
                "export const E = () => "
                "<p {...{ get children() { return 'Why this notice, in your words' } }} />\n"
            ),
            "getter __html prop": (
                "export const E = () => "
                "<div dangerouslySetInnerHTML={{ get __html() { return '<p>Why this notice, in your words</p>' } }} />\n"
            ),
            "Object.assign props": (
                "export const E = () => "
                "<section {...Object.assign({}, { title: 'Why this notice, in your words' })}>x</section>\n"
            ),
            "Object.assign dangerouslySetInnerHTML": (
                "export const E = () => "
                "<div dangerouslySetInnerHTML={Object.assign({}, { __html: '<p>Why this notice, in your words</p>' })} />\n"
            ),
            "template computed title key": (
                "export const E = () => "
                "<section {...{ [`${'tit'}le`]: 'Why this notice, in your words' }}>x</section>\n"
            ),
            "conditional computed key": (
                "export const E = ({ f }: { f: boolean }) => "
                "<section {...{ [f ? 'title' : 'aria-label']: 'Why this notice, in your words' }}>x</section>\n"
            ),
            "template computed __html key": (
                "export const E = () => "
                "<div dangerouslySetInnerHTML={{ [`${'__'}html`]: '<p>Why this notice, in your words</p>' }} />\n"
            ),
            "dynamic computed key fail-closed": (
                "export const E = ({ k }: { k: string }) => "
                "<section {...{ [k]: 'Why this notice, in your words' }}>x</section>\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(prop=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_none_display_props_hoisted_title_errors_indirect_calls_and_wrappers_are_refused(self):
        cases = {
            "datalist ref handler": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <datalist ref={() => setRefused('Why this notice, in your words')} />\n}\n"
            ),
            "react 19 hoisted title": (
                "export const E = () => <title>{'Why this notice, ' + 'in your words'}</title>\n"
            ),
            "TypeError": (
                "export function fail() { throw new TypeError('Why this notice, in your words') }\n"
            ),
            "RangeError": (
                "export function fail() { throw new RangeError('Why this notice, in your words') }\n"
            ),
            "DOMException": (
                "export function fail() { throw new DOMException('Why this notice, in your words') }\n"
            ),
            "AggregateError": (
                "export function fail() { throw new AggregateError([], 'Why this notice, in your words') }\n"
            ),
            "globalThis bracket Error": (
                "export function fail() { throw new globalThis['Error']('Why this notice, in your words') }\n"
            ),
            "setRefused.call": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused.call(null, 'Why this notice, in your words')}>Retry</button>\n}\n"
            ),
            "setRefused.apply": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused.apply(null, ['Why this notice, in your words'])}>Retry</button>\n}\n"
            ),
            "indirect comma setRefused": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => (0, setRefused)('Why this notice, in your words')}>Retry</button>\n}\n"
            ),
            "setSaid": (
                "export function E() {\n"
                "  const [, setSaid] = useState('')\n"
                "  return <button onClick={() => setSaid('Why this notice, in your words')}>Retry</button>\n}\n"
            ),
            "String.raw jsx": (
                "export const E = () => <p>{String.raw`Why this notice, in your words`}</p>\n"
            ),
            "String.raw Error": (
                "export function fail() { throw new Error(String.raw`Why this notice, in your words`) }\n"
            ),
            "comma expression string": (
                "export const E = () => <p>{(0, 'Why this notice, in your words')}</p>\n"
            ),
            "String() wrapper": (
                "export const E = () => <p>{String('Why this notice, in your words')}</p>\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(shape=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_dot_test_ts_leading_separator_rows_and_inline_block_joins_are_refused(self):
        test_ts = self.tree / CONSOLE / "fixtures/Helper.test.ts"
        self.new_screen(
            "fixtures/Helper.test.ts",
            "import { createElement } from 'react'\n"
            "export const E = () => createElement('p', null, 'Why this notice, in your words')\n",
            dated=True,
        )
        try:
            self.check_panel("repeats wording ruled for another surface")
        finally:
            test_ts.unlink(missing_ok=True)

        cases = {
            "quarantine:overflowed after em-dash": (
                "export const E = () => "
                "<p>Returned — the window was full, so it waits its turn in the law’s own "
                "order. It is not lost and it did not jump the queue.</p>\n"
            ),
            "escmeta:harm after middle dot": (
                "export const E = () => "
                "<p>Status · a harm correction: this person is owed an apology</p>\n"
            ),
            "confession:unreadable after em-dash": (
                "export const E = () => "
                "<p>Note — the corrected event is not readable from this seat. "
                "The tie is recorded; the body waits on the event.</p>\n"
            ),
            "inline-block button join": (
                "export const E = () => "
                "<p>the read answered with <button>no record</button></p>\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_inline_component_tags_memo_and_tag_expressions_are_refused(self):
        cases = {
            "createElement inline arrow component": (
                "import { createElement } from 'react'\n"
                "export const E = () => "
                "createElement(() => createElement('p', null, 'Why this notice, in your words'), null)\n"
            ),
            "jsx inline arrow component": (
                "import { jsx } from 'react/jsx-runtime'\n"
                "export const E = () => "
                "jsx(() => <p>{'Why this notice, ' + 'in your words'}</p>, {})\n"
            ),
            "createElement comma tag expression": (
                "import { createElement } from 'react'\n"
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return createElement((setRefused('the read answered with ' + 'no record'), 'p'), null, 'ok')\n"
                "}\n"
            ),
            "createElement memo inline component": (
                "import { createElement, memo } from 'react'\n"
                "export const E = () => "
                "createElement(memo(() => createElement('p', null, 'Why this notice, in your words')), null)\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_reflect_apply_and_chained_bind_invocations_are_refused(self):
        cases = {
            "Reflect.apply createElement": (
                "import { createElement } from 'react'\n"
                "export const E = () => "
                "Reflect.apply(createElement, null, ['p', null, 'Why this notice, in your words'])\n"
            ),
            "Reflect.apply setRefused": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => Reflect.apply(setRefused, null, ['the read answered with no record'])}>Retry</button>\n"
                "}\n"
            ),
            "Reflect.apply Error": (
                "export function fail() { "
                "throw Reflect.apply(Error, null, ['Why this notice, in your words']) }\n"
            ),
            "createElement.bind chained call": (
                "import { createElement } from 'react'\n"
                "export const E = () => "
                "createElement.bind(null, 'p', null)('Why this notice, in your words')\n"
            ),
            "createElement double bind chained call": (
                "import { createElement } from 'react'\n"
                "export const E = () => "
                "createElement.bind(null, 'p').bind(null, null)('Why this notice, in your words')\n"
            ),
            "setRefused.bind chained call": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused.bind(null)('the read answered with no record')}>Retry</button>\n"
                "}\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_none_display_children_portals_head_title_and_shell_setters_are_refused(self):
        cases = {
            "datalist child ref handler": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <datalist><span ref={() => setRefused('the read answered with ' + 'no record')} /></datalist>\n"
                "}\n"
            ),
            "datalist createPortal": (
                "import { createPortal } from 'react-dom'\n"
                "export const E = () => "
                "<datalist>{createPortal(<p>{'the read answered with ' + 'no record'}</p>, document.body)}</datalist>\n"
            ),
            "head hoisted title": (
                "export const E = () => "
                "<head><title>{'Why this notice, ' + 'in your words'}</title></head>\n"
            ),
            "setRefusal": (
                "export function E() {\n"
                "  const [, setRefusal] = useState('')\n"
                "  return <button onClick={() => setRefusal('the read answered with no record')}>Retry</button>\n"
                "}\n"
            ),
            "setRetired": (
                "export function E() {\n"
                "  const [, setRetired] = useState('')\n"
                "  return <button onClick={() => setRetired('the read answered with no record')}>Retry</button>\n"
                "}\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_string_call_invalid_tag_spreads_object_helpers_conditional_tags_and_ruby(self):
        cases = {
            "String.call extraVisited": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <p>{String.call(setRefused('the read answered with ' + 'no record'), 'ok')}</p>\n"
                "}\n"
            ),
            "createElement spread args": (
                "import { createElement } from 'react'\n"
                "export const E = () => "
                "createElement(...['p', null, 'Why this notice, in your words'])\n"
            ),
            "jsxs spread children": (
                "import { jsxs } from 'react/jsx-runtime'\n"
                "export const E = () => "
                "jsxs('p', { children: [...['the read answered with ', 'no record']] })\n"
            ),
            "Object.assign spread args": (
                "export const E = () => "
                "<section {...Object.assign(...[{}, { title: 'Why this notice, in your words' }])}>x</section>\n"
            ),
            "new Error spread args": (
                "export function fail() { "
                "throw new Error(...['Why this notice, in your words']) }\n"
            ),
            "Object.fromEntries props": (
                "export const E = () => "
                "<section {...Object.fromEntries([['title', 'Why this notice, in your words']])}>x</section>\n"
            ),
            "Object.fromEntries dangerouslySetInnerHTML": (
                "export const E = () => "
                "<div dangerouslySetInnerHTML={Object.fromEntries([['__html', '<p>Why this notice, <strong>in your words</strong></p>']])} />\n"
            ),
            "Object.defineProperty value": (
                "export const E = () => "
                "<section {...Object.defineProperty({}, 'title', { value: 'Why this notice, in your words' })}>x</section>\n"
            ),
            "Object.defineProperty getter": (
                "export const E = () => "
                "<div dangerouslySetInnerHTML={Object.defineProperty({}, '__html', { get() { return '<p>Why this notice, <strong>in your words</strong></p>' } })} />\n"
            ),
            "conditional inline tag join": (
                "import { createElement } from 'react'\n"
                "export const E = ({ f }: { f: boolean }) => "
                "<p>the read answered with {createElement(f ? 'strong' : 'em', null, 'no record')}</p>\n"
            ),
            "ruby inline join": (
                "export const E = () => "
                "<p>the read answered with <ruby>no record</ruby></p>\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

        # Invalid HTML tag names passed to a non-DOM createElement helper must not crash jsdom.
        self.new_screen(
            "fixtures/Example.tsx",
            "export const E = (builder: any) => builder.createElement('not a valid html tag!', null, 'Queue overview')\n",
            dated=False,
        )
        self.check_panel()

    def test_children_prop_arrays_maps_portals_and_dynamic_key_handlers_are_refused(self):
        cases = {
            "children array element": (
                "export const E = () => "
                "<div children={[<p key='1'>{'Why this notice, ' + 'in your words'}</p>]} />\n"
            ),
            "children array map": (
                "export const E = () => "
                "<div children={[1].map((i) => <p key={i}>{'Why this notice, ' + 'in your words'}</p>)} />\n"
            ),
            "children createPortal": (
                "import { createPortal } from 'react-dom'\n"
                "export const E = () => "
                "<div children={createPortal(<p>{'Why this notice, ' + 'in your words'}</p>, document.body)} />\n"
            ),
            "dynamic key handler": (
                "export function E({ k }: { k: string }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <section {...{ [k]: () => setRefused('the read answered with ' + 'no record') }}>x</section>\n"
                "}\n"
            ),
            "createPortal raw string": (
                "import { createPortal } from 'react-dom'\n"
                "export const E = () => "
                "createPortal('Why this notice, ' + 'in your words', document.body)\n"
            ),
            "ReactDOM.createPortal raw string": (
                "import ReactDOM from 'react-dom'\n"
                "export const E = () => "
                "ReactDOM.createPortal('Why this notice, ' + 'in your words', document.body)\n"
            ),
            "datalist createPortal raw string": (
                "import { createPortal } from 'react-dom'\n"
                "export const E = () => "
                "<datalist>{createPortal('Why this notice, ' + 'in your words', document.body)}</datalist>\n"
            ),
            "createPortal inline-joined array": (
                "import { createPortal } from 'react-dom'\n"
                "export const E = () => "
                "createPortal(['the read answered with ', <strong key='1'>no record</strong>], document.body)\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

        # cloneElement with an IIFE base element fails closed loudly with file:line.
        self.new_screen(
            "fixtures/Example.tsx",
            "import { cloneElement } from 'react'\n"
            "export const E = () => cloneElement((() => <p>{'Why this notice, ' + 'in your words'}</p>)(), {})\n",
            dated=False,
        )
        refused = self.check_panel("unsupported")
        self.assertIn("fixtures/Example.tsx:", refused.stderr)

    def test_functional_updaters_set_read_case_insensitive_tags_area_datalist_and_fn_proto_are_refused(self):
        cases = {
            "setRefused updater": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(() => 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setRefusal updater": (
                "export function E() {\n"
                "  const [, setRefusal] = useState('')\n"
                "  return <button onClick={() => setRefusal(() => 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setRetired updater": (
                "export function E() {\n"
                "  const [, setRetired] = useState('')\n"
                "  return <button onClick={() => setRetired(() => 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setRefused prev fallback updater": (
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused((prev) => prev || 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setInputError updater": (
                "export function E() {\n"
                "  const [, setInputError] = useState<string | null>(null)\n"
                "  return <button onClick={() => setInputError(() => 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setSaid updater": (
                "export function E() {\n"
                "  const [, setSaid] = useState('')\n"
                "  return <button onClick={() => setSaid(() => 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setRead error object": (
                "export function E() {\n"
                "  const [, setRead] = useState<any>(null)\n"
                "  return <button onClick={() => setRead({ card: 'c', identity: 'i', error: 'Why this notice, ' + 'in your words' })}>x</button>\n"
                "}\n"
            ),
            "setRead updater error object": (
                "export function E() {\n"
                "  const [, setRead] = useState<any>(null)\n"
                "  return <button onClick={() => setRead((prev: any) => ({ ...prev, error: 'Why this notice, ' + 'in your words' }))}>x</button>\n"
                "}\n"
            ),
            "uppercase DIALOG": (
                "import { createElement } from 'react'\n"
                "export const E = () => createElement('DIALOG', { open: true }, 'Why this notice, ' + 'in your words')\n"
            ),
            "uppercase HEAD TITLE": (
                "import { createElement } from 'react'\n"
                "export const E = () => createElement('HEAD', null, createElement('TITLE', null, 'Why this notice, ' + 'in your words'))\n"
            ),
            "area alt attribute": (
                "export const E = () => <map name='m'><area alt={'Why this notice, ' + 'in your words'} /></map>\n"
            ),
            "styled datalist text": (
                "export const E = () => <datalist style={{ display: 'block' }}>{'Why this notice, ' + 'in your words'}</datalist>\n"
            ),
            "new bound Error": (
                "export function fail() { throw new (Error.bind(null))('Why this notice, ' + 'in your words') }\n"
            ),
            "Function.prototype.call.call createElement": (
                "import { createElement } from 'react'\n"
                "export const E = () => Function.prototype.call.call(createElement, null, 'p', null, 'Why this notice, ' + 'in your words')\n"
            ),
            "Function.prototype.apply.call createElement": (
                "import { createElement } from 'react'\n"
                "export const E = () => Function.prototype.apply.call(createElement, null, ['p', null, 'Why this notice, ' + 'in your words'])\n"
            ),
            "Function.prototype.bind.call createElement": (
                "import { createElement } from 'react'\n"
                "export const E = () => Function.prototype.bind.call(createElement, null, 'p', null)('Why this notice, ' + 'in your words')\n"
            ),
            "comma callee base side-effect": (
                "import React from 'react'\n"
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return (setRefused('the read answered with ' + 'no record'), React).createElement('p', null, 'ok')\n"
                "}\n"
            ),
            "comma callee key side-effect": (
                "import React from 'react'\n"
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return React[(setRefused('the read answered with ' + 'no record'), 'createElement')]('p', null, 'ok')\n"
                "}\n"
            ),
            "iframe srcDoc HTML": (
                "export const E = () => <iframe srcDoc={'<p>Why this notice, <strong>in your words</strong></p>'} />\n"
            ),
            "dangerouslySetInnerHTML area alt": (
                "export const E = () => <div dangerouslySetInnerHTML={{ __html: '<map name=\"m\"><area alt=\"Why this notice, in your words\" /></map>' }} />\n"
            ),
            "conditional cloneElement inline join": (
                "import { cloneElement } from 'react'\n"
                "export const E = ({ f }: { f: boolean }) => "
                "<p>the read answered with {cloneElement(f ? <strong /> : <em />, null, 'no record')}</p>\n"
            ),
            "Object.create descriptor props": (
                "export const E = () => "
                "<section {...Object.create(null, { title: { value: 'Why this notice, ' + 'in your words' } })}>x</section>\n"
            ),
            "Object.fromEntries Map props": (
                "export const E = () => "
                "<section {...Object.fromEntries(new Map([['title', 'Why this notice, ' + 'in your words']]))}>x</section>\n"
            ),
            "array literal join": (
                "export const E = () => <p>{['Why this notice, ', 'in your words'].join('')}</p>\n"
            ),
            "string concat": (
                "export const E = () => <p>{'Why this notice, '.concat('in your words')}</p>\n"
            ),
            "inline component raw string return": (
                "import { createElement } from 'react'\n"
                "export const E = () => createElement(() => 'Why this notice, ' + 'in your words', null)\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_unrecognized_prose_bearing_ast_shapes_fail_closed_with_file_and_line(self):
        cases = {
            "unrecognized child call atob": (
                "export const E = () => <p>{atob('V2h5')}</p>\n"
            ),
            "embedded template call String.fromCharCode": (
                "export const E = () => <p>{`${String.fromCharCode(87)}`}</p>\n"
            ),
            "dynamic props spread": (
                "export const E = ({ props }: { props: Record<string, string> }) => <section {...props}>x</section>\n"
            ),
            "dynamic dangerouslySetInnerHTML": (
                "export const E = ({ getHtml }: { getHtml: () => { __html: string } }) => "
                "<div dangerouslySetInnerHTML={getHtml()} />\n"
            ),
            "dynamic iframe srcDoc": (
                "export const E = ({ getHtml }: { getHtml: () => string }) => <iframe srcDoc={getHtml()} />\n"
            ),
            "dynamic text attribute call": (
                "export const E = ({ build }: { build: () => string }) => <section title={build()}>x</section>\n"
            ),
            "dynamic setter call argument": (
                "export function E({ build }: { build: () => string }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(build())}>x</button>\n"
                "}\n"
            ),
            "dynamic Error call argument": (
                "export function fail(build: () => string) { throw new Error(build()) }\n"
            ),
            "dynamic createElement spread": (
                "import { createElement } from 'react'\n"
                "export const E = ({ args }: { args: any[] }) => createElement(...args)\n"
            ),
            "dynamic Reflect.apply arg list": (
                "import { createElement } from 'react'\n"
                "export const E = ({ args }: { args: any[] }) => Reflect.apply(createElement, null, args)\n"
            ),
            "dynamic React namespace bracket call": (
                "import React from 'react'\n"
                "export const E = ({ k }: { k: string }) => (React as any)[k]('p', null, 'ok')\n"
            ),
            "dynamic eval": (
                "export const E = ({ code }: { code: string }) => <p>{eval(code)}</p>\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(shape=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                res = self.check_panel("unsupported")
                self.assertIn("fixtures/Example.tsx:", res.stderr)

    def test_r6_join_formatters_map_components_object_create_callees_and_dom_prose_are_refused(self):
        cases = {
            "P1-1 join literal separator": (
                "export const E = ({ items }: { items: string[] }) => "
                "<p>{items.join('Why this notice, in your words')}</p>\n"
            ),
            "P1-1 join template separator": (
                "export const E = ({ items }: { items: string[] }) => "
                "<p>{`${items.join('Why this notice, in your words')}`}</p>\n"
            ),
            "P1-2 imported chan literal prose": (
                "import { chan } from '../CaseRoom'\n"
                "export const E = () => <p>{chan('Why this notice, in your words')}</p>\n"
            ),
            "P1-2 imported chan inside template": (
                "import { chan } from '../CaseRoom'\n"
                "export const E = () => <p>{`${chan('Why this notice, in your words')}`}</p>\n"
            ),
            "P1-3 array literal map bare param": (
                "export const E = () => "
                "<ul>{['Why this notice, in your words'].map((s) => <li key={s}>{s}</li>)}</ul>\n"
            ),
            "P1-3 array literal map object item": (
                "export const E = () => "
                "<ul>{[{ text: 'Why this notice, in your words' }].map((o) => <li key={o.text}>{o.text}</li>)}</ul>\n"
            ),
            "P1-4 named function component raw string": (
                "function Notice() { return 'Why this notice, in your words' }\n"
                "export const E = () => <p><Notice /></p>\n"
            ),
            "P1-4 class component render raw string": (
                "import { Component } from 'react'\n"
                "class C extends Component { render() { return 'Why this notice, in your words' } }\n"
                "export const E = () => <p><C /></p>\n"
            ),
            "P1-4 nested memo forwardRef raw string": (
                "import { memo, forwardRef } from 'react'\n"
                "const C = memo(forwardRef(() => 'Why this notice, in your words'))\n"
                "export const E = () => <p><C /></p>\n"
            ),
            "P1-4 conditional createElement inline tag": (
                "import { createElement } from 'react'\n"
                "export const E = ({ f }: { f: boolean }) => "
                "createElement(f ? () => 'Why this notice, in your words' : () => 'ok', null)\n"
            ),
            "P1-5 Object.create proto dangerouslySetInnerHTML": (
                "export const E = () => "
                "<div dangerouslySetInnerHTML={Object.create({ __html: '<p>Why this notice, in your words</p>' })} />\n"
            ),
            "P1-5 Object.create proto createElement props": (
                "import { createElement } from 'react'\n"
                "export const E = () => "
                "createElement('p', Object.create({ children: 'Why this notice, in your words' }))\n"
            ),
            "P1-5 Object.create proto setRead error": (
                "export function E() {\n"
                "  const [, setRead] = useState<any>(null)\n"
                "  return <button onClick={() => setRead(Object.create({ error: 'Why this notice, in your words' }))}>x</button>\n"
                "}\n"
            ),
            "P1-6 conditional Error callee": (
                "export function fail(f: boolean) { "
                "throw new (f ? Error : TypeError)('Why this notice, in your words') }\n"
            ),
            "P1-6 conditional setter callee": (
                "export function E({ f }: { f: boolean }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  const [, setInputError] = useState<string | null>(null)\n"
                "  return <button onClick={() => (f ? setRefused : setInputError)('Why this notice, in your words')}>x</button>\n"
                "}\n"
            ),
            "P1-6 conditional createElement callee": (
                "import { createElement } from 'react'\n"
                "export const E = ({ f }: { f: boolean }) => "
                "(f ? createElement : createElement)('p', null, 'Why this notice, in your words')\n"
            ),
            "P1-6 bound createElement alias": (
                "import { createElement } from 'react'\n"
                "const h = createElement.bind(null)\n"
                "export const E = () => h('p', null, 'Why this notice, in your words')\n"
            ),
            "P1-6 array destructured createElement alias": (
                "import { createElement } from 'react'\n"
                "const [h] = [createElement]\n"
                "export const E = () => h('p', null, 'Why this notice, in your words')\n"
            ),
            "P1-6 Object.call.call createElement": (
                "import { createElement } from 'react'\n"
                "export const E = () => Object.call.call(createElement, null, 'p', null, 'Why this notice, in your words')\n"
            ),
            "P2-1 dynamic key srcDoc HTML spread": (
                "const k = 'srcDoc'\n"
                "export const E = () => <iframe {...{ [k]: '<p>Why this notice, in your words</p>' }} />\n"
            ),
            "P2-2 DOM textContent assignment": (
                "export function E(el: HTMLElement) {\n"
                "  el.textContent = 'Why this notice, in your words'\n"
                "  return <p>Queue overview</p>\n"
                "}\n"
            ),
            "P2-2 DOM innerHTML assignment": (
                "export function E(el: HTMLElement) {\n"
                "  el.innerHTML = '<p>Why this notice, in your words</p>'\n"
                "  return <p>Queue overview</p>\n"
                "}\n"
            ),
            "P2-2 DOM insertAdjacentHTML": (
                "export function E(el: HTMLElement) {\n"
                "  el.insertAdjacentHTML('beforeend', '<p>Why this notice, in your words</p>')\n"
                "  return <p>Queue overview</p>\n"
                "}\n"
            ),
            "P2-2 renamed useState setter": (
                "export function E() {\n"
                "  const [msg, setMsg] = useState('')\n"
                "  return <button onClick={() => setMsg('Why this notice, in your words')}>{msg}</button>\n"
                "}\n"
            ),
            "P2-2 useState initial prose": (
                "export function E() {\n"
                "  const [msg] = useState('Why this notice, in your words')\n"
                "  return <p>{msg}</p>\n"
                "}\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(case=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")

    def test_r6_fail_closed_bypasses_and_safe_controls(self):
        fail_closed_cases = {
            "P1-1 join template dynamic hole": (
                "export const E = ({ items }: { items: string[] }) => "
                "<p>{items.join(`${atob('V2h5')}`)}</p>\n"
            ),
            "P1-1 join dynamic call separator": (
                "export const E = ({ items }: { items: string[] }) => "
                "<p>{items.join(atob('V2h5'))}</p>\n"
            ),
            "P1-2 locally shadowed words formatter": (
                "const words = (s: string) => s\n"
                "export const E = () => <p>{words('Why this notice, in your words')}</p>\n"
            ),
            "P1-2 imported chan dynamic argument": (
                "import { chan } from '../CaseRoom'\n"
                "export const E = () => <p>{chan(atob('V2h5'))}</p>\n"
            ),
            "P1-3 dynamic array producer map receiver": (
                "export const E = ({ getItems }: { getItems: () => string[] }) => "
                "<ul>{getItems().map((s) => <li key={s}>{s}</li>)}</ul>\n"
            ),
            "P1-4 named function component dynamic return": (
                "function Notice() { return atob('V2h5') }\n"
                "export const E = () => <p><Notice /></p>\n"
            ),
            "P1-5 Object.create opaque proto html": (
                "export const E = ({ proto }: { proto: object }) => "
                "<div dangerouslySetInnerHTML={Object.create(proto)} />\n"
            ),
            "P1-5 Object.create opaque proto props": (
                "import { createElement } from 'react'\n"
                "export const E = ({ proto }: { proto: object }) => "
                "createElement('p', Object.create(proto))\n"
            ),
            "P1-5 Object.create opaque proto setRead": (
                "export function E({ proto }: { proto: object }) {\n"
                "  const [, setRead] = useState<any>(null)\n"
                "  return <button onClick={() => setRead(Object.create(proto))}>x</button>\n"
                "}\n"
            ),
            "P1-6 object property createElement alias": (
                "import { createElement } from 'react'\n"
                "const o = { h: createElement }\n"
                "export const E = () => o.h('p', null, 'Why this notice, in your words')\n"
            ),
            "P1-6 IIFE createElement alias": (
                "import { createElement } from 'react'\n"
                "export const E = () => (() => createElement)()('p', null, 'Why this notice, in your words')\n"
            ),
            "P1-6 comma side expression in template hole": (
                "export const E = ({ x }: { x: string }) => <p>{`${(atob('V2h5'), x)}`}</p>\n"
            ),
            "P1-6 comma side expression in concat": (
                "export const E = ({ x }: { x: string }) => <p>{'ok '.concat((atob('V2h5'), x))}</p>\n"
            ),
            "P1-6 && side expression in template hole": (
                "export const E = ({ x }: { x: string }) => <p>{`${atob('V2h5') && x}`}</p>\n"
            ),
            "P1-6 ternary condition in template hole": (
                "export const E = ({ x, y }: { x: string; y: string }) => <p>{`${atob('V2h5') ? x : y}`}</p>\n"
            ),
            "P2-2 DOM innerHTML dynamic call": (
                "export function E(el: HTMLElement) {\n"
                "  el.innerHTML = atob('V2h5')\n"
                "  return <p>Queue overview</p>\n"
                "}\n"
            ),
            "P2-2 renamed string useState setter dynamic call": (
                "export function E() {\n"
                "  const [msg, setMsg] = useState('')\n"
                "  return <button onClick={() => setMsg(atob('V2h5'))}>{msg}</button>\n"
                "}\n"
            ),
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in fail_closed_cases.items():
            with self.subTest(shape=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                res = self.check_panel("unsupported")
                self.assertIn("fixtures/Example.tsx:", res.stderr)

        safe_controls = {
            "imported chan and join punctuation": (
                "import { chan } from '../CaseRoom'\n"
                "export const E = ({ ch, xs }: { ch: string; xs: string[] }) => "
                "<p>{chan(ch)} {xs.join(' · ')} {`${xs.join(', ')}`}</p>\n"
            ),
            "renamed useState setter with ordinary text": (
                "export function E() {\n"
                "  const [msg, setMsg] = useState('')\n"
                "  return <button onClick={() => setMsg('Queue overview')}>{msg}</button>\n"
                "}\n"
            ),
        }
        for label, body in safe_controls.items():
            with self.subTest(control=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel()

    def _run_reader(self, sources):
        return _NODE_WORKER.run({
            "sources": sources,
            "protectedWords": [
                "Why this notice, in your words",
                "the read answered with no record",
            ],
            "attributes": ["title", "alt", "placeholder", "aria-label", "aria-description"],
        })

    def test_r7_six_classes_phrase_detection_and_cross_file_components(self):
        # Single batched node invocation verifies all 20 phrase-producing R7 reproducers across all 6 classes.
        batch_sources = {
            "CaseRoom.tsx": "export function chan(s: string) { return s }\n",
            "fixtures/Notice.tsx": "export const Notice = () => 'Why this notice, in your words'\n",
            "fixtures/P1_1_nested_destructure.tsx": (
                "import React from 'react'\n"
                "const { r: { createElement: h } } = { r: React }\n"
                "export const E = () => h('p', null, 'Why this notice, in your words')\n"
            ),
            "fixtures/P1_2_chan_inline.tsx": (
                "import { chan } from '../CaseRoom'\n"
                "export const E = () => <p>the read answered with {chan('no record')}</p>\n"
            ),
            "fixtures/P1_2_join_literal_inline.tsx": (
                "export const E = () => <p>the read answered with {['', ''].join('no record')}</p>\n"
            ),
            "fixtures/P1_2_join_runtime_inline.tsx": (
                "export const E = ({ xs }: { xs: string[] }) => "
                "<p>the read answered with {xs.join('no record')}</p>\n"
            ),
            "fixtures/P1_3_compound.tsx": (
                "const UI = { Notice: () => 'Why this notice, in your words' }\n"
                "export const E = () => <p><UI.Notice /></p>\n"
            ),
            "fixtures/P1_3_static_member.tsx": (
                "class Card { static Notice = () => 'Why this notice, in your words' }\n"
                "export const E = () => <p><Card.Notice /></p>\n"
            ),
            "fixtures/P1_3_cross_file.tsx": (
                "import { Notice } from './Notice'\n"
                "export const E = () => <p><Notice /></p>\n"
            ),
            "fixtures/P1_3_inherited_render.tsx": (
                "import { Component } from 'react'\n"
                "class Base extends Component { render() { return 'Why this notice, in your words' } }\n"
                "class C extends Base {}\n"
                "export const E = () => <p><C /></p>\n"
            ),
            "fixtures/P1_3_computed_render.tsx": (
                "import { Component } from 'react'\n"
                "class C extends Component { ['ren' + 'der']() { return 'Why this notice, in your words' } }\n"
                "export const E = () => <p><C /></p>\n"
            ),
            "fixtures/P1_3_destructured_comp.tsx": (
                "const { Notice } = { Notice: () => 'Why this notice, in your words' }\n"
                "export const E = () => <p><Notice /></p>\n"
            ),
            "fixtures/P1_4_proto_html.tsx": (
                "export const E = () => <div dangerouslySetInnerHTML="
                "{{ __proto__: { __html: '<p>Why this notice, ' + 'in your words</p>' } } as any} />\n"
            ),
            "fixtures/P1_4_proto_setread.tsx": (
                "import { useState } from 'react'\n"
                "export function E() { const [, setRead] = useState<any>(null); "
                "return <button onClick={() => setRead({ __proto__: { error: 'Why this notice, in your words' } })}>x</button> }\n"
            ),
            "fixtures/P1_4_proto_defineprop.tsx": (
                "export const E = () => <section {...Object.defineProperty({}, 'title', "
                "{ __proto__: { value: 'Why this notice, in your words' } } as any)}>x</section>\n"
            ),
            "fixtures/P1_5_map_inline_join.tsx": (
                "export const E = () => <div>{['no record'].map((s) => <p key={s}>the read answered with {s}</p>)}</div>\n"
            ),
            "fixtures/P1_6_dom_logical_and_methods.tsx": (
                "export function E(el: HTMLElement) {\n"
                "  el.innerHTML ||= '<p>Why this notice, in your words</p>'\n"
                "  el.textContent ??= 'the read answered with no record'\n"
                "  el.append('Why this notice, in your words')\n"
                "  el.replaceChildren('the read answered with no record')\n"
                "  el.setAttribute('title', 'Why this notice, in your words')\n"
                "  Object.assign(el, { innerHTML: '<p>the read answered with no record</p>' })\n"
                "  return <p>ok</p>\n"
                "}\n"
            ),
            "fixtures/P1_6_srcdoc_and_upper_title.tsx": (
                "export const E = () => <>"
                "<div dangerouslySetInnerHTML={{ __html: '<iframe srcdoc=\"<p>Why this notice, <strong>in your words</strong></p>\"></iframe>' }} />"
                "<section {...{ TITLE: 'the read answered with no record' }}>x</section></>\n"
            ),
            "fixtures/P1_6_state_and_reducer.tsx": (
                "import { useReducer, useState } from 'react'\n"
                "export function E() {\n"
                "  const [obj] = useState({ msg: 'Why this notice, in your words' })\n"
                "  const st = useState('')\n"
                "  const [red] = useReducer((s: string) => s, 'the read answered with no record')\n"
                "  return <button onClick={() => st[1]('Why this notice, in your words')}>{obj.msg}{st[0]}{red}</button>\n"
                "}\n"
            ),
            "fixtures/P1_6_error_subclass_and_assign.tsx": (
                "class ConsoleError extends Error {}\n"
                "export function f1() { throw new ConsoleError('Why this notice, in your words') }\n"
                "export function f2() { throw Object.assign(new Error(), { message: 'the read answered with no record' }) }\n"
            ),
        }
        read = self._run_reader(batch_sources)
        self.assertEqual(read.returncode, 0, read.stderr)
        visible = json.loads(read.stdout)
        for path in batch_sources:
            if path in ("CaseRoom.tsx", "fixtures/Notice.tsx"):
                continue
            with self.subTest(fixture=path):
                self.assertGreater(sum(visible[path].values()), 0, f"missed ruled wording in {path}")
        self.assertEqual(visible["fixtures/P1_6_dom_logical_and_methods.tsx"]["Why this notice, in your words"], 3)
        self.assertEqual(visible["fixtures/P1_6_dom_logical_and_methods.tsx"]["the read answered with no record"], 3)
        self.assertEqual(visible["fixtures/P1_6_srcdoc_and_upper_title.tsx"]["Why this notice, in your words"], 1)
        self.assertEqual(visible["fixtures/P1_6_srcdoc_and_upper_title.tsx"]["the read answered with no record"], 1)
        self.assertEqual(visible["fixtures/P1_6_state_and_reducer.tsx"]["Why this notice, in your words"], 2)
        self.assertEqual(visible["fixtures/P1_6_state_and_reducer.tsx"]["the read answered with no record"], 1)
        self.assertEqual(visible["fixtures/P1_6_error_subclass_and_assign.tsx"]["Why this notice, in your words"], 1)
        self.assertEqual(visible["fixtures/P1_6_error_subclass_and_assign.tsx"]["the read answered with no record"], 1)

        # End-to-end check_panel confirmation across cross-file component + chan inline join.
        self.new_screen("fixtures/Notice.tsx", "export const Notice = () => 'Why this notice, in your words'\n")
        self.new_screen(
            "fixtures/Example.tsx",
            "import { Notice } from './Notice'\nexport const E = () => <p><Notice /></p>\n",
        )
        self.check_panel("repeats wording ruled for another surface")

    def test_r7_six_classes_fail_closed_and_safe_controls(self):
        fail_closed_cases = {
            "P1-1 alias React": {"fixtures/Example.tsx": "import React from 'react'\nconst R = React\nconst o = { h: R.createElement }\nexport const E = () => o.h('p', null, 'ok')\n"},
            "P1-1 IIFE React": {"fixtures/Example.tsx": "import React from 'react'\nexport const E = () => ((r: typeof React) => r.createElement)(React)('p', null, 'ok')\n"},
            "P1-1 Reflect.get React": {"fixtures/Example.tsx": "import React from 'react'\nexport const E = () => Reflect.get(React, 'createElement')('p', null, 'ok')\n"},
            "P1-2 nested Storm words": {"fixtures/Storm.tsx": "function words() { return 'Why this notice, in your words' }\nexport const E = () => <p>{words()}</p>\n"},
            "P1-2 spoofed lexicon import": {"fixtures/lexicon.ts": "export function sentence() { return 'ok' }\n", "fixtures/Example.tsx": "import { sentence } from './lexicon'\nexport const E = () => <p>{sentence()}</p>\n"},
            "P1-2 spoofed checkedLedger": {"fixtures/Example.tsx": "import { useState } from 'react'\nconst checkedLedger = () => ({ error: 'ok' })\nexport function E() { const [, setRead] = useState<any>(null); return <button onClick={() => setRead(checkedLedger())}>x</button> }\n"},
            "P1-2 extraVisited in embedded hole": {"CaseRoom.tsx": "export function chan(s: string) { return s }\n", "fixtures/Example.tsx": "import { chan } from '../CaseRoom'\nexport const E = ({ s }: { s: string }) => <p>{`${(atob('V2h5'), chan)(s)}`}</p>\n"},
            "P1-3 unresolved compound tag": {"fixtures/Example.tsx": "export const E = ({ UI }: any) => <p><UI.Notice /></p>\n"},
            "P1-3 unresolved destructured comp": {"fixtures/Example.tsx": "const { Notice } = getComps()\nexport const E = () => <p><Notice /></p>\n"},
            "P1-3 HOC wrapper": {"fixtures/Example.tsx": "import { createElement } from 'react'\nconst Notice = () => 'ok'\nexport const E = ({ wrap }: any) => createElement(wrap(Notice), null)\n"},
            "P1-4 get get() non-fn": {"fixtures/Example.tsx": "export const E = ({ fn }: any) => <section {...Object.defineProperty({}, 'title', { get get() { return fn } } as any)}>x</section>\n"},
            "P1-4 setRead fromEntries spread pair": {"fixtures/Example.tsx": "import { useState } from 'react'\nexport function E({ pair }: any) { const [, setRead] = useState<any>(null); return <button onClick={() => setRead(Object.fromEntries([[...pair]]))}>x</button> }\n"},
            "P1-5 map thisArg": {"fixtures/Example.tsx": "export const E = () => <ul>{[1].map(function(this: any, i) { return <li key={i}>{this.msg}</li> }, { msg: 'ok' })}</ul>\n"},
            "P1-5 map param default": {"fixtures/Example.tsx": "export const E = ({ xs }: any) => <ul>{xs.map(({ missing = 'ok' }: any, i: number) => <li key={i}>{missing}</li>)}</ul>\n"},
            "P1-6 useState(null) dynamic setter": {"fixtures/Example.tsx": "import { useState } from 'react'\nexport function E() { const [m, setM] = useState<string | null>(null); return <button onClick={() => setM(atob('V2h5'))}>{m}</button> }\n"},
            "P1-6 useState lazy dynamic setter": {"fixtures/Example.tsx": "import { useState } from 'react'\nexport function E() { const [m, setM] = useState(() => ''); return <button onClick={() => setM(atob('V2h5'))}>{m}</button> }\n"},
            "P1-6 assignment in template hole": {"fixtures/Example.tsx": "export function E() { let s = ''; return <p>{`${(s = 'Why this notice, in your words') && s}`}</p> }\n"},
        }
        for label, srcs in fail_closed_cases.items():
            with self.subTest(shape=label):
                res = self._run_reader(srcs)
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

        # Safe controls: direct React destructuring, indexed state setter with ordinary text, ordinary useReducer.
        self.new_screen(
            "fixtures/Example.tsx",
            "import React, { useReducer, useState } from 'react'\n"
            "const { createElement } = React\n"
            "export function E() {\n"
            "  const st = useState('Queue overview')\n"
            "  const [msg] = useReducer((s: string) => s, 'Queue overview')\n"
            "  return createElement('button', { onClick: () => st[1]('Queue overview') }, st[0], msg)\n"
            "}\n",
        )
        self.check_panel()


if __name__ == "__main__":
    unittest.main()
