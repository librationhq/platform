# Independent source-fence review

T0/off-cliff; independent source reasoning and finite byte/AST comparisons only. No imports, candidate execution, SQL, tests or services.

**Disposition: bounded source approval of this frozen prospective component. No concrete blocking source defect found.** This does not approve execution, a landing, or an integrated authorization boundary.

| Frozen artifact | SHA-256 |
| --- | --- |
| `candidate01/security_fence.py` | `b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9` |
| `schema/source_fence.prospective.sql` | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |
| `README.md` | `999c91a359184396d0c4dcdd76e97b66632857d90b1059f4847edc2421d71b95` |
| `SOURCE-BINDINGS.json` | `c9180ea3cadbb569c1881883f9198d371c870f93ff04b395fae58e3caab40cb2` |
| Captured intake | `9bca11e370fd9c2df610b5a739a5b4215be16a557ccfa2974eaa186edfa75e10` |
| Captured envelope | `709d2acc73faa859fbfc19b41e132272ff8ff2ae11cfd2c6df09ac3258693ba9` |
| Captured route/apply | `4a5ee858a1daaf83679b59131da5c37d6e9a2645981cb8e1ecd1c06bffca061f` |
| Captured triage/ratify | `638f1ff9e69bd8bdfbec043a5ee528f50fc22b5f00ffc916901b2f139727cecd` |

Read the complete helper, schema, README and captured adapter bodies, checked their complete diffs and the actual captured tenancy guard. All 21 named input/output/adapter/patch hashes in the binding matched. Each stored patch matches the actual diff; each adapter AST equals its predecessor after removing only the added helper import/entry calls.

The Python entry checks actual same-thread owned READ COMMITTED context, uses a local savepoint, and maps only the three declared SQLSTATEs after rollback. SQL always acquires the dedicated fence row, including reentry and admission-to-write. The nonce/tenant marker orders cooperating modes; it is never accepted in place of a lock. Write-to-admission refuses before requesting UPDATE. SET LOCAL and locks share savepoint lifetime: release retains them, containing rollback invalidates them. No helper commits or returns a reusable admission capability.

The dedicated row is separate from `spine.tenants`; existing tenant foreign keys do not themselves contend on it. Shared writers remain compatible; UPDATE admissions conflict with them. The eight named relations receive ALWAYS statement fences, per-row old/new tenant checks and TRUNCATE refusal, covering inserts into existing graph releases as well as changed rows. The immutable fence and explicit PUBLIC/spine_app revocations avoid inherited default mutation rights. Invoker functions require explicit row-lock privileges and EXECUTE grants; no definer authority is introduced.

The adapters fence before their relevant reads/locks: route resolution and report shield aggregation; triage base/prior-ratification reads; intake/envelope access; and shred's DEK-before-report sequence. Nested `commit_action`/writer hooks retain existing admission mode. Full captured storage/state behavior otherwise stays unchanged.

**Limits retained:** arbitrary trusted SQL can forge GUCs or acquire locks in a forbidden order; neither the marker nor this helper proves that no earlier row lock exists. Statement triggers cannot precede caller pre-reads, CTE side effects or earlier locks. Existing unowned/autocommit callers must be migrated before selecting these successors. General fold/staging writers, notice/protected-artifact closure and actual case permission remain outside this component. Shared writers gain no mutual snapshot coherence. Long outer units, admission fairness, stalls and throughput are not qualified. Independent actual PostgreSQL schedules must still establish reentry, rollback/release, phantoms, writer/admission exclusion and cross-tenant progress with the frozen fixture/import closure. No performance, full-platform, protected-reference, proof or public acceptance claim is made.
