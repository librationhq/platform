"""G-23 D3c — THE CASCADE REACHES THE WIRE: run_send plans per channel.

Until this slice, `plan_channels` had no caller — every D3 commit body said
so. This witnesses the JOIN: `run_send` reads the ratified policy rows
(slates G/H, founder 2026-08-07), the tenant's clock (Q-31), and the
notice's class (0075), calls `plan_channels`, and mints one delivery row
per (member, channel-with-an-endpoint) carrying the plan's clock.

**THE QUIET WINDOW IS DATA, SO THE TEST MOVES THE WINDOW, NOT THE CLOCK.**
`run_send` evaluates `now()` for real; mocking time would witness a mock.
Instead each test UPDATEs the `quiet_hours` policy row so the window
covers (or misses) the present moment in the fixture campus's own
timezone — the schema's version-bump trigger records every change, which
is itself the 0068 machinery being exercised.

**THE COUNT BELT'S NEW SHAPE IS WITNESSED HARD**, because the old one
would have gone NEGATIVE: `suppressed` was derived by subtracting ROW
outcomes from a PEOPLE total, and one person on two channels breaks the
arithmetic silently — the F4 class (`dispatch.py`: "netting churn records
replacements as additions … P0 the day a fence believes it").
`suppressed` now means: people with NO row on ANY channel that could ever
be driven — the documented meaning ("every person not messaged"), kept
true under multiplicity.
"""
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    compose_and_approve_confession, mint_correction_audience)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    record_dlr, release_deferred, run_send)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "cascade-wire-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
TZ = "America/Los_Angeles"


class SmsAdapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class EmailAdapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append((endpoint, subject))
        return f"SES-{client_ref[:8]}"


