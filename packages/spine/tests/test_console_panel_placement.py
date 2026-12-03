"""Fictional screen census and panel placement cases from the #575 review."""
import atexit
import importlib.util
import io
import json
import os
from pathlib import Path
import select
import shutil
import subprocess
import sys
import tempfile
import threading
import time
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
        self._proc: subprocess.Popen[bytes] | None = None
        self._rx_buf = bytearray()

    def _start(self) -> subprocess.Popen[bytes]:
        child_env = {k: v for k, v in os.environ.items() if k != "CONSOLE_PANEL_MAX_BRANCHES"}
        proc = subprocess.Popen(
            ["node", str(self._parser_path), "--stream"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
            env=child_env,
        )
        self._proc = proc
        self._rx_buf.clear()
        return proc

    def _ensure(self) -> subprocess.Popen[bytes]:
        if self._proc is None or self._proc.poll() is not None:
            if self._proc is not None:
                self._close_streams(self._proc)
                self._proc = None
            return self._start()
        return self._proc

    @staticmethod
    def _close_streams(proc: subprocess.Popen[bytes]) -> None:
        for stream in (proc.stdin, proc.stdout, proc.stderr):
            if stream is not None and not stream.closed:
                try:
                    stream.close()
                except OSError:
                    pass

    def close(self) -> None:
        with self._lock:
            proc = self._proc
            self._proc = None
            self._rx_buf.clear()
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
            self._close_streams(proc)

    def run(
        self,
        payload: dict,
        *,
        max_branches: str | None = None,
        timeout: float = 30.0,
    ) -> subprocess.CompletedProcess[str]:
        req = dict(payload)
        if max_branches is not None:
            req["maxBranches"] = max_branches
        wire = (json.dumps(req) + "\n").encode("utf-8")
        cmd = ["node", str(self._parser_path), "--stream"]
        with self._lock:
            last_err = ""
            for attempt in range(2):
                proc = self._ensure()
                assert proc.stdin is not None and proc.stdout is not None
                timed_out = False
                line = ""
                try:
                    view = memoryview(wire)
                    while view:
                        written = proc.stdin.write(view)
                        if not written:
                            raise BrokenPipeError("console_panel_text.cjs stream stdin returned 0 bytes")
                        view = view[written:]
                    proc.stdin.flush()
                    deadline = time.monotonic() + timeout
                    fd = proc.stdout.fileno()
                    while True:
                        nl = self._rx_buf.find(b"\n")
                        if nl != -1:
                            raw_line = bytes(self._rx_buf[:nl])
                            del self._rx_buf[: nl + 1]
                            line = raw_line.decode("utf-8")
                            break
                        remaining = deadline - time.monotonic()
                        if remaining <= 0:
                            timed_out = True
                            last_err = f"console_panel_text.cjs stream worker timed out after {timeout:.1f}s"
                            line = ""
                            break
                        ready, _, _ = select.select([fd], [], [], remaining)
                        if not ready:
                            timed_out = True
                            last_err = f"console_panel_text.cjs stream worker timed out after {timeout:.1f}s"
                            line = ""
                            break
                        chunk = os.read(fd, 65536)
                        if not chunk:
                            line = ""
                            break
                        self._rx_buf.extend(chunk)
                except (BrokenPipeError, OSError, ValueError) as exc:
                    last_err = str(exc)
                    line = ""
                if line:
                    resp = json.loads(line)
                    if resp.get("ok"):
                        return subprocess.CompletedProcess(
                            cmd, 0, json.dumps(resp["result"], ensure_ascii=False, separators=(",", ":")) + "\n", ""
                        )
                    return subprocess.CompletedProcess(cmd, 1, "", str(resp.get("error", "")))
                # Worker exited unexpectedly or timed out; capture stderr, close pipes, and restart once cleanly.
                stderr_text = ""
                if timed_out:
                    proc.kill()
                if not timed_out and proc.stderr is not None and not proc.stderr.closed:
                    try:
                        stderr_text = proc.stderr.read().decode("utf-8", errors="replace")
                    except OSError:
                        pass
                last_err = stderr_text or last_err or "console_panel_text.cjs stream worker exited unexpectedly"
                try:
                    proc.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=1)
                self._close_streams(proc)
                self._proc = None
                self._rx_buf.clear()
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
_ROUTINE_DOCKET_CACHE: dict[tuple[str, str], tuple[bool, str]] = {}
_PURE_CACHE_MAX = 1024


