"""Zero-DB soundness witnesses for step 0s (`walk_case.screen_calls`, #812).

Proves BOTH directions of the fail-closed TypeScript-AST contract:
  - Direction A (no false positives): comments, display props, member calls
    (`logger.post`), unreferenced non-exported functions/classes, `void (Fn)`,
    post-`return` dead code, `if (false && flag)`, and mutated/reassigned/
    tainted bindings NEVER forge a wanted route.
  - Direction B (no false negatives): live calls to unrouted paths or wrong
    methods CANNOT be hidden behind `let`/`var` reassignment, `&&=`/`||=`/`??=`,
    `disarm()` helpers, `try/catch/finally`, 2-level closures, `useMemo`,
    array/object param binding-pattern defaults, escaped spread props
    (`const [alias] = [props]`, `new Mutator(props)`, `patch([props])`,
    `props.flip()`), hoisted `var`, duplicate `var { useConsoleRead }`,
    exported mutators, syntax errors, dynamic URLs/methods, or escaped
    callables — every one emits either the unrouted call itself or an
    `UNVERIFIABLE` sentinel that `route_of` strictly rejects.
  - Real-tree fidelity: all 19/19 `web/src/**/*.ts*` files produce zero
    `UNVERIFIABLE` sentinels, keep every expected route (including
    `GET /api/console/session/oidc/start` in `ConsoleShell.tsx`), satisfy
    step 0s against `packages.spine.api.app.app`, and catch all 4/4 active
    0s mutations from `walk_attack_case.py`.
"""
import pathlib
import unittest

from packages.spine.api.app import app as api_app
from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_attack_case as attack
from packages.spine.tests import walk_case as case

WEB_SRC = case.REPO / "web" / "src"
UNVERIFIABLE_PREFIX = "/__0s_unverifiable__/"


def _real_screen_files():
    return sorted(
        p for p in WEB_SRC.rglob("*.ts*")
        if ".test." not in p.name and ".fixture." not in p.name
    )


def _has_unverifiable(calls):
    return any(
        m == "UNVERIFIABLE" or u.startswith(UNVERIFIABLE_PREFIX)
        for m, u in calls
    )


def _fails_step_0s(calls):
    return any(case.route_of(m, u, api_app) != "routed" for m, u in calls)


class RealScreensSoundnessTest(unittest.TestCase):
    """All 19/19 real web/src files: 0 unverifiable sentinels, 0 lost routes."""

    def test_all_19_real_files_have_zero_unverifiable_and_exact_routes(self):
        files = _real_screen_files()
        self.assertEqual(len(files), 19, [str(p.relative_to(case.REPO)) for p in files])

        calls_by_rel = {}
        for path in files:
            rel = str(path.relative_to(case.REPO))
            got = case.screen_calls(
                path.read_text(encoding="utf-8"),
                is_tsx=path.suffix == ".tsx",
            )
            self.assertFalse(
                _has_unverifiable(got),
                f"{rel} emitted UNVERIFIABLE sentinel(s): {got}",
            )
            calls_by_rel[rel] = {f"{m} {u}" for m, u in got}

        # Every screen named in SCREENS calls only routes the app takes.
        named = {
            e[2] for entries in walk.SCREENS.values() for e in entries
            if e[0] == "web"
        }
        lost = sorted(
            f"{p}: {c}"
            for p in named
            for c in calls_by_rel.get(p, ())
            if case.route_of(*c.split(" ", 1), api_app) != "routed"
        )
        self.assertEqual(lost, [], f"named screen calls unrouted path(s): {lost}")

        # Every wanted route is present and routed; every `none` row has 0 callers.
        for entries in walk.SCREENS.values():
            for entry in entries:
                if entry[0] == "web":
                    _k, name, path, wanted = entry
                    self.assertIn(path, calls_by_rel, f"{name}: {path} missing")
                    for call in wanted:
                        self.assertEqual(
                            case.route_of(*call.split(" ", 1), api_app),
                            "routed",
                            f"app does not route {call}",
                        )
                        self.assertIn(call, calls_by_rel[path], f"{path} missing {call}")
                elif entry[0] == "none":
                    _k, act, call, _owner = entry
                    callers = sorted(p for p, got in calls_by_rel.items() if call in got)
                    self.assertEqual(callers, [], f"unexpected caller for {act}: {callers}")

        # Exact route expectations on key screens (including OIDC_START & RecordRequests).
        self.assertIn(
            "GET /api/console/session/oidc/start",
            calls_by_rel["web/src/console/ConsoleShell.tsx"],
        )
        self.assertEqual(
            calls_by_rel["web/src/console/ConsoleShell.tsx"],
            {
                "GET /api/console/session/whoami",
                "GET /api/console/session/oidc/start",
                "POST /api/console/session/login",
                "POST /api/console/send-posture/freeze",
                "POST /api/console/send-posture/freeze/lift",
                "GET /api/console/send-posture",
            },
        )
        self.assertEqual(
            calls_by_rel["web/src/console/Holds.tsx"],
            {
                "POST /api/console/cards/{}/contact-attempted",
                "POST /api/console/cards/{}/handoff-confirmed",
                "POST /api/console/cards/{}/audiences/{}/discharge",
                "POST /api/console/notices/{}/resolve",
                "POST /api/console/stale/{}/resolve",
                "GET /api/console/cards/{}/holds",
            },
        )
        self.assertEqual(
            calls_by_rel["web/src/console/RecordRequests.tsx"],
            {
                "GET /api/console/record-requests",
                "POST /api/console/record-requests/{}/answer",
                "POST /api/console/record-requests/{}/pass",
                "POST /api/console/record-requests/floods/{}/end",
            },
        )
        self.assertEqual(calls_by_rel["web/src/console/session.ts"], set())


