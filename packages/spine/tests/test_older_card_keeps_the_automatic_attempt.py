"""Issue 1390, its witness only (no behaviour changes here): an older card
her alarm engages, whose page confirms within the clock, is tried
automatically, as a young card is.

A member files a calm web report; later she contests it through the report
page's own form (the JSON door, with her receipt) in words of danger, and
her contest engages the card. Her page shows her the guidance and confirms
it through its own route. On a card born as an emergency, or engaged while
younger than pass 1c's never-rendered clock (`UNRENDERED_MINUTES`), the
confirmation puts the card on the automatic ladder: the governed handoff
discovers it with its callback as origin and asks the campus's ratified
contact seam to try the first contact. On main, an OLDER card her alarm
engages is taken by the very next beat as never rendered, because the clock
reads the card's age (`triage/handoff.py`, `_UNRENDERED_ENGAGED`): it is held
as manual, and when her page confirms a moment later it stays manual; the
automatic attempt is lost for that card.

THE WAYS IT CAN FAIL, each held below (the test that holds it in brackets):
  F-1  an older card her alarm engages, confirmed by her page between two
       beats, is held as manual and never tried automatically, where a young
       card driven the same way is [the marked test, its last assertion]
  F-2  a young card engaged by her alarm and confirmed by her page does not
       reach the automatic ladder, or reaches it with another phase, origin
       or contact, or its seam is not asked, or asked more than once
       [the control, and the marked test's young card]
  F-3  a card whose page never confirms is tried automatically: the seam is
       asked for a card whose guidance nobody saw [the control's card whose
       page never confirms]
  F-4  one card's outcome is read or reported for another card in the same
       beats [both tests: several cards in one pass, with different answers
       on main; and every read of a card checks that the handoff it carries
       is that card's own, so a read that carried the young card's handoff
       for her older card cannot pass the marked test]

What these tests do NOT assert, because the founder's two cures that keep
the automatic attempt differ on it (the charge's decision 3): whether a
manual episode exists for the older card before its clock has run; whether
the on-call was paged before her page confirmed; when a named human's own
attempt opens; any sentence a seat reads. Nor which origin her older card's
handoff carries, nor that its read equals the young card's field for field:
a discovery writes the origin `discovery_only` and a staged callback
`callback_stage` (migration 0146's `spine.eh_episode_guard`), and the cure
that keeps the page by hand and lets a confirmed page re-enter the automatic
ladder is not designed, so nobody can say which origin its episode would
carry. The marked test asserts what any cure that keeps the automatic attempt
must reach: her card's handoff is not held as manual (no manual reason, and
a phase the young card in the same beats passed through), and the contact
seam was asked to make the automatic attempt for HER card, as it was for the
young card's. The control describes main and keeps the origin.

Entries are public: a seat's ratification of the campus's handoff authority
(`POST /api/console/emergency-handoff/artifacts`); her report through `POST
/api/reports`; her contest through the same door with her receipt; the
confirmation her page sends, `POST /api/reports/{id}/deflection-rendered`,
with the render capability her report's reply gave it; the worker's beat,
its clock the database's own, read and passed in; then the receiving side:
what the governed handoff's contact seam (the fake, by its exact type in the
beat's seam) recorded it was asked, beside `GET /api/console/cards/{id}/
emergency-handoff`. The doors and the beats run as the application's
database role (`spine_app`), as `test_emergency_contest_json_door` runs them.

FIXTURE: no route makes a card older, and the handoff's clock is the
database's (`clock_timestamp()`), with no seam to pass one in; so, as the
tree's own tests age a card (`test_emergency_contest_json_door`'s J5,
`test_repeat_alarm_holds`'s `_age`), the older card's `created_at` is set
back by a row write in this module, BEFORE her contest. Never a sleep.

BORROWED BY NAME (whoever changes them changes these tests too):
`test_governed_handoff.cutc_ratify`, `.cutc_fake` and `.CUTC_DESK` (the
ratified fake_auto authority, the seam's fake and its one fictional
contact); `test_emergency_contest_json_door.APP_DSN` and `._alarm` (the
application's role and words that trip the wire). Fictional campus,
contacts and 555-01xx numbers only.
"""
import os
import pathlib
import sqlite3
import sys
import unittest
import uuid
from contextlib import closing
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_emergency_contest_json_door as jd  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402

