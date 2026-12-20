"""Zero-database witnesses for the completion walk's #812 step 0s guard
(`walk_case.screen_calls` per-component `url`-prop binding).
"""
import pathlib
import unittest
from unittest import mock

from packages.spine.api.app import app as spine_app
from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_attack_case as attack
from packages.spine.tests import walk_case as case

#: Exact baseline `screen_calls` output on `web/src/` at base `62d28ad0`
#: (every non-test, non-fixture `.ts` / `.tsx` file).
BASELINE_WEB_SRC_CALLS = {
    "web/src/EmergencyHelp.tsx": [],
    "web/src/ReportPage.tsx": [
        ("GET", "/api/intake/safety-posture"),
        ("POST", "/api/reports"),
        ("POST", "/api/reports"),
        ("GET", "/r/{}"),
        ("POST", "/api/reports/{}/deflection-rendered"),
    ],
    "web/src/SafetyLine.tsx": [],
    "web/src/a11y.browser.scan.ts": [],
    "web/src/a11y.fixtures.ts": [],
    "web/src/console/Appeals.tsx": [
        ("POST", "/api/console/appeals/{}/answer"),
        ("POST", "/api/console/appeals/{}/take-over"),
        ("GET", "/api/console/appeals"),
    ],
    "web/src/console/CaseRoom.tsx": [
        ("POST", "/api/console/notices/{}/approve"),
        ("POST", "/api/console/notices/{}/reject"),
        ("GET", "/api/console/cards/{}/notices"),
    ],
    "web/src/console/ConsoleShell.tsx": [
        ("GET", "/api/console/session/whoami"),
        ("GET", "/api/console/session/whoami"),
        ("POST", "/api/console/session/login"),
        ("GET", "/api/console/beat-alarm"),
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
        ("POST", "/api/console/record-requests/{}/answer"),
        ("POST", "/api/console/record-requests/{}/pass"),
        ("POST", "/api/console/record-requests/floods/{}/end"),
        ("GET", "/api/console/record-requests"),
    ],
    "web/src/console/SeriousEvent.tsx": [
        ("GET", "/api/console/send-posture/serious-event"),
    ],
    "web/src/console/Storm.tsx": [
        ("GET", "/api/console/queue"),
    ],
    "web/src/console/lexicon.ts": [],
    "web/src/console/reason.ts": [],
    "web/src/console/session.ts": [],
    "web/src/console/visibleText.ts": [],
    "web/src/inputSafety.ts": [],
    "web/src/main.tsx": [],
    "web/src/router.tsx": [],
}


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

    def test_exact_parity_on_all_real_web_src_files_and_step_0s(self):
        src = case.REPO / "web" / "src"
        actual = {}
        for path in sorted(src.rglob("*.ts*")):
            if ".test." not in path.name and ".fixture." not in path.name:
                rel = str(path.relative_to(case.REPO))
                actual[rel] = case.screen_calls(
                    path.read_text(encoding="utf-8"))
        self.assertEqual(actual, BASELINE_WEB_SRC_CALLS)
        # Unmodified step 0s must pass against the real FastAPI app.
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
                ("POST", "/api/fetch-const-url-real"),
                ("POST", "/api/for-then-fetch-real"),
                ("POST", "/api/generic-jsx-real"),
                ("POST", "/api/ternary-a"),
                ("POST", "/api/ternary-b"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