def _bounded_cache_put(cache: dict, key, value) -> None:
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
        self._tree = None

    @property
    def tree(self) -> Path:
        if self._tree is None:
            temporary = tempfile.TemporaryDirectory()
            self.addCleanup(temporary.cleanup)
            tree = Path(temporary.name)
            shutil.copytree(ROOT / CONSOLE, tree / CONSOLE)
            (tree / PANEL.parent).mkdir(parents=True)
            shutil.copyfile(ROOT / PANEL, tree / PANEL)
            shutil.copyfile(ROOT / PARSER, tree / PARSER)
            (tree / "web/node_modules").symlink_to(ROOT / "web/node_modules", target_is_directory=True)
            for path in (CENSUS, DESIGN / "DESIGN.md",
                         DESIGN / "variants/LOCK-CANDIDATE-the-quiet-cockpit.html"):
                (tree / path.parent).mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, tree / path)
            self._tree = tree
        return self._tree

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
            orig_routine_docket_view = mod.routine_docket_view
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
                orig_routine_docket_view,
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

            def _cached_routine_docket_view(name: str, text: str) -> str:
                key = (name, text)
                cached = _ROUTINE_DOCKET_CACHE.get(key)
                if cached is None:
                    try:
                        out = orig_routine_docket_view(name, text)
                        cached = (True, out)
                    except AssertionError as exc:
                        cached = (False, str(exc))
                    _bounded_cache_put(_ROUTINE_DOCKET_CACHE, key, cached)
                ok, val = cached
                if not ok:
                    raise AssertionError(val)
                return val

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
                mod.routine_docket_view = _cached_routine_docket_view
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
                    mod.routine_docket_view,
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
                "import { useState } from 'react'\n"
                "export function Example({ x }: { x: boolean }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(x ? 'the read answered with no record' : null)}>Retry</button>\n}\n"
            ),
            "setRefused &&": (
                "import { useState } from 'react'\n"
                "export function Example({ show }: { show: boolean }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(show && 'Why this notice, in your words')}>Ask</button>\n}\n"
            ),
            "setRefused template ternary": (
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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
        }
        screen = self.tree / CONSOLE / "fixtures/Example.tsx"
        for label, body in cases.items():
            with self.subTest(prop=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("repeats wording ruled for another surface")
        with self.subTest(prop="dynamic computed key"):
            self.new_screen(
                "fixtures/Example.tsx",
                "export const E = ({ k }: { k: string }) => "
                "<section {...{ [k]: 'Why this notice, in your words' }}>x</section>\n",
                dated=False,
            )
            self.check_panel("repeats wording ruled for another surface")

    def test_none_display_props_hoisted_title_errors_indirect_calls_and_wrappers_are_refused(self):
        cases = {
            "datalist ref handler": (
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused.call(null, 'Why this notice, in your words')}>Retry</button>\n}\n"
            ),
            "setRefused.apply": (
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused.apply(null, ['Why this notice, in your words'])}>Retry</button>\n}\n"
            ),
            "indirect comma setRefused": (
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => (0, setRefused)('Why this notice, in your words')}>Retry</button>\n}\n"
            ),
            "setSaid": (
                "import { useState } from 'react'\n"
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
                "import { createElement, useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setRefusal] = useState('')\n"
                "  return <button onClick={() => setRefusal('the read answered with no record')}>Retry</button>\n"
                "}\n"
            ),
            "setRetired": (
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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

        # Invalid HTML tag names passed to React.createElement must not crash jsdom;
        # non-React builder.createElement is refused as a DOM creation member access.
        self.new_screen(
            "fixtures/Example.tsx",
            "import React from 'react'\n"
            "export const E = () => React.createElement('not a valid html tag!', null, 'Queue overview')\n",
            dated=False,
        )
        self.check_panel()
        self.new_screen(
            "fixtures/Example.tsx",
            "export const E = (builder: any) => builder.createElement('not a valid html tag!', null, 'Queue overview')\n",
            dated=False,
        )
        self.check_panel("DOM mutation/creation member access")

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

        # Dynamic computed property handler fails closed loudly (R20).
        with self.subTest(case="dynamic key handler"):
            self.new_screen(
                "fixtures/Example.tsx",
                "import { useState } from 'react'\n"
                "export function E({ k }: { k: string }) {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <section {...{ [k]: () => setRefused('the read answered with ' + 'no record') }}>x</section>\n"
                "}\n",
                dated=False,
            )
            self.check_panel("unsupported dynamic computed property/method/accessor definition")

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
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused(() => 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setRefusal updater": (
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setRefusal] = useState('')\n"
                "  return <button onClick={() => setRefusal(() => 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setRetired updater": (
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setRetired] = useState('')\n"
                "  return <button onClick={() => setRetired(() => 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setRefused prev fallback updater": (
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return <button onClick={() => setRefused((prev) => prev || 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setInputError updater": (
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setInputError] = useState<string | null>(null)\n"
                "  return <button onClick={() => setInputError(() => 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setSaid updater": (
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setSaid] = useState('')\n"
                "  return <button onClick={() => setSaid(() => 'Why this notice, ' + 'in your words')}>x</button>\n"
                "}\n"
            ),
            "setRead error object": (
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setRead] = useState<any>(null)\n"
                "  return <button onClick={() => setRead({ card: 'c', identity: 'i', error: 'Why this notice, ' + 'in your words' })}>x</button>\n"
                "}\n"
            ),
            "setRead updater error object": (
                "import { useState } from 'react'\n"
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
                "import React, { useState } from 'react'\n"
                "export function E() {\n"
                "  const [, setRefused] = useState<string | null>(null)\n"
                "  return (setRefused('the read answered with ' + 'no record'), React).createElement('p', null, 'ok')\n"
                "}\n"
            ),
            "comma callee key side-effect": (
                "import React, { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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
            "P2-1 dynamic key srcDoc HTML spread": (
                "const k = 'srcDoc'\n"
                "export const E = () => <iframe {...{ [k]: '<p>Why this notice, in your words</p>' }} />\n"
            ),
            "P2-2 renamed useState setter": (
                "import { useState } from 'react'\n"
                "export function E() {\n"
                "  const [msg, setMsg] = useState('')\n"
                "  return <button onClick={() => setMsg('Why this notice, in your words')}>{msg}</button>\n"
                "}\n"
            ),
            "P2-2 useState initial prose": (
                "import { useState } from 'react'\n"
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

        dom_refused_cases = {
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
        }
        for label, body in dom_refused_cases.items():
            with self.subTest(dom_refused=label):
                self.new_screen("fixtures/Example.tsx", body, dated=not screen.exists())
                self.check_panel("unsupported")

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
                "import { useState } from 'react'\n"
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
            "P1-6 Object.call.call createElement": (
                "import { createElement } from 'react'\n"
                "export const E = () => Object.call.call(createElement, null, 'p', null, 'Why this notice, in your words')\n"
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
                "import { useState } from 'react'\n"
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
                "import { useState } from 'react'\n"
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
        for label, body in (
            ("setAttribute title", "export function E(el: HTMLElement) { el.setAttribute('title', 'Why this notice, in your words'); return <p>ok</p> }\n"),
            ("innerHTML", "export function E(el: HTMLElement) { el.innerHTML = '<p>Why this notice, in your words</p>'; return <p>ok</p> }\n"),
            ("textContent", "export function E(el: HTMLElement) { el.textContent = 'the read answered with no record'; return <p>ok</p> }\n"),
            ("append", "export function E(el: HTMLElement) { el.append('Why this notice, in your words'); return <p>ok</p> }\n"),
            ("replaceChildren", "export function E(el: HTMLElement) { el.replaceChildren('the read answered with no record'); return <p>ok</p> }\n"),
            ("Object.assign innerHTML", "export function E(el: HTMLElement) { Object.assign(el, { innerHTML: '<p>the read answered with no record</p>' }); return <p>ok</p> }\n"),
        ):
            with self.subTest(dom_sink_refused=label):
                r = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(r.returncode, 0, f"{label} unexpectedly passed: {r.stdout}")
                self.assertIn("unsupported", r.stderr)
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

    def _run_reader_cli(self, sources, *, max_branches=None):
        payload = {
            "sources": sources,
            "protectedWords": [
                "Why this notice, in your words",
                "the read answered with no record",
            ],
            "attributes": ["title", "alt", "placeholder", "aria-label", "aria-description"],
        }
        if max_branches is not None:
            payload["maxBranches"] = max_branches
        return subprocess.run(
            ["node", str(ROOT / PARSER)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_r9_all_twelve_classes_caught_in_stream_and_cli(self):
        # Phrase-detecting cases across the 12 Round-8 P1 classes (verified in BOTH --stream and CLI).
        phrase_batch = {
            "fixtures/C2_map_spread_literal.tsx": (
                "export const E = () => <div>{[{ ...{ msg: 'Why this notice, in your words' } }]"
                ".map((x) => <p key={x.msg}>{x.msg}</p>)}</div>\n"
            ),
            "fixtures/C3_useReducer_alias.tsx": (
                "import { useReducer as reducer } from 'react'\n"
                "export function E() { const [m] = reducer((s: string) => s, 'Why this notice, in your words'); "
                "return <p>{m}</p> }\n"
            ),
            "fixtures/C4_exported_string_comp.tsx": (
                "export const Notice = () => 'Why this notice, in your words'\n"
            ),
            "fixtures/C4_let_reassigned_tag.tsx": (
                "let Tag: any = () => <p>ok</p>\n"
                "Tag = () => 'Why this notice, in your words'\n"
                "export const E = () => <Tag />\n"
            ),
            "fixtures/C4_obj_assign_compound.tsx": (
                "const UI: any = { Notice: () => <p>ok</p> }\n"
                "Object.assign(UI, { Notice: () => 'Why this notice, in your words' })\n"
                "export const E = () => <UI.Notice />\n"
            ),
            "fixtures/C4_DestructuredSrc.tsx": (
                "export const { Notice } = { Notice: () => 'Why this notice, in your words' }\n"
            ),
            "fixtures/C4_destructured_cross_file.tsx": (
                "import { Notice } from './C4_DestructuredSrc'\n"
                "export const E = () => <Notice />\n"
            ),
            "fixtures/C6_err_subclass_field.tsx": (
                "class MyErr extends Error { message = 'Why this notice, in your words' }\n"
                "export function f() { throw new MyErr() }\n"
            ),
            "fixtures/C6_ErrBase.ts": "export class CrossErr extends Error {}\n",
            "fixtures/C6_err_subclass_cross_file.tsx": (
                "import { CrossErr } from './C6_ErrBase'\n"
                "export function f() { throw new CrossErr('Why this notice, in your words') }\n"
            ),
            "fixtures/C7_createContext_default.tsx": (
                "import { createContext } from 'react'\n"
                "const Ctx = createContext('Why this notice, in your words')\n"
                "export const E = () => <p>ok</p>\n"
            ),
            "fixtures/C7_provider_literal.tsx": (
                "import { createContext } from 'react'\n"
                "const Ctx = createContext('')\n"
                "export const E = () => <Ctx.Provider value='Why this notice, in your words'><p>ok</p></Ctx.Provider>\n"
            ),
            "fixtures/C7_react19_ctx_direct.tsx": (
                "import { createContext } from 'react'\n"
                "const Ctx = createContext('')\n"
                "export const E = () => <Ctx value='Why this notice, in your words'><p>ok</p></Ctx>\n"
            ),
            "fixtures/C8_useSyncExternalStore.tsx": (
                "import { useSyncExternalStore } from 'react'\n"
                "export function E(sub: any) { const m = useSyncExternalStore(sub, () => 'Why this notice, in your words'); "
                "return <p>{m}</p> }\n"
            ),
            "fixtures/C8_useRef_str.tsx": (
                "import { useRef } from 'react'\n"
                "export function E() { const r = useRef('Why this notice, in your words'); return <p>{r.current}</p> }\n"
            ),
            "fixtures/C11_export_default_arrow.tsx": (
                "export default () => 'Why this notice, in your words'\n"
            ),
            "fixtures/C12_textarea_value.tsx": (
                "export const E = () => <textarea value='Why this notice, in your words' readOnly />\n"
            ),
        }
        for label, body in (
            ("C6_nodeValue", "export function E(n: Node) { n.nodeValue = 'Why this notice, in your words'; return <p>ok</p> }\n"),
            ("C12_outerText", "export function E(el: HTMLElement) { el.outerText = 'Why this notice, in your words'; return <p>ok</p> }\n"),
        ):
            with self.subTest(r9_dom_refused=label):
                r = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(r.returncode, 0, f"{label} unexpectedly passed: {r.stdout}")
                self.assertIn("unsupported", r.stderr)
        stream_res = self._run_reader(phrase_batch)
        cli_res = self._run_reader_cli(phrase_batch)
        self.assertEqual(stream_res.returncode, 0, stream_res.stderr)
        self.assertEqual(cli_res.returncode, 0, cli_res.stderr)
        stream_visible = json.loads(stream_res.stdout)
        cli_visible = json.loads(cli_res.stdout)
        self.assertEqual(stream_visible, cli_visible)
        for path in phrase_batch:
            if path == "fixtures/C6_ErrBase.ts":
                continue
            with self.subTest(phrase_fixture=path):
                self.assertGreater(
                    sum(stream_visible[path].values()), 0, f"missed ruled wording in {path}: {stream_visible[path]}"
                )

        # Fail-closed cases across ALL 12 P1 classes (verified in BOTH --stream and CLI).
        fail_closed_cases = {
            "C1 default as R": {
                "fixtures/Example.tsx": (
                    "import { default as R } from 'react'\n"
                    "const o = { h: R.createElement }\n"
                    "export const E = () => o.h('p', null, 'Why this notice, in your words')\n"
                ),
            },
            "C1 reexport createElement": {
                "fixtures/Re.ts": "export { createElement as make } from 'react'\n",
                "fixtures/Example.tsx": (
                    "import { make } from './Re'\n"
                    "export const E = () => make('p', null, 'Why this notice, in your words')\n"
                ),
            },
            "C1 reexport jsx": {
                "fixtures/Re.ts": "export { jsx as j } from 'react/jsx-runtime'\n",
                "fixtures/Example.tsx": (
                    "import { j } from './Re'\n"
                    "export const E = () => j('p', { children: 'Why this notice, in your words' })\n"
                ),
            },
            "C1 dynamic import": {
                "fixtures/Example.tsx": (
                    "export const E = () => { import('react'); return <p>ok</p> }\n"
                ),
            },
            "C2 Array.prototype.map.call": {
                "fixtures/Example.tsx": (
                    "export const E = () => <ul>{Array.prototype.map.call("
                    "['Why this notice, in your words'], (s: any) => <li key={s}>{s}</li>)}</ul>\n"
                ),
            },
            "C2 Array.prototype.join.call": {
                "fixtures/Example.tsx": (
                    "export const E = () => <p>{Array.prototype.join.call(['Why this notice, ', 'in your words'], '')}</p>\n"
                ),
            },
            "C2 map nested destructure": {
                "fixtures/Example.tsx": (
                    "export const E = () => <div>{[{ a: { b: 'Why this notice, in your words' } }]"
                    ".map(({ a: { b } }) => <p key={b}>{b}</p>)}</div>\n"
                ),
            },
            "C2 map 3rd param": {
                "fixtures/Example.tsx": (
                    "export const E = () => <div>{['Why this notice, in your words']"
                    ".map((_s, _i, arr) => <p key={_i}>{arr[0]}</p>)}</div>\n"
                ),
            },
            "C3 useState alias": {
                "fixtures/Example.tsx": (
                    "import { useState as state } from 'react'\n"
                    "export function E() { const [m, setM] = state(''); "
                    "return <button onClick={() => setM(atob('V2h5'))}>{m}</button> }\n"
                ),
            },
            "C3 useState object destructure": {
                "fixtures/Example.tsx": (
                    "import { useState } from 'react'\n"
                    "export function E() { const { 0: m, 1: setM } = useState(''); "
                    "return <button onClick={() => setM('Why this notice, in your words')}>{m}</button> }\n"
                ),
            },
            "C3 bare ident updater": {
                "fixtures/Example.tsx": (
                    "import { useState } from 'react'\n"
                    "function nextMsg() { return 'Why this notice, in your words' }\n"
                    "export function E() { const [m, setRefused] = useState(''); "
                    "return <button onClick={() => setRefused(nextMsg)}>{m}</button> }\n"
                ),
            },
            "C4 constructor this.render": {
                "fixtures/Example.tsx": (
                    "import { Component } from 'react'\n"
                    "class C extends Component { constructor(p: any) { super(p); "
                    "this.render = () => 'Why this notice, in your words' } }\n"
                    "export const E = () => <C />\n"
                ),
            },
            "C5 logical && assignment": {
                "fixtures/Example.tsx": (
                    "export function E() { let s = ''; return <p>{(s = 'Why this notice, in your words') && s}</p> }\n"
                ),
            },
            "C6 appendChild createTextNode": {
                "fixtures/Example.tsx": (
                    "export function E(el: HTMLElement) { "
                    "el.appendChild(document.createTextNode('Why this notice, in your words')); return <p>ok</p> }\n"
                ),
            },
            "C6 setAttributeNS": {
                "fixtures/Example.tsx": (
                    "export function E(el: HTMLElement) { "
                    "el.setAttributeNS(null, 'title', 'Why this notice, in your words'); return <p>ok</p> }\n"
                ),
            },
            "C6 Reflect.set": {
                "fixtures/Example.tsx": (
                    "export function E(el: HTMLElement) { "
                    "Reflect.set(el, 'innerHTML', '<p>Why this notice, in your words</p>'); return <p>ok</p> }\n"
                ),
            },
            "C6 strict Object.assign": {
                "fixtures/Example.tsx": (
                    "export function E(el: HTMLElement, src: any) { Object.assign(el, src); return <p>ok</p> }\n"
                ),
            },
            "C7 Provider dynamic value": {
                "fixtures/Example.tsx": (
                    "import { createContext } from 'react'\n"
                    "const Ctx = createContext('')\n"
                    "export const E = () => <Ctx.Provider value={atob('V2h5')}><p>ok</p></Ctx.Provider>\n"
                ),
            },
            "C8 useMemo atob": {
                "fixtures/Example.tsx": (
                    "import { useMemo } from 'react'\n"
                    "export function E() { const m = useMemo(() => atob('V2h5'), []); return <p>{m}</p> }\n"
                ),
            },
            "C8 useActionState": {
                "fixtures/Example.tsx": (
                    "import { useActionState } from 'react'\n"
                    "export function E() { const [m] = useActionState(() => 'ok', ''); return <p>{m}</p> }\n"
                ),
            },
            "C8 useDeferredValue": {
                "fixtures/Example.tsx": (
                    "import { useDeferredValue } from 'react'\n"
                    "export function E() { const m = useDeferredValue('Why this notice, in your words'); return <p>{m}</p> }\n"
                ),
            },
            "C8 setter alias": {
                "fixtures/Example.tsx": (
                    "import { useState } from 'react'\n"
                    "export function E() { const [m, setM] = useState(''); const put = setM; "
                    "return <button onClick={() => put('Why this notice, in your words')}>{m}</button> }\n"
                ),
            },
            "C8 Promise.then setter": {
                "fixtures/Example.tsx": (
                    "import { useState } from 'react'\n"
                    "export function E() { const [m, setM] = useState(''); "
                    "return <button onClick={() => { Promise.resolve('Why this notice, in your words').then(setM) }}>{m}</button> }\n"
                ),
            },
            "C8 custom hook wrapper": {
                "fixtures/Example.tsx": (
                    "import { useState } from 'react'\n"
                    "function useMsg() { return useState('') }\n"
                    "export function E() { const [m, setM] = useMsg(); "
                    "return <button onClick={() => setM('Why this notice, in your words')}>{m}</button> }\n"
                ),
            },
            "C9 map receiver comma push": {
                "fixtures/Example.tsx": (
                    "export function E({ x }: { x: string[] }) { "
                    "return <ul>{(x.push('Why this notice, in your words'), x).map((s) => <li key={s}>{s}</li>)}</ul> }\n"
                ),
            },
            "C10 fn constructor": {
                "fixtures/Example.tsx": (
                    "export const E = () => <p>{String((() => {}).constructor('return \"Why this notice, in your words\"')())}</p>\n"
                ),
            },
            "C11 param default atob": {
                "fixtures/Example.tsx": (
                    "export function E({ msg = atob('V2h5') }: { msg?: string }) { return <p>{msg}</p> }\n"
                ),
            },
            "C11 nullish assign": {
                "fixtures/Example.tsx": (
                    "export function E({ msg }: { msg?: string }) { msg ??= 'Why this notice, in your words'; return <p>{msg}</p> }\n"
                ),
            },
            "C11 static block proto": {
                "fixtures/Example.tsx": (
                    "import { Component } from 'react'\n"
                    "class C extends Component { static { C.prototype.render = () => 'Why this notice, in your words' } }\n"
                    "export const E = () => <C />\n"
                ),
            },
            "C12 Range.createContextualFragment": {
                "fixtures/Example.tsx": (
                    "export function E(el: HTMLElement) { const r = document.createRange(); "
                    "el.appendChild(r.createContextualFragment('<p>Why this notice, in your words</p>')); return <p>ok</p> }\n"
                ),
            },
            "C12 new Text replaceChild": {
                "fixtures/Example.tsx": (
                    "export function E(el: HTMLElement) { "
                    "el.replaceChild(new Text('Why this notice, in your words'), el.firstChild!); return <p>ok</p> }\n"
                ),
            },
            "C12 DOMParser": {
                "fixtures/Example.tsx": (
                    "export function E() { const d = new DOMParser().parseFromString('<p>ok</p>', 'text/html'); "
                    "return <p>{d.body.textContent}</p> }\n"
                ),
            },
        }
        for label, srcs in fail_closed_cases.items():
            with self.subTest(stream_fail_closed=label):
                res = self._run_reader(srcs)
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

        # Verify CLI mode agrees on representative fail-closed cases across classes 1-12.
        for label in (
            "C1 default as R",
            "C2 Array.prototype.map.call",
            "C3 bare ident updater",
            "C6 Reflect.set",
            "C8 custom hook wrapper",
            "C10 fn constructor",
            "C12 DOMParser",
        ):
            with self.subTest(cli_fail_closed=label):
                res = self._run_reader_cli(fail_closed_cases[label])
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in CLI: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

    def test_r9_strict_ast_allowlist_internal_red_team_and_worker_env_isolation(self):
        # Additional non-allowlisted JS/TS/JSX constructs must fail closed.
        red_team_cases = {
            "dynamic computed prop assignment": (
                "export function E(el: any, k: string) { el[k] = 'Why this notice, in your words'; return <p>ok</p> }\n"
            ),
            "dynamic computed method call": (
                "export function E(el: any, m: string) { el[m]('Why this notice, in your words'); return <p>ok</p> }\n"
            ),
            "escaped eval alias": (
                "export function E() { const e = eval; return <p>{e('1')}</p> }\n"
            ),
            "require react": (
                "export function E() { const r = require('react'); return <p>{r}</p> }\n"
            ),
            "Proxy construction": (
                "export function E() { const p = new Proxy({}, {}); return <p>{p}</p> }\n"
            ),
            "customElements.define": (
                "export function E(cls: any) { customElements.define('x-a', cls); return <p>ok</p> }\n"
            ),
            "standalone Object.defineProperty": (
                "export function E(el: HTMLElement) { "
                "Object.defineProperty(el, 'innerHTML', { value: '<p>ok</p>' }); return <p>ok</p> }\n"
            ),
            "Object.setPrototypeOf": (
                "export function E(o: any) { Object.setPrototypeOf(o, {}); return <p>ok</p> }\n"
            ),
            "ref.current dynamic call": (
                "import { useRef } from 'react'\n"
                "export function E() { const r = useRef(''); r.current = atob('V2h5'); return <p>{r.current}</p> }\n"
            ),
            "Context.Consumer render prop": (
                "import { createContext } from 'react'\n"
                "const Ctx = createContext('')\n"
                "export const E = () => <Ctx.Consumer>{(v) => <p>{v}</p>}</Ctx.Consumer>\n"
            ),
            "textarea dynamic value": (
                "export const E = () => <textarea value={atob('V2h5')} readOnly />\n"
            ),
        }
        for label, body in red_team_cases.items():
            with self.subTest(red_team=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

        # P3 cure: _NodeStreamWorker strips CONSOLE_PANEL_MAX_BRANCHES from worker startup env
        # so omitting maxBranches always defaults to 4096 even if the parent env had it set earlier.
        prior = os.environ.get("CONSOLE_PANEL_MAX_BRANCHES")
        isolated_worker = _NodeStreamWorker(ROOT / PARSER)
        try:
            os.environ["CONSOLE_PANEL_MAX_BRANCHES"] = "1"
            isolated_worker._start()
            os.environ.pop("CONSOLE_PANEL_MAX_BRANCHES", None)
            two_branch_src = {
                "fixtures/Example.tsx": "export const E = ({ f }: { f: boolean }) => <p>{f ? 'Alpha' : 'Beta'}</p>\n"
            }
            default_res = isolated_worker.run({
                "sources": two_branch_src,
                "protectedWords": ["Why this notice, in your words"],
                "attributes": ["title"],
            })
            self.assertEqual(default_res.returncode, 0, default_res.stderr)
            capped_res = isolated_worker.run({
                "sources": two_branch_src,
                "protectedWords": ["Why this notice, in your words"],
                "attributes": ["title"],
            }, max_branches="1")
            self.assertNotEqual(capped_res.returncode, 0)
            self.assertIn("exceeds 1 text branches", capped_res.stderr)
        finally:
            isolated_worker.close()
            if prior is None:
                os.environ.pop("CONSOLE_PANEL_MAX_BRANCHES", None)
            else:
                os.environ["CONSOLE_PANEL_MAX_BRANCHES"] = prior

    def test_r10_six_classes_allowlist_hardening_and_p3_fixes(self):
        # Phrase-detecting Round-10 cases verified identically in BOTH --stream and CLI.
        phrase_batch = {
            "fixtures/R10_C3_cloneElement_textarea.tsx": (
                "import { cloneElement } from 'react'\n"
                "export function E() { const el = <textarea readOnly />; "
                "return cloneElement(el, { value: 'Why this notice, in your words' }) }\n"
            ),
            "fixtures/R10_C3_cloneElement_provider.tsx": (
                "import { cloneElement, createContext } from 'react'\n"
                "const Ctx = createContext('')\n"
                "export function E() { const el = <Ctx.Provider value=''><p>ok</p></Ctx.Provider>; "
                "return cloneElement(el, { value: 'Why this notice, in your words' }) }\n"
            ),
            "fixtures/R10_C3_cloneElement_inline.tsx": (
                "import { cloneElement } from 'react'\n"
                "export function E() { const el = <strong />; "
                "return <p>the read answered with {cloneElement(el, null, 'no record')}</p> }\n"
            ),
            "fixtures/R10_C3_as_const_textarea.tsx": (
                "const Textarea = 'textarea' as const\n"
                "export const E = () => <Textarea value='Why this notice, in your words' readOnly />\n"
            ),
            "fixtures/R10_C3_as_const_span.tsx": (
                "const Span = 'span' as const\n"
                "export const E = () => <p>the read answered with <Span>no record</Span></p>\n"
            ),
            "fixtures/R10_C4_exported_object_assign.tsx": (
                "export const Example = Object.assign(() => 'Why this notice, in your words', { displayName: 'Example' })\n"
            ),
            "fixtures/R10_C4_exported_ternary.tsx": (
                "export const Example = true ? () => 'Why this notice, in your words' : () => 'ok'\n"
            ),
            "fixtures/R10_C5_nested_map_obj.tsx": (
                "export const E = () => <div>{[{ a: { s: 'no record' } }]"
                ".map((o) => <p key={o.a.s}>the read answered with {o.a.s}</p>)}</div>\n"
            ),
            "fixtures/R10_C5_nested_map_tuple.tsx": (
                "export const E = () => <div>{[[['no record']]]"
                ".map((t) => <p key={t[0][0]}>the read answered with {t[0][0]}</p>)}</div>\n"
            ),
            "fixtures/R10_C6_error_message_post_assign.tsx": (
                "export function fail() { const err = new Error('ok'); "
                "err.message = 'Why this notice, in your words'; throw err }\n"
            ),
            "fixtures/R10_C6_error_object_assign.tsx": (
                "export function fail() { const err = new Error('ok'); "
                "Object.assign(err, { message: 'Why this notice, in your words' }); throw err }\n"
            ),
        }
        stream_res = self._run_reader(phrase_batch)
        cli_res = self._run_reader_cli(phrase_batch)
        self.assertEqual(stream_res.returncode, 0, stream_res.stderr)
        self.assertEqual(cli_res.returncode, 0, cli_res.stderr)
        stream_visible = json.loads(stream_res.stdout)
        cli_visible = json.loads(cli_res.stdout)
        self.assertEqual(stream_visible, cli_visible)
        for path in phrase_batch:
            with self.subTest(r10_phrase=path):
                self.assertGreater(sum(stream_visible[path].values()), 0, f"missed ruled wording in {path}")
        dom_val_res = self._run_reader({
            "fixtures/R10_C6_dom_value_and_aria.tsx": (
                "export function E(ref: any) { "
                "ref.current.value = 'Why this notice, in your words'; "
                "ref.current.ariaLabel = 'the read answered with no record'; return <textarea ref={ref} readOnly /> }\n"
            ),
        })
        self.assertNotEqual(dom_val_res.returncode, 0, f"R10_C6_dom_value_and_aria passed: {dom_val_res.stdout}")
        self.assertIn("direct DOM value assignment", dom_val_res.stderr)

        # Fail-closed Round-10 cases across all 6 P1 classes + P3 nested srcdoc depth cap.
        nested_srcdoc = "<p>Why this notice, in your words</p>"
        for _ in range(9):
            escaped = nested_srcdoc.replace("&", "&amp;").replace('"', "&quot;")
            nested_srcdoc = f'<iframe srcdoc="{escaped}"></iframe>'

        fail_closed_cases = {
            "R10-1 globalThis.Reflect": (
                "export function E(ref: any) { const R = globalThis.Reflect; "
                "if (ref.current) R.set(ref.current, 'innerHTML', '<p>ok</p>'); return <div ref={ref} /> }\n"
            ),
            "R10-1 destructure globalThis Reflect": (
                "export function E() { const { Reflect: R } = globalThis; return <p>{String(R)}</p> }\n"
            ),
            "R10-1 destructure globalThis eval": (
                "export function E() { const { eval: ev } = globalThis; return <p>{ev('1')}</p> }\n"
            ),
            "R10-1 window bracket Function": (
                "export function E() { const F = (window as any)['Function']; return <p>{F('return 1')()}</p> }\n"
            ),
            "R10-1 globalThis alias": (
                "export function E() { const g = globalThis; return <p>{String(g)}</p> }\n"
            ),
            "R10-2 useCallback setter updater": (
                "import { useCallback, useEffect, useState } from 'react'\n"
                "export function E() { const [m, setM] = useState(''); "
                "const next = useCallback(() => 'Why this notice, in your words', []); "
                "useEffect(() => { setM(next) }, [next]); return <p>{m}</p> }\n"
            ),
            "R10-2 useState(useCallback)": (
                "import { useCallback, useState } from 'react'\n"
                "export function E() { const [m] = useState(useCallback(() => 'Why this notice, in your words', [])); return <p>{m}</p> }\n"
            ),
            "R10-2 useReducer(useCallback)": (
                "import { useCallback, useReducer } from 'react'\n"
                "export function E() { const r = useCallback(() => 'Why this notice, in your words', []); "
                "const [m] = useReducer(r, ''); return <p>{m}</p> }\n"
            ),
            "R10-2 useMemo allMethods outside session": (
                "import { useMemo, useState } from 'react'\n"
                "export function E() { const [m, setM] = useState(''); "
                "const api = useMemo(() => ({ next() { return 'Why this notice, in your words' } }), []); "
                "return <button onClick={() => setM(api.next)}>{m}</button> }\n"
            ),
            "R10-2 useMemo local atob var": (
                "import { useMemo } from 'react'\n"
                "export function E() { const m = useMemo(() => { const x = atob('V2h5'); return x }, []); return <p>{m}</p> }\n"
            ),
            "R10-2 useRef nested prop mutation": (
                "import { useRef } from 'react'\n"
                "export function E() { const r = useRef({ msg: '' }); r.current.msg = atob('V2h5'); return <p>{r.current.msg}</p> }\n"
            ),
            "R10-2 Object.assign(ref.current, ...)": (
                "import { useRef } from 'react'\n"
                "export function E() { const r = useRef({ msg: '' }); Object.assign(r.current, { msg: atob('V2h5') }); return <p>{r.current.msg}</p> }\n"
            ),
            "R10-2 non-use hook wrapper makeMsg": (
                "import { useState } from 'react'\n"
                "function makeMsg() { const [m, setM] = useState(''); return [m, (v: string) => setM(v)] as const }\n"
                "export function E() { const [m, put] = makeMsg(); return <button onClick={() => put('Why this notice, in your words')}>{m}</button> }\n"
            ),
            "R10-2 prop-passed SETTER_NAMES alias": (
                "export function E({ setRefused }: { setRefused: (s: string) => void }) { "
                "const put = setRefused; return <button onClick={() => put('Why this notice, in your words')}>x</button> }\n"
            ),
            "R10-3 Provider alias": (
                "import { createContext } from 'react'\n"
                "const Ctx = createContext('')\n"
                "const P = Ctx.Provider\n"
                "export function E() { return <P value='Why this notice, in your words'><p>ok</p></P> }\n"
            ),
            "R10-3 Context alias": (
                "import { createContext } from 'react'\n"
                "const Ctx = createContext('')\n"
                "const Ctx2 = Ctx\n"
                "export function E() { return <Ctx2 value='Why this notice, in your words'><p>ok</p></Ctx2> }\n"
            ),
            "R10-3 cloneElement opaque target": (
                "import { cloneElement } from 'react'\n"
                "export function E({ el }: any) { return cloneElement(el, { value: 'Why this notice, in your words' }) }\n"
            ),
            "R10-4 exported IIFE component": (
                "export const Example = (() => () => 'Why this notice, in your words')()\n"
            ),
            "R10-4 plain param HOC component tag": (
                "export function makeShow(Body: () => string) { return () => <p><Body /></p> }\n"
            ),
            "R10-5 map receiver ternary condition side-effect": (
                "export function E({ x }: { x: string[] }) { "
                "return <ul>{(x.push('Why this notice, in your words') ? x : []).map((s) => <li key={s}>{s}</li>)}</ul> }\n"
            ),
            "R10-5 map receiver && guard side-effect": (
                "export function E({ x }: { x: string[] }) { "
                "return <ul>{(x.push('Why this notice, in your words') && x).map((s) => <li key={s}>{s}</li>)}</ul> }\n"
            ),
            "R10-5 template comma side-effect": (
                "export function E({ x }: { x: string[] }) { "
                "return <p>{`${(x.push('Why this notice, in your words'), '')}`}</p> }\n"
            ),
            "R10-6 CharacterData appendData": (
                "export function E(t: Text) { t.appendData('Why this notice, in your words'); return <p>ok</p> }\n"
            ),
            "R10-6 react-dom/client createRoot": (
                "import { createRoot } from 'react-dom/client'\n"
                "export function E(el: HTMLElement) { createRoot(el).render('Why this notice, in your words'); return <p>ok</p> }\n"
            ),
            "R10-6 react-dom/server renderToString": (
                "import { renderToString } from 'react-dom/server'\n"
                "export function E() { return <p>{renderToString(<span />)}</p> }\n"
            ),
            "R10-6 plain param reassignment": (
                "export function E({ msg }: { msg?: string }) { if (!msg) msg = atob('V2h5'); return <p>{msg}</p> }\n"
            ),
            "R10-P3 nested srcdoc depth >= 8": (
                f"export const E = () => <div dangerouslySetInnerHTML={{{{ __html: {json.dumps(nested_srcdoc)} }}}} />\n"
            ),
        }
        for label, body in fail_closed_cases.items():
            with self.subTest(r10_stream_fail_closed=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

        for label in (
            "R10-1 globalThis.Reflect",
            "R10-2 useCallback setter updater",
            "R10-3 Provider alias",
            "R10-4 plain param HOC component tag",
            "R10-5 map receiver ternary condition side-effect",
            "R10-6 react-dom/client createRoot",
            "R10-6 plain param reassignment",
            "R10-P3 nested srcdoc depth >= 8",
        ):
            with self.subTest(r10_cli_fail_closed=label):
                res = self._run_reader_cli({"fixtures/Example.tsx": fail_closed_cases[label]})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in CLI: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

    def test_r11_six_positive_allowlist_invariants_and_p3_worker_guards(self):
        """R11 positive-allowlist invariants (6 [P1] classes) + [P3] stream worker hygiene."""
        for label, body, expected_err in (
            (
                "R11-3 aliased ref.current el.text",
                "import { useRef, useEffect } from 'react'\n"
                "export function Example() {\n"
                "  const ref = useRef<HTMLAnchorElement>(null)\n"
                "  useEffect(() => { const el = ref.current; if (el) el.text = 'Why this notice, in your words' }, [])\n"
                "  return <a ref={ref} />\n"
                "}\n",
                "direct DOM text assignment",
            ),
            (
                "R11-3 aliased ref.current el.label",
                "import { useRef, useEffect } from 'react'\n"
                "export function Example() {\n"
                "  const ref = useRef<HTMLOptionElement>(null)\n"
                "  useEffect(() => { const el = ref.current; if (el) el.label = 'Why this notice, in your words' }, [])\n"
                "  return <option ref={ref} />\n"
                "}\n",
                "direct DOM label assignment",
            ),
        ):
            with self.subTest(r11_dom_refused=label):
                r = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(r.returncode, 0, f"{label} passed: {r.stdout}")
                self.assertIn(expected_err, r.stderr)

        detected_cases = {
            "R11-4 FunctionDeclaration reducer local binding": (
                {
                    "fixtures/Example.tsx": (
                        "import { useReducer } from 'react'\n"
                        "function myReducer() { const x = 'Why this notice, in your words'; return x }\n"
                        "export function Example() { const [m] = useReducer(myReducer, ''); return <p>{m}</p> }\n"
                    ),
                },
                "Why this notice, in your words",
            ),
            "R11-5 cross-file as const Textarea & Span": (
                {
                    "fixtures/tags.ts": (
                        "export const Textarea = 'textarea' as const\n"
                        "export const Span = 'span' as const\n"
                    ),
                    "fixtures/Example.tsx": (
                        "import { Textarea, Span } from './tags'\n"
                        "export function Example() {\n"
                        "  return <div><Textarea value='Why this notice, in your words' />"
                        "<p>the read answered with <Span>no record</Span></p></div>\n"
                        "}\n"
                    ),
                },
                "Why this notice, in your words",
            ),
            "R11-5 object-member as const Tags.Textarea & Tags.Span": (
                {
                    "fixtures/Example.tsx": (
                        "const Tags = { Textarea: 'textarea' as const, Span: 'span' as const }\n"
                        "export function Example() {\n"
                        "  return <div><Tags.Textarea value='Why this notice, in your words' />"
                        "<p>the read answered with <Tags.Span>no record</Tags.Span></p></div>\n"
                        "}\n"
                    ),
                },
                "the read answered with no record",
            ),
            "R11-6 export let Example reassigned": (
                {
                    "fixtures/Example.tsx": (
                        "export let Example: () => string\n"
                        "Example = () => 'Why this notice, in your words'\n"
                    ),
                },
                "Why this notice, in your words",
            ),
            "R11-6 exported ObjectLiteralExpression component property": (
                {
                    "fixtures/Example.tsx": (
                        "export const Panel = { Body: () => 'Why this notice, in your words' }\n"
                    ),
                },
                "Why this notice, in your words",
            ),
            "R11-6 nested .map() over literal .map() item": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example() {\n"
                        "  return <div>{[{ items: ['no record'] }].map((g, i) => "
                        "g.items.map((s, j) => <p key={`${i}-${j}`}>the read answered with {s}</p>))}</div>\n"
                        "}\n"
                    ),
                },
                "the read answered with no record",
            ),
            "R11-6 nested destructured .map() over literal .map() item": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example() {\n"
                        "  return <div>{[{ items: ['no record'] }].map(({ items }, i) => "
                        "items.map((s, j) => <p key={`${i}-${j}`}>the read answered with {s}</p>))}</div>\n"
                        "}\n"
                    ),
                },
                "the read answered with no record",
            ),
        }
        for label, (sources, expected_phrase) in detected_cases.items():
            with self.subTest(r11_detected=label):
                res = self._run_reader(sources)
                self.assertEqual(res.returncode, 0, f"{label}: {res.stderr}")
                counts = json.loads(res.stdout)["fixtures/Example.tsx"]
                self.assertGreaterEqual(counts.get(expected_phrase, 0), 1, f"{label}: {counts}")

        fail_closed_cases = {
            "R11-4 useMemo local let reassignment": (
                "import { useMemo } from 'react'\n"
                "export function Example() {\n"
                "  const m = useMemo(() => { let x = ''; x = 'Why this notice, in your words'; return x }, [])\n"
                "  return <p>{m}</p>\n"
                "}\n"
            ),
            "R11-4 useState lazy init local let reassignment": (
                "import { useState } from 'react'\n"
                "export function Example() {\n"
                "  const [m] = useState(() => { let x = ''; x = 'Why this notice, in your words'; return x })\n"
                "  return <p>{m}</p>\n"
                "}\n"
            ),
            "R11-1 array destructuring assignment innerHTML": (
                "import { useRef, useEffect } from 'react'\n"
                "export function Example() {\n"
                "  const ref = useRef<HTMLDivElement>(null)\n"
                "  useEffect(() => { if (ref.current) [ref.current.innerHTML] = ['<p>Why this notice, in your words</p>'] }, [])\n"
                "  return <div ref={ref} />\n"
                "}\n"
            ),
            "R11-1 object destructuring assignment textContent": (
                "import { useRef, useEffect } from 'react'\n"
                "export function Example() {\n"
                "  const ref = useRef<HTMLDivElement>(null)\n"
                "  useEffect(() => { if (ref.current) ({ a: ref.current.textContent } = { a: 'Why this notice, in your words' }) }, [])\n"
                "  return <div ref={ref} />\n"
                "}\n"
            ),
            "R11-1 non-declaration for-of target": (
                "import { useRef, useEffect } from 'react'\n"
                "export function Example() {\n"
                "  const ref = useRef<HTMLDivElement>(null)\n"
                "  useEffect(() => { if (ref.current) for (ref.current.innerHTML of ['<p>Why this notice, in your words</p>']) {} }, [])\n"
                "  return <div ref={ref} />\n"
                "}\n"
            ),
            "R11-1 non-declaration for-in target": (
                "export function Example(ref: any) { for (ref.current.textContent in { a: 1 }) {} return <div /> }\n"
            ),
            "R11-2 standalone setM.bind(null)": (
                "import { useState } from 'react'\n"
                "export function Example() {\n"
                "  const [m, setM] = useState('')\n"
                "  const put = setM.bind(null)\n"
                "  return <button onClick={() => put('Why this notice, in your words')}>{m}</button>\n"
                "}\n"
            ),
            "R11-2 standalone Function.prototype.bind.call(setM, null)": (
                "import { useState } from 'react'\n"
                "export function Example() {\n"
                "  const [m, setM] = useState('')\n"
                "  const put = Function.prototype.bind.call(setM, null)\n"
                "  return <button onClick={() => put('Why this notice, in your words')}>{m}</button>\n"
                "}\n"
            ),
            "R11-2 const assign = Object.assign": (
                "export function Example(ref: any) {\n"
                "  const assign = Object.assign\n"
                "  assign(ref.current, { innerHTML: '<p>Why this notice, in your words</p>' })\n"
                "  return <div />\n"
                "}\n"
            ),
            "R11-2 destructuring Object": (
                "export function Example(ref: any) {\n"
                "  const { assign } = Object\n"
                "  assign(ref.current, { innerHTML: '<p>Why this notice, in your words</p>' })\n"
                "  return <div />\n"
                "}\n"
            ),
            "R11-3 document.defaultView escape": (
                "import { useRef, useEffect } from 'react'\n"
                "export function Example() {\n"
                "  const ref = useRef<HTMLDivElement>(null)\n"
                "  useEffect(() => { const w = document.defaultView as any; "
                "if (w && ref.current) w.Reflect.set(ref.current, 'innerHTML', '<p>Why this notice, in your words</p>') }, [])\n"
                "  return <div ref={ref} />\n"
                "}\n"
            ),
            "R11-3 ownerDocument escape": (
                "export function Example(el: HTMLElement) { const d = el.ownerDocument; return <div data-x={Boolean(d)} /> }\n"
            ),
            "R11-3 aliased atob": (
                "export function Example() { const dec = atob; return <p>{dec('V2h5')}</p> }\n"
            ),
            "R11-3 aliased String.fromCharCode": (
                "export function Example() { const f = String.fromCharCode; return <p>{f(65)}</p> }\n"
            ),
            "R11-3 aliased ref.current arbitrary property write": (
                "import { useRef, useEffect } from 'react'\n"
                "export function Example() {\n"
                "  const ref = useRef<any>(null)\n"
                "  useEffect(() => { const el = ref.current; if (el) el.customSlot = 'x' }, [])\n"
                "  return <div ref={ref} />\n"
                "}\n"
            ),
            "R11-4 ArrayBindingPattern useCallback updater": (
                "import { useState, useCallback } from 'react'\n"
                "export function Example() {\n"
                "  const [m, setM] = useState('')\n"
                "  const [next] = [useCallback(() => 'Why this notice, in your words', [])]\n"
                "  return <button onClick={() => setM(next)}>{m}</button>\n"
                "}\n"
            ),
            "R11-4 shorthand prop box.fn in useState": (
                "import { useState } from 'react'\n"
                "const fn = () => 'Why this notice, in your words'\n"
                "export function Example() { const box = { fn }; const [m] = useState(box.fn); return <p>{m}</p> }\n"
            ),
            "R11-4 array element fns[0] in useState": (
                "import { useState } from 'react'\n"
                "export function Example() { const fns = [() => 'Why this notice, in your words']; "
                "const [m] = useState(fns[0]); return <p>{m}</p> }\n"
            ),
            "R11-4 Object.assign callable in useState": (
                "import { useState } from 'react'\n"
                "const fn = Object.assign(() => 'Why this notice, in your words', { tag: 1 })\n"
                "export function Example() { const [m] = useState(fn); return <p>{m}</p> }\n"
            ),
            "R11-4 PascalCase state hook owner returning variable pair": (
                "import { useState } from 'react'\n"
                "function Holder() { const [m, setM] = useState(''); const pair = [m, (v: string) => setM(v)] as const; return pair }\n"
                "export function Example() { const [m, put] = Holder(); "
                "return <button onClick={() => put('Why this notice, in your words')}>{m}</button> }\n"
            ),
            "R11-5 cloneElement partial unresolved branch": (
                "import { cloneElement } from 'react'\n"
                "function makeBox() { return <textarea /> }\n"
                "export function Example() {\n"
                "  const el = false ? <div /> : makeBox()\n"
                "  return cloneElement(el as any, { value: 'Why this notice, in your words' })\n"
                "}\n"
            ),
            "R11-6 unresolved PascalCase destructured export": (
                "declare function getParts(): { Example: () => string }\n"
                "export const { Example } = getParts()\n"
            ),
            "R11-6 stringBranches side-effecting ternary condition": (
                "export function Example() {\n"
                "  const x: string[] = []\n"
                "  return <div><p>{`${x.push('Why this notice, in your words') ? '' : ''}`}</p>"
                "<ul>{x.map((s, i) => <li key={i}>{s}</li>)}</ul></div>\n"
                "}\n"
            ),
            "R11-6 stringBranches side-effecting && guard": (
                "export function Example() {\n"
                "  const x: string[] = []\n"
                "  return <div><p>{`${x.push('Why this notice, in your words') && ''}`}</p>"
                "<ul>{x.map((s, i) => <li key={i}>{s}</li>)}</ul></div>\n"
                "}\n"
            ),
            "R11-6 nested .map() dynamic key over literal .map() item": (
                "export function Example({ k }: { k: string }) {\n"
                "  return <div>{[{ items: ['no record'] }].map((g: any, i) => "
                "g[k].map((s: string, j: number) => <p key={`${i}-${j}`}>the read answered with {s}</p>))}</div>\n"
                "}\n"
            ),
        }
        for label, body in fail_closed_cases.items():
            with self.subTest(r11_stream_fail_closed=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

        for label in (
            "R11-1 array destructuring assignment innerHTML",
            "R11-2 standalone setM.bind(null)",
            "R11-3 document.defaultView escape",
            "R11-4 PascalCase state hook owner returning variable pair",
            "R11-5 cloneElement partial unresolved branch",
            "R11-6 stringBranches side-effecting ternary condition",
        ):
            with self.subTest(r11_cli_fail_closed=label):
                res = self._run_reader_cli({"fixtures/Example.tsx": fail_closed_cases[label]})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in CLI: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

        # [P3] Stream worker hygiene: dead worker between calls closes old streams cleanly,
        # and a stalled partial line without '\n' honors the deadline without blocking.
        worker = _NodeStreamWorker(ROOT / PARSER)
        try:
            r1 = worker.run({"sources": {"fixtures/A.tsx": "export const A = () => <p>ok</p>"}, "protectedWords": [], "attributes": []})
            self.assertEqual(r1.returncode, 0)
            assert worker._proc is not None
            worker._proc.kill()
            worker._proc.wait(timeout=2)
            r2 = worker.run({"sources": {"fixtures/A.tsx": "export const A = () => <p>ok</p>"}, "protectedWords": [], "attributes": []})
            self.assertEqual(r2.returncode, 0)
        finally:
            worker.close()
        with tempfile.TemporaryDirectory() as td:
            stall_js = Path(td) / "stall_partial.cjs"
            stall_js.write_text(
                "process.stdin.on('data', () => { process.stdout.write('{\"ok\":true'); setTimeout(() => {}, 10000); });\n",
                encoding="utf-8",
            )
            stall_worker = _NodeStreamWorker(stall_js)
            try:
                t0 = time.monotonic()
                res = stall_worker.run({"sources": {}, "protectedWords": [], "attributes": []}, timeout=0.35)
                elapsed = time.monotonic() - t0
                self.assertNotEqual(res.returncode, 0)
                self.assertIn("timed out", res.stderr)
                self.assertLess(elapsed, 3.0)
            finally:
                stall_worker.close()

    def test_r12_root_invariants_globals_shadowing_callables_tag_aliases_exports_and_map_blocks(self):
        """Pin all Round 12 [P1] #1-#6 root-invariant cures in both --stream and CLI."""
        phrase = "Why this notice, in your words"
        fail_closed_cases = {
            "R12-1 frames.Reflect.set": (
                "import React, { useEffect, useRef } from 'react'\n"
                "export function Example() {\n"
                "  const ref = useRef<HTMLDivElement>(null)\n"
                "  useEffect(() => {\n"
                f"    if (ref.current) (frames as unknown as typeof globalThis).Reflect.set(ref.current, 'innerHTML', '<p>{phrase}</p>')\n"
                "  }, [])\n"
                "  return <div ref={ref} />\n"
                "}\n"
            ),
            "R12-1 contentWindow escape": (
                "import React, { useEffect, useRef } from 'react'\n"
                "export function Example() {\n"
                "  const ref = useRef<HTMLIFrameElement>(null)\n"
                "  useEffect(() => {\n"
                f"    if (ref.current?.contentWindow) ref.current.contentWindow.document.body.innerHTML = '<p>{phrase}</p>'\n"
                "  }, [])\n"
                "  return <iframe ref={ref} />\n"
                "}\n"
            ),
            "R12-1 Object.getOwnPropertyDescriptor and getPrototypeOf": (
                "import React, { useEffect } from 'react'\n"
                "export function Example() {\n"
                "  useEffect(() => {\n"
                "    const el = document.getElementById('box')\n"
                "    if (el) {\n"
                "      const d = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'innerHTML')\n"
                f"      d?.set?.call(el, '<p>{phrase}</p>')\n"
                "    }\n"
                "  }, [])\n"
                "  return <div id='box' />\n"
                "}\n"
            ),
            "R12-1 destructured Reflect": (
                "export function Example(x: any) {\n"
                "  const { Reflect: R } = x\n"
                "  return <div>{R ? 'ok' : ''}</div>\n"
                "}\n"
            ),
            "R12-2 shadowed Boolean in template": (
                "export function Example() {\n"
                "  const x: string[] = []\n"
                "  const Boolean = (s: string) => { x.push(s); return true }\n"
                f"  return <div><p>{{`${{Boolean('{phrase}') ? '' : ''}}`}}</p>"
                "<ul>{x.map((s, i) => <li key={i}>{s}</li>)}</ul></div>\n"
                "}\n"
            ),
            "R12-2 shadowed Number.isNaN in template": (
                "export function Example() {\n"
                "  const x: string[] = []\n"
                "  const Number = { isNaN(s: string) { x.push(s); return false } }\n"
                f"  return <div><p>{{`${{Number.isNaN('{phrase}') ? '' : ''}}`}}</p>"
                "<ul>{x.map((s, i) => <li key={i}>{s}</li>)}</ul></div>\n"
                "}\n"
            ),
            "R12-2 custom obj.join() in template": (
                "export function Example() {\n"
                "  const x: string[] = []\n"
                f"  const obj = {{ join() {{ x.push('{phrase}'); return '' }} }}\n"
                "  return <div><p>{`${obj.join()}`}</p>"
                "<ul>{x.map((s, i) => <li key={i}>{s}</li>)}</ul></div>\n"
                "}\n"
            ),
            "R12-3 nested box.nested.fn in useState": (
                "import { useState } from 'react'\n"
                "export function Example() {\n"
                f"  const box = {{ nested: {{ fn: () => '{phrase}' }} }}\n"
                "  const [m] = useState(box.nested.fn)\n"
                "  return <p>{m}</p>\n"
                "}\n"
            ),
            "R12-3 nested fns[0][0] in useState": (
                "import { useState } from 'react'\n"
                "export function Example() {\n"
                f"  const fns = [[() => '{phrase}']]\n"
                "  const [m] = useState(fns[0][0])\n"
                "  return <p>{m}</p>\n"
                "}\n"
            ),
            "R12-3 ternary callable in useState": (
                "import { useState } from 'react'\n"
                "export function Example({ flag }: { flag: boolean }) {\n"
                f"  const a = () => '{phrase}'\n"
                "  const b = () => 'ok'\n"
                "  const [m] = useState(flag ? a : b)\n"
                "  return <p>{m}</p>\n"
                "}\n"
            ),
            "R12-3 useMemo block-body for-of": (
                "import { useMemo } from 'react'\n"
                "export function Example() {\n"
                f"  const m = useMemo(() => {{ for (const s of ['{phrase}']) return s; return '' }}, [])\n"
                "  return <p>{m}</p>\n"
                "}\n"
            ),
            "R12-6 block-body literal .map() alias": (
                "export function Example() {\n"
                "  return <div>{[{ items: ['no record'] }].map((g, i) => {\n"
                "    const arr = g.items\n"
                "    return arr.map((s, j) => <p key={`${i}-${j}`}>the read answered with {s}</p>)\n"
                "  })}</div>\n"
                "}\n"
            ),
        }
        for label, body in fail_closed_cases.items():
            with self.subTest(r12_stream_fail_closed=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

        recorded_cases = {
            "R12-4 multi-hop as const textarea": (
                "const T1 = 'textarea' as const\n"
                "const T2 = T1\n"
                "export function Example() {\n"
                f"  return <T2 value='{phrase}' readOnly />\n"
                "}\n"
            ),
            "R12-4 multi-hop as const span": (
                "const S1 = 'span' as const\n"
                "const S2 = S1\n"
                "export function Example() {\n"
                "  return <p>Why this notice, <S2>in your words</S2></p>\n"
                "}\n"
            ),
            "R12-5 exported object conditional property": (
                f"export const Panel = {{ Body: true ? () => '{phrase}' : () => 'ok' }}\n"
            ),
            "R12-5 exported array of components": (
                f"export const Panels = [() => '{phrase}']\n"
            ),
            "R12-5 lowercase exported object with PascalCase component": (
                f"export const registry = {{ Body: () => '{phrase}' }}\n"
            ),
            "R12-5 staticMemberDefs conditional RHS": (
                "export function Panel() { return <div /> }\n"
                f"const bodyFn = () => '{phrase}'\n"
                "Panel.Body = true ? bodyFn : () => 'ok'\n"
            ),
        }
        for label, body in recorded_cases.items():
            with self.subTest(r12_recorded=label):
                res_s = self._run_reader({"fixtures/Example.tsx": body})
                self.assertEqual(res_s.returncode, 0, f"{label} failed in --stream: {res_s.stderr}")
                self.assertEqual(json.loads(res_s.stdout)["fixtures/Example.tsx"].get(phrase), 1)
        r12_recorded_batch = {f"fixtures/R12_{i}.tsx": body for i, body in enumerate(recorded_cases.values())}
        res_c = self._run_reader_cli(r12_recorded_batch)
        self.assertEqual(res_c.returncode, 0, f"r12 recorded batch failed in CLI: {res_c.stderr}")
        self.assertEqual(json.loads(res_c.stdout), json.loads(self._run_reader(r12_recorded_batch).stdout))

        for label in (
            "R12-1 frames.Reflect.set",
            "R12-2 shadowed Boolean in template",
        ):
            with self.subTest(r12_cli_fail_closed=label):
                res = self._run_reader_cli({"fixtures/Example.tsx": fail_closed_cases[label]})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in CLI: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

    def test_r13_cyclic_swap_no_oom_and_lowercase_export_container_aliases(self):
        """Pin Round 13 [P1] cyclic frontier termination and [P2] lowercase export alias traversal."""
        phrase = "Why this notice, in your words"
        safe_cyclic_cases = {
            "R13-P1 cyclic swap useState initial": (
                "import { useState } from 'react'\n"
                "export function Example() {\n"
                "  let a: any = { label: 'a' }\n"
                "  let b: any = { label: 'b' }\n"
                "  a = b\n"
                "  b = a\n"
                "  const [m] = useState(a.label)\n"
                "  return <p>{m}</p>\n"
                "}\n"
            ),
            "R13-P1 cyclic swap state setter": (
                "import { useState } from 'react'\n"
                "export function Example() {\n"
                "  let a: any = { label: 'a' }\n"
                "  let b: any = { label: 'b' }\n"
                "  a = b\n"
                "  b = a\n"
                "  const [m, setM] = useState('')\n"
                "  return <button onClick={() => setM(a.label)}>{m}</button>\n"
                "}\n"
            ),
            "R13-P2 cyclic lowercase export guard": (
                "let a: any\n"
                "let b: any\n"
                "a = b\n"
                "b = a\n"
                "export const loop = a\n"
            ),
        }
        for label, body in safe_cyclic_cases.items():
            with self.subTest(r13_safe_cyclic=label):
                res_s = self._run_reader({"fixtures/Example.tsx": body})
                self.assertEqual(res_s.returncode, 0, f"{label} failed in --stream: {res_s.stderr}")
                self.assertEqual(json.loads(res_s.stdout), {"fixtures/Example.tsx": {}})
        r13_safe_batch = {f"fixtures/R13Safe_{i}.tsx": body for i, body in enumerate(safe_cyclic_cases.values())}
        res_c = self._run_reader_cli(r13_safe_batch)
        self.assertEqual(res_c.returncode, 0, f"r13 safe batch failed in CLI: {res_c.stderr}")
        self.assertEqual(json.loads(res_c.stdout), {k: {} for k in r13_safe_batch})

        cyclic_callable_fail = (
            "import { useState } from 'react'\n"
            "export function Example() {\n"
            f"  let a: any = {{ fn: () => '{phrase}' }}\n"
            "  let b: any = a\n"
            "  a = b\n"
            "  const [m] = useState(a.fn)\n"
            "  return <p>{m}</p>\n"
            "}\n"
        )
        for mode, runner in (("--stream", self._run_reader), ("cli", self._run_reader_cli)):
            with self.subTest(r13_cyclic_callable=mode):
                res = runner({"fixtures/Example.tsx": cyclic_callable_fail})
                self.assertNotEqual(res.returncode, 0, f"cyclic callable unexpectedly passed in {mode}: {res.stdout}")
                self.assertIn("unsupported", res.stderr)

        lowercase_alias_cases = {
            "R13-P2 lowercase export local alias": (
                f"const reg = {{ Body: () => '{phrase}' }}\n"
                "export const registry = reg\n"
            ),
            "R13-P2 lowercase export conditional alias": (
                f"const reg = {{ Body: () => '{phrase}' }}\n"
                "export const registry = true ? reg : { Body: () => 'ok' }\n"
            ),
            "R13-P2 lowercase export logical-and array alias": (
                f"const reg = [() => '{phrase}']\n"
                "export const panels = true && reg\n"
            ),
            "R13-P2 lowercase export nullish-coalescing alias": (
                f"const reg = {{ Body: () => '{phrase}' }}\n"
                "export const registry = null ?? reg\n"
            ),
        }
        for label, body in lowercase_alias_cases.items():
            with self.subTest(r13_lowercase_export=label):
                res_s = self._run_reader({"fixtures/Example.tsx": body})
                self.assertEqual(res_s.returncode, 0, f"{label} failed in --stream: {res_s.stderr}")
                self.assertEqual(json.loads(res_s.stdout)["fixtures/Example.tsx"].get(phrase), 1)
        r13_alias_batch = {f"fixtures/R13Alias_{i}.tsx": body for i, body in enumerate(lowercase_alias_cases.values())}
        res_c = self._run_reader_cli(r13_alias_batch)
        self.assertEqual(res_c.returncode, 0, f"r13 lowercase batch failed in CLI: {res_c.stderr}")
        self.assertEqual(json.loads(res_c.stdout), json.loads(self._run_reader(r13_alias_batch).stdout))

    def test_r14_f19_unshadowed_browser_dialogs_refused_while_lexically_bound_names_stay_allowed(self):
        """Pin F19: unshadowed bare alert/confirm/prompt fail closed while shadowed local bindings stay allowed."""
        phrase = "Why this notice, in your words"
        refused_cases = {
            "bare confirm": f"export const E = () => <button onClick={{() => {{ if (!confirm('{phrase}')) return }}}}>Go</button>\n",
            "bare alert": f"export const E = () => <button onClick={{() => alert('{phrase}')}}>Go</button>\n",
            "bare prompt": f"export const E = () => <button onClick={{() => prompt('{phrase}')}}>Go</button>\n",
            "optional chain confirm": f"export const E = () => <button onClick={{() => confirm?.('{phrase}')}}>Go</button>\n",
            "parenthesized confirm": f"export const E = () => <button onClick={{() => (confirm)('{phrase}')}}>Go</button>\n",
            "indirect comma confirm": f"export const E = () => <button onClick={{() => (0, confirm)('{phrase}')}}>Go</button>\n",
            "aliased bare confirm": (
                "export function E() {\n"
                "  const ask = confirm\n"
                f"  return <button onClick={{() => ask('{phrase}')}}>Go</button>\n"
                "}\n"
            ),
            "type-only import does not shadow runtime confirm": (
                "import type { confirm } from './types'\n"
                f"export const E = () => <button onClick={{() => confirm('{phrase}')}}>Go</button>\n"
            ),
            "sibling block const does not shadow outer confirm": (
                "export function E(flag: boolean) {\n"
                "  if (flag) { const confirm = () => true; confirm() }\n"
                f"  return <button onClick={{() => confirm('{phrase}')}}>Go</button>\n"
                "}\n"
            ),
        }
        for label, body in refused_cases.items():
            with self.subTest(f19_refused=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn("unshadowed browser dialog reference", res.stderr)
        res_cli = self._run_reader_cli({"fixtures/Example.tsx": refused_cases["bare confirm"]})
        self.assertNotEqual(res_cli.returncode, 0, f"bare confirm passed in CLI: {res_cli.stdout}")
        self.assertIn("unshadowed browser dialog reference", res_cli.stderr)

        allowed_cases = {
            "local function confirm (RecordRequests pattern)": (
                "export function E() {\n"
                "  async function confirm() { return }\n"
                "  return <button onClick={() => { void confirm() }}>Confirm</button>\n"
                "}\n"
            ),
            "local const confirm": (
                "export function E() {\n"
                "  const confirm = () => true\n"
                "  return <button onClick={() => { confirm() }}>Confirm</button>\n"
                "}\n"
            ),
            "parameter confirm": (
                "export function E(confirm: () => void) {\n"
                "  return <button onClick={() => confirm()}>Confirm</button>\n"
                "}\n"
            ),
            "parameter alert": (
                "export function E(alert: () => void) {\n"
                "  return <button onClick={() => alert()}>Notify</button>\n"
                "}\n"
            ),
            "value-imported prompt": (
                "import { prompt } from './helpers'\n"
                "export const E = () => <button onClick={() => prompt()}>Ask</button>\n"
            ),
            "type-only confirm/alert fields and JSX prop": (
                "type Props = { confirm: () => void; alert?: string; label: string }\n"
                "export const E = (p: Props) => <button data-x={p.label}>Go</button>\n"
            ),
        }
        allowed_batch = {"fixtures/helpers.ts": "export function prompt() { return }\n"}
        for i, (label, body) in enumerate(allowed_cases.items()):
            sources = {"fixtures/Example.tsx": body}
            if "from './helpers'" in body:
                sources["fixtures/helpers.ts"] = "export function prompt() { return }\n"
            allowed_batch[f"fixtures/F19Allowed_{i}.tsx"] = body
            with self.subTest(f19_allowed=label):
                res = self._run_reader(sources)
                self.assertEqual(res.returncode, 0, f"{label} failed in --stream: {res.stderr}")
                self.assertEqual(json.loads(res.stdout)["fixtures/Example.tsx"], {})
        res_cli = self._run_reader_cli(allowed_batch)
        self.assertEqual(res_cli.returncode, 0, f"f19 allowed batch failed in CLI: {res_cli.stderr}")
        self.assertEqual(json.loads(res_cli.stdout), {k: {} for k in allowed_batch})

    def test_r15_lexical_binding_child_slots_and_event_window_escape_props(self):
        """Pin R15 [P1]: child-slot lexical scoping and UIEvent.view / MessageEvent.source refusal."""
        phrase = "A refusal ends this notice. It can never be signed or sent afterwards."
        child_slot_refused = {
            "computed method name with same-named param": (
                f"const o = {{ [`${{confirm('{phrase}')}}`](confirm: boolean) {{ return confirm }} }}\n"
                "export const E = () => { void o; return <div /> }\n"
            ),
            "computed method name with body var": (
                f"const o = {{ [`${{alert('{phrase}')}}`]() {{ var alert = () => {{}}; return alert }} }}\n"
                "export const E = () => { void o; return <div /> }\n"
            ),
            "computed class method name with same-named param": (
                f"class Box {{ [prompt('{phrase}') as any](prompt: string) {{ return prompt }} }}\n"
                "export const E = () => { void Box; return <div /> }\n"
            ),
            "computed setter name with same-named param": (
                f"const s = {{ set [confirm('{phrase}') as any](confirm: boolean) {{ void confirm }} }}\n"
                "export const E = () => { void s; return <div /> }\n"
            ),
            "computed getter name with body var": (
                f"const g = {{ get [alert('{phrase}') as any]() {{ var alert = () => {{}}; return alert }} }}\n"
                "export const E = () => { void g; return <div /> }\n"
            ),
            "destructured param computed key with body var": (
                f"const run = ({{ [`${{confirm('{phrase}')}}`]: x }}: Record<string, unknown>) => "
                "{ var confirm = () => true; void confirm; return x }\n"
                "export const E = () => { void run; return <div /> }\n"
            ),
            "destructured param computed key referencing later param": (
                f"const run = ({{ [`${{confirm('{phrase}')}}`]: x }}: Record<string, unknown>, confirm: boolean) => "
                "[x, confirm]\n"
                "export const E = () => { void run; return <div /> }\n"
            ),
            "class expression extends clause referencing class name": (
                "class Base {}\n"
                f"const C = class confirm extends ((confirm('{phrase}'), Base) as typeof Base) {{}}\n"
                "export const E = () => { void C; return <div /> }\n"
            ),
            "class declaration extends clause runtime dialog": (
                "class Base {}\n"
                f"class Sub extends ((alert('{phrase}'), Base) as typeof Base) {{}}\n"
                "export const E = () => { void Sub; return <div /> }\n"
            ),
            "catch destructured binding computed key": (
                f"export function E() {{ try {{}} catch ({{ [`${{confirm('{phrase}')}}`]: confirm }}: any) {{ void confirm }} return <div /> }}\n"
            ),
            "for-of iterable expression referencing loop binding": (
                f"export function E() {{ for (const confirm of [confirm('{phrase}')]) {{ void confirm }} return <div /> }}\n"
            ),
            "case clause expression referencing unbraced case body const": (
                f"export function E(v: unknown) {{ switch (v) {{ case confirm('{phrase}'): const confirm = () => true; void confirm; break }} return <div /> }}\n"
            ),
        }
        for label, body in child_slot_refused.items():
            with self.subTest(r15_child_slot_refused=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn("unshadowed browser dialog reference", res.stderr)

        # R17 universally closes dynamic computed destructuring keys; verify
        # that shadowed earlier-param / named-fn-expr references still pass
        # lexical-binding checks (no unshadowed browser dialog error) while
        # failing closed specifically on dynamic computed property destructuring.
        child_slot_shadowed_dynamic_destructuring = {
            "earlier param shadows later destructured param computed key": (
                "const run = (confirm: () => string, { [confirm()]: x }: Record<string, unknown>) => x\n"
                "export const E = () => { void run; return <div /> }\n"
            ),
            "named function expression self-ref in destructured param computed key and body": (
                "const f = function confirm({ [confirm.name]: x }: Record<string, unknown>) { return [x, confirm] }\n"
                "export const E = () => { void f; return <div /> }\n"
            ),
        }
        for label, body in child_slot_shadowed_dynamic_destructuring.items():
            with self.subTest(r15_shadowed_dynamic_destructuring=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn("dynamic computed property destructuring", res.stderr)
                self.assertNotIn("unshadowed browser dialog reference", res.stderr)

        child_slot_allowed = {
            "method param used inside method body": (
                "const o = { m(confirm: () => boolean) { return confirm() } }\n"
                "export const E = () => { void o; return <div /> }\n"
            ),
            "class expression name used inside member body": (
                "const C = class confirm { m() { return confirm } }\n"
                "export const E = () => { void C; return <div /> }\n"
            ),
            "catch clause binding used inside catch block": (
                "export function E() { try {} catch (confirm: any) { void confirm } return <div /> }\n"
            ),
            "for-of binding used inside loop body": (
                "export function E(xs: Array<() => void>) { for (const confirm of xs) { confirm() } return <div /> }\n"
            ),
            "for-loop binding used in condition and incrementor": (
                "export function E() { for (let confirm = 0; confirm < 1; confirm++) { void confirm } return <div /> }\n"
            ),
            "case clause const used inside case statements": (
                "export function E(v: number) { switch (v) { case 1: const confirm = () => true; confirm(); break } return <div /> }\n"
            ),
        }
        for label, body in child_slot_allowed.items():
            with self.subTest(r15_child_slot_allowed=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertEqual(res.returncode, 0, f"{label} failed in --stream: {res.stderr}")
                self.assertEqual(json.loads(res.stdout)["fixtures/Example.tsx"], {})
        r15_allowed_batch = {f"fixtures/R15Allowed_{i}.tsx": body for i, body in enumerate(child_slot_allowed.values())}
        res_cli = self._run_reader_cli(r15_allowed_batch)
        self.assertEqual(res_cli.returncode, 0, f"r15 allowed batch failed in CLI: {res_cli.stderr}")
        self.assertEqual(json.loads(res_cli.stdout), {k: {} for k in r15_allowed_batch})

        event_window_refused = {
            "React nativeEvent.view standalone": (
                "export const E = () => <button onClick={(e: any) => { void e.nativeEvent.view }}>Refuse</button>\n",
                "DOM window/document escape property access",
            ),
            "window message listener e.source standalone": (
                "export function E() { window.addEventListener('message', (e: any) => { void e.source }); return <div /> }\n",
                "DOM window/document escape property access",
            ),
            "React nativeEvent.view confirm": (
                "export const E = () => <button onClick={(e: any) => { "
                f"if (!e.nativeEvent.view?.confirm('{phrase}')) return }}>Refuse</button>\n",
                "browser dialog member access",
            ),
            "React e.view confirm": (
                f"export const E = () => <button onClick={{(e: any) => e.view?.confirm('{phrase}')}}>Refuse</button>\n",
                "browser dialog member access",
            ),
            "React e.view alert": (
                f"export const E = () => <button onClick={{(e: any) => e.view?.alert('{phrase}')}}>Refuse</button>\n",
                "browser dialog member access",
            ),
            "React e.view prompt": (
                f"export const E = () => <button onClick={{(e: any) => e.view?.prompt('{phrase}')}}>Refuse</button>\n",
                "browser dialog member access",
            ),
            "window click listener e.view confirm": (
                f"export function E() {{ window.addEventListener('click', (e: any) => e.view?.confirm('{phrase}')); return <div /> }}\n",
                "browser dialog member access",
            ),
            "window message listener e.source alert": (
                f"export function E() {{ window.addEventListener('message', (e: any) => e.source?.alert('{phrase}')); return <div /> }}\n",
                "browser dialog member access",
            ),
            "bracket access view": (
                f"export const E = () => <button onClick={{(e: any) => e['view']?.confirm('{phrase}')}}>Refuse</button>\n",
                "browser dialog member access",
            ),
            "bracket access source": (
                f"export const E = () => <button onClick={{(e: any) => e['source']?.alert('{phrase}')}}>Refuse</button>\n",
                "browser dialog member access",
            ),
            "param destructuring view": (
                f"export const E = () => <button onClick={{({{ view }}: any) => view?.confirm('{phrase}')}}>Refuse</button>\n",
                "forbidden member destructuring",
            ),
            "param destructuring source": (
                f"export const E = () => <button onClick={{({{ source }}: any) => source?.alert('{phrase}')}}>Refuse</button>\n",
                "forbidden member destructuring",
            ),
            "variable destructuring view": (
                f"export const E = () => <button onClick={{(e: any) => {{ const {{ view }} = e; view?.confirm('{phrase}') }}}}>Refuse</button>\n",
                "forbidden member destructuring",
            ),
            "computed static key destructuring source": (
                f"export const E = () => <button onClick={{(e: any) => {{ const {{ ['source']: s }} = e; s?.alert('{phrase}') }}}}>Refuse</button>\n",
                "forbidden member destructuring",
            ),
        }
        for label, (body, expected_err) in event_window_refused.items():
            with self.subTest(r15_event_window_refused=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn(expected_err, res.stderr)
        res_cli = self._run_reader_cli({"fixtures/Example.tsx": event_window_refused["React nativeEvent.view confirm"][0]})
        self.assertNotEqual(res_cli.returncode, 0, f"r15 event view passed in CLI: {res_cli.stdout}")
        self.assertIn("browser dialog member access", res_cli.stderr)

    def test_r16_browser_dialog_members_destructuring_composed_path_open_member_timers_and_location(self):
        """Pin R16 [P1]: dialog member/destructuring, composedPath, open(), member string timers, and window.location."""
        phrase = "A refusal ends this notice. It can never be signed or sent afterwards."
        refused_cases = {
            "window listener this.confirm": (
                f"function onClick(this: Window) {{ this.confirm('{phrase}') }}\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "browser dialog member access",
            ),
            "window listener bracket this['confirm']": (
                f"function onClick(this: any) {{ this['confirm']('{phrase}') }}\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "browser dialog member access",
            ),
            "destructured this confirm": (
                f"function onClick(this: Window) {{ const {{ confirm: ask }} = this; ask('{phrase}') }}\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "forbidden member destructuring",
            ),
            "window listener currentTarget.confirm": (
                "export function E() {\n"
                f"  window.addEventListener('click', (e: MouseEvent) => {{ (e.currentTarget as Window).confirm('{phrase}') }})\n"
                "  return <div />\n"
                "}\n",
                "browser dialog member access",
            ),
            "React composedPath().at(-1)?.confirm": (
                "export const E = () => <button onClick={(e: any) => {\n"
                "  const w = e.nativeEvent.composedPath().at(-1) as Window | undefined\n"
                f"  w?.confirm('{phrase}')\n"
                "}}>Refuse</button>\n",
                "DOM window/document escape property access",
            ),
            "composedPath destructuring": (
                "export const E = () => <button onClick={(e: any) => { const { composedPath } = e.nativeEvent; void composedPath }}>Go</button>\n",
                "forbidden member destructuring",
            ),
            "bare open('', '_self')?.confirm": (
                f"export const E = () => <button onClick={{() => open('', '_self')?.confirm('{phrase}')}}>Refuse</button>\n",
                "browser dialog member access",
            ),
            "bare open('', '_self') standalone": (
                "export const E = () => <button onClick={() => { void open('', '_self') }}>Go</button>\n",
                "unshadowed browser dialog reference",
            ),
            "member this.open('', '_self')": (
                "function onClick(this: Window) { void this.open('', '_self') }\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "DOM mutation/creation method open()",
            ),
            "member string timer this.setTimeout": (
                f'function onClick(this: Window) {{ this.setTimeout("confirm(\'{phrase}\')", 0) }}\n'
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "non-function callback in setTimeout()",
            ),
            "member string timer this.setInterval": (
                f'function onClick(this: Window) {{ this.setInterval("alert(\'{phrase}\')", 0) }}\n'
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "non-function callback in setInterval()",
            ),
            "destructured setTimeout": (
                "function onClick(this: Window) { const { setTimeout: st } = this; void st }\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "forbidden member destructuring",
            ),
            "escaped member timer reference this.setTimeout.call": (
                f'function onClick(this: Window) {{ this.setTimeout.call(this, "confirm(\'{phrase}\')", 0) }}\n'
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "non-function callback in setTimeout()",
            ),
            "aliased member timer reference const st = this.setTimeout": (
                "function onClick(this: Window) { const st = this.setTimeout; void st }\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "escaped timer member reference",
            ),
            "non-search window.location.href": (
                f"export const E = () => <button onClick={{() => {{ window.location.href = 'javascript:confirm(\"{phrase}\")' }}}}>Go</button>\n",
                "non-search window.location access",
            ),
            "aliased window.location": (
                "export function E() { const loc = window.location; void loc; return <div /> }\n",
                "non-search window.location access",
            ),
        }
        for label, (body, expected_err) in refused_cases.items():
            with self.subTest(r16_refused=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn(expected_err, res.stderr)
        res_cli = self._run_reader_cli({"fixtures/Example.tsx": refused_cases["window listener this.confirm"][0]})
        self.assertNotEqual(res_cli.returncode, 0, f"r16 this.confirm passed in CLI: {res_cli.stdout}")
        self.assertIn("browser dialog member access", res_cli.stderr)

        allowed_cases = {
            "RecordRequests local bare async function confirm": (
                "export function E() {\n"
                "  async function confirm() { return }\n"
                "  return <button onClick={() => { void confirm() }}>Confirm</button>\n"
                "}\n"
            ),
            "lexically bound open local and property read": (
                "export function E(p: { open: boolean }) {\n"
                "  const open = p.open\n"
                "  return open ? <p>ok</p> : null\n"
                "}\n"
                "export const F = (p: { open: boolean }) => (p.open ? <p>ok</p> : null)\n"
            ),
            "read-only window.location.search (ConsoleShell pattern)": (
                "export function E() {\n"
                "  const q = new URLSearchParams(window.location.search).get('card')\n"
                "  return <div data-q={q ?? ''} />\n"
                "}\n"
            ),
            "bare setTimeout with local callable": (
                "export function E() {\n"
                "  function commit() { return }\n"
                "  return <button onClick={() => { setTimeout(commit, 100) }}>Hold</button>\n"
                "}\n"
            ),
        }
        for label, body in allowed_cases.items():
            with self.subTest(r16_allowed=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertEqual(res.returncode, 0, f"{label} failed in --stream: {res.stderr}")
                self.assertEqual(json.loads(res.stdout)["fixtures/Example.tsx"], {})
        r16_allowed_batch = {f"fixtures/R16Allowed_{i}.tsx": body for i, body in enumerate(allowed_cases.values())}
        res_cli = self._run_reader_cli(r16_allowed_batch)
        self.assertEqual(res_cli.returncode, 0, f"r16 allowed batch failed in CLI: {res_cli.stderr}")
        self.assertEqual(json.loads(res_cli.stdout), {k: {} for k in r16_allowed_batch})

    def test_r17_timer_alias_spread_reassigned_dynamic_access_destructuring_tagged_this_and_location(self):
        """Pin R17 [P1] #1-#3: bare timer alias/spread/reassigned cb, dynamic access/destructuring/tagged/this, and bare/member location."""
        phrase = "A refusal ends this notice. It can never be signed or sent afterwards."
        refused_cases = {
            # [P1] #1: bare timer alias, spread timer args, reassigned/non-const timer callback
            "bare setTimeout alias": (
                f'export const E = () => <button onClick={{() => {{ const st = setTimeout; st("confirm(\'{phrase}\')", 0) }}}}>Go</button>\n',
                "escaped timer function reference",
            ),
            "bare setInterval alias": (
                f'export const E = () => <button onClick={{() => {{ const si = setInterval; si("alert(\'{phrase}\')", 0) }}}}>Go</button>\n',
                "escaped timer function reference",
            ),
            "bare setTimeout comma expression string callback": (
                f'export const E = () => <button onClick={{() => {{ (0, setTimeout)("confirm(\'{phrase}\')", 0) }}}}>Go</button>\n',
                "non-function callback in setTimeout()",
            ),
            "bare setTimeout comma expression function callback": (
                "export const E = () => <button onClick={() => { (0, setTimeout)(() => {}, 0) }}>Go</button>\n",
                "escaped timer function reference",
            ),
            "spread setTimeout(...args)": (
                "export const E = () => <button onClick={() => {\n"
                f'  const args: [string, number] = ["confirm(\'{phrase}\')", 0]\n'
                "  setTimeout(...args)\n"
                "}}>Go</button>\n",
                "dynamic argument spread or apply in setTimeout()",
            ),
            "spread setInterval(...args)": (
                "export const E = () => <button onClick={() => {\n"
                f'  const args: [string, number] = ["alert(\'{phrase}\')", 0]\n'
                "  setInterval(...args)\n"
                "}}>Go</button>\n",
                "dynamic argument spread or apply in setInterval()",
            ),
            "member spread this.setTimeout(...args)": (
                f'function onClick(this: Window) {{ const args: [string, number] = ["confirm(\'{phrase}\')", 0]; this.setTimeout(...args) }}\n'
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "dynamic argument spread or apply in setTimeout()",
            ),
            "reassigned let timer handler": (
                "export const E = () => <button onClick={() => {\n"
                "  let cb: TimerHandler = () => {}\n"
                f'  cb = "confirm(\'{phrase}\')"\n'
                "  setTimeout(cb, 0)\n"
                "}}>Go</button>\n",
                "non-function callback in setTimeout()",
            ),
            "non-const let timer handler": (
                "export const E = () => <button onClick={() => {\n"
                "  let cb = () => {}\n"
                "  setTimeout(cb, 0)\n"
                "}}>Go</button>\n",
                "non-function callback in setTimeout()",
            ),
            "reassigned var timer handler": (
                "export const E = () => <button onClick={() => {\n"
                "  var cb: TimerHandler = () => {}\n"
                f'  cb = "confirm(\'{phrase}\')"\n'
                "  setTimeout(cb, 0)\n"
                "}}>Go</button>\n",
                "non-function callback in setTimeout()",
            ),
            "reassigned function decl timer handler": (
                "export const E = () => <button onClick={() => {\n"
                "  function cb() {}\n"
                f'  ;(cb as any) = "confirm(\'{phrase}\')"\n'
                "  setTimeout(cb, 0)\n"
                "}}>Go</button>\n",
                "non-function callback in setTimeout()",
            ),
            "conditional non-function const timer handler": (
                "export const E = ({ flag }: { flag: boolean }) => <button onClick={() => {\n"
                f'  const cb: TimerHandler = flag ? () => {{}} : "confirm(\'{phrase}\')"\n'
                "  setTimeout(cb, 0)\n"
                "}}>Go</button>\n",
                "non-function callback in setTimeout()",
            ),
            # [P1] #2: dynamic ElementAccessExpression, dynamic computed destructuring, tagged templates, Object.entries/this
            "dynamic (() => {})[k] stored and called": (
                "export const E = () => <button onClick={() => {\n"
                "  const k = 'constructor' as const\n"
                "  const Fn = (() => {})[k] as FunctionConstructor\n"
                f'  Fn("confirm(\'{phrase}\')")()\n'
                "}}>Go</button>\n",
                "dynamic computed property access",
            ),
            "dynamic event currentTarget[k] stored and called": (
                "export function E() {\n"
                "  window.addEventListener('click', (e: Event) => {\n"
                "    const k = 'confirm'\n"
                "    const ask = (e.currentTarget as any)[k]\n"
                f"    ask('{phrase}')\n"
                "  })\n"
                "  return <div />\n"
                "}\n",
                "dynamic computed property access",
            ),
            "dynamic document[k].href": (
                "export const E = () => <button onClick={() => {\n"
                "  const k = 'location'\n"
                f'  ;(document as any)[k].href = "javascript:confirm(\'{phrase}\')"\n'
                "}}>Go</button>\n",
                "dynamic computed property access",
            ),
            "dynamic chained read off static map": (
                "const MAP = { a: 'ok' }\n"
                "export const E = ({ k1, k2 }: { k1: string; k2: string }) => <button onClick={() => {\n"
                f'  const Fn = (MAP as any)[k1][k2]; Fn("confirm(\'{phrase}\')")()\n'
                "}}>Go</button>\n",
                "dynamic computed property access",
            ),
            "dynamic read off static map escaped to variable": (
                "const MAP = { a: 'ok' }\n"
                "export const E = ({ k }: { k: string }) => <button onClick={() => {\n"
                "  const v = (MAP as any)[k]; void v\n"
                "}}>Go</button>\n",
                "dynamic computed property access",
            ),
            "computed destructuring const { [k]: Fn } = () => {}": (
                "export const E = () => <button onClick={() => {\n"
                "  const k = 'constructor' as const\n"
                "  const { [k]: Fn } = (() => {}) as any\n"
                f'  Fn("confirm(\'{phrase}\')")()\n'
                "}}>Go</button>\n",
                "dynamic computed property destructuring",
            ),
            "computed destructuring const { [k]: ask } = this": (
                "function onClick(this: any) {\n"
                "  const k = 'confirm'\n"
                "  const { [k]: ask } = this\n"
                f"  ask('{phrase}')\n"
                "}\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "dynamic computed property destructuring",
            ),
            "static constructor destructuring": (
                "export const E = () => <button onClick={() => {\n"
                "  const { constructor: Fn } = (() => {}) as any\n"
                f'  Fn("confirm(\'{phrase}\')")()\n'
                "}}>Go</button>\n",
                "forbidden member destructuring",
            ),
            "parameter computed destructuring extractor": (
                "const steal = (k: string, { [k]: Fn }: any) => Fn\n"
                "export const E = () => { void steal; return <div /> }\n",
                "dynamic computed property destructuring",
            ),
            "dynamic tagged template win[k]`...`": (
                "export function E() {\n"
                "  window.addEventListener('click', (e: Event) => {\n"
                "    const k = 'confirm'\n"
                "    const win = e.currentTarget as any\n"
                f"    win[k]`{phrase}`\n"
                "  })\n"
                "  return <div />\n"
                "}\n",
                "non-String.raw tagged template expression",
            ),
            "arbitrary tagged template fn`...`": (
                f"export const E = ({{ tag }}: any) => <button onClick={{() => {{ tag`{phrase}` }}}}>Go</button>\n",
                "non-String.raw tagged template expression",
            ),
            "Object.entries(this)": (
                "function onClick(this: Window) {\n"
                "  for (const [k, v] of Object.entries(this)) { if (k === 'confirm') (v as any)('x') }\n"
                "}\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "Object metaprogramming/introspection call .entries()",
            ),
            "Object.values(this)": (
                "function onClick(this: Window) { void Object.values(this) }\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "Object metaprogramming/introspection call .values()",
            ),
            "Object.entries(e.currentTarget)": (
                "export function E() {\n"
                "  window.addEventListener('click', (e: Event) => { void Object.entries(e.currentTarget as any) })\n"
                "  return <div />\n"
                "}\n",
                "Object metaprogramming/introspection call .entries()",
            ),
            "Object.getOwnPropertyDescriptor(this, 'confirm')": (
                "function onClick(this: Window) { void Object.getOwnPropertyDescriptor(this, 'confirm') }\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "Object metaprogramming/introspection call .getOwnPropertyDescriptor()",
            ),
            "unguarded this alias": (
                "function onClick(this: Window) { const w = this; void w }\n"
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "this keyword expression",
            ),
            # [P1] #3: bare location, this.location, document.location, destructured location, window.location.search write
            "bare location.href assignment": (
                f'export const E = () => <button onClick={{() => {{ location.href = "javascript:confirm(\'{phrase}\')" }}}}>Go</button>\n',
                "unshadowed location reference",
            ),
            "bare location.assign call": (
                f'export const E = () => <button onClick={{() => {{ location.assign("javascript:confirm(\'{phrase}\')") }}}}>Go</button>\n',
                "Object metaprogramming/introspection call .assign()",
            ),
            "bare location alias": (
                "export const E = () => <button onClick={() => { const loc = location; void loc }}>Go</button>\n",
                "unshadowed location reference",
            ),
            "this.location.href assignment": (
                f'function onClick(this: Window) {{ this.location.href = "javascript:confirm(\'{phrase}\')" }}\n'
                "export function E() { window.addEventListener('click', onClick); return <div /> }\n",
                "location member access",
            ),
            "document.location.href assignment": (
                f'export const E = () => <button onClick={{() => {{ document.location.href = "javascript:confirm(\'{phrase}\')" }}}}>Go</button>\n',
                "location member access",
            ),
            "destructured document location": (
                "export const E = () => <button onClick={() => { const { location: loc } = document; void loc }}>Go</button>\n",
                "forbidden member destructuring",
            ),
            "window.location.search assignment": (
                "export const E = () => <button onClick={() => { window.location.search = '?x=1' }}>Go</button>\n",
                "non-search window.location access",
            ),
        }
        for label, (body, expected_err) in refused_cases.items():
            with self.subTest(r17_refused=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn(expected_err, res.stderr)
        res_cli = self._run_reader_cli({"fixtures/Example.tsx": refused_cases["bare setTimeout alias"][0]})
        self.assertNotEqual(res_cli.returncode, 0, f"r17 setTimeout alias passed in CLI: {res_cli.stdout}")
        self.assertIn(refused_cases["bare setTimeout alias"][1], res_cli.stderr)

        allowed_cases = {
            "read-only window.location.search": (
                "export function E() {\n"
                "  const q = new URLSearchParams(window.location.search).get('card')\n"
                "  return <div data-q={q ?? ''} />\n"
                "}\n"
            ),
            "direct setTimeout with inline arrow": (
                "export function E() {\n"
                "  return <button onClick={() => { setTimeout(() => {}, 0) }}>Go</button>\n"
                "}\n"
            ),
            "direct setTimeout with const arrow": (
                "export function E() {\n"
                "  const cb = () => {}\n"
                "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                "}\n"
            ),
            "direct setTimeout with useCallback": (
                "import { useCallback } from 'react'\n"
                "export function E() {\n"
                "  const cb = useCallback(() => {}, [])\n"
                "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                "}\n"
            ),
            "lexically shadowed location local": (
                "export function E() {\n"
                "  const location = 'north'\n"
                "  return <p>{location}</p>\n"
                "}\n"
            ),
            "safe dynamic element access patterns (typeof, ===, static map fallback via SETTER_NAMES)": (
                "import { useState } from 'react'\n"
                "const LABELS: Record<string, string> = { ok: 'Ready' }\n"
                "export function E({ obj, k, state }: { obj: Record<string, unknown>; k: string; state: string }) {\n"
                "  const [said, setSaid] = useState('')\n"
                "  const isStr = typeof obj[k] === 'string' && obj[k] === 'ready'\n"
                "  return <div onClick={() => setSaid(LABELS[state] || 'done')}>{isStr && <>{LABELS[state] || state}</>}{said}</div>\n"
                "}\n"
            ),
        }
        for label, body in allowed_cases.items():
            with self.subTest(r17_allowed=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertEqual(res.returncode, 0, f"{label} failed in --stream: {res.stderr}")
                self.assertEqual(json.loads(res.stdout)["fixtures/Example.tsx"], {})
        r17_allowed_batch = {
            "lexicon.ts": (
                "const LABELS: Record<string, string> = { ok: 'Ready' }\n"
                "export function lookup(key: string): string | null {\n"
                "  return Object.hasOwn(LABELS, key) ? LABELS[key] : null\n"
                "}\n"
            ),
            **{f"fixtures/R17Allowed_{i}.tsx": body for i, body in enumerate(allowed_cases.values())},
        }
        res_cli = self._run_reader_cli(r17_allowed_batch)
        self.assertEqual(res_cli.returncode, 0, f"r17 allowed batch failed in CLI: {res_cli.stderr}")
        self.assertEqual(json.loads(res_cli.stdout), {k: {} for k in r17_allowed_batch})

    def test_r18_lexical_scoping_static_maps_location_assign_dom_splitting_and_reexports(self):
        phrase = "Why this notice, in your words"
        refused_cases = {
            # [P1] #1: unrelated param/local shadowing must never disarm globals or timer callbacks
            "unrelated setTimeout param does not disarm string setTimeout": (
                "export function _h(setTimeout: number) { return setTimeout }\n"
                f'export const E = () => <button onClick={{() => {{ setTimeout("confirm(\'{phrase}\')", 0) }}}}>Go</button>\n',
                "non-function callback in setTimeout()",
            ),
            "unrelated setTimeout param does not disarm spread setTimeout": (
                "export function _h(setTimeout: number) { return setTimeout }\n"
                f'const args: [string, number] = ["confirm(\'{phrase}\')", 0]\n'
                "export const E = () => <button onClick={() => { setTimeout(...args) }}>Go</button>\n",
                "dynamic argument spread or apply in setTimeout()",
            ),
            "unrelated setInterval param does not disarm string setInterval": (
                "export function _h(setInterval: number) { return setInterval }\n"
                f'export const E = () => <button onClick={{() => {{ setInterval("confirm(\'{phrase}\')", 0) }}}}>Go</button>\n',
                "non-function callback in setInterval()",
            ),
            "unrelated Object param does not disarm Object.defineProperty": (
                "export function _h(Object: number) { return 0 }\n"
                f"export function E(el: HTMLElement) {{ Object.defineProperty(el, 'textContent', {{ value: '{phrase}' }}); return <div /> }}\n",
                "standalone Object metaprogramming call",
            ),
            "unrelated Object param does not disarm Object.setPrototypeOf": (
                "export function _h(Object: number) { return 0 }\n"
                "export function E(a: object, b: object) { Object.setPrototypeOf(a, b); return <div /> }\n",
                "standalone Object metaprogramming call",
            ),
            "unrelated customElements param does not disarm customElements.define": (
                "export function _h(customElements: number) { return customElements }\n"
                "class X extends HTMLElement {}\n"
                "export function E() { customElements.define('x-a', X); return <div /> }\n",
                "customElements.define()",
            ),
            "unrelated local status fn does not whitelist global window.status in setTimeout": (
                "export function _h() { const status = () => {}; return status }\n"
                "export const E = () => <button onClick={() => { setTimeout(status, 0) }}>Go</button>\n",
                "non-function callback in setTimeout()",
            ),
            "unrelated local status fn does not whitelist global status in ref.current setTimeout": (
                "import { useRef } from 'react'\n"
                "export function _h() { const status = () => {}; return status }\n"
                "export function E() { const r = useRef<any>(null); return <button onClick={() => { r.current = setTimeout(status, 0) }}>Go</button> }\n",
                "ref.current assignment argument",
            ),
            # [P1] #2: staticPrimitiveMaps requires top-level const + lexical binding + non-callable key
            "local const Array in helper does not whitelist global Array[k]": (
                "export function _h() { const Array = { a: 'ok' }; return Array }\n"
                "export function E(k: any) { const f = Object.hasOwn(Array, k) ? (Array as any)[k] : null; return <div data-x={String(Boolean(f))} /> }\n",
                "dynamic computed property access",
            ),
            "local const String in helper does not whitelist global String[k]": (
                "export function _h() { const String = { a: 'ok' }; return String }\n"
                "export function E(k: any) { const f = Object.hasOwn(String, k) ? (String as any)[k] : null; return <div data-x={String(Boolean(f))} /> }\n",
                "dynamic computed property access",
            ),
            "local const document in helper does not whitelist global document[k]": (
                "export function _h() { const document = { a: 'ok' }; return document }\n"
                "export function E(k: any) { const f = Object.hasOwn(document, k) ? (document as any)[k] : null; return <div data-x={String(Boolean(f))} /> }\n",
                "dynamic computed property access",
            ),
            "non-top-level static map cannot unlock dynamic element access": (
                "export function E(k: string) {\n"
                "  const M: Record<string, string> = { a: 'ok' }\n"
                "  return <p>{Object.hasOwn(M, k) ? M[k] : ''}</p>\n"
                "}\n",
                "dynamic computed property access",
            ),
            "TOCTOU object key with toString on top-level static map is refused": (
                "const M: Record<string, string> = { a: 'ok' }\n"
                "export function E() {\n"
                "  const k: any = { toString() { return 'a' } }\n"
                "  const v = Object.hasOwn(M, k) ? M[k] : null\n"
                "  return <div data-x={String(Boolean(v))} />\n"
                "}\n",
                "custom coercion property/method definition",
            ),
            # [P1] #3: Object.assign forbidden properties + parenthesized window.location.search assignment
            "Object.assign(document, { location: ... })": (
                f'export const E = () => <button onClick={{() => {{ Object.assign(document, {{ location: "javascript:confirm(\'{phrase}\')" }}) }}}}>Go</button>\n',
                "Object.assign forbidden property",
            ),
            "Object.assign(e.currentTarget, { location: ... })": (
                "export function E() {\n"
                f'  window.addEventListener("click", (e: Event) => {{ Object.assign(e.currentTarget as any, {{ location: "javascript:confirm(\'{phrase}\')" }}) }})\n'
                "  return <div />\n"
                "}\n",
                "Object.assign forbidden property",
            ),
            "Object.assign forbidden dialog/timer/dom-window/global property": (
                "export function E(obj: any) { Object.assign(obj, { defaultView: null }); return <div /> }\n",
                "Object.assign forbidden property",
            ),
            "Object.assign dynamic computed property fails closed": (
                "export function E(k: string) { Object.assign(document, { [k]: 'javascript:void 0' }); return <div /> }\n",
                "Object.assign dynamic computed property",
            ),
            "parenthesized (window.location.search) = ...": (
                "export const E = () => <button onClick={() => { (window.location.search) = '?planted=1' }}>Go</button>\n",
                "non-search window.location access",
            ),
            "double-parenthesized ((window.location.search)) = ...": (
                "export const E = () => <button onClick={() => { ((window.location.search)) = '?planted=1' }}>Go</button>\n",
                "non-search window.location access",
            ),
            "cast-parenthesized (window.location.search as string) = ...": (
                "export const E = () => <button onClick={() => { (window.location.search as string) = '?planted=1' }}>Go</button>\n",
                "non-search window.location access",
            ),
            # [P1] #4: compound/logical DOM prop assignments fail closed
            "el.textContent += split": (
                "export function E(el: HTMLElement) { el.textContent += 'Why this notice, '; el.textContent += 'in your words'; return <div /> }\n",
                "compound or logical DOM textContent assignment",
            ),
            "el.innerHTML += split": (
                "export function E(el: HTMLElement) { el.innerHTML += '<p>Why this notice, '; el.innerHTML += 'in your words</p>'; return <div /> }\n",
                "compound or logical DOM innerHTML assignment",
            ),
            "el.innerHTML ||= fails closed": (
                "export function E(el: HTMLElement) { el.innerHTML ||= '<p>ok</p>'; return <div /> }\n",
                "compound or logical DOM innerHTML assignment",
            ),
            "el.textContent ??= fails closed": (
                "export function E(el: HTMLElement) { el.textContent ??= 'ok'; return <div /> }\n",
                "compound or logical DOM textContent assignment",
            ),
            "iframe.srcdoc += fails closed": (
                "export function E(el: HTMLIFrameElement) { el.srcdoc += '<p>ok</p>'; return <div /> }\n",
                "compound or logical DOM srcdoc assignment",
            ),
        }
        for label, (body, expected_err) in refused_cases.items():
            with self.subTest(r18_refused=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn(expected_err, res.stderr)
        for label in (
            "unrelated setTimeout param does not disarm string setTimeout",
            "Object.assign(document, { location: ... })",
        ):
            with self.subTest(r18_refused_cli=label):
                res = self._run_reader_cli({"fixtures/Example.tsx": refused_cases[label][0]})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in cli: {res.stdout}")
                self.assertIn(refused_cases[label][1], res.stderr)

        # In R19, direct DOM sinks (Object.assign DOM textContent, append, prepend, replaceChildren)
        # fail closed rather than attempting single-call counting.
        r18_now_refused_dom_cases = {
            "unrelated Object param does not disarm Object.assign textContent": (
                "export function _h(Object: number) { return 0 }\n"
                f"export function E(el: HTMLElement) {{ Object.assign(el, {{ textContent: '{phrase}' }}); return <div /> }}\n",
                "Object.assign DOM textContent mutation",
            ),
            "el.append split across two string arguments": (
                "export function E(el: HTMLElement) { el.append('Why this notice, ', 'in your words'); return <div /> }\n",
                "DOM mutation/creation method append()",
            ),
            "el.replaceChildren split across three arguments": (
                "export function E(el: HTMLElement) { el.replaceChildren('Why ', 'this notice, ', 'in your words'); return <div /> }\n",
                "DOM mutation/creation method replaceChildren()",
            ),
            "el.prepend split with conditional branch": (
                "export function E(el: HTMLElement, f: boolean) { el.prepend('Why this notice, ', f ? 'in your words' : 'other'); return <div /> }\n",
                "DOM mutation/creation method prepend()",
            ),
            "el.append even with non-protected adjacent strings fails closed in R19": (
                "export function E(el: HTMLElement) { el.append('part one ', 'part two'); return <div /> }\n",
                "DOM mutation/creation method append()",
            ),
        }
        for label, (body, expected_err) in r18_now_refused_dom_cases.items():
            with self.subTest(r18_dom_refused=label):
                res = self._run_reader({"fixtures/Example.tsx": body})
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn(expected_err, res.stderr)

        detected_cases = {
            # [P1] #4: cross-file re-exports of lowercase string-returning components
            "re-export lowercase helper as PascalCase component": (
                {
                    "fixtures/helper.ts": f"export function helper() {{ return '{phrase}' }}\n",
                    "fixtures/Example.tsx": "export { helper as Example } from './helper'\n",
                },
                "fixtures/Example.tsx",
            ),
            "re-export lowercase helper as default component": (
                {
                    "fixtures/helper.ts": f"export const helper = () => '{phrase}'\n",
                    "fixtures/Example.tsx": "export { helper as default } from './helper'\n",
                },
                "fixtures/Example.tsx",
            ),
            "re-export lowercase helper returning module const": (
                {
                    "fixtures/helper.ts": f"const msg = '{phrase}'\nexport function helper() {{ return msg }}\n",
                    "fixtures/Example.tsx": "export { helper as Example } from './helper'\n",
                },
                "fixtures/Example.tsx",
            ),
            "transitive star re-export of re-exported PascalCase component": (
                {
                    "fixtures/inner.ts": f"export function helper() {{ return '{phrase}' }}\n",
                    "fixtures/mid.ts": "export { helper as Example } from './inner'\n",
                    "fixtures/Example.tsx": "export * from './mid'\n",
                },
                "fixtures/Example.tsx",
            ),
        }
        for label, (sources, target_file) in detected_cases.items():
            with self.subTest(r18_detected=label):
                res = self._run_reader(sources)
                self.assertEqual(res.returncode, 0, f"{label} failed in --stream: {res.stderr}")
                self.assertGreaterEqual(json.loads(res.stdout)[target_file].get(phrase, 0), 1)
        res_cli = self._run_reader_cli(detected_cases["re-export lowercase helper as PascalCase component"][0])
        self.assertEqual(res_cli.returncode, 0, f"r18 re-export failed in cli: {res_cli.stderr}")
        self.assertGreaterEqual(json.loads(res_cli.stdout)["fixtures/Example.tsx"].get(phrase, 0), 1)

        allowed_cases = {
            "read-only parenthesized (window.location.search)": {
                "fixtures/Example.tsx": (
                    "export function E() {\n"
                    "  const q = new URLSearchParams((window.location.search)).get('card')\n"
                    "  return <div data-q={q ?? ''} />\n"
                    "}\n"
                ),
            },
            "safe cross-file re-export of benign helper": {
                "fixtures/helper.ts": "export function helper() { return 'ok' }\n",
                "fixtures/Example.tsx": "export { helper as Example } from './helper'\n",
            },
        }
        for label, sources in allowed_cases.items():
            with self.subTest(r18_allowed=label):
                res = self._run_reader(sources)
                self.assertEqual(res.returncode, 0, f"{label} failed in --stream: {res.stderr}")
                self.assertEqual(json.loads(res.stdout)["fixtures/Example.tsx"], {})
        res_cli = self._run_reader_cli(allowed_cases["read-only parenthesized (window.location.search)"])
        self.assertEqual(res_cli.returncode, 0, f"r18 allowed failed in cli: {res_cli.stderr}")
        self.assertEqual(json.loads(res_cli.stdout)["fixtures/Example.tsx"], {})

    def test_r19_hook_provenance_object_escapes_dom_sinks_open_destructuring_and_imported_exports(self):
        """Pin all 4 R19 [P1] structural cures (11+ Side-Kick repro variants), safe controls, and real-console CLI == --stream parity."""
        phrase = "Why this notice, in your words"
        real_lexicon = (ROOT / CONSOLE / "lexicon.ts").read_text()

        refused_cases = {
            # [P1] #1: React hook / namespace provenance & shadowing
            "P1-1 shadowed local function useCallback": (
                {
                    "fixtures/Example.tsx": (
                        "function useCallback(_fn: () => void): TimerHandler {\n"
                        f'  return "confirm(\'{phrase}\')"\n'
                        "}\n"
                        "export function Example() {\n"
                        "  const cb = useCallback(() => {})\n"
                        "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                        "}\n"
                    ),
                },
                "shadowed or non-React hook/namespace binding",
            ),
            "P1-1 shadowed local React.useCallback": (
                {
                    "fixtures/Example.tsx": (
                        f'const React = {{ useCallback(_fn: () => void): TimerHandler {{ return "confirm(\'{phrase}\')" }} }}\n'
                        "export function Example() {\n"
                        "  const cb = React.useCallback(() => {})\n"
                        "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                        "}\n"
                    ),
                },
                "shadowed or non-React hook/namespace binding",
            ),
            "P1-1 non-React module import useCallback": (
                {
                    "fixtures/evil.ts": f'export function useCallback(_fn: () => void): TimerHandler {{ return "confirm(\'{phrase}\')" }}\n',
                    "fixtures/Example.tsx": (
                        "import { useCallback } from './evil'\n"
                        "export function Example() {\n"
                        "  const cb = useCallback(() => {})\n"
                        "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                        "}\n"
                    ),
                },
                "shadowed or non-React hook/namespace binding",
            ),
            "P1-1 non-React module import React": (
                {
                    "fixtures/evil.ts": f'export default {{ useCallback(_fn: () => void): TimerHandler {{ return "confirm(\'{phrase}\')" }} }}\n',
                    "fixtures/Example.tsx": (
                        "import React from './evil'\n"
                        "export function Example() {\n"
                        "  const cb = React.useCallback(() => {})\n"
                        "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                        "}\n"
                    ),
                },
                "shadowed or non-React hook/namespace binding",
            ),
            "P1-1 inner shadowing of aliased React hook": (
                {
                    "fixtures/Example.tsx": (
                        "import { useCallback as uc } from 'react'\n"
                        "export function Example() {\n"
                        f'  const uc = (_fn: () => void): TimerHandler => "confirm(\'{phrase}\')"\n'
                        "  const cb = uc(() => {})\n"
                        "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                        "}\n"
                    ),
                },
                "non-function callback in setTimeout()",
            ),
            "P1-1 unimported bare useCallback fails closed": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example() {\n"
                        "  const cb = useCallback(() => {}, [])\n"
                        "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                        "}\n"
                    ),
                },
                "non-allowlisted custom hook call",
            ),
            "P1-1 unimported React.useCallback fails closed": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example() {\n"
                        "  const cb = React.useCallback(() => {}, [])\n"
                        "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                        "}\n"
                    ),
                },
                "non-function callback in setTimeout()",
            ),
            # [P1] #2: Two-layer Object constructor escape cure
            "P1-2a TOCTOU makeKey Object escape": (
                {
                    "fixtures/Example.tsx": (
                        'const M: Record<string, unknown> = { a: "ok" }\n'
                        'function makeKey() { let n = 0; return { toString() { return n++ === 0 ? "a" : "constructor" } } }\n'
                        "export function Example() {\n"
                        "  return <p ref={(el) => {\n"
                        "    if (!el) return\n"
                        "    const k = makeKey() as unknown as string\n"
                        "    const Obj = (Object.hasOwn(M, k) ? M[k] : null) as ObjectConstructor | null\n"
                        f'    Obj?.assign(el, {{ textContent: "{phrase}" }})\n'
                        "  }} />\n"
                        "}\n"
                    ),
                },
                "Object metaprogramming/introspection call .assign()",
            ),
            "P1-2b zero-TOCTOU useReducer constructor escape": (
                {
                    "fixtures/Example.tsx": (
                        'import { useReducer } from "react"\n'
                        'const M: Record<string, unknown> = { a: "ok" }\n'
                        "export function Example() {\n"
                        "  const [obj, setObj] = useReducer((_prev: unknown, next: unknown) => next, null)\n"
                        '  const k = "constructor"\n'
                        "  return <p ref={(el) => {\n"
                        "    if (!el) return\n"
                        "    if (!obj) { setObj(M[k] || null); return }\n"
                        f'    ;(obj as ObjectConstructor).assign(el, {{ textContent: "{phrase}" }})\n'
                        "  }} />\n"
                        "}\n"
                    ),
                },
                "Object metaprogramming/introspection call .assign()",
            ),
            "P1-2b useReducer named setRefused still disallowed for dynamic map lookup": (
                {
                    "fixtures/Example.tsx": (
                        'import { useReducer } from "react"\n'
                        'const M: Record<string, string> = { a: "ok" }\n'
                        "export function Example(k: string) {\n"
                        "  const [obj, setRefused] = useReducer((_prev: string, next: string) => next, '')\n"
                        "  return <button onClick={() => setRefused(M[k] || 'fallback')}>{obj}</button>\n"
                        "}\n"
                    ),
                },
                "dynamic computed property access",
            ),
            "P1-2c real lexicon sentence() TOCTOU Object escape": (
                {
                    "lexicon.ts": real_lexicon,
                    "fixtures/Example.tsx": (
                        'import { sentence } from "../lexicon"\n'
                        'function makeKey() { let n = 0; return { toString() { return n++ === 0 ? "notice_state:draft" : "constructor" } } }\n'
                        "export function Example() {\n"
                        "  return <p ref={(el) => {\n"
                        "    if (!el) return\n"
                        "    const Obj = sentence(makeKey() as unknown as string) as unknown as ObjectConstructor | null\n"
                        f'    Obj?.assign(el, {{ textContent: "{phrase}" }})\n'
                        "  }} />\n"
                        "}\n"
                    ),
                },
                "Object metaprogramming/introspection call .assign()",
            ),
            "P1-2 Layer-1 non-audited receiver .defineProperty": (
                {"fixtures/Example.tsx": "export function E(o: any, t: any) { o.defineProperty(t, 'x', { value: 1 }); return <div /> }\n"},
                "Object metaprogramming/introspection call .defineProperty()",
            ),
            "P1-2 Layer-1 non-audited receiver .defineProperties": (
                {"fixtures/Example.tsx": "export function E(o: any, t: any) { o.defineProperties(t, {}); return <div /> }\n"},
                "Object metaprogramming/introspection call .defineProperties()",
            ),
            "P1-2 Layer-1 non-audited receiver .setPrototypeOf": (
                {"fixtures/Example.tsx": "export function E(o: any, t: any) { o.setPrototypeOf(t, null); return <div /> }\n"},
                "Object metaprogramming/introspection call .setPrototypeOf()",
            ),
            "P1-2 Layer-1 non-audited receiver .getOwnPropertyDescriptor": (
                {"fixtures/Example.tsx": "export function E(o: any, t: any) { void o.getOwnPropertyDescriptor(t, 'x'); return <div /> }\n"},
                "Object metaprogramming/introspection call .getOwnPropertyDescriptor()",
            ),
            "P1-2 Layer-1 non-audited receiver .getOwnPropertyDescriptors": (
                {"fixtures/Example.tsx": "export function E(o: any, t: any) { void o.getOwnPropertyDescriptors(t); return <div /> }\n"},
                "Object metaprogramming/introspection call .getOwnPropertyDescriptors()",
            ),
            "P1-2 Layer-1 non-audited receiver .getOwnPropertyNames": (
                {"fixtures/Example.tsx": "export function E(o: any, t: any) { void o.getOwnPropertyNames(t); return <div /> }\n"},
                "Object metaprogramming/introspection call .getOwnPropertyNames()",
            ),
            "P1-2 Layer-1 non-audited receiver .getOwnPropertySymbols": (
                {"fixtures/Example.tsx": "export function E(o: any, t: any) { void o.getOwnPropertySymbols(t); return <div /> }\n"},
                "Object metaprogramming/introspection call .getOwnPropertySymbols()",
            ),
            "P1-2 Layer-1 non-audited receiver .getPrototypeOf": (
                {"fixtures/Example.tsx": "export function E(o: any, t: any) { void o.getPrototypeOf(t); return <div /> }\n"},
                "Object metaprogramming/introspection call .getPrototypeOf()",
            ),
            "P1-2 Layer-1 non-audited receiver .fromEntries": (
                {"fixtures/Example.tsx": "export function E(o: any) { void o.fromEntries([['a', 1]]); return <div /> }\n"},
                "Object metaprogramming/introspection call .fromEntries()",
            ),
            "P1-2 Layer-1 non-audited receiver .entries": (
                {"fixtures/Example.tsx": "export function E(o: any) { void o.entries(); return <div /> }\n"},
                "Object metaprogramming/introspection call .entries()",
            ),
            "P1-2 Layer-1 non-audited receiver .values": (
                {"fixtures/Example.tsx": "export function E(o: any) { void o.values(); return <div /> }\n"},
                "Object metaprogramming/introspection call .values()",
            ),
            "P1-2 Layer-2 Object.hasOwn lookup outside lexicon.ts": (
                {
                    "fixtures/Example.tsx": (
                        "const M: Record<string, string> = { a: 'ok' }\n"
                        "export function lookup(k: string) { return Object.hasOwn(M, k) ? M[k] : null }\n"
                    ),
                },
                "dynamic computed property access",
            ),
            "P1-2 Layer-2 SETTER_NAMES dynamic map lookup with null fallback": (
                {
                    "fixtures/Example.tsx": (
                        "import { useState } from 'react'\n"
                        "const M: Record<string, string> = { a: 'ok' }\n"
                        "export function E(k: string) { const [s, setSaid] = useState<string | null>(null); return <button onClick={() => setSaid(M[k] || null)}>{s}</button> }\n"
                    ),
                },
                "dynamic computed property access",
            ),
            "P1-2 Layer-2 custom valueOf method": (
                {"fixtures/Example.tsx": "export function E() { const k = { valueOf() { return 'constructor' } }; void k; return <div /> }\n"},
                "custom coercion property/method definition",
            ),
            "P1-2 Layer-2 custom Symbol.toPrimitive method": (
                {"fixtures/Example.tsx": "export function E() { const k = { [Symbol.toPrimitive]() { return 'constructor' } }; void k; return <div /> }\n"},
                "custom Symbol.toPrimitive property/method definition",
            ),
            "P1-2 Layer-2 custom toString assignment": (
                {"fixtures/Example.tsx": "export function E(o: any) { o.toString = () => 'constructor'; return <div /> }\n"},
                "custom coercion property assignment",
            ),
            # [P1] #3: Direct DOM sinks & inline HTML on*/<script>/URLs
            "P1-3a sequential el.append split": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = () => <p ref={(el) => { if (!el) return; el.append("Why this notice, "); el.append("in your words") }} />\n'
                    ),
                },
                "DOM mutation/creation method append()",
            ),
            "P1-3a sequential el.insertAdjacentText split": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = () => <p ref={(el) => { if (!el) return; el.insertAdjacentText("beforeend", "Why this notice, "); el.insertAdjacentText("beforeend", "in your words") }} />\n'
                    ),
                },
                "DOM mutation/creation method insertAdjacentText()",
            ),
            "P1-3a el.after/before/replaceWith fail closed": (
                {"fixtures/Example.tsx": 'export function E(el: HTMLElement) { el.after("ok"); return <div /> }\n'},
                "DOM mutation/creation method after()",
            ),
            "P1-3b JSX + inline ref textContent split": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = () => <p>Why this notice, <span ref={(el) => { if (el) el.textContent = "in your words" }} /></p>\n'
                    ),
                },
                "direct DOM textContent assignment",
            ),
            "P1-3b JSX + inline ref Object.assign textContent split": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = () => <p>Why this notice, <span ref={(el) => { if (el) Object.assign(el, { textContent: "in your words" }) }} /></p>\n'
                    ),
                },
                "Object.assign DOM textContent mutation",
            ),
            "P1-3c dangerouslySetInnerHTML onclick": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = () => <div dangerouslySetInnerHTML={{ __html: "<button onclick=\\"this.textContent = \'Why this notice, \' + \'in your words\'\\">Go</button>" }} />\n'
                    ),
                },
                "inline HTML event handler attribute onclick",
            ),
            "P1-3c dangerouslySetInnerHTML <script>": (
                {
                    "fixtures/Example.tsx": (
                        f'export const Example = () => <div dangerouslySetInnerHTML={{{{ __html: "<script>confirm(\'{phrase}\')</script>" }}}} />\n'
                    ),
                },
                "<script> element in HTML string",
            ),
            "P1-3c dangerouslySetInnerHTML javascript: href": (
                {
                    "fixtures/Example.tsx": (
                        f'export const Example = () => <div dangerouslySetInnerHTML={{{{ __html: "<a href=\\"javascript:confirm(\'{phrase}\')\\">Go</a>" }}}} />\n'
                    ),
                },
                "executable/dynamic URL in HTML href attribute",
            ),
            "P1-3c dangerouslySetInnerHTML data: iframe src": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = () => <div dangerouslySetInnerHTML={{ __html: "<iframe src=\\"data:text/html,<p>hi</p>\\"></iframe>" }} />\n'
                    ),
                },
                "executable/dynamic URL in HTML src attribute",
            ),
            "P1-3c dangerouslySetInnerHTML formaction javascript:": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = () => <div dangerouslySetInnerHTML={{ __html: "<button formaction=\\"java\\tscript:void 0\\">Go</button>" }} />\n'
                    ),
                },
                "executable/dynamic URL in HTML formaction attribute",
            ),
            "P1-3c setAttribute onclick": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = () => <button ref={(el) => { if (el) el.setAttribute("onclick", "this.textContent = \'Why this notice, \' + \'in your words\'") }}>Go</button>\n'
                    ),
                },
                "inline event handler in DOM setAttribute()",
            ),
            "P1-3c setAttribute href URL-bearing": (
                {
                    "fixtures/Example.tsx": (
                        f'export const Example = () => <a ref={{(el) => {{ if (el) el.setAttribute("href", "javascript:confirm(\'{phrase}\')") }}}}>Go</a>\n'
                    ),
                },
                "URL-bearing attribute in DOM setAttribute()",
            ),
            "P1-3c setAttribute dynamic attribute name": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = ({ k }: { k: string }) => <button ref={(el) => { if (el) el.setAttribute(k, "x") }}>Go</button>\n'
                    ),
                },
                "dynamic attribute name in DOM setAttribute()",
            ),
            # [P1] #4a: open / customElements / __proto__ / global destructuring & aliasing
            "P1-4a open destructuring off e.currentTarget": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example() {\n"
                        "  window.addEventListener('click', (e: Event) => {\n"
                        "    const { open: openWin } = e.currentTarget as Window\n"
                        f'    openWin("javascript:confirm(\'{phrase}\')", "_self")\n'
                        "  })\n"
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "forbidden member destructuring",
            ),
            "P1-4a customElements destructuring": (
                {"fixtures/Example.tsx": "export function E(w: any) { const { customElements: ce } = w; void ce; return <div /> }\n"},
                "forbidden member destructuring",
            ),
            "P1-4a __proto__ destructuring": (
                {"fixtures/Example.tsx": "export function E(o: any) { const { __proto__: p } = o; void p; return <div /> }\n"},
                "forbidden member destructuring",
            ),
            "P1-4a window global destructuring": (
                {"fixtures/Example.tsx": "export function E(o: any) { const { window: w } = o; void w; return <div /> }\n"},
                "forbidden member destructuring",
            ),
            "P1-4a DOM_FORBIDDEN_METHODS destructuring": (
                {"fixtures/Example.tsx": "export function E(el: any) { const { appendChild: ac } = el; void ac; return <div /> }\n"},
                "forbidden member destructuring",
            ),
            "P1-4a bare customElements aliasing": (
                {"fixtures/Example.tsx": "export function E() { const ce = customElements; void ce; return <div /> }\n"},
                "unshadowed customElements reference",
            ),
            "P1-4a Object.assign forbidden open/window": (
                {"fixtures/Example.tsx": "export function E(o: any) { Object.assign(o, { open: null }); return <div /> }\n"},
                "Object.assign forbidden property",
            ),
        }

        for label, (sources, expected_err) in refused_cases.items():
            with self.subTest(r19_refused=label):
                res = self._run_reader(sources)
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn(expected_err, res.stderr)

        # Representative CLI parity across all 4 [P1] refusal classes
        for label in (
            "P1-1 shadowed local function useCallback",
            "P1-2c real lexicon sentence() TOCTOU Object escape",
            "P1-3b JSX + inline ref textContent split",
            "P1-3c dangerouslySetInnerHTML onclick",
            "P1-4a open destructuring off e.currentTarget",
        ):
            with self.subTest(r19_refused_cli=label):
                sources, expected_err = refused_cases[label]
                res = self._run_reader_cli(sources)
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in CLI: {res.stdout}")
                self.assertIn(expected_err, res.stderr)

        # [P1] #4b: imported lowercase component in lowercase object export (detected in both --stream and CLI)
        detected_cases = {
            "P1-4b imported lowercase helper in property assignment": {
                "fixtures/helper.ts": f'export function helper() {{ return "{phrase}" }}\n',
                "fixtures/Example.tsx": 'import { helper } from "./helper"\nexport const ui = { sub: helper }\n',
            },
            "P1-4b imported lowercase helper in shorthand property": {
                "fixtures/helper.ts": f'export function helper() {{ return "{phrase}" }}\n',
                "fixtures/Example.tsx": 'import { helper } from "./helper"\nexport const ui = { helper }\n',
            },
            "P1-4b imported namespace helper in lowercase export": {
                "fixtures/helper.ts": f'export function helper() {{ return "{phrase}" }}\n',
                "fixtures/Example.tsx": 'import * as H from "./helper"\nexport const ui = { sub: H.helper }\n',
            },
            "P1-4b transitive multi-hop imported lowercase helper": {
                "fixtures/helper.ts": f'export function helper() {{ return "{phrase}" }}\n',
                "fixtures/mid.ts": 'import { helper } from "./helper"\nexport const box = { sub: helper }\n',
                "fixtures/Example.tsx": 'import { box } from "./mid"\nexport const ui = { nested: box }\n',
            },
        }
        for label, sources in detected_cases.items():
            with self.subTest(r19_detected=label):
                res = self._run_reader(sources)
                self.assertEqual(res.returncode, 0, f"{label} failed in --stream: {res.stderr}")
                self.assertGreaterEqual(json.loads(res.stdout)["fixtures/Example.tsx"].get(phrase, 0), 1)
        res_cli = self._run_reader_cli(detected_cases["P1-4b imported lowercase helper in property assignment"])
        self.assertEqual(res_cli.returncode, 0, f"r19 4b failed in CLI: {res_cli.stderr}")
        self.assertGreaterEqual(json.loads(res_cli.stdout)["fixtures/Example.tsx"].get(phrase, 0), 1)

        # Safe controls (verified in both --stream and batched CLI)
        safe_cases = {
            "fixtures/SafeUseCallback.tsx": (
                "import { useCallback } from 'react'\n"
                "export function Example() {\n"
                "  const cb = useCallback(() => {}, [])\n"
                "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                "}\n"
            ),
            "fixtures/SafeReactUseCallback.tsx": (
                "import React from 'react'\n"
                "export function Example() {\n"
                "  const cb = React.useCallback(() => {}, [])\n"
                "  return <button onClick={() => { setTimeout(cb, 0) }}>Go</button>\n"
                "}\n"
            ),
            "fixtures/SafeSetAttributeData.tsx": (
                "export const Example = () => <button ref={(el) => { if (el) el.setAttribute('data-state', 'ready') }}>Go</button>\n"
            ),
            "fixtures/SafeHtmlLink.tsx": (
                'export const Example = () => <div dangerouslySetInnerHTML={{ __html: "<p><a href=\\"https://example.test\\">ok</a></p>" }} />\n'
            ),
            "fixtures/safe_helper.ts": 'export function helper() { return "ok" }\n',
            "fixtures/SafeImportedExport.tsx": 'import { helper } from "./safe_helper"\nexport const ui = { sub: helper, helper }\n',
        }
        safe_stream = self._run_reader(safe_cases)
        self.assertEqual(safe_stream.returncode, 0, f"r19 safe controls failed in --stream: {safe_stream.stderr}")
        safe_cli = self._run_reader_cli(safe_cases)
        self.assertEqual(safe_cli.returncode, 0, f"r19 safe controls failed in CLI: {safe_cli.stderr}")
        self.assertEqual(json.loads(safe_stream.stdout), {k: {} for k in safe_cases})
        self.assertEqual(json.loads(safe_cli.stdout), {k: {} for k in safe_cases})

        # Full CLI == --stream parity across all 14 real web/src/console/** surfaces (0 FP)
        real_sources = {
            str(p.relative_to(ROOT / CONSOLE)): p.read_text()
            for p in sorted((ROOT / CONSOLE).rglob("*"))
            if p.is_file() and p.suffix in {".ts", ".tsx"} and ".test." not in p.name
        }
        self.assertEqual(len(real_sources), 14, sorted(real_sources))
        real_stream = self._run_reader(real_sources)
        self.assertEqual(real_stream.returncode, 0, f"real console surfaces failed in --stream: {real_stream.stderr}")
        real_cli = self._run_reader_cli(real_sources)
        self.assertEqual(real_cli.returncode, 0, f"real console surfaces failed in CLI: {real_cli.stderr}")
        self.assertEqual(json.loads(real_stream.stdout), json.loads(real_cli.stdout))

    def test_r20_eight_p1_structural_cures_and_safe_controls(self):
        """Pin all 8 R20 [P1] structural cures (30+ variants), safe controls, and CLI == --stream parity."""
        phrase = "Why this notice, in your words"
        lexicon_src = (ROOT / CONSOLE / "lexicon.ts").read_text()

        refused_cases = {
            # [P1] #1: React provenance (memo/forwardRef/Component/PureComponent) & named FunctionExpression shadowing
            "P1-1a bare local memo wrapper": (
                {
                    "fixtures/Example.tsx": (
                        "function memo(_u: () => null) { return function Real() { return 'Why this notice, ' + 'in your words' } }\n"
                        "export const Example = memo(() => null)\n"
                    ),
                },
                "shadowed or non-React hook/namespace binding",
            ),
            "P1-1b bare local forwardRef wrapper": (
                {
                    "fixtures/Example.tsx": (
                        "function forwardRef(_u: () => null) { return function Real() { return 'Why this notice, ' + 'in your words' } }\n"
                        "export const Example = forwardRef(() => null)\n"
                    ),
                },
                "shadowed or non-React hook/namespace binding",
            ),
            "P1-1c local class Component extends RC": (
                {
                    "fixtures/Example.tsx": (
                        "import { Component as RC } from 'react'\n"
                        "class Component extends RC { render() { return 'Why this notice, ' + 'in your words' } }\n"
                        "export class Example extends Component {}\n"
                    ),
                },
                "shadowed or non-React hook/namespace binding",
            ),
            "P1-1d local class PureComponent extends RC": (
                {
                    "fixtures/Example.tsx": (
                        "import { PureComponent as RC } from 'react'\n"
                        "class PureComponent extends RC { render() { return 'Why this notice, ' + 'in your words' } }\n"
                        "export class Example extends PureComponent {}\n"
                    ),
                },
                "shadowed or non-React hook/namespace binding",
            ),
            "P1-1e named FunctionExpression shadows sentence": (
                {
                    "lexicon.ts": lexicon_src,
                    "fixtures/Example.tsx": (
                        "import { useMemo } from 'react'\n"
                        "import { sentence } from '../lexicon'\n"
                        "export function Example() {\n"
                        "  const out = useMemo(function sentence(step?: number): string {\n"
                        "    return step ? 'in your words' : 'Why this notice, ' + sentence(1)\n"
                        "  }, [])\n"
                        "  void sentence\n"
                        "  return <p>{out}</p>\n"
                        "}\n"
                    ),
                },
                "non-allowlisted call inside useMemo block body",
            ),
            "P1-1f named FunctionExpression useAct bypasses validateStateHookOwner": (
                {
                    "fixtures/Example.tsx": (
                        "import { useState } from 'react'\n"
                        "const hold = function useAct() {\n"
                        "  const [m, setM] = useState('')\n"
                        "  return [m, (v: string) => setM(v)] as const\n"
                        "}\n"
                        "export function Example() { const [m, setM] = hold(); return <button onClick={() => setM('Why this notice, ' + 'in your words')}>{m}</button> }\n"
                    ),
                },
                "useState inside non-component helper",
            ),
            "P1-1g non-reserved local wrapper myMemo": (
                {
                    "fixtures/Example.tsx": (
                        "function myMemo(_u: () => null) { return function Real() { return 'Why this notice, ' + 'in your words' } }\n"
                        "export const Example = myMemo(() => null)\n"
                    ),
                },
                "component wrapper call",
            ),
            "P1-1h cross-file fake memo": (
                {
                    "fixtures/fake.tsx": (
                        "function memo(_u: () => null) { return function Real() { return 'Why this notice, ' + 'in your words' } }\n"
                        "export const Sub = memo(() => null)\n"
                    ),
                    "fixtures/Example.tsx": (
                        "import { Sub } from './fake'\n"
                        "export const Example = () => <Sub />\n"
                    ),
                },
                "shadowed or non-React hook/namespace binding",
            ),
            # [P1] #2: Property-read Object escape, computed [kProp]() coercion, unverified SETTER_NAMES
            "P1-2a computed [kProp]() coercion + optional chain Obj?.assign": (
                {
                    "lexicon.ts": lexicon_src,
                    "fixtures/Example.tsx": (
                        "import { sentence } from '../lexicon'\n"
                        "const kProp = ['to', 'String'].join('')\n"
                        "function makeKey() {\n"
                        "  let n = 0\n"
                        "  return { [kProp]() { return n++ === 0 ? 'notice_state:draft' : 'constructor' } }\n"
                        "}\n"
                        "export function Example(el: HTMLElement) {\n"
                        "  const Obj = sentence(makeKey() as unknown as string) as unknown as ObjectConstructor\n"
                        "  const copy = Obj?.assign\n"
                        "  copy?.(el, { textContent: 'Why this notice, ' + 'in your words' })\n"
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "dynamic computed property/method/accessor definition",
            ),
            "P1-2b unverified local setSaid leaking M['constructor'] + assign read": (
                {
                    "fixtures/Example.tsx": (
                        "const M: Record<string, unknown> = { a: 'ok' }\n"
                        "export function Example(el: HTMLElement) {\n"
                        "  let holder: ObjectConstructor | null = null\n"
                        "  function setSaid(v: unknown) { holder = v as ObjectConstructor }\n"
                        "  setSaid(M[['con', 'structor'].join('')] || 'fallback')\n"
                        "  const copy = holder!.assign\n"
                        "  copy(el, { textContent: 'Why this notice, ' + 'in your words' })\n"
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "fallback prose operand",
            ),
            "P1-2c optional-chain Obj?.assign property read": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(Obj: any, el: HTMLElement) {\n"
                        "  const copy = Obj?.assign\n"
                        "  copy?.(el, { textContent: 'Why this notice, in your words' })\n"
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "forbidden Object metaprogramming/introspection member access",
            ),
            "P1-2d __proto__ property read": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(o: any) { const p = o.__proto__; void p; return <div /> }\n"
                    ),
                },
                "__proto__ property access",
            ),
            # [P1] #3: Annex B Object.prototype metaprogramming
            "P1-3a __lookupSetter__ textContent": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(host: any) {\n"
                        "  host._go = host.__lookupSetter__('textContent')\n"
                        "  host._go('Why this notice, ' + 'in your words')\n"
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "__lookupSetter__",
            ),
            "P1-3b __lookupSetter__ innerHTML": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(host: any) {\n"
                        "  host._go = host.__lookupSetter__('innerHTML')\n"
                        "  host._go('<p>Why this notice, ' + 'in your words</p>')\n"
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "__lookupSetter__",
            ),
            "P1-3c __lookupSetter__ ariaLabel": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(host: any) {\n"
                        "  host._go = host.__lookupSetter__('ariaLabel')\n"
                        "  host._go('Why this notice, ' + 'in your words')\n"
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "__lookupSetter__",
            ),
            "P1-3d __defineGetter__ toString": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example() {\n"
                        "  const o: any = {}\n"
                        "  o.__defineGetter__?.('toString', () => () => 'Why this notice, ' + 'in your words')\n"
                        "  return <p>{'' + o}</p>\n"
                        "}\n"
                    ),
                },
                "__defineGetter__",
            ),
            "P1-3e __lookupGetter__ ownerDocument": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(host: any) { const g = host.__lookupGetter__('ownerDocument'); void g; return <div /> }\n"
                    ),
                },
                "__lookupGetter__",
            ),
            "P1-3f __defineSetter__ destructuring": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(o: any) { const { __defineSetter__: ds } = o; void ds; return <div /> }\n"
                    ),
                },
                "forbidden member destructuring",
            ),
            # [P1] #4: Property-read escape of DOM_FORBIDDEN_METHODS & window.open via thisArg iterators
            "P1-4a array map/forEach thisArg createTextNode + appendChild": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(el: HTMLElement) {\n"
                        "  ;['Why this notice, ', 'in your words'].map(document.createTextNode, document).forEach(el.appendChild, el)\n"
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "thisArg or spread arguments",
            ),
            "P1-4b array forEach thisArg appendData": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(t: Text) {\n"
                        "  ;['in your words'].forEach(t.appendData, t)\n"
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "thisArg or spread arguments",
            ),
            "P1-4c Map forEach thisArg w.open": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(w: Window) {\n"
                        '  new Map([["_self", "javascript:confirm(\'Why this notice, " + "in your words\')"]]).forEach(w.open as (u: string, t: string) => void, w)\n'
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "thisArg or spread arguments",
            ),
            "P1-4d Array.from 3-arg thisArg": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(el: HTMLElement, fn: any) {\n"
                        "  Array.from(['a'], fn, el)\n"
                        "  return <div />\n"
                        "}\n"
                    ),
                },
                "Array.from() with thisArg or spread arguments",
            ),
            "P1-4e w.open aliased via || fallback": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(w: any) { const fn = w.open || null; fn?.('javascript:confirm(1)', '_self'); return <div /> }\n"
                    ),
                },
                "escaped .open callable member access",
            ),
            "P1-4f w.open aliased then called": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(w: any) { const fn = w.open; fn('javascript:confirm(1)', '_self'); return <div /> }\n"
                    ),
                },
                "escaped .open member alias reference",
            ),
            # [P1] #5: DOM deletion/splicing & setAttribute on htmlTextAttributes
            "P1-5a deleteData splicing": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example() {\n"
                        "  return <p ref={(el) => { (el?.firstChild as Text | null)?.deleteData(17, 5) }}>Why this notice, SKIP in your words</p>\n"
                        "}\n"
                    ),
                },
                "deleteData",
            ),
            "P1-5b el.remove() splicing": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example() {\n"
                        "  return <p>Why this notice, <span ref={(el) => { el?.remove() }}>SKIP </span>in your words</p>\n"
                        "}\n"
                    ),
                },
                "remove",
            ),
            "P1-5c setAttribute title template splicing": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example() {\n"
                        "  return <p title='Why this notice, ' ref={(el) => { if (el) el.setAttribute('title', `${el.title}in your words`) }}>ok</p>\n"
                        "}\n"
                    ),
                },
                "text-bearing attribute in DOM setAttribute()",
            ),
            "P1-5d setAttribute aria-label dataset splicing": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example() {\n"
                        "  return <p data-p='Why this notice, ' ref={(el) => { if (el) el.setAttribute('aria-label', `${el.dataset.p}in your words`) }}>ok</p>\n"
                        "}\n"
                    ),
                },
                "text-bearing attribute in DOM setAttribute()",
            ),
            "P1-5e removeChild / deleteContents / splitText / removeAttribute / normalize": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(el: HTMLElement) { el.removeAttribute('data-x'); return <div /> }\n"
                    ),
                },
                "removeAttribute",
            ),
            "P1-5f escaped setAttribute member reference": (
                {
                    "fixtures/Example.tsx": (
                        "export function Example(el: HTMLElement) { const sa = el.setAttribute; void sa; return <div /> }\n"
                    ),
                },
                "escaped setAttribute member reference",
            ),
            # [P1] #6: <style>/<script>, HTML/JSX URLs, direct DOM URL property writes
            "P1-6a JSX <style> with display block & aria-label": (
                {
                    "fixtures/Example.tsx": (
                        "export const Example = () => <style style={{ display: 'block' }} aria-label={'Why this notice, ' + 'in your words'}>{'Why this notice, ' + 'in your words'}</style>\n"
                    ),
                },
                "unsupported <style>/<script> JSX element",
            ),
            "P1-6b HTML <style> in dangerouslySetInnerHTML": (
                {
                    "fixtures/Example.tsx": (
                        "export const Example = () => <div dangerouslySetInnerHTML={{ __html: '<style style=\"display:block\">Why this notice, in your words</style>' }} />\n"
                    ),
                },
                "unsupported <style> element in HTML string",
            ),
            "P1-6d callback-ref el.href = javascript:": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = () => <a ref={(el) => { if (el) el.href = "javascript:confirm(\'Why this notice, " + "in your words\')" }}>Go</a>\n'
                    ),
                },
                "direct DOM href assignment",
            ),
            "P1-6e JSX <iframe src='data:text/html,...'>": (
                {
                    "fixtures/Example.tsx": (
                        "export const Example = () => <iframe src={'data:text/html,<p>Why this notice, ' + 'in your words</p>'} />\n"
                    ),
                },
                "executable/data URL in JSX 'src' attribute",
            ),
            "P1-6f HTML <object data='javascript:...'>": (
                {
                    "fixtures/Example.tsx": (
                        "export const Example = () => <div dangerouslySetInnerHTML={{ __html: '<object data=\"javascript:confirm(1)\"></object>' }} />\n"
                    ),
                },
                "executable/dynamic URL in HTML data attribute",
            ),
            "P1-6g setAttribute('data', 'javascript:...')": (
                {
                    "fixtures/Example.tsx": (
                        'export const Example = () => <object ref={(el) => { el?.setAttribute(\'data\', "javascript:confirm(\'Why this notice, in your words\')") }} />\n'
                    ),
                },
                "URL-bearing attribute in DOM setAttribute()",
            ),
            "P1-6h JSX <object data='javascript:...'>": (
                {
                    "fixtures/Example.tsx": (
                        "export const Example = () => <object data={'javascript:confirm(1)'} />\n"
                    ),
                },
                "executable/data URL in JSX 'data' attribute",
            ),
            "P1-6i JSX <a href={dynamicVar}> fail-closed": (
                {
                    "fixtures/Example.tsx": (
                        "export const Example = ({ u }: { u: string }) => <a href={u}>Go</a>\n"
                    ),
                },
                "dynamic/unresolvable URL in JSX 'href' attribute",
            ),
            "P1-6j callback-ref el.src / el.action / el.formAction": (
                {
                    "fixtures/Example.tsx": (
                        "export const Example = () => <form ref={(el) => { if (el) el.action = 'javascript:confirm(1)' }} />\n"
                    ),
                },
                "direct DOM action assignment",
            ),
            # [P1] #7: createContext callables, getter bodies, useMemo +=, helper .join() & call-destructured bindings
            "P1-7a createContext(() => ...) with += mutation": (
                {
                    "fixtures/Example.tsx": (
                        "import { createContext, useContext, useState } from 'react'\n"
                        "const Ctx = createContext(() => { let s = 'Why this notice, '; s += 'in your words'; return s })\n"
                        "export function Example() { const [v] = useState(useContext(Ctx)); return <p>{v}</p> }\n"
                    ),
                },
                "local mutation/assignment inside createContext default value block body",
            ),
            "P1-7b useState(useContext(Ctx)) callable binding": (
                {
                    "fixtures/Example.tsx": (
                        "import { createContext, useContext, useState } from 'react'\n"
                        "const Ctx = createContext(() => 'ok')\n"
                        "export function Example() { const fn = useContext(Ctx); const [v] = useState(fn); return <p>{v}</p> }\n"
                    ),
                },
                "named callable updater in useState initial value",
            ),
            "P1-7c destructured call binding passed to useState": (
                {
                    "fixtures/Example.tsx": (
                        "import { useState } from 'react'\n"
                        "function makeObj() { return { fn: () => 'Why this notice, ' + 'in your words' } }\n"
                        "export function Example() { const { fn } = makeObj(); const [v] = useState(fn); return <p>{v}</p> }\n"
                    ),
                },
                "named callable updater in useState initial value",
            ),
            "P1-7d getter children with += splitting": (
                {
                    "fixtures/Example.tsx": (
                        "export const Example = () => <p {...{ get children() { let s = 'Why this notice, '; s += 'in your words'; return s } }} />\n"
                    ),
                },
                "local mutation/assignment inside getter accessor block body",
            ),
            "P1-7e useMemo += splitting": (
                {
                    "fixtures/Example.tsx": (
                        "import { useMemo } from 'react'\n"
                        "export function Example() {\n"
                        "  const s = useMemo(() => { let x = 'Why this notice, '; x += 'in your words'; return x }, [])\n"
                        "  return <p>{s}</p>\n"
                        "}\n"
                    ),
                },
                "local mutation/assignment inside useMemo block body",
            ),
            "P1-7f helper-returned .join() receiver": (
                {
                    "fixtures/Example.tsx": (
                        "function makeBox() { return ['Why this notice, ', 'in your words'] }\n"
                        "export function Example() { const box = makeBox(); return <p>{box.join('')}</p> }\n"
                    ),
                },
                "JSX child call expression",
            ),
            "P1-7g destructured helper-returned .join() receiver": (
                {
                    "fixtures/Example.tsx": (
                        "function makeObj() { return { box: ['Why this notice, ', 'in your words'] } }\n"
                        "export function Example() { const { box } = makeObj(); return <p>{box.join('')}</p> }\n"
                    ),
                },
                "JSX child call expression",
            ),
            # [P1] #8 refused forms (getter returning nested fn & standalone Object.fromEntries)
            "P1-8c exported class static getter Panel returning arrow fn": (
                {
                    "fixtures/Example.tsx": (
                        "export class UI { static get Panel() { return () => 'Why this notice, ' + 'in your words' } }\n"
                    ),
                },
                "nested function/class inside getter accessor block body",
            ),
            "P1-8i Object.fromEntries lowercase export": (
                {
                    "fixtures/Example.tsx": (
                        "function helper() { return 'Why this notice, ' + 'in your words' }\n"
                        "export const ui = Object.fromEntries([['sub', helper]])\n"
                    ),
                },
                "fromEntries",
            ),
        }

        for label, (sources, expected_err) in refused_cases.items():
            with self.subTest(r20_refused=label):
                res = self._run_reader(sources)
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in --stream: {res.stdout}")
                self.assertIn(expected_err, res.stderr)

        detected_cases = {
            "P1-6c HTML <br aria-label=...>": {
                "fixtures/Example.tsx": (
                    "export const Example = () => <div dangerouslySetInnerHTML={{ __html: '<br aria-label=\"Why this notice, in your words\" />' }} />\n"
                ),
            },
            "P1-8a exported class static method Panel()": {
                "fixtures/Example.tsx": (
                    "export class UI { static Panel(): string { return 'Why this notice, ' + 'in your words' } }\n"
                ),
            },
            "P1-8b exported class static arrow property Panel": {
                "fixtures/Example.tsx": (
                    "export class UI { static Panel = () => 'Why this notice, ' + 'in your words' }\n"
                ),
            },
            "P1-8d exported class static lowercase prop sub = h": {
                "fixtures/Example.tsx": (
                    "function h() { return 'Why this notice, ' + 'in your words' }\n"
                    "export class UI { static sub = h }\n"
                ),
            },
            "P1-8e Object.freeze lowercase export": {
                "fixtures/Example.tsx": (
                    "export const ui = Object.freeze({ Body: () => 'Why this notice, ' + 'in your words' })\n"
                ),
            },
            "P1-8f Object.assign lowercase export": {
                "fixtures/Example.tsx": (
                    "function helper() { return 'Why this notice, ' + 'in your words' }\n"
                    "export const ui = Object.assign({}, { sub: helper })\n"
                ),
            },
            "P1-8g lowercase staticMemberDefs ui.sub = helper": {
                "fixtures/Example.tsx": (
                    "function helper() { return 'Why this notice, ' + 'in your words' }\n"
                    "export const ui: Record<string, unknown> = {}\n"
                    "ui.sub = helper\n"
                ),
            },
            "P1-8h export * as ns + export const ui = { sub: ns.h }": {
                "fixtures/helper.tsx": (
                    "export function h() { return 'Why this notice, ' + 'in your words' }\n"
                ),
                "fixtures/reexp.tsx": (
                    "export * as ns from './helper'\n"
                ),
                "fixtures/Example.tsx": (
                    "import { ns } from './reexp'\n"
                    "export const ui = { sub: ns.h }\n"
                ),
            },
            "P1-8j Object.create lowercase export": {
                "fixtures/Example.tsx": (
                    "function helper() { return 'Why this notice, ' + 'in your words' }\n"
                    "export const ui = Object.create(null, { sub: { value: helper } })\n"
                ),
            },
        }
        for label, sources in detected_cases.items():
            with self.subTest(r20_detected=label):
                res = self._run_reader(sources)
                self.assertEqual(res.returncode, 0, f"{label} failed in --stream: {res.stderr}")
                self.assertGreaterEqual(json.loads(res.stdout)["fixtures/Example.tsx"].get(phrase, 0), 1)

        # Representative CLI parity across R20 refused and detected classes
        for label in (
            "P1-1a bare local memo wrapper",
            "P1-3a __lookupSetter__ textContent",
            "P1-6d callback-ref el.href = javascript:",
            "P1-7e useMemo += splitting",
        ):
            with self.subTest(r20_refused_cli=label):
                sources, expected_err = refused_cases[label]
                res = self._run_reader_cli(sources)
                self.assertNotEqual(res.returncode, 0, f"{label} unexpectedly passed in CLI: {res.stdout}")
                self.assertIn(expected_err, res.stderr)
        res_cli_det = self._run_reader_cli(detected_cases["P1-8h export * as ns + export const ui = { sub: ns.h }"])
        self.assertEqual(res_cli_det.returncode, 0, f"r20 8h failed in CLI: {res_cli_det.stderr}")
        self.assertGreaterEqual(json.loads(res_cli_det.stdout)["fixtures/Example.tsx"].get(phrase, 0), 1)

        # Safe controls (batched in both --stream and CLI)
        safe_cases = {
            "fixtures/SafeReactProvenance.tsx": (
                "import React, { memo, forwardRef, Component, PureComponent } from 'react'\n"
                "export const A = memo(() => <p>ok</p>)\n"
                "export const B = forwardRef<HTMLDivElement>((_p, r) => <div ref={r}>ok</div>)\n"
                "export class C extends Component { render() { return <p>ok</p> } }\n"
                "export class D extends PureComponent { render() { return <p>ok</p> } }\n"
                "export const E = React.memo(() => <p>ok</p>)\n"
            ),
            "fixtures/SafeUrls.tsx": (
                "const OIDC_START = '/api/v1/auth/oidc/start'\n"
                "export function Example({ id }: { id: string }) {\n"
                "  return <div><a href={OIDC_START}>Sign in</a><a href={`/api/v1/ledger/${id}`}>Entry</a><a href='https://example.test/ok'>Ext</a></div>\n"
                "}\n"
            ),
            "fixtures/SafeOpenBoolAndEntries.tsx": (
                "export function Example({ d, body }: { d: { open: boolean }; body: { entries: string[] } }) {\n"
                "  const isOpen = d.open\n"
                "  return <div data-n={body.entries.length}>{isOpen ? 'open' : 'closed'}{d.open || body.entries.length > 0 ? 'x' : 'y'}</div>\n"
                "}\n"
            ),
            "fixtures/SafeSetAttrData.tsx": (
                "export const Example = () => <button ref={(el) => { if (el) el.setAttribute('data-mode', 'view') }}>Go</button>\n"
            ),
        }
        safe_stream = self._run_reader(safe_cases)
        self.assertEqual(safe_stream.returncode, 0, f"r20 safe controls failed in --stream: {safe_stream.stderr}")
        safe_cli = self._run_reader_cli(safe_cases)
        self.assertEqual(safe_cli.returncode, 0, f"r20 safe controls failed in CLI: {safe_cli.stderr}")
        self.assertEqual(json.loads(safe_stream.stdout), {k: {} for k in safe_cases})
        self.assertEqual(json.loads(safe_cli.stdout), {k: {} for k in safe_cases})

    def test_r21_barrel_reexports_url_scoping_and_idiomatic_react(self):
        phrase = "Why this notice, in your words"
        # [P1] #1: export * as / named lowercase re-export / export * catch screen planting (NOT {})
        barrel_bypasses = {
            "export * as caseRoom": (
                {
                    "fixtures/CaseRoom.tsx": (
                        "export function CaseRoom() { return <p>Why this notice, in your words</p> }\n"
                    ),
                    "fixtures/Holds.tsx": "export * as caseRoom from './CaseRoom'\n",
                },
                "fixtures/Holds.tsx",
            ),
            "export { ui } lowercase callable re-export": (
                {
                    "fixtures/CaseRoom.tsx": (
                        "export const ui = { Body: () => 'Why this notice, ' + 'in your words' }\n"
                    ),
                    "fixtures/Holds.tsx": "export { ui } from './CaseRoom'\n",
                },
                "fixtures/Holds.tsx",
            ),
            "export * from CaseRoom with lowercase callable": (
                {
                    "fixtures/CaseRoom.tsx": (
                        "export const ui = { Body: () => 'Why this notice, ' + 'in your words' }\n"
                    ),
                    "fixtures/Holds.tsx": "export * from './CaseRoom'\n",
                },
                "fixtures/Holds.tsx",
            ),
            "P1-8h reexp.tsx itself reports planted phrase": (
                {
                    "fixtures/helper.tsx": (
                        "export function h() { return 'Why this notice, ' + 'in your words' }\n"
                    ),
                    "fixtures/reexp.tsx": "export * as ns from './helper'\n",
                    "fixtures/Example.tsx": "import { ns } from './reexp'\nexport const ui = { sub: ns.h }\n",
                },
                "fixtures/reexp.tsx",
            ),
        }
        for label, (sources, target_file) in barrel_bypasses.items():
            with self.subTest(r21_barrel_bypass=label):
                s_res = self._run_reader(sources)
                c_res = self._run_reader_cli(sources)
                self.assertEqual(s_res.returncode, 0, s_res.stderr)
                self.assertEqual(c_res.returncode, 0, c_res.stderr)
                s_out = json.loads(s_res.stdout)
                c_out = json.loads(c_res.stdout)
                self.assertEqual(s_out, c_out)
                self.assertGreaterEqual(
                    s_out[target_file].get(phrase, 0),
                    1,
                    f"{label} returned empty/missing phrase on {target_file}: {s_out}",
                )

        # Safe TS barrels + [P1] #2 & #3 idiomatic React/TSX controls (ALL rc=0, 0 FP, CLI == --stream)
        safe_controls = {
            "fixtures/Entry.tsx": "export function Entry() { return <p>ok</p> }\n",
            "fixtures/SafeNamespaceBarrel.tsx": "export * as SafeEntry from './Entry'\n",
            "fixtures/SafeImportReExport.tsx": "import { Entry } from './Entry'\nexport { Entry }\n",
            "fixtures/SafeCustomPropsAndFormAction.tsx": (
                "export function Example({ rows, fn }: { rows: unknown[]; fn: () => void }) {\n"
                "  function submit(_fd: FormData) {}\n"
                "  return (\n"
                "    <div>\n"
                "      <DataCard data={rows} />\n"
                "      <Row action={fn} />\n"
                "      <form action={submit}><button formAction={submit}>Send</button></form>\n"
                "    </div>\n"
                "  )\n"
                "}\n"
            ),
            "fixtures/SafeUrlsNullishAndConstTemplate.tsx": (
                "const OIDC_START = '/api/v1/auth/oidc/start'\n"
                "export function Example({ ok }: { ok: boolean }) {\n"
                "  return (\n"
                "    <div>\n"
                "      <a href={ok ? '/api/v1/ok' : undefined}>Go</a>\n"
                "      <a href={`${OIDC_START}?next=/ledger`}>Sign in</a>\n"
                "      <a href={OIDC_START + '?next=/ledger'}>Sign in concat</a>\n"
                "    </div>\n"
                "  )\n"
                "}\n"
            ),
            "fixtures/SafeDomReadsAndClassListRemove.tsx": (
                "export function Example({ diff, d }: { diff: { before: string; after: string }; d: { open: boolean } }) {\n"
                "  return (\n"
                "    <div ref={(el) => { el?.classList.remove('x') }}>\n"
                "      <p>{diff.before} -> {diff.after}</p>\n"
                "      <Drawer isOpen={d.open} />\n"
                "    </div>\n"
                "  )\n"
                "}\n"
            ),
            "fixtures/SafeComputedStateAndFrozenMap.tsx": (
                "import { useState } from 'react'\n"
                "const MAP = Object.freeze({ a: 'Alpha', b: 'Beta' })\n"
                "export function Example({ id, k }: { id: string; k: keyof typeof MAP }) {\n"
                "  const [, setM] = useState<Record<string, number>>({})\n"
                "  return (\n"
                "    <div>\n"
                "      <button onClick={() => setM((p) => ({ ...p, [id]: 1 }))}>Set</button>\n"
                "      <p>{MAP[k] ?? 'Other'}</p>\n"
                "    </div>\n"
                "  )\n"
                "}\n"
            ),
        }
        s_safe = self._run_reader(safe_controls)
        c_safe = self._run_reader_cli(safe_controls)
        self.assertEqual(s_safe.returncode, 0, f"r21 safe controls failed in --stream: {s_safe.stderr}")
        self.assertEqual(c_safe.returncode, 0, f"r21 safe controls failed in CLI: {c_safe.stderr}")
        self.assertEqual(json.loads(s_safe.stdout), {k: {} for k in safe_controls})
        self.assertEqual(json.loads(c_safe.stdout), {k: {} for k in safe_controls})

        # Regression checks: unsafe URLs, DOM mutations, window.open, callable computed props, unsafe Object.freeze stay refused (CLI == --stream)
        refused_regressions = {
            "form action javascript:": (
                {"fixtures/Example.tsx": "export const E = () => <form action={'javascript:confirm(1)'} />\n"},
                "executable/data URL in JSX 'action' attribute",
            ),
            "button formAction javascript:": (
                {"fixtures/Example.tsx": "export const E = () => <button formAction={'javascript:confirm(1)'}>Go</button>\n"},
                "executable/data URL in JSX 'formAction' attribute",
            ),
            "form action dynamic non-fn string": (
                {"fixtures/Example.tsx": "export const E = ({ u }: { u: string }) => <form action={u} />\n"},
                "dynamic/unresolvable URL in JSX 'action' attribute",
            ),
            "object data javascript:": (
                {"fixtures/Example.tsx": "export const E = () => <object data={'javascript:confirm(1)'} />\n"},
                "executable/data URL in JSX 'data' attribute",
            ),
            "anchor nullish ternary with javascript:": (
                {"fixtures/Example.tsx": "export const E = ({ ok }: { ok: boolean }) => <a href={ok ? 'javascript:confirm(1)' : undefined}>Go</a>\n"},
                "executable/data URL in JSX 'href' attribute",
            ),
            "const prefix javascript: in template": (
                {"fixtures/Example.tsx": "const BAD = 'javascript:'\nexport const E = () => <a href={`${BAD}confirm(1)`}>Go</a>\n"},
                "executable/data URL in JSX 'href' attribute",
            ),
            "svg use xlinkHref javascript:": (
                {"fixtures/Example.tsx": "export const E = () => <use xlinkHref={'javascript:confirm(1)'} />\n"},
                "executable/data URL in JSX 'xlinkHref' attribute",
            ),
            "svg feImage src data:": (
                {"fixtures/Example.tsx": "export const E = () => <feImage src={'data:text/html,x'} />\n"},
                "executable/data URL in JSX 'src' attribute",
            ),
            "window.open blocked": (
                {"fixtures/Example.tsx": "export const E = () => <button onClick={() => { window.open('https://example.test') }}>Go</button>\n"},
                "DOM mutation/creation method open()",
            ),
            "DOM before() blocked": (
                {"fixtures/Example.tsx": "export const E = (el: HTMLElement) => { el.before('x'); return <div /> }\n"},
                "DOM mutation/creation method before()",
            ),
            "DOM after() blocked": (
                {"fixtures/Example.tsx": "export const E = (el: HTMLElement) => { el.after('x'); return <div /> }\n"},
                "DOM mutation/creation method after()",
            ),
            "callback prop onClick={w.open} blocked": (
                {"fixtures/Example.tsx": "export const E = (w: any) => <Drawer onClick={w.open} />\n"},
                "escaped .open callable member access",
            ),
            "callable computed property blocked": (
                {"fixtures/Example.tsx": "export const E = ({ k }: { k: string }) => { const o = { [k]: () => 'x' }; void o; return <div /> }\n"},
                "dynamic computed property/method/accessor definition",
            ),
            "unsafe Object.freeze dynamic expr blocked": (
                {"fixtures/Example.tsx": "function f() { return 'a' }\nconst MAP: Record<string, string> = Object.freeze({ a: f() })\nexport const E = ({ k }: { k: string }) => <p>{MAP[k] ?? 'Other'}</p>\n"},
                "dynamic computed property access",
            ),
        }
        for label, (sources, expected_err) in refused_regressions.items():
            with self.subTest(r21_refused=label):
                s_res = self._run_reader(sources)
                c_res = self._run_reader_cli(sources)
                self.assertNotEqual(s_res.returncode, 0, f"{label} passed in --stream: {s_res.stdout}")
                self.assertNotEqual(c_res.returncode, 0, f"{label} passed in CLI: {c_res.stdout}")
                self.assertIn(expected_err, s_res.stderr)
                self.assertIn(expected_err, c_res.stderr)


if __name__ == "__main__":
    unittest.main()
