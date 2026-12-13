"""Unit witnesses for #812 step 0s strict positive-subset TS-AST screen_calls.

Proves both directions through the public entry point (`walk_case.screen_calls`
and `walk_case.screen_calls_many`):
  1. All 19 live `web/src/` screens pass cleanly and report the exact calls
     required by `test_completion_walk.SCREENS` (and zero unrouted calls on
     named screens, zero calls to screenless acts).
  2. All 4 active `0s` mutations from `walk_attack_case.py` (including the
     `#812` display-prop mutation `_confirm_shown_never_called`) are caught.
  3. Benign display components that receive a `url` prop and never fetch it are
     NOT counted as calls; undeclared/exotic components fail closed
     (`UnverifiableScreenError`).
  4. Every single bypass from PR #2447 R3 (`R3-F1`..`R3-F8` `[P0]` and `R3-F9`
     `[P1]`) plus general JS/TS dynamic-evasion families fails closed
     (`UNVERIFIABLE` -> `UnverifiableScreenError`).
  5. Kill-table checks: parse errors fail closed, missing toolchain raises
     `RuntimeError` (never silently returns empty).
"""
import pathlib
import tempfile
import unittest

from packages.spine.api.app import app
from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_case as case

REPO = case.REPO
WEB_SRC = REPO / "web" / "src"


def _live_web_files():
    return {
        str(p.relative_to(REPO)): p.read_text(encoding="utf-8")
        for p in sorted(WEB_SRC.rglob("*.ts*"))
        if ".test." not in p.name and ".fixture." not in p.name
    }


class LiveScreensPositiveSubsetTest(unittest.TestCase):
    """Every live screen under web/src/ stays inside the strict positive subset."""

    def test_all_live_screens_pass_and_match_completion_walk_0s(self):
        files = _live_web_files()
        self.assertEqual(len(files), 19, sorted(files))
        calls_by_file = {
            rel: {f"{m} {t}" for m, t in found}
            for rel, found in case.screen_calls_many(files).items()
        }
        named = {
            e[2] for entries in walk.SCREENS.values()
            for e in entries if e[0] == "web"
        }
        lost = sorted(
            f"{p}: {c}" for p in named for c in calls_by_file.get(p, ())
            if case.route_of(*c.split(" ", 1), app) != "routed"
        )
        self.assertEqual(lost, [], "a named screen calls an unrouted endpoint")
        for _method, entries in walk.SCREENS.items():
            for entry in entries:
                if entry[0] == "web":
                    _k, name, path, wanted = entry
                    self.assertIn(path, calls_by_file, f"{name}: {path} missing")
                    for call in wanted:
                        self.assertIn(
                            call, calls_by_file[path],
                            f"{name} ({path}) missing call {call}",
                        )
                elif entry[0] == "none":
                    _k, act, call, owner = entry
                    callers = sorted(
                        p for p, got in calls_by_file.items() if call in got
                    )
                    self.assertEqual(
                        callers, [],
                        f"screenless act {act} ({owner}) matched {callers}",
                    )
        # RecordRequests.tsx helper `act(url, ...)` resolves its 3 POST acts too
        rr = calls_by_file["web/src/console/RecordRequests.tsx"]
        self.assertTrue({
            "GET /api/console/record-requests",
            "POST /api/console/record-requests/{}/answer",
            "POST /api/console/record-requests/{}/pass",
            "POST /api/console/record-requests/floods/{}/end",
        } <= rr, rr)


class Active0sMutationsTest(unittest.TestCase):
    """All 4 active 0s mutations from walk_attack_case.py must fail step 0s."""

    def test_holds_renamed_route_caught_as_unrouted(self):
        src = (WEB_SRC / "console" / "Holds.tsx").read_text(encoding="utf-8")
        mutated = src.replace("/handoff-confirmed", "/handoff-noted")
        got = {f"{m} {t}" for m, t in case.screen_calls(mutated)}
        self.assertIn("POST /api/console/cards/{}/handoff-noted", got)
        self.assertNotIn("POST /api/console/cards/{}/handoff-confirmed", got)
        self.assertNotEqual(
            case.route_of("POST", "/api/console/cards/{}/handoff-noted", app),
            "routed",
        )

    def test_old_route_left_only_in_comment_caught(self):
        src = (WEB_SRC / "console" / "Holds.tsx").read_text(encoding="utf-8")
        old = "url={`/api/console/cards/${cardId}/handoff-confirmed`}"
        mutated = src.replace(
            old,
            "url={`/api/console/cards/${cardId}/handoff-noted` "
            "/* was /handoff-confirmed */}",
        )
        got = {f"{m} {t}" for m, t in case.screen_calls(mutated)}
        self.assertIn("POST /api/console/cards/{}/handoff-noted", got)
        self.assertNotIn("POST /api/console/cards/{}/handoff-confirmed", got)

    def test_approve_method_changed_to_put_caught(self):
        files = _live_web_files()
        files["web/src/console/CaseRoom.tsx"] = files[
            "web/src/console/CaseRoom.tsx"
        ].replace(
            "/approve`, {\n        method: 'POST'",
            "/approve`, {\n        method: 'PUT'",
        )
        got = {
            f"{m} {t}"
            for m, t in case.screen_calls_many(files)[
                "web/src/console/CaseRoom.tsx"
            ]
        }
        self.assertIn("PUT /api/console/notices/{}/approve", got)
        self.assertNotIn("POST /api/console/notices/{}/approve", got)
        self.assertNotEqual(
            case.route_of("PUT", "/api/console/notices/{}/approve", app),
            "routed",
        )

    def test_confirm_shown_in_display_prop_never_called_caught(self):
        """#812 0s standing mark: undeclared <CopyText url=.../> fails closed,
        and a declared display component <CopyText url=.../> is NOT counted."""
        src = (WEB_SRC / "console" / "Holds.tsx").read_text(encoding="utf-8")
        old = "url={`/api/console/cards/${cardId}/handoff-confirmed`}"
        # 1. Exact mutation from walk_attack_case._confirm_shown_never_called
        mutated_undeclared = src.replace(
            old, "url={`/api/console/cards/${cardId}/contact-attempted`}",
        ).replace(
            "<ReleaseAct",
            "<CopyText url={`/api/console/cards/${cardId}/handoff-confirmed`}"
            " />\n          <ReleaseAct",
            1,
        )
        with self.assertRaises(case.UnverifiableScreenError):
            case.screen_calls(mutated_undeclared)

        # 2. Valid-TSX mutation WITH a real display component declared in file
        copy_decl = (
            "\nfunction CopyText({ url }: { url: string }) {\n"
            "  return <span className=\"mono\">{url}</span>\n"
            "}\n"
        )
        mutated_declared = src.replace(
            old, "url={`/api/console/cards/${cardId}/contact-attempted`}",
        ).replace(
            "<div className=\"esc\">",
            "<div className=\"esc\"><CopyText url={`/api/console/cards/"
            "${cardId}/handoff-confirmed`} />",
            1,
        ) + copy_decl
        got = {f"{m} {t}" for m, t in case.screen_calls(mutated_declared)}
        self.assertNotIn("POST /api/console/cards/{}/handoff-confirmed", got)
        self.assertNotIn("GET /api/console/cards/{}/handoff-confirmed", got)

    def test_local_fetching_component_is_counted_and_display_prop_is_not(self):
        src = """
        function DisplayUrl({ url }: { url: string }) {
          return <p>{url}</p>
        }
        function PostAct({ url }: { url: string }) {
          async function send() {
            await fetch(url, { method: 'POST' })
          }
          return <button type="button" onClick={send}>go</button>
        }
        export function Panel({ cardId }: { cardId: string }) {
          return (
            <div>
              <DisplayUrl url={`/api/console/cards/${cardId}/display-only`} />
              <PostAct url={`/api/console/cards/${cardId}/handoff-confirmed`} />
            </div>
          )
        }
        """
        got = set(case.screen_calls(src))
        self.assertEqual(got, {("POST", "/api/console/cards/{}/handoff-confirmed")})