class CascadeWire(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-23 D3c)',"
                "'2026-08-07','the cascade campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"d3c"}'))
            for sfx in ("day", "night", "elev", "belt", "noem", "noclk",
                        "urgnoclk", "harm", "cmpl", "cmpl2", "cmplu",
                        "anchor"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-w-{sfx}",
                     f"Wire Hall {sfx}"))
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", (TZ, T1))

    @classmethod
    def tearDownClass(cls):
        with cls.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", (TZ, T1))
        cls.conn.close()

    def _set_quiet(self, covers_now: bool):
        """Move the ratified window so the PRESENT moment is inside or
        outside it, in the fixture campus's own timezone."""
        local = datetime.now(timezone.utc).astimezone(ZoneInfo(TZ))
        if covers_now:
            start = (local - timedelta(hours=1)).strftime("%H:%M")
            end = (local + timedelta(hours=2)).strftime("%H:%M")
        else:
            start = (local + timedelta(hours=3)).strftime("%H:%M")
            end = (local + timedelta(hours=4)).strftime("%H:%M")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'quiet_hours'",
                        (json.dumps({"start": start, "end": end}),))

    def _notice(self, sfx, urgency, members):
        """members: list of (ref_suffix, phone_or_None, email_or_None)."""
        space = f"space-w-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i, (suf, phone, email) in enumerate(members):
                ref = f"w-{sfx}-{suf}"
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                for ch, ep in (("sms", phone), ("email", email)):
                    if ep is not None:
                        cur.execute(
                            "INSERT INTO spine.member_contacts (tenant_id, "
                            "member_ref, channel, endpoint, source, as_of, "
                            "mirrored_at) VALUES (%s,%s,%s,%s,"
                            "'sis.contacts',%s,%s)",
                            (T1, ref, ch, ep, NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW, urgency=urgency)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Wire Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        return drafted["notice_id"], outbox

    def _rows(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, channel, state, "
                        "deferred_until FROM spine.delivery_projections "
                        "WHERE notice_id = %s ORDER BY recipient_ref, "
                        "channel", (notice,))
            return cur.fetchall()

    def test_ROUTINE_by_day_sends_SMS_now_and_holds_EMAIL_for_the_window(self):
        self._set_quiet(covers_now=False)
        notice, outbox = self._notice(
            "day", "routine", [("a", "+15550160", "wa@example.edu")])
        sms, email = SmsAdapter(), EmailAdapter()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-day", adapter=sms, email_adapter=email)
        self.assertEqual(sms.sent, ["+15550160"],
                         "the primary channel did not fire immediately")
        self.assertEqual(email.sent, [],
                         "the fallback fired at dispatch — the cascade "
                         "window is a comment")
        rows = {(r[0], r[1]): r for r in self._rows(notice)}
        e = rows[("w-day-a", "email")]
        self.assertEqual(e[2], "queued", "the email leg is not queued")
        self.assertIsNotNone(e[3], "the email leg carries no cascade clock")
        self.assertEqual(out["accepted"], 1)
        self.assertEqual(out["deferred"], 1,
                         "the held fallback is invisible in the counts — "
                         "an accepted=1 return for a two-leg send reads as "
                         "the whole story when it is half of it")
        self.assertEqual(out["suppressed"], 0)
        # the seal is honest about BOTH channels — the old payload sealed
        # a single "channel", false the moment there were two.
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "literal = 'notice.dispatched' AND "
                        "payload->>'notice_id' = %s", (notice,))
            payload = cur.fetchone()[0]
        self.assertNotIn("channel", [k for k in payload
                                     if k == "channel"],
                         "the seal still claims ONE channel")
        self.assertEqual(sorted(payload["channels"]), ["email", "sms"],
                         "the seal does not name both channels")
        # AND THE UNROUTABLE PATH: a due row whose channel has no seam on
        # this pass is SKIPPED AND COUNTED — never silently stranded,
        # never fed to the wrong adapter. Bring the email leg's clock
        # forward (the lawful direction) and drive without the seam.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET "
                        "deferred_until = now() - interval '1 second' "
                        "WHERE notice_id = %s AND channel = 'email'",
                        (notice,))
        out2 = release_deferred(self.conn, tenant_id=T1, adapter=sms)
        mine = [r for r in out2 if r["notice_id"] == notice]
        self.assertEqual(mine[0]["unroutable"], 1,
                         "a due email row with no email seam was not "
                         "reported — a silent strand or a wrong-adapter "
                         "send")
        self.assertEqual(email.sent, [], "something drove the email leg "
                                         "with no email seam")
        # and WITH the seam it goes, subject and all.
        out3 = release_deferred(self.conn, tenant_id=T1, adapter=sms,
                                email_adapter=email)
        self.assertEqual(len(email.sent), 1,
                         "the properly equipped pass did not send the leg")
        # **AND IT LANDS ON ITS OWN RUNG.** Until now this witness followed
        # the email leg to `queued` and stopped — the one channel whose
        # accept means LESS than the primary's went unwatched at exactly
        # the moment it was recorded. §5.6a: an ESP accept is
        # `dispatched`; the recipient's MX has not spoken yet. The SMS leg
        # in the same notice is the control at `gateway_accepted`.
        self.assertEqual(
            {(r[1], r[2]) for r in self._rows(notice)},
            {("sms", "gateway_accepted"), ("email", "dispatched")},
            "the released fallback did not land on §5.6a's email rung — "
            "an ESP's 'accepted' recorded as the recipient's mail server "
            "answering is the notice claiming a fact nobody has")

    def test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end(self):
        self._set_quiet(covers_now=True)
        notice, outbox = self._notice(
            "night", "routine", [("a", "+15550161", "wn@example.edu")])
        sms, email = SmsAdapter(), EmailAdapter()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-night", adapter=sms, email_adapter=email)
        self.assertEqual(sms.sent, [], "a routine notice pushed a phone "
                                       "inside the quiet window")
        self.assertEqual(email.sent, [], "the fallback leaked past the "
                                         "window")
        rows = self._rows(notice)
        self.assertTrue(all(r[2] == "queued" and r[3] is not None
                            for r in rows),
                        f"held legs must be queued-with-a-clock: {rows}")
        # the email leg cascades from the RELEASE moment, not from now.
        by_ch = {r[1]: r[3] for r in rows}
        self.assertGreater(by_ch["email"], by_ch["sms"],
                           "the fallback does not trail the held primary")
        self.assertEqual(out["accepted"], 0)
        self.assertEqual(out["deferred"], 2)

    def test_a_HARM_CORRECTION_is_never_held_BY_ITS_OWN_ROW(self):
        """**PIECE A HAD A LAW AND NO CALLER.** `plan_channels` has taken
        `harm_correction` since the day it was written — never held, never
        staggered, *"the confession outranks the comfort feature, always"*
        (ARCHITECTURE.md:635-641) — and NOTHING HAS EVER PASSED IT. The law
        reached the wire only by way of `safety_adjacent`, which a
        confession happens to also carry; a law that holds only while a
        sibling flag stays set is one edit away from silence.

        0086 puts the classing ON THE NOTICE and `run_send` reads it off the
        row. **THE NOTICE IS A REAL ONE, WALKED THROUGH THE PRODUCTION PATH**
        — C1a mints the harmed audience, C1b composes and approves the
        re-notify — because the first version of this witness just flipped
        `harm_correction` on an ordinary approved notice and the fence
        REFUSED it, correctly: the approval had bound the ordinary lineage,
        so the flip left the notice with no sealed audience of its own kind.
        The fixture had manufactured a world the system cannot produce.

        Then the SIBLING LEVERS ARE STRIPPED — `routine`, not
        safety-adjacent — inside a live quiet window, so every other lever
        in the system says HOLD and only the row's own classing can save it.
        It goes now, on both channels at once. The control is
        `test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end`
        above: same class, same window, both legs held."""
        self._set_quiet(covers_now=True)
        harmed = "w-harm-h"
        notice, _ = self._notice(
            "harm", "routine", [("h", "+15550166", "wh@example.edu")])
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            card = str(cur.fetchone()[0])
        conf = mint_correction_audience(
            self.conn, tenant_id=T1, card_id=card, corrected_notice_id=notice,
            harmed_recipients=[harmed])
        cnotice = compose_and_approve_confession(
            self.conn, tenant_id=T1, card_id=card, confession_snapshot_id=conf,
            approver_ref="dean-rivera",
            reason="we sent Wire Hall the wrong exit; telling them now")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET urgency = 'routine', "
                        "safety_adjacent = false WHERE notice_id = %s",
                        (cnotice,))
            cur.execute("SELECT urgency, safety_adjacent, harm_correction "
                        "FROM spine.notices WHERE notice_id = %s", (cnotice,))
            self.assertEqual(cur.fetchone(), ("routine", False, True),
                             "the levers are not stripped, so this would "
                             "pass without reading harm_correction at all")
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": cnotice})))
            outbox = str(cur.fetchone()[0])
        sms, email = SmsAdapter(), EmailAdapter()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-harm", adapter=sms, email_adapter=email)
        self.assertEqual(sms.sent, ["+15550166"],
                         "a harm_correction was held for morning — the "
                         "confession lost to the comfort feature")
        self.assertEqual([e for e, _ in email.sent], ["wh@example.edu"],
                         "the fallback was staggered behind the primary — a "
                         "harm_correction fires every channel at once")
        self.assertEqual(out["deferred"], 0,
                         "a leg of the confession was held")
        self.assertEqual(out["accepted"], 2)
        # both legs fired AT ONCE and each landed on ITS OWN rung — the
        # confession's two channels are not two copies of one fact.
        self.assertEqual(
            {(r[1], r[2]) for r in self._rows(cnotice)},
            {("sms", "gateway_accepted"), ("email", "dispatched")},
            "the confession's email leg claims the recipient's mail "
            "server answered on the strength of an ESP's receipt")

    def test_ELEVATED_overrides_the_window_BY_RULING(self):
        """Q-32, ruled 2026-08-07: `elevated` OVERRIDES quiet hours. The
        window axis only — the channel axis still cascades."""
        self._set_quiet(covers_now=True)
        notice, outbox = self._notice(
            "elev", "elevated", [("e", "+15550162", None)])
        sms = SmsAdapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-elev", adapter=sms)
        self.assertEqual(sms.sent, ["+15550162"],
                         "an elevated notice was held for morning — "
                         "against the founder's ruling")

    def test_the_COUNT_BELT_survives_two_channels_without_going_negative(self):
        self._set_quiet(covers_now=False)
        notice, outbox = self._notice(
            "belt", "urgent",
            [("both", "+15550163", "wb@example.edu"),
             ("smsonly", "+15550164", None),
             ("none", None, None)])
        sms, email = SmsAdapter(), EmailAdapter()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-belt", adapter=sms, email_adapter=email)
        # urgent = parallel: 3 wire calls (2 sms + 1 email), nothing held.
        self.assertEqual(len(sms.sent), 2)
        self.assertEqual(len(email.sent), 1)
        self.assertEqual(out["accepted"], 3,
                         "accepted counts ROWS driven, and three legs "
                         "went to the wire")
        self.assertGreaterEqual(out["suppressed"], 0,
                                "the belt went NEGATIVE — the F4 class")
        self.assertEqual(out["suppressed"], 1,
                         "suppressed means PEOPLE unreachable on every "
                         "channel; exactly one person here is")
        # and the email subject exists — a subjectless email is junk-foldered
        # and the fallback channel becomes a fallback in name only.
        self.assertTrue(all(subj for (_, subj) in email.sent),
                        "an email left with no subject")

    def test_NO_email_adapter_means_NO_email_rows_ever_minted(self):
        """An email row minted with no seam configured would be STRANDED —
        nothing could ever drive it. Mint only where a seam exists."""
        self._set_quiet(covers_now=False)
        notice, outbox = self._notice(
            "noem", "routine", [("a", "+15550165", "wm@example.edu")])
        sms = SmsAdapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-noem", adapter=sms)
        channels = {r[1] for r in self._rows(notice)}
        self.assertEqual(channels, {"sms"},
                         "an email row exists with no seam to drive it — "
                         "a stranded row wearing a queue's clothes")

    def test_a_CAMPUS_CLOCK_THAT_IS_NOT_A_REAL_ZONE_IS_REFUSED_AT_THE_SCHEMA(self):
        """**FOUND UNWITNESSED BY THE .SQL SWEEP (C4-4, 2026-08-14).**
        The sibling below drives the NULL clock, which `tenant_timezone_is_real`
        (0075) PERMITS — it is the Python backstop that refuses that one.
        A clock that is present and NONSENSE is the trigger's own case, and
        nothing anywhere drove it: with `WHEN (false)` on the trigger the
        FULL ORACLE returned GREEN.

        A garbage zone is worse than a missing one. Q-31's runtime backstop
        fires on ABSENCE and hands a present-but-unresolvable string
        straight to the quiet-hours computation, which is what decides
        whether a person's phone rings at 3am.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT timezone FROM spine.tenants WHERE tenant_id = %s",
                        (T1,))
            good = cur.fetchone()[0]
        try:
            with self.assertRaises(psycopg.errors.Error) as caught:
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.tenants SET timezone = %s "
                                "WHERE tenant_id = %s",
                                ("Mars/Olympus_Mons", T1))
            self.assertIn("a_timezone_must_be_real", str(caught.exception),
                          "a campus clock that names no real zone was "
                          "accepted, and quiet hours are computed from it")
            # the discriminator: a REAL zone still lands, so what was
            # proved is the law and not a dead column.
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenants SET timezone = 'UTC' "
                            "WHERE tenant_id = %s", (T1,))
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenants SET timezone = %s "
                            "WHERE tenant_id = %s", (good, T1))

    def test_ROUTINE_with_NO_campus_clock_REFUSES_loudly_pre_mint(self):
        """Q-31's runtime backstop. The founder ruled the timezone an
        ACTIVATION constraint, so this state should be impossible for a
        live campus — and an impossible state gets a LOUD refusal, not a
        guessed clock. Nothing is minted; the notice never leaves
        `approved`; re-dispatch goes through the fence with a fresh outbox
        item once a human fixes the clock."""
        self._set_quiet(covers_now=True)
        notice, outbox = self._notice(
            "noclk", "routine", [("a", "+15550166", None)])
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = NULL "
                        "WHERE tenant_id = %s", (T1,))
        try:
            with self.assertRaises(ValueError) as caught:
                run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                         claimant="w-noclk", adapter=SmsAdapter())
            self.assertIn("timezone", str(caught.exception).lower())
            self.assertIn("q-31", str(caught.exception).lower())
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenants SET timezone = %s "
                            "WHERE tenant_id = %s", (TZ, T1))
        self.assertEqual(self._rows(notice), [],
                         "rows were minted for a send that refused")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "approved",
                             "the refusal left the notice half-dispatched")

    def test_URGENT_with_NO_campus_clock_still_SENDS(self):
        """The refusal must never block an emergency: urgent never
        consults the window, so it never meets what is missing."""
        notice, outbox = self._notice(
            "urgnoclk", "urgent", [("a", "+15550167", None)])
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = NULL "
                        "WHERE tenant_id = %s", (T1,))
        sms = SmsAdapter()
        try:
            run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                     claimant="w-urgnoclk", adapter=sms)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenants SET timezone = %s "
                            "WHERE tenant_id = %s", (TZ, T1))
        self.assertEqual(sms.sent, ["+15550167"],
                         "a missing campus clock blocked an URGENT notice")

    def _receipt(self, notice, channel="email"):
        with self.conn.cursor() as cur:
            cur.execute("SELECT receipt_ref FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "AND channel = %s", (notice, channel))
            return cur.fetchone()[0]

    def _stop_the_endpoint(self, endpoint, source):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.channel_suppressions (tenant_id, "
                "channel, endpoint, suppressed, source, as_of) VALUES "
                "(%s,'email',%s,true,%s,now())", (T1, endpoint, source))

    def test_a_COMPLAINT_SUPPRESSION_STOPS_the_NEXT_ROUTINE_EMAIL(self):
        """**FOUNDER RULING 7's OTHER HALF — where the person feels it.**
        `record_dlr` writes the complaint's suppression
        (`test_cascade_cancel`); this is the MINT reading it. The store is
        the same one an SMS STOP writes — 0081, ruling 5's *"one store for
        one law"* — and the mint has read it since Q-37, so a complaint
        needed no new read path and deliberately gets none: a second
        reader is how the two stores drifted in the first place.

        THE WHOLE RULING IN ONE WALK: a real send of ours, a real
        complaint about it, and the next routine notice to that mailbox.
        Nothing here inserts a suppression by hand — the row under test
        is the one `record_dlr` wrote.

        THE CONTROL IS THE PHONE. A complaint about a MAILBOX must not
        silence the person's SMS: the suppression is endpoint-keyed, not
        person-keyed, and a witness that only checked the email row would
        pass while the machine quietly over-refused."""
        self._set_quiet(covers_now=False)
        ep = "cmpl@example.edu"
        # ① a real urgent send puts a real email row on the wire...
        first, outbox = self._notice("cmpl", "urgent",
                                     [("a", "+15550168", ep)])
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-cmpl-1", adapter=SmsAdapter(),
                 email_adapter=EmailAdapter())
        # ② ...the recipient reports it as spam...
        record_dlr(self.conn, tenant_id=T1,
                   provider_ref=self._receipt(first), status="complaint")
        # ③ ...and the NEXT routine notice to that mailbox is not minted.
        notice, outbox = self._notice("cmpl2", "routine",
                                      [("b", "+15550168", ep)])
        sms, email = SmsAdapter(), EmailAdapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-cmpl-2", adapter=sms, email_adapter=email)
        rows = {(r[0], r[1]): r for r in self._rows(notice)}
        self.assertEqual(
            rows[("w-cmpl2-b", "email")][2], "endpoint_suppressed",
            "a routine notice was minted for a mailbox that reported us "
            "as spam — the complaint's whole consequence, and the half a "
            "person actually feels")
        self.assertEqual(email.sent, [],
                         "the routine mail went to the complaining "
                         "mailbox anyway")
        self.assertEqual(sms.sent, ["+15550168"],
                         "a complaint about a MAILBOX silenced the "
                         "person's phone — the suppression is keyed on "
                         "the endpoint, never on the person")

    def test_the_Q38_BAND_still_OVERRIDES_a_COMPLAINT_SUPPRESSION(self):
        """**Q-38 (RATIFIED 2026-08-08) RULES WHAT AN OPT-OUT CANNOT
        DO**, and a complaint is an opt-out: safety_adjacent, urgent and
        critical override it; routine and elevated honor it. So the same
        suppressed mailbox that just refused a routine notice still
        receives an URGENT one. Canon 833 is the reason — the FCC school
        ruling exempts the emergency exception from consent, and
        *"routine notices are expressly not emergencies"*.

        THE MINT READS THE STORE, NOT THE REASON: nothing about
        source='complaint' narrows or widens the band, which is exactly
        why ruling 7 could reuse the store instead of minting a policy.
        (**A CONFESSION NO LONGER RIDES THIS LEG.** The sentence that
        stood here said it did — `compose_and_approve_confession` always
        sets `safety_adjacent`, so the class rode the band on a sibling
        flag. R1, ruled 2026-08-12, holds `harm_correction` out of the
        override entirely: `test_confession.py::test_a_HARM_CORRECTION_
        does_NOT_transmit_through_a_STOP` is that witness. This one is
        about the ORDINARY urgent notice, which is unchanged.)"""
        ep = "cmplu@example.edu"
        self._stop_the_endpoint(ep, "complaint")
        notice, outbox = self._notice("cmplu", "urgent",
                                      [("a", "+15550169", ep)])
        sms, email = SmsAdapter(), EmailAdapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-cmplu", adapter=sms, email_adapter=email)
        self.assertEqual(
            [e for e, _ in email.sent], [ep],
            "an URGENT notice was stopped by a complaint suppression — "
            "the ratified emergency carve-out is not reaching the one "
            "store it is supposed to override")
        rows = {(r[0], r[1]): r for r in self._rows(notice)}
        self.assertEqual(rows[("w-cmplu-a", "email")][2], "dispatched",
                         "the emergency mail went out and the record put "
                         "it somewhere other than §5.6a's ESP-accept rung")

    def test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED(self):
        """**0089's ANCHOR, AT THE WIRE.** Q-28's prefetch window has to
        measure from the moment the bytes left, and every clock on the row
        before this column MOVED. So `_move` stamps `accepted_at` at the
        FIRST accept-class rung — sms `gateway_accepted`, email
        `dispatched` (`_ACCEPT_STATE`, §5.6a's own table).

        Email reaches an accept-class rung TWICE: the MX's later
        `gateway_accepted` is the second, and re-stamping there would
        re-open the ten seconds on the PROVIDER's clock — the exact
        defect the column exists to end. The schema refuses the re-stamp;
        this witnesses that the worker never even asks, and that the
        MOVER's clock still moves (so the two are not the same column
        wearing two names)."""
        notice, outbox = self._notice("anchor", "urgent",
                                      [("a", "+15550170", "anc@example.edu")])
        sms, email = SmsAdapter(), EmailAdapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-anchor", adapter=sms, email_adapter=email)
        with self.conn.cursor() as cur:
            cur.execute("SELECT channel, state, accepted_at, updated_at, "
                        "receipt_ref FROM spine.delivery_projections "
                        "WHERE notice_id = %s ORDER BY channel", (notice,))
            before = {c: (s, a, u, r) for c, s, a, u, r in cur.fetchall()}
        self.assertEqual([s for s, _, _, _ in before.values()],
                         ["dispatched", "gateway_accepted"],
                         "each channel must land on its OWN accept rung "
                         "before the anchor means anything")
        for channel, (_s, accepted, _u, _r) in before.items():
            self.assertIsNotNone(accepted,
                                 f"the {channel} accept recorded no "
                                 "moment — the window has nothing to "
                                 "measure from and counts every prefetch")
        record_dlr(self.conn, tenant_id=T1,
                   provider_ref=before["email"][3], status="delivered")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, accepted_at, updated_at FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "AND channel = 'email'", (notice,))
            state, accepted, updated = cur.fetchone()
        self.assertEqual(state, "gateway_accepted",
                         "the MX answer did not land, so this witness is "
                         "not measuring a second accept-class move")
        self.assertEqual(accepted, before["email"][1],
                         "the MX's `gateway_accepted` RE-DATED the accept "
                         "moment — Q-28's window just re-opened on the "
                         "provider's clock, which is the defect 0089 "
                         "exists to end")
        self.assertGreater(updated, before["email"][2],
                           "the mover's clock did NOT move on a real "
                           "move — this witness would then pass with both "
                           "columns frozen")


if __name__ == "__main__":
    unittest.main()
