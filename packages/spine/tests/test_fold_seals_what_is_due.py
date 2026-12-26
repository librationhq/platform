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
import re
import threading
import unittest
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
SHIELDED = "a_shield_seat_never_keeps_an_emergency_handoff"
#: 0127's `clock_uncertain` arm, and the one arm this change writes instead.
ARM_0127 = ("    IF moment>=OLD.last_observed_at THEN "
            "PERFORM spine.eh_refuse('eh_episode_transition'); END IF;\n")
ARM_WIDENED = (
    "    IF moment>=OLD.last_observed_at\n"
    "      AND NOT (OLD.origin_basis='callback_stage' AND OLD.origin_at>moment)\n"
    "      THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;\n")
#: 0146's owner test of the claim branch, and the one the later migration
#: writes instead (#2510): a shield seat neither keeps a handoff nor takes one.
OWNER_ACTIVE = (
    "   IF EXISTS(SELECT 1 FROM spine.operators WHERE tenant_id=NEW.tenant_id"
    " AND operator_id=OLD.owner_operator_id AND active)\n")
OWNER_ACTIVE_NO_SHIELD = (
    "   IF EXISTS(SELECT 1 FROM spine.operators o WHERE o.tenant_id=NEW.tenant_id"
    " AND o.operator_id=OLD.owner_operator_id AND o.active\n"
    "      AND NOT EXISTS(SELECT 1 FROM spine.operator_roles r WHERE"
    " r.tenant_id=o.tenant_id AND r.handle=o.handle\n"
    "       AND r.role IN ('shield_officer','shield_backup')))\n"
    "    OR EXISTS(SELECT 1 FROM spine.operator_roles r WHERE"
    " r.tenant_id=NEW.tenant_id AND r.handle=actor.handle\n"
    "       AND r.role IN ('shield_officer','shield_backup'))\n")
_DOLLAR_TAG = re.compile(r"\$(?:[A-Za-z_\x80-\U0010ffff][A-Za-z0-9_\x80-\U0010ffff]*)?\$")
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
_OCT_DIGITS = frozenset("01234567")
_PLPGSQL_STMT_PREFIXES = frozenset({"begin", "then", "else", "loop"})
_PG_TYPE_MULTIWORD = frozenset({"varying", "precision", "with", "without", "time", "zone"})
_MAX_EXPR_DEPTH = 64
_MAX_SCAN_DEPTH = 32
_PG_FORMAT_SPEC = re.compile(
    r"%(?:%|(?:(?P<pos>[1-9]\d*)\$)?(?P<flags>-)?(?P<width>\*(?:(?P<wpos>[1-9]\d*)\$)?|\d+)?(?P<conv>[sIL]))"
)
_PG_BARE_IDENT = re.compile(r"^[a-z_][a-z0-9_]*$")
_PG_RESERVED_IDENT = frozenset({
    "all", "analyse", "analyze", "and", "any", "array", "as", "asc", "asymmetric",
    "both", "case", "cast", "check", "collate", "column", "constraint", "create",
    "current_catalog", "current_date", "current_role", "current_time", "current_timestamp",
    "current_user", "default", "deferrable", "desc", "distinct", "do", "else", "end",
    "except", "false", "fetch", "for", "foreign", "from", "grant", "group", "having",
    "in", "initially", "intersect", "into", "lateral", "leading", "limit", "localtime",
    "localtimestamp", "not", "null", "offset", "on", "only", "or", "order", "placing",
    "primary", "references", "returning", "select", "session_user", "some", "symmetric",
    "system_user", "table", "then", "to", "trailing", "true", "union", "unique", "user",
    "using", "variadic", "when", "where", "window", "with",
})


def _pg_fold_ident(word: str) -> str:
    """PostgreSQL unquoted identifier folding: ASCII A-Z -> a-z only."""
    return "".join(c.lower() if "A" <= c <= "Z" else c for c in word)


def _unescape_unicode_ident(text: str, escape: str = "\\") -> str:
    """Decode PostgreSQL `U&"..."` / `U&'...'` escape sequences (`\\XXXX`, `\\+XXXXXX`, `\\\\`)."""
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        if text[i] == escape:
            if i + 1 < n and text[i + 1] == escape:
                out.append(escape)
                i += 2
                continue
            if i + 1 < n and text[i + 1] == "+" and i + 8 <= n:
                hex_part = text[i + 2 : i + 8]
                if all(ch in _HEX_DIGITS for ch in hex_part):
                    cp = int(hex_part, 16)
                    if 0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                        out.append(chr(cp))
                        i += 8
                        continue
            if i + 5 <= n:
                hex_part = text[i + 1 : i + 5]
                if all(ch in _HEX_DIGITS for ch in hex_part):
                    cp = int(hex_part, 16)
                    if (0xD800 <= cp <= 0xDBFF and i + 10 <= n
                            and text[i + 5] == escape
                            and all(ch in _HEX_DIGITS for ch in text[i + 6 : i + 10])):
                        low = int(text[i + 6 : i + 10], 16)
                        if 0xDC00 <= low <= 0xDFFF:
                            out.append(chr(0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00)))
                            i += 10
                            continue
                    if not (0xD800 <= cp <= 0xDFFF):
                        out.append(chr(cp))
                        i += 5
                        continue
        out.append(text[i])
        i += 1
    return "".join(out)


def _read_quoted(sql: str, start: int, quote: str) -> tuple[str, int]:
    """Read a standard `'...'` or `"..."` literal starting at the opening quote."""
    out: list[str] = []
    i, n = start + 1, len(sql)
    while i < n:
        ch = sql[i]
        if ch == quote:
            if i + 1 < n and sql[i + 1] == quote:
                out.append(quote)
                i += 2
                continue
            return "".join(out), i + 1
        out.append(ch)
        i += 1
    return "".join(out), n


