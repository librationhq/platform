# Complete migration visibility without a privileged runtime

T0/off-cliff, fictional mechanism investigation. The frozen origin0131 source still requires `rolsuper OR rolbypassrls`; it has not been changed here. This note proposes a bounded replacement for that migration-time assumption, not a new application read permission or a qualified deployment.

The predicate conflicts with the published RDS customer-role shape: AWS lists customer `postgres` and `rds_superuser` separately from the internal `rdsadmin` role carrying true superuser/BYPASSRLS attributes. That is a source-based compatibility inference, not an RDS execution result. [AWS role documentation](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Appendix.PostgreSQL.CommonDBATasks.Roles.View.html). PostgreSQL permits a table owner to create a role-specific SELECT policy while keeping FORCE RLS enabled; permissive policies combine with OR, but restrictive policies still constrain them. [CREATE POLICY](https://www.postgresql.org/docs/17/sql-createpolicy.html).

## Measured mechanism

`probe.py` (SHA `6cc8220570b3a5f42b8f5590cdc9cfeff48d25bc6b9aa44febb597e5d62c5c57`) created two fictional tenant rows in one disposable table. The exercising current owner role was actually NOSUPERUSER/NOBYPASSRLS; the application role owned nothing and held no membership in that owner. ENABLE and FORCE RLS remained true throughout the measured operations. These connections used the fixture administrator's login with SET ROLE, not an actual deployed application login; the measured policy behavior must not be reported as login-custody qualification.

Under ACCESS EXCLUSIVE, the owner installed a temporary, owner-only SELECT policy, read both tenants, and removed the policy before commit. The same schedule was exercised with rollback after the read. In each schedule two independently connected readers entered measured PostgreSQL lock waits. After release both readers saw only their selected tenant, and the temporary policy was absent. Switching to the application role inside the policy-owning transaction also exposed only its selected tenant. This is evidence for those schedules; it is not exhaustive cache, isolation-level, prepared-before-lock or pooler qualification.

The application role was refused migration access with42501. `row_security=off` alone also returned42501; that setting does not supply complete visibility. A restrictive-policy control was explicitly refused before seeding, avoiding silent partial population. [PostgreSQL RLS](https://www.postgresql.org/docs/17/ddl-rowsecurity.html).

`result-02.json` contains the actual observations and verified cleanup. Existing PG18 image `2ba9ca5f…67e7a`, loopback9817, exclusive fixture label, 1GiB/2CPU/256PID and no pull. Container and volumes were removed after label verification. `result-01.json` and `preflight-01.py` preserve the initial filesystem-sandbox Docker-socket denial; no fixture existed from that attempt. The authorized bounded retry succeeded. No cloud, credentials, provider, product migration or Git mutation occurred.

## Recommended exact integration scope

Replace only the origin migration's hard role-attribute prerequisite. Retain its existing transaction and source-table ACCESS EXCLUSIVE locks. After the new reservation table has ENABLE/FORCE RLS and its normal tenant policy, temporarily admit:

- SELECT on reports and ai_runs to the actual migration owner, for complete reservation seeding;
- INSERT on the newly created reservation table to that owner, for the two existing seed statements.

Drop all three temporary policies immediately after seeding, before proceeding with the remaining migration. Do not disable RLS, grant BYPASSRLS, create a permanent cross-tenant policy, or change application grants. Refuse unaccounted restrictive source policies and an applying role reachable by the application role. Existing opaque reservations, legacy-unknown treatment and source minimization remain intact. No migration SQL has been substituted on the strength of this mechanism test alone.

The next actual qualification must execute the complete composed migration as a non-super/non-bypass maintenance owner, including both source tables, malformed/foreign references, multi-tenant reservation conflicts, registry INSERT checks, view ownership, grants, rollback at multiple seed/install points, concurrent readers/writers and post-commit application behavior. It must also preserve the ancestry cure under development. Existing RDS role provisioning and the entire migration chain still require their later actual deployment qualification. This is a local route to test that preserves the selected AWS direction, not a claim that cloud compatibility or the full privacy flow is complete.
