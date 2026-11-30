"""EX1 (#483) composed with #937 (#512): WHERE "A HIGH-NEED PERSON WITH NO
PHONE IS PAGED AT THE SEND" MEETS "A DISPATCH THAT EXPIRES OWES EVERY PERSON
IT DID NOT REACH".

#937 (the founder, 24 November 2026: "At once, at the send"): on a notice that
overrides quiet hours and is not a confession, a high-need person whose text
leg is `no_endpoint` at the mint is followed up on the send beat under
`endpoint_suppressed`, and the page lane pages that task once. #483 (design A):
a dispatch whose own clock ends it before it finished ends `dispatch_expired`,
and every signed person its end did not prove reached is owed a human's last
inch under `dispatch_expired`, read from the approval's snapshot.

Both rules end in `restore_reach.derive_unreached`, and the task opener keeps
one open task per person per notice and never reopens one a human resolved.
The ways they can meet, named before the witnesses:
  M1  the dispatch expires DURING its send pass: is she paged at the send, at
      the expiry, both, or once? (once, at the send; her task keeps its word);
  M2  the dispatch expires BEFORE its send pass minted a row: no `no_endpoint`
      row exists, so #937's rule has nothing to read, and #483's must owe her
      (and page her once, as a high-need task);
  M3  #937's rule must not reach an ordinary person: on the expiry she is
      owed under `dispatch_expired`, and never paged;
  M4  a human walked her at the send, then the dispatch expired: the end must
      not reopen her task or page her again;
  M5  her email's wire refused or unreachable at the send: she is still paged,
      once, and the expiry adds nothing;
  M6  (not reachable for an ordinary notice, so not witnessed: an approved
      notice whose expiry passes before its first send pass. Its expiry is
      seated AT the send (`run_send`: `COALESCE(expiry, send clock + 7 days)`),
      so it has none to pass; a confession, which carries a selected window,
      is outside #937's rule.)

Every act is a public entry: the console's approve and roster routes,
`worker.beat` with the send clock passed in (never the wall clock) and a
daytime window, the resolve route. The clock that ends a dispatch mid-pass is
the database's, passed by construction inside a wire call. One witness (M2)
is seated and says so: a dispatch the clock overtook before its rows were
minted cannot be driven through a public entry (the fence and the mint are
one call), so its notice is set `dispatching` directly, as
`test_lifecycle`'s due-dispatch witness does.

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import pathlib
import sys
import unittest
from datetime import timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.tests import test_dispatch_expiry_handoff as ho  # noqa: E402
from packages.spine.tests import test_no_phone_paged_at_the_send as np  # noqa: E402
from packages.spine.tests import test_sms_accept_is_dispatched as sa  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1
ONCALL_PHONE = np.ONCALL_PHONE


class DispatchExpiryNoPhone(unittest.TestCase):
    _wf = wf.WithdrawnFallback.__dict__
    _np = np.NoPhonePagedAtTheSend.__dict__
    setUpClass = _wf["setUpClass"]
    setUp = _np["setUp"]
    _person = _np["_person"]
    _number, _drafted = _wf["_number"], _wf["_drafted"]
    _sign_in, _approve = _wf["_sign_in"], _wf["_approve"]
    _db_now, _tasks = _wf["_db_now"], _wf["_tasks"]
    _pages_for = sa.SmsAcceptIsDispatched.__dict__["_pages_for"]

    # ── fixture ──────────────────────────────────────────────────────
    def _people(self, urgency, people):
        """`people`: `{key: how}`; refs sort in the keys' order."""
        tag = wf._letters()
        refs = {k: f"{k}-{tag}" for k in people}
        notice, phone = self._drafted(urgency, {refs[k]: how
                                                for k, how in people.items()})
        self._approve(notice)
        return notice, refs, {k: phone[refs[k]] for k in people}

    def _beat(self, send_clock, notice, sms=None, mail=None):
        """One whole beat in business hours. Returns how many pages were
        written on it for THIS notice's people (the class shares one
        database, so the on-call's phone also hears other witnesses'
        pages; a page is per task, and the one-try unique delivers it
        once)."""
        before = len(self._pages_for(notice))
        sms = sms or ho.Wire()
        out = worker.beat(self.conn, tenant_id=T1, adapter=sms,
                          email_adapter=mail or ho.Wire(), now=wf.NOW,
                          send_clock=send_clock, window_at=sa._DAYTIME)
        for organ in ("lifecycle", "dispatch", "last_inch", "page",
                      "page_delivery"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        written = len(self._pages_for(notice)) - before
        if written:
            self.assertIn(ONCALL_PHONE, sms.sent,
                          "a page was written and never delivered")
        return written

    def _clock_passes(self, notice):
        """THE INJECTED CLOCK: the database's clock passes the notice's own
        expiry, from inside a wire call."""
        def reach():
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET expiry = "
                            "clock_timestamp() - interval '1 minute' "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (T1, notice))
        return reach

    def _state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            return cur.fetchone()[0]

    def _expiring_mid_pass(self, people, *, mail=None):
        """An urgent notice for Ann (both channels) and `people`; the clock
        passes its expiry inside Ann's text, on the send beat. Returns
        (notice, refs, pages on the send beat, s0)."""
        notice, ref, phone = self._people("urgent", {"ann": {}, **people})
        s0 = self._db_now()
        sms = ho.Wire(on_send={phone["ann"]: self._clock_passes(notice)})
        paged = self._beat(s0, notice, sms=sms, mail=mail)
        self.assertEqual(self._state(notice), "dispatching",
                         "the dispatch was not cut short by its clock")
        return notice, ref, paged, s0

    # ── M1 ───────────────────────────────────────────────────────────
    def test_M1_EXPIRING_during_the_send_she_is_paged_ONCE_at_the_send(self):
        """M1. Hana is high-need with an email and no phone. The clock ends
        the dispatch during its send pass, before her email is handed over.
        On the send beat she is tasked under `endpoint_suppressed` and the
        on-call is paged once (#937). On the next beat the clock's end
        (`dispatch_expired`) owes Ann, who was not proven reached; Hana's
        task stands as it was, and nobody is paged a second time."""
        notice, ref, paged, s0 = self._expiring_mid_pass(
            {"hana": {"phone": False, "high_need": True}})
        hana, ann = ref["hana"], ref["ann"]
        self.assertEqual(paged, 1, "she was not paged at the send")
        self.assertEqual(self._tasks(notice),
                         {hana: [("endpoint_suppressed", True, True)]})
        self.assertEqual(self._beat(s0 + timedelta(minutes=1), notice), 0,
                         "she was paged a second time at the expiry")
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(self._tasks(notice), {
            hana: [("endpoint_suppressed", True, True)],
            ann: [("dispatch_expired", False, True)]})
        self.assertEqual(self._pages_for(notice), [hana])

    # ── M2 ───────────────────────────────────────────────────────────
    def test_M2_EXPIRED_before_any_row_was_minted_she_is_owed_and_paged_once(
            self):
        """M2 (seated: see the module docstring). The clock ended the
        dispatch before its rows were minted, so no `no_endpoint` row
        exists and #937's rule has nothing to read. The end owes every
        signed person from the snapshot: Hana (high-need, no phone) under
        `dispatch_expired`, paged once; Olu (ordinary, no phone) under
        `dispatch_expired`, never paged."""
        notice, ref, _ = self._people("urgent", {
            "hana": {"phone": False, "high_need": True},
            "olu": {"phone": False}})
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() - interval '1 minute' "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))
        s0 = self._db_now()
        self.assertEqual(self._beat(s0, notice), 1)
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(self._tasks(notice), {
            ref["hana"]: [("dispatch_expired", True, True)],
            ref["olu"]: [("dispatch_expired", False, True)]})
        self.assertEqual(self._beat(s0 + timedelta(minutes=1), notice), 0)
        self.assertEqual(self._pages_for(notice), [ref["hana"]])

    # ── M3 ───────────────────────────────────────────────────────────
    def test_M3_an_ORDINARY_person_with_no_phone_is_owed_at_the_EXPIRY_only(
            self):
        """M3. Olu has an email and no phone and is not high-need. #937's
        rule is not his: the send beat tasks and pages nobody for him. The
        clock's end owes him under `dispatch_expired`, and he is never
        paged."""
        notice, ref, paged, s0 = self._expiring_mid_pass(
            {"olu": {"phone": False}})
        self.assertEqual(paged, 0)
        self.assertEqual(self._tasks(notice), {},
                         "#937's rule reached an ordinary person")
        self._beat(s0 + timedelta(minutes=1), notice)
        self.assertEqual(self._tasks(notice)[ref["olu"]],
                         [("dispatch_expired", False, True)])
        self.assertEqual(self._pages_for(notice), [])

    # ── M4 ───────────────────────────────────────────────────────────
    def test_M4_WALKED_at_the_send_then_EXPIRED_not_reopened_not_repaged(
            self):
        """M4. Hana is paged at the send, and a named human walks her
        (the escalations route). Then the clock ends the dispatch: her
        resolved task is not reopened, no second task opens for her, and
        nobody is paged again."""
        notice, ref, paged, s0 = self._expiring_mid_pass(
            {"hana": {"phone": False, "high_need": True}})
        hana = ref["hana"]
        self.assertEqual(paged, 1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT task_id FROM spine.restore_reach_tasks "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "AND member_ref = %s", (T1, notice, hana))
            (task,) = cur.fetchone()
        self._sign_in()
        r = self.client.post(f"/api/console/escalations/{task}/resolve",
                             json={"reason": "walked to her door and read "
                                             "her the notice"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._beat(s0 + timedelta(minutes=1), notice), 0)
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(self._tasks(notice)[hana],
                         [("endpoint_suppressed", True, False)],
                         "the end reopened or doubled a task a human closed")
        self.assertEqual(self._pages_for(notice), [hana])

    # ── M5 ───────────────────────────────────────────────────────────
    def test_M5_her_email_UNREACHABLE_at_the_send_paged_once_expiry_adds_none(
            self):
        """M5. Hana's email wire cannot be reached at the send (#939: her
        row stays `queued`, owed). She is still paged at the send, once,
        under `endpoint_suppressed`. Then the clock passes the notice's
        expiry and its end comes: her task stands, no second page."""
        notice, ref, _ = self._people("urgent", {
            "hana": {"phone": False, "high_need": True}})
        hana = ref["hana"]
        s0 = self._db_now()
        unreachable = ho.Wire()
        unreachable.modes = _AllModes("unreachable")
        self.assertEqual(self._beat(s0, notice, mail=unreachable), 1)
        self.assertEqual(self._tasks(notice)[hana],
                         [("endpoint_suppressed", True, True)])
        self._clock_passes(notice)()
        self.assertEqual(self._beat(s0 + timedelta(minutes=1), notice,
                                    mail=unreachable), 0)
        self.assertEqual(self._tasks(notice)[hana],
                         [("endpoint_suppressed", True, True)])
        self.assertEqual(self._pages_for(notice), [hana])

    def test_M5b_her_email_REFUSED_at_the_send_paged_once_expiry_adds_none(
            self):
        """M5. Hana's email is refused at the send, on a live notice: her
        channel is dead, she is paged once (R6's word comes first:
        `channel_failed`). Then the clock passes the notice's expiry and its
        end comes: her task stands, no second page."""
        notice, ref, _ = self._people("urgent", {
            "hana": {"phone": False, "high_need": True}})
        hana = ref["hana"]
        s0 = self._db_now()
        refused = ho.Wire()
        refused.modes = _AllModes("refused")
        self.assertEqual(self._beat(s0, notice, mail=refused), 1)
        self.assertEqual(self._tasks(notice)[hana],
                         [("channel_failed", True, True)])
        self._clock_passes(notice)()
        self.assertEqual(self._beat(s0 + timedelta(minutes=1), notice), 0)
        self.assertEqual(self._tasks(notice)[hana],
                         [("channel_failed", True, True)])
        self.assertEqual(self._pages_for(notice), [hana])


class _AllModes(dict):
    """A wire mode for every endpoint."""

    def __init__(self, mode):
        super().__init__()
        self.mode = mode

    def get(self, key, default=None):
        return self.mode


if __name__ == "__main__":
    unittest.main()
