"""Fictional runtime-role characterization; no product or deployment edits.

The one disposable database alone gets LOGIN on spine_app and, in a separate
candidate leg, a role membership. It is deleted with its owned volume afterward.
Exit zero means the instrument completed, never that the platform is qualified.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import psycopg
from fastapi.testclient import TestClient
from packages.spine.api.app import app
from packages.spine.console.queue import read_queue
from packages.spine.notify.draft import assess_and_draft
from packages.spine.tests import db_util
from packages.spine.tests.test_console import ConsoleReadPathTest
from packages.spine.tests.test_send_worker import FakeAdapter, SendWorker, T1
from packages.spine.worker import _connect, beat

OUT = Path(__file__).resolve().parent / os.environ.get("SPINE_ROLE_PROBE_RUN", "run-02")
RESULTS = {}


def save():
    OUT.mkdir(exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(RESULTS, indent=2, default=str) + "\n")


def attempt(fn):
    try:
        return {"ok": True, "value": fn()}
    except Exception as exc:
        return {"ok": False, "type": type(exc).__name__,
                "sqlstate": getattr(exc, "sqlstate", None), "error": str(exc)}


def sql(conn, query, args=()):
    with conn.cursor() as cur:
        cur.execute(query, args)
        return cur.fetchall() if cur.description else {"rowcount": cur.rowcount}


def identity(conn):
    return sql(conn, "SELECT session_user, current_user, r.rolsuper, "
               "r.rolbypassrls, r.rolcanlogin, "
               "pg_has_role(current_user,'spine_console_reader','SET') "
               "FROM pg_roles r WHERE r.rolname=current_user")


def seed_draft(admin, sfx):
    # Fixture freshness comes from the database's clock, with a past margin.
    # Run 01 used host time and the invariant correctly refused clock skew.
    now = sql(admin, "SELECT clock_timestamp() - interval '2 minutes'")[0][0]
    card = sql(admin, "INSERT INTO spine.cards (tenant_id,base) "
               "VALUES (%s,'triaged') RETURNING card_id", (T1,))[0][0]
    space = f"space-d1-{sfx}"
    for i in range(3):
        ref = f"role-probe-{sfx}-{i}"
        sql(admin, "INSERT INTO spine.memberships (tenant_id,member_ref,entity_ref,"
            "relation,valid_from,source,as_of,mirrored_at) VALUES "
            "(%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
            (T1, ref, space, now-timedelta(days=1), now, now))
        sql(admin, "INSERT INTO spine.member_contacts (tenant_id,member_ref,channel,"
            "endpoint,source,as_of,mirrored_at) VALUES "
            "(%s,%s,'sms',%s,'sis.contacts',%s,%s)",
            (T1, ref, f"+15550100{i}", now, now))
    # This is privileged fixture preparation, NOT evidence of integrated routing.
    drafted = assess_and_draft(admin, tenant_id=T1, card_id=str(card),
                entities=[space], owner_ref="ops-lead", now=now)
    return str(card), drafted["notice_id"]


def http(client, method, path, **kwargs):
    def perform():
        response = client.request(method, path, **kwargs)
        try:
            body = response.json()
        except ValueError:
            body = {"non_json": True}
        return {"status": response.status_code, "body": body}
    return attempt(perform)


def run_leg(name, dsn, sfx, admin, foreign, shielded):
    os.environ["SPINE_DATABASE_URL"] = dsn
    os.environ["SPINE_TENANT_ID"] = T1
    os.environ["SPINE_SESSION_SECRET"] = "fictional-runtime-role-probe-only"
    card, notice = seed_draft(admin, sfx)
    leg = {"fixture_card": card, "fixture_notice": notice, "http": {}}
    RESULTS[name] = leg
    with TestClient(app) as client:
        h = leg["http"]
        h["ledger_without_session"] = http(client, "GET", f"/api/console/cards/{card}/ledger")
        h["intake"] = http(client, "POST", "/api/reports", json={
            "content_text": f"The elevator is out in fictional Runtime Hall {name}.",
            "reporter_ref": "runtime-probe@example.edu"})
        h["login"] = http(client, "POST", "/api/console/session/login",
                            json={"handle": "dean-rivera", "password": "meridian-sandbox"})
        for key, path in {
            "whoami": "/api/console/session/whoami",
            "queue": "/api/console/queue",
            "evidence": f"/api/console/cards/{shielded}/evidence",
            "foreign_evidence": f"/api/console/cards/{foreign}/evidence",
            "notices": f"/api/console/cards/{card}/notices",
            "review": f"/api/console/notices/{notice}/approval-review",
            "health": "/api/console/health",
        }.items():
            h[key] = http(client, "GET", path)
        review = h["review"].get("value", {}).get("body", {})
        if "commitment" in review:
            h["approve"] = http(client, "POST", f"/api/console/notices/{notice}/approve",
                json={"reason": "Fictional runtime qualification rehearsal.",
                      "review_commitment": review["commitment"]})
        else:
            h["approve"] = {"not_run": "review did not return a commitment"}
        adapter = FakeAdapter()
        with _connect(dsn, T1) as runtime:
            leg["identity"] = identity(runtime)
            leg["worker_beat"] = attempt(lambda: beat(runtime, tenant_id=T1,
                    adapter=adapter, claimant=f"fictional-role-{name}"))
        leg["fake_provider_accepts_this_beat"] = len(adapter.sent)
        leg["notice_state"] = sql(admin, "SELECT state FROM spine.notices WHERE notice_id=%s", (notice,))
        leg["deliveries"] = sql(admin, "SELECT state,count(*) FROM spine.delivery_projections "
                "WHERE notice_id=%s GROUP BY state ORDER BY state", (notice,))
        h["ledger_after_worker"] = http(client, "GET", f"/api/console/cards/{card}/ledger")
    save()


def boundaries(name, dsn, admin, foreign, own, shielded):
    out = {}
    RESULTS[name] = out
    with _connect(dsn, T1) as conn:
        out["identity_before"] = identity(conn)
        out["own_card"] = sql(conn, "SELECT card_id FROM spine.cards WHERE card_id=%s", (own,))
        out["foreign_card"] = sql(conn, "SELECT card_id FROM spine.cards WHERE card_id=%s", (foreign,))
        out["admin_foreign_control"] = sql(admin, "SELECT card_id FROM spine.cards WHERE card_id=%s", (foreign,))
        out["foreign_insert"] = attempt(lambda: sql(conn,
                "INSERT INTO spine.cards (tenant_id) VALUES (%s)", (T2,)))
        out["queue"] = attempt(lambda: read_queue(conn, tenant_id=T1).model_dump(mode="json"))
        out["identity_after_queue"] = identity(conn)
        out["post_queue_write"] = attempt(lambda: sql(conn,
                "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id", (T1,)))
        for key, query in {
            "reader_reporter_ref": "SELECT reporter_ref FROM spine.reports LIMIT 1",
            "reader_raw_content": "SELECT content_text FROM spine.reports LIMIT 1",
            "reader_base_card": "SELECT card_id FROM spine.cards LIMIT 1",
            "reader_queue": "SELECT card_id,content_withheld,content_text FROM console.queue",
        }.items():
            def reduced(q=query):
                with conn.transaction():
                    sql(conn, "SET LOCAL ROLE spine_console_reader")
                    return sql(conn, q)
            out[key] = attempt(reduced)
        out["identity_after_error"] = identity(conn)
        out["reader_visible_relations"] = sql(conn, "SELECT DISTINCT n.nspname,c.relname "
            "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace "
            "JOIN pg_attribute a ON a.attrelid=c.oid AND a.attnum>0 AND NOT a.attisdropped "
            "WHERE n.nspname NOT IN ('pg_catalog','information_schema') "
            "AND n.nspname NOT LIKE 'pg_toast%%' AND c.relkind IN ('r','v','m','p') "
            "AND has_column_privilege('spine_console_reader',c.oid,a.attnum,'SELECT') "
            "ORDER BY n.nspname,c.relname")
    save()


if __name__ == "__main__":
    if db_util.WORKER != 24141:
        raise SystemExit("This capture owns only worker 24141; use the declared identity.")
    OUT.mkdir(exist_ok=False)
    names = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}"],
                           capture_output=True, text=True, check=True).stdout.splitlines()
    if db_util.CONTAINER in names:
        raise SystemExit("Refusing an already existing fixture container.")
    paths = sorted(set((ROOT / "packages/spine").rglob("*.py")) |
                   set((ROOT / "db/migrations").glob("*.sql")))
    (OUT / "source-manifest.json").write_text(json.dumps({str(p.relative_to(ROOT)):
        hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}, indent=2) + "\n")
    RESULTS["scope"] = {"worker": db_util.WORKER, "container": db_util.CONTAINER,
        "login_change": "Disposable DB only: ALTER spine_app LOGIN with a fictional credential",
        "candidate_change": "Disposable DB only: GRANT spine_console_reader TO spine_app WITH INHERIT FALSE, SET TRUE",
        "unconfigured": ["understanding/model", "calendar routing/pages", "TSA anchoring"],
        "provider": "FakeAdapter in process; no provider traffic or carrier-delivery evidence"}
    try:
        SendWorker.setUpClass()
        admin = SendWorker.conn
        T2 = "00000000-0000-4000-8000-000000002414"
        sql(admin, "INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic) "
                   "VALUES (%s,'runtime-other','Fictional Runtime Other',true)", (T2,))
        seed = lambda tenant, text, **kw: ConsoleReadPathTest._seed(
            SendWorker, tenant, text, priority="normal", **kw)
        own = seed(T1, "Fictional own campus ordinary report.")
        shielded = seed(T1, "Fictional protected report.", shield="elevated")
        foreign = seed(T2, "Fictional foreign campus report.")
        sql(admin, "SELECT set_config('app.tenant_id',%s,false)", (T1,))
        sql(admin, "ALTER ROLE spine_app LOGIN PASSWORD 'fictional-runtime-only'")
        app_dsn = f"postgresql://spine_app:fictional-runtime-only@127.0.0.1:{db_util.PORT}/postgres"
        run_leg("postgres_control", db_util.DSN, "ok", admin, foreign, shielded)
        run_leg("restricted_shipped_grants", app_dsn, "byt", admin, foreign, shielded)
        boundaries("before_candidate", app_dsn, admin, foreign, own, shielded)
        sql(admin, "GRANT spine_console_reader TO spine_app WITH INHERIT FALSE, SET TRUE")
        RESULTS["candidate_membership"] = sql(admin, "SELECT r.rolname,m.rolname,a.inherit_option," 
            "a.set_option,a.admin_option FROM pg_auth_members a JOIN pg_roles r ON r.oid=a.roleid "
            "JOIN pg_roles m ON m.oid=a.member WHERE m.rolname='spine_app'")
        run_leg("restricted_candidate_membership", app_dsn, "leg", admin, foreign, shielded)
        boundaries("after_candidate", app_dsn, admin, foreign, own, shielded)
        RESULTS["completed"] = True
    except Exception as exc:
        RESULTS["instrument_failure"] = {"type": type(exc).__name__, "error": str(exc)}
        raise
    finally:
        if hasattr(SendWorker, "conn"):
            SendWorker.conn.close()
        db_util.stop_db()
        RESULTS["container_present_after_cleanup"] = db_util.CONTAINER in subprocess.run(
            ["docker", "ps", "-a", "--format", "{{.Names}}"], check=True,
            capture_output=True, text=True).stdout.splitlines()
        save()
    print(json.dumps({"completed": RESULTS.get("completed"),
                      "capture": str(OUT / "results.json")}), flush=True)