SEAT = "dean-rivera"    # 0092's fictional seeded seat
PW = "meridian-sandbox"
#: FIXTURE: how many minutes beyond the clock the older card was made
OLDER_BY = 8
#: the beats after her page confirms within which a young card reaches its
#: first contact: discovery, then the seam (on main, and on either cure,
#: which leave a young card's road as it is)
YOUNG_BEATS = 2
#: the beats given her older card: one more than a young card's, so a cure
#: that brings it back to the ladder a beat later is not refused for that
LADDER_BEATS = YOUNG_BEATS + 1


def _calm(tag):
    words = f"Cracked plaster near the fictional {tag} hall stairs."
    if tripwire_hit(words):
        raise AssertionError("fixture: the calm words hit the wire")
    return words


class OlderCardKeepsTheAutomaticAttempt(unittest.TestCase):
    """One class database; the default fictional campus, its handoff
    authority ratified through the seat's route in each test; the doors and
    the worker as `spine_app`."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": jd.APP_DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        # the test's own reads and the FIXTURE's row write: the owner
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        # the worker's own connection: the application's role
        cls.app = psycopg.connect(jd.APP_DSN, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))
        who = cls.app.execute("SELECT current_user").fetchone()[0]
        if who != "spine_app":
            raise AssertionError("fixture: the worker is not the application")

    def setUp(self):
        self.client.cookies.clear()
        # this module measures the handoff, not the web cap
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        # the campus's standing authority, ratified by a named seat through
        # its route and folded (borrowed: `gh.cutc_ratify`), and the seam's
        # fake with its own store (borrowed: `gh.cutc_fake`)
        gh.cutc_ratify(self)
        self.client.cookies.clear()
        self.store, self.fake = gh.cutc_fake(self)

    # ── reads ────────────────────────────────────────────────────────────
    def _clock(self):
        return self.conn.execute("SELECT clock_timestamp()").fetchone()[0]

    def _overlay(self, card_id):
        return self.conn.execute(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND "
            "card_id = %s", (db_util.TENANT, card_id)).fetchone()[0]

    def _clock_has_run(self, card_id):
        """Whether pass 1c's clock, as main reads it, has run for this card
        (the card's age against the database's clock)."""
        from packages.spine.triage.release import UNRENDERED_MINUTES
        return self.conn.execute(
            "SELECT created_at + make_interval(mins => %s) <= "
            "clock_timestamp() FROM spine.cards WHERE tenant_id = %s AND "
            "card_id = %s",
            (UNRENDERED_MINUTES, db_util.TENANT, card_id)).fetchone()[0]

    def _handoff(self, card_id):
        """The seat's read of this card's emergency handoff (`GET /api/
        console/cards/{id}/emergency-handoff`)."""
        signed = self.client.post("/api/console/session/login",
                                  json={"handle": SEAT, "password": PW})
        self.assertEqual(signed.status_code, 200, signed.text)
        try:
            got = self.client.get(
                f"/api/console/cards/{card_id}/emergency-handoff")
        finally:
            self.client.cookies.clear()
        self.assertEqual(got.status_code, 200, got.text)
        return got.json()

    def _asked(self, episode_id):
        """The receiving side: every call the contact seam recorded for this
        episode, in its own store: (contact index, contact, endpoint, what
        the seam observed), in call order."""
        import json
        if episode_id is None:
            return []
        with closing(sqlite3.connect(self.store.as_uri() + "?mode=ro",
                                     uri=True)) as store:
            rows = store.execute(
                "SELECT r.request, c.observation FROM calls c JOIN receipts r "
                "ON (r.store_uuid, r.tenant_id, r.attempt_id) = "
                "(c.store_uuid, c.tenant_id, c.attempt_id) "
                "WHERE c.tenant_id = ? ORDER BY c.call_id",
                (db_util.TENANT,)).fetchall()
        asked = []
        for raw, observation in rows:
            request = json.loads(bytes(raw))
            if request["episode_id"] == episode_id:
                asked.append((request["contact_index"], request["contact_ref"],
                              request["endpoint"], observation))
        return asked

    def _read_card(self, card_id):
        """Her card's hold and handoff, whole, as the seat reads them, and
        what the seam was asked for it. F-4: the handoff the read carries,
        if any, is this card's own."""
        read = self._handoff(card_id)
        episode = read["episode"] or {}
        if episode:
            self.assertEqual(uuid.UUID(str(episode["card_id"])),
                             uuid.UUID(str(card_id)),
                             "the seat's read of one card carried another "
                             "card's handoff")
        return {
            "overlay": read["overlay"],
            "phase": episode.get("phase"),
            "origin_basis": episode.get("origin_basis"),
            "manual_reason": episode.get("manual_reason"),
            "attempts": [(a["contact_index"], a["contact_ref"], a["outcome"])
                         for a in episode.get("attempts", [])],
            "asked": self._asked(episode.get("episode_id")),
        }

    def _on_the_ladder(self):
        """What a young card her alarm engaged reaches once her page has
        confirmed: the automatic ladder, its origin her page's callback, the
        first ratified contact tried once and accepted by the seam."""
        desk = gh.CUTC_DESK
        return {
            "overlay": "contact_attempted",
            "phase": "awaiting_human",
            "origin_basis": "callback_stage",
            "manual_reason": None,
            "attempts": [(0, desk["contact_ref"], "accepted")],
            "asked": [(0, desk["contact_ref"], desk["endpoint"], "accepted")],
        }

    # ── acts ─────────────────────────────────────────────────────────────
    def _beat(self):
        """One beat as the application's role, the seam's fake in its seam,
        its clock the database's own, read and passed in."""
        from packages.spine import worker
        out = worker.beat(self.app, tenant_id=db_util.TENANT,
                          adapter=self.fake, now=self._clock(),
                          claimant="fictional-1390")
        self.assertEqual(out["errors"], {}, out)

    def _engaged(self, *, older):
        """A fictional member's calm web report; for an older card, FIXTURE,
        its card made `UNRENDERED_MINUTES` + `OLDER_BY` minutes ago; then
        her alarm-worded contest through the JSON door with her receipt,
        which engages it. Returns (her report's reply, her card)."""
        from packages.spine.triage.release import UNRENDERED_MINUTES
        tag = uuid.uuid4().hex[:12]
        filed = self.client.post("/api/reports",
                                 json={"content_text": _calm(tag)})
        self.assertEqual(filed.status_code, 200, filed.text)
        report = filed.json()
        self.assertEqual((report["disposition"], report["emergency_redirect"]),
                         ("admitted", False), "fixture: not a calm report")
        card = report["card_id"]
        if older:
            self.conn.execute(
                "UPDATE spine.cards SET created_at = now() - make_interval("
                "mins => %s) WHERE tenant_id = %s AND card_id = %s "
                "RETURNING card_id",
                (UNRENDERED_MINUTES + OLDER_BY, db_util.TENANT, card))
        self.assertEqual(self._clock_has_run(card), older,
                         "fixture: the card's age is not what this case needs")
        contest = self.client.post("/api/reports", json={
            "content_text": jd._alarm(tag),
            "appeal": {"receipt": report["receipt"]}})
        self.assertEqual(contest.status_code, 200, contest.text)
        reply = contest.json()
        self.assertEqual((reply["disposition"], reply["report_id"],
                          reply["emergency_redirect"]),
                         ("appealed", report["report_id"], True),
                         "fixture: her alarm was not her own contest")
        self.assertEqual(self._overlay(card), "engaged",
                         "fixture: her alarm did not engage her card")
        return report, card

    def _confirms(self, report):
        """Her page confirms it showed the guidance, with the render
        capability her report's reply gave it (`confirmRender`)."""
        rendered = self.client.post(
            f"/api/reports/{report['report_id']}/deflection-rendered",
            json={"render_token": report["render_token"]})
        self.assertEqual(rendered.status_code, 200, rendered.text)
        self.assertTrue(rendered.json()["sealed"], rendered.text)

    def _drive(self, cases, beats):
        """`cases`: {name: (older, her page confirms)}. Every card engaged;
        ONE beat; the pages that confirm, confirm; then up to `beats`
        beats, all cards in the same beats, every card read after each.
        Returns ({name: outcome}, {name: outcome after the first of those
        beats}, {name: [outcome after each of those beats]}): the outcome of
        a card whose page confirmed is read after the first beat at which
        the seam had been asked for it (else after the last beat); of any
        other, after the last beat."""
        engaged = {name: (self._engaged(older=older), confirms)
                   for name, (older, confirms) in cases.items()}
        self._beat()
        for name, ((_, card), _) in engaged.items():
            if not cases[name][0]:
                self.assertFalse(
                    self._clock_has_run(card),
                    "fixture VOID: the machine outlasted the clock before "
                    "the first beat ended, so a young card was not young")
        for (report, _), confirms in engaged.values():
            if confirms:
                self._confirms(report)
        seen, path = {}, {name: [] for name in engaged}
        for _ in range(beats):
            self._beat()
            for name, ((_, card), confirms) in engaged.items():
                outcome = self._read_card(card)
                path[name].append(outcome)
                if confirms and name not in seen and outcome["asked"]:
                    seen[name] = outcome
            if all(name in seen for name, (_, confirms) in engaged.items()
                   if confirms):
                break
        return ({name: seen.get(name) or reads[-1]
                 for name, reads in path.items()},
                {name: reads[0] for name, reads in path.items()}, path)

    # ── the control: passes on main ──────────────────────────────────────
    def test_a_young_card_her_alarm_engages_is_tried_automatically_once_her_page_confirms(self):
        """F-2, F-3, F-4. Three young cards, each a calm report her alarm
        engages, in the same beats: two whose pages confirm after the first
        beat are each discovered at the next beat, waiting for the proof of
        her page's callback, and each reach the automatic ladder within
        `YOUNG_BEATS` beats, the seam asked once for each, for the first
        ratified contact; one whose page never confirms is asked nothing and
        stays engaged. Green on main."""
        got, first, _ = self._drive({"confirmed": (False, True),
                                     "confirmed_too": (False, True),
                                     "never_confirmed": (False, False)},
                                    YOUNG_BEATS)
        for name in ("confirmed", "confirmed_too"):
            self.assertEqual(
                first[name],
                {"overlay": "contact_attempted", "phase": "waiting_proof",
                 "origin_basis": "callback_stage", "manual_reason": None,
                 "attempts": [], "asked": []},
                f"a young card her page confirmed ({name}) was not "
                f"discovered at the first beat after it confirmed")
            self.assertEqual(got[name], self._on_the_ladder(),
                             f"a young card her alarm engaged and her page "
                             f"confirmed ({name}) was not tried automatically")
        never = got["never_confirmed"]
        self.assertEqual((never["overlay"], never["attempts"], never["asked"]),
                         ("engaged", [], []),
                         "a card whose page never confirmed was tried "
                         "automatically")

    # ── the witness of issue 1390 ────────────────────────────────────────
    @unittest.expectedFailure
    def test_an_older_card_her_alarm_engages_is_tried_automatically_once_her_page_confirms(self):
        """F-1, F-4 (issue 1390). An older card (FIXTURE: made
        `UNRENDERED_MINUTES` + `OLDER_BY` minutes ago) and a young card,
        each a calm report her alarm engages; ONE beat runs before either
        page confirms; both pages confirm; the next beats run, both cards in
        them. The young card reaches the automatic ladder. Her older card
        must be on it too: no manual reason, a phase the young card passed
        through in the same beats, and the contact seam asked to make the
        automatic attempt for HER card as it was for the young card's (the
        campus ratified one contact, so that attempt is the first contact's).
        Neither her card's origin nor its read field for field is asserted:
        the two cures may differ on them (the module's docstring). On main
        the first beat takes her older card as never rendered and it stays
        manual, so its seam is asked nothing: red at the last assertion.
        EXPECTED_FAILURE: #1390, the founder's choice of a cure that keeps the automatic attempt for an older card her alarm engages whose page confirms within the clock
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff.py
        EXPECTED_FAILURE_PATH: packages/spine/triage/release.py
        """
        got, _, path = self._drive({"older": (True, True),
                                    "young": (False, True)}, LADDER_BEATS)
        self.assertEqual(got["young"], self._on_the_ladder(),
                         "fixture: the young card in the same beats was not "
                         "tried automatically")
        ladder = {read["phase"] for read in path["young"]
                  if read["phase"] is not None and read["manual_reason"] is None}
        older = got["older"]
        self.assertEqual(
            {"manual_reason": older["manual_reason"],
             "phase_on_the_ladder": older["phase"] in ladder,
             "asked": older["asked"]},
            {"manual_reason": None, "phase_on_the_ladder": True,
             "asked": got["young"]["asked"]},
            f"her older card, engaged by her alarm and confirmed by her page "
            f"within the clock, does not reach what the young card in the "
            f"same beats reaches: no manual reason, a phase of the automatic "
            f"ladder, and the contact seam asked for her card as for the "
            f"young card's (her card's manual reason "
            f"{older['manual_reason']!r} and phase {older['phase']!r}; the "
            f"young card's phases {sorted(ladder)!r})")


if __name__ == "__main__":
    unittest.main()
