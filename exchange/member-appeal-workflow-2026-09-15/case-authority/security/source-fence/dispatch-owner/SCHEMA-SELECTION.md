# Retained correction-origin SQL selection

T0/off-cliff, source-only investigation. **The missing origin source is the retained v3 `0127_correction_snapshot_origin.sql`, SHA `5f7dabc2f9939f5833ded581cd37ddbd420f70c5ff820dd697c21c95af3b1a88`.** Both inspected v3/v4 source manifests select these exact bytes and name correction-audience-anchor's same-digest proposal as parent. V3 integration inputs corroborate the selection. This establishes retained source identity, not enactment, approval of the complete historical composition, or authority to apply SQL now. No target imports, SQL execution, schema copying or dependency installation occurred.

The case rehearsal manifest's ordered `sql[:132]` comprises historical 0001–0123 plus nine selected prospective schemas. It contains none of retained 0125/0126/0127; entry 133 is the old case-only fixture and must not be carried into a dispatch fixture. Only this manifest list and the finite sources below were inspected/rehashed, not the historical 62-file composite.

## Origin prerequisite and guards

0127 adds UUID `correction_source_notice_id`, `correction_source_approval_id`, `correction_source_snapshot_id`, and integer `correction_source_audience_idx` to `impact_snapshots`. All-null historical origins remain valid without backfill; otherwise all four must be present on a harm-correction snapshot. Tenant-coherent notice, approval, snapshot and card/audience FKs accompany a new `(tenant_id,snapshot_id)` unique key. The existing whole-table ALWAYS INSERT-only guards cover the added fields.

The ALWAYS BEFORE INSERT capture trigger checks READ COMMITTED, takes both canonical card/lineage advisory keys, then locks the source notice, audience and card. It checks the exact current source approval/audience, the approval's typed UUID snapshot spelling, same-card snapshot identity and source lineage/context (`criteria_version`, `graph_release_ref`, `threshold_versions`). This is relationship evidence, not proof of harm. **It does not acquire source X** or repair a direct writer's preheld lock inversion. Caller entry and combined trigger ordering remain separate qualification obligations.

Its SQL dependencies already exist in the 132 prefix: audience primary key from 0003; tenant/card coherence from 0004; notice/approval keys, snapshots, RLS and immutable guards from 0006; harm-correction columns from 0086. Existing 0035/0047 DDL RI hardening applies to the new FKs. 0127 has no SQL dependency on 0124, 0125 or 0126. Its SECURITY INVOKER trigger needs the real source reads and row-lock privileges; no new role or broad grant is supplied here.

## Smallest later fixture selection

For the four-column origin prerequisite alone, the exact 132 prefix plus retained 0127 is sufficient in source. For a dispatch rehearsal preserving the selected v3 database behavior, recommend **132 prefix → retained 0125 → retained 0126 → retained 0127 → new fictional dispatch-only fixture**, after root reviews/accepts those exact SQL sources. Do not renumber them or copy the unrelated historical 0124 private-review migration.

0125 separately adds actual freeze-episode pointers and replaces the existing attribution trigger; it does not supply origin columns. 0126 separately installs preflighted, deferred ALWAYS card/audience/notice hold checks, including terminal/live-notice and protect-complete invariants. Those are meaningful commit constraints, not prerequisites referenced by 0127 or missing columns queried by the selected lock helpers. Omitting them would therefore narrow a rehearsal's behavior even if origin INSERTs compiled. 0126 requires a migration role with complete visibility and lawful existing tuples; it does not silently repair historical rows.

A later ordinary-role fixture must retain all guards, establish the real source approval/snapshot/audience relationship for a correction, seed the source fence and hold lawful card state, and use the selected compose/correction-origin modules. NULL-origin structural seeds do not exercise the new capture path. Full runtime/module/role closure, post-wait lock schedules and dispatch acceptance remain unqualified.

## Finite bindings

Prefixes: `V` = `exchange/console-server-composition-2026-09-15/v3`; `R` = `exchange/dispatch-recovery-implementation-2026-09-15/v4`; `S` = `exchange/member-appeal-workflow-2026-09-15/case-authority/security`; `M` = `db/migrations`. Whole-file custody hashes do not imply a full import audit; source reads were the relevant definitions described above.

| Input | SHA-256 |
| --- | --- |
| V/source-manifest.json | de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de |
| V/integration-inputs.json | e871dfd9ff0993e4b6d0fea67de77c8b7dd507844ce91b64dbb25ab5c16c880a |
| R/source-manifest.json | 5a5d2e1365e1b2bcec88c78819bc1bacdbde43c0f92d7b4e1d08b92283138f34 |
| S/case-access/sql-rehearsal/SQL-BOUND-FILES-v2.json | 5c8d53f0d30a1fb187f1a764a0ba583a3dcbea0a3a834e401ee727944f21111a |
| V/files/db/migrations/0125_the_switch_names_its_actual_episode.sql | 2a033f2e4d0c6ac24a86a3ecc179fcbcbd99215565a111e7879fad6966c40ecf |
| V/files/db/migrations/0126_committed_cards_keep_their_holds.sql | 4c4717fae88d152fac2fafac5c9b09c1f5f9287fa4f17cbe8c85610ec217c044 |
| V/files/db/migrations/0127_correction_snapshot_origin.sql | 5f7dabc2f9939f5833ded581cd37ddbd420f70c5ff820dd697c21c95af3b1a88 |
| M/0003_cards_and_tuple.sql | 4a46525ac69891c490b6a073c730ebfec33c416e3b21abc88b03883298df597d |
| M/0004_intake_and_cures.sql | ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04 |
| M/0006_approvals_and_projections.sql | cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd |
| M/0035_the_ri_hardening_becomes_a_law.sql | ed6db61ec5572fa2a04772b79223787069b664a7e19a0e334ac8e5b9b3c52fe5 |
| M/0047_the_hardening_stops_naming_its_schema.sql | 669fdb1db106ec2e84b78b5c63cf7518504ed6ebe6a63aa9334fa754cd6e1fa6 |
| M/0086_the_lineage_split_a_confession_is_not_an_assessment.sql | 05e3b60c5b3ed66428a44188c9afbed1137c19b463e7daffcfce110364875020 |
| V/files/packages/spine/correction_origin.py | a8f88ca920091c46ed621f035753d15e1ca0e6a7ed182cbbcc4b491fa370efec |
| S/source-fence/dispatch-owner/compose-candidate01/compose.py | 3d2203a750fd4ec1957ab805797d3a7490a9e0467c2567b5ff96485c0a29de44 |
