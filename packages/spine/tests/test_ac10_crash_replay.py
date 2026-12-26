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
to it needs its own injection in `Plan` and its own test method per channel
(`TheFloorIsWalkedWhole` is red until it has them).

**THE TWO GOVERNED CHANNELS, FROM THE CODE:** `notify/send.py`'s
`_ACCEPT_STATE = {"sms": "dispatched", "email": "dispatched"}` (since #512,
founder ruling 161: a provider's accept is `dispatched`) — the
two wires the send path drives through §5.7's fence (founder ruling 71 reads
AC-1's two Phase-1 channels as these two, `worker.py`'s seam notes). An
urgent notice fires both at once (`cascade.plan_channels`: urgent is
parallel), so every trial's notice carries an sms row and an email row per
person, and the kill targets one row of the trial's channel.

**THE INTENT, AND WHERE EACH KILL POINT SITS ON IT.** An intent is one
delivery row — one person, one channel, one notice — the grain the dropped
and the duplicated are counted in. Its boundaries in `send._drive_queued`:

  1. `before_claim` — the claim is the row's `queued → sending` move
     (`_drive_queued`'s `_move(... expect="queued", to="sending")`; 0070:
     "bytes move only after queued→sending COMMITS,
     so a crash leaves evidence, never a guess"). The worker dies before
     that move (seeded: before its transaction opens, or inside it after
     the UPDATE and before COMMIT).
  2. `after_claim_before_call` — the move committed; the worker dies on
     entering the provider call (`_drive_queued`'s `seam.send`), before the
     provider holds anything.
  3. `call_in_flight` — the worker dies inside the call; seeded, the
     provider had or had not accepted the message when it did.
  4. `accepted_before_record` — the provider returned its ref; the worker
     dies before the `sending → <accept rung>` move (`_drive_queued`'s
     `_move(... to=_ACCEPT_STATE[channel])`)
     commits (seeded: before its transaction or inside it before COMMIT).
  5. `record_before_ack` — the local record committed; the worker dies
     before acknowledging: it drives no further row and never reaches
     `_activate` (`run_send`'s last act), the dispatch act's own
     completion.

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

**THE RECOVERY IS THE BEAT'S ALONE (round 2, item 3; door 5074's A1).**
After the workers are joined, every row of the trial's notice has its clock
moved back past PS-5's PROVISIONAL 60 s (`send.SEND_UNKNOWN_SECONDS`) and
the beat's own dispatch organ, `worker._dispatch`, runs on one to three
concurrent recoverers: it resumes a `dispatching` notice none of whose rows
has moved for that long (crash schedules i/ii), sweeps a row stranded
`sending` that long to `outcome_ambiguous` (schedule iii), reconciles, and
releases. Then every row still `outcome_ambiguous` has its clock moved back
past the reconciliation window (GROUNDWORK §7d row 8, 15 min, ratified
D-048) and the organ runs again. No operator act is in the recovery. During
it the provider's message-list API is up or down, seeded — canon's X-13 case
(ARCHITECTURE.md §5.6, B-14: "if the evidence source is itself degraded,
the bound STILL HOLDS FOR EVERY RECIPIENT"). Time is moved on the rows,
never slept; the beat's own cadence (one beat late, at most 30 s, PS-1) is
not measured here.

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
above every intent: a death after `run_send`'s `claim_for_send` leaves the
outbox item `claimed` forever (`worker.py`'s "No dead-letter, no reaper"),
and a death after `run_send`'s `proceed_to_wire` and before the
dispatch transaction leaves it `executed` with the notice `approved` —
`resume_send` refuses an approved notice and 0097's unique index refuses a
second rail item for it. Those are boundaries above the per-channel intent,
not among the five as mapped here, and they are not walked; if the sealed
twelve name them, they join `BOUNDARIES` with their own injection.

`TRIALS` is the ratified 100 per point per channel. `SPINE_AC10_TRIALS`
lowers it for a smoke run only, and the run then says so on stdout; the
default is never lowered silently.
"""
import contextlib
import io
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
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.errors import CheckViolation, RaiseException  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import expire_due_notices  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

T1 = db_util.TENANT
RELEASE = "ac10-crash-graph/v1"
NOW = datetime(2026, 10, 11, 9, 0, tzinfo=timezone.utc)
SEED = 20261011
CHANNELS = ("sms", "email")
BOUNDARIES = ("before_claim", "after_claim_before_call", "call_in_flight",
              "accepted_before_record", "record_before_ack")
#: The floor's pieces, in the order the trials are counted.
PIECES = tuple((b, c) for b in BOUNDARIES for c in CHANNELS)
TRIALS = int(os.environ.get("SPINE_AC10_TRIALS", "100"))
if TRIALS < 1:
    # door 5075's A7: zero trials made all five kill points pass with
    # nothing walked, and the only sign was a stdout line. A smoke run may
    # lower the count; it may never empty it.
    raise ValueError(f"SPINE_AC10_TRIALS={TRIALS}: the harness walks at "
                     "least one trial per point per channel")
#: GROUNDWORK §7d row 8 (ratified D-048): the provider reconciliation window.
WINDOW = timedelta(minutes=15)
#: PS-5's "60 s to call a send unknown" (PROVISIONAL; PS-104): how long the
#: harness moves a killed trial's clock before the beat's first recovery
#: pass — read from the product's own setting, never repeated (round 3;
#: door 5074's round-2 A6).
UNKNOWN = timedelta(seconds=send_mod.SEND_UNKNOWN_SECONDS)
ACCEPT = {"sms": "dispatched", "email": "dispatched"}


class Killed(BaseException):
    """The worker's death at one boundary — never an error a loop catches."""


class Plan:
    """One trial's kill: where, which row, which variant; it fires once."""

    def __init__(self, boundary, notice, key, inside, accept_in_flight,
                 tenant=T1):
        self.boundary, self.notice, self.key = boundary, notice, key
        self.inside, self.accept_in_flight = inside, accept_in_flight
        self.tenant = tenant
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
                    (self.tenant, self.notice, *self.key))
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


def _uid():
    """A fixture id with no digits: a run of hex digits is phone-shaped, and
    0111's guard refuses a graph node id that could reach a person."""
    return uuid.uuid4().hex[:10].translate(str.maketrans("0123456789",
                                                         "ghijklmnop"))


def _connect(tenant=T1):
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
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
        cls._graph(cls.conn, cls)
        cls._batch_tenants = {}
        cls._trial_counter = 0
        cls.table = []
        if TRIALS < 100:
            print(f"\nAC-10 SMOKE RUN: {TRIALS} trials per point per channel "
                  "— below the ratified 100 (SPINE_AC10_TRIALS)", flush=True)

    @staticmethod
    def _graph(conn, owner):
        """The campus's graph release; `owner.ontology` is set on the class."""
        with conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            owner.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (AC-10)',"
                "'2026-10-11','the crash-replay campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, owner.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"ac10"}'))

    @classmethod
    def tearDownClass(cls):
        print(f"\nAC-10 crash-replay table — SEED {SEED}, {TRIALS} trials "
              f"per point per channel, {len(cls.table)} rows", flush=True)
        print("point | channel | trial | seed | people/workers/recoverers "
              "| variant | outcome", flush=True)
        for row in cls.table:
            print(" | ".join(str(v) for v in row), flush=True)

    # ── one trial ────────────────────────────────────────────────────
    def _trial_tenant(self):
        """Isolate every 40 crash-replay trials (at most 120 distinct people,
        below E9.2's ratified 150 cap) onto a fresh synthetic campus so the
        1,000-trial harness does not collide across independent trials under
        Gate 6's rolling-window aggregate cap (#655) while keeping every kill
        point, concurrency race, recovery pass, and assertion unchanged."""
        batch = type(self)._trial_counter // 40
        type(self)._trial_counter += 1
        if batch == 0:
            return T1
        tid = type(self)._batch_tenants.get(batch)
        if tid is None:
            tid = str(uuid.uuid5(
                uuid.NAMESPACE_DNS, f"ac10-batch-{batch:03d}.example.edu"))
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic, timezone) VALUES "
                    "(%s, %s, %s, true, 'America/New_York') "
                    "ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, f"ac10-batch-{batch:03d}",
                     f"AC10 Crash Campus {batch:03d}"))
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (tid,))
                seed_approver_cur(cur, tid, "dean-rivera")
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                    "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                    "ON CONFLICT DO NOTHING",
                    (tid, RELEASE, self.ontology,
                     '{"source":"synthetic fixture","ingestion_run":"ac10"}'))
            type(self)._batch_tenants[batch] = tid
        return tid

    def _notice(self, uid, people, tenant=T1):
        space = f"space-ac10-{uid}"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (tenant, RELEASE, self.ontology, space, f"Crash Hall {uid}"))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (tenant,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                ref = f"ac10-{uid}-{i:02d}"
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (tenant, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                for channel, endpoint in (
                        ("sms", "+1201" + f"55501{i:02d}"),
                        ("email", f"ac10-{uid}-{i:02d}@example.edu")):
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',"
                        "%s,%s)",
                        (tenant, ref, channel, endpoint,
                         NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=tenant, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW, urgency="urgent")
        record_approval(self.conn, tenant_id=tenant,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Crash Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (tenant, json.dumps({"notice_id": drafted["notice_id"]})))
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
        uid = _uid()
        tenant = self._trial_tenant()
        card, notice, outbox = self._notice(uid, people, tenant=tenant)
        sms, email = Provider("sms"), Provider("email")
        seams = {"adapter": sms, "email_adapter": email}
        plan = Plan(boundary, notice, (f"ac10-{uid}-{target_person:02d}",
                                       channel), inside, accept_in_flight,
                    tenant=tenant)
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
            conn = _connect(tenant)
            try:
                send_mod.run_send(conn, tenant_id=tenant, outbox_id=outbox,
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
            conn = _connect(tenant)
            try:
                while True:
                    last = done.is_set()
                    send_mod.release_deferred(conn, tenant_id=tenant, **seams)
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
        # WHICH WORKER DIED (door 5074's A9): with two workers the kill fires
        # in whichever reaches the target first, and only a `run_send` death
        # leaves `_activate` unreached — so the row says which it was.
        died = [who for who, got in outcome.items() if got == "killed"]
        variant += " · killed in " + (died[0] if died else "neither")
        if plan.fired is None or errors:
            self.table.append((boundary, channel, n, seed,
                               f"{people}/{workers}/{recoverers}", variant,
                               "FAILED: the kill never fired"
                               if plan.fired is None else "FAILED"))
            return errors or [f"{seed}: the kill never fired ({outcome})"]

        # ── the recovery: THE BEAT ALONE (round 2, item 3; door 5074's A1).
        # No operator act: the beat's dispatch organ sweeps a row stranded
        # `sending` past PS-5's 60 s, resumes a `dispatching` notice nothing
        # has touched for as long, reconciles or resends, and releases.
        # Time is moved on the rows, never slept: first past the 60 s
        # threshold, then past the 15-minute window.
        sms.degraded = email.degraded = degraded

        for c in self.recoverers[:recoverers]:
            c.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))

        def beat(conn):
            return worker._dispatch(conn, tenant_id=tenant,
                                    claimant=f"ac10-beat-{uid}", **seams)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.delivery_projections SET updated_at = "
                "updated_at - %s WHERE tenant_id = %s AND notice_id = %s",
                (UNKNOWN + timedelta(seconds=1), tenant, notice))
        self._concurrently(recoverers, beat)
        # the window passes for EVERY row of the notice, not only the
        # ambiguous ones (the full 1,000 found the difference: three
        # concurrent recoverers can each lose a row to another's drive and
        # stop before `_activate`, and a notice whose rows were all touched
        # by that beat is not quiet for the next one unless its clock moved
        # too — in production the beat after the 60 s resumes it).
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.delivery_projections SET updated_at = "
                "updated_at - %s WHERE tenant_id = %s AND notice_id = %s",
                (WINDOW + timedelta(minutes=1), tenant, notice))
        self._concurrently(recoverers, beat)

        # ── the verdict
        failures = []
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT delivery_id, channel, state, receipt_ref, "
                "attempt_count FROM spine.delivery_projections WHERE "
                "tenant_id = %s AND notice_id = %s", (tenant, notice))
            rows = cur.fetchall()
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s", (tenant, notice))
            notice_state = cur.fetchone()[0]
            cur.execute(
                "SELECT payload->>'delivery_id' FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = "
                "'delivery.resent_on_ambiguity'", (tenant, card))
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
        # a trial with ANY failure reads FAILED on its row, whatever its
        # target row's own label (a notice left `dispatching` is a failure
        # of the trial, not of one row).
        self.table.append((boundary, channel, n, seed,
                           f"{people}/{workers}/{recoverers}", variant,
                           label if label and not failures else
                           "FAILED" + (f" ({label})" if label else "")))
        return failures

    def _boundary(self, boundary, channel):
        """One piece of the floor: one kill point on one channel. Each piece
        may run in a process of its own (`road/suite.py` deals them so), and
        its trials keep their campuses: the count of trials starts where the
        pieces before it, in `PIECES` order, would have left it."""
        self.assertIn((boundary, channel), PIECES)
        type(self)._trial_counter = PIECES.index((boundary, channel)) * TRIALS
        failures, runs = [], 0
        for n in range(TRIALS):
            try:
                failures += self._trial(boundary, channel, n)
            except unittest.SkipTest as skip:
                self.fail(f"trial {n} was skipped, not walked: {skip}")
            runs += 1
        self.assertEqual(runs, TRIALS)
        self.assertGreaterEqual(runs, 1,
                                "no trial was walked at this kill point")
        self.assertEqual(
            failures, [],
            f"{len(failures)} failures over {runs} trials at {boundary} on "
            f"{channel}; the first: {failures[:5]}")

    # ── the kill points (BOUNDARIES' default), one method per channel ─
    # acceptance-floor: AC-10 functional
    def test_K1_killed_BEFORE_the_durable_claim_sms(self):
        self._boundary(BOUNDARIES[0], "sms")

    # acceptance-floor: AC-10 functional
    def test_K1_killed_BEFORE_the_durable_claim_email(self):
        self._boundary(BOUNDARIES[0], "email")

    # acceptance-floor: AC-10 functional
    def test_K2_killed_AFTER_the_claim_BEFORE_the_call_sms(self):
        self._boundary(BOUNDARIES[1], "sms")

    # acceptance-floor: AC-10 functional
    def test_K2_killed_AFTER_the_claim_BEFORE_the_call_email(self):
        self._boundary(BOUNDARIES[1], "email")

    # acceptance-floor: AC-10 functional
    def test_K3_killed_with_the_provider_call_IN_FLIGHT_sms(self):
        self._boundary(BOUNDARIES[2], "sms")

    # acceptance-floor: AC-10 functional
    def test_K3_killed_with_the_provider_call_IN_FLIGHT_email(self):
        self._boundary(BOUNDARIES[2], "email")

    # acceptance-floor: AC-10 functional
    def test_K4_killed_after_the_provider_ACCEPTED_before_the_local_record_sms(
            self):
        self._boundary(BOUNDARIES[3], "sms")

    # acceptance-floor: AC-10 functional
    def test_K4_killed_after_the_provider_ACCEPTED_before_the_local_record_email(
            self):
        self._boundary(BOUNDARIES[3], "email")

    # acceptance-floor: AC-10 functional
    def test_K5_killed_after_the_local_record_before_the_ACKNOWLEDGEMENT_sms(
            self):
        self._boundary(BOUNDARIES[4], "sms")

    # acceptance-floor: AC-10 functional
    def test_K5_killed_after_the_local_record_before_the_ACKNOWLEDGEMENT_email(
            self):
        self._boundary(BOUNDARIES[4], "email")


