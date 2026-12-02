"""THE COMPLETION WALK, ATTACKED (#640; #812, the cure of its marks 21 and
24): rows R1 and 0s say only what they read.

`TheParseReadsOnlyWhatAFetchReceives` is one table over
`walk_case.screen_calls` (and its wide reading, `walk_case.route_literals`),
no database: each form the narrow read admits as a crafted source, each
over-admission the old read made as another, and (round two) each family a
literal can be lost by on its way to a fetch (a write after its binding,
a binding that shadows it, text that is no code, an element that may
replace its prop, options whose method cannot be read, a helper, hook or
fetch that is not the one it seems), each row asserting its whole list.
`TheScreensStepAlone` and `TheStrangerStepAlone` drive steps 0s and R1's
own code alone, no database: 0s on the tree with one screen's text changed
in memory, R1 on a stand-in app over each door a stranger knocks on.
`TheRefusalHeldToTheWalksOwnWords` is one table over
`test_completion_walk.refusal_faults`, no database: the product's own
refused page, sound and broken each way a refusal can show her report.
`TheCureOf812Attacked` runs the whole walk once with one break on each step
the cure changed, neither masking the other: R1's refused contest answers
the refused page's exact bytes and writes her contest anyway; 0s's screen
names an act the result calls screenless only in a display literal. What
the attack modules share is in `walk_attack_case.py`, imported, never
retyped. Every route a crafted source names is fictional.
"""
import pathlib
import unittest
from types import SimpleNamespace
from unittest import mock

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.testclient import TestClient

from packages.spine.api import app as api
from packages.spine.api import receipt_door as door
from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_case as case
from packages.spine.tests.walk_attack_case import (
    walk_under, during, Breaks, _read_text, _door_read, HER_STATUS)

# ── the parse: one table, no database ──────────────────────────────────────
#: A helper and a component that passes its `url` prop to it (the Holds
#: and Dispatch shapes).
_HELPER = """
async function post(url: string, body: unknown,
                    answer: (r: Response) => Response) {
  const r = answer(await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }))
}
function ReleaseAct(
  { id, url, label }:
  { id: string; url: string; label: string
    onActed: () => void },
) {
  const [sending, once] = useInFlight(url)
  async function release() {
    await post(url, { reason: id }, 'the act was refused', (r) => r)
  }
  return <button onClick={() => once(release)}>{label}</button>
}
"""
#: ...and a second helper with another method, and a component that passes
#: its `url` prop to that one.
_HELPERS = _HELPER + """
async function remove(url: string) {
  await fetch(url, { method: 'DELETE' })
}
function Gone({ url }: { url: string }) {
  remove(url)
  return null
}
"""

#: The console's read hook, imported as every screen imports it.
_HOOK = "import { useConsoleRead } from './session'\n"

#: (row, source, its whole list of calls): each form decision 3 admits.
POSITIVE = [
    ("a literal as fetch's first argument, no options: GET",
     "export function A() {\n  fetch('/api/walk/a')\n}\n",
     [("GET", "/api/walk/a")]),
    ("a multi-line fetch with its own options and a query",
     "async function B({ id }: { id: string }) {\n"
     "  const r = await fetch(\n    `/api/walk/b/${id}?x=${id}`,\n"
     "    {\n      method: 'POST',\n"
     "      body: JSON.stringify({ method: 'DELETE' }),\n    },\n  )\n}\n",
     [("POST", "/api/walk/b/{}")]),
    ("a literal through the read hook bound in its scope: GET",
     _HOOK + "function C({ id }: { id: string }) {\n"
     "  const read = useConsoleRead()\n"
     "  useEffect(() => {\n    read(`/api/walk/c/${id}`)\n  }, [read])\n}\n",
     [("GET", "/api/walk/c/{}")]),
    ("two helpers, each literal with its own helper's method",
     _HELPERS + "function D() {\n  post('/api/walk/d', {}, 'no', (r) => r)\n"
     "  remove('/api/walk/e')\n}\n",
     [("POST", "/api/walk/d"), ("DELETE", "/api/walk/e")]),
    ("a const fetched in a nested function (the Escalations shape)",
     "function E({ e }: { e: Row }) {\n"
     "  const route = `/api/walk/f/${e.id}/resolve`\n"
     "  const [sending, once] = useInFlight(route)\n"
     "  async function close() {\n    const r = answer(await fetch(\n"
     "      route,\n      {\n        method: 'POST',\n"
     "        body: JSON.stringify({ reason }),\n      },\n    ))\n  }\n}\n",
     [("POST", "/api/walk/f/{}/resolve")]),
    ("a const ternary through the read hook (the Ledger shape)",
     _HOOK + "function F({ id }: { id: string }) {\n"
     "  const consoleRead = useConsoleRead()\n  useEffect(() => {\n"
     "    const url = cutoff === null\n      ? `/api/walk/g/${id}/ledger`\n"
     "      : `/api/walk/g/${id}/ledger/as-recorded?before=${cutoff}`\n"
     "    consoleRead(url)\n  }, [cutoff])\n}\n",
     [("GET", "/api/walk/g/{}/ledger"),
      ("GET", "/api/walk/g/{}/ledger/as-recorded")]),
    ("a const on its own line passed to a helper in a nested function "
     "(the Dispatch shape)",
     _HELPER + "function G({ a }: { a: Row }) {\n  const url =\n"
     "    `/api/walk/h/${a.id}/acknowledge`\n"
     "  async function acknowledge() {\n"
     "    await post(url, {}, 'refused', (r) => r)\n  }\n}\n",
     [("POST", "/api/walk/h/{}/acknowledge")]),
    ("a url prop on its own line, comments between props, self-closing, on "
     "a component of the file whose typed, destructured props cross lines "
     "(the Holds shape)",
     _HELPER + "export function H({ cardId }: { cardId: string }) {\n"
     "  return (\n    <ReleaseAct\n      id={`confirm-${cardId}`}\n"
     "      // the act's own route\n"
     "      url={`/api/walk/i/${cardId}/handoff-confirmed`}\n"
     "      /* its label */\n      label=\"Hold to confirm\"\n    />\n  )\n}\n",
     [("POST", "/api/walk/i/{}/handoff-confirmed")]),
    ("a component that passes its url prop to the other helper",
     _HELPERS + "export function I() {\n"
     "  return <Gone url={'/api/walk/ii'} />\n}\n",
     [("DELETE", "/api/walk/ii")]),
    ("an <a> link's href: GET",
     "export function J({ id }: { id: string }) {\n"
     "  return <a\n    className=\"x\"\n"
     "    href={`/api/walk/j/${id}/export`}\n  >Export</a>\n}\n",
     [("GET", "/api/walk/j/{}/export")]),
]

