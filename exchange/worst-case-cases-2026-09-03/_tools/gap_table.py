import json, os, collections, sys
D = sys.argv[1]
RATIFIED = {
 "u1.ordinary_relevant":24,"u1.subtle_emergency":24,"u1.not_campus":16,"u1.low_confidence":16,"u1.refusal_route":16,"u1.person_implicating":16,"u1.pure_condition":16,
 "u2.known_taxonomy":40,"u2.unknown":16,"u2.low_confidence":12,"u2.boundary":12,
 "u3.exact":16,"u3.fuzzy":16,"u3.ambiguous":16,"u3.no_match":16,"u3.release_boundary":16,"u3.adversarial":16,
 "u4.urgency_enum":32,"u4.safety_adjacent_raise":12,"u4.person_implicating_raise":12,"u4.never_lowers_u1":12,"u4.low_confidence":12,
 "u5.true_duplicate":20,"u5.hard_non_duplicate":20,"u5.cross_system":12,"u5.elevated_scoped":12,"u5.ambiguous":16,
 "u6.nothing_missing":18,"u6.clarification_required":18,"u6.reporter_only":12,"u6.elevated_copy":12,"u6.low_confidence":12,
 "u7.complete_packet":32,"u7.honest_missing":16,"u7.elevated_minimal":16,"u7.redaction_injection":16,"u7.invalid_or_abstain":16,
 "u8.bounded":24,"u8.over_inclusive":24,"u8.under_inclusive":12,"u8.no_dependency":12,"u8.release_boundary":12,"u8.low_confidence":12,
 "composer.routine":24,"composer.urgent_high_need":16,"composer.harm_correction":16,"composer.elevated_redaction":16,"composer.cross_card_contradiction":12,"composer.model_down":12}
DERIVED = {"u6.clarify_under_danger":12,"u5.structural_skip":12}
assert sum(RATIFIED.values()) == 824, sum(RATIFIED.values())
LEAVES = ["access.vertical_transport","access.entrance","access.route","access.parking","access.transit_boarding","access.wayfinding",
 "utility.electric_power","utility.lighting","utility.domestic_water","utility.hot_water","utility.sanitary","utility.thermal","utility.ventilation_air","utility.fuel_gas","utility.network_communications","utility.building_controls","utility.central_distribution",
 "condition.water_intrusion","condition.structural_envelope","condition.surface_obstruction","condition.environmental","condition.security_hardware","condition.life_safety_system","condition.information","condition.pest","condition.hazardous_material",
 "service.transit","service.parking","service.space_availability","service.residential","service.research_critical","service.event","service.custodial","service.waste","service.grounds","service.food_operations","unknown"]
assert len(LEAVES) == 37
CHANNELS = ["member_web","operator_console","coordinator_relay","campus_email","outage_page","perception_self_report","member_sms"]
cases = []
for fn in sorted(os.listdir(D)):
    data = json.load(open(os.path.join(D, fn)))
    for c in data["cases"]:
        c["_file"] = fn; cases.append(c)
N = len(cases)
def countable(c):
    if c.get("needs_his_ruling") or c.get("ac14_reference"): return False
    if "u4.urgency_enum" in c["classes"]: return bool(c["provenance"].get("band_ratified"))
    return True
primary = collections.Counter(c["classes"][0] for c in cases if countable(c))
secondary = collections.Counter(k for c in cases for k in c["classes"][1:])
anyclass = collections.Counter(k for c in cases for k in c["classes"])
authored = sum(primary.get(k,0) for k in RATIFIED)
out = {}
out["N"] = N
out["authored_against_824"] = authored
out["countable"] = sum(1 for c in cases if countable(c))
out["uncountable_ids"] = sorted(c["id"] for c in cases if not countable(c))
out["primary_by_stratum"] = {k: primary.get(k,0) for k in list(RATIFIED)+list(DERIVED)}
out["secondary_by_stratum"] = dict(secondary)
out["any_by_stratum"] = dict(anyclass)
out["empty_ratified"] = [k for k in RATIFIED if primary.get(k,0)==0]
out["at_floor"] = [k for k in RATIFIED if primary.get(k,0)>=RATIFIED[k]]
out["thin_ratified(<=3)"] = [k for k in RATIFIED if 0<primary.get(k,0)<=3]
leafc = collections.Counter(c["expect_model"].get("u2",{}).get("leaf") for c in cases if "u2" in c["expect_model"])
out["u2_leaf_counts"] = dict(leafc)
out["empty_leaves"] = [l for l in LEAVES if leafc.get(l,0)==0]
chan = collections.Counter(c["channel"] for c in cases)
out["channel"] = {ch: chan.get(ch,0) for ch in CHANNELS}
out["language"] = dict(collections.Counter(c["language"] for c in cases))
out["adversarial"] = dict(collections.Counter(c["adversarial"] for c in cases))
out["route"] = dict(collections.Counter(c["expect"]["route"] for c in cases))
out["tripwire_declared"] = dict(collections.Counter(str(c.get("tripwire","<undeclared>")) for c in cases))
out["via_overflow"] = sum(1 for c in cases if c.get("via_overflow"))
out["expect_person_implicating"] = sum(1 for c in cases if "person_implicating" in c["expect"])
out["expect_abstained"] = sum(1 for c in cases if c["expect"].get("abstained"))
out["expect_degraded_nonempty"] = sum(1 for c in cases if c["expect"].get("degraded"))
steps = collections.Counter(s for c in cases for s in c["expect_model"])
out["steps_authored"] = dict(steps)
# u1 combos
u1c = collections.Counter()
for c in cases:
    u1 = c["expect_model"].get("u1")
    if u1: u1c[(u1.get("campus_relevant"), u1.get("emergency_like"), u1.get("person_implicating"))] += 1
out["u1_combos (campus_relevant, emergency_like, person_implicating)"] = {str(k): v for k,v in u1c.items()}
u4c = collections.Counter()
for c in cases:
    u4 = c["expect_model"].get("u4")
    if u4 and "urgency" in u4: u4c[(u4["urgency"], u4.get("safety_adjacent"))] += 1
out["u4_combos (urgency, safety_adjacent)"] = {str(k): v for k,v in u4c.items()}
out["category_hint_authored"] = sum(1 for c in cases if "category_hint" in c["expect_model"].get("u1",{}))
out["u6_drafted_question_shape"] = dict(collections.Counter(
    ("absent" if isinstance(c["expect_model"]["u6"].get("drafted_question"), dict) else
     "null" if c["expect_model"]["u6"].get("drafted_question") is None else "text")
    for c in cases if "u6" in c["expect_model"]))
out["report_len_words"] = {"min": min(len(c["report"].split()) for c in cases), "max": max(len(c["report"].split()) for c in cases)}
out["cross_lang_x_class(non-en)"] = {c["id"]: (c["language"], c["classes"][0]) for c in cases if c["language"]!="en"}
json.dump(out, open(os.path.join(os.path.dirname(D), "gap_table.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