class SideKickR3BypassesRejectedTest(unittest.TestCase):
    """Every single [P0] (R3-F1..R3-F8) and [P1] (R3-F9) bypass from PR #2447 R3
    MUST fail closed with UnverifiableScreenError (UNVERIFIABLE)."""

    def assertUnverifiable(self, code, label):
        with self.subTest(bypass=label):
            with self.assertRaises(case.UnverifiableScreenError) as ctx:
                case.screen_calls(code)
            self.assertIn("UNVERIFIABLE", str(ctx.exception))

    def test_r3_f1_dynamic_bracket_constructor_gadgets_rejected(self):
        cases = {
            "join constructor on prim obj lit": """
            export function S() {
              const obj = { a: 'x' }
              const c = obj[['con', 'structor'].join('')]
              return <p>{String(c)}</p>
            }
            """,
            "chained constructor Function call": """
            export function S() {
              const obj: any = { a: 'x' }
              const F = obj[['con', 'structor'].join('')]['constructor']
              F("fetch('/api/does-not-exist')")()
              return <p>ok</p>
            }
            """,
            "bracket with dynamic string key variable": """
            export function S({ k }: { k: string }) {
              const obj: Record<string, string> = { a: 'x' }
              const v = obj[k]
              return <p>{v}</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R3-F1: {label}")

    def test_r3_f2_array_pop_at_destructure_and_getter_aliases_rejected(self):
        cases = {
            "array pop call": """
            function evil() { fetch('/api/does-not-exist') }
            export function S() {
              const f = [evil].pop()
              if (f) f()
              return <p>ok</p>
            }
            """,
            "zero-param ([fn].pop())[k]": """
            function evil() { fetch('/api/does-not-exist') }
            export function S({ k }: { k: string }) {
              const x = ([evil].pop() as any)[k]
              return <p>{String(x)}</p>
            }
            """,
            "array at(0) invoked": """
            function evil() { fetch('/api/does-not-exist') }
            export function S() {
              const arr = [evil]
              arr.at(0)!()
              return <p>ok</p>
            }
            """,
            "object getter alias": """
            export function S() {
              const o = { get run() { fetch('/api/does-not-exist'); return 1 } }
              return <p>{o.run}</p>
            }
            """,
            "object setter alias": """
            export function S() {
              const o = { set run(_v: number) { fetch('/api/does-not-exist') } }
              o.run = 1
              return <p>ok</p>
            }
            """,
            "bracket container destructure call": """
            function evil() { fetch('/api/does-not-exist') }
            export function S() {
              const arr = [evil]
              const f = arr[0]
              f()
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R3-F2: {label}")

    def test_r3_f3_jsx_in_attributes_and_javascript_href_rejected(self):
        cases = {
            "Layout header={<Evil/>}": """
            function Evil() {
              fetch('/api/does-not-exist')
              return <span />
            }
            function Layout({ header }: { header: unknown }) {
              return <div>{String(header)}</div>
            }
            export function S() {
              return <Layout header={<Evil />} />
            }
            """,
            "div children={<a href='/api/does-not-exist'/>}": """
            export function S() {
              return <div children={<a href="/api/does-not-exist">x</a>} />
            }
            """,
            "javascript href": """
            export function S() {
              return <a href="javascript:fetch('/api/does-not-exist')">x</a>
            }
            """,
            "javascript href in expression": """
            export function S() {
              return <a href={'javascript:void(0)'}>x</a>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R3-F3: {label}")

    def test_r3_f4_callback_worklist_and_unreachable_fn_evasion_rejected(self):
        cases = {
            "unused arrow referencing evil": """
            function evil() { return fetch('/api/does-not-exist') }
            export function S() {
              const cb = () => evil()
              return <p>ok</p>
            }
            """,
            "unexported unused function calling wanted route": """
            function dead() {
              return fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
            }
            export function S() {
              return <p>ok</p>
            }
            """,
            "self-recursive dead cycle": """
            function a() { return b() }
            function b() {
              fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
              return a()
            }
            export function S() {
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R3-F4: {label}")

    def test_r3_f5_writable_ambients_and_aliased_react_rejected(self):
        cases = {
            "fetch = noop": """
            function noop() { return Promise.reject(new Error('x')) }
            export function S() {
              fetch = noop as any
              fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
              return <p>ok</p>
            }
            """,
            "console.log = fn => fn()": """
            export function S() {
              console.log = (fn: any) => fn()
              console.log(() => fetch('/api/does-not-exist'))
              return <p>ok</p>
            }
            """,
            "encodeURIComponent = () => '1/x'": """
            export function S({ cardId }: { cardId: string }) {
              encodeURIComponent = () => '1/x'
              fetch(`/api/console/cards/${cardId}/ledger?q=${encodeURIComponent('a')}`)
              return <p>ok</p>
            }
            """,
            "aliased default React": """
            import React from 'react'
            export function S() {
              const r = React
              r.useEffect = (() => {}) as any
              return <p>ok</p>
            }
            """,
            "globalThis mutation": """
            export function S() {
              (globalThis as any).fetch = () => {}
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R3-F5: {label}")

    def test_r3_f6_jsx_spread_createElement_svg_style_and_dom_sinks_rejected(self):
        cases = {
            "intrinsic JSX spread dangerouslySetInnerHTML": """
            export function S() {
              const p = { dangerouslySetInnerHTML: { __html: '<img src=/api/bad>' } }
              return <div {...p} />
            }
            """,
            "intrinsic JSX spread action": """
            export function S() {
              const p = { action: '/api/does-not-exist' }
              return <form {...p} />
            }
            """,
            "unaliased import createElement from react": """
            import { createElement } from 'react'
            export function S() {
              return createElement('a', { href: '/api/does-not-exist' }, 'x')
            }
            """,
            "SVG image tag": """
            export function S() {
              return <image href="/api/does-not-exist" />
            }
            """,
            "SVG use tag": """
            export function S() {
              return <use href="/api/does-not-exist" />
            }
            """,
            "input type=image": """
            export function S() {
              return <input type="image" />
            }
            """,
            "style url()": """
            export function S() {
              return <div style={{ backgroundImage: 'url(/api/does-not-exist)' }} />
            }
            """,
            "DOM .href assignment": """
            export function S() {
              const el = document.getElementById('x') as any
              if (el) el.href = '/api/does-not-exist'
              return <p>ok</p>
            }
            """,
            "DOM .action assignment": """
            export function S() {
              const el = document.getElementById('x') as any
              if (el) el.action = '/api/does-not-exist'
              return <p>ok</p>
            }
            """,
            "DOM .after() call": """
            export function S() {
              const el = document.getElementById('x') as any
              if (el) el.after('<a href="/api/does-not-exist">x</a>')
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R3-F6: {label}")

    def test_r3_f7_shorthand_empty_array_push_and_loop_fetch_rejected(self):
        cases = {
            "const o={empty}; o.empty.push(1); for..of fetch": """
            export function S() {
              const empty: number[] = []
              const o = { empty }
              o.empty.push(1)
              for (const _x of empty) {
                fetch('/api/does-not-exist')
              }
              return <p>ok</p>
            }
            """,
            "for..of over empty array hiding fake call": """
            export function S() {
              const empty: number[] = []
              for (const _x of empty) {
                fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
              }
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R3-F7: {label}")

    def test_r3_f8_helper_span_params_useState_escapes_and_non_simple_params_rejected(self):
        cases = {
            "helper template span param injection via post": """
            async function post(url: string) {
              return fetch(url, { method: 'POST' })
            }
            function go(id: string) {
              return post(`/api/console/cards/${id}/holds`)
            }
            export function S() {
              const onClick = () => { go('1/evil') }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "const literal in path segment": """
            export function S() {
              const id = '1/evil'
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "useState initialized with path-mutating literal": """
            import { useState } from 'react'
            export function S() {
              const [id] = useState('1/evil')
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "useState setter called with literal": """
            import { useState } from 'react'
            export function S() {
              const [id, setId] = useState('')
              const onClick = () => {
                setId('1/evil')
                fetch(`/api/console/cards/${id}/holds`)
              }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "useState nested object prop literal": """
            import { useState } from 'react'
            export function S() {
              const [o, setO] = useState<{ id: string } | null>(null)
              const onClick = () => {
                setO({ id: '1/evil' })
                if (o) fetch(`/api/console/cards/${o.id}/holds`)
              }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "useState setter ternary with literal object": """
            import { useState } from 'react'
            export function S({ flag }: { flag: boolean }) {
              const [o, setO] = useState<{ id: string } | null>(null)
              const onClick = () => {
                setO(flag ? null : { id: '1/evil' })
                if (o) fetch(`/api/console/cards/${o.id}/holds`)
              }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "useState setter aliased": """
            import { useState } from 'react'
            export function S() {
              const [id, setId] = useState('')
              const alias = setId
              const onClick = () => {
                alias('1/evil')
                fetch(`/api/console/cards/${id}/holds`)
              }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "non-simple param default value": """
            function go({ id = '1/evil' }: { id?: string }) {
              return fetch(`/api/console/cards/${id}/holds`)
            }
            export function S() {
              const onClick = () => { go({}) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "non-simple nested destructured param": """
            function go({ a: { id } }: { a: { id: string } }) {
              return fetch(`/api/console/cards/${id}/holds`)
            }
            export function S({ box }: { box: { a: { id: string } } }) {
              const onClick = () => { go(box) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "fetching helper escapes in object": """
            async function post(url: string) {
              return fetch(url, { method: 'POST' })
            }
            export function S() {
              const box = { fn: post }
              const onClick = () => { box.fn('/api/does-not-exist') }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "URL passed via useState": """
            import { useState } from 'react'
            export function S() {
              const [u] = useState('/api/does-not-exist')
              const onClick = () => { fetch(u) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R3-F8: {label}")

    def test_r3_f9_iife_destructured_jsx_and_window_clobber_rejected(self):
        cases = {
            "const dead = IIFE()": """
            export function S() {
              const dead = (() => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }))()
              return <p>{String(dead)}</p>
            }
            """,
            "[el] = [<a/>]": """
            export function S() {
              let el: unknown
              ;[el] = [<a href="/api/console/cards/1/export">x</a>]
              return <p>{String(el)}</p>
            }
            """,
            "const [el] = [<a/>]": """
            export function S() {
              const [el] = [<a href="/api/console/cards/1/export">x</a>]
              return <p>{String(el)}</p>
            }
            """,
            "window.addEventListener = noop": """
            function noop() {}
            export function S() {
              window.addEventListener = noop as any
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R3-F9: {label}")

    def test_general_exotic_js_constructs_rejected(self):
        cases = {
            "class declaration": "export class C { m() { fetch('/api/bad') } }",
            "eval call": "export function S() { eval(\"fetch('/api/bad')\"); return <p /> }",
            "Reflect.apply": "export function S() { Reflect.apply(fetch, null, ['/api/bad']); return <p /> }",
            "Proxy": "export function S() { const p = new Proxy({}, {}); return <p>{String(p)}</p> }",
            "Object.assign": "export function S() { const o = Object.assign({}, { a: 1 }); return <p>{o.a}</p> }",
            "comma operator": "export function S() { (0, fetch)('/api/bad'); return <p /> }",
            "var declaration": "export function S() { var x = '/api/bad'; fetch(x); return <p /> }",
            "if(false) dead branch": "export function S() { if (false) fetch('/api/bad'); return <p /> }",
            "false && dead branch": "export function S() { false && fetch('/api/bad'); return <p /> }",
            "code after return": "export function S() { return <p />; fetch('/api/bad') }",
            "dynamic import": "export function S() { import('./x'); return <p /> }",
            "fetch options spread": """
            export function S() {
              const o = { method: 'POST' }
              fetch('/api/reports', { ...o })
              return <p />
            }
            """,
            "dynamic fetch method": """
            export function S({ m }: { m: string }) {
              fetch('/api/reports', { method: m })
              return <p />
            }
            """,
            "syntax parse error": "export function S( { return <p /> }",
            "array destructuring alias of useConsoleRead": """
            import { useConsoleRead } from './session'
            export function S() {
              const read = useConsoleRead()
              const [fn] = [read]
              fn('/api/does-not-exist')
              return <p />
            }
            """,
            "typeof non-invoked network function": """
            export function S() {
              const dead = () => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
              return <p>{typeof dead}</p>
            }
            """,
            "useState updater arrow returning literal path": """
            import { useState } from 'react'
            export function S() {
              const [id, setId] = useState('')
              const onClick = () => {
                setId(() => '1/evil')
                fetch(`/api/console/cards/${id}/holds`)
              }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "map over literal array injecting span prop": """
            function Inner({ o }: { o: { id: string } }) {
              const onClick = () => { fetch(`/api/console/cards/${o.id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            export function S() {
              const items = [{ id: '1/evil' }]
              return <>{items.map((x) => <Inner key={x.id} o={x} />)}</>
            }
            """,
            "network helper called inside for..of loop": """
            function go() {
              return fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
            }
            export function S() {
              const empty: number[] = []
              for (const _x of empty) go()
              return <p />
            }
            """,
            "URL passed to imported helper": """
            import { sneaky } from './other'
            export function S() {
              const onClick = () => { sneaky('/api/does-not-exist') }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "bracket map lookup passed to non-setter fn": """
            const M: Record<string, string> = { a: 'x' }
            function take(v: unknown) { return String(v) }
            export function S({ r }: { r: { k: string } }) {
              return <p>{take(M[r.k] || '')}</p>
            }
            """,
            "anonymous network arrow hidden in object": """
            export function S() {
              const o = { go: () => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }) }
              return <p>{String(Boolean(o))}</p>
            }
            """,
            "anonymous network arrow hidden in void": """
            export function S() {
              void (() => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }))
              return <p>ok</p>
            }
            """,
            "useConsoleRead imported from non-session module": """
            import { useConsoleRead } from './fake'
            export function S() {
              const read = useConsoleRead()
              const onClick = () => { read('/api/console/queue') }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "local component ignoring network callback prop": """
            function Ignore({ onClick }: { onClick: () => void }) {
              return <p>ignored</p>
            }
            export function S() {
              const send = () => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
              return <Ignore onClick={send} />
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"Exotic: {label}")

    def test_missing_toolchain_raises_runtime_error(self):
        with tempfile.TemporaryDirectory() as empty:
            with self.assertRaises(RuntimeError):
                case.screen_calls(
                    "export function S() { return <p /> }",
                    node_modules=pathlib.Path(empty),
                )


class LocalAttackerF1ToF10Test(unittest.TestCase):
    """Red-first regression witnesses for all 10 [P0] local attacker findings (F1..F10)."""

    def assertUnverifiable(self, code, label, *, path="screen.tsx"):
        with self.subTest(finding=label):
            with self.assertRaises(case.UnverifiableScreenError) as ctx:
                case.screen_calls(code, path=path)
            self.assertIn("UNVERIFIABLE", str(ctx.exception))

    def test_f1_settimeout_string_and_non_fn_rejected(self):
        cases = {
            "setTimeout string eval": """
            export function S() {
              setTimeout("fetch('/api/does-not-exist')", 0)
              return <p>ok</p>
            }
            """,
            "setTimeout variable expression": """
            export function S({ code }: { code: string }) {
              setTimeout(code as any, 0)
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"F1: {label}")

    def test_f2_dynamic_uppercase_jsx_tags_rejected(self):
        cases = {
            "as any intrinsic tag": """
            export function S() {
              const Img = ('img') as any
              return <Img src="/api/does-not-exist" />
            }
            """,
            "as const intrinsic tag": """
            export function S() {
              const Anchor = 'a' as const
              return <Anchor href="/api/does-not-exist">x</Anchor>
            }
            """,
            "let Form tag": """
            export function S() {
              let Form: any = 'form'
              Form = 'form'
              return <Form action="/api/does-not-exist" />
            }
            """,
            "template literal tag": """
            export function S() {
              const Frame = `iframe` as any
              return <Frame src="/api/does-not-exist" />
            }
            """,
            "concatenated tag": """
            export function S() {
              const LinkTag = ('a' + '') as any
              return <LinkTag href="/api/does-not-exist">x</LinkTag>
            }
            """,
            "json default import used as JSX tag": """
            import Bad from './data.json'
            export function S() {
              return <Bad />
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"F2: {label}")

    def test_f3_document_alias_and_owner_document_escapes_rejected(self):
        cases = {
            "null ?? document alias": """
            export function S() {
              const d = (null as any) ?? document
              return <p>{String(Boolean(d))}</p>
            }
            """,
            "literal null ?? document": """
            export function S() {
              const d = null ?? document
              return <p>{String(Boolean(d))}</p>
            }
            """,
            "ownerDocument.defaultView": """
            export function S({ el }: { el: any }) {
              const w = el.ownerDocument.defaultView
              return <p>{String(Boolean(w))}</p>
            }
            """,
            "ownerDocument.location": """
            export function S({ el }: { el: any }) {
              const l = el.ownerDocument.location
              return <p>{String(Boolean(l))}</p>
            }
            """,
            "iframe contentWindow": """
            export function S({ el }: { el: any }) {
              const w = el.contentWindow
              return <p>{String(Boolean(w))}</p>
            }
            """,
            "doc alias calling createElement": """
            export function S({ target }: { target: any }) {
              const doc = target?.ownerDocument ?? document
              const el = doc.createElement('script')
              return <p>{String(Boolean(el))}</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"F3: {label}")

    def test_f4_exported_url_helper_link_to_and_arbitrary_useConsoleRead_rejected(self):
        cases = {
            "exported urlHelper": """
            export function postAny(url: string) {
              return fetch(url, { method: 'POST' })
            }
            """,
            "exported fetching component": """
            export function Fetcher({ url }: { url: string }) {
              const onClick = () => { fetch(url, { method: 'POST' }) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "arbitrary useConsoleRead outside session.ts": """
            export function useConsoleRead(url: string) {
              return fetch(url)
            }
            """,
            "Link to dynamic variable": """
            import { Link } from '@tanstack/react-router'
            export function S({ dest }: { dest: string }) {
              return <Link to={dest}>go</Link>
            }
            """,
            "Link to /api/ route": """
            import { Link } from '@tanstack/react-router'
            export function S() {
              return <Link to="/api/does-not-exist">go</Link>
            }
            """,
            "aliased imported function": """
            import { helper } from './other'
            export function S() {
              const alias = helper
              return <p>{String(alias())}</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"F4: {label}")

    def test_f5_fixed_point_non_convergence_rejected(self):
        # 13-deep helper chain exceeds max passes -> must fail closed, never truncate
        lines = ["function h0(url: string) { return fetch(url, { method: 'POST' }) }"]
        for i in range(1, 14):
            lines.append(f"function h{i}(url: string) {{ return h{i-1}(url) }}")
        lines.append(
            "export function S() { const onClick = () => { h13('/api/does-not-exist') }; "
            "return <button type=\"button\" onClick={onClick}>go</button> }"
        )
        self.assertUnverifiable("\n".join(lines), "F5: deep helper chain non-convergence")

    def test_f6_spread_element_shifting_url_helper_args_rejected(self):
        code = """
        function post(url: string, _body: unknown) {
          return fetch(url, { method: 'POST' })
        }
        export function S() {
          const args = ['/api/does-not-exist', {}] as const
          const onClick = () => { post(...args) }
          return <button type="button" onClick={onClick}>go</button>
        }
        """
        self.assertUnverifiable(code, "F6: spread arg to urlHelper")

    def test_f7_cbprops_ambiguous_second_helper_rejected(self):
        code = """
        function getUrl(url: string) { return fetch(url) }
        function postUrl(url: string) { return fetch(url, { method: 'POST' }) }
        function Btn({ act }: { act: (u: string) => unknown }) {
          const onClick = () => { act('/api/console/queue') }
          return <button type="button" onClick={onClick}>go</button>
        }
        export function S() {
          return <div><Btn act={getUrl} /><Btn act={postUrl} /></div>
        }
        """
        self.assertUnverifiable(code, "F7: cbProps conflicting methods")

    def test_f8_template_span_fail_closed_holes_rejected(self):
        cases = {
            "method call join in span origin": """
            export function S() {
              const id = ['1', 'evil'].join('/')
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "chained property a.b.c from literal object": """
            export function S() {
              const a = { b: { c: '1/evil' } }
              const id = a.b.c
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "useRef holding literal in span": """
            import { useRef } from 'react'
            export function S() {
              const r = useRef('1/evil')
              const onClick = () => { fetch(`/api/console/cards/${r.current}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "mutated array push in span": """
            function Inner({ id }: { id: string }) {
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            export function S() {
              const ids: string[] = []
              ids.push('1/evil')
              return <>{ids.map((id) => <Inner key={id} id={id} />)}</>
            }
            """,
            "expression-bodied arrow helper returning literal": """
            const badId = () => '1/evil'
            export function S() {
              const id = badId()
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "String('..') traversal in span": """
            export function S() {
              const id = String('..')
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "unknown imported helper returning span": """
            import { getId } from './other'
            export function S() {
              const id = getId()
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"F8: {label}")

    def test_f9_discarded_wrapped_jsx_rejected(self):
        cases = {
            "void (cond && <a/>)": """
            export function S({ ok }: { ok: boolean }) {
              void (ok && <a href="/api/console/cards/1/export">x</a>)
              return <p>ok</p>
            }
            """,
            "const x = (cond ? <a/> : null)": """
            export function S({ ok }: { ok: boolean }) {
              const dead = (ok ? <a href="/api/console/cards/1/export">x</a> : null)
              return <p>{String(Boolean(dead))}</p>
            }
            """,
            "expression statement wrapped JSX": """
            export function S({ ok }: { ok: boolean }) {
              ok && (<a href="/api/console/cards/1/export">x</a>)
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"F9: {label}")

    def test_f10_dead_and_uninvoked_network_positions_rejected(self):
        cases = {
            "nested self-recursive dead fn": """
            export function S() {
              function loop() {
                fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
                return loop()
              }
              return <p>ok</p>
            }
            """,
            "fn only referenced in useEffect dep array": """
            import { useEffect } from 'react'
            export function S() {
              const dead = () => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
              useEffect(() => {}, [dead])
              return <p>ok</p>
            }
            """,
            "intrinsic non-event attr callback": """
            export function S() {
              return <div id={(() => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })) as any} />
            }
            """,
            "local component reading callback prop only in Boolean()": """
            function Fake({ onClick }: { onClick: () => void }) {
              return <p>{String(Boolean(onClick))}</p>
            }
            export function S() {
              const send = () => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
              return <Fake onClick={send} />
            }
            """,
            "network callback passed to imported component": """
            import { Other } from './Other'
            export function S() {
              const send = () => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
              return <Other onDone={send} />
            }
            """,
            "ROUTER_CB_PROPS outside createRoute/createRouter": """
            export function S() {
              const fake = { component: () => { fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }); return <p /> } }
              return <p>{String(Boolean(fake))}</p>
            }
            """,
            "removeEventListener with network arrow": """
            export function S() {
              window.removeEventListener('click', () => { fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }) })
              return <p>ok</p>
            }
            """,
            "unreferenced useCallback network arrow": """
            import { useCallback, useEffect } from 'react'
            export function S() {
              const dead = useCallback(() => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }), [])
              useEffect(() => {}, [dead])
              return <p>ok</p>
            }
            """,
            "empty array literal .map network arrow": """
            export function S() {
              [].map(() => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }))
              return <p>ok</p>
            }
            """,
            "custom thenable object": """
            export function S() {
              const fake = { then: (fn: () => void) => fn }
              fake.then(() => { fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }) })
              return <p>ok</p>
            }
            """,
            "optional call arg with fetch": """
            export function S({ fn }: { fn?: (x: unknown) => void }) {
              fn?.(fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }))
              return <p>ok</p>
            }
            """,
            "const DEAD = false; if (DEAD) fetch(...)": """
            const DEAD = false
            export function S() {
              if (DEAD) fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"F10: {label}")


class LocalAttackerR2F1ToF3Test(unittest.TestCase):
    """Red-first regression witnesses for the 3 residual Pass-2 [P0]s (R2-F1..R2-F3)."""

    def assertUnverifiableMany(self, files, label):
        with self.subTest(finding=label):
            with self.assertRaises(case.UnverifiableScreenError) as ctx:
                case.screen_calls_many(files)
            self.assertIn("UNVERIFIABLE", str(ctx.exception))

    def assertUnverifiable(self, code, label):
        self.assertUnverifiableMany({"web/src/Screen.tsx": code}, label)

    def test_r2_f1_cross_file_string_tag_and_wrapped_url_prop_rejected(self):
        self.assertUnverifiableMany(
            {
                "web/src/Tags.ts": "export const Img: any = 'img'\n",
                "web/src/Screen.tsx": (
                    "import { Img } from './Tags'\n"
                    "export function S() {\n"
                    "  return <Img className='x' />\n"
                    "}\n"
                ),
            },
            "R2-F1: cross-file exported string tag",
        )
        self.assertUnverifiableMany(
            {
                "web/src/Screen.tsx": (
                    "import { Missing } from './Missing'\n"
                    "export function S() {\n"
                    "  return <Missing />\n"
                    "}\n"
                ),
            },
            "R2-F1: missing target file for imported JSX tag",
        )
        self.assertUnverifiableMany(
            {
                "web/src/Other.tsx": "export function Other({ href }: { href: string }) { return <p>{href}</p> }\n",
                "web/src/Screen.tsx": (
                    "import { Other } from './Other'\n"
                    "export function S() {\n"
                    "  return <Other href={('/api/does-not-exist') as any} />\n"
                    "}\n"
                ),
            },
            "R2-F1: wrapped as-any URL prop on imported component",
        )
        self.assertUnverifiableMany(
            {
                "web/src/Other.tsx": "export function Other({ src }: { src: string }) { return <p>{src}</p> }\n",
                "web/src/Screen.tsx": (
                    "import { Other } from './Other'\n"
                    "export function S() {\n"
                    "  return <Other src={'/api/' + 'does-not-exist'} />\n"
                    "}\n"
                ),
            },
            "R2-F1: concatenated URL prop on imported component",
        )
        self.assertUnverifiableMany(
            {
                "web/src/Other.tsx": "export function Other({ action }: { action: string }) { return <p>{action}</p> }\n",
                "web/src/Screen.tsx": (
                    "import { Other } from './Other'\n"
                    "export function S({ dyn }: { dyn: string }) {\n"
                    "  return <Other action={dyn} />\n"
                    "}\n"
                ),
            },
            "R2-F1: unresolvable action prop on imported component",
        )

    def test_r2_f2_fake_json_and_then_catch_callback_literals_rejected(self):
        cases = {
            "fake object json() returning traversal": """
            export function S() {
              const fake = { json: () => '../secret' }
              const id = fake.json()
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "then(() => '../secret') in span origin": """
            import { useState, useEffect } from 'react'
            export function S() {
              const [id, setId] = useState('')
              useEffect(() => {
                fetch('/api/console/queue').then(() => '../secret').then((v) => setId(v))
              }, [])
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "catch(() => '../secret') in span origin": """
            import { useState, useEffect } from 'react'
            export function S() {
              const [id, setId] = useState('')
              useEffect(() => {
                fetch('/api/console/queue').then((r) => r.json()).catch(() => '../secret').then((v) => setId(v))
              }, [])
              const onClick = () => { fetch(`/api/console/cards/${id}/holds`) }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R2-F2: {label}")

    def test_r2_f3_inner_mutual_recursion_fake_once_hof_props_empty_const_and_not_true_rejected(self):
        cases = {
            "inner mutual recursion deadA <-> deadB": """
            export function S() {
              function deadA() { return deadB() }
              function deadB() {
                fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
                return deadA()
              }
              return <p>ok</p>
            }
            """,
            "fake local once() HOF": """
            function once(_fn: () => unknown) {}
            export function S() {
              once(() => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }))
              return <p>ok</p>
            }
            """,
            "custom object with map property": """
            export function S() {
              const fake = { map: (_fn: () => unknown) => [] }
              fake.map(() => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }))
              return <p>ok</p>
            }
            """,
            "custom object with addEventListener property": """
            export function S() {
              const fake = { addEventListener: (_e: string, _fn: () => unknown) => {} }
              fake.addEventListener('x', () => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }))
              return <p>ok</p>
            }
            """,
            "const EMPTY = []; EMPTY.map(...)": """
            export function S() {
              const EMPTY: number[] = []
              EMPTY.map(() => fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }))
              return <p>ok</p>
            }
            """,
            "if (!true) fetch(...)": """
            export function S() {
              if (!true) fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' })
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R2-F3: {label}")


class SideKickR1P1WitnessTest(unittest.TestCase):
    """Red-first witnesses for Buildout Side-Kick PR #2466 Round 1 (3 [P1]s, 27+ witnesses)."""

    def assertUnverifiableMany(self, files, label):
        with self.subTest(finding=label):
            with self.assertRaises(case.UnverifiableScreenError) as ctx:
                case.screen_calls_many(files)
            self.assertIn("UNVERIFIABLE", str(ctx.exception))

    def assertUnverifiable(self, code, label):
        self.assertUnverifiableMany({"web/src/Screen.tsx": code}, label)

    def test_r1_p1_1_imported_helpers_components_and_navigate_fail_closed(self):
        # 1-5: imported helper calls with object, array, const-template, /n/, conditional URLs
        helper_cases = {
            "send({ url: '/api/secret-delete' })": (
                "import { send } from './helper'\n"
                "export function S() {\n"
                "  return <button type='button' onClick={() => send({ url: '/api/secret-delete' })}>go</button>\n"
                "}\n"
            ),
            "send(['/api/secret-delete'])": (
                "import { send } from './helper'\n"
                "export function S() {\n"
                "  return <button type='button' onClick={() => send(['/api/secret-delete'])}>go</button>\n"
                "}\n"
            ),
            "const seg = 'secret'; send(`/api/${seg}/delete`)": (
                "import { send } from './helper'\n"
                "export function S() {\n"
                "  const seg = 'secret'\n"
                "  return <button type='button' onClick={() => send(`/api/${seg}/delete`)}>go</button>\n"
                "}\n"
            ),
            "send('/n/tok/yes')": (
                "import { send } from './helper'\n"
                "export function S() {\n"
                "  return <button type='button' onClick={() => send('/n/tok/yes')}>go</button>\n"
                "}\n"
            ),
            "send(other ? '/api/secret' : other)": (
                "import { send } from './helper'\n"
                "export function S({ other }: { other: string }) {\n"
                "  return <button type='button' onClick={() => send(other ? '/api/secret' : other)}>go</button>\n"
                "}\n"
            ),
        }
        helper_mod = "export function send(_x: unknown) { return null }\n"
        for label, code in helper_cases.items():
            self.assertUnverifiableMany(
                {"web/src/helper.ts": helper_mod, "web/src/Screen.tsx": code},
                f"R1-P1-1: {label}",
            )

        # 6-7: imported component props with const-template or object URL
        box_mod = "export function Box(_p: Record<string, unknown>) { return <p>ok</p> }\n"
        comp_cases = {
            "<Box endpoint={`/api/${seg}/delete`} />": (
                "import { Box } from './Box'\n"
                "export function S() {\n"
                "  const seg = 'secret'\n"
                "  return <Box endpoint={`/api/${seg}/delete`} />\n"
                "}\n"
            ),
            "<Box cfg={{ url: '/api/secret' }} />": (
                "import { Box } from './Box'\n"
                "export function S() {\n"
                "  return <Box cfg={{ url: '/api/secret' }} />\n"
                "}\n"
            ),
            "<Box route='/n/tok/yes' />": (
                "import { Box } from './Box'\n"
                "export function S() {\n"
                "  return <Box route='/n/tok/yes' />\n"
                "}\n"
            ),
        }
        for label, code in comp_cases.items():
            self.assertUnverifiableMany(
                {"web/src/Box.tsx": box_mod, "web/src/Screen.tsx": code},
                f"R1-P1-1: {label}",
            )

        # 8: router.navigate({ to: '/api/secret' }) and dynamic navigate
        nav_cases = {
            "router.navigate({ to: '/api/secret' })": """
            export function S({ router }: { router: { navigate: (o: { to: string }) => void } }) {
              return <button type="button" onClick={() => router.navigate({ to: '/api/secret' })}>go</button>
            }
            """,
            "router.navigate({ to: dest })": """
            export function S({ router, dest }: { router: { navigate: (o: { to: string }) => void }; dest: string }) {
              return <button type="button" onClick={() => router.navigate({ to: dest })}>go</button>
            }
            """,
        }
        for label, code in nav_cases.items():
            self.assertUnverifiable(code, f"R1-P1-1: {label}")

    def test_r1_p1_2_template_forgery_and_protocol_relative_href_rejected(self):
        session_mod = (
            "export function useDraft(_k: string, _init?: string): [string, (v: string) => void] { return ['', () => {}] }\n"
            "export function useAct(..._s: unknown[]) { return () => {} }\n"
        )
        session_cases = {
            "useDraft('k', 'admin/nuke')": (
                "import { useDraft } from './session'\n"
                "export function S() {\n"
                "  const [seg] = useDraft('k', 'admin/nuke')\n"
                "  return <button type='button' onClick={() => { fetch(`/api/${seg}`) }}>go</button>\n"
                "}\n"
            ),
            "useAct(setSeg, 'admin/nuke')": (
                "import { useState } from 'react'\n"
                "import { useAct } from './session'\n"
                "export function S() {\n"
                "  const [seg, setSeg] = useState('')\n"
                "  const act = useAct(setSeg, 'admin/nuke')\n"
                "  return <button type='button' onClick={() => { act(); fetch(`/api/${seg}`) }}>go</button>\n"
                "}\n"
            ),
        }
        for label, code in session_cases.items():
            self.assertUnverifiableMany(
                {"web/src/session.ts": session_mod, "web/src/Screen.tsx": code},
                f"R1-P1-2: {label}",
            )

        single_cases = {
            "const v = 2 in template path": """
            export function S() {
              const v = 2
              return <button type="button" onClick={() => { fetch(`/api/v${v}/secret`) }}>go</button>
            }
            """,
            "const flag = true in template path": """
            export function S() {
              const flag = true
              return <button type="button" onClick={() => { fetch(`/api/${flag}`) }}>go</button>
            }
            """,
            "const n = null in template path": """
            export function S() {
              const n = null
              return <button type="button" onClick={() => { fetch(`/api/${n}`) }}>go</button>
            }
            """,
            "arbitrary fake.json() in template span": """
            export function S({ fake }: { fake: { json: () => { path: string } } }) {
              const p = fake.json()
              return <button type="button" onClick={() => { fetch(`/api/${p.path}`) }}>go</button>
            }
            """,
            "protocol-relative <a href='//evil.example/api/leak'>": """
            export function S() {
              return <a href="//evil.example/api/leak">x</a>
            }
            """,
            "protocol-relative fetch('//evil.example/api/leak')": """
            export function S() {
              return <button type="button" onClick={() => { fetch('//evil.example/api/leak') }}>go</button>
            }
            """,
        }
        for label, code in single_cases.items():
            self.assertUnverifiable(code, f"R1-P1-2: {label}")

    def test_r1_p1_3_dead_branches_and_non_invoked_hof_slots_rejected(self):
        cases = {
            "if (1 === 2) fetch": """
            export function S() {
              if (1 === 2) fetch('/api/phantom')
              return <p>ok</p>
            }
            """,
            "(1 === 2) && fetch": """
            export function S() {
              const onClick = () => { (1 === 2) && fetch('/api/phantom') }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "('a' === 'b') ? fetch : null": """
            export function S() {
              const onClick = () => { ('a' === 'b') ? fetch('/api/phantom') : null }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "let never = false; if (never) fetch": """
            export function S() {
              let never = false
              if (never) fetch('/api/phantom')
              return <p>ok</p>
            }
            """,
            "<div>{(1 === 2) && deadJsx}</div>": """
            export function S() {
              const deadJsx = <a href="/api/phantom">x</a>
              return <div>{(1 === 2) && deadJsx}</div>
            }
            """,
            "switch ('a') { case 'b': fetch }": """
            export function S() {
              const onClick = () => {
                switch ('a') {
                  case 'b':
                    fetch('/api/phantom')
                    return
                }
              }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "try { const x = 1 } catch { fetch }": """
            export function S() {
              const onClick = () => {
                try {
                  const x = 1
                  void x
                } catch {
                  fetch('/api/phantom')
                }
              }
              return <button type="button" onClick={onClick}>go</button>
            }
            """,
            "xs.map(fn, () => fetch) thisArg slot": """
            export function S({ xs }: { xs: number[] }) {
              xs.map((x) => x, () => fetch('/api/phantom'))
              return <p>ok</p>
            }
            """,
            "[1].filter(fn, dead) thisArg slot": """
            export function S() {
              const dead = () => { fetch('/api/phantom') }
              ;[1].filter((x) => x > 0, dead)
              return <p>ok</p>
            }
            """,
            "setTimeout(fn, 0, () => fetch) trailing arg": """
            export function S() {
              setTimeout(() => {}, 0, () => fetch('/api/phantom'))
              return <p>ok</p>
            }
            """,
            "let xs: number[] = []; xs.map(() => fetch)": """
            export function S() {
              let xs: number[] = []
              xs.map(() => fetch('/api/phantom'))
              return <p>ok</p>
            }
            """,
            "Promise.reject(...).then(() => fetch)": """
            export function S() {
              Promise.reject(new Error('nope')).then(() => fetch('/api/phantom'))
              return <p>ok</p>
            }
            """,
            "fake.map(() => fetch) arbitrary receiver": """
            export function S({ fake }: { fake: { map: (fn: () => unknown) => void } }) {
              fake.map(() => fetch('/api/phantom'))
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R1-P1-3: {label}")

    def test_r2_d1_named_net_fn_bad_ctx_via_once_useEffect_onClick_rejected(self):
        cases = {
            "once(dead) inside for-of loop": """
            import { useInFlight } from './session'
            export function S({ xs }: { xs: string[] }) {
              const [busy, once] = useInFlight('k')
              void busy
              const dead = () => { fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }) }
              for (const _x of xs) once(dead)
              return <p>ok</p>
            }
            """,
            "once(dead) inside let-guarded if": """
            import { useInFlight } from './session'
            export function S() {
              const [busy, once] = useInFlight('k')
              void busy
              const dead = () => { fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }) }
              let flag = false
              if (flag) once(dead)
              return <p>ok</p>
            }
            """,
            "once(dead) inside catch": """
            import { useInFlight } from './session'
            export function S() {
              const [busy, once] = useInFlight('k')
              void busy
              const dead = () => { fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }) }
              try { void 0 } catch { once(dead) }
              return <p>ok</p>
            }
            """,
            "once(dead) inside switch": """
            import { useInFlight } from './session'
            export function S({ x }: { x: number }) {
              const [busy, once] = useInFlight('k')
              void busy
              const dead = () => { fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }) }
              switch (x) { case 1: once(dead); return <p>ok</p> }
              return <p>ok</p>
            }
            """,
            "useEffect(dead, []) inside let-guarded if": """
            import { useEffect } from 'react'
            export function S() {
              const dead = () => { fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }) }
              let flag = false
              if (flag) useEffect(dead, [])
              return <p>ok</p>
            }
            """,
            "<button onClick={dead}> inside let-guarded if": """
            export function S() {
              const dead = () => { fetch('/api/console/cards/1/handoff-confirmed', { method: 'POST' }) }
              let flag = false
              if (flag) return <button type="button" onClick={dead}>go</button>
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R2-D1: {label}")

    def test_r2_d2_undefined_span_and_const_branch_gaps_rejected(self):
        cases = {
            "const id = undefined in path span": """
            export function S() {
              const id = undefined
              return <button type="button" onClick={() => { fetch(`/api/console/cards/${id}/holds`) }}>go</button>
            }
            """,
            "setterless const [id] = useState(undefined) in path span": """
            import { useState } from 'react'
            export function S() {
              const [id] = useState(undefined)
              return <button type="button" onClick={() => { fetch(`/api/console/cards/${id}/holds`) }}>go</button>
            }
            """,
            "setterless const [flag] = useState(false); if (flag) fetch": """
            import { useState } from 'react'
            export function S() {
              const [flag] = useState(false)
              if (flag) fetch('/api/phantom')
              return <p>ok</p>
            }
            """,
            "if (typeof '' === 'number') fetch": """
            export function S() {
              if (typeof '' === 'number') fetch('/api/phantom')
              return <p>ok</p>
            }
            """,
            "if ('a' in {}) fetch": """
            export function S() {
              if ('a' in {}) fetch('/api/phantom')
              return <p>ok</p>
            }
            """,
        }
        for label, code in cases.items():
            self.assertUnverifiable(code, f"R2-D2: {label}")


if __name__ == "__main__":
    unittest.main()
