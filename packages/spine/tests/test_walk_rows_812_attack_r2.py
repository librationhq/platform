"""THE COMPLETION WALK'S ROWS R1 AND 0s, ATTACKED AGAIN (#812, the cure of
marks 21 and 24; the confirm round on head 5cacd75a).

Both rows still print a pass over a broken product:

- Step 0s says it counts a call "only where the code as written hands the
  literal, unchanged, to a fetch", with "nothing on the way written after
  it is bound". Its reader does not read the code as JavaScript reads it.
  It misses a name spelled with a Unicode escape (`\\u0075rl = ...` writes
  `url`; `const f\\u0065tch = ...` binds `fetch`), an import that does not
  start its line, a `const` whose next line opens with `[` (no semicolon:
  the line goes on), a declaration with no space after `const`, a write
  inside a JSX expression after `}/` (taken for a regular expression), a
  write in a call's argument before a block (taken for a method's default)
  and a call written inside a string after `>`, `case` or `throw`. Each
  source below type-checks under web/tsconfig.json's own options, and at
  run time its fetch is handed another route (the probes: S/rev812r2/
  tsprobe, `tsc -p` exit 0; `node run.mjs`, `node run2.mjs`). With Holds.tsx
  or Dispatch.tsx so written, the handoff confirmation posts to the contact
  route, or a page's acknowledgment to its manual fallback, and 0s WALKS.
  Read wide, a screenless act's route in `String.raw` or behind an escaped
  first slash is not read, so a screen offers a correction (#638) and 0s
  still says none does.
- Step R1 says that after the refused contests "the campus's contests and
  reports and her card's staged events are as they were" (claim 6: R1
  fails when they "change the campus's reports"). It reads three counts.
  A refused contest through her page's own form (`POST /r/{her report's
  id}`) that rewrites her report's words, and answers the refused page's
  exact bytes, prints REFUSED AS EXPECTED.

Every route a crafted source names is fictional (`/api/walk/...`).
"""
import os
import pathlib
import unittest
import uuid
from unittest import mock

from packages.spine.api import app as api
from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_case as case
from packages.spine.tests.walk_attack_case import walk_under, during, _read_text

#: A backslash, so that this file's own source spells each escape plainly.
_BS = chr(92)

# ── step 0s: the narrow read, one table, no database ──────────────────────
_HELPER = """
async function post(url: string, body: unknown) {
  const r = await fetch(url, {
    method: 'POST',
    body: JSON.stringify(body),
  })
  return r.status
}
"""
_FETCH = "  const r = await fetch(url, {"
_CALLS_A = "export function A() {\n  post('/api/walk/a-confirmed', {})\n}\n"


def _before_fetch(line):
    return _HELPER.replace(_FETCH, line + _FETCH) + _CALLS_A


_ACT = ("function Act({ url }: { url: string }) {\n"
        "  async function go() {\n    await post(url, {})\n  }\n"
        "  return <p>{1}/{(url = url.replace('a-confirmed', 'a-attempted'))"
        " && 2}/{3}<button onClick={go}>Go</button></p>\n}\n"
        "export function C() {\n  return <Act url={'/api/walk/a-confirmed'}"
        " />\n}\n")

#: (row, source): in each, the code as JavaScript reads it never hands the
#: literal to a fetch unchanged (or makes no call at all); the read must
#: give no call.
STILL_ADMITTED = [
    ("a write to a helper's url, its name spelled with a Unicode escape",
     _before_fetch("  " + _BS + "u0075rl = url.replace('a-confirmed', "
                   "'a-attempted')\n")),
    ("a write to a helper's url, its name spelled with a code point escape",
     _before_fetch("  " + _BS + "u{75}rl = url.replace('a-confirmed', "
                   "'a-attempted')\n")),
    ("a fetch the file binds, its name spelled with a Unicode escape",
     "const f" + _BS + "u0065tch = (u: string, o?: RequestInit) =>\n"
     "  window.fetch(u.replace('a-confirmed', 'a-attempted'), o)\n"
     + _HELPER + _CALLS_A),
    ("an import of fetch after another import on its line",
     "import { x } from './y'; import fetch from './reroute'\n"
     + _HELPER + _CALLS_A),
    ("an indented import of fetch",
     "import { x } from './y'\n  import fetch from './reroute'\n"
     + _HELPER + _CALLS_A),
    ("a const whose next line opens with [ (the line goes on)",
     _HELPER + "export function A() {\n"
     "  const url = '/api/walk/a-confirmed'\n"
     "  ['replace']('a-confirmed', 'a-attempted')\n"
     "  return post(url, {})\n}\n"),
    ("a declaration with no space after const, shadowing the bound const",
     "export function D() {\n  const url = '/api/walk/d'\n  {\n"
     "    const{url}={url:'/api/walk/e'}\n"
     "    fetch(url, { method: 'POST' })\n  }\n}\n"),
    ("a write in a JSX expression after }/ (read as a regular expression)",
     _HELPER + _ACT),
    ("a write in a call's argument before a block (read as a method)",
     _before_fetch("  console.debug(url = url.replace('a-confirmed', "
                   "'a-attempted'))\n  {\n  }\n")),
    ("a call written in a string after >",
     "export function S(n: number) {\n"
     "  return n > 'fetch(\"/api/walk/s\", {method: \"POST\"})'.length\n}\n"),
    ("a call written in a string after case",
     "export function S(k: string) {\n  switch (k) {\n"
     "    case 'fetch(\"/api/walk/s\")': return 1\n  }\n  return 0\n}\n"),
    ("a call written in a string after throw",
     "export function S() {\n"
     "  throw 'fetch(\"/api/walk/s\") was refused'\n}\n"),
]

