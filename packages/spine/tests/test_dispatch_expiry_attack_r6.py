"""EX1 (#483) composed on SMS-1 (#512), ATTACKED (round six): where the
clock's end of a dispatch meets the live-channel rule.

Two rules read one person in `restore_reach.derive_unreached`:
  * SMS-1: on a notice that is not a confession, nobody is tasked while a
    channel of hers is live; a surviving suppression waits for that;
  * EX1 (design A, the founder's answer A on #717): when the notice's own
    clock ends its dispatch, every signed person the end did not prove
    reached (the end's own seal, `reached_at_end`) is owed one follow-up,
    now, under `dispatch_expired`.

Cases at their boundary, each through the public entries: a signed seat
approves and resolves through the console's routes; `worker.beat` sends
through the fake wires, ends the dispatch, sweeps and pages; the signed
escalations list and the case room's notices read are what an operator
reads. A carrier's report enters at the store (`send.record_dlr(channel=
"sms")`): SMS-1 has no carrier door. The clock is the database's, moved by
the notice's own expiry inside a provider call that has not returned:
state held by construction (a provider call, a held card lock, an injected
wait between two statements), never by speed.

  * A (passes): a carrier's "delivered" racing the clock's end, in both
    orders behind a held card lock: she is listed exactly when the end's
    own seal does not prove her reached; a high-need person is paged once
    or never accordingly.
  * B (OPEN, a second worker): the end and a carrier's "delivered" landing
    between the sweep's two reads tasks a person the end's own seal proves
    reached, under the sentence "the record does not confirm reach".
  * C (passes): a suppression beside a row still queued at the end, the
    high-need one included: untasked while the text is live, tasked once
    and paged once at the end.
  * D (passes): a seat that ends the notice keeps SMS-1's rule, not EX1's.
  * G (passes, #515): the case room's ladder separates withheld fates by
    their recorded `why` (`opted_out` vs `notice_dispatch_expired`, etc.), so
    at a clock's end the founder's STOP sentence attaches only to SMS
    `opted_out` rows and never to messages the clock withdrew.

The campus and its helpers are `test_withdrawn_fallback`'s and
`test_sms_accept_is_dispatched`'s, borrowed whole (never inherited, so their
tests do not run here). Every extra connection is opened outside the class,
as `test_dispatch_expiry_live` does. Fictional data: example.edu mail,
dialable 201-555-01xx numbers.
"""
import pathlib
import re
import sys
import time
import types
import unittest
from concurrent.futures import ThreadPoolExecutor

from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not their classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_dispatch_expiry_live as live  # noqa: E402
from packages.spine.tests import test_sms_accept_is_dispatched as sa  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1
REASON = "dispatch_expired"
CONSOLE_WEB = pathlib.Path(__file__).resolve().parents[3] / "web" / "src" / "console"
LEXICON = CONSOLE_WEB / "lexicon.ts"
CASEROOM = CONSOLE_WEB / "CaseRoom.tsx"
WITHHELD_WHY = CONSOLE_WEB / "WithheldWhy.tsx"


def _connect(name):
    """Another worker's or door's connection (the product's shape:
    autocommit, the tenant set at connect), on the class's database."""
    conn = psycopg.connect(db_util.DSN, autocommit=True,
                           application_name=name)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
    return conn


def _lock_waiters():
    with _connect("ex1r6-observer") as obs, obs.cursor() as cur:
        cur.execute("SELECT count(*) FROM pg_stat_activity WHERE "
                    "datname = current_database() AND "
                    "wait_event_type = 'Lock'")
        return cur.fetchone()[0]


def _until_waiters(n):
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if _lock_waiters() == n:
            return True
        time.sleep(0.02)
    return False


