# Explicit probe-release foreign-key target

T0 off-cliff preparation of prospective T2 SQL. Root made this narrow cure after actual rehearsal/run01 failed while applying schema-v3, before any child or test ran. PostgreSQL reported a referencing/referenced column-count mismatch.

The probe-release foreign key lists tenant_id, attempt_id and probe_nonce, but omitted the target column list. PostgreSQL therefore chose health_admissions' two-column primary key, not its intended existing three-column unique constraint. schema-v4 explicitly names all three target columns. The separate provider_health foreign key already used the correct explicit target. No table, identity, guard, role, duration, helper or test behavior changes.

All originals and failed evidence remain. The same139-input recipe with corrected SQL must apply before the unchanged eight tests can run. No successful schema application or test is claimed by this correction. Independent source and rebound instrument review are required. The previous failed run applied137 inputs, spawned no child, left no cache/input drift and removed its exact owned container.
