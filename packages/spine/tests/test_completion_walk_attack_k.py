"""THE COMPLETION WALK, ATTACKED (#640; #812, the cure of its marks 21 and
24): rows R1 and 0s say only what they read.

Three classes. `TheParseReadsOnlyWhatAFetchReceives` is one table over
`walk_case.screen_calls` (and its wide reading, `walk_case.route_literals`),
no database: each form the narrow read admits as a crafted source, each
over-admission the old read made as another, each row asserting its whole
list. `TheRefusalHeldToTheWalksOwnWords` is one table over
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

from fastapi.responses import HTMLResponse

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
     "function C({ id }: { id: string }) {\n"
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
     "function F({ id }: { id: string }) {\n"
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
     "function P() {\n  const read = useConsoleRead()\n"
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
            ("all three", _served(leak, 200, **{"X-Seen": "1"}),
             ["its status", "its bytes", "its headers"]),
        ]
        for row, served, faults in rows:
            with self.subTest(row):
                self.assertEqual(walk.refusal_faults(served, nowhere),
                                 faults)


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