class Active0sMutationsTest(unittest.TestCase):
    """All 4/4 active 0s mutations from walk_attack_case.py are caught."""

    def _run_mutation(self, mutator, rel_path):
        target = case.REPO / rel_path
        prev = walk.RUNNING.get("step")
        walk.RUNNING["step"] = "0s"
        try:
            mutated = mutator(target, encoding="utf-8")
        finally:
            walk.RUNNING["step"] = prev
        got = case.screen_calls(mutated, is_tsx=target.suffix == ".tsx")
        return {f"{m} {u}" for m, u in got}

    def test_1_holds_no_longer_calls_its_route(self):
        got = self._run_mutation(
            attack._holds_no_longer_calls_its_route,
            "web/src/console/Holds.tsx",
        )
        self.assertNotIn("POST /api/console/cards/{}/handoff-confirmed", got)
        self.assertIn("POST /api/console/cards/{}/handoff-noted", got)

    def test_2_old_route_left_in_a_comment(self):
        got = self._run_mutation(
            attack._old_route_left_in_a_comment,
            "web/src/console/Holds.tsx",
        )
        self.assertNotIn("POST /api/console/cards/{}/handoff-confirmed", got)
        self.assertIn("POST /api/console/cards/{}/handoff-noted", got)

    def test_3_approve_posts_as_put(self):
        got = self._run_mutation(
            attack._approve_posts_as_put,
            "web/src/console/CaseRoom.tsx",
        )
        self.assertNotIn("POST /api/console/notices/{}/approve", got)
        self.assertIn("PUT /api/console/notices/{}/approve", got)
        self.assertEqual(
            case.route_of("PUT", "/api/console/notices/{}/approve", api_app),
            "wrong method",
        )

    def test_4_confirm_shown_never_called_display_prop(self):
        got = self._run_mutation(
            attack._confirm_shown_never_called,
            "web/src/console/Holds.tsx",
        )
        self.assertNotIn("POST /api/console/cards/{}/handoff-confirmed", got)
        # No bogus unrouted/unverifiable call masks the missing handoff-confirmed.
        unrouted = [c for c in got if case.route_of(*c.split(" ", 1), api_app) != "routed"]
        self.assertEqual(unrouted, [], f"unexpected unrouted calls: {unrouted}")


