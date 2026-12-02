"""THE COMPLETION WALK'S ROWS R1 AND 0s, ATTACKED (#812, the cure of marks
21 and 24; the reviewer's round one on head e635365c).

Both rows still print a pass over a broken product, each through a road the
cure claims to have closed:

- Step 0s says it reads a call "only where a fetch receives the literal",
  and that anything it cannot read with certainty is no call. It still
  reads a call where the literal never reaches the fetch: a helper or a
  component whose `url` parameter is reassigned before its one fetch, a
  bound name that a `for...of` binding or a `catch` parameter shadows, a
  call written as JSX text, a `url` prop a later spread may replace, and a
  method under a computed `['method']` key (read as GET). With Holds.tsx's `post` rewriting its `url`,
  the handoff confirmation posts to the contact route and 0s prints WALKED
  (mark 24's harm, by another road).
- Step R1 says each stranger's contest "gets those same bytes and headers"
  as the refused page. Its client follows redirects, so a refusal answered
  as a 303 whose Location carries her receipt, followed to the refused
  page, prints REFUSED AS EXPECTED: the stranger holds her receipt.

Every route a crafted source names is fictional (`/api/walk/...`).
"""
import os
import pathlib
import unittest
import uuid
from unittest import mock

from fastapi.responses import RedirectResponse

from packages.spine.api import app as api
from packages.spine.api import receipt_door as door
from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_case as case
from packages.spine.tests.walk_attack_case import (
    walk_under, during, _read_text)

# ── step 0s: the narrow read, one table, no database ──────────────────────
_HELPER = """
async function post(url: string, body: unknown) {
  const r = await fetch(url, {
    method: 'POST',
    body: JSON.stringify(body),
  })
}
"""
_FETCH = "  const r = await fetch(url, {"

#: (row, source): in each, no fetch receives the literal, or its method
#: cannot be read; the whole list of calls is empty.
NO_FETCH_RECEIVES_IT = [
    ("a helper that reassigns its url before its one fetch",
     _HELPER.replace(_FETCH, "  url = url.replace('a-confirmed', "
                     "'a-attempted')\n" + _FETCH)
     + "export function A() {\n  post('/api/walk/a-confirmed', {})\n}\n"),
    ("a helper that appends to its url before its one fetch",
     _HELPER.replace(_FETCH, "  url += '-elsewhere'\n" + _FETCH)
     + "export function B() {\n  post('/api/walk/b', {})\n}\n"),
    ("a component that reassigns its url prop before passing it on",
     _HELPER + "function Act({ url }: { url: string }) {\n"
     "  url = '/api/walk/other'\n"
     "  async function go() {\n    await post(url, {})\n  }\n"
     "  return <button onClick={go}>Go</button>\n}\n"
     "export function C() {\n  return <Act url={'/api/walk/c'} />\n}\n"),
    ("a for...of binding that shadows a bound const",
     "export function D() {\n  const url = '/api/walk/d'\n"
     "  for (const url of ['/api/walk/e']) {\n"
     "    fetch(url, { method: 'POST' })\n  }\n}\n"),
    ("a catch parameter that shadows a bound const",
     "export function E() {\n  const url = '/api/walk/f'\n"
     "  try {\n    risky()\n  } catch (url) {\n"
     "    fetch(url, { method: 'POST' })\n  }\n}\n"),
    ("a call written as JSX text",
     "export function F() {\n"
     "  return <pre>fetch('/api/walk/g')</pre>\n}\n"),
    ("a url prop followed by a spread that may replace it",
     _HELPER + "function Act({ url }: { url: string }) {\n"
     "  async function go() {\n    await post(url, {})\n  }\n"
     "  return <button onClick={go}>Go</button>\n}\n"
     "export function H(over: { url?: string }) {\n"
     "  return <Act url={'/api/walk/i'} {...over} />\n}\n"),
    ("a method under a computed key, read as GET",
     "export function G() {\n"
     "  fetch('/api/walk/h', { ['method']: 'DELETE' })\n}\n"),
]

#: Holds.tsx's one `post` helper: its fetch, and a line that rewrites the
#: url it was handed so the confirm lands on the contact route.
_HOLDS_FETCH = "  const r = answer(await fetch(url, {"
_REROUTE = "  url = url.replace('handoff-confirmed', 'contact-attempted')\n"