class _SendSeam(types.ModuleType):
    """`packages.spine.notify.send` as `derive_unreached` imports it, with a
    hook run once at the moment it asks for `_signed_audience`: after the
    sweep's first read (every person's rows) and before its second (the
    notices the clock ended). The real module answers everything."""

    def __init__(self, real, hook):
        super().__init__(real.__name__)
        self._real, self._hook, self._fired = real, hook, False

    def __getattr__(self, name):
        if name == "_signed_audience" and not self._fired:
            self._fired = True
            self._hook()
        return getattr(self._real, name)


class DispatchExpiryAttackR6(unittest.TestCase):
    _wf = wf.WithdrawnFallback.__dict__
    _sa = sa.SmsAcceptIsDispatched.__dict__

    @classmethod
    def setUpClass(cls):
        cls._wf["setUpClass"].__func__(cls)

    _number, _person, _drafted = _wf["_number"], _wf["_person"], _wf["_drafted"]
    _sign_in, _approve, _resolve = (_wf["_sign_in"], _wf["_approve"],
                                    _wf["_resolve"])
    _db_now, _rows, _tasks = _wf["_db_now"], _wf["_rows"], _wf["_tasks"]
    _escalations, _notice_state = _wf["_escalations"], _wf["_notice_state"]
    _card, _row, _carrier = _sa["_card"], _sa["_row"], _sa["_carrier"]
    _pages_for, _oncall, _rungs = (_sa["_pages_for"], _sa["_oncall"],
                                   _sa["_rungs"])
    _texted = _sa["_texted"]

    def _other(self, name):
        conn = _connect(name)
        self.addCleanup(conn.close)
        return conn

    def _whole_beat(self, conn, **seams):
        out = worker.beat(conn, tenant_id=T1, now=wf.NOW,
                          window_at=sa._DAYTIME, **seams)
        for organ in ("lifecycle", "last_inch"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _bring_the_clock(self, conn, notice):
        with conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = clock_timestamp() "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T1, notice))

    def _the_end(self, notice):
        """The end's own seal: `reached_at_end`, delivery ids."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = 'notice.expired' AND "
                        "payload->>'notice_id' = %s", (T1, str(notice)))
            (seal,) = [p for (p,) in cur.fetchall()]
        return seal

    def _delivery(self, notice, ref, channel="sms"):
        with self.conn.cursor() as cur:
            cur.execute("SELECT delivery_id::text FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s AND recipient_ref = %s AND "
                        "channel = %s", (T1, notice, ref, channel))
            return cur.fetchone()[0]

    def _opted_out(self, ref, channel, endpoint):
        """Her own STOP on this channel, as the roster mirror carries it: a
        contact changes by supersession only (0070's F4)."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.member_contacts SET superseded_at = "
                        "now() WHERE tenant_id = %s AND member_ref = %s AND "
                        "channel = %s AND superseded_at IS NULL",
                        (T1, ref, channel))
            self.assertEqual(cur.rowcount, 1)
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s,true)",
                (T1, ref, channel, endpoint, wf.NOW, wf.NOW))

    # ── A · the carrier's report and the clock's end, at once ─────────────
    def test_A_a_report_racing_the_end_lists_her_exactly_when_the_end_did_not_prove_her(
            self):
        """Pia (high-need, no email) has a text the provider took; Zed's
        text is in the provider's hands. Inside that call the notice's own
        clock reaches the database's clock, and a second worker's end and
        the carrier's "delivered" for Pia both wait on a held card lock, in
        each order. Whichever wins, the end's seal and the operator's list
        agree: listed (`dispatch_expired`, high-need, the notice's owner)
        and paged once exactly when the seal does not prove her reached;
        neither listed nor paged when it does. Her report is recorded in
        both orders. Zed is listed in both."""
        self._oncall()
        for order in ("report_first", "end_first"):
            with self.subTest(order=order):
                tag = wf._letters()
                pia, zed = f"wf-p-pia-{tag}", f"wf-z-zed-{tag}"
                notice, phone = self._drafted("elevated", {
                    pia: {"email": False, "high_need": True},
                    zed: {"email": False}})
                self._approve(notice)
                card = self._card(notice)
                side = self._other(f"ex1r6-a-side-{order}")
                door = self._other(f"ex1r6-a-door-{order}")
                holder = self._other(f"ex1r6-a-holder-{order}")
                outcome = {}

                def in_flight():
                    state, _, receipt, _ = self._row(notice, pia, "sms")
                    self.assertEqual(state, "dispatched")
                    self._bring_the_clock(side, notice)

                    def end():
                        return worker._expire(side, tenant_id=T1)

                    def report():
                        send_mod.record_dlr(door, tenant_id=T1,
                                            provider_ref=receipt,
                                            status="delivered", channel="sms")
                        return "reported"

                    acts = ((report, end) if order == "report_first"
                            else (end, report))
                    self.assertEqual(_lock_waiters(), 0)
                    with ThreadPoolExecutor(max_workers=2) as pool:
                        with holder.transaction(), holder.cursor() as cur:
                            cur.execute(
                                "SELECT 1 FROM spine.cards WHERE "
                                "tenant_id = %s AND card_id = %s "
                                "FOR NO KEY UPDATE", (T1, card))
                            first = pool.submit(acts[0])
                            self.assertTrue(_until_waiters(1))
                            second = pool.submit(acts[1])
                            self.assertTrue(_until_waiters(2))
                        outcome["results"] = [first.result(timeout=30),
                                              second.result(timeout=30)]

                wire = live.HeldAt(during={phone[zed]: in_flight})
                self._whole_beat(self.conn, adapter=wire,
                                 email_adapter=wf.Mail())
                self.assertEqual(wire.during, {}, "Zed's text never left")
                self._whole_beat(self.conn)
                self.assertEqual(self._notice_state(notice), REASON)
                proven = (self._delivery(notice, pia)
                          in self._the_end(notice)["reached_at_end"])
                self.assertEqual(proven, order == "report_first",
                                 "the end's seal and the lock order disagree")
                self.assertEqual(self._row(notice, pia, "sms")[0],
                                 "gateway_accepted",
                                 "the carrier's report was not recorded")
                listed = self._escalations(notice)[1]
                self.assertEqual(listed.get(zed),
                                 (REASON, False, wf.OWNER, REASON))
                if proven:
                    self.assertNotIn(pia, listed,
                                     "the end proved her reached and the "
                                     "list says the record does not")
                    self.assertEqual(self._pages_for(notice), [])
                else:
                    self.assertEqual(listed.get(pia),
                                     (REASON, True, wf.OWNER, REASON))
                    self.assertEqual(self._pages_for(notice), [pia])
                self.assertTrue(all(len(v) == 1 for v in
                                    self._tasks(notice).values()),
                                self._tasks(notice))

    # ── B · the end between the sweep's two reads ─────────────────────────
    def test_B_a_person_the_ends_seal_proves_reached_is_never_handed_to_a_human_as_unconfirmed(
            self):
        """A second worker sweeps while a third ends the dispatch. Pia's
        text has been taken by the provider; Zed's is in the provider's
        hands. While Zed's call is open, worker two runs its whole beat. Its
        last-inch sweep reads every person's rows (the notice still
        `dispatching`, Pia's text live), and before it reads which notices
        the clock ended, the carrier reports Pia delivered and worker three
        ends the dispatch: the end's own seal lists Pia's delivery as
        reached. The sweep's terminal set is built from its first read, so
        Pia is tasked `dispatch_expired`: the operator reads "The record
        does not confirm reach for this person. A human must check the last
        inch." about a person the record proves was reached, and the task
        stays open on every later beat.

        OPEN, not blocking: the end comes only from a worker's lifecycle
        organ, so it can fall inside a sweep only when a second worker runs
        on the campus, a condition nobody has said we support. The harm is
        a duplicate, never a drop: a human calls a person who was reached,
        and the record of her follow-up contradicts the end's seal."""
        tag = wf._letters()
        pia, zed = f"wf-p-pia-{tag}", f"wf-z-zed-{tag}"
        notice, phone = self._drafted("elevated", {
            pia: {"email": False}, zed: {"email": False}})
        self._approve(notice)
        two = self._other("ex1r6-b-worker-two")
        three = self._other("ex1r6-b-worker-three")
        door = self._other("ex1r6-b-door")
        seen = {}

        def between_the_reads():
            receipt = self._row(notice, pia, "sms")[2]
            send_mod.record_dlr(door, tenant_id=T1, provider_ref=receipt,
                                status="delivered", channel="sms")
            self._bring_the_clock(three, notice)
            seen["end"] = worker._expire(three, tenant_id=T1)

        def in_flight():
            self.assertEqual(self._row(notice, pia, "sms")[0], "dispatched")
            seam = _SendSeam(send_mod, between_the_reads)
            with mock.patch.dict(sys.modules,
                                 {"packages.spine.notify.send": seam}):
                self._whole_beat(two)
            self.assertTrue(seam._fired, "the sweep never reached its "
                            "second read")

        wire = live.HeldAt(during={phone[zed]: in_flight})
        self._whole_beat(self.conn, adapter=wire, email_adapter=wf.Mail())
        self.assertEqual(seen["end"].get("dispatch_expired"), 1, seen)
        self._whole_beat(self.conn)
        self.assertIn(self._delivery(notice, pia),
                      self._the_end(notice)["reached_at_end"],
                      "the construction failed: the end did not prove her")
        self.assertIn(zed, self._escalations(notice)[1])
        self.assertNotIn(
            pia, self._escalations(notice)[1],
            "a person the end's own seal proves reached is on the operator's "
            "list as one the record does not confirm reached")

    # ── C · a suppression beside a row still queued at the end ────────────
    def test_C_a_suppression_beside_a_row_still_queued_at_the_end_is_tasked_once_and_paged_once(
            self):
        """Zed's text is in the provider's hands when the clock ends the
        dispatch; Opal (her email opted out) and Hugh (high-need, no email
        on file) sort after Zed, so each one's text is still queued. Before
        the end (a second worker's whole beat inside Zed's call) neither is
        tasked and nobody is paged: a queued text is live and a surviving
        suppression is not her moment. At the end each is tasked once,
        `dispatch_expired`; Hugh is paged once; a later beat adds nothing;
        both queued texts were withdrawn, never sent."""
        self._oncall()
        tag = wf._letters()
        zed, opal, hugh = (f"wf-m-zed-{tag}", f"wf-q-opal-{tag}",
                           f"wf-r-hugh-{tag}")
        notice, phone = self._drafted("elevated", {
            zed: {"email": False}, opal: {},
            hugh: {"email": False, "high_need": True}})
        self._opted_out(opal, "email", f"{opal}@example.edu")
        self._approve(notice)
        side = self._other("ex1r6-c-side")
        before = {}

        def in_flight():
            rows = self._rows(notice)
            self.assertEqual((rows[(opal, "sms")][0], rows[(hugh, "sms")][0],
                              rows[(opal, "email")]),
                             ("queued", "queued",
                              ("endpoint_suppressed", "opted_out")))
            self._whole_beat(side)
            before["tasks"] = {m: v for m, v in self._tasks(notice).items()
                               if m in (opal, hugh)}
            before["pages"] = self._pages_for(notice)
            self._bring_the_clock(side, notice)
            self.assertEqual(worker._expire(side, tenant_id=T1)
                             .get("dispatch_expired"), 1)

        wire = live.HeldAt(during={phone[zed]: in_flight})
        self._whole_beat(self.conn, adapter=wire, email_adapter=wf.Mail())
        self.assertEqual((before["tasks"], before["pages"]), ({}, []),
                         "tasked or paged while her text was still queued")
        for _ in range(2):
            self._whole_beat(self.conn)
        tasks = self._tasks(notice)
        self.assertEqual({m: tasks.get(m) for m in (opal, hugh)},
                         {opal: [(REASON, False, True)],
                          hugh: [(REASON, True, True)]})
        self.assertEqual(self._pages_for(notice), [hugh])
        rows = self._rows(notice)
        for who in (opal, hugh):
            self.assertEqual(rows[(who, "sms")][0], "endpoint_suppressed")
            self.assertIn(": never sent", rows[(who, "sms")][1])
        self.assertEqual(rows[(opal, "email")],
                         ("endpoint_suppressed", "opted_out"))

    # ── D · a seat's end keeps SMS-1's rule ──────────────────────────────
    def test_D_a_notice_a_seat_ends_keeps_the_live_channel_rule_and_its_words(
            self):
        """A notice whose dispatch finished and that a named seat resolves
        is not a clock-ended dispatch: SMS-1's rule decides, unchanged. Ann
        (no email on file) and Hal (high-need, no email on file) were texted
        moments ago: their texts are live, so the resolve tasks nobody and
        pages nobody. Ben and Hap, texted 31 minutes ago, are past their
        window: each is tasked once by the clock of the channel
        (`unreached_timeout`), Hap paged once; nobody is ever
        `dispatch_expired`."""
        self._oncall()
        fresh = {f"wf-ann-{wf._letters()}": {"email": False},
                 f"wf-hal-{wf._letters()}": {"email": False,
                                             "high_need": True}}
        aged = {f"wf-ben-{wf._letters()}": {"email": False},
                f"wf-hap-{wf._letters()}": {"email": False,
                                            "high_need": True}}
        results = {}
        for name, people, minutes in (("fresh", fresh, 0), ("aged", aged, 31)):
            notice, _, _, _ = self._texted(people, minutes_ago=minutes,
                                           sweep=False, mail=True)
            self.assertEqual(self._notice_state(notice), "notice_active")
            self._resolve(notice)
            for _ in range(2):
                self._whole_beat(self.conn)
            self.assertEqual(self._notice_state(notice), "notice_resolved")
            results[name] = (self._tasks(notice), self._pages_for(notice))
        self.assertEqual(results["fresh"], ({}, []))
        ben, hap = sorted(aged)
        self.assertEqual(results["aged"],
                         ({ben: [("unreached_timeout", False, True)],
                           hap: [("unreached_timeout", True, True)]},
                          [hap]))

    # ── G · what the case room's ladder says at a clock's end ─────────────
    def test_G_the_ladder_never_says_people_texted_STOP_whose_messages_the_clock_withdrew(
            self):
        """The goal's question, from the case room's side: when the clock
        ends a dispatch, can the operator tell what the wire did? Sid's own
        SMS said STOP (her contact is opted out); Zed's text is in the
        provider's hands at the end; Quin and Rue sort after Zed, so their
        texts and every held email are still queued, and the end withdraws
        them, "never sent".

        Cured (#515): `notice_read.py` serves each withheld cause as its own
        `endpoint_suppressed` rung carrying `why` (`opted_out` vs
        `notice_dispatch_expired`), and `CaseRoom.tsx` + `WithheldWhy.tsx`
        attach the founder's L355 STOP sentence ONLY when
        `channel == "sms" and state == "endpoint_suppressed" and why == "opted_out"`,
        while clock-withdrawn rows render the non-STOP `notice_dispatch_expired`
        operator label (`DRAFT, not locked`)."""
        tag = wf._letters()
        sid, zed, quin, rue = (f"wf-l-sid-{tag}", f"wf-m-zed-{tag}",
                               f"wf-q-quin-{tag}", f"wf-r-rue-{tag}")
        notice, phone = self._drafted("elevated", {
            sid: {}, zed: {}, quin: {}, rue: {}})
        self._opted_out(sid, "sms", phone[sid])
        self._approve(notice)
        side = self._other("ex1r6-g-side")

        def in_flight():
            self._bring_the_clock(side, notice)
            self.assertEqual(worker._expire(side, tenant_id=T1)
                             .get("dispatch_expired"), 1)

        wire = live.HeldAt(during={phone[zed]: in_flight})
        self._whole_beat(self.conn, adapter=wire, email_adapter=wf.Mail())
        self._whole_beat(self.conn)
        rows = self._rows(notice)
        said_stop = {"sms": 0, "email": 0}
        withdrawn = {"sms": 0, "email": 0}
        for (_, channel), (state, detail) in rows.items():
            if state == "endpoint_suppressed" and detail == "opted_out":
                said_stop[channel] += 1
            if state == "endpoint_suppressed" and ": never sent" in detail:
                withdrawn[channel] += 1
        self.assertEqual(said_stop, {"sms": 1, "email": 0})
        self.assertGreaterEqual(withdrawn["sms"], 2, rows)
        self.assertGreaterEqual(withdrawn["email"], 1, rows)

        stop_words = re.search(
            r"'delivery:endpoint_suppressed':\s*'([^']*)'",
            LEXICON.read_text(encoding="utf-8")).group(1)
        caseroom_src = CASEROOM.read_text(encoding="utf-8")
        caseroom_code = re.sub(
            r"\{\s*/\*.*?\*/\s*\}|/\*.*?\*/|//[^\n]*",
            "",
            caseroom_src,
            flags=re.S,
        )
        self.assertRegex(
            caseroom_code,
            r"function saysStop\(d: DeliveryRung\): boolean \{\s*"
            r"return !hasWireRefusal\(d\.refused\)\s*"
            r"&& d\.state === 'endpoint_suppressed' && d\.why === 'opted_out'\s*"
            r"&& chan\(d\.channel\) === chan\('sms'\)\s*\}",
            "CaseRoom.tsx saysStop() must restrict STOP wording strictly to non-refused SMS opted_out",
        )
        self.assertRegex(
            caseroom_code,
            r"function foldFates\(fates: DeliveryRung\[\]\): DeliveryRung\[\] \{\s*"
            r"const rows: DeliveryRung\[\] = \[\]\s*"
            r"for \(const d of fates\) \{\s*"
            r"const cause = withheldCauseKey\(d\.state, d\.why, saysStop\(d\)\)\s*"
            r"const refusal = wireRefusalKey\(d\.refused\)\s*"
            r"const same = rows\.find\(\(r\) => chan\(r\.channel\) === chan\(d\.channel\)\s*"
            r"&& r\.state === d\.state\s*"
            r"&& withheldCauseKey\(r\.state, r\.why, saysStop\(r\)\) === cause\s*"
            r"&& wireRefusalKey\(r\.refused\) === refusal\)\s*"
            r"if \(same\) same\.count \+= d\.count\s*"
            r"else rows\.push\(\{ \.\.\.d \}\)\s*"
            r"\}\s*return rows\s*\}",
            "CaseRoom.tsx foldFates() must group fates by withheldCauseKey(state, why, saysStop) and wireRefusalKey(refused)",
        )
        self.assertRegex(
            caseroom_code,
            r"\{fates\.map\(\(d\) => \{\s*"
            r"const wireRefused = hasWireRefusal\(d\.refused\)\s*"
            r"const held = d\.state === 'endpoint_suppressed' && !wireRefused\s*"
            r"const stop = saysStop\(d\)\s*"
            r"const cause = withheldCauseKey\(d\.state, d\.why, stop\)\s*"
            r"const refusal = wireRefusalKey\(d\.refused\)\s*"
            r"const said = wireRefused \|\| \(held && !stop\)\s*\?\s*null\s*:\s*sentence\(`delivery:\$\{d\.state\}`\)\s*"
            r"return \(\s*"
            r"<div className=\{`fate \$\{held \? 'held' : 'gone'\}`\}\s*"
            r"key=\{`\$\{chan\(d\.channel\)\}-\$\{d\.state\}-\$\{cause\}-\$\{refusal\}`\}>\s*"
            r"<b>\{held \? '◦' : '✕'\}</b>\{' '\}\s*"
            r"\{`\$\{d\.count\} \$\{chan\(d\.channel\)\} · `\}\s*"
            r"\{wireRefused && \(\s*"
            r"<WireRefusedLabel refused=\{d\.refused\} state=\{d\.state\} why=\{d\.why\} channel=\{chan\(d\.channel\)\} />\s*"
            r"\)\}\s*"
            r"\{!wireRefused && \(held && !stop\s*"
            r"\?\s*<WithheldWhyLabel why=\{d\.why\} channel=\{chan\(d\.channel\)\} />\s*"
            r":\s*\(said \?\? d\.state\)\)\}\s*"
            r"</div>\s*\)\s*\}\)\}",
            "CaseRoom.tsx Delivery fate map must gate delivery:endpoint_suppressed behind stop and render wire-refused/non-STOP causes via WireRefusedLabel/WithheldWhyLabel",
        )
        withheld_src = WITHHELD_WHY.read_text(encoding="utf-8")
        labels_match = re.search(
            r"export const WITHHELD_WHY_LABELS\b[^{]*\{(?P<body>.*?)\n\}",
            withheld_src,
            re.S,
        )
        self.assertIsNotNone(labels_match, "WithheldWhy.tsx missing WITHHELD_WHY_LABELS")
        withheld_labels = dict(re.findall(
            r"^\s*([a-z_]+)\s*:\s*'([^']+)'\s*,?\s*$",
            labels_match.group("body"),
            re.M,
        ))
        self.assertIn("notice_dispatch_expired", withheld_labels)
        self.assertNotRegex(
            withheld_labels["notice_dispatch_expired"],
            r"(?i)\bstop\b",
            "clock-withdrawn operator label must never claim STOP",
        )

        self._sign_in()
        resp = self.client.get(f"/api/console/cards/{self._card(notice)}/notices")
        self.assertEqual(resp.status_code, 200, resp.text)
        [card_notice] = [
            n for n in resp.json()["notices"] if n["notice_id"] == notice
        ]
        deliveries = card_notice["deliveries"]

        shown_as_stop = {"sms": 0, "email": 0}
        shown_as_dispatch_expired = {"sms": 0, "email": 0}
        for rung in deliveries:
            channel = rung["channel"]
            state = rung["state"]
            why = rung.get("why")
            count = rung["count"]
            honesty = rung["honesty"]
            if state != "endpoint_suppressed":
                self.assertIsNone(why, rung)
                continue
            self.assertEqual(honesty, "did_not_go", rung)
            self.assertFalse(rung["claims_read"], rung)
            if channel == "sms" and why == "opted_out":
                words = stop_words
            else:
                self.assertIn(why, withheld_labels, rung)
                words = withheld_labels[why]
            if re.search(r"\bstop\b", words, re.I):
                shown_as_stop[channel] += count
            if why == "notice_dispatch_expired":
                self.assertNotRegex(words, r"(?i)\bstop\b", rung)
                shown_as_dispatch_expired[channel] += count

        self.assertEqual(
            shown_as_stop, said_stop,
            f"the case room's ladder says {shown_as_stop} people "
            f"\"{stop_words}\" where the record shows {said_stop} said STOP "
            f"and {withdrawn} messages were withdrawn, never sent, by the "
            "clock's end")
        self.assertEqual(
            shown_as_dispatch_expired, withdrawn,
            f"clock-withdrawn rungs {shown_as_dispatch_expired} did not match "
            f"the record's withdrawn rows {withdrawn}: {deliveries}")


if __name__ == "__main__":
    unittest.main()
