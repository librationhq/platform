"""Zero-database witnesses for the completion walk's #812 guards:
`walk_case.check_refused_page` (step R1) and `walk_case.screen_calls` (step 0s).
"""
import unittest

from packages.spine.api import receipt_door as door
from packages.spine.tests import walk_case as case


_HOLDS_PREAMBLE = """
async function post(url: string, body: unknown) {
  await fetch(url, { method: 'POST', body: JSON.stringify(body) })
}
function ReleaseAct({ url }: { url: string }) {
  async function release() { await post(url, {}) }
  return <button onClick={release}>go</button>
}
function CopyText({ url }: { url: string }) { return <code>{url}</code> }
function copyText(s: string) { return s }
"""


class RefusedPageGuardTests(unittest.TestCase):
    """Step R1 (#812): `check_refused_page` accepts the product's minimal
    refusal shell and rejects every markup, comment, attribute, end-tag, EOF,
    and entity-encoded leak channel."""

    def setUp(self):
        self.base = door.refused_page()
        self.secrets = (
            "00000000-0000-4000-8000-0000000000aa",
            "A" * 43,
            case.PLACE,
            case.AFTER_HOURS_ROLE,
            case.MEMBER,
        )

    def test_unmodified_refused_page_passes(self):
        self.assertEqual(
            case.check_refused_page(self.base, secrets=self.secrets), [])

    def test_end_tag_payload_smuggling_is_rejected(self):
        cases = [
            ("closing p", self.base.replace(
                "</p>", '</p data-status="Your report is closed. The fix held.">', 1)),
            ("closing html", self.base.replace(
                "</html>", '</html card="card-1" state="closed_verified">')),
            ("closing small", self.base.replace(
                "</small>", '</small status="closed_verified">')),
            ("closing body", self.base.replace(
                "</body>", f'</body place="{case.PLACE}">')),
            ("closing h1", self.base.replace(
                "</h1>", '</h1 leak="routed">')),
            ("closing title", self.base.replace(
                "</title>", '</title secret="yes">')),
            ("whitespace in closing tag", self.base.replace(
                "</p>", "</p >", 1)),
        ]
        for label, html_text in cases:
            with self.subTest(label=label):
                self.assertTrue(
                    case.check_refused_page(html_text, secrets=self.secrets),
                    f"end-tag smuggling passed: {label}")

    def test_trailing_unclosed_eof_tags_are_rejected(self):
        for label, suffix in (
            ("unclosed start tag", '<p data-status="closed_verified"'),
            ("unclosed end tag", "</closed"),
            ("trailing open angle", "<"),
        ):
            with self.subTest(label=label):
                self.assertTrue(
                    case.check_refused_page(
                        self.base + suffix, secrets=self.secrets),
                    f"EOF trailing fragment passed: {label}")

    def test_stray_duplicate_empty_and_missing_tags_are_rejected(self):
        cases = [
            ("stray </p>", self.base.replace("</body>", "</p></body>")),
            ("duplicate <meta charset>", self.base.replace(
                "<meta charset=utf-8>",
                "<meta charset=utf-8><meta charset=utf-8>")),
            ("empty <small> outside <p>", self.base.replace(
                "</body>", "<small></small></body>")),
            ("missing </p>", self.base.replace("</p>", "", 1)),
            ("self-closing <p/>", self.base.replace("</body>", "<p/></body>")),
            ("junk in start tag", self.base.replace("<p>", "<p / >", 1)),
            ("split <p>", self.base.replace(
                "Check that the whole link",
                "</p><p>Check that the whole link")),
            ("merged <p> and <h1>", self.base.replace(
                "</p><h1>Report status</h1><p>", " Report status ")),
            ("<h1> changed to <p>", self.base.replace(
                "<h1>Report status</h1>", "<p>Report status</p>")),
        ]
        for label, html_text in cases:
            with self.subTest(label=label):
                self.assertTrue(
                    case.check_refused_page(html_text, secrets=self.secrets),
                    f"structural anomaly passed: {label}")

    def test_comments_attributes_extra_tags_and_entities_are_rejected(self):
        status = case.SEATED_ROUTED.replace("{place}", case.PLACE).replace(
            "{owner role}", case.AFTER_HOURS_ROLE)
        cases = [
            ("html comment", self.base.replace(
                "</body>", f"<!-- {status} --></body>")),
            ("unclosed comment", self.base.replace(
                "</body>", f"<!-- {status}</body>")),
            ("data attr", self.base.replace(
                "<p>", f'<p data-status="{status}">', 1)),
            ("meta status", self.base.replace(
                "<title>", f'<meta name="status" content="{status}"><title>')),
            ("aria-label", self.base.replace(
                "<h1>", f'<h1 aria-label="{status}">')),
            ("input value", self.base.replace(
                "</body>", f'<input type="hidden" value="{status}"></body>')),
            ("entity-encoded secret", self.base.replace(
                "</body>", "<!-- &#65;spen west door opener --></body>")),
            ("script src", self.base.replace(
                "</body>", '<script src="https://example.edu/x.js"></script></body>')),
            ("body style leak", self.base.replace(
                "overflow-wrap:anywhere",
                "overflow-wrap:anywhere;--x:&#65;spen west door opener")),
        ]
        for label, html_text in cases:
            with self.subTest(label=label):
                self.assertTrue(
                    case.check_refused_page(html_text, secrets=self.secrets),
                    f"leak vector passed: {label}")


