# Pre-terminal bootstrap context correction — v2

T0 static preparation only. The frozen v1 SQL has not been executed. Preserve its exact bytes and the original PREPARATION/BINDINGS.

Two concrete input omissions would prevent the actual guarded setup: `case_source_fence_mode` requires a canonical transaction nonce (PFS03), and `enter_case_security_admission` requires the tenant's fence row (PFS02). The selected source-fence SQL explicitly says it checks a cooperating declaration, not Python's registry. The real inherited `PassInputContracts.setUp` creates that fence after the synthetic tenant.

The successor adds one fresh `set_config('app.tenant_transaction', gen_random_uuid()::text, true)` after LOCAL tenant in each of seven explicit transactions. It supplies both declarations and actual admission to the final owner snapshot transaction too. The first transaction creates the missing fence immediately after the tenant and before actual admission. Every later transaction enters the unchanged actual admission before its row operations, and all LOCAL state survives deferred checks until COMMIT. Existing session-authorization changes occur outside transactions; the owner, ordinary issuer and ordinary runner retain their original distinct work. The source/issuer/runner/tenant/immutability guards are neither changed nor disabled.

This is a SQL-only synthetic fixture. It is not evidence of Python `tenant_transaction` ownership, producer authenticity, signature verification, actual provider traffic or production authorization. Runtime test bodies still use the selected actual typed owner. Registry transitions, pass checks, attempt/health/phase/settlement and association constraints remain the actual predecessor SQL. Source metadata and terminal facts remain declared synthetic values.

Related setup inspected: inherited typed setup seeds the fence explicitly; the real health-admission function creates the provider health row on demand; existing issuer/runner grants admit the declared ordinary roles; the existing taxonomy and pass/source witness inputs are unchanged. No extra provider reset, broad grants, new executor phase or guard bypass is added.

`legacy-bootstrap-v2.patch` is the whole executable difference. All modules, test methods/assertions, source, relay, runtime fixture and other148 SQL selections remain byte-identical. PREPARATION-v2 retains the disclosed acceptance144 + bootstrap + original terminal2 + effective2 recipe, with index144 rebound to this successor. Final independent test/instrument review and actual execution remain required.
