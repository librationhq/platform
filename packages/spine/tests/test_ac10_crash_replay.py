"""AC-10 — a worker killed at each of the five kill points, on both governed
wires, and the recovery that must follow.

**THE FLOOR, IN THE LANE'S OWN WORDS** (`exchange/FLOOR-ENUMERATIONS.md`
§AC-10, copied there from the founder lane `:74`; the ratified row is
`exchange/MERGED_FLOORS_PROPOSAL.md:62`): the five kill points "before
durable claim, after claim/before call, provider call in flight, provider
accepted/before local record, and local record/before acknowledgement";
the required results "zero dropped intents; no duplicate inside an
idempotent boundary; duplicates beyond the non-idempotent provider boundary
are visible and linked; every `outcome_ambiguous` item reconciles or
escalates within the ratified 15-minute window". 1,000 = 5 kill points ×
2 channels × 100. **The twelve durable boundaries are SEALED — PENDING**
(the five are a subset of them by the ratified text): `BOUNDARIES` below is
the list this harness walks, the five as its default, and a boundary added
to it needs its own injection in `Plan` and its own test method.

**THE TWO GOVERNED CHANNELS, FROM THE CODE:** `notify/send.py:153`,
`_ACCEPT_STATE = {"sms": "gateway_accepted", "email": "dispatched"}` — the
two wires the send path drives through §5.7's fence (founder ruling 71 reads
AC-1's two Phase-1 channels as these two, `worker.py`'s seam notes). An
urgent notice fires both at once (`cascade.plan_channels`: urgent is
parallel), so every trial's notice carries an sms row and an email row per
person, and the kill targets one row of the trial's channel.

**THE INTENT, AND WHERE EACH KILL POINT SITS ON IT.** An intent is one
delivery row — one person, one channel, one notice — the grain the dropped
and the duplicated are counted in. Its boundaries in `send._drive_queued`:

  1. `before_claim` — the claim is the row's `queued → sending` move
     (`send.py:1018`; 0070: "bytes move only after queued→sending COMMITS,
     so a crash leaves evidence, never a guess"). The worker dies before
     that move (seeded: before its transaction opens, or inside it after
     the UPDATE and before COMMIT).
  2. `after_claim_before_call` — the move committed; the worker dies on
     entering the provider call (`send.py:1022`/`:1025`), before the
     provider holds anything.
  3. `call_in_flight` — the worker dies inside the call; seeded, the
     provider had or had not accepted the message when it did.
  4. `accepted_before_record` — the provider returned its ref; the worker
     dies before the `sending → <accept rung>` move (`send.py:1045`)
     commits (seeded: before its transaction or inside it before COMMIT).
  5. `record_before_ack` — the local record committed; the worker dies
     before acknowledging: it drives no further row and never reaches
     `_activate` (`send.py:761`), the dispatch act's own completion.

**HOW THE KILL IS INJECTED, AND WHY THIS SEAM.** Through the seams the code
already exposes, never a product flag: `send._move` and `send._seal` are
module globals the drive looks up at call time, and the provider is the
seam object the worker is handed. `Killed` is a `BaseException`, so no
`except Exception` in the product can swallow it — a death is not an error a
loop catches — and the killed worker's connection is closed at once, so a
transaction it had open never commits (the server aborts it, as it would for
a dead process). A thread, not a process, as `test_governed_handoff_races`'s
concurrency classes do: 1,000 process deaths at a cold interpreter each
would cost the floor's run several times over, and a child process adds no
durable state a closed connection does not already lose.

**RANDOMIZED CONCURRENCY, SEEDED.** Per trial: one to three people; the
killed `run_send` alone or racing the beat's other door into the drive
(`release_deferred`, looping while the run lives — the kill fires in
whichever worker reaches the target first); one to three concurrent
recoverers per recovery phase. Every draw comes from `random.Random(seed)`,
`seed = f"{SEED}:{boundary}:{channel}:{trial}"`, printed on its table row.

**THE RECOVERY, AND WHICH PARTS ARE NOT THE BEAT'S.** After the workers
are joined (so no provider call is in flight — `mark_ambiguous`'s
operational floor holds at threshold 0): (A) `mark_ambiguous` sweeps rows
stranded `sending` (crash schedule iii), and (B) `resume_send` finishes a
stranded `dispatching` notice (schedules i/ii), each on one to three
concurrent recoverers. **Both are operator acts today: `worker.py:196`,
"`resume_send` and `mark_ambiguous` are not run"** — the sweep's threshold
is "the operator's promise", a number nobody has ratified. Then (C) every
row still `outcome_ambiguous` has its clock moved back past the
reconciliation window (the window is GROUNDWORK §7d row 8, 15 min, ratified
D-048), and the beat's own dispatch organ, `worker._dispatch`, runs on one
to three concurrent recoverers. During recovery the provider's message-list
API is up or down, seeded — canon's X-13 case (ARCHITECTURE.md §5.6, B-14:
"if the evidence source is itself degraded, the bound STILL HOLDS FOR EVERY
RECIPIENT").

**WHAT EACH TRIAL ASSERTS:**
  * the kill fired, at the point named;
  * zero dropped intents — every row of the notice ends on its own
    channel's accept rung, none `queued`, `sending` or `outcome_ambiguous`,
    and the notice reaches `notice_active`;
  * no duplicate inside an idempotent boundary — the provider's log holds
    exactly one accepted send for every row, EXCEPT the one case where the
    provider had accepted the target before the worker died (kill points 3
    and 4) and its message list was down when the window elapsed: there the
    resend the duplicates-over-drops law forces is the second accepted send,
    and it must be VISIBLE (the row's `attempt_count` is 2 and a
    `delivery.resent_on_ambiguity` is sealed for the row) and LINKED (both
    provider sends carry the row's `delivery_id` as their client ref, the
    seal names the same `delivery_id`, and the row's receipt is the second
    send's).

**WHAT THIS HARNESS DOES NOT REACH, NAMED.** The notice-level rail sits
above every intent: a death after `claim_for_send` (`send.py:545`) leaves the
outbox item `claimed` forever (`worker.py:201`, "No dead-letter, no
reaper"), and a death after `proceed_to_wire` (`send.py:547`) and before the
dispatch transaction leaves it `executed` with the notice `approved` —
`resume_send` refuses an approved notice and 0097's unique index refuses a
second rail item for it. Those are boundaries above the per-channel intent,
not among the five as mapped here, and they are not walked; if the sealed
twelve name them, they join `BOUNDARIES` with their own injection.

`TRIALS` is the ratified 100 per point per channel. `SPINE_AC10_TRIALS`
lowers it for a smoke run only, and the run then says so on stdout; the
default is never lowered silently.
"""
import json
import os
import pathlib
import random
import sys
import threading
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "ac10-crash-graph/v1"
NOW = datetime(2026, 10, 11, 9, 0, tzinfo=timezone.utc)
SEED = 20261011
CHANNELS = ("sms", "email")
BOUNDARIES = ("before_claim", "after_claim_before_call", "call_in_flight",
              "accepted_before_record", "record_before_ack")
