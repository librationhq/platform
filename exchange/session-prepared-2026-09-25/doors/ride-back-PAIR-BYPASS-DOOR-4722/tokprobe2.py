"""Probe 2: the same two posts with server exceptions raised, naming the
exception type and the last product frame (fictional DB container 4722)."""
import os, sys, traceback
WT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wt")
sys.path.insert(0, WT)
os.environ["SPINE_TEST_WORKER"] = "4722"
from packages.spine.tests import db_util
db_util.start_db()
try:
    os.environ["SPINE_DATABASE_URL"] = db_util.DSN
    os.environ["SPINE_TENANT_ID"] = db_util.TENANT
    os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
    from fastapi.testclient import TestClient
    from packages.spine.api.app import app
    c = TestClient(app, raise_server_exceptions=True)
    for tok in ("not-a-uuid", "00000000-0000-4000-8000-00000000dead"):
        try:
            r = c.post(f"/n/{tok}/yes")
        except Exception as exc:
            frames = [f for f in traceback.extract_tb(exc.__traceback__)
                      if "/packages/spine/" in f.filename]
            last = frames[-1]
            where = last.filename.split("/packages/spine/")[1]
            print(f"POST /n/{tok}/yes -> raised "
                  f"{type(exc).__module__}.{type(exc).__name__} "
                  f"at {where}:{last.lineno}: {last.line}")
            continue
        print(f"POST /n/{tok}/yes -> {r.status_code} {r.content[:60]!r}")
finally:
    db_util.stop_db()