def _read_escape_string(sql: str, start: int) -> tuple[str, int]:
    """Read a PostgreSQL `E'...'` escape string starting at the opening quote."""
    out: list[str] = []
    pending_bytes = bytearray()

    def _flush_bytes() -> None:
        if pending_bytes:
            out.append(pending_bytes.decode("utf-8", errors="latin-1"))
            pending_bytes.clear()

    simple = {"b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
    i, n = start + 1, len(sql)
    while i < n:
        ch = sql[i]
        if ch == "\\" and i + 1 < n:
            nxt = sql[i + 1]
            if nxt in simple:
                _flush_bytes()
                out.append(simple[nxt])
                i += 2
                continue
            if nxt == "x":
                j = i + 2
                while j < n and j < i + 4 and sql[j] in _HEX_DIGITS:
                    j += 1
                if j > i + 2:
                    pending_bytes.append(int(sql[i + 2 : j], 16))
                    i = j
                    continue
            if nxt in _OCT_DIGITS:
                j = i + 1
                while j < n and j < i + 4 and sql[j] in _OCT_DIGITS:
                    j += 1
                pending_bytes.append(int(sql[i + 1 : j], 8) & 0xFF)
                i = j
                continue
            if nxt == "u" and i + 6 <= n and all(c in _HEX_DIGITS for c in sql[i + 2 : i + 6]):
                _flush_bytes()
                cp = int(sql[i + 2 : i + 6], 16)
                if (0xD800 <= cp <= 0xDBFF and i + 12 <= n
                        and sql[i + 6 : i + 8] == "\\u"
                        and all(c in _HEX_DIGITS for c in sql[i + 8 : i + 12])):
                    low = int(sql[i + 8 : i + 12], 16)
                    if 0xDC00 <= low <= 0xDFFF:
                        out.append(chr(0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00)))
                        i += 12
                        continue
                if not (0xD800 <= cp <= 0xDFFF):
                    out.append(chr(cp))
                i += 6
                continue
            if nxt == "U" and i + 10 <= n and all(c in _HEX_DIGITS for c in sql[i + 2 : i + 10]):
                _flush_bytes()
                cp = int(sql[i + 2 : i + 10], 16)
                if 0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                    out.append(chr(cp))
                i += 10
                continue
            _flush_bytes()
            out.append(nxt)
            i += 2
            continue
        if ch == "'":
            if i + 1 < n and sql[i + 1] == "'":
                _flush_bytes()
                out.append("'")
                i += 2
                continue
            _flush_bytes()
            return "".join(out), i + 1
        _flush_bytes()
        out.append(ch)
        i += 1
    _flush_bytes()
    return "".join(out), n


def _sql_tokens(sql: str) -> list[tuple[str, str]]:
    """Tokenize PostgreSQL SQL, stripping line/nested block comments, merging
    newline-separated string continuations, decoding `E'...'` and `U&'...'`/`U&"..."`,
    and preserving identifier quoting/case rules and dollar-quoted bodies."""
    raw: list[tuple[str, str]] = []
    i, n = 0, len(sql)
    saw_newline = False
    while i < n:
        ch = sql[i]
        if ch.isspace():
            if ch in ("\n", "\r"):
                saw_newline = True
            i += 1
            continue
        if ch == "-" and i + 1 < n and sql[i + 1] == "-":
            nl = sql.find("\n", i + 2)
            if nl != -1:
                saw_newline = True
                i = nl + 1
            else:
                i = n
            continue
        if ch == "/" and i + 1 < n and sql[i + 1] == "*":
            depth, i = 1, i + 2
            while i < n and depth:
                if sql[i] in ("\n", "\r"):
                    saw_newline = True
                    i += 1
                elif sql[i] == "/" and i + 1 < n and sql[i + 1] == "*":
                    depth += 1
                    i += 2
                elif sql[i] == "*" and i + 1 < n and sql[i + 1] == "/":
                    depth -= 1
                    i += 2
                else:
                    i += 1
            continue
        if ch == "$":
            m = _DOLLAR_TAG.match(sql, i)
            if m:
                tag = m.group(0)
                end = sql.find(tag, m.end())
                if end == -1:
                    raw.append(("DOLLAR", sql[m.end():]))
                    break
                raw.append(("DOLLAR", sql[m.end():end]))
                i = end + len(tag)
                saw_newline = False
                continue
        if ch in ("u", "U") and i + 2 < n and sql[i + 1] == "&" and sql[i + 2] in ('"', "'"):
            quote = sql[i + 2]
            inner, i = _read_quoted(sql, i + 2, quote)
            raw.append(("UIDENT" if quote == '"' else "USTR", inner))
            saw_newline = False
            continue
        if ch in ("e", "E") and i + 1 < n and sql[i + 1] == "'":
            inner, i = _read_escape_string(sql, i + 1)
            raw.append(("ESTR", inner))
            saw_newline = False
            continue
        if ch in ("b", "B", "x", "X", "n", "N") and i + 1 < n and sql[i + 1] == "'":
            inner, i = _read_quoted(sql, i + 1, "'")
            raw.append(("STR", inner))
            saw_newline = False
            continue
        if ch == '"':
            inner, i = _read_quoted(sql, i, '"')
            raw.append(("IDENT", inner))
            saw_newline = False
            continue
        if ch == "'":
            if saw_newline and raw and raw[-1][0] in ("STR", "ESTR", "USTR"):
                prev_kind, prev_val = raw[-1]
                if prev_kind == "ESTR":
                    inner, i = _read_escape_string(sql, i)
                else:
                    inner, i = _read_quoted(sql, i, "'")
                raw[-1] = (prev_kind, prev_val + inner)
            else:
                inner, i = _read_quoted(sql, i, "'")
                raw.append(("STR", inner))
            saw_newline = False
            continue
        if ch == "_" or ch.isalpha() or ord(ch) >= 0x80:
            j = i + 1
            while j < n and (sql[j] in ("_", "$") or sql[j].isalnum() or ord(sql[j]) >= 0x80):
                j += 1
            raw.append(("WORD", _pg_fold_ident(sql[i:j])))
            i = j
            saw_newline = False
            continue
        if i + 1 < n and sql[i : i + 2] in ("||", "::", "<<", ">>"):
            raw.append(("OP", sql[i : i + 2]))
            i += 2
            saw_newline = False
            continue
        if ch in ".,();=[]":
            raw.append(("PUNCT", ch))
            i += 1
            saw_newline = False
            continue
        if ch.isdigit():
            j = i + 1
            while j < n and sql[j].isdigit():
                j += 1
            raw.append(("NUM", sql[i:j]))
            i = j
            saw_newline = False
            continue
        raw.append(("OTHER", ch))
        i += 1
        saw_newline = False

    # Resolve `U&"..." [UESCAPE 'x']` and `U&'...' [UESCAPE 'x']`, and normalize `ESTR`.
    tokens: list[tuple[str, str]] = []
    i, n = 0, len(raw)
    while i < n:
        kind, val = raw[i]
        if kind in ("UIDENT", "USTR"):
            escape = "\\"
            if (i + 2 < n and raw[i + 1] == ("WORD", "uescape")
                    and raw[i + 2][0] in ("STR", "ESTR") and len(raw[i + 2][1]) == 1):
                escape = raw[i + 2][1]
                i += 2
            tokens.append(("IDENT" if kind == "UIDENT" else "STR",
                           _unescape_unicode_ident(val, escape)))
        elif kind == "ESTR":
            tokens.append(("STR", val))
        else:
            tokens.append((kind, val))
        i += 1
    return tokens