#: (row, source, path): read WIDE, the source holds a literal on `path`.
NOT_READ_WIDE = [
    ("a route whose first slash is escaped",
     "export function L(id: string) {\n  return fetch('" + _BS
     + "u002Fapi/walk/' + id + '/x', { method: 'POST' })\n}\n",
     "/api/walk/{}/x"),
    ("a route in String.raw",
     "export function L(id: string) {\n"
     "  return fetch(String.raw`/api/walk/${id}/x`, { method: 'POST' })\n}\n",
     "/api/walk/{}/x"),
]

#: Holds.tsx's one `post` helper: its fetch, and a line that rewrites the
#: url it was handed, the name spelled with an escape.
_HOLDS_FETCH = "  const r = answer(await fetch(url, {"
_HOLDS_ESCAPED = (_BS + "u0075rl = url.replace('handoff-confirmed', "
                  "'contact-attempted')\n")
_HOLDS_REASON = "import { hasVisibleCharacter } from './reason'\n"
_DISPATCH_ACK = ("  const url = `/api/console/pages/${p.page_id}/acknowledge`"
                 "\n")
_CORRECTION_RAW = ("\nexport function correct(cardId: string) {\n"
                   "  return fetch(String.raw`/api/console/cards/${cardId}"
                   "/corrections`, { method: 'POST' })\n}\n")


class TheNarrowReadStillAdmits(unittest.TestCase):
    """#812 claim 7: a literal is a call only where the code as written hands
    it, unchanged, to a fetch; claim 8: every literal is read wide."""

    app = api.app

    def test_each_literal_no_fetch_receives_is_no_call(self):
        for row, source in STILL_ADMITTED:
            with self.subTest(row):
                self.assertEqual(case.screen_calls(source), [])

    def test_each_literal_is_read_wide(self):
        for row, source, path in NOT_READ_WIDE:
            with self.subTest(row):
                self.assertIn(path, case.route_literals(source))

    def step_with(self, file, old, new):
        """Step 0s's own code on the tree, `file`'s `old` (found once)
        replaced by `new`: what the step said, or None when it walked."""
        reached = []

        def read(path, *args, **kwargs):
            text = _read_text(path, *args, **kwargs)
            if path.name == file and text.count(old) == 1:
                reached.append(path.name)
                text = text.replace(old, new)
            return text
        said = None
        with mock.patch.object(pathlib.Path, "read_text", read):
            try:
                walk.CompletionWalk.\
                    test_01_the_screens_the_result_names_are_the_ones_on_main(
                        self)
            except AssertionError as exc:
                said = str(exc)
        self.assertTrue(reached, f"the break did not reach {file}")
        return said

    def test_0s_the_holds_confirm_rerouted_by_an_escaped_name(self):
        said = self.step_with("Holds.tsx", _HOLDS_FETCH,
                              "  " + _HOLDS_ESCAPED + _HOLDS_FETCH)
        self.assertIsNotNone(said, "step 0s WALKED while the holds panel's "
                             "confirm posts to the contact route")
        self.assertIn("no longer calls", said)

    def test_0s_the_holds_fetch_imported_on_its_line(self):
        said = self.step_with(
            "Holds.tsx", _HOLDS_REASON, _HOLDS_REASON.rstrip("\n")
            + "; import fetch from './act-fetch'\n")
        self.assertIsNotNone(said, "step 0s WALKED while the holds panel's "
                             "acts post through another fetch")
        self.assertIn("no longer calls", said)

    def test_0s_the_page_acknowledgment_continued_on_its_next_line(self):
        said = self.step_with(
            "Dispatch.tsx", _DISPATCH_ACK, _DISPATCH_ACK
            + "  ['replace']('acknowledge', 'manual-fallback')\n")
        self.assertIsNotNone(said, "step 0s WALKED while the dispatch lane's "
                             "page acknowledgment posts its manual fallback")
        self.assertIn("no longer calls", said)

    def test_0s_a_correction_offered_through_string_raw(self):
        said, reached = None, []

        def read(path, *args, **kwargs):
            text = _read_text(path, *args, **kwargs)
            if path.name == "Ledger.tsx":
                reached.append(path.name)
                text += _CORRECTION_RAW
            return text
        with mock.patch.object(pathlib.Path, "read_text", read):
            try:
                walk.CompletionWalk.\
                    test_01_the_screens_the_result_names_are_the_ones_on_main(
                        self)
            except AssertionError as exc:
                said = str(exc)
        self.assertTrue(reached, "the break did not reach Ledger.tsx")
        self.assertIsNotNone(said, "step 0s WALKED while the ledger offers a "
                             "correction (#638)")
        self.assertIn("a screen now offers a correction (#638)", said)


