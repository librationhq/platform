# OV1b U4 final-successor independent door

D, 2026-10-03. T0/off-cliff report; prospective product T3/person-risk. F made the proposal; D independently checks it; root selects the engineering road. Requested GPT-6.1 Sol High; serving telemetry unavailable.

## 1. Verdict and exact subjects

**TC-F1 and TC-F2 are resolved at source-contract scope. No consequential residual contract defect was established in this bounded review. The conditional FIRST backend recommendation is supportable for root's ordinary engineering selection. This is not full U4 readiness, an accepted installed backend, product acceptance or runtime authority.**

Authenticated and read the complete controlling brief and successor. Retained the prior complete source review; reauthenticated the unchanged prior door and exhibit. No broader audit was repeated.

| P-relative subject | Bytes | SHA256 |
|---|---:|---|
| briefs/CODEX-OV1B-U4-FINAL-SUCCESSOR-DOOR-2026-10-03.md | 2630 | 742f9c6c2175dcc3406c5bd928a86146d4771a1ddd8c9cda0ff2cbf65fb96ffb |
| investigations/CODEX-OV1B-U4-FINAL-BOUNDARY-AND-BACKEND-2026-10-03.md | 22340 | 3c4b09d03b8b2aa599b16e49f63daa8a9d28d251bcda129898415885e94a37fb |
| doors/CODEX-OV1B-U4-TWO-CURES-DOOR-2026-10-03.md | 16002 | d0db4e665b201cd0dfe6a7fde2e47ecfa6ad94b3f9edd2333284151154cdb846 |
| scripts/ov1b-u4-canonical-proposal-2026-10-03/house_prose_canonical.sql | 2220 | ac40d6615bb6ee2148f710ef0ae7d69a58dafd7dec73f305e71e7b13690ee690 |

The new successor governs the proposed implementation changes. The old exhibit remains historical inert source and still contains its original broad exception handler; no claim is made that executable source has already been repaired. The successor's fragment at lines27–45 explicitly is not a complete migration.

## 2. TC-F1 — supported specification correction

### Representability before mutation

Successor lines13–23 and29–45 select the exact constant-type predicate `pg_catalog.pg_input_is_valid(v_canonical, 'pg_catalog.jsonb')`, after the private house recognizer and before any run/prose/envelope/salt/staging mutation. Any result other than TRUE refuses with SQLSTATE23514, fixed primary OV_CANONICAL_INVALID and empty DETAIL/HINT. SQL NULL cannot become success. No caller-selected type, raw cast fallback or error-info disclosure is admitted. Successful storage retains the accepted lexical text, so JSONB presentation does not become a new commitment representation.

The reference source supports the identified branch: misc.c645–659 creates ErrorSaveContext; its common path715–767 calls InputFunctionCallSafe with that context. This is stronger than assuming every input function implements soft errors. [PostgreSQL18 misc.c](https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/src/backend/utils/adt/misc.c).

jsonb.c68–72 passes fcinfo context into jsonb_from_cstring;225–258 carries it through parsing, and374–385 uses the safe numeric-input call with that context. [PostgreSQL18 jsonb.c](https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/src/backend/utils/adt/jsonb.c).

jsonfuncs.c466–488 routes parse failure to json_errsave_error;589–611 uses errsave for the escaped-NUL/Unicode and ordinary parse failures. Thus the specific escaped-NUL counterexample has a source-supported soft refusal route. This is an inference from reference source, not an observed database result. [PostgreSQL18 jsonfuncs.c](https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/src/backend/utils/adt/jsonfuncs.c).

REL_18_STABLE is moving reference source. Successor line23 correctly requires immutable selected-build qualification; no actual package/image/build identity or executed predicate branch was supplied.

### Complete error boundary and preserved failure categories

Lines47–53 replace the previous generic assurance with a concrete effective contract: narrow the recognizer to ValueError; normalize its fixed23514 refusal; surround the entire mutating operation and propagating helpers with diagnostic projection; preserve actual SQLSTATE; retain only closed explicit23514 primaries; otherwise use OV_DATABASE_FAILURE with empty DETAIL/HINT. Query cancellation and assertion failure must be named explicitly. Resource/programming failures cannot become invalid input, WITHHELD, poison or successful salvage.

