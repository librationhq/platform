# Capture fixture v4 — independent type correction

T0 source-only delta review; I made neither root's correction nor original test. **No material defect found; source-ready for the same ten-method rehearsal.** No target import or execution performed.

Test `9ed09fa20e4bb32fbd54b62549895cf661f8b5683b6ff7d8b594d20287487e7a`, preparation `eed71de781c241b0573c5006f87794d764e29a828d4d2482a4075a1a0cd0ab20`, patch `56f5f065ef34e8bd0e4bbf5cbb3fb1aa95e467539c5a7fbfa6d691d0759790c2`.

The exact test diff adds `::integer` to both bound `generate_series` arguments in the mixed-DEK seed. This addresses run02's observed smallint overload ambiguity while retaining the same parameter values, row count and actual database inserts. Static comparison finds precisely one changed SQL string constant; normalizing those two casts makes the complete AST equal to reviewed v3. All assertions and ten method identities are unchanged. Product sources, both SQL fixtures, the 134-entry recipe, role grants, runtime and configuration are unchanged.

I rehashed 202 preparation/selection reference occurrences covering 179 distinct files without mismatch. Only the test module changes in the subject inventory. Prior source reviews remain the unchanged basis. The two failed runs remain evidence; mixed-budget acceptance/refusal still requires an actual execution reaching its assertions. No permission, policy or source-limit relaxation is introduced.
