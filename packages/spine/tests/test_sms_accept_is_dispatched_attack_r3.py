"""#512 · SMS-1, THE INDEPENDENT REVIEWER'S ATTACK ON THE HEAD THAT MEETS #898.

#898 (#873) keeps a notice the wire refuses from holding any other notice
back: its rows stay `queued` for ever with the refusal written on them, no
seal, and the beat's dispatch organ raises an alarm that names the notice and
the refusal's kind, never a person. SMS-1's round-one cure reads a `queued`
row as live (`restore_reach._LIVE`): while any channel of hers is live, a
surviving suppression (`no_endpoint`, `opted_out`) does not task her. This
module drives the two together, through the beat, on a campus whose beat
wires both seams.

  * P7 passes: on a refused notice, a high-need person whose text did leave
    (seated: the shape of a first leg sent before the refusal) is tasked and
    paged once at his first lapse, and the alarm names the notice on every
    beat and names nobody.
  * O5, OPEN (expected failure, #873): before SMS-1's cure, a person on a
    refused notice who has no email on file was followed up at once by the
    suppression road, and a high-need one paged. That road fired beside a
    live leg (round one's F1); the cure closes it, so on a refused notice
    those people now wait with their neighbours, untasked, until the notice
    ends. #898 says a refused notice's people have no task until #873's
    ending is designed; this is that remainder, now true of them too.
  * O6, OPEN (expected failure, #873): a person whose text left and whose
    window closed, and whose other leg the wire refuses, is never followed
    up (ordinary: her last channel is a queued row nothing will send).

The refused seals are HAND-MINTED, as #898's own witnesses mint them: no route
produces one (the approve route always hashes the bytes it seals). That is
the condition nobody has said we support, so both findings are OPEN.

Every act is a public entry where one exists: the console's approve route is
replaced by the hand-minted approval, then `worker.beat` arms, sends through
the fake wires, refuses, sweeps and pages. The campus and its helpers are
`test_withdrawn_fallback`'s and `test_sms_accept_is_dispatched`'s, borrowed
whole (never inherited, so their tests do not run here).

Fixtures are fictional: example.edu mail, dialable 201-555-01xx numbers.
"""
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    NEWEST_SNAPSHOT, artifact_hash, rendering_artifact)
from packages.spine.notify.token import snapshot_commitment  # noqa: E402
# Modules, not their classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_sms_accept_is_dispatched as sa  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = wf.T1