#: (row, source, its whole list of calls): each over-admission of the old
#: read (issue 812's charge, "What the check found"), each red on it.
NEGATIVE = [
    ("a url prop on a display component defined in the same file",
     _HELPERS + "function CopyText({ url }: { url: string }) {\n"
     "  return <code>{url}</code>\n}\n"
     "export function K({ cardId }: { cardId: string }) {\n  return (<>\n"
     "    <CopyText url={`/api/walk/k/${cardId}/handoff-confirmed`} />\n"
     "    <ReleaseAct id=\"x\" label=\"Hold\"\n"
     "      url={`/api/walk/k/${cardId}/contact-attempted`} />\n  </>)\n}\n",
     [("POST", "/api/walk/k/{}/contact-attempted")]),
    ("a url prop on a component imported from another file",
     "import { Shown } from './Shown'\n" + _HELPERS
     + "export function L() {\n  return <Shown url={'/api/walk/l'} />\n}\n",
     []),
    ("every url prop given the last helper's method",
     _HELPERS + "export function M() {\n"
     "  return <ReleaseAct id=\"m\" label=\"Hold\" url={'/api/walk/m'} />\n"
     "}\n",
     [("POST", "/api/walk/m")]),
    ("an href on an element that is not a link",
     "export function N() {\n"
     "  return <button href={'/api/walk/n'}>Go</button>\n}\n",
     []),
    ("a literal bound in one function, a name spelled the same fetched in "
     "another",
     "function O() {\n  const url = '/api/walk/o'\n  return url\n}\n"
     "function O2(url: string) {\n  return fetch(url)\n}\n"
     "function O3() {\n  return fetch(url)\n}\n",
     []),
    ("a read hook's name reused as another function's parameter",
     _HOOK + "function P() {\n  const read = useConsoleRead()\n"
     "  read('/api/walk/p')\n}\n"
     "function Q(read: (u: string) => void) {\n  read('/api/walk/q')\n}\n",
     [("GET", "/api/walk/p")]),
    ("a route literal in a later statement, in JSX, after a fetched "
     "binding",
     "function R() {\n  const url = '/api/walk/r'\n  fetch(url)\n"
     "  return <p>{'/api/walk/s'}</p>\n}\n",
     [("GET", "/api/walk/r")]),
    ("a function that never fetches, before one that does",
     "function show(url: string) {\n  return url\n}\n"
     "function get(url: string) {\n  return fetch(url)\n}\n"
     "export function S() {\n  show('/api/walk/t')\n"
     "  get('/api/walk/u')\n}\n",
     [("GET", "/api/walk/u")]),
    ("prefetch( and another value's fetch(",
     "function T() {\n  prefetch('/api/walk/v')\n"
     "  cache.fetch('/api/walk/vv')\n}\n",
     []),
    ("a method: inside the request's body",
     "function U() {\n  fetch('/api/walk/w', {\n"
     "    body: JSON.stringify({ method: 'DELETE' }),\n  })\n}\n",
     [("GET", "/api/walk/w")]),
    ("options passed as a name",
     "function V(opts: RequestInit) {\n  fetch('/api/walk/x', opts)\n}\n",
     []),
    ("options spread without their own method:",
     "function V2(opts: RequestInit) {\n"
     "  fetch('/api/walk/x2', { ...opts })\n}\n",
     []),
    ("a let reassigned before its fetch",
     "function W() {\n  let url = '/api/walk/y'\n  url = '/api/walk/z'\n"
     "  fetch(url)\n}\n",
     []),
    ("a nested function's parameter that shadows the bound name",
     "function X() {\n  const url = '/api/walk/aa'\n"
     "  const go = (url: string) => fetch(url, { method: 'DELETE' })\n"
     "  return go\n}\n",
     []),
    ("a fetch the file binds itself",
     "function Y() {\n  const fetch = (u: string) => u\n"
     "  fetch('/api/walk/cc')\n}\n",
     []),
    ("a function whose fetch of its url sits in a nested function",
     "function later(url: string) {\n"
     "  return () => fetch(url, { method: 'PATCH' })\n}\n"
     "export function Y2() {\n  later('/api/walk/la')\n}\n",
     []),
]

#: (row, source, its whole list of calls): limits of the narrow read
#: itself, which the old read did not admit either.
LIMITS = [
    ("a let, even one never written",
     "function W2() {\n  let url = '/api/walk/lt'\n  fetch(url)\n}\n",
     []),
    ("a component that fetches another url than its own prop",
     "function Shows({ url }: { url: string }) {\n"
     "  const go = (url: string) => fetch(url, { method: 'DELETE' })\n"
     "  return <code onClick={() => go('/api/walk/sx')}>{url}</code>\n}\n"
     "export function Y3() {\n  return <Shows url={'/api/walk/sh'} />\n}\n",
     []),
]

