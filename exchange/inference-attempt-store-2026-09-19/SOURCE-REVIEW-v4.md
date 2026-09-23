# Independent foreign-key correction review

19 September 2026. T0, off-cliff review of prospective T2 source. **The narrow v4 correction is acceptable for a separately reviewed, rebound fictional rehearsal.** It does not establish successful schema application or test behavior. No target import, SQL, database, Docker, network or Git execution was performed in this review. I authored neither this attempt schema nor root's correction; my unchanged retained-pass helper provenance remains disclosed in the earlier reviews.

## Saved failure and review correction

I read `rehearsal/run01/parent-results.json`, SHA-256 `c81e63ca81f3e61b1e4f4f96f8a42b0b5396b1c317b83e484125602dbb3bf1bf`. It records `passed=false`, 137 successful SQL inputs, and the next `psql` command exiting 3 with `number of referencing and referenced columns for foreign key disagree`. No child was spawned, no test transcript/result exists, input drift is empty, and the owned container is recorded absent. This was a schema-application failure, not eight failed or passed tests. The separate outcome reviewer owns the full lifecycle audit.

The source cause is exact: v3's probe-release relation declares three referencing UUID columns but omits the referenced column list. That selects the health-admission relation's **two-column primary key**, not its existing three-column unique key. My v3 static review missed this SQL defect; its conditional source disposition is superseded by this actual failure and this correction. The prior reports and failed run remain unchanged.

## Exact successor and complete delta

| File | SHA-256 |
| --- | --- |
| `schema-v4.sql` | `32af4f415f8a617682f67b26940d622a0572ce7324a743c6166267d04167fa2f` |
| Preserved `schema-v3.sql` | `234698d9d0f25a33a5296d10198d1c84c02c68017b08d7aea17d768a5a8d5315` |
| `foreign-key-v4.patch` | `c211e9776a32e52e208feae3c270a51cd4d6c7f46c0ea707dd6beb079866f8f6` |
| `CORRECTION-v4.md` | `ec5d0bce9ba356905ca95433bddf2938b2d57b80202c4954e4026dfcb83585bb` |
| Unchanged `helper-v2.py` | `d15602b3d3c18e2777549055fd9451858db8598d051ef0df3a87d1eceead07c3` |

The complete independently generated v3→v4 diff changes only that reference to `REFERENCES spine.inference_attempt_health_admissions(tenant_id,attempt_id,probe_nonce)`. The target already has the exact nondeferrable `UNIQUE(tenant_id,attempt_id,probe_nonce)`, and all three source/target columns are UUID. No new key, table, role, permission, history mutation, timeout, classification or sample behavior is introduced. The provider-health tuple reference already names these same three columns explicitly and is unchanged.

I enumerated all ten references in v4 and checked the other targets against their actual selected definitions:

- The two scope references target their respective single UUID `scope_id` primary keys.
- `routing_id` targets the `bigserial`/bigint primary key in selected `0105_the_mind_is_routed_by_ratified_rows.sql` (`420bed163c6123a26e63ea5872f777584cf45c2beba5b6271cfeb5326c965e98`).
- The pass reference names three UUIDs and defaults to the matching `(tenant_id,card_id,pass_id)` primary key in the selected retained-pass schema (`c25653bba35b9b1713fbf7cb52b2c5e4b51fcb088aeb75c905cbd4a6b603e4f1`).
- Configuration and qualification references match the selected registry's two-column UUID key and three-column UUID/UUID/bigint key respectively (`8a388cfeadb4a55e740c659b465fc42ca652ec5c9bb7f035af77d1a8e5217630`).
- Health admissions and settlements each reference the attempt relation's matching two-UUID primary key. Probe release and provider health now both explicitly reference the matching three-UUID unique key.

Those three external target-schema hashes also match the saved run's successful applied-input records. No further foreign-key arity/type/target-key mismatch was found in this finite check. This does not substitute a homemade SQL parser for PostgreSQL: the corrected 139-input selection must actually apply before the unchanged eight-method suite can start.

The v3 deadline/probe/accounting conclusions and all declared limitations remain otherwise unchanged. The helper, tests, factual thresholds and actual producer/integration obligations are not repaired or qualified by this foreign-key correction. Proceed only after the independent instrument rebind; preserve the failed predecessor as evidence.
