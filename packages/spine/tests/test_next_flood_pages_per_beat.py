"""THE NEXT FLOOD COUNTED FROM THE CLOSE: pages per beat after a close,
as a table against main (pull request 1150, the marks review's finding).

The marks review found that after a seat closes a flood, questions filed
in the same hour page the on-call once each on one beat, where main paged
once (main opened a new flood for them). That is a count over sets the
product declares, so the witness is a table over every value of each:
- the close body's one field (`FloodCloseIn`, both values);
- a shield seat present or absent (`record_requests.anyone_can_read`);
- the beat's window (the two values `window.py` returns);
- the number of questions filed after the close: 1, 2, `FLOOD_PER_HOUR`
  and `FLOOD_PER_HOUR` + 1 (the mark, read from the module).
Each cell is one episode on one database: a flood is open (filed until
one opens), the beat that pages it runs, a seat closes it, the seats leave
or stay, the beat that clears what is already due runs, then N questions
are filed through `/ask`, their clocks run out (their start moved earlier
by the owner connection, the maker's own seam), and ONE beat runs with the
window passed in. The cell is what that beat sent: the rows in
`spine.pages` of the two record-request kinds and the texts on the
fictional on-call's wire.

MAIN is the same table measured on the base's bytes of
`packages/spine/record_requests.py` (974d6eac, 1 December 2026), restored
byte for byte afterwards. A cell where this head sends more than main is
a road the change opened. Every campus, seat, word and number here is
fictional.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_ask_a_named_human as base  # noqa: E402

T1 = base.T1
OFFICER, BACKUP = base.OFFICER, base.BACKUP
RECORD_KINDS = ("record_request_unanswered", "record_request_flood")
WINDOWS = {"after_hours": base.AFTER_HOURS,
           "business_hours": base.BUSINESS}


def _counts():
    from packages.spine.record_requests import FLOOD_PER_HOUR
    return (1, 2, FLOOD_PER_HOUR, FLOOD_PER_HOUR + 1)


def _main(form, seated, window, n):
    """Main's pages on that beat (measured on the base's bytes, 1 December
    2026): with a seat and a business-hours beat, nothing; otherwise one,
    the new flood's page, because main's first question after the close
    opens a flood (the closed flood's questions are still in the hour)
    and it marks the rest."""
    return (0, 0) if seated and window == "business_hours" else (1, 1)


class PagesPerBeatAfterAClose(base._Flooding):

    def _record_pages(self):
        return self._q("SELECT count(*) FROM spine.pages WHERE tenant_id = %s "
                       "AND subject_kind = ANY(%s)", T1,
                       list(RECORD_KINDS))[0][0]

    def _open_flood(self):
        rows = self._q("SELECT request_id::text FROM spine.record_requests "
                       "WHERE tenant_id = %s AND flood_opens AND "
                       "flood_closed_at IS NULL", T1)
        return rows[0][0] if rows else None

    def _seated(self, seated):
        for handle in (OFFICER, BACKUP):
            self._q("UPDATE spine.operators SET active = %s WHERE "
                    "tenant_id = %s AND handle = %s", seated, T1, handle)
        from packages.spine.record_requests import anyone_can_read
        self.assertEqual(anyone_can_read(self.conn, T1), seated,
                         "fixture: the seats are not as the cell says")

    def _episode(self, label, form, seated, window, n):
        i = 0
        while self._open_flood() is None:
            self._asked(f"Fictional junk question {label} fill {i}.")
            i += 1
        self._beat(base.AFTER_HOURS, base.FakeWire())
        opener = self._open_flood()
        self._sign_in(BACKUP)
        r = self.client.post(
            f"/api/console/record-requests/floods/{opener}/end",
            json={"answer_all_not_a_record_request": form})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        try:
            self._seated(seated)
            self._beat(WINDOWS[window], base.FakeWire())
            after = [self._asked(f"Fictional junk question {label} "
                                 f"after {k}.")[1] for k in range(n)]
            for rid in after:
                self._age(rid, 241)
            before = self._record_pages()
            wire = base.FakeWire()
            self._beat(WINDOWS[window], wire)
            sent = self._record_pages() - before
            texts = sum(1 for e, _b, _c in wire.sent if e == base.EP_ONCALL)
        finally:
            self._seated(True)
        return sent, texts

    def test_after_a_close_no_beat_pages_more_than_main(self):
        from packages.spine.api.record_requests_api import FloodCloseIn
        self.assertEqual(
            {k: f.annotation for k, f in FloodCloseIn.model_fields.items()},
            {"answer_all_not_a_record_request": bool},
            "the close body changed: decide this table's rows")
        self._flood(30, "storm")
        table, worse = [], []
        for n in _counts():
            for form in (True, False):
                for seated in (True, False):
                    for window in WINDOWS:
                        label = f"{n}-{form}-{seated}-{window}"
                        got = self._episode(label, form, seated, window, n)
                        want = _main(form, seated, window, n)
                        table.append((n, form, seated, window, got, want))
                        if got[0] > want[0] or got[1] > want[1]:
                            worse.append(table[-1])
        lines = ["n | bulk answer | seated | window | this head "
                 "(pages, texts) | main"]
        lines += [f"{n} | {form} | {seated} | {window} | {got} | {want}"
                  for n, form, seated, window, got, want in table]
        print("\nPAGES PER BEAT AFTER A CLOSE\n" + "\n".join(lines),
              file=sys.stderr)
        self.assertEqual(
            worse, [], f"{len(worse)} of {len(table)} cells: one beat after "
                       "a close paged the on-call more than main does")


if __name__ == "__main__":
    unittest.main()
