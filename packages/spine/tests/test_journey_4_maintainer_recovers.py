"""ESSENTIAL JOURNEY 4 — THE MAINTAINER, RECOVERING A FAILED SYSTEM: one
night on the living loop's campus, walked as one story, and a stranger's
copy of the published CLI is the verdict.

**THE JOURNEY (the capability ledger's J-4, J-3.delivery, G-J4-b,
G-J4-c):** a maintainer brings a failed campus back — the process at
boot, a model outage, a worker's restart, the sends stopped and resumed,
the beat's mark read by an operator. One fictional story on Loop Hall: no worker has ever beaten when a
resident reports the outage; the maintainer boots the worker, a worker
dies mid-pass and the next beat carries the card; the model provider
goes down while four more residents report; the sends are frozen and a
second worker stalls holding its claim; the carrier refuses one number;
the standing worker is stopped; and the maintainer names the local
authority and restarts it. The artifact the story ends in is the
operator's export of the night, GREEN in the published CLI's own process
(TESTING_DOCTRINE.md §2's model).

**THE LEGS — each asserts the property and the refusal that proves it:**

| leg | property | refusal |
|---|---|---|
| ⓪ the campus found down (J-4) | a report is admitted while no worker runs; the operator's read says no beat was ever recorded, the mind is unconfigured, the breaker closed | a cookieless `GET /api/console/health` is 401; the public `/healthz` answers `{"status": "up"}` and nothing else |
| ① the boot (J-4) | `python3 -m packages.spine.worker --once`, a real process with nothing configured, exits 0 naming the anchor, both wires and the mind's one missing ingredient — the routed provider's key, the whole gap line — and not the campus's configured calendar; its beat is recorded | a named authority with no `tsa.cnf` refuses the boot: exit 1, the sentence, and still no beat recorded |
| ② the restart (J-4) | the card a worker process died on mid-pass (SIGKILLed, the card left in `understanding` with nothing of the pass staged) is re-picked by the next beat and carried to `(active, owner_assigned)` with one draft | the narrow recovery declines (`recovered: 0`), and ⑦ reads ONE `understand.pipeline_completed` on the card |
| ③ the model outage (J-4) | with the provider down, four reports each land `triage_review`, `needs_operator`, cause `transport_error`, no notice; the durable breaker holds four failures and opens; the operator's read shows it open; a member reporting now meets the 911 line elevated (the posture read and her receipt); a named human ratifies one card leaving the reporter question unanswered, and a beat with no mind elevates it, refuses its chain and drafts nothing (ruling 266); the human ratifies another "not implicated", and the next beat routes and drafts it | under the open breaker a live provider gets zero connections and the next report lands `breaker_open`; a cookieless ratify is 401 |
| ④ the sends stop and resume (J-4, J-3.delivery) | after a freeze and a stalled claimant, the approved notice reaches the wire once: each reachable number handed to a wire once across every beat, one rail item, `executed`; the carrier's refusal lands `failed` and the STOP `endpoint_suppressed`, each with its last-inch task, high-need first; a named human walks the high-need resident's last inch | the frozen beat sends nothing and names the FREEZE, the item back on `pending`; while another worker holds the claim the beat attempts nothing; the stalled worker, waking past its lease, is refused the wire (`EpochStale`) and the item returns to `pending` |
| ⑤ the standing process stopped (J-4, G-J4-c's field) | `python3 -m packages.spine.worker --interval 1` beats at least twice, then on SIGTERM exits 0 saying it is finishing the current organ | while no worker runs the mark does not move, and the operator's read shows its age growing |
| ⑥ the release path, in this process (J-4, G-J4-a) | `infra/migrate.py`'s capture accepts exactly the corpus this campus runs, version for version against its ledger | the runner refuses without the gated release word, and with the word but no owner DSN |
| ⑦ the authority, the restart, the stranger (J-4, I-5) | the restarted process names the pinned authority and its beat is recorded; the operator's export of the night, as a file, is GREEN in the CLI's own process, CA and head pinned; in that chain the card's story in order, one `understand.pipeline_completed` and one `notice.dispatched` on it, three moves into `sending` (two accepts, one failure), the ratification by the named human before its card's route, and the walk under the human's name | the same export with the walk rewritten to name another seat is RED [canonical] in the CLI's own process |

**WHICH SIDE OF THE LINE.** Every human act is a route: report, sign in,
read the health, ratify, approve, freeze, lift, walk the last inch, fetch
the export. Every machine act is `worker.beat` — in this process, or in a
real OS process started with `python3 -m packages.spine.worker` (①, ⑤,
⑦) or `python3 -c` (②, the process that dies). Two seams are driven by
hand, and named: the stalled worker's claim and its late wire request
(`claim_for_send`, `proceed_to_wire` — the two halves `run_send` calls in
one breath, so no beat can stall between them), and the release runner's
`capture` and `main` (⑥), imported. The model is a stub (②) or a local
fake provider (③: dead, then live and refused), both wires are fakes
(ruling 71), the authority is the local test TSA, and every route is
crossed through `TestClient` in this process.

**LEGS THIS REHEARSAL DOES NOT WALK — some are walked elsewhere, named per bullet:**

  * **a database restart under a standing worker** (J-4's "restarts are
    handled", G-J4-d): not walked HERE, since this rehearsal's outage leg
    ③ is the model's, not the database's, but walked by the tree:
    `test_worker_seams.py::StandingWorkerReconnects` runs a real
    `python3 -m packages.spine.worker --interval 1`, terminates its
    backend, then restarts its server, and after each the mark moves
    again within `BACKOFF_SECONDS` + 30 s. The cure is keyed on the
    connection's closed state in `beat`'s `organ()` helper: a dead
    connection leaves the beat for `run_forever`'s `WORLD` reconnect,
    and an error on a live one stays that organ's (cured by maker
    4559, doored SAFE by door 4564). A half-open socket psycopg
    has not noticed is walked nowhere (`worker.py`'s ponytail);
  * **a claimant that dies holding its lease** (J-4, AC-10): the item
    stays `claimed` forever — `dispatch.py`'s NO REAPER;
  * **a send crash mid-fan-out** (J-4, AC-10): `resume_send` and
    `mark_ambiguous` have no production caller;
  * **an ambiguous send** (J-3.delivery): `outcome_ambiguous` is terminal
    by schema, `delivery.resent_on_ambiguity` has no producer, and an
    ordinary person whose only row is ambiguous gets no last-inch task
    (`restore_reach.py`, door P1-1);
  * **a repeatedly refused item** (J-3.delivery, AC-10): no dead-letter
    and no retry ceiling;
  * **a watcher that pages on a stopped beat** (G-J4-c): nothing watches
    `last_beat_at`; ⑤ witnesses the field, never a watcher;
  * **the API as a real process** (G-J4-b): the worker runs as a real
    process here; the API does not;
  * **a database restore** (J-4, G-A15-d): no restore target, and the
    exit drill is waived;
  * **the release applied to a database** (G-J4-a): the image carries
    neither `infra/` nor `db/` (the Dockerfile's own note), and the runner
    hands its script to `psql`, which this module does not run;
    `test_migration_release` applies it in its own container;
  * **a worker dying between routing and drafting** (J-4): no automated
    recovery (`worker.py`'s own list).

**WHAT THIS CANNOT DO.** It does not show that a walked last inch stays
closed: measured on this story's campus while writing it, the next sweep
opened a new task for the walked resident, whose `failed` row still reads
unreached (0091: a resolved task stops blocking). Nothing here asserts it
either way. OpenSSL is this machine's: doors 4506 and 4510 could not
verify CI's OpenSSL 3.0.x.

**RED-FIRST — MEASURED on this module's committed bytes: 34 sabotages,
each one hunk of product bytes applied, the module run, the file
restored; 34 of 34 RED, each at the leg named (the diffs and the run
lines are in the maker's report):**

  * ⓪ the health route without `Depends(require_operator)` (200 ≠ 401);
    `/healthz` returning a second field; the read's mind always
    `configured`; the read's beat taken from the clock, not the column;
  * ① the wires line not printed; a directory without `tsa.cnf` degraded
    to unconfigured (exit 0 ≠ 1); the mind's gap line not logged; the
    calendar line printed though configured; the mark's UPDATE a no-op;
  * ② `_pending_cards` blind to `understanding` ((0, 0, 0)); the narrow
    recovery taken for every card (the dying process never reaches a
    model call and exits 0); the narrow recovery taken for any card in
    `understanding` ((0, 1, 0));
  * ③ `_safety_line_elevated` false; the breaker admitting while open
    (7 ≠ 0 connections); the breaker's `record` a no-op; the health read's
    breaker forced closed; the open-breaker abstention sealed as
    `transport_error`; `needs_operator` sealed false; the ratified organ
    routing without drafting ((1, 0)); the ratify route without its guard
    (422 ≠ 401);
  * ④ `current_epoch`'s live-freeze refusal blinded (the refusal stops
    naming the FREEZE); the fence's lease leg dropped (`EpochStale` not
    raised); `_pending_items` taking a claimed item (the held beat attempts
    it); `_high_need` empty (the order);
  * ⑤ no SIGTERM handler (-15 ≠ 0); `run_forever` returning after one beat
    (did not beat twice); the read's age pinned at 0;
  * ⑥ the capture missing the newest file; the word gate dropped; the DSN
    gate dropped;
  * ⑦ `_seal` anchoring nothing (the export route's 404); the boot's pin
    line not printed; the last-inch resolve sealed under another seat; the
    CLI's canonical layer skipped (the rewritten walk GREEN).

**ASSERTED, WITH NO SABOTAGE OF ITS OWN MEASURED:** ②'s setup facts (the
card in `understanding`, nothing staged); ④'s item back on `pending` after
the freeze, its one rail item `executed`, and each number handed over once
(the doubled attempt is `_pending_items`' sabotage above, red at the held
beat); ⑤'s mark standing still (the clock-for-column sabotage reddens ⓪
first); ⑦'s story order and its counts, and the ratification before its
card's route.
"""
import importlib.util
import json
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

