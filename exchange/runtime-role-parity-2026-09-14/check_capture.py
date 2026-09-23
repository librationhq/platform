"""Check the bounded claims in a captured run; does not rerun the runtime."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "run-02/results.json").read_text())
checks = {}


def check(name, condition):
    checks[name] = bool(condition)


check("instrument_completed_and_container_removed",
      d["completed"] and not d["container_present_after_cleanup"])
for name in ("postgres_control", "restricted_shipped_grants", "restricted_candidate_membership"):
    leg = d[name]
    h = leg["http"]
    check(name + "/unauthenticated_ledger_refused", h["ledger_without_session"]["value"]["status"] == 401)
    for route in ("intake", "login", "whoami", "notices", "review", "approve", "health", "ledger_after_worker"):
        check(name + "/http_" + route, h[route].get("ok") and h[route]["value"]["status"] == 200)
    beat = leg["worker_beat"]["value"]
    check(name + "/worker_effects", leg["worker_beat"]["ok"] and not beat["errors"]
          and leg["fake_provider_accepts_this_beat"] == 3
          and leg["notice_state"] == [["notice_active"]]
          and leg["deliveries"] == [["gateway_accepted", 3]]
          and beat["chain"]["sealed"] == 11 and beat["chain"]["quarantined"] == 0)
    ledger = h["ledger_after_worker"]["value"]["body"]
    check(name + "/recorded_approval_dispatch_and_partial_chain_verification",
          {"notice.approved", "notice.dispatched"}.issubset({e["literal"] for e in ledger["entries"]})
          and ledger["chain"]["breaks"] == 0
          and ledger["chain"]["checked"] == ["canonical", "chain"]
          and ledger["chain"]["unchecked"] == ["merkle", "timestamp", "coverage"])

baseline = d["restricted_shipped_grants"]
candidate = d["restricted_candidate_membership"]
check("genuine_restricted_login", baseline["identity"] == [["spine_app", "spine_app", False, False, True, False]])
check("candidate_exact_membership_options", d["candidate_membership"] == [["spine_console_reader", "spine_app", False, True, False]])
for route in ("queue", "evidence", "foreign_evidence"):
    check("baseline_role_refusal/" + route, not baseline["http"][route]["ok"]
          and "cannot assume" in baseline["http"][route]["error"])
    check("candidate_http_success/" + route, candidate["http"][route]["ok"]
          and candidate["http"][route]["value"]["status"] == 200)
check("foreign_evidence_empty", candidate["http"]["foreign_evidence"]["value"]["body"] == [])
for name in ("before_candidate", "after_candidate"):
    b = d[name]
    check(name + "/own_foreign_discriminator", len(b["own_card"]) == 1
          and b["foreign_card"] == [] and len(b["admin_foreign_control"]) == 1
          and not b["foreign_insert"]["ok"] and b["foreign_insert"]["sqlstate"] == "42501")
    check(name + "/role_reset_and_next_write", b["identity_before"] == b["identity_after_queue"] == b["identity_after_error"]
          and b["post_queue_write"]["ok"] and len(b["post_queue_write"]["value"]) == 1)
    check(name + "/exact_reader_relations", b["reader_visible_relations"] == [
          ["console", "card_evidence"], ["console", "intake_backlog"], ["console", "queue"]])
a = d["after_candidate"]
check("candidate_base_table_denials", all(not a[k]["ok"] and a[k]["sqlstate"] == "42501"
      and "permission denied for table" in a[k]["error"]
      for k in ("reader_reporter_ref", "reader_raw_content", "reader_base_card")))
rows = a["reader_queue"]["value"]
check("candidate_populated_and_shielded_projection", any(not r[1] and r[2] for r in rows)
      and any(r[1] and r[2] is None for r in rows)
      and all(not r[1] or r[2] is None for r in rows))
foreign = a["admin_foreign_control"][0][0]
check("candidate_foreign_absent_from_queue", all(r[0] != foreign for r in rows))
out = {"kind": "Offline assertions over one runtime capture; not fresh runtime tests or qualification",
       "checks": checks, "all_true": all(checks.values())}
(HERE / "run-02/claim-check.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps({"capture_predicates": len(checks), "all_true": out["all_true"],
                  "failed": [k for k, v in checks.items() if not v]}))
raise SystemExit(0 if out["all_true"] else 1)
