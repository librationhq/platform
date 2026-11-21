"""ARC 5b — A DECLARATION REVOKED DURING A HOLD WITHHOLDS AT RELEASE; and
the roster-moved corner gets its witness.

Arc 5's door (2026-09-02), finding F-1: `run_send` derives the WITHDRAWN
set from the notice's sealed traces — every signed person, minus those
whose declaration is still live (`declared_dependencies.revoked_at IS
NULL`) — and mints a withdrawn member's row `endpoint_suppressed` /
`declaration_revoked`. `_drive_queued` asked `_consent_why` again for
every due row (arc 5) but never passed a withdrawn set, so a member who
revoked their own declaration DURING the hold was driven at release. The
competitor to the hedge that this is audience resolution, not consent,
is the module's own words: *"a revocation that only bound future
assessments would be a lie to the person who performed it"*
(`run_send`) and *"A REVOKED DECLARATION DOES NOT NOTIFY"*
(`criteria/people.py`, E10.6) — the same promise one word over.

The cure is the mint's own derivation extracted (`send.py::
_signed_audience`) and asked again at the drive, whose answer rides the
`withdrawn` parameter `_consent_why` already took. A withdrawn member's
row is written `declaration_revoked` BEFORE any class is consulted — at
the mint and now at the drive — so the emergency band never reaches it;
and `restore_reach.py::_OBLIGATION_ENDED` holds that word, so no
last-inch task opens for a person who removed themselves.

**RED-FIRST, against `f5803fa`:** every witness whose docstring says so
FAILED on HEAD by the adapter receiving the message. The two that were
green at birth — the mint's own class-blindness (already built) and the
roster-moved corner c1 (arc 5 already checks the row's own address) —
are proven by the sabotage each docstring names, run and restored.

**THE REVOCATION FIXTURE.** No production writer of
`declared_dependencies.revoked_at` exists in this repo (only readers:
`send.py`, `criteria/people.py`); the fixture is the one the existing
witness uses (`test_send_worker.py::test_a_REVOKED_declaration_is_
WITHHELD_and_recorded`): `UPDATE … SET revoked_at = now() WHERE dep_id`,
under 0054/0055's own triggers (made, never moved, never undone).

Finding F-3, corner c1: a row minted to the OLD number; the roster then
moves the live contact to a NEW number (consenting); a STOP is heard on
OLD through the real writer — which finds no live member row for OLD and
records the endpoint's own suppression only (Q-37). The drive must ask
about the address the bytes would go to, the row's own. The door's
mutant that made the drive ask the LIVE address sent to the stopped
number while arc 5's suite stayed green; this module pins it.

The clock is arranged as `test_send_deferral.py` arranges it: a hold in
the future, then a lawful BRING-FORWARD — the only direction 0075 permits.
"""
import json
import os
import pathlib
import sys
import unittest
from unittest.mock import patch
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api import app  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.notify.send import (  # noqa: E402
    release_deferred, resume_send, run_send)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import install_app_login  # noqa: E402

T1 = db_util.TENANT
RELEASE = "revoked-during-hold-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
# `release_deferred` sweeps the whole TENANT and `channel_suppressions` is
# one-live per endpoint, so every fixture owns a number. 555-01xx
# register, above arc 5's 60–66.
SUFFIXES = ("release", "resume", "moved", "pair", "mint", "urgent",
            "confess")
