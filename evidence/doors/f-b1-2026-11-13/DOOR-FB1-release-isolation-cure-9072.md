*Saved verbatim from the report of door 9072 on F-B1; nothing below this line is added or removed.*

# Release fixture isolation — independent reviewer9072

Signed 2026-11-12. **SOURCE-CLEAR for root's narrow class-boundary proposal; no supported material defect or weakened oracle found. Actual complete release acceptance remains RED/pending rerun.** Root is maker; I did not author, apply or execute this cure.

Read whole REPORT.md (`6f831ff0546e2c3675093022d0b603481f8ee84aca8c401e43ab7183ce726930`), whole PROPOSED.diff (`848628f9092b386e503cdaa0ddf2d6aa746f495eec15206b031168cd3f352c4a`), actual fixture/recovery source and exact terminal trace. Before snapshot matches `ad73d2e2a18e8e86e1062636abb627e1c92356baa75f43ad028aa1d8c438134f`; candidate matches `a24641dd4d3386390df4e1ef7188d593c4c8c5decc04dd14aacdcdd8fa1b6895` before/after inspection. Live product remains ad73, so this is still an inert proposal. Literal diff changes only one class name and adds the second direct fixture subclass/comment; no function body changed. I executed no AST/import/test.

## Actual cause

Raw log verified SHA `de92fe1cb90c13c854c939c812c2a9b9afd81caad5cb4fabe5fbcec2ee8939c1`:21 tests,20 successful/1 failure,874.938s. The exact failure is initial `self.run_release()` at old line670, before the disconnect loop. It captured45 and applied0001–0014, then unchanged0015's unconditional CREATE ROLE spine_console_reader failed because that cluster role already existed. No checkpoint/receipt/rollback/zero-target retry assertion from this method was reached; its recovery behavior is neither passed nor disproved.

Both real-corpus recovery methods shared one `_MigrationReleaseFixture.setUpClass` container. Per-method setup/cleanup creates/drops databases, which does not reset cluster roles. The preceding successful47-prefix method created the role in the same cluster. This source lifecycle plus the actual named-role error supports the isolation diagnosis without inventing a product recovery defect or treating the aggregate RED as green.

## Cure and invariants

`BootstrapPending47Recovery` now contains the existing pending47 method; `BootstrapReleaseRecovery` contains the existing disconnect method. Both inherit the unchanged fixture directly. Each therefore receives its own owner-labelled container/class cleanup and only one full historical bootstrap in that cluster. No recovery subclass inherits the other's test, and the fixture base has none: source-count remains20 methods. The class names preserve pending47→disconnect→ordinary-class ordering. The18 ordinary methods remain in their original class.

All assertions, original SQL/capture, proxy faults, named failures, ledger/timestamp checks, clocks,60s commands,90s client waits and15s checkpoint bounds remain identical. There is no role deletion/IF-NOT-EXISTS, history rewrite, callback disable, weakened cleanup or new framework. The extra fresh container is the exact isolation dimension missing from database-only reset. Runtime must still demonstrate its lifecycle and all previously unreached disconnect assertions. Rerun the complete release20 on312/314, not only the formerly failing method; source-clear supplies no result.

##312 maintainer carry-forward

The terminal raw explicitly records the full maintainer J4 method `ok`; its actual source borrows LivingLoop's setup, which calls db_util.start_db for its own campus. Its migration seam imports infra/migrate, not test_migration_release; changing only the latter's TestCase boundaries does not change its consumed product/test functions. Root's saved2206-file unchanged check and actual raw support **scoped312 maintainer PASS** across this proposal, provided these inputs remain identical. No duplicate312 J4 is needed solely for this boundary change.314 J4 is still unrun and remains required.

Run metadata SHA `378c4c47e3593826180219fcdae8f73eda13528e2891bfd3c1bbfe69ff22fa09` and whole saved POSTFLIGHT (`d45e6724b40c50d97d0af621e7527767eb93650829e528cd70851fcdf58f1314`) were read: root records all3 observed IDs/19 known PIDs absent, allocated name/port free, no cwd-qualified worker candidates and no changed source. The second ps sampler timed out; descendant coverage remains partial. I performed no new probe and claim no universal child census. Passing J4 does not convert failed release20, whole unit or landing to SAFE.
