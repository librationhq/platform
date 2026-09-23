# Independent runtime review — owned tenant transactions and scoped notice/session integration

2026-09-15; reviewer TWO; T0/off-cliff, exchange-only. **The observed initial COMMIT-boundary refusal is resolved on the frozen final runtime. No new material runtime defect was found in this bounded review.** This is not approval of the entire patch by a maker of none of its contents: I authored the natural deferred-commit regression subsequently copied into its proposed maintained test module. I authored none of the helper or API runtime. Another wholly independent reviewer is required for the complete delta.

## Exact subject and disposition

| Subject | SHA-256 | Disposition |
| --- | --- | --- |
| Final selection manifest | `ae37792828ab28aa42b54a495dce8296140bf4fdc74ad945341ac74eddda833d` | 58 selected files verified; not 58 newly reviewed implementations |
| Root five-target delta | `7a91df034e57ac0d4706c3d249ec880439d83d060876b06378189b79a6ef3d13` | Scoped runtime changes accepted; own copied test excluded from independent authorship claim |
| Combined six-target incremental patch | `0aba628ae5becf02b2c7c37918eda66a7ad5cf8a84177427718a5e12123eaccc` | Composition reconstructed; no blanket maker-of-none or landing approval |
| Foundation helper tenancy.py | `bca1aee2214b29b47b7657806dee6b43cf78b9e8e0a93732885fab32642dd784` | Bounded helper runtime accepted; ordinary helper-test integration remains outside this freeze |
| Final console_api.py | `6cca342a713cf81c55b162f3ead897e03229089c1e39bdca217c49160d58cfb2` | My actual initial refusal resolved |
| Final session.py | `afbc7c54e9d229352571674b3eaa201240bc24972a76f3efe485553068d60c56` | Scoped directory/current-session migration accepted |
| New api/db.py | `1ee11469bce223a5a4a710ed7ff6b87567674f0011c1ecc8ae2f36f40b67f63f` | Checkout and owned-unit composition accepted |

The baseline refusal remains unchanged in `BASELINE-REFUSAL.md`, SHA `adbdf2d40f3d7eb5405e8ecd2e04110d3cd27800c0101113c07d8621fc93d984`. Its two-method run had one actual failure and one passing control. Moving the named constraint mapping around the complete tenant-owned context, including COMMIT, is the cause-level cure; it does not weaken the terminal invariant or recast the original failure as a pass.

## Independent actual evidence

`final01` ran **four methods: four passed, no errors or skips**, in 16.0165 seconds including runner cleanup. The first two methods preserve the original probe logic; the two new methods challenge additional ownership and directory-lock boundaries. They use maintained fixture/setup and bounded lock-wait plumbing, not maintained verdicts.

1. **Actual deferred refusal and recovery:** a lawful resting terminal card, discharged audience and draft notice prepares successfully. Approval reaches the existing deferred `card_hold_i5` constraint at the real outer COMMIT (`CheckViolation`, SQLSTATE `23514`). The exact original probe now observes HTTP409, zero approval rows/events, unchanged terminal base and empty tenant/owner GUCs. A subsequent lawful rejection returns200 with one rejection event. No injected trigger or fabricated database exception supplied this refusal.
2. **Domain rollback and tenant isolation:** on one physical connection acting as `spine_app` (NOSUPERUSER, NOBYPASSRLS), a same-tenant savepoint inserts a row, changes the owner marker's SESSION baseline and encounters actual division by zero. Savepoint rollback removes the row and preserves the outer owner. The surviving row commits. A→B→A reuse hides it from B and exposes it again to A. An ambient transaction with the matching tenant alone cannot assert ownership; a following proper unit works.
3. **Authentication after real directory waits:** with a max-size-one client pool, GET approval review waits behind a tenant-directory row update; the signed session expires during that measured wait. Final rejection separately waits behind an operator-directory row update while the signing key changes. Both return401, record no act and leave clean idle context. These are actual PostgreSQL waits checked through the existing blocker instrument; the expiry clock and key are controlled fictional test inputs.
4. **Commit cleanup and replacement:** catalog checks establish FORCE RLS and a non-owner current role for `spine.cards`. Same-value SESSION assignments inside a successful owned unit leave both baselines empty after COMMIT. Manual ROLLBACK/BEGIN followed only by matching LOCAL tenant cannot impersonate the original owner. It is refused, cleanup reaches IDLE, and the next legitimate unit succeeds.

All **277 finite recorded inputs remained unchanged**. Candidate source selection took precedence over historical aliases. The runner refused an occupied worker or port, used the existing pinned PG18 image without pulling, bound only localhost9818, capped 1GiB/2CPU/256PIDs, and removed only label-owned worker4317 with its volumes. The completed capture records its absence. The pool configures `SET ROLE spine_app`; this establishes actual effective-role RLS behavior, not an independently authenticated production login or a transaction-pooling proxy.