PHONE = {s: f"+155501{70 + i}" for i, s in enumerate(SUFFIXES)}
MOVED_TO = "+15550177"      # c1: the roster's NEW number
PAIR_STAYS = "+15550178"    # (iv): the other member's own number


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class RevokedDuringHold(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        # the real STOP writer opens its own connection from this.
        app_dsn = install_app_login(cls)
        env = patch.dict(os.environ, SPINE_DATABASE_URL=app_dsn,
                         SPINE_TENANT_ID=T1)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (arc 5b)',"
                "'2026-09-02','the revoked-during-hold campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"5b"}'))
            for sfx in SUFFIXES:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-5b-{sfx}",
                     f"Revoke Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    # ── fixture ──────────────────────────────────────────────────────
    def _approved(self, sfx, *, urgency=None, safety_adjacent=False,
                  harm_correction=False, with_member=False):
        """Walk the real producers to an APPROVED notice whose audience
        is a person placed by their OWN DECLARATION on the space (the
        reason_ref that a revocation removes), consenting on sms — plus,
        when asked, a second person placed by a membership. Returns
        (notice, declarant_ref, dep_id, member_ref | None)."""
        space = f"space-5b-{sfx}"
        dec = f"5b-{sfx}-dec"
        stay = f"5b-{sfx}-stay" if with_member else None
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s) "
                "RETURNING dep_id",
                (T1, dec, space, NOW - timedelta(days=5)))
            dep_id = cur.fetchone()[0]
            # the declarant CONSENTS at the mint — opted_out=false.
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s,false)",
                (T1, dec, PHONE[sfx], NOW - timedelta(hours=1), NOW))
            if stay:
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, stay, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at, opted_out) VALUES (%s,%s,'sms',%s,"
                    "'sis.contacts',%s,%s,false)",
                    (T1, stay, PAIR_STAYS, NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW, urgency=urgency,
                                   safety_adjacent=safety_adjacent)
        self.assertEqual(drafted["recipient_count"], 2 if stay else 1,
                         "the fixture did not reach the declared person")
        notice = drafted["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera",
                        reason="the outage affects Revoke Hall")
        if harm_correction:
            with self.conn.cursor() as cur:
                # the class the confession machinery stamps (0086); not
                # a content column, so 0106 admits it after approval.
                cur.execute("UPDATE spine.notices SET harm_correction = "
                            "true WHERE tenant_id = %s AND notice_id = %s",
                            (T1, notice))
        return notice, dec, dep_id, stay

    def _dispatching_notice(self, sfx, deferred_until, **kw):
        """The approved notice, then one queued delivery per person
        carrying `deferred_until` — the crash-path shape
        `test_send_deferral.py` and arc 5 use, because the rows are
        minted inside `run_send` and a clock cannot be set on them
        beforehand. Returns (notice, declarant_ref, dep_id, member_ref)."""
        notice, dec, dep_id, stay = self._approved(sfx, **kw)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            for ref, phone in ((dec, PHONE[sfx]), (stay, PAIR_STAYS)):
                if ref is None:
                    continue
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state, "
                    "deferred_until, detail) VALUES (%s,%s,%s,'sms',%s,"
                    "'queued',%s,%s)",
                    (T1, notice, ref, phone, deferred_until,
                     "held for the witness" if deferred_until else None))
        return notice, dec, dep_id, stay

    def _revoke(self, dep_id):
        """THE MEMBER'S OWN ACT — the existing witness's fixture; no
        production writer of `revoked_at` exists (module docstring)."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.declared_dependencies SET "
                        "revoked_at = now() WHERE dep_id = %s", (dep_id,))
            self.assertEqual(cur.rowcount, 1)

    def _bring_forward(self, notice):
        """The clock elapses — expressed as the lawful bring-forward."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET "
                        "deferred_until = now() - interval '1 minute' "
                        "WHERE notice_id = %s", (notice,))

    def _rows(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, state, detail FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "ORDER BY recipient_ref", (notice,))
            return {m: (s, d) for m, s, d in cur.fetchall()}

    def _withheld_seals(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "literal = 'delivery.endpoint_suppressed' AND "
                        "payload->>'notice_id' = %s", (notice,))
            return [p for (p,) in cur.fetchall()]

    def _tasks(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT member_ref, reason FROM "
                        "spine.restore_reach_tasks WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
            return cur.fetchall()

    def _assert_withheld(self, notice, ref, adapter, why):
        self.assertEqual(
            adapter.sent, [],
            f"the wire sent to a member whose row should read {why!r} — "
            "the mint's answer, hours old, was the only one")
        self.assertEqual(self._rows(notice)[ref], ("endpoint_suppressed",
                                                   why),
                         "the withheld row does not carry the mint's word")
        seals = self._withheld_seals(notice)
        self.assertEqual(len(seals), 1, seals)
        self.assertEqual(
            {k: seals[0][k] for k in ("notice_id", "member_ref", "channel",
                                      "why")},
            {"notice_id": notice, "member_ref": ref, "channel": "sms",
             "why": why},
            "the drive-time seal is not the mint's own payload shape")

    def _assert_no_last_inch_task(self, notice, ref):
        """`restore_reach.py::_OBLIGATION_ENDED` holds
        `declaration_revoked`: the person removed THEMSELVES, and 0054
        makes chasing them back the act it exists to prevent. Driven,
        not read: the sweep runs and opens nothing for them."""
        opened = open_restore_reach_tasks(self.conn, tenant_id=T1,
                                          notice_id=notice)
        self.assertEqual(
            [o for o in opened if o["member_ref"] == ref], [],
            "a last-inch task was opened for a member who revoked their "
            "own declaration — the machine is chasing a person who "
            "removed themselves")
        self.assertEqual(self._tasks(notice), [])

    # ── (i) the RED witness ──────────────────────────────────────────
    def test_a_declaration_REVOKED_during_the_hold_WITHHOLDS_at_RELEASE(
            self):
        """THE RED WITNESS (FAILED on HEAD `f5803fa`: the adapter
        received the message). A routine notice's held row to a member
        placed by their own declaration; the resume activates the notice
        without sending (the row is not due); the member REVOKES the
        declaration; the clock elapses; the sweep releases — and must
        withhold `declaration_revoked` with the mint's own seal, hand
        nothing to the adapter, count it `withheld`, and open NO
        last-inch task.

        Sabotage that reddens it: in `_drive_queued`, drop the
        `withdrawn=` argument from the `_consent_why` call — the tree
        before this arc."""
        notice, dec, dep_id, _ = self._dispatching_notice(
            "release", datetime.now(timezone.utc) + timedelta(hours=6))
        resume_send(self.conn, tenant_id=T1, notice_id=notice,
                    adapter=Adapter())
        self._revoke(dep_id)
        self._bring_forward(notice)
        adapter = Adapter()
        out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self._assert_withheld(notice, dec, adapter, "declaration_revoked")
        mine = [r for r in out if r["notice_id"] == notice]
        self.assertEqual((mine[0]["withheld"], mine[0]["accepted"]), (1, 0),
                         "the release did not report the withholding — "
                         "a silent skip, or a false zero")
        self._assert_no_last_inch_task(notice, dec)

    # ── (ii) through the resume ──────────────────────────────────────
    def test_the_same_REVOCATION_stops_a_RESUME(self):
        """FAILED on HEAD. Crash schedule (i): the notice is still
        `dispatching` when the revocation lands and the resume drives
        it. Same sabotage as the release witness."""
        notice, dec, dep_id, _ = self._dispatching_notice(
            "resume", datetime.now(timezone.utc) + timedelta(hours=6))
        self._revoke(dep_id)
        self._bring_forward(notice)
        adapter = Adapter()
        out = resume_send(self.conn, tenant_id=T1, notice_id=notice,
                          adapter=adapter)
        self._assert_withheld(notice, dec, adapter, "declaration_revoked")
        self.assertEqual((out["withheld"], out["accepted"]), (1, 0))

    # ── (iii) corner c1: the roster moved, the STOP came on the OLD ──
    def test_c1_a_STOP_on_the_ROWS_OWN_number_withholds_after_the_ROSTER_MOVED(
            self):
        """Green at birth (arc 5 already asks about the row's own
        address), proven by sabotage — the door's corner c1, load-bearing
        and unwitnessed until now. The row is minted to the OLD number;
        the roster supersedes the live contact to a NEW number, still
        consenting; a STOP arrives on OLD through the real writer, which
        finds no live member row for OLD and records only the endpoint's
        own suppression (Q-37); the clock elapses; the release must
        withhold `opted_out` and hand NOTHING to the adapter — not OLD
        (it said STOP) and not NEW (no row was ever minted to it).

        Sabotage that reddens it — THE DOOR'S LEGS MUTANT: in
        `_drive_queued`, hand `_consent_why` the legs with `None` for the
        endpoint (`(m, ch, None)`), so the drive asks the LIVE address:
        NEW is consenting, the why is None, and the bytes go to the
        row's OLD — the stopped number — while arc 5's own suite stays
        green."""
        notice, dec, _, _ = self._dispatching_notice(
            "moved", datetime.now(timezone.utc) + timedelta(hours=6))
        with self.conn.cursor() as cur:
            # the roster's word: the person's number is NEW now.
            cur.execute("UPDATE spine.member_contacts SET superseded_at = "
                        "now() WHERE tenant_id = %s AND member_ref = %s "
                        "AND superseded_at IS NULL", (T1, dec))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms',%s,'sis.contacts',now(),now(),false)",
                (T1, dec, MOVED_TO))
        app._sms_consent(T1, PHONE["moved"], opted_out=True)
        with self.conn.cursor() as cur:
            # the shape the corner rests on: the STOP reached ONLY the
            # endpoint store — the member belief still reads consenting.
            cur.execute("SELECT endpoint, opted_out FROM "
                        "spine.member_contacts WHERE member_ref = %s AND "
                        "superseded_at IS NULL", (dec,))
            self.assertEqual(cur.fetchall(), [(MOVED_TO, False)])
        self._bring_forward(notice)
        adapter = Adapter()
        out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self._assert_withheld(notice, dec, adapter, "opted_out")
        mine = [r for r in out if r["notice_id"] == notice]
        self.assertEqual((mine[0]["withheld"], mine[0]["accepted"]), (1, 0))

    # ── (iv) one member's revocation, another member's row ───────────
    def test_a_REVOCATION_by_ONE_member_leaves_the_OTHERS_row_ALONE(self):
        """FAILED on HEAD (both were sent). Two people on one notice —
        one by their own declaration, one by a membership; the declarant
        revokes during the hold. The release withholds the declarant's
        row `declaration_revoked` and SENDS the other's: a withdrawal is
        per person, never per notice.

        Sabotage that reddens it (the other way): in `_consent_why`,
        make the withdrawal blanket — `if withdrawn:` in place of
        `if m in withdrawn:` — and the stayer is withheld too."""
        notice, dec, dep_id, stay = self._dispatching_notice(
            "pair", datetime.now(timezone.utc) + timedelta(hours=6),
            with_member=True)
        self._revoke(dep_id)
        self._bring_forward(notice)
        adapter = Adapter()
        out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertEqual(adapter.sent, [PAIR_STAYS],
                         "either the revoked member was messaged, or the "
                         "other member's row was withheld for an act that "
                         "was not theirs")
        rows = self._rows(notice)
        self.assertEqual(rows[dec], ("endpoint_suppressed",
                                     "declaration_revoked"))
        self.assertEqual(rows[stay][0], "gateway_accepted")
        seals = self._withheld_seals(notice)
        self.assertEqual([s["member_ref"] for s in seals], [dec])
        mine = [r for r in out if r["notice_id"] == notice]
        self.assertEqual((mine[0]["withheld"], mine[0]["accepted"]), (1, 1))

    # ── (v) the class question: the mint first, then the drive ───────
    def test_the_MINT_withholds_a_REVOKED_member_on_an_URGENT_notice(self):
        """THE MINT, DRIVEN FIRST — green at birth (this is `run_send`'s
        standing behavior), proven by sabotage. An URGENT notice to a
        consenting member who revoked their declaration after the human
        signed: `_consent_why` answers `declaration_revoked` BEFORE the
        emergency band is consulted, so the class that overrides a STOP
        does not override a withdrawal — the member's own act removed
        them from the audience, and no urgency puts them back (0054).

        Sabotage that reddens it: in `_consent_why`, let the band reach
        the withdrawal — `if m in withdrawn and not emergency_override:`
        — and the mint sends to the revoked member."""
        notice, dec, dep_id, _ = self._approved("mint", urgency="urgent")
        self._revoke(dep_id)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": notice})))
            outbox = str(cur.fetchone()[0])
        adapter = Adapter()
        out = run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="w-5b", adapter=adapter)
        self._assert_withheld(notice, dec, adapter, "declaration_revoked")
        self.assertEqual((out["withdrawn"], out["accepted"]), (1, 0), out)
        self._assert_no_last_inch_task(notice, dec)

    def test_an_URGENT_resume_withholds_a_REVOKED_member_as_the_MINT_does(
            self):
        """FAILED on HEAD. The drive twin of the mint witness: an URGENT
        notice's NULL-clock row (never held — `plan_channels` never holds
        an override), the declaration revoked before the resume. Where a
        STOP is overridden by the class at the drive (arc 5's emergency
        witness), a revocation is not — exactly as the mint answers.

        Sabotage that reddens it: the release witness's (drop
        `withdrawn=` at the drive)."""
        notice, dec, dep_id, _ = self._dispatching_notice(
            "urgent", None, urgency="urgent")
        self._revoke(dep_id)
        adapter = Adapter()
        out = resume_send(self.conn, tenant_id=T1, notice_id=notice,
                          adapter=adapter)
        self._assert_withheld(notice, dec, adapter, "declaration_revoked")
        self.assertEqual((out["withheld"], out["accepted"]), (1, 0))

    def test_a_HARM_CORRECTION_to_a_REVOKED_member_opens_NO_last_inch_task(
            self):
        """FAILED on HEAD. The confession class (urgent + safety_adjacent
        + harm_correction, as every production confession carries) to a
        member who revoked: withheld `declaration_revoked` — not
        `opted_out`, so the last-inch sweep opens NOTHING, where arc 5's
        confession-through-a-STOP opens a task for a named human. The
        difference is the word: a STOP leaves the apology owed by hand;
        a revocation is the person leaving the audience.

        Sabotage that reddens it: in `restore_reach.py`, move
        `declaration_revoked` into `_OBLIGATION_SURVIVES` — a task opens
        for the person who removed themselves."""
        notice, dec, dep_id, _ = self._dispatching_notice(
            "confess", None, urgency="urgent", safety_adjacent=True,
            harm_correction=True)
        self._revoke(dep_id)
        adapter = Adapter()
        resume_send(self.conn, tenant_id=T1, notice_id=notice,
                    adapter=adapter)
        self._assert_withheld(notice, dec, adapter, "declaration_revoked")
        self._assert_no_last_inch_task(notice, dec)


if __name__ == "__main__":
    unittest.main()
