"""Attack on issue 1116's first change (DD-024), after the Side-Kick's audit.

The audit's second point asked whether a real-looking number split by a
separator the one judgment cannot cross is sealed with 200 on a belted
route. It is. Splits by a line break, a direction mark and the other
non-ASCII separators, and slash groupings, are blind spots `pii.py`'s own
header lists, so the change's description states them by reference. The
spellings below are not on that list or in the description, and they are
sealed the same way: the finding this module holds, read from the campus
export.

Fictional only: the number is a 555 number outside 01xx (the tree's
`_REAL_555` precedent in test_pii.py), assembled at run time so this source
carries no literal person-data.
"""
import importlib
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402


def _asm(*parts: str) -> str:
    return "".join(parts)


def _number(sep: str) -> str:
    return _asm("212", sep, "555", sep, "42", "42")


def _strings(value):
    """Every string inside a decoded payload."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


class TheJudgmentsAsciiSeams(unittest.TestCase):
    """Each test on a fresh fictional campus (the governed handoff's
    isolated store fixture), its seat signed in through the public door."""
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        from packages.spine.tests import test_living_loop as living
        gh.handoff_isolated_store_fixture(self)
        self.T = db_util.TENANT
        self.sign = living.LivingLoop._authority(self)[0]

    def _web_emergency(self):
        """A web emergency whose deflection was rendered: contact_attempted."""
        made = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional hall "
                            + "".join(c for c in self.T if c.isalpha())})
        self.assertEqual(made.status_code, 200, made.text)
        data = made.json()
        shown = self.client.post(
            f"/api/reports/{data['report_id']}/deflection-rendered",
            json={"render_token": data["render_token"]})
        self.assertIn(shown.status_code, (200, 204), shown.text)
        return data["card_id"]

    def _owed_audience(self):
        card = str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id, base, overlay) VALUES "
            "(%s, 'triaged', 'none') RETURNING card_id", (self.T,)
        ).fetchone()[0])
        self.conn.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                          "audience_idx) VALUES (%s, %s, 0)", (self.T, card))
        return f"/api/console/cards/{card}/audiences/0/discharge"

    @unittest.expectedFailure
    def test_a_number_grouped_by_a_TAB_or_by_ASCII_spacing_is_REFUSED_not_SEALED(self):
        """FINDING OPEN (there before: `pii.py` is untouched, and every
        route below sealed any reason before this change, so the change
        neither touches the fault nor makes it reachable). The telephone
        pattern joins its groups by ONE space, dot or hyphen only, and its
        hex look-ahead drops a hit with a letter a-f glued after it. So a
        number grouped by a tab (which `HandoffIn` admits: it has no
        plain-line edge), by ' - ', by two spaces or by ', ', or followed
        at once by 'ext', passes the belt: the act answers 200 and the
        campus export carries the number. Neither `pii.py`'s header nor the
        description's limits name these shapes.
        EXPECTED_FAILURE: issue 1116 (the attack after the Side-Kick's audit, finding 1): a number grouped by a tab, by ' - ', by two spaces or by ', ', or followed at once by 'ext', is refused by the belted console acts, by a cure of the one judgment's telephone pattern (or, for the tab, the plain-line edge on HandoffIn), so none reaches the campus export
        EXPECTED_FAILURE_PATH: packages/spine/pii.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        card = self._web_emergency()
        gh.handoff_login(self)
        handoff = f"/api/console/cards/{card}/handoff-confirmed"
        # The control: written whole, the same number is refused on both.
        whole = "Called her back on " + _number("-") + " at the lodge"
        for path in (handoff, self._owed_audience()):
            r = self.client.post(path, json={"reason": whole})
            self.assertEqual(r.status_code, 422, r.text)
            self.assertIsInstance(r.json()["detail"], str)
        typed, answered = {}, {}
        typed["handoff-confirmed, a tab"] = (
            "Called her back on " + _number("\t") + " at the lodge")
        answered["handoff-confirmed, a tab"] = self.client.post(
            handoff, json={"reason": typed["handoff-confirmed, a tab"]})
        for name, value in (("' - '", _number(" - ")),
                            ("two spaces", _number("  ")),
                            ("', '", _number(", ")),
                            ("'ext' glued on", _number("-") + "ext. 12")):
            key = "discharge, " + name
            typed[key] = "Called her back on " + value + " at the lodge"
            answered[key] = self.client.post(self._owed_audience(),
                                             json={"reason": typed[key]})
        beat = gh.cutc_beat(self, None, "fictional-1116-audit",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, r.text)
        exported = {s for e in r.json()["events"]
                    for s in _strings(e["payload"])}
        got = {k: (answered[k].status_code, typed[k] in exported)
               for k in typed}
        self.assertEqual(got, {k: (422, False) for k in typed})


if __name__ == "__main__":
    unittest.main()
