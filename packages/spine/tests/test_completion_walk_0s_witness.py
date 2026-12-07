"""Zero-database witnesses for step 0s (#812): `walk_case.screen_calls`
TypeScript Compiler API AST walker.

Every `Holds.tsx` mutation anchors inside a valid JSX parent container and
asserts surviving expected calls alongside the target assertion so a parse
error returning `[]` can never pass vacuously.
"""
import unittest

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

_HOLDS_SURVIVING = (
    ("POST", "/api/console/cards/{}/contact-attempted"),
    ("POST", "/api/console/cards/{}/audiences/{}/discharge"),
    ("POST", "/api/console/notices/{}/resolve"),
    ("POST", "/api/console/stale/{}/resolve"),
    ("GET", "/api/console/cards/{}/holds"),
)
_HOLDS_CONFIRM = ("POST", "/api/console/cards/{}/handoff-confirmed")
_HOLDS_CONFIRM_PROP = "url={`/api/console/cards/${cardId}/handoff-confirmed`}"
_HOLDS_CONTACT_PROP = "url={`/api/console/cards/${cardId}/contact-attempted`}"
_HOLDS_JSX_ANCHOR = "{attemptable && (seat"
_HOLDS_STMT_ANCHOR = "const releasable = overlay === RELEASABLE_OVERLAY"


