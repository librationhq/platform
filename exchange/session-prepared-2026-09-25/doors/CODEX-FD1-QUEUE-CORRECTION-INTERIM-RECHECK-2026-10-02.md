## FD1 queue correction — interim recheck

**The four literal cures address FD-F1–F4. Queue-ready acceptance remains withheld pending the exact fixture-construction cure.**

I read the complete correction:

```text
P/investigations/CODEX-FD1-FOUR-SPECIFICATION-CORRECTIONS-2026-10-02.md
19,475 bytes
SHA256 b010413b34b4f23190d53c547285a7bbad1b383b1e6618742970b07e82f6e8b4
```

The complete recheck brief matched:

```text
3,129 bytes
SHA256 446e04c0c6e8feff9db8fe1a118336c35842b3da486b7b3e3149392b34fb9d07
```

### Finite findings

| Finding | Recheck result |
|---|---|
| **FD-F1: contention versus exact cohort** | Lines22–37 replace simultaneous release with P0→P1→P2, awaiting actual call, outer-transaction outcome and observation before each release. This makes the claimed per-process wave attribution coherent. Lines43–58 separately retain genuine contention: actual lock holder, losing try-lock, no consumed turn, free-channel progress and recovery. Lawful lock loss is no longer disguised as setup failure. |
| **FD-F2: lawful tenant aliases** | Lines64–80 canonicalize the process key and both actual advisory inputs using the existing helper. Lines101–105 supply genuinely different uppercase/lowercase spellings. F12-A/B/C observe actual alias callers, namespace separation and alias contention. This corrects the earlier raw-spelling exclusion without weakening session checks or inventing collision-free hashes. |
| **FD-F3: discriminating mutations** | Lines145–176 correctly allow F08 to remain green under mutations it cannot distinguish. Required failures instead bind to the exact overdue/priority phases and independently reset normal, LEP and tripwire atoms. No tighter emergency waiting-time floor is invented. |
| **FD-F4: observation and transaction evidence** | Lines184–289 define a delegating observer that retains actual SQL, fetched rows and transaction outcomes. Claim attempts, nonempty selections, local returns, nested completion, outer completion and independent committed-state verification remain distinct. The snapshot uses a separate underlying cursor and requires actual lock-acquisition evidence; external row-lock evidence remains separately supplied for F20. Missing receipts and observer failures cannot be converted into a fair trace. |

I found no further contradiction in these four replacements. This is a specification finding, not evidence that the future instrumentation or product works.

### Remaining prerequisite

The existing successor §7.3 still waits for ordinary rows to become overdue **before enqueueing the priority rows**. The real arrival path can drain those ordinary rows during that later enqueue. Serial child scheduling does not repair this initial-state defect.

The forthcoming construction must preserve:

- Real ingestion and admission behavior.
- The intended initial eligible queue and ordering.
- F12’s real arrival calls, canonical aliases and bounded batch.
- F22’s independently reset lane atoms.
- Distinct selected-row observations and successful admission receipts.

I will not infer the missing construction from its intended purpose. Final queue witness-ready acceptance requires reading D’s exact preserved replacement text.

### Scope and stop

This recheck used the complete new correction and materially affected successor clauses. It repeated no sweep and performed no source mutation, import, test, database, browser, container, network or Git action.

Requested model/effort: **GPT-6.1 Sol High**; served telemetry unavailable. All existing holds remain. **Interim findings returned; final verdict awaits the supplied cure.**