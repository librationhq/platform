import json, re
W = "/Users/deepankerseth/Work/.libration-platform-worktrees/jp-4"
S = "/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad"
inv = open(W + "/exchange/investigations/testing-inventory-INV-4507.md", encoding="utf-8").read().split("\n")
# 3b table lines 379-403 (1-based) -> E* names by module
estar = {}
for ln in inv[378:403]:
    cells = ln.split("|")
    mod = cells[1].strip()
    estar[mod] = set(re.findall(r"(test_\w+)", cells[3]))
estar.setdefault("test_living_loop", set()).add("test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT")  # doctrine 8.7
M = {"test_fictional_register","test_pii","test_section22_seal","test_door_files","test_tenancy_guard","test_tenant_coherence","test_access_matrix","test_graph_release","test_memberships","test_notify_dispatch","test_epoch_hold","test_notify_token","test_session","test_session_oidc","test_oidc_expiry","test_console_route_guard","test_proof_verify","test_third_party_verifier","test_proof_export","test_tsa_charter","test_schema_immutability","test_console_text_boundary","test_reason_visible","test_channel_suppressions","test_consent_carveout","test_stop_during_hold","test_revoked_during_hold"}
Fmods = {"test_corpus","test_route_properties","test_readability_floor"}
Ftests = {"test_no_invariant_violations","test_unserved_audience_blocks","test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row","test_AC5_a_raw_report_reaches_the_operator_under_5_SECONDS","test_a_FAILING_shard_makes_the_runner_exit_NONZERO","test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE","test_REJECTING_every_draft_NEVER_completes_the_protect_track"}
N = [("person-data", r"person.?data|\bpii\b|_pii_|PERSON_DATA|real_person"),
     ("tenancy", r"foreign|(?<![a-z])rival|tenant|\brls\b|_rls_|superuser|privilege|cross.?campus|other_campus"),
     ("session", r"without_a_session|no_session|unset_session|session_(operator|seat|tenant)|cannot_see_this_tenant|sign.?in|cookie|401|403|unauth|forged_seat|ghost|departed|require_operator|a_machine_cannot"),
     ("epoch", r"epoch|fence|freeze|frozen|kill.?switch|\bcap\b|_cap_|revok|stale_auth|unapproved|never_approves|approv\w*_its_own"),
     ("consent", r"\bstop\b|_stop_|consent|suppress|opt.?out"),
     ("tamper", r"tamper|forg|broken_chain|unanchored|immutable|insert.?only|append.?only|never_edit|rewrit"),
     ("nondisclosure", r"leak|withh|shield|names?_nobody|enumerat|oracle|reporter|anonym|redact|shred"),
     ("egress", r"real_provider|leave_this_machine|egress|allowlist|spend_ceiling|funded_key|never_reaches?_the_(wire|ledger|sealed)"),
     ("walls", r"(?<![a-z])walls?(?![a-z])|walled|hold.?close|never.?open_lane|sealed_(path|file)|founder.?lane"),
     ("injection", r"inject|typed_edge|validationerror|firewall|malformed_model"),
     ("generic", r"refus|reject|forbid|denied|deny")]
def classify(mod, test):
    tags = []
    if test in estar.get(mod, set()): tags.append("E*")
    if mod in M: tags.append("carve:M")
    if mod in Fmods or test in Ftests: tags.append("carve:F")
    hits = [n for n, rx in N if re.search(rx, test, re.I)]
    firm = [h for h in hits if h != "generic"]
    if firm: tags.append("carve:N(" + ",".join(firm) + ")")
    elif hits: tags.append("candidate:N(generic)")
    if not tags and mod in estar: tags.append(f"E*-module-unlisted({len(estar[mod])} listed; +n.r.)")
    return tags or ["none"]
static = json.load(open(S + "/static.json"))
res = {}
for o in static:
    if o["state"] != "GREEN": continue
    per = [(x["test"], classify(x["mod"], x["test"])) for x in o["wit"]]
    ok = any(any(t in ("E*",) or t.startswith("carve:") for t in tags) for _, tags in per if True)
    res[o["id"]] = dict(per=per, has_estar_or_firm_carve=ok)
    print(o["id"], "OK" if ok else "NOT-SHOWN", "|", "; ".join(f"{t[:34]}={'+'.join(tags)}" for t, tags in per))
json.dump(res, open(S + "/estar.json", "w"), indent=1)
