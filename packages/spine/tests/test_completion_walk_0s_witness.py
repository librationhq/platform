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
