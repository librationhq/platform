# Operator-action source review

T0/off-cliff, independent source review. I built none of this candidate. I read the assessment, complete candidate session module (including a separate read of the truncated middle), exact predecessor delta, captured transaction owner, operator schema and actual `oidc.ct_eq` implementation. No candidate or database execution occurred.

**Bounded source approval; no actionable defect found.** The patch exactly reproduces the difference from captured session `afbc7c54e9d229352571674b3eaa201240bc24972a76f3efe485553068d60c56` to candidate01 `c3bd068dec66e6d735ee7fcc5a2a4c62588e71a5e39b035b78abcc73e3c3a0a3`.

The common `_verify_token` repair belongs in this shared seam. A non-string or non-ASCII credential now refuses before the ASCII signing operation; signed Boolean/non-finite expiry values are rejected explicitly. Valid finite integer/floating expiry remains subject to the existing strict `exp < time.time()` comparison, including its unchanged equality boundary. Minting, HMAC/key behavior, TTLs, cookie format/flags and flow type checks remain unchanged. Consequently `require_operator`, the existing transactional reauthentication helper and `_read_flow` receive the same malformed-credential repair. No caller-specific bypass or second verifier policy is introduced.

`operator_for_action` first requires the caller's registered same-tenant READ COMMITTED transaction. It verifies the cookie and deployment/owned-tenant match, locks the exact operator row `FOR SHARE`, then obtains the existing active-seat projection and re-verifies the unchanged cookie after database work. The row lock conflicts with disablement, deletion and identity updates; the later read can observe changes committed before admission. Final checks bind the witnessed seat, locked UUID and cookie tenant. Re-reading the signing key also permits a rotation during a wait to refuse. There is no second checkout, write, commit, cookie change or external provider call in the new helper.

Malformed/absent/foreign/unknown/disabled credentials use the existing flat 401. Ownership/configuration and database failures are not broadly caught and mislabeled as credential refusal. Admission grants only the witnessed identity: no case, role, shield, protected-content or proposed-owner eligibility. The supplied tenant remains a trusted server input constrained by both the owned transaction and existing deployment tenant.

The docstring correctly preserves the distinction between successful savepoint release and containing-savepoint rollback, and requires reacquisition after rollback or substantial later waits/work. Expiry remains an admission-time observation, not frozen time. Multiple-seat and downstream writers still need a common lock order. Logout remains stateless; copied cookies are not durably revoked by clearing one browser.

Actual lock/expiry/key-rotation schedules, malformed-cookie behavior through existing consumers, fixture privileges and cleanup await independently reviewed runtime evidence. This approval establishes neither production grants, real IdP identity, a complete authorized appeal producer nor landing readiness.

| Read binding | SHA-256 |
| --- | --- |
| Assessment | `da5da6e43e73cc2ac47295aa7c32acabf507be3c065a1b1737d8cf7cb9c82d8b` |
| Candidate01 session | `c3bd068dec66e6d735ee7fcc5a2a4c62588e71a5e39b035b78abcc73e3c3a0a3` |
| Exact patch | `b3e112e20a33fbc4017a4ebf8b38df2dba0424fce60939a26b3fccf9b7ff7e1e` |
| Captured tenancy | `bca1aee2214b29b47b7657806dee6b43cf78b9e8e0a93732885fab32642dd784` |
| Operator schema 0092 | `e5e1a2bb6675fcedf634bd5f62c132589b84d0b2cf7d55e99a07c8f3fafa604d` |
| OIDC module, selected comparator read | `2f404deacd34e3d141babb48606fe882d1b426396bbff22bcd0216de6dcc30de` |
