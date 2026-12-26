"""Zero-database witnesses for the completion walk's #812 step 0s guard
(`walk_case.screen_calls` per-component `url`-prop binding).
"""
import os
import pathlib
import signal
import unittest
from unittest import mock

from packages.spine.api.app import app as spine_app
from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_attack_case as attack
from packages.spine.tests import walk_case as case
from packages.spine.tests import work_count


def _run_step_0s():
    """Run step 0s directly against the FastAPI app with zero database."""
    step = walk.CompletionWalk(
        "test_01_the_screens_the_result_names_are_the_ones_on_main")
    step.app = spine_app
    step.test_01_the_screens_the_result_names_are_the_ones_on_main()


class ScreenCallsUrlPropBindingTests(unittest.TestCase):
    """Step 0s (#812): `screen_calls` counts a JSX `url` prop as a call ONLY
    when the enclosing JSX component receives `url` and fetches it."""

    def test_confirm_shown_never_called_drops_handoff_confirmed(self):
        holds_path = case.REPO / "web" / "src" / "console" / "Holds.tsx"
        attack._APPLIED3.clear()
        prev = walk.RUNNING["step"]
        walk.RUNNING["step"] = "0s"
        try:
            mutated = attack._confirm_shown_never_called(
                holds_path, encoding="utf-8")
        finally:
            walk.RUNNING["step"] = prev
        self.assertIn("0s", attack._APPLIED3)
        calls = case.screen_calls(mutated)
        self.assertNotIn(
            ("POST", "/api/console/cards/{}/handoff-confirmed"), calls,
            "display prop `<CopyText url=... />` must not count as a call")
        self.assertIn(
            ("POST", "/api/console/cards/{}/contact-attempted"), calls)
        self.assertIn(("GET", "/api/console/cards/{}/holds"), calls)

    def test_step_0s_fails_under_all_four_walk_attacks_zero_db(self):
        for label, hook, applied in (
            ("display prop only", attack._confirm_shown_never_called,
             attack._APPLIED3),
            ("comment only", attack._old_route_left_in_a_comment,
             attack._APPLIED),
            ("renamed route", attack._holds_no_longer_calls_its_route, None),
            ("wrong method PUT", attack._approve_posts_as_put, None),
        ):
            with self.subTest(attack=label):
                if applied is not None:
                    applied.clear()
                prev = walk.RUNNING["step"]
                walk.RUNNING["step"] = "0s"
                try:
                    with mock.patch.object(pathlib.Path, "read_text", hook):
                        with self.assertRaises(AssertionError):
                            _run_step_0s()
                finally:
                    walk.RUNNING["step"] = prev
                if applied is not None:
                    self.assertIn("0s", applied)

    def test_display_vs_fetching_component_in_same_file(self):
        source = """
        async function post(url: string, body: unknown) {
          return fetch(url, { method: 'POST', body: JSON.stringify(body) })
        }
        function CopyText({ url }: { url: string }) {
          return <code>{url}</code>
        }
        function ConfirmAct({ url }: { url: string }) {
          async function go() {
            await post(url, { ok: true })
          }
          return <button onClick={go}>Confirm</button>
        }
        export function Panel({ id }: { id: string }) {
          return (
            <div>
              <ConfirmAct url="/api/a" />
              <ConfirmAct url='/api/a2' />
              <ConfirmAct url={'/api/a3'} />
              <ConfirmAct url={`/api/a4/${id}`} />
              <CopyText url="/api/b" />
              <CopyText url='/api/b2' />
              <CopyText url={'/api/b3'} />
              <CopyText url={`/api/b4/${id}`} />
              <UnknownDisplay url="/api/c" />
              <a url="/api/d">link</a>
              <div url={`/api/e/${id}`} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/a"),
                ("POST", "/api/a2"),
                ("POST", "/api/a3"),
                ("POST", "/api/a4/{}"),
            ],
        )

    def test_arrow_props_nested_jsx_and_gt_in_attrs_before_url(self):
        source = """
        async function post(url: string, body: unknown) {
          return fetch(url, { method: 'POST', body: JSON.stringify(body) })
        }
        function CopyText({ url }: { url: string; onDone?: () => void; label?: string; icon?: React.ReactNode }) {
          return <code>{url}</code>
        }
        function ConfirmAct({ url }: { url: string; onDone?: () => void; label?: string; cmp?: boolean; row?: unknown; icon?: React.ReactNode }) {
          return <button onClick={() => post(url, {})}>Go</button>
        }
        export function Panel({ id, x, y }: { id: string; x: number; y: number }) {
          return (
            <div>
              <ConfirmAct onDone={() => setX(1)} url="/api/a" />
              <CopyText onDone={() => setX(1)} url="/api/b" />
              <ConfirmAct
                label="a > b"
                cmp={x > y && y < 10}
                row={{ a: 1, cb: () => 2 }}
                /* comment > <CopyText */
                url={`/api/c/${id}`}
              />
              <CopyText
                label="a > b"
                onDone={() => setX(1)}
                /* <ConfirmAct */
                url={`/api/d/${id}`}
              />
              <ConfirmAct
                icon={<CopyText url="/api/nested-display" />}
                url="/api/outer-fetch"
              />
              <CopyText
                icon={<ConfirmAct url="/api/nested-fetch" />}
                url="/api/outer-display"
              />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/a"),
                ("POST", "/api/c/{}"),
                ("POST", "/api/outer-fetch"),
                ("POST", "/api/nested-fetch"),
            ],
        )

    def test_component_declaration_forms_and_param_bindings(self):
        source = """
        async function post(url: string, body: unknown) {
          return fetch(url, { method: 'POST', body: JSON.stringify(body) })
        }
        function Aliased({ url: target }: { url: string }) {
          return <button onClick={() => post(target, {})}>Go</button>
        }
        function SneakyReverseAlias({ label: url }: { label: string }) {
          return <button onClick={() => fetch(url, { method: 'POST' })}>No</button>
        }
        function PropsDirect(props: { url: string }) {
          return <button onClick={() => fetch(props.url, { method: 'POST' })}>Go</button>
        }
        function PropsLocalAlias(p: { url: string }) {
          const target = p.url
          const endpoint = target
          return <button onClick={() => post(endpoint, {})}>Go</button>
        }
        function PropsDestructured(p: { url: string }) {
          const { url: u } = p
          return <button onClick={() => fetch(u, { method: 'PUT' })}>Put</button>
        }
        const ArrowBlock = ({ url }: { url: string; onActed?: () => void }) => {
          async function run() {
            await post(url, {})
          }
          return <button onClick={run}>Go</button>
        }
        const TypedArrow: React.FC<{ url: string }> = ({ url }) => {
          return <button onClick={() => fetch(url)}>Get</button>
        }
        const FuncExpr = function({ url }: { url: string }) {
          return <button onClick={() => post(url, {})}>Go</button>
        }
        function GenericMultiLine<T>(
          { id, url, refusalKey = url, item, onActed }:
          { id: string; url: string; refusalKey?: string; item: T; onActed: () => void },
        ) {
          return <button onClick={() => { post(url, { id, item }); onActed() }}>Go</button>
        }
        function LocalHelperComp({ url }: { url: string }) {
          const send = (u: string) => fetch(u, { method: 'POST' })
          return <button onClick={() => send(url)}>Go</button>
        }
        const MemoAct = React.memo(({ url }: { url: string }) => {
          return <button onClick={() => post(url, {})}>Go</button>
        })
        export function Screen() {
          return (
            <div>
              <Aliased url="/api/aliased" />
              <SneakyReverseAlias url="/api/sneaky-ignored" />
              <PropsDirect url="/api/props-direct" />
              <PropsLocalAlias url="/api/props-alias" />
              <PropsDestructured url="/api/props-destr" />
              <ArrowBlock url="/api/arrow-block" />
              <TypedArrow url="/api/typed-arrow" />
              <FuncExpr url="/api/func-expr" />
              <GenericMultiLine id="1" url="/api/generic" item={1} onActed={() => {}} />
              <LocalHelperComp url="/api/local-helper" />
              <MemoAct url="/api/memo" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/aliased"),
                ("POST", "/api/props-direct"),
                ("POST", "/api/props-alias"),
                ("PUT", "/api/props-destr"),
                ("POST", "/api/arrow-block"),
                ("GET", "/api/typed-arrow"),
                ("POST", "/api/func-expr"),
                ("POST", "/api/generic"),
                ("POST", "/api/local-helper"),
                ("POST", "/api/memo"),
            ],
        )

    def test_shadowing_and_non_fetching_uses_never_count(self):
        source = """
        function copyHelper(url: string) {
          return navigator.clipboard.writeText(url)
        }
        async function post(url: string, body: unknown) {
          return fetch(url, { method: 'POST', body: JSON.stringify(body) })
        }
        function ConfirmAct({ url }: { url: string }) {
          return <button onClick={() => post(url, {})}>Go</button>
        }
        function CopyViaHelper({ url }: { url: string }) {
          return <button onClick={() => copyHelper(url)}>Copy</button>
        }
        function InnerFnShadow({ url }: { url: string }) {
          function unrelated(url: string) {
            return fetch(url, { method: 'POST' })
          }
          return <code>{url}</code>
        }
        function InnerArrowShadow({ url }: { url: string }) {
          const unrelated = (url: string) => post(url, {})
          return <code>{url}</code>
        }
        function InnerDestrShadow({ url }: { url: string }) {
          const unrelated = ({ url }: { url: string }) => fetch(url, { method: 'POST' })
          return <code>{url}</code>
        }
        function BlockShadow({ url }: { url: string }) {
          if (true) {
            const url = '/api/block-real'
            fetch(url, { method: 'POST' })
          }
          return <code>{url}</code>
        }
        function OverwriteParam({ url }: { url: string }) {
          url = '/api/overwrite-real'
          fetch(url, { method: 'POST' })
          return null
        }
        function PropsShadow(props: { url: string }) {
          function inner(props: { url: string }) {
            return fetch(props.url, { method: 'POST' })
          }
          return <code>{props.url}</code>
        }
        function TextAndStringFake({ url }: { url: string }) {
          const sample = "fetch(url, { method: 'POST' })"
          /* post(url, {}) */
          return <code>post(url) {sample} {url}</code>
        }
        function SecondArgOnly({ url }: { url: string }) {
          return <button onClick={() => fetch('/api/log-real', { method: 'POST', body: JSON.stringify({ url }) })}>Log</button>
        }
        function OtherObjectUrl({ url, other }: { url: string; other: { url: string } }) {
          return <button onClick={() => fetch(other.url, { method: 'POST' })}>Other {url}</button>
        }
        function WrongPropForward({ url }: { url: string }) {
          return <ConfirmAct label={url} url="/api/fixed-real" />
        }
        function StripUrlRest({ url, ...rest }: { url: string }) {
          return <ConfirmAct {...rest} />
        }
        export function Screen() {
          const url = '/api/const-real'
          post(url, {})
          return (
            <div>
              <CopyViaHelper url="/api/ignored-1" />
              <InnerFnShadow url="/api/ignored-2" />
              <InnerArrowShadow url="/api/ignored-3" />
              <InnerDestrShadow url="/api/ignored-4" />
              <BlockShadow url="/api/ignored-5" />
              <OverwriteParam url="/api/ignored-6" />
              <PropsShadow url="/api/ignored-7" />
              <TextAndStringFake url="/api/ignored-8" />
              <SecondArgOnly url="/api/ignored-9" />
              <OtherObjectUrl url="/api/ignored-10" other={{ url: '/x' }} />
              <WrongPropForward url="/api/ignored-11" />
              <StripUrlRest url="/api/ignored-12" />
              <CopyText url="/api/ignored-after-const-url" />
            </div>
          )
        }
        """
        calls = case.screen_calls(source)
        for idx in range(1, 13):
            self.assertNotIn(f"/api/ignored-{idx}", [u for _m, u in calls])
        self.assertNotIn(
            "/api/ignored-after-const-url", [u for _m, u in calls])
        self.assertIn(("POST", "/api/block-real"), calls)
        self.assertIn(("POST", "/api/log-real"), calls)
        self.assertIn(("POST", "/api/fixed-real"), calls)
        self.assertIn(("POST", "/api/const-real"), calls)

    def test_transitive_wrappers_method_fidelity_and_href(self):
        source = """
        async function post(url: string, body: unknown) {
          return fetch(url, { method: 'POST', body: JSON.stringify(body) })
        }
        function CopyText({ url, href }: { url?: string; href?: string }) {
          return <code>{url}{href}</code>
        }
        function InnerPost({ url }: { url: string }) {
          return <button onClick={() => post(url, {})}>Go</button>
        }
        const MiddlePost = ({ url }: { url: string }) => <InnerPost url={url} />
        function OuterPost({ url }: { url: string }) {
          return <MiddlePost url={url} />
        }
        function SpreadOuter(props: { url: string }) {
          return <InnerPost {...props} />
        }
        function FakeOuter({ url }: { url: string }) {
          return <CopyText url={url} />
        }
        function ReadLoader({ url }: { url: string }) {
          const read = useConsoleRead()
          useEffect(() => { read(url) }, [url, read])
          return null
        }
        function FetchGetter({ url }: { url: string }) {
          useEffect(() => { fetch(url) }, [url])
          return null
        }
        function DeleteAct({ url }: { url: string }) {
          return <button onClick={() => fetch(url, { method: 'DELETE' })}>Del</button>
        }
        function DownloadLink({ href }: { href: string }) {
          return <a href={href}>Download</a>
        }
        export function Screen({ id }: { id: string }) {
          return (
            <div>
              <OuterPost url="/api/chain-post" />
              <SpreadOuter url="/api/spread-post" />
              <FakeOuter url="/api/fake-chain" />
              <ReadLoader url="/api/read-get" />
              <FetchGetter url="/api/fetch-get" />
              <DeleteAct url="/api/del" />
              <a href={`/r/${id}`}>Receipt</a>
              <a href={'/api/direct-export'}>Export</a>
              <a href="/ask">Client SPA link</a>
              <DownloadLink href={'/api/wrapped-export'} />
              <CopyText href={'/api/not-a-link'} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/chain-post"),
                ("POST", "/api/spread-post"),
                ("GET", "/api/read-get"),
                ("GET", "/api/fetch-get"),
                ("DELETE", "/api/del"),
                ("GET", "/r/{}"),
                ("GET", "/api/direct-export"),
                ("GET", "/api/wrapped-export"),
            ],
        )

    def test_step_0s_passes_on_live_web_src_and_screen_calls_parses_all_ts_files(self):
        src = case.REPO / "web" / "src"
        parsed = 0
        for path in sorted(src.rglob("*.ts*")):
            if ".test." not in path.name and ".fixture." not in path.name:
                calls = case.screen_calls(path.read_text(encoding="utf-8"))
                self.assertIsInstance(calls, list)
                for method, route in calls:
                    self.assertRegex(method, r"^[A-Z]+$")
                    self.assertTrue(
                        route.startswith("/"),
                        f"{path}: non-rooted route {route!r}",
                    )
                parsed += 1
        self.assertGreater(parsed, 0)
        # Unmodified step 0s must pass dynamically against the real FastAPI app.
        _run_step_0s()

    def test_scoped_const_url_to_display_vs_fetching_and_extra_edge_cases(self):
        source = """
        async function post(url: string, body: unknown) {
          return fetch(url, { method: 'POST', body: JSON.stringify(body) })
        }
        function CopyText({ url }: { url: string }) {
          return <code>{url}</code>
        }
        function ConfirmAct<T>({ url }: { url: string; onDone?: () => void }) {
          return <button onClick={() => post(url, {})}>Go</button>
        }
        function ForLoopShadowOnly({ url, items }: { url: string; items: string[] }) {
          for (const url of items) {
            fetch(url, { method: 'POST' })
          }
          return <code>{url}</code>
        }
        function ForLoopShadowThenFetch({ url, items }: { url: string; items: string[] }) {
          for (const url of items) {
            console.log(url)
          }
          return <button onClick={() => window.fetch(url, { method: 'POST' })}>Go</button>
        }
        function OverwriteAfterClosure({ url }: { url: string }) {
          const go = () => fetch(url, { method: 'POST' })
          url = '/api/other'
          return <button onClick={go}>Go</button>
        }
        function DisplayWithLocalUrl() {
          const url = '/api/display-const-url-ignored'
          return <CopyText url={url} />
        }
        function FetchWithLocalUrl() {
          const url = '/api/fetch-const-url-real'
          return <ConfirmAct url={url} />
        }
        export function Screen({ cond }: { cond: boolean }) {
          return (
            <div>
              <ForLoopShadowOnly url="/api/for-shadow-ignored" items={[]} />
              <ForLoopShadowThenFetch url="/api/for-then-fetch-real" items={[]} />
              <OverwriteAfterClosure url="/api/overwrite-closure-ignored" />
              <ConfirmAct<string> onDone={() => {}} url="/api/generic-jsx-real" />
              <ConfirmAct url={cond ? '/api/ternary-a' : '/api/ternary-b'} />
              <CopyText url={cond ? '/api/ternary-fake-a' : '/api/ternary-fake-b'} />
              <DisplayWithLocalUrl />
              <FetchWithLocalUrl />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/other"),
                ("POST", "/api/fetch-const-url-real"),
                ("POST", "/api/for-then-fetch-real"),
                ("POST", "/api/generic-jsx-real"),
                ("POST", "/api/ternary-a"),
                ("POST", "/api/ternary-b"),
            ],
        )

    def test_ts_return_types_optional_params_and_typeof_annotations(self):
        source = """
        async function postObj(url?: string): Promise<{ ok: boolean }> {
          if (url) await fetch(url, { method: 'POST' })
          return { ok: true }
        }
        const postArrow = async (url: string): Promise<{ ok: boolean; cb: () => void }> => {
          await fetch(url, { method: 'PUT' })
          return { ok: true, cb: () => {} }
        }
        function ReturnFnType({ url }: { url: string }): Promise<() => void> {
          return Promise.resolve(() => { postObj(url) })
        }
        const ReturnObjArrow = ({ url }: { url: string }): { ok: boolean } | null => {
          postArrow(url)
          return { ok: true }
        }
        function OptionalProps(props?: { url?: string }) {
          return <button onClick={() => props?.url && fetch(props.url, { method: 'POST' })}>Go</button>
        }
        function OptionalDestr({ url }: { url?: string } = {}) {
          return <button onClick={() => url && postObj(url)}>Go</button>
        }
        function TypeofDisplay({ url }: { url: string }) {
          type U = typeof url
          const copy: typeof url = url
          return <code>{copy}</code>
        }
        export function Screen() {
          return (
            <div>
              <ReturnFnType url="/api/ret-fn-real" />
              <ReturnObjArrow url="/api/ret-obj-real" />
              <OptionalProps url="/api/opt-props-real" />
              <OptionalDestr url="/api/opt-destr-real" />
              <TypeofDisplay url="/api/typeof-ignored" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/ret-fn-real"),
                ("PUT", "/api/ret-obj-real"),
                ("POST", "/api/opt-props-real"),
                ("POST", "/api/opt-destr-real"),
            ],
        )

    def test_lexical_shadowing_of_components_helpers_fetch_and_console_read(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function ConfirmAct({ url }: { url: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function ParamShadowsComponent({ ConfirmAct }: { ConfirmAct: React.ComponentType<{ url: string }> }) {
          return <ConfirmAct url="/api/param-shadow-comp-ignored" />
        }
        function LocalShadowsComponent() {
          const ConfirmAct = ({ url }: { url: string }) => <code>{url}</code>
          return <ConfirmAct url="/api/local-shadow-comp-ignored" />
        }
        function LocalShadowsHelper() {
          const post = (u: string) => console.log(u)
          return <button onClick={() => post('/api/local-shadow-helper-ignored')}>No</button>
        }
        function LocalShadowsFetch({ url }: { url: string }) {
          const fetch = (u: string) => console.log(u)
          fetch(url, { method: 'POST' })
          fetch('/api/local-shadow-fetch-direct-ignored', { method: 'POST' })
          return null
        }
        function ParamShadowsFetch(fetch: (u: string) => void) {
          fetch('/api/param-shadow-fetch-ignored')
        }
        function LocalShadowsWindow() {
          const window = { fetch: (u: string) => console.log(u) }
          window.fetch('/api/local-shadow-window-ignored', { method: 'POST' })
          return null
        }
        function LocalShadowsHook({ url }: { url: string }) {
          const useConsoleRead = () => (u: string) => console.log(u)
          const read = useConsoleRead()
          read(url)
          read('/api/local-shadow-hook-direct-ignored')
          return null
        }
        function SiblingReaderA() {
          const read = useConsoleRead()
          read('/api/sibling-a-real')
          return null
        }
        function SiblingReaderB() {
          read('/api/sibling-b-no-leak-ignored')
          return null
        }
        function LocalCompOwnerA() {
          function LocalAct({ url }: { url: string }) {
            return <button onClick={() => post(url)}>Go</button>
          }
          return <LocalAct url="/api/local-comp-real" />
        }
        function LocalCompSiblingB() {
          return <LocalAct url="/api/local-comp-no-leak-ignored" />
        }
        export function Screen() {
          return (
            <div>
              <LocalShadowsFetch url="/api/local-shadow-fetch-prop-ignored" />
              <LocalShadowsHook url="/api/local-shadow-hook-prop-ignored" />
              <ConfirmAct url="/api/outer-confirm-real" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("GET", "/api/sibling-a-real"),
                ("POST", "/api/local-comp-real"),
                ("POST", "/api/outer-confirm-real"),
            ],
        )

    def test_object_and_class_methods_and_member_jsx_components(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        const api = {
          send(url: string) {
            return fetch(url, { method: 'PUT' })
          },
          noop(url: string) {
            return url
          },
        }
        class Client {
          static dispatch(url: string) {
            return fetch(url, { method: 'DELETE' })
          }
        }
        const UI = {
          ConfirmAct({ url }: { url: string }) {
            return <button onClick={() => post(url)}>Go</button>
          },
          CopyText({ url }: { url: string }) {
            return <code>{url}</code>
          },
        }
        const NS = { UI }
        function DisplayObjMethodShadow({ url }: { url: string }) {
          const obj = { run(url: string) { return fetch(url, { method: 'POST' }) } }
          return <code>{url}{String(Boolean(obj))}</code>
        }
        function DisplayClassMethodShadow({ url }: { url: string }) {
          class Runner {
            run(url: string) {
              return fetch(url, { method: 'POST' })
            }
          }
          return <code>{url}{String(Boolean(Runner))}</code>
        }
        function ViaObjHelper({ url }: { url: string }) {
          return <button onClick={() => api.send(url)}>Put</button>
        }
        function ViaNoopHelper({ url }: { url: string }) {
          return <button onClick={() => api.noop(url)}>Noop</button>
        }
        function ViaClassHelper({ url }: { url: string }) {
          return <button onClick={() => Client.dispatch(url)}>Del</button>
        }
        export function Screen() {
          return (
            <div>
              <UI.ConfirmAct url="/api/ui-confirm-real" />
              <UI.CopyText url="/api/ui-copy-ignored" />
              <NS.UI.ConfirmAct url="/api/ns-ui-confirm-real" />
              <DisplayObjMethodShadow url="/api/obj-shadow-ignored" />
              <DisplayClassMethodShadow url="/api/cls-shadow-ignored" />
              <ViaObjHelper url="/api/obj-helper-real" />
              <ViaNoopHelper url="/api/noop-helper-ignored" />
              <ViaClassHelper url="/api/cls-helper-real" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/ui-confirm-real"),
                ("POST", "/api/ns-ui-confirm-real"),
                ("PUT", "/api/obj-helper-real"),
                ("DELETE", "/api/cls-helper-real"),
            ],
        )

    def test_concise_arrows_loops_destructuring_reassign_and_multi_let(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function ConfirmAct<T>({ url }: { url: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        const OverwriteConcise = ({ url }: { url: string }) => (
          url = '/api/concise-overwrite-real',
          fetch(url, { method: 'POST' })
        )
        const GenericConcise = ({ url }: { url: string }) => <ConfirmAct<string> url={url} />
        const LessThanConcise = ({ url, n }: { url: string; n: number }) =>
          n < 10 ? <ConfirmAct url={url} /> : null
        function ForDestrShadow({ url, items }: { url: string; items: Array<{ url?: string }> }) {
          for (const { url = '/api/loop-default-ignored' } of items) {
            fetch(url, { method: 'POST' })
          }
          return <code>{url}</code>
        }
        function ForInitMultiDecl({ url }: { url: string }) {
          for (let i = 0, url = '/api/for-init-real'; i < 1; i++) {
            fetch(url, { method: 'POST' })
          }
          return <code>{url}</code>
        }
        function ForBareReassign({ url, items }: { url: string; items: string[] }) {
          for (url of items) {
            fetch(url, { method: 'POST' })
          }
          return null
        }
        function DestrReassign({ url, other }: { url: string; other: { url: string } }) {
          ({ url } = other)
          return <button onClick={() => fetch(url, { method: 'POST' })}>No</button>
        }
        function ArrReassign({ url, xs }: { url: string; xs: string[] }) {
          [url] = xs
          return <button onClick={() => fetch(url, { method: 'POST' })}>No</button>
        }
        function MultiDeclLet({ url }: { url: string }) {
          if (true) {
            let a = 1, url
            url = '/api/multi-let-real'
            fetch(url, { method: 'POST' })
            void a
          }
          return <code>{url}</code>
        }
        export function Screen() {
          return (
            <div>
              <OverwriteConcise url="/api/concise-prop-ignored" />
              <GenericConcise url="/api/generic-concise-real" />
              <LessThanConcise url="/api/cmp-concise-real" n={1} />
              <ForDestrShadow url="/api/for-destr-prop-ignored" items={[]} />
              <ForInitMultiDecl url="/api/for-init-prop-ignored" />
              <ForBareReassign url="/api/for-bare-prop-ignored" items={[]} />
              <DestrReassign url="/api/destr-reassign-ignored" other={{ url: '' }} />
              <ArrReassign url="/api/arr-reassign-ignored" xs={[]} />
              <MultiDeclLet url="/api/multi-let-prop-ignored" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/concise-overwrite-real"),
                ("POST", "/api/for-init-real"),
                ("POST", "/api/multi-let-real"),
                ("POST", "/api/generic-concise-real"),
                ("POST", "/api/cmp-concise-real"),
            ],
        )

    def test_jsx_generics_regex_templates_nested_method_multiline_spread_and_href(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function Box<T>({ children }: { children: React.ReactNode }) {
          return <div>{children}</div>
        }
        function ConfirmAct<T>({ url }: { url: string; pattern?: boolean; label?: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function CopyText<T>({ url, href }: { url?: string; href?: string; pattern?: boolean }) {
          return <code>{url}{href}</code>
        }
        function QuerySuffixAct({ url, limit }: { url: string; limit?: number }) {
          return (
            <div>
              <button onClick={() => fetch(`${url}?limit=50`, { method: 'GET' })}>Load</button>
              <button onClick={() => fetch(`${url}?limit=${limit}&p=1`, { method: 'POST' })}>Save</button>
            </div>
          )
        }
        function ConcatQueryAct({ url }: { url: string }) {
          return <button onClick={() => fetch(url + '?limit=50')}>Concat</button>
        }
        function RegexDisplay({ url, ok, s }: { url: string; ok: boolean; s: string }) {
          if (ok) /fetch\\(url\\)/.test(s)
          { const re = /post\\(url\\)/; re.test(s) }
          return <code>{url}</code>
        }
        function BracketProps(props: { alt?: boolean; url: string }) {
          return (
            <button onClick={() => fetch(
              props.alt ? props['url'] : '/api/bracket-fallback-real',
              { body: JSON.stringify({ method: 'DELETE' }), method: 'POST' },
            )}>Go</button>
          )
        }
        function SpreadOverrideWrapper(props: { url: string }) {
          return <ConfirmAct {...props} url="/api/wrapper-fixed-real" />
        }
        function SpreadAfterWrapper(props: { url: string }) {
          return <ConfirmAct url="/api/wrapper-default-real" {...props} />
        }
        function HrefFetcher({ href }: { href: string }) {
          return <button onClick={() => fetch(href, { method: 'POST' })}>PostHref</button>
        }
        export function Screen({ cond, x, flags, id }: { cond: boolean; x: number; flags: boolean[]; id: string }) {
          const fakeProps = { url: '/api/fake-overridden-by-explicit' }
          const realProps = { url: '/api/real-from-spread' }
          const spreadA = { url: '/api/overridden-by-spread-b' }
          const spreadB = { url: '/api/winning-spread-b' }
          const M = 'PATCH'
          fetch('/api/nested-method-get-default', { body: JSON.stringify({ method: 'DELETE' }) })
          fetch('/api/const-method-patch', { method: M })
          return (
            <Box<string>>
              <ConfirmAct<string> /* > */ label="a > b" url="/api/box-generic-real" />
              <CopyText<string> /* <ConfirmAct */ url="/api/box-generic-ignored" />
              <ConfirmAct pattern={/a>b/.test('x')} url="/api/regex-jsx-real" />
              <CopyText pattern={/a<b/.test('x')} url="/api/regex-jsx-ignored" />
              <RegexDisplay url="/api/regex-display-ignored" ok={true} s="x" />
              <ConfirmAct url={`/api/console/cards/${cond ? '/sub-a' : '/sub-b'}/handoff`} />
              <QuerySuffixAct url="/api/query-suffix-real" limit={10} />
              <ConcatQueryAct url="/api/concat-query-real" />
              <ConfirmAct
                url = {
                  '/api/multiline-attr-real'
                }
              />
              <ConfirmAct {...fakeProps} url="/api/real-override-explicit" />
              <ConfirmAct url="/api/fake-overridden-by-spread" {...realProps} />
              <ConfirmAct {...spreadA} {...spreadB} />
              <SpreadOverrideWrapper url="/api/wrapper-override-prop-ignored" />
              <SpreadAfterWrapper url="/api/wrapper-spread-after-real" />
              <ConfirmAct url={isReady(x) ? '/api/call-cond-a' : '/api/call-cond-b'} />
              <ConfirmAct url={flags[0] ? '/api/idx-cond-a' : '/api/idx-cond-b'} />
              <BracketProps url="/api/bracket-prop-real" />
              <HrefFetcher href="/api/real-href-fetch-lit" />
              <HrefFetcher href={'/api/real-href-fetch-expr'} />
              <a href="/ask">SPA</a>
              <a href={`/r/${id}`}>Receipt</a>
              <CopyText href="/api/copy-href-lit-ignored" />
              <CopyText href={'/api/copy-href-expr-ignored'} />
            </Box>
          )
        }
        """
        calls = case.screen_calls(source)
        self.assertEqual(
            calls,
            [
                ("POST", "/api/bracket-fallback-real"),
                ("POST", "/api/wrapper-fixed-real"),
                ("POST", "/api/wrapper-default-real"),
                ("POST", "/api/real-from-spread"),
                ("POST", "/api/winning-spread-b"),
                ("GET", "/api/nested-method-get-default"),
                ("PATCH", "/api/const-method-patch"),
                ("POST", "/api/box-generic-real"),
                ("POST", "/api/regex-jsx-real"),
                ("POST", "/api/console/cards/{}/handoff"),
                ("GET", "/api/query-suffix-real"),
                ("POST", "/api/query-suffix-real"),
                ("GET", "/api/concat-query-real"),
                ("POST", "/api/multiline-attr-real"),
                ("POST", "/api/real-override-explicit"),
                ("POST", "/api/wrapper-spread-after-real"),
                ("POST", "/api/call-cond-a"),
                ("POST", "/api/call-cond-b"),
                ("POST", "/api/idx-cond-a"),
                ("POST", "/api/idx-cond-b"),
                ("POST", "/api/bracket-prop-real"),
                ("POST", "/api/real-href-fetch-lit"),
                ("POST", "/api/real-href-fetch-expr"),
                ("GET", "/r/{}"),
            ],
        )

    def test_malformed_and_truncated_tsx_never_crashes_and_worker_stays_healthy(self):
        fuzz_inputs = [
            "",
            "// comment only\n/* block comment */",
            "<ConfirmAct url='/api/truncated",
            "function Broken({ url }: { url: string }) { fetch(url, { method: 'POST'",
            "(" * 350 + "'/api/deep'" + ")" * 350,
            "}]]][[{{{<><><>>=>===???",
            "const x = `unterminated ${",
        ]
        for idx, bad in enumerate(fuzz_inputs):
            with self.subTest(fuzz=idx):
                res = case.screen_calls(bad)
                self.assertIsInstance(res, list)
        # Persistent worker must remain healthy and accurate after fuzz inputs,
        # and restart cleanly after an explicit close with zero warnings.
        case._TS_WORKER.close()
        recovery_fixture = """
        async function post(url: string, body: unknown) {
          return fetch(url, { method: 'POST', body: JSON.stringify(body) })
        }
        function ConfirmAct({ url }: { url: string }) {
          return <button onClick={() => post(url, {})}>Confirm</button>
        }
        function CopyText({ url }: { url: string }) {
          return <code>{url}</code>
        }
        export function Panel({ id }: { id: string }) {
          const read = useConsoleRead()
          read(`/api/console/cards/${id}/holds`)
          return (
            <div>
              <ConfirmAct url={`/api/console/cards/${id}/handoff-confirmed`} />
              <CopyText url={`/api/console/cards/${id}/display-only`} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(recovery_fixture),
            [
                ("GET", "/api/console/cards/{}/holds"),
                ("POST", "/api/console/cards/{}/handoff-confirmed"),
            ],
        )

    def test_branch_overwrites_block_closures_and_object_spread_override(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function ConfirmAct({ url }: { url: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function BranchClosureOverwrite({ url, flag }: { url: string; flag: boolean }) {
          if (flag) {
            url = '/api/branch-closure-real'
            return <button onClick={() => fetch(url, { method: 'POST' })}>A</button>
          }
          return <code>{url}</code>
        }
        function BothBranchesOverwrite({ url, flag }: { url: string; flag: boolean }) {
          if (flag) {
            url = '/api/both-a-real'
          } else {
            url = '/api/both-b-real'
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function ObjSpreadOverride(props: { url: string }) {
          const next = { ...props, url: '/api/obj-spread-fixed-real' }
          return <ConfirmAct {...next} />
        }
        export function Screen() {
          return (
            <div>
              <BranchClosureOverwrite url="/api/branch-prop-ignored" flag={true} />
              <BothBranchesOverwrite url="/api/both-prop-ignored" flag={false} />
              <ObjSpreadOverride url="/api/obj-spread-prop-ignored" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/branch-closure-real"),
                ("POST", "/api/both-a-real"),
                ("POST", "/api/both-b-real"),
                ("POST", "/api/obj-spread-fixed-real"),
            ],
        )

    def test_p1_1_use_callback_and_use_memo_propagation(self):
        source = """
        import React, { useCallback, useMemo } from 'react'
        function Child({ act, url }: { act: (u: string) => void; url: string }) {
          return <button onClick={() => act(url)}>Go</button>
        }
        function CallbackDirect({ url }: { url: string }) {
          const send = useCallback((u: string) => fetch(u, { method: 'POST' }), [])
          return <button onClick={() => send(url)}>Send</button>
        }
        function ReactCallbackProp() {
          const act = React.useCallback((u: string) => fetch(u, { method: 'PUT' }), [])
          return <Child act={act} url="/api/react-cb-prop-real" />
        }
        function MemoUrlLiteral() {
          const endpoint = useMemo(() => '/api/memo-url-real', [])
          fetch(endpoint, { method: 'POST' })
          return null
        }
        function MemoPropAlias({ url }: { url: string }) {
          const target = React.useMemo(() => url, [url])
          return <button onClick={() => fetch(target, { method: 'POST' })}>Go</button>
        }
        function MemoHelperFactory({ url }: { url: string }) {
          const send = useMemo(() => (u: string) => fetch(u, { method: 'DELETE' }), [])
          return <button onClick={() => send(url)}>Del</button>
        }
        function MemoBlockShadow({ url }: { url: string }) {
          const target = useMemo(() => {
            const url = '/api/memo-shadow-inner-real'
            return url
          }, [])
          return <button onClick={() => fetch(target, { method: 'POST' })}>Go</button>
        }
        export function Screen() {
          const directSend = useCallback((u: string) => fetch(u, { method: 'PATCH' }), [])
          directSend('/api/cb-direct-real')
          return (
            <div>
              <CallbackDirect url="/api/cb-prop-real" />
              <ReactCallbackProp />
              <MemoUrlLiteral />
              <MemoPropAlias url="/api/memo-alias-real" />
              <MemoHelperFactory url="/api/memo-factory-real" />
              <MemoBlockShadow url="/api/memo-shadow-prop-ignored" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("PUT", "/api/react-cb-prop-real"),
                ("POST", "/api/memo-url-real"),
                ("POST", "/api/memo-shadow-inner-real"),
                ("PATCH", "/api/cb-direct-real"),
                ("POST", "/api/cb-prop-real"),
                ("POST", "/api/memo-alias-real"),
                ("DELETE", "/api/memo-factory-real"),
            ],
        )

    def test_p1_2_terminating_if_else_branches_do_not_taint_fallthrough(self):
        source = """
        function EarlyReturnDisplay(cond: boolean) {
          let url = '/api/fallthrough-real'
          if (cond) {
            url = '/api/display-only-ignored'
            return <code>{url}</code>
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function GuardedReturn({ url, dryRun }: { url: string; dryRun: boolean }) {
          if (!dryRun) {
            url = '/api/guarded-real'
          } else {
            return <code>{url}</code>
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function ThrowBranch({ url, fail }: { url: string; fail: boolean }) {
          if (fail) {
            throw new Error(url)
          } else {
            url = '/api/after-throw-real'
          }
          fetch(url, { method: 'POST' })
          return null
        }
        export function Screen() {
          return (
            <div>
              <GuardedReturn url="/api/guarded-prop-ignored" dryRun={false} />
              <ThrowBranch url="/api/throw-prop-ignored" fail={false} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/fallthrough-real"),
                ("POST", "/api/guarded-real"),
                ("POST", "/api/after-throw-real"),
            ],
        )

    def test_p1_3_object_spread_overridden_by_second_object_spread(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function ConfirmAct({ url }: { url: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function DoubleSpreadOverride(props: { url: string }) {
          const fixed = { url: '/api/second-spread-fixed-real' }
          const combined = { ...props, ...fixed }
          return <ConfirmAct {...combined} />
        }
        export function Screen() {
          return <DoubleSpreadOverride url="/api/first-spread-prop-ignored" />
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [("POST", "/api/second-spread-fixed-real")],
        )

    def test_p1_4_context_sensitive_and_spread_forwarded_helper_props(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        async function put(url: string) {
          return fetch(url, { method: 'PUT' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function ActionRow({ act, url }: { act: (u: string) => void; url: string }) {
          return <button onClick={() => act(url)}>Run</button>
        }
        function Leaf({ act, url }: { act: (u: string) => void; url: string }) {
          return <button onClick={() => act(url)}>Leaf</button>
        }
        function Middle(props: { act: (u: string) => void; url: string }) {
          return <Leaf {...props} />
        }
        export function Screen() {
          const sharedPost = { act: post }
          const sharedCopy = { act: copyOnly }
          return (
            <div>
              <ActionRow act={post} url="/api/ctx-post-real" />
              <ActionRow act={copyOnly} url="/api/ctx-copy-ignored" />
              <ActionRow act={put} url="/api/ctx-put-real" />
              <Middle act={post} url="/api/spread-fwd-post-real" />
              <Middle act={copyOnly} url="/api/spread-fwd-copy-ignored" />
              <Leaf {...sharedPost} url="/api/obj-spread-post-real" />
              <Leaf {...sharedCopy} url="/api/obj-spread-copy-ignored" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/ctx-post-real"),
                ("PUT", "/api/ctx-put-real"),
                ("POST", "/api/spread-fwd-post-real"),
                ("POST", "/api/obj-spread-post-real"),
            ],
        )

    def test_p1_5_import_shadowing_default_namespace_aliased_and_fake_react(self):
        source_default_fetch = """
        import fetch from './fake-fetch'
        import useConsoleRead from './fake-session'
        import * as window from './fake-window'
        export function Screen() {
          fetch('/api/default-import-fetch-ignored', { method: 'POST' })
          window.fetch('/api/ns-import-window-ignored', { method: 'POST' })
          const read = useConsoleRead()
          read('/api/default-import-hook-ignored')
          return null
        }
        """
        self.assertEqual(case.screen_calls(source_default_fetch), [])

        source_aliased_and_fake_react = """
        import { otherHook as useConsoleRead } from './other'
        import { notMemo as memo, notCallback as useCallback, notMemoVal as useMemo } from './fake-react'
        import React from './fake-react-default'
        const FakeMemo = memo(({ url }: { url: string }) => {
          return <button onClick={() => fetch(url, { method: 'POST' })}>No</button>
        })
        export function Screen() {
          const read = useConsoleRead()
          read('/api/aliased-fake-hook-ignored')
          const send = useCallback((u: string) => fetch(u, { method: 'POST' }), [])
          send('/api/fake-use-callback-ignored')
          const endpoint = useMemo(() => '/api/fake-use-memo-ignored', [])
          fetch(endpoint, { method: 'POST' })
          const send2 = React.useCallback((u: string) => fetch(u, { method: 'POST' }), [])
          send2('/api/fake-react-ns-ignored')
          return <FakeMemo url="/api/fake-memo-ignored" />
        }
        """
        self.assertEqual(case.screen_calls(source_aliased_and_fake_react), [])

    def test_p1_6_worker_transparent_retry_after_immediate_sigkill(self):
        # Prime the persistent worker, SIGKILL it with 0ms delay (no sleep),
        # and verify the very next call recovers transparently on a fresh worker.
        self.assertEqual(
            case.screen_calls("fetch('/api/before-kill', { method: 'POST' })"),
            [("POST", "/api/before-kill")],
        )
        proc = case._TS_WORKER._proc
        self.assertIsNotNone(proc)
        os.kill(proc.pid, signal.SIGKILL)
        self.assertEqual(
            case.screen_calls("fetch('/api/after-kill', { method: 'POST' })"),
            [("POST", "/api/after-kill")],
        )

    def test_p2_1_deep_nesting_range_error_and_conditional_fetch_init(self):
        deep = "(" * 1500 + "'/api/deep'" + ")" * 1500
        self.assertEqual(case.screen_calls(deep), [])
        # Worker must remain healthy after RangeError recovery.
        cond_init = """
        export function Screen(write: boolean) {
          fetch('/api/cond-init', write ? { method: 'POST' } : {})
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(cond_init),
            [("POST", "/api/cond-init"), ("GET", "/api/cond-init")],
        )

    def test_r4_b1_hoisted_function_declarations_after_return(self):
        source = """
        async function post(url: string, body: unknown) {
          return fetch(url, { method: 'POST', body: JSON.stringify(body) })
        }
        function ReleaseAct({ url }: { url: string }) {
          return <button onClick={release}>Release</button>
          async function release() {
            await post(url, {})
          }
        }
        function ChainAfterReturn({ url }: { url: string }) {
          return <button onClick={go}>Go</button>
          function go() {
            return inner()
          }
          function inner() {
            return fetch(url, { method: 'PUT' })
          }
        }
        function BlockHoistedAfterReturn({ url, ok }: { url: string; ok: boolean }) {
          if (ok) {
            return <button onClick={send}>Send</button>
            function send() {
              fetch(url, { method: 'DELETE' })
            }
          }
          return null
        }
        function MutatedBeforeReturnHoisted({ url, flag }: { url: string; flag: boolean }) {
          if (flag) {
            url = '/api/mutated-hoisted-real'
            return <button onClick={send}>Send</button>
            function send() {
              fetch(url, { method: 'POST' })
            }
          }
          return <code>{url}</code>
        }
        function DeadCodeAfterReturn() {
          return null
          fetch('/api/dead-after-return-ignored', { method: 'POST' })
        }
        export function Screen() {
          return (
            <div>
              <ReleaseAct url="/api/hoisted-release-real" />
              <ChainAfterReturn url="/api/hoisted-chain-real" />
              <BlockHoistedAfterReturn url="/api/hoisted-block-real" ok={true} />
              <MutatedBeforeReturnHoisted url="/api/mutated-prop-ignored" flag={true} />
              <DeadCodeAfterReturn />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/mutated-hoisted-real"),
                ("POST", "/api/hoisted-release-real"),
                ("PUT", "/api/hoisted-chain-real"),
                ("DELETE", "/api/hoisted-block-real"),
            ],
        )

    def test_r4_a1_a2_context_sensitive_pos_summary_for_use_callback_and_arrow_props(self):
        source = """
        import { useCallback, useMemo } from 'react'
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        async function put(url: string) {
          return fetch(url, { method: 'PUT' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function ActionRowCallback({ act, url }: { act: (u: string) => void; url: string }) {
          const run = useCallback((u: string) => act(u), [act])
          return <button onClick={() => run(url)}>Run</button>
        }
        function ActionRowMemoChain({ act, url }: { act: (u: string) => void; url: string }) {
          const run = useCallback((u: string) => act(u), [act])
          const wrapped = useMemo(() => (u: string) => run(u), [run])
          return <button onClick={() => wrapped(url)}>Run</button>
        }
        function Leaf({ submit, url }: { submit: (u: string) => void; url: string }) {
          return <button onClick={() => submit(url)}>Go</button>
        }
        function MiddleArrow({ act, url }: { act: (u: string) => void; url: string }) {
          return <Leaf submit={(u: string) => act(u)} url={url} />
        }
        function MiddlePropsObj(props: { act: (u: string) => void; url: string }) {
          return <Leaf submit={(u: string) => props.act(u)} url={props.url} />
        }
        function LocalClosingChild({ act, url }: { act: (u: string) => void; url: string }) {
          function Inner({ url: target }: { url: string }) {
            return <button onClick={() => act(target)}>Inner</button>
          }
          return <Inner url={url} />
        }
        export function Screen() {
          return (
            <div>
              <ActionRowCallback act={copyOnly} url="/api/a1-copy-first-ignored" />
              <ActionRowCallback act={post} url="/api/a1-post-real" />
              <ActionRowCallback act={copyOnly} url="/api/a1-display-only-copy-ignored" />
              <ActionRowCallback act={put} url="/api/a1-put-real" />
              <ActionRowMemoChain act={post} url="/api/a1-memo-post-real" />
              <ActionRowMemoChain act={copyOnly} url="/api/a1-memo-copy-ignored" />
              <MiddleArrow act={post} url="/api/a2-post-real" />
              <MiddleArrow act={copyOnly} url="/api/a2-display-only-copy-ignored" />
              <MiddleArrow act={put} url="/api/a2-put-real" />
              <MiddlePropsObj act={post} url="/api/a2-props-post-real" />
              <MiddlePropsObj act={copyOnly} url="/api/a2-props-copy-ignored" />
              <LocalClosingChild act={post} url="/api/a2-inner-post-real" />
              <LocalClosingChild act={copyOnly} url="/api/a2-inner-copy-ignored" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/a1-post-real"),
                ("PUT", "/api/a1-put-real"),
                ("POST", "/api/a1-memo-post-real"),
                ("POST", "/api/a2-post-real"),
                ("PUT", "/api/a2-put-real"),
                ("POST", "/api/a2-props-post-real"),
                ("POST", "/api/a2-inner-post-real"),
            ],
        )

    def test_r4_b2_object_spread_merges_branches_without_clobbering(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function ConfirmAct({ url }: { url: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        export function Screen({ cond, isRead }: { cond: boolean; isRead: boolean }) {
          const chosen = cond ? { url: '/api/branch-a' } : { url: '/api/branch-b' }
          const mergedChosen = { ...chosen }
          const withOptionalOverride = {
            url: '/api/default-kept',
            ...(cond ? { url: '/api/override-kept' } : {}),
          }
          const withUnconditionalOverride = {
            url: '/api/clobbered-by-unconditional-ignored',
            ...{ url: '/api/unconditional-winner' },
          }
          fetch('/api/method-spread', {
            method: 'POST',
            ...(isRead ? { method: 'GET' } : {}),
          })
          fetch('/api/method-optional-only', {
            ...(isRead ? { method: 'POST' } : {}),
          })
          return (
            <div>
              <ConfirmAct {...mergedChosen} />
              <ConfirmAct {...withOptionalOverride} />
              <ConfirmAct {...withUnconditionalOverride} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/branch-a"),
                ("POST", "/api/branch-b"),
                ("POST", "/api/default-kept"),
                ("POST", "/api/override-kept"),
                ("POST", "/api/unconditional-winner"),
                ("POST", "/api/method-spread"),
                ("GET", "/api/method-spread"),
                ("POST", "/api/method-optional-only"),
                ("GET", "/api/method-optional-only"),
            ],
        )

    def test_r4_a3_switch_fallthrough_and_nested_loop_break(self):
        source = """
        function SwitchPreview({ url, mode }: { url: string; mode: string }) {
          switch (mode) {
            case 'preview':
            case 'copy':
              return <code>{url}</code>
            default:
              url = '/api/switch-default-real'
              break
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function SwitchNestedLoopBreak({ url, mode }: { url: string; mode: string }) {
          switch (mode) {
            case 'preview':
              for (let i = 0; i < 3; i++) {
                break
              }
              return <code>{url}</code>
            default:
              url = '/api/switch-after-loop-real'
              break
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function SwitchOverwriteFallthrough({ url, mode }: { url: string; mode: string }) {
          switch (mode) {
            case 'a':
              url = '/api/switch-a-overwritten-ignored'
            case 'b':
              url = '/api/switch-b-wins-real'
              break
            default:
              return <code>{url}</code>
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function SwitchNoDefault({ url, mode }: { url: string; mode: string }) {
          switch (mode) {
            case 'override':
              url = '/api/switch-no-def-override-real'
              break
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function SwitchConditionalBreak({ url, mode, cond }: { url: string; mode: string; cond: boolean }) {
          switch (mode) {
            case 'a':
              if (cond) {
                url = '/api/switch-cond-break-real'
                break
              }
              return <code>{url}</code>
            default:
              return null
          }
          fetch(url, { method: 'POST' })
          return null
        }
        export function Screen() {
          return (
            <div>
              <SwitchPreview url="/api/switch-preview-prop-ignored" mode="preview" />
              <SwitchNestedLoopBreak url="/api/switch-loop-prop-ignored" mode="preview" />
              <SwitchOverwriteFallthrough url="/api/switch-ft-prop-ignored" mode="a" />
              <SwitchNoDefault url="/api/switch-no-def-prop-real" mode="other" />
              <SwitchConditionalBreak url="/api/switch-cond-prop-ignored" mode="a" cond={true} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/switch-default-real"),
                ("POST", "/api/switch-after-loop-real"),
                ("POST", "/api/switch-b-wins-real"),
                ("POST", "/api/switch-no-def-override-real"),
                ("POST", "/api/switch-cond-break-real"),
                ("POST", "/api/switch-no-def-prop-real"),
            ],
        )

    def test_r4_b4_default_helper_and_url_props_and_params(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        async function put(url: string) {
          return fetch(url, { method: 'PUT' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function DefaultFetch({ url, send = fetch }: { url: string; send?: typeof fetch }) {
          return <button onClick={() => send(url, { method: 'POST' })}>Send</button>
        }
        function DefaultHelper({ url, act = post }: { url: string; act?: (u: string) => void }) {
          return <button onClick={() => act(url)}>Act</button>
        }
        function DefaultHelperPropsObj(props: { url: string; act?: (u: string) => void }) {
          const { url, act = post } = props
          return <button onClick={() => act(url)}>ActObj</button>
        }
        function DefaultUrl({ url = '/api/default-prop-url' }: { url?: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function OverriddenDefaultUrl({ url = '/api/overridden-default-prop-ignored' }: { url?: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function DisplayCard({ url = '/api/display-default-ignored' }: { url?: string }) {
          return <code>{url}</code>
        }
        function DefaultParam(url = '/api/default-fn-param') {
          return fetch(url, { method: 'POST' })
        }
        function OverriddenDefaultParam(url = '/api/overridden-fn-param-ignored') {
          return fetch(url, { method: 'POST' })
        }
        function DisplayParam(url = '/api/display-fn-param-ignored') {
          return url
        }
        function InlineDefaultHelper({ url, act = (u: string) => fetch(u, { method: 'PATCH' }) }: { url: string; act?: (u: string) => void }) {
          return <button onClick={() => act(url)}>Patch</button>
        }
        function DefaultHelperParam(url: string, send = post) {
          return send(url)
        }
        export function Screen() {
          DefaultParam()
          OverriddenDefaultParam('/api/explicit-fn-arg-real')
          DisplayParam()
          DefaultHelperParam('/api/default-helper-param-real')
          DefaultHelperParam('/api/overridden-helper-param-ignored', copyOnly)
          const emptyObj = {}
          const presentObj = { url: '/api/destr-present-real' }
          const { url: defFromEmpty = '/api/destr-default-real' } = emptyObj
          const { url: keptPresent = '/api/destr-unused-default-ignored' } = presentObj
          fetch(defFromEmpty, { method: 'POST' })
          fetch(keptPresent, { method: 'POST' })
          return (
            <div>
              <DefaultFetch url="/api/default-fetch-prop-real" />
              <DefaultHelper url="/api/default-helper-prop-real" />
              <DefaultHelper act={copyOnly} url="/api/overridden-helper-prop-ignored" />
              <DefaultHelper act={put} url="/api/overridden-helper-put-only" />
              <DefaultHelper act={undefined} url="/api/undef-helper-prop-real" />
              <DefaultHelperPropsObj url="/api/default-helper-props-obj-real" />
              <DefaultHelperPropsObj act={copyOnly} url="/api/overridden-helper-props-obj-ignored" />
              <InlineDefaultHelper url="/api/inline-default-helper-real" />
              <InlineDefaultHelper act={copyOnly} url="/api/inline-default-override-ignored" />
              <DefaultUrl />
              <OverriddenDefaultUrl url="/api/explicit-prop-url-real" />
              <DisplayCard />
              <DisplayCard url="/api/display-1" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/default-prop-url"),
                ("POST", "/api/default-fn-param"),
                ("POST", "/api/explicit-fn-arg-real"),
                ("POST", "/api/default-helper-param-real"),
                ("POST", "/api/destr-present-real"),
                ("POST", "/api/destr-default-real"),
                ("POST", "/api/default-fetch-prop-real"),
                ("POST", "/api/default-helper-prop-real"),
                ("PUT", "/api/overridden-helper-put-only"),
                ("POST", "/api/undef-helper-prop-real"),
                ("POST", "/api/default-helper-props-obj-real"),
                ("PATCH", "/api/inline-default-helper-real"),
                ("POST", "/api/explicit-prop-url-real"),
            ],
        )

    def test_r4_b3_rest_object_valkey_does_not_collide_across_branches(self):
        base_header = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function ConfirmAct({ url }: { url: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        """
        source_with_then_without = base_header + """
        export function Screen({ cond }: { cond: boolean }) {
          const base = { url: '/api/rest-url-a', other: 1 }
          const { url: _u, ...withoutUrl } = base
          const { other: _o, ...withUrl } = base
          const chosen = cond ? withUrl : withoutUrl
          return <ConfirmAct {...chosen} />
        }
        """
        source_without_then_with = base_header + """
        export function Screen({ cond }: { cond: boolean }) {
          const base = { url: '/api/rest-url-b', other: 1 }
          const { url: _u, ...withoutUrl } = base
          const { other: _o, ...withUrl } = base
          const chosen = cond ? withoutUrl : withUrl
          return <ConfirmAct {...chosen} />
        }
        """
        self.assertEqual(
            case.screen_calls(source_with_then_without),
            [("POST", "/api/rest-url-a")],
        )
        self.assertEqual(
            case.screen_calls(source_without_then_with),
            [("POST", "/api/rest-url-b")],
        )

    def test_r4_b5_block_var_not_shadowed_by_block_scope_hoisting(self):
        source = """
        export function Screen({ cond }: { cond: boolean }) {
          if (cond) {
            var insideEndpoint = '/api/block-var-inside-real'
            fetch(insideEndpoint, { method: 'POST' })
          }
          if (cond) {
            var afterEndpoint = '/api/block-var-after-real'
          }
          fetch(afterEndpoint, { method: 'PUT' })
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/block-var-inside-real"),
                ("PUT", "/api/block-var-after-real"),
            ],
        )

    def test_r4_b6_dynamic_query_concat_conditional_suffix_and_prefix_templates(self):
        source = """
        const API_PREFIX = '/api/console'
        function DynamicConcatQuery({ url, limit }: { url: string; limit: number }) {
          return (
            <div>
              <button onClick={() => fetch(url + '?limit=' + limit, { method: 'GET' })}>A</button>
              <button onClick={() => fetch(url + ('?offset=' + limit), { method: 'PUT' })}>B</button>
            </div>
          )
        }
        function ConditionalSuffixTemplate({ url, q }: { url: string; q?: string }) {
          return (
            <button onClick={() => fetch(`${url}${q ? `?q=${q}` : ''}`, { method: 'POST' })}>
              Search
            </button>
          )
        }
        function NonQuerySuffixIgnored({ url, other }: { url: string; other: string }) {
          return (
            <button onClick={() => fetch(`${url}${''}${other}`, { method: 'POST' })}>
              Other
            </button>
          )
        }
        export function Screen({ id, limit, q, other }: { id: string; limit: number; q?: string; other: string }) {
          fetch('/api/concat-lit' + '?limit=' + limit)
          fetch(`/api/cond-suffix-lit${q ? `?q=${q}` : ''}`)
          fetch(`${API_PREFIX}/cards/${id}/holds`, { method: 'GET' })
          fetch(`${API_PREFIX}/cards/${id}/notes${q ? `?q=${q}` : ''}`, { method: 'POST' })
          fetch(API_PREFIX + '/cards/' + id + '/concat-path', { method: 'DELETE' })
          return (
            <div>
              <DynamicConcatQuery url="/api/dyn-concat-prop" limit={limit} />
              <ConditionalSuffixTemplate url="/api/cond-suffix-prop" q={q} />
              <NonQuerySuffixIgnored url="/api/non-query-suffix-ignored" other={other} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("GET", "/api/concat-lit"),
                ("GET", "/api/cond-suffix-lit"),
                ("GET", "/api/console/cards/{}/holds"),
                ("POST", "/api/console/cards/{}/notes"),
                ("DELETE", "/api/console/cards/{}/concat-path"),
                ("GET", "/api/dyn-concat-prop"),
                ("PUT", "/api/dyn-concat-prop"),
                ("POST", "/api/cond-suffix-prop"),
            ],
        )

    def test_r5_p1_conditional_and_ternary_opaque_spreads_preserve_prior_keys(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function ConfirmAct({ url }: { url: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function Wrapper(props: { url: string; cond?: boolean }) {
          const next = { ...props, ...(props.cond && { url: '/api/wrap-override-and' }) }
          return <ConfirmAct {...next} />
        }
        export function Screen({
          cond, isRead, isWrite, unknownProps,
        }: {
          cond: boolean; isRead: boolean; isWrite: boolean; unknownProps: Record<string, unknown>
        }) {
          const objAnd = {
            url: '/api/default-and',
            ...(cond && { url: '/api/override-and' }),
          }
          const objOpaqueTern = {
            url: '/api/default-opaque-tern',
            ...(cond ? { url: '/api/override-opaque-tern' } : unknownProps),
          }
          const extraAnd = cond && { url: '/api/var-override-and' }
          const objVarAnd = {
            url: '/api/var-default-and',
            ...extraAnd,
          }
          const maybeInit = isWrite && { method: 'POST' }
          fetch('/api/method-and', {
            method: 'POST',
            ...(isRead && { method: 'GET' }),
          })
          fetch('/api/method-only-and', {
            ...(isWrite && { method: 'POST' }),
          })
          fetch('/api/var-method-and', { ...maybeInit })
          return (
            <div>
              <ConfirmAct {...objAnd} />
              <ConfirmAct {...objOpaqueTern} />
              <ConfirmAct {...objVarAnd} />
              <ConfirmAct
                url="/api/jsx-default-and"
                {...(cond && { url: '/api/jsx-override-and' })}
              />
              <ConfirmAct
                url="/api/jsx-default-opaque"
                {...(cond ? { url: '/api/jsx-override-opaque' } : unknownProps)}
              />
              <Wrapper url="/api/wrap-prop-and" cond={cond} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/wrap-override-and"),
                ("POST", "/api/default-and"),
                ("POST", "/api/override-and"),
                ("POST", "/api/default-opaque-tern"),
                ("POST", "/api/override-opaque-tern"),
                ("POST", "/api/var-override-and"),
                ("POST", "/api/var-default-and"),
                ("POST", "/api/method-and"),
                ("GET", "/api/method-and"),
                ("POST", "/api/method-only-and"),
                ("GET", "/api/method-only-and"),
                ("POST", "/api/var-method-and"),
                ("GET", "/api/var-method-and"),
                ("POST", "/api/jsx-default-and"),
                ("POST", "/api/jsx-override-and"),
                ("POST", "/api/jsx-default-opaque"),
                ("POST", "/api/jsx-override-opaque"),
                ("POST", "/api/wrap-prop-and"),
            ],
        )

    def test_r5_p2_uncalled_exported_component_default_helper_and_overridden_guard(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function InnerChild({ send }: { send: typeof fetch }) {
          return <button onClick={() => send('/api/exported-child-send', { method: 'DELETE' })}>Del</button>
        }
        export function ExportedPanel({ send = fetch }: { send?: typeof fetch }) {
          return <button onClick={() => send('/api/exported-default-send', { method: 'POST' })}>Go</button>
        }
        export const ExportedArrow = ({ act = post }: { act?: (u: string) => void }) => (
          <button onClick={() => act('/api/exported-arrow-act')}>Go</button>
        )
        export function ExportedPropsObj(props: { send?: typeof fetch }) {
          const { send = fetch } = props
          return <button onClick={() => send('/api/exported-props-obj-send', { method: 'PUT' })}>Put</button>
        }
        export function ExportedForwarding({ send = fetch }: { send?: typeof fetch }) {
          return <InnerChild send={send} />
        }
        export function ExportedDeadDefaultUrl({
          url = '/api/exported-dead-url-ignored',
          send = fetch,
        }: { url?: string; send?: typeof fetch }) {
          return <code>{url}{String(Boolean(send))}</code>
        }
        export function ExportedOverriddenHelper({ act = post }: { act?: (u: string) => void }) {
          return <button onClick={() => act('/api/exported-overridden-ignored')}>No</button>
        }
        function CalledWithOverriddenDefaultUrl({
          act,
          url = '/api/called-overridden-url-ignored',
        }: { act: (u: string) => void; url?: string }) {
          return <button onClick={() => act(url)}>Go</button>
        }
        export function Host() {
          return (
            <div>
              <ExportedOverriddenHelper act={copyOnly} />
              <CalledWithOverriddenDefaultUrl act={post} url="/api/called-explicit-url-real" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("DELETE", "/api/exported-child-send"),
                ("POST", "/api/exported-default-send"),
                ("POST", "/api/exported-arrow-act"),
                ("PUT", "/api/exported-props-obj-send"),
                ("POST", "/api/called-explicit-url-real"),
            ],
        )

    def test_r6_p1_1_env_sig_5x16_stress_is_fast(self):
        # 5 nested scopes x 16 local closures (~3.7 KB TSX): must stay linear (no O(N^5) blowup in envSig / valKey).
        # Today a function is keyed by the id of its scope and no name is signed here. Keyed by the signature of its
        # scope, with the cache, this takes 13,245 names. The CPU time bounds what no count sees.
        parts = [
            "async function post(u: string) { return fetch(u, { method: 'POST' }) }",
            "export function DeepNested({ url }: { url: string }) {",
        ]
        for lvl in range(5):
            indent = "  " * (lvl + 1)
            for k in range(16):
                parts.append(
                    f"{indent}const fn_{lvl}_{k} = (x: string) => x"
                )
            parts.append(f"{indent}function level_{lvl}() {{")
        inner = "  " * 6
        parts.append(f"{inner}return post('/api/deep-5x16-real')")
        for lvl in range(4, -1, -1):
            indent = "  " * (lvl + 1)
            parts.append(f"{indent}}}")
            parts.append(f"{indent}void level_{lvl}")
        parts.append("  return <code>{url}</code>")
        parts.append("}")
        source = "\n".join(parts)
        self.assertGreater(len(source), 3000)
        # The worker starts and compiles the parser on its first screen: that is not the time of this one.
        case.screen_calls("fetch('/api/prime')")
        calls, work = case.screen_calls_work(source, signed=30_000)
        self.assertEqual(calls, [("POST", "/api/deep-5x16-real")])
        self.assertLess(work["cpu_seconds"], 1.0)

    def test_r6_p1_2_and_p2_1_extra_args_str_obj_and_round0_fn_summary(self):
        source = """
        function apiCall(url: string, method: string) {
          return fetch(url, { method })
        }
        function sendWith(url: string, act: (u: string) => void) {
          return act(url)
        }
        function request(url: string, init?: RequestInit) {
          return fetch(url, init)
        }
        export function Screen() {
          // Call sendWith BEFORE hoisted `post` is analyzed in Round 0.
          sendWith('/api/r0-post-real', post)
          sendWith('/api/r0-copy-ignored', copyOnly)
          apiCall('/api/str-post-real', 'POST')
          apiCall('/api/str-delete-real', 'DELETE')
          request('/api/obj-post-real', { method: 'POST' })
          request('/api/obj-delete-real', { method: 'DELETE' })
          request('/api/obj-get-real', {})
          return null
        }
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/r0-post-real"),
                ("POST", "/api/str-post-real"),
                ("DELETE", "/api/str-delete-real"),
                ("POST", "/api/obj-post-real"),
                ("DELETE", "/api/obj-delete-real"),
                ("GET", "/api/obj-get-real"),
            ],
        )

    def test_r6_p1_3_conditional_spread_object_does_not_clobber_prior_keys(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function ConfirmAct({ url }: { url: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        export function Screen({ cond }: { cond: boolean }) {
          const opt = { ...(cond && { url: '/api/opt-url', method: 'POST' }) }
          const combined = { url: '/api/base-url', ...opt }
          fetch('/api/put-or-post', { method: 'PUT', ...opt })
          fetch('/api/opt-only-method', { ...opt })
          return (
            <div>
              <ConfirmAct {...combined} />
              <ConfirmAct url="/api/jsx-base-url" {...opt} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/opt-url"),
                ("POST", "/api/base-url"),
                ("PUT", "/api/put-or-post"),
                ("POST", "/api/put-or-post"),
                ("POST", "/api/opt-only-method"),
                ("GET", "/api/opt-only-method"),
                ("POST", "/api/jsx-base-url"),
            ],
        )

    def test_r6_p1_4_and_p2_3_loop_break_continue_and_labeled_break(self):
        source = """
        function ForOfBreak({ items }: { items: string[] }) {
          let url = ''
          for (const item of items) {
            if (item === 'go') {
              url = '/api/for-break-real'
              break
            }
            return null
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function WhileBreak({ cond }: { cond: boolean }) {
          let url = ''
          while (cond) {
            if (cond) {
              url = '/api/while-break-real'
              break
            }
            return null
          }
          fetch(url, { method: 'PUT' })
          return null
        }
        function DoWhileBreak({ url }: { url: string }) {
          do {
            url = '/api/do-break-real'
            break
          } while (false)
          fetch(url, { method: 'POST' })
          return null
        }
        function ForOfContinue({ items }: { items: string[] }) {
          let url = ''
          for (const item of items) {
            if (item === 'set') {
              url = '/api/for-continue-real'
              continue
            }
            fetch(url, { method: 'DELETE' })
          }
          return null
        }
        function LabeledSwitchBreak({ url, mode }: { url: string; mode: string }) {
          outer: {
            switch (mode) {
              case 'go':
                url = '/api/labeled-switch-break-real'
                break outer
              default:
                return <code>{url}</code>
            }
            return null
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function LabeledLoopBreak({ items }: { items: string[] }) {
          let url = ''
          outer: for (const a of items) {
            for (const b of items) {
              if (a === b) {
                url = '/api/labeled-loop-break-real'
                break outer
              }
            }
            return null
          }
          fetch(url, { method: 'PATCH' })
          return null
        }
        export function Screen() {
          return (
            <div>
              <ForOfBreak items={[]} />
              <WhileBreak cond={true} />
              <DoWhileBreak url="/api/do-prop-ignored" />
              <ForOfContinue items={[]} />
              <LabeledSwitchBreak url="/api/labeled-switch-prop-ignored" mode="go" />
              <LabeledLoopBreak items={[]} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/for-break-real"),
                ("PUT", "/api/while-break-real"),
                ("POST", "/api/do-break-real"),
                ("DELETE", "/api/for-continue-real"),
                ("POST", "/api/labeled-switch-break-real"),
                ("PATCH", "/api/labeled-loop-break-real"),
            ],
        )

    def test_r6_p1_5_and_p2_4_props_fallback_and_nested_destructuring_defaults(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function FallbackNullish(props?: { url: string; act?: (u: string) => void }) {
          const { url, act = post } = props ?? {}
          return <button onClick={() => act(url)}>Go</button>
        }
        function FallbackOr(props?: { url: string; act?: (u: string) => void }) {
          const { url, act = post } = props || {}
          return <button onClick={() => act(url)}>Go</button>
        }
        function NestedDefaultUrl({ cfg: { url = '/api/nested-prop-default' } = {} }: { cfg?: { url?: string } }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function NestedExplicitOnly({ cfg: { url = '/api/nested-overridden-ignored' } = {} }: { cfg?: { url?: string } }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function NestedDisplay({ cfg: { url = '/api/nested-display-ignored' } = {} }: { cfg?: { url?: string } }) {
          return <code>{url}</code>
        }
        function NestedDefaultHelper({ url, cfg: { act = post } = {} }: { url: string; cfg?: { act?: (u: string) => void } }) {
          return <button onClick={() => act(url)}>Go</button>
        }
        export function Screen() {
          return (
            <div>
              <FallbackNullish url="/api/fb-nullish-default-real" />
              <FallbackNullish act={copyOnly} url="/api/fb-nullish-override-ignored" />
              <FallbackOr url="/api/fb-or-default-real" />
              <FallbackOr act={copyOnly} url="/api/fb-or-override-ignored" />
              <NestedDefaultUrl />
              <NestedExplicitOnly cfg={{ url: '/api/nested-explicit-real' }} />
              <NestedDisplay />
              <NestedDisplay cfg={{ url: '/api/nested-display-explicit-ignored' }} />
              <NestedDefaultHelper url="/api/nh-default-real" />
              <NestedDefaultHelper url="/api/nh-empty-cfg-real" cfg={{}} />
              <NestedDefaultHelper url="/api/nh-override-ignored" cfg={{ act: copyOnly }} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/nested-prop-default"),
                ("POST", "/api/fb-nullish-default-real"),
                ("POST", "/api/fb-or-default-real"),
                ("POST", "/api/nested-explicit-real"),
                ("POST", "/api/nh-default-real"),
                ("POST", "/api/nh-empty-cfg-real"),
            ],
        )

    def test_r6_p1_6_try_early_return_finally_preserves_assigned_url(self):
        source = """
        function TryReturnFinally({ url }: { url: string }) {
          try {
            url = '/api/try-ret-fin-real'
            return <code>done</code>
          } finally {
            fetch(url, { method: 'POST' })
          }
        }
        function TryCondReturnFinally({ url, flag }: { url: string; flag: boolean }) {
          try {
            if (flag) {
              url = '/api/try-early-real'
              return <code>early</code>
            }
            url = '/api/try-norm-real'
          } finally {
            fetch(url, { method: 'PUT' })
          }
          return null
        }
        function TryCatchBothReturnFinally({ url }: { url: string }) {
          try {
            url = '/api/tc-try-real'
            return 1
          } catch {
            url = '/api/tc-catch-real'
            return 2
          } finally {
            fetch(url, { method: 'DELETE' })
          }
        }
        export function Screen() {
          return (
            <div>
              <TryReturnFinally url="/api/try-ret-prop-ignored" />
              <TryCondReturnFinally url="/api/try-cond-prop-ignored" flag={true} />
              <TryCatchBothReturnFinally url="/api/tc-prop-ignored" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/try-ret-fin-real"),
                ("PUT", "/api/try-early-real"),
                ("PUT", "/api/try-norm-real"),
                ("DELETE", "/api/tc-try-real"),
                ("DELETE", "/api/tc-catch-real"),
            ],
        )

    def test_r6_p1_7_undefined_branch_spread_keeps_default_url(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function DefaultUrl({ url = '/api/default-prop-url-r6' }: { url?: string; label?: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function DefaultUrlUndefOnly({ url = '/api/default-undef-spread-r6' }: { url?: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        export function Screen({ cond }: { cond: boolean }) {
          return (
            <div>
              <DefaultUrl {...(cond ? { label: 'x' } : undefined)} />
              <DefaultUrlUndefOnly {...undefined} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/default-prop-url-r6"),
                ("POST", "/api/default-undef-spread-r6"),
            ],
        )

    def test_r6_p1_8_prop_default_evaluates_in_fn_scope(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        const base = '/api/outer-shadowed-ignored'
        function ChainedDefault({
          base = '/api/inner-chained-real',
          url = base,
        }: { base?: string; url?: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        function LocalConstDefault(props?: { url?: string }) {
          const base = '/api/inner-local-real'
          const { url = base } = props ?? {}
          return <button onClick={() => post(url)}>Go</button>
        }
        function PassedPropDefault({
          fallback,
          url = fallback,
        }: { fallback?: string; url?: string }) {
          return <button onClick={() => post(url)}>Go</button>
        }
        export function Screen() {
          return (
            <div>
              <ChainedDefault />
              <ChainedDefault base="/api/passed-base-real" />
              <LocalConstDefault />
              <PassedPropDefault fallback="/api/passed-fallback-real" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/inner-chained-real"),
                ("POST", "/api/inner-local-real"),
                ("POST", "/api/passed-base-real"),
                ("POST", "/api/passed-fallback-real"),
            ],
        )

    def test_r6_p2_2_nested_memo_forward_ref_uncalled_export_default_helper(self):
        source = """
        import React, { memo, forwardRef } from 'react'
        export const NestedWrapped = memo(forwardRef(
          ({ send = fetch }: { send?: typeof fetch }, _ref: unknown) => (
            <button onClick={() => send('/api/nested-wrap-export-real', { method: 'POST' })}>
              Go
            </button>
          ),
        ))
        export const ReactNestedWrapped = React.memo(React.forwardRef(
          ({ send = fetch }: { send?: typeof fetch }, _ref: unknown) => (
            <button onClick={() => send('/api/react-nested-wrap-real', { method: 'PUT' })}>
              Put
            </button>
          ),
        ))
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/nested-wrap-export-real"),
                ("PUT", "/api/react-nested-wrap-real"),
            ],
        )

    def test_r7_p1_1_nested_cfg_both_url_and_defaulted_helper(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        async function put(url: string) {
          return fetch(url, { method: 'PUT' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function NestedCfgBothUrlAndAct({
          cfg: { url, act = post } = {},
        }: { cfg?: { url?: string; act?: (u: string) => void } }) {
          return <button onClick={() => url && act(url)}>Go</button>
        }
        export function Screen() {
          return (
            <div>
              <NestedCfgBothUrlAndAct cfg={{ url: '/api/nested-both-default-post' }} />
              <NestedCfgBothUrlAndAct cfg={{ url: '/api/nested-both-copy-ignored', act: copyOnly }} />
              <NestedCfgBothUrlAndAct cfg={{ url: '/api/nested-both-put-only', act: put }} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/nested-both-default-post"),
                ("PUT", "/api/nested-both-put-only"),
            ],
        )

    def test_r7_p1_2_throw_inside_try_catch_finally_respects_catch_overwrite(self):
        source = """
        function TryThrowCaught() {
          let url = ''
          try {
            url = '/api/pre-throw-ignored'
            throw new Error('x')
          } catch {
            url = '/api/catch-overwrote-real'
          } finally {
            fetch(url, { method: 'POST' })
          }
          return null
        }
        function TryThrowPropCaught({ url }: { url: string }) {
          try {
            throw new Error('x')
          } catch {
            url = '/api/catch-prop-real'
          } finally {
            fetch(url, { method: 'PUT' })
          }
          return null
        }
        export function Screen() {
          return (
            <div>
              <TryThrowCaught />
              <TryThrowPropCaught url="/api/throw-prop-ignored" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/catch-overwrote-real"),
                ("PUT", "/api/catch-prop-real"),
            ],
        )

    def test_r7_p1_3_try_finally_does_not_leak_abrupt_exit_past_try(self):
        source = """
        function TryIfReturnFinally({ url, dryRun }: { url: string; dryRun: boolean }) {
          try {
            if (dryRun) {
              url = '/api/dry-run-abrupt-ignored'
              return <code>{url}</code>
            }
            url = '/api/normal-post-try-real'
          } finally {
            console.log(url)
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function TryIfReturnPropFinally({ url, dryRun }: { url: string; dryRun: boolean }) {
          try {
            if (dryRun) return <code>{url}</code>
            url = '/api/normal-prop-post-try-real'
          } finally {
            console.log('cleanup')
          }
          fetch(url, { method: 'PUT' })
          return null
        }
        function TryIfReturnClosureInFinally({ dryRun }: { dryRun: boolean }) {
          let url = ''
          try {
            if (dryRun) {
              url = '/api/fin-closure-abrupt-real'
              return null
            }
            url = '/api/fin-closure-normal-real'
          } finally {
            const run = () => fetch(url, { method: 'DELETE' })
            run()
          }
          fetch(url, { method: 'PATCH' })
          return null
        }
        export function Screen() {
          return (
            <div>
              <TryIfReturnFinally url="/api/try-ret-prop-ignored" dryRun={false} />
              <TryIfReturnPropFinally url="/api/dry-run-prop-ignored" dryRun={false} />
              <TryIfReturnClosureInFinally dryRun={false} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/normal-post-try-real"),
                ("PUT", "/api/normal-prop-post-try-real"),
                ("DELETE", "/api/fin-closure-abrupt-real"),
                ("DELETE", "/api/fin-closure-normal-real"),
                ("PATCH", "/api/fin-closure-normal-real"),
            ],
        )

    def test_r7_p2_1_try_break_finally_mutation_propagates_past_loop(self):
        source = """
        function LoopTryBreakFinally({ items }: { items: string[] }) {
          let url = ''
          for (const item of items) {
            try {
              if (item === 'go') {
                url = '/api/pre-fin-break-ignored'
                break
              }
              return null
            } finally {
              url = '/api/fin-after-break-real'
            }
          }
          fetch(url, { method: 'POST' })
          return null
        }
        export function Screen() {
          return <LoopTryBreakFinally items={[]} />
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [("POST", "/api/fin-after-break-real")],
        )

    def test_r7_p2_2_deep_nested_options_obj_arg_val_sig(self):
        source = """
        function deepReq(url: string, opts: { req: { init: RequestInit } }) {
          return fetch(url, opts.req.init)
        }
        export function Screen() {
          deepReq('/api/deep-opt-post', { req: { init: { method: 'POST' } } })
          deepReq('/api/deep-opt-delete', { req: { init: { method: 'DELETE' } } })
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/deep-opt-post"),
                ("DELETE", "/api/deep-opt-delete"),
            ],
        )

    def test_r8_p1_1_double_nested_try_finally_forwards_inner_mutation(self):
        source = """
        function DoubleNestedReturn({ url }: { url: string }) {
          try {
            try {
              return <code>{url}</code>
            } finally {
              url = '/api/inner-fin-ret-real'
            }
          } finally {
            fetch(url, { method: 'POST' })
          }
        }
        function DoubleNestedThrow({ url }: { url: string }) {
          try {
            try {
              throw new Error(url)
            } finally {
              url = '/api/inner-fin-throw-real'
            }
          } finally {
            fetch(url, { method: 'PUT' })
          }
        }
        export function Screen() {
          return (
            <div>
              <DoubleNestedReturn url="/api/double-ret-prop-ignored" />
              <DoubleNestedThrow url="/api/double-throw-prop-ignored" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/inner-fin-ret-real"),
                ("PUT", "/api/inner-fin-throw-real"),
            ],
        )

    def test_r8_p1_2_try_finally_return_and_break_do_not_cross_contaminate(self):
        source = """
        function LoopTryReturnAndBreak({ url, items }: { url: string; items: string[] }) {
          for (const item of items) {
            try {
              if (item === 'go') {
                url = '/api/break-only-real'
                break
              }
              return <code>{url}</code>
            } finally {
              console.log('cleanup')
            }
          }
          fetch(url, { method: 'POST' })
          return null
        }
        function DoTryReturnAndBreak({ url, ok }: { url: string; ok: boolean }) {
          do {
            try {
              if (ok) {
                url = '/api/do-break-only-real'
                break
              }
              return <code>{url}</code>
            } finally {
              console.log('cleanup')
            }
          } while (false)
          fetch(url, { method: 'PUT' })
          return null
        }
        export function Screen() {
          return (
            <div>
              <LoopTryReturnAndBreak url="/api/loop-zero-iter-prop-real" items={[]} />
              <DoTryReturnAndBreak url="/api/do-return-prop-must-not-leak" ok={true} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/break-only-real"),
                ("PUT", "/api/do-break-only-real"),
                ("POST", "/api/loop-zero-iter-prop-real"),
            ],
        )

    def test_r8_p1_3_catch_receives_throw_call_and_inner_finally_unwound_state(self):
        source = """
        function CatchExplicitThrow() {
          let url = '/api/display-never-ignored'
          try {
            url = '/api/real-before-throw'
            throw new Error('boom')
          } catch {
            fetch(url, { method: 'POST' })
          }
          return null
        }
        function CatchMayThrowCall(mayThrow: () => void) {
          let url = '/api/init-before-try'
          try {
            url = '/api/after-assign'
            mayThrow()
          } catch {
            fetch(url, { method: 'PUT' })
          }
          return null
        }
        function CatchInnerFinallyUnwound() {
          let url = '/api/outer-never-ignored'
          try {
            try {
              url = '/api/inner-never-ignored'
              throw new Error('e')
            } finally {
              url = '/api/fin-unwound-real'
            }
          } catch {
            fetch(url, { method: 'DELETE' })
          }
          return null
        }
        export function Screen() {
          return (
            <div>
              <CatchExplicitThrow />
              <CatchMayThrowCall />
              <CatchInnerFinallyUnwound />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/real-before-throw"),
                ("PUT", "/api/init-before-try"),
                ("PUT", "/api/after-assign"),
                ("DELETE", "/api/fin-unwound-real"),
            ],
        )

    def test_r8_p1_4_multi_level_nested_destructuring_passed_props(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        async function put(url: string) {
          return fetch(url, { method: 'PUT' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function DeepSep({
          url,
          a: { b: { act = post } = {} } = {},
        }: { url: string; a?: { b?: { act?: (u: string) => void; label?: string } } }) {
          return <button onClick={() => act(url)}>Go</button>
        }
        function DeepBoth({
          a: { b: { url, act = post } = {} } = {},
        }: { a?: { b?: { url?: string; act?: (u: string) => void } } }) {
          return <button onClick={() => url && act(url)}>Go</button>
        }
        export function Screen() {
          return (
            <div>
              <DeepSep url="/api/d3-omitted" />
              <DeepSep url="/api/d3-a-empty" a={{}} />
              <DeepSep url="/api/d3-b-empty" a={{ b: {} }} />
              <DeepSep url="/api/d3-b-label" a={{ b: { label: 'x' } }} />
              <DeepSep url="/api/d3-b-copy-ignored" a={{ b: { act: copyOnly } }} />
              <DeepSep url="/api/d3-b-put-only" a={{ b: { act: put } }} />
              <DeepBoth a={{ b: { url: '/api/d3-both-default-post' } }} />
              <DeepBoth a={{ b: { url: '/api/d3-both-copy-ignored', act: copyOnly } }} />
              <DeepBoth a={{ b: { url: '/api/d3-both-put-only', act: put } }} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/d3-omitted"),
                ("POST", "/api/d3-a-empty"),
                ("POST", "/api/d3-b-empty"),
                ("POST", "/api/d3-b-label"),
                ("PUT", "/api/d3-b-put-only"),
                ("POST", "/api/d3-both-default-post"),
                ("PUT", "/api/d3-both-put-only"),
            ],
        )

    def test_r4_0_record_or_emit_dedup_includes_clean_path(self):
        source = """
        function ChainedDefault({
          base,
          url = base + '/y',
        }: { base: string; url?: string }) {
          return <button onClick={() => fetch(url, { method: 'POST' })}>Go</button>
        }
        export function Screen({ ok }: { ok: boolean }) {
          const base = ok ? '/api/branch-a' : '/api/branch-b'
          fetch(`${base}/approve`, { method: 'POST' })
          const suffix = ok ? '/accept' : '/reject'
          fetch('/api/decision' + suffix, { method: 'PUT' })
          return (
            <div>
              <ChainedDefault base="/api/chain-one" />
              <ChainedDefault base="/api/chain-two" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/chain-one/y"),
                ("POST", "/api/chain-two/y"),
                ("POST", "/api/branch-a/approve"),
                ("POST", "/api/branch-b/approve"),
                ("PUT", "/api/decision/accept"),
                ("PUT", "/api/decision/reject"),
            ],
        )

    def test_r4_1a_arg_val_sig_distinguishes_functions_by_identity_and_env(self):
        source = """
        function readOnlyGet(url: string) {
          return fetch(url)
        }
        function apiCall(url: string, method = 'GET') {
          return fetch(url, { method })
        }
        function request(url: string, init?: RequestInit) {
          return fetch(url, init)
        }
        function runWith(url: string, cb: (u: string) => void) {
          return cb(url)
        }
        function copyOnly(url: string, _unused?: unknown) {
          return navigator.clipboard.writeText(url)
        }
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function dispatchMethod(url: string, fn: (u: string, m: string) => void) {
          return fn(url, 'POST')
        }
        function dispatchInit(url: string, fn: (u: string, i: RequestInit) => void) {
          return fn(url, { method: 'DELETE' })
        }
        function applyRunner(url: string, fn: (u: string, cb: (x: string) => void) => void) {
          return fn(url, post)
        }
        export function Screen() {
          // Warm posSummary with readOnlyGet / copyOnly FIRST to catch collisions.
          dispatchMethod('/api/readonly-get', readOnlyGet)
          dispatchMethod('/api/apicall-post', apiCall)
          dispatchInit('/api/readonly-init-get', readOnlyGet)
          dispatchInit('/api/request-delete', request)
          applyRunner('/api/copy-runner-ignored', copyOnly)
          applyRunner('/api/real-runner-post', runWith)
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("GET", "/api/readonly-get"),
                ("POST", "/api/apicall-post"),
                ("GET", "/api/readonly-init-get"),
                ("DELETE", "/api/request-delete"),
                ("POST", "/api/real-runner-post"),
            ],
        )

    def test_r4_1b_arg_val_sig_records_present_obj_keys_even_with_empty_sig(self):
        source = """
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function runOpts(url: string, opts: { act?: (u: string) => void }) {
          const { act = post } = opts
          return act(url)
        }
        declare const opaqueNoop: (u: string) => void
        export function Screen() {
          // Warm cache with `{ act: opaqueNoop }` and `{ act: copyOnly }` before `{}`
          // and vice-versa so present keys never collide with empty `{}`.
          runOpts('/api/opaque-override-ignored', { act: opaqueNoop })
          runOpts('/api/empty-obj-default-post', {})
          runOpts('/api/copy-override-ignored', { act: copyOnly })
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [("POST", "/api/empty-obj-default-post")],
        )

    def test_r4_1c_jsx_forwards_multi_arg_fn_runner_props(self):
        source = """
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function put(url: string) {
          return fetch(url, { method: 'PUT' })
        }
        function runWith(url: string, fn: (u: string) => void) {
          return fn(url)
        }
        function copyOnly(url: string, _fn: (u: string) => void) {
          return navigator.clipboard.writeText(url)
        }
        function ActionBtn({
          runner,
          url,
        }: { runner: (u: string, fn: (x: string) => void) => void; url: string }) {
          return <button onClick={() => runner(url, post)}>Go</button>
        }
        function NestedRunnerBtn({
          cfg,
          url,
        }: { cfg: { runner: (u: string, fn: (x: string) => void) => void }; url: string }) {
          return <button onClick={() => cfg.runner(url, put)}>Put</button>
        }
        export function Screen() {
          return (
            <div>
              <ActionBtn runner={copyOnly} url="/api/jsx-copy-ignored" />
              <ActionBtn runner={runWith} url="/api/jsx-runner-real" />
              <NestedRunnerBtn cfg={{ runner: copyOnly }} url="/api/jsx-nested-copy-ignored" />
              <NestedRunnerBtn cfg={{ runner: runWith }} url="/api/jsx-nested-runner-real" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/jsx-runner-real"),
                ("PUT", "/api/jsx-nested-runner-real"),
            ],
        )

    def test_r4_1d_extra_args_preserve_undefined_for_default_get_fallback(self):
        source = """
        function sendMethod(url: string, method?: string) {
          return fetch(url, { method })
        }
        function sendInit(url: string, init?: RequestInit) {
          return fetch(url, init)
        }
        function sendDefaultMethod(url: string, method = 'PUT') {
          return fetch(url, { method })
        }
        export function Screen({ cond }: { cond: boolean }) {
          sendMethod('/api/cond-method', cond ? 'POST' : undefined)
          sendInit('/api/cond-init', cond ? { method: 'DELETE' } : undefined)
          sendDefaultMethod('/api/cond-default', cond ? 'PATCH' : undefined)
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/cond-method"),
                ("GET", "/api/cond-method"),
                ("DELETE", "/api/cond-init"),
                ("GET", "/api/cond-init"),
                ("PATCH", "/api/cond-default"),
                ("PUT", "/api/cond-default"),
            ],
        )

    def test_r4_2_try_finally_without_outer_catch_enqueues_call_throw(self):
        source = """
        async function AuditTryFinally() {
          let auditUrl = '/api/audit-failed'
          try {
            await fetch('/api/main-work', { method: 'POST' })
            auditUrl = '/api/audit-succeeded'
          } finally {
            await fetch(auditUrl, { method: 'PUT' })
          }
          await fetch(auditUrl, { method: 'PATCH' })
        }
        export function Screen() {
          return <button onClick={() => AuditTryFinally()}>Run</button>
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("PUT", "/api/audit-failed"),
                ("POST", "/api/main-work"),
                ("PUT", "/api/audit-succeeded"),
                ("PATCH", "/api/audit-succeeded"),
            ],
        )

    def test_r4_3a_run_loop_pass2_on_normal_back_edge_without_continue(self):
        source = """
        async function Paginate(hasMore: boolean) {
          let nextUrl: string | null = '/api/pages/first'
          while (nextUrl) {
            await fetch(nextUrl)
            nextUrl = hasMore ? '/api/pages/next' : null
          }
        }
        async function ForInitUpdate() {
          for (let u: string | null = '/api/for-first'; u; u = '/api/for-second') {
            await fetch(u, { method: 'POST' })
          }
        }
        export function Screen() {
          return (
            <div>
              <button onClick={() => Paginate(true)}>Page</button>
              <button onClick={() => ForInitUpdate()}>For</button>
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("GET", "/api/pages/first"),
                ("GET", "/api/pages/next"),
                ("POST", "/api/for-first"),
                ("POST", "/api/for-second"),
            ],
        )

    def test_r4_3b_run_loop_pass2_isolates_visited_fns_for_loop_closures(self):
        source = """
        function LoopClosureBackEdge({ hasMore }: { hasMore: boolean }) {
          let nextUrl: string | null = '/api/loop-cb-first'
          const jobs: Array<() => void> = []
          while (nextUrl) {
            const u = nextUrl
            jobs.push(() => fetch(u, { method: 'POST' }))
            nextUrl = hasMore ? '/api/loop-cb-second' : null
          }
          return null
        }
        function LoopClosureContinue({ items }: { items: string[] }) {
          let url = ''
          for (const item of items) {
            if (item === 'set') {
              url = '/api/loop-cb-continue-real'
              continue
            }
            const run = () => fetch(url, { method: 'DELETE' })
            run()
          }
          return null
        }
        export function Screen() {
          return (
            <div>
              <LoopClosureBackEdge hasMore={true} />
              <LoopClosureContinue items={[]} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/loop-cb-first"),
                ("POST", "/api/loop-cb-second"),
                ("DELETE", "/api/loop-cb-continue-real"),
            ],
        )

    def test_r4_4_closure_early_return_does_not_corrupt_outer_bindings(self):
        source = """
        function HandlerOuterLet({ dryRun }: { dryRun: boolean }) {
          let url = '/api/outer-let-real'
          const onClick = () => {
            if (dryRun) {
              url = '/api/outer-let-dry-ignored'
              return
            }
            fetch(url, { method: 'POST' })
          }
          return <button onClick={onClick}>Go</button>
        }
        function HandlerOuterParam({ url, dryRun }: { url: string; dryRun: boolean }) {
          const onClick = () => {
            if (dryRun) {
              url = '/api/outer-param-dry-ignored'
              return
            }
            fetch(url, { method: 'PUT' })
          }
          return <button onClick={onClick}>Put</button>
        }
        export function Screen({ dryRun }: { dryRun: boolean }) {
          return (
            <div>
              <HandlerOuterLet dryRun={dryRun} />
              <HandlerOuterParam url="/api/outer-param-real" dryRun={dryRun} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/outer-let-real"),
                ("PUT", "/api/outer-param-real"),
            ],
        )

    def test_r4_5_nested_destructuring_default_helpers_exported_and_called(self):
        source = """
        async function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        async function put(url: string) {
          return fetch(url, { method: 'PUT' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        export function ExportedNestedParam({
          cfg: { act = post } = {},
        }: { cfg?: { act?: (u: string) => void } }) {
          return <button onClick={() => act('/api/exp-nested-param')}>Go</button>
        }
        export function ExportedNestedBody(
          props?: { a?: { b?: { act?: (u: string) => void } } },
        ) {
          const { a: { b: { act = put } = {} } = {} } = props ?? {}
          return <button onClick={() => act('/api/exp-nested-body')}>Put</button>
        }
        function CalledNestedDefault({
          cfg: { act = post } = {},
        }: { cfg?: { act?: (u: string) => void } }) {
          return <button onClick={() => act('/api/called-nested-default')}>Go</button>
        }
        function CalledNestedOverridden({
          cfg: { act = post } = {},
        }: { cfg?: { act?: (u: string) => void } }) {
          return <button onClick={() => act('/api/called-nested-overridden-ignored')}>No</button>
        }
        export function Screen() {
          return (
            <div>
              <CalledNestedDefault />
              <CalledNestedOverridden cfg={{ act: copyOnly }} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/exp-nested-param"),
                ("PUT", "/api/exp-nested-body"),
                ("POST", "/api/called-nested-default"),
            ],
        )

    def test_r4_6_two_step_memo_and_forward_ref_identifier_exports(self):
        source = """
        import React, { memo, forwardRef } from 'react'
        function PanelInner({ send = fetch }: { send?: typeof fetch }) {
          return <button onClick={() => send('/api/two-step-memo-fn', { method: 'POST' })}>Go</button>
        }
        export const Panel = memo(PanelInner)
        const FwdInner = forwardRef(
          ({ send = fetch }: { send?: typeof fetch }, _ref: unknown) => (
            <button onClick={() => send('/api/two-step-memo-fwd', { method: 'PUT' })}>Put</button>
          ),
        )
        export const TwoStep = memo(FwdInner)
        function ReactPanelInner({ send = fetch }: { send?: typeof fetch }) {
          return <button onClick={() => send('/api/two-step-react-memo', { method: 'DELETE' })}>Del</button>
        }
        const ReactPanel = React.memo(ReactPanelInner)
        export { ReactPanel }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/two-step-memo-fn"),
                ("PUT", "/api/two-step-memo-fwd"),
                ("DELETE", "/api/two-step-react-memo"),
            ],
        )

    def test_r4_7a_module_level_let_mutation_invalidates_pos_summary_cache(self):
        source = """
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        let modAct: (u: string) => void = copyOnly
        function callMod(url: string) {
          return modAct(url)
        }
        export function Screen() {
          callMod('/api/mod-before-copy-ignored')
          modAct = post
          callMod('/api/mod-after-post-real')
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [("POST", "/api/mod-after-post-real")],
        )

    def test_r4_8e_eval_prop_default_hoists_body_function_declarations(self):
        source = """
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        export function BodyHoistedBefore(
          props?: { send?: typeof fetch; act?: (u: string) => void },
        ) {
          function defaultAct(u: string) {
            return fetch(u, { method: 'POST' })
          }
          const { send = fetch, act = defaultAct } = props ?? {}
          return (
            <div>
              <button onClick={() => send('/api/sibling-send-before', { method: 'PUT' })}>S</button>
              <button onClick={() => act('/api/hoisted-body-before')}>Go</button>
            </div>
          )
        }
        export function BodyHoistedAfter(
          props?: { send?: typeof fetch; act?: (u: string) => void },
        ) {
          const { send = fetch, act = defaultAct } = props ?? {}
          return (
            <div>
              <button onClick={() => send('/api/sibling-send-after', { method: 'PATCH' })}>S</button>
              <button onClick={() => act('/api/hoisted-body-after')}>Put</button>
            </div>
          )
          function defaultAct(u: string) {
            return fetch(u, { method: 'PUT' })
          }
        }
        function CalledBodyHoisted(
          props: { other: (u: string) => void; act?: (u: string) => void },
        ) {
          const { other, act = defaultAct } = props ?? {}
          return (
            <div>
              <button onClick={() => other('/api/called-other-real')}>O</button>
              <button onClick={() => act('/api/called-hoisted-body')}>Del</button>
            </div>
          )
          function defaultAct(u: string) {
            return fetch(u, { method: 'DELETE' })
          }
        }
        export function Screen() {
          return <CalledBodyHoisted other={post} />
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("PUT", "/api/sibling-send-before"),
                ("POST", "/api/hoisted-body-before"),
                ("PATCH", "/api/sibling-send-after"),
                ("PUT", "/api/hoisted-body-after"),
                ("POST", "/api/called-other-real"),
                ("DELETE", "/api/called-hoisted-body"),
            ],
        )

    def test_r4_7d_sibling_scope_closure_dag_5x10_and_5x16_is_fast(self):
        def build_sibling_dag(levels, width):
            lines = [
                "async function post(u: string) { return fetch(u, { method: 'POST' }) }",
                "export function SiblingDag() {",
            ]
            for lvl in range(levels):
                decls = ", ".join(f"f_{lvl}_{k}: any" for k in range(width))
                lines.append(f"  let {decls}")
                for k in range(width):
                    if lvl == 0:
                        lines.append(
                            f"  {{ const v = 'v{k}'; f_0_{k} = () => v }}"
                        )
                    else:
                        prev_refs = "; ".join(
                            f"const r_{j} = f_{lvl - 1}_{j}" for j in range(width)
                        )
                        lines.append(
                            f"  {{ {prev_refs}; f_{lvl}_{k} = () => r_0 }}"
                        )
            lines.append("  return <button onClick={() => post('/api/sibling-dag-real')}>Go</button>")
            lines.append("}")
            return "\n".join(lines)

        # The worker starts and compiles the parser on its first screen: that is not the time of this one.
        case.screen_calls("fetch('/api/prime')")
        # Keyed by the signature of their scopes, with the cache, these take 12,000 and 30,432 names (today: none);
        # without the cache each level multiplies the one below by the width and the analysis does not end.
        for width, most in ((10, 24_000), (16, 60_000)):
            with self.subTest(width=width):
                calls, work = case.screen_calls_work(build_sibling_dag(5, width), signed=most)
                self.assertEqual(calls, [("POST", "/api/sibling-dag-real")])
                self.assertLess(work["cpu_seconds"], 1.5)

    def test_r9_p1_1_summary_does_not_mutate_def_scope_and_uses_href_skey(self):
        source = """
        let modUrl = '/api/p11-mod-let-preserved'
        function FetchHref({ href, url }: { href: string; url?: string }) {
          modUrl = ''
          void url
          return <button onClick={() => fetch(href, { method: 'POST' })}>Go</button>
        }
        export function Screen({ cond }: { cond: boolean }) {
          let u = '/api/p11-caller-let-preserved'
          function Card({ url }: { url?: string }) {
            u = ''
            return <code>{url}</code>
          }
          let hUrl = '/api/p11-pos-caller-preserved'
          function helper(x: string) {
            hUrl = ''
            return fetch(x, { method: 'PATCH' })
          }
          const el = cond && <Card url="/api/p11-display-ignored" />
          void el
          fetch(u, { method: 'PUT' })
          helper('/api/p11-helper-call')
          fetch(hUrl, { method: 'GET' })
          return (
            <div>
              <FetchHref href="/api/p11-href-real" url="/api/p11-unused-url-ignored" />
              <button onClick={() => fetch(modUrl, { method: 'DELETE' })}>Del</button>
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("DELETE", "/api/p11-mod-let-preserved"),
                ("PUT", "/api/p11-caller-let-preserved"),
                ("GET", "/api/p11-pos-caller-preserved"),
                ("PATCH", "/api/p11-helper-call"),
                ("POST", "/api/p11-href-real"),
            ],
        )

    def test_r9_p1_2_env_sig_cache_no_poison_on_non_ancestor_stopped_at(self):
        source = """
        function dispatch(url: string, fn: (u: string) => void) {
          return fn(url)
        }
        function outer(url: string, m: string) {
          let d: any
          let s2: any
          let c1: any
          {
            const mLocal = m
            {
              const tag = 'd'
              d = (u: string) => fetch(u, { method: mLocal })
              void tag
            }
            c1 = (u: string) => u
          }
          m = ''
          {
            const refD = d
            s2 = (u: string) => refD(u)
          }
          d = null
          let s3: any
          {
            const refS2 = s2
            s3 = (u: string) => refS2(u)
          }
          {
            const holdC1 = c1
            c1 = null
            dispatch('/api/p12-warmup-1-ignored', holdC1)
            dispatch('/api/p12-warmup-2-ignored', holdC1)
            dispatch(url, s3)
          }
        }
        export function Screen() {
          outer('/api/p12-post', 'POST')
          outer('/api/p12-delete', 'DELETE')
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/p12-post"),
                ("DELETE", "/api/p12-delete"),
            ],
        )

    def test_r9_p1_3_forwarded_passed_props_skey_nested_and_explicit(self):
        source = """
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        const noop = () => {}
        declare const externalAct: (u: string) => void
        function Inner({ url, act = post }: { url: string; act?: (u: string) => void }) {
          return <button onClick={() => act(url)}>Go</button>
        }
        function OuterDefaultFirst(props: { url: string; act?: (u: string) => void }) {
          return <Inner {...props} />
        }
        function OuterOverrideFirst(props: { url: string; act?: (u: string) => void }) {
          return <Inner {...props} />
        }
        function InnerNested({
          url,
          cfg: { act = post } = {},
        }: { url: string; cfg?: { act?: (u: string) => void } }) {
          return <button onClick={() => act(url)}>Go</button>
        }
        function OuterNested({
          url,
          cfg,
        }: { url: string; cfg?: { act?: (u: string) => void } }) {
          return <InnerNested url={url} cfg={cfg} />
        }
        function OuterExplicit({
          url,
          act,
        }: { url: string; act?: (u: string) => void }) {
          return <Inner url={url} act={act} />
        }
        export function Screen() {
          return (
            <div>
              <OuterDefaultFirst url="/api/p13-def-first-real" />
              <OuterDefaultFirst url="/api/p13-def-first-noop-ignored" act={noop} />
              <OuterOverrideFirst url="/api/p13-ov-first-ext-ignored" act={externalAct} />
              <OuterOverrideFirst url="/api/p13-ov-first-default-real" />
              <OuterNested url="/api/p13-nested-default-real" />
              <OuterNested url="/api/p13-nested-fp-ignored" cfg={{ act: noop }} />
              <OuterExplicit url="/api/p13-explicit-missed-real" />
              <OuterExplicit url="/api/p13-explicit-noop-ignored" act={noop} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/p13-def-first-real"),
                ("POST", "/api/p13-ov-first-default-real"),
                ("POST", "/api/p13-nested-default-real"),
                ("POST", "/api/p13-explicit-missed-real"),
            ],
        )

    def test_r9_p1_4_nested_unknown_spread_with_explicit_override(self):
        source = """
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function put(url: string) {
          return fetch(url, { method: 'PUT' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function Card({
          url,
          cfg: { act = post } = {},
        }: { url: string; cfg?: { act?: (u: string) => void } }) {
          return <button onClick={() => act(url)}>Go</button>
        }
        export function Screen({ baseCfg }: { baseCfg: Record<string, unknown> }) {
          return (
            <div>
              <Card url="/api/p14-fp-spread-ignored" cfg={{ ...baseCfg, act: copyOnly }} />
              <Card url="/api/p14-spread-default-real" cfg={{ ...baseCfg }} />
              <Card url="/api/p14-spread-put-real" cfg={{ ...baseCfg, act: put }} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/p14-spread-default-real"),
                ("PUT", "/api/p14-spread-put-real"),
            ],
        )

    def test_r9_p1_5_incoming_helper_obj_merges_across_loop_and_try_finally(self):
        source = """
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function del(url: string) {
          return fetch(url, { method: 'DELETE' })
        }
        function CardLoop({ cfg }: { cfg: { act: (u: string) => void } }) {
          return <button onClick={() => cfg.act('/api/p15-loop-real')}>Go</button>
        }
        function CardFin({ cfg }: { cfg: { act: (u: string) => void } }) {
          return <button onClick={() => cfg.act('/api/p15-fin-real')}>Del</button>
        }
        export function Screen({ items, flag }: { items: string[]; flag: boolean }) {
          let act1: (u: string) => void = copyOnly
          for (const _ of items) {
            const el = <CardLoop cfg={{ act: act1 }} />
            void el
            act1 = post
          }
          let act2: (u: string) => void = copyOnly
          try {
            if (flag) {
              act2 = del
              return null
            }
          } finally {
            const el2 = <CardFin cfg={{ act: act2 }} />
            void el2
          }
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/p15-loop-real"),
                ("DELETE", "/api/p15-fin-real"),
            ],
        )

    def test_r9_p1_6_arg_val_sig_and_ensure_pos_summary_preserve_opaque(self):
        source = """
        function run(url: string, init?: RequestInit) {
          return fetch(url, init)
        }
        export function Screen({
          cond,
          maybeInit,
        }: { cond: boolean; maybeInit?: RequestInit }) {
          run('/api/p16-warm', { method: 'DELETE' })
          run('/api/p16-a', cond ? { method: 'DELETE' } : maybeInit)
          run('/api/p16-b', maybeInit || { method: 'PATCH' })
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("DELETE", "/api/p16-warm"),
                ("DELETE", "/api/p16-a"),
                ("GET", "/api/p16-a"),
                ("PATCH", "/api/p16-b"),
                ("GET", "/api/p16-b"),
            ],
        )

    def test_r9_p1_7_run_loop_nested_pass2_dead_footer_continue_inc_and_for_var(self):
        source = """
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function callModLoop(url: string) {
          return modLoopAct(url)
        }
        for (var modLoopAct: (u: string) => void = copyOnly; Boolean(modLoopAct); modLoopAct = post) {
          callModLoop('/api/p17d-for-var-real')
        }
        function NestedPass2({ c1, c2 }: { c1: boolean; c2: boolean }) {
          let base = '/api/p17a-p1'
          while (c1) {
            let u = base
            while (c2) {
              fetch(u, { method: 'POST' })
              u = base + '/next'
            }
            base = '/api/p17a-p2'
          }
          return null
        }
        function DeadFooters() {
          for (let i = 0; i < 1; fetch('/api/p17b-dead-inc-ignored')) {
            return null
          }
          do {
            break
          } while (fetch('/api/p17b-dead-do-cond-ignored'))
          return null
        }
        function ContinueIncOverwrite() {
          let url = '/api/p17c-init'
          for (let i = 0; i < 2; url = '/api/p17c-after-inc-real') {
            url = '/api/p17c-pre-continue-ignored'
            continue
          }
          fetch(url, { method: 'PUT' })
          return null
        }
        export function Screen() {
          return (
            <div>
              <NestedPass2 c1={true} c2={true} />
              <DeadFooters />
              <ContinueIncOverwrite />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/p17d-for-var-real"),
                ("POST", "/api/p17a-p1"),
                ("POST", "/api/p17a-p1/next"),
                ("POST", "/api/p17a-p2/next"),
                ("POST", "/api/p17a-p2"),
                ("PUT", "/api/p17c-init"),
                ("PUT", "/api/p17c-after-inc-real"),
            ],
        )

    def test_r9_p1_8_eval_prop_default_hoisted_fn_sees_bindings_below_destr(self):
        source = """
        function put(url: string) {
          return fetch(url, { method: 'PUT' })
        }
        export function ExportedHoistedBelow(
          props?: { send?: typeof fetch; act?: (u: string) => void },
        ) {
          function localPost(u: string) {
            return run(u)
          }
          const { send = fetch, act = localPost } = props ?? {}
          const run = (u: string) => fetch(u, { method: 'POST' })
          return (
            <div>
              <button onClick={() => send('/api/p18-exp-sibling', { method: 'PATCH' })}>S</button>
              <button onClick={() => act('/api/p18-exp-below-real')}>Go</button>
            </div>
          )
        }
        function CalledHoistedBelow(
          props: { other: (u: string) => void; act?: (u: string) => void },
        ) {
          function localDel(u: string) {
            return runDel(u)
          }
          const { other, act = localDel } = props ?? {}
          const runDel = (u: string) => fetch(u, { method: 'DELETE' })
          return (
            <div>
              <button onClick={() => other('/api/p18-called-other')}>O</button>
              <button onClick={() => act('/api/p18-called-below-real')}>Del</button>
            </div>
          )
        }
        export function Screen() {
          return <CalledHoistedBelow other={put} />
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("PATCH", "/api/p18-exp-sibling"),
                ("POST", "/api/p18-exp-below-real"),
                ("PUT", "/api/p18-called-other"),
                ("DELETE", "/api/p18-called-below-real"),
            ],
        )

    def test_r9_p2_1_export_const_member_property_access_component(self):
        source = """
        const UI = {
          Panel: ({ send = fetch }: { send?: typeof fetch }) => (
            <button onClick={() => send('/api/p21-ui-panel', { method: 'POST' })}>Go</button>
          ),
        }
        export const ExportedPanel = UI.Panel
        """
        self.assertEqual(
            case.screen_calls(source),
            [("POST", "/api/p21-ui-panel")],
        )

    def test_r9_p2_2_nullish_and_or_short_circuit_for_fn_fetch_read(self):
        source = """
        function post(url: string) {
          return fetch(url, { method: 'POST' })
        }
        function copyOnly(url: string) {
          return navigator.clipboard.writeText(url)
        }
        function CardNullish({ url, act }: { url: string; act?: (u: string) => void }) {
          const run = act ?? post
          return <button onClick={() => run(url)}>Go</button>
        }
        function CardOr({ url, act }: { url: string; act?: (u: string) => void }) {
          const run = act || post
          return <button onClick={() => run(url)}>Go</button>
        }
        export function Screen() {
          return (
            <div>
              <CardNullish url="/api/p22-nullish-copy-ignored" act={copyOnly} />
              <CardNullish url="/api/p22-nullish-default-real" />
              <CardOr url="/api/p22-or-copy-ignored" act={copyOnly} />
              <CardOr url="/api/p22-or-default-real" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/p22-nullish-default-real"),
                ("POST", "/api/p22-or-default-real"),
            ],
        )

    def test_r9_p2_3_sibling_scope_closure_dag_8x24_work_is_bounded(self):
        lines = [
            "async function post(u: string) { return fetch(u, { method: 'POST' }) }",
            "export function SiblingDag8x24() {",
        ]
        for lvl in range(8):
            decls = ", ".join(f"f_{lvl}_{k}: any" for k in range(24))
            lines.append(f"  let {decls}")
            for k in range(24):
                if lvl == 0:
                    lines.append(f"  {{ const v = 'v{k}'; f_0_{k} = () => v }}")
                else:
                    prev_refs = "; ".join(
                        f"const r_{j} = f_{lvl - 1}_{j}" for j in range(24)
                    )
                    lines.append(f"  {{ {prev_refs}; f_{lvl}_{k} = () => r_0 }}")
        lines.append(
            "  return <button onClick={() => post('/api/sibling-dag-8x24-real')}>Go</button>"
        )
        lines.append("}")
        src = "\n".join(lines)
        # The worker starts and compiles the parser on its first screen: that is not the time of this one.
        case.screen_calls("fetch('/api/prime')")
        calls, work = case.screen_calls_work(src, signed=320_000)  # 161,640 with the cache; see the 5x16 case
        self.assertEqual(calls, [("POST", "/api/sibling-dag-8x24-real")])
        self.assertLess(work["cpu_seconds"], 1.5)

    def test_r9_p2_4a_sibling_deferred_closure_does_not_clobber_outer_let(self):
        source = """
        export function Screen() {
          let u = '/api/p24a-load-real'
          const reset = () => { u = '' }
          const load = () => fetch(u, { method: 'POST' })
          return (
            <div>
              <button onClick={reset}>Reset</button>
              <button onClick={load}>Load</button>
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [("POST", "/api/p24a-load-real")],
        )

    def test_r10_p0_hoist_mode_no_crash_static_block_and_use_memo(self):
        source = """
        import { useMemo } from 'react'
        class Boot {
          static {
            const init = () => fetch('/api/r10-static-init', { method: 'POST' })
            init()
          }
        }
        void Boot
        const cfg = {
          act: useMemo(() => {
            const m = 'PUT'
            return (u: string) => fetch(u, { method: m })
          }, []),
        }
        export function ParamUseMemo({
          act = useMemo(() => {
            const m = 'PATCH'
            return (u: string) => fetch(u, { method: m })
          }, []),
        }: { act?: (u: string) => void }) {
          return <button onClick={() => act('/api/r10-param-usememo')}>Patch</button>
        }
        export function BodyUseMemo(
          props?: { send?: typeof fetch; act?: (u: string) => void },
        ) {
          const defaultAct = useMemo(() => {
            const m = 'DELETE'
            return (u: string) => fetch(u, { method: m })
          }, [])
          const { send = fetch, act = defaultAct } = props ?? {}
          return (
            <div>
              <button onClick={() => send('/api/r10-body-sibling', { method: 'POST' })}>S</button>
              <button onClick={() => act('/api/r10-body-usememo')}>Del</button>
            </div>
          )
        }
        export function Screen() {
          cfg.act('/api/r10-top-usememo')
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/r10-static-init"),
                ("PATCH", "/api/r10-param-usememo"),
                ("POST", "/api/r10-body-sibling"),
                ("DELETE", "/api/r10-body-usememo"),
                ("PUT", "/api/r10-top-usememo"),
            ],
        )

    def test_r10_p1_1_deferred_closure_preserves_own_locals_and_merges_outer_writes(self):
        source = """
        import { useEffect } from 'react'
        function post(u: string) {
          return fetch(u, { method: 'POST' })
        }
        let modM = 'POST'
        function modRun(u: string) {
          return fetch(u, { method: modM })
        }
        function CardIfMethod({ act }: { act: (u: string) => void }) {
          return <button onClick={() => act('/api/r10-local-if')}>If</button>
        }
        function CardLocalReassign({ act }: { act: (u: string) => void }) {
          return <button onClick={() => act('/api/r10-local-reassign')}>Re</button>
        }
        function CardBlockReassign({ act }: { act: (u: string) => void }) {
          return <button onClick={() => act('/api/r10-block-reassign')}>Blk</button>
        }
        function CardMod({ act }: { act: (u: string) => void }) {
          return <button onClick={() => act('/api/r10-mod-card')}>Mod</button>
        }
        export function ScreenLocalIf({ d }: { d: boolean }) {
          let method = 'GET'
          if (d) method = 'DELETE'
          const act = (u: string) => fetch(u, { method })
          return <CardIfMethod act={act} />
        }
        export function ScreenLocalReassign() {
          let act: (u: string) => void = () => {}
          act = post
          const wrapper = (u: string) => act(u)
          return <CardLocalReassign act={wrapper} />
        }
        export function ScreenBlockReassign() {
          let wrapper: (u: string) => void = () => {}
          {
            let m = 'GET'
            m = 'PUT'
            wrapper = (u: string) => fetch(u, { method: m })
          }
          return <CardBlockReassign act={wrapper} />
        }
        export function ScreenUseEffect() {
          let url = ''
          useEffect(() => {
            url = '/api/r10-from-effect'
          }, [])
          return <button onClick={() => fetch(url, { method: 'POST' })}>Eff</button>
        }
        export function ScreenSiblingHandlers() {
          let u = '/api/r10-initial'
          const reset = () => { u = '' }
          const pick = () => { u = '/api/r10-picked' }
          const send = () => fetch(u, { method: 'PATCH' })
          return (
            <div>
              <button onClick={reset}>R</button>
              <button onClick={pick}>P</button>
              <button onClick={send}>S</button>
            </div>
          )
        }
        export function ScreenModMutate() {
          modM = 'DELETE'
          return <CardMod act={modRun} />
        }
        """
        calls = case.screen_calls(source)
        self.assertIn(("GET", "/api/r10-local-if"), calls)
        self.assertIn(("DELETE", "/api/r10-local-if"), calls)
        self.assertIn(("POST", "/api/r10-local-reassign"), calls)
        self.assertIn(("PUT", "/api/r10-block-reassign"), calls)
        self.assertNotIn(("GET", "/api/r10-block-reassign"), calls)
        self.assertIn(("POST", "/api/r10-from-effect"), calls)
        self.assertIn(("PATCH", "/api/r10-initial"), calls)
        self.assertIn(("PATCH", "/api/r10-picked"), calls)
        self.assertIn(("DELETE", "/api/r10-mod-card"), calls)

    def test_r10_p1_2_rebind_eval_default_child_scope_use_memo_sees_below(self):
        source = """
        import { useMemo } from 'react'
        function put(u: string) {
          return fetch(u, { method: 'PUT' })
        }
        export function ExportedUseMemoBelow(
          props?: { send?: typeof fetch; act?: (u: string) => void },
        ) {
          const defaultAct = useMemo(() => (u: string) => run(u), [])
          const { send = fetch, act = defaultAct } = props ?? {}
          const run = (u: string) => fetch(u, { method: 'POST' })
          return (
            <div>
              <button onClick={() => send('/api/r10-um-exp-sib', { method: 'PATCH' })}>S</button>
              <button onClick={() => act('/api/r10-exported-usememo-default-below')}>Go</button>
            </div>
          )
        }
        function CalledUseMemoBelow(
          props: { other: (u: string) => void; act?: (u: string) => void },
        ) {
          const defaultAct = useMemo(() => {
            const m = 'DELETE'
            const inner = (u: string) => runNested(u, m)
            return (u: string) => inner(u)
          }, [])
          const { other, act = defaultAct } = props ?? {}
          const runNested = (u: string, method: string) => fetch(u, { method })
          return (
            <div>
              <button onClick={() => other('/api/r10-um-called-other')}>O</button>
              <button onClick={() => act('/api/r10-called-usememo-default-below')}>Del</button>
            </div>
          )
        }
        export function Screen() {
          return <CalledUseMemoBelow other={put} />
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("PATCH", "/api/r10-um-exp-sib"),
                ("POST", "/api/r10-exported-usememo-default-below"),
                ("PUT", "/api/r10-um-called-other"),
                ("DELETE", "/api/r10-called-usememo-default-below"),
            ],
        )

    def test_r11_p1_eval_prop_default_preserves_own_use_memo_local_lets(self):
        source = """
        import { useMemo } from 'react'
        let outerPreserved = '/api/r11-outer-preserved'
        export function ParamUseMemoSendReassign({
          act = useMemo(() => {
            let send: (u: string) => void = () => {}
            send = (u: string) => fetch(u, { method: 'POST' })
            outerPreserved = ''
            return (u: string) => send(u)
          }, []),
        }: { act?: (u: string) => void }) {
          return <button onClick={() => act('/api/r11-usememo-send-reassign')}>Go</button>
        }
        export function ParamUseMemoMethodReassign({
          act = useMemo(() => {
            let m = 'GET'
            m = 'POST'
            return (u: string) => fetch(u, { method: m })
          }, []),
        }: { act?: (u: string) => void }) {
          return <button onClick={() => act('/api/r11-usememo-method-reassign')}>Go</button>
        }
        export function BodyUseMemoTryFinallyFor(
          props?: { send?: typeof fetch; act?: (u: string) => void },
        ) {
          const defaultAct = useMemo(() => {
            let m = 'GET'
            try {
              for (const _ of ['a']) {
                m = 'PUT'
              }
            } finally {
              m = 'DELETE'
            }
            return (u: string) => fetch(u, { method: m })
          }, [])
          const { send = fetch, act = defaultAct } = props ?? {}
          return (
            <div>
              <button onClick={() => send('/api/r11-sibling', { method: 'PATCH' })}>S</button>
              <button onClick={() => act('/api/r11-usememo-try-finally-for')}>Del</button>
            </div>
          )
        }
        export function CheckOuter() {
          fetch(outerPreserved, { method: 'PUT' })
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("PUT", "/api/r11-outer-preserved"),
                ("POST", "/api/r11-usememo-send-reassign"),
                ("POST", "/api/r11-usememo-method-reassign"),
                ("PATCH", "/api/r11-sibling"),
                ("DELETE", "/api/r11-usememo-try-finally-for"),
            ],
        )

    def test_r12_p0_options_object_helpers_post_action_and_opts_prop(self):
        source = """
        async function postAction({
          url,
          payload,
          fallback,
          answer,
          onStatus,
        }: {
          url: string
          payload?: Record<string, unknown>
          fallback: string
          answer: (s: string) => void
          onStatus?: (n: number) => void
        }) {
          const raw = await fetch(url, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: payload ? JSON.stringify(payload) : undefined,
          })
          void fallback
          void answer
          if (onStatus) onStatus(raw.status)
        }
        async function sendReq(opts: { url: string; method?: string; init?: RequestInit }) {
          return fetch(opts.url, opts.init ?? { method: opts.method ?? 'POST' })
        }
        async function sendHref(opts: { href: string }) {
          return fetch(opts.href, { method: 'PATCH' })
        }
        async function wrapPost(opts: { url: string; fallback: string; answer: (s: string) => void }) {
          return postAction(opts)
        }
        function formatMeta({ url }: { url: string }) {
          return `URL: ${url}`
        }
        function logEntry(opts: { url: string }) {
          console.log(opts.url)
        }
        function DisplayOnly({ url }: { url: string }) {
          return <code>{url}</code>
        }
        export function Screen({ id, reason }: { id: string; reason: string }) {
          const setMsg = (s: string) => { void s }
          postAction({
            url: `/api/console/notices/${id}/withdraw`,
            payload: { reason },
            fallback: 'Failed',
            answer: setMsg,
          })
          wrapPost({
            url: `/api/console/notices/${id}/extend`,
            fallback: 'Failed',
            answer: setMsg,
          })
          sendReq({ url: '/api/opts/delete', method: 'DELETE' })
          sendReq({ url: '/api/opts/put-init', init: { method: 'PUT' } })
          sendReq({ url: '/api/opts/default-post' })
          sendHref({ href: '/api/opts/href-patch' })
          formatMeta({ url: '/api/not-fetched' })
          logEntry({ url: '/api/display-only' })
          return <DisplayOnly url="/api/fake/leak" />
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/console/notices/{}/withdraw"),
                ("POST", "/api/console/notices/{}/extend"),
                ("DELETE", "/api/opts/delete"),
                ("PUT", "/api/opts/put-init"),
                ("POST", "/api/opts/default-post"),
                ("PATCH", "/api/opts/href-patch"),
            ],
        )

    def test_r12_p1_deep_closure_chain_and_recursive_tree_no_truncation_collision(self):
        source = """
        function post(u: string) {
          return fetch(u, { method: 'POST' })
        }
        function copyOnly(u: string) {
          return navigator.clipboard.writeText(u)
        }
        function dispatch(url: string, runner: (u: string) => void) {
          return runner(url)
        }
        function buildAndCall(url: string, baseAct: (u: string) => void) {
          let f0: any, f1: any, f2: any, f3: any, f4: any, f5: any, f6: any
          { const a = baseAct; f0 = (u: string) => a(u) }
          { const a = f0; f1 = (u: string) => a(u) }
          { const a = f1; f2 = (u: string) => a(u) }
          { const a = f2; f3 = (u: string) => a(u) }
          { const a = f3; f4 = (u: string) => a(u) }
          { const a = f4; f5 = (u: string) => a(u) }
          { const a = f5; f6 = (u: string) => a(u) }
          baseAct = null as any
          f0 = null; f1 = null; f2 = null; f3 = null; f4 = null; f5 = null
          return dispatch(url, f6)
        }
        function recRun(url: string, cb: (u: string) => void, n: number): unknown {
          if (n <= 0) return cb(url)
          return recRun(url, (u: string) => cb(u), n - 1)
        }
        function deepObjRun(
          url: string,
          box: { a: { b: { c: { d: { act: (u: string) => void } } } } },
        ) {
          return box.a.b.c.d.act(url)
        }
        function deepObjCall(url: string, act: (u: string) => void) {
          const box = { a: { b: { c: { d: { act } } } } }
          return deepObjRun(url, box)
        }
        function TreeNode({
          url,
          act,
          depth,
        }: { url: string; act: (u: string) => void; depth: number }) {
          if (depth <= 0) return <button onClick={() => act(url)}>Go</button>
          return <TreeNode url={url} act={(u: string) => act(u)} depth={depth - 1} />
        }
        export function Screen() {
          buildAndCall('/api/r12-deep7-post-real', post)
          buildAndCall('/api/r12-deep7-copy-ignored', copyOnly)
          recRun('/api/r12-rec-post-real', post, 10)
          recRun('/api/r12-rec-copy-ignored', copyOnly, 10)
          recRunHoisted('/api/r12-rechoist-post-real', post, 10)
          recRunHoisted('/api/r12-rechoist-copy-ignored', copyOnly, 10)
          deepObjCall('/api/r12-deepobj-post-real', post)
          deepObjCall('/api/r12-deepobj-copy-ignored', copyOnly)
          return (
            <div>
              <TreeNode url="/api/r12-tree-post-real" act={post} depth={10} />
              <TreeNode url="/api/r12-tree-copy-ignored" act={copyOnly} depth={10} />
            </div>
          )
        }
        function recRunHoisted(url: string, cb: (u: string) => void, n: number): unknown {
          if (n <= 0) return cb(url)
          return recRunHoisted(url, (u: string) => cb(u), n - 1)
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/r12-deep7-post-real"),
                ("POST", "/api/r12-rec-post-real"),
                ("POST", "/api/r12-rechoist-post-real"),
                ("POST", "/api/r12-deepobj-post-real"),
                ("POST", "/api/r12-tree-post-real"),
            ],
        )

    def test_r12_p1_jsx_method_and_init_props_propagated_with_default_fallback(self):
        source = """
        function ActionButton({
          url,
          method = 'POST',
        }: { url: string; method?: string }) {
          return <button onClick={() => fetch(url, { method })}>Act</button>
        }
        function InitButton({
          url,
          init,
        }: { url: string; init?: RequestInit }) {
          return <button onClick={() => fetch(url, init)}>Init</button>
        }
        function ConfirmButton({
          url,
          label,
        }: { url: string; label: string }) {
          return <button onClick={() => fetch(url, { method: 'POST' })}>{label}</button>
        }
        export function Screen({ cond }: { cond: boolean }) {
          return (
            <div>
              <ActionButton url="/api/items/delete" method="DELETE" />
              <ActionButton url="/api/items/default-post" />
              <ActionButton url="/api/items/cond-method" method={cond ? 'PATCH' : undefined} />
              <InitButton url="/api/items/put-init" init={{ method: 'PUT' }} />
              <InitButton url="/api/items/cond-init" init={cond ? { method: 'DELETE' } : undefined} />
              <ConfirmButton url="/api/items/label-test" label="DELETE" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("DELETE", "/api/items/delete"),
                ("POST", "/api/items/default-post"),
                ("PATCH", "/api/items/cond-method"),
                ("POST", "/api/items/cond-method"),
                ("PUT", "/api/items/put-init"),
                ("DELETE", "/api/items/cond-init"),
                ("GET", "/api/items/cond-init"),
                ("POST", "/api/items/label-test"),
            ],
        )

    def test_r12_p1_summary_effect_arm_fire_and_early_return_outer_let_writes(self):
        source = """
        import { useEffect } from 'react'
        function EffectPost({ url }: { url: string }) {
          let u = ''
          useEffect(() => {
            u = url
          }, [url])
          return <button onClick={() => fetch(u, { method: 'POST' })}>Go</button>
        }
        function ArmFire({ url }: { url: string }) {
          let activeUrl = ''
          const arm = () => { activeUrl = url }
          const fire = () => fetch(activeUrl, { method: 'PUT' })
          return (
            <div>
              <button onClick={arm}>Arm</button>
              <button onClick={fire}>Fire</button>
            </div>
          )
        }
        export function Screen({ isAdmin }: { isAdmin: boolean }) {
          let effUrl = ''
          useEffect(() => {
            if (isAdmin) {
              effUrl = '/api/effect-admin'
              return
            }
            effUrl = '/api/effect-user'
          }, [isAdmin])
          let clickUrl = ''
          const pick = () => {
            if (isAdmin) {
              clickUrl = '/api/click-temp-overwritten-ignored'
              clickUrl = '/api/click-admin'
              return
            }
            clickUrl = '/api/click-user'
          }
          let syncUrl = '/api/sync-init'
          const overwriteSync = () => {
            syncUrl = '/api/sync-overwritten-ignored'
            syncUrl = '/api/sync-final'
          }
          let finUrl = ''
          const tryReturnFinally = () => {
            try {
              finUrl = '/api/try-overwritten-ignored'
              return
            } finally {
              finUrl = '/api/finally-final'
            }
          }
          return (
            <div>
              <EffectPost url="/api/r12-eff-prop" />
              <ArmFire url="/api/r12-arm-prop" />
              <button onClick={() => fetch(effUrl, { method: 'POST' })}>Eff</button>
              <button onClick={pick}>Pick</button>
              <button onClick={() => fetch(clickUrl, { method: 'PUT' })}>Click</button>
              <button onClick={overwriteSync}>Sync</button>
              <button onClick={() => fetch(syncUrl, { method: 'PATCH' })}>SendSync</button>
              <button onClick={tryReturnFinally}>Fin</button>
              <button onClick={() => fetch(finUrl, { method: 'DELETE' })}>SendFin</button>
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/effect-admin"),
                ("POST", "/api/effect-user"),
                ("PUT", "/api/click-admin"),
                ("PUT", "/api/click-user"),
                ("PATCH", "/api/sync-init"),
                ("PATCH", "/api/sync-final"),
                ("DELETE", "/api/finally-final"),
                ("POST", "/api/r12-eff-prop"),
                ("PUT", "/api/r12-arm-prop"),
            ],
        )

    def test_r12_p1_incoming_helper_props_snapshots_mutable_def_scope(self):
        source = """
        function post(u: string) {
          return fetch(u, { method: 'POST' })
        }
        function copyOnly(u: string) {
          return navigator.clipboard.writeText(u)
        }
        function CardIf({ act }: { act: (u: string) => void }) {
          return <button onClick={() => act('/api/r12-card-if')}>If</button>
        }
        function CardSwitch({ act }: { act: (u: string) => void }) {
          return <button onClick={() => act('/api/r12-card-switch')}>Sw</button>
        }
        export function ScreenIf({ cond }: { cond: boolean }) {
          let run: (u: string) => void = copyOnly
          if (cond) {
            run = post
            return <CardIf act={(u: string) => run(u)} />
          }
          run = copyOnly
          return null
        }
        export function ScreenSwitch({ mode }: { mode: string }) {
          let method = 'GET'
          switch (mode) {
            case 'a':
              method = 'POST'
              return <CardSwitch act={(u: string) => fetch(u, { method })} />
            case 'b':
              method = 'DELETE'
              return <CardSwitch act={(u: string) => fetch(u, { method })} />
            default:
              return null
          }
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/r12-card-if"),
                ("POST", "/api/r12-card-switch"),
                ("DELETE", "/api/r12-card-switch"),
            ],
        )

    def test_r13_p1_1_always_carried_incoming_props_omitted_fallback_and_no_fp(self):
        source = """
        function post(u: string) {
          return fetch(u, { method: 'POST' })
        }
        function copyOnly(u: string) {
          return navigator.clipboard.writeText(u)
        }
        function CardAct({ act }: { act?: (u: string) => void }) {
          const run = act ?? post
          return <button onClick={() => run('/api/r13-m3-mixed')}>Go</button>
        }
        function CardActOnlyCopy({ act }: { act?: (u: string) => void }) {
          const run = act ?? post
          return <button onClick={() => run('/api/r13-m3-only-copy-ignored')}>Go</button>
        }
        function CardMethod({ method }: { method?: string }) {
          return <button onClick={() => fetch('/api/r13-m2-mixed', { method: method ?? 'POST' })}>M2</button>
        }
        function CardRawMethod({ method }: { method?: string }) {
          return <button onClick={() => fetch('/api/r13-m4-mixed', { method })}>M4</button>
        }
        function CardDefaultMethod({ method = 'POST' }: { method?: string }) {
          return <button onClick={() => fetch('/api/r13-def-method', { method })}>Def</button>
        }
        export function Screen() {
          return (
            <div>
              <CardAct act={copyOnly} />
              <CardAct />
              <CardActOnlyCopy act={copyOnly} />
              <CardMethod method="DELETE" />
              <CardMethod />
              <CardRawMethod method="DELETE" />
              <CardRawMethod />
              <CardDefaultMethod method="DELETE" />
              <CardDefaultMethod />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/r13-m3-mixed"),
                ("DELETE", "/api/r13-m2-mixed"),
                ("POST", "/api/r13-m2-mixed"),
                ("DELETE", "/api/r13-m4-mixed"),
                ("GET", "/api/r13-m4-mixed"),
                ("DELETE", "/api/r13-def-method"),
                ("POST", "/api/r13-def-method"),
            ],
        )

    def test_r13_p1_2_or_does_not_short_circuit_pure_placeholder_template(self):
        source = """
        export function Screen({
          maybeId,
          customMethod,
          id,
        }: { maybeId: string; customMethod: string; id: string }) {
          const url = `${maybeId}` || '/api/r13-tpl-or-fallback'
          const method = `${customMethod}` || 'PUT'
          const nonEmpty = `/api/r13-nonempty/${id}` || '/api/r13-dead-fallback-ignored'
          return (
            <div>
              <button onClick={() => fetch(url, { method })}>A</button>
              <button onClick={() => fetch(nonEmpty)}>B</button>
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("PUT", "/api/r13-tpl-or-fallback"),
                ("GET", "/api/r13-nonempty/{}"),
            ],
        )

    def test_r13_p1_3_object_literal_spread_propagates_rest_passed_props(self):
        source = """
        function post(u: string) {
          return fetch(u, { method: 'POST' })
        }
        function noop() {}
        function postAction({ url, act = post }: { url: string; act?: (u: string) => void }) {
          return act(url)
        }
        function forward(props: { url: string; act?: () => void }) {
          const { url, ...rest } = props
          return postAction({ url, ...rest })
        }
        function Inner({ url, act = post }: { url: string; act?: (u: string) => void }) {
          return <button onClick={() => act(url)}>In</button>
        }
        function ForwardJsx(props: { url: string; act?: () => void }) {
          const { url, ...rest } = props
          const merged = { url, ...rest }
          return <Inner {...merged} />
        }
        export function Screen() {
          forward({ url: '/api/r13-o4-fp-ignored', act: noop })
          forward({ url: '/api/r13-o4-real' })
          return (
            <div>
              <ForwardJsx url="/api/r13-o4b-fp-ignored" act={noop} />
              <ForwardJsx url="/api/r13-o4b-real" />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/r13-o4-real"),
                ("POST", "/api/r13-o4b-real"),
            ],
        )

    def test_r13_p1_4_trunc_memo_distinct_tkey_depth18_binary_dag_and_stable_val_key(self):
        source = """
        function post(u: string) {
          return fetch(u, { method: 'POST' })
        }
        function copyOnly(u: string) {
          return navigator.clipboard.writeText(u)
        }
        type DeepBox = { a: { b: { c: { d: { act: (u: string) => void } } } } }
        function recObjRun(url: string, box: DeepBox, step: number, nextBox: DeepBox): unknown {
          if (step > 0) return box.a.b.c.d.act(url)
          box.a.b.c.d.act(url)
          return recObjRun(url, nextBox, step + 1, nextBox)
        }
        function DeepCard({ act }: { act: (u: string) => void }) {
          return <button onClick={() => act('/api/r13-t5-depth6-real')}>Go</button>
        }
        export function Screen() {
          const boxCopy: DeepBox = { a: { b: { c: { d: { act: copyOnly } } } } }
          const boxPost: DeepBox = { a: { b: { c: { d: { act: post } } } } }
          const boxCopy2: DeepBox = { a: { b: { c: { d: { act: copyOnly } } } } }
          recObjRun('/api/r13-t3-real', boxCopy, 0, boxPost)
          recObjRun('/api/r13-t3-copy-ignored', boxCopy, 0, boxCopy2)

          let mutMethod = 'POST'
          let g0: any, g1: any, g2: any, g3: any, g4: any, g5: any
          { const fn = (u: string) => fetch(u, { method: mutMethod }); g0 = (u: string) => fn(u) }
          { const fn = g0; g1 = (u: string) => fn(u) }
          { const fn = g1; g2 = (u: string) => fn(u) }
          { const fn = g2; g3 = (u: string) => fn(u) }
          { const fn = g3; g4 = (u: string) => fn(u) }
          { const fn = g4; g5 = (u: string) => fn(u) }
          g5('/api/r13-mut-post')
          mutMethod = 'DELETE'
          g5('/api/r13-mut-del')

          let base: any = copyOnly
          for (let i = 0; i < 2; i++) {
            let f0: any, f1: any, f2: any, f3: any, f4: any, f5: any, f6: any
            { const a = base; f0 = (u: string) => a(u) }
            { const a = f0; f1 = (u: string) => a(u) }
            { const a = f1; f2 = (u: string) => a(u) }
            { const a = f2; f3 = (u: string) => a(u) }
            { const a = f3; f4 = (u: string) => a(u) }
            { const a = f4; f5 = (u: string) => a(u) }
            { const a = f5; f6 = (u: string) => a(u) }
            f0 = null; f1 = null; f2 = null; f3 = null; f4 = null; f5 = null
            base = null
            void (<DeepCard act={f6} />)
            base = post
          }

          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("POST", "/api/r13-t5-depth6-real"),
                ("POST", "/api/r13-t3-real"),
                ("POST", "/api/r13-mut-post"),
                ("DELETE", "/api/r13-mut-del"),
            ],
        )

        # Depth-18 binary calling DAG: each function body is walked once in a round, not once for each of its 2^18
        # call paths (was ~9.7s without truncMemo). Measured: 1,767 bodies and 70,902 names; without the memo
        # 3,931,797 bodies, without the signature cache 2,053,464 names.
        dag_lines = [
            "async function post(u: string) { return fetch(u, { method: 'POST' }) }",
            "export function BinDag18() {",
        ]
        for lvl in range(18):
            dag_lines.append(f"  let f_{lvl}_0: any, f_{lvl}_1: any")
            if lvl == 0:
                dag_lines.append("  { const v = post; f_0_0 = (u: string) => v(u) }")
                dag_lines.append("  { const v = post; f_0_1 = (u: string) => v(u) }")
            else:
                dag_lines.append(
                    f"  {{ const a = f_{lvl - 1}_0; const b = f_{lvl - 1}_1; "
                    f"f_{lvl}_0 = (u: string) => {{ a(u); b(u) }} }}"
                )
                dag_lines.append(
                    f"  {{ const a = f_{lvl - 1}_0; const b = f_{lvl - 1}_1; "
                    f"f_{lvl}_1 = (u: string) => {{ a(u); b(u) }} }}"
                )
        dag_lines.append(
            "  return <button onClick={() => f_17_0('/api/r13-bin-dag-18')}>Go</button>"
        )
        dag_lines.append("}")
        dag_src = "\n".join(dag_lines)
        # The worker starts and compiles the parser on its first screen: that is not the time of this one.
        case.screen_calls("fetch('/api/prime')")
        # Over the limit it is measured again: the worker's CPU time can hold time that a host took from this machine.
        (dag_calls, _), seconds = work_count.least_cpu(
            lambda: case.screen_calls_work(dag_src, bodies=5_000, signed=200_000), 1.5,
            seconds_of=lambda screened: screened[1]["cpu_seconds"])
        self.assertEqual(dag_calls, [("POST", "/api/r13-bin-dag-18")])
        self.assertLess(seconds, 1.5)

    def test_r13_p2_1_nested_http_method_arbitrary_prop_name(self):
        source = """
        async function postAction({
          target: { url, verb },
        }: { target: { url: string; verb?: string } }) {
          return fetch(url, { method: verb })
        }
        async function postHardcoded({
          target: { url, label },
        }: { target: { url: string; label?: string } }) {
          void label
          return fetch(url, { method: 'POST' })
        }
        export function Screen() {
          postAction({ target: { url: '/api/nested-verb-delete', verb: 'DELETE' } })
          postHardcoded({ target: { url: '/api/nested-label-post', label: 'DELETE' } })
          return null
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("DELETE", "/api/nested-verb-delete"),
                ("POST", "/api/nested-label-post"),
            ],
        )

    def test_r14_p1_1_top_level_branch_var_decl_bumps_mut_epoch(self):
        source = """
        declare const cond: boolean
        if (cond) {
          var leakThen = '/api/r14-then-only-ignored'
        } else {
          fetch(leakThen, { method: 'POST' })
        }
        if (cond) {
          var leakThrow = '/api/r14-throw-only-ignored'
          throw new Error('boom')
        }
        fetch(leakThrow, { method: 'PUT' })

        let g0: any, g1: any, g2: any, g3: any, g4: any, g5: any
        { const fn = (u: string) => fetch(u, { method: dynRootM }); g0 = (u: string) => fn(u) }
        { const fn = g0; g1 = (u: string) => fn(u) }
        { const fn = g1; g2 = (u: string) => fn(u) }
        { const fn = g2; g3 = (u: string) => fn(u) }
        { const fn = g3; g4 = (u: string) => fn(u) }
        { const fn = g4; g5 = (u: string) => fn(u) }
        g5('/api/r14-before-var')
        if (cond) {
          var dynRootM = 'DELETE'
          g5('/api/r14-inside-var-if')
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("GET", "/api/r14-before-var"),
                ("DELETE", "/api/r14-inside-var-if"),
            ],
        )

    def test_r14_p2_1_nested_obj_prop_missing_key_preserves_undef_fallback(self):
        source = """
        function copyOnly(u: string) {
          return navigator.clipboard.writeText(u)
        }
        function CardMixed({ cfg }: { cfg: { method?: string } }) {
          return (
            <button onClick={() => fetch('/api/r14-nested-mixed', { method: cfg.method ?? 'POST' })}>
              Mixed
            </button>
          )
        }
        function CardActMixed({ cfg }: { cfg: { method?: string; act?: (u: string) => void } }) {
          return (
            <button onClick={() => fetch('/api/r14-nested-act-mixed', { method: cfg.method ?? 'PUT' })}>
              ActMixed
            </button>
          )
        }
        function CardSingle({ cfg }: { cfg: { method?: string } }) {
          return (
            <button onClick={() => fetch('/api/r14-nested-single', { method: cfg.method ?? 'POST' })}>
              Single
            </button>
          )
        }
        export function Screen({ cond }: { cond: boolean }) {
          const localCfg = cond ? { method: 'PATCH' } : {}
          fetch('/api/r14-local-cfg', { method: localCfg.method ?? 'POST' })
          return (
            <div>
              <CardMixed cfg={{ method: 'DELETE' }} />
              <CardMixed cfg={{}} />
              <CardActMixed cfg={{ method: 'DELETE' }} />
              <CardActMixed cfg={{ act: copyOnly }} />
              <CardSingle cfg={{ method: 'DELETE' }} />
            </div>
          )
        }
        """
        self.assertEqual(
            case.screen_calls(source),
            [
                ("DELETE", "/api/r14-nested-mixed"),
                ("POST", "/api/r14-nested-mixed"),
                ("DELETE", "/api/r14-nested-act-mixed"),
                ("PUT", "/api/r14-nested-act-mixed"),
                ("DELETE", "/api/r14-nested-single"),
                ("PATCH", "/api/r14-local-cfg"),
                ("POST", "/api/r14-local-cfg"),
            ],
        )

    def test_ts_worker_argv_stays_under_linux_max_arg_strlen_and_cleans_tempfile(self):
        """Linux MAX_ARG_STRLEN is 128 KiB per single argv element; passing
        `_SCREEN_CALLS_JS` (~150 KiB) via `node -e` fails with E2BIG on Linux
        CI even when macOS passes. Keep every Popen argv item well below 64 KiB
        and remove the temporary script on close()."""
        import os
        import subprocess
        from unittest import mock

        seen_argvs: list[list[str]] = []
        real_popen = subprocess.Popen

        def spy_popen(args, *pargs, **kwargs):
            seen_argvs.append([str(a) for a in args])
            return real_popen(args, *pargs, **kwargs)

        worker = case._TsWorker()
        try:
            with mock.patch.object(case.subprocess, "Popen", side_effect=spy_popen):
                out = worker.analyze(
                    "export function S() { fetch('/api/linux-e2big-check'); return <div /> }"
                )
            self.assertEqual(out, [("GET", "/api/linux-e2big-check")])
            self.assertEqual(len(seen_argvs), 1)
            argv = seen_argvs[0]
            max_bytes = max(len(a.encode("utf-8")) for a in argv)
            self.assertLessEqual(
                max_bytes,
                65_536,
                f"Popen argv element is {max_bytes} bytes (> 64 KiB; exceeds Linux MAX_ARG_STRLEN 128 KiB)",
            )
            script_path = getattr(worker, "_script_path", None)
            self.assertIsNotNone(script_path)
            self.assertTrue(os.path.exists(script_path))
        finally:
            worker.close()
        self.assertFalse(os.path.exists(script_path))


if __name__ == "__main__":
    unittest.main()