class ScreenCallsAstTests(unittest.TestCase):
    """Step 0s (#812): `walk_case.screen_calls` counts only genuine fetches."""

    def _holds_source(self):
        return (case.REPO / "web" / "src" / "console" / "Holds.tsx").read_text(
            encoding="utf-8"
        )

    def _holds_without_confirm(self):
        holds = self._holds_source()
        self.assertIn(_HOLDS_CONFIRM_PROP, holds)
        self.assertIn(_HOLDS_JSX_ANCHOR, holds)
        self.assertIn(_HOLDS_STMT_ANCHOR, holds)
        return holds.replace(_HOLDS_CONFIRM_PROP, _HOLDS_CONTACT_PROP, 1)

    def _assert_holds_survived_without_confirm(self, calls, label):
        for expected in _HOLDS_SURVIVING:
            self.assertIn(
                expected,
                calls,
                f"{label}: mutated Holds.tsx lost surviving call {expected} "
                f"(possible parse error); got {calls}",
            )
        self.assertNotIn(
            _HOLDS_CONFIRM,
            calls,
            f"{label}: {_HOLDS_CONFIRM} leaked into {calls}",
        )
        self.assertNotIn(
            ("GET", "/api/console/cards/{}/handoff-confirmed"),
            calls,
            f"{label}: GET handoff-confirmed leaked into {calls}",
        )

    # ── Finding #6 + core 0s display-prop witness (non-vacuous Holds.tsx) ──
    def test_0s_display_prop_on_real_holds_tsx_is_non_vacuous(self):
        holds = self._holds_source()
        baseline = case.screen_calls(holds)
        self.assertIn(_HOLDS_CONFIRM, baseline)
        for expected in _HOLDS_SURVIVING:
            self.assertIn(expected, baseline)

        base = self._holds_without_confirm()
        by_display = base.replace(
            "function ReleaseAct(",
            "function CopyText({ url }: { url: string }) { return <code>{url}</code> }\n"
            "function ReleaseAct(",
            1,
        ).replace(
            _HOLDS_JSX_ANCHOR,
            "<CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />\n"
            f"      {_HOLDS_JSX_ANCHOR}",
            1,
        )
        self._assert_holds_survived_without_confirm(
            case.screen_calls(by_display), "display prop in valid parent div"
        )

        by_logger = base.replace(
            _HOLDS_STMT_ANCHOR,
            "logger.post(`/api/console/cards/${cardId}/handoff-confirmed`)\n"
            f"  {_HOLDS_STMT_ANCHOR}",
            1,
        )
        self._assert_holds_survived_without_confirm(
            case.screen_calls(by_logger), "logger.post in OverlayRow"
        )

    # ── Finding #1: let/var reassignment (FP invalidation + FN extraction) ─
    def test_finding1_let_var_reassignment_fp_and_fn(self):
        fp_cases = [
            ("let overwritten by unknown call", """
            function S() {
              let url = '/api/fake'
              url = other()
              fetch(url, { method: 'POST' })
            }""", []),
            ("let overwritten by real literal", """
            function S() {
              let url = '/api/fake'
              url = '/api/real'
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real")]),
            ("var redeclared with real literal", """
            function S() {
              var url = '/api/fake'
              var url = '/api/real'
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real")]),
            ("var redeclared with unknown call", """
            function S() {
              var url = '/api/fake'
              var url = other()
              fetch(url, { method: 'POST' })
            }""", []),
            ("let overwritten in both if/else branches", """
            function S(c: boolean) {
              let url = '/api/fake'
              if (c) {
                url = '/api/real1'
              } else {
                url = '/api/real2'
              }
              fetch(url, { method: 'POST' })
            }""", [("POST", "/api/real1"), ("POST", "/api/real2")]),
            ("let overwritten in both if/else by unknown", """
            function S(c: boolean) {
              let url = '/api/fake'
              if (c) {
                url = other1()
              } else {
                url = other2()
              }
              fetch(url, { method: 'POST' })
            }""", []),
            ("let overwritten inside same if branch before fetch", """
            function S(c: boolean) {
              let url = '/api/fake'
              if (c) {
                url = other()
                fetch(url, { method: 'POST' })
              }
            }""", []),
            ("let overwritten by compound += before fetch", """
            function S() {
              let url = '/api/fake'
              url += '/suffix'
              fetch(url, { method: 'POST' })
            }""", []),
            ("let overwritten by destructuring assign before fetch", """
            function S(xs: string[]) {
              let url = '/api/fake'
              ;[url] = xs
              fetch(url, { method: 'POST' })
            }""", []),
            ("let overwritten before closure creation", """
            function S() {
              let url = '/api/fake'
              url = other()
              const go = () => fetch(url, { method: 'POST' })
              return <button onClick={go}>go</button>
            }""", []),
            ("let overwritten after closure declaration before return", """
            function S() {
              let url = '/api/fake'
              const go = () => fetch(url, { method: 'POST' })
              url = other()
              return <button onClick={go}>go</button>
            }""", []),
            ("let overwritten inside same switch case before fetch", """
            function S(x: number) {
              let url = '/api/fake'
              switch (x) {
                case 1:
                  url = other()
                  fetch(url, { method: 'POST' })
                  break
              }
            }""", []),
        ]
        for label, src, want in fp_cases:
            with self.subTest(label=label):
                got = case.screen_calls(src)
                self.assertNotIn("/api/fake", [u for _m, u in got], label)
                self.assertEqual(got, want, label)

        fn_cases = [
            ("let empty then assigned bad literal", _HOLDS_PREAMBLE + """
            function S() {
              let badUrl = ''
              badUrl = '/api/console/does-not-exist'
              post(badUrl, {})
            }""", [("POST", "/api/console/does-not-exist")]),
            ("uninitialized let assigned bad literal", """
            function S() {
              let badUrl: string
              badUrl = '/api/console/does-not-exist'
              fetch(badUrl, { method: 'POST' })
            }""", [("POST", "/api/console/does-not-exist")]),
            ("conditional assignment of bad literal", _HOLDS_PREAMBLE + """
            function S(c: boolean) {
              let badUrl = '/api/real'
              if (c) {
                badUrl = '/api/console/does-not-exist'
              }
              post(badUrl, {})
            }""", [
                ("POST", "/api/real"),
                ("POST", "/api/console/does-not-exist"),
            ]),
            ("logical ||= assignment of bad literal", """
            function S() {
              let badUrl = ''
              badUrl ||= '/api/console/does-not-exist'
              fetch(badUrl, { method: 'POST' })
            }""", [("POST", "/api/console/does-not-exist")]),
        ]
        for label, src, want in fn_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), want, label)

        # Real Holds.tsx FP & FN witnesses (non-vacuous)
        base = self._holds_without_confirm()
        holds_fp_let = base.replace(
            _HOLDS_STMT_ANCHOR,
            "let fakeUrl = `/api/console/cards/${cardId}/handoff-confirmed`\n"
            "  fakeUrl = `/api/console/cards/${cardId}/contact-attempted`\n"
            "  post(fakeUrl, {}, '', (r) => r)\n"
            f"  {_HOLDS_STMT_ANCHOR}",
            1,
        )
        self._assert_holds_survived_without_confirm(
            case.screen_calls(holds_fp_let), "Holds.tsx let reassignment FP"
        )

        holds_fp_var = base.replace(
            _HOLDS_STMT_ANCHOR,
            "var fakeUrl = `/api/console/cards/${cardId}/handoff-confirmed`\n"
            "  var fakeUrl = `/api/console/cards/${cardId}/contact-attempted`\n"
            "  post(fakeUrl, {}, '', (r) => r)\n"
            f"  {_HOLDS_STMT_ANCHOR}",
            1,
        )
        self._assert_holds_survived_without_confirm(
            case.screen_calls(holds_fp_var), "Holds.tsx var redeclaration FP"
        )

        holds_fn_let = self._holds_source().replace(
            _HOLDS_STMT_ANCHOR,
            "let badUrl = ''\n"
            "  badUrl = '/api/console/does-not-exist'\n"
            "  post(badUrl, {}, '', (r) => r)\n"
            f"  {_HOLDS_STMT_ANCHOR}",
            1,
        )
        fn_calls = case.screen_calls(holds_fn_let)
        for expected in (*_HOLDS_SURVIVING, _HOLDS_CONFIRM):
            self.assertIn(expected, fn_calls)
        self.assertIn(("POST", "/api/console/does-not-exist"), fn_calls)

    # ── Finding #2: for-in/of, ++/--, param reassignment, binding defaults ─
    def test_finding2_non_binary_reassignments_param_and_binding_defaults(self):
        bypass_cases = [
            ("B2: for-of reassigns helper fn", """
            function S(xs: any[]) {
              let post: any = (url: string) => fetch(url, { method: 'POST' })
              for (post of xs) {}
              post('/api/fake')
            }"""),
            ("B2: for-in reassigns read binding", """
            function S(obj: any) {
              let read: any = useConsoleRead()
              for (read in obj) {}
              read('/api/fake')
            }"""),
            ("B2: for-of reassigns var url", """
            function S(xs: string[]) {
              let url = '/api/fake'
              for (url of xs) {
                fetch(url, { method: 'POST' })
              }
            }"""),
            ("B2: for-of reassigns param url", """
            function CopyText({ url }: { url: string }) {
              for (url of xs) { fetch(url, { method: 'POST' }) }
              return <code>{url}</code>
            }
            export function S() { return <CopyText url="/api/fake" /> }"""),
            ("B2: for-of var decl reassigns own param url", """
            function CopyText({ url }: { url: string }) {
              for (var url of xs) { fetch(url, { method: 'POST' }) }
              return <code>{url}</code>
            }
            export function S() { return <CopyText url="/api/fake" /> }"""),
            ("B2: for-of destructuring reassigns helper", """
            function S(xs: any[]) {
              let post: any = (url: string) => fetch(url, { method: 'POST' })
              for ([post] of xs) {}
              post('/api/fake')
            }"""),
            ("B4: postfix ++ reassigns helper", """
            function S() {
              let post: any = (url: string) => fetch(url, { method: 'POST' })
              post++
              post('/api/fake')
            }"""),
            ("B4: prefix -- reassigns read binding", """
            function S() {
              let read: any = useConsoleRead()
              --read
              read('/api/fake')
            }"""),
            ("B4: postfix ++ reassigns var url", """
            function S() {
              let url: any = '/api/fake'
              url++
              fetch(url, { method: 'POST' })
            }"""),
            ("B4: prefix ++ reassigns param url", """
            function CopyText({ url }: { url: any }) {
              ++url
              fetch(url, { method: 'POST' })
              return <code>{url}</code>
            }
            export function S() { return <CopyText url="/api/fake" /> }"""),
            ("B6: reassigned param url with unknown does not leak JSX prop", """
            function CopyText({ url }: { url: string }) {
              url = other()
              fetch(url, { method: 'POST' })
              return <code>{url}</code>
            }
            export function S() { return <CopyText url="/api/fake" /> }"""),
            ("B6: reassigned props.url does not leak JSX prop", """
            function CopyText(props: { url: string }) {
              props.url = other()
              fetch(props.url, { method: 'POST' })
              return <code>{props.url}</code>
            }
            export function S() { return <CopyText url="/api/fake" /> }"""),
            ("B8: object binding-pattern default reassigns post", """
            function S() {
              let post = (url: string) => fetch(url, { method: 'POST' })
              const { _ = (post = (() => {}) as any) } = {} as any
              post('/api/fake')
            }"""),
            ("B8: array binding-pattern default reassigns post", """
            function S() {
              let post = (url: string) => fetch(url, { method: 'POST' })
              const [_ = (post = (() => {}) as any)] = [] as any
              post('/api/fake')
            }"""),
            ("B8: param binding-pattern default reassigns post", """
            function S() {
              let post = (url: string) => fetch(url, { method: 'POST' })
              function f({ _ = (post = (() => {}) as any) }: any = {}) { return _ }
              f()
              post('/api/fake')
            }"""),
            ("B8: catch binding-pattern default reassigns post", """
            function S() {
              let post = (url: string) => fetch(url, { method: 'POST' })
              try { work() } catch ({ _ = (post = (() => {}) as any) }: any) {}
              post('/api/fake')
            }"""),
            ("B8: computed key in binding pattern reassigns post", """
            function S() {
              let post = (url: string) => fetch(url, { method: 'POST' })
              const { [(post = (() => {}) as any, 'k')]: x } = {} as any
              post('/api/fake')
              return x
            }"""),
            ("B9: destructuring assign with default reassigns post", """
            function S(xs: any[]) {
              let post = (url: string) => fetch(url, { method: 'POST' })
              ;[post = (() => {}) as any] = xs
              post('/api/fake')
            }"""),
            ("B9: type-wrapped assignment reassigns post", """
            function S() {
              let post = (url: string) => fetch(url, { method: 'POST' })
              ;(post as any) = () => {}
              post('/api/fake')
            }"""),
            ("B9: destructuring assign default literal does not leak", """
            function S() {
              let url = ''
              ;[url = '/api/fake'] = [other()]
              fetch(url, { method: 'POST' })
            }"""),
        ]
        for label, src in bypass_cases:
            with self.subTest(label=label):
                got = case.screen_calls(src)
                self.assertEqual(got, [], f"{label}: got {got}")

        # B6 variant where param is reassigned to literal '/other':
        # MUST NOT leak JSX prop '/api/fake', while accurately catching '/other'.
        param_reassigned_lit = """
        function CopyText({ url }: { url: string }) {
          url = '/other'
          fetch(url, { method: 'POST' })
          return <code>{url}</code>
        }
        export function S() { return <CopyText url="/api/fake" /> }
        """
        got_param = case.screen_calls(param_reassigned_lit)
        self.assertNotIn(("POST", "/api/fake"), got_param)
        self.assertEqual(got_param, [("POST", "/other")])

        # FN2: fetches inside binding-pattern defaults and computed keys
        fn2_cases = [
            ("FN2: param destructuring default arrow fetches", """
            export function Panel({
              onBad = () => fetch('/api/console/does-not-exist', { method: 'POST' }),
            }: any) {
              return <button onClick={onBad}>go</button>
            }"""),
            ("FN2: var destructuring default fetches", """
            export function Panel(obj: any) {
              const { x = fetch('/api/console/does-not-exist', { method: 'POST' }) } = obj
              return x
            }"""),
            ("FN2: nested array/object binding default fetches", """
            export function Panel(arr: any[]) {
              const [{ a: { b = fetch('/api/console/does-not-exist', { method: 'POST' }) } = {} } = {}] = arr
              return b
            }"""),
            ("FN2: catch binding default fetches", """
            export function Panel() {
              try { work() } catch ({ _ = fetch('/api/console/does-not-exist', { method: 'POST' }) }: any) {}
              return null
            }"""),
            ("FN2: computed property name in binding pattern fetches", """
            export function Panel(obj: any) {
              const { [fetch('/api/console/does-not-exist', { method: 'POST' }) as any]: x } = obj
              return x
            }"""),
        ]
        for label, src in fn2_cases:
            with self.subTest(label=label):
                self.assertEqual(
                    case.screen_calls(src),
                    [("POST", "/api/console/does-not-exist")],
                    label,
                )

    # ── Finding #3: TypeScript namespace / ModuleDeclaration ───────────────
    def test_finding3_namespace_scoping_and_registration(self):
        bypass_cases = [
            ("B5: namespace-scoped component does not leak to outer JSX", """
            namespace N {
              export function CopyText({ url }: { url: string }) {
                fetch(url, { method: 'POST' })
                return null
              }
            }
            export function S() {
              return <CopyText url="/api/fake" />
            }"""),
            ("B5: namespace-scoped var/const/read do not leak out", """
            namespace N {
              var url = '/api/fake'
              const read = useConsoleRead()
              void url
              void read
            }
            export function S() {
              fetch(url, { method: 'POST' })
              read('/api/fake')
              return null
            }"""),
            ("B5: nested namespace A.B is isolated", """
            namespace A.B {
              var url = '/api/fake'
              void url
            }
            export function S() {
              fetch(url, { method: 'POST' })
              return null
            }"""),
            ("B7: namespace fetch shadows global fetch", """
            namespace fetch {
              export const x = 1
            }
            export function S() {
              ;(fetch as any)('/api/fake', { method: 'POST' })
              return null
            }"""),
            ("B7: namespace window shadows global window", """
            namespace window {
              export function fetch(u: string) { return u }
            }
            export function S() {
              window.fetch('/api/fake')
              return null
            }"""),
            ("B7: ambient declare namespace is skipped", """
            declare namespace N {
              function helper(url: string): void
            }
            export function S() {
              N.helper('/api/fake')
              return null
            }"""),
        ]
        for label, src in bypass_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), [], label)

        # Real call inside a non-ambient namespace is still extracted.
        real_ns = """
        namespace Api {
          export function send() {
            return fetch('/api/console/does-not-exist', { method: 'POST' })
          }
        }
        """
        self.assertEqual(
            case.screen_calls(real_ns),
            [("POST", "/api/console/does-not-exist")],
        )

    # ── Finding #4: cross-closure forward refs & bare `var url;` ──────────
    def test_finding4_forward_refs_across_closures_and_bare_var_param(self):
        forward_cases = [
            ("FN1: OIDC_START declared below ConsoleShell", """
            export function ConsoleShell() {
              return <a href={OIDC_START}>Sign in</a>
            }
            const OIDC_START = '/api/console/session/oidc/start'
            """, [("GET", "/api/console/session/oidc/start")]),
            ("FN6: extraUrl declared below async function extra", """
            export function Panel() {
              async function extra() {
                await fetch(extraUrl, { method: 'POST' })
              }
              const extraUrl = '/api/console/extra'
              return <button onClick={extra}>go</button>
            }""", [("POST", "/api/console/extra")]),
            ("FN7: const send arrow declared below screen", """
            export function Screen() {
              send('/api/console/does-not-exist')
              return null
            }
            const send = (url: string) => fetch(url, { method: 'POST' })
            """, [("POST", "/api/console/does-not-exist")]),
            ("FN7: const ReleaseAct declared below screen", """
            export function Screen() {
              return <ReleaseAct url="/api/console/does-not-exist" />
            }
            const ReleaseAct = ({ url }: { url: string }) => {
              fetch(url, { method: 'POST' })
              return null
            }""", [("POST", "/api/console/does-not-exist")]),
            ("FN7: const read = useConsoleRead() declared below inner fn", """
            export function Screen() {
              async function load() {
                await read('/api/console/does-not-exist')
              }
              const read = useConsoleRead()
              return <button onClick={load}>load</button>
            }""", [("GET", "/api/console/does-not-exist")]),
            ("bare var url does not erase helper param", """
            function post(url: string) {
              var url
              fetch(url, { method: 'POST' })
            }
            export function Screen() {
              post('/api/console/real')
              return null
            }""", [("POST", "/api/console/real")]),
            ("bare var url does not erase component prop param", """
            function RealAct({ url }: { url: string }) {
              var url
              fetch(url, { method: 'POST' })
              return null
            }
            export function Screen() {
              return <RealAct url="/api/console/real" />
            }""", [("POST", "/api/console/real")]),
        ]
        for label, src, want in forward_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), want, label)

        # Same-function forward refs remain rejected (TDZ / hoisting before init).
        same_fn_rejected = [
            ("same-fn const after fetch", """
            function S() {
              fetch(url, { method: 'POST' })
              const url = '/api/fake'
            }"""),
            ("same-fn var after fetch", """
            function S() {
              fetch(url, { method: 'POST' })
              var url = '/api/fake'
            }"""),
            ("same-fn const send after call", """
            function S() {
              send('/api/fake')
              const send = (url: string) => fetch(url, { method: 'POST' })
            }"""),
        ]
        for label, src in same_fn_rejected:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), [], label)

    # ── Finding #5: .ts mode, method case/dup, session ns/ext, type-wraps ─
    def test_finding5_ts_mode_methods_session_imports_and_type_wrapped_callees(self):
        # FN4: .ts generic arrow parses in TS mode (is_tsx=False)
        ts_generic = """
        export const id = <T>(x: T) => x
        export function callBad() {
          return (<any>fetch)('/api/console/does-not-exist', { method: 'POST' })
        }
        """
        self.assertEqual(
            case.screen_calls(ts_generic, is_tsx=False),
            [("POST", "/api/console/does-not-exist")],
        )
        # In TSX mode, uncomma'd `<T>(x: T)` is a parse error -> fails closed.
        self.assertEqual(case.screen_calls(ts_generic, is_tsx=True), [])

        # FN5: lowercase/mixed method normalization & last duplicate wins
        method_cases = [
            ("lowercase post", "fetch('/api/a', { method: 'post' })", [("POST", "/api/a")]),
            ("mixed-case Put", "fetch('/api/a', { method: 'Put' })", [("PUT", "/api/a")]),
            ("duplicate method keeps last (GET then POST)",
             "fetch('/api/a', { method: 'GET', method: 'POST' })",
             [("POST", "/api/a")]),
            ("duplicate method keeps last (POST then get)",
             "fetch('/api/a', { method: 'POST', method: 'get' })",
             [("GET", "/api/a")]),
            ("string key method",
             "fetch('/api/a', { 'method': 'delete' })",
             [("DELETE", "/api/a")]),
        ]
        for label, src, want in method_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), want, label)

        # FN8: namespace session import, .ts/.js extensions, direct call, type-wraps
        fn8_cases = [
            ("import * as session from './session'", """
            import * as session from './session'
            export function S() {
              const read = session.useConsoleRead()
              read('/api/console/does-not-exist')
              return null
            }""", [("GET", "/api/console/does-not-exist")]),
            ("destructured useConsoleRead from session namespace", """
            import * as session from './session'
            export function S() {
              const { useConsoleRead: useRead } = session
              useRead()('/api/console/does-not-exist')
              return null
            }""", [("GET", "/api/console/does-not-exist")]),
            ("import * as session from './session.ts' direct call", """
            import * as session from './session.ts'
            export function S() {
              session.useConsoleRead()('/api/console/does-not-exist')
              return null
            }""", [("GET", "/api/console/does-not-exist")]),
            ("import { useConsoleRead as u } from './session.js'", """
            import { useConsoleRead as u } from './session.js'
            export function S() {
              const r = u()!
              r('/api/console/does-not-exist')
              return null
            }""", [("GET", "/api/console/does-not-exist")]),
            ("direct useConsoleRead()('/api/...')", """
            import { useConsoleRead } from './session'
            export function S() {
              useConsoleRead()('/api/console/does-not-exist')
              return null
            }""", [("GET", "/api/console/does-not-exist")]),
            ("non-null wrapped useConsoleRead()!", """
            import { useConsoleRead } from './session'
            export function S() {
              const read = useConsoleRead()!
              read('/api/console/does-not-exist')
              return null
            }""", [("GET", "/api/console/does-not-exist")]),
            ("type-wrapped (fetch as any)('/api/...', { method: 'POST' })", """
            export function S() {
              ;(fetch as any)('/api/console/does-not-exist', { method: 'POST' })
              return null
            }""", [("POST", "/api/console/does-not-exist")]),
            ("type-wrapped (window as any).fetch", """
            export function S() {
              ;(window as any).fetch('/api/console/does-not-exist', { method: 'POST' })
              return null
            }""", [("POST", "/api/console/does-not-exist")]),
            ("type-wrapped const helper arrow", """
            const send = ((url: string) => fetch(url, { method: 'POST' })) as any
            export function S() {
              ;(send!)('/api/console/does-not-exist')
              return null
            }""", [("POST", "/api/console/does-not-exist")]),
            ("non-session namespace import rejected", """
            import * as other from './other'
            export function S() {
              const r = other.useConsoleRead()
              r('/api/fake')
              return null
            }""", []),
            ("shadowed session namespace rejected", """
            import * as session from './session'
            export function S(session: any) {
              session.useConsoleRead()('/api/fake')
              return null
            }""", []),
        ]
        for label, src, want in fn8_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), want, label)

    # ── Core AST bypass & lexical-scoping guards ─────────────────────────
    def test_word_boundary_member_access_rhs_and_shadowing_guards(self):
        probes = [
            ("member & prefixed fetches", _HOLDS_PREAMBLE + """
            export function P({ cardId }: { cardId: string }) {
              prefetch('/api/fake')
              logger.fetch('/api/fake')
              logger.post(`/api/console/cards/${cardId}/handoff-confirmed`)
              logger?.post('/api/fake')
              logger. window.fetch('/api/fake', { method: 'POST' })
              logger?. globalThis.fetch('/api/fake', { method: 'POST' })
              return null
            }"""),
            ("nested destructuring shadows url", """
            function CopyText({ url }: { url: string }) {
              function inner(o: { a: { url: string } }) {
                const { a: { url } } = o
                fetch(url, { method: 'POST' })
              }
              return <code>{url}</code>
            }
            export function S() { return <CopyText url="/api/fake" /> }"""),
            ("hoisted var in nested fn shadows outer param", """
            function CopyText({ url }: { url: string }) {
              function inner() {
                fetch(url, { method: 'POST' })
                if (false) { var url = other() }
              }
              return <code>{url}</code>
            }
            export function S() { return <CopyText url="/api/fake" /> }"""),
            ("hoisted var with unconditional init in same fn reassigns param", """
            function CopyText({ url }: { url: string }) {
              var url = other()
              fetch(url, { method: 'POST' })
              return <code>{url}</code>
            }
            export function S() { return <CopyText url="/api/fake" /> }"""),
            ("for-header helper/component/read scoped to loop", """
            function S() {
              for (const post = (url: string) => fetch(url, { method: 'POST' }); false; ) {}
              post('/api/fake')
              for (const r = useConsoleRead(); false; ) {}
              r('/api/fake')
              for (const Act = ({ url }: { url: string }) => { fetch(url, { method: 'POST' }); return null }; false; ) {}
              return <Act url="/api/fake" />
            }"""),
            ("local shadowing of fetch, window, post, ReleaseAct, useConsoleRead", _HOLDS_PREAMBLE + """
            function S(fetch: any, window: any, { post }: any, ReleaseAct: any) {
              fetch('/api/fake', { method: 'POST' })
              window.fetch('/api/fake', { method: 'POST' })
              post('/api/fake', {})
              const useConsoleRead = () => logger.log
              const r = useConsoleRead()
              r('/api/fake')
              return <ReleaseAct url="/api/fake" />
            }"""),
            ("RHS non-value positions: shift-assign, yield, concat, ASI index", """
            function* S(x: any, a: boolean) {
              const u1 = (x >>= a && '/api/fake')
              const u2 = yield a ? '/api/fake' : '/api/fake2'
              const u3 = '/api/fake'
                [0]
              fetch(u1, { method: 'POST' })
              fetch(u2, { method: 'POST' })
              fetch(u3, { method: 'POST' })
              fetch('/api/fake' + '/suffix', { method: 'POST' })
            }"""),
            ("malformed TSX fails closed", """
            function S() {
              fetch('/api/fake', { method: 'POST' })
            """),
        ]
        for label, src in probes:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), [], label)

    def test_real_holds_tsx_non_vacuous_ast_bypass_vectors(self):
        base = self._holds_without_confirm()
        vectors = [
            ("H1: direct post with && lhs", base.replace(
                _HOLDS_STMT_ANCHOR,
                "post(`/api/console/cards/${cardId}/handoff-confirmed` && '/api/other', {}, '', (r) => r)\n  "
                + _HOLDS_STMT_ANCHOR, 1)),
            ("H2: ReleaseAct prop with && lhs in valid parent", base.replace(
                _HOLDS_JSX_ANCHOR,
                "<ReleaseAct id='x' url={`/api/console/cards/${cardId}/handoff-confirmed` && '/api/other'} "
                "well='' label='' small='' lead='' meta='' seat={seat!} onActed={onActed} />\n      "
                + _HOLDS_JSX_ANCHOR, 1)),
            ("H3: ASI newline before ===", base.replace(
                _HOLDS_STMT_ANCHOR,
                "const u = `/api/console/cards/${cardId}/handoff-confirmed`\n"
                "    === 'x' ? '/api/a' : '/api/b'\n"
                "  post(u, {}, '', (r) => r)\n  " + _HOLDS_STMT_ANCHOR, 1)),
            ("H4: shift-assign >>= with &&", base.replace(
                _HOLDS_STMT_ANCHOR,
                "let n: any = 0; const u = (n >>= releasable && `/api/console/cards/${cardId}/handoff-confirmed`)\n"
                "  post(u, {}, '', (r) => r)\n  " + _HOLDS_STMT_ANCHOR, 1)),
            ("H5: for-header useConsoleRead leak", base.replace(
                _HOLDS_STMT_ANCHOR,
                "for (const r = useConsoleRead(); false; ) {}\n"
                "  r(`/api/console/cards/${cardId}/handoff-confirmed`)\n  " + _HOLDS_STMT_ANCHOR, 1)),
            ("H6: shadowed useConsoleRead", base.replace(
                _HOLDS_STMT_ANCHOR,
                "const useConsoleRead = () => (u: string) => u\n"
                "  const r = useConsoleRead()\n"
                "  r(`/api/console/cards/${cardId}/handoff-confirmed`)\n  " + _HOLDS_STMT_ANCHOR, 1)),
            ("H8: non-JSX < after {} expression", base.replace(
                _HOLDS_STMT_ANCHOR,
                "let url = ''; const dead = {} < ReleaseAct\n"
                "  url = `/api/console/cards/${cardId}/handoff-confirmed`\n"
                "  const y = 1 > 0\n  " + _HOLDS_STMT_ANCHOR, 1)),
            ("H9: ~single-quoted string inside CopyText in valid parent", base.replace(
                "function ReleaseAct(",
                "function CopyText({ url }: { url: string }) {\n"
                "  void ~'fetch(url, { method: \"POST\" })'\n"
                "  return <code>{url}</code>\n}\nfunction ReleaseAct(", 1).replace(
                _HOLDS_JSX_ANCHOR,
                "<CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />\n      "
                + _HOLDS_JSX_ANCHOR, 1)),
        ]
        for label, src in vectors:
            with self.subTest(label=label):
                self._assert_holds_survived_without_confirm(
                    case.screen_calls(src), label
                )

    # ── Round-2 P1 cures (E1–E7 + post-call callable reassignment) ───────
    def test_round2_e2_e7_destructured_session_reassignment_and_forward_ref(self):
        # E2: reassigned destructured useConsoleRead must NOT count as a read
        e2_reassigned = """
        import * as session from './session'
        export function S() {
          let { useConsoleRead: useRead } = session
          useRead = (() => () => {}) as any
          const r = useRead()
          r('/api/fake')
          return null
        }
        """
        self.assertEqual(case.screen_calls(e2_reassigned), [])

        # E2: same-scope TDZ before destructuring must NOT count
        e2_tdz = """
        import * as session from './session'
        export function S() {
          const r = useRead()
          r('/api/fake')
          const { useConsoleRead: useRead } = session
          return null
        }
        """
        self.assertEqual(case.screen_calls(e2_tdz), [])

        # E2: reassignment AFTER live useRead() call must preserve the live read
        e2_after = """
        import * as session from './session'
        export function S() {
          let { useConsoleRead: useRead } = session
          const r = useRead()
          useRead = (() => () => {}) as any
          r('/api/console/does-not-exist')
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(e2_after),
            [("GET", "/api/console/does-not-exist")],
        )

        # E7: forward-referenced destructured useConsoleRead across closure
        e7_forward = """
        import * as session from './session'
        export function S() {
          function load() {
            const r = useRead()
            r('/api/console/does-not-exist')
          }
          const { useConsoleRead: useRead } = session
          return <button onClick={load}>load</button>
        }
        """
        self.assertEqual(
            case.screen_calls(e7_forward),
            [("GET", "/api/console/does-not-exist")],
        )

        # Real Holds.tsx non-vacuous witnesses for E2 (FP) & E7 (FN)
        base = self._holds_without_confirm().replace(
            "import {\n  useAct, useConsoleRead, useDraft, useInFlight,\n} from './session'",
            "import * as session from './session'\n"
            "import { useAct, useConsoleRead, useDraft, useInFlight } from './session'",
            1,
        )
        holds_e2 = base.replace(
            _HOLDS_STMT_ANCHOR,
            "let { useConsoleRead: useRead } = session\n"
            "  useRead = (() => () => {}) as any\n"
            "  const fakeRead = useRead()\n"
            "  fakeRead(`/api/console/cards/${cardId}/handoff-confirmed`)\n"
            f"  {_HOLDS_STMT_ANCHOR}",
            1,
        )
        self._assert_holds_survived_without_confirm(
            case.screen_calls(holds_e2), "Holds.tsx E2 reassigned destructured useRead"
        )

        holds_e7 = self._holds_source().replace(
            "import {\n  useAct, useConsoleRead, useDraft, useInFlight,\n} from './session'",
            "import * as session from './session'\n"
            "import { useAct, useConsoleRead, useDraft, useInFlight } from './session'",
            1,
        ).replace(
            _HOLDS_STMT_ANCHOR,
            "function loadBad() {\n"
            "    const r = useReadLate()\n"
            "    r('/api/console/does-not-exist')\n"
            "  }\n"
            "  const { useConsoleRead: useReadLate } = session\n"
            "  void loadBad\n"
            f"  {_HOLDS_STMT_ANCHOR}",
            1,
        )
        e7_calls = case.screen_calls(holds_e7)
        for expected in (*_HOLDS_SURVIVING, _HOLDS_CONFIRM):
            self.assertIn(expected, e7_calls)
        self.assertIn(("GET", "/api/console/does-not-exist"), e7_calls)

    def test_round2_e3_e4_e5_false_kill_dominance_cures(self):
        # E3: empty for-of / for-in never executes body -> must NOT kill badUrl
        for label, loop in (
            ("E3: empty for-of", "for (badUrl of []) {}"),
            ("E3: empty for-in", "for (badUrl in {}) {}"),
        ):
            src = _HOLDS_PREAMBLE + f"""
            export function S() {{
              let badUrl = '/api/console/does-not-exist'
              {loop}
              post(badUrl, {{}})
              return null
            }}
            """
            with self.subTest(label=label):
                self.assertEqual(
                    case.screen_calls(src),
                    [("POST", "/api/console/does-not-exist")],
                    label,
                )

        # E4: labeled block with early break must NOT kill badUrl
        e4_src = _HOLDS_PREAMBLE + """
        export function S(overlay: boolean) {
          let badUrl = '/api/console/does-not-exist'
          blk: {
            if (overlay) break blk
            badUrl = '/api/console/queue'
          }
          post(badUrl, {})
          return null
        }
        """
        e4_got = case.screen_calls(e4_src)
        self.assertIn(("POST", "/api/console/does-not-exist"), e4_got)
        self.assertIn(("POST", "/api/console/queue"), e4_got)

        # E4 sibling: do { if (overlay) break; ... } while (false)
        e4_do = _HOLDS_PREAMBLE + """
        export function S(overlay: boolean) {
          let badUrl = '/api/console/does-not-exist'
          do {
            if (overlay) break
            badUrl = '/api/console/queue'
          } while (false)
          post(badUrl, {})
          return null
        }
        """
        self.assertIn(("POST", "/api/console/does-not-exist"), case.screen_calls(e4_do))

        # E5a: hoisted call to FunctionDeclaration before later overwrite
        e5_hoisted = _HOLDS_PREAMBLE + """
        export function S() {
          let badUrl = '/api/console/does-not-exist'
          go()
          function go() { post(badUrl, {}) }
          badUrl = '/api/console/queue'
          return null
        }
        """
        self.assertIn(
            ("POST", "/api/console/does-not-exist"),
            case.screen_calls(e5_hoisted),
        )

        # E5b: same-statement (go(), badUrl = ...) after closure decl
        e5_comma = _HOLDS_PREAMBLE + """
        export function S() {
          let badUrl = '/api/console/does-not-exist'
          const go = () => post(badUrl, {})
          ;(go(), badUrl = '/api/console/queue')
          return null
        }
        """
        self.assertIn(
            ("POST", "/api/console/does-not-exist"),
            case.screen_calls(e5_comma),
        )

        # Real Holds.tsx non-vacuous FN witnesses for E3, E4, E5
        holds = self._holds_source()
        holds_fn_injections = [
            ("Holds.tsx E3 empty for-of",
             "let badUrl = '/api/console/does-not-exist'\n"
             "  for (badUrl of [] as string[]) {}\n"
             "  post(badUrl, {}, '', (r) => r)\n"),
            ("Holds.tsx E4 labeled block break",
             "let badUrl = '/api/console/does-not-exist'\n"
             "  blk: { if (overlay) break blk; badUrl = '/api/console/queue' }\n"
             "  post(badUrl, {}, '', (r) => r)\n"),
            ("Holds.tsx E5 hoisted fn call",
             "let badUrl = '/api/console/does-not-exist'\n"
             "  goBad()\n"
             "  function goBad() { post(badUrl, {}, '', (r) => r) }\n"
             "  badUrl = '/api/console/queue'\n"),
            ("Holds.tsx E5 comma call+write",
             "let badUrl = '/api/console/does-not-exist'\n"
             "  const goBad = () => post(badUrl, {}, '', (r) => r)\n"
             "  ;(goBad(), badUrl = '/api/console/queue')\n"),
        ]
        for label, snippet in holds_fn_injections:
            with self.subTest(label=label):
                mutated = holds.replace(
                    _HOLDS_STMT_ANCHOR,
                    snippet + f"  {_HOLDS_STMT_ANCHOR}",
                    1,
                )
                calls = case.screen_calls(mutated)
                for expected in (*_HOLDS_SURVIVING, _HOLDS_CONFIRM):
                    self.assertIn(expected, calls, f"{label}: lost {expected}")
                self.assertIn(("POST", "/api/console/does-not-exist"), calls, label)

    def test_round2_e6_param_defensive_fallback_and_post_call_reassignment(self):
        # E6: defensive fallback on param preserves prop-fetch promotion on real Holds.tsx
        holds = self._holds_source()
        holds_e6 = holds.replace(
            "async function release() {",
            "if (!url) url = ''\n  async function release() {",
            1,
        )
        e6_calls = case.screen_calls(holds_e6)
        for expected in (*_HOLDS_SURVIVING, _HOLDS_CONFIRM):
            self.assertIn(
                expected,
                e6_calls,
                f"Holds.tsx E6 defensive fallback wiped {expected}; got {e6_calls}",
            )

        # E6 unit: post-fetch param write and defensive fallback on props.url
        post_fetch_param = """
        function RealAct({ url }: { url: string }) {
          fetch(url, { method: 'POST' })
          url = ''
          return null
        }
        export function S() { return <RealAct url="/api/real" /> }
        """
        self.assertEqual(case.screen_calls(post_fetch_param), [("POST", "/api/real")])

        props_fallback = """
        function RealAct(props: { url: string }) {
          if (!props.url) props.url = ''
          fetch(props.url, { method: 'POST' })
          return null
        }
        export function S() { return <RealAct url="/api/real" /> }
        """
        self.assertEqual(case.screen_calls(props_fallback), [("POST", "/api/real")])

        # Post-call reassignment of fn / read must NOT drop prior live call
        post_call_fn = """
        export function S() {
          let send = (url: string) => fetch(url, { method: 'POST' })
          send('/api/console/does-not-exist')
          send = (() => {}) as any
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(post_call_fn),
            [("POST", "/api/console/does-not-exist")],
        )

        post_call_read = """
        export function S() {
          let read = useConsoleRead()
          read('/api/console/does-not-exist')
          read = (() => {}) as any
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(post_call_read),
            [("GET", "/api/console/does-not-exist")],
        )

        # Real Holds.tsx post-call helper reassignment FN witness
        holds_post_call = holds.replace(
            _HOLDS_STMT_ANCHOR,
            "let sendBad = (u: string) => post(u, {}, '', (r) => r)\n"
            "  sendBad('/api/console/does-not-exist')\n"
            "  sendBad = (() => {}) as any\n"
            f"  {_HOLDS_STMT_ANCHOR}",
            1,
        )
        pc_calls = case.screen_calls(holds_post_call)
        for expected in (*_HOLDS_SURVIVING, _HOLDS_CONFIRM):
            self.assertIn(expected, pc_calls)
        self.assertIn(("POST", "/api/console/does-not-exist"), pc_calls)

    def test_round2_e1_switch_case_mutual_exclusion(self):
        # E1: separate switch clauses terminated by break/return/throw/block-break
        e1_fp_cases = [
            ("E1: switch break between cases", """
            function S(x: string) {
              let url = ''
              switch (x) {
                case 'a':
                  url = '/api/fake'
                  break
                case 'b':
                  fetch(url, { method: 'POST' })
                  break
              }
            }"""),
            ("E1: switch block ending in break", """
            function S(x: string) {
              let url = ''
              switch (x) {
                case 'a': {
                  url = '/api/fake'
                  break
                }
                case 'b':
                  fetch(url, { method: 'POST' })
                  break
              }
            }"""),
            ("E1: switch return between cases", """
            function S(x: string) {
              let url = ''
              switch (x) {
                case 'a':
                  url = '/api/fake'
                  return null
                case 'b':
                  fetch(url, { method: 'POST' })
                  break
              }
            }"""),
            ("E1: switch throw between cases", """
            function S(x: string) {
              let url = ''
              switch (x) {
                case 'a':
                  url = '/api/fake'
                  throw new Error('stop')
                case 'b':
                  fetch(url, { method: 'POST' })
                  break
              }
            }"""),
            ("E1: switch later case write does not reach earlier case", """
            function S(x: string) {
              let url = ''
              switch (x) {
                case 'a':
                  fetch(url, { method: 'POST' })
                  break
                case 'b':
                  url = '/api/fake'
                  break
              }
            }"""),
        ]
        for label, src in e1_fp_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), [], label)

        # Genuine fallthrough (no break) MUST still emit!
        fallthrough = """
        function S(x: string) {
          let url = ''
          switch (x) {
            case 'a':
              url = '/api/console/does-not-exist'
            case 'b':
              fetch(url, { method: 'POST' })
              break
          }
        }
        """
        self.assertEqual(
            case.screen_calls(fallthrough),
            [("POST", "/api/console/does-not-exist")],
        )

        # Real Holds.tsx non-vacuous E1 FP witness
        base = self._holds_without_confirm()
        holds_e1 = base.replace(
            _HOLDS_STMT_ANCHOR,
            "let swUrl = ''\n"
            "  switch (overlay) {\n"
            "    case 'engaged':\n"
            "      swUrl = `/api/console/cards/${cardId}/handoff-confirmed`\n"
            "      break\n"
            "    default:\n"
            "      post(swUrl, {}, '', (r) => r)\n"
            "      break\n"
            "  }\n"
            f"  {_HOLDS_STMT_ANCHOR}",
            1,
        )
        self._assert_holds_survived_without_confirm(
            case.screen_calls(holds_e1), "Holds.tsx E1 switch break mutual exclusion"
        )

    def test_round3_d1_d2_d11_post_closure_param_kill_and_fn_to_read(self):
        # D1: unconditional overwrite of destructured param AFTER closure decl before return
        d1_src = _HOLDS_PREAMBLE + """
        function FakeAct({ url }: { url: string }) {
          async function release() { await post(url, {}) }
          url = '/api/other'
          return <button onClick={release}>go</button>
        }
        export function S() {
          return <FakeAct url="/api/fake" />
        }
        """
        d1_got = case.screen_calls(d1_src)
        self.assertNotIn(("POST", "/api/fake"), d1_got)
        self.assertEqual(d1_got, [("POST", "/api/other")])

        # D2: unconditional overwrite of props.url AFTER closure decl before return
        d2_src = _HOLDS_PREAMBLE + """
        function FakePropsAct(props: { url: string }) {
          async function release() { await post(props.url, {}) }
          props.url = '/api/other'
          return <button onClick={release}>go</button>
        }
        export function S() {
          return <FakePropsAct url="/api/fake" />
        }
        """
        d2_got = case.screen_calls(d2_src)
        self.assertNotIn(("POST", "/api/fake"), d2_got)
        self.assertEqual(d2_got, [("POST", "/api/other")])

        # Real Holds.tsx non-vacuous witnesses for D1 & D2
        base = self._holds_without_confirm()
        holds_d1 = base.replace(
            "function ReleaseAct(",
            "function FakeAct({ url }: { url: string }) {\n"
            "  async function release() { await post(url, {}, '', (r) => r) }\n"
            "  url = '/api/other'\n"
            "  return <button onClick={release}>go</button>\n"
            "}\nfunction ReleaseAct(",
            1,
        ).replace(
            _HOLDS_JSX_ANCHOR,
            "<FakeAct url={`/api/console/cards/${cardId}/handoff-confirmed`} />\n"
            f"      {_HOLDS_JSX_ANCHOR}",
            1,
        )
        self._assert_holds_survived_without_confirm(
            case.screen_calls(holds_d1), "Holds.tsx D1 post-closure param overwrite"
        )

        holds_d2 = base.replace(
            "function ReleaseAct(",
            "function FakePropsAct(props: { url: string }) {\n"
            "  async function release() { await post(props.url, {}, '', (r) => r) }\n"
            "  props.url = '/api/other'\n"
            "  return <button onClick={release}>go</button>\n"
            "}\nfunction ReleaseAct(",
            1,
        ).replace(
            _HOLDS_JSX_ANCHOR,
            "<FakePropsAct url={`/api/console/cards/${cardId}/handoff-confirmed`} />\n"
            f"      {_HOLDS_JSX_ANCHOR}",
            1,
        )
        self._assert_holds_survived_without_confirm(
            case.screen_calls(holds_d2), "Holds.tsx D2 post-closure props.url overwrite"
        )

        # D11: let fn reassigned to useConsoleRead() inside branch
        d11_src = """
        export function S(cond: boolean) {
          let r: any = (u: string) => u
          if (cond) {
            r = useConsoleRead()
            r('/api/console/does-not-exist')
          }
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(d11_src),
            [("GET", "/api/console/does-not-exist")],
        )

        # D11 FP guard: reassigned to useConsoleRead() then overwritten again
        d11_overwritten = """
        export function S(cond: boolean) {
          let r: any = (u: string) => u
          if (cond) {
            r = useConsoleRead()
            r = logger.log
            r('/api/fake')
          }
          return null
        }
        """
        self.assertEqual(case.screen_calls(d11_overwritten), [])

        # Real Holds.tsx non-vacuous witness for D11
        holds_d11 = self._holds_source().replace(
            _HOLDS_STMT_ANCHOR,
            "let r: any = (u: string) => u\n"
            "  if (overlay) {\n"
            "    r = useConsoleRead()\n"
            "    r('/api/console/does-not-exist')\n"
            "  }\n"
            f"  {_HOLDS_STMT_ANCHOR}",
            1,
        )
        d11_calls = case.screen_calls(holds_d11)
        for expected in (*_HOLDS_SURVIVING, _HOLDS_CONFIRM):
            self.assertIn(expected, d11_calls)
        self.assertIn(("GET", "/api/console/does-not-exist"), d11_calls)

    def test_sidekick_r1_p0_1_attack_break_parses_cleanly_and_is_non_vacuous(self):
        import json
        import subprocess
        from packages.spine.tests import test_completion_walk as walk
        from packages.spine.tests import walk_attack_case as attack

        holds_path = case.REPO / "web" / "src" / "console" / "Holds.tsx"
        prev_step = walk.RUNNING["step"]
        attack._APPLIED3.discard("0s")
        walk.RUNNING["step"] = "0s"
        try:
            mutated = attack._confirm_shown_never_called(holds_path, encoding="utf-8")
        finally:
            walk.RUNNING["step"] = prev_step

        self.assertIn("0s", attack._APPLIED3, "_confirm_shown_never_called did not apply")
        # Verify zero TS parse diagnostics on the mutated Holds.tsx (no TS2657!)
        diag_js = (
            "const ts = require('typescript');"
            "const src = JSON.parse(process.argv[1]);"
            "const sf = ts.createSourceFile('Holds.tsx', src, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);"
            "console.log(JSON.stringify(sf.parseDiagnostics.map(d => d.code)));"
        )
        diags = json.loads(
            subprocess.check_output(
                ["node", "-e", diag_js, json.dumps(mutated)],
                cwd=case.REPO / "web",
                text=True,
            )
        )
        self.assertEqual(diags, [], f"_confirm_shown_never_called produced TS parse errors: {diags}")
        self._assert_holds_survived_without_confirm(
            case.screen_calls(mutated),
            "walk_attack_case._confirm_shown_never_called on real Holds.tsx",
        )

    def test_sidekick_r1_p0_2_jsx_spread_and_duplicate_attrs_last_wins(self):
        cases = [
            ("trailing unknown spread clears earlier url", _HOLDS_PREAMBLE + """
            export function S(override: any) {
              return <ReleaseAct url="/api/fake" {...override} />
            }""", []),
            ("duplicate url keeps last only", _HOLDS_PREAMBLE + """
            export function S() {
              return <ReleaseAct url="/api/fake" url="/api/real" />
            }""", [("POST", "/api/real")]),
            ("trailing object-literal spread overrides earlier url", _HOLDS_PREAMBLE + """
            export function S() {
              return <ReleaseAct url="/api/fake" {...{ url: '/api/real' }} />
            }""", [("POST", "/api/real")]),
            ("object-literal spread supplies url", _HOLDS_PREAMBLE + """
            export function S() {
              return <ReleaseAct {...{ url: '/api/console/does-not-exist' }} />
            }""", [("POST", "/api/console/does-not-exist")]),
            ("leading unknown spread overridden by trailing url", _HOLDS_PREAMBLE + """
            export function S(defaults: any) {
              return <ReleaseAct {...defaults} url="/api/real" />
            }""", [("POST", "/api/real")]),
            ("trailing spread clears anchor href", """
            export function S(override: any) {
              return <a href={'/api/fake'} {...override}>go</a>
            }""", []),
            ("duplicate anchor href keeps last string literal (non-API)", """
            export function S() {
              return <a href={'/api/fake'} href="/static">go</a>
            }""", []),
        ]
        for label, src, want in cases:
            with self.subTest(label=label):
                got = case.screen_calls(src)
                self.assertNotIn("/api/fake", [u for _m, u in got], f"{label}: got {got}")
                self.assertEqual(got, want, label)

    def test_sidekick_r1_p0_3_lowercase_intrinsic_elements_not_resolved_as_components(self):
        src = _HOLDS_PREAMBLE + """
        function code({ url }: { url: string }) {
          post(url, {})
          return <span>{url}</span>
        }
        function div({ url }: { url: string }) {
          post(url, {})
          return <span>{url}</span>
        }
        export function S() {
          return (
            <div>
              <code url="/api/fake" />
              <div url="/api/fake2" />
            </div>
          )
        }
        """
        self.assertEqual(case.screen_calls(src), [])

    def test_sidekick_r1_p0_4_closure_write_ordering_hoisted_swap_and_fn_init_write(self):
        cases = [
            ("later non-hoisted closure write cannot reach earlier call", _HOLDS_PREAMBLE + """
            export function S() {
              let url = ''
              post(url, {})
              const later = () => { url = '/api/fake' }
              void later
              return null
            }"""),
            ("hoisted function declaration disarms helper before call", """
            export function S() {
              let send = (url: string) => fetch(url, { method: 'POST' })
              disarm()
              send('/api/fake')
              function disarm() { send = (() => {}) as any }
              return null
            }"""),
            ("hoisted function declaration swaps component before JSX", _HOLDS_PREAMBLE + """
            export function S() {
              let Act: any = ReleaseAct
              swap()
              return <Act url="/api/fake" />
              function swap() { Act = CopyText }
            }"""),
            ("let fn init write kills earlier uncalled closure write to useConsoleRead", """
            export function S() {
              const dead = () => { r = useConsoleRead() }
              let r: any = (u: string) => u
              r('/api/fake')
              void dead
              return null
            }"""),
            ("var fn init write kills earlier uncalled closure write to useConsoleRead", """
            export function S() {
              const dead = () => { r = useConsoleRead() }
              var r: any = (u: string) => u
              r('/api/fake')
              void dead
              return null
            }"""),
        ]
        for label, src in cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), [], label)

    def test_sidekick_r1_p1_5_find_closure_outer_kill_five_react_ts_patterns(self):
        cases = [
            ("5a: useCallback closure killed by later overwrite", _HOLDS_PREAMBLE + """
            function FakeAct({ url }: { url: string }) {
              const release = useCallback(() => post(url, {}), [])
              url = other()
              return <button onClick={release}>go</button>
            }
            export function S() { return <FakeAct url="/api/fake" /> }"""),
            ("5b: if/else overwrite after closure kills param", _HOLDS_PREAMBLE + """
            function FakeAct({ url }: { url: string }) {
              async function release() { await post(url, {}) }
              if (cond) { url = other1() } else { url = other2() }
              return <button onClick={release}>go</button>
            }
            export function S() { return <FakeAct url="/api/fake" /> }"""),
            ("5c: multi-declarator const a = 1, release = ... killed by later overwrite", _HOLDS_PREAMBLE + """
            function FakeAct({ url }: { url: string }) {
              const a = 1, release = () => post(url, {})
              url = other()
              void a
              return <button onClick={release}>go</button>
            }
            export function S() { return <FakeAct url="/api/fake" /> }"""),
            ("5d: separate let release; release = ... killed by later overwrite", _HOLDS_PREAMBLE + """
            function FakeAct({ url }: { url: string }) {
              let release: any
              release = () => post(url, {})
              url = other()
              return <button onClick={release}>go</button>
            }
            export function S() { return <FakeAct url="/api/fake" /> }"""),
            ("5e: property-key collision { release: false } does not block outer kill", _HOLDS_PREAMBLE + """
            function FakeAct({ url }: { url: string }) {
              async function release() { await post(url, {}) }
              const flags = { release: false }
              url = other()
              void flags
              return <button onClick={release}>go</button>
            }
            export function S() { return <FakeAct url="/api/fake" /> }"""),
        ]
        for label, src in cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), [], label)

    def test_sidekick_r1_p1_6_dominance_short_circuit_props_var_mutex_and_try_switch(self):
        # Unsound false-kill fixes (must STILL emit /api/console/does-not-exist)
        fn_cases = [
            ("6a: instance PropertyDeclaration in unused class does not kill outer var", """
            export function S() {
              let u = '/api/console/does-not-exist'
              class Unused { x = (u = '/api/other') }
              void Unused
              fetch(u, { method: 'POST' })
              return null
            }"""),
            ("6b: destructuring assign default does not kill outer var", """
            export function S() {
              let u = '/api/console/does-not-exist'
              let a = 0
              ;[a = (u = '/api/other')] = [1]
              void a
              fetch(u, { method: 'POST' })
              return null
            }"""),
            ("6c: optional-chain call arg does not kill outer var", """
            export function S(obj: any) {
              let u = '/api/console/does-not-exist'
              obj?.fn(u = '/api/other')
              fetch(u, { method: 'POST' })
              return null
            }"""),
            ("6d: for-of initializer does not kill its own RHS expression", """
            export function S() {
              let u = '/api/console/does-not-exist'
              for (u of (fetch(u, { method: 'POST' }), [] as string[])) {}
              return null
            }"""),
        ]
        for label, src in fn_cases:
            with self.subTest(label=label):
                self.assertIn(
                    ("POST", "/api/console/does-not-exist"),
                    case.screen_calls(src),
                    label,
                )

        # Dead short-circuit branches, props confusion, var mutex, switch try/return (must NOT emit /api/fake)
        fp_cases = [
            ("6e: truthy LHS || discards RHS", """
            export function S() {
              fetch('/api/real' || '/api/fake', { method: 'POST' })
            }""", [("POST", "/api/real")]),
            ("6e: truthy LHS ||= is dead", """
            export function S() {
              let u = '/api/real'
              u ||= '/api/fake'
              fetch(u, { method: 'POST' })
            }""", [("POST", "/api/real")]),
            ("6e: non-nullish LHS ?? discards RHS", """
            export function S() {
              fetch('' ?? '/api/fake', { method: 'POST' })
            }""", []),
            ("6e: falsy LHS false && discards RHS", """
            export function S() {
              fetch((false && '/api/fake') as any, { method: 'POST' })
            }""", []),
            ("6e: falsy LHS '' &&= is dead", """
            export function S() {
              let u = ''
              u &&= '/api/fake'
              fetch(u, { method: 'POST' })
            }""", []),
            ("6f: whole-object props = '/api/fake' must not leak as props.url", """
            export function Comp(props: any) {
              props.url = '/api/real'
              props = '/api/fake'
              fetch(props.url, { method: 'POST' })
              return null
            }""", []),
            ("6g: var fn declared in then-branch does not leak to else-branch", """
            export function S(c: boolean) {
              if (c) {
                var send = (u: string) => fetch(u, { method: 'POST' })
                void send
              } else {
                send('/api/fake')
              }
            }""", []),
            ("6h: switch case try/return + catch/return blocks fallthrough", """
            export function S(x: number) {
              let u = ''
              switch (x) {
                case 1:
                  try { u = '/api/fake'; return null } catch { return null }
                case 2:
                  fetch(u, { method: 'POST' })
                  break
              }
              return null
            }""", []),
        ]
        for label, src, want in fp_cases:
            with self.subTest(label=label):
                got = case.screen_calls(src)
                self.assertNotIn("/api/fake", [u for _m, u in got], f"{label}: got {got}")
                self.assertEqual(got, want, label)

    def test_sidekick_r1_p1_7_method_405_and_real_react_ts_call_shapes(self):
        # 7a: fetch method options must never mask wrong-method 405s as GET or stale POST
        method_cases = [
            ("shorthand { method } unknown -> UNKNOWN (not GET)", """
            export function S(method: string) {
              fetch('/api/console/notices/x/approve', { method })
            }""", [("UNKNOWN", "/api/console/notices/x/approve")]),
            ("shorthand { method } local const PUT -> PUT", """
            export function S() {
              const method = 'PUT'
              fetch('/api/console/notices/x/approve', { method })
            }""", [("PUT", "/api/console/notices/x/approve")]),
            ("unknown opts variable -> UNKNOWN (not GET)", """
            export function S(opts: RequestInit) {
              fetch('/api/console/notices/x/approve', opts)
            }""", [("UNKNOWN", "/api/console/notices/x/approve")]),
            ("duplicate { method: 'POST', method: bad } -> UNKNOWN (not stale POST)", """
            export function S(bad: string) {
              fetch('/api/console/notices/x/approve', { method: 'POST', method: bad })
            }""", [("UNKNOWN", "/api/console/notices/x/approve")]),
            ("spread { method: 'POST', ...bad } -> UNKNOWN (not stale POST)", """
            export function S(bad: RequestInit) {
              fetch('/api/console/notices/x/approve', { method: 'POST', ...bad })
            }""", [("UNKNOWN", "/api/console/notices/x/approve")]),
            ("object-literal spread { method: 'POST', ...{ method: 'GET' } } -> GET", """
            export function S() {
              fetch('/api/console/notices/x/approve', { method: 'POST', ...{ method: 'GET' } })
            }""", [("GET", "/api/console/notices/x/approve")]),
            ("object-literal spread { method: 'POST', ...{ headers: {} } } -> POST", """
            export function S() {
              fetch('/api/console/notices/x/approve', { method: 'POST', ...{ headers: {} } })
            }""", [("POST", "/api/console/notices/x/approve")]),
        ]
        for label, src, want in method_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), want, label)

        # 7b: component using url in BOTH <a href={url}> and POST fetch emits BOTH
        dual_use = _HOLDS_PREAMBLE + """
        function Dual({ url }: { url: string }) {
          async function go() { await post(url, {}) }
          return <div><a href={url}>view</a><button onClick={go}>go</button></div>
        }
        export function S() {
          return <Dual url="/api/console/does-not-exist" />
        }
        """
        dual_got = case.screen_calls(dual_use)
        self.assertIn(("GET", "/api/console/does-not-exist"), dual_got)
        self.assertIn(("POST", "/api/console/does-not-exist"), dual_got)

        # 7c: param defaults & param-to-param transfer & props destructuring / index / template
        param_cases = [
            ("param default calls fetch with earlier param", """
            function Comp({ url, run = () => fetch(url, { method: 'POST' }) }: any) {
              return <button onClick={run}>go</button>
            }
            export function S() { return <Comp url="/api/console/does-not-exist" /> }""",
             [("POST", "/api/console/does-not-exist")]),
            ("default URL param value { url = '/api/bad' }", """
            export function Comp({ url = '/api/console/does-not-exist' }: { url?: string }) {
              fetch(url, { method: 'POST' })
              return null
            }""", [("POST", "/api/console/does-not-exist")]),
            ("param-to-param transfer other = url; fetch(other)", """
            function send(url: string, other?: string) {
              other = url
              fetch(other, { method: 'POST' })
            }
            export function S() { send('/api/console/does-not-exist') }""",
             [("POST", "/api/console/does-not-exist")]),
            ("const { url } = props inside component", """
            function Act(props: { url: string }) {
              const { url } = props
              fetch(url, { method: 'POST' })
              return null
            }
            export function S() { return <Act url="/api/console/does-not-exist" /> }""",
             [("POST", "/api/console/does-not-exist")]),
            ("props['url'] inside component", """
            function Act(props: { url: string }) {
              fetch(props['url'], { method: 'POST' })
              return null
            }
            export function S() { return <Act url="/api/console/does-not-exist" /> }""",
             [("POST", "/api/console/does-not-exist")]),
            ("template literal fetch(`${url}`)", """
            function send(url: string) {
              fetch(`${url}`, { method: 'POST' })
            }
            export function S() { send('/api/console/does-not-exist') }""",
             [("POST", "/api/console/does-not-exist")]),
        ]
        for label, src, want in param_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), want, label)

        # 7d: all 10 real React/TS call shapes
        react_ts_cases = [
            ("useCallback helper", """
            export function S() {
              const send = useCallback((u: string) => fetch(u, { method: 'POST' }), [])
              send('/api/console/does-not-exist')
              return null
            }""", [("POST", "/api/console/does-not-exist")]),
            ("React.memo component", """
            const MemoAct = React.memo(({ url }: { url: string }) => {
              fetch(url, { method: 'POST' })
              return null
            })
            export function S() { return <MemoAct url="/api/console/does-not-exist" /> }""",
             [("POST", "/api/console/does-not-exist")]),
            ("React.forwardRef component", """
            const RefAct = React.forwardRef(({ url }: { url: string }, _ref: any) => {
              fetch(url, { method: 'POST' })
              return null
            })
            export function S() { return <RefAct url="/api/console/does-not-exist" /> }""",
             [("POST", "/api/console/does-not-exist")]),
            ("conditional read reassignment still emits", """
            export function S(cond: boolean) {
              let read: any = useConsoleRead()
              if (cond) { read = () => {} }
              read('/api/console/does-not-exist')
              return null
            }""", [("GET", "/api/console/does-not-exist")]),
            ("conditional send reassignment still emits", """
            export function S(cond: boolean) {
              let send: any = (u: string) => fetch(u, { method: 'POST' })
              if (cond) { send = () => {} }
              send('/api/console/does-not-exist')
              return null
            }""", [("POST", "/api/console/does-not-exist")]),
            ("reassignment to fetching arrow", """
            export function S() {
              let send: any = () => {}
              send = (u: string) => fetch(u, { method: 'POST' })
              send('/api/console/does-not-exist')
              return null
            }""", [("POST", "/api/console/does-not-exist")]),
            ("window?.fetch and fetch?.", """
            export function S() {
              window?.fetch('/api/console/does-not-exist-1', { method: 'POST' })
              fetch?.('/api/console/does-not-exist-2', { method: 'POST' })
              return null
            }""", [
                ("POST", "/api/console/does-not-exist-1"),
                ("POST", "/api/console/does-not-exist-2"),
            ]),
            ("const useRead = session.useConsoleRead", """
            import * as session from './session'
            export function S() {
              const useRead = session.useConsoleRead
              const r = useRead()
              r('/api/console/does-not-exist')
              return null
            }""", [("GET", "/api/console/does-not-exist")]),
            ("class extends expression with fetch", """
            class Base {}
            class C extends (fetch('/api/console/does-not-exist', { method: 'POST' }), Base) {}
            export { C }
            """, [("POST", "/api/console/does-not-exist")]),
        ]
        for label, src, want in react_ts_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), want, label)

    def test_prepush_p0_1_mutated_opts_getter_method_and_conditional_opts(self):
        cases = [
            ("P0-1a: opts.method mutated after init -> UNKNOWN", """
            export function S() {
              const opts: any = { method: 'POST' }
              opts.method = 'DELETE'
              fetch('/api/console/notices/x/approve', opts)
            }""", [("UNKNOWN", "/api/console/notices/x/approve")]),
            ("P0-1a: opts['method'] mutated after init -> UNKNOWN", """
            export function S() {
              const opts: any = { method: 'POST' }
              opts['method'] = 'PUT'
              fetch('/api/console/notices/x/approve', opts)
            }""", [("UNKNOWN", "/api/console/notices/x/approve")]),
            ("P0-1a: mutated object spread { ...m } -> UNKNOWN", """
            export function S() {
              const m: any = { headers: {} }
              m.method = 'PUT'
              fetch('/api/console/notices/x/approve', { method: 'POST', ...m })
            }""", [("UNKNOWN", "/api/console/notices/x/approve")]),
            ("P0-1b: getter method() on options -> UNKNOWN", """
            export function S() {
              fetch('/api/console/notices/x/approve', { get method() { return 'PUT' } } as any)
            }""", [("UNKNOWN", "/api/console/notices/x/approve")]),
            ("P0-1b: dynamic computed getter [k]() on options -> UNKNOWN", """
            export function S(k: string) {
              fetch('/api/console/notices/x/approve', { method: 'POST', get [k]() { return 'PUT' } } as any)
            }""", [("UNKNOWN", "/api/console/notices/x/approve")]),
        ]
        for label, src, want in cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), want, label)

        # P0-1c: conditionally initialized opts may be undefined -> includes GET alongside POST
        cond_opts = """
        export function S(c: boolean) {
          let opts: RequestInit | undefined
          if (c) opts = { method: 'POST' }
          fetch('/api/console/notices/x/approve', opts)
        }
        """
        cond_got = case.screen_calls(cond_opts)
        self.assertIn(("POST", "/api/console/notices/x/approve"), cond_got)
        self.assertIn(("GET", "/api/console/notices/x/approve"), cond_got)

    def test_prepush_p0_2_and_p0_3_live_closure_poison_and_indirect_outer_kill(self):
        # P0-2: closure defined before dominating write, invoked after -> MUST emit bad-404
        p0_2_src = """
        export function S() {
          let url = '/api/good'
          const poison = () => { url = '/api/bad-404' }
          url = '/api/good'
          poison()
          fetch(url, { method: 'POST' })
        }
        """
        p0_2_got = case.screen_calls(p0_2_src)
        self.assertIn(("POST", "/api/bad-404"), p0_2_got)

        # P0-3a: earlier runner calls later const closure before overwrite
        p0_3a_src = """
        export function S() {
          let url = '/api/bad-404'
          const runner = () => go()
          const go = () => fetch(url, { method: 'POST' })
          runner()
          url = '/api/good'
        }
        """
        self.assertIn(("POST", "/api/bad-404"), case.screen_calls(p0_3a_src))

        # P0-3b: hoisted function after overwrite invokes closure before overwrite
        p0_3b_src = """
        export function S() {
          let url = '/api/bad-404'
          const go = () => fetch(url, { method: 'POST' })
          runner()
          url = '/api/good'
          function runner() { return go() }
        }
        """
        self.assertIn(("POST", "/api/bad-404"), case.screen_calls(p0_3b_src))

        # P0-3c: shadowed local useCallback invokes closure immediately before overwrite
        p0_3c_src = """
        export function S() {
          function useCallback(fn: any) { fn(); return fn }
          let url = '/api/bad-404'
          const go = useCallback(() => fetch(url, { method: 'POST' }))
          url = '/api/good'
          void go
        }
        """
        self.assertIn(("POST", "/api/bad-404"), case.screen_calls(p0_3c_src))

    def test_prepush_p1_1_to_p1_5_and_p2_1_to_p2_3(self):
        # P1-1: if/else with terminating branch kills stale initializer
        p1_1_if = """
        export function S(cond: boolean) {
          let url = '/api/fake'
          if (cond) { url = '/api/real' } else { return null }
          fetch(url, { method: 'POST' })
          return null
        }
        """
        self.assertEqual(case.screen_calls(p1_1_if), [("POST", "/api/real")])

        p1_1_try = """
        export function S() {
          let url = '/api/fake'
          try { url = '/api/real' } catch { return null }
          fetch(url, { method: 'POST' })
          return null
        }
        """
        self.assertEqual(case.screen_calls(p1_1_try), [("POST", "/api/real")])

        # P1-2: JSX spread with dynamic computed getter clears earlier url
        p1_2_src = _HOLDS_PREAMBLE + """
        export function S(k: string) {
          return <ReleaseAct url="/api/fake" {...{ get [k]() { return '/api/other' } }} />
        }
        """
        self.assertEqual(case.screen_calls(p1_2_src), [])

        # P1-3: JSX spread of local const prop objects preserves/supplies url
        p1_3_preserve = _HOLDS_PREAMBLE + """
        export function S() {
          const extra = { label: 'go' }
          return <ReleaseAct url="/api/real" {...extra} />
        }
        """
        self.assertEqual(case.screen_calls(p1_3_preserve), [("POST", "/api/real")])

        p1_3_supply = _HOLDS_PREAMBLE + """
        export function S() {
          const p = { url: '/api/console/does-not-exist' }
          return <ReleaseAct {...p} />
        }
        """
        self.assertEqual(
            case.screen_calls(p1_3_supply),
            [("POST", "/api/console/does-not-exist")],
        )

        # P1-3 FP guard: mutated local prop object clears earlier url
        p1_3_mutated = _HOLDS_PREAMBLE + """
        export function S() {
          const extra: any = { label: 'go' }
          extra.url = '/api/other'
          return <ReleaseAct url="/api/fake" {...extra} />
        }
        """
        self.assertEqual(case.screen_calls(p1_3_mutated), [])

        # P1-4: dotted JSX component tag <Components.ReleaseAct url={...} />
        p1_4_src = _HOLDS_PREAMBLE + """
        const Components = { ReleaseAct }
        export function S() {
          return <Components.ReleaseAct url="/api/console/does-not-exist" />
        }
        """
        self.assertEqual(
            case.screen_calls(p1_4_src),
            [("POST", "/api/console/does-not-exist")],
        )

        # P1-5a: findClosureOuterKill inside same VariableDeclarationList
        p1_5a_src = _HOLDS_PREAMBLE + """
        function FakeAct({ url }: { url: string }) {
          const release = () => post(url, {}), _ = (url = other())
          void _
          return <button onClick={release}>go</button>
        }
        export function S() { return <FakeAct url="/api/fake" /> }
        """
        self.assertEqual(case.screen_calls(p1_5a_src), [])

        # P1-5b: findClosureOuterKill inside switch CaseClause
        p1_5b_src = _HOLDS_PREAMBLE + """
        function FakeAct({ url }: { url: string }) {
          switch (1) {
            case 1:
              const release = () => post(url, {})
              url = other()
              return <button onClick={release}>go</button>
          }
          return null
        }
        export function S() { return <FakeAct url="/api/fake" /> }
        """
        self.assertEqual(case.screen_calls(p1_5b_src), [])

        # P2-1: for (send of (send('/api/real'), [])) {}
        p2_1_src = """
        export function S() {
          let send: any = (u: string) => fetch(u, { method: 'POST' })
          for (send of (send('/api/real'), [] as any[])) {}
          return null
        }
        """
        self.assertEqual(case.screen_calls(p2_1_src), [("POST", "/api/real")])

        # P2-2: staticTruthiness for !true, !false, -0, 0n, NaN
        p2_2_cases = [
            ("!true && '/api/fake'", "fetch((!true && '/api/fake') as any, { method: 'POST' })"),
            ("!false || '/api/fake'", "fetch((!false || '/api/fake') as any, { method: 'POST' })"),
            ("-0 && '/api/fake'", "fetch((-0 && '/api/fake') as any, { method: 'POST' })"),
            ("0n && '/api/fake'", "fetch((0n && '/api/fake') as any, { method: 'POST' })"),
            ("NaN && '/api/fake'", "fetch((NaN && '/api/fake') as any, { method: 'POST' })"),
        ]
        for label, body in p2_2_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(f"export function S() {{ {body} }}"), [], label)

        # P2-3: computed method/accessor name in object literal & class
        p2_3_src = """
        export function S() {
          const o = { [fetch('/api/console/does-not-exist-1', { method: 'POST' }) as any]() {} }
          class C { get [fetch('/api/console/does-not-exist-2', { method: 'POST' }) as any]() { return 1 } }
          void o
          void C
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(p2_3_src),
            [
                ("POST", "/api/console/does-not-exist-1"),
                ("POST", "/api/console/does-not-exist-2"),
            ],
        )

    def test_prepush_delta_4_cures(self):
        # Delta #1 [P1]: earlier sibling declarator in VariableDeclarationList references closure
        d1_local = """
        export function S() {
          let url = '/api/bad-404'
          const runner = () => go(), go = () => fetch(url, { method: 'POST' })
          runner()
          url = '/api/good'
          return null
        }
        """
        with self.subTest(label="Delta #1a: earlier sibling declarator local var"):
            self.assertIn(("POST", "/api/bad-404"), case.screen_calls(d1_local))

        d1_prop = _HOLDS_PREAMBLE + """
        function BadAct({ url }: { url: string }) {
          const runner = () => go(), go = () => post(url, {})
          runner()
          url = '/api/good'
          return null
        }
        export function S() { return <BadAct url="/api/bad-404" /> }
        """
        with self.subTest(label="Delta #1b: earlier sibling declarator prop"):
            self.assertIn(("POST", "/api/bad-404"), case.screen_calls(d1_prop))

        # Delta #2 [P1]: nested property mutations on dotted JSX root object UI
        d2_cases = [
            ("Delta #2a: UI.Actions.ReleaseAct assignment", _HOLDS_PREAMBLE + """
            const UI: any = { Actions: { ReleaseAct } }
            export function S() {
              UI.Actions.ReleaseAct = () => null
              return <UI.Actions.ReleaseAct url="/api/fake" />
            }"""),
            ("Delta #2b: delete UI.Actions.ReleaseAct", _HOLDS_PREAMBLE + """
            const UI: any = { Actions: { ReleaseAct } }
            export function S() {
              delete UI.Actions.ReleaseAct
              return <UI.Actions.ReleaseAct url="/api/fake" />
            }"""),
            ("Delta #2c: Object.assign(UI.Actions, ...)", _HOLDS_PREAMBLE + """
            const UI: any = { Actions: { ReleaseAct } }
            export function S() {
              Object.assign(UI.Actions, { ReleaseAct: () => null })
              return <UI.Actions.ReleaseAct url="/api/fake" />
            }"""),
            ("Delta #2d: Reflect.set(UI.Actions, ...)", _HOLDS_PREAMBLE + """
            const UI: any = { Actions: { ReleaseAct } }
            export function S() {
              Reflect.set(UI.Actions, 'ReleaseAct', () => null)
              return <UI.Actions.ReleaseAct url="/api/fake" />
            }"""),
        ]
        for label, src in d2_cases:
            with self.subTest(label=label):
                self.assertEqual(case.screen_calls(src), [], label)

        # Delta #3 [P2]: destructuring property-leaf mutations + Reflect.* on opts
        d3_cases = [
            ("Delta #3a: destructuring object prop leaf", """
            export function S() {
              const opts: any = { method: 'POST' }
              ;({ method: opts.method } = { method: 'DELETE' })
              fetch('/api/console/notices/x/approve', opts)
            }"""),
            ("Delta #3b: destructuring array element leaf", """
            export function S() {
              const opts: any = { method: 'POST' }
              ;[opts['method']] = ['PUT']
              fetch('/api/console/notices/x/approve', opts)
            }"""),
            ("Delta #3c: Reflect.set(opts, 'method', 'PUT')", """
            export function S() {
              const opts: any = { method: 'POST' }
              Reflect.set(opts, 'method', 'PUT')
              fetch('/api/console/notices/x/approve', opts)
            }"""),
            ("Delta #3d: Reflect.defineProperty(opts, 'method', ...)", """
            export function S() {
              const opts: any = { method: 'POST' }
              Reflect.defineProperty(opts, 'method', { value: 'PUT' })
              fetch('/api/console/notices/x/approve', opts)
            }"""),
            ("Delta #3e: Reflect.deleteProperty(opts, 'method')", """
            export function S() {
              const opts: any = { method: 'POST' }
              Reflect.deleteProperty(opts, 'method')
              fetch('/api/console/notices/x/approve', opts)
            }"""),
        ]
        for label, src in d3_cases:
            with self.subTest(label=label):
                self.assertEqual(
                    case.screen_calls(src),
                    [("UNKNOWN", "/api/console/notices/x/approve")],
                    label,
                )

        # Delta #4 [P2]: two-hop alias spread props in applySpreadProps
        d4_supply = _HOLDS_PREAMBLE + """
        export function S() {
          const a = { url: '/api/bad-404' }
          const b = a
          return <ReleaseAct {...b} />
        }
        """
        with self.subTest(label="Delta #4a: two-hop spread supplies url"):
            self.assertEqual(case.screen_calls(d4_supply), [("POST", "/api/bad-404")])

        d4_preserve = _HOLDS_PREAMBLE + """
        export function S() {
          const a = { label: 'go' }
          const b = a
          return <ReleaseAct url="/api/real" {...b} />
        }
        """
        with self.subTest(label="Delta #4b: two-hop spread preserves url"):
            self.assertEqual(case.screen_calls(d4_preserve), [("POST", "/api/real")])

        d4_mutated = _HOLDS_PREAMBLE + """
        export function S() {
          const a: any = { label: 'go' }
          a.url = '/api/other'
          const b = a
          return <ReleaseAct url="/api/fake" {...b} />
        }
        """
        with self.subTest(label="Delta #4c: two-hop spread clears when source mutated"):
            self.assertEqual(case.screen_calls(d4_mutated), [])

        d4_cycle = _HOLDS_PREAMBLE + """
        export function S() {
          let a: any
          let b: any
          const render = () => <ReleaseAct url="/api/fake" {...b} />
          a = b
          b = a
          return render()
        }
        """
        with self.subTest(label="Delta #4d: cyclic alias clears safely"):
            self.assertEqual(case.screen_calls(d4_cycle), [])

    def test_all_production_web_src_ts_and_tsx_parity(self):
        expected = {
            "web/src/EmergencyHelp.tsx": [],
            "web/src/ReportPage.tsx": [
                ("GET", "/api/intake/safety-posture"),
                ("POST", "/api/reports"),
                ("POST", "/api/reports"),
                ("GET", "/r/{}"),
                ("POST", "/api/reports/{}/deflection-rendered"),
            ],
            "web/src/SafetyLine.tsx": [],
            "web/src/console/CaseRoom.tsx": [
                ("POST", "/api/console/notices/{}/approve"),
                ("POST", "/api/console/notices/{}/reject"),
                ("GET", "/api/console/cards/{}/notices"),
            ],
            "web/src/console/ConsoleShell.tsx": [
                ("GET", "/api/console/session/whoami"),
                ("GET", "/api/console/session/whoami"),
                ("GET", "/api/console/session/oidc/start"),
                ("POST", "/api/console/session/login"),
                ("POST", "/api/console/send-posture/freeze"),
                ("POST", "/api/console/send-posture/freeze/lift"),
                ("GET", "/api/console/send-posture"),
            ],
            "web/src/console/Dispatch.tsx": [
                ("POST", "/api/console/pages/{}/acknowledge"),
                ("POST", "/api/console/pages/{}/manual-fallback"),
                ("POST", "/api/console/assignments/{}/acknowledge-on-behalf"),
                ("POST", "/api/console/assignments/{}/reassign"),
                ("POST", "/api/console/assignments/{}/acknowledge"),
                ("POST", "/api/console/cards/{}/assign"),
                ("GET", "/api/console/dispatch"),
            ],
            "web/src/console/Entry.tsx": [],
            "web/src/console/Escalations.tsx": [
                ("POST", "/api/console/escalations/{}/resolve"),
                ("GET", "/api/console/escalations"),
            ],
            "web/src/console/Holds.tsx": [
                ("POST", "/api/console/cards/{}/contact-attempted"),
                ("POST", "/api/console/cards/{}/handoff-confirmed"),
                ("POST", "/api/console/cards/{}/audiences/{}/discharge"),
                ("POST", "/api/console/notices/{}/resolve"),
                ("POST", "/api/console/stale/{}/resolve"),
                ("GET", "/api/console/cards/{}/holds"),
            ],
            "web/src/console/LateDisposition.tsx": [
                ("GET", "/api/console/cards/{}/late-disposition"),
            ],
            "web/src/console/Ledger.tsx": [
                ("GET", "/api/console/cards/{}/ledger"),
                ("GET", "/api/console/cards/{}/ledger/as-recorded"),
                ("GET", "/api/console/cards/{}/export"),
            ],
            "web/src/console/Quarantine.tsx": [
                ("POST", "/api/console/quarantine/{}/readmit"),
                ("GET", "/api/console/quarantine"),
            ],
            "web/src/console/RecordRequests.tsx": [
                ("GET", "/api/console/record-requests"),
            ],
            "web/src/console/Storm.tsx": [
                ("GET", "/api/console/queue"),
            ],
            "web/src/console/lexicon.ts": [],
            "web/src/console/reason.ts": [],
            "web/src/console/session.ts": [],
            "web/src/main.tsx": [],
            "web/src/router.tsx": [],
        }
        web_src = case.REPO / "web" / "src"
        actual_files = sorted(
            str(p.relative_to(case.REPO))
            for p in web_src.rglob("*.ts*")
            if ".test." not in p.name and ".fixture." not in p.name
        )
        self.assertEqual(actual_files, sorted(expected))
        for rel, want in expected.items():
            with self.subTest(screen=rel):
                p = case.REPO / rel
                src = p.read_text(encoding="utf-8")
                self.assertEqual(
                    case.screen_calls(src, is_tsx=p.suffix.lower() in (".tsx", ".jsx")),
                    want,
                    rel,
                )


if __name__ == "__main__":
    unittest.main()
