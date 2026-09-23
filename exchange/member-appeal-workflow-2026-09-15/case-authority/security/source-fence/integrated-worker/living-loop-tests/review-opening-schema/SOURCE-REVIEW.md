# Independent review-opening schema selection review

2026-09-19 · retention_schedule_review · T0/off-cliff static review. I authored neither this fragment, its derivation nor the selected compose source. I previously authored the separate intake app cure, which this schema packet does not change. No SQL, import, test, Docker, Git or parked-package operation occurred.

**No material defect found in the exact prospective fragment or 138-input recipe. Suitable for a separately bound and reviewed LivingLoop successor instrument.** This is source readiness only, not migration landing or runtime/privacy acceptance.

I read the complete original `db/migrations/0125_the_review_opening_stays_private.sql`, fragment, patch and preparation, the relevant registry/approvals/trigger/role definitions, the selected compose INSERT and the saved run03 failure locations. That transcript records eighteen methods and three `UndefinedColumn` errors naming `spine.approvals.review_opening`; the INSERT names that column even when the supplied opening is NULL. None of the 137 actual prior SQL inputs contains that identifier. This supports the identified schema omission; it does not establish that no later defect remains.

The exact omission text occurs once. Reconstructing the fragment by prepending its disclosed comments and removing only that registry INSERT plus following blank line reproduces every byte; the saved unified patch also exactly matches. The source transaction, nullable bytea column, NULL-or-exactly-32-octet constraint and column comment are unchanged. Historical rows can retain NULL. No default, populated value, trigger, role grant, RLS alteration or mutation capability is added.

Registry `version` is the primary key in selected `0001`. Prior input 133 is the console switch migration that already inserts `0125`, so replaying the original migration unchanged would collide. This is a source/schema inference, not an observed SQL failure. The prospective fragment deliberately registers no numbered migration; it does not claim that the numbering conflict or canonical migration chain is solved.

Selected `0006` enables and forces approvals RLS with the existing tenant predicate. Its `approvals_insert_only` trigger is BEFORE UPDATE, DELETE or TRUNCATE, statement-level without an UPDATE column restriction, and ENABLE ALWAYS. The shared function is created in `0005`, replaced in `0007` with an unconditional refusal and not subsequently replaced in the 137-input selection. The fragment leaves that protection intact, including for updates to the added column. The broad existing `spine_app` table privileges in `0116` also remain: calling the opening private does not make it inaccessible to the trusted application role or create column-level secrecy. Console/export withholding, valid/invalid-length enforcement and mutation refusals still need their appropriate actual evidence; LivingLoop18 alone is not that complete privacy/ceremony qualification.

All thirteen manifest reference occurrences match their current hashes. I rehashed all 137 prior SQL files without discrepancy. The prospective recipe preserves inputs 1–136, inserts this fragment as 137, and moves only the unchanged original fixture to position 138. Removing the new fragment from the materialized list reproduces the complete original path/hash sequence exactly. No test/module selection or fixture grant changes are implied.

| Artifact | SHA-256 |
| --- | --- |
| `PREPARATION.json` | `5bdd00f437e9d4218e3047f8149f378d3f3cc42956130a9d4bea6b1e74c1ecff` |
| `review_opening.prospective.sql` | `71da97ae51417004c3e68dbd84906a8293f303b0cad747205acceeacb53f7cb1` |
| `schema-selection.patch` | `a684ec8a6ff70783e6991e0c4fc29ebb23dc9447f8a7a07e60395f06d05510dc` |
| Original numbered schema | `3218d2049d687441dc19748dd4781e8c0aa04d77ba384ed047017c4280e3d91e` |

The successor must retain exact mixed-schema provenance and all eighteen strict test obligations, actual role/runtime/source bindings, failures and owned cleanup. The founder's real review-opening `0125` dependency on P0's `0124` on main remains unchanged; neither that package nor any numbered landing was advanced here. No gap-free migration, full approval ceremony, platform acceptance or separate adversarial-pass conclusion follows.
