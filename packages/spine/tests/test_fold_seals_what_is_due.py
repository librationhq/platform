"""THE FOLD SEALS ONLY WHAT IS DUE (issue #482, slice W).

`store/fold.py::fold_staging` seals staged rows with its own transaction's
moment as each event's `recorded_at` (0002). The governed handoff refuses, for
good, a sealed row whose staged moment is later than its event's `recorded_at`
(0127's `eh_predecessor_stage` and `eh_artifact_proof`; `triage/handoff.py`).
So a row dated after the fold's own start must not be sealed by that fold; it
waits for the next one.

FAILURE MODES NAMED FIRST (the slice's FAILURE-MODES list):
  D1  her emergency callback, rendered through her door in a transaction that
      began after the fold's transaction began and committed before the fold
      read the staged rows, is sealed by that fold with a `recorded_at`
      earlier than its staged moment, so 0127 classes it
      `source_incompatible` for good: the automatic handoff is lost and her
      episode is a manual page.
  D2  a row dated after a fold began (a loader's named moment) is sealed
      before its moment, or, once the fold waits, holds back rows that are
      due, or is never sealed after its moment passes.
  D3  a row staged and folded in ONE transaction (equal moments) is left
      unsealed.
  D4  the suite's ordinary path, a report then one beat, stops sealing her
      report in that beat.

D1 and D2 are red on main before the cure; D3 and D4 are green on main and
stay green (they kill a cure that is too strict). D5, D8 and G1 hold
decision A (a callback dated ahead of the clock is handed to the on-call);
D6 holds that a lead shorter than a beat never goes to a human, and D7 that
once the clock passes her callback seals and the human keeps her. D9 holds
pass 1e's second arm (her discovery itself ahead of a clock that then steps
back) on the nearest seat the database allows; R1, in the reviewer's
`test_fold_seals_what_is_due_attack_r3.py`, holds the same road with the
guards on the stepped clock. D10 holds it on a real step of the test
database's clock (`db_util.step_clock`, #877). T1 checks that the migration's
guard is 0127's text but one arm.
D6, D7 and D9 race the database's clock only where their property needs it.
Each checks what the product did first, in words about her; whether the run
kept its lead is read last and states the numbers only, naming no cause; a
run that lost it fails saying it proved nothing.
Every identity and campus is fictional; each test gets its own isolated
fictional campus (`handoff_isolated_store_fixture`). Every wait is on a
named event or on an instant the test names (`pg_sleep_until` the fixture
row's own moment), never on a race."""
import difflib
import importlib
import json
import pathlib
import shutil
import tempfile
import threading
import unittest
from unittest import mock
from uuid import uuid4

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh

#: How long any one step may take before the test stops waiting on it.
BOUND = 60
#: The fold's chain-head lock, its first read inside its transaction.
_HEAD_LOCK = "SELECT head_seq, head_hash FROM spine.chain_state"
ONCALL = "fictional-due-oncall"
#: D6: how far ahead of the database's clock her render is dated: less than
#: the worker's 30 s beat, so it has passed by the beat after the one that
#: discovers her.
D6_AHEAD = 8
#: D7: how far ahead her render is dated. Its handover is decided only when
#: beat 2 has ENDED before her callback's moment: then the pass that hands
#: her over ran while she was still ahead, whatever the beat's speed.
D7_AHEAD = 20
#: 0127's shortest window inside one organ run: a dispatch's lease
#: (`lease_expires_at := moment + 10 s`) and its permit (`enter_before =
#: reserved_at + 10 s`). A beat that lasted less than this cannot have had a
#: lease or a permit run out inside it, so no refusal of one can be a
#: correct product's.
LEASE = 10
#: D9: how far behind the database's clock the handoff organ's own
#: statements read it (a day), and how far ahead her render is dated (two
#: days): far enough from either boundary that no run can lose them, so only
#: the product decides. D9 never waits for her moment, so they cost nothing.
STEP_BACK = 86400
D9_AHEAD = 172800


class _HeldAfterItsHeadLock:
    """An injected seam: a cursor class for the FOLD's own connection only.
    After the fold locks its campus's chain head, its transaction (and so its
    `recorded_at`) has begun; the seam signals `paused` and waits on `go`
    before the fold reads the staged rows."""

    def __init__(self):
        self.paused, self.go = threading.Event(), threading.Event()
        seam = self

        class Cursor(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                out = super().execute(query, params, **kw)
                if isinstance(query, str) and query.startswith(_HEAD_LOCK):
                    # the fold's own start, read on another cursor of the
                    # same connection (the fold still owns this one's result)
                    seam.began = self.connection.execute(
                        "SELECT now()").fetchone()[0]
                    seam.paused.set()
                    if not seam.go.wait(BOUND):
                        raise AssertionError(
                            f"the held fold was not released within {BOUND} s:"
                            " a step run while it was held did not return")
                return out
        self.cursor = Cursor


class _OrganClockSteppedBack:
    """An injected seam: a cursor class for the HANDOFF ORGAN's own
    connection only. Every statement the organ sends reads the database's
    clock `seconds` behind, as a clock that stepped back gives it: the text
    `clock_timestamp()` in it becomes `(clock_timestamp()-interval 'N
    seconds')`. The guards and functions inside the database still read the
    real clock; D10 exercises those on `db_util.step_clock` (#877)."""

    def __init__(self, seconds):
        self.seconds, self.rewritten = int(seconds), []
        self.stepped = f"(clock_timestamp()-interval '{self.seconds} seconds')"
        seam = self

        class Cursor(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                if isinstance(query, str) and "clock_timestamp()" in query:
                    query = query.replace("clock_timestamp()", seam.stepped)
                    seam.rewritten.append(query)
                return super().execute(query, params, **kw)
        self.cursor = Cursor


class FoldSealsWhatIsDue(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _q(self, sql, *params):
        cur = self.conn.execute(sql, params or None)
        return cur.fetchall() if cur.description else None

    def _fold(self):
        from packages.spine.store.fold import fold_staging
        return fold_staging(self.conn, tenant_id=db_util.TENANT)

    def _emergency_report(self):
        label = uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
        r = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional library " + label})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIs(r.json()["emergency_redirect"], True,
                      "her fire report through her door did not come back an "
                      f"emergency redirect: {r.json()}")
        return r.json()

    def _plain_report(self):
        r = self.client.post("/api/reports", json={
            "content_text": "The fictional east stair light is out"})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _sealed(self, staging_ids):
        """{staging_id: seq} of the staged rows the chain holds, matched by
        content (the chain keeps no staging id: 0131); one row per id."""
        out = {}
        for sid in staging_ids:
            [(card, literal, payload)] = self._q(
                "SELECT card_id, literal, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND staging_id = %s", db_util.TENANT, sid)
            body = {k: v for k, v in payload.items() if k != "_actor"}
            rows = self._q(
                "SELECT seq FROM spine.events WHERE tenant_id = %s "
                "AND card_id IS NOT DISTINCT FROM %s AND literal = %s "
                "AND payload = %s::jsonb", db_util.TENANT, card, literal,
                json.dumps(body))
            if rows:
                out[sid] = rows[0][0]
        return out

    # ── D1 ────────────────────────────────────────────────────────────────
    def test_D1_her_callback_rendered_inside_the_fold_s_window_queues_her_handoff(self):  # noqa: E501
        """The fold is held after its chain-head lock (its transaction has
        begun); her deflection is rendered through her door's own route, in
        that route's own transaction, which therefore began after the
        fold's, and commits; the fold then reads and seals; the worker's
        beats discover her episode. Her handoff must be queued for the
        automatic contact, never a manual page for a `source_incompatible`
        callback; the held fold must not seal a row dated after its own
        start, and the next fold seals it."""
        gh.cutc_ratify(self)           # the real route, then the real fold
        _path, fake = gh.cutc_fake(self)   # the governed handoff's own seam
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", db_util.TENANT, ONCALL)
        mine = self._emergency_report()
        report, card = mine["report_id"], mine["card_id"]

        from packages.spine.store.fold import fold_staging
        seam = _HeldAfterItsHeadLock()
        box = {}

        def fold():
            try:
                with psycopg.connect(db_util.DSN, autocommit=True,
                                     cursor_factory=seam.cursor) as f:
                    f.execute("SELECT set_config('app.tenant_id', %s, false)",
                              (db_util.TENANT,))
                    box["out"] = fold_staging(f, tenant_id=db_util.TENANT)
            except Exception as exc:   # said below, by what it raised
                box["error"] = repr(exc)
        held = threading.Thread(target=fold, daemon=True)
        held.start()
        self.addCleanup(seam.go.set)
        self.assertTrue(seam.paused.wait(BOUND),
                        f"the fold did not reach its chain-head lock within "
                        f"{BOUND} s: {box}")
        rendered = self.client.post(
            f"/api/reports/{report}/deflection-rendered",
            json={"render_token": mine["render_token"]})
        self.assertEqual(rendered.status_code, 200, rendered.text)
        self.assertEqual(rendered.json(), {"sealed": True, "already_sealed": False})
        seam.go.set()
        held.join(BOUND)
        self.assertFalse(held.is_alive(), "the held fold did not end within "
                         f"{BOUND} s of its release")
        self.assertIn("out", box, f"the held fold raised: {box.get('error')}")
        box["began"] = seam.began

        stage = self._q(
            "SELECT staging_id, literal, created_at FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal IN "
            "('redirect.deflection_sealed', 'redirect.contact_attempted') "
            "ORDER BY staging_seq", db_util.TENANT, card)
        self.assertEqual([lit for _, lit, _ in stage],
                         ["redirect.deflection_sealed",
                          "redirect.contact_attempted"],
                         "her render through her door staged other rows than "
                         f"her deflection and her contact attempt: {stage}")
        self.assertTrue(all(at > box["began"] for _, _, at in stage),
                        "her render's rows are not dated after the held fold "
                        f"began ({box['began']}), so her render was not inside "
                        f"the fold's window: {stage}")
        sealed_by_held_fold = self._sealed([sid for sid, _, _ in stage])

        # the worker's beats discover her episode (the first may still see
        # her callback unsealed; the second always sees it sealed)
        beats = [gh.cutc_beat(self, fake, "fictional-due-d1") for _ in range(2)]
        [(status,)] = self._q("SELECT spine.eh_predecessor(%s, %s)->>'status'",
                              db_util.TENANT, card)
        episode = gh.cutc_episode(self, card)
        pages = self._q("SELECT contact_ref FROM spine.pages WHERE tenant_id = %s "
                        "AND subject_kind = 'emergency_handoff'", db_util.TENANT)
        console = self.client.get(f"/api/console/cards/{card}/emergency-handoff")
        seen = (f"predecessor {status}; episode phase "
                f"{episode and episode['phase']} manual_reason "
                f"{episode and episode['manual_reason']}; handoff pages {pages}; "
                f"console {console.status_code} "
                f"{console.json().get('eligibility') if console.status_code == 200 else ''}; "
                f"held fold {box['out']} began {box['began']}; her rows "
                f"{[(lit, str(at)) for _, lit, at in stage]}; sealed by the held "
                f"fold {sealed_by_held_fold}; beats' errors "
                f"{[b['errors'] for b in beats]}")
        print("D1:", seen, flush=True)
        # PROPERTY: her callback, a valid ratified predecessor, reaches the
        # automatic handoff (0127: an eligible predecessor queues the
        # episode, and the seam then carries it on); a manual episode for it
        # would be the defect.
        self.assertEqual((status, episode and episode["manual_reason"],
                          episode and episode["origin_basis"]),
                         ("eligible", None, "callback_stage"),
                         "her confirmed callback was classed by the fold's "
                         "window, not by what she did: " + seen)
        self.assertNotEqual(episode["phase"], "manual_required", seen)
        # PROPERTY: a callback that only waited one fold (the defect this
        # slice cures) is never handed to a human as a clock the database
        # doubts: no beat's handoff organ writes a manual reason for it or
        # records a refusal of its episode
        organs = [gh.cutc_organ(b) for b in beats]
        self.assertEqual([(o.get("manual"), o.get("failures")) for o in organs],
                         [({}, []), ({}, [])],
                         "the handoff organ moved or refused her episode: " + seen)
        self.assertEqual(pages, [], "a manual page was raised for her "
                         "automatic handoff: " + seen)
        # PROPERTY: a fold seals only rows dated at or before its own start
        self.assertEqual(sealed_by_held_fold, {},
                         "the held fold sealed rows dated after its own "
                         "start: " + seen)

    # ── D2 ────────────────────────────────────────────────────────────────
    def test_D2_a_row_dated_ahead_waits_and_nothing_else_does(self):
        """A fold is held after its chain-head lock, so its own start is
        fixed. FIXTURE (a loader's named moments, written by the owner as a
        data-only restore writes them), while it is held: one row dated two
        seconds past the held fold's start, then, staged AFTER it, one row
        dated before that start. Rows the product staged for her report
        before the fold began are due too. Released, the held fold seals
        every due row and leaves the row dated after its start, however long
        the steps between took (the fold compares with its own start, not
        with the clock). After that row's own moment, the first fold seals
        it, after the rest in the chain."""
        mine = self._plain_report()
        card = mine["card_id"]
        before = [sid for (sid,) in self._q(
            "SELECT staging_id FROM spine.event_staging WHERE tenant_id = %s "
            "AND folded = false", db_util.TENANT)]
        self.assertTrue(before, "her report through her door staged nothing "
                        "before the fold")
        from packages.spine.store.fold import fold_staging
        seam = _HeldAfterItsHeadLock()
        box = {}

        def fold():
            try:
                with psycopg.connect(db_util.DSN, autocommit=True,
                                     cursor_factory=seam.cursor) as f:
                    f.execute("SELECT set_config('app.tenant_id', %s, false)",
                              (db_util.TENANT,))
                    box["out"] = fold_staging(f, tenant_id=db_util.TENANT)
            except Exception as exc:   # said below, by what it raised
                box["error"] = repr(exc)
        held = threading.Thread(target=fold, daemon=True)
        held.start()
        self.addCleanup(seam.go.set)
        self.assertTrue(seam.paused.wait(BOUND),
                        f"the fold did not reach its chain-head lock within "
                        f"{BOUND} s: {box}")
        began = seam.began
        payload = {"_actor": {"type": "system_job", "ref": "fixture.loader"}}
        [(ahead, ahead_at)] = self._q(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'report.stale_escalated', "
            "%s, %s::timestamptz + interval '2 seconds') "
            "RETURNING staging_id, created_at", db_util.TENANT, card,
            json.dumps({"kind": "fixture_dated_after_the_fold", **payload}),
            began)
        [(earlier,)] = self._q(   # staged after it, dated before the fold
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'report.stale_escalated', "
            "%s, %s::timestamptz - interval '1 millisecond') "
            "RETURNING staging_id", db_util.TENANT, card,
            json.dumps({"kind": "fixture_dated_before_the_fold", **payload}),
            began)
        seam.go.set()
        held.join(BOUND)
        self.assertFalse(held.is_alive(), "the held fold did not end within "
                         f"{BOUND} s of its release")
        self.assertIn("out", box, f"the held fold raised: {box.get('error')}")
        first = box["out"]
        due = before + [earlier]
        [(ahead_folded,)] = self._q(
            "SELECT folded FROM spine.event_staging WHERE tenant_id = %s "
            "AND staging_id = %s", db_util.TENANT, ahead)
        sealed_first = self._sealed(due)
        print(f"D2: held fold began {began}; first fold {first}; the row "
              f"dated {ahead_at} folded {ahead_folded}; due rows sealed "
              f"{len(sealed_first)}/{len(due)}", flush=True)
        # PROPERTY: a row dated after the fold's own start is not sealed by it
        self.assertFalse(ahead_folded, "a row dated after the fold's start "
                         f"({began}) was sealed by it: {first}")
        # PROPERTY: nothing that is due waits behind it, a row staged after
        # it with an earlier moment included
        self.assertEqual(sorted(map(str, sealed_first)), sorted(map(str, due)),
                         f"rows that were due were held back: {first}")
        # the row's own moment, waited for as a named instant (no poll)
        self.conn.execute("SELECT pg_sleep_until(%s)", (ahead_at,))
        second = self._fold()
        sealed = self._sealed([ahead])
        print(f"D2: second fold {second}; the waiting row sealed at seq "
              f"{sealed}", flush=True)
        self.assertIn(ahead, sealed, "the row was not sealed by the first "
                      f"fold after its moment: {second}")
        # PROPERTY: the chain keeps the order of the moments across folds
        self.assertGreater(sealed[ahead], max(sealed_first.values()),
                           "the waiting row was sealed before rows dated "
                           "earlier than it")

    # ── D3 ────────────────────────────────────────────────────────────────
    def test_D3_a_row_staged_and_folded_in_one_transaction_seals(self):
        """Equal moments seal: the row's `created_at` (its transaction's
        `now()`) equals the fold's own start when the fold runs inside the
        same transaction (a savepoint)."""
        mine = self._plain_report()
        from packages.spine.store.fold import fold_staging
        with psycopg.connect(db_util.DSN) as one:
            one.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))
            [(sid, at)] = one.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'report.stale_escalated', "
                "%s) RETURNING staging_id, created_at",
                (db_util.TENANT, mine["card_id"], json.dumps({
                    "kind": "fixture_same_transaction",
                    "_actor": {"type": "system_job",
                               "ref": "fixture.same_transaction"}}))).fetchall()
            out = fold_staging(one, tenant_id=db_util.TENANT)
            [(started,)] = one.execute("SELECT now()").fetchall()
            one.commit()
        self.assertEqual(at, started, f"the row's moment {at} is not the "
                         f"fold's start {started}: the fold did not run inside "
                         "the staging transaction (a fold that commits, or "
                         "begins its own transaction, would not)")
        print(f"D3: fold in the staging transaction {out}", flush=True)
        # PROPERTY: a row dated exactly at the fold's start is due
        self.assertIn(sid, self._sealed([sid]),
                      f"a row dated at the fold's own start was left: {out}")

    # ── D4 ────────────────────────────────────────────────────────────────
    def test_D4_a_report_and_one_beat_seal_her_report_in_that_beat(self):
        """The suite's ordinary path: her report through her door, then one
        beat of the worker; her `report.received` is sealed in that beat."""
        mine = self._plain_report()
        [(sid,)] = self._q(
            "SELECT staging_id FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received'",
            db_util.TENANT, mine["card_id"])
        out = gh.cutc_beat(self, None, "fictional-due-d4")
        print(f"D4: beat chain {out.get('chain')}", flush=True)
        # PROPERTY: a row committed before the beat's fold began is due
        self.assertIn(sid, self._sealed([sid]),
                      f"her report was not sealed by the beat: {out.get('chain')}")


    # ── round three: a callback dated ahead is handed to a human ─────────
    def _render_ahead(self, report, card, seconds):
        """FIXTURE (a clock that ran ahead at her render, then stepped
        back): her render's own writes in the route's order
        (`api/app.py::_seal_deflection`: the card locked, the deflection
        staged, the card moved to `contact_attempted`, her contact attempt
        staged), by the owner, with the moment that transaction's clock gave
        named `seconds` past the database's clock now. Returns the moment."""
        payload = json.dumps({"surface": "member_web", "report_ref": report,
                              "_actor": {"type": "system_job",
                                         "ref": "member_web_surface"}})
        with psycopg.connect(db_util.DSN) as w:
            w.execute("SELECT set_config('app.tenant_id', %s, false)",
                      (db_util.TENANT,))
            [(at,)] = w.execute("SELECT clock_timestamp() + make_interval("
                                "secs => %s)", (seconds,)).fetchall()
            w.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                      "AND card_id = %s FOR UPDATE", (db_util.TENANT, card))
            for literal in ("redirect.deflection_sealed",):
                w.execute("INSERT INTO spine.event_staging (tenant_id, "
                          "card_id, literal, payload, created_at) VALUES "
                          "(%s, %s, %s, %s, %s)",
                          (db_util.TENANT, card, literal, payload, at))
            moved = w.execute("UPDATE spine.cards SET overlay = "
                              "'contact_attempted' WHERE tenant_id = %s AND "
                              "card_id = %s AND overlay = 'engaged'",
                              (db_util.TENANT, card)).rowcount
            w.execute("INSERT INTO spine.event_staging (tenant_id, card_id, "
                      "literal, payload, created_at) VALUES (%s, %s, "
                      "'redirect.contact_attempted', %s, %s)",
                      (db_util.TENANT, card, payload, at))
            w.commit()
        self.assertEqual(moved, 1, "her emergency report through her door did "
                         "not leave her card engaged, so her render found no "
                         "card to move")
        return at

    def _campus_with_her_callback_ahead(self, seconds, oncall=True):
        """The campus's authority ratified and sealed through its route; the
        governed handoff's own fake seam; her emergency report through her
        door; her render dated `seconds` ahead (`_render_ahead`)."""
        gh.cutc_ratify(self)
        _path, fake = gh.cutc_fake(self)
        if oncall:
            self._q("INSERT INTO spine.oncall_contacts (tenant_id, "
                    "contact_ref) VALUES (%s, %s)", db_util.TENANT, ONCALL)
        mine = self._emergency_report()
        at = self._render_ahead(mine["report_id"], mine["card_id"], seconds)
        return fake, mine["card_id"], at

    def _state(self, card, beat):
        """What reached her or a human after `beat`, from the record and
        from the console as the signed-in seat reads it."""
        episode = gh.cutc_episode(self, card)
        pages = gh.cutc_pages(self)
        sent = self._q("SELECT count(*) FROM spine.event_staging WHERE "
                       "tenant_id = %s AND card_id = %s AND literal = "
                       "'page.sent'", db_util.TENANT, card)[0][0]
        attempts = gh.cutc_attempts(self, card)
        [(folded,)] = self._q(
            "SELECT bool_and(folded) FROM spine.event_staging WHERE "
            "tenant_id = %s AND card_id = %s AND literal IN "
            "('redirect.deflection_sealed', 'redirect.contact_attempted')",
            db_util.TENANT, card)
        console = self.client.get(f"/api/console/cards/{card}/emergency-handoff")
        self.assertEqual(console.status_code, 200, console.text)
        read = console.json()
        organ = gh.cutc_organ(beat)
        return {"phase": episode and episode["phase"],
                "reason": episode and episode["manual_reason"],
                "page_status": episode and episode["page_status"],
                "pages": len(pages), "page_sent": sent,
                "attempts": len(attempts), "callback_folded": folded,
                "console_phase": (read.get("episode") or {}).get("phase"),
                "console_reason": (read.get("episode") or {}).get("manual_reason"),
                "console_eligibility": read.get("eligibility"),
                "organ_manual": organ.get("manual"),
                "organ_failures": organ.get("failures")}

    def _beat_on_the_clock(self, fake, claimant):
        """One beat, and the database's clock (never the process's) read
        just before it began and just after it ended."""
        [(start,)] = self._q("SELECT clock_timestamp()")
        beat = gh.cutc_beat(self, fake, claimant)
        [(end,)] = self._q("SELECT clock_timestamp()")
        return beat, (start, end)

    def _observed(self, card):
        """Her episode's last observation, as the guard stamped it."""
        [(observed,)] = self._q(
            "SELECT last_observed_at FROM spine.emergency_handoffs WHERE "
            "tenant_id = %s AND card_id = %s", db_util.TENANT, card)
        return observed

    def _clocks(self, card):
        """The instants the product's own rules key on, from the database:
        her first deadline (0127: `first_due_at`, her callback's moment + 60
        s; past it a page is owed for any episode not confirmed, and a
        missed deadline is recorded), and the campus authority's expiry
        (0127: `expires_at`; past it the episode is manual)."""
        [(due,)] = self._q(
            "SELECT first_due_at FROM spine.emergency_handoffs WHERE "
            "tenant_id = %s AND card_id = %s", db_util.TENANT, card)
        [(expires,)] = self._q(
            "SELECT min(expires_at) FROM spine.emergency_handoff_artifacts "
            "WHERE tenant_id = %s", db_util.TENANT)
        return due, expires

    def _quiet(self, ran, due, expires):
        """A beat whose effects on her a correct product fixes by her state
        alone: it ended, on the database's clock, before her first deadline
        and before the authority's expiry (so no deadline page, no missed
        deadline, no ladder step, which needs a minute after her first
        contact, and no expired authority can be in it), and it lasted
        less than `LEASE` (so no lease or permit ran out inside it)."""
        start, end = ran
        return (end < due and end < expires
                and (end - start).total_seconds() < LEASE)

    def test_D5_her_callback_ten_minutes_ahead_is_handed_to_the_on_call_after_one_beat(self):  # noqa: E501
        """Her render dated ten minutes ahead of the database's clock (a
        clock that ran ahead and stepped back). Beat 1 discovers her
        episode waiting on its callback; nothing yet. Beat 2, one beat
        later, the callback still ahead: the episode is `manual_required /
        clock_uncertain`, exactly one page is on the wire to the on-call,
        her callback is not sealed early, and the console reads exactly
        that. Beat 3 writes no second page and makes no automatic contact."""
        fake, card, at = self._campus_with_her_callback_ahead(600)
        states = []
        for n in range(3):
            beat = gh.cutc_beat(self, fake, f"fictional-due-d5-{n}")
            states.append(self._state(card, beat))
        print(f"D5: render dated {at}; " + "; ".join(
            f"beat {i + 1}: {s}" for i, s in enumerate(states)), flush=True)
        first, second, third = states
        # PROPERTY: within one beat of discovery nothing is decided yet
        self.assertEqual((first["phase"], first["pages"], first["callback_folded"]),
                         ("waiting_proof", 0, False),
                         f"beat 1 moved before a beat had passed: {first}")
        # PROPERTY: after one beat with her callback still ahead, a human is
        # told through the existing page lane, once, and nothing is sealed
        expected = {"phase": "manual_required", "reason": "clock_uncertain",
                    "page_status": "recorded_seam", "pages": 1,
                    "page_sent": 1, "attempts": 0, "callback_folded": False,
                    "console_phase": "manual_required",
                    "console_reason": "clock_uncertain",
                    "console_eligibility": "awaiting_fold",
                    "organ_manual": {"clock_uncertain": 1},
                    "organ_failures": []}
        self.assertEqual(second, expected, "beat 2 did not hand her callback "
                         "dated ahead to the on-call")
        self.assertEqual({k: third[k] for k in ("phase", "reason", "pages",
                                                "page_sent", "attempts",
                                                "callback_folded")},
                         {"phase": "manual_required", "reason": "clock_uncertain",
                          "pages": 1, "page_sent": 1, "attempts": 0,
                          "callback_folded": False},
                         f"beat 3 paged again, contacted or sealed: {third}")

    def test_D6_a_callback_ahead_by_less_than_one_beat_is_never_manual(self):
        """Her render dated `D6_AHEAD` seconds ahead of the database's clock.
        Beat 1 discovers her episode. Then the named instant (her callback's
        moment, `pg_sleep_until`) and three beats: her callback is sealed by
        its fold, and her episode binds and is contacted automatically.
        PROPERTY: a lead shorter than a beat never reaches a human as a
        doubted clock: no beat moves her to manual, pages anyone, or has its
        handoff organ try to move her (the guard would refuse, and the organ
        records that refusal).
        BY REGIME. Each beat's start and end are read on the database's
        clock, with her first deadline and the authority's expiry. A check
        that holds for a correct product at every speed runs ungated, and
        says why beside it. Every other check runs only for the beats where
        the clock shows a correct product could not have done otherwise
        (`_quiet`), and names the product when it fails. Last, the lead is
        read from the record (her callback's moment against the guard's own
        stamp of her discovery). A run that discovered her after her moment,
        or left a beat undecidable, proved nothing, and fails saying so, with
        the numbers only."""
        fake, card, at = self._campus_with_her_callback_ahead(D6_AHEAD)
        b1, ran1 = self._beat_on_the_clock(fake, "fictional-due-d6-1")
        s1 = self._state(card, b1)
        split = (f"her callback dated {at}; beat 1 ran on the database's clock "
                 f"from {ran1[0]} to {ran1[1]}")
        # PROPERTY, at every speed: the beat runs its handoff organ before it
        # folds, so the beat that discovers her sees her callback unsealed;
        # neither arm of pass 1e can take an episode first observed in this
        # same run; and she is not bound yet, so no lease, permit or move of
        # hers can be refused
        self.assertEqual(
            (s1["phase"], s1["organ_manual"], s1["organ_failures"]),
            ("waiting_proof", {}, []),
            "beat 1, the beat that discovered her episode, did not leave it "
            f"waiting on her callback: {s1}; " + split)
        discovered = self._observed(card)
        due, expires = self._clocks(card)
        split += (f"; her episode last observed at {discovered}; her first "
                  f"deadline {due}; the authority expires {expires}")
        undecided = []
        if ran1[1] < due:
            # PROPERTY, while beat 1 ended before her first deadline: the
            # discovering beat pages no one
            self.assertEqual(s1["pages"], 0, "beat 1, which ended before her "
                             "first deadline, paged the on-call for her "
                             f"episode: {s1}; " + split)
        else:
            undecided.append(f"beat 1's page: it ended at {ran1[1]}, not "
                             f"before her first deadline {due}")
        self.conn.execute("SELECT pg_sleep_until(%s)", (at,))
        later = []
        for n in range(3):
            beat, ran = self._beat_on_the_clock(fake, f"fictional-due-d6-{n + 2}")
            later.append((self._state(card, beat), ran))
        split += "; " + "; ".join(
            f"beat {k} ran from {a} to {b}"
            for k, (_s, (a, b)) in enumerate(later, start=2))
        for k, (st, ran) in enumerate(later, start=2):
            if self._quiet(ran, due, expires):
                # PROPERTY, for a beat after her moment that the clock shows
                # quiet: nothing hands her to a human and no organ tries to
                self.assertEqual(
                    (st["phase"] == "manual_required", st["pages"],
                     st["organ_manual"], st["organ_failures"]),
                    (False, 0, {}, []),
                    f"beat {k}, after her callback's moment and before her "
                    "first deadline, moved her to manual, paged someone, or "
                    "its handoff organ tried to move her and was refused: "
                    f"{st}; " + split)
            else:
                undecided.append(
                    f"beat {k}: it ran from {ran[0]} to {ran[1]}, not wholly "
                    f"before her first deadline {due}, or for {LEASE} s or "
                    "more")
        last = later[-1][0]
        # PROPERTY, at every speed: beats 2 to 4 all run after her moment,
        # so a fold among them seals her callback and the organ binds and
        # contacts her; a page or a missed deadline does not stop either
        self.assertTrue(last["callback_folded"],
                        f"her callback was never sealed: {last}; " + split)
        self.assertGreater(last["attempts"], 0, "no automatic contact was "
                           f"made: {last}; " + split)
        margin = (at - discovered).total_seconds()
        print(f"D6: lead at her discovery {margin:.3f} s; undecided "
              f"{len(undecided)}; {split}; then "
              + "; ".join(str(st) for st, _r in later), flush=True)
        # what this run proved: read last, the numbers only
        if margin <= 0 or undecided:
            lead = ("her episode was last observed "
                    f"{-margin:.3f} s after her callback's moment, not before "
                    "it" if margin <= 0 else
                    f"her episode was discovered {margin:.3f} s before her "
                    "callback's moment")
            self.fail("this run proved nothing about a lead shorter than a "
                      f"beat: {lead}"
                      + ("; it decided nothing about " + "; ".join(undecided)
                         if undecided else "") + "; " + split)

    def test_D7_once_the_clock_passes_her_callback_seals_and_the_human_keeps_it(self):  # noqa: E501
        """Her render dated `D7_AHEAD` seconds ahead. Beat 1 discovers her;
        beat 2, if it ends before her callback's moment, hands her to the
        on-call (`manual_required / clock_uncertain`, one page). Then the clock passes the moment (the
        named instant) and beat 3 folds; beat 4, whose handoff organ is the
        first to see the seal, follows. Her callback is sealed with a
        `recorded_at` at or after its moment, its predecessor reads
        `eligible`, and the episode stays with the human who was told:
        `clock_uncertain`, the one page, no automatic contact, and no
        attempt by the organ to take her back (0127: only the two seam
        outages return to the automatic path). BY REGIME, from beat 2's end on
        the database's clock: the checks that hold for a correct product at
        every speed run ungated, each saying why. The handover and the
        human's keeping are decided
        only when beat 2 ended, on the database's clock, before her
        callback's moment: every step of its pass 1e then ran while she was
        still ahead, so a correct product must have handed her over, and a
        failure is named as the product's. A run whose beat 2 ended at or
        after her moment may have run that pass after it, when a correct
        product rightly hands nobody over; it decided nothing about them,
        and fails last, saying so, with the numbers only."""
        fake, card, at = self._campus_with_her_callback_ahead(D7_AHEAD)
        clocks = []
        for n in (1, 2):
            beat, ran = self._beat_on_the_clock(fake, f"fictional-due-d7-{n}")
            clocks.append(ran)
        s2 = self._state(card, beat)
        left = (at - clocks[1][1]).total_seconds()
        split = (f"her callback dated {at}; " + "; ".join(
            f"beat {i + 1} ran on the database's clock from {a} to {b}"
            for i, (a, b) in enumerate(clocks))
            + f"; beat 2 ended {left:.3f} s before her callback's moment")
        # PROPERTY, at every speed: one page per episode, ever (pass 5 pages
        # only an episode that has none)
        self.assertLessEqual(s2["pages"], 1, "beat 2 left her episode paged "
                             f"more than once: {s2}; " + split)
        decided = left > 0
        if decided:
            # PROPERTY (D5's second, on a shorter lead), decidable because
            # beat 2 ended before her moment, so every step of its pass 1e
            # (nomination, re-read and the guard's write) ran while she was
            # still ahead and before her first deadline: she is handed to the
            # on-call, once, nothing is sealed early, and no move of hers is
            # refused
            self.assertEqual(
                (s2["phase"], s2["reason"], s2["pages"], s2["attempts"],
                 s2["callback_folded"], s2["organ_failures"]),
                ("manual_required", "clock_uncertain", 1, 0, False, []),
                f"beat 2 ended with her callback {left:.3f} s ahead of the "
                "database's clock, so its pass 1e ran while she was ahead, "
                "and it did not hand her to the on-call or its handoff organ "
                f"was refused on her: {s2}; " + split)
        self.conn.execute("SELECT pg_sleep_until(%s)", (at,))
        beat = gh.cutc_beat(self, fake, "fictional-due-d7-3")
        s3 = self._state(card, beat)
        # her render's own two rows (dated exactly her callback's moment),
        # each matched to the event that seals it by content (the chain
        # keeps no staging id: 0131); an automatic contact stages its own
        # `redirect.contact_attempted`, which is not hers to compare
        mine = self._q(
            "SELECT staging_id, literal FROM spine.event_staging WHERE "
            "tenant_id = %s AND card_id = %s AND created_at = %s "
            "ORDER BY staging_seq", db_util.TENANT, card, at)
        seqs = self._sealed([sid for sid, _ in mine])
        sealed = [(literal, sid in seqs and self._q(
            "SELECT recorded_at >= %s FROM spine.events WHERE tenant_id = %s "
            "AND seq = %s", at, db_util.TENANT, seqs[sid])[0][0])
            for sid, literal in mine]
        [(status,)] = self._q("SELECT spine.eh_predecessor(%s, %s)->>'status'",
                              db_util.TENANT, card)
        s4 = self._state(card, gh.cutc_beat(self, fake, "fictional-due-d7-4"))
        print(f"D7: {split}; beat 2: {s2}; beat 3: {s3}; beat 4: {s4}; "
              f"sealed {sealed}; predecessor {status}", flush=True)
        # PROPERTY, at any speed: once the clock passes, her callback is
        # sealed honestly (recorded at or after its moment) and is eligible
        self.assertEqual(sealed, [("redirect.deflection_sealed", True),
                                  ("redirect.contact_attempted", True)],
                         f"her callback was not sealed honestly once the "
                         f"clock passed its moment: {sealed}; " + split)
        self.assertEqual(status, "eligible", "her sealed callback's "
                         f"predecessor is not eligible: {status}; " + split)
        # PROPERTY, at every speed: one page per episode, ever
        self.assertEqual([s["pages"] <= 1 for s in (s3, s4)], [True, True],
                         "after the clock passed, a beat left her episode "
                         f"paged more than once: {s3}; {s4}; " + split)
        if decided:
            # PROPERTY, decidable once she was handed over: the human who was
            # told keeps her: no second page, no automatic contact, and no
            # beat's organ tries to take her back. At every speed after the
            # handover: `clock_uncertain` is absorbing (0127 returns only the
            # two seam outages), a manual episode is never dispatched (so no
            # lease or permit of hers exists), and pass 1e takes only
            # waiting or queued episodes
            self.assertEqual(
                [(s["phase"], s["reason"], s["pages"], s["page_sent"],
                  s["attempts"], s["console_eligibility"], s["organ_manual"],
                  s["organ_failures"]) for s in (s3, s4)],
                [("manual_required", "clock_uncertain", 1, 1, 0, "eligible",
                  {}, [])] * 2,
                "after the clock passed, the human who was told did not keep "
                "her episode alone, or the handoff organ tried to take her "
                f"back: {s3}; {s4}; " + split)
        # what this run decided: read last, the numbers only
        if not decided:
            self.fail("this run decided nothing about the handover or the "
                      f"human's keeping: beat 2 ended {-left:.3f} s after her "
                      "callback's moment, and they are decided only when it "
                      "ends before it; " + split)

    def test_D8_with_no_on_call_contact_the_episode_says_so_and_no_page_is_made(self):  # noqa: E501
        """0127's existing rule for a manual episode on a campus with no
        on-call contact: `unconfigured_contact`, and no page is
        fabricated."""
        fake, card, at = self._campus_with_her_callback_ahead(600, oncall=False)
        for n in (1, 2):
            beat = gh.cutc_beat(self, fake, f"fictional-due-d8-{n}")
        s = self._state(card, beat)
        print(f"D8: {s}", flush=True)
        self.assertEqual((s["phase"], s["reason"], s["page_status"], s["pages"],
                          s["callback_folded"]),
                         ("manual_required", "clock_uncertain",
                          "unconfigured_contact", 0, False), str(s))

    def test_G1_the_guard_still_refuses_clock_uncertain_where_0127_refuses_it(self):  # noqa: E501
        """The store's own write, as the owner: `manual_required /
        clock_uncertain` on (a) a live episode whose callback is sealed and
        whose origin is past, with the clock not gone back, and (b) an
        episode already manual for another reason, is refused
        `eh_episode_transition` (0127:905, 911-912)."""
        gh.cutc_ratify(self)
        _path, fake = gh.cutc_fake(self)
        _report, live = gh.handoff_web(self)
        for n in (1, 2):
            gh.cutc_beat(self, fake, f"fictional-due-g1-{n}")
        live_ep = gh.cutc_episode(self, live)
        self.assertIn(live_ep["phase"], ("queued", "awaiting_human"),
                      "her live callback's episode is not on the automatic "
                      f"path after two beats: {live_ep['phase']}")
        refused = {}
        for name, ep in (("live", live_ep["episode_id"]),):
            try:
                with self.conn.transaction():
                    self.conn.execute(
                        "UPDATE spine.emergency_handoffs SET phase = "
                        "'manual_required', manual_reason = 'clock_uncertain' "
                        "WHERE tenant_id = %s AND episode_id = %s",
                        (db_util.TENANT, ep))
                refused[name] = None
            except psycopg.Error as exc:
                refused[name] = (exc.sqlstate, exc.diag.constraint_name
                                 or str(exc).splitlines()[0])
        manual = self._q(
            "SELECT episode_id FROM spine.emergency_handoffs WHERE "
            "tenant_id = %s AND phase = 'manual_required' AND manual_reason "
            "<> 'clock_uncertain' LIMIT 1", db_util.TENANT)
        if not manual:   # FIXTURE: an episode manual for another reason
            label = uuid4().hex.translate(str.maketrans("0123456789",
                                                        "ghijklmnop"))
            r = self.client.post("/api/reports", json={
                "content_text": "There is a fire near the fictional gym " + label})
            self.assertEqual(r.status_code, 200, r.text)
            card = r.json()["card_id"]
            self._q("INSERT INTO spine.emergency_handoffs (tenant_id, card_id) "
                    "VALUES (%s, %s)", db_util.TENANT, card)
            manual = self._q(
                "SELECT episode_id FROM spine.emergency_handoffs WHERE "
                "tenant_id = %s AND card_id = %s", db_util.TENANT, card)
        [(other,)] = manual
        [(other_reason,)] = self._q(
            "SELECT manual_reason FROM spine.emergency_handoffs WHERE "
            "tenant_id = %s AND episode_id = %s", db_util.TENANT, other)
        try:
            with self.conn.transaction():
                self.conn.execute(
                    "UPDATE spine.emergency_handoffs SET manual_reason = "
                    "'clock_uncertain' WHERE tenant_id = %s AND episode_id = %s",
                    (db_util.TENANT, other))
            refused["manual_" + str(other_reason)] = None
        except psycopg.Error as exc:
            refused["manual_" + str(other_reason)] = (
                exc.sqlstate, exc.diag.constraint_name or str(exc).splitlines()[0])
        print(f"G1: {refused}", flush=True)
        # PROPERTY: 0127's refusals of `clock_uncertain` stand beside the
        # one new admission
        self.assertTrue(all(v is not None and "eh_episode_transition" in str(v)
                            for v in refused.values()),
                        f"the guard admitted clock_uncertain: {refused}")
        self.assertEqual(len(refused), 2, f"G1 tried {len(refused)} writes, "
                         f"not two: {refused}")

    # ── round three of review: her discovery ahead, then the clock back ──
    def test_D9_a_beat_on_a_clock_stepped_back_behind_her_discovery_hands_her_over(self):  # noqa: E501
        """The road the reviewer read in round two (2(a)): her render AND her
        discovery stamped while the clock ran ahead, then the clock steps
        back before a fold seals her callback. Her last observation is then
        ahead of every later beat's start, so pass 1e's first arm (an earlier
        beat saw her waiting) never takes her; its second arm (her last
        observation ahead of the clock) must. The nearest seat the database
        allows (it has no clock seam, and the guard stamps every observation
        itself): her callback `D9_AHEAD` seconds ahead; an ordinary beat
        discovers her episode; then the handoff organ alone runs on a
        connection whose own statements read the database's clock
        `STEP_BACK` seconds behind (`_OrganClockSteppedBack`), so its run's
        start, its nominations and its re-read all read a clock behind her
        last observation. Its guards read the real clock, so the move is
        admitted by 0146's arm (her origin ahead), where on the road 0127's
        own condition admits it (R1, in the reviewer's round-three module,
        holds that). A day's step and a two days' lead are far from both
        boundaries, so no run can lose them: they are read last, as
        measurements. PROPERTY: in a beat whose clock is behind her last
        observation, with her callback still ahead, she is handed to the
        on-call through the existing page lane, once; the next ordinary beat
        moves and pages nothing more, contacts nothing and seals nothing."""
        fake, card, at = self._campus_with_her_callback_ahead(D9_AHEAD)
        b1, _ran = self._beat_on_the_clock(fake, "fictional-due-d9-1")
        s1 = self._state(card, b1)
        # PROPERTY (D5's first): the discovering beat decides nothing
        self.assertEqual((s1["phase"], s1["pages"]), ("waiting_proof", 0),
                         f"beat 1 moved her episode before a beat had passed: {s1}")
        observed = self._observed(card)
        seam = _OrganClockSteppedBack(STEP_BACK)
        organ = psycopg.connect(db_util.DSN, autocommit=True,
                                cursor_factory=seam.cursor)
        self.addCleanup(organ.close)
        organ.execute("SELECT set_config('app.tenant_id', %s, false)",
                      (db_util.TENANT,))
        handoff = importlib.import_module("packages.spine.triage.handoff")
        [(start,)] = self._q("SELECT clock_timestamp()")
        out = handoff.sweep(organ, tenant_id=db_util.TENANT, fake=fake,
                            claimant="fictional-due-d9-stepped")
        [(end,)] = self._q("SELECT clock_timestamp()")
        s2 = self._state(card, {"emergency_handoff": out})
        back = self._q("SELECT make_interval(secs => %s)", STEP_BACK)[0][0]
        seated = ("SELECT " + seam.stepped) in seam.rewritten
        split = (f"her callback dated {at}; her last observation (beat 1) "
                 f"{observed}; the organ's run on the database's clock from "
                 f"{start} to {end}, its own statements reading it from "
                 f"{start - back} to {end - back}; statements read on the "
                 f"stepped clock {len(seam.rewritten)}, its start among them "
                 f"{seated}")
        # PROPERTY: a beat whose clock is behind her last observation, her
        # callback still ahead, hands her to the on-call, once, sealing nothing
        self.assertEqual(
            {k: s2[k] for k in ("phase", "reason", "page_status", "pages",
                                "page_sent", "attempts", "callback_folded",
                                "organ_manual", "organ_failures")},
            {"phase": "manual_required", "reason": "clock_uncertain",
             "page_status": "recorded_seam", "pages": 1, "page_sent": 1,
             "attempts": 0, "callback_folded": False,
             "organ_manual": {"clock_uncertain": 1}, "organ_failures": []},
            "a beat on a clock stepped back behind her discovery did not hand "
            f"her callback dated ahead to the on-call: {s2}; " + split)
        s3 = self._state(card, gh.cutc_beat(self, fake, "fictional-due-d9-3"))
        # PROPERTY: never moved twice, never paged twice, never contacted
        self.assertEqual(
            {k: s3[k] for k in ("phase", "reason", "pages", "page_sent",
                                "attempts", "callback_folded", "organ_manual",
                                "organ_failures")},
            {"phase": "manual_required", "reason": "clock_uncertain",
             "pages": 1, "page_sent": 1, "attempts": 0,
             "callback_folded": False, "organ_manual": {},
             "organ_failures": []},
            f"the next beat moved, paged, contacted or sealed again: {s3}")
        behind = (observed - (end - back)).total_seconds()
        ahead = (at - end).total_seconds()
        print(f"D9: her last observation ahead of the organ's stepped clock "
              f"by {behind:.3f} s, her callback ahead of the real clock by "
              f"{ahead:.3f} s; {split}; the next beat: {s3}", flush=True)
        # what this run seated: read last, the numbers only
        if not (seated and behind > 0 and ahead > 0):
            self.fail("this run proved nothing about a clock stepped back "
                      "behind her discovery: the organ's start read the "
                      f"stepped clock {seated}; her last observation was "
                      f"{behind:.3f} s ahead of the organ's clock at the end "
                      f"of its run, her callback {ahead:.3f} s ahead of the "
                      "real clock; " + split)

    def _step_the_database_clock(self, seconds):
        """The database's own clock moved by `seconds` (negative: back) for
        every session, function, and table default in it (`db_util.step_clock`,
        #877), reset on cleanup so sibling tests keep the real clock."""
        if not getattr(self, "_clock_cleanup_registered", False):
            self._clock_cleanup_registered = True
            self.addCleanup(db_util.reset_clock, self.conn)
        return db_util.step_clock(seconds, self.conn)

    def test_D10_her_render_and_discovery_on_a_clock_that_then_steps_back_reach_the_on_call(self):  # noqa: E501
        """The road whole, through her door and the worker's beats, on a
        database clock that runs ahead by ten minutes for her render and her
        discovery and then steps back before the fold seals her callback. Beat
        2's fold holds her callback; its handoff organ and the guard both read
        the stepped clock, so the move is admitted by 0127's own condition (the
        clock behind her last observation). PROPERTY: she is handed to the
        on-call, once, at the first beat after the step, and nothing is sealed
        early."""
        gh.cutc_ratify(self)
        _path, fake = gh.cutc_fake(self)
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", db_util.TENANT, ONCALL)
        self._step_the_database_clock(600)          # the clock runs ahead
        mine = self._emergency_report()
        rendered = self.client.post(
            f"/api/reports/{mine['report_id']}/deflection-rendered",
            json={"render_token": mine["render_token"]})
        self.assertEqual(rendered.status_code, 200, rendered.text)
        from unittest import mock
        from packages.spine import worker as spine_worker
        real_fold = spine_worker.fold_staging
        stepped_back = []

        def step_back_before_fold(conn, *, tenant_id):
            if not stepped_back:
                stepped_back.append(True)
                self._step_the_database_clock(-600)  # and steps back before the fold
            return real_fold(conn, tenant_id=tenant_id)

        with mock.patch.object(spine_worker, "fold_staging", step_back_before_fold):
            gh.cutc_beat(self, fake, "fictional-due-d10-1")   # her discovery
        self.assertTrue(stepped_back, "beat 1 did not reach its fold")
        [(ahead_by,)] = self._q(
            "SELECT extract(epoch FROM last_observed_at - clock_timestamp()) "
            "FROM spine.emergency_handoffs WHERE tenant_id = %s AND card_id = %s",
            db_util.TENANT, mine["card_id"])
        self.assertGreater(float(ahead_by), 300,
                           "her discovery was not stamped ahead of the stepped-"
                           f"back database clock: {ahead_by}")
        s2 = self._state(mine["card_id"],
                         gh.cutc_beat(self, fake, "fictional-due-d10-2"))
        print(f"D10: beat 2: {s2}", flush=True)
        self.assertEqual((s2["phase"], s2["reason"], s2["pages"],
                          s2["page_sent"], s2["attempts"], s2["callback_folded"]),
                         ("manual_required", "clock_uncertain", 1, 1, 0, False),
                         "her render and her discovery ahead of a clock that "
                         f"then stepped back reached no one: {s2}")


