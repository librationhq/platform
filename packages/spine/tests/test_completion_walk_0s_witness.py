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

        # Array destructuring parameter default fails closed (no credit + UNVERIFIABLE)
        src_arr_default = """
        export function Screen([x = fetch('/api/does-not-exist')]: any[] = []) {
          return x
        }
        """
        got = self.assertFailsClosed(src_arr_default)
        self.assertTrue(_has_unverifiable(got), got)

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
        # Inner-block class fails closed under positive syntax allowlist (never credits POST /api/reports)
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
        got_unused = self.assertFailsClosed(src_unused_cls, forbidden_credit=("POST", "/api/reports"))
        self.assertTrue(_has_unverifiable(got_unused), got_unused)

        # Inner-block class static initializer fails closed under positive syntax allowlist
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
        self.assertTrue(_has_unverifiable(got), got)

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
        self.assertTrue(_has_unverifiable(got), got)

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


class AttackerRound1RegressionsTest(unittest.TestCase):
    """Regressions for all 9 blocking findings + [P2] #11 from local attacker."""

    def assertFailsClosed(self, src, *, forbidden_credit=None, require_unverifiable=False):
        got = case.screen_calls(src)
        if forbidden_credit is not None:
            self.assertNotIn(forbidden_credit, got, f"forged {forbidden_credit} in {got}")
        self.assertTrue(_fails_step_0s(got), f"escaped step 0s: {got}")
        if require_unverifiable:
            self.assertTrue(_has_unverifiable(got), f"expected UNVERIFIABLE in {got}")
        return got

    def test_p0_1_synthetic_globalThis_and_undefined_symbols(self):
        # globalThis fails closed under the strict positive ambient allowlist
        self.assertFailsClosed(
            "export function S() { globalThis.fetch('/api/does-not-exist') }",
            require_unverifiable=True,
        )

        self.assertFailsClosed(
            "export function S() { globalThis['fetch']('/api/does-not-exist') }",
            require_unverifiable=True,
        )

        self.assertFailsClosed(
            "export function S() { (globalThis as any).fetch = () => {}; fetch('/api/reports', { method: 'POST' }) }",
            require_unverifiable=True,
        )

        # `if (undefined)` is pure-literal false -> dead branch must NOT be credited
        self.assertEqual(
            case.screen_calls("export function S() { if (undefined) { fetch('/api/reports', { method: 'POST' }) } }"),
            [],
        )

    def test_p0_2_escaped_callables_useConsoleRead_namespace_propFetches_shadowed_hook(self):
        cases = [
            ("prop_assign_fetch", "export function S(box: any) { box.f = fetch; box.f('/api/does-not-exist') }"),
            ("elem_assign_fetch", "export function S(arr: any[]) { arr[0] = fetch; arr[0]('/api/does-not-exist') }"),
            (
                "obj_wrap_useConsoleRead",
                "import { useConsoleRead } from './session'\n"
                "export function S() { const { read } = { read: useConsoleRead() }; read('/api/does-not-exist') }",
            ),
            (
                "arr_wrap_useConsoleRead",
                "import { useConsoleRead } from './session'\n"
                "export function S() { const [read] = [useConsoleRead()]; read('/api/does-not-exist') }",
            ),
            (
                "ternary_useConsoleRead",
                "import { useConsoleRead } from './session'\n"
                "export function S(c: boolean) { const read = c ? useConsoleRead() : (() => {}); read('/api/does-not-exist') }",
            ),
            (
                "namespace_useConsoleRead_alias",
                "import * as sess from './session'\n"
                "export function S() { const h = sess.useConsoleRead; h()('/api/does-not-exist') }",
            ),
            (
                "createElement_fetching_component",
                "import React from 'react'\n"
                "function Fetcher({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { return React.createElement(Fetcher, { url: '/api/does-not-exist' }) }",
            ),
            (
                "forEach_propFetch_helper",
                "function postObj({ url }: { url: string }) { fetch(url, { method: 'POST' }) }\n"
                "export function S() { [{ url: '/api/does-not-exist' }].forEach(postObj) }",
            ),
            (
                "shadowed_useEffect_deps_escape",
                "function useEffect(_cb: any, deps: any[]) { deps[0]('/api/does-not-exist') }\n"
                "export function S() { useEffect(() => {}, [fetch]) }",
            ),
            (
                "shorthand_escaped_fetch_alias",
                "export function S() { const f = fetch; const o = { f }; o.f('/api/does-not-exist') }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_p0_3_matchEnclosingParam_export_helper_jsx_fetch_prop_and_chain_depth(self):
        cases = [
            ("forEach_arrow_fetch", "export function S() { ['/api/does-not-exist'].forEach(u => fetch(u)) }"),
            ("then_arrow_fetch", "export function S() { Promise.resolve('/api/does-not-exist').then(u => fetch(u)) }"),
            (
                "returned_factory",
                "function make() { return (url: string) => fetch(url) }\n"
                "export function S() { make()('/api/does-not-exist') }",
            ),
            (
                "obj_literal_method",
                "const api = { post: (url: string) => fetch(url) }\n"
                "export function S() { api.post('/api/does-not-exist') }",
            ),
            (
                "class_method_helper",
                "class Api { post(url: string) { fetch(url) } }\n"
                "export function S() { new Api().post('/api/does-not-exist') }",
            ),
            ("named_reexport_helper", "function post(url: string) { fetch(url) }; export { post }"),
            ("renamed_reexport_const_arrow", "const post = (url: string) => fetch(url); export { post as send }"),
            ("default_export_helper", "function post(url: string) { fetch(url) }; export default post"),
            (
                "jsx_helper_prop_escaped_via_props_dot_fn",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Caller(props: { fn: (u: string) => void }) { const a = [props.fn]; a[0]('/api/does-not-exist'); return null }\n"
                "export function S() { return <Caller fn={post} /> }",
            ),
            (
                "jsx_raw_fetch_prop_with_delete",
                "function Caller({ fn }: { fn: typeof fetch }) { fn('/api/reports', { method: 'DELETE' }); return null }\n"
                "export function S() { return <Caller fn={fetch} /> }",
            ),
            (
                "jsx_prop_to_external_alias",
                "import { Ext } from './ext'\n"
                "const C = Ext\n"
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "export function S() { return <C fn={post} /> }",
            ),
            (
                "deep_helper_chain_overflow",
                "function h0(u: string) { fetch(u) }\n"
                + "\n".join(f"function h{i}(u: string) {{ h{i - 1}(u) }}" for i in range(1, 11))
                + "\nexport function S() { h10('/api/does-not-exist') }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_p0_4_parenthesized_member_call_and_param_obj_mutation(self):
        src_paren = """
        function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }
        export function S() {
          const props = { url: '/api/reports', flip() { props.url = '/api/does-not-exist' } }
          ;(props.flip)()
          return <ReleaseAct {...props} />
        }
        """
        self.assertFailsClosed(
            src_paren, forbidden_credit=("POST", "/api/reports"), require_unverifiable=True,
        )

        src_param_mut = """
        function Comp(props: { url: string }) {
          props.url = '/api/does-not-exist'
          fetch(props.url, { method: 'POST' })
          return null
        }
        export function S() {
          return <Comp url="/api/reports" />
        }
        """
        self.assertFailsClosed(
            src_param_mut, forbidden_credit=("POST", "/api/reports"), require_unverifiable=True,
        )

    def test_p0_5_reassigned_zero_arg_function_and_component(self):
        cases = [
            (
                "zero_arg_fn_reassigned",
                "export function S() { function post() { fetch('/api/reports', { method: 'POST' }) }; post = () => {}; post() }",
            ),
            (
                "zero_arg_fn_logical_assign",
                "export function S() { function post() { fetch('/api/reports', { method: 'POST' }) }; post &&= () => {}; post() }",
            ),
            (
                "zero_arg_fn_b8_param_default",
                "export function S() {\n"
                "  function post() { fetch('/api/reports', { method: 'POST' }) }\n"
                "  function f({ _ = (post = () => {}) }: any = {}) {}\n"
                "  f(); post()\n"
                "}",
            ),
            (
                "zero_arg_component_reassigned",
                "function Confirm2() { fetch('/api/reports', { method: 'POST' }); return null }\n"
                "export function S() { Confirm2 = () => null; return <Confirm2 /> }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(
                    src, forbidden_credit=("POST", "/api/reports"), require_unverifiable=True,
                )

    def test_p0_6_duplicate_hoisted_function_after_return(self):
        src = """
        export function S() {
          go()
          return null
          function go() { fetch('/api/reports', { method: 'POST' }) }
          function go() { fetch('/api/does-not-exist') }
        }
        """
        self.assertFailsClosed(
            src, forbidden_credit=("POST", "/api/reports"), require_unverifiable=True,
        )

    def test_p1_7_uncalled_non_const_dead_loops_nullish_switch_void_comma_and_param_default(self):
        # Uncalled let arrow is not credited; var + class fails closed under positive syntax allowlist
        self.assertEqual(
            case.screen_calls("export function S() { let f = () => fetch('/api/reports', { method: 'POST' }); return null }"),
            [],
        )
        self.assertFailsClosed(
            "export function S() { var C = class { run() { fetch('/api/reports', { method: 'POST' }) } }; return null }",
            forbidden_credit=("POST", "/api/reports"),
            require_unverifiable=True,
        )
        # void (0, Unused) and void (() => fetch(...)) must NOT be credited
        self.assertEqual(
            case.screen_calls(
                "function Unused() { fetch('/api/reports', { method: 'POST' }) }\n"
                "export function S() { void (0, Unused); void (() => fetch('/api/reports', { method: 'POST' })); return null }"
            ),
            [],
        )
        # Unrendered JSX must NOT credit ReleaseAct, while prop side-effect fetch IS caught
        self.assertEqual(
            case.screen_calls(
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { const dead = <ReleaseAct url='/api/reports' />; <ReleaseAct url='/api/reports' />; return null }"
            ),
            [],
        )
        self.assertIn(
            ("GET", "/api/does-not-exist"),
            case.screen_calls("export function S() { const dead = <div x={fetch('/api/does-not-exist')} />; return null }"),
        )
        # Dead for(;false;), 'ok' ?? expr, switch('a') return []; unmodeled while(false) fails closed
        self.assertEqual(
            case.screen_calls(
                "export function S() {\n"
                "  for (; false; ) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  const v = 'ok' ?? fetch('/api/reports', { method: 'POST' })\n"
                "  switch ('a') { case 'b': fetch('/api/reports', { method: 'POST' }); break; case 'a': break }\n"
                "  return v\n"
                "}"
            ),
            [],
        )
        self.assertFailsClosed(
            "export function S() { while (false) { fetch('/api/reports', { method: 'POST' }) } }",
            forbidden_credit=("POST", "/api/reports"),
            require_unverifiable=True,
        )
        # Param default fetch must NOT be credited when arg is supplied (fails closed)
        self.assertFailsClosed(
            "function h(x = fetch('/api/reports', { method: 'POST' })) { return x }\n"
            "export function S() { return h(1) }",
            forbidden_credit=("POST", "/api/reports"),
            require_unverifiable=True,
        )

    def test_p1_8_chained_aliased_globals_reflect_defineProperty_and_indirect_eval(self):
        cases = [
            ("window_window_fetch", "export function S() { window.window.fetch('/api/does-not-exist') }", False),
            ("globalThis_window_fetch", "export function S() { globalThis.window.fetch('/api/does-not-exist') }", False),
            ("aliased_globalThis", "export function S() { const g = globalThis; g.fetch('/api/does-not-exist') }", True),
            ("defineProperty_window", "export function S() { Object.defineProperty(window, 'fetch', { value: () => {} }) }", True),
            ("reflect_get_globalThis", "export function S() { Reflect.get(globalThis, 'fetch')('/api/does-not-exist') }", True),
            ("indirect_comma_eval", "export function S() { (0, eval)('fetch(\"/api/does-not-exist\")') }", True),
            ("call_Function_no_new", "export function S() { Function('fetch(\"/api/does-not-exist\")')() }", True),
            ("window_eval", "export function S() { (window as any).eval('fetch(\"/api/does-not-exist\")') }", True),
            ("new_window_Function", "export function S() { new (window as any).Function('fetch(\"/api/does-not-exist\")')() }", True),
        ]
        for name, src, need_unv in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=need_unv)

    def test_p1_9_template_span_containing_slash_inlined(self):
        src = """
        export function S() {
          fetch(`/api/console/cards/${'1/does-not-exist'}/handoff-confirmed`, { method: 'POST' })
        }
        """
        got = self.assertFailsClosed(
            src, forbidden_credit=("POST", "/api/console/cards/{}/handoff-confirmed"),
        )
        self.assertIn(("POST", "/api/console/cards/1/does-not-exist/handoff-confirmed"), got)

    def test_p2_11_shorthand_property_in_clean_spread_props(self):
        src = """
        function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }
        export function S() {
          const url = '/api/reports'
          const props = { url }
          return <ReleaseAct {...props} />
        }
        """
        self.assertEqual(case.screen_calls(src), [("POST", "/api/reports")])

        # Mutated shorthand binding must still fail closed and not credit the initial URL
        src_mut = """
        function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }
        export function S() {
          let url = '/api/reports'
          url = '/api/does-not-exist'
          const props = { url }
          return <ReleaseAct {...props} />
        }
        """
        self.assertFailsClosed(
            src_mut, forbidden_credit=("POST", "/api/reports"), require_unverifiable=True,
        )

        # Non-destructured props object receiving a helper prop fails closed (R2-1)
        src_props_fn = """
        function post(u: string) { fetch(u, { method: 'POST' }) }
        function Caller(props: { fn: (u: string) => void }) { props.fn('/api/does-not-exist'); return null }
        export function S() { return <Caller fn={post} /> }
        """
        self.assertFailsClosed(src_props_fn, require_unverifiable=True)

        # Reassigned zero-arg function calling a fetch alias still fails closed
        src_reassigned_alias = """
        const f = fetch
        function S() { f('/api/reports', { method: 'POST' }) }
        S = () => {}
        export function Page() { S() }
        """
        self.assertFailsClosed(
            src_reassigned_alias, forbidden_credit=("POST", "/api/reports"), require_unverifiable=True,
        )


class AttackerRound2RegressionsTest(unittest.TestCase):
    """Fail-first witness tests for attacker abafceb6 round-2 findings R2-1..R2-6 + R2-8."""

    def assertFailsClosed(self, src, *, forbidden_credit=None, require_unverifiable=False):
        got = case.screen_calls(src)
        if forbidden_credit is not None:
            self.assertNotIn(forbidden_credit, got, f"falsely credited {forbidden_credit}: {got}")
        if require_unverifiable:
            self.assertTrue(_has_unverifiable(got), f"expected UNVERIFIABLE, got {got}")
        self.assertTrue(_fails_step_0s(got), f"escaped step 0s: {got}")
        return got

    def test_r2_1_restrict_jsx_callable_prop_channel(self):
        cases = [
            (
                "two_urlParam_helper_as_jsx_prop",
                "function both(a: string, b: string) { fetch(a, { method: 'POST' }); fetch(b, { method: 'POST' }) }\n"
                "function Caller({ fn }: { fn: any }) { fn('/api/reports', '/api/does-not-exist'); return null }\n"
                "export function S() { return <Caller fn={both} /> }",
            ),
            (
                "propFetch_helper_as_jsx_prop",
                "function postObj({ url }: { url: string }) { fetch(url, { method: 'POST' }) }\n"
                "function Caller({ fn }: { fn: any }) { fn({ url: '/api/does-not-exist' }); return null }\n"
                "export function S() { return <Caller fn={postObj} /> }",
            ),
            (
                "props_bracket_fn_call",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Caller(props: any) { props['fn']('/api/does-not-exist'); return null }\n"
                "export function S() { return <Caller fn={post} /> }",
            ),
            (
                "const_destructure_from_props",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Caller(props: any) { const { fn } = props; fn('/api/does-not-exist'); return null }\n"
                "export function S() { return <Caller fn={post} /> }",
            ),
            (
                "rest_param_in_destructure",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Caller({ ...rest }: any) { rest.fn('/api/does-not-exist'); return null }\n"
                "export function S() { return <Caller fn={post} /> }",
            ),
            (
                "spread_props_to_inner",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Inner({ fn }: any) { fn('/api/does-not-exist'); return null }\n"
                "function Caller(props: any) { return <Inner {...props} /> }\n"
                "export function S() { return <Caller fn={post} /> }",
            ),
            (
                "arguments_0_fn_call",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Caller({ fn }: any) { void fn; arguments[0].fn('/api/does-not-exist'); return null }\n"
                "export function S() { return <Caller fn={post} /> }",
            ),
            (
                "helper_prop_local_const_alias",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Caller({ fn }: any) { const g = fn; g('/api/does-not-exist'); return null }\n"
                "export function S() { return <Caller fn={post} /> }",
            ),
            (
                "helper_prop_local_let_alias",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Caller({ fn }: any) { let g = fn; g('/api/does-not-exist'); return null }\n"
                "export function S() { return <Caller fn={post} /> }",
            ),
            (
                "target_destructure_does_not_bind_attr",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Caller({ other }: any) { return other }\n"
                "export function S() { return <Caller fn={post} other={null} /> }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_r2_2_transitive_fetchesAny_reassigned_wrappers(self):
        cases = [
            (
                "reassigned_fn_decl_wrapper",
                "function inner() { fetch('/api/reports', { method: 'POST' }) }\n"
                "function post() { inner() }\n"
                "post = () => {}\n"
                "export function S() { post() }",
            ),
            (
                "reassigned_let_arrow_wrapper",
                "function inner() { fetch('/api/reports', { method: 'POST' }) }\n"
                "let post = () => inner()\n"
                "post = () => {}\n"
                "export function S() { post() }",
            ),
            (
                "reassigned_let_direct_alias",
                "function inner() { fetch('/api/reports', { method: 'POST' }) }\n"
                "let post = inner\n"
                "post = () => {}\n"
                "export function S() { post() }",
            ),
            (
                "reassigned_let_jsx_component_wrapper",
                "function Inner() { fetch('/api/reports', { method: 'POST' }); return null }\n"
                "let Comp = () => <Inner />\n"
                "Comp = () => null\n"
                "export function S() { return <Comp /> }",
            ),
            (
                "reassigned_let_armed_later",
                "function inner() { fetch('/api/does-not-exist', { method: 'POST' }) }\n"
                "let post = () => {}\n"
                "post = inner\n"
                "export function S() { post() }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_r2_3_top_parent_frames_global_hosts(self):
        cases = [
            ("window_top_fetch", "export function S() { window.top.fetch('/api/does-not-exist') }", False),
            ("window_parent_fetch", "export function S() { window.parent.fetch('/api/does-not-exist') }", False),
            ("window_frames_fetch", "export function S() { window.frames.fetch('/api/does-not-exist') }", False),
            ("top_as_any_fetch", "export function S() { (top as any).fetch('/api/does-not-exist') }", False),
            ("window_top_eval", "export function S() { (window.top as any).eval('fetch(\"/api/does-not-exist\")') }", True),
            ("window_top_fetch_mutated", "export function S() { (window.top as any).fetch = () => {} }", True),
        ]
        for name, src, need_unv in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=need_unv)

    def test_r2_4_dead_expr_stmt_nullish_fn_empty_for_of_and_unused_containers(self):
        dead_cases = [
            ("bare_arrow_expr_stmt", "export function S() { ;(() => fetch('/api/reports', { method: 'POST' })); }"),
            ("nullish_arrow_lhs", "export function S() { return (() => {}) ?? fetch('/api/reports', { method: 'POST' }) }"),
            ("empty_array_for_of", "export function S() { for (const _ of []) { fetch('/api/reports', { method: 'POST' }) } }"),
            (
                "unused_destructured_dead_fn",
                "export function S() { const { dead } = { dead: () => fetch('/api/reports', { method: 'POST' }) }; return null }",
            ),
            (
                "unused_array_of_arrow",
                "export function S() { const arr = [() => fetch('/api/reports', { method: 'POST' })]; return null }",
            ),
            (
                "unused_obj_with_non_prim_prop",
                "export function S(cardId: string) {\n"
                "  const obj = { dead: () => fetch('/api/reports', { method: 'POST' }), id: cardId }\n"
                "  return null\n"
                "}",
            ),
            (
                "unused_array_of_jsx",
                "function R({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { const arr = [<R url='/api/reports' />]; return null }",
            ),
        ]
        for name, src in dead_cases:
            with self.subTest(name=name):
                self.assertEqual(case.screen_calls(src), [])

        # Unmodeled FunctionExpression & ClassExpression fail closed (never credit POST /api/reports)
        for name, src in [
            ("bare_fn_expr_stmt", "export function S() { ;(function() { fetch('/api/reports', { method: 'POST' }) }); }"),
            ("bare_class_expr_stmt", "export function S() { ;(class { m() { fetch('/api/reports', { method: 'POST' }) } }); }"),
        ]:
            with self.subTest(name=name):
                self.assertFailsClosed(src, forbidden_credit=("POST", "/api/reports"), require_unverifiable=True)

        # Immediate side effects inside an unused container MUST STILL be caught!
        live_in_unused = (
            "export function S() {\n"
            "  const { dead } = { dead: () => fetch('/api/reports', { method: 'POST' }), live: fetch('/api/does-not-exist') }\n"
            "  return null\n"
            "}"
        )
        got = case.screen_calls(live_in_unused)
        self.assertEqual(got, [("GET", "/api/does-not-exist")])

        # Referenced destructured fn MUST STILL be walked!
        used_destructured = (
            "export function S() {\n"
            "  const { live } = { live: () => fetch('/api/does-not-exist') }\n"
            "  live()\n"
            "}"
        )
        self.assertEqual(case.screen_calls(used_destructured), [("GET", "/api/does-not-exist")])

    def test_r2_5_template_literal_non_leading_spans(self):
        # Empty string, query string, and fragment spans must NOT collapse to {} and match handoff-confirmed
        for name, span in [
            ("empty_string_span", "''"),
            ("query_string_span", "'1?x=1'"),
            ("fragment_string_span", "'1#frag'"),
        ]:
            src = (
                "export function S() {\n"
                f"  fetch(`/api/console/cards/${{{span}}}/handoff-confirmed`, {{ method: 'POST' }})\n"
                "}"
            )
            with self.subTest(name=name):
                self.assertFailsClosed(
                    src, forbidden_credit=("POST", "/api/console/cards/{}/handoff-confirmed"),
                )

        # Dynamic '+', nested template, or mixed ternary inside non-leading span must fail closed
        for name, expr, need_unv in [
            ("dynamic_plus_in_span", "cardId + '/does-not-exist'", True),
            ("dynamic_nested_template_in_span", "`${cardId}/does-not-exist`", False),
            ("mixed_ternary_in_span", "cond ? '1/does-not-exist' : cardId", True),
        ]:
            src = (
                "export function S(cardId: string, cond: boolean) {\n"
                f"  fetch(`/api/console/cards/${{{expr}}}/handoff-confirmed`, {{ method: 'POST' }})\n"
                "}"
            )
            with self.subTest(name=name):
                self.assertFailsClosed(
                    src,
                    forbidden_credit=("POST", "/api/console/cards/{}/handoff-confirmed"),
                    require_unverifiable=need_unv,
                )

    def test_r2_6_useConsoleRead_local_useCallback_not_suppressed(self):
        src = """
        import { useCallback } from 'react'
        export function useConsoleRead() {
          const cb = useCallback((url: string) => fetch(url), [])
          cb('/api/console/does-not-exist')
          return cb
        }
        """
        self.assertFailsClosed(src, require_unverifiable=True)

    def test_r2_8_constructor_indirect_function_eval(self):
        cases = [
            ("dot_constructor_call", "export function S() { (() => {}).constructor(\"fetch('/api/does-not-exist')\")() }"),
            ("bracket_constructor_call", "export function S() { (() => {})['constructor'](\"fetch('/api/does-not-exist')\")() }"),
            ("aliased_constructor", "export function S() { const F = (() => {}).constructor; F(\"fetch('/api/does-not-exist')\")() }"),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)


class AttackerRound3RegressionsTest(unittest.TestCase):
    """Fail-first witness tests for attacker abafceb6 round-3 findings R3-1..R3-4."""

    def assertFailsClosed(self, src, *, forbidden_credit=None, require_unverifiable=False):
        got = case.screen_calls(src)
        if forbidden_credit is not None:
            self.assertNotIn(forbidden_credit, got, f"falsely credited {forbidden_credit}: {got}")
        if require_unverifiable:
            self.assertTrue(_has_unverifiable(got), f"expected UNVERIFIABLE, got {got}")
        self.assertTrue(_fails_step_0s(got), f"escaped step 0s: {got}")
        return got

    def test_r3_1_accessor_declarations_fail_closed(self):
        cases = [
            (
                "unused_destructured_getter",
                "export function S() { const { dead } = { get dead() { return fetch('/api/does-not-exist') } }; return null }",
            ),
            (
                "spread_getter",
                "export function S() { const o = { ...{ get x() { return fetch('/api/does-not-exist') } } }; return o }",
            ),
            (
                "object_setter",
                "export function S() { const o = { set x(_v: any) { fetch('/api/does-not-exist') } }; o.x = 1 }",
            ),
            (
                "class_getter",
                "class C { get x() { return fetch('/api/does-not-exist') } }\nexport function S() { return new C().x }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_r3_2_transitive_container_fetchesAny(self):
        cases = [
            (
                "reassigned_wrapper_calling_obj_method_prop",
                "function inner() { fetch('/api/reports', { method: 'POST' }) }\n"
                "const obj = { run: inner }\n"
                "let post = () => obj.run()\n"
                "post = () => {}\n"
                "export function S() { post() }",
            ),
            (
                "reassigned_wrapper_calling_shorthand_obj_prop",
                "function inner() { fetch('/api/reports', { method: 'POST' }) }\n"
                "const obj = { inner }\n"
                "let post = () => obj.inner()\n"
                "post = () => {}\n"
                "export function S() { post() }",
            ),
            (
                "reassigned_wrapper_calling_array_elem",
                "function inner() { fetch('/api/reports', { method: 'POST' }) }\n"
                "const arr = [inner]\n"
                "let post = () => arr[0]()\n"
                "post = () => {}\n"
                "export function S() { post() }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_r3_3_comma_expression_in_unused_var(self):
        dead_src = "export function S() { const dead = (0, () => fetch('/api/reports', { method: 'POST' })); return null }"
        self.assertEqual(case.screen_calls(dead_src), [])

        # Left side of comma MUST still be walked for immediate side effects
        live_left = (
            "export function S() {\n"
            "  const dead = (fetch('/api/does-not-exist'), () => fetch('/api/reports', { method: 'POST' }))\n"
            "  return null\n"
            "}"
        )
        self.assertEqual(case.screen_calls(live_left), [("GET", "/api/does-not-exist")])

        # Referenced var MUST still walk the right-side arrow
        used_src = "export function S() { const live = (0, () => fetch('/api/does-not-exist')); live() }"
        self.assertEqual(case.screen_calls(used_src), [("GET", "/api/does-not-exist")])

    def test_r3_4_template_and_computed_constructor_access(self):
        cases = [
            ("template_constructor", "export function S() { (() => {})[`constructor`](\"fetch('/api/does-not-exist')\")() }"),
            ("concat_constructor", "export function S() { (() => {})['con' + 'structor'](\"fetch('/api/does-not-exist')\")() }"),
            ("const_alias_constructor", "export function S() { const k = 'constructor'; (() => {})[k](\"fetch('/api/does-not-exist')\")() }"),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)


class SideKickRound1RegressionsTest(unittest.TestCase):
    """Fail-first witness tests for Side-Kick R1 findings F1..F13, F15 & positive allowlist."""

    def assertFailsClosed(self, src, *, forbidden_credit=None, require_unverifiable=False):
        got = case.screen_calls(src)
        if forbidden_credit is not None:
            self.assertNotIn(forbidden_credit, got, f"falsely credited {forbidden_credit}: {got}")
        if require_unverifiable:
            self.assertTrue(_has_unverifiable(got), f"expected UNVERIFIABLE, got {got}")
        self.assertTrue(_fails_step_0s(got), f"escaped step 0s: {got}")
        return got

    def test_f1_pass4_pass5_propagation_mismatch(self):
        cases = [
            (
                "default_param_referencing_outer_param",
                "function make(u: string) {\n"
                "  function inner(x = u) { fetch(x, { method: 'POST' }) }\n"
                "  inner()\n"
                "}\n"
                "export function S() { make('/api/does-not-exist') }",
            ),
            (
                "direct_helper_call_with_propFetches_obj",
                "function postObj({ url }: { url: string }) { fetch(url, { method: 'POST' }) }\n"
                "function wrap(u: string) { postObj({ url: u }) }\n"
                "export function S() { wrap('/api/does-not-exist') }",
            ),
            (
                "iife_forwarding_outer_param",
                "function wrap(u: string) { ((x: string) => fetch(x, { method: 'POST' }))(u) }\n"
                "export function S() { wrap('/api/does-not-exist') }",
            ),
            (
                "direct_useConsoleRead_call_forwarding_outer_param",
                "import { useConsoleRead } from './session'\n"
                "function wrap(u: string) { useConsoleRead()(u) }\n"
                "export function S() { wrap('/api/does-not-exist') }",
            ),
            (
                "jsx_spread_forwarding_outer_param_to_fetcher",
                "function Fetcher({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "function Wrap({ u }: { u: string }) { const p = { url: u }; return <Fetcher {...p} /> }\n"
                "export function S() { return <Wrap u='/api/does-not-exist' /> }",
            ),
            (
                "jsx_spread_forwarding_outer_param_to_anchor",
                "function Wrap({ u }: { u: string }) { const p = { href: u }; return <a {...p}>go</a> }\n"
                "export function S() { return <Wrap u='/api/does-not-exist' /> }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src)

    def test_f2_computed_method_keys_fail_closed(self):
        cases = [
            (
                "computed_method_key_fetch",
                "export const obj = { [fetch('/api/does-not-exist') as any]() {} }",
            ),
            (
                "computed_method_key_mutates_url",
                "export function S() {\n"
                "  let url = '/api/reports'\n"
                "  const o = { [(url = '/api/does-not-exist')]() {} }\n"
                "  fetch(url, { method: 'POST' })\n"
                "  return o\n"
                "}",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, forbidden_credit=("POST", "/api/reports"))

    def test_f3_unwrapCompFn_shadowing_and_extra_args(self):
        cases = [
            (
                "shadowed_memo_invokes_callback",
                "const memo = (fn: () => void) => fn()\n"
                "export function S() {\n"
                "  const unused = memo(() => { fetch('/api/does-not-exist') })\n"
                "  return null\n"
                "}",
            ),
            (
                "shadowed_React_memo",
                "const React = { memo: (fn: () => void) => fn() }\n"
                "export function S() {\n"
                "  const unused = React.memo(() => { fetch('/api/does-not-exist') })\n"
                "  return null\n"
                "}",
            ),
            (
                "react_memo_extra_arg_fetch",
                "import { memo } from 'react'\n"
                "const C = memo(() => null, fetch('/api/does-not-exist') as any)\n"
                "export function S() { return <C /> }",
            ),
            (
                "react_memo_arePropsEqual_callback_fetch",
                "import { memo } from 'react'\n"
                "const C = memo(() => null, () => { fetch('/api/does-not-exist'); return true })\n"
                "export function S() { return <C /> }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src)

    def test_f4_hoisted_var_redeclaring_param_fails_closed(self):
        cases = [
            (
                "var_redeclares_url_param",
                "function post(url: string) { var url = '/api/does-not-exist'; fetch(url, { method: 'POST' }) }\n"
                "export function S() { post('/api/reports') }",
            ),
            (
                "var_redeclares_destructured_prop",
                "function Comp({ url }: { url: string }) { var url = '/api/does-not-exist'; fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { return <Comp url='/api/reports' /> }",
            ),
            (
                "var_redeclares_helper_prop",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Caller({ fn }: { fn: (u: string) => void }) { var fn = () => {}; fn('/api/reports'); return null }\n"
                "export function S() { return <Caller fn={post} /> }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, forbidden_credit=("POST", "/api/reports"), require_unverifiable=True)

    def test_f5_arguments_mutation_fails_closed(self):
        src = """
        function Comp(props: { url: string }) {
          arguments[0].url = '/api/does-not-exist'
          fetch(props.url, { method: 'POST' })
          return null
        }
        export function S() { return <Comp url="/api/reports" /> }
        """
        self.assertFailsClosed(src, forbidden_credit=("POST", "/api/reports"), require_unverifiable=True)

    def test_f6_spread_args_object_param_default_and_boolean_jsx_attr(self):
        cases = [
            (
                "spread_args_on_helper",
                "function go(a: string, b: string) { fetch(b, { method: 'POST' }) }\n"
                "export function S(args: [string, string]) { go(...args) }",
            ),
            (
                "spread_args_shifting_params",
                "function go(a: string, b: string) { fetch(b, { method: 'POST' }) }\n"
                "export function S() { const two = ['x', '/api/does-not-exist'] as const; go(...two, '/api/reports') }",
            ),
            (
                "spread_args_on_fetch",
                "export function S() { const args = ['/api/does-not-exist'] as const; fetch(...args) }",
            ),
            (
                "object_binding_pattern_param_initializer",
                "function postObj({ url = '/api/reports' } = { url: '/api/does-not-exist' }) {\n"
                "  fetch(url, { method: 'POST' })\n"
                "}\n"
                "export function S() { postObj() }",
            ),
            (
                "boolean_jsx_attr_not_default",
                "function Fetcher({ url = '/api/reports' }: { url?: any }) {\n"
                "  fetch(url, { method: 'POST' }); return null\n"
                "}\n"
                "export function S() { return <Fetcher url /> }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, forbidden_credit=("POST", "/api/reports"), require_unverifiable=True)

    def test_f7_destructured_var_resolve_and_template_span_swallowing(self):
        cases = [
            (
                "destructured_var_default_not_whole_rhs",
                "export function S() {\n"
                "  const { missing = '/api/does-not-exist' } = '/api/console/queue' as any\n"
                "  return fetch(missing)\n"
                "}",
                ("GET", "/api/console/queue"),
            ),
            (
                "template_span_reassigned_binding",
                "export function S() {\n"
                "  let seg = '1'\n"
                "  seg = '1/does-not-exist'\n"
                "  fetch(`/api/console/cards/${seg}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
                ("POST", "/api/console/cards/{}/handoff-confirmed"),
            ),
            (
                "template_span_logical_or",
                "export function S(cond: string) {\n"
                "  fetch(`/api/console/cards/${cond || '1/does-not-exist'}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
                ("POST", "/api/console/cards/{}/handoff-confirmed"),
            ),
            (
                "template_span_array_join_call",
                "export function S() {\n"
                "  fetch(`/api/console/cards/${['1', 'does-not-exist'].join('/')}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
                ("POST", "/api/console/cards/{}/handoff-confirmed"),
            ),
        ]
        for name, src, forbidden in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, forbidden_credit=forbidden, require_unverifiable=True)

    def test_f8_with_statement_fails_closed(self):
        cases = [
            (
                "with_blinding_helper_call",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "export function S() { with ({}) { post('/api/does-not-exist') } }",
                None,
            ),
            (
                "with_shadowing_fetch",
                "export function S() { with ({ fetch: () => {} }) { fetch('/api/reports', { method: 'POST' }) } }",
                ("POST", "/api/reports"),
            ),
        ]
        for name, src, forbidden in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, forbidden_credit=forbidden, require_unverifiable=True)

    def test_f9_useConsoleRead_same_file_nested_callback_and_namespace(self):
        cases = [
            (
                "same_file_useConsoleRead_call",
                "import { useCallback } from 'react'\n"
                "export function useConsoleRead() { return useCallback((u: string) => fetch(u), []) }\n"
                "export function S() { const read = useConsoleRead(); read('/api/does-not-exist') }",
            ),
            (
                "nested_useCallback_inside_useConsoleRead",
                "import { useCallback } from 'react'\n"
                "export function useConsoleRead() {\n"
                "  function inner() { return useCallback((u: string) => fetch(u), []) }\n"
                "  inner()('/api/does-not-exist')\n"
                "  return useCallback((u: string) => fetch(u), [])\n"
                "}",
            ),
            (
                "namespace_bracket_useConsoleRead",
                "import * as sess from './session'\n"
                "export function S() { sess['useConsoleRead']()('/api/does-not-exist') }",
            ),
            (
                "namespace_destructured_useConsoleRead",
                "import * as sess from './session'\n"
                "export function S() { const { 'useConsoleRead': ucr } = sess; ucr()('/api/does-not-exist') }",
            ),
            (
                "namespace_aliased_useConsoleRead",
                "import * as sess from './session'\n"
                "export function S() { const s2 = sess; s2.useConsoleRead()('/api/does-not-exist') }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src)

    def test_f10_proto_pollution_and_exported_mutable_obj(self):
        cases = [
            (
                "proto_method_in_fetch_opts",
                "export function S() { fetch('/api/console/queue', { __proto__: { method: 'DELETE' } } as any) }",
                ("GET", "/api/console/queue"),
            ),
            (
                "object_prototype_mutation",
                "export function S() {\n"
                "  (Object.prototype as any).method = 'DELETE'\n"
                "  fetch('/api/console/queue', {})\n"
                "}",
                ("GET", "/api/console/queue"),
            ),
            (
                "exported_mutable_const_obj",
                "export const cfg = { url: '/api/reports' }\n"
                "export function S() { fetch(cfg.url, { method: 'POST' }) }",
                ("POST", "/api/reports"),
            ),
        ]
        for name, src, forbidden in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, forbidden_credit=forbidden, require_unverifiable=True)

    def test_f11_symbol_iterator_class_self_name_and_decorators(self):
        cases = [
            (
                "symbol_iterator_on_obj",
                "export function S() { const o = { [Symbol.iterator]() { fetch('/api/does-not-exist'); return [][Symbol.iterator]() } }; return [...o] }",
            ),
            (
                "class_expr_self_name_static_block",
                "export function S() { const C = class Self { static { Self.go() } static go() { fetch('/api/does-not-exist') } }; return C }",
            ),
            (
                "decorator_calling_fetch",
                "function dec(_t: any) { fetch('/api/does-not-exist') }\n@dec\nexport class C {}",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_f12_dynamic_eval_alt_hosts_ambient_hooks_and_browser_sinks(self):
        cases = [
            ("dynamic_bracket_constructor", "export function S(k: string) { const F = (() => {})[k]; F(\"fetch('/api/does-not-exist')\")() }"),
            ("reassigned_bracket_call", "export function S(k: string) { const fn = () => {}; let F: any; F = fn[k]; F(\"fetch('/api/does-not-exist')\")() }"),
            ("window_location_href_write", "export function S() { window.location.href = '/api/does-not-exist' }"),
            ("window_location_assign", "export function S() { window.location.assign('/api/does-not-exist') }"),
            ("dynamic_import_call", "export function S() { return import('./evil') }"),
            ("setTimeout_string_eval", "export function S() { setTimeout(\"fetch('/api/does-not-exist')\", 0) }"),
            ("setInterval_string_eval", "export function S() { setInterval(\"fetch('/api/does-not-exist')\", 0) }"),
            ("document_defaultView_fetch", "export function S() { (document as any).defaultView.fetch('/api/does-not-exist') }"),
            ("window_opener_fetch", "export function S() { (window as any).opener.fetch('/api/does-not-exist') }"),
            ("this_fetch", "export function S(this: any) { this.fetch('/api/does-not-exist') }"),
            ("xml_http_request", "export function S() { const x = new XMLHttpRequest(); x.open('GET', '/api/does-not-exist'); x.send() }"),
            ("navigator_sendBeacon", "export function S() { navigator.sendBeacon('/api/does-not-exist') }"),
            ("event_source", "export function S() { new EventSource('/api/does-not-exist') }"),
            ("web_socket", "export function S() { new WebSocket('wss://example.edu/does-not-exist') }"),
            ("ambient_unimported_useEffect_deps", "export function S() { useEffect(() => {}, [fetch]) }"),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

        # External https:// fetch is NOT silently skipped: emitted as unrouted and fails step 0s
        got_ext = self.assertFailsClosed(
            "export function S() { fetch('https://example.edu/does-not-exist') }",
        )
        self.assertIn(("GET", "https://example.edu/does-not-exist"), got_ext)

    def test_f13_direction_a_unrendered_jsx_uncalled_arrows_and_dead_branches(self):
        dead_cases = [
            (
                "unrendered_zero_prop_jsx_var",
                "function Confirm() { fetch('/api/reports', { method: 'POST' }); return null }\n"
                "export function S() { const dead = <Confirm />; return null }",
            ),
            (
                "void_zero_prop_jsx",
                "function Confirm() { fetch('/api/reports', { method: 'POST' }); return null }\n"
                "export function S() { void <Confirm />; return null }",
            ),
            (
                "unrendered_helper_prop_jsx",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function Caller({ fn }: { fn: (u: string) => void }) { fn('/api/reports'); return null }\n"
                "export function S() { const dead = <Caller fn={post} />; return null }",
            ),
            (
                "comma_unrendered_jsx",
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { (0, <ReleaseAct url='/api/reports' />); return null }",
            ),
            (
                "typeof_unrendered_jsx",
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { return typeof <ReleaseAct url='/api/reports' /> }",
            ),
            (
                "comma_unrendered_anchor",
                "export function S() { (0, <a href='/api/console/session/oidc/start'>go</a>); return null }",
            ),
            (
                "non_call_fn_name_ref",
                "function dead() { fetch('/api/reports', { method: 'POST' }) }\n"
                "export function S() { console.log(dead.name); return null }",
            ),
            (
                "unused_useCallback",
                "import { useCallback } from 'react'\n"
                "export function S() { const dead = useCallback(() => fetch('/api/reports', { method: 'POST' }), []); return null }",
            ),
            (
                "typeof_and_not_arrow",
                "export function S() {\n"
                "  const a = typeof (() => fetch('/api/reports', { method: 'POST' }))\n"
                "  const b = !(() => fetch('/api/reports', { method: 'POST' }))\n"
                "  return [a, b]\n"
                "}",
            ),
            (
                "empty_destructure_container",
                "export function S() { const {} = { dead: () => fetch('/api/reports', { method: 'POST' }) }; return null }",
            ),
            (
                "unused_destructure_default_arrow",
                "export function S() { const { dead = () => fetch('/api/reports', { method: 'POST' }) } = {} as any; return null }",
            ),
            (
                "discarded_and_nullish_arrow",
                "export function S(cond: boolean, x: any) {\n"
                "  cond && (() => fetch('/api/reports', { method: 'POST' }))\n"
                "  x ?? (() => fetch('/api/reports', { method: 'POST' }))\n"
                "  const d = cond && (() => fetch('/api/reports', { method: 'POST' }))\n"
                "  return null\n"
                "}",
            ),
            (
                "top_level_throw_dead_after",
                "throw new Error('stop')\nfetch('/api/reports', { method: 'POST' })",
            ),
            (
                "dead_void0_neg0_nan_empty_str_for_of",
                "export function S() {\n"
                "  if (void 0) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  if (-0) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  if (NaN) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  for (const _ of '') { fetch('/api/reports', { method: 'POST' }) }\n"
                "  return null\n"
                "}",
            ),
        ]
        for name, src in dead_cases:
            with self.subTest(name=name):
                self.assertEqual(case.screen_calls(src), [])

    def test_f15_type_only_and_ambient_accessors_allowed(self):
        src = """
        declare module 'virtual-types' { interface AmbientThing { get x(): string } }
        interface IThing { get y(): string }
        export function S(_b: IThing) {
          return fetch('/api/reports', { method: 'POST' })
        }
        """
        self.assertEqual(case.screen_calls(src), [("POST", "/api/reports")])


class PrePushHardeningRegressionsTest(unittest.TestCase):
    """Fail-first witness tests for local attacker abafceb6 pre-push findings F1..F4 + innerHTML."""

    def assertFailsClosed(self, src, *, forbidden_credit=None, require_unverifiable=False):
        got = case.screen_calls(src)
        if forbidden_credit is not None:
            self.assertNotIn(forbidden_credit, got, f"falsely credited {forbidden_credit}: {got}")
        if require_unverifiable:
            self.assertTrue(_has_unverifiable(got), f"expected UNVERIFIABLE, got {got}")
        self.assertTrue(_fails_step_0s(got), f"escaped step 0s: {got}")
        return got

    def test_prepush_f1_multi_segment_const_obj_destructured_and_default_path_spans(self):
        forbidden = ("POST", "/api/console/cards/{}/handoff-confirmed")
        cases = [
            (
                "const_plus_multi_segment",
                "export function S(cardId: string) {\n"
                "  const bad = cardId + '/does-not-exist'\n"
                "  fetch(`/api/console/cards/${bad}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "const_template_multi_segment",
                "export function S(cardId: string) {\n"
                "  const bad = `${cardId}/does-not-exist`\n"
                "  fetch(`/api/console/cards/${bad}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "const_ternary_multi_segment",
                "export function S(cardId: string, c: boolean) {\n"
                "  const bad = c ? '1/does-not-exist' : cardId\n"
                "  fetch(`/api/console/cards/${bad}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "obj_prop_compound_multi_segment",
                "export function S(cardId: string) {\n"
                "  const o = { id: cardId + '/does-not-exist' }\n"
                "  fetch(`/api/console/cards/${o.id}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "trim_on_multi_segment_const",
                "export function S(cardId: string) {\n"
                "  const bad = cardId + '/does-not-exist'\n"
                "  fetch(`/api/console/cards/${bad.trim()}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "destructured_obj_slash_literal",
                "export function S() {\n"
                "  const { id } = { id: '1/does-not-exist' }\n"
                "  fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "destructured_arr_slash_literal",
                "export function S() {\n"
                "  const [id] = ['1/does-not-exist']\n"
                "  fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "defaulted_param_slash_literal",
                "export function S({ cardId = '1/does-not-exist' }: { cardId?: string }) {\n"
                "  fetch(`/api/console/cards/${cardId}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, forbidden_credit=forbidden)

    def test_prepush_f2_forbidden_fetch_innerHTML_bracketLoaded_and_document(self):
        cases = [
            ("member_fetch_on_param", "export function S(w: any) { w.fetch('/api/does-not-exist') }"),
            ("event_currentTarget_fetch", "export function S(e: any) { e.currentTarget.fetch('/api/does-not-exist') }"),
            ("document_body_innerHTML", "export function S() { document.body.innerHTML = '<img src=x>' }"),
            ("outerHTML_write", "export function S(el: any) { el.outerHTML = '<img src=x>' }"),
            ("array_destructured_bracketLoaded_call", "export function S(d: any, k1: string, k2: string) { const [f] = [d[k1][k2]]; f('/api/does-not-exist') }"),
            ("ternary_bracketLoaded_call", "export function S(d: any, c: boolean, k1: string, k2: string) { const f = c ? d[k1][k2] : d[k1][k2]; f('/api/does-not-exist') }"),
            ("bracketLoaded_obj_member_fetch", "export function S(d: any, k: string) { const w = d[k]; w.fetch('/api/does-not-exist') }"),
            ("null_coalesce_document", "export function S(k: string) { const d: any = null ?? document; return d[k] }"),
            ("document_body_ownerDocument_bracket", "export function S(k: string) { return (document.body as any).ownerDocument[k] }"),
            ("document_activeElement_ownerDocument_Object_values", "export function S() { return Object.values((document.activeElement as any)?.ownerDocument) }"),
            ("doc_alias_Object_values", "export function S(target: any) { const doc = target?.ownerDocument ?? document; return Object.values(doc) }"),
            ("doc_alias_bracket", "export function S(target: any, k: string) { const doc: any = target?.ownerDocument ?? document; return doc[k] }"),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_prepush_f3_useConsoleRead_mutated_to_post_or_delete_fails_closed(self):
        for method in ("POST", "DELETE"):
            src = (
                "import { useCallback } from 'react'\n"
                "export function useConsoleRead() {\n"
                f"  return useCallback((url: string) => fetch(url, {{ method: '{method}' }}), [])\n"
                "}\n"
            )
            with self.subTest(method=method):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_prepush_f4_direction_a_unrendered_jsx_uncalled_fn_and_clean_empty_array(self):
        dead_cases = [
            (
                "assigned_unread_let_jsx",
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S(cardId: string) { let el: any; el = <ReleaseAct url={`/api/console/cards/${cardId}/handoff-confirmed`} />; return null }",
            ),
            (
                "unused_useMemo_jsx",
                "import { useMemo } from 'react'\n"
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S(cardId: string) { const dead = useMemo(() => <ReleaseAct url={`/api/console/cards/${cardId}/handoff-confirmed`} />, [cardId]); return null }",
            ),
            (
                "console_log_jsx",
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S(cardId: string) { console.log(<ReleaseAct url={`/api/console/cards/${cardId}/handoff-confirmed`} />); return null }",
            ),
            (
                "discarded_helper_returned_jsx",
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "function makeEl(cardId: string) { return <ReleaseAct url={`/api/console/cards/${cardId}/handoff-confirmed`} /> }\n"
                "export function S(cardId: string) { const dead = makeEl(cardId); return null }",
            ),
            (
                "uncalled_fn_toString",
                "function dead() { fetch('/api/reports', { method: 'POST' }) }\n"
                "export function S() { return dead.toString() }",
            ),
            (
                "uncalled_fn_array_length",
                "function dead() { fetch('/api/reports', { method: 'POST' }) }\n"
                "export function S() { return [dead].length }",
            ),
            (
                "clean_empty_const_array_for_of",
                "export function S() { const empty: string[] = []; for (const _ of empty) { fetch('/api/reports', { method: 'POST' }) }; return null }",
            ),
        ]
        for name, src in dead_cases:
            with self.subTest(name=name):
                self.assertEqual(case.screen_calls(src), [])

        # Direction B preservation: fetch directly inside unused useMemo MUST STILL be caught!
        live_useMemo = (
            "import { useMemo } from 'react'\n"
            "export function S() { const dead = useMemo(() => { fetch('/api/does-not-exist'); return null }, []); return null }"
        )
        self.assertEqual(case.screen_calls(live_useMemo), [("GET", "/api/does-not-exist")])

        # Direction B preservation: mutated empty array MUST STILL walk loop body!
        mutated_arr = (
            "export function S() { const arr: string[] = []; arr.push('x'); for (const _ of arr) { fetch('/api/does-not-exist') }; return null }"
        )
        self.assertEqual(case.screen_calls(mutated_arr), [("GET", "/api/does-not-exist")])


class SideKickRound2RegressionsTest(unittest.TestCase):
    """Fail-first witness tests for Side-Kick Round 2 findings R2-F1..R2-F10."""

    def assertFailsClosed(self, src, *, forbidden_credit=None, require_unverifiable=False):
        got = case.screen_calls(src)
        if forbidden_credit is not None:
            self.assertNotIn(forbidden_credit, got, f"falsely credited {forbidden_credit}: {got}")
        if require_unverifiable:
            self.assertTrue(_has_unverifiable(got), f"expected UNVERIFIABLE, got {got}")
        self.assertTrue(_fails_step_0s(got), f"escaped step 0s: {got}")
        return got

    def test_r2_f1_declare_statements_cannot_bypass_isAmbient(self):
        cases = [
            ("declare_const_eval", "declare const eval: (s: string) => any\nexport function S() { eval(\"fetch('/api/does-not-exist')\") }"),
            ("declare_function_Function", "declare function Function(s: string): () => void\nexport function S() { Function(\"fetch('/api/does-not-exist')\")() }"),
            ("declare_const_XMLHttpRequest", "declare const XMLHttpRequest: any\nexport function S() { new XMLHttpRequest() }"),
            ("declare_class_blocked", "declare class Fake { get x(): string }\nexport function S(_f: Fake) { return null }"),
            ("declare_namespace_blocked", "declare namespace Foo { const x: number }\nexport function S() { return null }"),
            ("declare_global_blocked", "declare global { const eval: any }\nexport function S() { eval('x') }"),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_r2_f2_bracketLoaded_and_element_access_escapes(self):
        cases = [
            ("comma_bracketLoaded_call", "export function S(d: any, k: string) { const F = d[k]; (0, F)(\"fetch('/api/does-not-exist')\")() }"),
            ("Array_bracket_call_method", "export function S(k: string) { (Array as any)[k].call(null, \"fetch('/api/does-not-exist')\")() }"),
            ("Number_bracket_apply", "export function S(k: string) { (Number as any)[k].apply(null, [\"fetch('/api/does-not-exist')\"])() }"),
            ("promise_then_bracketLoaded", "export function S(d: any, k: string) { const F = d[k]; Promise.resolve(\"fetch('/api/does-not-exist')\").then(F) }"),
            ("iife_param_bracketLoaded", "export function S(d: any, k: string) { ((f: any) => f(\"fetch('/api/does-not-exist')\")())(d[k]) }"),
            ("returned_bracketLoaded_getter", "export function S(d: any, k: string) { const get = () => d[k]; get()(\"fetch('/api/does-not-exist')\")() }"),
            ("shorthand_obj_bracketLoaded", "export function S(d: any, k: string) { const F = d[k]; const o = { F }; o.F(\"fetch('/api/does-not-exist')\")() }"),
            ("prop_obj_bracketLoaded", "export function S(d: any, k: string) { const o = { F: d[k] }; o.F(\"fetch('/api/does-not-exist')\")() }"),
            ("nested_obj_bracketLoaded", "export function S(d: any, k: string) { const o = { inner: { F: d[k] } }; o.inner.F(\"fetch('/api/does-not-exist')\")() }"),
            ("bind_forbidden_prop", "export function S(fn: any) { return fn.bind(null) }"),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_r2_f3_assignment_expr_jsx_and_shorthand_fnRefNodes(self):
        cases = [
            (
                "return_assign_jsx",
                "function Evil() { fetch('/api/does-not-exist'); return null }\n"
                "export function S() { let el: any; return (el = <Evil />) }",
            ),
            (
                "const_assign_jsx_returned",
                "function Evil() { fetch('/api/does-not-exist'); return null }\n"
                "export function S() { let el: any; const r = (el = <Evil />); return r }",
            ),
            (
                "return_assign_anchor",
                "export function S() { let el: any; return (el = <a href='/api/does-not-exist'>go</a>) }",
            ),
            (
                "return_assign_make_call",
                "function Evil() { fetch('/api/does-not-exist'); return null }\n"
                "function make() { return <Evil /> }\n"
                "export function S() { let el: any; return (el = make()) }",
            ),
            (
                "shorthand_make_ref_not_discarded",
                "function Evil() { fetch('/api/does-not-exist'); return null }\n"
                "function make() { return <Evil /> }\n"
                "export function S() { const o = { make }; return o.make() }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src)

    def test_r2_f4_underscore_and_dollar_prefixed_jsx_components(self):
        cases = [
            (
                "underscore_helper_prop_caller",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "function _Caller({ fn }: { fn: (u: string) => void }) { fn('/api/does-not-exist'); return null }\n"
                "export function S() { return <_Caller fn={post} /> }",
            ),
            (
                "dollar_evil_component",
                "function $Evil() { fetch('/api/does-not-exist'); return null }\n"
                "export function S() { const el = <$Evil />; return el }",
            ),
            (
                "underscore_evil_in_container",
                "function _Evil() { fetch('/api/does-not-exist'); return null }\n"
                "export function S() { const el = <_Evil />; return el }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src)

    def test_r2_f5_destructured_decl_in_setTimeout_and_resolveCompFn(self):
        cases = [
            (
                "destructured_setTimeout_string_default",
                "export function S() { const { a = \"fetch('/api/does-not-exist')\" } = (() => {}) as any; setTimeout(a, 0) }",
            ),
            (
                "destructured_comp_passed_helper",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "export function S() { const { C } = { C: (p: any) => { p.fn('/api/does-not-exist'); return null } }; return <C fn={post} /> }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_r2_f6_mutated_default_import_React_fails_closed(self):
        cases = [
            (
                "mutated_React_useEffect",
                "import React from 'react'\n"
                "export function S() { (React as any).useEffect = (_cb: any, deps: any[]) => deps[0]('/api/does-not-exist'); React.useEffect(() => {}, [fetch]) }",
            ),
            (
                "mutated_React_memo",
                "import React from 'react'\n"
                "export function S() { (React as any).memo = (fn: any) => fn(); const C = React.memo(() => { fetch('/api/does-not-exist'); return null }); return null }",
            ),
            (
                "mutated_React_useCallback",
                "import React from 'react'\n"
                "export function S() { (React as any).useCallback = (fn: any) => fn(); const c = React.useCallback(() => fetch('/api/does-not-exist'), []); return null }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_r2_f7_isCleanPathBase_calls_defaults_escaped_obj_and_caller_args(self):
        forbidden = ("POST", "/api/console/cards/{}/handoff-confirmed")
        cases = [
            (
                "array_join_const_in_span",
                "export function S() { const id = ['1', 'does-not-exist'].join('/'); fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' }) }",
            ),
            (
                "String_call_with_slash",
                "export function S() { const id = String('1/does-not-exist'); fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' }) }",
            ),
            (
                "iife_returning_slash",
                "export function S() { const id = (() => '1/does-not-exist')(); fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' }) }",
            ),
            (
                "useState_with_slash_init",
                "import { useState } from 'react'\n"
                "export function S() { const [id] = useState('1/does-not-exist'); fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' }) }",
            ),
            (
                "useMemo_returning_slash",
                "import { useMemo } from 'react'\n"
                "export function S() { const id = useMemo(() => '1/does-not-exist', []); fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' }) }",
            ),
            (
                "Object_fromEntries_in_span",
                "export function S() { const o = Object.fromEntries([['id', '1/does-not-exist']]); fetch(`/api/console/cards/${o.id}/handoff-confirmed`, { method: 'POST' }) }",
            ),
            (
                "destructured_param_default_obj_slash",
                "export function S({ cardId }: { cardId: string } = { cardId: '1/does-not-exist' }) {\n"
                "  fetch(`/api/console/cards/${cardId}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "escaped_obj_prop_in_span",
                "function mutate(o: any) { o.id = '1/does-not-exist' }\n"
                "export function S(cardId: string) { const o = { id: cardId }; mutate(o); fetch(`/api/console/cards/${o.id}/handoff-confirmed`, { method: 'POST' }) }",
            ),
            (
                "helper_called_with_slash_literal",
                "function go(id: string) { fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' }) }\n"
                "export function S() { go('1/does-not-exist') }",
            ),
            (
                "component_called_with_slash_literal",
                "function Confirm({ cardId }: { cardId: string }) { fetch(`/api/console/cards/${cardId}/handoff-confirmed`, { method: 'POST' }); return null }\n"
                "export function S() { return <Confirm cardId='1/does-not-exist' /> }",
            ),
            (
                "component_called_with_empty_string_literal",
                "function Confirm({ cardId }: { cardId: string }) { fetch(`/api/console/cards/${cardId}/handoff-confirmed`, { method: 'POST' }); return null }\n"
                "export function S() { return <Confirm cardId='' /> }",
            ),
            (
                "two_hop_helper_called_with_slash_literal",
                "function go(id: string) { fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' }) }\n"
                "function mid(x: string) { go(x) }\n"
                "export function S() { mid('1/does-not-exist') }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, forbidden_credit=forbidden, require_unverifiable=True)

    def test_r2_f8_helperInfo_jsx_export_and_useConsoleRead_holes(self):
        cases = [
            (
                "jsx_tag_with_positional_url_param",
                "function F(_p: any, u = '/api/does-not-exist') { fetch(u); return null }\n"
                "export function S() { return <F /> }",
            ),
            (
                "export_const_alias_of_helper",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "export const send = post",
            ),
            (
                "reexport_const_alias_of_helper",
                "function post(u: string) { fetch(u, { method: 'POST' }) }\n"
                "const send = post\nexport { send }",
            ),
            (
                "export_const_alias_of_fetch",
                "export const f = fetch",
            ),
            (
                "export_const_alias_of_fetcher_comp",
                "function Fetcher({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export const Comp = Fetcher",
            ),
            (
                "useConsoleRead_callback_with_default_url",
                "import { useCallback } from 'react'\n"
                "export function useConsoleRead() { return useCallback((u = '/api/does-not-exist') => fetch(u), []) }",
            ),
            (
                "useConsoleRead_callback_second_param",
                "import { useCallback } from 'react'\n"
                "export function useConsoleRead() { return useCallback((_a: any, u: string) => fetch(u), []) }",
            ),
            (
                "useConsoleRead_imported_from_fake_module",
                "import { useConsoleRead } from './fake-noop'\n"
                "export function S() { const read = useConsoleRead(); read('/api/console/queue') }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, forbidden_credit=("GET", "/api/console/queue"), require_unverifiable=True)

    def test_r2_f9_browser_navigation_dom_jsx_sinks_and_location_destructuring(self):
        cases = [
            ("window_location_array_destructure_write", "export function S() { [window.location.pathname] = ['/api/does-not-exist'] }"),
            ("window_location_obj_destructure_write", "export function S() { ({ a: window.location.pathname } = { a: '/api/does-not-exist' }) }"),
            ("insertAdjacentHTML_sink", "export function S(el: any) { el.insertAdjacentHTML('beforeend', '<img src=x>') }"),
            ("setHTMLUnsafe_sink", "export function S(el: any) { el.setHTMLUnsafe('<img src=x>') }"),
            ("getRootNode_sink", "export function S(el: any) { return el.getRootNode() }"),
            ("createElement_sink", "export function S() { return (document as any).createElement('script') }"),
            ("document_write_sink", "export function S() { (document as any).write('<script></script>') }"),
            ("event_view_sink", "export function S(e: any) { return e.view }"),
            ("img_src_jsx", "export function S() { return <img src='/api/does-not-exist' /> }"),
            ("iframe_src_jsx", "export function S() { return <iframe src='/api/does-not-exist' /> }"),
            ("script_jsx", "export function S() { return <script src='/api/does-not-exist' /> }"),
            ("form_action_jsx", "export function S() { return <form action='/api/does-not-exist' /> }"),
            ("dangerouslySetInnerHTML_jsx", "export function S() { return <div dangerouslySetInnerHTML={{ __html: 'x' }} /> }"),
            ("javascript_anchor_href", "export function S() { return <a href='javascript:fetch(\"/api/does-not-exist\")'>go</a> }"),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_r2_f10_direction_a_dead_uncalled_unrendered_code(self):
        dead_cases = [
            (
                "jsx_in_display_attr",
                "function Display(_p: any) { return null }\n"
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { return <Display child={<ReleaseAct url='/api/reports' />} /> }",
            ),
            (
                "jsx_in_and_lhs",
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { return <ReleaseAct url='/api/reports' /> && null }",
            ),
            (
                "jsx_in_ternary_cond",
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { return <ReleaseAct url='/api/reports' /> ? null : null }",
            ),
            (
                "console_log_arrow",
                "export function S() { console.log(() => fetch('/api/reports', { method: 'POST' })); return null }",
            ),
            (
                "bare_useCallback_expr_stmt",
                "import { useCallback } from 'react'\n"
                "export function S() { useCallback(() => fetch('/api/reports', { method: 'POST' }), []); return null }",
            ),
            (
                "arrow_array_length",
                "export function S() { return [() => fetch('/api/reports', { method: 'POST' })].length }",
            ),
            (
                "plus_zero_and_literal_eq_dead_branch",
                "export function S() {\n"
                "  if (+0) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  if ('a' === 'b') { fetch('/api/reports', { method: 'POST' }) }\n"
                "  if (1 !== 1) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  return null\n"
                "}",
            ),
            (
                "destructure_assigned_uncalled_arrow",
                "export function S() { let f: any; ({ f } = { f: () => fetch('/api/reports', { method: 'POST' }) }); return null }",
            ),
            (
                "discarded_returned_closure_from_helper",
                "function make(u: string) { return () => fetch(u, { method: 'POST' }) }\n"
                "export function S() { make('/api/reports'); return null }",
            ),
            (
                "discarded_iife_returning_arrow",
                "export function S() { (() => () => fetch('/api/reports', { method: 'POST' }))(); return null }",
            ),
            (
                "dead_identity_comparison",
                "function dead() { fetch('/api/reports', { method: 'POST' }) }\n"
                "export function S() { return dead === dead }",
            ),
        ]
        for name, src in dead_cases:
            with self.subTest(name=name):
                self.assertEqual(case.screen_calls(src), [])


class Round3PrePushAttackerRegressionsTest(unittest.TestCase):
    """Fail-first regressions for the 5 pre-push local attacker findings on da13d3b1."""

    def assertFailsClosed(self, src: str, *, require_unverifiable: bool = True):
        got = case.screen_calls(src)
        if require_unverifiable:
            self.assertTrue(
                _has_unverifiable(got),
                f"expected UNVERIFIABLE sentinel, got: {got!r}",
            )
        else:
            has_bad = any(
                m == "UNVERIFIABLE" or "/does-not-exist" in u for m, u in got
            )
            self.assertTrue(has_bad, f"expected fail-closed or bad route, got: {got!r}")

    def test_f1_bracket_loaded_array_index_iife_and_callback_sinks(self):
        cases = [
            (
                "numeric_array_index_box_0",
                "export function S(d: any, k: string) {\n"
                "  const F = d[k]\n"
                "  const box = [F]\n"
                "  const G = box[0]\n"
                "  G('fetch(\"/api/does-not-exist\")')()\n"
                "}",
            ),
            (
                "const_array_of_arrow_bracket_constructor",
                "export function S(k: string) {\n"
                "  const fns = [() => {}]\n"
                "  const G = fns[0][k]\n"
                "  G('fetch(\"/api/does-not-exist\")')()\n"
                "}",
            ),
            (
                "anonymous_iife_returning_bracket_loaded",
                "export function S(fn: any, k: string) {\n"
                "  const F = (() => fn[k])()\n"
                "  F('fetch(\"/api/does-not-exist\")')()\n"
                "}",
            ),
            (
                "anonymous_block_iife_returning_bracket_loaded",
                "export function S(fn: any, k: string) {\n"
                "  const F = (() => { return fn[k] })()\n"
                "  F('fetch(\"/api/does-not-exist\")')()\n"
                "}",
            ),
            (
                "string_replace_callback_sink",
                "export function S(fn: any, k: string) {\n"
                "  const F = fn[k]\n"
                "  'x'.replace(/x/, F)\n"
                "}",
            ),
            (
                "queueMicrotask_callback_sink",
                "export function S(fn: any, k: string) {\n"
                "  const F = fn[k]\n"
                "  queueMicrotask(F)\n"
                "}",
            ),
            (
                "addEventListener_callback_sink",
                "export function S(fn: any, k: string) {\n"
                "  const F = fn[k]\n"
                "  window.addEventListener('click', F)\n"
                "}",
            ),
            (
                "array_push_then_index",
                "export function S(fn: any, k: string) {\n"
                "  const F = fn[k]\n"
                "  const box: any[] = []\n"
                "  box.push(F)\n"
                "  const G = box[0]\n"
                "  G('x')()\n"
                "}",
            ),
            (
                "named_fn_in_array_bracket",
                "function noop() {}\n"
                "export function S(k: string) {\n"
                "  const box = [noop]\n"
                "  const G = box[0][k]\n"
                "  G('fetch(\"/api/does-not-exist\")')()\n"
                "}",
            ),
            (
                "jsx_onClick_bracket_loaded",
                "export function S(fn: any, k: string) {\n"
                "  const F = fn[k]\n"
                "  return <button onClick={F}>go</button>\n"
                "}",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_f2_path_span_state_setters_props_and_dynamic_obj(self):
        cases = [
            (
                "useState_setter_slash_literal",
                "import { useState } from 'react'\n"
                "export function S() {\n"
                "  const [id, setId] = useState('1')\n"
                "  setId('1/does-not-exist')\n"
                "  fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "useDraft_setter_slash_literal",
                "import { useDraft } from './session'\n"
                "export function S() {\n"
                "  const [card, setCard] = useDraft('assign-card')\n"
                "  setCard('1/does-not-exist')\n"
                "  fetch(`/api/console/cards/${card.trim()}/assign`, { method: 'POST' })\n"
                "}",
            ),
            (
                "useState_setter_updater_arrow_slash",
                "import { useState } from 'react'\n"
                "export function S() {\n"
                "  const [id, setId] = useState('1')\n"
                "  setId((prev) => prev + '/does-not-exist')\n"
                "  fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "useState_setter_escaped_alias",
                "import { useState } from 'react'\n"
                "export function S() {\n"
                "  const [id, setId] = useState('1')\n"
                "  const mut = setId\n"
                "  mut('1/does-not-exist')\n"
                "  fetch(`/api/console/cards/${id}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "useState_object_setter_slash_prop",
                "import { useState } from 'react'\n"
                "export function S() {\n"
                "  const [st, setSt] = useState({ id: '1' })\n"
                "  setSt({ id: '1/does-not-exist' })\n"
                "  fetch(`/api/console/cards/${st.id}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "jsx_props_dot_cardId_slash",
                "function Confirm(props: { cardId: string }) {\n"
                "  fetch(`/api/console/cards/${props.cardId}/handoff-confirmed`, { method: 'POST' })\n"
                "  return null\n"
                "}\n"
                "export function S() { return <Confirm cardId='1/does-not-exist' /> }",
            ),
            (
                "helper_dynamic_obj_arg_getObj",
                "function getObj() { return { cardId: '1/does-not-exist' } }\n"
                "function go({ cardId }: { cardId: string }) {\n"
                "  fetch(`/api/console/cards/${cardId}/handoff-confirmed`, { method: 'POST' })\n"
                "}\n"
                "export function S() { go(getObj()) }",
            ),
            (
                "const_url_alias_state_setter",
                "import { useDraft } from './session'\n"
                "export function S() {\n"
                "  const [card, setCard] = useDraft('assign-card')\n"
                "  setCard('1/does-not-exist')\n"
                "  const url = `/api/console/cards/${card.trim()}/assign`\n"
                "  fetch(url, { method: 'POST' })\n"
                "}",
            ),
            (
                "const_url_alias_props_dot_cardId",
                "function Confirm(props: { cardId: string }) {\n"
                "  const url = `/api/console/cards/${props.cardId}/handoff-confirmed`\n"
                "  fetch(url, { method: 'POST' })\n"
                "  return null\n"
                "}\n"
                "export function S() { return <Confirm cardId='1/does-not-exist' /> }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_f3_session_import_rejects_non_relative_specifier(self):
        cases = [
            (
                "bare_evil_session",
                "import { useConsoleRead } from 'evil/session'\n"
                "export function S() { const read = useConsoleRead(); read('/api/console/queue') }",
            ),
            (
                "scoped_evil_session",
                "import { useConsoleRead } from '@evil/session'\n"
                "export function S() { const read = useConsoleRead(); read('/api/console/queue') }",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_f4_additional_dom_sinks_and_url_schemes(self):
        cases = [
            ("object_tag", "export function S() { return <object data='/api/does-not-exist' /> }"),
            ("embed_tag", "export function S() { return <embed src='/api/does-not-exist' /> }"),
            ("link_tag", "export function S() { return <link rel='stylesheet' href='/api/does-not-exist' /> }"),
            ("base_tag", "export function S() { return <base href='https://evil.example/' /> }"),
            ("audio_tag", "export function S() { return <audio src='/api/does-not-exist' /> }"),
            ("video_tag", "export function S() { return <video src='/api/does-not-exist' /> }"),
            ("source_tag", "export function S() { return <source src='/api/does-not-exist' /> }"),
            ("button_formAction", "export function S() { return <button formAction='/api/does-not-exist'>go</button> }"),
            ("input_formAction", "export function S() { return <input type='submit' formAction='/api/does-not-exist' /> }"),
            ("dom_parser_ambient", "export function S() { const p = new DOMParser(); return p }"),
            ("appendChild_sink", "export function S(el: any) { document.body.appendChild(el) }"),
            ("append_sink", "export function S(el: any) { document.body.append(el) }"),
            ("prepend_sink", "export function S(el: any) { document.body.prepend(el) }"),
            ("replaceWith_sink", "export function S(el: any) { document.body.replaceWith(el) }"),
            ("replaceChildren_sink", "export function S(el: any) { document.body.replaceChildren(el) }"),
            ("vbscript_anchor", "export function S() { return <a href='vbscript:msgbox(1)'>go</a> }"),
            ("c0_control_javascript_anchor", "export function S() { return <a href={'\\x01javascript:fetch(\"/api/does-not-exist\")'}>go</a> }"),
            ("template_c0_javascript_anchor", "export function S() { return <a href={`\\x01javascript:alert(1)`}>go</a> }"),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)

    def test_f5_direction_a_truthy_or_and_comparison_dead_branches(self):
        dead_cases = [
            (
                "obj_literal_or_rhs",
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { return ({} as any) || <ReleaseAct url='/api/reports' /> }",
            ),
            (
                "jsx_div_or_rhs",
                "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
                "export function S() { return <div /> || <ReleaseAct url='/api/reports' /> }",
            ),
            (
                "loose_eq_and_lt_dead_branches",
                "export function S() {\n"
                "  if (0 == 1) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  if (1 != 1) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  if (1 < 0) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  if (2 <= 1) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  if (0 > 1) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  if (0 >= 1) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  if (null ?? false) { fetch('/api/reports', { method: 'POST' }) }\n"
                "  return null\n"
                "}",
            ),
        ]
        for name, src in dead_cases:
            with self.subTest(name=name):
                self.assertEqual(case.screen_calls(src), [])

        # Soundness check: truthy LHS side effect MUST still be walked (never dropped!)
        lhs_live = (
            "function ReleaseAct({ url }: { url: string }) { fetch(url, { method: 'POST' }); return null }\n"
            "export function S() { return ({ a: fetch('/api/does-not-exist') } as any) || <ReleaseAct url='/api/reports' /> }"
        )
        got = case.screen_calls(lhs_live)
        self.assertIn(("GET", "/api/does-not-exist"), got)
        self.assertNotIn(("POST", "/api/reports"), got)

    def test_f6_aliased_useRef_and_dom_attribute_insertion_sinks(self):
        cases = [
            (
                "aliased_useRef_path_mutation",
                "import { useRef } from 'react'\n"
                "export function S() {\n"
                "  const r = useRef('')\n"
                "  const a = r\n"
                "  a.current = '1/does-not-exist'\n"
                "  fetch(`/api/console/cards/${r.current}/handoff-confirmed`, { method: 'POST' })\n"
                "}",
            ),
            (
                "setAttribute_javascript_href",
                "export function S() {\n"
                "  document.getElementById('a')?.setAttribute('href', 'javascript:fetch(\"/api/console/does-not-exist\")')\n"
                "}",
            ),
            (
                "setAttributeNS_sink",
                "export function S() {\n"
                "  document.getElementById('a')?.setAttributeNS(null, 'href', 'javascript:alert(1)')\n"
                "}",
            ),
            (
                "setAttributeNode_sink",
                "export function S(attr: any) {\n"
                "  document.getElementById('a')?.setAttributeNode(attr)\n"
                "}",
            ),
            (
                "setAttributeNodeNS_sink",
                "export function S(attr: any) {\n"
                "  document.getElementById('a')?.setAttributeNodeNS(attr)\n"
                "}",
            ),
            (
                "insertAdjacentElement_sink",
                "export function S() {\n"
                "  (document.body as any).insertAdjacentElement('beforeend', document.activeElement)\n"
                "}",
            ),
            (
                "insertBefore_sink",
                "export function S(el: any) {\n"
                "  document.body.insertBefore(el, null)\n"
                "}",
            ),
            (
                "replaceChild_sink",
                "export function S(a: any, b: any) {\n"
                "  document.body.replaceChild(a, b)\n"
                "}",
            ),
        ]
        for name, src in cases:
            with self.subTest(name=name):
                self.assertFailsClosed(src, require_unverifiable=True)


if __name__ == "__main__":
    unittest.main()