class TheNarrowReadAdmitsWhatNoFetchReceives(unittest.TestCase):
    """#812 decision 3: a literal is a call only where a fetch receives it,
    and what cannot be read with certainty is no call."""

    app = api.app

    def test_each_literal_no_fetch_receives_is_no_call(self):
        for row, source in NO_FETCH_RECEIVES_IT:
            with self.subTest(row):
                self.assertEqual(case.screen_calls(source), [])

    def test_0s_the_holds_confirm_rerouted_inside_its_helper(self):
        """Step 0s's own code on the tree, Holds.tsx's `post` rewriting its
        url before its fetch: the confirm no longer reaches its route, so
        the step must say so ("no longer calls")."""
        reached = []

        def read(path, *args, **kwargs):
            text = _read_text(path, *args, **kwargs)
            if path.name == "Holds.tsx" and text.count(_HOLDS_FETCH) == 1:
                reached.append(path.name)
                text = text.replace(_HOLDS_FETCH, _REROUTE + _HOLDS_FETCH)
            return text
        said = None
        with mock.patch.object(pathlib.Path, "read_text", read):
            try:
                walk.CompletionWalk.\
                    test_01_the_screens_the_result_names_are_the_ones_on_main(
                        self)
            except AssertionError as exc:
                said = str(exc)
        self.assertTrue(reached, "the break did not reach Holds.tsx")
        self.assertIsNotNone(said, "step 0s WALKED while the holds panel's "
                             "confirm posts to the contact route")
        self.assertIn("no longer calls", said)


# ── one whole walk: a break on each row ───────────────────────────────────
#: Which of this run's breaks reached the product while the walk ran.
_APPLIED_R: set = set()
_contest = api._contest_from_page
_NOWHERE = "/r/" + "A" * 43


def _refused_by_a_redirect(receipt, why):
    """R1: a stranger's contest through her page's form, over her report's
    id, is answered by a 303 to the refused link, its query carrying her
    receipt; the stranger's browser follows it to the refused page."""
    try:
        report_id = str(uuid.UUID(receipt))
    except ValueError:
        return _contest(receipt, why)
    _APPLIED_R.add("R1")
    hers = door.token(os.environ["SPINE_TENANT_ID"], report_id)
    return RedirectResponse(f"{_NOWHERE}?r={hers}", status_code=303)


def _holds_confirm_rerouted(self, *args, **kwargs):
    """0s: Holds.tsx's `post` rewrites the url it was handed, so the
    confirm posts to the contact route."""
    text = _read_text(self, *args, **kwargs)
    if walk.RUNNING["step"] == "0s" and self.name == "Holds.tsx" and \
            text.count(_HOLDS_FETCH) == 1:
        _APPLIED_R.add("0s")
        text = text.replace(_HOLDS_FETCH, _REROUTE + _HOLDS_FETCH)
    return text


class TheRowsAttackedRoundOne(unittest.TestCase):
    """One walk, two breaks, neither in the other's step (0s reads only the
    screens' files, before R1 runs)."""

    @classmethod
    def setUpClass(cls):
        _APPLIED_R.clear()
        cls.run_ = walk_under([
            mock.patch.object(api, "_contest_from_page", during(
                "R1", _refused_by_a_redirect, _contest)),
            mock.patch.object(pathlib.Path, "read_text",
                              _holds_confirm_rerouted),
        ])

    def assertRed(self, step, said):
        state = self.run_.states.get(step, "")
        self.assertTrue(state.startswith("FAILED"),
                        f"step {step} printed {state!r}: {said}")
        self.assertNotIn("an earlier step did not leave",
                         self.run_.tb.get(step, ""))

    def test_0s_a_confirm_rerouted_inside_its_helper(self):
        self.assertIn("0s", _APPLIED_R, "the break did not reach the screens")
        self.assertRed("0s", "the holds panel's confirm posts to the contact "
                       "route; the narrow read still counts the confirm "
                       "route as a call")

    def test_R1_a_refusal_by_a_redirect_that_carries_her_receipt(self):
        self.assertIn("R1", _APPLIED_R, "the break did not reach the form")
        self.assertRed("R1", "a stranger's contest was answered by a 303 "
                       "whose Location carries her receipt; the walk read "
                       "only the page its client followed it to")


if __name__ == "__main__":
    unittest.main()