def _parse_search_path_str(value: str) -> list[str]:
    """Parse a comma-separated PostgreSQL `search_path` GUC string, respecting
    double-quoted entries (including escaped `""` and commas inside quotes) and
    folding unquoted entries to ASCII lowercase."""
    parts: list[str] = []
    cur: list[str] = []
    in_quote = False
    i, n = 0, len(value)
    while i < n:
        ch = value[i]
        if in_quote:
            if ch == '"':
                if i + 1 < n and value[i + 1] == '"':
                    cur.append('""')
                    i += 2
                    continue
                in_quote = False
            cur.append(ch)
        elif ch == '"':
            in_quote = True
            cur.append(ch)
        elif ch == ",":
            s = "".join(cur).strip()
            if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
                parts.append(s[1:-1].replace('""', '"'))
            elif s:
                parts.append(_pg_fold_ident(s))
            cur = []
        else:
            cur.append(ch)
        i += 1
    s = "".join(cur).strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        parts.append(s[1:-1].replace('""', '"'))
    elif s:
        parts.append(_pg_fold_ident(s))
    return parts


def _split_statements(tokens: list[tuple[str, str]]) -> list[list[tuple[str, str]]]:
    """Partition a flat token stream into `;`-delimited SQL statements."""
    stmts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    for tok in tokens:
        if tok == ("PUNCT", ";"):
            if cur:
                stmts.append(cur)
                cur = []
        else:
            cur.append(tok)
    if cur:
        stmts.append(cur)
    return stmts


def _is_stmt_start(stmt: list[tuple[str, str]], idx: int, *, in_do: bool) -> bool:
    """Whether `stmt[idx]` opens a statement (top-level SQL or PL/pgSQL inside `DO`)."""
    if idx == 0:
        return True
    if not in_do:
        return False
    prev_kind, prev_val = stmt[idx - 1]
    return ((prev_kind == "WORD" and prev_val in _PLPGSQL_STMT_PREFIXES)
            or (prev_kind == "OP" and prev_val == ">>"))


def _skip_type_name(tokens: list[tuple[str, str]], idx: int) -> int:
    """Advance past a PostgreSQL type name such as `pg_catalog.text`, `varchar(64)`, or `text[]`."""
    m = len(tokens)
    if idx >= m or tokens[idx][0] not in ("WORD", "IDENT"):
        return idx
    idx += 1
    while idx + 1 < m and tokens[idx] == ("PUNCT", ".") and tokens[idx + 1][0] in ("WORD", "IDENT"):
        idx += 2
    while idx < m and tokens[idx][0] == "WORD" and tokens[idx][1] in _PG_TYPE_MULTIWORD:
        idx += 1
    if idx < m and tokens[idx] == ("PUNCT", "("):
        depth, idx = 1, idx + 1
        while idx < m and depth:
            if tokens[idx] == ("PUNCT", "("):
                depth += 1
            elif tokens[idx] == ("PUNCT", ")"):
                depth -= 1
            idx += 1
    while idx + 1 < m and tokens[idx] == ("PUNCT", "[") and tokens[idx + 1] == ("PUNCT", "]"):
        idx += 2
    return idx


def _skip_type_casts(tokens: list[tuple[str, str]], idx: int) -> int:
    """Advance past zero or more trailing `::type` casts."""
    m = len(tokens)
    while idx < m and tokens[idx] == ("OP", "::"):
        nxt = _skip_type_name(tokens, idx + 1)
        if nxt == idx + 1:
            break
        idx = nxt
    return idx