I also verified all58 selected source hashes and both parent manifests, compiled55 Python sources, and reconstructed both five- and six-target patches against their named originals with zero fuzz/offset and exact resulting hashes. The helper preserves the complete original file prefix and all three old guard-function ASTs. All47 root evidence bindings match. My copied regression's method AST matches the original exactly. These custody checks do not count as behavioral tests of every inherited file.

## Runtime assessment and copy classification

The helper requires an idle autocommit synchronous connection, enters an explicit READ COMMITTED transaction, and combines a same-thread connection registry with a random LOCAL marker. Same-tenant domain savepoints retain ownership. Exit validates the owner, clears SESSION baselines and reapplies LOCAL context through deferred COMMIT checks. It intentionally does not acquire or reset a pool connection, grant tenant access, or sandbox arbitrary trusted SQL. Manual prior commits cannot be undone by detecting them afterward; cooperating callers remain part of this interface's boundary.

The API factory owns checkout through successful COMMIT or rollback. Session's cookie/password/validated-subject directory paths use this unit. Action reauthentication verifies the current token and directory on the already-owned acting connection after the existing notice/parent/freeze/actor locks, preserving the current five-field identity and review-key comparison. The changed exception boundary preserves the narrow named-hold409 mapping; other database failures are not newly swallowed. Source inspection found no new action authority, SQL privileges, schema, body-provided actor path or extra checkout after these locks.

The correction test fixture now creates an actual approved source, captures its fictional recipient through the existing mechanism and composes a correction. Its revised assertions preserve the source's approval/event while forbidding a new correction approval/event; counting two approval events on the successful source-plus-correction path is justified. This repairs a false fixture premise and does not establish the complete human nomination/reopen journey. Root's candidate02 40/40 and candidate03 5/5 are overlapping maker runs, not45 independently executed cases.

The following seven new internal diagnostic literals are **routine technical validation copy under the selected D10 bounds**, not founder-authored policy or an enacted wording delegation:

| Literal | Factual basis |
| --- | --- |
| `Tenant transaction requires a valid tenant UUID.` | Validates the helper's accepted tenant input types/UUID parser. |
| `This caller does not own an active transaction for the requested tenant.` | Reports absent/mismatched thread, connection, tenant or active owner. |
| `The active tenant transaction context no longer matches its owner.` | Reports LOCAL tenant/nonce/isolation mismatch. |
| `Tenant transaction requires an idle autocommit connection.` | States the entry connection mode, not permission to run tenant queries outside a transaction. |
| `This connection already has a tenant transaction owner.` | Reports a duplicate registry owner. |
| `Tenant transaction requires READ COMMITTED isolation.` | States the required transaction isolation. |
| `Tenant transaction refuses inherited tenant context.` | Reports pre-existing tenant/marker settings at entry. |

They describe mechanisms and preconditions without claiming delivery, consent, safety, a new access grant or successful persistence. The API delta adds no user-facing literal. Initial D10/guard enactment remains reserved; this review performs none.

## Limits and frozen evidence

Only the helper, three directory paths and named notice review/approval/refusal paths are qualified here. Other tenant-query units, real transaction-pooler multiplexing/reset behavior, full role/zone/shield/purpose authorization, complete current migration ordering and privileged deployment remain unqualified. The historical127 component is not P0 integration. The helper's29-method packet harness has not thereby become ordinary gate coverage. No full oracle, native client, provider or real-data execution occurred. The strict dispatch wire/event P0 and other full-platform obligations remain open.

- Independent probes: `successor_probes.py` — `c551b56558c8d45641b54522fbf901e1b172dcc3102c5f9381c0d37fd0460f5a`.
- Actual results: `final01/results.json` — `3b7d5fb1cf95a7291c21efcfb745c48e44bb8b8c3f043aa4bd44c3e7680b3234`.
- Actual test transcript: `final01/tests.txt` — `98b4d36cedeb6a0af90738f32ba824bfe1adc0655e63927369e68f1c47056389`.
- Exact-source/reconstruction record: `final-source-verification.json` — `1a82deefd9168a88932b7f238486d6be09c4a9949415c9df725e074f1cfdd954`.
- Helper preservation record: `foundation-source-verification.json` — `491a513ee3b4553ac0093dd300574b399540e412d494caa7c08b0f9abcd7eb78`.

Runtime finding resolved; bounded review complete. This report is neither a maker-of-none approval of the whole delta nor a door, enactment, landing or full-platform verdict.
