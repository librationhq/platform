# Independent explicit-grant source review

**Bounded source approval of selected Python candidate03 plus SQL v2.** This is trusted grant storage and transaction-bound explicit evidence, not complete case authorization. Reviewer authored none of these sources or cures. T0/off-cliff; no candidate imports, tests, SQL, services, Git or network execution. Runtime acceptance remains pending.

Read the full original and selected Python, selected SQL, assessment and appended refinement, README/corrections, binding records, exact source deltas and named privilege/parent-key/identity dependencies. Selected bindings match:

| Selection | SHA-256 |
| --- | --- |
| `candidate03/explicit_grants.py` | `552eec249d2567fa9905f26907a0a19b004ed476524270a72d32fb3ea691a99e` |
| `schema/appeal_grants.v2.prospective.sql` | `c36f111c8d9deda3834abdf519ec4b2be5dab136ac4e6620795e0b88a63ee776` |
| `CANDIDATE03-BINDINGS.json` | `4614290fa3a0e2d85af8be97d985900556cb9f609a60becd719c338ce75fcc19` |
| Current `README.md` | `c39368ec785b5d0e045ab545a69bf8b382f582c22c2ce18bf9f923efdb8bb398` |
| Original `SOURCE-BINDINGS.json` | `fa64058c1234f250d19b342f844ad852c9221e087e9ffb42352320d38e8a2c29` |

The historical binding records intentionally retain earlier README hashes; those are superseded by the explicitly appended corrections, not current-file matches. The original README's5273-byte prefix independently matches its original binding. Original code/schema and intermediate successors remain preserved.

**P1 found in original Python (`eb058d16…`), cured in selected source:** credential rechecking occurred before the grant-history SELECT. A separate transaction can hold ACCESS EXCLUSIVE on `appeal_grant_revisions`; an admission with a valid short-lived cookie can pass that check, wait at the subsequent history read, then return allowed evidence after cookie expiry. This is a wait inside admission, not merely a future commit-time expiry limitation. Falsifiable schedule: hold that relation lock, start admission, observe its actual blocker, pass credential expiry, release, require401. This reviewer did not execute the schedule.

Candidate02 moves the existing actual operator helper and identity comparison after history fetch, before interpreting any grant or stale-head conflict. Candidate03 additionally rechecks the actual credential before the absent-head unavailable branch, preserving401 precedence after that lookup waits. The latter branch previously could not admit; its cure is refusal precedence. The normal admitted path still makes two identity admissions. SQL and writer semantics are unchanged. Required runtime evidence must cover the actual history wait and absent-head wait, not a mocked cookie check.

Root's preserved initial-schema P1 is also supported by the source: historical0116 installs future table/view SELECT/INSERT/UPDATE defaults for `spine_app`. Revoking only PUBLIC left a self-grant path. SQL v2 explicitly revokes all privileges from both on heads/history and the latest view after creation. It creates no issuer role. Functions remain SECURITY INVOKER trigger functions, without definer elevation; default EXECUTE is not a substitute for table permission. Actual effective privileges and refused `spine_app` reads/appends/head writes still require database evidence.

No additional concrete defect found within the declared scope. Latest exact tenant/operator/appeal/action revision is selected before validity testing; deny, future and expired allows never revive an older allow. Required aware times normalize to UTC; SQL checks finite half-open bounds and records the server clock. No TTL or renewal policy is invented. Read grants do not imply other actions. A stale expected-head conflict is returned only after a current explicit allow; missing/foreign/denied evidence remains flat unavailable.

The stable tenant head serializes publication. BEFORE INSERT locks subject key→head→appeal, validates the next revision and exact tenant parents; AFTER INSERT advances the head within the same statement. Head jumps/rewinds/deletion and history mutation/truncation are guarded, including ALWAYS triggers. Forced RLS and the security-invoker latest view retain tenant separation. The writer's nested savepoint contains head creation/append without committing the caller; rollback and outer-unit obligations are stated. Admission's actual actor SHARE plus head SHARE fence participating changes; containing-savepoint rollback invalidates evidence. No guarantee extends to nonparticipating policy writers, future multi-seat ordering or clocks after admission.

Issuer/basis strings are recorded references, not validated authority. Evidence explicitly fixes `security_status="not_evaluated"` and `producer_authorized=False`. No protected appeal payload, duty ownership, scope mapping, implicated-chain exclusion, shield/officer clearance, ancestry, recipient eligibility or appeal producer is implemented here. Those omissions are correctly retained as composition prerequisites, not silently replaced by this grant result. Source approval does not authorize actual grants, protected reads, appeal mutations, activation or landing.