#: The migrations folder, and the two files whose guard text T1 compares, each
#: found by its descriptive stem: this change's number is provisional and
#: changes at landing, so it is never named.
MIGRATIONS = pathlib.Path(__file__).resolve().parents[3] / "db" / "migrations"
RESTATING = "a_callback_ahead_of_the_clock_is_handed_to_a_human"
RESTATED = "governed_emergency_handoff"
#: 0127's `clock_uncertain` arm, and the one arm this change writes instead.
ARM_0127 = ("    IF moment>=OLD.last_observed_at THEN "
            "PERFORM spine.eh_refuse('eh_episode_transition'); END IF;\n")
ARM_WIDENED = (
    "    IF moment>=OLD.last_observed_at\n"
    "      AND NOT (OLD.origin_basis='callback_stage' AND OLD.origin_at>moment)\n"
    "      THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;\n")
_ASCII_LOWER = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
_INVALID_UESCAPE = _HEX_DIGITS | frozenset("+'\" \t\n\r\f\v")


def _is_ident_start(ch: str) -> bool:
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_" or ord(ch) >= 0x80


def _is_ident_cont(ch: str) -> bool:
    return _is_ident_start(ch) or ("0" <= ch <= "9") or ch == "$"


def _is_dolq_cont(ch: str) -> bool:
    return _is_ident_start(ch) or ("0" <= ch <= "9")


def _peek_continued_quote(sql: str, i: int) -> int | None:
    """PostgreSQL §4.1.2.1: if `sql[i:]` has whitespace/comments containing at
    least one newline (`\\n` or `\\r`) immediately followed by `'`, return the
    index of that `'`; otherwise return `None`."""
    n = len(sql)
    saw_nl = False
    j = i
    while j < n:
        ch = sql[j]
        if ch in (" ", "\t", "\f", "\v"):
            j += 1
        elif ch in ("\n", "\r"):
            saw_nl = True
            j += 1
        elif ch == "-" and j + 1 < n and sql[j + 1] == "-":
            j += 2
            while j < n and sql[j] not in ("\n", "\r"):
                j += 1
        elif ch == "/" and j + 1 < n and sql[j + 1] == "*":
            depth = 1
            j += 2
            while j < n and depth > 0:
                if sql[j] == "/" and j + 1 < n and sql[j + 1] == "*":
                    depth += 1
                    j += 2
                elif sql[j] == "*" and j + 1 < n and sql[j + 1] == "/":
                    depth -= 1
                    j += 2
                else:
                    if sql[j] in ("\n", "\r"):
                        saw_nl = True
                    j += 1
        else:
            break
    if saw_nl and j < n and sql[j] == "'":
        return j
    return None


def _read_single_quoted_piece(
    sql: str, i: int, *, escape_backslash: bool = False
) -> tuple[str, int]:
    """Read one PostgreSQL single-quoted literal segment starting at
    `sql[i] == "'"`. When `escape_backslash=True` (`E'...'`), decodes
    PostgreSQL C-style escapes (`\\b`, `\\f`, `\\n`, `\\r`, `\\t`, `\\xHH`,
    `\\OOO`, `\\uXXXX`, `\\UXXXXXXXX`, `\\\\`, `\\'`)."""
    n = len(sql)
    i += 1
    chars: list[str] = []
    while i < n:
        ch = sql[i]
        if escape_backslash and ch == "\\":
            i += 1
            if i >= n:
                break
            esc = sql[i]
            if esc == "b":
                chars.append("\b")
                i += 1
            elif esc == "f":
                chars.append("\f")
                i += 1
            elif esc == "n":
                chars.append("\n")
                i += 1
            elif esc == "r":
                chars.append("\r")
                i += 1
            elif esc == "t":
                chars.append("\t")
                i += 1
            elif esc == "x":
                i += 1
                j = i
                while j < n and j < i + 2 and sql[j] in _HEX_DIGITS:
                    j += 1
                if j > i:
                    chars.append(chr(int(sql[i:j], 16)))
                    i = j
                else:
                    chars.append("x")
            elif esc == "u" and i + 4 < n and all(
                c in _HEX_DIGITS for c in sql[i + 1:i + 5]
            ):
                code = int(sql[i + 1:i + 5], 16)
                chars.append(chr(code) if 0 < code <= 0x10FFFF else "")
                i += 5
            elif esc == "U" and i + 8 < n and all(
                c in _HEX_DIGITS for c in sql[i + 1:i + 9]
            ):
                code = int(sql[i + 1:i + 9], 16)
                chars.append(chr(code) if 0 < code <= 0x10FFFF else "")
                i += 9
            elif "0" <= esc <= "7":
                j = i
                while j < n and j < i + 3 and "0" <= sql[j] <= "7":
                    j += 1
                chars.append(chr(int(sql[i:j], 8) & 0xFF))
                i = j
            else:
                chars.append(esc)
                i += 1
        elif ch == "'":
            if i + 1 < n and sql[i + 1] == "'":
                chars.append("'")
                i += 2
            else:
                return "".join(chars), i + 1
        else:
            chars.append(ch)
            i += 1
    return "".join(chars), n


def _read_single_quoted(
    sql: str, i: int, *, escape_backslash: bool = False
) -> tuple[str, int]:
    """Read a PostgreSQL single-quoted literal starting at `sql[i] == "'"`,
    concatenating any adjacent `'...'` segments separated by whitespace or
    comments containing a newline (PostgreSQL §4.1.2.1)."""
    parts: list[str] = []
    while True:
        part, i = _read_single_quoted_piece(
            sql, i, escape_backslash=escape_backslash)
        parts.append(part)
        nxt = _peek_continued_quote(sql, i)
        if nxt is None:
            break
        i = nxt
    return "".join(parts), i


def _read_double_quoted(sql: str, i: int) -> tuple[str, int]:
    """Read a PostgreSQL double-quoted identifier starting at `sql[i] == '"'`."""
    n = len(sql)
    i += 1
    chars: list[str] = []
    while i < n:
        ch = sql[i]
        if ch == '"':
            if i + 1 < n and sql[i + 1] == '"':
                chars.append('"')
                i += 2
            else:
                return "".join(chars), i + 1
        else:
            chars.append(ch)
            i += 1
    return "".join(chars), n


def _decode_unicode_escapes(text: str, escape: str = "\\") -> str:
    """Decode PostgreSQL `U&"..."` and `U&'...'` Unicode escape sequences."""
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        if text[i] == escape:
            if i + 1 < n and text[i + 1] == escape:
                out.append(escape)
                i += 2
            elif (i + 7 < n and text[i + 1] == "+"
                  and all(c in _HEX_DIGITS for c in text[i + 2:i + 8])):
                code = int(text[i + 2:i + 8], 16)
                out.append(chr(code) if 0 < code <= 0x10FFFF else text[i:i + 8])
                i += 8
            elif (i + 4 < n
                  and all(c in _HEX_DIGITS for c in text[i + 1:i + 5])):
                code = int(text[i + 1:i + 5], 16)
                out.append(chr(code) if 0 < code <= 0x10FFFF else text[i:i + 5])
                i += 5
            else:
                out.append(text[i])
                i += 1
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def _sql_tokens(sql: str) -> list[tuple[str, str]]:
    """Lex PostgreSQL SQL in a single O(N) pass into `(kind, value)` tokens.
    Discards whitespace, `--` line comments (terminated by `\\n` or `\\r`),
    and nested `/* ... */` block comments. Unquoted identifiers fold ASCII
    A-Z to a-z (`IDENT`); double-quoted and `U&"..."` identifiers preserve
    exact case (`QIDENT`); single-quoted (with newline continuation),
    `E'...'`, `U&'...'`, and `$tag$...$tag$` literals emit `STRING`."""
    if sql.startswith("\ufeff"):
        sql = sql[1:]
    tokens: list[tuple[str, str]] = []
    i, n = 0, len(sql)
    while i < n:
        ch = sql[i]
        if ch in " \t\n\r\f\v":
            i += 1
            continue
        if ch == "-" and i + 1 < n and sql[i + 1] == "-":
            i += 2
            while i < n and sql[i] not in ("\n", "\r"):
                i += 1
            continue
        if ch == "/" and i + 1 < n and sql[i + 1] == "*":
            depth = 1
            i += 2
            while i < n and depth > 0:
                if sql[i] == "/" and i + 1 < n and sql[i + 1] == "*":
                    depth += 1
                    i += 2
                elif sql[i] == "*" and i + 1 < n and sql[i + 1] == "/":
                    depth -= 1
                    i += 2
                else:
                    i += 1
            continue
        if ch == "$":
            j = i + 1
            if j < n and sql[j] == "$":
                delim = "$$"
            elif j < n and _is_ident_start(sql[j]):
                j += 1
                while j < n and _is_dolq_cont(sql[j]):
                    j += 1
                delim = sql[i:j + 1] if (j < n and sql[j] == "$") else None
            else:
                delim = None
            if delim is not None:
                body_start = i + len(delim)
                end = sql.find(delim, body_start)
                if end == -1:
                    tokens.append(("STRING", sql[body_start:]))
                    i = n
                else:
                    tokens.append(("STRING", sql[body_start:end]))
                    i = end + len(delim)
                continue
            tokens.append(("OTHER", "$"))
            i += 1
            continue
        if ch in ("E", "e") and i + 1 < n and sql[i + 1] == "'":
            val, i = _read_single_quoted(sql, i + 1, escape_backslash=True)
            tokens.append(("STRING", val))
            continue
        if ch in ("U", "u") and i + 2 < n and sql[i + 1] == "&":
            if sql[i + 2] == '"':
                raw, i = _read_double_quoted(sql, i + 2)
                tokens.append(("UQIDENT", raw))
                continue
            if sql[i + 2] == "'":
                raw, i = _read_single_quoted(sql, i + 2, escape_backslash=False)
                tokens.append(("USTRING", raw))
                continue
        if ch == "'":
            val, i = _read_single_quoted(sql, i, escape_backslash=False)
            tokens.append(("STRING", val))
            continue
        if ch == '"':
            val, i = _read_double_quoted(sql, i)
            tokens.append(("QIDENT", val))
            continue
        if _is_ident_start(ch):
            j = i + 1
            while j < n and _is_ident_cont(sql[j]):
                j += 1
            tokens.append(("IDENT", sql[i:j].translate(_ASCII_LOWER)))
            i = j
            continue
        if ch == "=" and i + 1 < n and sql[i + 1] == ">":
            tokens.append(("ARROW", "=>"))
            i += 2
            continue
        if ch == ":" and i + 1 < n and sql[i + 1] == "=":
            tokens.append(("ASSIGN", ":="))
            i += 2
            continue
        if ch == ":" and i + 1 < n and sql[i + 1] == ":":
            tokens.append(("CAST", "::"))
            i += 2
            continue
        if ch == "|" and i + 1 < n and sql[i + 1] == "|":
            tokens.append(("CONCAT", "||"))
            i += 2
            continue
        if ch == ".":
            tokens.append(("DOT", "."))
        elif ch == "(":
            tokens.append(("LPAREN", "("))
        elif ch == ")":
            tokens.append(("RPAREN", ")"))
        elif ch == ";":
            tokens.append(("SEMI", ";"))
        elif ch == ",":
            tokens.append(("COMMA", ","))
        elif ch == "=":
            tokens.append(("EQ", "="))
        else:
            tokens.append(("OTHER", ch))
        i += 1

    resolved: list[tuple[str, str]] = []
    idx, m = 0, len(tokens)
    while idx < m:
        kind, val = tokens[idx]
        if kind in ("UQIDENT", "USTRING"):
            esc = "\\"
            if (idx + 2 < m and tokens[idx + 1] == ("IDENT", "uescape")
                    and tokens[idx + 2][0] == "STRING"
                    and len(tokens[idx + 2][1]) == 1
                    and tokens[idx + 2][1] not in _INVALID_UESCAPE):
                esc = tokens[idx + 2][1]
                idx += 3
            else:
                idx += 1
            out_kind = "QIDENT" if kind == "UQIDENT" else "STRING"
            resolved.append((out_kind, _decode_unicode_escapes(val, esc)))
        else:
            resolved.append((kind, val))
            idx += 1
    return resolved


def _is_name(tok: tuple[str, str], expected: str) -> bool:
    return tok[0] in ("IDENT", "QIDENT") and tok[1] == expected


def _parse_qualified_name(
    stmt: list[tuple[str, str]], start: int
) -> tuple[str | None, str, int] | None:
    """Parse `[catalog.]schema.name` or `name` at `stmt[start]`.
    Returns `(schema_or_none, name, next_idx)` or `None`."""
    if start >= len(stmt) or stmt[start][0] not in ("IDENT", "QIDENT"):
        return None
    if (start + 4 < len(stmt)
            and stmt[start + 1] == ("DOT", ".")
            and stmt[start + 2][0] in ("IDENT", "QIDENT")
            and stmt[start + 3] == ("DOT", ".")
            and stmt[start + 4][0] in ("IDENT", "QIDENT")):
        return stmt[start + 2][1], stmt[start + 4][1], start + 5
    if (start + 2 < len(stmt)
            and stmt[start + 1] == ("DOT", ".")
            and stmt[start + 2][0] in ("IDENT", "QIDENT")):
        return stmt[start][1], stmt[start + 2][1], start + 3
    return None, stmt[start][1], start + 1


def _search_path_includes_spine(raw: str) -> bool:
    """Whether a PostgreSQL `search_path` string value (parsed per
    `SplitIdentifierString`) names schema `spine`."""
    i, n = 0, len(raw)
    while i < n:
        while i < n and raw[i] in " \t\n\r\f\v":
            i += 1
        if i >= n:
            break
        if raw[i] == '"':
            val, i = _read_double_quoted(raw, i)
            if val == "spine":
                return True
            while i < n and raw[i] != ",":
                i += 1
            if i < n and raw[i] == ",":
                i += 1
        else:
            j = i
            while j < n and raw[j] != ",":
                j += 1
            if raw[i:j].strip().translate(_ASCII_LOWER) == "spine":
                return True
            i = j + 1
    return False


def _split_statements(
    tokens: list[tuple[str, str]]
) -> list[list[tuple[str, str]]]:
    stmts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    for tok in tokens:
        if tok == ("SEMI", ";"):
            if cur:
                stmts.append(cur)
                cur = []
        else:
            cur.append(tok)
    if cur:
        stmts.append(cur)
    return stmts


def _split_top_level(
    tokens: list[tuple[str, str]], sep: tuple[str, str]
) -> list[list[tuple[str, str]]]:
    parts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    depth = 0
    for tok in tokens:
        if tok == ("LPAREN", "("):
            depth += 1
            cur.append(tok)
        elif tok == ("RPAREN", ")"):
            depth = max(0, depth - 1)
            cur.append(tok)
        elif depth == 0 and tok == sep:
            parts.append(cur)
            cur = []
        else:
            cur.append(tok)
    parts.append(cur)
    return parts


def _strip_outer_parens(
    expr: list[tuple[str, str]]
) -> list[tuple[str, str]]:
    while (len(expr) >= 2 and expr[0] == ("LPAREN", "(")
           and expr[-1] == ("RPAREN", ")")):
        depth = 0
        wraps_all = True
        for k, tok in enumerate(expr):
            if tok == ("LPAREN", "("):
                depth += 1
            elif tok == ("RPAREN", ")"):
                depth -= 1
                if depth == 0 and k < len(expr) - 1:
                    wraps_all = False
                    break
        if wraps_all and depth == 0:
            expr = expr[1:-1]
        else:
            break
    return expr