def _eval_pg_format(fmt: str, args: list[str | None]) -> str | None:
    """Evaluate a constant PostgreSQL `format(fmt, ...)` call (`%%`, `%s`, `%I`, `%L`, positional)."""
    out: list[str] = []
    i, n = 0, len(fmt)
    next_arg = 1
    while i < n:
        pct = fmt.find("%", i)
        if pct == -1:
            out.append(fmt[i:])
            break
        out.append(fmt[i:pct])
        m = _PG_FORMAT_SPEC.match(fmt, pct)
        if not m:
            return None
        if m.group(0) == "%%":
            out.append("%")
            i = m.end()
            continue
        width = m.group("width")
        pad_width = 0
        if width is not None:
            if width.startswith("*"):
                wpos = m.group("wpos")
                w_idx = int(wpos) if wpos is not None else next_arg
                if wpos is None:
                    next_arg += 1
                if w_idx < 1 or w_idx > len(args):
                    return None
                w_raw = args[w_idx - 1]
                if w_raw is not None:
                    try:
                        pad_width = int(w_raw)
                    except ValueError:
                        return None
            else:
                pad_width = int(width)
        pos_s = m.group("pos")
        if pos_s is not None:
            arg_idx = int(pos_s)
        else:
            arg_idx = next_arg
            next_arg += 1
        if arg_idx < 1 or arg_idx > len(args):
            return None
        val = args[arg_idx - 1]
        conv = m.group("conv")
        if conv == "s":
            piece = "" if val is None else val
        elif conv == "I":
            if val is None:
                return None
            if _PG_BARE_IDENT.match(val) and val not in _PG_RESERVED_IDENT:
                piece = val
            else:
                piece = '"' + val.replace('"', '""') + '"'
        elif conv == "L":
            piece = "NULL" if val is None else "'" + val.replace("'", "''") + "'"
        else:
            return None
        if pad_width != 0:
            left = (m.group("flags") == "-") or (pad_width < 0)
            n_pad = abs(pad_width)
            if len(piece) < n_pad:
                spaces = " " * (n_pad - len(piece))
                piece = (piece + spaces) if left else (spaces + piece)
        out.append(piece)
        i = m.end()
    return "".join(out)


def _parse_nullable_string_expr(
    tokens: list[tuple[str, str]], idx: int, *, _depth: int = 0
) -> tuple[str | None, bool, int]:
    """Parse a constant string/scalar expression OR SQL `NULL` (with optional cast).
    Returns `(value_or_none, ok, next_idx)`."""
    if _depth > _MAX_EXPR_DEPTH or idx >= len(tokens):
        return None, False, idx
    if tokens[idx] == ("WORD", "null"):
        return None, True, _skip_type_casts(tokens, idx + 1)
    if tokens[idx] == ("WORD", "true"):
        return "t", True, _skip_type_casts(tokens, idx + 1)
    if tokens[idx] == ("WORD", "false"):
        return "f", True, _skip_type_casts(tokens, idx + 1)
    if tokens[idx][0] == "NUM":
        return tokens[idx][1], True, _skip_type_casts(tokens, idx + 1)
    if (tokens[idx] in (("OTHER", "-"), ("OTHER", "+"))
            and idx + 1 < len(tokens) and tokens[idx + 1][0] == "NUM"):
        signed = ("-" + tokens[idx + 1][1]) if tokens[idx][1] == "-" else tokens[idx + 1][1]
        return signed, True, _skip_type_casts(tokens, idx + 2)
    if tokens[idx] == ("PUNCT", "("):
        val, ok, nxt = _parse_nullable_string_expr(tokens, idx + 1, _depth=_depth + 1)
        if ok and nxt < len(tokens) and tokens[nxt] == ("PUNCT", ")"):
            return val, True, _skip_type_casts(tokens, nxt + 1)
    sval, nxt = _parse_string_expr(tokens, idx, _depth=_depth)
    if sval is not None:
        return sval, True, nxt
    return None, False, idx


