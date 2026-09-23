# Independent review of the preserved terminal-read successor

2026-09-23. Reviewer: `/root/ordered_observer_review`, independent of the maker. T0, off-cliff, report-only inspection of prospective T2 source. I authored no candidate code. No candidate import, database, transport, test, Git operation, canon edit or parked-package action was performed for this review.

**Verdict: the precise terminal numeric-read defect is resolved in the frozen successor at source level. I approve this source preparation for independently reviewed qualification work. This is not runtime qualification, an execution authorization, a landing approval or a complete-worker/Q5 safety claim.**

This report supersedes only the pending-cure disposition in the final section of `SOURCE-REVIEW.md`, SHA `44dff703ef6cb42e515d96fdc9a07330b84d30fc5722b50cd7691e73ec2adfaf`. That report and its explicit refusal remain intact. Its full lifecycle, ordering, SQL, accounting and import-closure review continues to apply to the unchanged source. Its runtime obligations remain open.

## Exact basis

| Artifact | SHA-256 |
| --- | --- |
| `BINDINGS-v2.json` | `7488164740ca6f16b78cf1d85aef7d9c341aa0f683bf870f18d511cda486adb7` |
| `candidate02/helper.py` | `c3313c64fe7c24c497afc88dc7d4486c8248f9cfe7c59f6be77a906cf5fe275f` |
| `helper-v2.py.patch` | `13d66fd83e19732d8456e115d082c6e8ebea8afe1fd7bee6dbdd8e8ad41e5a71` |
| `STATIC-VALIDATION-v2.json` | `c7da28e1c9f12eb9c095dcf966bab3530e2c91dd3c8d6835fccf52bcc7658aa6` |
| `TERMINAL-READ-CORRECTION.md` | `a98951503c507eb55fbcde3c7e1c48264a5a7554ee172547be14a3de4ef3ee6f` |

I read the whole successor helper and correction, compared the patch with the preserved helper, and independently inspected the relevant SQL and typed-value validators. The original `BINDINGS.json` remains `9b849e50d206bc9af5aa2eee8106c4504984ce181eb9862f2c5745d51d7974b6`; the original helper remains `fe833b2d6a49c991573937596838d2fcf03c4c4f206b0c158e675a88aea8da11`.

Using the isolated standard-library parser and hash tools, I independently verified 103 structured reference occurrences covering 63 distinct paths, with zero byte/hash mismatches. The helper is the only selected source replacement. The schema, its predecessor order, all other selected product sources, actual empty initializers and declared dependencies retain their previous exact bindings. Reconstructed unified diff equals `helper-v2.py.patch` byte for byte.

The named AST changes are `_COLUMNS`, `_convert`, and `TerminalRecord`; `_integer_json` is added. `TerminalRecord` changes only by removing function-local `json` imports in favor of the module import. All discovery, exact-ID read, settlement, v1 retry, production-refusal and nonpositive-projection function ASTs are unchanged. I independently recomputed 118 repository import edges over the same 25 nonempty product modules and four empty initializers; the edge set and external imports match the successor manifest. The extra repository edge imports the existing bounded `integer` validator. No legacy pipeline dependency enters the product closure.

## Why the cure is sufficient for this source finding

The inherited terminal identity and meter validators permit numerically integral JSON values with decimal representation. PostgreSQL JSONB numeric equality intentionally admits those values in v1 and v2 metadata. The v2 observer's strict integer representation does not impose a representation constraint on a numerically equal metadata field.

The successor selects `identity_observation::text`, `metering::text`, and `observer_snapshot::text`. At helper lines 55–70, the local decoder parses decimal JSON numbers into `Decimal`, checks finite/integral/nonnegative/int64 bounds, converts only the enumerated integer fields, and applies the existing strict integer validator. The identity list covers version and all three numeric counts; the meter list covers version, prompt/answer characters, incoming/outgoing tokens and latency. No other numeric metadata field is admitted by the closed SQL shapes. Optional null counts remain null. The existing `IdentityProjection` constructor still applies its field-specific bounds and shape checks.

Consequently an admitted identity count `1.0` reaches the typed projection as integer `1`, and admitted meter `9223372036854775807.0` reaches owned JSON and downstream projection as that exact integer, without an intermediate binary float. The default integer JSON parser remains exact for canonical integers. Observer format 1 has no snapshot; format 2 already requires integer representation for its numeric facts and cursors, so decoding its JSON text without `Decimal` does not create this mismatch.

No SQL or persisted row is rewritten. The existing-row-only v1 helper branch and the locked SQL comparison of every identity, fact and meter remain unchanged. Normalized Python integers compare equal to the admitted integral decimal metadata under that existing SQL equality rule. An absent terminal still takes the ordered path; this cure adds no new unsequenced creation, retry authority or health sample. The later nonpositive projector obtains integer values through the same corrected read before constructing its run.

The settlement-facts path is deliberately unchanged. `exchange/inference-attempt-store-2026-09-19/schema-v5.sql`, lines 355–360, already requires canonical integer text for its token counts, latency and observation time. Fractional representation is refused before the strict `SettlementFacts` reader. Extending this cure into settlement parsing would change a different boundary without evidence of need.

## Qualification still owed

Source inspection does not establish PostgreSQL execution, actual Psycopg conversion, transaction behavior or successful historical projection. The independent tests and reviewed instrument must include:

- Valid v1 and v2 rows admitted through the actual SQL entry points with decimal-representation identity counts and int64-max reported metering, backed by strict integer settlement/observer facts. Read and discover them through the real helper; assert exact values and Python integer types, including optional nulls and version fields.
- Exact helper retry of those histories using the retained IDs and normalized snapshots, plus a changed retry refusal. Verify unchanged stored JSON, one terminal/settlement/health sample and no additional POST. Historical reads after withdrawal remain historical and do not grant new dispatch authority.
- Actual nonpositive projection from an eligible decimal-metadata history, retaining exact counts and reciprocal run/event association. Reconciliation must not rewrite or silently drop the original terminal.
- Fractional, out-of-range and inappropriate null metadata refusals at their actual guards; fractional v2 observer facts/cursors and fractional settlement facts retain their distinct existing refusals. A helper-only fabricated row is insufficient evidence of SQL/read compatibility.

The original review's real synchronous observer/watchdog races, final-publication timing, control interruption, whole-prefix cursor ordering, partial-field accounting, COMMIT-uncertainty reconciliation, minimal grants and exact import-origin obligations remain. This successor does not supply complete-worker integration, Q5 event/shared-queue safety delivery, production served-model qualification, activation authority or any action on parked packages.

No unresolved source defect was found in this bounded successor review. Runtime qualification remains unestablished.
