# Effective-spend precision correction — independent source/test review

**Disposition: no material defect found in this exact source/test successor.** It is suitable for a separately reviewed, newly bound fictional rehearsal. This is T0/off-cliff static review of prospective T2 mechanics, **not a runtime pass**. The original run remains failed. I authored none of this product correction, regression test, fixture or instrument; I audited the original saved outcome in `rehearsal/OUTCOME-run01.md`. This review writes only this file and imports/executes no target, SQL or Docker code.

Reviewed 2026-09-23 IST. The review scope is the three pricing-expression changes, the added regression method, their inherited helper assumptions, and exact preparation/binding changes. Unchanged ancestry retains its existing reviewed and measured basis; I do not claim to have repeated the full predecessor review.

| Frozen input | SHA-256 |
|---|---|
| `spend-v2.py` | `d19fb154cb5a88427b7444c75e86e20f09d7833fa3ce7c304a24923d708ec616` |
| `spend-v2.patch` | `ebe4bfeff42450e4ab674b0c54819aa7bd406305e20c6c3998b73b3dc4582320` |
| `BINDINGS-v2.json` | `59444f5773460cdfffe4b8e7659d61c6a0f7e99c07a6d434f7e0efb6c85d5116` |
| `PRECISION-CORRECTION.md` | `fb20252d1ef3c38c6c8aa3b18a815b1d188cda8810c47d717c822db0157a5862` |
| `tests/PREPARATION-v3.json` | `bf377c4c10f664768b3e30d2893eaf337261c72a64643c93e2b48ad33917d10e` |
| `tests/BINDINGS-v3.json` | `e4b206c29e8ce0a03e9a8515c3ef00c7228a8e0a836380bb418c7ff547cdbfa9` |
| `tests/test_effective_v3.py` | `17aaba8fb3302485951908fe5247aad6683af4b4ab5694170dc1213fa244280d` |
| `tests/test-precision-v3.patch` | `a8e1400f947f26d3745a6a02a8560f8f6759261c89d92b7399bcd0f20790be7d` |

## Source correction

The failed run's legacy subtotal was `$0.000014` below its exact Decimal expectation after two int64-max token counts. The selected SQL divided each count by `1e6` before multiplying by its rate. The successor uses `count * 0.000001::numeric * rate` in all three relevant expressions: the terminal field calculation and each legacy input/output calculation. This removes the intermediate division whose chosen numeric result scale can round large quotients. The exact decimal factor represents the same per-million conversion; it changes no rate, cap, price authority, time attribution, observation rule or unknown-accounting disposition.

I read the complete successor source and compared its AST with the old source after only those three literal expression replacements. The ASTs then match exactly; the remaining change is an explanatory comment. No floating-point calculation is introduced. The public ceiling decision still compares database-returned Decimals directly; the existing float-returning compatibility API is not used to make that decision. Special-price, zero/no-call and unavailable branches are unchanged.

PostgreSQL's own [numeric-type documentation](https://www.postgresql.org/docs/18/datatype-numeric.html#DATATYPE-NUMERIC-DECIMAL) supports exact multiplication where representable and distinguishes unconstrained numeric storage from scale-coerced columns. The selected price columns are unconstrained `numeric`; this review does not promise unlimited precision beyond PostgreSQL's implementation limits. The actual runtime discriminator remains necessary to verify the selected database's old division behavior and the corrected result.

## Regression quality and helper assumptions

All **28 original method identities remain**. The new exact method is `inference_effective_spend_contracts.EffectiveContracts.test_terminal_numeric_price_precision`, bringing the total to **29**. In the changed effective test module, all 21 existing function ASTs—including all six prior methods and `load_tests`—are exact. Every predecessor22 test module is unchanged. Neither the failing legacy assertion nor any later previously unreached assertion was weakened or removed.

I read the whole new method and the actual inherited setup/route/frames/completion/dispatch/ID/record helpers. U1's fresh route uses Anthropic with a unique fictional model. Its ordinary fixture frames place input usage at message-start index0 and output usage at message-delta index2, matching the new method's mutations. The selected acceptance schema widens both projected token columns to `bigint`; int64-max and one-less are in range. `completed` drives actual capture and loopback dispatch, checks a committed terminal and one request, and closes the peer. The dispatch wrapper retains the same receipt used by `ids`; `record` uses the real guarded acceptance path under the typed transaction owner. The final projection check therefore uses the actual reserved IDs, rather than unrelated UUIDs.

The new method earns its place by checking the terminal pricing path independently of the already-failing legacy path. It uses two unequal boundary counts, two finite fractional rates, and an exact expected value computed inside Decimal precision80. It asserts a resolved one-terminal/no-legacy basis before exact-price equality. A real database `SELECT %s::numeric/1e6` must disagree with the mathematically exact quotient, making the old-division control observable. Cap comparisons at `+1e-25`, equality and `-1e-25` distinguish rounding that a coarse currency tolerance would miss. Projection must retain the same total, exposing double charging. No tolerance or synthetic product replacement is used.

This is review of test design, not a claim those new obligations executed. Likewise, the original failed method's downstream `1e-20` cap, nonfinite needed-price, established-zero/nonfinite-price and no-ceiling branches remain unverified until a new run reaches them. The SQL old-division discriminator is also pending actual execution.

## Exact preparation

I rehashed **271 structured path/hash reference occurrences over 254 distinct resolved paths** across final preparation, source binding and test binding: zero hash or declared-size discrepancies. Both patches reproduce the actual complete file differences. All **45 whole Python modules** parse without importing them; **four package initializers are genuinely empty**. Relative to final v2 preparation, the only changed aliases are the spend module and effective-spend test module. All **149 SQL entries remain byte-for-byte identical and in the same order**, including corrected bootstrap-v2, terminal fixtures, effective schema and observation fixture. The relay is unchanged. The exact 28 prior IDs are the prefix of the new 29 unique IDs, and explicit suite assembly retains that finite selection.

Module inventory digest: `922d126e097ef140f01444cae1f871360dc0bb174c96e87d48b8e83b3ea1a9a9`. Unchanged SQL inventory digest: `848a10006aa5a626ff380c875a79652d39f9264d3d05c3d0d4cd93a61e226bb2`.

The source binding retains the failed parent/test artifacts; it does not relabel them successful. The new preparation does not select current ordered-observer work. A new instrument must bind this exact successor, preserve the finite runtime/guard/cleanup controls and undergo independent readiness/enabling review before execution. Saved results then require an independent outcome audit.

The separately identified integral-decimal JSON/Python-integer compatibility issue is outside this narrow correction and remains open. This review establishes no actual ordered producer, Q5 event/safety/responsible-human consumer, complete worker recovery, accounting-unavailable UI, atomic spend reservation, vendor/TLS qualification, real-data use, full oracle, landing or complete platform. No founder policy, parked package or held action is advanced.