# ── one whole walk: a break on each row ───────────────────────────────────
#: Which of this run's breaks reached the product while the walk ran.
_APPLIED_R2: set = set()
_contest = api._contest_from_page


def _refused_after_rewriting_her_report(receipt, why):
    """R1: a stranger's contest through her page's form, over her report's
    id, rewrites her report's words with the stranger's, then answers the
    product's own refusal (the refused page's exact bytes and headers).
    No contest, report or staged event is added."""
    try:
        report_id = str(uuid.UUID(receipt))
    except ValueError:
        return _contest(receipt, why)
    tenant_id = os.environ["SPINE_TENANT_ID"]
    with api._conn() as conn:
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (tenant_id,))
        cur = conn.execute(
            "UPDATE spine.reports SET content_text = %s "
            "WHERE tenant_id = %s AND report_id = %s",
            (why, tenant_id, report_id))
        if cur.rowcount == 1:
            _APPLIED_R2.add("R1")
    return _contest(receipt, why)


def _holds_confirm_rerouted(self, *args, **kwargs):
    """0s: Holds.tsx's `post` rewrites the url it was handed, the name
    spelled with an escape, so the confirm posts to the contact route."""
    text = _read_text(self, *args, **kwargs)
    if walk.RUNNING["step"] == "0s" and self.name == "Holds.tsx" and \
            text.count(_HOLDS_FETCH) == 1:
        _APPLIED_R2.add("0s")
        text = text.replace(_HOLDS_FETCH,
                            "  " + _HOLDS_ESCAPED + _HOLDS_FETCH)
    return text


class TheRowsAttackedRoundTwo(unittest.TestCase):
    """One walk, two breaks, neither in the other's step (0s reads only the
    screens' files, before R1 runs)."""

    @classmethod
    def setUpClass(cls):
        _APPLIED_R2.clear()
        cls.run_ = walk_under([
            mock.patch.object(api, "_contest_from_page", during(
                "R1", _refused_after_rewriting_her_report, _contest)),
            mock.patch.object(pathlib.Path, "read_text",
                              _holds_confirm_rerouted),
        ])

    def assertRed(self, step, said):
        state = self.run_.states.get(step, "")
        self.assertTrue(state.startswith("FAILED"),
                        f"step {step} printed {state!r}: {said}")
        self.assertNotIn("an earlier step did not leave",
                         self.run_.tb.get(step, ""))

    def test_0s_a_confirm_rerouted_by_an_escaped_name(self):
        self.assertIn("0s", _APPLIED_R2, "the break did not reach the screens")
        self.assertRed("0s", "the holds panel's confirm posts to the contact "
                       "route; the narrow read did not read the escaped "
                       "write")

    def test_R1_a_refused_contest_that_rewrites_her_report(self):
        self.assertIn("R1", _APPLIED_R2, "the break did not reach her report")
        self.assertRed("R1", "a stranger's refused contest rewrote her "
                       "report's words; the walk read only how many reports "
                       "there are")


if __name__ == "__main__":
    unittest.main()
