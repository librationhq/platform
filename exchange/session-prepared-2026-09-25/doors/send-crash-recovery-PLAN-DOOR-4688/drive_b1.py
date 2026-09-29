"""Door 4688's drive of plan v2 §1.3 (B1): the claimant lock and the reaper's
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
log = {}

def s1_reaper_first():
    n, o = fresh()
    r, c = conn(), conn()
    out = {"stmt0": [list(x) for x in q(r, STMT0, {"t": T, "grace": GRACE})]}
    r.commit()
    out["stmt1"] = q(r, STMT1, P(o)); out["stmt2"] = q(r, STMT2, P(o)); out["stmt3"] = q(r, STMT3, P(o))
    bg = Bg(c, CLAIMANT_LOCK, (T, o, "fictional-w1"))
    out["claimant_waited"] = bg.waited_on_lock()
    r.commit()
    out["claimant_lock"], out["claimant_error"] = bg.join()
    c.rollback()
    out["final"] = final(n, o)
    r.close(); c.close()
    return out

def s2_claimant_first(notice_updated_before_reaper):
    n, o = fresh()
    r, c = conn(), conn()
    out = {"claimant_lock": q(c, CLAIMANT_LOCK, (T, o, "fictional-w1"))}
    if notice_updated_before_reaper:
        out["notice_cas"] = q(c, NOTICE_CAS, (T, n)); out["mint"] = q(c, MINT, (T, n))
    bg = Bg(r, STMT1, P(o))
    out["reaper_waited"] = bg.waited_on_lock()
    if not notice_updated_before_reaper:
        out["notice_cas"] = q(c, NOTICE_CAS, (T, n)); out["mint"] = q(c, MINT, (T, n))
    c.commit()
    out["stmt1"], out["stmt1_error"] = bg.join()
    out["stmt2"] = q(r, STMT2, P(o))
    if out["stmt2"]:
        out["stmt3"] = q(r, STMT3, P(o))
    r.commit()
    out["final"] = final(n, o)
    r.close(); c.close()
    return out

def s3_sigma(kind):
    n, o = fresh()
    r, c = conn(), conn()
    out = {"claimant_lock": q(c, CLAIMANT_LOCK, (T, o, "fictional-w1"))}
    bg = Bg(r, MERGED if kind == "merged" else STMT1, P(o))
    out["reaper_waited"] = bg.waited_on_lock()
    out["notice_cas"] = q(c, NOTICE_CAS, (T, n)); out["mint"] = q(c, MINT, (T, n))
    c.commit()
    out["reaper_first_stmt"], out["error"] = bg.join()
    if out["reaper_first_stmt"]:
        out["stmt3"] = q(r, STMT3, P(o))
    r.commit()
    out["final"] = final(n, o)
    r.close(); c.close()
    return out

def s4_two_reapers():
    n, o = fresh()
    r1, r2 = conn(), conn()
    out = {"r1_stmt1": q(r1, STMT1, P(o)), "r1_stmt2": q(r1, STMT2, P(o)), "r1_stmt3": q(r1, STMT3, P(o))}
    bg = Bg(r2, STMT1, P(o))
    out["r2_waited"] = bg.waited_on_lock()
    r1.commit()
    out["r2_stmt1"], out["r2_error"] = bg.join()
    r2.rollback()
    out["final"] = final(n, o)
    r1.close(); r2.close()
    return out

def s5_fresh_claimant():
    n, o = fresh()
    r1, r2, f, stale = conn(), conn(), conn(True), conn()
    out = {"r2_stmt0_before_reset": [list(x) for x in q(r2, STMT0, {"t": T, "grace": GRACE})]}
    r2.commit()
    out["r1"] = [q(r1, STMT1, P(o)), q(r1, STMT2, P(o)), q(r1, STMT3, P(o))]
    r1.commit()
    out["fresh_claim"] = q(f, CLAIM, ("fictional-w3", T, o))
    out["fresh_fence"] = q(f, FENCE, (T, o, "fictional-w3"))
    out["r2_stmt1"] = q(r2, STMT1, P(o))
    fc = conn()
    bg = Bg(fc, CLAIMANT_LOCK, (T, o, "fictional-w3"))
    out["fresh_claimant_waited_on_r2"] = bg.waited_on_lock()
    out["r2_stmt2"] = q(r2, STMT2, P(o))
    r2.commit()
    out["fresh_claimant_lock"], out["fresh_error"] = bg.join()
    out["stale_w1_lock"] = q(stale, CLAIMANT_LOCK, (T, o, "fictional-w1"))
    stale.rollback()
    out["fresh_notice_cas"] = q(fc, NOTICE_CAS, (T, n)); out["fresh_mint"] = q(fc, MINT, (T, n))
    fc.commit()
    out["final"] = final(n, o)
    for x in (r1, r2, f, stale, fc):
        x.close()
    return out

def s6_claimant_rolls_back():
    n, o = fresh()
    r, c = conn(), conn()
    out = {"claimant_lock": q(c, CLAIMANT_LOCK, (T, o, "fictional-w1"))}
    bg = Bg(r, STMT1, P(o))
    out["reaper_waited"] = bg.waited_on_lock()
    c.rollback()
    out["stmt1"], out["stmt1_error"] = bg.join()
    out["stmt2"] = q(r, STMT2, P(o))
    out["stmt3"] = q(r, STMT3, P(o)) if out["stmt2"] else None
    r.commit()
    out["final"] = final(n, o)
    r.close(); c.close()
    return out

def s7_skip_locked():
    n, o = fresh()
    r, c = conn(), conn()
    out = {"claimant_lock": q(c, CLAIMANT_LOCK, (T, o, "fictional-w1"))}
    t0 = time.monotonic()
    out["stmt1_skip_locked"] = q(r, STMT1_SKIP, P(o))
    out["stmt1_seconds"] = round(time.monotonic() - t0, 3)
    r.rollback(); c.rollback()
    out["final"] = final(n, o)
    r.close(); c.close()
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
for name, fn in [("S1 reaper locks first", s1_reaper_first),
                 ("S2 claimant holds the item, notice not yet updated", lambda: s2_claimant_first(False)),
                 ("S2b claimant holds the item, notice updated and row minted (uncommitted)", lambda: s2_claimant_first(True)),
                 ("S3 sigma-B1-2 statements 1 and 2 merged", lambda: s3_sigma("merged")),
                 ("S3b sigma-B1-3 statement 2 dropped", lambda: s3_sigma("drop2")),
                 ("S4 two reapers", s4_two_reapers),
                 ("S5 a reaper and a fresh claimant of the reset item", s5_fresh_claimant),
                 ("S6 claimant rolls back after its lock", s6_claimant_rolls_back),
                 ("S7 statement 1 with SKIP LOCKED while the claimant holds the item", s7_skip_locked)]:
    print(name + " :: " + json.dumps(fn(), default=str))
print("DRIVE COMPLETE: 9 scenarios")