def _parse_string_expr(
    tokens: list[tuple[str, str]], idx: int, *, _depth: int = 0
) -> tuple[str | None, int]:
    """Fold a compile-time PostgreSQL string expression (`'a' || $$b$$::text`,
    parentheses, `CAST(... AS type)`, `concat(...)`, or `format(...)`)."""
    if _depth > _MAX_EXPR_DEPTH:
        return None, idx
    m = len(tokens)

    def _atom(pos: int) -> tuple[str | None, int]:
        if _depth > _MAX_EXPR_DEPTH or pos >= m:
            return None, pos
        kind, val = tokens[pos]
        if kind in ("STR", "DOLLAR"):
            return val, _skip_type_casts(tokens, pos + 1)
        if tokens[pos] == ("PUNCT", "("):
            inner, nxt = _parse_string_expr(tokens, pos + 1, _depth=_depth + 1)
            if inner is not None and nxt < m and tokens[nxt] == ("PUNCT", ")"):
                return inner, _skip_type_casts(tokens, nxt + 1)
            return None, pos
        if tokens[pos] == ("WORD", "cast") and pos + 1 < m and tokens[pos + 1] == ("PUNCT", "("):
            inner, nxt = _parse_string_expr(tokens, pos + 2, _depth=_depth + 1)
            if inner is not None and nxt < m and tokens[nxt] == ("WORD", "as"):
                after_type = _skip_type_name(tokens, nxt + 1)
                if after_type < m and tokens[after_type] == ("PUNCT", ")"):
                    return inner, _skip_type_casts(tokens, after_type + 1)
            return None, pos
        # Optional `pg_catalog.concat(...)` / `pg_catalog.format(...)` folding.
        cpos = pos
        if (cpos + 2 < m and tokens[cpos][0] in ("WORD", "IDENT")
                and tokens[cpos][1] == "pg_catalog" and tokens[cpos + 1] == ("PUNCT", ".")):
            cpos += 2
        if (cpos + 1 < m and tokens[cpos][0] in ("WORD", "IDENT")
                and tokens[cpos][1] == "concat" and tokens[cpos + 1] == ("PUNCT", "(")):
            parts: list[str] = []
            cur = cpos + 2
            while cur < m:
                part, ok, cur = _parse_nullable_string_expr(tokens, cur, _depth=_depth + 1)
                if not ok:
                    return None, pos
                if part is not None:
                    parts.append(part)
                if cur < m and tokens[cur] == ("PUNCT", ","):
                    cur += 1
                    continue
                if cur < m and tokens[cur] == ("PUNCT", ")"):
                    return "".join(parts), _skip_type_casts(tokens, cur + 1)
                return None, pos
        if (cpos + 1 < m and tokens[cpos][0] in ("WORD", "IDENT")
                and tokens[cpos][1] == "format" and tokens[cpos + 1] == ("PUNCT", "(")):
            cur = cpos + 2
            fmt_str, cur = _parse_string_expr(tokens, cur, _depth=_depth + 1)
            if fmt_str is None:
                return None, pos
            fmt_args: list[str | None] = []
            while cur < m and tokens[cur] == ("PUNCT", ","):
                arg_val, ok, cur = _parse_nullable_string_expr(tokens, cur + 1, _depth=_depth + 1)
                if not ok:
                    return None, pos
                fmt_args.append(arg_val)
            if cur < m and tokens[cur] == ("PUNCT", ")"):
                rendered = _eval_pg_format(fmt_str, fmt_args)
                if rendered is not None:
                    return rendered, _skip_type_casts(tokens, cur + 1)
            return None, pos
        return None, pos

    first, cur = _atom(idx)
    if first is None:
        return None, idx
    pieces = [first]
    while cur < m and tokens[cur] == ("OP", "||"):
        nxt_val, nxt_pos = _atom(cur + 1)
        if nxt_val is None:
            return None, idx
        pieces.append(nxt_val)
        cur = nxt_pos
    return "".join(pieces), cur


def _parse_bool_expr(
    tokens: list[tuple[str, str]], idx: int, *, _depth: int = 0
) -> tuple[bool | None, int]:
    """Parse a PostgreSQL boolean literal (`true`, `false`, `'f'::bool`, etc.)."""
    if _depth > _MAX_EXPR_DEPTH:
        return None, idx
    m = len(tokens)
    if idx >= m:
        return None, idx
    if tokens[idx] == ("PUNCT", "("):
        val, nxt = _parse_bool_expr(tokens, idx + 1, _depth=_depth + 1)
        if val is not None and nxt < m and tokens[nxt] == ("PUNCT", ")"):
            return val, _skip_type_casts(tokens, nxt + 1)
        return None, idx
    if tokens[idx] == ("WORD", "true"):
        return True, _skip_type_casts(tokens, idx + 1)
    if tokens[idx] == ("WORD", "false"):
        return False, _skip_type_casts(tokens, idx + 1)
    sval, nxt = _parse_string_expr(tokens, idx, _depth=_depth)
    if sval is not None:
        low = sval.strip().lower()
        if low in ("true", "t", "yes", "y", "on", "1"):
            return True, nxt
        if low in ("false", "f", "no", "n", "off", "0"):
            return False, nxt
    return None, idx


def _parse_qualified_name(
    stmt: list[tuple[str, str]], idx: int
) -> tuple[list[str], int]:
    """Read a 1-, 2-, or 3-part dot-separated identifier sequence starting at `idx`."""
    m = len(stmt)
    parts: list[str] = []
    if idx < m and stmt[idx][0] in ("WORD", "IDENT"):
        parts.append(stmt[idx][1])
        idx += 1
        while idx + 1 < m and stmt[idx] == ("PUNCT", ".") and stmt[idx + 1][0] in ("WORD", "IDENT"):
            parts.append(stmt[idx + 1][1])
            idx += 2
    return parts, idx


def _is_spine_guard_name(parts: list[str], cur_sp: bool) -> bool:
    return (
        (len(parts) == 3 and parts[1] == "spine" and parts[2] == "eh_episode_guard")
        or (len(parts) == 2 and parts[0] == "spine" and parts[1] == "eh_episode_guard")
        or (len(parts) == 1 and cur_sp and parts[0] == "eh_episode_guard")
    )


def _is_spine_schema_name(parts: list[str], cur_sp: bool) -> bool:
    return (
        (len(parts) == 3 and parts[1] == "spine")
        or (len(parts) == 2 and parts[0] == "spine")
        or (len(parts) == 1 and cur_sp)
    )


def _is_non_executing_def(stmt: list[tuple[str, str]]) -> bool:
    """Whether `stmt` is a DDL definition whose body does not execute at migration time
    (`CREATE [OR REPLACE] [TEMP] [RECURSIVE] VIEW`, `FUNCTION`, `PROCEDURE`, or `RULE`)."""
    m = len(stmt)
    if m < 2 or stmt[0] != ("WORD", "create"):
        return False
    j = 1
    if j + 1 < m and stmt[j] == ("WORD", "or") and stmt[j + 1] == ("WORD", "replace"):
        j += 2
    if j < m and stmt[j][0] == "WORD" and stmt[j][1] in ("temp", "temporary"):
        j += 1
    if j < m and stmt[j] == ("WORD", "recursive"):
        j += 1
    return j < m and stmt[j][0] == "WORD" and stmt[j][1] in ("view", "function", "procedure", "rule")