class TheFloorIsWalkedWhole(unittest.TestCase):
    """The kill methods together walk every kill point on every channel, each
    trial once: a method deleted, doubled, skipped or pointed at another piece
    would otherwise drop trials in silence. unittest runs the class here as it
    does in the suite, its set-up included, so what skips a kill method there
    skips it here; only the trial and the database are stand-ins."""

    def _walk(self, failures=()):
        """-> (the result, {method: its trials}) of the whole class, where
        each trial gives these failures."""
        walked, result = {}, unittest.TestResult()

        class Recorded(CrashReplay):
            def _trial(self, boundary, channel, n):
                walked.setdefault(self._testMethodName, []).append(
                    (type(self)._trial_counter + n, boundary, channel, n))
                return list(failures)

        with mock.patch.multiple(db_util, start_db=mock.DEFAULT,
                                 stop_db=mock.DEFAULT), \
                mock.patch.object(sys.modules[__name__], "_connect"), \
                contextlib.redirect_stdout(io.StringIO()):
            unittest.TestLoader().loadTestsFromTestCase(Recorded).run(result)
        return result, walked

    def test_the_kill_methods_are_exactly_BOUNDARIES_x_CHANNELS(self):
        result, by_method = self._walk()
        self.assertEqual((result.skipped, result.expectedFailures), ([], []),
                         "a kill method that is skipped or may fail")
        self.assertEqual((result.errors, result.failures,
                          result.unexpectedSuccesses), ([], [], []))
        walked = []
        for name in unittest.TestLoader().getTestCaseNames(CrashReplay):
            rows = by_method.get(name, [])
            self.assertEqual(len({row[1:3] for row in rows}), 1,
                             f"{name} is not one kill point on one channel")
            walked += rows
        pieces = [(b, c) for b in BOUNDARIES for c in CHANNELS]
        self.assertEqual(len(set(pieces)), len(pieces))
        self.assertEqual(
            sorted(walked),
            [(i, b, c, n) for i, (b, c, n) in enumerate(
                (b, c, n) for b, c in pieces for n in range(TRIALS))],
            "the pieces are not BOUNDARIES x CHANNELS x TRIALS, each once")

    def test_a_failed_trial_turns_its_kill_method_red(self):
        result, by_method = self._walk(failures=["fictional"])
        self.assertEqual(
            sorted(case._testMethodName for case, _ in result.failures),
            sorted(by_method))
        self.assertEqual(len(by_method), len(PIECES))

    def test_one_failed_or_skipped_trial_is_enough(self):
        def fails(case, boundary, channel, n):
            return ["fictional"] if n == TRIALS - 1 else []

        def skips(case, boundary, channel, n):
            return case.skipTest("fictional") if n == TRIALS - 1 else []

        for trial in (fails, skips):
            with self.subTest(trial.__name__), \
                    mock.patch.object(CrashReplay, "_trial", trial), \
                    mock.patch.multiple(db_util, start_db=mock.DEFAULT,
                                        stop_db=mock.DEFAULT), \
                    mock.patch.object(sys.modules[__name__], "_connect"), \
                    contextlib.redirect_stdout(io.StringIO()):
                result = unittest.TestResult()
                unittest.TestLoader().loadTestsFromTestCase(
                    CrashReplay).run(result)
                self.assertEqual((len(result.failures), result.errors,
                                  result.skipped), (len(PIECES), [], []))

    def test_the_floor_is_five_kill_points_two_channels_100_trials(self):
        self.assertEqual((len(BOUNDARIES), len(set(BOUNDARIES))), (5, 5))
        self.assertEqual(CHANNELS, ("sms", "email"))
        # a smoke run by hand may ask for fewer trials; a run on GitHub may not
        if ("SPINE_AC10_TRIALS" not in os.environ
                or os.environ.get("GITHUB_ACTIONS")):
            self.assertGreaterEqual(TRIALS, 100)

    def test_a_kill_method_that_is_skipped_does_not_count_as_walked(self):
        one = "test_K1_killed_BEFORE_the_durable_claim_email"
        two = ("test_K5_killed_after_the_local_record_before_the_"
               "ACKNOWLEDGEMENT_sms")
        marked = "test_K1_killed_BEFORE_the_durable_claim_sms"

        def skip(case):
            case.skipTest("fictional")

        def raises(cls):
            raise unittest.SkipTest("fictional")

        def red():
            result = unittest.TestResult()
            type(self)("test_the_kill_methods_are_exactly_BOUNDARIES_"
                       "x_CHANNELS").run(result)
            self.assertEqual((result.testsRun, result.skipped), (1, []))
            return bool(result.failures or result.errors)

        self.assertFalse(red())  # undamaged
        kept = {name: getattr(CrashReplay, name) for name in (one, two, marked)}
        for label, damage in (
                ("@skip", {one: unittest.skip("fictional")(kept[one])}),
                ("@skip on K5", {two: unittest.skip("fictional")(kept[two])}),
                ("skipTest", {one: skip}), ("skipTest on K5", {two: skip}),
                ("a skip and a method that walks nothing",
                 {one: skip, two: lambda case: None}),
                ("a skip on the first piece", {marked: skip}),
                ("a skipped class", {"__unittest_skip__": True}),
                ("setUpClass", {"setUpClass": classmethod(raises)}),
                ("setUp", {"setUp": skip})):
            with self.subTest(label), mock.patch.multiple(
                    CrashReplay, create=True, **damage):
                self.assertTrue(red())