from packages.spine.tests import stranger_capture as capture
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale, claim_for_send, proceed_to_wire)
# Modules, not classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests import test_third_party_verifier as tpv  # noqa: E402
from packages.spine.understand.health_store import health_provider  # noqa: E402
from packages.spine.understand.router import PROVIDERS  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]

#: A worker process that dies mid-pass: the stub mind's first model call
#: SIGKILLs its own process, after the pass took the card off `received`
#: and before anything was sealed — deterministic, so no timer races it.
_DIES_MID_PASS = """
import os, signal, sys
import psycopg
from packages.spine import worker
from packages.spine.understand.health_store import DbProviderHealth
dsn, tenant = sys.argv[1:3]
worker.beat(worker._connect(dsn, tenant), tenant_id=tenant,
            understanding=worker.Understanding(
                call=lambda step, prompt, on_progress:
                    os.kill(os.getpid(), signal.SIGKILL),
                prompts_for=lambda *a, **k: "prompt",
                model_for=lambda step: ("stub-model", "v0"),
                taxonomy_release="issue-taxonomy/v0",
                window_at=lambda now: "business_hours",
                health=DbProviderHealth(
                    lambda: psycopg.connect(dsn, autocommit=True))))
"""


class MaintainerRecovers(unittest.TestCase):
    # BORROWED WHOLE, never re-typed and never inherited (a subclass would
    # run every LivingLoop test again) — journey 5's pattern: the living
    # loop's campus (its `setUpClass` builds this class its own database
    # with `start_db()`), its seams, its reads and its skeptic.
    setUpClass = loop.LivingLoop.__dict__["setUpClass"]
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]
    setUp = loop.LivingLoop.setUp
    _close_the_circuit = loop.LivingLoop._close_the_circuit
    _health_outcomes = loop.LivingLoop._health_outcomes
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _assemble = loop.LivingLoop._assemble
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _card_state = loop.LivingLoop._card_state
    _rows = loop.LivingLoop._rows
    _payloads = loop.LivingLoop._payloads
    _staged = loop.LivingLoop._staged
    _sign_in = loop.LivingLoop._sign_in
    _authority = loop.LivingLoop._authority
    _skeptic = loop.LivingLoop._skeptic

    def _process(self, *args, **extra):
        """A real OS process, as a maintainer starts one: this interpreter,
        the repository as its directory, and only the two variables it
        cannot run without — no provider key, no authority, no wire — plus
        `extra`. The database is the one the borrowed `setUpClass` built
        (`start_db()`) and seated in the environment the API reads."""
        return subprocess.Popen(
            [sys.executable, *args], cwd=REPO, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env={"PATH": os.environ["PATH"],
                 "SPINE_DATABASE_URL": os.environ["SPINE_DATABASE_URL"],
                 "SPINE_TENANT_ID": loop.T1, **extra})

    def _boot(self, **extra):
        """`python3 -m packages.spine.worker --once`: exit, stdout, stderr."""
        p = self._process("-m", "packages.spine.worker", "--once", **extra)
        out, err = p.communicate(timeout=300)
        return p.returncode, out, err

    def _health(self):
        """The operator's honest read, `GET /api/console/health`."""
        self._sign_in()
        r = self.client.get("/api/console/health")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _outbox(self, notice_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT outbox_id, state FROM spine.outbox WHERE "
                        "tenant_id = %s AND payload_ref->>'notice_id' = %s",
                        (loop.T1, str(notice_id)))
            return [(str(o), s) for o, s in cur.fetchall()]

    def test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night(  # noqa: E501
            self):
        routed_key = PROVIDERS[health_provider(self.conn)].key_env
        self.enterContext(mock.patch.dict(os.environ))
        os.environ.pop(routed_key, None)

        # ── ⓪ THE CAMPUS AS THE MAINTAINER FINDS IT: no worker has ever
        # beaten. The public probe cannot tell; the operator's read can.
        self.client.cookies.clear()
        self.assertEqual(self.client.get("/api/console/health").status_code,
                         401)
        self.assertEqual(self.client.get("/healthz").json(), {"status": "up"})
        down = self._health()
        self.assertEqual((down["last_beat_at"], down["mind"],
                          down["db_reachable"],
                          down["provider_breaker_open"]),
                         (None, "unconfigured", True, False), down)
        card = self._report("The whole of Loop Hall lost power tonight and "
                            "the outlets in every room are dead.")
        self.assertEqual(self._card_state(card), ("received", "none"))

        # ── ① THE BOOT. A named authority that cannot anchor refuses the
        # boot, and no beat is recorded …
        empty = tempfile.mkdtemp(prefix="libration-j4-no-tsa-")
        self.addCleanup(os.rmdir, empty)
        code, out, err = self._boot(SPINE_LOCAL_TSA_DIR=empty)
        self.assertEqual(code, 1, out + err)
        self.assertIn("holds no tsa.cnf — a worker told to anchor refuses "
                      "to run unanchored", err)
        self.assertIsNone(self._health()["last_beat_at"])
        # … and the honest boot names every seam it lacks, beats, and moves
        # nothing it has no mind to move.
        code, out, err = self._boot()
        self.assertEqual(code, 0, out + err)
        self.assertIn("worker: anchoring unconfigured — no "
                      "SPINE_LOCAL_TSA_DIR", out)
        self.assertIn("worker: wires unconfigured — sms (no provider), "
                      "email (no provider)", out)
        self.assertNotIn("calendar unconfigured", out)
        self.assertIn(f"understanding: unconfigured — missing {routed_key}\n",
                      err)
        booted = self._health()
        self.assertIsNotNone(booted["last_beat_at"])
        self.assertEqual(booted["mind"], "unconfigured")
        self.assertEqual(self._card_state(card), ("received", "none"))

        # ── ② THE RESTART. A worker dies mid-pass on that card …
        dying = self._process("-c", _DIES_MID_PASS,
                              os.environ["SPINE_DATABASE_URL"], loop.T1)
        dying.communicate(timeout=300)
        self.assertEqual(dying.returncode, -signal.SIGKILL)
        self.assertEqual(self._card_state(card)[0], "understanding")
        self.assertEqual(self._staged(card, "understand."), [])
        with self.conn.cursor() as cur:
            # ponytail: any advisory lock on this class's own database is
            # the dead session's card lease; filter by its key if a second
            # holder ever shares the campus.
            for _ in range(300):
                cur.execute("SELECT count(*) FROM pg_locks "
                            "WHERE locktype = 'advisory'")
                if cur.fetchone()[0] == 0:
                    break
                time.sleep(0.1)
            else:
                self.fail("the dead worker's card lease was never released")
        # … and the next beat carries it, by the full re-run.
        restarted = self._beat(wire=loop.FakeWire())
        self.assertEqual(restarted["errors"], {}, restarted)
        self.assertEqual(
            (restarted["understanding"]["understood"],
             restarted["understanding"]["recovered"],
             restarted["understanding"]["drafted"]), (1, 0, 1),
            restarted["understanding"])
        self.assertEqual(self._card_state(card), ("active", "owner_assigned"))
        notice, state = self._notice_of(card)
        self.assertEqual(state, "draft")

        # ── ③ THE MODEL OUTAGE. The provider is down and four residents
        # report: each pass fails at its first step, the durable breaker
        # records every failure, and every card goes to a named human.
        dead = loop.FakeProvider()
        dead.close()
        outage = [self._report(text) for text in (
            "The lifts in Loop Hall stopped between floors when the power "
            "went.",
            "The Loop Hall kitchen fridges are warm and the lights are off.",
            "The Loop Hall laundry room is dark and the machines are dead.",
            "The Loop Hall study lounge has no power at any outlet.")]
        lifts = outage[0]
        out = worker.beat(self.conn, tenant_id=loop.T1,
                          understanding=self._assemble(dead), now=loop.NOW)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["understanding"]["to_a_human"], 4,
                         out["understanding"])
        for c in outage:
            self.assertEqual(self._card_state(c)[0], "triage_review")
            [degraded] = self._payloads(c, "understand.pipeline_degraded")
            self.assertEqual((degraded["cause"], degraded["needs_operator"]),
                             (["transport_error"], True), degraded)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.notices WHERE "
                        "tenant_id = %s AND card_id = ANY(%s::uuid[])",
                        (loop.T1, outage))
            self.assertEqual(cur.fetchone()[0], 0)
        self.assertEqual([ok for ok, _ in self._health_outcomes()],
                         [False] * 4)
        self.assertTrue(self._health()["provider_breaker_open"])
        # A member reporting now meets the 911 line first …
        self.client.cookies.clear()
        self.assertTrue(self.client.get(
            "/api/intake/safety-posture").json()["elevate_safety_line"])
        r = self.client.post("/api/reports", json={
            "reporter_ref": "wren@example.edu",
            "content_text": "The stair lights in Loop Hall are out too."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["safety_line_elevated"], r.text)
        stairs = r.json()["card_id"]
        # … and the open breaker spares the provider: not one connection.
        back = loop.FakeProvider()
        self.addCleanup(back.close)
        out = worker.beat(self.conn, tenant_id=loop.T1,
                          understanding=self._assemble(back), now=loop.NOW)
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(back.connections, 0)
        self.assertEqual(self._card_state(stairs)[0], "triage_review")
        [degraded] = self._payloads(stairs, "understand.pipeline_degraded")
        self.assertEqual(degraded["cause"], ["breaker_open"], degraded)
        # THE HUMAN LANE needs no model: a named human ratifies, and a beat
        # with no mind at all routes and drafts.
        # ~~routes and drafts~~ — CHANGED 2026-10-13 by the founder's RULING
        # 266 (fork F-1), his selected option: "until a human ratifies, the
        # card is elevated and the machine drafts no notice. Journey 4's
        # human-lane expectation changes to say so; the machine never
        # presumes 'no' for the reporter." No U-step answered on these
        # cards (the outage), so the ratification carries TRV-2's claim:
        # one left unanswered is elevated, refused its chain, and drafts
        # nothing; the lifts, ratified "not implicated", route and draft.
        claims = {"issue_class": "utility.electric_power",
                  "entity_ref": loop.HALL, "urgency": "elevated",
                  "safety_adjacent": False,
                  "reason": "the lifts are part of the hall's outage"}
        self.client.cookies.clear()
        self.assertEqual(self.client.post(
            f"/api/console/cards/{lifts}/ratify", json=claims).status_code,
            401)
        self._sign_in()
        fridges = outage[1]
        unanswered = self.client.post(
            f"/api/console/cards/{fridges}/ratify",
            json={**claims, "reason": "the fridges are on the hall's feed"})
        self.assertEqual(unanswered.status_code, 200, unanswered.text)
        self.assertIn("shield", unanswered.json(), unanswered.text)
        held = worker.beat(self.conn, tenant_id=loop.T1,
                           window_at=lambda now: "business_hours",
                           now=loop.NOW)
        self.assertEqual(held["errors"], {}, held)
        self.assertEqual((held["ratified"]["routed"],
                          held["ratified"]["drafted"]), (1, 0),
                         held["ratified"])
        self.assertEqual(self._card_state(fridges)[0], "routing_exception",
                         "a card ratified with the reporter question "
                         "unanswered reached its chain")
        ratified = self.client.post(f"/api/console/cards/{lifts}/ratify",
                                    json={**claims,
                                          "person_implicating": False})
        self.assertEqual(ratified.status_code, 200, ratified.text)
        out = worker.beat(self.conn, tenant_id=loop.T1,
                          window_at=lambda now: "business_hours", now=loop.NOW)
        self.assertEqual(out["errors"], {}, out)
        self.assertIn("unconfigured", out["understanding"])
        self.assertEqual((out["ratified"]["routed"],
                          out["ratified"]["drafted"]), (1, 1), out["ratified"])
        self.assertEqual(self._card_state(lifts),
                         ("active", "owner_assigned"))

        # ── ④ THE SENDS STOP AND RESUME, nothing lost and nothing doubled.
        sent = []  # every number any wire was handed from here on
        self._sign_in()
        self.assertEqual(self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "every Loop Hall resident must be told"}
        ).status_code, 200)
        self.assertEqual(self.client.post(
            "/api/console/send-posture/freeze",
            json={"reason": "the carrier is failing — stop every send "
                            "until it is back"}).status_code, 200)
        wire = loop.FakeWire()
        frozen = self._beat(wire=wire)
        sent += wire.sent
        self.assertEqual(frozen["errors"], {}, frozen)
        self.assertEqual(frozen["dispatch"]["armed"], 1)
        [refused] = frozen["dispatch"]["refused"]
        self.assertIn("FREEZE", refused["refused"])
        [(item, item_state)] = self._outbox(notice)
        self.assertEqual(item_state, "pending")
        self.assertEqual(self.client.post(
            "/api/console/send-posture/freeze/lift",
            json={"reason": "the carrier answers again"}).status_code, 200)
        # A second worker claims the item and stalls before its wire …
        # ponytail: the stall is driven through the two halves `run_send`
        # calls; stall a real worker process between them once AC-10's
        # kill harness exists.
        claim_for_send(self.conn, tenant_id=loop.T1, outbox_id=item,
                       claimant="loop-worker-stalled", lease_seconds=1)
        wire = loop.FakeWire()
        held = self._beat(wire=wire)
        sent += wire.sent
        self.assertEqual(held["errors"], {}, held)
        self.assertEqual((held["dispatch"]["armed"],
                          held["dispatch"]["dispatched"],
                          held["dispatch"]["refused"]), (0, [], []))
        # … wakes past its lease, and the fence refuses it the wire.
        time.sleep(1.5)
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=loop.T1, outbox_id=item,
                            claimant="loop-worker-stalled")
        self.assertEqual(self._outbox(notice), [(item, "pending")])
        # The carrier is back, and still refuses one number.
        wire = loop.FakeWire(refuse={loop.EP[loop.WREN]})
        resumed = self._beat(wire=wire)
        sent += wire.sent
        self.assertEqual(resumed["errors"], {}, resumed)
        self.assertEqual(
            [(d["accepted"], d["failed"], d["suppressed"])
             for d in resumed["dispatch"]["dispatched"]], [(2, 1, 1)],
            resumed["dispatch"])
        self.assertEqual(sorted(sent), sorted(
            [loop.EP[loop.OKAFOR], loop.EP[loop.TAM]]))
        self.assertEqual(self._outbox(notice), [(item, "executed")])
        self.assertEqual({m: s for m, (s, _) in self._rows(notice).items()},
                         {loop.OKAFOR: "gateway_accepted",
                          loop.TAM: "gateway_accepted",
                          loop.WREN: "failed",
                          loop.NADIA: "endpoint_suppressed"})
        self._sign_in()
        owed = [e for e in self.client.get(
            "/api/console/escalations").json()["escalations"]
            if e["notice_id"] == notice]
        self.assertEqual([(e["member_ref"], e["reason"], e["high_need"])
                          for e in owed],
                         [(loop.WREN, "channel_failed", True),
                          (loop.NADIA, "endpoint_suppressed", False)])
        walked = self.client.post(
            f"/api/console/escalations/{owed[0]['task_id']}/resolve",
            json={"reason": "knocked on the door and gave the guidance in "
                            "person"})
        self.assertEqual(walked.status_code, 200, walked.text)

        # ── ⑤ THE STANDING PROCESS, STOPPED. It beats until a SIGTERM,
        # finishes between organs and exits clean; then its mark stands
        # still and the operator's read shows the age growing.
        marks = {self._health()["last_beat_at"]}
        standing = self._process("-m", "packages.spine.worker",
                                 "--interval", "1")
        for _ in range(600):
            marks.add(self._health()["last_beat_at"])
            if len(marks) == 3:
                break
            time.sleep(0.1)
        standing.send_signal(signal.SIGTERM)
        out, err = standing.communicate(timeout=300)
        self.assertEqual(len(marks), 3, "the standing worker did not beat "
                                        "twice: " + out + err)
        self.assertEqual(standing.returncode, 0, out + err)
        self.assertIn("beat: stop requested — finishing the current organ",
                      err)
        stopped = self._health()
        time.sleep(1.5)
        later = self._health()
        self.assertEqual(later["last_beat_at"], stopped["last_beat_at"])
        self.assertGreater(later["last_beat_age_seconds"],
                           stopped["last_beat_age_seconds"])

        # ── ⑥ THE RELEASE PATH, as far as it walks in this process.
        spec = importlib.util.spec_from_file_location(
            "migrate", REPO / "infra" / "migrate.py")
        migrate = importlib.util.module_from_spec(spec)
        with mock.patch.dict(sys.modules, {spec.name: migrate}):
            spec.loader.exec_module(migrate)  # a dataclass reads its module
        with self.conn.cursor() as cur:
            cur.execute("SELECT version FROM spine.schema_migrations "
                        "ORDER BY version")
            ledger = [v for (v,) in cur.fetchall()]
        self.assertEqual(
            [m.version for m in migrate.capture(REPO / "db" / "migrations")],
            ledger)
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "gated release word"):
                migrate.main()
            os.environ["RUN_GATED_MIGRATE"] = "I-AM-THE-GATED-RELEASE-STEP"
            with self.assertRaisesRegex(ValueError,
                                        "SPINE_MIGRATE_DATABASE_URL"):
                migrate.main()

        # ── ⑦ THE AUTHORITY, THE RESTART, THE STRANGER.
        _, _, ca_path = self._authority()
        code, out, err = self._boot(
            SPINE_LOCAL_TSA_DIR=os.path.dirname(ca_path))
        self.assertEqual(code, 0, out + err)
        self.assertNotIn("anchoring unconfigured", out)
        self.assertIn("SPINE_TSA_CA unset — the pin is the local "
                      "authority's own", out)
        self.assertNotEqual(self._health()["last_beat_at"],
                            later["last_beat_at"])
        events = self._skeptic(card, ca_path)
        on_card = [e for e in events if e["card_id"] == card]
        rest = [e["literal"] for e in on_card]
        for literal in ("report.received", "understand.pipeline_completed",
                        "route.resolved", "notice.approved",
                        "notice.dispatched", "restore_reach.opened",
                        "restore_reach.resolved"):
            self.assertIn(literal, rest,
                          f"the verified chain does not carry {literal!r} "
                          f"AFTER the acts before it, ON THIS CARD")
            rest = rest[rest.index(literal) + 1:]
        literals = [e["literal"] for e in on_card]
        self.assertEqual((literals.count("understand.pipeline_completed"),
                          literals.count("notice.dispatched")), (1, 1))
        moves = sorted(e["payload"]["to"] for e in on_card
                       if e["literal"] == "delivery.state_changed")
        self.assertEqual(moves, ["failed", "gateway_accepted",
                                 "gateway_accepted", "sending", "sending",
                                 "sending"])
        self.assertIn(("restore_reach.resolved", "human", loop.SEAT),
                      {(e["literal"], e["actor_type"], e["actor_ref"])
                       for e in on_card})
        on_lifts = [(e["literal"], e["actor_type"], e["actor_ref"])
                    for e in events if e["card_id"] == lifts]
        ratified_at = on_lifts.index(("claim.ratified", "human", loop.SEAT))
        self.assertIn("route.resolved",
                      [lit for lit, _, _ in on_lifts[ratified_at + 1:]])

        # …and the stranger refuses the night rewritten: the walk made to
        # name another seat is RED in the CLI's own process.
        self._sign_in()
        capture_before = capture.before_response(self, loop.T1)
        captured_response = self.client.get(f"/api/console/cards/{card}/export")
        capture.response(self, "secondary", captured_response, ca_path, capture_before)
        bundle = captured_response.json()
        [walk] = [e for e in bundle["events"] if e["card_id"] == card
                  and e["literal"] == "restore_reach.resolved"]
        walk["actor_ref"] = loop.OTHER_SEAT
        d = tempfile.mkdtemp(prefix="libration-j4-rewritten-")
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "rewritten.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(bundle, f)
        capture.before_invocation(self, "rewrite", [sys.executable, tpv.VERIFIER, path, '--ca', ca_path])
        r = subprocess.run([sys.executable, tpv.VERIFIER, path,
                            "--ca", ca_path],
                           capture_output=True, text=True, timeout=600)
        capture.invocation(self, "rewrite", r)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertTrue(r.stdout.startswith(
            f"RED [canonical]: event seq {walk['seq']} "), r.stdout)


if __name__ == "__main__":
    unittest.main()
