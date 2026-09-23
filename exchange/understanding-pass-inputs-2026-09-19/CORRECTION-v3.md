# Explicit fictional intake priority

2026-09-19. T0/off-cliff test-fixture successor only; product candidate02 and
taxonomy candidate01 are unchanged. Preserve the failed run and every earlier
source/test/selection. No rerun or target execution occurred in this correction.

Saved run01 parent `2b331362daf2fe551c9c972c2c462a8f9dee2a67b45e249c618bb2aba0d56cff`
records a NOT NULL violation for `reports.intake_priority` in the pre-version
fixture. No child/tests started; owned-container absence is true. Migration0013
adds the priority enumeration (`tripwire_lexicon`, `lep_low_confidence`, `normal`),
and0014 makes it mandatory without a default. The fixture omitted it. This was
an avoidable fixture defect, not evidence about capture behavior.

`tests/pre-version-fixture-v2.sql` supplies explicit `normal` priority for its
fictional legacy report. `tests/test_pass_inputs_v3.py` supplies the same value
in the report helper and the report-overflow INSERT/SELECT. These are all three
actual report insertion paths in this finite packet. No product/schema
default, trigger, constraint, assertion, role or privilege changes. The value
is fictional setup, not a new intake classification decision or proof of an
actual classification/receipt-transfer pipeline.

Static inspection covered the selected CREATE/ALTER definitions and applicable
origin/receipt/fence trigger paths for every table directly inserted by these
fixtures/tests:

| Table | Required input/default check |
| --- | --- |
| tenants | UUID, unique slug and display name explicit; synthetic explicit; timestamps default; optional timezone null passes its guard. |
| case_security_fences | Tenant UUID explicit; actual tenant exists. |
| cards | Card/tenant explicit; received/none tuple and timestamps default; optional columns remain null. |
| reports | Tenant/card/channel/tier/content/provenance and now priority explicit; UUID/time supplied or actual defaults; shield defaults; origin and observation triggers run; null receipt/overflow uses the permitted direct-report branch. |
| releases | ID/kind/attribution/date explicit; all constructed IDs are ASCII and at most64 characters (overflow release exactly64). |
| taxonomy_leaves | Release/leaf/family/routing explicit; actual parent release is inserted first. |
| graph_releases | Tenant/release/ontology/provenance explicit; actual ontology parent is selected seed. |
| graph_nodes | Required graph/type/label/epistemic/provenance fields explicit; generated entity kind and attrs default; supplied probability/expiry satisfy the selected checks; node IDs satisfy finite ASCII bounds. |
| dek_registry | Tenant/person-ref/class/key/salt and card explicit; UUID/timestamps/default flag supplied by existing schema where omitted; unique fictional person refs distinguish cumulative rows. |

The direct test source contains fifteen INSERT statements, including two report
statements; the pre-version SQL contains its separate report INSERT. Actual
`record_step` continues to own the run/event INSERT bodies. The schema check is
static evidence; it does not claim that another runtime failure is impossible.

`tests/PREPARATION-v3.json` binds the two corrected full files, exact patch and
failed parent record, refreshing the134-entry materialization digest. Ten whole
modules, three real empty initializers, ten method identities, runtime, port9868
and all assertions remain unchanged. Independent delta review and root's fresh
successor launcher/run are still required.
