*Saved verbatim from the report of maker 9084 on F-B1; nothing below this line is added or removed.*

# Unit9007 restore observation — maker9084, SOURCE ONLY / UNRUN

Frozen2026-11-12T16:07:21Z. Requested Sol/high; actual served identity/effort unexposed. Maker, never checker. T2 fictional test observability only. Owned clone `platform-f-9007-bootstrap-ri`, HEAD `ba43394a4a63f9331cbb3c36ef23b7b0de0ace7b`.

Changed only `packages/spine/tests/test_hardener_names_its_catalogs.py`. New SHA256 `f38d98ea89a0547ef51cfe25d637203e00b013ff1c1492a7c37ff38be5d62ff4`. Exact prior d222 V1 source saved as `test_hardener_names_its_catalogs.v1.py.txt`; `V1-V2.diff` is the +16/-2 narrow observability delta. `FULL.diff` is the whole candidate path diff against committed base. `SOURCE.sha256` pins the new file. Root notified of freeze; no later edits.

Added stdlib difflib and one small diagnostic helper that emits every changed unified-diff hunk from decoded source/restored dumps, labelled source-schema/restored-schema or source-data/restored-data, without an arbitrary output limit. The existing exact byte `assertEqual` comparisons remain; their actual values are merely captured once and supplied unchanged, with the complete diff as the custom assertion message. Backslash replacement is diagnostic decoding only, not comparison input. No new normalization, whitelist, alternate success condition, persistence environment variable or framework.

All original schema/data/function/callback/ledger/census/replica assertions, SQL, controls,120s bounds,256 backlog, actual restore invocation and exact database cleanup remain unchanged. Schema equality still fails before data comparison if unequal, matching the original order. This change makes the mismatch observable; it does not decide its cause or authorize accepting it.

Read the terminalV2 failure excerpt and verified raw log SHA `a707641750bffd2e17b9a14ec594bae00cc7cda3e3d054b26ba77b9c773319d2` at `units/9007/execution/hardener-312-v2/raw.log`. The retained excerpt abbreviates both large byte strings at the instruction-length CHECK difference and supplies no complete schema delta. I draw no formatting-harmlessness, data-equivalence or completed-restore-acceptance conclusion from that abbreviated message.

Actual tests/imports/compilation/builds/DB/Docker/socket/process/resource operations/commit/push=0. Source readback/hashes/diffs only; `git diff --check -- packages/spine/tests/test_hardener_names_its_catalogs.py` exited0 with no diagnostics. No other core file edited. This delta needs an independent source reading, then root's meaningful restore rerun on these exact bytes. Unified-diff completeness and failure rendering remain unexecuted here; external log/UI truncation is outside this helper's control.

Next: independent source reading, then root-controlled runtime to expose the complete actual mismatch. Source work stops here.
