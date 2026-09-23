The first independent execution failed in setUp before the cross-unit method
ran. My probe signed both the operator and tenant claim as UUID URNs. The
current accepted session reader at `_valid_operator_claim` deliberately checks
the token tenant's text against `SPINE_TENANT_ID`; it accepts equivalent UUID
operator spellings, not a newly normalized tenant-claim contract. Root's
existing controls sign an operator URN while retaining the configured tenant.

The resulting 401 is therefore the expected current refusal for my altered
tenant claim, not a composition defect. `probe-at-run01.py` and
`runner-at-run01.py` preserve the exact source bytes of the failed execution;
its result/log/input files remain unchanged. The successor fixes only my test
claim shape and uses separate run02 output. No candidate source changes.

The failed execution recorded one attempted test, 0 cross-unit observations,
302 inputs unchanged, zero unbound repository imports and successful
label-checked cleanup with volumes. Worker4319 was absent afterward.
