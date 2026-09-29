"""Door 4688's drive of plan v2 AS AMENDED (SKIP LOCKED on both sides);
based on §1.3 (B1): the claimant lock and the reaper's
three statements, under READ COMMITTED, on shaped tables in a scratch database.
The SQL texts are the plan's, verbatim, with only the RETURNING/expiry detail of
the notice update trimmed. Fictional ids only. Every wait is bounded."""
import json, sys, threading, time, uuid
import psycopg

DSN = sys.argv[1]
T = "00000000-0000-4000-8000-000000004688"
GRACE = 30

SCHEMA = """
DROP SCHEMA IF EXISTS spine CASCADE;
CREATE SCHEMA spine;
CREATE TABLE spine.notices (tenant_id uuid NOT NULL, notice_id uuid PRIMARY KEY,
  state text NOT NULL, approval_id uuid);
CREATE TABLE spine.outbox (outbox_id uuid PRIMARY KEY, tenant_id uuid NOT NULL,
  side_effect_type text NOT NULL, payload_ref jsonb NOT NULL, state text NOT NULL,
  claimant text, claimed_at timestamptz, lease_expires_at timestamptz,
  claimed_epoch jsonb, attempt_count integer NOT NULL DEFAULT 0);
CREATE TABLE spine.delivery_projections (delivery_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL, notice_id uuid NOT NULL REFERENCES spine.notices (notice_id),
  recipient_ref text NOT NULL, channel text NOT NULL, state text NOT NULL,
  UNIQUE (tenant_id, notice_id, recipient_ref, channel));
CREATE TABLE spine.approval_tokens (tenant_id uuid, approval_id uuid, kind text,
  revoked_at timestamptz);
"""

EXECUTED_STRAND = """o.state = 'executed'
  AND o.lease_expires_at < now() - make_interval(secs => %(grace)s)
  AND EXISTS (SELECT 1 FROM spine.notices n
              WHERE n.tenant_id = o.tenant_id
                AND n.notice_id::text = o.payload_ref->>'notice_id'
                AND n.state = 'approved'
                AND NOT EXISTS (SELECT 1 FROM spine.delivery_projections d
                                WHERE d.tenant_id = n.tenant_id AND d.notice_id = n.notice_id)
                AND NOT (EXISTS (SELECT 1 FROM spine.approval_tokens t
                                 WHERE t.tenant_id = n.tenant_id AND t.approval_id = n.approval_id
                                   AND t.kind = 'case' AND t.revoked_at IS NOT NULL)
                         AND NOT EXISTS (SELECT 1 FROM spine.approval_tokens t
                                 WHERE t.tenant_id = n.tenant_id AND t.approval_id = n.approval_id
                                   AND t.kind = 'case' AND t.revoked_at IS NULL)))"""
STMT0 = ("SELECT o.outbox_id, o.state FROM spine.outbox o "
         "WHERE o.tenant_id = %(t)s AND o.side_effect_type = 'notice.dispatch' "
         "AND ((o.state = 'claimed' AND o.lease_expires_at < now() - make_interval(secs => %(grace)s)) "
         "OR (" + EXECUTED_STRAND + ")) ORDER BY o.outbox_id")
STMT1 = ("SELECT 1 FROM spine.outbox o WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s "
         "AND o.state = 'executed' FOR UPDATE")
STMT1_SKIP = STMT1 + " SKIP LOCKED"
STMT2 = ("SELECT 1 FROM spine.outbox o WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s AND "
         + EXECUTED_STRAND)
STMT3 = ("UPDATE spine.outbox SET state = 'pending', claimant = NULL, claimed_at = NULL, "
         "lease_expires_at = NULL, claimed_epoch = NULL, attempt_count = attempt_count + 1 "
         "WHERE tenant_id = %(t)s AND outbox_id = %(o)s AND state = 'executed'")
MERGED = STMT2 + " FOR UPDATE"   # sigma-B1-2: statements 1 and 2 as one
CLAIMANT_LOCK = ("SELECT o.outbox_id FROM spine.outbox o "
                 "WHERE o.tenant_id = %s AND o.outbox_id = %s "
                 "AND o.side_effect_type = 'notice.dispatch' "
                 "AND o.state = 'executed' AND o.claimant = %s FOR UPDATE")
NOTICE_CAS = ("UPDATE spine.notices SET state = 'dispatching' "
              "WHERE tenant_id = %s AND notice_id = %s AND state = 'approved'")
MINT = ("INSERT INTO spine.delivery_projections (tenant_id, notice_id, recipient_ref, "
        "channel, state) VALUES (%s, %s, 'loop-okafor', 'sms', 'queued')")
