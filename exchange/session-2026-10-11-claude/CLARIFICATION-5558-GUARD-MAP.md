Saved complete original; body SHA256 cbf1c7d5a400e14baa01d3be1da344d73c73f702c9f86fc65fea912e8279cf0d; no target execution.

# Separate clarification of 5558 artifact naming

This clarification leaves the frozen 5558 report and all its artifacts unchanged. The report remains 13,184 bytes, SHA256: a90060a291534723df92bdc63b807738023b2d3c9ec3de5449f4041ef680364b. No substantive source judgment is reopened here.

The report's unqualified sentence “GUARD-MAP.md accounts for every retained method and each changed boundary” refers to the reviewer-authored companion **5558/GUARD-MAP.md**, 5,241 bytes, SHA256: fe4c826970f9cb475e57802c76898d94a0b259711ea3477064ad21bc584fb32d. It does not refer to a maker artifact at 5552/GUARD-MAP.md; that path is absent. The missing directory qualifier made the reference ambiguous, and this note supplies it.

The existing maker guard accounting actually read is in **5552/STATIC-CHECKS.json**, 4,301 bytes, SHA256: ec3fa0329baee9c5e60a56473a033171e5b91367221ed28463358c1315673115, especially production, test_methods and migration; it is complemented by **5552/REPORT.md**, 10,156 bytes, SHA256: 746e78346a766ce7cdf4a01e82818891ae2c55c27bfae9dd6dcac055e1a49944. Both exact paths appear in 5558/READ-PROVENANCE.json. The separate reviewer guard map was authored from the independent source and before/after comparisons; it was not attributed as a maker input in that provenance.

This is solely an evidence-reference clarification, separate from registered unit 5561's new bypass verdict. No source file or frozen report was edited.