class Lost(Provider):
    """A provider whose transport dies after the bytes leave: `send` raises
    `SendAmbiguous`, having accepted the message (`took`) or not. Its message
    list shows an accepted send only once `receipt_arrived` — the late
    receipt — or never, if it never took it."""

    def __init__(self, channel, *, took):
        super().__init__(channel)
        self.took, self.receipt_arrived, self.losing = took, False, True

    def send(self, *, endpoint, body, client_ref, subject=None):
        if not self.losing:
            return super().send(endpoint=endpoint, body=body,
                                client_ref=client_ref)
        if self.took:
            self._accept(client_ref)
        raise SendAmbiguous("the transport died after the bytes left")

    def lookup(self, *, client_ref):
        return super().lookup(client_ref=client_ref) if (
            self.receipt_arrived or not self.took) else None


class AmbiguityReconciles(unittest.TestCase):
    """The reconcile-or-resend leg: §5.6/B-14 (ARCHITECTURE.md) — "an
    `outcome_ambiguous` projection waits one reconciliation window (Registry
    seed: 15 min) for the provider message-list API before the
    duplicates-over-drops law forces a resend … sealed as
    `delivery.resent_on_ambiguity`; bounded retries then an operator task".

    Failure modes, enumerated before the code: (1) a late receipt never
    reaches the row, so a message the person has reads UNKNOWN forever;
    (2) a reconcile lands on the wrong channel's rung (email's ESP accept
    dressed as the recipient MX's answer); (3) the window does not bind —
    a resend before 15 minutes (a duplicate the law did not force), or none
    after (a drop); (4) the resend goes around the drive's laws, or its
    record is invisible (no seal, no second attempt); (5) the resend is
    unbounded — a row ambiguous every time is texted every window, forever;
    (6) the beat never runs any of it."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.conn = _connect()
        cls.addClassCleanup(cls.conn.close)
        CrashReplay._graph(cls.conn, cls)

    _notice = CrashReplay._notice

    def setUp(self):
        # Every witness here leaves ambiguous rows behind, and a reconcile
        # reads the whole campus. Ending the earlier notices (their own
        # clocks, Q-35) makes that residue count `ended` and nothing else,
        # so each witness's resent/raced/exhausted counts are its own.
        expire_due_notices(self.conn, tenant_id=T1,
                           now=datetime.now(timezone.utc) + timedelta(days=8))

    def _rows(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT channel, delivery_id, state, receipt_ref, "
                "attempt_count, updated_at FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            return {r[0]: r[1:] for r in cur.fetchall()}

    def _staged(self, card, literal):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = %s ORDER BY created_at",
                (T1, card, literal))
            return [p for (p,) in cur.fetchall()]

    def _ambiguous(self, *, took):
        card, notice, outbox = self._notice(_uid(), 1)
        sms, email = Lost("sms", took=took), Lost("email", took=took)
        out = send_mod.run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                                claimant="ac10-amb", adapter=sms,
                                email_adapter=email)
        self.assertEqual(out["ambiguous"], 2, out)
        return card, notice, sms, email

    def _stalled_reconciler(self, *, took):
        """Reconciler B on its own connection: its SELECT reads the rows, then
        its first `lookup` stalls until the test releases it (door 5074's B1
        shape). Returns (thread, entered, go, out)."""
        entered, go, out = threading.Event(), threading.Event(), {}

        class Stalls(Lost):
            def lookup(self, *, client_ref):
                if not entered.is_set():
                    entered.set()
                    go.wait(60)
                return None
        sms, email = Stalls("sms", took=took), Stalls("email", took=took)
        conn = _connect()
        self.addCleanup(conn.close)

        def run():
            try:
                out["b"] = send_mod.reconcile_ambiguous(
                    conn, tenant_id=T1, adapter=sms, email_adapter=email)
            except BaseException as exc:  # carried to the witness
                out["b"] = exc
        thread = threading.Thread(target=run)
        thread.start()
        self.assertTrue(entered.wait(30), "reconciler B never reached its lookup")
        return thread, go, out

    def _age(self, notice, by):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET updated_at = "
                        "updated_at - %s WHERE tenant_id = %s AND notice_id = %s",
                        (by, T1, notice))

    def test_two_OVERLAPPING_reconcilers_resend_a_row_ONCE(self):
        """B1 (door 5074): reconciler B reads a row's attempt and clock, stalls
        in its lookup; worker A resends it and the resend goes ambiguous again.
        B's stale read must not take a second resend — its compare-and-swap
        carries the attempt and the clock it read, and a miss is `raced`."""
        card, notice, sms, email = self._ambiguous(took=True)
        self._age(notice, WINDOW + timedelta(minutes=1))
        thread, go, out = self._stalled_reconciler(took=True)
        a = send_mod.reconcile_ambiguous(self.conn, tenant_id=T1, adapter=sms,
                                         email_adapter=email)
        self.assertEqual(a["resent"], 2, a)
        send_mod.release_deferred(self.conn, tenant_id=T1, adapter=sms,
                                  email_adapter=email)
        self.assertEqual({ch: (r[1], r[3]) for ch, r in self._rows(notice).items()},
                         {"sms": ("outcome_ambiguous", 2),
                          "email": ("outcome_ambiguous", 2)})
        go.set()
        thread.join(60)
        self.assertFalse(thread.is_alive(), "reconciler B did not finish")
        self.assertNotIsInstance(out["b"], BaseException, out["b"])
        self.assertEqual((out["b"]["resent"], out["b"]["raced"]), (0, 2), out["b"])
        self.assertEqual({ch: (r[1], r[3]) for ch, r in self._rows(notice).items()},
                         {"sms": ("outcome_ambiguous", 2),
                          "email": ("outcome_ambiguous", 2)},
                         "the stale reconciler moved a row A had already resent")
        self.assertEqual(
            sorted((p["channel"], p["attempt"]) for p in
                   self._staged(card, "delivery.resent_on_ambiguity")),
            [("email", 2), ("sms", 2)], "one resend per row, and its attempt")

    def test_a_reconciler_that_read_before_its_notice_ENDED_does_not_resend(self):
        """A8 (door 5074): the notice ends between B's SELECT and its resend.
        The ended check is re-read inside the resend's own transaction, under
        a lock on the notice, so the row stays ambiguous and nothing is sealed."""
        card, notice, sms, email = self._ambiguous(took=False)
        self._age(notice, WINDOW + timedelta(minutes=1))
        thread, go, out = self._stalled_reconciler(took=False)
        expire_due_notices(self.conn, tenant_id=T1,
                           now=datetime.now(timezone.utc) + timedelta(days=8))
        go.set()
        thread.join(60)
        self.assertFalse(thread.is_alive(), "reconciler B did not finish")
        self.assertNotIsInstance(out["b"], BaseException, out["b"])
        self.assertEqual(out["b"]["resent"], 0, out["b"])
        self.assertEqual({ch: r[1] for ch, r in self._rows(notice).items()},
                         {"sms": "outcome_ambiguous",
                          "email": "outcome_ambiguous"})
        self.assertEqual(self._staged(card, "delivery.resent_on_ambiguity"), [])

    def test_a_LATE_RECEIPT_reconciles_each_row_onto_its_OWN_channels_rung(
            self):
        """Modes (1) and (2). The provider took both sends and the transport
        died; its message list shows them only once the receipt arrives."""
        card, notice, sms, email = self._ambiguous(took=True)
        first = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=sms, email_adapter=email)
        self.assertEqual((first["reconciled"], first["waiting"]), (0, 2),
                         first)
        self.assertEqual({ch: r[1] for ch, r in self._rows(notice).items()},
                         {"sms": "outcome_ambiguous",
                          "email": "outcome_ambiguous"})
        sms.receipt_arrived = email.receipt_arrived = True
        done = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=sms, email_adapter=email)
        self.assertEqual(done["reconciled"], 2, done)
        rows = self._rows(notice)
        for channel, provider in (("sms", sms), ("email", email)):
            delivery, state, receipt, attempts, _ = rows[channel]
            self.assertEqual(
                (state, receipt, attempts),
                (ACCEPT[channel], provider.refs(str(delivery))[0], 1),
                f"{channel}: the late receipt did not land on its own rung")
        self.assertIn(
            {"from": "outcome_ambiguous", "to": "dispatched",
             "wire": "fake", "channel": "email"},
            [{k: p.get(k) for k in ("from", "to", "wire", "channel")}
             for p in self._staged(card, "delivery.state_changed")])
        self.assertEqual(self._staged(card, "delivery.resent_on_ambiguity"),
                         [], "a reconciled row was resent")
        # the receipt is on the record now, so the carrier's answer matches.
        send_mod.record_dlr(self.conn, tenant_id=T1, status="delivered",
                            provider_ref=rows["sms"][2], channel="sms")
        self.assertEqual(self._rows(notice)["sms"][1], "gateway_accepted")

    def test_with_NO_receipt_the_15_minute_window_binds_then_ONE_resend(self):
        """Modes (3), (4) and (5). The provider never took the sends."""
        card, notice, sms, email = self._ambiguous(took=False)
        times = [r[4] for r in self._rows(notice).values()]
        early = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=sms, email_adapter=email,
            now=min(times) + WINDOW - timedelta(microseconds=1))
        self.assertEqual((early["waiting"], early["resent"]), (2, 0), early)
        due = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=sms, email_adapter=email,
            now=max(times) + WINDOW)
        self.assertEqual(due["resent"], 2, due)
        rows = self._rows(notice)
        self.assertEqual({ch: r[1] for ch, r in rows.items()},
                         {"sms": "queued", "email": "queued"})
        self.assertEqual(
            sorted((p["delivery_id"], p["channel"], p["attempt"])
                   for p in self._staged(card,
                                         "delivery.resent_on_ambiguity")),
            sorted((str(r[0]), ch, 2) for ch, r in rows.items()))
        # the resend rides the drive's own laws, on the beat's release.
        sms.losing = email.losing = False
        send_mod.release_deferred(self.conn, tenant_id=T1, adapter=sms,
                                  email_adapter=email)
        rows = self._rows(notice)
        for channel, provider in (("sms", sms), ("email", email)):
            delivery, state, receipt, attempts, _ = rows[channel]
            self.assertEqual((state, attempts, provider.refs(str(delivery))),
                             (ACCEPT[channel], 2, [receipt]))
        # (5): a second ambiguity after the one resend is not resent again.
        # The campus's residue is counted at the same clock BEFORE this
        # notice exists (round 3; door 5075's round-2 A3), so the counts
        # asserted below are this notice's own, exactly.
        again_at = datetime.now(timezone.utc) + 4 * WINDOW
        base = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=Provider("sms"),
            email_adapter=Provider("email"), now=again_at)
        card, notice, sms, email = self._ambiguous(took=False)
        since = max(r[4] for r in self._rows(notice).values())
        send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=sms, email_adapter=email,
            now=since + WINDOW)
        send_mod.release_deferred(self.conn, tenant_id=T1, adapter=sms,
                                  email_adapter=email)
        rows = self._rows(notice)
        self.assertEqual({ch: (r[1], r[3]) for ch, r in rows.items()},
                         {"sms": ("outcome_ambiguous", 2),
                          "email": ("outcome_ambiguous", 2)})
        again = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=sms, email_adapter=email,
            now=again_at)
        self.assertEqual({k: again[k] - base[k] for k in again},
                         {**dict.fromkeys(again, 0), "exhausted": 2},
                         (base, again))
        self.assertEqual({ch: (r[1], r[3]) for ch, r in
                          self._rows(notice).items()},
                         {"sms": ("outcome_ambiguous", 2),
                          "email": ("outcome_ambiguous", 2)})
        self.assertEqual(len(self._staged(card,
                                          "delivery.resent_on_ambiguity")), 2)

    def test_an_EXHAUSTED_row_opens_a_last_inch_task_under_its_own_word(self):
        """The floor's fourth result for the row the one resend did not
        settle (round 2, item 4; ruling 131, "A human reaches them, under a
        true word"): ambiguous after its resend, it is a closed channel, and
        the person whose every channel is closed gets a last-inch task whose
        reason is `outcome_unknown` — sealed `restore_reach.opened` with it."""
        card, notice, sms, email = self._ambiguous(took=False)
        times = [r[4] for r in self._rows(notice).values()]
        send_mod.reconcile_ambiguous(self.conn, tenant_id=T1, adapter=sms,
                                     email_adapter=email,
                                     now=max(times) + WINDOW)
        send_mod.release_deferred(self.conn, tenant_id=T1, adapter=sms,
                                  email_adapter=email)
        self.assertEqual({ch: (r[1], r[3]) for ch, r in
                          self._rows(notice).items()},
                         {"sms": ("outcome_ambiguous", 2),
                          "email": ("outcome_ambiguous", 2)})
        tasks = [t for t in open_restore_reach_tasks(self.conn, tenant_id=T1)
                 if t["notice_id"] == str(notice)]
        self.assertEqual([(t["reason"], t["opened"]) for t in tasks],
                         [("outcome_unknown", True)],
                         "an exhausted person was left with no human")
        self.assertEqual([p["reason"] for p in
                          self._staged(card, "restore_reach.opened")],
                         ["outcome_unknown"])

    def test_a_FOREIGN_refusal_is_known_by_its_NAME_never_by_its_WORDS(self):
        """Door 5075's round-4 A1, its own sabotage kept as a witness: the
        catch knew 0130's two refusals by two phrases, so a foreign trigger
        whose sentence merely CONTAINED one was counted `refused` and logged
        as a resend refusal. Now 0130 raises each under a name of its own
        (ERRCODE 23514, `CONSTRAINT`), and the catch matches the name alone:
        a foreign refusal carrying either phrase — raised plainly, or with
        23514 and a name of its own — is counted `refused_other`, said at
        ERROR, and the row is left as it was. Each trigger lives inside a
        rolled-back transaction."""
        at = datetime.now(timezone.utc) + timedelta(minutes=1)
        base = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=Provider("sms"),
            email_adapter=Provider("email"), now=at)
        card, notice, sms, email = self._ambiguous(took=False)
        self._age(notice, WINDOW + timedelta(minutes=1))
        ids = sorted(str(r[0]) for r in self._rows(notice).values())
        for words in ("this write is refused, although the row may still be "
                      "served by another wire",
                      "this write is refused: it was already resent on "
                      "ambiguity once elsewhere"):
            for using in ("", " USING ERRCODE = '23514', "
                              "CONSTRAINT = 'ac10_foreign_guard'"):
                with self.subTest(words=words, named=bool(using)), \
                        self.conn.transaction(force_rollback=True):
                    self.conn.execute(
                        "CREATE FUNCTION spine.ac10_foreign_guard() RETURNS "
                        "trigger LANGUAGE plpgsql AS $f$ BEGIN RAISE "
                        f"EXCEPTION 'a foreign guard: {words}'{using}; "
                        "END $f$")
                    self.conn.execute(
                        "CREATE TRIGGER ac10_foreign_guard BEFORE UPDATE ON "
                        "spine.delivery_projections FOR EACH ROW WHEN "
                        "(OLD.state = 'outcome_ambiguous') EXECUTE FUNCTION "
                        "spine.ac10_foreign_guard()")
                    with self.assertLogs("packages.spine.notify.send",
                                         level="ERROR") as logged:
                        out = send_mod.reconcile_ambiguous(
                            self.conn, tenant_id=T1, adapter=sms,
                            email_adapter=email, now=at)
                        self.assertEqual(
                            {k: out[k] - base[k] for k in out},
                            {**dict.fromkeys(out, 0), "refused_other": 2},
                            (base, out))
                    for delivery_id in ids:
                        self.assertTrue(
                            [m for m in logged.output
                             if delivery_id in m and words in m],
                            f"no ERROR line for {delivery_id}: "
                            f"{logged.output}")
        self.assertEqual({ch: (r[1], r[3]) for ch, r in
                          self._rows(notice).items()},
                         {"sms": ("outcome_ambiguous", 1),
                          "email": ("outcome_ambiguous", 1)})

    def test_a_REFUSAL_is_logged_by_its_row_and_a_FOREIGN_one_is_not_swallowed(
            self):
        """Door 5074's round-3 A-new-2: the per-row catch counted ANY trigger
        refusal on the reconcile path as `refused`, and the operator saw a
        bare count. Now (1) only 0130's own refusal is counted, and each one
        logs a WARNING carrying the row's delivery id and the refusal's
        sentence — records, never people; (2) any other refusal propagates,
        here 0089's receipt guard ("fills once") meeting a row whose receipt
        a writer already set.

        (Corrected 2026-10-12, round 5; door 5074's round-4 A-r4-1: (2) no
        longer propagates. A foreign refusal that stopped the loop stopped it
        at that row on every beat, and the ambiguous people after it were
        never reached. It is now COUNTED `refused_other` on its row and said
        at ERROR with the row's delivery id and the trigger's sentence, and
        the loop goes on: (2) carries a later ambiguous person, who must be
        resent. Since round 5 (1) also knows 0130's refusal by its NAME —
        door 5075's round-4 A1.)"""
        # (1) an exhausted row whose count a writer reset
        card, notice, sms, email = self._ambiguous(took=False)
        times = [r[4] for r in self._rows(notice).values()]
        send_mod.reconcile_ambiguous(self.conn, tenant_id=T1, adapter=sms,
                                     email_adapter=email,
                                     now=max(times) + WINDOW)
        send_mod.release_deferred(self.conn, tenant_id=T1, adapter=sms,
                                  email_adapter=email)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET "
                        "attempt_count = 0 WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, notice))
        self._age(notice, WINDOW + timedelta(minutes=1))
        ids = sorted(str(r[0]) for r in self._rows(notice).values())
        with self.assertLogs("packages.spine.notify.send",
                             level="WARNING") as logged:
            send_mod.reconcile_ambiguous(self.conn, tenant_id=T1,
                                         adapter=sms, email_adapter=email)
        for delivery_id in ids:
            self.assertTrue(
                [m for m in logged.output if delivery_id in m and
                 "already resent on ambiguity once" in m],
                f"no refusal line for {delivery_id}: {logged.output}")
        # (2) a foreign refusal on the same path is counted on its row, said
        # at ERROR, and the loop goes on to the person after it (round 5;
        # door 5074's round-4 A-r4-1). The residue, counted at the same clock
        # before these notices exist, keeps every count exact.
        at = datetime.now(timezone.utc) + timedelta(minutes=1)
        base = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=Provider("sms"),
            email_adapter=Provider("email"), now=at)
        card, notice, sms, email = self._ambiguous(took=True)
        sms.receipt_arrived = email.receipt_arrived = True
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET receipt_ref = "
                        "'SM-forged-' || delivery_id::text WHERE tenant_id = "
                        "%s AND notice_id = %s AND channel = 'sms'",
                        (T1, notice))
        forged = str(self._rows(notice)["sms"][0])
        self._age(notice, WINDOW + timedelta(minutes=10))
        _, later, _, _ = self._ambiguous(took=False)
        self._age(later, WINDOW + timedelta(minutes=1))
        with self.assertLogs("packages.spine.notify.send",
                             level="ERROR") as logged:
            try:
                out = send_mod.reconcile_ambiguous(
                    self.conn, tenant_id=T1, adapter=sms,
                    email_adapter=email, now=at)
            except psycopg.Error as exc:  # round 4's shape: the loop stopped
                out = exc
            self.assertEqual({ch: r[1] for ch, r in self._rows(later).items()},
                             {"sms": "queued", "email": "queued"},
                             "the person after the foreign refusal was never "
                             f"reached: {out!r}")
            self.assertEqual({k: out[k] - base[k] for k in out},
                             {**dict.fromkeys(out, 0), "reconciled": 1,
                              "refused_other": 1, "resent": 2}, (base, out))
        self.assertTrue([m for m in logged.output
                         if forged in m and "fills once" in m],
                        f"no ERROR line for {forged}: {logged.output}")
        self.assertEqual(self._rows(notice)["sms"][1:3],
                         ("outcome_ambiguous", "SM-forged-" + forged))

    def test_a_REFUSED_row_neither_stops_the_loop_nor_loses_its_human(self):
        """Door 5075's round-2 A2 / door 5074's A3: `attempt_count` is a named
        ceiling (any writer may reset it). An exhausted row reset to 0 looks
        resendable to the code, and the schema refuses the resend; that
        refusal must be counted on its row, never abort the loop for the
        rows after it, and the person must still get their task — the
        exhaustion is keyed on the seal as well as on the count."""
        # the campus's residue, counted at the same clock BEFORE this
        # witness's notices exist (round 4; door 5074's round-3 A-new-3 =
        # door 5075's round-3 A5), so every count below is exact.
        at = datetime.now(timezone.utc) + timedelta(minutes=1)
        base = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=Provider("sms"),
            email_adapter=Provider("email"), now=at)
        card_a, a, sms_a, email_a = self._ambiguous(took=False)
        times = [r[4] for r in self._rows(a).values()]
        send_mod.reconcile_ambiguous(self.conn, tenant_id=T1, adapter=sms_a,
                                     email_adapter=email_a,
                                     now=max(times) + WINDOW)
        send_mod.release_deferred(self.conn, tenant_id=T1, adapter=sms_a,
                                  email_adapter=email_a)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET "
                        "attempt_count = 0 WHERE tenant_id = %s AND "
                        "notice_id = %s", (T1, a))
        self._age(a, WINDOW + timedelta(minutes=10))
        card_b, b, sms_b, email_b = self._ambiguous(took=False)
        self._age(b, WINDOW + timedelta(minutes=1))
        out = send_mod.reconcile_ambiguous(self.conn, tenant_id=T1,
                                           adapter=sms_b, email_adapter=email_b,
                                           now=at)
        self.assertEqual({k: out[k] - base[k] for k in out},
                         {**dict.fromkeys(out, 0), "refused": 2, "resent": 2},
                         (base, out))
        self.assertEqual({ch: (r[1], r[3]) for ch, r in self._rows(a).items()},
                         {"sms": ("outcome_ambiguous", 0),
                          "email": ("outcome_ambiguous", 0)})
        self.assertEqual({ch: r[1] for ch, r in self._rows(b).items()},
                         {"sms": "queued", "email": "queued"},
                         "the rows after the refused one were never reached")
        tasks = [t for t in open_restore_reach_tasks(self.conn, tenant_id=T1)
                 if t["notice_id"] == str(a)]
        self.assertEqual([(t["reason"], t["opened"]) for t in tasks],
                         [("outcome_unknown", True)],
                         "the exhausted person lost their human to a reset "
                         "count")

    def test_an_ENDED_notices_ambiguous_row_is_never_resent(self):
        """Mode (3)'s other face: past the window, a notice a human's own
        clock ended (`expire_due_notices`, Q-35) is over, and the law has
        nothing left to force — its ambiguous rows stay as they are, counted
        `ended`, with no resend seal. (Corrected 2026-10-12, door 5075's A10:
        such a row, moved to `queued`, would not be refused at every release
        — `release_deferred` never selects a row whose notice is not
        `dispatching`/`notice_active` — it would sit queued, unsent and never
        withdrawn. Since round 2 neither the code, which re-reads the notice
        inside the resend's own transaction, nor 0130's trigger lets that
        move happen.)"""
        later = datetime.now(timezone.utc) + timedelta(days=8)
        # the campus's residue, counted BEFORE this notice exists (round 3;
        # door 5075's round-2 A3), so this witness's own counts are exact.
        base = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=Provider("sms"),
            email_adapter=Provider("email"), now=later)
        card, notice, sms, email = self._ambiguous(took=False)
        expire_due_notices(self.conn, tenant_id=T1, now=later)
        out = send_mod.reconcile_ambiguous(
            self.conn, tenant_id=T1, adapter=sms, email_adapter=email,
            now=later)
        self.assertEqual({k: out[k] - base[k] for k in out},
                         {**dict.fromkeys(out, 0), "ended": 2}, (base, out))
        self.assertEqual({ch: r[1] for ch, r in self._rows(notice).items()},
                         {"sms": "outcome_ambiguous",
                          "email": "outcome_ambiguous"})
        self.assertEqual(self._staged(card, "delivery.resent_on_ambiguity"),
                         [])

    def _as(self, conn, statements):
        """`statements` in ONE transaction on `conn`, always rolled back:
        None when the store admits all of them, else the refusal's first line."""
        try:
            with conn.transaction(force_rollback=True), conn.cursor() as cur:
                for sql, args in statements:
                    cur.execute(sql, args)
            return None
        except (CheckViolation, RaiseException) as exc:
            return str(exc).splitlines()[0]

    def test_the_SWEEP_never_takes_a_row_that_came_back_to_sending(self):
        """B1's class in `mark_ambiguous`, now that the beat runs it (round 2,
        item 3): the sweep reads a row stranded `sending` past the threshold;
        before its move lands, the row is recorded ambiguous, resent and
        handed to a NEW provider call — `sending` again, on a fresh clock.
        The sweep's move carries the clock it read, so the live call is not
        taken for dead."""
        card, notice, outbox = self._notice(_uid(), 1)

        class Dies(Provider):
            def send(self, *, endpoint, body, client_ref, subject=None):
                raise RuntimeError("the worker died mid-call")
        with self.assertRaises(RuntimeError):
            send_mod.run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                              claimant="ac10-sweep", adapter=Dies("sms"),
                              email_adapter=Dies("email"))
        stuck = [r[0] for r in self._rows(notice).values() if r[1] == "sending"]
        self.assertEqual(len(stuck), 1, self._rows(notice))
        self._age(notice, UNKNOWN + timedelta(seconds=1))
        other, real, done = _connect(), send_mod._move, []
        self.addCleanup(other.close)

        def came_back(conn, **kw):
            if not done:
                done.append(True)
                for state in ("outcome_ambiguous", "queued", "sending"):
                    other.execute(
                        "UPDATE spine.delivery_projections SET state = %s, "
                        "updated_at = now() WHERE tenant_id = %s "
                        "AND delivery_id = %s", (state, T1, stuck[0]))
            return real(conn, **kw)
        with mock.patch.object(send_mod, "_move", came_back):
            swept = send_mod.mark_ambiguous(
                self.conn, tenant_id=T1,
                older_than_seconds=send_mod.SEND_UNKNOWN_SECONDS)
        self.assertEqual(swept, 0, "the sweep took a live call for dead")
        self.assertEqual([r[1] for r in self._rows(notice).values()
                          if r[0] == stuck[0]], ["sending"])
        # finish the notice, so the next witness's setUp can end it (the
        # expiry sweep ends only `notice_active`) and its queued row is not
        # driven ambiguous by a later witness's release.
        send_mod.resume_send(self.conn, tenant_id=T1, notice_id=notice,
                             adapter=Provider("sms"),
                             email_adapter=Provider("email"))

    def _tamper(self, conn, delivery, tamper):
        """In ONE rolled-back transaction on `conn`: resend `delivery` (the
        schema stages its seal), try `tamper` on that seal inside a savepoint,
        then drive the row, lose it and resend it again (door 5075's round-2
        chain). Returns (the tamper's refusal or its rowcount, the second
        resend's refusal or None)."""
        move = ("UPDATE spine.delivery_projections SET state = %s "
                "WHERE tenant_id = %s AND delivery_id = %s")
        tampered = second = None
        with conn.transaction(force_rollback=True), conn.cursor() as cur:
            cur.execute(move, ("queued", T1, delivery))
            try:
                with conn.transaction():
                    cur.execute(tamper, (T1, str(delivery))
                                if "%s" in tamper else None)
                    tampered = cur.rowcount
            except psycopg.Error as exc:
                tampered = str(exc).splitlines()[0]
            try:
                with conn.transaction():
                    for state in ("sending", "outcome_ambiguous", "queued"):
                        cur.execute(move, (state, T1, delivery))
            except (CheckViolation, RaiseException) as exc:
                second = str(exc).splitlines()[0]
        return tampered, second

    def test_the_SCHEMA_holds_the_once_the_live_notice_and_the_rung(self):
        """Door 5075's A1, the hand's decision: the wall stays in the schema,
        for the owner and for `spine_app` alike. Three writes no code path
        makes, each refused by the store itself: (1) two resends of one row
        in one transaction with no seal written by the writer — the first
        resend's seal is staged by the schema, so the second meets it;
        (2) a resend of a row whose notice has ended; (3) a reconcile onto the
        far side's rung, `gateway_accepted`, on either channel (since 0144,
        #512: both channels reconcile onto `dispatched`, the provider's)."""
        card, notice, _sms, _email = self._ambiguous(took=False)
        rows = self._rows(notice)
        move = ("UPDATE spine.delivery_projections SET state = %s "
                "WHERE tenant_id = %s AND delivery_id = %s")
        sms, email = rows["sms"][0], rows["email"][0]
        app = psycopg.connect(make_conninfo(db_util.DSN,
                                            options="-c role=spine_app"),
                              autocommit=True)
        self.addCleanup(app.close)
        app.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        for who, conn in (("owner", self.conn), ("spine_app", app)):
            with self.subTest(who=who, probe="twice"):
                twice = self._as(conn, [(move, (s, T1, sms)) for s in (
                    "queued", "sending", "outcome_ambiguous", "queued")])
                self.assertIsNotNone(twice, f"{who}: a second resend admitted")
                self.assertIn("already resent on ambiguity once", twice)
            with self.subTest(who=who, probe="ended"):
                ended = self._as(conn, [
                    ("UPDATE spine.notices SET state = 'expired' "
                     "WHERE tenant_id = %s AND notice_id = %s", (T1, notice)),
                    (move, ("queued", T1, email)), (move, ("sending", T1, email))])
                self.assertIsNotNone(ended,
                                     f"{who}: an ended notice's row resent")
                self.assertIn("its notice is expired", ended)
            for delivery, rung in ((email, "gateway_accepted"),
                                   (sms, "gateway_accepted")):
                with self.subTest(who=who, probe=rung,
                                  channel="email" if delivery == email
                                  else "sms"):
                    wrong = self._as(conn, [(move, (rung, T1, delivery))])
                    self.assertIsNotNone(wrong, f"{who}: {rung} admitted")
                    self.assertIn(f"may not move outcome_ambiguous → {rung}",
                                  wrong)
            with self.subTest(who=who, probe="the lawful single resend"):
                # admitted, for contrast — its seal is staged with the move.
                self.assertIsNone(self._as(conn, [(move, ("queued", T1, sms))]))
            # door 5075's round-2 B1: the seal itself is what the once-bound
            # reads, so a writer that rewrites or removes it between two
            # resends must meet a refusal by name, and the second resend is
            # still refused.
            seal = ("spine.event_staging WHERE tenant_id = %s AND literal = "
                    "'delivery.resent_on_ambiguity' AND "
                    "payload->>'delivery_id' = %s")
            tampers = [
                ("the seal's literal rewritten",
                 "UPDATE " + seal.replace("WHERE", "SET literal = "
                                          "'delivery.state_changed' WHERE", 1)),
                ("the seal's delivery_id rewritten",
                 "UPDATE " + seal.replace("WHERE", "SET payload = jsonb_set("
                                          "payload, '{delivery_id}', to_jsonb("
                                          "gen_random_uuid()::text)) WHERE", 1))]
            if who == "owner":   # 0116 grants spine_app no DELETE at all
                tampers.append(("the seal deleted", "DELETE FROM " + seal))
                # and no TRUNCATE either (a statement; it names no row).
                tampers.append(("the staging table truncated",
                                "TRUNCATE spine.event_staging"))
            for label, tamper in tampers:
                with self.subTest(who=who, probe=label):
                    tampered, second = self._tamper(conn, sms, tamper)
                    self.assertIsInstance(
                        tampered, str, f"{who}: {label} ADMITTED "
                        f"(rowcount {tampered})")
                    self.assertIn("resend_seal_immutable", tampered)
                    self.assertIsNotNone(
                        second, f"{who}: a second resend admitted after "
                                f"{label}")
                    self.assertIn("already resent on ambiguity once", second)
        self.assertEqual({ch: (r[1], r[3]) for ch, r in self._rows(notice).items()},
                         {"sms": ("outcome_ambiguous", 1),
                          "email": ("outcome_ambiguous", 1)},
                         "a probe left a trace")
        self.assertEqual(self._staged(card, "delivery.resent_on_ambiguity"), [])

    def test_the_BEAT_reconciles_and_resends_and_its_chain_folds_the_seal(
            self):
        """Mode (6), end to end: one `worker.beat` with the two seams. One
        notice's rows are found in the provider's list and reconciled; the
        other's clock is past the window with nothing in the list, and the
        same beat resends and drives them; the chain organ then folds every
        seal the beat staged, `delivery.resent_on_ambiguity` among them."""
        found_card, found, sms, email = self._ambiguous(took=True)
        sms.receipt_arrived = email.receipt_arrived = True
        lost_card, lost, lost_sms, lost_email = self._ambiguous(took=False)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.delivery_projections SET updated_at = "
                "updated_at - %s WHERE tenant_id = %s AND notice_id = %s",
                (WINDOW + timedelta(minutes=1), T1, lost))
        lost_sms.losing = lost_email.losing = False
        # one seam per channel carries both providers' message lists, as
        # one real provider account would.
        lost_sms.log, lost_email.log = sms.log, email.log
        out = worker.beat(self.conn, tenant_id=T1, adapter=lost_sms,
                          email_adapter=lost_email)
        self.assertNotIn("dispatch", out["errors"], out["errors"])
        self.assertNotIn("chain", out["errors"], out["errors"])
        # this class's other witnesses leave ambiguous rows behind, inside
        # their window; the counts this beat's two notices own are these.
        self.assertEqual({k: out["dispatch"].get("reconcile", {}).get(k)
                          for k in ("reconciled", "resent", "raced")},
                         {"reconciled": 2, "resent": 2, "raced": 0},
                         out["dispatch"])
        self.assertEqual({ch: (r[1], r[3]) for ch, r in
                          self._rows(found).items()},
                         {"sms": ("dispatched", 1),
                          "email": ("dispatched", 1)})
        self.assertEqual({ch: (r[1], r[3]) for ch, r in
                          self._rows(lost).items()},
                         {"sms": ("dispatched", 2),
                          "email": ("dispatched", 2)})
        self.assertEqual(out["chain"]["quarantined"], 0, out["chain"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "tenant_id = %s AND card_id = %s AND literal = "
                        "'delivery.resent_on_ambiguity'", (T1, lost_card))
            self.assertEqual(cur.fetchone()[0], 2,
                             "the resend's seal did not fold into the chain")


if __name__ == "__main__":
    unittest.main()