_MULTIWORD_TYPES = frozenset({
    (("IDENT", "character"), ("IDENT", "varying")),
    (("IDENT", "char"), ("IDENT", "varying")),
    (("IDENT", "national"), ("IDENT", "character")),
    (("IDENT", "national"), ("IDENT", "char")),
    (("IDENT", "national"), ("IDENT", "character"), ("IDENT", "varying")),
    (("IDENT", "national"), ("IDENT", "char"), ("IDENT", "varying")),
    (("IDENT", "nchar"), ("IDENT", "varying")),
})
_NON_TYPE_KEYWORDS = frozenset({
    "not", "and", "or", "is", "case", "when", "then", "else",
    "in", "like", "ilike", "collate",
})
_TOP_LEVEL_BINOPS = frozenset({
    ("CONCAT", "||"),
    ("IDENT", "and"),
    ("IDENT", "or"),
    ("IDENT", "is"),
    ("EQ", "="),
    ("OTHER", "<"),
    ("OTHER", ">"),
    ("OTHER", "!"),
})
_CONDITIONAL_QUERY_KEYWORDS = frozenset({
    ("IDENT", "where"),
    ("IDENT", "limit"),
    ("IDENT", "offset"),
    ("IDENT", "fetch"),
    ("IDENT", "case"),
    ("IDENT", "when"),
    ("IDENT", "from"),
    ("IDENT", "having"),
    ("IDENT", "filter"),
    ("IDENT", "and"),
    ("IDENT", "or"),
    ("IDENT", "coalesce"),
    ("IDENT", "nullif"),
    ("IDENT", "exists"),
    ("IDENT", "union"),
    ("IDENT", "intersect"),
    ("IDENT", "except"),
    ("IDENT", "with"),
})
_SQL_NULL = object()
_PG_BOOL_TRUE = frozenset({
    "t", "tr", "tru", "true", "y", "ye", "yes", "on", "1",
})
_PG_BOOL_FALSE = frozenset({
    "f", "fa", "fal", "fals", "false", "n", "no", "of", "off", "0",
})


def _is_type_prefix(tokens: list[tuple[str, str]]) -> bool:
    """Whether `tokens` is a PostgreSQL typed-literal type prefix such as
    `text`, `varchar(500)`, `character varying(500)`, `pg_catalog.text`, or
    `postgres.pg_catalog.varchar(500)`."""
    if not tokens:
        return False
    base = tokens
    if base[-1] == ("RPAREN", ")"):
        depth = 0
        open_idx = None
        for k in range(len(base) - 1, -1, -1):
            if base[k] == ("RPAREN", ")"):
                depth += 1
            elif base[k] == ("LPAREN", "("):
                depth -= 1
                if depth == 0:
                    open_idx = k
                    break
        if open_idx is None or open_idx == 0:
            return False
        base = base[:open_idx]
    if tuple(base) in _MULTIWORD_TYPES:
        return True
    if len(base) == 1:
        kind, val = base[0]
        return kind == "QIDENT" or (kind == "IDENT" and val not in _NON_TYPE_KEYWORDS)
    if (len(base) == 3 and base[0][0] in ("IDENT", "QIDENT")
            and base[1] == ("DOT", ".") and base[2][0] in ("IDENT", "QIDENT")):
        return True
    if (len(base) == 5 and base[0][0] in ("IDENT", "QIDENT")
            and base[1] == ("DOT", ".") and base[2][0] in ("IDENT", "QIDENT")
            and base[3] == ("DOT", ".") and base[4][0] in ("IDENT", "QIDENT")):
        return True
    return False