class RefusedNoticeMeetsTheLiveRule(unittest.TestCase):
    _wf = wf.WithdrawnFallback.__dict__
    _sa = sa.SmsAcceptIsDispatched.__dict__
    setUpClass = _wf["setUpClass"]
    _number, _person, _drafted = _wf["_number"], _wf["_person"], _wf["_drafted"]
    _db_now, _rows, _tasks = _wf["_db_now"], _wf["_rows"], _wf["_tasks"]
    _pages_for, _oncall = _sa["_pages_for"], _sa["_oncall"]

    # ── a notice the wire refuses ─────────────────────────────────────────
    def _refused(self, urgency, people):
        """Draft for `people`, then a HAND-MINTED approval whose seal covers
        other bytes (#898's `_other_bytes`): the wire refuses it as `seal`,
        and waiting never cures it. Returns the notice id."""
        notice, _ = self._drafted(urgency, people)
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id::text FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            card = cur.fetchone()[0]
            cur.execute(NEWEST_SNAPSHOT, (T1, card, False))
            snap = str(cur.fetchone()[0])
        art = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=snap,
                                 notice_id=notice)
        digest = artifact_hash({**art, "rendered_body": "other words"})
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact, "
                "snapshot_digest) VALUES (%s,%s,%s,'hand-minted seal "
                "(witness)',%s,%s,%s) RETURNING approval_id",
                (T1, card, wf.SEAT, digest, json.dumps(art),
                 snapshot_commitment(self.conn, tenant_id=T1,
                                     snapshot_id=snap)))
            approval = cur.fetchone()[0]
            cur.execute("UPDATE spine.notices SET state = 'approved', "
                        "approval_id = %s WHERE tenant_id = %s AND "
                        "notice_id = %s AND state = 'draft'",
                        (approval, T1, notice))
            self.assertEqual(cur.rowcount, 1)
        return notice

    def _two_seam_beat(self, wire=None):
        """One whole beat, both seams wired, the page lane's window seam in
        business hours (its any-hour arm alone pages). The dispatch organ's
        alarm is expected and returned; any other organ's error fails."""
        wire = wire or wf.Phones()
        out = worker.beat(self.conn, tenant_id=T1, adapter=wire,
                          email_adapter=wf.Mail(), now=wf.NOW,
                          send_clock=self._db_now(), window_at=sa._DAYTIME)
        others = {k: v for k, v in out["errors"].items() if k != "dispatch"}
        self.assertEqual(others, {}, others)
        return out, wire

    def _alarmed(self, out, notice, people):
        alarm = out["errors"].get("dispatch", "")
        self.assertIn(f"notice {notice!r} (seal)", alarm,
                      "the beat's alarm does not name the refused notice")
        for who in people:
            self.assertNotIn(who, alarm, "the alarm names a person")

    def _seated_refused(self, rows, high=()):
        """A refused notice set `notice_active` directly, carrying the rows
        given (`[(ref, channel, state, accepted_minutes_ago)]`): the shape
        of a first leg the provider took before its held leg met the
        refusal. INSERT at any state is the table's ratified grain (0070)."""
        people = {ref: {"high_need": ref in high} for ref, *_ in rows}
        notice = self._refused("elevated", people)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'notice_active', "
                        "expiry = now() + interval '1 day' "
                        "WHERE notice_id = %s", (notice,))
            for ref, channel, state, ago in rows:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "receipt_ref, accepted_at) VALUES (%s,%s,%s,%s,%s,%s,"
                    + ("NULL, NULL" if ago is None else
                       f"'SM-wf-{ref[-8:]}', now() - interval "
                       f"'{int(ago)} minutes'") + ")",
                    (T1, notice, ref, channel,
                     self._number() if channel == "sms"
                     else f"{ref}@example.edu", state))
        return notice

    # ── P7 · the high-need person whose text left is paged at his lapse ──
    def test_P7_on_a_REFUSED_notice_a_sent_text_s_LAPSE_tasks_and_pages_him(
            self):
        """Seated: Hugo (high-need) was texted 31 minutes ago, no carrier
        reported; his email is held and the wire refuses it. R5: high-need
        at his first lapse. He is tasked `unreached_timeout` and paged once
        across two beats; each beat's alarm names the refused notice and
        names nobody. (Before SMS-1 his text's accept counted as reach and
        nobody was asked to reach him.)"""
        hugo = f"wf-hugo-{wf._letters()}"
        self._oncall()
        notice = self._seated_refused([(hugo, "sms", "dispatched", 31),
                                       (hugo, "email", "queued", None)],
                                      high={hugo})
        for _ in range(2):
            out, wire = self._two_seam_beat()
            self._alarmed(out, notice, [hugo])
        self.assertEqual(wire.sent, [], "the refused notice sent something")
        self.assertEqual(self._rows(notice)[(hugo, "email")][0], "queued")
        self.assertTrue(self._rows(notice)[(hugo, "email")][1]
                        .startswith("release refused: "),
                        "the refusal is not written on his held row")
        self.assertEqual(self._tasks(notice),
                         {hugo: [("unreached_timeout", True, True)]})
        self.assertEqual(self._pages_for(notice), [hugo])

    # ── O5 · the people the old road followed up on a refused notice ─────
    @unittest.expectedFailure
    def test_O5_on_a_REFUSED_notice_a_person_with_NO_EMAIL_is_followed_up(
            self):
        """EXPECTED_FAILURE: #873 (a refused notice's people have no task until its ending is designed): since SMS-1's round-one cure a `queued` row is live, so on a notice the wire refuses a person with no email on file is no longer tasked by the suppression road, and a high-need one is no longer paged; before the cure both were (the road fired beside the live leg), and now they wait untasked with their neighbours until the notice ends
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py
        EXPECTED_FAILURE_PATH: packages/spine/worker.py

        OPEN: a refused seal is hand-minted (no route produces one). An
        urgent notice for Ann (no email on file), Hal (high-need, no email
        on file) and Bo (both); the wire refuses it on every beat and its
        rows stay queued. Property: a person the machine will never send
        anything to is followed up by a named human, and a high-need one
        paged (at least the people main followed up: Ann and Hal)."""
        ann, hal, bo = (f"wf-ann-{wf._letters()}", f"wf-hal-{wf._letters()}",
                        f"wf-bo-{wf._letters()}")
        self._oncall()
        notice = self._refused("urgent", {
            ann: {"email": False}, hal: {"email": False, "high_need": True},
            bo: {}})
        for _ in range(3):
            out, wire = self._two_seam_beat()
        self._alarmed(out, notice, [ann, hal, bo])
        self.assertEqual(wire.sent, [], "the refused notice sent something")
        rows = self._rows(notice)
        self.assertEqual(
            {k: v[0] for k, v in rows.items()},
            {(ann, "sms"): "queued", (ann, "email"): "endpoint_suppressed",
             (hal, "sms"): "queued", (hal, "email"): "endpoint_suppressed",
             (bo, "sms"): "queued", (bo, "email"): "queued"})
        tasks, pages = self._tasks(notice), self._pages_for(notice)
        self.assertTrue({ann, hal} <= set(tasks) and hal in pages,
                        f"nobody is asked to reach the people a refused "
                        f"notice will never reach: tasks {tasks}, pages "
                        f"{pages}")

    # ── O6 · a sent text's lapse beside a refused held leg ────────────────
    @unittest.expectedFailure
    def test_O6_a_LAPSED_text_beside_a_REFUSED_held_leg_is_followed_up(self):
        """EXPECTED_FAILURE: #873 (a refused notice's people have no task until its ending is designed): an ordinary person whose text left and whose window closed, and whose held email the wire refuses, is never tasked: her last channel is a `queued` row nothing will send, so R5's every-channel-closed leg never closes
        EXPECTED_FAILURE_PATH: packages/spine/notify/restore_reach.py
        EXPECTED_FAILURE_PATH: packages/spine/notify/send.py

        OPEN (hand-minted seal; seated rows, as P7). Cy was texted 31
        minutes ago, no carrier reported; her email is held and refused.
        Not made by SMS-1: before it her text's accept counted as reach and
        she was never tasked either. Property: she is followed up."""
        cy = f"wf-cy-{wf._letters()}"
        notice = self._seated_refused([(cy, "sms", "dispatched", 31),
                                       (cy, "email", "queued", None)])
        for _ in range(2):
            out, _ = self._two_seam_beat()
        self._alarmed(out, notice, [cy])
        self.assertIn(cy, self._tasks(notice),
                      "her text's window closed, her email will never be "
                      "sent, and nobody is asked to reach her")


if __name__ == "__main__":
    unittest.main()