class CleanWiringAndRejectionTest(unittest.TestCase):
    """Display-prop rejection, logger.post rejection, clean immutable wiring."""

    def test_display_prop_unresolved_and_same_file_rejected(self):
        src = """
        function Display({ url }: { url: string }) {
          return <code>{url}</code>
        }
        export function Screen({ cardId }: { cardId: string }) {
          return <>
            <CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`} />
            <Display url={`/api/console/cards/${cardId}/handoff-confirmed`} />
          </>
        }
        """
        self.assertEqual(case.screen_calls(src), [])

    def test_logger_post_not_confused_with_same_file_post_helper(self):
        src = """
        async function post(url: string) {
          await fetch(url, { method: 'POST' })
        }
        export function Screen({ logger }: { logger: { post: (u: string) => void } }) {
          logger.post('/api/console/cards/1/handoff-confirmed')
          return <button onClick={() => post('/api/reports')} />
        }
        """
        got = case.screen_calls(src)
        self.assertEqual(got, [("POST", "/api/reports")])

    def test_clean_immutable_spread_props_credited_on_fetching_component(self):
        src = """
        function Fetcher({ url }: { url: string }) {
          fetch(url, { method: 'POST' })
          return null
        }
        export function Screen() {
          const props = { url: '/api/reports' }
          return <Fetcher {...props} />
        }
        """
        self.assertEqual(case.screen_calls(src), [("POST", "/api/reports")])

    def test_is_tsx_false_accepts_ts_angle_bracket_assertion(self):
        src = """
        export function run(x: unknown) {
          const id = <string>x
          return fetch(`/api/console/cards/${id}/holds`)
        }
        """
        self.assertEqual(
            case.screen_calls(src, is_tsx=False),
            [("GET", "/api/console/cards/{}/holds")],
        )


