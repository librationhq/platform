## Verdict

**Usable bounded design and allocation, but not a complete implementation-ready plan. Two finite blockers remain.**

Candidate verified: **24,163 bytes**, SHA256 `430946d3a1dcdb32a64cecb561fb62a82ec608d590a95694b6f65830737f6bb6`.

PR261’s ordinary choice to prepare this narrow producer/accounting unit is supported. Whole-tranche reservation, fixed factory construction, durable attempts and separate accounting address the identified need without requiring the entire75-file protocol. PR261 supplies neither implementation acceptance nor paid authority.

## F1 — P1: block publication can lose a race to another POST admission

**Evidence:** plan64–70 puts accounting block notifications behind the same start gate held across the potentially blocking request call. It promises that newly observed unknown liability, overrun or ledger failure closes subsequent admission, but supplies no latch-publication priority or ordering rule.

**Permitted counterexample:**

1. Starter A holds the gate while its request call stalls.
2. An earlier active stream’s observer B detects overrun/unknown and waits for that gate to publish the block.
3. A returns and releases the gate.
4. Waiting starter C acquires it before B, sees the still-unblocked ledger, consumes its permit and sends another request.

Nothing specified excludes this ordering. Whole-tranche reservation does not satisfy the separate promise to stop admission after observed overrun. This is a plan counterexample, not an observed runtime failure.

**Smallest complete cure:** specify a monotonic block publication mechanism that does not wait behind the blocking request call, and order every subsequent admission/permit transition against it. Define the latch, ledger and request-gate lock order; persistence-failure behavior; already-linearized request treatment; and recovery rules. Do not rely on lock fairness. Add an independent witness reproducing this exact interleaving, including late observers and failed block persistence. Retain all prior liability and actual overruns.

## F2 — P1: two required implementation contracts remain unbound

**Evidence:** plan27 requires root to bind the schema-install consumer; plan102 explicitly leaves these interfaces unresolved, and plan139 places their binding before the plan door/implementation:

- Complete fictional fixture seating and lawful session/role setup.
- Schema installation, authoritative store generation, privileges and recovery.

These are missing design interfaces, rather than merely unperformed runtime tests. The implementation and concrete witnesses need to know what creates the tenant/card/report/releases, how authority and immutable snapshot identity are established, and how the accounting store prevents replacement or recovery from creating fresh headroom.

**Inspected source limits confirm the distinction:**

- `_card_lease` requires AUTOCOMMIT+IDLE and excludes concurrent passes through a session lock; it permits sequential reruns.
- `session_tenant` returns a nonnull declared tenant; it does not authenticate fixture/session authority.
- `load_release` checks release existence/kind and nonempty leaves; it does not prove admission authority.
- Report/graph readers do not independently establish a frozen coherent fixture interval.
- The incumbent spend gate is tenant/month retrospective arithmetic, including NULL-as-zero behavior—not account-wide reservation or available headroom.

Root separately reports that `seat_the_case` inserts the report using supplied tenant/card values. I did not inspect that additional source; the reported observation does not supply the remaining tenant/card/release/session contract.

**Smallest complete cure:** bind exact existing or explicitly proposed setup/seating and schema/store interfaces, including inputs, outputs, identities, privileges, installation consumer, immutability, failure/refusal and recovery semantics. Specify the allocation’s fund/account scope and period through a nonsecret attested identity, without recording private account identifiers. Preserve old liabilities across restart/replacement and define the required generation evidence. Actual installation, durability, privilege isolation and recovery observations remain later witness/runtime proof.

## Supported portions and next action

The plan correctly retains:

- Internal reviewed-factory construction; arbitrary supplied callables inherit no bound.
- Fixed allowed steps, one-use POST permits, no retry/re-entry and default no-provider mode.
- Short ledger transactions separate from provider work; dedicated pipeline connection.
- Append-only original observations, immutable snapshots, known-zero versus absent counts, cumulative replacement and retained conflicting/late evidence.
- Cache/reasoning subset accounting, unknown-liability refusal and uncapped actual overruns.
- Natural prior-round prompts, U1 gating, U5 omission and same-slot re-await.
- Distinct witness authorship and actual factory/transport fault testing.
- Future R209 registration without borrowing existing PS IDs.
- R138 fake-seam duties, R143 measured expectation/fresh fire, full-workload Q22 and every existing hold.

**Shortest lawful next action:** one bounded maker correction closing F1 and both F2 interfaces, followed by a different recheck. Then commission concrete independent red-first witnesses and the different source maker under the existing ceremony. Do not commission implementation as though these interfaces were already complete.

I read the complete plan, both briefs including A1/A1.1, PR261, prior root review, settings register and R209 paragraph; freshly authenticated and inspected the admitted helper bodies. Prior factory/pipeline evidence was reused without repeating arithmetic or specimens.

No new file, runtime, database, socket, provider, account or held-source action occurred. No review refusal or source-output deviation occurred. B’s reported TextEncoder error remains a metadata-helper error, not a guard refusal.

No exposure/expectation, Q22 readiness, fire permission, first-measurement exception, audit closure or expanded-build authority follows. **Stopped for preservation.**