"""Probe: what the answer route does with a token that is not UUID-shaped,
and with a UUID-shaped unknown one, on this worktree's code (fictional DB
container 4722 only)."""
import os, sys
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
    c = TestClient(app, raise_server_exceptions=False)
    for tok in ("not-a-uuid", "00000000-0000-4000-8000-00000000dead"):
        r = c.post(f"/n/{tok}/yes")
        print(f"POST /n/{tok}/yes -> {r.status_code} {r.content[:60]!r}")
finally:
    db_util.stop_db()
