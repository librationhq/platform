"""NOBODY WHO WAS RUNG BEFORE IS LEFT OUT NOW (#502, #3987, #4000).

Those changes ask of every page text whether it may still leave. This is the other half of the question: wherever a
telephone rang about an unanswered page before them, it still rings, and as often, unless nobody could be texted about it
in time and what it is about is over by now. Every kind of page, against who and which telephone the roster names when
the page's time runs out. Live PostgreSQL 18 under `spine_app`; the emergencies share one real minute, since 0127 lets
nobody move their deadline.

Fictional data only (`555-01xx`, fictional seat handles).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.escalation import APPEAL_KIND  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.tests import test_first_text_beside_backup_pg as beside  # noqa: E402

held, EMERGENCY = beside.held, "emergency_handoff"
PRIMARY, BACKUP, NEXT = held.PRIMARY, held.BACKUP, held.NEXT
NUMBERS = {"1": beside.ON_CALL, "2": beside.SECOND, "3": beside.THIRD}

#: BY HAND. `PRIMARY` on telephone 1 is on call when the page is written, beside `BACKUP` on 2. Then the roster names:
#: (on call, backup): (rung again once the time of a page that was texted is over,
#:                     rung about a page nobody could be texted about in time: before these changes, now)
ROSTERS = {
    "no change": (((PRIMARY, "1"), (BACKUP, "2")), "2", "2", "12"),
    "one telephone": (((PRIMARY, "1"), (BACKUP, "1")), "1", "1", "1"),
    "they change places": (((BACKUP, "2"), (PRIMARY, "1")), "1", "1", "12"),
    "they change places, not telephones": (((BACKUP, "1"), (PRIMARY, "2")), "2", "2", "12"),
    "next on call, the backup on the first one's telephone": (((NEXT, "3"), (BACKUP, "1")), "1", "1", "13"),
    "next on call on the backup's telephone": (((NEXT, "2"), (BACKUP, "3")), "3", "3", "23"),
    "next on call": (((NEXT, "3"), (BACKUP, "2")), "2", "2", "23"),
    "no backup": (((PRIMARY, "1"), None), "", "", "1"),
}
#: The same rosters, set once the page is bound to `BACKUP` on 2 and still held: that telephone rings, and beside it?
AFTER = {"one telephone": "12", "they change places": "2", "they change places, not telephones": "12",
         "next on call, the backup on the first one's telephone": "23", "next on call on the backup's telephone": "2",
         "next on call": "23", "no backup": "12"}
#: About an emergency 2 does not ring where the roster gives `BACKUP` another number by now: it may be a stranger's.
REPLACED = {"one telephone": "1", "they change places, not telephones": "1",
            "next on call, the backup on the first one's telephone": "3"}


class _Text(held._Open):
    def send(self):
        number, body, _ref = self.call
        name = next(n for n, whole in NUMBERS.items() if whole == number)
        page = held._page_of(body)
        rung = self.wire.rung.setdefault(page, "")
        self.wire.rung[page] += name
        super().send()
        if name not in rung and self.wire.first.get(page) == "no answer":
            raise SendAmbiguous("fictional: no answer came")
        if name not in rung and self.wire.first.get(page) == "refused":
            raise SendRefused("fictional: refused")
        return "SM-" + self.call[2][:8]


class _Phones(held.Wire):
    """`rung`: which telephones rang about which page. `first`: how the first text to each about a page ends, `no answer`
    or `refused`; every other one is taken."""

    def __init__(self):
        super().__init__()
        self.first, self.rung = {}, {}

    def open_send(self, *, endpoint, body, client_ref):
        super().open_send(endpoint=endpoint, body=body, client_ref=client_ref)
        return _Text(self, endpoint, body, client_ref)


class NoFewerTexts(beside._Beside):
    _O = held.OtherPagesThatCouldNotLeave
    _emergency = beside.rounds.TheOrder._emergency
    _confirm = held.EmergencyPagesThatCouldNotLeave._confirm
    _resolve, _answer_the_appeal, _of = _O._resolve, _O._answer_the_appeal, _O._of
    maxDiff = None
    KINDS, SEEN = (EMERGENCY,) + _O.KINDS, (EMERGENCY,) + _O.SEEN
    #: Every kind against these two rosters; against the others one of each sort: an emergency, an appeal, a kind whose
    #: end is seen and one whose end is not.
    EVERY_KIND, SORTS = ("no change", "one telephone"), (EMERGENCY, APPEAL_KIND, "escalation_task", "stopped_beat")

    def _app_conn(self, tenant):
        self._open = getattr(self, "_open", []) + [super()._app_conn(tenant)]
        return self._open[-1]

    def _hang_up(self):
        """So many campuses would hold more connections than the database has."""
        while self._open:
            self._open.pop().close()

    def _roster(self, t, places):
        """Written straight into the table: the console refuses one number for both (#3976), and rosters that were
        saved before it have one."""
        [revision] = self.owner.execute("SELECT max(revision) + 1 FROM spine.oncall_roster WHERE tenant_id = %s",
                                        (t,)).fetchone()
        for slot, place in zip(("primary", "backup"), places):
            if place is not None:
                self.owner.execute("INSERT INTO spine.oncall_roster (tenant_id, revision, slot, seat_ref, endpoint, set_by) "
                                   "VALUES (%s, %s, %s, %s, %s, %s)",
                                   (t, revision, slot, place[0], NUMBERS[place[1]], beside.DESK))

    def _settle(self, t, page, kind):
        {EMERGENCY: self._confirm, APPEAL_KIND: self._answer_the_appeal}.get(kind, self._resolve)(t, page)

    def _play(self):
        """{(in time or held, roster, when it is set, how the text ended, kind): the telephones that rang}, from the
        first text until none is left to send."""
        campuses = []
        for texted, ends in ((True, ("taken", "no answer", "refused", "over")), (False, ("taken", "no answer", "over"))):
            for set_when, names in (("in time", ROSTERS), *([("once it is over", AFTER)] if not texted else [])):
                for name in names:
                    t, wire = self._new_campus(BACKUP), _Phones()
                    if name == "one telephone" and set_when == "in time":
                        self._roster(t, ROSTERS[name][0])
                    pages = {(end, kind): self._emergency(t) if kind == EMERGENCY else self._page_about(t, kind, overdue=False)
                             for end in ends for kind in (self.KINDS if name in self.EVERY_KIND else self.SORTS)
                             if end != "over" or kind in self.SEEN}
                    first = {page: end for (end, _kind), page in pages.items()}
                    if texted:
                        wire.first = first
                        self._worker_beat(t, wire)
                        self.assertEqual(set(wire.rung), set(first), "a page nobody was texted about in time")
                    else:
                        self._freeze(t, True)
                    if set_when == "in time":
                        self._roster(t, ROSTERS[name][0])
                    self._hang_up()
                    campuses.append((texted, name, set_when, t, pages, first, wire))
        self._wait_out([page for *_c, pages, _f, _w in campuses for (_end, kind), page in pages.items() if kind == EMERGENCY])
        rung = {}
        for texted, name, set_when, t, pages, first, wire in campuses:
            self.owner.execute("UPDATE spine.pages SET ack_deadline = now() - interval '1 minute' "
                               "WHERE tenant_id = %s AND page_id = ANY(%s::uuid[])",
                               (t, [page for (_end, kind), page in pages.items() if kind != EMERGENCY]))
            for (end, kind), page in pages.items():
                if end == "over":
                    self._settle(t, page, kind)
            wire.first = {} if texted else first    # each page has one trouble: in time, or after it
            self._worker_beat(t, wire)      # it finds their time over: about these the next beat texts, and so on
            if set_when != "in time":
                self._roster(t, ROSTERS[name][0])
            if not texted:
                self._freeze(t, False)
            beats = 0
            while self._worker_beat(t, wire):
                beats += 1
                self.assertLess(beats, 40, "no end")
            self._hang_up()
            for (end, kind), page in pages.items():
                rung[texted, name, set_when, end, kind] = "".join(sorted(wire.rung.get(page, "")))
        return rung

    def _by_hand(self, texted, name, set_when, end, kind):
        """(the telephones that rang before these changes, those that ring now)"""
        (_on_call, backup), again, before, now = ROSTERS[name]
        if set_when != "in time":
            before, now = "2", REPLACED.get(name, AFTER[name]) if kind == EMERGENCY else AFTER[name]
        elif kind == APPEAL_KIND and backup is not None and backup[0] == PRIMARY:
            again, before, now = "", "", backup[1]     # whom an appeal's page is addressed to is never its backup
        if now and not before and kind not in self.SEEN:
            now = ""                                     # no backup, and nobody can see whether it still stands
        if texted:
            in_time = "11" if end == "no answer" else "1"
            before = in_time + ("" if kind == EMERGENCY else again)
            now = in_time + ("" if end == "over" and kind == EMERGENCY else again)
        else:
            times = 2 if end == "no answer" else 1
            before, now = "" if kind == EMERGENCY else before * times, "" if end == "over" else now * times
        return "".join(sorted(before)), "".join(sorted(now))

    def test_every_telephone_that_rang_before_still_rings_as_often(self):
        """RED if one telephone in both places is rung about a page in time and not again once that time is over, and if a
        page nobody could be texted about in time rings it twice. RED if the backup who is on call by now under another
        number is rung on one of the two alone, or about an emergency on both."""
        rung = self._play()
        wanted = {case: self._by_hand(*case)[1] for case in rung}
        self.assertEqual({case: (now, wanted[case]) for case, now in rung.items() if now != wanted[case]}, {})
        fewer = {case for case, now in rung.items() if Counter(self._by_hand(*case)[0]) - Counter(now)}
        self.assertEqual({end for *_c, end, _kind in fewer}, {"over"}, fewer)


if __name__ == "__main__":
    unittest.main()