CLAIM = ("UPDATE spine.outbox SET state = 'claimed', claimant = %s, claimed_at = now(), "
         "lease_expires_at = now() + make_interval(secs => 60), claimed_epoch = '{}' "
         "WHERE tenant_id = %s AND outbox_id = %s AND state = 'pending'")
FENCE = ("UPDATE spine.outbox o SET state = 'executed' WHERE o.tenant_id = %s "
         "AND o.outbox_id = %s AND o.state = 'claimed' AND o.claimant = %s "
         "AND o.lease_expires_at > now()")

def conn(autocommit=False):
    c = psycopg.connect(DSN, autocommit=autocommit)
    with c.cursor() as cur:
        cur.execute("SET lock_timeout = '20s'")
        cur.execute("SET statement_timeout = '30s'")
    if not autocommit:
        c.commit()
    return c

def fresh():
    n, o, a = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
    with conn(True) as c, c.cursor() as cur:
        cur.execute("TRUNCATE spine.delivery_projections, spine.outbox, spine.approval_tokens, spine.notices")
        cur.execute("INSERT INTO spine.notices VALUES (%s,%s,'approved',%s)", (T, n, a))
        cur.execute("INSERT INTO spine.outbox (outbox_id, tenant_id, side_effect_type, payload_ref, "
                    "state, claimant, claimed_at, lease_expires_at, claimed_epoch) VALUES "
                    "(%s,%s,'notice.dispatch',%s,'executed','fictional-w1',now()-interval '120 s',"
                    "now()-interval '60 s','{}')", (o, T, json.dumps({"notice_id": n})))
    return n, o

def final(n, o):
    with conn(True) as c, c.cursor() as cur:
        cur.execute("SELECT state, claimant, attempt_count FROM spine.outbox WHERE outbox_id=%s", (o,))
        item = cur.fetchone()
        cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s", (n,))
        nst = cur.fetchone()[0]
        cur.execute("SELECT count(*) FROM spine.delivery_projections WHERE notice_id=%s", (n,))
        rows = cur.fetchone()[0]
    return {"item": list(item), "notice": nst, "rows": rows}

def q(c, sql, params):
    with c.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall() if cur.description else cur.rowcount

class Bg:
    """One statement on its own connection in a thread; the main thread
    observes whether that backend is waiting on a lock (pg_stat_activity)."""
    def __init__(self, c, sql, params):
        self.c, self.result, self.error = c, None, None
        self.pid = c.info.backend_pid
        def run():
            try:
                self.result = q(c, sql, params)
            except Exception as exc:  # recorded, never swallowed
                self.error = f"{type(exc).__name__}: {exc}"
        self.t = threading.Thread(target=run)
        self.t.start()
    def waited_on_lock(self, bound=10.0):
        deadline = time.monotonic() + bound
        with conn(True) as m, m.cursor() as cur:
            while time.monotonic() < deadline:
                cur.execute("SELECT wait_event_type, wait_event, state FROM pg_stat_activity "
                            "WHERE pid = %s", (self.pid,))
                row = cur.fetchone()
                if row and row[0] == "Lock":
                    return list(row)
                if not self.t.is_alive():
                    return None
                time.sleep(0.02)
        return None
    def join(self, bound=25.0):
        self.t.join(bound)
        if self.t.is_alive():
            raise SystemExit("bound reached: a background statement did not finish in 25 s")
        return self.result, self.error


P = lambda o: {"t": T, "o": o, "grace": GRACE}
CLAIMANT_LOCK_SKIP = CLAIMANT_LOCK + " SKIP LOCKED"
MERGED_SKIP_DELAYED = (STMT2 + " AND pg_sleep(2) IS NOT NULL FOR UPDATE SKIP LOCKED")
LISTED = ("SELECT o.outbox_id, o.state, o.attempt_count FROM spine.outbox o "
          "JOIN spine.notices n ON n.tenant_id = o.tenant_id "
          "AND n.notice_id::text = o.payload_ref->>'notice_id' "
          "WHERE o.tenant_id = %(t)s AND o.side_effect_type = 'notice.dispatch' "
          "AND o.state IN ('pending','claimed','executed') AND n.state = 'approved' "
          "AND (o.attempt_count >= 3 OR (n.expiry IS NOT NULL AND n.expiry <= now()))")

def add_expiry_column():
    with conn(True) as c, c.cursor() as cur:
        cur.execute("ALTER TABLE spine.notices ADD COLUMN IF NOT EXISTS expiry timestamptz")

def age(o, secs=120):
    with conn(True) as c, c.cursor() as cur:
        cur.execute("UPDATE spine.outbox SET lease_expires_at = now() - make_interval(secs => %s) "
                    "WHERE outbox_id = %s", (secs, o))

