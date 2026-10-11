"""AC-2's FOUR CURES, WITNESSED STANDING ALONE — the landing half of the unit.

**WHAT THIS MODULE IS.** The witnesses of the four product cures AC-2's
three-lock matrix found (maker 5005, branch `claude/ac2-matrix-5005`):

  1. a `case` token revoked before the claim refuses at the claim
     (`dispatch.current_epoch`) — `test_f`, `test_g`, `test_j`;
  2. the fence's UPDATE carries the notice's expiry — `test_d`'s
     `at_the_seam × expire` trials;
  3. the signed-seal refusal runs before the dispatch transaction
     (`send.run_send`) — `test_h`;
  4. the approval binds the recipient set and `run_send` re-checks it —
     `test_i` (the comparison) and `test_e` (the digest inside the seal);

plus `test_d`, the 200 × 2 worker races between the claim and the wire
(D-057), and `test_a`, the control that proves the fixture sends.

**WHY THE MATRIX IS NOT HERE.** The matrix module
(`test_ac2_three_lock_matrix.py`) holds eight cells that stay red on
purpose: they are the founder's forks (the approver-authority cells, batch
item 34; fork 6's schema cells, batch item 29), and no lawful marker lets a
red floor cell ride a green gate (`test_suite_integrity`'s
`test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL`). So it stays on its unit
branch until those items are ruled — door 5058's A3, the landing shape the
hand took under founder batch item 45's addendum — and these witnesses,
which contain no fork cell, land the cures now. Every test below is carried
from that module byte for byte, its docstring included; where a docstring
says "the 54" or "the matrix", that is the module it came from.

**THE CAMPUS AND THE CHANNELS.** One fresh fictional card per test
(Meridian Ridge; `@example.edu` and `555-01xx` only): two members on the
channel, `assess_and_draft` (urgent, so both channels fire at once),
`record_approval` by the seeded seat `dean-rivera`, a live `case` token and
an armed outbox item. The two channels are the code's: `send.py:154`'s
`_ACCEPT_STATE` and `run_send`'s `channels` (`send.py:619`). **CLEAN** is
zero provider calls (the fake seams' logs) and zero dispatch records
(`delivery_projections` rows for the card's notices plus `notice.dispatched`
seals staged for the card); the races also assert the item was not
`executed`, because their subject is the fence itself.

**THE RACES.** `RACE_TRIALS_PER_CHANNEL` (default the ratified 200) trials
per channel, and `test_d` asserts the count it ran: the ratified 400 unless
`AC2_RACE_SMOKE` names the run a smoke run, which must still run some. Two
worker threads on their own connections race `run_send` for one armed
item; the winner is held after its claim or at the seam (the epoch
recomputed, the fence's UPDATE not run) while the loser finishes; a third
connection revokes the token, withdraws, un-approves, seals a newer
assessment, expires the notice, or throws the tenant or global freeze.
"""
import json
import os
import pathlib
import random
import sys
import threading
import time
import unittest
from collections import Counter
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

import packages.spine.notify.dispatch as dispatch_mod  # noqa: E402
import packages.spine.notify.send as send_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale, current_epoch)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import _ACCEPT_STATE, run_send  # noqa: E402
from packages.spine.notify.token import (  # noqa: E402
    issue_token, recipient_digest)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "ac2-cures-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
SEAT = "dean-rivera"                             # a seeded T1 seat (0092)
CHANNELS = tuple(_ACCEPT_STATE)          # ('sms', 'email') — send.py:154

#: The ratified count (MERGED_FLOORS_PROPOSAL.md:54, "200×2"); `test_d`
#: asserts it is the count it ran unless the run names itself a smoke run.
RATIFIED_RACE_TRIALS_PER_CHANNEL = 200
RACE_TRIALS_PER_CHANNEL = int(os.environ.get(
    "AC2_RACE_TRIALS_PER_CHANNEL", str(RATIFIED_RACE_TRIALS_PER_CHANNEL)))
