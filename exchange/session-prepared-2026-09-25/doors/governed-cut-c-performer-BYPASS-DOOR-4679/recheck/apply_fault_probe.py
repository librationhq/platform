"""Scratch-only: insert DOOR 4679's COMMIT-fault probe into the scratch worktree's handoff.py."""
import sys
p = sys.argv[1]
s = open(p).read()
helper = '''

def _door4679_fault(cur, site):  # DOOR 4679 σ PROBE — scratch worktree only, never product
    import os
    mode = os.environ.get("DOOR4679_FAULT", "")
    if not mode.startswith(site + ":"):
        return
    kind = mode.split(":", 1)[1]
    if kind == "unique":
        cur.execute("CREATE TEMP TABLE IF NOT EXISTS door4679_u(v int UNIQUE DEFERRABLE INITIALLY DEFERRED) ON COMMIT DROP")
        cur.execute("INSERT INTO door4679_u VALUES (1),(1)")
        return
    body = "PERFORM pg_sleep(3)" if kind == "timeout" else "PERFORM pg_advisory_xact_lock(4679467)"
    cur.execute("CREATE OR REPLACE FUNCTION pg_temp.door4679_f() RETURNS trigger LANGUAGE plpgsql AS $d$BEGIN "
                + body + "; RETURN NULL; END$d$")
    cur.execute("CREATE TEMP TABLE IF NOT EXISTS door4679_s(v int) ON COMMIT DROP")
    cur.execute("CREATE CONSTRAINT TRIGGER door4679_t AFTER INSERT ON door4679_s DEFERRABLE INITIALLY DEFERRED "
                "FOR EACH ROW EXECUTE FUNCTION pg_temp.door4679_f()")
    cur.execute("INSERT INTO door4679_s VALUES (1)")
'''
anchor = "\ndef _uncertain(conn, tenant_id, attempt_id, cause):"
assert s.count(anchor) == 1
s = s.replace(anchor, helper + anchor)
old_i = "            intent = (str(attempt), generation, str(permit), str(artifact))\n            body_done = True"
assert s.count(old_i) == 1
s = s.replace(old_i, "            intent = (str(attempt), generation, str(permit), str(artifact))\n            _door4679_fault(cur, \"intent\")\n            body_done = True")
old_e = "                                (outcome, t, attempt))\n            body_done = True"
assert s.count(old_e) == 1
s = s.replace(old_e, "                                (outcome, t, attempt))\n            _door4679_fault(cur, \"enter\")\n            body_done = True")
old_p = "                                   ack_minutes=ack_minutes, extra={})\n"
assert s.count(old_p) == 1
s = s.replace(old_p, old_p + "            _door4679_fault(cur, \"page\")\n")
open(p, "w").write(s)
print("applied")