def b1_claimant_skips_a_resetting_reaper():
    n, o = fresh()
    r, c = conn(), conn()
    out = {"r_stmt1": q(r, STMT1_SKIP, P(o))}
    t0 = time.monotonic()
    out["claimant_lock_skip"] = q(c, CLAIMANT_LOCK_SKIP, (T, o, "fictional-w1"))
    out["claimant_seconds"] = round(time.monotonic() - t0, 3)
    c.rollback()
    out["r_stmt2"] = q(r, STMT2, P(o)); out["r_stmt3"] = q(r, STMT3, P(o)); r.commit()
    out["final"] = final(n, o)
    r.close(); c.close()
    return out

def b2_s5_double_race_both_skip():
    n, o = fresh()
    r1, r2, f, r3, g = conn(), conn(), conn(True), conn(), conn(True)
    out = {"r2_stmt0_before_reset": len(q(r2, STMT0, {"t": T, "grace": GRACE}))}
    r2.commit()
    out["r1"] = [q(r1, STMT1_SKIP, P(o)), q(r1, STMT2, P(o)), q(r1, STMT3, P(o))]; r1.commit()
    out["fresh_claim"] = q(f, CLAIM, ("fictional-w3", T, o))
    out["fresh_fence"] = q(f, FENCE, (T, o, "fictional-w3"))
    out["r2_stmt1_skip"] = q(r2, STMT1_SKIP, P(o))            # r2 holds the fresh item
    fc = conn(); t0 = time.monotonic()
    out["fresh_claimant_lock_skip"] = q(fc, CLAIMANT_LOCK_SKIP, (T, o, "fictional-w3"))
    out["fresh_claimant_seconds"] = round(time.monotonic() - t0, 3)
    fc.rollback()                                               # EpochStale: nothing minted
    out["r2_stmt2"] = q(r2, STMT2, P(o)); r2.commit()           # fresh lease: spared
    out["after_the_race"] = final(n, o)
    age(o)                                                      # lease + grace pass (fixture)
    out["r3"] = [len(q(r3, STMT0, {"t": T, "grace": GRACE})), q(r3, STMT1_SKIP, P(o)),
                 q(r3, STMT2, P(o)), q(r3, STMT3, P(o))]; r3.commit()
    out["g_claim"] = q(g, CLAIM, ("fictional-w4", T, o))
    out["g_fence"] = q(g, FENCE, (T, o, "fictional-w4"))
    gc = conn()
    out["g_lock"] = q(gc, CLAIMANT_LOCK_SKIP, (T, o, "fictional-w4"))
    out["g_cas"] = q(gc, NOTICE_CAS, (T, n)); out["g_mint"] = q(gc, MINT, (T, n)); gc.commit()
    out["final"] = final(n, o)
    for x in (r1, r2, f, r3, g, fc, gc):
        x.close()
    return out

def b3_reaper_skips_a_claimant_past_its_notice_update():
    n, o = fresh()
    r, c = conn(), conn()
    out = {"claimant_lock": q(c, CLAIMANT_LOCK_SKIP, (T, o, "fictional-w1")),
           "notice_cas": q(c, NOTICE_CAS, (T, n)), "mint": q(c, MINT, (T, n))}
    t0 = time.monotonic()
    out["r_stmt0"] = len(q(r, STMT0, {"t": T, "grace": GRACE}))
    out["r_stmt1_skip"] = q(r, STMT1_SKIP, P(o))
    out["r_seconds"] = round(time.monotonic() - t0, 3)
    r.rollback(); c.commit()
    out["next_pass_stmt0"] = len(q(r, STMT0, {"t": T, "grace": GRACE})); r.rollback()
    out["final"] = final(n, o)
    r.close(); c.close()
    return out

def b4_two_reapers_skip():
    n, o = fresh()
    r1, r2 = conn(), conn()
    out = {"r1_stmt1": q(r1, STMT1_SKIP, P(o))}
    t0 = time.monotonic()
    out["r2_stmt1_skip"] = q(r2, STMT1_SKIP, P(o)); out["r2_seconds"] = round(time.monotonic() - t0, 3)
    r2.rollback()
    out["r1_rest"] = [q(r1, STMT2, P(o)), q(r1, STMT3, P(o))]; r1.commit()
    out["final"] = final(n, o)
    r1.close(); r2.close()
    return out

def b5_commit_between_stmt0_and_stmt1(drop_stmt2):
    n, o = fresh()
    r, c = conn(), conn()
    out = {"r_stmt0": len(q(r, STMT0, {"t": T, "grace": GRACE}))}
    r.commit()
    out["claimant_lock"] = q(c, CLAIMANT_LOCK_SKIP, (T, o, "fictional-w1"))
    out["notice_cas"] = q(c, NOTICE_CAS, (T, n)); out["mint"] = q(c, MINT, (T, n)); c.commit()
    out["r_stmt1_skip"] = q(r, STMT1_SKIP, P(o))
    if not drop_stmt2:
        out["r_stmt2"] = q(r, STMT2, P(o))
    if drop_stmt2 or out["r_stmt2"]:
        out["r_stmt3"] = q(r, STMT3, P(o))
    r.commit()
    out["final"] = final(n, o)
    r.close(); c.close()
    return out

