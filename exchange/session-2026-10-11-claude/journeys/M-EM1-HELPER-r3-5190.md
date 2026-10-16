Saved by the accountable hand, 2026-10-16. Verbatim returned agent report follows.

Maker 5190, round 3 — T2, off-cliff. The brief matched `7d8d7f7e346276dfdbab42f3fd62173fd3ed3c66f5e97b797911f35c45f893cf`. I read both saved round-2 integration reports completely.

The exact refusal heading was:

> [P1] apply_web_cure.py checks one patch but can apply a replacement patch before refusing.

The proposed cure is written only under **WORK/5190/round3**. Every Git patch operation now consumes the same captured, digest-validated `patch` bytes through stdin:

```python
git("apply", "--numstat", "-", input_bytes=patch)
git("apply", "--check", "--index", "--whitespace=error-all", "-", input_bytes=patch)
git("apply", "--index", "--whitespace=error-all", "-", input_bytes=patch)
```

The later filename re-read and misleading repeated-digest claim are removed. Initial input validation and all before/after, branch/base/tip, index, register-preservation, path, whitespace and final-tree guards remain. Literal pins are unchanged.

I reread the complete revised helper and inspected its AST without importing or executing it. Static comparison established that all three patch calls use the captured buffer and that the sole removed conditional is the superseded second filename-digest check.

| New round-3 artifact | SHA256 |
|---|---|
| `apply_web_cure.py` | `84edb37ad493f2adcd8d5fb0cf5155f9ff460f2893b4c4324973b361c55d3feb` |
| `helper-round2-to-round3.diff` | `6d250d3d3e852f6a97c7532462873e81a32028d3adaaeeb8fd6987b794d74fb2` |
| `INTEGRATION_ADDENDUM.md` | `5d82079b696b54a1e5c61e561249247086abd744a4db487e039a12ca11b418a5` |
| `MUTABLE_PATCH_CONTROL_DESIGN.md` | `80781d24b39993601375becea4515fcc6a36cc51488ac04051e27848e3d1094c` |
| `STATIC_VALIDATION.json` | `c8789e406aa1575a4011c617b544dc31255494af99ba25baac5c80edda5d40d6` |

The control design specifies two later, bounded disposable runs: substitution immediately before numstat, and substitution immediately before Git’s indexed check. An external harness would replace only an owned patch-file copy, preserve stdin unchanged, and record each operation’s input digest. Required observations include the original stdin bytes, exact final source tree, unchanged register and absence of the unexpected control path. **Neither control ran.**

Round-2 helper, contract, notes, register and three web working-file identities remain unchanged. Read-only index comparison still matches source tree:

`b7d3c1ebee40dca37eae536f125db11fa29f2f3b`

No new register entry was authored. The addendum requires later finite carry and disclosure of the refused helper report.

No helper/import, runtime, tests, network, window, gate, publication or source-tree mutation occurred. Next firing is independent 5208/5209 re-review, followed by separately authorized qualified controls and package work. No final package approval is supplied.

PREPARED