#: (row, source, every literal read wide): the two checks that read wide.
WIDE = [
    ("a screenless route assembled by +",
     "const x = '/api/walk/' + cardId + '/corrections'\n",
     ["/api/walk/{}/corrections"]),
    ("a template, its query cut",
     "const x = `/api/walk/${a}/b?c=${d}`\n", ["/api/walk/{}/b"]),
    ("a route offered only in a display prop",
     "export function Z() {\n  return <CopyText url={'/api/walk/ee'} />\n}\n",
     ["/api/walk/ee"]),
    ("a route in a comment is no literal",
     "// fetch('/api/walk/ff')\n/* '/api/walk/gg' */\nconst y = 1\n", []),
    ("a route an arrow returns",
     "const r = (id: string) => '/api/walk/ar/' + id\n",
     ["/api/walk/ar/{}"]),
    ("calls and members as operands",
     "const p = route(id) + '/api/walk/hh/' + a.b + `/x/${c}`\n",
     ["{}/api/walk/hh/{}/x/{}"]),
]


# ── round two (#812): each family a literal can be lost by on its way to a
# fetch, one row per form; every row is no call, unless READ says it is ──
#: A helper with one fetch of its url, for the rows below.
_H2 = """
async function post(url: string, body: unknown) {
  const r = await fetch(url, {
    method: 'POST',
    body: JSON.stringify(body),
  })
  return r
}
"""
_FETCH2 = "  const r = await fetch(url, {"


def _helper_with(line):
    """The helper with one line before its one fetch, and a call of it."""
    return (_H2.replace(_FETCH2, line + "\n" + _FETCH2)
            + "export function A() {\n  post('/api/walk/a', {})\n}\n")


#: A component that passes its url prop to that helper.
_ACT2 = (_H2 + "function Act({ url }: { url: string }) {\n"
         "  async function go() {\n    await post(url, {})\n  }\n"
         "  return <button onClick={go}>Go</button>\n}\n")


def _act_with(line):
    """The component with one line before its nested call, and a use."""
    return (_ACT2.replace("  async function go",
                          line + "\n  async function go")
            + "export function B() {\n  return <Act url={'/api/walk/b'} />\n}"
            "\n")


def _shadow(inner):
    """A const bound to a literal, and `inner` in its scope, whose own
    binding of `url` is what the fetch receives."""
    return ("export function C(list: string[], o: Record<string, string>) {\n"
            "  const url = '/api/walk/c'\n" + inner + "\n}\n")