class AdversarialFailClosedTest(unittest.TestCase):
    """Every adversarial exploit from #2416 R1/R2/R3 fails closed cleanly."""

    def assertFailsClosed(self, src, *, forbidden_credit=None, is_tsx=True):
        got = case.screen_calls(src, is_tsx=is_tsx)
        if forbidden_credit is not None:
            self.assertNotIn(
                forbidden_credit,
                got,
                f"forged valid route {forbidden_credit} in {got}",
            )
        self.assertTrue(
            _fails_step_0s(got),
            f"adversarial snippet escaped step 0s (all calls routed or empty): {got}",
        )
        return got

    def test_parse_error_fails_closed(self):
        src = "export function Broken( { fetch('/api/reports') "
        got = self.assertFailsClosed(src, forbidden_credit=("GET", "/api/reports"))
        self.assertTrue(_has_unverifiable(got), got)

    def test_conditional_hoisted_var_fn_fails_closed(self):
        # Direction B: cannot hide /does-not-exist behind conditional var fn
        src_b = """
        export function Screen({ cond }: { cond: boolean }) {
          var fn = () => fetch('/api/does-not-exist')
          if (cond) { var fn = () => {} }
          fn()
        }
        """
        self.assertFailsClosed(src_b)

        # Direction A: cannot forge a valid route via redeclared var fn
        src_a = """
        export function Screen({ cond }: { cond: boolean }) {
          var fn = () => fetch('/api/reports', { method: 'POST' })
          if (cond) { var fn = () => {} }
          fn()
        }
        """
        self.assertFailsClosed(src_a, forbidden_credit=("POST", "/api/reports"))

    def test_disarm_early_return_shadowed_and_reassigned_fail_closed(self):
        cases = [
            # disarm with early return mutating URL
            """
            export function Screen({ cond }: { cond: boolean }) {
              let u = '/api/does-not-exist'
              function disarm() {
                if (cond) return
                u = '/api/reports'
              }
              disarm()
              fetch(u, { method: 'POST' })
            }
            """,
            # disarm mutating callable
            """
            export function Screen({ cond }: { cond: boolean }) {
              let send: any = fetch
              function disarm() {
                if (cond) return
                send = () => {}
              }
              disarm()
              send('/api/does-not-exist')
            }
            """,
            # shadowed disarm
            """
            export function Screen() {
              let u = '/api/does-not-exist'
              function disarm() { u = '/api/reports' }
              {
                const disarm = () => {}
                disarm()
              }
              fetch(u, { method: 'POST' })
            }
            """,
            # reassigned disarm
            """
            export function Screen({ cond }: { cond: boolean }) {
              let u = '/api/does-not-exist'
              let disarm = () => { u = '/api/reports' }
              if (cond) disarm = () => {}
              disarm()
              fetch(u, { method: 'POST' })
            }
            """,
        ]
        for idx, src in enumerate(cases):
            with self.subTest(case=idx):
                got = self.assertFailsClosed(
                    src, forbidden_credit=("POST", "/api/reports"),
                )
                if idx == 2:
                    # Outer disarm() was shadowed and never called, so the exact live bad call is emitted.
                    self.assertIn(("POST", "/api/does-not-exist"), got)
                else:
                    self.assertTrue(_has_unverifiable(got), got)

    def test_try_catch_finally_2_level_closures_useMemo_and_array_param_defaults(self):
        # try/catch/finally
        src_try = """
        export function Screen() {
          try {
            return null
          } catch {
            fetch('/api/does-not-exist-catch')
          } finally {
            fetch('/api/does-not-exist-finally')
          }
        }
        """
        got = self.assertFailsClosed(src_try)
        self.assertIn(("GET", "/api/does-not-exist-catch"), got)
        self.assertIn(("GET", "/api/does-not-exist-finally"), got)

        # 2-level closure mutating url
        src_closure = """
        export function Screen() {
          let u = '/api/does-not-exist'
          const outer = () => () => { u = '/api/reports' }
          outer()()
          fetch(u, { method: 'POST' })
        }
        """
        got = self.assertFailsClosed(src_closure, forbidden_credit=("POST", "/api/reports"))
        self.assertTrue(_has_unverifiable(got), got)

        # useMemo hiding live fetch
        src_memo = """
        import { useMemo } from 'react'
        export function Screen() {
          useMemo(() => { fetch('/api/does-not-exist') }, [])
          return null
        }
        """
        got = self.assertFailsClosed(src_memo)
        self.assertIn(("GET", "/api/does-not-exist"), got)

        # Array destructuring parameter default
        src_arr_default = """
        export function Screen([x = fetch('/api/does-not-exist')]: any[] = []) {
          return x
        }
        """
        got = self.assertFailsClosed(src_arr_default)
        self.assertIn(("GET", "/api/does-not-exist"), got)

    def test_spread_props_escape_attacks_fail_closed(self):
        escapes = [
            ("array_alias", "const [alias] = [props]; alias.url = '/api/does-not-exist'"),
            ("new_mutator", "new Mutator(props)"),
            ("patch_array", "patch([props])"),
            ("method_flip", "props.flip()"),
            ("object_assign", "Object.assign(props, { url: '/api/does-not-exist' })"),
            ("object_wrap", "const box = { p: props }; mutate(box)"),
            ("direct_alias", "const a = props; a.url = '/api/does-not-exist'"),
            ("prop_write", "props.url = '/api/does-not-exist'"),
        ]
        for name, stmt in escapes:
            src = f"""
            function ReleaseAct({{ url }}: {{ url: string }}) {{
              fetch(url, {{ method: 'POST' }})
              return null
            }}
            export function Screen() {{
              const props = {{ url: '/api/reports' }}
              {stmt}
              return <ReleaseAct {{...props}} />
            }}
            """
            with self.subTest(escape=name):
                got = self.assertFailsClosed(
                    src, forbidden_credit=("POST", "/api/reports"),
                )
                self.assertTrue(_has_unverifiable(got), got)

    def test_inner_block_class_unused_void_unused_and_exported_mutator(self):
        # Inner-block unreferenced class instance method is NOT credited (Direction A)
        src_unused_cls = """
        export function Screen() {
          {
            class Unused {
              run() { fetch('/api/reports', { method: 'POST' }) }
            }
          }
          return null
        }
        """
        self.assertEqual(case.screen_calls(src_unused_cls), [])

        # Inner-block class static initializer EXECUTES immediately (Direction B)
        src_static_cls = """
        export function Screen() {
          {
            class Unused {
              static x = fetch('/api/does-not-exist')
            }
          }
          return null
        }
        """
        got = self.assertFailsClosed(src_static_cls)
        self.assertIn(("GET", "/api/does-not-exist"), got)

        # void (Unused) and void Unused do NOT make Unused live
        src_void = """
        function Unused() { fetch('/api/reports', { method: 'POST' }) }
        export function Screen() {
          void (Unused)
          void Unused
          return null
        }
        """
        self.assertEqual(case.screen_calls(src_void), [])

        # export function setBadUrl() mutating module-level let url fails closed
        src_export_mut = """
        let url = '/api/reports'
        export function setBadUrl() { url = '/api/does-not-exist' }
        export function Screen() {
          fetch(url, { method: 'POST' })
        }
        """
        got = self.assertFailsClosed(src_export_mut, forbidden_credit=("POST", "/api/reports"))
        self.assertTrue(_has_unverifiable(got), got)

    def test_logical_assignment_operators_fail_closed(self):
        for op in ("&&=", "||=", "??="):
            src_callable = f"""
            export function Screen() {{
              let send: any = fetch
              send {op} (() => {{}})
              send('/api/does-not-exist')
            }}
            """
            with self.subTest(target="callable", op=op):
                got = self.assertFailsClosed(src_callable)
                self.assertTrue(_has_unverifiable(got), got)

            src_url = f"""
            export function Screen() {{
              let url = '/api/reports'
              url {op} '/api/does-not-exist'
              fetch(url, {{ method: 'POST' }})
            }}
            """
            with self.subTest(target="url", op=op):
                got = self.assertFailsClosed(
                    src_url, forbidden_credit=("POST", "/api/reports"),
                )
                self.assertTrue(_has_unverifiable(got), got)

    def test_b8_param_binding_pattern_default_caught(self):
        src_obj_default = """
        export function Screen({ x = fetch('/api/does-not-exist') }: any = {}) {
          return x
        }
        """
        got = self.assertFailsClosed(src_obj_default)
        self.assertIn(("GET", "/api/does-not-exist"), got)

        src_comp_default = """
        function Fetcher({ url = '/api/does-not-exist' }: { url?: string }) {
          fetch(url, { method: 'POST' })
          return null
        }
        export function Screen() {
          return <Fetcher />
        }
        """
        got = self.assertFailsClosed(src_comp_default)
        self.assertIn(("POST", "/api/does-not-exist"), got)

        src_direct_call = """
        function postObj({ url }: { url: string }) {
          fetch(url, { method: 'POST' })
        }
        export function Screen() {
          postObj({ url: '/api/does-not-exist' })
        }
        """
        got = self.assertFailsClosed(src_direct_call)
        self.assertIn(("POST", "/api/does-not-exist"), got)

    def test_hoist_vars_and_duplicate_var_useConsoleRead_fail_closed(self):
        src_dup = """
        import { useConsoleRead } from './session'
        export function Screen(obj: any) {
          const read = useConsoleRead()
          read('/api/console/queue')
          var { useConsoleRead } = obj
        }
        """
        got = self.assertFailsClosed(
            src_dup, forbidden_credit=("GET", "/api/console/queue"),
        )
        self.assertTrue(_has_unverifiable(got), got)

        src_hoist = """
        export function Screen(cond: boolean) {
          if (cond) {
            var target = '/api/does-not-exist'
          }
          fetch(target)
        }
        """
        got = self.assertFailsClosed(src_hoist)
        self.assertTrue(_has_unverifiable(got), got)

    def test_shadowed_fetch_dynamic_url_method_and_escaped_callable(self):
        cases = [
            (
                "shadowed_fetch",
                "export function S() { const fetch = () => {}; fetch('/api/reports', { method: 'POST' }) }",
                ("POST", "/api/reports"),
            ),
            (
                "dynamic_url",
                "export function S(u: string) { fetch(u, { method: 'POST' }) }",
                None,
            ),
            (
                "dynamic_method",
                "export function S(m: string) { fetch('/api/reports', { method: m }) }",
                ("POST", "/api/reports"),
            ),
            (
                "spread_options",
                "export function S(extra: any) { fetch('/api/reports', { method: 'POST', ...extra }) }",
                ("POST", "/api/reports"),
            ),
            (
                "escaped_map_fetch",
                "export function S() { ['/api/does-not-exist'].map(fetch) }",
                None,
            ),
            (
                "fetch_dot_call",
                "export function S() { fetch.call(null, '/api/does-not-exist') }",
                None,
            ),
            (
                "window_fetch_dot_call",
                "export function S() { window.fetch.call(null, '/api/does-not-exist') }",
                None,
            ),
            (
                "indirect_comma_fetch",
                "export function S() { (0, fetch)('/api/does-not-exist') }",
                None,
            ),
            (
                "promise_then_fetch",
                "export function S() { Promise.resolve('/api/does-not-exist').then(fetch) }",
                None,
            ),
            (
                "ternary_fetch_alias",
                "export function S(c: boolean) { const f = c ? fetch : (() => {}); f('/api/does-not-exist') }",
                None,
            ),
            (
                "eval_call",
                "export function S() { eval('fetch(\"/api/does-not-exist\")') }",
                None,
            ),
            (
                "new_function_eval",
                "export function S() { new Function('fetch(\"/api/does-not-exist\")')() }",
                None,
            ),
            (
                "dynamic_window_index",
                "export function S(k: string) { (window as any)[k]('/api/does-not-exist') }",
                None,
            ),
            (
                "aliased_useConsoleRead_hook",
                "import { useConsoleRead } from './session'\nexport function S() { const h = useConsoleRead; const r = h(); r('/api/does-not-exist') }",
                None,
            ),
            (
                "reassigned_fetching_component",
                "function Fetcher({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "function Display({ url }: { url: string }) { return <code>{url}</code> }\n"
                "export function S(c: boolean) { let Comp: any = Fetcher; if (c) Comp = Display; return <Comp url='/api/reports' /> }",
                ("POST", "/api/reports"),
            ),
            (
                "direct_call_destructured_helper_tainted",
                "function postObj({ url }: { url: string }) { fetch(url, { method: 'POST' }) }\n"
                "export function S() { const cfg = { url: '/api/reports' }; mutate(cfg); postObj(cfg) }",
                ("POST", "/api/reports"),
            ),
        ]
        for name, src, forbidden in cases:
            with self.subTest(name=name):
                got = self.assertFailsClosed(src, forbidden_credit=forbidden)
                self.assertTrue(_has_unverifiable(got), got)

    def test_post_return_dead_code_and_pure_literal_conditions(self):
        # Post-return dead code is NOT credited
        src_post_ret = """
        export function Screen() {
          return null
          fetch('/api/reports', { method: 'POST' })
        }
        """
        self.assertEqual(case.screen_calls(src_post_ret), [])

        # Hoisted function after return called before return IS caught
        src_hoisted_fn = """
        export function Screen() {
          go()
          return null
          function go() { fetch('/api/does-not-exist') }
        }
        """
        got = self.assertFailsClosed(src_hoisted_fn)
        self.assertIn(("GET", "/api/does-not-exist"), got)

        # if (false && flag) pruned; if (true) keeps only then-branch
        src_lit_cond = """
        export function Screen(flag: boolean) {
          if (false && flag) {
            fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
          }
          if (true) {
            fetch('/api/reports', { method: 'POST' })
          } else {
            fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
          }
        }
        """
        self.assertEqual(case.screen_calls(src_lit_cond), [("POST", "/api/reports")])

        # Left-hand side of `expr && false` STILL executes!
        src_lhs_exec = """
        export function Screen() {
          if (fetch('/api/does-not-exist') && false) {
            return null
          }
        }
        """
        got = self.assertFailsClosed(src_lhs_exec)
        self.assertIn(("GET", "/api/does-not-exist"), got)

    def test_worker_close_and_respawn_without_resource_warning(self):
        self.assertEqual(
            case.screen_calls("export function S() { fetch('/api/reports', { method: 'POST' }) }"),
            [("POST", "/api/reports")],
        )
        case._close_ts_worker()
        self.assertEqual(
            case.screen_calls("export function S() { fetch('/api/reports', { method: 'POST' }) }"),
            [("POST", "/api/reports")],
        )
        case._close_ts_worker()


if __name__ == "__main__":
    unittest.main()