def _find_begin_atomic(stmt: list[tuple[str, str]]) -> int | None:
    """Index of `BEGIN ATOMIC` in a PG14+ SQL-standard function/procedure definition, or `None`."""
    m = len(stmt)
    for k in range(m - 1):
        if stmt[k] == ("WORD", "begin") and stmt[k + 1] == ("WORD", "atomic"):
            return k
    return None


def _stmt_body_start(stmt: list[tuple[str, str]], *, in_do: bool) -> int:
    """Index of the first SQL statement token, skipping leading PL/pgSQL block prefixes inside `DO`."""
    if not in_do:
        return 0
    i, m = 0, len(stmt)
    while i < m:
        if stmt[i][0] == "WORD" and stmt[i][1] in _PLPGSQL_STMT_PREFIXES:
            i += 1
            continue
        if (i + 2 < m and stmt[i] == ("OP", "<<")
                and stmt[i + 1][0] in ("WORD", "IDENT") and stmt[i + 2] == ("OP", ">>")):
            i += 3
            continue
        break
    return i


def _scan_sql(sql: str, *, session_sp: bool = False, tx_sp: bool = False,
              in_do: bool = False, in_tx: bool = False,
              _depth: int = 0) -> tuple[bool, bool, bool]:
    """Scan PostgreSQL SQL and return `(defines_guard, out_session_sp, out_tx_sp)`."""
    if _depth > _MAX_SCAN_DEPTH:
        return False, session_sp, tx_sp
    cur_sp = tx_sp
    out_session_sp = session_sp
    out_tx_sp = tx_sp
    pre_tx_session_sp = session_sp
    savepoints: list[tuple[str, bool, bool]] = []
    atomic_depth = 0

    for stmt in _split_statements(_sql_tokens(sql)):
        m = len(stmt)
        if atomic_depth > 0:
            if _find_begin_atomic(stmt) is not None:
                atomic_depth += 1
            if stmt[0] == ("WORD", "end"):
                atomic_depth -= 1
            continue
        if not in_do:
            if (stmt[0] == ("WORD", "begin")
                    or (m >= 2 and stmt[0] == ("WORD", "start")
                        and stmt[1] == ("WORD", "transaction"))):
                if not in_tx:
                    pre_tx_session_sp = out_session_sp
                    in_tx = True
                continue
            if stmt[0] == ("WORD", "savepoint") and m >= 2 and stmt[1][0] in ("WORD", "IDENT"):
                if in_tx:
                    savepoints.append((stmt[1][1], out_session_sp, cur_sp))
                continue
            if stmt[0] == ("WORD", "release"):
                j = 2 if m >= 3 and stmt[1] == ("WORD", "savepoint") else 1
                if in_tx and j < m and stmt[j][0] in ("WORD", "IDENT"):
                    sp_name = stmt[j][1]
                    for idx in range(len(savepoints) - 1, -1, -1):
                        if savepoints[idx][0] == sp_name:
                            del savepoints[idx:]
                            break
                continue
            if stmt[0] == ("WORD", "rollback"):
                j = 2 if m >= 2 and stmt[1] in (("WORD", "work"), ("WORD", "transaction")) else 1
                if j < m and stmt[j] == ("WORD", "to"):
                    j += 1
                    if j < m and stmt[j] == ("WORD", "savepoint"):
                        j += 1
                    if in_tx and j < m and stmt[j][0] in ("WORD", "IDENT"):
                        sp_name = stmt[j][1]
                        for idx in range(len(savepoints) - 1, -1, -1):
                            if savepoints[idx][0] == sp_name:
                                _, saved_sess, saved_cur = savepoints[idx]
                                out_session_sp = saved_sess
                                cur_sp = saved_cur
                                out_tx_sp = saved_cur
                                del savepoints[idx + 1 :]
                                break
                    continue
                and_chain = m >= 3 and stmt[-2:] == [("WORD", "and"), ("WORD", "chain")]
                if in_tx:
                    out_session_sp = pre_tx_session_sp
                cur_sp = out_session_sp
                out_tx_sp = out_session_sp
                savepoints.clear()
                in_tx = and_chain
                if in_tx:
                    pre_tx_session_sp = out_session_sp
                continue
            if stmt[0] == ("WORD", "abort"):
                and_chain = m >= 3 and stmt[-2:] == [("WORD", "and"), ("WORD", "chain")]
                if in_tx:
                    out_session_sp = pre_tx_session_sp
                cur_sp = out_session_sp
                out_tx_sp = out_session_sp
                savepoints.clear()
                in_tx = and_chain
                if in_tx:
                    pre_tx_session_sp = out_session_sp
                continue
            if (stmt[0] == ("WORD", "commit")
                    or (stmt[0] == ("WORD", "end")
                        and (m == 1
                             or stmt[1] in (("WORD", "transaction"), ("WORD", "work"), ("WORD", "and"))))):
                and_chain = m >= 3 and stmt[-2:] == [("WORD", "and"), ("WORD", "chain")]
                cur_sp = out_session_sp
                out_tx_sp = out_session_sp
                savepoints.clear()
                in_tx = and_chain
                if in_tx:
                    pre_tx_session_sp = out_session_sp
                continue
        else:
            start_i = _stmt_body_start(stmt, in_do=True)
            if start_i < m and stmt[start_i] == ("WORD", "rollback"):
                out_session_sp = pre_tx_session_sp
                cur_sp = out_session_sp
                out_tx_sp = out_session_sp
                continue
            if start_i < m and stmt[start_i] == ("WORD", "commit"):
                cur_sp = out_session_sp
                out_tx_sp = out_session_sp
                pre_tx_session_sp = out_session_sp
                continue

        body_start = _stmt_body_start(stmt, in_do=in_do)
        non_executing_def = _is_non_executing_def(stmt[body_start:])
        atomic_pos = _find_begin_atomic(stmt) if non_executing_def else None
        scan_limit = atomic_pos if atomic_pos is not None else m

        i = 0
        while i < scan_limit:
            kind, val = stmt[i]
            if kind == "WORD" and val == "set" and _is_stmt_start(stmt, i, in_do=in_do):
                j = i + 1
                is_local = False
                if j < scan_limit and stmt[j][0] == "WORD" and stmt[j][1] in ("local", "session"):
                    is_local = stmt[j][1] == "local"
                    j += 1
                if (j < scan_limit and stmt[j][0] in ("WORD", "IDENT")
                        and stmt[j][1].lower() == "schema"):
                    j += 1
                    if j < scan_limit and stmt[j][0] in ("STR", "DOLLAR"):
                        # PostgreSQL `SET [LOCAL|SESSION] SCHEMA 'x'` is `SET search_path = 'x'`
                        # under GUC_LIST_QUOTE (exact literal schema name).
                        new_has = stmt[j][1] == "spine"
                        cur_sp = new_has
                        if not is_local:
                            out_session_sp = new_has
                            out_tx_sp = new_has
                        elif not in_do or in_tx:
                            out_tx_sp = new_has
                        break
                elif (j < scan_limit and stmt[j][0] in ("WORD", "IDENT")
                        and stmt[j][1].lower() == "search_path"):
                    j += 1
                    if j < scan_limit and (stmt[j] == ("WORD", "to") or stmt[j] == ("PUNCT", "=")):
                        j += 1
                        schemas: list[str] = []
                        reset_default = False
                        while j < scan_limit:
                            if stmt[j] == ("WORD", "default"):
                                reset_default = True
                            elif stmt[j][0] in ("STR", "DOLLAR", "WORD", "IDENT"):
                                # Per PostgreSQL GUC_LIST_QUOTE, single-quoted literals in `SET search_path`
                                # preserve exact case and embedded commas as single schema names.
                                schemas.append(stmt[j][1])
                            j += 1
                        new_has = False if reset_default else ("spine" in schemas)
                        cur_sp = new_has
                        if not is_local:
                            out_session_sp = new_has
                            out_tx_sp = new_has
                        elif not in_do or in_tx:
                            out_tx_sp = new_has
                        break
            elif kind == "WORD" and val == "reset" and _is_stmt_start(stmt, i, in_do=in_do):
                if (i + 1 < scan_limit and stmt[i + 1][0] in ("WORD", "IDENT")
                        and stmt[i + 1][1].lower() in ("search_path", "all")):
                    cur_sp = False
                    out_session_sp = False
                    out_tx_sp = False
                    break
            elif kind == "WORD" and val == "discard" and _is_stmt_start(stmt, i, in_do=in_do):
                if i + 1 < scan_limit and stmt[i + 1] == ("WORD", "all"):
                    cur_sp = False
                    out_session_sp = False
                    out_tx_sp = False
                    break
            elif (not non_executing_def
                    and kind in ("WORD", "IDENT") and val == "set_config"
                    and i + 1 < scan_limit and stmt[i + 1] == ("PUNCT", "(")
                    and not (i >= 1 and stmt[i - 1] == ("WORD", "function"))
                    and not (i >= 2 and stmt[i - 1] == ("PUNCT", ".")
                             and not (stmt[i - 2][0] in ("WORD", "IDENT")
                                      and stmt[i - 2][1] == "pg_catalog"))):
                arg1, p = _parse_string_expr(stmt, i + 2)
                if arg1 is not None and p < scan_limit and stmt[p] == ("PUNCT", ","):
                    arg2, ok2, p = _parse_nullable_string_expr(stmt, p + 1)
                    if ok2 and p < scan_limit and stmt[p] == ("PUNCT", ","):
                        arg3, p = _parse_bool_expr(stmt, p + 1)
                        if (arg3 is not None and p < scan_limit and stmt[p] == ("PUNCT", ")")
                                and arg1.lower() == "search_path"):
                            new_has = False if arg2 is None else ("spine" in _parse_search_path_str(arg2))
                            cur_sp = new_has
                            if not arg3:
                                out_session_sp = new_has
                                out_tx_sp = new_has
                            elif not in_do or in_tx:
                                out_tx_sp = new_has
                            i = p + 1
                            continue
            elif kind == "WORD" and val == "do" and _is_stmt_start(stmt, i, in_do=in_do):
                j = i + 1
                while j < scan_limit:
                    if stmt[j] == ("WORD", "language"):
                        j += 2
                        continue
                    if stmt[j][0] in ("DOLLAR", "STR"):
                        found, new_sess, new_tx = _scan_sql(
                            stmt[j][1],
                            session_sp=out_session_sp,
                            tx_sp=cur_sp,
                            in_do=True,
                            in_tx=in_tx,
                            _depth=_depth + 1,
                        )
                        out_session_sp = new_sess
                        cur_sp = new_tx
                        out_tx_sp = new_tx
                        if found:
                            return True, out_session_sp, out_tx_sp
                    j += 1
                break
            elif in_do and kind == "WORD" and val == "execute" and _is_stmt_start(stmt, i, in_do=True):
                dyn_sql, nxt = _parse_string_expr(stmt, i + 1)
                if dyn_sql is not None:
                    prev_sess = out_session_sp
                    found, new_sess, new_tx = _scan_sql(
                        dyn_sql,
                        session_sp=out_session_sp,
                        tx_sp=cur_sp,
                        in_do=False,
                        in_tx=in_tx,
                        _depth=_depth + 1,
                    )
                    out_session_sp = new_sess
                    cur_sp = new_tx
                    if in_tx:
                        out_tx_sp = new_tx
                    elif new_sess != prev_sess:
                        out_tx_sp = new_sess
                    if found:
                        return True, out_session_sp, out_tx_sp
                    i = nxt
                    continue
            elif kind == "WORD" and val == "create":
                j = i + 1
                if (j + 1 < scan_limit and stmt[j] == ("WORD", "or")
                        and stmt[j + 1] == ("WORD", "replace")):
                    j += 2
                if j < scan_limit and stmt[j] == ("WORD", "function"):
                    parts, j = _parse_qualified_name(stmt, j + 1)
                    if j < scan_limit and stmt[j] == ("PUNCT", "("):
                        if _is_spine_guard_name(parts, cur_sp):
                            return True, out_session_sp, out_tx_sp
            elif (kind == "WORD" and val == "alter"
                    and i + 1 < scan_limit
                    and stmt[i + 1] in (("WORD", "function"), ("WORD", "routine"))):
                parts, j = _parse_qualified_name(stmt, i + 2)
                if parts:
                    if j < scan_limit and stmt[j] == ("PUNCT", "("):
                        depth, j = 1, j + 1
                        while j < scan_limit and depth:
                            if stmt[j] == ("PUNCT", "("):
                                depth += 1
                            elif stmt[j] == ("PUNCT", ")"):
                                depth -= 1
                            j += 1
                    if _is_spine_guard_name(parts, cur_sp):
                        return True, out_session_sp, out_tx_sp
                    if (j + 2 < scan_limit and stmt[j] == ("WORD", "rename")
                            and stmt[j + 1] == ("WORD", "to")
                            and stmt[j + 2][0] in ("WORD", "IDENT")
                            and stmt[j + 2][1] == "eh_episode_guard"
                            and _is_spine_schema_name(parts, cur_sp)):
                        return True, out_session_sp, out_tx_sp
                    if (j + 2 < scan_limit and stmt[j] == ("WORD", "set")
                            and stmt[j + 1] == ("WORD", "schema")
                            and stmt[j + 2][0] in ("WORD", "IDENT")
                            and stmt[j + 2][1] == "spine"
                            and parts[-1] == "eh_episode_guard"):
                        return True, out_session_sp, out_tx_sp
            i += 1

        if atomic_pos is not None and not (atomic_pos + 2 < m and stmt[atomic_pos + 2] == ("WORD", "end")):
            atomic_depth += 1
    return False, out_session_sp, out_tx_sp


