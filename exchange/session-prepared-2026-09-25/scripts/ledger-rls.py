#!/usr/bin/env python3
"""The RLS probe's ledger rows, applied by the hand at the landing from maker 4567's deltas (its report §"The revised ledger rows"): R-ALL.tenancy gains the database-half clause, the database half of its mechanism (0116 and the 18 policy migrations, each asserted to exist in the tree), the probe's two witnesses (the policy test; the globals test with its own clause — the hand's choice after door 4563 A3) and the door's evidence; R-ALL.roles gains the policy test as witness and the same evidence. No state moves. Usage: ledger-rls.py <worktree> <landed door path>. Regenerates the counts; exits with the module's status."""
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); DOOR=sys.argv[2]
p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines()
def _union(base, extra):
    items=[x.strip() for x in base.split(";") if x.strip() and x.strip()!="n/a"]
    for x in extra:
        if x not in items: items.append(x)
    return "; ".join(items)
MIGS=["0116_the_role_that_rls_binds.sql","0009_anchor_resolution.sql","0001_tenants_and_rls.sql","0002_sealed_store.sql","0003_cards_and_tuple.sql","0004_intake_and_cures.sql","0006_approvals_and_projections.sql","0007_retention_and_residue.sql","0011_content_keys.sql","0031_the_graph_release.sql","0036_the_class_gate_the_law_actually_names.sql","0040_the_work_order_store.sql","0050_the_memberships_mirror.sql","0067_the_kill_switch_and_the_cap_are_stored.sql","0069_the_machine_can_finally_reach_a_person.sql","0081_an_endpoint_can_say_stop_before_we_know_whose_it_is.sql","0083_the_gravest_switch_learns_who_and_why.sql","0092_the_seat_gets_a_witnessed_name.sql","0120_the_page_lane.sql","0124_a_shreddable_home_for_ai_prose.sql"]
for m in MIGS: assert (W/"db/migrations"/m).exists(), ("migration named by the maker is not in the tree", m)
POL="tests/test_rls_probe.py::RowLevelSecurityProbe::test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write"
GLB="tests/test_rls_probe.py::RowLevelSecurityProbe::test_the_TABLES_WITHOUT_RLS_are_exactly_the_DOCUMENTED_GLOBALS"
CLAUSE="; and, as the application role spine_app, on every table with row-level security (enumerated at run time; 54 tables and 55 policies at 96a6c051): tenant B's INSERT carrying tenant A's id is refused on row security; B's UPDATE relabelling its own row to tenant A is refused on row security, where UPDATE is granted (all 54 today); B's UPDATE (and DELETE, where granted) reaches none of A's rows; a read by B or by a session with no tenant finds none of A's rows; and every table without row-level security is one of the documented global tables. The application-side guard's own bound (test_tenancy_guard.py:165-168): SQL assembled at runtime from non-literal parts is not seen. Every runtime connection is the PostgreSQL superuser today (console_api.py:338-345, session.py:235-246, worker.py:353-366), so the policies bind no runtime read until the Gate A role swap; the probe witnesses them as spine_app only"
def find(rid):
    hits=[i for i,l in enumerate(rows) if l.startswith(f"| {rid} |")]; assert len(hits)==1,(rid,hits); return hits[0]
i=find("R-ALL.tenancy"); c=[x.strip() for x in rows[i].strip().strip("|").split("|")]; assert len(c)==8 and c[7]=="GREEN", c
assert "spine_app" not in c[2], "the clause is already there"
c[2]=c[2].rstrip(".")+CLAUSE
c[3]=_union(c[3], ["migration:"+m for m in MIGS]); c[4]=_union(c[4], [POL, GLB]); c[6]=_union(c[6], [DOOR])
rows[i]="| "+" | ".join(c)+" |"
i=find("R-ALL.roles"); c=[x.strip() for x in rows[i].strip().strip("|").split("|")]; assert len(c)==8 and c[7]=="GREEN", c
c[4]=_union(c[4], [POL]); c[6]=_union(c[6], [DOOR]); rows[i]="| "+" | ".join(c)+" |"
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  rows applied (R-ALL.tenancy: the clause, 20 migrations in the mechanism (0116, 0009 the live anchor, the 18 policy migrations), 2 witnesses, the door; R-ALL.roles: 1 witness, the door; no state move); counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
