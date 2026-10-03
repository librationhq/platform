# RET1/U4 incumbent baseline installer inventory

## Result and scope

**Complete fixed-main source inventory; installation UNRUN.** The selected baseline is all 128 incumbent numeric migration files, in the actual sorted db_util order. It is not a smaller manufactured schema. All are regular Git100644 blobs, IDs0001 through0128 exactly once, totaling973880 source bytes. No source is dropped. The source selection can now be bound to a future separately reviewed installer, but this report creates no executable installer or runtime authority.

T2 read-only ordinary investigation, off the runtime/canon cliff. Requested GPT-6.1 Sol High; no served telemetry claim. D is inventory investigator, F owns the backend cure, and B owns the independent legacy seed/product checking. D does not accept D's own R2 SQL.

The whole controlling brief is4754 bytes/SHA256 a4c686fd406d70623c1dc7011fb3d5213476abe721945a5f0e3feede07b85851. Actual origin/main was checked before and after enumeration and remains f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. No fetch or working product checkout was used.

## Closed identity record

The same-stem JSON is36819 bytes/SHA256 ddb88213c582ab115743c82b82dec6d626c2c63a0a2f2c37d21fe59bd876706b. It supplies every exact repository-relative path, Git blob, byte count, SHA256 and mode, the actual main tip, closed selector, order and inventory command. The command is git -C C ls-tree -r -z origin/main -- db/migrations; selection reproduces the incumbent flat [0-9]*.sql glob, then exact path sorting. Every selected file was read through git -C C show origin/main:<listed path>, and every Git blob ID was independently recomputed as SHA1 of the native Git blob header plus those bytes. Numeric count/uniqueness/contiguity and full path closure were checked. Only authored identity records were saved; no source tree was duplicated.

Hashing all source bytes and searching finite patterns is not a complete semantic read or audit of all128 migrations. Main custody identifies inherited baseline behavior; it does not prove the new selected backend can install it or that all its runtime functions are safe/correct.

## Actual incumbent install protocol

Complete fixed-main packages/spine/tests/db_util.py was read:3843 bytes/SHA256 1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673.

- MIGRATIONS at28–29 is the sorted numeric flat glob.
- start_db52–78 removes its fixed worker-named container, starts the mutable pgvector/pgvector:pg18 image with a mapped TCP port and fixture password, waits for readiness, then feeds each migration's complete bytes to docker exec -i ... psql -U postgres -v ON_ERROR_STOP=1 -q.
- It uses one native psql call per file; the migrations carry their own BEGIN/COMMIT. A nonzero child raises with native diagnostic text. Its ledger inserts use the source's apply-harness placeholder, not this manifest's computed actual file SHA. This inventory does not claim the old helper wrote authenticated digest receipts.
- stop_db81–82 removes that worker resource with the helper's fixed removal tuple. This is inherited test setup, not authorization to run it, remove a pre-existing container, expose a mapped port, pull a mutable image or substitute its resource custody for the new owned fixture.

The new backend must bind the same complete source chain while using the separately selected immutable image/owned isolated resource/installer custody. No new runner or harness adaptation was authored here. A future installer must record actual each-file exit/diagnostic/transaction result and source binding; the JSON alone is not an application receipt.

## Concrete native clauses inspected

The finite source search covered all128 authenticated blobs for extension/language creation, line-leading psql meta commands, shell/include/file/program/network/FDW/dblink/COPY operations and dynamic EXECUTE. Relevant actual clauses were expanded:

| Source | Interpreted span |
|---|---|
|0001_tenants_and_rls.sql|whole1–70: schema, ledger, tenancy function/RLS and fictional seed|
|0034_the_type_gate_survives_replica_mode.sql|whole1–61: full catalog DO/quoted ALTER-trigger statement|
|0035_the_ri_hardening_becomes_a_law.sql|whole1–114: full hardener, event-trigger body and creation|
|0046_the_hardening_stops_naming_its_tables.sql|whole1–126: full replacement hardener and native clauses|
|0047_the_hardening_stops_naming_its_schema.sql|full harden_graph_ri body55–76; the truncated middle was explicitly recovered|
|0109_a_stated_line_may_not_reverse_itself.sql|whole1–170: full native predicate and DO validation block|
|0092_the_seat_gets_a_witnessed_name.sql|25–46, including complete pgcrypto creation/comment context32–38|
|0015_console_read_path.sql|70–105: exact role/schema/grants and view start|
|0017_console_definer_view.sql|45–85: exact owner role/grants and view start|
|0031_the_graph_release.sql|155–200: both exact roles/schema/grants/owner/view clauses|
|0116_the_role_that_rls_binds.sql|whole1–83: exact runtime role, membership, grants/default grants|

All their complete blob identities are in the closed JSON. The inherited migrations beyond these interpreted spans remain source-bound, not independently semantically reviewed here.

Observed installation prerequisites and effects:

1. Baseline0092:38 has the one found operative CREATE EXTENSION IF NOT EXISTS pgcrypto. No other extension/language creation was found in the searched baseline. The LANGUAGE occurrence names were only sql and plpgsql (15/88 raw occurrences); these are function declarations, not package installs or language creation. pgcrypto support files/library and native load must still be established on the actual target server. A SQL extension declaration does not fetch a package or prove its local presence.
2. The five actual dynamic-statement sites are0034:53–54,0035:75–76,0046:67–68,0047:73–74 and0109:144–146 (the last statement spans three lines). Their complete clauses use catalog-derived identifier-quoted ALTER TABLE ... ENABLE ALWAYS TRIGGER or SELECT validation. These are internal database operations; EXECUTE FUNCTION trigger declarations and GRANT EXECUTE are not shell execution. Ordinary comments mentioning copy/load/proof are not operative outside-database calls.
3. CREATE EVENT TRIGGER graph_ri_stays_always at0035:107–109 and internal RI-trigger hardening require the genuine privileged installer. Baseline0015/0017/0031/0116 create five named NOLOGIN/NOSUPERUSER/NOBYPASSRLS roles and grant specified memberships/object rights. The complete baseline expects a fresh owned cluster/database with those roles/objects not already occupying their names; no drop/reuse authority is inferred. A superuser installer is distinct from the non-owner runtime LOGIN and its effective/session authority.
4. No line-leading psql include/shell/meta command, FDW/server/dblink/http operation, COPY PROGRAM/file transfer, external function language, server file access, LOAD operation, ALTER SYSTEM or CREATE TABLESPACE/DATABASE operation was found in the finite searched migration set. The additional apparent LOAD/COPY matches were comments and were classified as such. This bounded result is not a universal proof over every PostgreSQL built-in, trigger callee, future function call or extension implementation. Actual isolated-server behavior remains to be observed.

Thus the inspected explicit install clauses do not require a provider connection or outside-DB executable supplier, apart from already local PostgreSQL extension/library support. The isolated fixture must enforce its actual no-egress/resource boundary; source searches cannot replace it. The held evals SQL and consumers are not migration inputs and were not read.

## Concrete sequencing and current binding debt

The exact order is:

1. all128 immutable baseline files in the JSON order;
2. B's exact separately authored/reviewed fictional legacy seed, BEFORE successor installation;
3. current unallocated SQL R2:206470 bytes/SHA256 9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432.

B's seed is a separate still-required input, not supplied or invented by this investigation. No fabricated pre-successor history, receipt, authority, clock or role values are selected. Existing state must not be reconstructed from a latest head to satisfy a historical predicate. No migration number is allocated here.

The actual current SQL-INTERFACES is16456/4484db9f2cca63910b3453a8646f1037fc23b52e70fd3a7886a806dffe2452fd. F's historical Python MANIFEST14285/74c459df8b93dfaf3c8c8f45873f504c533232bdf30c9034eb37e19cf4f1f6b4 retains an older interface pointer; a future installer/capture must bind the current SQL/interface rather than claim that historical manifest is the current composition. No manifest was edited by D.

R2's existing install prefix6–24 creates two private NOLOGIN owners/schema, requires local plpython3u extension and public.digest(bytea,text)/public.gen_random_bytes(integer), and rejects runtime owner membership. These are concrete unperformed prerequisites, not my acceptance of my own SQL. The genuine installer and later seated non-owner LOGIN roles, owners/default ACLs/native trigger state and exact function-source transport must be separately observed.

## Finite next qualification obligations

The independently construction-checked image is sha256:be00fbbf7442f37197c6ae60ac62ba55782987850b884fc4190c2af98be030bd, linux/arm64. Construction bound11 component hashes and18 APK signatures; it did not run PostgreSQL/PLPython or initdb. Only a separately reviewed/dispatched owned backend may establish:

- actual UID70/volume/socket initialization, PostgreSQL build/platform, isolated startup and cleanup/resource custody;
- local pgcrypto and plpython3u support/install behavior, real privileged installer versus authenticated non-owner runtime sessions;
- embedded Python ABI and its actual path/startup/flags, stdlib json and new uuid/direct dependency/optional native _uuid closure; CLI -I/-S behavior is not PLPython evidence;
- actual source pairing for all five current PLPython bodies (input_defect, reporter, house_prose_canonical, run_valid, report_ancestry_ids), current private names, fixed paths/owners/ACLs, canonical formatting and no-echo/resource failure behavior;
- exact baseline per-file results, B seed custody, successor installation/schema/types/deferred guards and complete fixture/query/driver binding before any behavioral witness claim.

The already admitted inputs are the128 source blobs/JSON, selected immutable construction result and frozen seven-file recipe, current R2 migration/interfaces and frozen lifecycle/U4 contracts. The recipe's historical QUALIFY.sql is json-only and names a historical canonicalizer; it is not a full five-body or actual current SQL-name qualification. This assignment authors no replacement qualification executable. B's independent product door is distinct from this inventory and no product/body-runtime result is inferred.

Only the named new inventory MD/JSON were written. No source copies, product/test edits, imports, SQL, test execution, container/package/network/provider/paid action, Git mutation, CI/main/sealed/private/vault/transcript/client-state/raw37/Q42 artifact or held input occurred. One guessed0001 filename was absent; the actual first path was resolved from the admitted baseline names, with no content from the absent path and no guard refusal. No actual guard refusal occurred. **STOP — complete source inventory and finite prerequisite facts returned for root/F preparation.**