def _defines_guard(sql: str, *, search_path_has_spine: bool = False,
                   in_do: bool = False) -> bool:
    """Whether `sql` defines or alters `spine.eh_episode_guard(...)` in any spelling
    PostgreSQL accepts: keyword casing, double/Unicode identifier quoting,
    3-part catalog qualification, whitespace/comments between tokens,
    `SET search_path`/`SET SCHEMA`/`set_config`, `ALTER FUNCTION`, or a `DO`/`EXECUTE` block."""
    found, _, _ = _scan_sql(
        sql,
        session_sp=search_path_has_spine,
        tx_sp=search_path_has_spine,
        in_do=in_do,
    )
    return found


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
        start = text.index(head)
        end = text.index("\nEND $$;\n", start) + len("\nEND $$;\n")
        remainder = text[:start] + "\n" + text[end:]
        self.assertFalse(
            _defines_guard(remainder),
            f"{path.name} defines or alters spine.eh_episode_guard() a second time "
            f"outside its canonical {head!r} block",
        )
        return text[start:end]

    def test_T1_the_migration_s_guard_is_0127_s_text_but_one_arm(self):
        """PROPERTY: the function text in the migration equals 0127's
        `eh_episode_guard` except `CREATE OR REPLACE` and the one widened
        `clock_uncertain` arm, and no migration defines the function but
        these two and the one T3 compares."""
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
        self.assertEqual(definers, sorted([theirs.name, mine.name,
                                           self._one(SHIELDED).name]),
                         "another migration defines spine.eh_episode_guard(), so "
                         f"restating 0127's text would undo it: {definers}")

    def test_T3_the_guard_in_force_is_0146_s_text_but_the_owner_test(self):
        """PROPERTY: the last migration to define the guard states 0146's text
        except the owner test of its claim branch (#2510)."""
        latest, before = self._one(SHIELDED), self._one(RESTATING)
        self.assertGreater(latest.name, before.name)
        new = self._guard(latest, "CREATE OR REPLACE")
        old = self._guard(before, "CREATE OR REPLACE")
        self.assertEqual(old.count(OWNER_ACTIVE), 1)
        self.assertEqual(new.count(OWNER_ACTIVE_NO_SHIELD), 1,
                         f"{latest.name}'s claim branch does not hold the one "
                         "owner test")
        restated = new.replace(OWNER_ACTIVE_NO_SHIELD, OWNER_ACTIVE)
        drift = "".join(difflib.unified_diff(
            old.splitlines(True), restated.splitlines(True), before.name,
            latest.name + " (its owner test restored)", n=1))
        self.assertEqual(restated, old, f"{latest.name}'s guard differs from "
                         f"{before.name}'s beyond its owner test:\n{drift[:4000]}")


if __name__ == "__main__":
    unittest.main()