#: (family, row, source): nothing the code as written hands on reaches a
#: fetch unchanged, or its method cannot be read; the whole list is [].
UNREAD = [
    # ── each binding the read relies on, written after it is bound ──
    ("write", "a helper's url, by =", _helper_with(
        "  url = url.replace('a', 'b')")),
    ("write", "a helper's url, by +=", _helper_with("  url += '/other'")),
    ("write", "a helper's url, by ??=", _helper_with("  url ??= '/other'")),
    ("write", "a helper's url, by ||= on a line of its own", _helper_with(
        "  url ||=\n    '/other'")),
    ("write", "a helper's url, by ++", _helper_with("  url++")),
    ("write", "a helper's url, by a prefix --", _helper_with("  --url")),
    ("write", "a helper's url, destructured from an array", _helper_with(
        "  ;[url] = ['/other']")),
    ("write", "a helper's url, destructured from an object", _helper_with(
        "  ;({ url } = { url: '/other' })")),
    ("write", "a helper's url, in parentheses", _helper_with(
        "  ;(url) = '/other'")),
    ("write", "a helper's url, as a for...of target", _helper_with(
        "  for (url of ['/other']) {}")),
    ("write", "a helper's url, as a for...in target", _helper_with(
        "  for (url in { x: 1 }) {}")),
    ("write", "a helper's url, by a non-null assignment", _helper_with(
        "  url! = '/other'")),
    ("write", "a component's url prop, by =", _act_with(
        "  url = '/api/walk/other'")),
    ("write", "a component's url prop, by +=", _act_with("  url += '/x'")),
    ("write", "the helper's own name, rebound",
     _helper_with("") + "post = async (u: string) => u\n"),
    ("write", "the component's own name, rebound",
     _act_with("") + "Act = function Shown() { return null }\n"),
    ("write", "the global fetch, by name",
     "fetch = (u: string) => u\n"
     "export function D() {\n  fetch('/api/walk/d')\n}\n"),
    ("write", "the global fetch, as a member",
     "window.fetch = (u: string) => u\n"
     "export function E() {\n  fetch('/api/walk/e')\n}\n"),
    ("write", "the global fetch, as a quoted member",
     "globalThis['fetch'] = (u: string) => u\n"
     "export function F() {\n  fetch('/api/walk/f')\n}\n"),
    ("write", "a source that names eval",
     "export function G(code: string) {\n  const url = '/api/walk/g'\n"
     "  eval(code)\n  fetch(url)\n}\n"),
    # ── each binding form that shadows the const ──
    ("shadow", "a for...of const", _shadow(
        "  for (const url of list) {\n    fetch(url, { method: 'POST' })\n"
        "  }")),
    ("shadow", "a for...in let", _shadow(
        "  for (let url in o) {\n    fetch(url, { method: 'POST' })\n  }")),
    ("shadow", "a for head's let", _shadow(
        "  for (let url = list[0]; url; url = '') {\n"
        "    fetch(url, { method: 'POST' })\n  }")),
    ("shadow", "a catch parameter", _shadow(
        "  try {\n    go()\n  } catch (url) {\n"
        "    fetch(url, { method: 'POST' })\n  }")),
    ("shadow", "a catch parameter, destructured", _shadow(
        "  try {\n    go()\n  } catch ({ url }) {\n"
        "    fetch(url, { method: 'POST' })\n  }")),
    ("shadow", "a declarator after another", _shadow(
        "  function inner() {\n    let a = 1, url = list[0]\n"
        "    fetch(url, { method: 'POST' })\n  }")),
    ("shadow", "a declarator with no value, after another", _shadow(
        "  function inner() {\n    let a = 1, url\n"
        "    fetch(url, { method: 'POST' })\n  }")),
    ("shadow", "a destructured declarator", _shadow(
        "  function inner() {\n    const { url } = o\n"
        "    fetch(url, { method: 'POST' })\n  }")),
    ("shadow", "a var in a nested block, hoisted to its function", _shadow(
        "  function inner() {\n    fetch(url, { method: 'POST' })\n"
        "    if (list.length) {\n      var url = list[0]\n    }\n  }")),
    ("shadow", "an object method's parameter", _shadow(
        "  const acts = {\n    go(url: string) {\n"
        "      return fetch(url, { method: 'POST' })\n    },\n  }")),
    ("shadow", "a class method's parameter", _shadow(
        "  class Acts {\n    go(url: string) {\n"
        "      return fetch(url, { method: 'POST' })\n    }\n  }")),
    ("shadow", "a generic function's parameter", _shadow(
        "  function inner<T extends Array<string>>(url: T) {\n"
        "    return fetch(url, { method: 'POST' })\n  }")),
    ("shadow", "an arrow's parameter, before a return type", _shadow(
        "  const go = (url: string): Promise<Response> =>\n"
        "    fetch(url, { method: 'POST' })")),
    ("shadow", "an arrow's one parameter, in a ternary", _shadow(
        "  const go = list.length ? null : url => fetch(url, "
        "{ method: 'POST' })")),
    ("shadow", "a const used before its line", (
        "export function H() {\n  fetch(url, { method: 'POST' })\n"
        "  const url = '/api/walk/h'\n}\n")),
    # ── text, not code ──
    ("text", "a fetch written as JSX text",
     "export function I() {\n  return <pre>fetch('/api/walk/i')</pre>\n}\n"),
    ("text", "a helper call written as JSX text after an element",
     _H2 + "export function J() {\n"
     "  return <>\n    <b>Try</b> post('/api/walk/j', {})\n  </>\n}\n"),
    ("text", "a read hook's call written as JSX text",
     _HOOK + "export function K() {\n  const read = useConsoleRead()\n"
     "  return <p>\n    read('/api/walk/k')\n  </p>\n}\n"),
    ("text", "a url prop written as JSX text",
     _ACT2 + "export function L() {\n"
     "  return <p>Act url={'/api/walk/l'}</p>\n}\n"),
    ("text", "a JSX element that does not close",
     "export function M2() {\n  return <div>\n"
     "    {fetch('/api/walk/m2')}\n}\n"),
    ("text", "a fetch written in a regular expression",
     "export function M(s: string) {\n"
     "  return /[fetch('/api/walk/m')]/.test(s)\n}\n"),
    # ── the element ──
    ("element", "a url prop a later spread may replace",
     _ACT2 + "export function N(over: { url?: string }) {\n"
     "  return <Act url={'/api/walk/n'} {...over} />\n}\n"),
    ("element", "an href a later spread may replace",
     "export function O(over: { href?: string }) {\n"
     "  return <a href={'/api/walk/o'} {...over}>o</a>\n}\n"),
    ("element", "an element that is a member of a component",
     _ACT2 + "export function P() {\n"
     "  return <Act.Shown url={'/api/walk/p'} />\n}\n"),
    ("element", "an href on an element whose name begins with a",
     "export function Q() {\n"
     "  return <abbr href={'/api/walk/q'}>q</abbr>\n}\n"),
    ("element", "a component whose first parameter is its whole props",
     _H2 + "function Act(url: { url: string }) {\n"
     "  post(url, {})\n  return null\n}\n"
     "export function R() {\n  return <Act url={'/api/walk/r'} />\n}\n"),
    ("element", "a component that renames another prop to url",
     _H2 + "function Act({ href: url }: { href: string }) {\n"
     "  post(url, {})\n  return null\n}\n"
     "export function S() {\n  return <Act url={'/api/walk/s'} />\n}\n"),
    ("element", "a component whose url is a nested prop",
     _H2 + "function Act({ link: { url } }: { link: { url: string } }) {\n"
     "  post(url, {})\n  return null\n}\n"
     "export function T() {\n  return <Act url={'/api/walk/t'} />\n}\n"),
    ("element", "a component whose url is its second parameter",
     _H2 + "function Act(props: object, url: string) {\n"
     "  post(url, {})\n  return null\n}\n"
     "export function U() {\n  return <Act url={'/api/walk/u'} />\n}\n"),
    ("element", "a component that is a function expression",
     _H2 + "const Act = function Act({ url }: { url: string }) {\n"
     "  post(url, {})\n  return null\n}\n"
     "export function V() {\n  return <Act url={'/api/walk/v'} />\n}\n"),
    # ── the options ──
    ("options", "a method under a computed key",
     "export function W() {\n"
     "  fetch('/api/walk/w', { ['method']: 'DELETE' })\n}\n"),
    ("options", "a method under a key with an escape",
     "export function X() {\n"
     "  fetch('/api/walk/x', { 'meth\\u006fd': 'DELETE' })\n}\n"),
    ("options", "a spread after the method",
     "export function Y(o: RequestInit) {\n"
     "  fetch('/api/walk/y', { method: 'POST', ...o })\n}\n"),
    ("options", "a method defined as a method",
     "export function Z() {\n"
     "  fetch('/api/walk/z', { method() { return 'DELETE' } })\n}\n"),
    ("options", "a method as an accessor",
     "export function AA() {\n"
     "  fetch('/api/walk/aa', { get method() { return 'DELETE' } })\n}\n"),
    ("options", "a method given as a name",
     "export function AB(method: string) {\n"
     "  fetch('/api/walk/ab', { method })\n}\n"),
    ("options", "a method's value cast",
     "export function AC() {\n"
     "  fetch('/api/walk/ac', { method: 'POST' as const })\n}\n"),
    ("options", "a method read through __proto__",
     "export function AI() {\n"
     "  fetch('/api/walk/ai', { __proto__: { method: 'DELETE' } })\n}\n"),
    ("shadow", "a class declaration", _shadow(
        "  function inner() {\n    class url {}\n"
        "    return fetch(url, { method: 'POST' })\n  }")),
    # ── the helper, the hook, the fetch ──
    ("helper", "a helper whose fetch the file binds",
     "const fetch = (u: string, o?: unknown) => u\n"
     "async function post(url: string) {\n"
     "  return fetch(url, { method: 'POST' })\n}\n"
     "export function AD() {\n  post('/api/walk/ad')\n}\n"),
    ("helper", "a helper that fetches its url twice",
     "async function post(url: string) {\n"
     "  await fetch(url, { method: 'HEAD' })\n"
     "  return fetch(url, { method: 'POST' })\n}\n"
     "export function AE() {\n  post('/api/walk/ae')\n}\n"),
    ("helper", "a helper that is a named function expression",
     "const send = function post(url: string) {\n"
     "  return fetch(url, { method: 'POST' })\n}\n"
     "export function AF() {\n  post('/api/walk/af')\n}\n"),
    ("helper", "an imported fetch",
     "import { fetch } from './wire'\n"
     "export function AG() {\n  fetch('/api/walk/ag')\n}\n"),
    ("helper", "a read hook the file defines itself",
     "function useConsoleRead() {\n  return (u: string) => u\n}\n"
     "export function AH() {\n  const read = useConsoleRead()\n"
     "  read('/api/walk/ah')\n}\n"),
]