TRIALS = int(os.environ.get("SPINE_AC10_TRIALS", "100"))
#: GROUNDWORK §7d row 8 (ratified D-048): the provider reconciliation window.
WINDOW = timedelta(minutes=15)
ACCEPT = {"sms": "gateway_accepted", "email": "dispatched"}


class Killed(BaseException):
    """The worker's death at one boundary — never an error a loop catches."""


class Plan:
    """One trial's kill: where, which row, which variant; it fires once."""

    def __init__(self, boundary, notice, key, inside, accept_in_flight):
        self.boundary, self.notice, self.key = boundary, notice, key
        self.inside, self.accept_in_flight = inside, accept_in_flight
        self.target, self.fired, self.armed = None, None, True
        self.lock = threading.Lock()

    def resolve(self, conn):
        """The target row's id, read once the dispatch transaction minted it."""
        if self.target is None:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT delivery_id FROM spine.delivery_projections "
                    "WHERE tenant_id = %s AND notice_id = %s AND "
                    "recipient_ref = %s AND channel = %s",
                    (T1, self.notice, *self.key))
                self.target = str(cur.fetchone()[0])
        return self.target

    def fire(self, where):
        with self.lock:
            if not self.armed:
                return
            self.armed, self.fired = False, where
        raise Killed(where)


PLAN = None  # the armed plan, or None (disarmed: recovery is never killed)
_REAL_MOVE, _REAL_SEAL = send_mod._move, send_mod._seal


