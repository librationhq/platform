# D1/D2 independent repair verdict

**D1 repair: PASS at the narrow source and recorded regression scope.**  
**D2 attribution: PASS.**

No concrete correction remains within this assignment. Full QG acceptance remains incomplete.

I authored neither B’s witness nor D’s repair. This was T0/off-cliff, read-only review; I executed no product code or tests. Requested GPT-6.1 Sol High; serving telemetry was not established.

## Fixed candidate

Reviewed commit:

`a77776208b8976c197788c96746cc24d3bf49eb2`

Parent:

`e41e0ff92d728762cc3a7ee3aa0b6d32680e0710`

The complete review brief, repair brief, PR273/274, committed maker handback, diff, capture, manifest, raw result, preservation record and whole maker final were read and authenticated.

The commit changes exactly two existing files—session source and checker record—and adds seven repair-evidence files. Its message declares the specific engineering basis and maker attribution without claiming landing or independent acceptance.

## D1 — bounded refusal repair

The only product addition is at `session.py:331–333`:

```python
# Token messages are ASCII base64; refuse malformed input before signing.
if not msg.isascii():
    return None
```

I independently verified that removing this single addition reproduces the parent’s session bytes exactly.

The check occurs after the two-part split and before the ASCII signer. Non-ASCII messages now return the incumbent invalid-token signal; `require_operator` converts it to the existing flat401 before directory resolution.

Valid minting already produces ASCII base64url messages. The repair therefore preserves that valid path while avoiding the malformed encoding exception. Constant-time signature comparison, payload parsing, expiry checks, claims, minting and tenant/directory authority remain unchanged. There is no replacement signer, generalized exception suppression or new dependency.

### Recorded regression

The unchanged independent class ran under the same selector, real interpreter, `-S`, cwd, cached path and exact seven-key fictional child environment as the accepted red.

The raw result records:

- **Five tests passed**, exit0
- No timeout; empty stdout
- UTC start `2026-10-02T11:28:07.289197+00:00`
- UTC end `2026-10-02T11:28:07.738968+00:00`
- Monotonic duration **0.4494262079242617 seconds**

The ten previously failing message subtests now pass through the real parser and direct dependency. The valid minted-token, ASCII/invalid-signature and non-ASCII-signature controls also pass. The downstream spies remain part of the unchanged witness.

I verified all ten frozen input identities, capture hash and result-to-manifest binding. The capture preserves the240-second bound, literal environment, raw output and distinct result file; it contains no fallback or old-launcher cleanup.

## D2 — exact authority attribution

The checker record retains all **188,286 original bytes** and adds647 bytes.

Its append correctly identifies Q34/R234 as B’s earlier nine-file ordinary-record and local-commit authority following the preserved rejection. I checked the complete literal ruling at `RULINGS_2026-09-30.md:1004–1028`.

The append explicitly excludes new test, product, runtime and landing authority. It separately attributes this repair to the founder-directed QG build, PR273/274 and its dispatched brief. It preserves the original entry, rejection and evidence.

## Preservation and identities

B’s complete witness and all seven original red-evidence files are byte-identical to the parent. The exact diff establishes that census, journeys, bindings, sealed files and historical ordinary manifest remain unchanged.

| Artifact | SHA256 |
|---|---|
| Repaired session | `4dab38d8852a4148949f148c799038ac4771336c1e4603cf9543429da6e80213` |
| Unchanged witness | `76ca45929ddc3700caf642d88feac4415bba5c5ade7d2d12aadf2593fb226fae` |
| Checker record | `24ed592a60a346d5c15251ebfae3d3788cd2bdb741af6b1ff26567983477ea89` |
| Repair capture | `c8933f67df2de57a143f6b9ff17f5e0a61f3e21971b531cc4303482e65d41f1f` |
| Frozen manifest | `11a3cb07a04c9009a6c08e9bf6950bb62eabcd31727419cbdebdd4107a8de4e7` |
| Green result | `d871949b1c820bde9bdc9870ba4b444855300ecc8dec80895ce50599b80af6d6` |
| Complete maker handback | `a23c82ea35ba6bb3d56183eeaf047aeec7c70915623443342e0459c488746e4a` |

## Limits and stop

D1 and D2 may close at this bounded repair scope. This verdict does not establish HTTP reach, successful directory authentication, lifecycle hardening, general network containment, a full suite or landing readiness.

F1’s held full-app seam, Q33 and all specific source, binding, runtime, provider, paid and activation holds survive. Cost remains paused; Q22 remains retired. **J-QG-1 stays RED** pending the remaining ceremony.

**Stopped for preservation and root adjudication.**