This fits PostgreSQL's documented semantics: OTHERS excludes QUERY_CANCELED and ASSERT_FAILURE; a caught block's persistent changes roll back; a newly raised handler error propagates. The successor preserves these distinctions and requires the complete mutation block to be inside the boundary. A handler surrounding only the predicate would fail the selected contract. [PL/pgSQL error trapping](https://www.postgresql.org/docs/18/plpgsql-control-structures.html#PLPGSQL-ERROR-TRAPPING).

Lines57–61 also cover execute-time driver errors, rather than relying on a later tuple decoder. The neutral wrapper is constructed after leaving the driver handler, retains only SQLSTATE and closed classification, and cannot retain native exception, diag, cursor, pgresult, parameters, cause or context. Canonical23514 maps to OV_BINDING_REFUSED; transport-malformed results remain a distinct transport refusal; other database categories remain OV_DATABASE_FAILURE plus their actual state. The attempt's real transaction owner retains rollback, savepoint, outer-COMMIT and uncertain-commit/no-replay duties. No categorical success is inferred from projection.

These are implementable contracts, not proof that the present driver or SQL function already satisfies them. Cancellation, privilege, FK, serialization/deadlock, resource and connection errors still need distinct actual observations; the SQL handler cannot promise to execute after a fatal disconnect. Arbitrary caller-authored query text and hidden service logs are expressly outside the claimed no-echo boundary.

### Discriminating acceptance conditions

Lines65–67 give a bounded falsifiable obligation: canonical escaped-NUL fictional input must reach the real predicate after lexical acceptance through both direct SQL and record_step. The expected result is exact23514/OV_CANONICAL_INVALID at SQL and neutral OV_BINDING_REFUSED at the wrapper, with no native/input diagnostic or exception chain and no changed artifacts, salts, events or historical source. A predicate-only bypass and a WITHHELD substitution must fail independent oracles. Earlier malformed JSON, missing API/schema, driver setup failure or an import failure does not demonstrate this branch. All of this remains UNRUN.

## 3. TC-F2 — proportional road and owner/grant legality

Lines71–79 now compare the real tradeoff. FIRST reuses the paired house serializer family for nested values, integer/float distinctions, Unicode key ordering/escaping and exact spaced lexical equality. It pays the disclosed untrusted-language, privileged installation and embedded import-supply-chain costs. SECOND must establish equivalent recognition; a regex, database collation ordering, JSONB normalization or caller-only validation cannot substitute. No complete native equivalent is presented. Choosing conditional FIRST avoids pretending that an unbuilt native recognizer is an available shortcut, while retaining the required guarantee. Root can make that ordinary selection without reopening a settled founder policy or granting installation by implication.

The proposed owner split is not a demonstrated incompatibility. PostgreSQL documents that only superusers create untrusted PLPython functions and that the language has no inherent sandbox. The successor assigns creation/replacement to a separately authorized superuser and does not describe the non-superuser private owner as an installer. [PLPython untrusted language](https://www.postgresql.org/docs/18/plpython.html).

ALTER FUNCTION documents a superuser's ability to change ownership of any function. Consequently, superuser creation followed by ownership assignment to the proposed nonlogin/non-superuser private owner is source-supported; untrusted creation rules do not by themselves prove ownership must remain superuser. This is a reference-rule determination, not actual role/ACL evidence. [ALTER FUNCTION](https://www.postgresql.org/docs/18/sql-alterfunction.html).

Lines83–95 make the minimum closure explicit: immutable backend/PLPython/embedded Python/stdlib/driver/producer identities; reviewed fixed body; effective immutable import resolution and shared-interpreter function set; private canonicalizer execution; no runtime ownership/membership/replacement power; installer-owned language/handler; one transaction with PUBLIC/default/inherited privilege closure; and reviewed drift/recovery behavior. Transactional creation and selective EXECUTE revocation avoid a default PUBLIC window. [CREATE FUNCTION security guidance](https://www.postgresql.org/docs/18/sql-createfunction.html#SQL-CREATEFUNCTION-SECURITY).

SECURITY INVOKER and a non-superuser owner do not restrict Python's operating-system capabilities or freeze shared module state. The proposed import/startup checks remain essential, including the server environment's documented influence on PLPython. No actual environment or installed artifacts were inspected in this turn. [PLPython environment](https://www.postgresql.org/docs/18/plpython-envar.html).

The install/ACL/source/serializer pairing and clean-clone qualification are concrete future implementation gates. They are neither already-proved capabilities nor reasons to commission an additional speculative formatter program now. If the chosen backend cannot satisfy them, this conditional recommendation does not authorize fallback or relaxed acceptance.

## 4. Exact remaining limits and stop

The supported source-clock correction and sole lexical store remain specification only. Actual RET-1/RX-2 source/version/hold/erasure producers and same-ID transport are still unbound; missing eligibility withholds prose, invalid canonical input refuses, and infrastructure fails loudly. No newly named fixture can manufacture positive eligibility or extend the source clock.

Preserve the existing salted commitment algorithm, all-in-one API/result, C09 protected birth denial, tenant/origin/receipt/event binding, sorted locks, original queue/source/history and erasure duties. Preserve0124's tenancy/FKs/RLS/index, minimized grants, full projection, actual owner and security settings on recreation. Legacy JSONB cannot recover lost lexical text/types or justify rehashing immutable history. View/driver/export and held-consumer compatibility remain owed; no held verifier was inspected. One erasable prose column and whole-slice source/prose/salt erasure remain required.

U1–U6/C27 remain open; all50 r2 methods/25 subTests are UNRUN. There is no actual backend, SQL implementation, lifecycle producer, runtime witness, completed U4/U5 or full OV1b acceptance in this review. Any later source must implement the effective successor and receive independent actual-byte review before a separately authorized run. The current conditional contract verdict does not arm implementation, installer commands or runtime.

Only this new door report is written. All earlier subjects remain unchanged. No repository import, SQL/Python exhibit execution, test, DB/container, product/witness/candidate/Git, provider/paid/CI, private/vault/transcript/held-source or raw37 action occurred. Passive primary-document/source browsing was confined to the technical boundary and owner/backend rules. Q39/Q40/Q41 and all specific holds remain. No automatic guard refusal occurred.

**STOP — complete independent finite source-contract verdict returned for root adjudication and ordinary backend selection.**