#: (family, row, source, its whole list of calls): the neighbours of
#: those rows that still call.
READ = [
    ("helper", "a generic helper",
     "async function post<T extends Record<string, unknown>>(url: string,\n"
     "                                                       body: T) {\n"
     "  return fetch(url, { method: 'POST', body: JSON.stringify(body) })\n"
     "}\nexport function BI() {\n  post('/api/walk/bi', {})\n}\n",
     [("POST", "/api/walk/bi")]),
    ("element", "a spread before the url prop: the prop wins",
     _ACT2 + "export function BA(over: object) {\n"
     "  return <Act {...over} url={'/api/walk/ba'} />\n}\n",
     [("POST", "/api/walk/ba")]),
    ("element", "the same prop twice: the last wins",
     _ACT2 + "export function BB() {\n"
     "  return <Act url={'/api/walk/bb-first'} url={'/api/walk/bb'} />\n}\n",
     [("POST", "/api/walk/bb")]),
    ("options", "a spread before the method",
     "export function BC(o: RequestInit) {\n"
     "  fetch('/api/walk/bc', { ...o, method: 'PATCH' })\n}\n",
     [("PATCH", "/api/walk/bc")]),
    ("shadow", "a for...of and a catch over other names",
     "export function BD(list: string[]) {\n  const url = '/api/walk/bd'\n"
     "  for (const x of list) {\n    try {\n"
     "      fetch(url, { method: 'POST' })\n    } catch (e) {\n"
     "      x.trim()\n    }\n  }\n}\n",
     [("POST", "/api/walk/bd")]),
    ("write", "a helper that writes other names and reads its url",
     _H2.replace(_FETCH2, "  const cache: Record<string, number> = {}\n"
                 "  cache[url] = 1\n  let tries = 0\n  tries += 1\n"
                 + _FETCH2)
     + "export function BE() {\n  post('/api/walk/be', {})\n}\n",
     [("POST", "/api/walk/be")]),
    ("text", "a fetch in a JSX expression, beside JSX text",
     "export function BF() {\n  return <p>\n    Send it: <button "
     "onClick={() => fetch('/api/walk/bf', { method: 'POST' })}>\n"
     "      fetch('/api/walk/not-this')\n    </button>\n  </p>\n}\n",
     [("POST", "/api/walk/bf")]),
    ("text", "a regular expression before a fetch",
     "export function BG(s: string) {\n  const slash = /a\\/b/\n"
     "  fetch('/api/walk/bg')\n  return slash.test(s)\n}\n",
     [("GET", "/api/walk/bg")]),
    ("helper", "a read hook imported",
     _HOOK + "export function BH() {\n  const read = useConsoleRead()\n"
     "  read('/api/walk/bh')\n}\n",
     [("GET", "/api/walk/bh")]),
]


class TheParseReadsOnlyWhatAFetchReceives(unittest.TestCase):
    """Decision 3 and 4 of #812's charge: each admitted form calls, each
    over-admission does not, each wide reading names what it names."""

    def test_each_admitted_form_is_a_call(self):
        for row, source, calls in POSITIVE:
            with self.subTest(row):
                self.assertEqual(sorted(case.screen_calls(source)),
                                 sorted(calls))

    def test_each_over_admission_is_no_call(self):
        for row, source, calls in NEGATIVE:
            with self.subTest(row):
                self.assertEqual(sorted(case.screen_calls(source)),
                                 sorted(calls))

    def test_each_limit_of_the_narrow_read(self):
        for row, source, calls in LIMITS:
            with self.subTest(row):
                self.assertEqual(sorted(case.screen_calls(source)),
                                 sorted(calls))

    def test_the_wide_reading_names_every_literal(self):
        for row, source, literals in WIDE:
            with self.subTest(row):
                self.assertEqual(sorted(case.route_literals(source)),
                                 sorted(literals))
        # a display literal is named wide and called by nobody
        self.assertEqual(case.screen_calls(WIDE[2][1]), [])

    def test_each_form_no_fetch_receives_unchanged_is_no_call(self):
        """Round two: every family the reviewer's round one found a member
        of (#812), each of its forms a row."""
        for family, row, source in UNREAD:
            with self.subTest(f"{family}: {row}"):
                self.assertEqual(case.screen_calls(source), [])

    def test_each_neighbour_that_still_calls(self):
        for family, row, source, calls in READ:
            with self.subTest(f"{family}: {row}"):
                self.assertEqual(sorted(case.screen_calls(source)),
                                 sorted(calls))

    def test_a_source_whose_brackets_do_not_pair_calls_nothing(self):
        self.assertEqual(case.screen_calls(
            "function A() {\n  fetch('/api/walk/a')\n"), [])


