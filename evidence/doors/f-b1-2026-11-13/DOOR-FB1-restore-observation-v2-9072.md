*Saved verbatim from the report of door 9072 on F-B1; nothing below this line is added or removed.*

# Unit9007 restore observability delta — reviewer9072

Signed 2026-11-12, independent reviewer9072; requested Sol/high, served identity/effort unexposed. **SOURCE-CLEAR for diagnostic observability only. No assertion weakening or supported material defect found. Runtime SAFE and the restore failure remain unresolved.**

Live hardener test file matched frozen SHA `f38d98ea89a0547ef51cfe25d637203e00b013ff1c1492a7c37ff38be5d62ff4` before/after review. Whole maker REPORT.md (`95d7298f5a5a680d9b218826cf7b1b4e7d01ec3f029a3693680cbb0c407144b6`) and narrow V1-V2.diff (`3e8e431fe109de66f71070f83c208dd9ff8861c67e8c88d3f0075b1564aeb010`) were read. Independent comparison against saved V1 confirms its prior d222 pin and exactly +16/-2: difflib import, diagnostic helper and local result variables/custom assertion messages.

Both original exact byte assertEqual conditions remain. Each actual dump is obtained once, with identical arguments and existing normalization, then compared to the same source bytes. UTF8/backslash decoding and splitlines affect only the diagnostic message. All changed text hunks are supplied through unified_diff without an imposed output cap; no normalization/whitelist is added to acceptance. Existing schema-first, then data, then replica-control order is preserved: a schema mismatch still blocks later checks. SQL, controls, backlog, timeout, equality, ledger/posture/census, RI assertions and exact owned-database cleanup are unchanged. Failure-output retention still depends on the outer raw-log mechanism; helper source alone proves no rendered completeness.

The prior raw log independently matches `a707641750bffd2e17b9a14ec594bae00cc7cda3e3d054b26ba77b9c773319d2`:22 tests, one restore failure. It records472 restored pending hardening and256 bulk hardening timings, but no completed restore acceptance follows. No harmless deparse/formatting cause, data equivalence or successful later replica probe is inferred from its abbreviated preview. This delta exposes evidence; it supplies no cure or alternate success condition.

No tests/imports/compilation/builds, DB/resources, product edits or release by this reviewer. Root's diagnostic rerun and whole actual delta remain necessary. This new test-file pin replaces only d222 in prior review applicability; all product-source, authority and runtime limits remain.