def b6_merged_skip_locked_with_the_commit_placed_inside_it():
    n, o = fresh()
    r, c = conn(), conn()
    out = {"claimant_lock": q(c, CLAIMANT_LOCK_SKIP, (T, o, "fictional-w1"))}
    bg = Bg(r, MERGED_SKIP_DELAYED, P(o))       # snapshot + subqueries, then a 2-s sleep, then the lock
    time.sleep(0.5)
    out["notice_cas"] = q(c, NOTICE_CAS, (T, n)); out["mint"] = q(c, MINT, (T, n)); c.commit()
    out["merged"], out["merged_error"] = bg.join()
    if out["merged"]:
        out["stmt3"] = q(r, STMT3, P(o))
    r.commit()
    out["final"] = final(n, o)
    r.close(); c.close()
    return out

def b7_frozen_claimant_bounded_only_by_the_server():
    add_expiry_column()
    n, o = fresh()
    c = conn()
    with c.cursor() as cur:
        cur.execute("SET idle_in_transaction_session_timeout = '3s'")
    c.commit()
    out = {"claimant_lock": q(c, CLAIMANT_LOCK_SKIP, (T, o, "fictional-w1"))}   # then it "freezes"
    passes = []
    for _ in range(2):
        r = conn()
        passes.append({"stmt0": len(q(r, STMT0, {"t": T, "grace": GRACE})),
                       "stmt1_skip": q(r, STMT1_SKIP, P(o))})
        r.rollback(); r.close()
    out["reaper_passes_while_held"] = passes
    with conn(True) as m, m.cursor() as cur:
        cur.execute(LISTED, {"t": T}); out["listed_by_the_read_while_held"] = len(cur.fetchall())
    deadline = time.monotonic() + 15
    with conn(True) as m, m.cursor() as cur:
        while time.monotonic() < deadline:
            cur.execute("SELECT count(*) FROM pg_stat_activity WHERE pid = %s", (c.info.backend_pid,))
            if cur.fetchone()[0] == 0:
                break
            time.sleep(0.2)
    out["server_ended_the_idle_transaction"] = time.monotonic() < deadline
    r = conn()
    out["reaper_after"] = [q(r, STMT1_SKIP, P(o)), q(r, STMT2, P(o)), q(r, STMT3, P(o))]; r.commit(); r.close()
    try:
        c.close()
    except Exception:
        pass
    out["final"] = final(n, o)
    return out

deadline = time.monotonic() + 60
while True:
    try:
        with psycopg.connect(DSN, autocommit=True) as c0, c0.cursor() as cur:
            cur.execute("SHOW server_version"); version = cur.fetchone()[0]
            cur.execute("SHOW default_transaction_isolation"); iso = cur.fetchone()[0]
            cur.execute(SCHEMA)
        break
    except psycopg.OperationalError:
        if time.monotonic() > deadline:
            raise SystemExit("bound reached: the scratch server did not accept a connection in 60 s")
        time.sleep(0.5)
print(json.dumps({"server_version": version, "isolation": iso}))
for name, fn in [("B1 the claimant skips a reaper that holds the item and resets it", b1_claimant_skips_a_resetting_reaper),
                 ("B2 the S5 double race, both sides skipping, then the later reset and one send", b2_s5_double_race_both_skip),
                 ("B3 the reaper skips a claimant past its notice update (uncommitted)", b3_reaper_skips_a_claimant_past_its_notice_update),
                 ("B4 two reapers, the second skips", b4_two_reapers_skip),
                 ("B5 I-B1c: the claimant commits between statement 0 and statement 1", lambda: b5_commit_between_stmt0_and_stmt1(False)),
                 ("B5s sigma-B1-3 under SKIP LOCKED: statement 2 dropped", lambda: b5_commit_between_stmt0_and_stmt1(True)),
                 ("B6 statements 1 and 2 merged WITH SKIP LOCKED, the commit placed by pg_sleep inside it", b6_merged_skip_locked_with_the_commit_placed_inside_it),
                 ("B7 a claimant that never lets go: the reaper skips each pass; only the server's idle-in-transaction timeout ends it", b7_frozen_claimant_bounded_only_by_the_server)]:
    print(name + " :: " + json.dumps(fn(), default=str))
print("DRIVE COMPLETE: 8 scenarios")