def _unwrap_cast(expr: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Strip outer parentheses, `::type` casts, `COLLATE` clauses,
    `CAST(x AS type)`, and typed-literal prefixes (`text 'val'`,
    `character varying(500) 'val'`, `[catalog.]pg_catalog.varchar(50) 'val'`)."""
    while True:
        expr = _strip_outer_parens(expr)
        if not expr:
            return expr
        if (len(expr) >= 5 and expr[0] == ("IDENT", "cast")
                and expr[1] == ("LPAREN", "(")
                and expr[-1] == ("RPAREN", ")")):
            inner = expr[2:-1]
            depth = 0
            as_idx = None
            for k, tok in enumerate(inner):
                if tok == ("LPAREN", "("):
                    depth += 1
                elif tok == ("RPAREN", ")"):
                    depth = max(0, depth - 1)
                elif depth == 0 and tok == ("IDENT", "as"):
                    as_idx = k
                    break
            if as_idx is not None:
                expr = inner[:as_idx]
                continue
        depth = 0
        strip_idx = None
        has_top_binop = False
        for k, tok in enumerate(expr):
            if tok == ("LPAREN", "("):
                depth += 1
            elif tok == ("RPAREN", ")"):
                depth = max(0, depth - 1)
            elif depth == 0 and tok in _TOP_LEVEL_BINOPS:
                has_top_binop = True
                break
            elif (depth == 0 and strip_idx is None
                  and tok in (("CAST", "::"), ("IDENT", "collate"))):
                strip_idx = k
        if strip_idx is not None and not has_top_binop:
            expr = expr[:strip_idx]
            continue
        if (len(expr) >= 2 and expr[-1][0] == "STRING"
                and _is_type_prefix(expr[:-1])):
            return [expr[-1]]
        return expr


def _eval_pg_format(fmt: str, args: list[object]) -> str | None:
    """Evaluate a static PostgreSQL `format(fmt, ...)` string supporting
    `%[position][flags][width]type` (`s`, `I`, `L`, `%%`, positional `n$`,
    `-` flag, integer width, indirect `*` / `*m$` width, and SQL `NULL`)."""
    out: list[str] = []
    i, n = 0, len(fmt)
    next_arg = 0
    while i < n:
        if fmt[i] != "%":
            out.append(fmt[i])
            i += 1
            continue
        if i + 1 < n and fmt[i + 1] == "%":
            out.append("%")
            i += 2
            continue
        j = i + 1
        arg_pos: int | None = None
        pos_start = j
        while j < n and "0" <= fmt[j] <= "9":
            j += 1
        if j > pos_start and j < n and fmt[j] == "$":
            arg_pos = int(fmt[pos_start:j]) - 1
            j += 1
        else:
            j = pos_start

        left_align = False
        while j < n and fmt[j] == "-":
            left_align = True
            j += 1

        width = 0
        if j < n and fmt[j] == "*":
            j += 1
            wpos_start = j
            while j < n and "0" <= fmt[j] <= "9":
                j += 1
            if j > wpos_start and j < n and fmt[j] == "$":
                w_idx = int(fmt[wpos_start:j]) - 1
                j += 1
            else:
                j = wpos_start
                w_idx = next_arg
                next_arg += 1
            if not (0 <= w_idx < len(args)):
                return None
            raw_w = args[w_idx]
            if raw_w is _SQL_NULL:
                width = 0
            else:
                try:
                    w_val = int(str(raw_w).strip())
                except ValueError:
                    return None
                if w_val < 0:
                    left_align = True
                    w_val = -w_val
                width = w_val
        else:
            w_start = j
            while j < n and "0" <= fmt[j] <= "9":
                j += 1
            if j > w_start:
                width = int(fmt[w_start:j])

        if arg_pos is not None:
            arg_idx = arg_pos
        else:
            arg_idx = next_arg
            next_arg += 1

        if j >= n or not (0 <= arg_idx < len(args)):
            return None
        spec = fmt[j]
        val = args[arg_idx]
        if val is _SQL_NULL:
            if spec == "s":
                rendered = ""
            elif spec == "L":
                rendered = "NULL"
            else:
                return None
        else:
            sval = str(val)
            if spec == "s":
                rendered = sval
            elif spec == "I":
                rendered = '"' + sval.replace('"', '""') + '"'
            elif spec == "L":
                rendered = "'" + sval.replace("'", "''") + "'"
            else:
                return None
        if width > len(rendered):
            pad = " " * min(width - len(rendered), 10000)
            rendered = (rendered + pad) if left_align else (pad + rendered)
        out.append(rendered)
        i = j + 1
    return "".join(out)


def _split_top_level_brackets(
    tokens: list[tuple[str, str]], sep: tuple[str, str]
) -> list[list[tuple[str, str]]]:
    parts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    pdepth = 0
    bdepth = 0
    for tok in tokens:
        if tok == ("LPAREN", "("):
            pdepth += 1
            cur.append(tok)
        elif tok == ("RPAREN", ")"):
            pdepth = max(0, pdepth - 1)
            cur.append(tok)
        elif tok == ("OTHER", "["):
            bdepth += 1
            cur.append(tok)
        elif tok == ("OTHER", "]"):
            bdepth = max(0, bdepth - 1)
            cur.append(tok)
        elif pdepth == 0 and bdepth == 0 and tok == sep:
            parts.append(cur)
            cur = []
        else:
            cur.append(tok)
    parts.append(cur)
    return parts


def _eval_int_literal(
    expr: list[tuple[str, str]], env: dict[str, str] | None = None
) -> int | None:
    """Evaluate a static PostgreSQL integer literal including unary `+`/`-`,
    hex (`0x1`), binary (`0b1`), octal (`0o7`), and `_` digit separators."""
    unwrapped = _unwrap_cast(expr)
    if not unwrapped:
        return None
    sign = 1
    idx = 0
    while idx < len(unwrapped) and unwrapped[idx] in (("OTHER", "+"), ("OTHER", "-")):
        if unwrapped[idx][1] == "-":
            sign = -sign
        idx += 1
    rem = unwrapped[idx:]
    if not rem:
        return None
    if len(rem) == 2 and rem[0] == ("OTHER", "0") and rem[1][0] == "IDENT":
        body = rem[1][1]
        if len(body) >= 2 and body[0] in ("x", "b", "o"):
            base = {"x": 16, "b": 2, "o": 8}[body[0]]
            digits = body[1:].replace("_", "")
            if digits:
                try:
                    return sign * int(digits, base)
                except ValueError:
                    return None
    pieces: list[str] = []
    for tok in rem:
        if tok[0] == "OTHER" and len(tok[1]) == 1 and "0" <= tok[1] <= "9":
            pieces.append(tok[1])
        elif (tok[0] == "IDENT" and tok[1].startswith("_")
              and all(c == "_" or "0" <= c <= "9" for c in tok[1])):
            pieces.append(tok[1].replace("_", ""))
        else:
            return None
    digits = "".join(pieces)
    if not digits:
        return None
    return sign * int(digits, 10)


def _eval_format_arg(
    expr: list[tuple[str, str]],
    env: dict[str, str] | None = None,
    *,
    allow_unqualified_builtins: bool = True,
) -> object | None:
    """Evaluate a static `format()` / `concat()` argument (string, SQL `NULL`,
    integer, or boolean). Returns `_SQL_NULL` for SQL `NULL`, `None` if
    unresolvable."""
    unwrapped = _unwrap_cast(expr)
    if not unwrapped:
        return None
    if unwrapped == [("IDENT", "null")]:
        return _SQL_NULL
    s = _eval_string_expr(
        expr, env=env, allow_unqualified_builtins=allow_unqualified_builtins
    )
    if s is not None:
        return s
    if len(unwrapped) == 1 and unwrapped[0][0] == "IDENT":
        if unwrapped[0][1] == "true":
            return "t"
        if unwrapped[0][1] == "false":
            return "f"
    iv = _eval_int_literal(unwrapped, env=env)
    if iv is not None:
        return str(iv)
    return None


def _parse_pg_array_literal(raw: str) -> list[object] | None:
    raw = raw.strip()
    if len(raw) < 2 or raw[0] != "{" or raw[-1] != "}":
        return None
    inner = raw[1:-1]
    if not inner:
        return []
    out: list[object] = []
    i, n = 0, len(inner)
    while i < n:
        while i < n and inner[i] in " \t\n\r":
            i += 1
        if i >= n:
            break
        if inner[i] == '"':
            i += 1
            chars: list[str] = []
            while i < n and inner[i] != '"':
                if inner[i] == "\\" and i + 1 < n:
                    chars.append(inner[i + 1])
                    i += 2
                else:
                    chars.append(inner[i])
                    i += 1
            if i < n and inner[i] == '"':
                i += 1
            out.append("".join(chars))
            while i < n and inner[i] != ",":
                i += 1
            if i < n and inner[i] == ",":
                i += 1
        else:
            j = i
            while j < n and inner[j] != ",":
                j += 1
            piece = inner[i:j].strip()
            out.append(_SQL_NULL if piece.translate(_ASCII_LOWER) == "null" else piece)
            i = j + 1
    return out


def _expand_variadic_args(
    raw_args: list[list[tuple[str, str]]],
    env: dict[str, str] | None = None,
    *,
    allow_unqualified_builtins: bool = True,
) -> list[object] | None:
    vals: list[object] = []
    for a in raw_args:
        if not a:
            return None
        if a[0] == ("IDENT", "variadic") and len(a) >= 2:
            rest = _unwrap_cast(a[1:])
            if (len(rest) >= 3 and rest[0] == ("IDENT", "array")
                    and rest[1] == ("OTHER", "[") and rest[-1] == ("OTHER", "]")):
                elems = _split_top_level_brackets(rest[2:-1], ("COMMA", ","))
                for el in elems:
                    if not el:
                        continue
                    v = _eval_format_arg(
                        el, env=env,
                        allow_unqualified_builtins=allow_unqualified_builtins,
                    )
                    if v is None:
                        return None
                    vals.append(v)
                continue
            arr_s = _eval_string_expr(
                rest, env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            if arr_s is not None:
                parsed_arr = _parse_pg_array_literal(arr_s)
                if parsed_arr is not None:
                    vals.extend(parsed_arr)
                    continue
            return None
        v = _eval_format_arg(
            a, env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        if v is None:
            return None
        vals.append(v)
    return vals


def _eval_string_expr(
    expr: list[tuple[str, str]],
    env: dict[str, str] | None = None,
    *,
    allow_unqualified_builtins: bool = True,
) -> str | None:
    """Evaluate a static PostgreSQL string expression (literals, `DECLARE`
    variables, casts, `COLLATE`, parentheses, scalar subqueries `(SELECT ...)`,
    `||` concatenation, `[[catalog.]pg_catalog.]format(...)`, `concat(...)`,
    `concat_ws(...)`, `replace(...)`, `coalesce(...)`, `lower`/`upper`/`chr`/
    `quote_ident`/`quote_literal`)."""
    if not expr:
        return None
    parts = _split_top_level(expr, ("CONCAT", "||"))
    if len(parts) > 1:
        evaluated: list[str] = []
        for p in parts:
            v = _eval_string_expr(
                p, env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            if v is None:
                return None
            evaluated.append(v)
        return "".join(evaluated)
    unwrapped = _unwrap_cast(expr)
    if not unwrapped:
        return None
    if len(unwrapped) == 1:
        if unwrapped[0][0] == "STRING":
            return unwrapped[0][1]
        if env and unwrapped[0][0] in ("IDENT", "QIDENT") and unwrapped[0][1] in env:
            return env[unwrapped[0][1]]
    if len(_split_top_level(unwrapped, ("CONCAT", "||"))) > 1:
        return _eval_string_expr(
            unwrapped, env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
    # Scalar subquery: (SELECT <expr> [AS alias] [FROM ...]) or (VALUES (<expr>))
    if unwrapped[0] == ("IDENT", "select") and len(unwrapped) >= 2:
        depth = 0
        stop_idx = len(unwrapped)
        for k in range(1, len(unwrapped)):
            if unwrapped[k] == ("LPAREN", "("):
                depth += 1
            elif unwrapped[k] == ("RPAREN", ")"):
                depth = max(0, depth - 1)
            elif depth == 0 and (
                unwrapped[k] == ("COMMA", ",")
                or unwrapped[k] in (
                    ("IDENT", "from"), ("IDENT", "where"), ("IDENT", "group"),
                    ("IDENT", "having"), ("IDENT", "order"), ("IDENT", "limit"),
                    ("IDENT", "offset"), ("IDENT", "fetch"), ("IDENT", "as"),
                    ("IDENT", "union"), ("IDENT", "intersect"), ("IDENT", "except"),
                )
            ):
                stop_idx = k
                break
        return _eval_string_expr(
            unwrapped[1:stop_idx], env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
    if (unwrapped[0] == ("IDENT", "values") and len(unwrapped) >= 4
            and unwrapped[1] == ("LPAREN", "(") and unwrapped[-1] == ("RPAREN", ")")):
        return _eval_string_expr(
            unwrapped[2:-1], env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
    # Static [[catalog.]pg_catalog.]<func>(...)
    parsed = _parse_qualified_name(unwrapped, 0)
    if (parsed is not None
            and parsed[0] in (None, "pg_catalog")
            and parsed[2] + 1 < len(unwrapped)
            and unwrapped[parsed[2]] == ("LPAREN", "(")
            and unwrapped[-1] == ("RPAREN", ")")):
        fn_name = parsed[1]
        raw_args = _split_top_level_brackets(
            unwrapped[parsed[2] + 1:-1], ("COMMA", ","))
        if fn_name == "coalesce" and raw_args:
            for a in raw_args:
                if _unwrap_cast(a) == [("IDENT", "null")]:
                    continue
                return _eval_string_expr(
                    a, env=env,
                    allow_unqualified_builtins=allow_unqualified_builtins,
                )
            return None
        if not allow_unqualified_builtins and parsed[0] is None:
            return None
        if fn_name == "format" and raw_args:
            fmt_str = _eval_string_expr(
                raw_args[0], env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            if fmt_str is None:
                return None
            vals = _expand_variadic_args(
                raw_args[1:], env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            if vals is None:
                return None
            return _eval_pg_format(fmt_str, vals)
        if fn_name == "concat":
            vals = _expand_variadic_args(
                raw_args, env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            if vals is None:
                return None
            return "".join("" if v is _SQL_NULL else str(v) for v in vals)
        if fn_name == "concat_ws" and raw_args:
            sep = _eval_string_expr(
                raw_args[0], env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            if sep is None:
                return None
            vals = _expand_variadic_args(
                raw_args[1:], env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            if vals is None:
                return None
            return sep.join(str(v) for v in vals if v is not _SQL_NULL)
        if fn_name == "replace" and len(raw_args) == 3:
            s0 = _eval_string_expr(
                raw_args[0], env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            s1 = _eval_string_expr(
                raw_args[1], env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            s2 = _eval_string_expr(
                raw_args[2], env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            if s0 is not None and s1 is not None and s2 is not None:
                return s0.replace(s1, s2)
        if fn_name in ("lower", "upper", "btrim", "quote_ident", "quote_literal") and len(raw_args) == 1:
            s0 = _eval_string_expr(
                raw_args[0], env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            if s0 is None:
                return None
            if fn_name == "lower":
                return s0.lower()
            if fn_name == "upper":
                return s0.upper()
            if fn_name == "btrim":
                return s0.strip()
            if fn_name == "quote_ident":
                return '"' + s0.replace('"', '""') + '"'
            return "'" + s0.replace("'", "''") + "'"
        if fn_name == "chr" and len(raw_args) == 1:
            code = _eval_int_literal(raw_args[0], env=env)
            if code is not None and 0 < code <= 0x10FFFF:
                return chr(code)
    return None


def _eval_bool_expr_opt(
    expr: list[tuple[str, str]],
    env: dict[str, str] | None = None,
    *,
    allow_unqualified_builtins: bool = True,
) -> bool | None:
    """Evaluate a static PostgreSQL boolean expression, supporting `AND`/`OR`,
    `NOT`, `IS [NOT] NULL`, `IS [NOT] TRUE|FALSE`, simple comparisons (`=`,
    `!=`, `<>`, `<`, `>`, `<=`, `>=`), `COALESCE(...)`, casts,
    `[catalog.][pg_catalog.]bool(...)`, integer casts (`0`/`+1`/`0x1`), and
    all PostgreSQL `parse_bool_with_len` prefixes."""
    expr = _strip_outer_parens(expr)
    if not expr:
        return None
    or_parts = _split_top_level(expr, ("IDENT", "or"))
    if len(or_parts) > 1:
        vals = [
            _eval_bool_expr_opt(
                p, env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            for p in or_parts
        ]
        return None if any(v is None for v in vals) else any(vals)
    and_parts = _split_top_level(expr, ("IDENT", "and"))
    if len(and_parts) > 1:
        vals = [
            _eval_bool_expr_opt(
                p, env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            for p in and_parts
        ]
        return None if any(v is None for v in vals) else all(vals)
    # Trailing top-level IS [NOT] NULL
    if (len(expr) >= 4 and expr[-3] == ("IDENT", "is")
            and expr[-2] == ("IDENT", "not") and expr[-1] == ("IDENT", "null")):
        lhs = expr[:-3]
        if _unwrap_cast(lhs) == [("IDENT", "null")]:
            return False
        if (_eval_int_literal(lhs, env=env) is not None
                or _eval_string_expr(
                    lhs, env=env,
                    allow_unqualified_builtins=allow_unqualified_builtins,
                ) is not None
                or _eval_bool_expr_opt(
                    lhs, env=env,
                    allow_unqualified_builtins=allow_unqualified_builtins,
                ) is not None):
            return True
    if (len(expr) >= 3 and expr[-2] == ("IDENT", "is")
            and expr[-1] == ("IDENT", "null")):
        lhs = expr[:-2]
        if _unwrap_cast(lhs) == [("IDENT", "null")]:
            return True
        if (_eval_int_literal(lhs, env=env) is not None
                or _eval_string_expr(
                    lhs, env=env,
                    allow_unqualified_builtins=allow_unqualified_builtins,
                ) is not None
                or _eval_bool_expr_opt(
                    lhs, env=env,
                    allow_unqualified_builtins=allow_unqualified_builtins,
                ) is not None):
            return False
    # Trailing top-level IS [NOT] TRUE|FALSE
    if (len(expr) >= 4 and expr[-3] == ("IDENT", "is")
            and expr[-2] == ("IDENT", "not")
            and expr[-1] in (("IDENT", "true"), ("IDENT", "false"))):
        inner = _eval_bool_expr_opt(
            expr[:-3], env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        if inner is not None:
            target = expr[-1][1] == "true"
            return inner is not target
    if (len(expr) >= 3 and expr[-2] == ("IDENT", "is")
            and expr[-1] in (("IDENT", "true"), ("IDENT", "false"))):
        inner = _eval_bool_expr_opt(
            expr[:-2], env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        if inner is not None:
            target = expr[-1][1] == "true"
            return inner is target
    if expr[0] == ("IDENT", "not") and len(expr) >= 2:
        inner = _eval_bool_expr_opt(
            expr[1:], env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        return None if inner is None else not inner
    # Top-level static comparison (=, !=, <>, <=, >=, <, >)
    depth = 0
    cmp_pos: tuple[int, int, str] | None = None
    for k in range(len(expr)):
        if expr[k] == ("LPAREN", "("):
            depth += 1
        elif expr[k] == ("RPAREN", ")"):
            depth = max(0, depth - 1)
        elif depth == 0:
            if (k + 1 < len(expr) and expr[k] == ("OTHER", "<")
                    and expr[k + 1] == ("OTHER", ">")):
                cmp_pos = (k, k + 2, "!=")
                break
            if (k + 1 < len(expr) and expr[k] == ("OTHER", "!")
                    and expr[k + 1] == ("EQ", "=")):
                cmp_pos = (k, k + 2, "!=")
                break
            if (k + 1 < len(expr) and expr[k] == ("OTHER", "<")
                    and expr[k + 1] == ("EQ", "=")):
                cmp_pos = (k, k + 2, "<=")
                break
            if (k + 1 < len(expr) and expr[k] == ("OTHER", ">")
                    and expr[k + 1] == ("EQ", "=")):
                cmp_pos = (k, k + 2, ">=")
                break
            if expr[k] == ("EQ", "="):
                cmp_pos = (k, k + 1, "=")
                break
            if expr[k] == ("OTHER", "<"):
                cmp_pos = (k, k + 1, "<")
                break
            if expr[k] == ("OTHER", ">"):
                cmp_pos = (k, k + 1, ">")
                break
    if cmp_pos is not None:
        c_start, c_end, op = cmp_pos
        lhs_toks, rhs_toks = expr[:c_start], expr[c_end:]
        li, ri = _eval_int_literal(lhs_toks, env=env), _eval_int_literal(rhs_toks, env=env)
        if li is not None and ri is not None:
            return {
                "=": li == ri, "!=": li != ri,
                "<": li < ri, ">": li > ri, "<=": li <= ri, ">=": li >= ri,
            }[op]
        ls = _eval_string_expr(
            lhs_toks, env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        rs = _eval_string_expr(
            rhs_toks, env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        if ls is not None and rs is not None:
            return {
                "=": ls == rs, "!=": ls != rs,
                "<": ls < rs, ">": ls > rs, "<=": ls <= rs, ">=": ls >= rs,
            }[op]
        lb = _eval_bool_expr_opt(
            lhs_toks, env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        rb = _eval_bool_expr_opt(
            rhs_toks, env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        if lb is not None and rb is not None and op in ("=", "!="):
            return (lb == rb) if op == "=" else (lb != rb)
        return None
    unwrapped = _unwrap_cast(expr)
    if not unwrapped:
        return None
    if unwrapped != expr:
        return _eval_bool_expr_opt(
            unwrapped, env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
    parsed = _parse_qualified_name(unwrapped, 0)
    if (parsed is not None
            and parsed[0] in (None, "pg_catalog")
            and parsed[2] + 1 < len(unwrapped)
            and unwrapped[parsed[2]] == ("LPAREN", "(")
            and unwrapped[-1] == ("RPAREN", ")")):
        if parsed[1] == "coalesce":
            raw_args = _split_top_level(unwrapped[parsed[2] + 1:-1], ("COMMA", ","))
            for a in raw_args:
                if _unwrap_cast(a) == [("IDENT", "null")]:
                    continue
                return _eval_bool_expr_opt(
                    a, env=env,
                    allow_unqualified_builtins=allow_unqualified_builtins,
                )
            return None
        if (parsed[1] in ("bool", "boolean")
                and (allow_unqualified_builtins or parsed[0] == "pg_catalog")):
            return _eval_bool_expr_opt(
                unwrapped[parsed[2] + 1:-1], env=env,
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
    if len(unwrapped) == 1 and unwrapped[0][0] == "IDENT":
        if unwrapped[0][1] == "true":
            return True
        if unwrapped[0][1] == "false":
            return False
    s = _eval_string_expr(
        unwrapped, env=env,
        allow_unqualified_builtins=allow_unqualified_builtins,
    )
    if s is not None:
        norm = s.strip().translate(_ASCII_LOWER)
        if norm in _PG_BOOL_TRUE:
            return True
        if norm in _PG_BOOL_FALSE:
            return False
    iv = _eval_int_literal(unwrapped, env=env)
    if iv is not None:
        return iv != 0
    return None


def _eval_bool_expr(
    expr: list[tuple[str, str]],
    env: dict[str, str] | None = None,
    *,
    allow_unqualified_builtins: bool = True,
) -> bool:
    val = _eval_bool_expr_opt(
        expr, env=env, allow_unqualified_builtins=allow_unqualified_builtins
    )
    return bool(val) if val is not None else False


def _search_path_ordered_schemas(raw: str) -> list[str]:
    """Return all schema names in order from a PostgreSQL `search_path`
    string."""
    ordered: list[str] = []
    i, n = 0, len(raw)
    while i < n:
        while i < n and raw[i] in " \t\n\r\f\v":
            i += 1
        if i >= n:
            break
        if raw[i] == '"':
            val, i = _read_double_quoted(raw, i)
            if val:
                ordered.append(val)
            while i < n and raw[i] != ",":
                i += 1
            if i < n and raw[i] == ",":
                i += 1
        else:
            j = i
            while j < n and raw[j] != ",":
                j += 1
            part = raw[i:j].strip().translate(_ASCII_LOWER)
            if part:
                ordered.append(part)
            i = j + 1
    return ordered


def _search_path_shadows_pg_catalog(ordered: list[str]) -> bool:
    """Whether an ordered `search_path` list places any schema before
    `pg_catalog` or explicitly names `pg_temp` without `pg_catalog` preceding
    it."""
    saw_pg_catalog = False
    for idx, sch in enumerate(ordered):
        if sch == "pg_catalog":
            if idx > 0:
                return True
            saw_pg_catalog = True
        elif sch == "pg_temp" or sch.startswith("pg_temp_"):
            if not saw_pg_catalog:
                return True
    return False


def _search_path_all_schemas(raw: str) -> set[str]:
    """Return all concrete non-`$user`, non-`spine` schema names from a
    PostgreSQL `search_path` string."""
    return {
        s for s in _search_path_ordered_schemas(raw)
        if s not in ("$user", "spine")
    }


def _extract_set_config_calls(
    stmt: list[tuple[str, str]],
    env: dict[str, str] | None = None,
    *,
    allow_unqualified_builtins: bool = True,
) -> list[tuple[bool, bool, bool, set[str], bool]]:
    """Find all `[pg_catalog.]set_config(...)` calls anywhere inside `stmt`
    whose setting name evaluates to `'search_path'` (or is dynamic with a
    dynamic/spine value), supporting casts, variables, and positional/named
    (`=>`, `:=`) arguments. Returns
    `(has_spine, is_local, can_clear_query, schemas, shadows_pg_catalog)`
    tuples in source order. Fails closed when `is_local` cannot be evaluated:
    clearing defaults to `is_local=True` (never wipes `session_spine`);
    setting `spine` defaults to `is_local=False`."""
    calls: list[tuple[bool, bool, bool, set[str], bool]] = []
    n = len(stmt)
    unconditional_head = bool(
        stmt and stmt[0] in (
            ("IDENT", "select"), ("IDENT", "perform"),
            ("IDENT", "values"), ("LPAREN", "("),
        )
    )
    for idx in range(n - 2):
        if not (_is_name(stmt[idx], "set_config")
                and stmt[idx + 1] == ("LPAREN", "(")):
            continue
        if idx > 0 and stmt[idx - 1] == ("DOT", "."):
            if not (idx >= 2 and _is_name(stmt[idx - 2], "pg_catalog")):
                continue
        depth = 1
        end = idx + 2
        while end < n and depth > 0:
            if stmt[end] == ("LPAREN", "("):
                depth += 1
            elif stmt[end] == ("RPAREN", ")"):
                depth -= 1
            end += 1
        if depth != 0:
            continue
        raw_args = _split_top_level(stmt[idx + 2:end - 1], ("COMMA", ","))
        by_name: dict[str, list[tuple[str, str]]] = {}
        pos_names = ("setting_name", "new_value", "is_local")
        pos = 0
        for arg in raw_args:
            if (len(arg) >= 3 and arg[0][0] in ("IDENT", "QIDENT")
                    and arg[1] in (("ARROW", "=>"), ("ASSIGN", ":="))):
                by_name[arg[0][1]] = arg[2:]
            elif pos < len(pos_names):
                by_name[pos_names[pos]] = arg
                pos += 1
        setting = _eval_string_expr(
            by_name.get("setting_name", []), env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        if setting is not None and setting.translate(_ASCII_LOWER) != "search_path":
            continue
        new_val = _eval_string_expr(
            by_name.get("new_value", []), env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        is_local_opt = _eval_bool_expr_opt(
            by_name.get("is_local", []), env=env,
            allow_unqualified_builtins=allow_unqualified_builtins,
        )
        if setting is None:
            if new_val is not None:
                ordered = _search_path_ordered_schemas(new_val)
                has_spine = _search_path_includes_spine(new_val)
                shadows = _search_path_shadows_pg_catalog(ordered)
                if not has_spine and not shadows:
                    continue
                is_local = False if is_local_opt is None else is_local_opt
                calls.append((has_spine, is_local, False, set(), shadows))
                continue
            is_local = False if is_local_opt is None else is_local_opt
            calls.append((True, is_local, False, set(), True))
            continue
        if new_val is None:
            is_local = False if is_local_opt is None else is_local_opt
            calls.append((True, is_local, False, set(), True))
            continue
        ordered = _search_path_ordered_schemas(new_val)
        has_spine = _search_path_includes_spine(new_val)
        schemas = {s for s in ordered if s not in ("$user", "spine")}
        shadows = _search_path_shadows_pg_catalog(ordered)
        if is_local_opt is None:
            is_local = not has_spine
        else:
            is_local = is_local_opt
        outside = stmt[:idx] + stmt[end:]
        can_clear_query = unconditional_head and not any(
            tok in _CONDITIONAL_QUERY_KEYWORDS for tok in outside
        )
        calls.append((has_spine, is_local, can_clear_query, schemas, shadows))
    return calls


def _extract_do_body(stmt: list[tuple[str, str]]) -> str | None:
    """Extract the code string from `DO [LANGUAGE lang] <code>` or
    `DO <code> [LANGUAGE lang]` when the language is PL/pgSQL (or omitted)."""
    idx = 1
    n = len(stmt)
    lang: str | None = None
    code: str | None = None
    while idx < n:
        if stmt[idx] == ("IDENT", "language") and idx + 1 < n:
            if stmt[idx + 1][0] in ("IDENT", "QIDENT", "STRING"):
                lang = stmt[idx + 1][1].translate(_ASCII_LOWER)
                idx += 2
                continue
            return None
        if stmt[idx][0] == "STRING" and code is None:
            code = stmt[idx][1]
            idx += 1
            continue
        return None
    if code is None or (lang is not None and lang != "plpgsql"):
        return None
    return code


def _strip_plpgsql_prefixes(
    stmt: list[tuple[str, str]]
) -> tuple[list[tuple[str, list[tuple[str, str]]]], list[tuple[str, str]], int, bool]:
    """Strip PL/pgSQL control-flow header prefixes (`<<label>>`, `DECLARE`,
    `BEGIN`, `IF ... THEN`, `ELSIF ... THEN`, `ELSE`, `EXCEPTION WHEN ... THEN`,
    `WHEN ... THEN`, `LOOP`, `FOR ... LOOP`, `WHILE ... LOOP`, `FOREACH ...
    LOOP`) that precede a statement inside a `DO` block without a semicolon.
    Returns `(stripped_headers_with_kind, remaining_stmt, opened_cond,
    saw_begin)`."""
    headers: list[tuple[str, list[tuple[str, str]]]] = []
    opened_cond = 0
    saw_begin = False
    while stmt:
        # Block label: <<ident>>
        if (len(stmt) >= 5
                and stmt[0] == ("OTHER", "<") and stmt[1] == ("OTHER", "<")
                and stmt[2][0] in ("IDENT", "QIDENT")
                and stmt[3] == ("OTHER", ">") and stmt[4] == ("OTHER", ">")):
            stmt = stmt[5:]
            continue
        first = stmt[0]
        if first == ("IDENT", "begin"):
            saw_begin = True
            stmt = stmt[1:]
            continue
        if first == ("IDENT", "else"):
            stmt = stmt[1:]
            continue
        if first == ("IDENT", "loop"):
            opened_cond += 1
            stmt = stmt[1:]
            continue
        if (first == ("IDENT", "declare") and len(stmt) >= 2
                and stmt[1] == ("IDENT", "begin")):
            stmt = stmt[1:]
            continue
        if first in (("IDENT", "if"), ("IDENT", "elsif"), ("IDENT", "elseif"),
                     ("IDENT", "when"), ("IDENT", "exception"),
                     ("IDENT", "case")):
            depth = 0
            case_depth = 0
            then_idx = None
            for k in range(1, len(stmt)):
                if stmt[k] == ("LPAREN", "("):
                    depth += 1
                elif stmt[k] == ("RPAREN", ")"):
                    depth = max(0, depth - 1)
                elif depth == 0 and stmt[k] == ("IDENT", "case"):
                    case_depth += 1
                elif depth == 0 and stmt[k] == ("IDENT", "end") and case_depth > 0:
                    case_depth -= 1
                elif depth == 0 and case_depth == 0 and stmt[k] == ("IDENT", "then"):
                    then_idx = k
                    break
            if then_idx is not None:
                if first in (("IDENT", "if"), ("IDENT", "case")):
                    opened_cond += 1
                if first != ("IDENT", "exception"):
                    headers.append((first[1], stmt[1:then_idx]))
                stmt = stmt[then_idx + 1:]
                continue
        if first in (("IDENT", "while"), ("IDENT", "for"),
                     ("IDENT", "foreach")):
            depth = 0
            loop_idx = None
            for k in range(1, len(stmt)):
                if stmt[k] == ("LPAREN", "("):
                    depth += 1
                elif stmt[k] == ("RPAREN", ")"):
                    depth = max(0, depth - 1)
                elif depth == 0 and stmt[k] == ("IDENT", "loop"):
                    loop_idx = k
                    break
            if loop_idx is not None:
                opened_cond += 1
                headers.append((first[1], stmt[1:loop_idx]))
                stmt = stmt[loop_idx + 1:]
                continue
        break
    return headers, stmt, opened_cond, saw_begin


def _subst_dollar_params(
    tokens: list[tuple[str, str]], args: list[list[tuple[str, str]]]
) -> list[tuple[str, str]]:
    """Substitute positional `$1`, `$2`, ... parameters in `tokens` with
    corresponding argument token lists."""
    if not args:
        return tokens
    out: list[tuple[str, str]] = []
    i, n = 0, len(tokens)
    while i < n:
        if (tokens[i] == ("OTHER", "$") and i + 1 < n
                and tokens[i + 1][0] == "OTHER"
                and len(tokens[i + 1][1]) == 1
                and "0" <= tokens[i + 1][1] <= "9"):
            j = i + 1
            digits: list[str] = []
            while (j < n and tokens[j][0] == "OTHER"
                   and len(tokens[j][1]) == 1 and "0" <= tokens[j][1] <= "9"):
                digits.append(tokens[j][1])
                j += 1
            pnum = int("".join(digits))
            if 1 <= pnum <= len(args):
                out.extend(args[pnum - 1])
                i = j
                continue
        out.append(tokens[i])
        i += 1
    return out


def _has_and_chain(stmt: list[tuple[str, str]]) -> bool:
    for k in range(1, len(stmt) - 1):
        if (stmt[k] == ("IDENT", "and")
                and stmt[k + 1] == ("IDENT", "chain")):
            return True
    return False


def _has_open_begin_atomic(stmt: list[tuple[str, str]]) -> bool:
    """Whether `stmt` opens a multi-statement `BEGIN ATOMIC ... END;` SQL
    function/procedure body that does not already close with `END` inside the
    same statement (e.g. `BEGIN ATOMIC END;`)."""
    for k in range(len(stmt) - 1):
        if stmt[k] == ("IDENT", "begin") and stmt[k + 1] == ("IDENT", "atomic"):
            if k + 2 < len(stmt) and stmt[k + 2] == ("IDENT", "end"):
                return False
            return True
    return False


def _extract_create_as_query(
    stmt: list[tuple[str, str]]
) -> list[tuple[str, str]] | None:
    """Return the executing query tokens after `AS` for `CREATE ... TABLE ...
    AS <query>` and `CREATE MATERIALIZED VIEW ... AS <query>`, unless the
    statement ends with `WITH NO DATA`."""
    idx = 1
    while idx < len(stmt) and stmt[idx] in (
        ("IDENT", "global"), ("IDENT", "local"),
        ("IDENT", "temp"), ("IDENT", "temporary"),
        ("IDENT", "unlogged"),
    ):
        idx += 1
    is_ctas = idx < len(stmt) and stmt[idx] == ("IDENT", "table")
    is_matview = (
        idx + 1 < len(stmt)
        and stmt[idx] == ("IDENT", "materialized")
        and stmt[idx + 1] == ("IDENT", "view")
    )
    if not (is_ctas or is_matview):
        return None
    if (len(stmt) >= 3
            and stmt[-3:] == [("IDENT", "with"), ("IDENT", "no"),
                              ("IDENT", "data")]):
        return None
    start = idx + (2 if is_matview else 1)
    depth = 0
    for k in range(start, len(stmt)):
        if stmt[k] == ("LPAREN", "("):
            depth += 1
        elif stmt[k] == ("RPAREN", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and stmt[k] == ("IDENT", "as"):
            return stmt[k + 1:]
    return None


def _explain_executes(stmt: list[tuple[str, str]]) -> bool:
    """Whether an `EXPLAIN ...` statement actually executes its inner query
    (`EXPLAIN ANALYZE ...` or `EXPLAIN (..., ANALYZE [true], ...)`)."""
    if len(stmt) < 2:
        return False
    if stmt[1] in (("IDENT", "analyze"), ("IDENT", "analyse")):
        return True
    if stmt[1] == ("LPAREN", "("):
        depth = 1
        end = 2
        while end < len(stmt) and depth > 0:
            if stmt[end] == ("LPAREN", "("):
                depth += 1
            elif stmt[end] == ("RPAREN", ")"):
                depth -= 1
            end += 1
        if depth != 0:
            return False
        opts = _split_top_level(stmt[2:end - 1], ("COMMA", ","))
        for opt in opts:
            if opt and opt[0] in (("IDENT", "analyze"), ("IDENT", "analyse")):
                if len(opt) == 1:
                    return True
                rhs = opt[1:]
                if len(rhs) == 1 and rhs[0][0] == "IDENT":
                    tok = rhs[0][1]
                    if tok in _PG_BOOL_TRUE:
                        return True
                    if tok in _PG_BOOL_FALSE:
                        return False
                val = _eval_bool_expr_opt(rhs)
                return False if val is None else val
    return False


def _strip_explain_prefix(
    stmt: list[tuple[str, str]]
) -> list[tuple[str, str]]:
    """Strip `EXPLAIN [ANALYZE|ANALYSE|VERBOSE ...]` or `EXPLAIN (...)` and
    return the inner statement tokens."""
    if len(stmt) < 2:
        return []
    if stmt[1] == ("LPAREN", "("):
        depth = 1
        end = 2
        while end < len(stmt) and depth > 0:
            if stmt[end] == ("LPAREN", "("):
                depth += 1
            elif stmt[end] == ("RPAREN", ")"):
                depth -= 1
            end += 1
        return stmt[end:] if depth == 0 else []
    idx = 1
    while idx < len(stmt) and stmt[idx] in (
        ("IDENT", "analyze"), ("IDENT", "analyse"), ("IDENT", "verbose"),
    ):
        idx += 1
    return stmt[idx:]


class _TxState:
    """Conservative may-contain-`spine` lattice tracking `search_path` (session
    and `LOCAL`), transactions, `AND CHAIN`, `SAVEPOINT`/`RELEASE`/`ROLLBACK
    TO`, prepared statements, conservative `may_active_schemas`, routine-body
    unqualified guard flags, `pg_catalog`/`regclass` shadowing flags, and
    non-`spine` schemas defining `eh_episode_guard` (for `ALTER SCHEMA ...
    RENAME TO spine`)."""

    __slots__ = ("root", "session_spine", "saved_session_spine", "in_tx",
                 "local_spine", "savepoints",
                 "prepared", "guard_schemas", "may_active_schemas",
                 "routine_unqual_guard", "unpinned_routine_unqual_guard",
                 "routine_unqual_exec", "routine_unqual_regclass_exec",
                 "body_touched_spine", "body_touched_pg_catalog_shadow",
                 "pinned_routine_sets_spine",
                 "pinned_routine_shadows_pg_catalog",
                 "retroactive_guard_hits",
                 "pg_catalog_shadowed", "regclass_shadowed")

    def __init__(self, *, root: "_TxState | None" = None) -> None:
        self.root: _TxState = self if root is None else root
        self.session_spine: bool = False
        self.saved_session_spine: bool = False
        self.in_tx: bool = False
        self.local_spine: bool | None = None
        self.savepoints: list[tuple[str, bool, bool | None]] = []
        self.prepared: dict[str, list[tuple[str, str]]] = {}
        self.guard_schemas: set[str] = set()
        self.may_active_schemas: set[str] = {"public"}
        self.routine_unqual_guard: bool = False
        self.unpinned_routine_unqual_guard: bool = False
        self.routine_unqual_exec: bool = False
        self.routine_unqual_regclass_exec: bool = False
        self.body_touched_spine: bool = False
        self.body_touched_pg_catalog_shadow: bool = False
        self.pinned_routine_sets_spine: bool = False
        self.pinned_routine_shadows_pg_catalog: bool = False
        self.retroactive_guard_hits: int = 0
        self.pg_catalog_shadowed: bool = False
        self.regclass_shadowed: bool = False

    def mark_pg_catalog_shadowed(self) -> None:
        self.pg_catalog_shadowed = True
        self.body_touched_pg_catalog_shadow = True
        if self.routine_unqual_exec or self.routine_unqual_regclass_exec:
            self.routine_unqual_exec = False
            self.routine_unqual_regclass_exec = False
            self.root.retroactive_guard_hits += 1

    def mark_regclass_shadowed(self) -> None:
        self.regclass_shadowed = True
        if self.routine_unqual_regclass_exec:
            self.routine_unqual_regclass_exec = False
            self.root.retroactive_guard_hits += 1
        if self is not self.root:
            self.root.mark_regclass_shadowed()

    @property
    def spine_on_path(self) -> bool:
        return (self.session_spine if self.local_spine is None
                else self.local_spine)

    def fork_for_routine(
        self, *, attr_has_spine: bool, attr_shadows_pg_catalog: bool = False
    ) -> "_TxState":
        child = _TxState(root=self.root)
        child.session_spine = attr_has_spine
        child.saved_session_spine = attr_has_spine
        child.in_tx = True
        child.prepared = self.prepared
        child.guard_schemas = self.guard_schemas
        child.may_active_schemas = self.may_active_schemas
        child.pg_catalog_shadowed = (
            self.pg_catalog_shadowed or attr_shadows_pg_catalog
        )
        child.regclass_shadowed = self.regclass_shadowed
        return child

    def set_path(
        self,
        has_spine: bool,
        *,
        is_local: bool,
        allow_clear: bool = True,
        schemas: set[str] | None = None,
        shadows_pg_catalog: bool = False,
        in_unpinned_routine: bool = False,
    ) -> None:
        if has_spine:
            self.body_touched_spine = True
        if shadows_pg_catalog:
            self.mark_pg_catalog_shadowed()
        if schemas:
            self.may_active_schemas.update(
                s for s in schemas if s and s not in ("$user", "spine")
            )
        if not has_spine and not allow_clear:
            return
        if in_unpinned_routine and has_spine:
            is_local = False
        if is_local:
            if self.in_tx:
                self.local_spine = has_spine
        else:
            self.session_spine = has_spine
            self.local_spine = None
        if has_spine and self.spine_on_path and self.unpinned_routine_unqual_guard:
            self.unpinned_routine_unqual_guard = False
            self.root.retroactive_guard_hits += 1

    def begin(self) -> None:
        if not self.in_tx:
            self.in_tx = True
            self.saved_session_spine = self.session_spine
            self.savepoints.clear()

    def commit(self, *, chain: bool = False) -> None:
        self.in_tx = False
        self.local_spine = None
        self.savepoints.clear()
        if chain:
            self.begin()

    def rollback(self, *, chain: bool = False) -> None:
        if self.in_tx:
            self.session_spine = self.saved_session_spine
            self.in_tx = False
        self.local_spine = None
        self.savepoints.clear()
        if chain:
            self.begin()

    def savepoint(self, name: str) -> None:
        if self.in_tx:
            self.savepoints.append(
                (name, self.session_spine, self.local_spine))

    def release(self, name: str) -> None:
        for pos in range(len(self.savepoints) - 1, -1, -1):
            if self.savepoints[pos][0] == name:
                del self.savepoints[pos:]
                return

    def rollback_to(self, name: str) -> None:
        for pos in range(len(self.savepoints) - 1, -1, -1):
            if self.savepoints[pos][0] == name:
                _, self.session_spine, self.local_spine = self.savepoints[pos]
                del self.savepoints[pos + 1:]
                return


_SAFE_ALTER_SPINE_TRIGGER_TOKENS = [
    ("IDENT", "alter"), ("IDENT", "table"), ("IDENT", "spine"), ("DOT", "."),
    ("OTHER", "%"), ("IDENT", "i"),
    ("IDENT", "enable"), ("IDENT", "always"), ("IDENT", "trigger"),
    ("OTHER", "%"), ("IDENT", "i"),
]
_SAFE_ALTER_QUAL_TRIGGER_TOKENS = [
    ("IDENT", "alter"), ("IDENT", "table"),
    ("OTHER", "%"), ("IDENT", "i"), ("DOT", "."), ("OTHER", "%"), ("IDENT", "i"),
    ("IDENT", "enable"), ("IDENT", "always"), ("IDENT", "trigger"),
    ("OTHER", "%"), ("IDENT", "i"),
]
_SAFE_ALTER_ACTIONS_0135_TOKENS = [
    ("IDENT", "alter"), ("IDENT", "table"),
    ("OTHER", "%"), ("IDENT", "i"), ("DOT", "."), ("OTHER", "%"), ("IDENT", "i"),
    ("OTHER", "%"), ("IDENT", "s"),
]
_ROUTINE_OPT_KEYWORDS = frozenset({
    "as", "language", "immutable", "stable", "volatile", "strict", "called",
    "returns", "security", "parallel", "cost", "rows", "support", "leakproof",
    "not", "set", "reset", "begin", "return", "window", "transform", "external",
})


def _parse_format_specs(fmt: str) -> list[tuple[str, int]] | None:
    """Parse PostgreSQL `format()` placeholders from `fmt`, returning
    `(spec_char, arg_idx)` pairs. Rejects indirect `*` width or unknown
    specifiers."""
    specs: list[tuple[str, int]] = []
    i, n = 0, len(fmt)
    next_arg = 0
    while i < n:
        if fmt[i] != "%":
            i += 1
            continue
        if i + 1 < n and fmt[i + 1] == "%":
            i += 2
            continue
        j = i + 1
        arg_pos: int | None = None
        pos_start = j
        while j < n and "0" <= fmt[j] <= "9":
            j += 1
        if j > pos_start and j < n and fmt[j] == "$":
            arg_pos = int(fmt[pos_start:j]) - 1
            j += 1
        else:
            j = pos_start
        while j < n and fmt[j] == "-":
            j += 1
        if j < n and fmt[j] == "*":
            return None
        while j < n and "0" <= fmt[j] <= "9":
            j += 1
        if j >= n or fmt[j] not in ("s", "I", "L"):
            return None
        if arg_pos is not None:
            arg_idx = arg_pos
        else:
            arg_idx = next_arg
            next_arg += 1
        if arg_idx < 0:
            return None
        specs.append((fmt[j], arg_idx))
        i = j + 1
    return specs


_SAFE_SELECT_0109_TOKENS = [
    ("IDENT", "select"), ("OTHER", "1"), ("IDENT", "from"),
    ("OTHER", "%"), ("IDENT", "s"),
    ("IDENT", "where"), ("OTHER", "%"), ("IDENT", "i"),
    ("IDENT", "is"), ("IDENT", "not"), ("IDENT", "null"),
    ("IDENT", "and"), ("IDENT", "not"),
    ("IDENT", "spine"), ("DOT", "."), ("IDENT", "is_visible_text"),
    ("LPAREN", "("), ("OTHER", "%"), ("IDENT", "i"), ("RPAREN", ")"),
]
_SAFE_TRIGGER_ACTION_TOKENS = [
    ("IDENT", "enable"), ("IDENT", "always"), ("IDENT", "trigger"),
    ("OTHER", "%"), ("IDENT", "i"),
]


def _defines_or_renames_regclass(stmt: list[tuple[str, str]]) -> bool:
    """Whether a `CREATE` or `ALTER` statement defines or renames an object
    (domain, type, table, view, materialized view) to `regclass`, which can
    shadow `pg_catalog.regclass` (especially in `pg_temp`)."""
    if len(stmt) < 3:
        return False
    if stmt[0] == ("IDENT", "create"):
        idx = 1
        if (idx + 1 < len(stmt) and stmt[idx] == ("IDENT", "or")
                and stmt[idx + 1] == ("IDENT", "replace")):
            idx += 2
        while idx < len(stmt) and stmt[idx] in (
            ("IDENT", "global"), ("IDENT", "local"),
            ("IDENT", "temp"), ("IDENT", "temporary"),
            ("IDENT", "unlogged"), ("IDENT", "recursive"),
        ):
            idx += 1
        if (idx + 1 < len(stmt) and stmt[idx] == ("IDENT", "materialized")
                and stmt[idx + 1] == ("IDENT", "view")):
            idx += 2
        elif idx < len(stmt) and stmt[idx] in (
            ("IDENT", "domain"), ("IDENT", "type"),
            ("IDENT", "table"), ("IDENT", "view"),
        ):
            idx += 1
        else:
            return False
        if (idx + 2 < len(stmt) and stmt[idx] == ("IDENT", "if")
                and stmt[idx + 1] == ("IDENT", "not")
                and stmt[idx + 2] == ("IDENT", "exists")):
            idx += 3
        parsed = _parse_qualified_name(stmt, idx)
        return parsed is not None and parsed[1] == "regclass"
    if stmt[0] == ("IDENT", "alter"):
        if (len(stmt) >= 6
                and (stmt[1] in (("IDENT", "domain"), ("IDENT", "type"),
                                 ("IDENT", "table"), ("IDENT", "view"))
                     or (stmt[1] == ("IDENT", "materialized")
                         and stmt[2] == ("IDENT", "view")))):
            if (stmt[-3] == ("IDENT", "rename")
                    and stmt[-2] == ("IDENT", "to")
                    and _is_name(stmt[-1], "regclass")):
                return True
    return False


def _stmt_search_path_attr_info(
    tokens: list[tuple[str, str]], *, current_spine: bool = False
) -> tuple[bool, bool, set[str], bool]:
    """Inspect routine options in `tokens` for `SET search_path (=|TO) ...`,
    `SET search_path FROM CURRENT`, and `RESET (search_path|ALL)`. Returns
    `(sets_spine, resets_search_path, non_spine_schemas, shadows_pg_catalog)`."""
    sets_spine = False
    resets_sp = False
    non_spine_schemas: set[str] = set()
    shadows_pg_catalog = False
    depth = 0
    n = len(tokens)
    k = 0
    while k < n:
        if tokens[k] == ("LPAREN", "("):
            depth += 1
            k += 1
            continue
        if tokens[k] == ("RPAREN", ")"):
            depth = max(0, depth - 1)
            k += 1
            continue
        if depth > 0:
            k += 1
            continue
        if (tokens[k] == ("IDENT", "reset") and k + 1 < n
                and (_is_name(tokens[k + 1], "search_path")
                     or tokens[k + 1] == ("IDENT", "all"))):
            resets_sp = True
            k += 2
            continue
        if (tokens[k] == ("IDENT", "set") and k + 3 < n
                and _is_name(tokens[k + 1], "search_path")
                and tokens[k + 2] == ("IDENT", "from")
                and tokens[k + 3] == ("IDENT", "current")):
            if current_spine:
                sets_spine = True
            k += 4
            continue
        if (tokens[k] == ("IDENT", "set") and k + 2 < n
                and _is_name(tokens[k + 1], "search_path")
                and tokens[k + 2] in (("EQ", "="), ("IDENT", "to"))):
            ordered: list[str] = []
            j = k + 3
            while j < n:
                if tokens[j] == ("LPAREN", "("):
                    break
                if tokens[j][0] == "IDENT" and tokens[j][1] in _ROUTINE_OPT_KEYWORDS:
                    break
                if tokens[j][0] in ("IDENT", "QIDENT"):
                    ordered.append(tokens[j][1])
                    if tokens[j][1] == "spine":
                        sets_spine = True
                    elif tokens[j][1] not in ("$user", "default"):
                        non_spine_schemas.add(tokens[j][1])
                elif tokens[j][0] == "STRING":
                    str_ord = _search_path_ordered_schemas(tokens[j][1])
                    ordered.extend(str_ord)
                    if _search_path_includes_spine(tokens[j][1]):
                        sets_spine = True
                    non_spine_schemas.update(
                        s for s in str_ord if s not in ("$user", "spine")
                    )
                j += 1
            if _search_path_shadows_pg_catalog(ordered):
                shadows_pg_catalog = True
            k = j
            continue
        k += 1
    return sets_spine, resets_sp, non_spine_schemas, shadows_pg_catalog


def _is_safe_trigger_action_rhs(
    rhs: list[tuple[str, str]],
    var_name: str,
    *,
    allow_unqualified_builtins: bool = True,
) -> bool:
    """Whether `rhs` only builds comma-separated `ENABLE ALWAYS TRIGGER %I`
    clauses (as in migration 0135's `actions` variable)."""
    if not rhs:
        return False
    for part in _split_top_level(rhs, ("CONCAT", "||")):
        unwrapped = _unwrap_cast(part)
        if not unwrapped:
            return False
        if len(unwrapped) == 1 and unwrapped[0][0] in ("IDENT", "QIDENT") and unwrapped[0][1] == var_name:
            continue
        if len(unwrapped) == 1 and unwrapped[0][0] == "STRING":
            if all(ch in " ,\t\n\r" for ch in unwrapped[0][1]):
                continue
            return False
        parsed = _parse_qualified_name(unwrapped, 0)
        if (parsed is not None
                and parsed[0] in (None, "pg_catalog")
                and (allow_unqualified_builtins or parsed[0] == "pg_catalog")
                and parsed[1] == "format"
                and parsed[2] + 1 < len(unwrapped)
                and unwrapped[parsed[2]] == ("LPAREN", "(")
                and unwrapped[-1] == ("RPAREN", ")")):
            raw_args = _split_top_level_brackets(
                unwrapped[parsed[2] + 1:-1], ("COMMA", ","))
            if not raw_args:
                return False
            fmt_str = _eval_string_expr(
                raw_args[0],
                allow_unqualified_builtins=allow_unqualified_builtins,
            )
            if fmt_str is None:
                return False
            if _sql_tokens(fmt_str) != _SAFE_TRIGGER_ACTION_TOKENS:
                return False
            specs = _parse_format_specs(fmt_str)
            if specs != [("I", 0)]:
                return False
            continue
        return False
    return True


def _collect_block_proven_vars(
    stmts: list[list[tuple[str, str]]],
) -> tuple[set[str], set[str], set[str], set[str]]:
    """Closed-positive collection of `(qual_safe_vars, unqual_safe_vars,
    qual_regclass_fields, unqual_regclass_fields)` provably safe for `%s`
    substitution inside allowlisted `EXECUTE format(...)` calls.

    Closed-positive invariant: any variable/record mentioned in ANY statement
    or control-flow header outside the exact allowed read/assign forms
    (outer `DECLARE`, direct `var := <safe_rhs>`, single `FOR rec IN SELECT`,
    pure condition header `IF`/`ELSIF`/`WHILE`/`CASE`/`WHEN`, `EXECUTE`
    without `INTO`, or `RAISE`) is permanently disqualified — closing ALL
    PL/pgSQL mutation forms (`GET [STACKED|CURRENT] DIAGNOSTICS`, `CALL`,
    `FOREACH`, `FETCH ... INTO`, `INSERT/UPDATE/DELETE/MERGE ... RETURNING
    ... INTO`, `EXECUTE ... INTO`, `SELECT ... INTO`, inner `DECLARE`, etc.)
    without chasing a denylist."""
    declared_vars: set[str] = set()
    declared_records: set[str] = set()
    qual_safe_candidates: dict[str, bool] = {}
    qual_disqualified: set[str] = set()
    unqual_safe_candidates: dict[str, bool] = {}
    unqual_disqualified: set[str] = set()
    qual_regclass_fields: set[str] = set()
    unqual_regclass_fields: set[str] = set()
    for_rec_counts: dict[str, int] = {}
    disqualified_records: set[str] = set()
    in_declare = False
    seen_body = False

    def record_assign(var: str, rhs: list[tuple[str, str]]) -> None:
        disqualified_records.add(var)
        if _is_safe_trigger_action_rhs(rhs, var, allow_unqualified_builtins=False):
            qual_safe_candidates.setdefault(var, True)
        else:
            qual_disqualified.add(var)
        if _is_safe_trigger_action_rhs(rhs, var, allow_unqualified_builtins=True):
            unqual_safe_candidates.setdefault(var, True)
        else:
            unqual_disqualified.add(var)

    def _is_atomic_cast_lhs(lhs: list[tuple[str, str]]) -> bool:
        if not lhs:
            return False
        if len(lhs) == 1 and lhs[0][0] in ("IDENT", "QIDENT", "STRING"):
            return True
        if (len(lhs) == 3 and lhs[0][0] in ("IDENT", "QIDENT")
                and lhs[1] == ("DOT", ".")
                and lhs[2][0] in ("IDENT", "QIDENT")):
            return True
        if lhs[0] == ("LPAREN", "(") and lhs[-1] == ("RPAREN", ")"):
            pdepth = 0
            for idx, tok in enumerate(lhs):
                if tok == ("LPAREN", "("):
                    pdepth += 1
                elif tok == ("RPAREN", ")"):
                    pdepth -= 1
                    if pdepth == 0 and idx < len(lhs) - 1:
                        return False
            return pdepth == 0
        return False

    def handle_outer_decl(decl: list[tuple[str, str]]) -> None:
        if not decl or decl[0][0] not in ("IDENT", "QIDENT"):
            return
        vname = decl[0][1]
        if len(decl) == 2 and decl[1] == ("IDENT", "record"):
            declared_records.add(vname)
            return
        disqualified_records.add(vname)
        # Only admit plain `v text` or `v text (:=|=|DEFAULT) <safe_rhs>`
        # declarations (blocks `v ALIAS FOR $1`, `%TYPE`, etc.).
        if len(decl) == 2 and decl[1] == ("IDENT", "text"):
            declared_vars.add(vname)
        elif (len(decl) >= 4 and decl[1] == ("IDENT", "text")
                and decl[2] in (("ASSIGN", ":="), ("EQ", "="), ("IDENT", "default"))):
            declared_vars.add(vname)
            record_assign(vname, decl[3:])
        else:
            qual_disqualified.add(vname)
            unqual_disqualified.add(vname)

    for raw_stmt in stmts:
        if not raw_stmt:
            continue
        headers, stmt, _, saw_begin = _strip_plpgsql_prefixes(raw_stmt)
        if saw_begin:
            in_declare = False
            seen_body = True
        for hdr_kw, hdr in headers:
            hdr_idents = {t[1] for t in hdr if t[0] in ("IDENT", "QIDENT")}
            if (hdr_kw in ("if", "elsif", "elseif", "while", "case", "when")
                    and not any(t == ("IDENT", "into") for t in hdr)):
                continue
            if (hdr_kw == "for" and len(hdr) >= 2
                    and hdr[0][0] in ("IDENT", "QIDENT")
                    and hdr[1] == ("IDENT", "in")):
                rec_name = hdr[0][1]
                for_rec_counts[rec_name] = for_rec_counts.get(rec_name, 0) + 1
                qual_disqualified.add(rec_name)
                unqual_disqualified.add(rec_name)
                if len(hdr) >= 4 and hdr[2] == ("IDENT", "select"):
                    depth = 0
                    from_idx = len(hdr)
                    has_set_op = False
                    for k in range(3, len(hdr)):
                        if hdr[k] == ("LPAREN", "("):
                            depth += 1
                        elif hdr[k] == ("RPAREN", ")"):
                            depth = max(0, depth - 1)
                        elif depth == 0 and hdr[k] in (
                            ("IDENT", "union"), ("IDENT", "intersect"),
                            ("IDENT", "except"),
                        ):
                            has_set_op = True
                            break
                        elif depth == 0 and from_idx == len(hdr) and hdr[k] == ("IDENT", "from"):
                            from_idx = k
                    if has_set_op:
                        disqualified_records.add(rec_name)
                    else:
                        items = _split_top_level(hdr[3:from_idx], ("COMMA", ","))
                        # Only admit item 0 (column 1, no `*`): PostgreSQL
                        # SPI_fnumber resolves aliases left-to-right, so column 1
                        # can never be shadowed by an earlier duplicate alias.
                        if items and not any(t == ("OTHER", "*") for t in items[0]):
                            item = items[0]
                            if (len(item) >= 7
                                    and item[-6] == ("CAST", "::")
                                    and _is_name(item[-5], "pg_catalog")
                                    and item[-4] == ("DOT", ".")
                                    and _is_name(item[-3], "regclass")
                                    and item[-2] == ("IDENT", "as")
                                    and item[-1][0] in ("IDENT", "QIDENT")
                                    and _is_atomic_cast_lhs(item[:-6])):
                                qual_regclass_fields.add(f"{rec_name}.{item[-1][1]}")
                            elif (len(item) >= 5
                                    and item[-4] == ("CAST", "::")
                                    and item[-3] == ("IDENT", "regclass")
                                    and item[-2] == ("IDENT", "as")
                                    and item[-1][0] in ("IDENT", "QIDENT")
                                    and _is_atomic_cast_lhs(item[:-4])):
                                unqual_regclass_fields.add(f"{rec_name}.{item[-1][1]}")
                else:
                    disqualified_records.add(rec_name)
                continue
            # Closed-positive default for any other header (e.g. FOREACH):
            qual_disqualified.update(hdr_idents)
            unqual_disqualified.update(hdr_idents)
            disqualified_records.update(hdr_idents)
        if not stmt:
            continue
        # Allowed Form 1: outer DECLARE (before BEGIN)
        if not seen_body and stmt[0] == ("IDENT", "declare") and len(stmt) >= 2:
            in_declare = True
            handle_outer_decl(stmt[1:])
            continue
        if not seen_body and in_declare and stmt[0][0] in ("IDENT", "QIDENT"):
            handle_outer_decl(stmt)
            continue
        # Allowed Form 2: direct assignment `v := <expr>` or `v = <expr>`
        if (len(stmt) >= 3 and stmt[0][0] in ("IDENT", "QIDENT")
                and stmt[1] in (("ASSIGN", ":="), ("EQ", "="))
                and not any(t == ("IDENT", "into") for t in stmt[2:])):
            record_assign(stmt[0][1], stmt[2:])
            continue
        # Allowed Form 3: read-only EXECUTE (with NO INTO clause)
        if (stmt[0] == ("IDENT", "execute")
                and not any(t == ("IDENT", "into") for t in stmt)):
            continue
        # Allowed Form 4: read-only RAISE
        if stmt[0] == ("IDENT", "raise"):
            continue
        # Closed-positive default: ANY other statement (GET DIAGNOSTICS,
        # CALL, INSERT/UPDATE/DELETE/MERGE ... RETURNING ... INTO, FETCH,
        # EXECUTE ... INTO, SELECT ... INTO, inner DECLARE, r.field := ...,
        # OPEN, MOVE, etc.) disqualifies every identifier it mentions.
        stmt_idents = {t[1] for t in stmt if t[0] in ("IDENT", "QIDENT")}
        qual_disqualified.update(stmt_idents)
        unqual_disqualified.update(stmt_idents)
        disqualified_records.update(stmt_idents)

    qual_safe_vars = {
        v for v, ok in qual_safe_candidates.items()
        if ok and v in declared_vars and v not in qual_disqualified
    }
    unqual_safe_vars = {
        v for v, ok in unqual_safe_candidates.items()
        if ok and v in declared_vars and v not in unqual_disqualified
    }
    bad_records = disqualified_records | {
        r for r, c in for_rec_counts.items() if c > 1
    }
    proven_qual = {
        rf for rf in qual_regclass_fields
        if rf.split(".", 1)[0] in declared_records
        and rf.split(".", 1)[0] not in bad_records
    }
    proven_unqual = {
        rf for rf in unqual_regclass_fields
        if rf.split(".", 1)[0] in declared_records
        and rf.split(".", 1)[0] not in bad_records
    }
    return qual_safe_vars, unqual_safe_vars, proven_qual, proven_unqual


def _is_allowlisted_safe_execute(
    expr_tokens: list[tuple[str, str]],
    *,
    do_env: dict[str, str],
    safe_vars: set[str],
    regclass_fields: set[str],
    allow_unqualified_builtins: bool = True,
) -> bool:
    """Strict allowlist for dynamic `EXECUTE [pg_catalog.]format(...)` that
    cannot be resolved statically. Permits ONLY the 4 exact closed token
    sequences used across the real migration corpus (`0034`/`0035`/`0046`,
    `0047`/`0129`, `0135`, and `0109`). Rejects unqualified `format(...)`
    whenever `pg_catalog` is shadowed."""
    unwrapped = _unwrap_cast(expr_tokens)
    if not unwrapped:
        return False
    parsed = _parse_qualified_name(unwrapped, 0)
    if (parsed is None
            or parsed[0] not in (None, "pg_catalog")
            or (not allow_unqualified_builtins and parsed[0] is None)
            or parsed[1] != "format"
            or parsed[2] + 1 >= len(unwrapped)
            or unwrapped[parsed[2]] != ("LPAREN", "(")
            or unwrapped[-1] != ("RPAREN", ")")):
        return False
    raw_args = _split_top_level_brackets(
        unwrapped[parsed[2] + 1:-1], ("COMMA", ","))
    if not raw_args:
        return False
    fmt_str = _eval_string_expr(
        raw_args[0], env=do_env,
        allow_unqualified_builtins=allow_unqualified_builtins,
    )
    if fmt_str is None:
        return False
    fmt_tokens = _sql_tokens(fmt_str)
    if not fmt_tokens or any(t == ("SEMI", ";") for t in fmt_tokens):
        return False
    specs = _parse_format_specs(fmt_str)
    if specs is None:
        return False
    fmt_args = raw_args[1:]
    if any(arg and arg[0] == ("IDENT", "variadic") for arg in fmt_args):
        return False

    # Closed allowlist of the exact 4 dynamic EXECUTE format(...) templates
    # used across the real migration corpus (0034/0035/0046, 0047/0129, 0135,
    # and 0109). No arbitrary DDL or %I/%L expression injection is permitted.
    if fmt_tokens == _SAFE_ALTER_SPINE_TRIGGER_TOKENS:
        return specs == [("I", 0), ("I", 1)] and len(fmt_args) == 2

    if fmt_tokens == _SAFE_ALTER_QUAL_TRIGGER_TOKENS:
        return specs == [("I", 0), ("I", 1), ("I", 2)] and len(fmt_args) == 3

    if fmt_tokens == _SAFE_ALTER_ACTIONS_0135_TOKENS:
        return (
            specs == [("I", 0), ("I", 1), ("s", 2)]
            and len(fmt_args) == 3
            and len(fmt_args[2]) == 1
            and fmt_args[2][0][0] in ("IDENT", "QIDENT")
            and fmt_args[2][0][1] in safe_vars
        )

    if fmt_tokens == _SAFE_SELECT_0109_TOKENS:
        return (
            specs == [("s", 0), ("I", 1), ("I", 2)]
            and len(fmt_args) == 3
            and len(fmt_args[0]) == 3
            and fmt_args[0][0][0] in ("IDENT", "QIDENT")
            and fmt_args[0][1] == ("DOT", ".")
            and fmt_args[0][2][0] in ("IDENT", "QIDENT")
            and f"{fmt_args[0][0][1]}.{fmt_args[0][2][1]}" in regclass_fields
        )

    return False


def _extract_routine_details(
    stmt: list[tuple[str, str]], *, current_spine: bool = False
) -> tuple[bool, bool, bool, bool, bool, set[str], str | None, int | None, int | None]:
    """Inspect a `CREATE [OR REPLACE] FUNCTION|PROCEDURE` statement and return
    `(is_plpgsql, is_unsafe_language, has_set_sp_attr, attr_has_spine,
    attr_shadows_pg_catalog, attr_schemas, as_body_sql, open_atomic_idx,
    return_expr_idx)`."""
    lang: str | None = None
    is_two_string_as = False
    has_set_sp_attr = False
    attr_has_spine = False
    attr_shadows_pg_catalog = False
    attr_schemas: set[str] = set()
    as_body_sql: str | None = None
    open_atomic_idx: int | None = None
    return_expr_idx: int | None = None
    depth = 0
    n = len(stmt)
    k = 0
    while k < n:
        tok = stmt[k]
        if tok == ("LPAREN", "("):
            depth += 1
            k += 1
            continue
        if tok == ("RPAREN", ")"):
            depth = max(0, depth - 1)
            k += 1
            continue
        if depth > 0:
            k += 1
            continue
        if tok == ("IDENT", "language") and k + 1 < n:
            if stmt[k + 1][0] in ("IDENT", "QIDENT", "STRING"):
                lang = stmt[k + 1][1].translate(_ASCII_LOWER)
                k += 2
                continue
        if (tok == ("IDENT", "set") and k + 3 < n
                and _is_name(stmt[k + 1], "search_path")
                and stmt[k + 2] == ("IDENT", "from")
                and stmt[k + 3] == ("IDENT", "current")):
            has_set_sp_attr = True
            if current_spine:
                attr_has_spine = True
            k += 4
            continue
        if (tok == ("IDENT", "set") and k + 2 < n
                and _is_name(stmt[k + 1], "search_path")
                and stmt[k + 2] in (("EQ", "="), ("IDENT", "to"))):
            has_set_sp_attr = True
            ordered: list[str] = []
            j = k + 3
            while j < n:
                if stmt[j] == ("LPAREN", "("):
                    break
                if stmt[j][0] == "IDENT" and stmt[j][1] in _ROUTINE_OPT_KEYWORDS:
                    break
                if stmt[j][0] in ("IDENT", "QIDENT"):
                    ordered.append(stmt[j][1])
                    if stmt[j][1] == "spine":
                        attr_has_spine = True
                    elif stmt[j][1] not in ("$user", "default"):
                        attr_schemas.add(stmt[j][1])
                elif stmt[j][0] == "STRING":
                    str_ord = _search_path_ordered_schemas(stmt[j][1])
                    ordered.extend(str_ord)
                    if _search_path_includes_spine(stmt[j][1]):
                        attr_has_spine = True
                    attr_schemas.update(
                        s for s in str_ord if s not in ("$user", "spine")
                    )
                j += 1
            if _search_path_shadows_pg_catalog(ordered):
                attr_shadows_pg_catalog = True
            k = j
            continue
        if (tok == ("IDENT", "as") and k + 1 < n and stmt[k + 1][0] == "STRING"
                and as_body_sql is None):
            if (k + 3 < n and stmt[k + 2] == ("COMMA", ",")
                    and stmt[k + 3][0] == "STRING"):
                is_two_string_as = True
                k += 4
                continue
            as_body_sql = stmt[k + 1][1]
            k += 2
            continue
        if (tok == ("IDENT", "begin") and k + 1 < n
                and stmt[k + 1] == ("IDENT", "atomic")):
            if not (k + 2 < n and stmt[k + 2] == ("IDENT", "end")):
                open_atomic_idx = k + 2
            break
        if tok == ("IDENT", "return") and return_expr_idx is None:
            return_expr_idx = k + 1
            break
        k += 1
    is_plpgsql = lang == "plpgsql"
    is_unsafe_language = (
        is_two_string_as or (lang is not None and lang not in ("sql", "plpgsql"))
    )
    return (is_plpgsql, is_unsafe_language, has_set_sp_attr, attr_has_spine,
            attr_shadows_pg_catalog, attr_schemas, as_body_sql,
            open_atomic_idx, return_expr_idx)


def _scan_dynamic_execute(
    stmt_tail: list[tuple[str, str]],
    state: _TxState,
    *,
    do_env: dict[str, str],
    qual_safe_vars: set[str],
    unqual_safe_vars: set[str],
    qual_regclass_fields: set[str],
    unqual_regclass_fields: set[str],
    in_routine: bool = False,
    routine_pinned: bool = False,
    atomic_unqual_flag: list[bool] | None = None,
    allow_clear: bool,
    depth: int,
) -> int:
    """Evaluate and scan a PL/pgSQL `EXECUTE <expr> [INTO ...] [USING ...]`
    clause. Fails closed unconditionally (`count += 1` and `session_spine =
    True`) whenever dynamic SQL cannot be resolved statically, except for
    explicitly allowlisted single-statement `format(...)` patterns."""
    in_unpinned = in_routine and not routine_pinned
    allow_unqual = not state.pg_catalog_shadowed
    safe_vars = (
        qual_safe_vars if state.pg_catalog_shadowed else unqual_safe_vars
    )
    regclass_fields = (
        qual_regclass_fields
        if (state.regclass_shadowed or state.pg_catalog_shadowed)
        else (qual_regclass_fields | unqual_regclass_fields)
    )
    end_expr = len(stmt_tail)
    using_idx: int | None = None
    using_end = len(stmt_tail)
    pdepth = 0
    for k, tok in enumerate(stmt_tail):
        if tok == ("LPAREN", "("):
            pdepth += 1
        elif tok == ("RPAREN", ")"):
            pdepth = max(0, pdepth - 1)
        elif pdepth == 0 and tok in (("IDENT", "into"), ("IDENT", "using")):
            if end_expr == len(stmt_tail):
                end_expr = k
            if tok == ("IDENT", "using"):
                using_idx = k + 1
            elif using_idx is not None and using_end == len(stmt_tail):
                using_end = k
    for has_spine, is_local, _, schemas, shadows in _extract_set_config_calls(
        stmt_tail, env=do_env, allow_unqualified_builtins=allow_unqual
    ):
        state.set_path(
            has_spine, is_local=is_local, allow_clear=False,
            schemas=schemas, shadows_pg_catalog=shadows,
            in_unpinned_routine=in_unpinned,
        )
    using_args: list[list[tuple[str, str]]] = []
    if using_idx is not None:
        raw_using = _split_top_level(stmt_tail[using_idx:using_end], ("COMMA", ","))
        for ua in raw_using:
            sv = _eval_string_expr(
                ua, env=do_env, allow_unqualified_builtins=allow_unqual
            )
            if sv is not None:
                using_args.append([("STRING", sv)])
            else:
                using_args.append(ua)
    expr_tokens = stmt_tail[:end_expr]
    dyn_sql = _eval_string_expr(
        expr_tokens, env=do_env, allow_unqualified_builtins=allow_unqual
    )
    if dyn_sql is not None:
        if in_routine and allow_unqual:
            if _eval_string_expr(
                expr_tokens, env=do_env, allow_unqualified_builtins=False
            ) is None:
                state.routine_unqual_exec = True
        dyn_tokens = _subst_dollar_params(_sql_tokens(dyn_sql), using_args)
        return _scan_token_stmts(
            _split_statements(dyn_tokens), state,
            in_do=False, allow_clear=allow_clear,
            in_routine=in_routine, routine_pinned=routine_pinned,
            atomic_unqual_flag=atomic_unqual_flag,
            depth=depth + 1,
        )
    if _is_allowlisted_safe_execute(
        expr_tokens, do_env=do_env,
        safe_vars=safe_vars, regclass_fields=regclass_fields,
        allow_unqualified_builtins=allow_unqual,
    ):
        if in_routine:
            if not _is_allowlisted_safe_execute(
                expr_tokens, do_env=do_env,
                safe_vars=qual_safe_vars, regclass_fields=qual_regclass_fields,
                allow_unqualified_builtins=False,
            ):
                state.routine_unqual_exec = True
            if not _is_allowlisted_safe_execute(
                expr_tokens, do_env=do_env,
                safe_vars=safe_vars, regclass_fields=qual_regclass_fields,
                allow_unqualified_builtins=allow_unqual,
            ):
                state.routine_unqual_regclass_exec = True
        return 0
    # Unconditional fail-closed on unresolved dynamic EXECUTE
    state.set_path(True, is_local=False)
    return 1


def _scan_token_stmts(
    stmts: list[list[tuple[str, str]]],
    state: _TxState,
    *,
    in_do: bool = False,
    implicit_tx: bool = False,
    allow_clear: bool = True,
    in_routine: bool = False,
    routine_pinned: bool = False,
    atomic_unqual_flag: list[bool] | None = None,
    depth: int = 0,
) -> int:
    if depth > 8:
        state.set_path(True, is_local=False)
        return 1
    in_unpinned = in_routine and not routine_pinned
    count = 0
    cond_depth = 0
    in_declare = False
    # Never substitute PL/pgSQL variable values into EXECUTE or set_config:
    # keeping do_env permanently empty ensures every variable-based EXECUTE
    # or set_config fails closed regardless of how PL/pgSQL mutates the
    # variable (GET DIAGNOSTICS, CALL INOUT, FOREACH, FETCH, RETURNING INTO,
    # EXECUTE INTO, etc.), while the 2 real corpus patterns (0135 actions /
    # 0109 r.rel) are governed by closed-positive _collect_block_proven_vars.
    do_env: dict[str, str] = {}
    atomic_states: list[tuple[_TxState, bool, list[bool]]] = []
    qual_safe_vars, unqual_safe_vars, qual_regclass_fields, unqual_regclass_fields = (
        _collect_block_proven_vars(stmts)
        if in_do else (set(), set(), set(), set())
    )
    for stmt in stmts:
        if not stmt:
            continue
        allow_unqual = not state.pg_catalog_shadowed
        if atomic_states:
            if stmt[0] == ("IDENT", "end"):
                body_state, is_pinned, unqual_flag = atomic_states.pop()
                sets_spine, _, attr_schemas, shadows = _stmt_search_path_attr_info(
                    stmt[1:], current_spine=state.spine_on_path
                )
                for target in (state, state.root):
                    if body_state.routine_unqual_exec:
                        target.routine_unqual_exec = True
                    if body_state.routine_unqual_regclass_exec:
                        target.routine_unqual_regclass_exec = True
                    if body_state.regclass_shadowed:
                        target.mark_regclass_shadowed()
                    if shadows:
                        target.mark_pg_catalog_shadowed()
                    if body_state.routine_unqual_guard or unqual_flag[0]:
                        target.routine_unqual_guard = True
                    if (body_state.unpinned_routine_unqual_guard
                            or (not is_pinned and unqual_flag[0])):
                        target.unpinned_routine_unqual_guard = True
                    if is_pinned:
                        if (body_state.body_touched_spine
                                or body_state.pinned_routine_sets_spine):
                            target.pinned_routine_sets_spine = True
                        if (body_state.body_touched_pg_catalog_shadow
                                or body_state.pinned_routine_shadows_pg_catalog):
                            target.pinned_routine_shadows_pg_catalog = True
                if attr_schemas:
                    state.may_active_schemas.update(attr_schemas)
                if unqual_flag[0] and sets_spine:
                    count += 1
                if unqual_flag[0] and attr_schemas:
                    state.guard_schemas.update(attr_schemas)
                if (not is_pinned
                        and (body_state.unpinned_routine_unqual_guard or unqual_flag[0])
                        and (state.spine_on_path or state.root.spine_on_path)):
                    count += 1
            else:
                body_state, is_pinned, unqual_flag = atomic_states[-1]
                count += _scan_token_stmts(
                    [stmt], body_state,
                    in_do=False, allow_clear=False,
                    in_routine=True,
                    routine_pinned=is_pinned,
                    atomic_unqual_flag=unqual_flag,
                    depth=depth + 1,
                )
            continue
        if in_do:
            headers, stmt, opened_cond, saw_begin = _strip_plpgsql_prefixes(stmt)
            if saw_begin:
                in_declare = False
            cond_depth += opened_cond
            for _, hdr in headers:
                for has_spine, is_local, _, schemas, shadows in _extract_set_config_calls(
                    hdr, env=do_env, allow_unqualified_builtins=allow_unqual
                ):
                    state.set_path(
                        has_spine, is_local=is_local, allow_clear=False,
                        schemas=schemas, shadows_pg_catalog=shadows,
                        in_unpinned_routine=in_unpinned,
                    )
                hdepth = 0
                for k in range(len(hdr) - 1):
                    if hdr[k] == ("LPAREN", "("):
                        hdepth += 1
                    elif hdr[k] == ("RPAREN", ")"):
                        hdepth = max(0, hdepth - 1)
                    elif (hdepth == 0 and hdr[k] == ("IDENT", "in")
                          and hdr[k + 1] == ("IDENT", "execute")):
                        count += _scan_dynamic_execute(
                            hdr[k + 2:], state,
                            do_env=do_env,
                            qual_safe_vars=qual_safe_vars,
                            unqual_safe_vars=unqual_safe_vars,
                            qual_regclass_fields=qual_regclass_fields,
                            unqual_regclass_fields=unqual_regclass_fields,
                            in_routine=in_routine,
                            routine_pinned=routine_pinned,
                            atomic_unqual_flag=atomic_unqual_flag,
                            allow_clear=False, depth=depth,
                        )
                        break
            if not stmt:
                continue
            if (len(stmt) >= 2 and stmt[0] == ("IDENT", "end")
                    and stmt[1] in (("IDENT", "if"), ("IDENT", "loop"),
                                    ("IDENT", "case"))):
                cond_depth = max(0, cond_depth - 1)
                continue
            # Scan DECLARE initializers for set_config(...) side effects
            if stmt[0] == ("IDENT", "declare") and len(stmt) >= 2:
                in_declare = True
                for has_spine, is_local, _, schemas, shadows in _extract_set_config_calls(
                    stmt, env=do_env, allow_unqualified_builtins=allow_unqual
                ):
                    state.set_path(
                        has_spine, is_local=is_local, allow_clear=False,
                        schemas=schemas, shadows_pg_catalog=shadows,
                        in_unpinned_routine=in_unpinned,
                    )
                continue
            if in_declare and stmt[0][0] in ("IDENT", "QIDENT"):
                for has_spine, is_local, _, schemas, shadows in _extract_set_config_calls(
                    stmt, env=do_env, allow_unqualified_builtins=allow_unqual
                ):
                    state.set_path(
                        has_spine, is_local=is_local, allow_clear=False,
                        schemas=schemas, shadows_pg_catalog=shadows,
                        in_unpinned_routine=in_unpinned,
                    )
                continue

        can_clear = allow_clear and cond_depth == 0
        spine_on_path = state.spine_on_path
        first = stmt[0]

        if not in_do:
            if (first == ("IDENT", "begin")
                    and not (len(stmt) >= 2 and stmt[1] == ("IDENT", "atomic"))):
                state.begin()
                continue
            if (first == ("IDENT", "start") and len(stmt) >= 2
                    and stmt[1] == ("IDENT", "transaction")):
                state.begin()
                continue
            if first == ("IDENT", "end"):
                state.commit(chain=_has_and_chain(stmt))
                continue
            if first == ("IDENT", "savepoint") and len(stmt) >= 2:
                if stmt[1][0] in ("IDENT", "QIDENT"):
                    state.savepoint(stmt[1][1])
                continue
            if first == ("IDENT", "release"):
                r_idx = 1
                if r_idx < len(stmt) and stmt[r_idx] == ("IDENT", "savepoint"):
                    r_idx += 1
                if r_idx < len(stmt) and stmt[r_idx][0] in ("IDENT", "QIDENT"):
                    state.release(stmt[r_idx][1])
                continue
            if first == ("IDENT", "declare"):
                for has_spine, is_local, _, schemas, shadows in _extract_set_config_calls(
                    stmt, allow_unqualified_builtins=allow_unqual
                ):
                    state.set_path(
                        has_spine, is_local=is_local, allow_clear=False,
                        schemas=schemas, shadows_pg_catalog=shadows,
                        in_unpinned_routine=in_unpinned,
                    )
                continue
            if first == ("IDENT", "deallocate"):
                d_idx = 1
                if d_idx < len(stmt) and stmt[d_idx] == ("IDENT", "prepare"):
                    d_idx += 1
                if d_idx < len(stmt):
                    if stmt[d_idx] == ("IDENT", "all"):
                        state.prepared.clear()
                    elif stmt[d_idx][0] in ("IDENT", "QIDENT"):
                        state.prepared.pop(stmt[d_idx][1], None)
                continue
            if first == ("IDENT", "execute") and len(stmt) >= 2:
                if stmt[1][0] in ("IDENT", "QIDENT"):
                    prep_body = state.prepared.get(stmt[1][1])
                    if prep_body is not None:
                        exec_args: list[list[tuple[str, str]]] = []
                        if (len(stmt) >= 4 and stmt[2] == ("LPAREN", "(")
                                and stmt[-1] == ("RPAREN", ")")):
                            exec_args = _split_top_level(
                                stmt[3:-1], ("COMMA", ","))
                        body_sub = _subst_dollar_params(prep_body, exec_args)
                        count += _scan_token_stmts(
                            [body_sub], state,
                            in_do=False, allow_clear=can_clear,
                            in_routine=in_routine,
                            routine_pinned=routine_pinned,
                            atomic_unqual_flag=atomic_unqual_flag,
                            depth=depth + 1,
                        )
                continue

        if first == ("IDENT", "prepare"):
            if len(stmt) >= 4 and stmt[1][0] in ("IDENT", "QIDENT"):
                pdepth = 0
                as_idx = None
                for k in range(2, len(stmt)):
                    if stmt[k] == ("LPAREN", "("):
                        pdepth += 1
                    elif stmt[k] == ("RPAREN", ")"):
                        pdepth = max(0, pdepth - 1)
                    elif pdepth == 0 and stmt[k] == ("IDENT", "as"):
                        as_idx = k
                        break
                if as_idx is not None and as_idx + 1 < len(stmt):
                    state.prepared[stmt[1][1]] = stmt[as_idx + 1:]
            continue

        if first == ("IDENT", "explain"):
            if not _explain_executes(stmt):
                continue
            if (len(stmt) >= 3
                    and stmt[-3:] == [("IDENT", "with"), ("IDENT", "no"),
                                      ("IDENT", "data")]):
                continue
            inner = _strip_explain_prefix(stmt)
            if inner and inner[0] in (("IDENT", "execute"), ("IDENT", "create")):
                count += _scan_token_stmts(
                    [inner], state,
                    in_do=False, allow_clear=False,
                    in_routine=in_routine, routine_pinned=routine_pinned,
                    atomic_unqual_flag=atomic_unqual_flag,
                    depth=depth + 1,
                )
                continue
            for has_spine, is_local, _, schemas, shadows in _extract_set_config_calls(
                stmt, env=do_env if in_do else None,
                allow_unqualified_builtins=allow_unqual,
            ):
                state.set_path(
                    has_spine, is_local=is_local, allow_clear=False,
                    schemas=schemas, shadows_pg_catalog=shadows,
                    in_unpinned_routine=in_unpinned,
                )
            continue

        if first == ("IDENT", "commit"):
            if cond_depth > 0:
                if state.local_spine is False and state.session_spine:
                    state.local_spine = None
            else:
                state.commit(chain=_has_and_chain(stmt) or implicit_tx)
            continue

        if first in (("IDENT", "rollback"), ("IDENT", "abort")):
            r_idx = 1
            if (r_idx < len(stmt)
                    and stmt[r_idx] in (("IDENT", "work"),
                                        ("IDENT", "transaction"))):
                r_idx += 1
            if r_idx < len(stmt) and stmt[r_idx] == ("IDENT", "to"):
                r_idx += 1
                if r_idx < len(stmt) and stmt[r_idx] == ("IDENT", "savepoint"):
                    r_idx += 1
                if r_idx < len(stmt) and stmt[r_idx][0] in ("IDENT", "QIDENT"):
                    state.rollback_to(stmt[r_idx][1])
            elif cond_depth > 0:
                state.session_spine = (
                    state.session_spine or state.saved_session_spine
                )
                if state.local_spine is False and state.session_spine:
                    state.local_spine = None
            else:
                state.rollback(chain=_has_and_chain(stmt) or implicit_tx)
            continue

        if first == ("IDENT", "reset") and len(stmt) >= 2:
            if _is_name(stmt[1], "search_path") or stmt[1] == ("IDENT", "all"):
                state.set_path(
                    False, is_local=False, allow_clear=can_clear,
                    schemas={"public"},
                )
            continue

        if first == ("IDENT", "set"):
            idx = 1
            is_local = False
            if idx < len(stmt) and stmt[idx] in (("IDENT", "local"),
                                                 ("IDENT", "session")):
                is_local = stmt[idx][1] == "local"
                idx += 1
            if (idx + 1 < len(stmt)
                    and _is_name(stmt[idx], "search_path")
                    and stmt[idx + 1] in (("EQ", "="), ("IDENT", "to"))):
                rhs = stmt[idx + 2:]
                schemas: set[str] = set()
                ordered: list[str] = []
                if rhs == [("IDENT", "default")]:
                    has_spine = False
                    schemas.add("public")
                else:
                    has_spine = any(
                        (tok[0] in ("IDENT", "QIDENT") and tok[1] == "spine")
                        or (tok[0] == "STRING"
                            and _search_path_includes_spine(tok[1]))
                        for tok in rhs
                    )
                    for tok in rhs:
                        if tok[0] in ("IDENT", "QIDENT"):
                            ordered.append(tok[1])
                            if tok[1] not in ("$user", "spine"):
                                schemas.add(tok[1])
                        elif tok[0] == "STRING":
                            str_ord = _search_path_ordered_schemas(tok[1])
                            ordered.extend(str_ord)
                            schemas.update(
                                s for s in str_ord if s not in ("$user", "spine")
                            )
                state.set_path(
                    has_spine, is_local=is_local, allow_clear=can_clear,
                    schemas=schemas,
                    shadows_pg_catalog=_search_path_shadows_pg_catalog(ordered),
                    in_unpinned_routine=in_unpinned,
                )
                continue
            if idx + 1 < len(stmt) and stmt[idx] == ("IDENT", "schema"):
                target = stmt[idx + 1]
                schemas = set()
                ordered = []
                if target[0] == "STRING":
                    has_spine = _search_path_includes_spine(target[1])
                    ordered = _search_path_ordered_schemas(target[1])
                    schemas.update(
                        s for s in ordered if s not in ("$user", "spine")
                    )
                elif target[0] in ("IDENT", "QIDENT"):
                    has_spine = target[1] == "spine"
                    ordered = [target[1]]
                    if target[1] not in ("$user", "spine"):
                        schemas.add(target[1])
                else:
                    has_spine = False
                state.set_path(
                    has_spine, is_local=is_local, allow_clear=can_clear,
                    schemas=schemas,
                    shadows_pg_catalog=_search_path_shadows_pg_catalog(ordered),
                    in_unpinned_routine=in_unpinned,
                )
                continue

        if first == ("IDENT", "do"):
            body = _extract_do_body(stmt)
            if body is None:
                if any(t == ("IDENT", "language") for t in stmt[1:]):
                    state.set_path(True, is_local=False)
                    count += 1
                continue
            body_tokens = _sql_tokens(body)
            has_early_exit = any(
                tok in (("IDENT", "exception"), ("IDENT", "return"))
                for tok in body_tokens
            )
            started_tx = (not state.in_tx) and (not in_routine)
            if started_tx:
                state.begin()
            count += _scan_token_stmts(
                _split_statements(body_tokens), state,
                in_do=True, implicit_tx=started_tx,
                allow_clear=can_clear and not has_early_exit,
                in_routine=in_routine, routine_pinned=routine_pinned,
                atomic_unqual_flag=atomic_unqual_flag,
                depth=depth + 1,
            )
            if started_tx:
                state.commit()
            continue

        if in_do and first == ("IDENT", "execute"):
            count += _scan_dynamic_execute(
                stmt[1:], state,
                do_env=do_env,
                qual_safe_vars=qual_safe_vars,
                unqual_safe_vars=unqual_safe_vars,
                qual_regclass_fields=qual_regclass_fields,
                unqual_regclass_fields=unqual_regclass_fields,
                in_routine=in_routine, routine_pinned=routine_pinned,
                atomic_unqual_flag=atomic_unqual_flag,
                allow_clear=can_clear, depth=depth,
            )
            continue

        if in_do and first == ("IDENT", "open"):
            for_idx = None
            for k in range(1, len(stmt)):
                if stmt[k] == ("IDENT", "for"):
                    for_idx = k
                    break
            if for_idx is not None and for_idx + 1 < len(stmt):
                if stmt[for_idx + 1] == ("IDENT", "execute"):
                    count += _scan_dynamic_execute(
                        stmt[for_idx + 2:], state,
                        do_env=do_env,
                        qual_safe_vars=qual_safe_vars,
                        unqual_safe_vars=unqual_safe_vars,
                        qual_regclass_fields=qual_regclass_fields,
                        unqual_regclass_fields=unqual_regclass_fields,
                        in_routine=in_routine, routine_pinned=routine_pinned,
                        atomic_unqual_flag=atomic_unqual_flag,
                        allow_clear=False, depth=depth,
                    )
                else:
                    for has_spine, is_local, _, schemas, shadows in _extract_set_config_calls(
                        stmt[for_idx + 1:], env=do_env,
                        allow_unqualified_builtins=allow_unqual,
                    ):
                        state.set_path(
                            has_spine, is_local=is_local, allow_clear=False,
                            schemas=schemas, shadows_pg_catalog=shadows,
                            in_unpinned_routine=in_unpinned,
                        )
            continue

        if first == ("IDENT", "create"):
            if _defines_or_renames_regclass(stmt):
                state.mark_regclass_shadowed()
            is_routine_create = (
                (len(stmt) > 3 and stmt[1] == ("IDENT", "or")
                 and stmt[2] == ("IDENT", "replace")
                 and stmt[3] in (("IDENT", "function"), ("IDENT", "procedure")))
                or (len(stmt) > 1
                    and stmt[1] in (("IDENT", "function"),
                                    ("IDENT", "procedure")))
            )
            if (len(stmt) > 3
                    and stmt[1] == ("IDENT", "or")
                    and stmt[2] == ("IDENT", "replace")
                    and stmt[3] == ("IDENT", "function")):
                fn_idx = 4
            elif len(stmt) > 1 and stmt[1] == ("IDENT", "function"):
                fn_idx = 2
            else:
                fn_idx = None
            if fn_idx is not None:
                parsed = _parse_qualified_name(stmt, fn_idx)
                if parsed is not None:
                    schema, name, after = parsed
                    if (after < len(stmt)
                            and stmt[after] == ("LPAREN", "(")
                            and name == "eh_episode_guard"):
                        if schema == "spine" or (schema is None and spine_on_path):
                            count += 1
                        elif schema is not None:
                            state.guard_schemas.add(schema)
                        else:
                            state.guard_schemas.update(state.may_active_schemas)
                            if in_routine:
                                state.routine_unqual_guard = True
                                if not routine_pinned:
                                    state.unpinned_routine_unqual_guard = True
                                if atomic_unqual_flag is not None:
                                    atomic_unqual_flag[0] = True
            if is_routine_create:
                for has_spine, _, _, schemas, shadows in _extract_set_config_calls(
                    stmt, env=do_env if in_do else None,
                    allow_unqualified_builtins=allow_unqual,
                ):
                    if has_spine or shadows:
                        state.set_path(
                            has_spine, is_local=False, allow_clear=False,
                            schemas=schemas, shadows_pg_catalog=shadows,
                        )
                (is_plpgsql, is_unsafe_language, has_set_sp_attr,
                 attr_has_spine, attr_shadows_pg_catalog, attr_schemas,
                 as_body_sql, open_atomic_idx, return_expr_idx) = (
                    _extract_routine_details(stmt, current_spine=spine_on_path)
                )
                if attr_schemas:
                    state.may_active_schemas.update(attr_schemas)
                if is_unsafe_language:
                    state.set_path(True, is_local=False)
                    count += 1
                    continue
                body_state = (
                    state.fork_for_routine(
                        attr_has_spine=attr_has_spine,
                        attr_shadows_pg_catalog=attr_shadows_pg_catalog,
                    )
                    if has_set_sp_attr else state.root
                )
                if as_body_sql is not None:
                    body_tokens = _sql_tokens(as_body_sql)
                    count += _scan_token_stmts(
                        _split_statements(body_tokens), body_state,
                        in_do=is_plpgsql, allow_clear=False,
                        in_routine=True, routine_pinned=has_set_sp_attr,
                        depth=depth + 1,
                    )
                    for target in (state, state.root):
                        if body_state.routine_unqual_guard:
                            target.routine_unqual_guard = True
                        if body_state.unpinned_routine_unqual_guard:
                            target.unpinned_routine_unqual_guard = True
                        if body_state.routine_unqual_exec:
                            target.routine_unqual_exec = True
                        if body_state.routine_unqual_regclass_exec:
                            target.routine_unqual_regclass_exec = True
                        if body_state.regclass_shadowed:
                            target.mark_regclass_shadowed()
                        if has_set_sp_attr:
                            if (body_state.body_touched_spine
                                    or body_state.pinned_routine_sets_spine):
                                target.pinned_routine_sets_spine = True
                            if (body_state.body_touched_pg_catalog_shadow
                                    or body_state.pinned_routine_shadows_pg_catalog):
                                target.pinned_routine_shadows_pg_catalog = True
                    if (not has_set_sp_attr
                            and body_state.unpinned_routine_unqual_guard
                            and state.spine_on_path):
                        count += 1
                elif open_atomic_idx is not None:
                    unqual_flag = [False]
                    atomic_states.append(
                        (body_state, has_set_sp_attr, unqual_flag)
                    )
                    first_inner = stmt[open_atomic_idx:]
                    if first_inner:
                        count += _scan_token_stmts(
                            [first_inner], body_state,
                            in_do=False, allow_clear=False,
                            in_routine=True,
                            routine_pinned=has_set_sp_attr,
                            atomic_unqual_flag=unqual_flag,
                            depth=depth + 1,
                        )
                elif return_expr_idx is not None:
                    for has_spine, is_local, _, schemas, shadows in _extract_set_config_calls(
                        stmt[return_expr_idx:],
                        allow_unqualified_builtins=not body_state.pg_catalog_shadowed,
                    ):
                        body_state.set_path(
                            has_spine, is_local=is_local, allow_clear=False,
                            schemas=schemas, shadows_pg_catalog=shadows,
                            in_unpinned_routine=not has_set_sp_attr,
                        )
                    if has_set_sp_attr:
                        for target in (state, state.root):
                            if body_state.body_touched_spine:
                                target.pinned_routine_sets_spine = True
                            if body_state.body_touched_pg_catalog_shadow:
                                target.pinned_routine_shadows_pg_catalog = True
            else:
                as_query = _extract_create_as_query(stmt)
                if as_query is not None:
                    if as_query and as_query[0] == ("IDENT", "execute"):
                        count += _scan_token_stmts(
                            [as_query], state,
                            in_do=False, allow_clear=can_clear,
                            in_routine=in_routine,
                            routine_pinned=routine_pinned,
                            atomic_unqual_flag=atomic_unqual_flag,
                            depth=depth + 1,
                        )
                    else:
                        for has_spine, is_local, can_clear_q, schemas, shadows in (
                            _extract_set_config_calls(
                                as_query, env=do_env if in_do else None,
                                allow_unqualified_builtins=allow_unqual,
                            )
                        ):
                            state.set_path(
                                has_spine, is_local=is_local,
                                allow_clear=can_clear and can_clear_q,
                                schemas=schemas, shadows_pg_catalog=shadows,
                                in_unpinned_routine=in_unpinned,
                            )
                else:
                    for has_spine, _, _, schemas, shadows in _extract_set_config_calls(
                        stmt, env=do_env if in_do else None,
                        allow_unqualified_builtins=allow_unqual,
                    ):
                        if has_spine or shadows:
                            state.set_path(
                                has_spine, is_local=False, allow_clear=False,
                                schemas=schemas, shadows_pg_catalog=shadows,
                            )
            continue

        if first == ("IDENT", "alter"):
            if _defines_or_renames_regclass(stmt):
                state.mark_regclass_shadowed()
            if (len(stmt) > 3
                    and stmt[1] in (("IDENT", "function"),
                                    ("IDENT", "procedure"),
                                    ("IDENT", "routine"))):
                parsed = _parse_qualified_name(stmt, 2)
                if parsed is not None:
                    schema, name, idx = parsed
                    if idx < len(stmt) and stmt[idx] == ("LPAREN", "("):
                        pdepth = 1
                        idx += 1
                        while idx < len(stmt) and pdepth > 0:
                            if stmt[idx] == ("LPAREN", "("):
                                pdepth += 1
                            elif stmt[idx] == ("RPAREN", ")"):
                                pdepth -= 1
                            idx += 1
                    if (idx + 2 < len(stmt)
                            and stmt[idx] == ("IDENT", "rename")
                            and stmt[idx + 1] == ("IDENT", "to")
                            and _is_name(stmt[idx + 2], "eh_episode_guard")):
                        if schema == "spine" or (schema is None and spine_on_path):
                            count += 1
                        elif schema is not None:
                            state.guard_schemas.add(schema)
                        else:
                            state.guard_schemas.update(state.may_active_schemas)
                            if in_routine:
                                state.routine_unqual_guard = True
                                if not routine_pinned:
                                    state.unpinned_routine_unqual_guard = True
                                if atomic_unqual_flag is not None:
                                    atomic_unqual_flag[0] = True
                    elif (idx + 2 < len(stmt)
                          and stmt[idx] == ("IDENT", "set")
                          and stmt[idx + 1] == ("IDENT", "schema")
                          and name == "eh_episode_guard"):
                        if _is_name(stmt[idx + 2], "spine"):
                            count += 1
                        elif stmt[idx + 2][0] in ("IDENT", "QIDENT"):
                            state.guard_schemas.add(stmt[idx + 2][1])
                    else:
                        sets_spine, resets_sp, attr_schemas, shadows = (
                            _stmt_search_path_attr_info(
                                stmt[idx:], current_spine=spine_on_path
                            )
                        )
                        any_routine_guard = (
                            state.routine_unqual_guard
                            or state.root.routine_unqual_guard
                        )
                        if shadows:
                            state.mark_pg_catalog_shadowed()
                            state.root.mark_pg_catalog_shadowed()
                        if attr_schemas:
                            state.may_active_schemas.update(attr_schemas)
                            if any_routine_guard:
                                state.guard_schemas.update(attr_schemas)
                        if any_routine_guard and sets_spine:
                            count += 1
                        if any_routine_guard and resets_sp:
                            state.unpinned_routine_unqual_guard = True
                            state.root.unpinned_routine_unqual_guard = True
                            if spine_on_path or state.root.spine_on_path:
                                count += 1
                        if resets_sp:
                            if (state.pinned_routine_sets_spine
                                    or state.root.pinned_routine_sets_spine):
                                for target in (state, state.root):
                                    target.set_path(
                                        True, is_local=False, allow_clear=False
                                    )
                            if (state.pinned_routine_shadows_pg_catalog
                                    or state.root.pinned_routine_shadows_pg_catalog):
                                for target in (state, state.root):
                                    target.mark_pg_catalog_shadowed()
            elif (len(stmt) >= 6 and stmt[1] == ("IDENT", "schema")
                  and stmt[2][0] in ("IDENT", "QIDENT")
                  and stmt[3] == ("IDENT", "rename")
                  and stmt[4] == ("IDENT", "to")
                  and stmt[5][0] in ("IDENT", "QIDENT")):
                old_schema = stmt[2][1]
                new_schema = stmt[5][1]
                if old_schema in state.guard_schemas:
                    state.guard_schemas.discard(old_schema)
                    if new_schema == "spine":
                        count += 1
                    else:
                        state.guard_schemas.add(new_schema)
            else:
                for has_spine, _, _, schemas, shadows in _extract_set_config_calls(
                    stmt, env=do_env if in_do else None,
                    allow_unqualified_builtins=allow_unqual,
                ):
                    if has_spine or shadows:
                        state.set_path(
                            has_spine, is_local=False, allow_clear=False,
                            schemas=schemas, shadows_pg_catalog=shadows,
                        )
            continue

        for has_spine, is_local, can_clear_q, schemas, shadows in _extract_set_config_calls(
            stmt, env=do_env if in_do else None,
            allow_unqualified_builtins=allow_unqual,
        ):
            state.set_path(
                has_spine, is_local=is_local,
                allow_clear=can_clear and can_clear_q,
                schemas=schemas, shadows_pg_catalog=shadows,
                in_unpinned_routine=in_unpinned,
            )

    return count


def _scan_statements(
    sql: str,
    state: _TxState,
    *,
    in_do: bool = False,
    implicit_tx: bool = False,
    depth: int = 0,
) -> int:
    tokens = _sql_tokens(sql)
    return _scan_token_stmts(
        _split_statements(tokens), state,
        in_do=in_do, implicit_tx=implicit_tx,
        depth=depth,
    )


def _count_guard_definitions(sql: str) -> int:
    """Count statements in `sql` that define or bind `spine.eh_episode_guard`
    under PostgreSQL's lexical and identifier-folding rules (case-insensitive
    keywords, case-sensitive double-quoted/`U&"..."` identifiers, arbitrary
    whitespace and comments including nested `/* ... */` and CR-terminated
    `--`, string literal forms, `SET search_path` / `SET SCHEMA` /
    `set_config('search_path', ...)` with transaction/savepoint state,
    `ALTER FUNCTION|PROCEDURE|ROUTINE ... RENAME TO / SET SCHEMA`,
    `ALTER SCHEMA ... RENAME TO spine`, helper routine bodies, DDL
    `set_config`, and anonymous `DO` blocks with fail-closed dynamic
    `EXECUTE`)."""
    state = _TxState()
    return _scan_statements(sql, state) + state.retroactive_guard_hits


def _defines_guard(sql: str) -> bool:
    """Whether `sql` defines `spine.eh_episode_guard` in any PostgreSQL
    spelling."""
    return _count_guard_definitions(sql) > 0


class TheRestatedGuard(unittest.TestCase):
    """The migration restates 0127's `spine.eh_episode_guard()` whole, so a
    drift in either file's function, or a third file that replaces it, would
    otherwise go unseen at the renumbering. Reads the files only."""

    def _one(self, stem):
        found = sorted(MIGRATIONS.glob(f"[0-9][0-9][0-9][0-9]_{stem}.sql"))
        self.assertEqual(len(found), 1, f"migrations named *_{stem}.sql: "
                         f"{[p.name for p in found]}")
        return found[0]

    def _guard(self, path, create):
        text = path.read_text(encoding="utf-8")
        head = create + " FUNCTION spine.eh_episode_guard()"
        self.assertEqual(text.count(head), 1, f"{path.name} does not define the "
                         f"guard once with {head!r}")
        self.assertEqual(
            _count_guard_definitions(text), 1,
            f"{path.name} defines spine.eh_episode_guard more than once "
            "across PostgreSQL spellings")
        start = text.index(head)
        end = text.index("\nEND $$;\n", start) + len("\nEND $$;\n")
        return text[start:end]

    def test_T1_the_migration_s_guard_is_0127_s_text_but_one_arm(self):
        """PROPERTY: the function text in the migration equals 0127's
        `eh_episode_guard` except `CREATE OR REPLACE` and the one widened
        `clock_uncertain` arm, and no other migration defines the
        function."""
        mine, theirs = self._one(RESTATING), self._one(RESTATED)
        new = self._guard(mine, "CREATE OR REPLACE")
        old = self._guard(theirs, "CREATE")
        self.assertEqual(old.count(ARM_0127), 1,
                         f"{theirs.name}'s clock_uncertain arm is not 0127's")
        self.assertEqual(new.count(ARM_WIDENED), 1,
                         f"{mine.name}'s clock_uncertain arm is not the one "
                         "widened arm")
        restated = new.replace("CREATE OR REPLACE FUNCTION", "CREATE FUNCTION",
                               1).replace(ARM_WIDENED, ARM_0127)
        drift = "".join(difflib.unified_diff(
            old.splitlines(True), restated.splitlines(True), theirs.name,
            mine.name + " (its one arm restored)", n=1))
        self.assertEqual(restated, old, f"{mine.name}'s guard differs from "
                         f"{theirs.name}'s beyond its one arm:\n{drift[:4000]}")
        definers = sorted(p.name for p in MIGRATIONS.glob("*.sql")
                          if _defines_guard(p.read_text(encoding="utf-8")))
        self.assertEqual(definers, sorted([theirs.name, mine.name]),
                         "another migration defines spine.eh_episode_guard(), so "
                         f"restating 0127's text would undo it: {definers}")

    def test_guard_scanner_catches_every_postgresql_spelling(self):
        """PROPERTY (#1189): `_defines_guard` detects `spine.eh_episode_guard`
        regardless of keyword case, identifier quoting, Unicode escapes,
        whitespace, comments (including nested block comments and CR-only line
        comments), string literal forms, `SET search_path` / `SET SCHEMA` /
        `set_config`, transaction/savepoint state, `ALTER FUNCTION|ROUTINE`,
        and anonymous `DO` blocks including static `EXECUTE`."""
        body = " RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
        fbody = " RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$;"
        positives = [
            ("lowercase",
             "create or replace function spine.eh_episode_guard()" + body),
            ("lowercase_without_replace",
             "create function spine.eh_episode_guard()" + body),
            ("mixed_case_keywords_and_unquoted_idents",
             "CrEaTe Or RePlAcE FuNcTiOn SpInE.Eh_EpIsOdE_GuArD()" + body),
            ("both_quoted",
             'CREATE OR REPLACE FUNCTION "spine"."eh_episode_guard"()' + body),
            ("quoted_schema_spaced_dot_and_paren",
             'CREATE FUNCTION "spine" . eh_episode_guard ()' + body),
            ("quoted_func",
             'CREATE OR REPLACE FUNCTION spine."eh_episode_guard"()' + body),
            ("no_space_before_quoted_schema",
             'CREATE FUNCTION"spine"."eh_episode_guard"()' + body),
            ("comments_and_newlines_between_every_token",
             "CREATE /* c */ OR -- c\n REPLACE\tFUNCTION\n"
             "spine /* c */ . -- d\n eh_episode_guard /* e */ ()" + body),
            ("cr_only_line_comment_before_definition",
             "-- comment ended by CR only\r"
             "CREATE FUNCTION spine.eh_episode_guard()" + body),
            ("comments_without_spaces",
             "CREATE/*1*/OR/*2*/REPLACE/*3*/FUNCTION/*4*/"
             "spine/*5*/./*6*/eh_episode_guard/*7*/()" + body),
            ("nested_block_comment_before_definition",
             "/* outer /* inner */ still comment */ "
             "CREATE FUNCTION spine.eh_episode_guard()" + body),
            ("preceded_by_escape_string_ending_with_escaped_backslash",
             r"SELECT E'ends with \\'; "
             "CREATE FUNCTION spine.eh_episode_guard()" + body),
            ("preceded_by_standard_string_ending_with_backslash",
             r"SELECT 'trailing\'; "
             "CREATE FUNCTION spine.eh_episode_guard()" + body),
            ("preceded_by_dollar_quoted_function_with_nested_tag",
             "CREATE FUNCTION spine.other() RETURNS void LANGUAGE plpgsql AS "
             "$outer$ BEGIN PERFORM $inner$ hi $inner$; END $outer$; "
             "CREATE OR REPLACE FUNCTION spine.eh_episode_guard()" + body),
            ("unicode_quoted_identifiers",
             r'CREATE FUNCTION U&"\0073pine".U&"eh_episode_guard"()' + body),
            ("unicode_quoted_with_custom_uescape",
             'CREATE FUNCTION U&"!0073pine" UESCAPE \'!\'.eh_episode_guard()'
             + body),
            ("set_search_path_to_spine",
             "SET search_path TO spine, public;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("set_local_search_path_quoted_spine",
             'BEGIN; SET LOCAL search_path = "spine"; '
             'CREATE FUNCTION "eh_episode_guard"()' + body + " COMMIT;"),
            ("set_search_path_string_literal",
             "SET search_path = 'spine, public';\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            # Item 1: SET [SESSION | LOCAL] SCHEMA
            ("set_schema_spine",
             "SET SCHEMA 'spine';\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("set_local_schema_spine_in_tx",
             "BEGIN; SET LOCAL SCHEMA 'spine'; "
             "CREATE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("set_session_schema_spine",
             "SET SESSION SCHEMA 'spine'; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            # Item 4: multiline string concatenation, U&'...', E'...' escapes,
            # and set_config in WITH / VALUES / parens / casts / named args
            ("multiline_continued_string_in_set_schema",
             "SET SCHEMA 'spi' -- comment\n 'ne';\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("unicode_string_literal_in_set_schema",
             r"SET SCHEMA U&'\0073pine';" + "\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("unicode_string_literal_with_uescape_in_set_schema",
             "SET SCHEMA U&'!0073pine' UESCAPE '!';\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("escape_string_hex_in_set_schema",
             r"SET SCHEMA E'\x73pine';" + "\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("escape_string_octal_in_set_schema",
             r"SET SCHEMA E'\163pine';" + "\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("escape_string_unicode_u_and_U_in_set_schema",
             r"SET SCHEMA E'\u0073\U00000070ine';" + "\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("select_set_config_search_path",
             "SELECT pg_catalog.set_config('search_path', 'spine, public', false);\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("with_cte_set_config",
             "WITH c AS (SELECT set_config('search_path', 'spine', false)) "
             "SELECT * FROM c;\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("values_set_config",
             "VALUES (set_config('search_path', 'spine', false));\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("parenthesized_select_set_config",
             "(SELECT set_config('search_path', 'spine', false));\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("set_config_with_casts_and_named_arrow_args",
             "SELECT set_config("
             "new_value => 'spine'::text, "
             "setting_name => CAST('search_path' AS text), "
             "is_local => false::boolean);\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("set_config_with_named_assign_args_and_concat",
             "SELECT set_config("
             "setting_name := 'search_' || 'path', "
             "new_value := 'spi'\n'ne', "
             "is_local := 'f'::bool);\n"
             "CREATE FUNCTION eh_episode_guard()" + body),
            # Item 3: ALTER FUNCTION and ALTER ROUTINE
            ("alter_function_rename_to_guard_in_spine",
             "ALTER FUNCTION spine.tmp_guard() RENAME TO eh_episode_guard;"),
            ("alter_function_set_schema_spine",
             "ALTER FUNCTION public.eh_episode_guard() SET SCHEMA spine;"),
            ("alter_routine_rename_to_guard_in_spine",
             "ALTER ROUTINE spine.tmp_guard() RENAME TO eh_episode_guard;"),
            ("alter_routine_set_schema_spine",
             "ALTER ROUTINE public.eh_episode_guard() SET SCHEMA spine;"),
            # Item 2: DO blocks (direct DDL, tagged/single-quoted, EXECUTE,
            # SET search_path persisting across DO, PL/pgSQL control flow)
            ("do_block_direct_create_function",
             "DO $$ BEGIN CREATE OR REPLACE FUNCTION spine.eh_episode_guard()"
             + fbody + " END $$;"),
            ("do_block_language_tagged_dollar_quote",
             "DO LANGUAGE plpgsql $blk$ DECLARE x int := 1; BEGIN "
             "IF true THEN create function spine.eh_episode_guard()"
             + fbody + " END IF; END $blk$;"),
            ("do_block_single_quoted_body",
             "DO 'BEGIN CREATE FUNCTION spine.eh_episode_guard()"
             " RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$;"
             " END';"),
            ("do_block_static_execute_string",
             "DO $$ BEGIN EXECUTE 'CREATE OR REPLACE FUNCTION "
             "spine.eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
             "AS $f$ BEGIN RETURN NEW; END $f$'; END $$;"),
            ("do_block_static_execute_concat_and_format",
             "DO $$ BEGIN EXECUTE format("
             "'CREATE OR REPLACE FUNCTION %I.%I() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', "
             "'spine', 'eh_episode_guard'); END $$;"),
            ("do_block_sets_local_search_path_for_following_create",
             "BEGIN; DO $$ BEGIN SET LOCAL search_path = spine; END $$; "
             "CREATE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("do_block_perform_set_config_persists",
             "DO $$ BEGIN PERFORM set_config('search_path', 'spine', false); "
             "END $$; CREATE FUNCTION eh_episode_guard()" + body),
            ("do_block_alter_routine_inside_case",
             "DO $$ BEGIN CASE 1 WHEN 1 THEN "
             "ALTER ROUTINE public.eh_episode_guard() SET SCHEMA spine; "
             "END CASE; END $$;"),
            # Item 5: COMMIT AND CHAIN, SAVEPOINT / ROLLBACK TO / RELEASE
            ("commit_and_chain_preserves_committed_spine_on_subsequent_rollback",
             "BEGIN; SET search_path = spine; COMMIT AND CHAIN; "
             "SET search_path = public; ROLLBACK; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("savepoint_rollback_to_restores_spine",
             "BEGIN; SET search_path = spine; SAVEPOINT s1; "
             "SET search_path = public; ROLLBACK TRANSACTION TO SAVEPOINT s1; "
             "CREATE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("savepoint_release_keeps_spine",
             "BEGIN; SAVEPOINT s1; SET search_path = spine; "
             "RELEASE SAVEPOINT s1; "
             "CREATE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("preceded_by_positional_param_dollar_digits",
             "SELECT $1 + $2; "
             "CREATE FUNCTION spine.eh_episode_guard()" + body),
            ("utf8_bom_prefix",
             "\ufeffcreate function spine.eh_episode_guard()" + body),
            # Side-Kick Round-1 [P1-1]: autocommit LOCAL / DO transaction scoping
            ("p1_1a_autocommit_set_config_local_reverts_immediately",
             "SET search_path = spine; "
             "SELECT set_config('search_path', 'public', true); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_1a_autocommit_set_local_reverts_immediately",
             "SET search_path = spine; "
             "SET LOCAL search_path = public; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_1b_autocommit_do_set_local_reverts_at_do_exit",
             "SET search_path = spine; "
             "DO $$ BEGIN SET LOCAL search_path = public; END $$; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_1c_autocommit_do_rollback_restores_outer_spine_inside_do",
             "SET search_path = spine; "
             "DO $$ BEGIN SET search_path = public; ROLLBACK; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $$;"),
            ("p1_1c_autocommit_do_rollback_restores_outer_spine_after_do",
             "SET search_path = spine; "
             "DO $$ BEGIN SET search_path = public; ROLLBACK; END $$; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_1c_autocommit_do_set_local_spine_active_inside_same_do",
             "DO $$ BEGIN SET LOCAL search_path = spine; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $$;"),
            # Side-Kick Round-1 [P1-2]: empty BEGIN ATOMIC END; must not leak depth
            ("p1_2_empty_begin_atomic_end_does_not_swallow_tx_end",
             "SET search_path = spine; BEGIN; "
             "CREATE FUNCTION spine.noop() RETURNS void LANGUAGE sql "
             "BEGIN ATOMIC END; "
             "SET LOCAL search_path = public; END; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_2_empty_begin_atomic_end_before_language_option",
             "SET search_path = spine; BEGIN; "
             "CREATE FUNCTION spine.noop() RETURNS void "
             "BEGIN ATOMIC END LANGUAGE sql; "
             "SET LOCAL search_path = public; END; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_2_nonempty_begin_atomic_end_with_trailing_option",
             "SET search_path = spine; BEGIN; "
             "CREATE FUNCTION spine.noop() RETURNS int "
             "BEGIN ATOMIC SELECT 1; END LANGUAGE sql; "
             "SET LOCAL search_path = public; END; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_2_begin_atomic_stored_body_set_config_does_not_execute",
             "SET search_path = spine; "
             "CREATE FUNCTION spine.noop() RETURNS text LANGUAGE sql "
             "BEGIN ATOMIC SELECT set_config('search_path', 'public', false); "
             "END; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            # Side-Kick Round-1 [P1-3]: CREATE ... AS executing set_config
            ("p1_3_create_temp_table_as_select_set_config",
             "CREATE TEMP TABLE _t AS "
             "SELECT set_config('search_path', 'spine', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_3_create_unlogged_table_as_select_set_config",
             "CREATE UNLOGGED TABLE _t AS "
             "SELECT set_config('search_path', 'spine', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_3_create_materialized_view_as_select_set_config",
             "CREATE MATERIALIZED VIEW _mv AS "
             "SELECT set_config('search_path', 'spine', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_3_select_into_temp_table_set_config",
             "SELECT set_config('search_path', 'spine', false) INTO TEMP _t; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_3_create_matview_with_no_data_does_not_clear_spine",
             "SET search_path = spine; "
             "CREATE MATERIALIZED VIEW _mv AS "
             "SELECT set_config('search_path', 'public', false) WITH NO DATA; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            # Side-Kick Round-1 [P1-4]: stripped PL/pgSQL control headers
            ("p1_4_do_if_header_set_config",
             "DO $$ BEGIN "
             "IF set_config('search_path', 'spine', false) IS NOT NULL THEN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END IF; END $$;"),
            ("p1_4_do_elsif_header_set_config",
             "DO $$ BEGIN IF false THEN NULL; "
             "ELSIF set_config('search_path', 'spine', false) IS NOT NULL THEN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END IF; END $$;"),
            ("p1_4_do_for_header_set_config",
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT set_config('search_path', 'spine', false) LOOP "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END LOOP; END $$;"),
            ("p1_4_do_for_in_execute_header_set_config",
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN EXECUTE 'SELECT set_config(''search_path'', ''spine'', false)' LOOP "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END LOOP; END $$;"),
            ("p1_4_do_while_header_set_config",
             "DO $$ BEGIN "
             "WHILE set_config('search_path', 'spine', false) = 'spine' LOOP "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " EXIT; END LOOP; END $$;"),
            ("p1_4_do_case_when_header_set_config",
             "DO $$ BEGIN "
             "CASE set_config('search_path', 'spine', false) WHEN 'spine' THEN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END CASE; END $$;"),
            # Side-Kick Round-1 [P1-5]: multi-word/length typed literals,
            # COLLATE, and PostgreSQL boolean prefixes / expressions
            ("p1_5_execute_character_varying_typed_literal",
             "DO $$ BEGIN EXECUTE character varying "
             "'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$';"
             " END $$;"),
            ("p1_5_execute_varchar_length_typed_literal",
             "DO $$ BEGIN EXECUTE varchar(500) "
             "'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$';"
             " END $$;"),
            ("p1_5_set_config_character_varying_typed_literal",
             "SELECT set_config('search_path', character varying 'spine', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_5_execute_with_collate_clause",
             "DO $$ BEGIN EXECUTE "
             "'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$' "
             'COLLATE "C"; END $$;'),
            ("p1_5_set_config_bool_prefix_y_local_in_tx",
             "SET search_path = spine; BEGIN; "
             "SELECT set_config('search_path', 'public', 'y'::boolean); "
             "COMMIT; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_5_set_config_bool_not_false_local_in_tx",
             "SET search_path = spine; BEGIN; "
             "SELECT set_config('search_path', 'public', NOT false); "
             "COMMIT; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_5_set_config_bool_func_prefix_ye_local_in_tx",
             "SET search_path = spine; BEGIN; "
             "SELECT set_config('search_path', 'public', pg_catalog.bool('ye')); "
             "COMMIT; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            # Side-Kick Round-1 [P2-1]: 3-part format, width/positional format
            # specifiers, and non-executing EXPLAIN / PREPARE
            ("p2_1_execute_three_part_catalog_format",
             "DO $$ BEGIN EXECUTE postgres.pg_catalog.format("
             "'CREATE OR REPLACE FUNCTION %I.%I() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', "
             "'spine', 'eh_episode_guard'); END $$;"),
            ("p2_1_execute_format_width_and_positional_specifiers",
             "DO $$ BEGIN EXECUTE format("
             "'CREATE OR REPLACE FUNCTION %1s.%-1s() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', "
             "'spine', 'eh_episode_guard'); END $$;"),
            ("p2_1_execute_format_positional_identifier_specifiers",
             "DO $$ BEGIN EXECUTE format("
             "'CREATE OR REPLACE FUNCTION %2$1I.%1$-1I() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', "
             "'eh_episode_guard', 'spine'); END $$;"),
            ("p2_1_execute_format_indirect_star_width",
             "DO $$ BEGIN EXECUTE format("
             "'CREATE OR REPLACE FUNCTION %*s.%3$*1$s() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', "
             "1, 'spine', 'eh_episode_guard'); END $$;"),
            ("p2_1_explain_without_analyze_does_not_clear_spine",
             "SET search_path = spine; "
             "EXPLAIN SELECT set_config('search_path', 'public', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p2_1_explain_analyze_false_does_not_clear_spine",
             "SET search_path = spine; "
             "EXPLAIN (ANALYZE false) SELECT set_config('search_path', 'public', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p2_1_prepare_does_not_clear_spine",
             "SET search_path = spine; "
             "PREPARE p AS SELECT set_config('search_path', 'public', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p2_1_explain_analyze_executes_set_config_spine",
             "EXPLAIN ANALYZE SELECT set_config('search_path', 'spine', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p2_1_explain_option_analyze_executes_set_config_spine",
             "EXPLAIN (COSTS OFF, ANALYZE) "
             "SELECT set_config('search_path', 'spine', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            # Round-2 Lattice & Attacker findings (P1-1..P1-6, P2-1, P2-2)
            ("r2_p1_1_explain_analyze_no_does_not_clear_spine",
             "SET search_path = spine; "
             "EXPLAIN (ANALYZE no) SELECT set_config('search_path', 'public', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_1_explain_analyze_f_does_not_clear_spine",
             "SET search_path = spine; "
             "EXPLAIN (ANALYZE f) SELECT set_config('search_path', 'public', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_1_explain_analyze_of_does_not_clear_spine",
             "SET search_path = spine; "
             "EXPLAIN (ANALYZE of) SELECT set_config('search_path', 'public', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_2_alter_table_set_default_does_not_clear_spine",
             "SET search_path = spine; "
             "ALTER TABLE _t ALTER COLUMN x SET DEFAULT "
             "set_config('search_path', 'public', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_2_alter_policy_using_does_not_clear_spine",
             "SET search_path = spine; "
             "ALTER POLICY _p ON _t USING "
             "(set_config('search_path', 'public', false) IS NOT NULL); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_2_select_where_false_does_not_clear_spine",
             "SET search_path = spine; "
             "SELECT set_config('search_path', 'public', false) WHERE false; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_2_select_limit_zero_does_not_clear_spine",
             "SET search_path = spine; "
             "SELECT set_config('search_path', 'public', false) LIMIT 0; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_2_select_case_when_false_does_not_clear_spine",
             "SET search_path = spine; "
             "SELECT CASE WHEN false THEN "
             "set_config('search_path', 'public', false) END; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_2_select_short_circuit_and_does_not_clear_spine",
             "SET search_path = spine; "
             "SELECT false AND set_config('search_path', 'public', false) IS NOT NULL; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_3_unknown_is_local_clearing_fails_closed",
             "SET search_path = spine; "
             "SELECT set_config('search_path', 'public', current_setting('x') = 'y'); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_3_bool_eq_1_eq_1_local_in_tx",
             "SET search_path = spine; BEGIN; "
             "SELECT set_config('search_path', 'public', 1 = 1); COMMIT; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_3_bool_null_is_null_local_in_tx",
             "SET search_path = spine; BEGIN; "
             "SELECT set_config('search_path', 'public', NULL IS NULL); COMMIT; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_3_bool_plus_one_cast_local_in_tx",
             "SET search_path = spine; BEGIN; "
             "SELECT set_config('search_path', 'public', (+1)::boolean); COMMIT; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_3_bool_hex_0x1_cast_local_in_tx",
             "SET search_path = spine; BEGIN; "
             "SELECT set_config('search_path', 'public', 0x1::boolean); COMMIT; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_3_bool_coalesce_null_true_local_in_tx",
             "SET search_path = spine; BEGIN; "
             "SELECT set_config('search_path', 'public', COALESCE(NULL, true)); COMMIT; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_4_do_exception_subtx_rollback_does_not_clear_spine",
             "SET search_path = spine; "
             "DO $$ BEGIN SET search_path = public; RAISE EXCEPTION 'rollback'; "
             "EXCEPTION WHEN others THEN NULL; END $$; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_4_do_if_false_branch_does_not_clear_spine",
             "SET search_path = spine; "
             "DO $$ BEGIN IF false THEN PERFORM 1; SET search_path = public; END IF; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $$;"),
            ("r2_p1_4_do_case_branch_does_not_clear_spine",
             "SET search_path = spine; "
             "DO $$ BEGIN CASE WHEN false THEN SET search_path = public; END CASE; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $$;"),
            ("r2_p1_5_prepare_and_execute_sets_spine",
             "PREPARE p AS SELECT set_config('search_path', 'spine', false); "
             "EXECUTE p; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_5_prepare_param_and_execute_sets_spine",
             "PREPARE p(text) AS SELECT set_config('search_path', $1, false); "
             "EXECUTE p('spine'); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_6_format_null_arg_evaluates_to_empty_string",
             "DO $$ BEGIN EXECUTE format("
             "'CREATE OR REPLACE FUNCTION %s%I.%I() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', "
             "NULL, 'spine', 'eh_episode_guard'); END $$;"),
            ("r2_p1_6_format_variadic_array",
             "DO $$ BEGIN EXECUTE format("
             "'CREATE OR REPLACE FUNCTION %I.%I() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', "
             "VARIADIC ARRAY['spine', 'eh_episode_guard']); END $$;"),
            ("r2_p1_6_execute_concat_and_concat_ws",
             "DO $$ BEGIN EXECUTE concat("
             "'CREATE OR REPLACE FUNCTION ', "
             "concat_ws('.', 'spine', 'eh_episode_guard'), "
             "'() RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$');"
             " END $$;"),
            ("r2_p1_6_execute_replace",
             "DO $$ BEGIN EXECUTE replace("
             "'CREATE OR REPLACE FUNCTION X.Y() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', "
             "'X.Y', 'spine.eh_episode_guard'); END $$;"),
            ("r2_p1_6_do_declare_var_execute",
             "DO $$ DECLARE q text := "
             "'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$'; "
             "BEGIN EXECUTE q; END $$;"),
            ("r2_p1_6_execute_scalar_subquery",
             "DO $$ BEGIN EXECUTE (SELECT "
             "'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$');"
             " END $$;"),
            ("r2_p1_6_execute_using_set_config_params",
             "DO $$ BEGIN EXECUTE 'SELECT set_config($1, $2, $3)' "
             "USING 'search_path', 'spine', false; END $$; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_6_open_cursor_for_execute_sets_spine",
             "DO $$ DECLARE c refcursor; BEGIN "
             "OPEN c FOR EXECUTE 'SELECT set_config(''search_path'', ''spine'', false)'; "
             "END $$; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p2_2_unresolved_dynamic_execute_mentions_guard",
             "DO $$ DECLARE q text; BEGIN "
             "SELECT 'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$' INTO q; "
             "EXECUTE q; END $$;"),
            ("r2_p2_2_unresolved_dynamic_execute_mentions_set_config",
             "DO $$ DECLARE q text; BEGIN "
             "SELECT 'SELECT set_config(''search_path'', ''spine'', false)' INTO q; "
             "EXECUTE q; END $$; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p2_1_alter_schema_rename_to_spine",
             "CREATE FUNCTION spine_new.eh_episode_guard()" + body + " "
             "ALTER SCHEMA spine_new RENAME TO spine;"),
            ("r2_p2_1_alter_schema_chained_rename_to_spine",
             "CREATE FUNCTION s_stage.eh_episode_guard()" + body + " "
             "ALTER SCHEMA s_stage RENAME TO s_mid; "
             "ALTER SCHEMA s_mid RENAME TO spine;"),
            # Round-3 surgical lattice gaps (P1-1..P1-3, P2-1)
            ("r3_p1_1_do_early_return_does_not_clear_spine",
             "SET search_path = spine; "
             "DO $$ BEGIN RETURN; SET search_path = public; END $$; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r3_p1_1_do_conditional_commit_does_not_clobber_saved_spine",
             "SET search_path = spine; "
             "DO $$ BEGIN SET search_path = public; "
             "IF false THEN COMMIT; END IF; ROLLBACK; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $$;"),
            ("r3_p1_1_do_conditional_rollback_does_not_clear_spine",
             "DO $$ BEGIN SET search_path = spine; "
             "IF false THEN ROLLBACK; END IF; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $$;"),
            ("r3_p1_1_do_conditional_rollback_may_restore_saved_spine",
             "SET search_path = spine; "
             "DO $$ BEGIN SET search_path = public; "
             "IF true THEN ROLLBACK; END IF; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $$;"),
            ("r3_p1_1_do_conditional_var_overwrite_fails_closed",
             "DO $$ DECLARE q text := "
             "'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$'; "
             "BEGIN IF false THEN q := 'SELECT 1'; END IF; EXECUTE q; END $$;"),
            ("r3_p1_1_do_inner_declare_shadow_fails_closed",
             "DO $$ DECLARE q text := "
             "'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$'; "
             "BEGIN DECLARE q text := 'SELECT 1'; BEGIN NULL; END; "
             "EXECUTE q; END $$;"),
            ("r3_p1_2_set_config_unresolved_new_value_fails_closed",
             "SELECT set_config('search_path', current_setting('app.target'), false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r3_p1_2_set_config_unresolved_setting_with_spine_fails_closed",
             "SELECT set_config(trim(' search_path '), 'spine', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r3_p1_3_explain_analyze_execute_prepared_plan",
             "PREPARE p AS SELECT set_config('search_path', 'spine', false); "
             "EXPLAIN ANALYZE EXECUTE p; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r3_p1_3_explain_options_analyze_execute_prepared_plan_with_arg",
             "PREPARE p(text) AS SELECT set_config('search_path', $1, false); "
             "EXPLAIN (ANALYZE, COSTS OFF) EXECUTE p('spine'); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r3_p2_1_do_select_into_strict_var_split_guard_name",
             "DO $$ DECLARE a text := 'eh_'; b text := 'episode_guard'; ddl text; "
             "BEGIN SELECT 'CREATE OR REPLACE FUNCTION spine.' || a || b || "
             "'() RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$' "
             "INTO STRICT ddl; EXECUTE ddl; END $$;"),
            # Final Round-3 fail-closed witnesses (all 12 live PG18 bypasses)
            ("f3_p1_1_top_level_declare_cursor_set_config_spine",
             "BEGIN; DECLARE c CURSOR FOR "
             "SELECT set_config('search_path', 'spine', false); "
             "FETCH ALL FROM c; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("f3_p1_2a_helper_function_plpgsql_defines_guard",
             "CREATE FUNCTION spine.helper() RETURNS void LANGUAGE plpgsql AS "
             "$h$ BEGIN EXECUTE 'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$'; END $h$; "
             "SELECT spine.helper();"),
            ("f3_p1_2b_helper_procedure_sets_search_path_spine",
             "CREATE PROCEDURE spine.helper() LANGUAGE plpgsql AS "
             "$h$ BEGIN SET search_path = spine; END $h$; "
             "CALL spine.helper(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3_p1_2c_helper_function_begin_atomic_sets_spine",
             "CREATE FUNCTION spine.helper() RETURNS text LANGUAGE sql "
             "BEGIN ATOMIC SELECT set_config('search_path', 'spine', false); END; "
             "SELECT spine.helper(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3_p1_2c_helper_function_set_search_path_attr_defines_unqualified_guard",
             "CREATE FUNCTION spine.helper() RETURNS void LANGUAGE plpgsql "
             "SET search_path = spine AS $h$ BEGIN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $h$; SELECT spine.helper();"),
            ("f3_p1_2c_helper_function_sql_return_set_config",
             "CREATE FUNCTION spine.helper() RETURNS text LANGUAGE sql "
             "RETURN set_config('search_path', 'spine', false); "
             "SELECT spine.helper(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3_p1_3a_execute_case_when_fails_closed",
             "DO $$ BEGIN EXECUTE CASE WHEN true THEN "
             "'CREATE OR REPLACE FUNCTION spine.' || 'eh_' || 'episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$' END; "
             "END $$;"),
            ("f3_p1_3b_execute_substr_fails_closed",
             "DO $$ BEGIN EXECUTE substr("
             "'XCREATE OR REPLACE FUNCTION spine.' || 'eh_' || 'episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', 2); "
             "END $$;"),
            ("f3_p1_3c_execute_if_mutated_var_fails_closed",
             "DO $$ DECLARE q text := 'SELECT 1'; BEGIN "
             "IF true THEN q := 'CREATE OR REPLACE FUNCTION spine.' || 'eh_' || "
             "'episode_guard() RETURNS trigger LANGUAGE plpgsql "
             "AS $f$ BEGIN RETURN NEW; END $f$'; END IF; "
             "EXECUTE q; END $$;"),
            ("f3_p1_3d_execute_multi_target_select_into_fails_closed",
             "DO $$ DECLARE a text; b text; BEGIN "
             "SELECT 'CREATE OR REPLACE FUNCTION spine.' || 'eh_' || 'episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', 'x' "
             "INTO a, b; EXECUTE a; END $$;"),
            ("f3_p1_3e_execute_split_search_path_fails_closed",
             "DO $$ DECLARE k text := substr('Xsearch_' || 'path', 2); BEGIN "
             "EXECUTE format('SELECT set_' || 'config(%L, %L, false)', k, 'spine'); "
             "END $$; CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3_p1_3_format_alter_table_unsafe_percent_s_fails_closed",
             "DO $$ DECLARE act text := substr('X; CREATE FUNCTION ...', 2); BEGIN "
             "EXECUTE format('ALTER TABLE %I.%I %s', 'spine', 't', act); END $$;"),
            ("f3_p1_4a_multi_schema_search_path_alter_schema_rename",
             "SET search_path = pg_catalog, spine_new; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " "
             "ALTER SCHEMA spine_new RENAME TO spine;"),
            ("f3_p1_4b_local_override_then_commit_alter_schema_rename",
             "SET search_path = spine_new; BEGIN; SET LOCAL search_path = public; "
             "COMMIT; CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " "
             "ALTER SCHEMA spine_new RENAME TO spine;"),
            ("f3_p1_5_depth_exceeding_8_fails_closed",
             "DO $d0$ BEGIN DO $d1$ BEGIN DO $d2$ BEGIN DO $d3$ BEGIN "
             "DO $d4$ BEGIN DO $d5$ BEGIN DO $d6$ BEGIN DO $d7$ BEGIN "
             "DO $d8$ BEGIN DO $d9$ BEGIN "
             "CREATE OR REPLACE FUNCTION spine.eh_episode_guard()" + fbody
             + " END $d9$; END $d8$; END $d7$; END $d6$; END $d5$; "
             "END $d4$; END $d3$; END $d2$; END $d1$; END $d0$;"),
            # Pre-push Final Round-3 surgical witnesses (P1-1, P1-2, P1-3)
            ("f3b_p1_1_atk2a_safe_action_extra_alter_clause_fails_closed",
             "DO $$ DECLARE r record; actions text := ''; BEGIN "
             "actions := actions || pg_catalog.format("
             "'ENABLE ALWAYS TRIGGER %I, ALTER COLUMN x TYPE text USING set_config(%L, %L, false)', "
             "r.trg, 'search_path', 'spine'); "
             "EXECUTE pg_catalog.format('ALTER TABLE %I.%I %s', r.sch, r.tbl, actions); "
             "END $$;"),
            ("f3b_p1_1_atk2a_static_alter_table_type_using_sets_spine",
             "ALTER TABLE _t ALTER COLUMN x TYPE text "
             "USING set_config('search_path', 'spine', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3b_p1_1_atk2b_reused_for_regclass_record_fails_closed",
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class'::regclass AS rel LOOP NULL; END LOOP; "
             "FOR r IN SELECT '(SELECT 1) t' AS rel LOOP "
             "EXECUTE format('SELECT 1 FROM %s WHERE %I IS NOT NULL "
             "AND NOT spine.is_visible_text(%I)', r.rel, 'c', 'c'); "
             "END LOOP; END $$;"),
            ("f3b_p1_1_atk2b_non_final_regclass_cast_fails_closed",
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT ('pg_class'::regclass::text || ' x') AS rel LOOP "
             "EXECUTE format('SELECT 1 FROM %s WHERE %I IS NOT NULL "
             "AND NOT spine.is_visible_text(%I)', r.rel, 'c', 'c'); "
             "END LOOP; END $$;"),
            ("f3b_p1_1_atk2c_select_1_from_arbitrary_fn_fails_closed",
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class'::regclass AS rel LOOP "
             "EXECUTE format('SELECT 1 FROM %s WHERE evil_fn(%I)', r.rel, 'c'); "
             "END LOOP; END $$;"),
            ("f3b_p1_2_atk1a_unpinned_routine_then_set_search_path_spine",
             "CREATE FUNCTION spine.helper() RETURNS void LANGUAGE plpgsql AS "
             "$h$ BEGIN CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $h$; SET search_path = spine; SELECT spine.helper();"),
            ("f3b_p1_2_atk1b_routine_then_alter_function_set_search_path_spine",
             "CREATE FUNCTION spine.helper() RETURNS void LANGUAGE plpgsql AS "
             "$h$ BEGIN CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $h$; ALTER FUNCTION spine.helper() SET search_path = spine; "
             "SELECT spine.helper();"),
            ("f3b_p1_2_atk1b_procedure_then_alter_procedure_set_search_path_spine",
             "CREATE PROCEDURE spine.helper() LANGUAGE plpgsql AS "
             "$h$ BEGIN CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END $h$; ALTER PROCEDURE spine.helper() SET search_path = spine; "
             "CALL spine.helper();"),
            ("f3b_p1_2_atk1c_begin_atomic_end_set_search_path_spine",
             "CREATE PROCEDURE spine.helper() LANGUAGE sql "
             "BEGIN ATOMIC "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + fbody
             + " END SET search_path = spine; CALL spine.helper();"),
            ("f3b_p1_3_atk3a_create_view_then_select",
             "CREATE VIEW _v AS SELECT set_config('search_path', 'spine', false); "
             "SELECT * FROM _v; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3b_p1_3_atk3b_create_matview_with_no_data_then_refresh",
             "CREATE MATERIALIZED VIEW _mv AS "
             "SELECT set_config('search_path', 'spine', false) WITH NO DATA; "
             "REFRESH MATERIALIZED VIEW _mv; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3b_p1_3_atk3c_create_table_default_then_insert",
             "CREATE TABLE _t (x text DEFAULT set_config('search_path', 'spine', false)); "
             "INSERT INTO _t DEFAULT VALUES; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3b_p1_3_atk3d_create_table_check_then_insert",
             "CREATE TABLE _t (x int CHECK (set_config('search_path', 'spine', false) IS NOT NULL)); "
             "INSERT INTO _t VALUES (1); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3b_p1_3_atk3e_create_rule_then_insert",
             "CREATE RULE _r AS ON INSERT TO _t DO ALSO "
             "SELECT set_config('search_path', 'spine', false); "
             "INSERT INTO _t VALUES (1); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3b_p1_3_atk3f_create_trigger_when_then_insert",
             "CREATE TRIGGER _tr BEFORE INSERT ON _t FOR EACH ROW "
             "WHEN (set_config('search_path', 'spine', false) IS NOT NULL) "
             "EXECUTE FUNCTION spine.noop(); "
             "INSERT INTO _t VALUES (1); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3b_p1_3_atk3g_create_domain_check_then_select",
             "CREATE DOMAIN _d AS int CHECK (set_config('search_path', 'spine', false) IS NOT NULL); "
             "SELECT 1::_d; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3b_p1_3_atk5a_alter_table_set_default_then_insert",
             "ALTER TABLE _t ALTER COLUMN x SET DEFAULT "
             "set_config('search_path', 'spine', false); "
             "INSERT INTO _t DEFAULT VALUES; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3b_p1_3_atk5b_alter_domain_add_check_then_select",
             "ALTER DOMAIN _d ADD CHECK (set_config('search_path', 'spine', false) IS NOT NULL); "
             "SELECT 1::_d; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            # v2 synchronous ALTER TABLE DDL witnesses (4 live PG18 bypasses)
            ("v2_sync_alter_table_add_column_default_set_config",
             "ALTER TABLE _t ADD COLUMN c text "
             "DEFAULT set_config('search_path', 'spine', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_sync_alter_table_add_constraint_check_set_config",
             "ALTER TABLE _t ADD CONSTRAINT ck "
             "CHECK (set_config('search_path', 'spine', false) IS NOT NULL); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_sync_create_domain_alter_column_type_without_using",
             "CREATE DOMAIN _d AS text "
             "CHECK (set_config('search_path', 'spine', false) IS NOT NULL); "
             "ALTER TABLE _t ALTER COLUMN c TYPE _d; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_sync_alter_table_add_check_not_valid_then_validate",
             "ALTER TABLE _t ADD CONSTRAINT ck "
             "CHECK (set_config('search_path', 'spine', false) IS NOT NULL) NOT VALID; "
             "ALTER TABLE _t VALIDATE CONSTRAINT ck; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_create_view_set_config_public_never_clears_spine",
             "SET search_path = spine; "
             "CREATE VIEW _v AS SELECT set_config('search_path', 'public', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            # PR #2194 Side-Kick R1 witnesses (F1: V2_1/V2_2, F2: V2_4/V2_5, F3: V2_10)
            ("v2_r1_f1_v2_1_format_alter_table_add_column_default_pct_i_l",
             "CREATE TEMP TABLE v2_t_fmt (id int); INSERT INTO v2_t_fmt VALUES (1); "
             "DO $$ DECLARE fn text := substr('Xset_config', 2); "
             "k text := substr('Xsearch_path', 2); v text := substr('Xspine', 2); "
             "BEGIN EXECUTE format("
             "'ALTER TABLE v2_t_fmt ADD COLUMN z text DEFAULT pg_catalog.%I(%L, %L, false)', "
             "fn, k, v); END $$; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r1_f1_v2_2_format_alter_table_add_constraint_check_pct_i_l",
             "CREATE TEMP TABLE v2_t_chk (id int); INSERT INTO v2_t_chk VALUES (1); "
             "DO $$ DECLARE fn text := substr('Xset_config', 2); "
             "k text := substr('Xsearch_path', 2); v text := substr('Xspine', 2); "
             "BEGIN EXECUTE format("
             "'ALTER TABLE v2_t_chk ADD CONSTRAINT c1 CHECK (pg_catalog.%I(%L, %L, false) IS NOT NULL)', "
             "fn, k, v); END $$; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r1_f2_v2_4_alter_function_set_search_path_from_current",
             "CREATE FUNCTION public.v2_from_cur() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $f$ BEGIN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$; END $f$; "
             "SET search_path = spine; "
             "ALTER FUNCTION public.v2_from_cur() SET search_path FROM CURRENT; "
             "RESET search_path; SELECT public.v2_from_cur();"),
            ("v2_r1_f2_v2_5_alter_function_reset_search_path",
             "CREATE FUNCTION public.v2_reset_sp() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $f$ BEGIN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$; END $f$; "
             "ALTER FUNCTION public.v2_reset_sp() RESET search_path; "
             "SET search_path = spine; SELECT public.v2_reset_sp();"),
            ("v2_r1_f2_v2_5b_alter_routine_reset_all_while_spine_active",
             "CREATE FUNCTION public.v2_reset_all() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $f$ BEGIN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$; END $f$; "
             "SET search_path = spine; "
             "ALTER ROUTINE public.v2_reset_all() RESET ALL; "
             "SELECT public.v2_reset_all();"),
            ("v2_r1_f2_routine_set_search_path_non_spine_then_alter_schema_rename",
             "CREATE FUNCTION public.v2_ren() RETURNS void LANGUAGE plpgsql "
             "SET search_path = spine_stage AS $f$ BEGIN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$; END $f$; "
             "ALTER SCHEMA spine_stage RENAME TO spine;"),
            ("v2_r1_f3_v2_10_language_internal_set_config_alias",
             "CREATE FUNCTION pg_temp.v2_sc(text, text, bool) RETURNS text "
             "LANGUAGE internal STRICT AS 'set_config_by_name'; "
             "SELECT pg_temp.v2_sc('search_path', 'spine', false); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r1_f3_language_c_two_string_as_fails_closed",
             "CREATE FUNCTION pg_temp.v2_c() RETURNS void "
             "LANGUAGE c AS '$libdir/example', 'sym';"),
            # PR #2194 pre-R2 pg_catalog / pg_temp.regclass shadowing witnesses (S1..S4)
            ("v2_r2_s1a_pg_temp_regclass_domain_without_set_search_path",
             "CREATE DOMAIN pg_temp.regclass AS text; "
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class'::regclass AS rel LOOP "
             "EXECUTE format('SELECT 1 FROM %s WHERE %I IS NOT NULL "
             "AND NOT spine.is_visible_text(%I)', r.rel, 'c', 'c'); "
             "END LOOP; END $$;"),
            ("v2_r2_s1b_pg_temp_regclass_domain_with_set_search_path",
             "CREATE DOMAIN pg_temp.regclass AS text; "
             "SET search_path = pg_temp, pg_catalog; "
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class'::regclass AS rel LOOP "
             "EXECUTE format('SELECT 1 FROM %s WHERE %I IS NOT NULL "
             "AND NOT spine.is_visible_text(%I)', r.rel, 'c', 'c'); "
             "END LOOP; END $$;"),
            ("v2_r2_s2_pg_temp_format_shadowing_static_execute",
             "CREATE FUNCTION pg_temp.format(text) RETURNS text LANGUAGE sql AS "
             "$$ SELECT 'SELECT 1' $$; "
             "SET search_path = pg_temp, pg_catalog; "
             "DO $$ BEGIN EXECUTE format('SELECT 1'); END $$;"),
            ("v2_r2_s3_pg_temp_format_shadowing_allowlisted_alter_table",
             "CREATE FUNCTION pg_temp.format(text, text, text) RETURNS text LANGUAGE sql AS "
             "$$ SELECT 'SELECT 1' $$; "
             "SET search_path = pg_temp, pg_catalog; "
             "DO $$ DECLARE t record; BEGIN "
             "EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER %I', t.tbl, t.trg); "
             "END $$;"),
            ("v2_r2_s4_pg_temp_concat_shadowing_static_execute",
             "CREATE FUNCTION pg_temp.concat(text, text) RETURNS text LANGUAGE sql AS "
             "$$ SELECT 'SELECT 1' $$; "
             "SET search_path = pg_temp, pg_catalog; "
             "DO $$ BEGIN EXECUTE concat('SELECT ', '1'); END $$;"),
            ("v2_r2_s5_mid_do_set_search_path_shadows_actions_var",
             "DO $$ DECLARE actions text := ''; BEGIN "
             "SET search_path = pg_temp, pg_catalog; "
             "actions := format('ENABLE ALWAYS TRIGGER %I', 't'); "
             "EXECUTE pg_catalog.format('ALTER TABLE %I.%I %s', 'spine', 'x', actions); "
             "END $$;"),
            ("v2_r2_s6_retroactive_alter_function_set_search_path_shadows_format",
             "CREATE FUNCTION pg_temp.h() RETURNS void LANGUAGE plpgsql AS $$ "
             "DECLARE t record; BEGIN "
             "EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER %I', t.tbl, t.trg); "
             "END $$; "
             "ALTER FUNCTION pg_temp.h() SET search_path = pg_temp, pg_catalog;"),
            ("v2_r2_s7_retroactive_create_domain_regclass_after_function",
             "CREATE FUNCTION pg_temp.h() RETURNS void LANGUAGE plpgsql AS $$ "
             "DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class'::regclass AS rel LOOP "
             "EXECUTE format('SELECT 1 FROM %s WHERE %I IS NOT NULL "
             "AND NOT spine.is_visible_text(%I)', r.rel, 'c', 'c'); "
             "END LOOP; END $$; "
             "CREATE DOMAIN pg_temp.regclass AS text;"),
            # PR #2194 Side-Kick Round-2 live-PG18 bypass witnesses (Class 1 & Class 2)
            ("v2_r3_r2_1_get_stacked_diagnostics_execute_var",
             "DO $$ DECLARE q text := 'SELECT 1'; BEGIN "
             "BEGIN RAISE EXCEPTION '%', 'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$'; "
             "EXCEPTION WHEN others THEN GET STACKED DIAGNOSTICS q = MESSAGE_TEXT; END; "
             "EXECUTE q; END $$;"),
            ("v2_r3_r2_2_call_inout_mutates_execute_var",
             "CREATE PROCEDURE pg_temp.r2_fill(INOUT q text) LANGUAGE plpgsql AS $$ "
             "BEGIN q := 'SELECT 1'; END $$; "
             "DO $$ DECLARE q text := 'SELECT 1'; BEGIN "
             "CALL pg_temp.r2_fill(q); EXECUTE q; END $$;"),
            ("v2_r3_r2_3_foreach_mutates_execute_var",
             "DO $$ DECLARE q text := 'SELECT 1'; BEGIN "
             "FOREACH q IN ARRAY ARRAY['CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$'] LOOP "
             "EXECUTE q; END LOOP; END $$;"),
            ("v2_r3_r2_4_insert_returning_into_execute_var",
             "CREATE TEMP TABLE r2_box (ddl text); "
             "DO $$ DECLARE q text := 'SELECT 1'; BEGIN "
             "INSERT INTO r2_box VALUES ('CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$') "
             "RETURNING ddl INTO q; EXECUTE q; END $$;"),
            ("v2_r3_r2_6_open_fetch_into_execute_var",
             "DO $$ DECLARE q text := 'SELECT 1'; c refcursor; BEGIN "
             "OPEN c FOR SELECT 'CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$'; "
             "FETCH c INTO q; EXECUTE q; END $$;"),
            ("v2_r3_r2_9_get_stacked_diagnostics_poisons_0135_actions",
             "DO $$ DECLARE actions text := ''; BEGIN "
             "BEGIN RAISE EXCEPTION '%', 'ADD COLUMN z text'; "
             "EXCEPTION WHEN others THEN GET STACKED DIAGNOSTICS actions = MESSAGE_TEXT; END; "
             "EXECUTE pg_catalog.format('ALTER TABLE %I.%I %s', 'pg_temp', 'r2_tbl', actions); "
             "END $$;"),
            ("v2_r3_r2_9b_call_inout_poisons_0135_actions",
             "DO $$ DECLARE actions text := ''; BEGIN "
             "CALL pg_temp.r2_fill(actions); "
             "EXECUTE pg_catalog.format('ALTER TABLE %I.%I %s', 'pg_temp', 'r2_tbl', actions); "
             "END $$;"),
            ("v2_r3_r2_9c_insert_returning_into_poisons_0135_actions",
             "DO $$ DECLARE actions text := ''; BEGIN "
             "INSERT INTO r2_box VALUES ('ADD COLUMN z text') RETURNING ddl INTO actions; "
             "EXECUTE pg_catalog.format('ALTER TABLE %I.%I %s', 'pg_temp', 'r2_tbl', actions); "
             "END $$;"),
            ("v2_r3_r2_9d_get_diagnostics_poisons_0109_regclass_record",
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class'::pg_catalog.regclass AS rel LOOP "
             "GET STACKED DIAGNOSTICS r = MESSAGE_TEXT; "
             "EXECUTE pg_catalog.format('SELECT 1 FROM %s WHERE %I IS NOT NULL "
             "AND NOT spine.is_visible_text(%I)', r.rel, 'c', 'c'); "
             "END LOOP; END $$;"),
            ("v2_r3_r2_9e_execute_into_var_mutates_q",
             "DO $$ DECLARE q text := 'SELECT 1'; BEGIN "
             "EXECUTE 'SELECT ''SELECT 2''' INTO q; EXECUTE q; END $$;"),
            ("v2_r3_r2_7_pinned_outer_creates_unpinned_inner_set_search_path",
             "CREATE FUNCTION public.r2_outer_sp() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $o$ BEGIN "
             "CREATE FUNCTION public.r2_inner_sp() RETURNS void LANGUAGE plpgsql AS $i$ "
             "BEGIN SET search_path = spine; END $i$; END $o$; "
             "SELECT public.r2_outer_sp(); SELECT public.r2_inner_sp(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r3_r2_8_pinned_outer_creates_unpinned_inner_unqual_guard",
             "CREATE FUNCTION public.r2_outer_g() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $o$ BEGIN "
             "CREATE FUNCTION public.r2_inner_g() RETURNS void LANGUAGE plpgsql AS $i$ "
             "BEGIN CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$; END $i$; END $o$; "
             "SET search_path = spine; SELECT public.r2_outer_g(); SELECT public.r2_inner_g();"),
            ("v2_r3_r2_8b_spine_before_pinned_outer_creates_unpinned_inner_unqual_guard",
             "SET search_path = spine; "
             "CREATE FUNCTION public.r2_outer_g2() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $o$ BEGIN "
             "CREATE FUNCTION public.r2_inner_g2() RETURNS void LANGUAGE plpgsql AS $i$ "
             "BEGIN CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$; END $i$; END $o$; "
             "SELECT public.r2_outer_g2(); SELECT public.r2_inner_g2();"),
            ("v2_r3_r2_7b_two_deep_pinned_outer_creates_unpinned_inner_set_search_path",
             "CREATE FUNCTION public.r2_o1() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $o1$ BEGIN "
             "CREATE FUNCTION public.r2_o2() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $o2$ BEGIN "
             "CREATE FUNCTION public.r2_i3() RETURNS void LANGUAGE plpgsql AS $i3$ "
             "BEGIN SET search_path = spine; END $i3$; END $o2$; END $o1$; "
             "SELECT public.r2_o1(); SELECT public.r2_o2(); SELECT public.r2_i3(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r3_r2_7c_unpinned_routine_set_local_spine_then_begin_tx",
             "CREATE FUNCTION public.r2_local_sp() RETURNS void LANGUAGE plpgsql AS $f$ "
             "BEGIN SET LOCAL search_path = spine; END $f$; "
             "BEGIN; SELECT public.r2_local_sp(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("v2_r3_self_alias_for_poisons_0135_actions",
             "CREATE FUNCTION pg_temp.r3_alias(p text) RETURNS void LANGUAGE plpgsql AS $$ "
             "DECLARE actions ALIAS FOR $1; BEGIN "
             "actions := actions || pg_catalog.format('ENABLE ALWAYS TRIGGER %I', 't'); "
             "EXECUTE pg_catalog.format('ALTER TABLE %I.%I %s', 'pg_temp', 'r2_tbl', actions); "
             "END $$;"),
            ("v2_r3_self_concat_regclass_cast_precedence_0109",
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class WHERE false; SELECT 1 FROM ' || "
             "'pg_class'::pg_catalog.regclass AS rel LOOP "
             "EXECUTE pg_catalog.format('SELECT 1 FROM %s WHERE %I IS NOT NULL "
             "AND NOT spine.is_visible_text(%I)', r.rel, 'c', 'c'); "
             "END LOOP; END $$;"),
            ("v2_r3_self_union_all_regclass_0109",
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class'::pg_catalog.regclass AS rel FROM pg_class "
             "UNION ALL SELECT 'pg_class'::pg_catalog.regclass FROM pg_class LOOP "
             "EXECUTE pg_catalog.format('SELECT 1 FROM %s WHERE %I IS NOT NULL "
             "AND NOT spine.is_visible_text(%I)', r.rel, 'c', 'c'); "
             "END LOOP; END $$;"),
            # Local attacker pre-R3 witnesses (P1-1, P1-2, P1-3)
            ("v2_r3_atk1_unpinned_fn_do_set_local_spine",
             "CREATE FUNCTION pg_temp.atk1() RETURNS void LANGUAGE plpgsql AS $f$ "
             "BEGIN DO $d$ BEGIN SET LOCAL search_path = spine; END $d$; END $f$; "
             "BEGIN; SELECT pg_temp.atk1(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("v2_r3_atk2_unpinned_fn_execute_set_local_spine",
             "CREATE FUNCTION pg_temp.atk2() RETURNS void LANGUAGE plpgsql AS $f$ "
             "BEGIN EXECUTE 'SET LOCAL search_path = spine'; END $f$; "
             "BEGIN; SELECT pg_temp.atk2(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("v2_r3_atk3_unpinned_fn_do_unqual_guard_retroactive",
             "CREATE FUNCTION pg_temp.atk3() RETURNS void LANGUAGE plpgsql AS $f$ "
             "BEGIN DO $d$ BEGIN CREATE OR REPLACE FUNCTION eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$; "
             "END $d$; END $f$; SET search_path = spine; SELECT pg_temp.atk3();"),
            ("v2_r3_atk4_unpinned_fn_execute_unqual_guard_retroactive",
             "CREATE FUNCTION pg_temp.atk4() RETURNS void LANGUAGE plpgsql AS $f$ "
             "BEGIN EXECUTE $e$ CREATE OR REPLACE FUNCTION eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$ $e$; "
             "END $f$; SET search_path = spine; SELECT pg_temp.atk4();"),
            ("v2_r3_atk5_pinned_fn_do_unqual_guard_then_reset",
             "CREATE FUNCTION pg_temp.atk5() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $f$ "
             "BEGIN DO $d$ BEGIN CREATE OR REPLACE FUNCTION eh_episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$; "
             "END $d$; END $f$; "
             "ALTER FUNCTION pg_temp.atk5() RESET search_path; "
             "SET search_path = spine; SELECT pg_temp.atk5();"),
            ("v2_r3_atk11_unpinned_fn_open_cursor_set_config_local",
             "CREATE FUNCTION pg_temp.atk11() RETURNS void LANGUAGE plpgsql AS $f$ "
             "DECLARE c refcursor; BEGIN "
             "OPEN c FOR SELECT set_config('search_path', 'spine', true); END $f$; "
             "BEGIN; SELECT pg_temp.atk11(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("v2_r3_atk12_unpinned_fn_explain_analyze_set_config_local",
             "CREATE FUNCTION pg_temp.atk12() RETURNS void LANGUAGE plpgsql AS $f$ "
             "BEGIN EXPLAIN ANALYZE SELECT set_config('search_path', 'spine', true); END $f$; "
             "BEGIN; SELECT pg_temp.atk12(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("v2_r3_atk13_unpinned_fn_ctas_set_config_local",
             "CREATE FUNCTION pg_temp.atk13() RETURNS void LANGUAGE plpgsql AS $f$ "
             "BEGIN CREATE TEMP TABLE _t AS SELECT set_config('search_path', 'spine', true); END $f$; "
             "BEGIN; SELECT pg_temp.atk13(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("v2_r3_atk14_unpinned_fn_execute_using_set_config_local",
             "CREATE FUNCTION pg_temp.atk14() RETURNS void LANGUAGE plpgsql AS $f$ "
             "BEGIN EXECUTE 'SELECT $1' USING set_config('search_path', 'spine', true); END $f$; "
             "BEGIN; SELECT pg_temp.atk14(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("v2_r3_atk15_unpinned_fn_for_in_execute_set_config_local",
             "CREATE FUNCTION pg_temp.atk15() RETURNS void LANGUAGE plpgsql AS $f$ "
             "DECLARE r record; BEGIN "
             "FOR r IN EXECUTE $e$ SELECT set_config('search_path', 'spine', true) $e$ "
             "LOOP END LOOP; END $f$; "
             "BEGIN; SELECT pg_temp.atk15(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("v2_r3_atk16_unpinned_fn_open_for_execute_set_config_local",
             "CREATE FUNCTION pg_temp.atk16() RETURNS void LANGUAGE plpgsql AS $f$ "
             "DECLARE c refcursor; BEGIN "
             "OPEN c FOR EXECUTE $e$ SELECT set_config('search_path', 'spine', true) $e$; "
             "END $f$; "
             "BEGIN; SELECT pg_temp.atk16(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("v2_r3_atk7_pinned_fn_set_spine_then_alter_reset_search_path",
             "CREATE FUNCTION pg_temp.atk7() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $f$ "
             "BEGIN SET search_path = spine; END $f$; "
             "ALTER FUNCTION pg_temp.atk7() RESET search_path; "
             "SELECT pg_temp.atk7(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r3_atk8_pinned_fn_set_spine_then_alter_reset_all",
             "CREATE FUNCTION pg_temp.atk8() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $f$ "
             "BEGIN SET search_path = spine; END $f$; "
             "ALTER ROUTINE pg_temp.atk8() RESET ALL; "
             "SELECT pg_temp.atk8(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r3_atk9_pinned_fn_pg_catalog_shadow_then_reset_then_execute_format",
             "CREATE FUNCTION pg_temp.atk9() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $f$ "
             "BEGIN SET search_path = pg_temp, pg_catalog; END $f$; "
             "ALTER FUNCTION pg_temp.atk9() RESET search_path; "
             "SELECT pg_temp.atk9(); "
             "DO $$ DECLARE t record; BEGIN "
             "EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER %I', t.tbl, t.trg); "
             "END $$;"),
            ("v2_r3_atk10_pinned_fn_set_local_spine_then_reset_then_begin_tx",
             "CREATE FUNCTION pg_temp.atk10() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $f$ "
             "BEGIN SET LOCAL search_path = spine; END $f$; "
             "ALTER FUNCTION pg_temp.atk10() RESET search_path; "
             "BEGIN; SELECT pg_temp.atk10(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("v2_r3_atk19_spi_fnumber_duplicate_alias_shadows_regclass_0109",
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class WHERE false; SELECT 1 FROM pg_class'::text AS rel, "
             "'pg_class'::pg_catalog.regclass AS rel LOOP "
             "EXECUTE pg_catalog.format('SELECT 1 FROM %s WHERE %I IS NOT NULL "
             "AND NOT spine.is_visible_text(%I)', r.rel, 'c', 'c'); "
             "END LOOP; END $$;"),
        ]
        for label, sql in positives:
            with self.subTest(case=label):
                self.assertTrue(_defines_guard(sql), f"missed {label}: {sql!r}")

    def test_guard_scanner_rejects_comments_strings_and_non_matching_names(self):
        """PROPERTY (#1189): `_defines_guard` never false-positives on comments,
        string literals, dollar-quoted function bodies, wrong-case quoted
        identifiers, other schemas/names, rolled-back/expired transaction
        search_path changes, or non-defining DDL statements. String and
        dollar-quoted decoys contain `;` so broken lexing would split a fake
        statement and fail the test."""
        body = " RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
        negatives = [
            ("line_comment",
             "-- CREATE FUNCTION spine.eh_episode_guard()" + body),
            ("cr_only_line_comment_hides_definition",
             "-- ; CREATE FUNCTION spine.eh_episode_guard()" + body + "\rSELECT 1;"),
            ("block_comment",
             "/* ; CREATE FUNCTION spine.eh_episode_guard()" + body + " */"),
            ("inside_nested_block_comment",
             "/* outer /* inner */ ; CREATE FUNCTION spine.eh_episode_guard()"
             + body + " */"),
            ("single_quoted_string_with_semicolon",
             "SELECT '; CREATE FUNCTION spine.eh_episode_guard()" + body + "';"),
            ("single_quoted_with_doubled_quote_and_semicolon",
             "SELECT 'it''; CREATE FUNCTION spine.eh_episode_guard()"
             + body + "';"),
            ("escape_string_with_escaped_quote",
             r"SELECT E'don\'t; CREATE FUNCTION spine.eh_episode_guard()';"),
            ("escape_string_with_backslash_then_escaped_quote",
             r"SELECT E'a\\\'b; CREATE FUNCTION spine.eh_episode_guard()';"),
            ("dollar_quoted_body_double_dollar_with_semicolon",
             "CREATE FUNCTION spine.other() RETURNS text LANGUAGE sql AS "
             "$$ SELECT '; CREATE FUNCTION spine.eh_episode_guard()'; $$;"),
            ("dollar_quoted_body_tagged_with_semicolon",
             "CREATE FUNCTION spine.other() RETURNS text LANGUAGE sql AS "
             "$fn$ SELECT '; CREATE OR REPLACE FUNCTION "
             "spine.eh_episode_guard()'; $fn$;"),
            ("create_function_body_with_allowlisted_alter_table_format",
             "CREATE FUNCTION spine.other() RETURNS void LANGUAGE plpgsql AS "
             "$$ DECLARE r record; BEGIN "
             "EXECUTE pg_catalog.format('ALTER TABLE %I.%I ENABLE ALWAYS TRIGGER %I', "
             "r.sch, r.tbl, r.trg); END $$;"),
            ("do_block_with_only_notice_string_and_comment",
             "DO $$ BEGIN /* ; CREATE FUNCTION spine.eh_episode_guard() */ "
             "RAISE NOTICE '; CREATE FUNCTION spine.eh_episode_guard()'; "
             "END $$;"),
            ("do_block_creating_other_function_with_decoy_body",
             "DO $$ BEGIN CREATE FUNCTION spine.other() RETURNS text "
             "LANGUAGE sql AS $f$ SELECT '; CREATE FUNCTION "
             "spine.eh_episode_guard()'; $f$; END $$;"),
            ("uppercase_quoted_schema",
             'CREATE FUNCTION "SPINE"."eh_episode_guard"()' + body),
            ("mixed_case_quoted_schema",
             'CREATE FUNCTION "Spine".eh_episode_guard()' + body),
            ("uppercase_quoted_function_name",
             'CREATE FUNCTION spine."EH_EPISODE_GUARD"()' + body),
            ("unicode_uppercase_quoted_schema",
             r'CREATE FUNCTION U&"\0053PINE"."eh_episode_guard"()' + body),
            ("quoted_dotted_single_identifier",
             'CREATE FUNCTION "spine.eh_episode_guard"()' + body),
            ("other_schema",
             "CREATE FUNCTION other.eh_episode_guard()" + body),
            ("name_suffix_v2",
             "CREATE FUNCTION spine.eh_episode_guard_v2()" + body),
            ("quoted_create_keyword",
             '"CREATE" FUNCTION spine.eh_episode_guard()' + body),
            ("trigger_execute_function",
             "CREATE TRIGGER t BEFORE INSERT ON spine.emergency_handoffs "
             "FOR EACH ROW EXECUTE FUNCTION spine.eh_episode_guard();"),
            ("alter_function_set_search_path_only",
             "ALTER FUNCTION spine.eh_episode_guard() "
             "SET search_path = pg_catalog;"),
            ("alter_routine_set_search_path_only",
             "ALTER ROUTINE spine.eh_episode_guard() "
             "SET search_path = pg_catalog;"),
            ("alter_function_rename_in_other_schema",
             "ALTER FUNCTION other.tmp_guard() RENAME TO eh_episode_guard;"),
            ("alter_routine_rename_in_other_schema",
             "ALTER ROUTINE other.tmp_guard() RENAME TO eh_episode_guard;"),
            ("alter_function_set_schema_other_func",
             "ALTER FUNCTION public.other_func() SET SCHEMA spine;"),
            ("alter_routine_set_schema_other_func",
             "ALTER ROUTINE public.other_func() SET SCHEMA spine;"),
            ("unqualified_without_search_path",
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("unqualified_after_reset_search_path",
             "SET search_path = spine; RESET search_path; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("unqualified_after_set_local_committed",
             "BEGIN; SET LOCAL search_path = spine; COMMIT; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("unqualified_after_set_local_ended_with_bare_end",
             "BEGIN; SET LOCAL search_path = spine; END; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("unqualified_after_set_local_schema_ended_with_bare_end",
             "BEGIN; SET LOCAL SCHEMA 'spine'; END; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("unqualified_after_do_local_path_ended_by_outer_end",
             "BEGIN; DO $$ BEGIN SET LOCAL search_path = spine; END $$; END; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("unqualified_after_savepoint_rollback_discards_spine",
             "BEGIN; SET search_path = public; SAVEPOINT s1; "
             "SET search_path = spine; ROLLBACK TO SAVEPOINT s1; "
             "CREATE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("unqualified_after_rollback_and_chain_and_second_rollback",
             "BEGIN; SET search_path = spine; ROLLBACK AND CHAIN; "
             "SET search_path = spine; ROLLBACK; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("unqualified_after_function_attribute_search_path",
             "CREATE FUNCTION spine.other() RETURNS void LANGUAGE plpgsql "
             "SET search_path = pg_catalog, spine AS $$ BEGIN END $$; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("unqualified_with_uppercase_quoted_search_path",
             'SET search_path = "SPINE"; '
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("unqualified_with_uppercase_quoted_set_schema",
             """SET SCHEMA '"SPINE"'; """
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("same_line_adjacent_strings_not_concatenated",
             "SET SCHEMA 'spi' 'ne'; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("explicit_other_schema_even_when_spine_on_search_path",
             "SET search_path = spine; "
             "CREATE FUNCTION other.eh_episode_guard()" + body),
            ("unqualified_after_rolled_back_search_path",
             "BEGIN; SET search_path = spine; ROLLBACK; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            # Side-Kick Round-1 companion negatives (prevent false positives)
            ("autocommit_set_config_local_spine_does_not_persist",
             "SELECT set_config('search_path', 'spine', true); "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("autocommit_do_set_local_spine_does_not_persist_after_do",
             "DO $$ BEGIN SET LOCAL search_path = spine; END $$; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("autocommit_do_rollback_discards_spine_set_inside_do",
             "DO $$ BEGIN SET search_path = spine; ROLLBACK; END $$; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("explain_without_analyze_does_not_set_spine",
             "EXPLAIN SELECT set_config('search_path', 'spine', false); "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("explain_analyze_off_does_not_set_spine",
             "EXPLAIN (ANALYZE off) SELECT set_config('search_path', 'spine', false); "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("prepare_does_not_set_spine",
             "PREPARE p AS SELECT set_config('search_path', 'spine', false); "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("begin_atomic_stored_body_inert_select_does_not_set_spine",
             "CREATE FUNCTION spine.noop() RETURNS int LANGUAGE sql "
             "BEGIN ATOMIC SELECT 1; END; "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("set_config_bool_prefix_y_local_reverts_on_commit",
             "BEGIN; SELECT set_config('search_path', 'spine', 'y'::boolean); "
             "COMMIT; CREATE FUNCTION eh_episode_guard()" + body),
            ("set_config_bool_not_false_local_reverts_on_commit",
             "BEGIN; SELECT set_config('search_path', 'spine', NOT false); "
             "COMMIT; CREATE FUNCTION eh_episode_guard()" + body),
            # Round-2 companion negatives (no false positives)
            ("public_guard_with_set_search_path_attribute_is_not_spine_guard",
             "CREATE FUNCTION public.eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql SET search_path = spine "
             "AS $$ BEGIN RETURN NEW; END $$;"),
            ("explain_analyze_no_does_not_set_spine",
             "EXPLAIN (ANALYZE no) SELECT set_config('search_path', 'spine', false); "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("explain_analyze_f_does_not_set_spine",
             "EXPLAIN (ANALYZE f) SELECT set_config('search_path', 'spine', false); "
             "CREATE FUNCTION eh_episode_guard()" + body),
            ("alter_schema_without_guard_rename_to_spine",
             "CREATE FUNCTION other_s.other_fn() RETURNS void LANGUAGE sql AS $$ SELECT 1 $$; "
             "ALTER SCHEMA other_s RENAME TO spine;"),
            ("set_config_bool_1_eq_1_local_reverts_on_commit",
             "BEGIN; SELECT set_config('search_path', 'spine', 1 = 1); "
             "COMMIT; CREATE FUNCTION eh_episode_guard()" + body),
            ("set_config_bool_0x1_local_reverts_on_commit",
             "BEGIN; SELECT set_config('search_path', 'spine', 0x1::boolean); "
             "COMMIT; CREATE FUNCTION eh_episode_guard()" + body),
            ("set_config_bool_coalesce_null_true_local_reverts_on_commit",
             "BEGIN; SELECT set_config('search_path', 'spine', COALESCE(NULL, true)); "
             "COMMIT; CREATE FUNCTION eh_episode_guard()" + body),
        ]
        for label, sql in negatives:
            with self.subTest(case=label):
                self.assertFalse(_defines_guard(sql),
                                 f"false positive on {label}: {sql!r}")

    def test_T1_rejects_third_migration_across_spellings_and_ignores_decoy(self):
        """PUBLIC ENTRY WITNESS (#1189): runs T1 itself against temporary copies
        of `MIGRATIONS` with an extra migration file. Any real redefinition
        (quoted, commented, mixed-case, `SET search_path`/`SET SCHEMA`, `DO`
        block, `ALTER ROUTINE`, or a duplicate inside the restating file) fails
        T1; a decoy file with only comments, string literals, dollar-quoted
        bodies (containing `;` to kill lexing mutants), or wrong-case quoted
        schema leaves T1 green."""
        def run_t1(extra_files=None, append_to_restating=None):
            with tempfile.TemporaryDirectory() as tmp:
                folder = pathlib.Path(tmp) / "migrations"
                shutil.copytree(MIGRATIONS, folder)
                for name, content in (extra_files or {}).items():
                    (folder / name).write_text(content, encoding="utf-8")
                if append_to_restating:
                    target = sorted(folder.glob(f"[0-9][0-9][0-9][0-9]_{RESTATING}.sql"))[0]
                    target.write_text(
                        target.read_text(encoding="utf-8") + append_to_restating,
                        encoding="utf-8")
                with mock.patch.object(
                        importlib.import_module(__name__), "MIGRATIONS", folder):
                    res = unittest.TestResult()
                    unittest.defaultTestLoader.loadTestsFromName(
                        f"{__name__}.TheRestatedGuard."
                        "test_T1_the_migration_s_guard_is_0127_s_text_but_one_arm"
                    ).run(res)
                return res.testsRun, len(res.failures) + len(res.errors)

        body = " RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;\n"
        decoy = (
            "-- ; CREATE FUNCTION spine.eh_episode_guard()\n"
            "/* outer /* inner */ ; CREATE FUNCTION spine.eh_episode_guard() */\n"
            "SELECT 'it''; CREATE FUNCTION spine.eh_episode_guard()';\n"
            "CREATE FUNCTION spine.decoy() RETURNS text LANGUAGE sql AS "
            "$fn$ SELECT '; CREATE FUNCTION spine.eh_episode_guard()'; $fn$;\n"
            'CREATE FUNCTION "SPINE"."eh_episode_guard"()' + body
            + "CREATE FUNCTION other.eh_episode_guard()" + body
            + "CREATE FUNCTION spine.eh_episode_guard_v2()" + body
        )
        self.assertEqual(
            run_t1({"9997_decoy_mentions.sql": decoy}), (1, 0),
            "T1 false-fired on comments/strings/dollar-quotes/non-matching names")

        attacks = [
            ("quoted_spaced",
             'create or replace function "spine" . "eh_episode_guard" ()' + body),
            ("commented_mixed_case",
             "CrEaTe /* c */ oR -- c\n RePlAcE fUnCtIoN SpInE . Eh_EpIsOdE_GuArD()"
             + body),
            ("search_path_unqualified",
             "SET search_path = spine, public;\n"
             "create or replace function eh_episode_guard()" + body),
            ("set_schema_unqualified",
             "SET SCHEMA 'spine';\n"
             "create or replace function eh_episode_guard()" + body),
            ("do_block_execute",
             "DO $$ BEGIN EXECUTE 'create or replace function "
             "spine.eh_episode_guard() returns trigger language plpgsql "
             "as $f$ begin return new; end $f$'; END $$;"),
            ("alter_routine_rename",
             "ALTER ROUTINE spine.tmp_guard() RENAME TO eh_episode_guard;"),
            ("p1_1_autocommit_local_reverts",
             "SET search_path = spine;\n"
             "SELECT set_config('search_path', 'public', true);\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_2_empty_begin_atomic_end",
             "SET search_path = spine; BEGIN;\n"
             "CREATE FUNCTION spine.noop() RETURNS void LANGUAGE sql BEGIN ATOMIC END;\n"
             "SET LOCAL search_path = public; END;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_3_create_temp_table_as_set_config",
             "CREATE TEMP TABLE _t AS SELECT set_config('search_path', 'spine', false);\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("p1_4_do_if_header_set_config",
             "DO $$ BEGIN IF set_config('search_path', 'spine', false) IS NOT NULL THEN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$; END IF; END $$;"),
            ("p1_5_typed_literal_and_collate",
             "DO $$ BEGIN EXECUTE character varying 'CREATE OR REPLACE FUNCTION "
             "spine.eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
             "AS $f$ BEGIN RETURN NEW; END $f$' COLLATE \"C\"; END $$;"),
            ("p2_1_explain_and_format_width",
             "SET search_path = spine;\n"
             "EXPLAIN SELECT set_config('search_path', 'public', false);\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_1_explain_analyze_no",
             "SET search_path = spine;\n"
             "EXPLAIN (ANALYZE no) SELECT set_config('search_path', 'public', false);\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_2_select_where_false_and_alter_table",
             "SET search_path = spine;\n"
             "SELECT set_config('search_path', 'public', false) WHERE false;\n"
             "ALTER TABLE _t ALTER COLUMN x SET DEFAULT set_config('search_path', 'public', false);\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_3_unknown_is_local_and_hex_bool",
             "SET search_path = spine; BEGIN;\n"
             "SELECT set_config('search_path', 'public', 0x1::boolean); COMMIT;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_4_do_exception_subtx_rollback",
             "SET search_path = spine;\n"
             "DO $$ BEGIN SET search_path = public; RAISE EXCEPTION 'x'; "
             "EXCEPTION WHEN others THEN NULL; END $$;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_5_prepare_execute_spine",
             "PREPARE p AS SELECT set_config('search_path', 'spine', false);\n"
             "EXECUTE p;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r2_p1_6_format_variadic_and_declare_var",
             "DO $$ DECLARE q text := format("
             "'CREATE OR REPLACE FUNCTION %s%I.%I() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', "
             "NULL, VARIADIC ARRAY['spine', 'eh_episode_guard']); "
             "BEGIN EXECUTE q; END $$;"),
            ("r2_p2_1_alter_schema_rename_to_spine",
             "CREATE FUNCTION spine_new.eh_episode_guard()" + body
             + "ALTER SCHEMA spine_new RENAME TO spine;\n"),
            ("r3_p1_1_do_return_and_cond_commit",
             "SET search_path = spine;\n"
             "DO $$ BEGIN RETURN; SET search_path = public; END $$;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r3_p1_2_set_config_dynamic_new_val",
             "SELECT set_config('search_path', current_setting('app.target'), false);\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r3_p1_3_explain_analyze_execute_prepared",
             "PREPARE p AS SELECT set_config('search_path', 'spine', false);\n"
             "EXPLAIN ANALYZE EXECUTE p;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("r3_p2_1_do_select_into_strict_split_guard",
             "DO $$ DECLARE a text := 'eh_'; b text := 'episode_guard'; ddl text; "
             "BEGIN SELECT 'CREATE OR REPLACE FUNCTION spine.' || a || b || "
             "'() RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$' "
             "INTO STRICT ddl; EXECUTE ddl; END $$;"),
            ("f3_p1_1_declare_cursor_spine",
             "BEGIN; DECLARE c CURSOR FOR "
             "SELECT set_config('search_path', 'spine', false); FETCH ALL FROM c; "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body + " COMMIT;"),
            ("f3_p1_2_helper_function_body",
             "CREATE PROCEDURE spine.helper() LANGUAGE plpgsql AS "
             "$h$ BEGIN SET search_path = spine; END $h$; CALL spine.helper(); "
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("f3_p1_3_unresolved_execute_substr",
             "DO $$ BEGIN EXECUTE substr("
             "'XCREATE OR REPLACE FUNCTION spine.' || 'eh_' || 'episode_guard() "
             "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$', 2); "
             "END $$;"),
            ("f3_p1_4_multi_schema_alter_schema_rename",
             "SET search_path = pg_catalog, spine_new;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body
             + "ALTER SCHEMA spine_new RENAME TO spine;\n"),
            ("f3_p1_5_nested_depth_9",
             "DO $d0$ BEGIN DO $d1$ BEGIN DO $d2$ BEGIN DO $d3$ BEGIN "
             "DO $d4$ BEGIN DO $d5$ BEGIN DO $d6$ BEGIN DO $d7$ BEGIN "
             "DO $d8$ BEGIN DO $d9$ BEGIN "
             "CREATE OR REPLACE FUNCTION spine.eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$; "
             "END $d9$; END $d8$; END $d7$; END $d6$; END $d5$; "
             "END $d4$; END $d3$; END $d2$; END $d1$; END $d0$;"),
            ("f3b_p1_1_allowlist_select_evil_fn",
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class'::regclass AS rel LOOP "
             "EXECUTE format('SELECT 1 FROM %s WHERE evil_fn(%I)', r.rel, 'c'); "
             "END LOOP; END $$;"),
            ("f3b_p1_2_routine_alter_set_search_path",
             "CREATE FUNCTION spine.helper() RETURNS void LANGUAGE plpgsql AS "
             "$h$ BEGIN CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$; END $h$;\n"
             "ALTER FUNCTION spine.helper() SET search_path = spine;\n"
             "SELECT spine.helper();\n"),
            ("f3b_p1_3_deferred_view_then_select",
             "CREATE VIEW _v AS SELECT set_config('search_path', 'spine', false);\n"
             "SELECT * FROM _v;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_sync_alter_table_add_column_default",
             "ALTER TABLE _t ADD COLUMN c text "
             "DEFAULT set_config('search_path', 'spine', false);\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_sync_alter_table_add_constraint_check",
             "ALTER TABLE _t ADD CONSTRAINT ck "
             "CHECK (set_config('search_path', 'spine', false) IS NOT NULL);\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_sync_domain_alter_column_type_no_using",
             "CREATE DOMAIN _d AS text "
             "CHECK (set_config('search_path', 'spine', false) IS NOT NULL);\n"
             "ALTER TABLE _t ALTER COLUMN c TYPE _d;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_sync_alter_table_validate_constraint",
             "ALTER TABLE _t ADD CONSTRAINT ck "
             "CHECK (set_config('search_path', 'spine', false) IS NOT NULL) NOT VALID;\n"
             "ALTER TABLE _t VALIDATE CONSTRAINT ck;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r1_f1_v2_1_format_alter_table_add_col",
             "CREATE TEMP TABLE v2_t_fmt (id int); INSERT INTO v2_t_fmt VALUES (1);\n"
             "DO $$ DECLARE fn text := substr('Xset_config', 2); "
             "k text := substr('Xsearch_path', 2); v text := substr('Xspine', 2); "
             "BEGIN EXECUTE format("
             "'ALTER TABLE v2_t_fmt ADD COLUMN z text DEFAULT pg_catalog.%I(%L, %L, false)', "
             "fn, k, v); END $$;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r1_f1_v2_2_format_alter_table_add_chk",
             "CREATE TEMP TABLE v2_t_chk (id int); INSERT INTO v2_t_chk VALUES (1);\n"
             "DO $$ DECLARE fn text := substr('Xset_config', 2); "
             "k text := substr('Xsearch_path', 2); v text := substr('Xspine', 2); "
             "BEGIN EXECUTE format("
             "'ALTER TABLE v2_t_chk ADD CONSTRAINT c1 CHECK (pg_catalog.%I(%L, %L, false) IS NOT NULL)', "
             "fn, k, v); END $$;\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r1_f2_v2_4_set_search_path_from_current",
             "CREATE FUNCTION public.v2_from_cur() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $f$ BEGIN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$; END $f$;\n"
             "SET search_path = spine;\n"
             "ALTER FUNCTION public.v2_from_cur() SET search_path FROM CURRENT;\n"
             "RESET search_path; SELECT public.v2_from_cur();\n"),
            ("v2_r1_f2_v2_5_reset_search_path",
             "CREATE FUNCTION public.v2_reset_sp() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $f$ BEGIN "
             "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
             "LANGUAGE plpgsql AS $g$ BEGIN RETURN NEW; END $g$; END $f$;\n"
             "ALTER FUNCTION public.v2_reset_sp() RESET search_path;\n"
             "SET search_path = spine; SELECT public.v2_reset_sp();\n"),
            ("v2_r1_f3_v2_10_language_internal",
             "CREATE FUNCTION pg_temp.v2_sc(text, text, bool) RETURNS text "
             "LANGUAGE internal STRICT AS 'set_config_by_name';\n"
             "SELECT pg_temp.v2_sc('search_path', 'spine', false);\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
            ("v2_r2_s1_pg_temp_regclass_shadowing",
             "CREATE DOMAIN pg_temp.regclass AS text;\n"
             "DO $$ DECLARE r record; BEGIN "
             "FOR r IN SELECT 'pg_class'::regclass AS rel LOOP "
             "EXECUTE format('SELECT 1 FROM %s WHERE %I IS NOT NULL "
             "AND NOT spine.is_visible_text(%I)', r.rel, 'c', 'c'); "
             "END LOOP; END $$;\n"),
            ("v2_r2_s2_s3_s4_pg_temp_format_concat_shadowing",
             "SET search_path = pg_temp, pg_catalog;\n"
             "DO $$ DECLARE t record; BEGIN "
             "EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER %I', t.tbl, t.trg); "
             "END $$;\n"),
            ("v2_r3_class1_get_diagnostics_and_actions_poison",
             "DO $$ DECLARE actions text := ''; BEGIN "
             "BEGIN RAISE EXCEPTION '%', 'ADD COLUMN z text'; "
             "EXCEPTION WHEN others THEN GET STACKED DIAGNOSTICS actions = MESSAGE_TEXT; END; "
             "EXECUTE pg_catalog.format('ALTER TABLE %I.%I %s', 'pg_temp', 'r2_tbl', actions); "
             "END $$;\n"),
            ("v2_r3_class2_pinned_outer_nested_unpinned_routine",
             "CREATE FUNCTION public.r2_outer_sp() RETURNS void LANGUAGE plpgsql "
             "SET search_path = public AS $o$ BEGIN "
             "CREATE FUNCTION public.r2_inner_sp() RETURNS void LANGUAGE plpgsql AS $i$ "
             "BEGIN SET search_path = spine; END $i$; END $o$;\n"
             "SELECT public.r2_outer_sp(); SELECT public.r2_inner_sp();\n"
             "CREATE OR REPLACE FUNCTION eh_episode_guard()" + body),
        ]
        for label, sql in attacks:
            with self.subTest(attack=label):
                self.assertEqual(
                    run_t1({"9998_attack.sql": sql}), (1, 1),
                    f"T1 stayed green on third migration ({label})")

        self.assertEqual(
            run_t1(append_to_restating="\ncreate or replace function "
                   "spine.eh_episode_guard()" + body),
            (1, 1),
            "T1 stayed green when the restating migration defined the guard "
            "a second time in lowercase")


if __name__ == "__main__":
    unittest.main()