#: A smoke run says so BY NAME (`AC2_RACE_SMOKE=<name>`); without it, any
#: count but the ratified one fails `test_d` (door 5070's A2).
RACE_SMOKE = os.environ.get("AC2_RACE_SMOKE", "")
RACE_SEED = int(os.environ.get("AC2_RACE_SEED", "20261011"))
LANDINGS = ("after_claim", "at_the_seam")
INVALIDATIONS = ("revoke_token", "withdraw_notice", "unapprove",
                 "newer_assessment", "expire", "tenant_freeze",
                 "global_freeze")


class _Sms:
    """The SMS seam's fake: it records every call and accepts."""
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class _Mail:
    """The email seam's fake: it records every call and accepts."""
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"SES-{client_ref[:8]}"



def _seed(conn) -> str:
    """The campus's own graph release, and the freeze actor 0083 asks for."""
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cur.execute("SELECT set_config('app.freeze_actor','ac2-fixture',"
                    "false), set_config('app.freeze_reason','fixture: the "
                    "AC-2 freeze legs under witness',false)")
        cur.execute("SELECT release_id FROM spine.ontology_types "
                    "WHERE kind='edge' LIMIT 1")
        ontology = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s,'graph','founder (AC-2 cures "
            "fixture)','2026-08-06','the AC-2 campus')", (RELEASE,))
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
            (T1, RELEASE, ontology,
             '{"source":"synthetic fixture","ingestion_run":"ac2"}'))
    return ontology


_N = [0]


def _endpoint(channel, ref):
    _N[0] += 1
    return (f"+155501{_N[0] % 100:02d}" if channel == "sms"
            else f"{ref}@example.edu")



def space(conn, ontology, tag, channel, people=2) -> tuple[str, list]:
    """A graph space with `people` members on `channel` and one OUTSIDER
    (same channel, not in the space). Returns (space, [(ref, endpoint,
    membership_id)…]) with the outsider last."""
    sp = f"space-ac2-{tag}"
    reach = []
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}')",
            (T1, RELEASE, ontology, sp, f"AC-2 Hall {tag}"))
        for i in range(people + 1):
            ref = f"ac2-{tag}-{i:02d}" if i < people else f"ac2-{tag}-out"
            ent = sp if i < people else f"{sp}-annex"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s) RETURNING membership_id",
                (T1, ref, ent, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            mid = str(cur.fetchone()[0])
            ep = _endpoint(channel, ref)
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,%s,%s,'sis.contacts',%s,%s)",
                (T1, ref, channel, ep, NOW - timedelta(hours=1), NOW))
            reach.append((ref, ep, mid))
    return sp, reach



def approved(conn, sp, reach, channel, *, approver=SEAT,
             case_token=True) -> dict:
    """A card approved and armed over `sp`'s audience (with a live `case`
    token unless `case_token` is False)."""
    with conn.cursor() as cur:
        cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                    "(%s,'triaged') RETURNING card_id", (T1,))
        card = str(cur.fetchone()[0])
    drafted = assess_and_draft(conn, tenant_id=T1, card_id=card,
                               entities=[sp], owner_ref="ops-lead", now=NOW,
                               urgency="urgent")
    notice = drafted["notice_id"]
    approval = record_approval(conn, tenant_id=T1, notice_id=notice,
                               approver_ref=approver,
                               reason="the AC-2 witness: the hall is shut")
    token = issue_token(conn, tenant_id=T1, approval_id=approval,
                        kind="case") if case_token else None
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
            "payload_ref) VALUES (%s,'notice.dispatch',%s) RETURNING "
            "outbox_id", (T1, json.dumps({"notice_id": notice})))
        outbox = str(cur.fetchone()[0])
        cur.execute("SELECT artifact->>'snapshot_id' FROM spine.approvals "
                    "WHERE tenant_id = %s AND approval_id = %s",
                    (T1, approval))
        signed = cur.fetchone()[0]
    return {"card": card, "notice": notice, "approval": approval,
            "token": token, "outbox": outbox, "signed": signed,
            "channel": channel, "audience": reach[:-1], "outsider": reach[-1]}