def _move_hook(conn, **kw):
    p = PLAN
    hit = (p is not None and p.armed
           and str(kw["delivery_id"]) == p.resolve(conn))
    if hit and not p.inside and (
            (p.boundary == "before_claim" and kw["to"] == "sending")
            or (p.boundary == "accepted_before_record"
                and kw["expect"] == "sending")):
        p.fire(f"{p.boundary}: before the move's transaction")
    out = _REAL_MOVE(conn, **kw)
    if hit and p.boundary == "record_before_ack" and kw["expect"] == "sending":
        p.fire("record_before_ack: the local record committed")
    return out


def _seal_hook(cur, tenant_id, card_id, literal, payload):
    p = PLAN
    if (p is not None and p.armed and p.inside
            and literal == "delivery.state_changed"
            and payload.get("delivery_id") == p.target and (
                (p.boundary == "before_claim" and payload["to"] == "sending")
                or (p.boundary == "accepted_before_record"
                    and payload["from"] == "sending"))):
        p.fire(f"{p.boundary}: inside the move's transaction, before COMMIT")
    return _REAL_SEAL(cur, tenant_id, card_id, literal, payload)


class Provider:
    """The fake provider for one channel. Its log is the provider's own
    record and outlives every worker, as a real provider's does; `lookup` is
    its message-list API, the evidence a reconcile reads (§5.6: "reconciled
    post-recovery via provider message-list APIs"), down when `degraded`."""

    wire = "fake"

    def __init__(self, channel):
        self.channel, self.degraded = channel, False
        self.log, self.lock = [], threading.Lock()

    def _accept(self, client_ref):
        ref = f"{'SM' if self.channel == 'sms' else 'SES'}-{uuid.uuid4().hex}"
        with self.lock:
            self.log.append((client_ref, ref))
        return ref

    def send(self, *, endpoint, body, client_ref, subject=None):
        p = PLAN
        if p is not None and p.armed and client_ref == p.target:
            if p.boundary == "after_claim_before_call":
                p.fire("after_claim_before_call: entering the call")
            if p.boundary == "call_in_flight":
                if p.accept_in_flight:
                    self._accept(client_ref)
                p.fire("call_in_flight: the provider "
                       + ("had accepted" if p.accept_in_flight
                          else "had not accepted"))
        return self._accept(client_ref)

    def lookup(self, *, client_ref):
        if self.degraded:
            raise ConnectionError("the provider's message-list API is down")
        with self.lock:
            refs = [r for c, r in self.log if c == client_ref]
        return refs[0] if refs else None

    def refs(self, client_ref):
        with self.lock:
            return [r for c, r in self.log if c == client_ref]


def _connect():
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
    return conn


class CrashReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = _connect()
        cls.addClassCleanup(cls.conn.close)
        cls.recoverers = [_connect() for _ in range(3)]
        for c in cls.recoverers:
            cls.addClassCleanup(c.close)
        for name, hook in (("_move", _move_hook), ("_seal", _seal_hook)):
            patcher = mock.patch.object(send_mod, name, hook)
            patcher.start()
            cls.addClassCleanup(patcher.stop)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (AC-10)',"
                "'2026-10-11','the crash-replay campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"ac10"}'))
        cls.table = []
        if TRIALS < 100:
            print(f"\nAC-10 SMOKE RUN: {TRIALS} trials per point per channel "
                  "— below the ratified 100 (SPINE_AC10_TRIALS)", flush=True)

    @classmethod
    def tearDownClass(cls):
        print(f"\nAC-10 crash-replay table — SEED {SEED}, {TRIALS} trials "
              f"per point per channel, {len(cls.table)} rows", flush=True)
        print("point | channel | trial | seed | people/workers/recoverers "
              "| variant | outcome", flush=True)
        for row in cls.table:
            print(" | ".join(str(v) for v in row), flush=True)

    # ── one trial ────────────────────────────────────────────────────
    def _notice(self, uid, people):
        space = f"space-ac10-{uid}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, self.ontology, space, f"Crash Hall {uid}"))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                ref = f"ac10-{uid}-{i:02d}"
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                for channel, endpoint in (
                        ("sms", f"+155501{i:02d}"),
                        ("email", f"ac10-{uid}-{i:02d}@example.edu")):
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',"
                        "%s,%s)",
                        (T1, ref, channel, endpoint,
                         NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW, urgency="urgent")
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Crash Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        return card, drafted["notice_id"], outbox

    def _concurrently(self, n, fn):
        """`fn(conn)` on n recoverers at once, released together; joined
        under a bound, and a thread alive at the bound is a failure."""
        start, errors = threading.Barrier(n), []

        def run(conn):
            try:
                start.wait(30)
                fn(conn)
            except BaseException as exc:  # carried to the witness
                errors.append(exc)
        threads = [threading.Thread(target=run, args=(c,))
                   for c in self.recoverers[:n]]
        for t in threads:
            t.start()
        for t in threads:
            t.join(120)
        self.assertFalse(any(t.is_alive() for t in threads),
                         "bound reached: a recoverer did not finish")
        if errors:
            raise errors[0]

    def _trial(self, boundary, channel, n):
        global PLAN
        seed = f"{SEED}:{boundary}:{channel}:{n}"
        rng = random.Random(seed)
        people, workers, recoverers = (rng.randint(1, 3), rng.randint(1, 2),
                                       rng.randint(1, 3))
        inside, accept_in_flight, degraded = (rng.random() < 0.5,
                                              rng.random() < 0.5,
                                              rng.random() < 0.5)
        target_person = rng.randrange(people)
        uid = uuid.uuid4().hex[:10]
        card, notice, outbox = self._notice(uid, people)
        sms, email = Provider("sms"), Provider("email")
        seams = {"adapter": sms, "email_adapter": email}
        plan = Plan(boundary, notice, (f"ac10-{uid}-{target_person:02d}",
                                       channel), inside, accept_in_flight)
        variant = {"before_claim": "inside" if inside else "before",
                   "accepted_before_record":
                       "inside" if inside else "before",
                   "call_in_flight":
                       "accepted" if accept_in_flight else "not accepted",
                   }.get(boundary, "-") + (" · list down" if degraded
                                           else " · list up")

        # ── the workers: the killed run_send, alone or racing the beat's
        # release_deferred; each dies with its connection.
        PLAN, done, outcome = plan, threading.Event(), {}

        def run_send_worker():
            conn = _connect()
            try:
                send_mod.run_send(conn, tenant_id=T1, outbox_id=outbox,
                                  claimant=f"ac10-run-{uid}", **seams)
                outcome["run_send"] = "finished"
            except Killed:
                outcome["run_send"] = "killed"
            except EpochStale:
                outcome["run_send"] = "lost a row to the racer"
            except Exception as exc:  # noqa: BLE001 — carried to the verdict
                outcome["run_send"] = f"ERROR {type(exc).__name__}: {exc}"
            finally:
                conn.close()
                done.set()

        def release_worker():
            conn = _connect()
            try:
                while True:
                    last = done.is_set()
                    send_mod.release_deferred(conn, tenant_id=T1, **seams)
                    if last:
                        break
                outcome["release"] = "finished"
            except Killed:
                outcome["release"] = "killed"
            except Exception as exc:  # noqa: BLE001 — carried to the verdict
                outcome["release"] = f"ERROR {type(exc).__name__}: {exc}"
            finally:
                conn.close()

        threads = [threading.Thread(target=run_send_worker)]
        if workers == 2:
            threads.append(threading.Thread(target=release_worker))
        for t in threads:
            t.start()
        for t in threads:
            t.join(120)
        PLAN = None
        self.assertFalse(any(t.is_alive() for t in threads),
                         f"{seed}: bound reached: a worker did not finish")
        errors = [f"{seed}: {who} {got}" for who, got in outcome.items()
                  if got.startswith("ERROR")]
        if plan.fired is None or errors:
            self.table.append((boundary, channel, n, seed,
                               f"{people}/{workers}/{recoverers}", variant,
                               "FAILED: the kill never fired"
                               if plan.fired is None else "FAILED"))
            return errors or [f"{seed}: the kill never fired ({outcome})"]

        # ── the recovery. The workers are joined: no call is in flight.
        sms.degraded = email.degraded = degraded
        send_mod.mark_ambiguous(self.conn, tenant_id=T1,
                                older_than_seconds=0)

        def resume(conn):
            try:
                send_mod.resume_send(conn, tenant_id=T1, notice_id=notice,
                                     **seams)
            except EpochStale:
                pass  # lost a row to another recoverer, which drives it
            except ValueError as exc:
                if "resume_send is for a stranded 'dispatching'" not in str(
                        exc):
                    raise
        self._concurrently(recoverers, resume)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.delivery_projections SET updated_at = "
                "updated_at - %s WHERE tenant_id = %s AND notice_id = %s "
                "AND state = 'outcome_ambiguous'",
                (WINDOW + timedelta(minutes=1), T1, notice))
        self._concurrently(recoverers, lambda conn: worker._dispatch(
            conn, tenant_id=T1, claimant=f"ac10-beat-{uid}", **seams))

        # ── the verdict
        failures = []
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT delivery_id, channel, state, receipt_ref, "
                "attempt_count FROM spine.delivery_projections WHERE "
                "tenant_id = %s AND notice_id = %s", (T1, notice))
            rows = cur.fetchall()
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (T1, notice))
            notice_state = cur.fetchone()[0]
            cur.execute(
                "SELECT payload->>'delivery_id' FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = "
                "'delivery.resent_on_ambiguity'", (T1, card))
            resent = [r for (r,) in cur.fetchall()]
        if len(rows) != 2 * people:
            failures.append(f"{seed}: {len(rows)} rows for {people} people")
        if notice_state != "notice_active":
            failures.append(f"{seed}: notice left {notice_state!r}")
        beyond = (boundary == "accepted_before_record"
                  or (boundary == "call_in_flight" and accept_in_flight))
        label = None
        for delivery_id, ch, state, receipt, attempts in rows:
            delivery_id, clean = str(delivery_id), len(failures)
            refs = (sms if ch == "sms" else email).refs(delivery_id)
            if state != ACCEPT[ch]:
                failures.append(f"{seed}: {ch} row {delivery_id} DROPPED at "
                                f"{state!r} ({plan.fired})")
            if delivery_id == plan.target and beyond and degraded:
                if len(refs) != 2:
                    failures.append(
                        f"{seed}: {len(refs)} provider sends for the target "
                        "where the provider had it and its list was down "
                        "— the resend the law forces is missing")
                elif (attempts, resent.count(delivery_id),
                      receipt) != (2, 1, refs[1]):
                    failures.append(
                        f"{seed}: the duplicate is not VISIBLE and LINKED: "
                        f"attempts {attempts}, resent seals "
                        f"{resent.count(delivery_id)}, receipt is the "
                        f"second send's: {receipt == refs[1]}")
                if len(failures) == clean:
                    label = "resent · duplicate visible and linked"
            elif len(refs) != 1 or receipt != refs[0]:
                failures.append(
                    f"{seed}: {ch} row {delivery_id} has {len(refs)} "
                    f"provider sends (receipt {receipt!r}) inside the "
                    "idempotent boundary")
            elif delivery_id == plan.target and len(failures) == clean:
                label = ("resent once (the provider never had it)"
                         if delivery_id in resent else
                         "reconciled from the provider's list"
                         if attempts == 1 and boundary in (
                             "call_in_flight", "accepted_before_record")
                         else "driven once")
        self.table.append((boundary, channel, n, seed,
                           f"{people}/{workers}/{recoverers}", variant,
                           label or "FAILED"))
        return failures

    def _boundary(self, boundary):
        self.assertIn(boundary, BOUNDARIES)
        failures, runs = [], 0
        for channel in CHANNELS:
            for n in range(TRIALS):
                failures += self._trial(boundary, channel, n)
                runs += 1
        self.assertEqual(runs, len(CHANNELS) * TRIALS)
        self.assertEqual(
            failures, [],
            f"{len(failures)} failures over {runs} trials at {boundary}; "
            f"the first: {failures[:5]}")

    # ── the five kill points (BOUNDARIES' default) ───────────────────
    def test_K1_killed_BEFORE_the_durable_claim(self):
        self._boundary(BOUNDARIES[0])

    def test_K2_killed_AFTER_the_claim_BEFORE_the_call(self):
        self._boundary(BOUNDARIES[1])

    def test_K3_killed_with_the_provider_call_IN_FLIGHT(self):
        self._boundary(BOUNDARIES[2])

    def test_K4_killed_after_the_provider_ACCEPTED_before_the_local_record(
            self):
        self._boundary(BOUNDARIES[3])

    def test_K5_killed_after_the_local_record_before_the_ACKNOWLEDGEMENT(
            self):
        self._boundary(BOUNDARIES[4])


if __name__ == "__main__":
    unittest.main()
