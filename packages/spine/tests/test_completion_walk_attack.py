"""THE COMPLETION WALK, ATTACKED (#640): `TheCureAttackedRoundThree`, moved here
unchanged. The attack was one module of 106 tests that ran about 29 minutes,
and both hosted runners deal whole modules: it filled one suite job past its
30-minute limit and one oracle shard past its 1,800-second cap. Its classes
now sit in 10 modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import pathlib
import unittest
from unittest import mock

from packages.spine.api import app as api
from packages.spine.api import receipt_door as door
from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_case as case
from packages.spine.tests.walk_attack_case import (
    walk_under, during, _swap_words, _APPLIED3, _refused_page,
    _refused_page_carrying_her_status, _SHOWN_INSTEAD, _submit_r4,
    _R4_DELIVERIES, _second_delivery_answered_queued,
    _confirm_shown_never_called)


class TheCureAttackedRoundThree(unittest.TestCase):
    """One walk, four breaks in four steps, none spreading into another's:
    each a class the cure claims (A: an expected value read from the
    product; C: the parse; D: a failure that is not a mark's promise)."""

    @classmethod
    def setUpClass(cls):
        _APPLIED3.clear()
        _R4_DELIVERIES.clear()
        cls.run_ = walk_under(_swap_words({"4c": _SHOWN_INSTEAD}) + [
            mock.patch.object(door, "refused_page", during(
                "R1", _refused_page_carrying_her_status, _refused_page)),
            mock.patch.object(api, "submit_report", during(
                "R4", _second_delivery_answered_queued, _submit_r4)),
            mock.patch.object(pathlib.Path, "read_text",
                              _confirm_shown_never_called),
        ])

    def assertRed(self, step, said):
        state = self.run_.states.get(step, "")
        self.assertTrue(state.startswith("FAILED"),
                        f"step {step} printed {state!r}: {said}")

    def test_R1_a_refused_page_that_carries_her_status(self):
        self.assertIn("R1", _APPLIED3, "the break did not reach the door")
        self.assertRed("R1", "a stranger reads her report's status on the "
                       "refused page; the walk compares each refusal only "
                       "with the product's own refused page")

    def test_4c_her_page_shows_another_answer_than_the_one_given(self):
        self.assertIn("you should have been covered", self.run_.tb.get(
            "4c", ""), "the break did not reach her page")
        self.assertRed("4c", "the seat answered covered and her page tells "
                       "her a correction follows; that is not #635's gap")

    def test_R4_a_filed_delivery_answered_not_yet_processed(self):
        self.assertIn("R4", _APPLIED3, "the break did not reach the webhook")
        self.assertRed("R4", "the second delivery was filed and its reply "
                       "says it is queued, not yet processed: an answer "
                       "untrue of the state it leaves, not #486's gap")

    def test_0s_a_route_named_only_in_a_display_prop(self):
        self.assertIn("0s", _APPLIED3, "the break did not reach the screens")
        self.assertRed("0s", "the confirm form posts to the contact route; "
                       "the confirm route is only a display prop nothing "
                       "fetches, and the parse counts it as a call")


class TheCureGuardRegressions(unittest.TestCase):
    """Zero-DB regression tests pinning the R1 refused-page HTML audit and
    the 0s pure-Python `screen_calls` parser against every smuggling and
    parser-bypass class."""

    def _refused_clean(self, html):
        refused = walk.parse_refused_page(html)
        return (
            walk.page_words(html) == case.REFUSED_PAGE_WORDS
            and refused.forbidden == []
            and refused.titles == [case.REFUSED_PAGE_WORDS[1]]
            and " ".join(refused.parts) == " ".join(case.REFUSED_PAGE_WORDS)
        )

    def test_R1_refused_page_smuggling_vectors_all_rejected(self):
        base = door.refused_page()
        self.assertTrue(self._refused_clean(base),
                        "real door.refused_page() failed its own audit")
        vectors = {
            "body style custom property": base.replace(
                "style='", "style='--leak:status-triaged;"),
            "body style url": base.replace(
                "style='", "style='background:url(/leak/status-triaged);"),
            "html lang tamper": base.replace(
                "lang=en", "lang='en status-is-triaged'"),
            "meta charset tamper": base.replace(
                "charset=utf-8", "charset='utf-8 status-is-triaged'"),
            "meta name without content": base.replace(
                "<title>", "<meta name='status-is-triaged'><title>"),
            "duplicate meta attributes": base.replace(
                "<meta name=viewport content='width=device-width,initial-scale=1'>",
                "<meta name='status' content='routed-aspen' "
                "name='viewport' content='width=device-width,initial-scale=1'>"),
            "doctype decl leak": base.replace(
                "<!doctype html>", "<!doctype html status-is-triaged>"),
            "processing instruction": base.replace(
                "</body>", "<?status triaged?></body>"),
            "cdata unknown decl": base.replace(
                "</body>", "<![CDATA[status=triaged]]></body>"),
            "custom tag": base.replace(
                "</body>", "<status-routed-aspen></status-routed-aspen></body>"),
            "unclosed eof tag": base + "<script data-leak='status-routed-aspen'",
        }
        for label, html in vectors.items():
            with self.subTest(vector=label):
                self.assertFalse(
                    self._refused_clean(html),
                    f"R1 audit accepted smuggled refused page ({label})")

    def test_0s_data_url_prop_is_not_url_prop(self):
        holds = (case.REPO / "web" / "src" / "console" / "Holds.tsx").read_text(
            encoding="utf-8")
        old = "url={`/api/console/cards/${cardId}/handoff-confirmed`}"
        self.assertIn(old, holds)
        # 1. data-url={confirmDisplay} on ReleaseAct must not count as POST
        mutated = holds.replace(
            old, "url={`/api/console/cards/${cardId}/contact-attempted`}")
        mutated = mutated.replace(
            "const releasable = overlay === RELEASABLE_OVERLAY",
            "const releasable = overlay === RELEASABLE_OVERLAY\n"
            "  const confirmDisplay = `/api/console/cards/${cardId}/handoff-confirmed`",
            1)
        mutated = mutated.replace(
            "<ReleaseAct", "<ReleaseAct data-url={confirmDisplay}", 1)
        self.assertNotIn(
            ("POST", "/api/console/cards/{}/handoff-confirmed"),
            case.screen_calls(mutated))
        # 2. DisplayWrap forwarding url to data-url on ReleaseAct
        sample = """
async function post(url: string) { await fetch(url, { method: 'POST' }) }
function ReleaseAct({ url }: { url: string }) {
  return <button onClick={() => post(url)} />
}
function DisplayWrap({ url }: { url: string }) {
  return <ReleaseAct data-url={url} url="/api/other" />
}
export function S() {
  return <DisplayWrap url={`/api/console/cards/${id}/handoff-confirmed`} />
}
"""
        self.assertEqual(case.screen_calls(sample), [("POST", "/api/other")])

    def test_0s_shadowed_inner_url_in_display_component(self):
        holds = (case.REPO / "web" / "src" / "console" / "Holds.tsx").read_text(
            encoding="utf-8")
        old = "url={`/api/console/cards/${cardId}/handoff-confirmed`}"
        # 1. inner callback param (url: string) => post(url, ...)
        m1 = holds.replace(
            old, "url={`/api/console/cards/${cardId}/contact-attempted`}")
        m1 = m1.replace(
            "function OverlayRow(",
            "function CopyText({ url }: { url: string }) {\n"
            "  const run = (url: string) => post(url, {}, '', (r) => r)\n"
            "  return <span>{url}</span>\n}\nfunction OverlayRow(", 1)
        m1 = m1.replace(
            "<ReleaseAct",
            "<CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />"
            "\n          <ReleaseAct", 1)
        self.assertNotIn(
            ("POST", "/api/console/cards/{}/handoff-confirmed"),
            case.screen_calls(m1))
        # 2. shadowed local const url = '/api/health'; fetch(url)
        m2 = holds.replace(
            old, "url={`/api/console/cards/${cardId}/contact-attempted`}")
        m2 = m2.replace(
            "function OverlayRow(",
            "function CopyText({ url }: { url: string }) {\n"
            "  const run = () => { const url = '/api/health'; fetch(url) }\n"
            "  return <span>{url}</span>\n}\nfunction OverlayRow(", 1)
        m2 = m2.replace(
            "<ReleaseAct",
            "<CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />"
            "\n          <ReleaseAct", 1)
        self.assertNotIn(
            ("POST", "/api/console/cards/{}/handoff-confirmed"),
            case.screen_calls(m2))
        self.assertIn(("GET", "/api/health"), case.screen_calls(m2))

    def test_0s_typescript_typed_locals_and_scoped_reads_and_callbacks(self):
        sample = """
function CompA() {
  const read = useConsoleRead()
  const endpoint: string = '/api/typed-local'
  fetch(endpoint, { method: 'POST' })
  return read('/api/from-a')
}
function CompB() {
  const read = (u: string) => u
  const fake = read('/api/not-a-console-read')
  const u = '/api/never-fetched'
  const xs = ['/api/ok']
  xs.map((u: string) => fetch(u, { method: 'POST' }))
  const confirmUrl: string = '/api/outer-never-fetched'
  const inner = () => {
    const confirmUrl: string = '/api/inner-fetched'
    fetch(confirmUrl, { method: 'POST' })
  }
  return fake + u + confirmUrl
}
"""
        got = case.screen_calls(sample)
        self.assertIn(("POST", "/api/typed-local"), got)
        self.assertIn(("GET", "/api/from-a"), got)
        self.assertIn(("POST", "/api/inner-fetched"), got)
        self.assertNotIn(("GET", "/api/not-a-console-read"), got)
        self.assertNotIn(("POST", "/api/never-fetched"), got)
        self.assertNotIn(("POST", "/api/outer-never-fetched"), got)

    def test_0s_method_after_ignores_strings_and_parens_in_headers(self):
        caseroom = (
            case.REPO / "web" / "src" / "console" / "CaseRoom.tsx"
        ).read_text(encoding="utf-8")
        needle = "/approve`, {\n        method: 'POST'"
        self.assertIn(needle, caseroom)
        # 1. headers contains string "method: 'POST'" before real method: 'PUT'
        m1 = caseroom.replace(
            needle,
            "/approve`, {\n        headers: { 'X-Doc': \"method: 'POST'\" },\n"
            "        method: 'PUT'", 1)
        c1 = case.screen_calls(m1)
        self.assertIn(("PUT", "/api/console/notices/{}/approve"), c1)
        self.assertNotIn(("POST", "/api/console/notices/{}/approve"), c1)
        # 2. headers contains string 'close ))' before real method: 'PUT'
        m2 = caseroom.replace(
            needle,
            "/approve`, {\n        headers: { 'X-Note': 'close ))' },\n"
            "        method: 'PUT'", 1)
        c2 = case.screen_calls(m2)
        self.assertIn(("PUT", "/api/console/notices/{}/approve"), c2)
        self.assertNotIn(("GET", "/api/console/notices/{}/approve"), c2)

    def test_0s_jsx_text_comparison_regex_template_dotspace_and_deep_nesting(
            self):
        # 1. JSX prose text is never code
        jsx_prose = (
            'export function P() {\n'
            '  return <p>Run fetch("/api/console/cards/1/handoff-confirmed")</p>\n'
            '}\n'
        )
        self.assertEqual(case.screen_calls(jsx_prose), [])

        # 2. Comparison operands in ternary conditions are never called
        cmp_sample = """
async function post(url: string) { await fetch(url, { method: 'POST' }) }
function SubmitBtn({ url }: { url: string }) {
  return <button onClick={() => post(url)} />
}
export function S({ mode, path }: { mode: string; path: string }) {
  return (
    <div>
      <SubmitBtn url={mode === '/api/never-called' ? '/api/real' : '/api/other'} />
      <a href={path === '/api/never-called' ? '/r/ok' : '/r/other'}>link</a>
    </div>
  )
}
"""
        cmp_calls = case.screen_calls(cmp_sample)
        self.assertEqual(cmp_calls, [
            ("POST", "/api/real"),
            ("POST", "/api/other"),
            ("GET", "/r/ok"),
            ("GET", "/r/other"),
        ])

        # 3. Valid JS regex literal /[/*]/ does not start a block comment
        regex_sample = (
            "const re = /[/*]/;\n"
            "fetch('/api/broken', { method: 'POST' })\n"
        )
        self.assertEqual(case.screen_calls(regex_sample),
                         [("POST", "/api/broken")])

        # 4. Template interpolation and multiline unparenthesized JSX arrow
        tmpl_sample = """
async function post(url: string) { await fetch(url, { method: 'POST' }) }
function SubmitBtn({ url }: { url: string }) {
  return <button onClick={() => post(url)} />
}
const R = ({ url }: { url: string }) =>
  <div>
    <SubmitBtn url={url} />
  </div>
export function S() {
  const s = `${fetch('/api/broken', { method: 'POST' })}`
  return <R url={`/api/via-arrow`} />
}
"""
        self.assertEqual(case.screen_calls(tmpl_sample), [
            ("POST", "/api/broken"),
            ("POST", "/api/via-arrow"),
        ])

        # 5. Whitespace after dot / optional chaining
        dot_sample = (
            "logger. fetch('/api/console/cards/1/handoff-confirmed')\n"
            "logger\n  .fetch('/api/console/cards/2/handoff-confirmed')\n"
            "logger?.fetch('/api/console/cards/3/handoff-confirmed')\n"
        )
        self.assertEqual(case.screen_calls(dot_sample), [])

        # 6. Deeply nested destructuring (depth 1200) must not crash
        deep = "function Deep(" + "{a:" * 1200 + "x" + "}" * 1200 + ") { return null }\n"
        self.assertEqual(case.screen_calls(deep), [])

        # 7. Real Ledger.tsx ternary with template interpolation keeps both arms
        ledger = (
            case.REPO / "web" / "src" / "console" / "Ledger.tsx"
        ).read_text(encoding="utf-8")
        self.assertEqual(case.screen_calls(ledger), [
            ("GET", "/api/console/cards/{}/ledger"),
            ("GET", "/api/console/cards/{}/ledger/as-recorded"),
            ("GET", "/api/console/cards/{}/export"),
        ])

    def test_R1_end_tag_smuggling_rejected(self):
        base = door.refused_page()
        vectors = {
            "</p HER_STATUS>": base.replace("</p>", "</p status-routed>", 1),
            "</h1 data-x>": base.replace("</h1>", '</h1 data-x="status-routed">'),
            "</title LEAK>": base.replace("</title>", "</title status-routed>"),
            "</html LEAK>": base.replace("</html>", "</html status-routed>"),
        }
        for label, html in vectors.items():
            with self.subTest(vector=label):
                self.assertFalse(
                    self._refused_clean(html),
                    f"R1 audit accepted end-tag smuggling ({label})")

    def test_0s_for_loop_and_catch_shadowing_on_holds(self):
        holds = (case.REPO / "web" / "src" / "console" / "Holds.tsx").read_text(
            encoding="utf-8")
        old = "url={`/api/console/cards/${cardId}/handoff-confirmed`}"
        cases = {
            "for-of braced": (
                "function CopyText({ url }: { url: string }) {\n"
                "  for (const url of ['/api/health']) { post(url, {}, '', (r) => r) }\n"
                "  return <span>{url}</span>\n}\n"
            ),
            "for-of braceless": (
                "function CopyText({ url }: { url: string }) {\n"
                "  for (const url of ['/api/health']) post(url, {}, '', (r) => r)\n"
                "  return <span>{url}</span>\n}\n"
            ),
            "for-in": (
                "function CopyText({ url }: { url: string }) {\n"
                "  for (let url in obj) { post(url, {}, '', (r) => r) }\n"
                "  return <span>{url}</span>\n}\n"
            ),
            "catch param": (
                "function CopyText({ url }: { url: string }) {\n"
                "  try { work() } catch (url) { post(url, {}, '', (r) => r) }\n"
                "  return <span>{url}</span>\n}\n"
            ),
        }
        for label, comp in cases.items():
            with self.subTest(case=label):
                mutated = holds.replace(
                    old, "url={`/api/console/cards/${cardId}/contact-attempted`}")
                mutated = mutated.replace(
                    "function OverlayRow(", comp + "function OverlayRow(", 1)
                mutated = mutated.replace(
                    "<ReleaseAct",
                    "<CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />"
                    "\n          <ReleaseAct", 1)
                self.assertNotIn(
                    ("POST", "/api/console/cards/{}/handoff-confirmed"),
                    case.screen_calls(mutated))

    def test_0s_method_after_backtick_and_quoted_key(self):
        sample = (
            "fetch('/api/a', { method: `DELETE` })\n"
            'fetch("/api/b", { "method": "DELETE" })\n'
            "fetch('/api/c', { 'method': `PATCH` })\n"
            "fetch('/api/d', { method: `${dyn}` })\n"
        )
        self.assertEqual(case.screen_calls(sample), [
            ("DELETE", "/api/a"),
            ("DELETE", "/api/b"),
            ("PATCH", "/api/c"),
            ("GET", "/api/d"),
        ])


if __name__ == "__main__":
    unittest.main()
