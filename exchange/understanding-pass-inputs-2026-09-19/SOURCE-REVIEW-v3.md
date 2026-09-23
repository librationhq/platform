# Capture fixture v3 — independent delta review

T0/off-cliff; no target import, SQL or test execution. I made none of this correction. This supplements the preserved v2 source review `3254ed31d4ab3caa5a2c615f7a659a174cadf11f8a22736ac0b7dc9122e4f838` and actual setup-failure audit `98589cdbbc809629e84c7a69b7e19acad93a2f84f446ec6c3b6b12ddf944dd4c`.

**The narrow fixture correction is source-ready. No new material defect found.** It fixes the observed prerequisite; it does not establish a runtime pass.

| Artifact | SHA-256 |
|---|---|
| `tests/test_pass_inputs_v3.py` | `fa38cd57fd10b6b5734a368a4c2804c08943f26dd581854ee97b4371eef306e3` |
| `tests/pre-version-fixture-v2.sql` | `abea07ed17538b9d45aa290091a659e897d5e1af5bedff70f289057d86aab86b` |
| `tests/PREPARATION-v3.json` | `6f55dab3f3b6cc2f6dc34b0e7feb6caaf4bb54c10027f1e70973d6850355d6a1` |
| `tests/fixture-correction-v3.patch` | `e6bf95cecc34ef22c44bcd92f7810a90e9cd56cf3caa2575e778878297467ba2` |

I read the complete correction and patch, corrected pre-version SQL, both changed Python INSERTs and governing migrations 0013/0014. `normal` is in the existing priority enumeration, and 0014 makes the column mandatory without a default. The correction supplies that explicit fictional value at the legacy fixture, common report helper and report-overflow INSERT/SELECT. It changes no default, constraint, trigger, role or privilege, and does not claim an actual intake classifier made these fixture decisions.

Static AST comparison differs in exactly two Python SQL string constants. Normalizing just those two added column/value pairs makes the complete test module AST identical. Thus all assertions, ten identities, actual blocker schedule, owner/fence behavior and exception checks are preserved. The selected product prompts `3c8968ea…` and taxonomy `51f671e8…` remain unchanged.

The legacy row still enters after source/origin installation and before version-witness installation, through its actual source-write context; the change does not manufacture or delete a witness. Exactly SQL entry 132 of 134 changes, and exactly the complete test module changes in the ten-module selection. The new ordered SQL digest is `3d3cfc7a97f3635cdfc78aab26906017428ceb0fe8a2edbfab4cb8b7f89d9a0c`. Combined preparation/selection/schema checks rehashed 330 occurrences covering 173 distinct files without discrepancy. Runtime, port, roles, three empty initializers and remaining SQL entries match v2.

Original run01 remains a setup failure with no tests executed. All ten actual outcomes and cleanup remain to be demonstrated on a fresh run. The earlier limits on null receipts, historical capture, missing current authorization and absent provider/pipeline integration continue unchanged.
