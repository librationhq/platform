# Migration v4: encoded parsing controls

14 September 2026. Root maker. T0/off-cliff preparation under `exchange/`;
no actual runner, migration, canon, ref or deployment changed. This is a proposed
release-integrity correction, not an approved landing.

Root's subsequent code review found a P1 in v3, despite its two earlier bounded
approvals: PostgreSQL's Unicode-escaped identifier syntax can name `set_config`
without that spelling reaching the lexer's direct-control check. The exact
normal-transport witness is preserved at
`../v3/root-review-unicode-control.py`. It executes this direct call:

```sql
SELECT U&"set\005fconfig"('standard_' || 'conforming_strings', 'off', false);
SELECT 'first\' || '; COMMIT; BEGIN; --';
SELECT missing_encoded_control_function();
```

V3 exits 3 at the final missing function, but a schema and one effect survive
with an empty migration ledger. The quoted token decodes to a real built-in
function; it is not an indirect call inside a trusted routine or hostile
superuser intervention. This contradicts the runner-owned direct parsing-control
boundary and reproduces premature commit. **V3 is refused.** Its earlier
approvals and all previous evidence remain unchanged; they do not override this
later concrete failure.

V4 refuses the complete unsupported `U&` token form, immediately followed by a
single or double quote, before connection. The scanner does not decode those
escapes and therefore cannot enforce control-name checks on them. It now says
so in its dialect contract. Ordinary UTF-8 quoted identifiers and values remain
supported. This avoids another partial escape decoder or a new dependency.
Future SQL requiring this syntax needs a reviewed dialect extension; applied
history must never be rewritten to fit the runner. Trusted routine bodies and
owner activity retain the explicitly limited threat model of v3.

| Frozen artifact | SHA-256 |
|---|---|
| Complete two-file candidate | `7debc12a2f8bb19a4ea430fbfc84b4a750ee78b1c66e0b2902986caed4a9ff65` |
| V3-to-v4 delta | `387a8cfd2c1be8e88203bcb1eef7b943b457f21e260bfe6a07fbbe90ab2407ce` |
| Helper | `c6d60cbd27f1cf0803e63234be7561b003f0279c1453e0520859fe65331946af` |
| Unchanged wrapper | `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c` |

`prepare.py` asserts the exact prior inputs and generates only these finite
candidate files and patches. Actual patch apply-check passes without application.

The unchanged failing witness now passes in 1.291 seconds: runner exit 1 before
capture/connection; no schema, effects or ledger. Its full result is
`encoded-control-results.json` and capture `encoded-control-tests.txt`. Both
old and new runs used actual PostgreSQL 18.6 on aarch64, the same existing
immutable image, unique networkless containers without ports or mounts, read-only
root and bounded temporary storage/CPU/memory/processes. Each exact-name cleanup
returned 0; the old and new test processes finished. No real data was involved.

`lexical-verification.json` records successful capture of all 124 current local
migration sources without rewriting them (123 committed plus the already
unlanded 0124). That is lexical compatibility, not a fresh database bootstrap or
qualification of 0124. Three U& forms refuse, including custom UESCAPE syntax;
quoted UTF-8, a comment containing U&, ordinary string content and a spaced
bitwise-expression control remain accepted by the lexer.

The existing maintained-test preparation in `../integration/` is incorporating
the exact failure and binding its combined candidate to v4. Its real database
suite and two independent reviews are still pending. Neither this maker's
passing witness nor v3's reviews approve v4 or the final integrated package.
Full oracle/CI, actual release-host and deployment qualification, and all
applicable reserved authority remain owed. Q11/Q12, Q13, parked packages and
doctrine HOLD receive no disposition from this correction.