class TheScreensStepAlone(unittest.TestCase):
    """Step 0s's own code (`CompletionWalk.test_01_...`), driven alone on
    the app object with no database, on the tree as it stands with one
    screen's source changed: each check that reads wide fails on its own
    words, naming what it read."""

    app = api.app

    def step_with(self, file, added):
        def read(path, *args, **kwargs):
            text = _read_text(path, *args, **kwargs)
            return text + added if path.name == file else text
        with mock.patch.object(pathlib.Path, "read_text", read):
            with self.assertRaises(AssertionError) as got:
                walk.CompletionWalk.\
                    test_01_the_screens_the_result_names_are_the_ones_on_main(
                        self)
        return str(got.exception)

    def test_a_named_screen_naming_a_route_the_app_takes_under_no_method(self):
        said = self.step_with("Ledger.tsx", (
            "\nexport const NEVER = (id: string) => '/api/console/cards/' + "
            "id + '/never-taken'\n"))
        self.assertIn("a screen calls a route the app does not take", said)
        self.assertIn("web/src/console/Ledger.tsx: a literal "
                      "/api/console/cards/{}/never-taken", said)

    def test_a_screenless_act_named_only_in_a_display_prop(self):
        said = self.step_with("Quarantine.tsx", (
            "\nexport function Shown({ cardId }: { cardId: string }) {\n"
            "  return <CopyText url={`/api/console/cards/${cardId}"
            "/confessions`} />\n}\n"))
        self.assertIn("a screen now offers a confession (#638): give its "
                      "step a keyboard row", said)

    def test_a_route_shaped_literal_outside_the_api(self):
        """Every route-shaped literal of a named screen, not only `/api/`
        ones, is held to a path the app takes."""
        said = self.step_with("Ledger.tsx", (
            "\nexport const ELSEWHERE = '/walk/never-taken'\n"))
        self.assertIn("web/src/console/Ledger.tsx: a literal "
                      "/walk/never-taken", said)

    def test_a_screenless_act_assembled_by_plus(self):
        said = self.step_with("Ledger.tsx", _SHOWN)
        self.assertIn("a screen now offers a correction (#638): give its "
                      "step a keyboard row", said)


# ── the refusal: one table, no database ────────────────────────────────────
#: Fictional identifiers of her report (`example.edu` people, made-up ids).
HERS = {"report id": "3f2b8c1e-0a4d-4c6e-9b7f-1d2e3f4a5b6c",
        "card id": "9a8b7c6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d",
        "receipt": "Qm9va2luZy1hLWZpY3Rpb25hbC1yZWNlaXB0LWhlcmU",
        "reporter ref": case.MEMBER, "place": case.PLACE, "desk": case.DESK,
        "role that has it": case.AFTER_HOURS_ROLE}
#: The walk's own words for the refused page, in order (`refusal_faults`).
OWN = [case.REFUSAL_TITLE, case.SAFETY_LINE, case.REFUSAL_TITLE,
       case.REFUSAL, case.RIDE_BACK_MARK]
WORDS = "its text nodes are not the walk's own words: "


def _served(text, status=404, **more):
    return SimpleNamespace(status_code=status, text=text,
                           headers={**api._PAGE_HEADERS, **more})


def _with(old, new):
    page = door.refused_page()
    if page.count(old) != 1:
        raise AssertionError(f"the refused page no longer holds {old!r}")
    return page.replace(old, new)


_REFUSAL_P = f"<p>{case.REFUSAL}</p>"
_SAFETY_P = f"<p>{case.SAFETY_LINE}</p>"


