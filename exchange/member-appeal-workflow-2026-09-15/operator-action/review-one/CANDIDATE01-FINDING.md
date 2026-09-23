Candidate01 source finding — 2026-09-16. T0/off-cliff, report-only.

Subject: `../candidate01/session.py`, SHA256 `c3bd068dec66e6d735ee7fcc5a2a4c62588e71a5e39b035b78abcc73e3c3a0a3`. Exact `session.patch` SHA256 `b3e112e20a33fbc4017a4ebf8b38df2dba0424fce60939a26b3fccf9b7ff7e1e` matches the captured-parent diff.

**P2 — Valid tenant UUID spellings acquire an undocumented refusal.** `operator_for_action` canonicalizes caller tenant at line 518, but compares the raw signed `tid` against it at 523 and 535. The shared `_valid_operator_claim` instead matches raw `tid` to the configured tenant string, and login/minting preserve that configured string. The owned-transaction helper canonicalizes UUID input. Consequently a correctly signed cookie minted with a valid brace-wrapped (or applicable uppercase) configured UUID can satisfy the existing claim rule but be rejected by the new action helper in the correct tenant transaction. The final returned-tenant comparison would also require canonicalization if only the first comparison were fixed.

Falsifiable schedule: configure the fictional tenant using its brace-wrapped UUID spelling; mint the ordinary operator cookie from that setting; enter the owned transaction for the same UUID; compare the existing guard with the new action helper for the same active seat. The new raw/canonical comparison refuses before its locking read. This is a source-derived prediction; no runtime or database reproduction was performed here.

Preserve the existing deployment/claim binding, then normalize the validated token tenant for the owned-tenant comparison, SQL, returned identity and final check. Do not silently require a newly canonical environment spelling. Candidate01 is not approved pending this disposition.

The remaining inspected sequence places exact operator SHARE locking before the active-seat read and final shared token verification; source inspection found no further material defect. No test/concurrency/privilege evidence is asserted. I authored the preceding assessment, not this Python implementation.