class ScreenCallsParserTests(unittest.TestCase):
    """Step 0s (#812): `walk_case.screen_calls` counts only genuine fetches."""

    def test_word_boundary_and_dot_prefix_guards(self):
        src = _HOLDS_PREAMBLE + """
        export function Panel({ cardId }: { cardId: string }) {
          const read = useConsoleRead()
          const url = '/api/real-const'
          prefetch('/api/fake-prefetch')
          display_fetch('/api/fake-display-fetch')
          logger.fetch('/api/fake-logger-fetch')
          logger.post(`/api/console/cards/${cardId}/handoff-confirmed`)
          logger?.post('/api/fake-optional-post')
          clipboard.read('/api/fake-clipboard-read')
          window.fetch('/api/real-window-fetch')
          globalThis.fetch('/api/real-globalthis-fetch', { method: 'POST' })
          post(url, {})
          return null
        }
        """
        calls = case.screen_calls(src)
        self.assertEqual(calls, [
            ("POST", "/api/real-const"),
            ("GET", "/api/real-window-fetch"),
            ("POST", "/api/real-globalthis-fetch"),
        ])

    def test_member_fetch_does_not_promote_display_component(self):
        src = """
        function CopyText({ url }: { url: string }) {
          cache.fetch(url, { method: 'POST' })
          logger.post(url)
          clipboard.read(url)
          return <code>{url}</code>
        }
        async function post(url: string) {
          await fetch(url, { method: 'POST' })
        }
        export function Screen({ cardId }: { cardId: string }) {
          const read = useConsoleRead()
          return <CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />
        }
        """
        self.assertEqual(case.screen_calls(src), [])

    def test_member_access_with_whitespace_and_newlines_is_rejected(self):
        probes = [
            ("logger. post(...)", _HOLDS_PREAMBLE + """
            export function P({ cardId }: { cardId: string }) {
              logger. post(`/api/console/cards/${cardId}/handoff-confirmed`)
              return null
            }"""),
            ("logger.\\n  post(...)", _HOLDS_PREAMBLE + """
            export function P({ cardId }: { cardId: string }) {
              logger.
                post(`/api/console/cards/${cardId}/handoff-confirmed`)
              return null
            }"""),
            ("logger?. post(...)", _HOLDS_PREAMBLE + """
            export function P({ cardId }: { cardId: string }) {
              logger?. post(`/api/console/cards/${cardId}/handoff-confirmed`)
              return null
            }"""),
            ("cache. fetch(...)", """
            export function P({ cardId }: { cardId: string }) {
              cache. fetch(`/api/console/cards/${cardId}/handoff-confirmed`, { method: 'POST' })
              return null
            }"""),
            ("CopyText with cache. fetch(url, ...)", """
            function CopyText({ url }: { url: string }) {
              cache. fetch(url, { method: 'POST' })
              return <code>{url}</code>
            }
            export function S({ cardId }: { cardId: string }) {
              return <CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />
            }"""),
            ("CopyText with logger. post(url)", _HOLDS_PREAMBLE.replace(
                "function CopyText({ url }: { url: string }) { return <code>{url}</code> }",
                "function CopyText({ url }: { url: string }) {\n  logger. post(url)\n  return <code>{url}</code>\n}") + """
            export function S({ cardId }: { cardId: string }) {
              return <CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />
            }"""),
        ]
        for label, src in probes:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), [], label)

    def test_rhs_non_value_positions_are_not_counted(self):
        cases = [
            ("comparison rhs", """
            function S(shown: string) {
              const url = shown === '/api/fake' ? '/api/real1' : '/api/real2'
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real1"), ("POST", "/api/real2")]),
            ("comparison lhs", """
            function S(shown: string) {
              const url = '/api/fake' === shown ? '/api/real1' : '/api/real2'
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real1"), ("POST", "/api/real2")]),
            ("parenthesized comparison lhs", """
            function S(shown: string) {
              const url = ('/api/fake') === shown ? '/api/real1' : '/api/real2'
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real1"), ("POST", "/api/real2")]),
            ("parenthesized logical ternary test", """
            function S(a: boolean) {
              const url = (a && '/api/fake') ? '/api/real1' : '/api/real2'
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real1"), ("POST", "/api/real2")]),
            ("parenthesized member call before &&", """
            function S(x: string) {
              const url = (x || '/api/fake').slice(0) && '/api/real'
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real")]),
            ("truthy literal lhs of &&", """
            function S() {
              const url = '/api/fake' && '/api/real'
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real")]),
            ("parenthesized comma expr keeps final value only", """
            function S() {
              const url = (('/api/fake'), '/api/real')
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real")]),
            ("computed property key", """
            function S(table: Record<string, string>) {
              const url = table['/api/fake'] ?? '/api/real'
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real")]),
            ("call second arg in comma expr", """
            function S(tag: string) {
              const url = (log(tag, '/api/fake'), '/api/real')
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real")]),
            ("object literal value in logical expr", """
            function S() {
              const url = ({ display: '/api/fake' } && '/api/real')
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real")]),
            ("jsx child in comma expr", """
            function S() {
              const url = (void <CopyText>{'/api/fake'}</CopyText>, '/api/real')
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real")]),
        ]
        for label, src, want in cases:
            with self.subTest(label=label):
                got = case.screen_calls(src)
                self.assertNotIn("/api/fake", [u for _m, u in got],
                                 f"{label}: /api/fake leaked into {got}")
                self.assertEqual(got, want, label)

    def test_shadowing_nested_destructuring_catch_and_generics(self):
        cases = [
            ("nested object destructuring", """
            function CopyText({ url }: { url: string }) {
              function onOther(obj: { a: { url: string } }) {
                const { a: { url } } = obj
                fetch(url, { method: 'POST' })
              }
              return <code>{url}</code>
            }"""),
            ("nested array destructuring", """
            function CopyText({ url }: { url: string }) {
              function onOther(arr: Array<{ url: string }>) {
                const [{ url }] = arr
                fetch(url, { method: 'POST' })
              }
              return <code>{url}</code>
            }"""),
            ("typed catch parameter", """
            function CopyText({ url }: { url: string }) {
              try { work() } catch (url: unknown) {
                fetch(url, { method: 'POST' })
              }
              return <code>{url}</code>
            }"""),
            ("destructured catch parameter", """
            function CopyText({ url }: { url: string }) {
              try { work() } catch ({ url }: { url: string }) {
                fetch(url, { method: 'POST' })
              }
              return <code>{url}</code>
            }"""),
            ("generic inner function", """
            function CopyText({ url }: { url: string }) {
              function inner<T>(url: T) {
                fetch(url, { method: 'POST' })
              }
              return <code>{url}</code>
            }"""),
            ("generic inner arrow", """
            function CopyText({ url }: { url: string }) {
              const inner = <T,>(url: T) => fetch(url, { method: 'POST' })
              return <code>{url}</code>
            }"""),
            ("for-loop shadowing inside loop only", """
            function CopyText({ url }: { url: string }) {
              for (const url of xs) { fetch(url, { method: 'POST' }) }
              return <code>{url}</code>
            }"""),
        ]
        for label, comp in cases:
            src = comp + """
            export function Screen({ cardId }: { cardId: string }) {
              return <CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />
            }"""
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), [], label)

    def test_for_loop_does_not_over_blank_following_fetch(self):
        src = """
        function RealAct({ url }: { url: string }) {
          for (const url of xs) { log(url) }
          fetch(url, { method: 'POST' })
          return null
        }
        export function Screen({ cardId }: { cardId: string }) {
          return <RealAct url={`/api/console/cards/${cardId}/handoff-confirmed`} />
        }
        """
        self.assertEqual(
            case.screen_calls(src),
            [("POST", "/api/console/cards/{}/handoff-confirmed")])

    def test_fallthrough_and_cross_scope_regressions(self):
        repros = [
            ("non-fetching call after const url", _HOLDS_PREAMBLE + """
            export function P({ cardId }: { cardId: string }) {
              const url = "unrelated"; copyText(`/api/console/cards/${cardId}/handoff-confirmed`);
              return null
            }"""),
            ("CopyText prop after const url", _HOLDS_PREAMBLE + """
            export function P({ cardId }: { cardId: string }) {
              const url = "unrelated"; return <CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />;
            }"""),
            ("string containing const url before CopyText", _HOLDS_PREAMBLE + """
            export function P({ cardId }: { cardId: string }) {
              const help = "example: const url = foo"; return <CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />;
            }"""),
            ("const url passed only to CopyText", _HOLDS_PREAMBLE + """
            export function P({ cardId }: { cardId: string }) {
              const url = `/api/console/cards/${cardId}/handoff-confirmed`; return <CopyText url={url} />;
            }"""),
            ("duplicate component name in inner scope", """
            function CopyText({ url }: { url: string }) { return <code>{url}</code> }
            function OtherScope() {
              function CopyText({ url }: { url: string }) {
                fetch(url, { method: 'POST' })
                return null
              }
              return null
            }
            export function Screen({ cardId }: { cardId: string }) {
              return <CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />
            }"""),
        ]
        for label, src in repros:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), [], label)

    def test_real_holds_tsx_drops_confirm_under_logger_post_or_display_prop(self):
        holds = (case.REPO / "web" / "src" / "console" / "Holds.tsx").read_text(
            encoding="utf-8")
        target = ("POST", "/api/console/cards/{}/handoff-confirmed")
        self.assertIn(target, case.screen_calls(holds))
        old = "url={`/api/console/cards/${cardId}/handoff-confirmed`}"
        by_display = holds.replace(
            old, "url={`/api/console/cards/${cardId}/contact-attempted`}"
        ).replace(
            "<ReleaseAct",
            "<CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />\n"
            "          <ReleaseAct", 1)
        self.assertNotIn(target, case.screen_calls(by_display))
        by_logger = holds.replace(
            old, "url={`/api/console/cards/${cardId}/contact-attempted`}"
        ).replace(
            "return (",
            "logger.post(`/api/console/cards/${cardId}/handoff-confirmed`)\n  return (",
            1)
        self.assertNotIn(target, case.screen_calls(by_logger))


if __name__ == "__main__":
    unittest.main()
