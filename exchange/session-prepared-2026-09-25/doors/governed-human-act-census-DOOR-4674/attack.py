# DOOR 4674 scratch attack (read-only on the worktree; own container spine-intake-test-pg-4674).
# Reuses the module's own fixture (setUpClass) and production seams; fictional data only.
import json, sys
sys.path.insert(0, sys.argv[1])
from packages.spine.tests import test_human_act_actor as m
from packages.spine.store.fold import fold_staging
from packages.spine.triage.handoff import ratify_artifact, revoke_artifact, read_artifact

T, C = m.T, m.HumanActActor
RAT, REV = "emergency_handoff.artifact_ratified", "emergency_handoff.artifact_revoked"
MACHINE = {"type": "system_job", "ref": "x"}
C.setUpClass()
conn = C.conn


def q(sql, *p):
    with conn.cursor() as cur:
        cur.execute(sql, p)
        return cur.fetchall() if cur.description else cur.rowcount


def step(name, fn):
    try:
        out = fn()
    except Exception as exc:  # scratch: report, never hide
        out = f"RAISED {type(exc).__name__}: {str(exc).splitlines()[0]}"
    print(f"{name}: {out}")
    return out


def stage(literal, payload):
    return q("INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
             "VALUES (%s,NULL,%s,%s)", T, literal, json.dumps(payload))


def proof(aid):
    sql = ("SELECT spine.eh_artifact_proof(a) FROM spine.emergency_handoff_artifacts a "
           "WHERE tenant_id=%s AND artifact_id=%s")
    return (q(sql, T, aid)[0][0], read_artifact(conn, tenant_id=T, artifact_id=aid)["proof_status"])


def staged_payload(literal, aid):
    return q("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND literal=%s "
             "AND payload->>'artifact_id'=%s AND payload ? '_actor' "
             "AND payload->'_actor'->>'type'='human'", T, literal, aid)[0][0]


def events(literal, aid):
    return q("SELECT card_id, actor_type, actor_ref FROM spine.events WHERE tenant_id=%s "
             "AND literal=%s AND payload->>'artifact_id'=%s ORDER BY seq", T, literal, aid)


def last_reason():
    return q("SELECT reason FROM spine.staging_quarantine WHERE tenant_id=%s "
             "ORDER BY created_at DESC LIMIT 1", T)


try:
    # S1 — the test arm's own steps, ratified literal, with the proof read at each point.
    st, made = ratify_artifact(conn, tenant_id=T, operator=C.operator,
                               body=m._HUMAN_ACT_PAYLOADS[RAT])
    a1 = made["artifact_id"]
    print("S1 ratify:", st, "ratified_by =", made["ratified_by"], "operator.handle =", C.operator.handle)
    step("S1 pending before fold", lambda: q(
        "SELECT card_id, literal, payload->'_actor' FROM spine.event_staging "
        "WHERE tenant_id=%s AND folded=false", T))
    step("S1 proof (sql, py) before fold", lambda: proof(a1))
    step("S1 fold (human leg)", lambda: fold_staging(conn, tenant_id=T))
    step("S1 proof after human leg", lambda: proof(a1))
    p1 = staged_payload(RAT, a1)
    stripped1 = {k: v for k, v in p1.items() if k != "_actor"}
    step("S1 stripped == ratification_proof - '_actor'", lambda: q(
        "SELECT ratification_proof - '_actor' = %s::jsonb FROM spine.emergency_handoff_artifacts "
        "WHERE tenant_id=%s AND artifact_id=%s", json.dumps(stripped1), T, a1))
    step("S1 stage stripped copy", lambda: stage(RAT, stripped1))
    step("S1 fold (no-human leg)", lambda: fold_staging(conn, tenant_id=T))
    step("S1 last quarantine reason", last_reason)
    step("S1 events for a1", lambda: events(RAT, a1))
    step("S1 proof after the arm", lambda: proof(a1))
    step("S1 setUp's quarantine delete", lambda: q(
        "DELETE FROM spine.staging_quarantine WHERE tenant_id=%s", T))
    step("S1 proof after quarantine rows deleted", lambda: proof(a1))

    # S2 — the ATTACK on a fresh artifact: a declared machine actor on the ratified fact.
    body2 = {**m._HUMAN_ACT_PAYLOADS[RAT],
             "request_id": "00000000-0000-4000-8000-0000000000e3",
             "replaces_artifact_id": a1}
    st2, made2 = ratify_artifact(conn, tenant_id=T, operator=C.operator, body=body2)
    a2 = made2["artifact_id"]
    print("S2 ratify replacement:", st2)
    step("S2 fold (replacement + auto-revocation of a1)", lambda: fold_staging(conn, tenant_id=T))
    step("S2 proof(a2) before attack", lambda: proof(a2))
    p2 = staged_payload(RAT, a2)
    attack2 = {**{k: v for k, v in p2.items() if k != "_actor"}, "_actor": MACHINE}
    step("S2 stage system_job copy (ratified)", lambda: stage(RAT, attack2))
    step("S2 fold system_job copy (ratified)", lambda: fold_staging(conn, tenant_id=T))
    step("S2 events for a2", lambda: events(RAT, a2))
    step("S2 proof(a2) after attack", lambda: proof(a2))

    # S3 — the revoked literal through revoke_artifact, then the same attack and the arm's strip.
    rv = revoke_artifact(conn, tenant_id=T, operator=C.operator, artifact_id=a2,
                         body=m._HUMAN_ACT_PAYLOADS[REV])
    print("S3 revoke: revoked_by =", rv["revoked_by"])
    step("S3 fold (human leg)", lambda: fold_staging(conn, tenant_id=T))
    p3 = staged_payload(REV, a2)
    attack3 = {**{k: v for k, v in p3.items() if k != "_actor"}, "_actor": MACHINE}
    step("S3 stage system_job copy (revoked)", lambda: stage(REV, attack3))
    step("S3 fold system_job copy (revoked)", lambda: fold_staging(conn, tenant_id=T))
    step("S3 stage stripped copy (revoked)", lambda: stage(REV, {k: v for k, v in p3.items() if k != "_actor"}))
    step("S3 fold stripped copy (revoked)", lambda: fold_staging(conn, tenant_id=T))
    step("S3 last quarantine reason", last_reason)
    step("S3 events for a2 (revoked)", lambda: events(REV, a2))

    # S4 — the setUp narrowing: what is left, whether it is folded, whether it can be deleted or un-folded.
    step("S4 staging rows by (literal, folded)", lambda: q(
        "SELECT literal, folded, count(*) FROM spine.event_staging WHERE tenant_id=%s "
        "GROUP BY 1,2 ORDER BY 1,2", T))
    step("S4 unnarrowed DELETE (the old setUp)", lambda: q(
        "DELETE FROM spine.event_staging WHERE tenant_id=%s", T))
    step("S4 narrowed DELETE (the new setUp)", lambda: q(
        "DELETE FROM spine.event_staging WHERE tenant_id=%s AND literal <> ALL(%s)",
        T, sorted(m._CARD_FREE_HUMAN_ACTS)))
    step("S4 un-fold a leftover row", lambda: q(
        "UPDATE spine.event_staging SET folded=false WHERE tenant_id=%s AND literal=%s", T, RAT))
    step("S4 a fold now finds", lambda: fold_staging(conn, tenant_id=T))
finally:
    C.tearDownClass()