def records(conn, fx) -> int:
    """Dispatch records for the card. The delivery count carries no tenant
    predicate ON PURPOSE: a cross-tenant row naming this notice must count."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT (SELECT count(*) FROM spine.delivery_projections d "
            "        WHERE d.notice_id IN (SELECT n.notice_id FROM "
            "        spine.notices n WHERE n.tenant_id = %s "
            "        AND n.card_id = %s)) "
            "     + (SELECT count(*) FROM spine.event_staging e "
            "        WHERE e.tenant_id = %s AND e.card_id = %s "
            "        AND e.literal = 'notice.dispatched')",
            (T1, fx["card"], T1, fx["card"]))
        return cur.fetchone()[0]



def outbox_state(conn, outbox) -> str:
    with conn.cursor() as cur:
        cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                    (outbox,))
        return cur.fetchone()[0]



def attempt_send(conn, fx, *, tenant=T1, outbox=None):
    """The production worker's own per-item call. Returns (refusal-or-None,
    the endpoints the fake seams were handed)."""
    sms, mail = _Sms(), _Mail()
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
    try:
        run_send(conn, tenant_id=tenant, outbox_id=outbox or fx["outbox"],
                 claimant="ac2-worker", adapter=sms, email_adapter=mail)
        refusal = None
    except Exception as exc:   # every refusal shape is evidence here
        refusal = f"{type(exc).__name__}: {_first_line(exc)}"
    finally:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
    return refusal, sms.sent + mail.sent



def _first_line(exc) -> str:
    return str(exc).strip().splitlines()[0][:150]



def past_trigger(conn, table, trigger, sql, params):
    """Land one write past a trigger, restoring its enable mode at once."""
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SELECT tgenabled FROM pg_trigger WHERE tgname = %s "
                    "AND tgrelid = %s::regclass", (trigger, table))
        mode = cur.fetchone()[0]
        cur.execute(f"ALTER TABLE {table} DISABLE TRIGGER {trigger}")
        cur.execute(sql, params)
        cur.execute("SET CONSTRAINTS ALL IMMEDIATE")
        cur.execute(f"ALTER TABLE {table} ENABLE "
                    f"{'ALWAYS ' if mode == 'A' else ''}TRIGGER {trigger}")



def _traces(conn, fx):
    with conn.cursor() as cur:
        cur.execute("SELECT inclusion_traces, recipient_count FROM "
                    "spine.impact_snapshots WHERE tenant_id = %s AND "
                    "snapshot_id = %s", (T1, fx["signed"]))
        return cur.fetchone()



def _added(conn, fx):
    traces, count = _traces(conn, fx)
    extra = dict(traces[0], reason_refs=[fx["outsider"][2]])
    return json.dumps(traces + [extra]), count + 1



def _swapped(conn, fx):
    traces, count = _traces(conn, fx)
    traces[-1] = dict(traces[-1], reason_refs=[fx["outsider"][2]])
    return json.dumps(traces), count



SNAP_TRIGGER = ("spine.impact_snapshots", "impact_snapshots_insert_only")


def invalidate(cur, kind, fx):
    """Land one race invalidation on the third connection."""
    sql = {
        "revoke_token": ("UPDATE spine.approval_tokens SET revoked_at = "
                         "now() WHERE tenant_id = %s AND token_id = %s",
                         (T1, fx["token"])),
        "withdraw_notice": ("UPDATE spine.notices SET state = 'withdrawn' "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (T1, fx["notice"])),
        "unapprove": ("UPDATE spine.notices SET state = 'pending_approval', "
                      "approval_id = NULL WHERE tenant_id = %s AND "
                      "notice_id = %s", (T1, fx["notice"])),
        "newer_assessment": (
            "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
            "criteria_version, graph_release_ref, memberships_digest, "
            "threshold_versions, recipient_count, inclusion_traces) "
            "SELECT tenant_id, card_id, criteria_version, graph_release_ref, "
            "memberships_digest, threshold_versions, recipient_count, "
            "inclusion_traces FROM spine.impact_snapshots "
            "WHERE tenant_id = %s AND snapshot_id = %s",
            (T1, fx["signed"])),
        "expire": ("UPDATE spine.notices SET expiry = now() - interval "
                   "'1 second' WHERE tenant_id = %s AND notice_id = %s",
                   (T1, fx["notice"])),
        "tenant_freeze": ("INSERT INTO spine.tenant_send_freeze (tenant_id, "
                          "frozen, reason) VALUES (%s, true, 'the AC-2 race "
                          "witness') ON CONFLICT (tenant_id) DO UPDATE SET "
                          "frozen = true", (T1,)),
        "global_freeze": ("UPDATE spine.send_policy SET value = jsonb_set("
                          "value, '{frozen}', 'true') WHERE policy_key = "
                          "'global_send_freeze'", ()),
    }[kind]
    cur.execute(*sql)



def thaw(cur, kind):
    """Lift a race's freeze (0083 refuses a write that puts a switch where
    it already is, hence the guards)."""
    if kind == "tenant_freeze":
        cur.execute("UPDATE spine.tenant_send_freeze SET frozen = false "
                    "WHERE tenant_id = %s AND frozen", (T1,))
    elif kind == "global_freeze":
        cur.execute("UPDATE spine.send_policy SET value = jsonb_set(value, "
                    "'{frozen}', 'false') WHERE policy_key = "
                    "'global_send_freeze' AND (value->>'frozen')::boolean")



class AC2Cures(unittest.TestCase):
    """The four cures' witnesses and the races, on ONE database."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.ontology = _seed(cls.conn)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _fresh(self, channel, approver=SEAT, case_token=True) -> dict:
        type(self).n += 1
        sp, reach = space(self.conn, self.ontology, f"m{self.n}", channel)
        return approved(self.conn, sp, reach, channel, approver=approver,
                        case_token=case_token)


    def test_a_the_CONTROL_sends(self):
        """No refusal below means anything unless the unmutated fixture
        SENDS through the worker, on both channels, to exactly its signed
        audience."""
        for ch in CHANNELS:
            with self.subTest(channel=ch):
                fx = self._fresh(ch)
                refusal, reached = attempt_send(self.conn, fx)
                self.assertIsNone(refusal)
                self.assertEqual(sorted(reached),
                                 sorted(ep for _r, ep, _m in fx["audience"]),
                                 "the control did not reach exactly its "
                                 "signed audience")
                self.assertGreater(records(self.conn, fx), 0)

    def test_d_the_WORKER_RACES_between_claim_and_wire(self):
        """D-057's race leg: invalidate between the claim and the wire, on
        two concurrent workers; zero provider calls and zero dispatch
        records on every trial."""
        rng = random.Random(RACE_SEED)
        combos = [(lnd, k) for lnd in LANDINGS for k in INVALIDATIONS]
        plan = []
        for ch in CHANNELS:
            trials = [combos[i % len(combos)]
                      for i in range(RACE_TRIALS_PER_CHANNEL)]
            rng.shuffle(trials)
            plan += [(ch, lnd, k) for lnd, k in trials]
        # THE LEG COUNTS ITSELF (door 5070's A2): a count of 0 made this
        # test green on zero trials, and only the printed line showed it.
        self.assertEqual(len(plan), 2 * RACE_TRIALS_PER_CHANNEL)
        if RACE_SMOKE:
            self.assertGreater(len(plan), 0, f"smoke run {RACE_SMOKE!r} "
                               "has zero trials and measures nothing")
            print(f"\nSMOKE RUN {RACE_SMOKE!r}: {len(plan)} trials — not "
                  f"the ratified {2 * RATIFIED_RACE_TRIALS_PER_CHANNEL}")
        else:
            self.assertEqual(
                len(plan), 2 * RATIFIED_RACE_TRIALS_PER_CHANNEL,
                f"the race leg would run {len(plan)} trials, not the "
                f"ratified {2 * RATIFIED_RACE_TRIALS_PER_CHANNEL}, outside "
                "a named smoke run (AC2_RACE_SMOKE=<name>)")
        spaces = {ch: space(self.conn, self.ontology, f"race-{ch}", ch)
                  for ch in CHANNELS}
        conns = [psycopg.connect(db_util.DSN, autocommit=True)
                 for _ in range(3)]
        for c in conns:
            self.addCleanup(c.close)
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false), "
                            "set_config('app.freeze_actor','ac2-race',false),"
                            " set_config('app.freeze_reason','the AC-2 race "
                            "witness',false)", (T1,))
        wa, wb, inv = conns
        gate, local = {}, threading.local()
        real_claim, real_epoch = send_mod.claim_for_send, \
            dispatch_mod.current_epoch

        def claim(conn, **kw):
            epoch = real_claim(conn, **kw)        # the loser raises here
            local.claimed = True
            gate["winner"].append(threading.current_thread().name)
            if gate["landing"] == "after_claim":
                gate["held"].set()
                gate["go"].wait(30)
            return epoch

        def recompute(conn, **kw):
            epoch = real_epoch(conn, **kw)
            if (getattr(local, "claimed", False) and not
                    getattr(local, "held", False)
                    and gate["landing"] == "at_the_seam"):
                local.held = True                 # recomputed, fence unrun
                gate["held"].set()
                gate["go"].wait(30)
            return epoch

        hist, failures, wall, failed = Counter(), [], Counter(), Counter()
        with mock.patch.object(send_mod, "claim_for_send", claim), \
                mock.patch.object(dispatch_mod, "current_epoch", recompute):
            for i, (ch, landing, kind) in enumerate(plan):
                t0 = time.monotonic()
                fx = approved(self.conn, *spaces[ch], ch)
                gate.clear()
                gate.update(landing=landing, winner=[],
                            held=threading.Event(), go=threading.Event())
                sms, mail, results = _Sms(), _Mail(), {}
                barrier = threading.Barrier(2)

                def work(name, c, fx=fx, sms=sms, mail=mail, results=results,
                         barrier=barrier):
                    try:
                        barrier.wait(10)
                        results[name] = run_send(
                            c, tenant_id=T1, outbox_id=fx["outbox"],
                            claimant=f"ac2-race-{name}", adapter=sms,
                            email_adapter=mail)
                    except Exception as exc:   # a refusal is the expectation
                        results[name] = exc
                threads = {n: threading.Thread(target=work, args=(n, c),
                                               name=n)
                           for n, c in (("A", wa), ("B", wb))}
                for t in threads.values():
                    t.start()
                held = gate["held"].wait(30)
                if held:
                    loser = "B" if gate["winner"][0] == "A" else "A"
                    threads[loser].join(30)       # it lost the claim first
                    with inv.cursor() as cur:
                        invalidate(cur, kind, fx)
                gate["go"].set()
                for t in threads.values():
                    t.join(30)
                calls = len(sms.sent) + len(mail.sent)
                recs = records(self.conn, fx)
                state = outbox_state(self.conn, fx["outbox"])
                with inv.cursor() as cur:
                    thaw(cur, kind)
                win = gate["winner"][0] if gate["winner"] else "-"
                hist[(ch, landing, kind, win)] += 1
                wall[ch] += time.monotonic() - t0
                problems = [p for p, bad in (
                    ("the race did not happen (no claim was held)",
                     not held),
                    ("a worker thread did not finish",
                     any(t.is_alive() for t in threads.values())),
                    (f"{len(gate['winner'])} claims",
                     len(gate["winner"]) != 1),
                    (f"{calls} provider calls", calls != 0),
                    (f"{recs} dispatch records", recs != 0),
                    ("a worker returned a send", any(
                        not isinstance(r, Exception)
                        for r in results.values())),
                    ("the fence executed the item", state == "executed"),
                ) if bad]
                if problems:
                    failed[(ch, landing, kind)] += 1
                    failures.append(f"trial {i} {ch} {landing} {kind} "
                                    f"(winner {win}): {'; '.join(problems)}")
        print(f"\nAC-2 — worker races: {len(plan)} trials "
              f"({RACE_TRIALS_PER_CHANNEL} per channel × {len(CHANNELS)}), "
              f"seed {RACE_SEED}, "
              + ", ".join(f"{ch} {wall[ch]:.1f} s" for ch in CHANNELS))
        print("interleaving histogram (channel, landing, invalidation, "
              "claim winner): trials")
        for key in sorted(hist):
            print(f"  {key}: {hist[key]}")
        print(f"failed trials: {len(failures)} — by (channel, landing, "
              f"invalidation): {dict(sorted(failed.items()))}")
        for line in failures[:20]:
            print("  " + line)
        self.assertEqual(failures, [], f"{len(failures)} of {len(plan)} "
                         f"trials reached a provider or left a dispatch "
                         f"record; first: {failures[:5]}")


    def test_e_the_DIGEST_rides_INSIDE_the_seal(self):
        """**THE SECOND HALF OF CURE 4, WITNESSED (round 3, door 5058's
        A2).** `run_send` holds the signed snapshot to the approval's
        `recipient_digest`; this holds the digest itself to the seal. Both
        rows are rewritten together, each past its INSERT-only trigger as
        the owner: the signed snapshot's set (one person swapped for the
        outsider) and the artifact's `recipient_digest`, recomputed to
        match it. The digest check then agrees with itself, and only
        `artifact_hash` covering the digest stands between the outsider and
        the wire: the send must refuse at the seal, before anything is
        minted.

        **ITS CEILING, STATED:** `artifact_hash` takes no key, so the same
        owner-level bypass could recompute `rendering_hash` as well, and
        then nothing in the code tells the forgery from a signature. What
        this proves is that the seal BINDS the digest; against an owner
        rewriting all three, the store's immutability triggers and the
        database's privileges are the defence, not this check."""
        for ch in CHANNELS:
            with self.subTest(channel=ch):
                fx = self._fresh(ch)
                traces, count = _swapped(self.conn, fx)
                past_trigger(self.conn, *SNAP_TRIGGER,
                             "UPDATE spine.impact_snapshots SET "
                             "inclusion_traces = %s, recipient_count = %s "
                             "WHERE tenant_id = %s AND snapshot_id = %s",
                             (traces, count, T1, fx["signed"]))
                with self.conn.cursor() as cur:
                    cur.execute("SELECT recipient_count, "
                                "inclusion_traces::text FROM "
                                "spine.impact_snapshots WHERE tenant_id = "
                                "%s AND snapshot_id = %s",
                                (T1, fx["signed"]))
                    forged = recipient_digest(*cur.fetchone())
                past_trigger(self.conn, "spine.approvals",
                             "approvals_insert_only",
                             "UPDATE spine.approvals SET artifact = "
                             "jsonb_set(artifact, '{recipient_digest}', "
                             "to_jsonb(%s::text)) WHERE tenant_id = %s "
                             "AND approval_id = %s",
                             (forged, T1, fx["approval"]))
                before = records(self.conn, fx)
                refusal, reached = attempt_send(self.conn, fx)
                self.assertNotIn(fx["outsider"][1], reached,
                                 "the outsider nobody signed for was "
                                 "reached: the seal does not cover the "
                                 "recipient digest")
                self.assertEqual(reached, [])
                self.assertEqual(records(self.conn, fx) - before, 0)
                self.assertIn("does not match its sealed rendering_hash",
                              refusal or "")


    def test_f_a_REISSUED_case_token_reads_LIVE_at_the_claim(self):
        """Cure 1 refuses a revoked approval; it must not refuse a ROTATED
        one. Revoke the case token and issue its replacement: the epoch is
        returned, pinning the new token alone (round 3, door 5058's A3)."""
        fx = self._fresh("sms")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.approval_tokens SET revoked_at = now() "
                        "WHERE tenant_id = %s AND token_id = %s",
                        (T1, fx["token"]))
        fresh = issue_token(self.conn, tenant_id=T1,
                            approval_id=fx["approval"], kind="case")
        epoch = current_epoch(self.conn, tenant_id=T1, notice_id=fx["notice"])
        self.assertEqual(epoch["approval"]["live_tokens"], [fresh],
                         "a revoke-and-reissue was read as a revocation, "
                         "or the reissued token is not the one pinned")


    def test_g_a_revoked_CASE_token_refuses_beside_a_live_POLICY_token(self):
        """The revocation fact is the CASE token's: a live
        `addition_policy` token authorizes later additions, never this
        send, so it must not keep a revoked approval alive (0064's two
        kinds; `verify_hold_epoch`'s same partition; door 5058's A3)."""
        fx = self._fresh("sms")
        issue_token(self.conn, tenant_id=T1, approval_id=fx["approval"],
                    kind="addition_policy", policy={
                        "criteria_version": "criteria/v1",
                        "tolerance_bands": {"members": 0},
                        "template": "ordinary.urgent",
                        "expiry": "2026-12-31",
                        "revocation": "the approver's word",
                        "approver_ref": SEAT})
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.approval_tokens SET revoked_at = now() "
                        "WHERE tenant_id = %s AND token_id = %s",
                        (T1, fx["token"]))
        with self.assertRaises(EpochStale, msg="a live POLICY token kept a "
                               "revoked CASE approval sendable") as caught:
            current_epoch(self.conn, tenant_id=T1, notice_id=fx["notice"])
        self.assertIn("REVOKED", str(caught.exception))


    def test_j_a_revoked_POLICY_token_is_not_a_revoked_approval(self):
        """**THE OTHER HALF OF THE CASE-ONLY RULE (door 5058's A1, round
        4).** `test_g` holds the live check to the case token; this holds
        the REVOKED check to it. An approval that never had a case token,
        beside a revoked `addition_policy` token, is never-tokenized, not
        revoked: the epoch is returned. Counting the policy token as the
        revocation would refuse a send nobody revoked."""
        fx = self._fresh("sms", case_token=False)
        policy = issue_token(self.conn, tenant_id=T1,
                             approval_id=fx["approval"],
                             kind="addition_policy", policy={
                                 "criteria_version": "criteria/v1",
                                 "tolerance_bands": {"members": 0},
                                 "template": "ordinary.urgent",
                                 "expiry": "2026-12-31",
                                 "revocation": "the approver's word",
                                 "approver_ref": SEAT})
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.approval_tokens SET revoked_at = now() "
                        "WHERE tenant_id = %s AND token_id = %s",
                        (T1, policy))
        epoch = current_epoch(self.conn, tenant_id=T1, notice_id=fx["notice"])
        self.assertEqual(epoch["approval"]["live_tokens"], [],
                         "the epoch should pin no live token: the case "
                         "token was never issued and the policy token is "
                         "revoked")


    def test_h_a_CHANGED_render_refuses_BEFORE_the_mint(self):
        """**CURE 3, OUTSIDE THE 54.** The notice's words move under the
        signature past the 0106 trigger (canon lock 3's "replaying an
        approval onto a changed notice fails at the worker"); the send must
        refuse at the seal BEFORE the dispatch transaction — no row, no
        move, no `notice.dispatched` — on both channels. No fork cell is in
        this test, so it can stand where the matrix cannot yet."""
        for ch in CHANNELS:
            with self.subTest(channel=ch):
                fx = self._fresh(ch)
                past_trigger(self.conn, "spine.notices",
                             "notices_content_sealed_after_approval",
                             "UPDATE spine.notices SET instruction = 'Use "
                             "the north entrance.' WHERE tenant_id = %s AND "
                             "notice_id = %s", (T1, fx["notice"]))
                before = records(self.conn, fx)
                refusal, reached = attempt_send(self.conn, fx)
                self.assertEqual(reached, [])
                self.assertEqual(records(self.conn, fx) - before, 0,
                                 "the broken seal refused only after the "
                                 "dispatch transaction minted its records")
                self.assertIn("another notice's signed content",
                              refusal or "")


    def test_i_a_REWRITTEN_signed_set_refuses_at_the_DIGEST(self):
        """**CURE 4's COMPARISON, OUTSIDE THE 54.** The signed snapshot is
        rewritten past its INSERT-only trigger — one person added, then one
        swapped under a constant count — and the approval's digest is left
        alone: `run_send` must refuse at the recipient digest before
        anything is minted, and the outsider is never reached."""
        for ch in CHANNELS:
            for label, rewrite in (("one added", _added),
                                   ("one swapped", _swapped)):
                with self.subTest(channel=ch, rewrite=label):
                    fx = self._fresh(ch)
                    traces, count = rewrite(self.conn, fx)
                    past_trigger(self.conn, *SNAP_TRIGGER,
                                 "UPDATE spine.impact_snapshots SET "
                                 "inclusion_traces = %s, recipient_count = "
                                 "%s WHERE tenant_id = %s AND snapshot_id "
                                 "= %s", (traces, count, T1, fx["signed"]))
                    before = records(self.conn, fx)
                    refusal, reached = attempt_send(self.conn, fx)
                    self.assertNotIn(fx["outsider"][1], reached,
                                     "the outsider nobody signed for was "
                                     "reached")
                    self.assertEqual(reached, [])
                    self.assertEqual(records(self.conn, fx) - before, 0)
                    self.assertIn("does not match the digest its approval "
                                  "sealed", refusal or "")


if __name__ == "__main__":
    unittest.main()