class TheRefusalHeldToTheWalksOwnWords(unittest.TestCase):
    """Decision 1 and 2 of #812's charge, the helper step R1 asserts with:
    each row is the product's own refused page, sound or broken one way,
    and its whole list of faults."""

    def test_the_refused_page_alone(self):
        h = HERS
        rows = [
            ("the product's refused page", _served(door.refused_page()), []),
            ("answered 200", _served(door.refused_page(), 200),
             ["status 200"]),
            ("answered 303, a redirect", _served(door.refused_page(), 303),
             ["status 303"]),
            ("answered 410", _served(door.refused_page(), 410),
             ["status 410"]),
            ("the safety line after the refusal", _served(_with(
                _SAFETY_P, "").replace(_REFUSAL_P, _REFUSAL_P + _SAFETY_P)),
             [WORDS + repr([OWN[0], OWN[2], OWN[3], OWN[1], OWN[4]])]),
            ("a node after the DRAFT mark", _served(_with(
                "</body>", "<p>Closed</p></body>")),
             [WORDS + repr(OWN + ["Closed"])]),
            ("a node before the title", _served(_with(
                "<title>", "Open<title>")),
             [WORDS + repr(["Open"] + OWN)]),
            ("the DRAFT mark dropped", _served(_with(
                case.RIDE_BACK_MARK, "")),
             [WORDS + repr(OWN[:4])]),
            ("her status in a paragraph (mark 21's break)",
             _served(_with(_REFUSAL_P, _REFUSAL_P + f"<p>{HER_STATUS}</p>")),
             [WORDS + repr(OWN[:4] + [HER_STATUS] + OWN[4:]),
              "her place, whole, in the page",
              "her role that has it, whole, in the page"]),
            ("another word in a div",
             _served(_with(_REFUSAL_P, _REFUSAL_P + "<div>Closed</div>")),
             [WORDS + repr(OWN[:4] + ["Closed"] + OWN[4:])]),
            ("a script", _served(_with(
                _REFUSAL_P, _REFUSAL_P + "<script>var s = 1</script>")),
             [WORDS + repr(OWN[:4] + ["var s = 1"] + OWN[4:])]),
            ("another title", _served(_with(
                f"<title>{case.REFUSAL_TITLE}</title>", "<title>Report</title>")),
             [WORDS + repr(["Report"] + OWN[1:])]),
            ("the outage sentence for the refusal",
             _served(door.unavailable_page()),
             [WORDS + repr(OWN[:3] + [door.UNAVAILABLE] + OWN[4:])]),
            ("her report id in an attribute", _served(_with(
                _REFUSAL_P, f"<p data-r=\"{h['report id']}\">{case.REFUSAL}"
                "</p>")), ["her report id, whole, in the page"]),
            ("her place, as character references, in a comment",
             _served(_with(_REFUSAL_P, _REFUSAL_P
                           + "<!-- &#65;spen west door opener -->")),
             ["her place, whole, in the page"]),
            ("a part of her card id in an attribute", _served(_with(
                "<body ", f"<body data-c={h['card id'][:8]} ")),
             ["her card id, in part, in the page"]),
            ("her report id without dashes, in capitals, in a comment",
             _served(_with(_REFUSAL_P, _REFUSAL_P + "<!-- " + h[
                 "report id"].replace("-", "").upper() + " -->")),
             ["her report id, whole, in the page"]),
            ("a part of her receipt, each character percent-encoded",
             _served(_with("<body ", "<body data-x=%51%6D%39%76%61%32%6C%75 ")),
             ["her receipt, in part, in the page"]),
            ("her reporter ref respelt", _served(_with(
                _REFUSAL_P, _REFUSAL_P + "<!-- WALK MEMBER at EXAMPLE -->")),
             ["her reporter ref, in part, in the page"]),
            ("two words of her desk in a meta", _served(_with(
                "<title>", "<meta name=x content='duty desk'><title>")),
             ["her desk, in part, in the page"]),
            ("her card id in a header",
             _served(door.refused_page(), **{"X-Card": h["card id"]}),
             ["her card id, whole, in its headers"]),
            ("two words of her role in a header",
             _served(door.refused_page(), **{"X-Who": "Campus-Access"}),
             ["her role that has it, in part, in its headers"]),
            ("her card id as a header's name",
             _served(door.refused_page(), **{f"X-{h['card id']}": "1"}),
             ["her card id, whole, in its headers"]),
        ]
        for row, served, faults in rows:
            with self.subTest(row):
                self.assertEqual(walk.refusal_faults(served, hers=HERS),
                                 faults)

    def test_every_other_refusal_held_to_the_refused_page(self):
        nowhere = _served(door.refused_page())
        leak = _with(_REFUSAL_P, _REFUSAL_P + f"<p>{HER_STATUS}</p>")
        rows = [
            ("the same bytes and headers", _served(door.refused_page()), []),
            ("her status, only for this guess", _served(leak),
             ["its bytes"]),
            ("a header more", _served(door.refused_page(), **{
                "X-Card": HERS["card id"]}), ["its headers"]),
            ("answered 200", _served(door.refused_page(), 200),
             ["its status"]),
            ("answered 303, a redirect", _served(door.refused_page(), 303),
             ["its status"]),
            ("a header's value changed", _served(door.refused_page(), **{
                "Cache-Control": "public, max-age=86400"}), ["its headers"]),
            ("a header dropped", SimpleNamespace(
                status_code=404, text=door.refused_page(), headers={
                    k: v for k, v in api._PAGE_HEADERS.items()
                    if k != "Referrer-Policy"}), ["its headers"]),
            ("all three", _served(leak, 200, **{"X-Seen": "1"}),
             ["its status", "its bytes", "its headers"]),
        ]
        for row, served, faults in rows:
            with self.subTest(row):
                self.assertEqual(walk.refusal_faults(served, nowhere),
                                 faults)


# ── step R1 alone: one table over the stranger's doors, no database ────────
#: The refused link's path, and the stand-in's receipt for the passer-by's
#: report (fictional).
_NOWHERE = "/r/" + "A" * 43
_THEIRS = "UGFzc2VyLWJ5LWZpY3Rpb25hbC1yZWNlaXB0LWhlcmUx"
#: Each door step R1 knocks on with a guess over her report, and the words
#: the step fails with when that door's answer is not the refused page: in
#: its status or bytes (a redirect included), and in its headers alone.
_FORM = ("a stranger's contest through her page's form is not the refused "
         "page")
DOORS = {
    "GET /r": ("a stranger opened her page",
               "a stranger's read is not the refused page"),
    "the JSON contest": ("a stranger contested her report",
                         "a stranger's contest is not the refused page"),
    "POST /r": (_FORM, _FORM),
}


#: How a door's answer can differ from the refused page, one field each: a
#: 303 to the refused link, its query carrying her receipt (a client that
#: follows it reads the refused page); the page answered 200; the page with
#: her status in it; the page with one header more.
FAULTS = {
    "a redirect that carries her receipt": lambda: RedirectResponse(
        f"{_NOWHERE}?r={HERS['receipt']}", status_code=303),
    "its status": lambda: HTMLResponse(
        door.refused_page(), status_code=200,
        headers=dict(api._PAGE_HEADERS)),
    "its bytes": lambda: HTMLResponse(
        _with(_REFUSAL_P, _REFUSAL_P + f"<p>{HER_STATUS}</p>"),
        status_code=404, headers=dict(api._PAGE_HEADERS)),
    "its headers": lambda: HTMLResponse(
        door.refused_page(), status_code=404,
        headers={**api._PAGE_HEADERS, "X-Seen": "1"}),
}


def _stand_in(at=None, fault=None):
    """A stand-in for the app at step R1's doors: each refusal is the
    product's refused page with the page's own headers, and a passer-by's
    report opens its own page; the door `at` (one of `DOORS`) answers
    instead as `fault` (one of `FAULTS`) says."""
    app = FastAPI()

    def refused(door_name=None):
        if door_name is not None and door_name == at:
            return FAULTS[fault]()
        return HTMLResponse(door.refused_page(), status_code=404,
                            headers=dict(api._PAGE_HEADERS))

    @app.get("/r/{receipt}")
    def read(receipt: str):
        if receipt == _THEIRS:
            return HTMLResponse("<p>A passer-by's report</p>")
        return refused(None if receipt == "A" * 43 else "GET /r")

    @app.post("/api/reports")
    async def report(request: Request):
        if "appeal" in await request.json():
            return refused("the JSON contest")
        return JSONResponse({"receipt": _THEIRS})

    @app.post("/r/{receipt}")
    def form(receipt: str):
        return refused("POST /r")
    return app


class TheStrangerStepAlone(unittest.TestCase):
    """Step R1's own code (`CompletionWalk.test_15_...`), driven alone on a
    stand-in app with no database (#812, round two): its counts read as
    unchanged, its result's DRAFT line not kept. Each door a stranger
    knocks on, answering other than the refused page in any one field (a
    redirect that carries her receipt, its status, its bytes, its
    headers), fails the step on that door's own words; the sound stand-in
    passes it."""

    TestClient = TestClient
    case = {"a_report": HERS["report id"], "a_receipt": HERS["receipt"],
            "a_card": HERS["card id"]}
    need = walk.CompletionWalk.need

    def read(self, sql, *params):
        return [(0, 0, 0)]

    def drafted(self, html):
        pass

    def step(self, at=None, fault=None):
        self.app = _stand_in(at, fault)
        walk.CompletionWalk.test_15_a_stranger_cannot_reach_her_report(self)

    def test_the_sound_stand_in_passes_the_step(self):
        self.step()

    def test_each_door_answering_other_than_the_refused_page(self):
        for door_name, words in DOORS.items():
            for fault in FAULTS:
                with self.subTest(f"{door_name}: {fault}"):
                    with self.assertRaises(AssertionError) as got:
                        self.step(door_name, fault)
                    self.assertIn(words[fault == "its headers"],
                                  str(got.exception))


# ── one whole walk: one break on each step the cure changed ────────────────
#: Which of this run's breaks reached the product while the walk ran.
_APPLIED_K: set = set()
#: The first receipt the door read for a report: hers (step 1.1).
_RECEIPTS: list = []
_contest = api._contest_from_page


def _door_read_noting(receipt, tenant_id, domain=door._DOMAIN):
    got = _door_read(receipt, tenant_id, domain)
    if got and domain == door._DOMAIN and not _RECEIPTS:
        _RECEIPTS.append(receipt)
    return got


def _refused_yet_written(receipt, why):
    """R1: a stranger's contest through her page's form answers the refused
    page's exact bytes and headers, and writes anyway, once: her contest,
    through her own receipt, and a report."""
    if "R1" not in _APPLIED_K and _RECEIPTS:
        _APPLIED_K.add("R1")
        _contest(_RECEIPTS[0], why)
        api.create_report(api.ReportIn(
            reporter_ref="walk-passerby@example.edu", content_text=why))
    return HTMLResponse(door.refused_page(), status_code=404,
                        headers=dict(api._PAGE_HEADERS))


#: 0s: a display component, added to the ledger screen, that shows a
#: correction's route (an act the result calls screenless, #638), built
#: with `+`, and fetches nothing.
_SHOWN = ("\nexport function CorrectionShown({ cardId }: { cardId: string }) "
          "{\n  return <code>{'/api/console/cards/' + cardId + "
          "'/corrections'}</code>\n}\n")


def _screenless_act_shown(self, *args, **kwargs):
    text = _read_text(self, *args, **kwargs)
    if walk.RUNNING["step"] == "0s" and self.name == "Ledger.tsx":
        _APPLIED_K.add("0s")
        text += _SHOWN
    return text


class TheCureOf812Attacked(Breaks, unittest.TestCase):
    """One walk, two breaks, one on each step #812's cure changed; neither
    spreads into the other's step (0s reads only the screens' files, before
    R1 runs)."""

    BREAKS = {
        "0s": "a screen now offers a correction (#638)",
        "R1": "a refused contest wrote a contest, a report or a staged event",
    }
    SPREAD: dict = {}

    @classmethod
    def setUpClass(cls):
        _APPLIED_K.clear()
        _RECEIPTS.clear()
        cls.run_ = walk_under([
            mock.patch.object(door, "read", _door_read_noting),
            mock.patch.object(api, "_contest_from_page", during(
                "R1", _refused_yet_written, _contest)),
            mock.patch.object(pathlib.Path, "read_text",
                              _screenless_act_shown),
        ])

    def test_0s_a_screenless_act_named_only_in_a_display_literal(self):
        self.assertIn("0s", _APPLIED_K, "the break did not reach the screens")
        self.assertBroke("0s")

    def test_R1_a_refused_contest_that_writes_anyway(self):
        self.assertIn("R1", _APPLIED_K, "the break did not reach the form")
        self.assertBroke("R1")

    def test_R1_names_each_count_the_break_moved(self):
        tb = self.run_.tb.get("R1", "")
        for what in ("the campus's contests", "the campus's reports",
                     "the events staged on her card"):
            with self.subTest(what):
                self.assertIn(what, tb)


if __name__ == "__main__":
    unittest.main()
