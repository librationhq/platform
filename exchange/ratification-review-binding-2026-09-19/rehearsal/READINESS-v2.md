# Binding rehearsal: selected-interpreter AST correction

T0/off-cliff independent, stdlib-only delta review. **READY for one root-owned run01 using the enabled-v2 pins below and the unchanged finite readiness limits.** No target module, SQL, network or product test was imported/executed by this review.

| Artifact | SHA-256 |
| --- | --- |
| `run-enabled-v2.py` | `9f59242c20889bc530ad2225e0c16a615f51eeb127a310dcfede9dcb93a74501` |
| `SELECTION-enabled-v2.json` | `4348773e83e61ee293cdf3fa5b79552bd3d43195ae0f3191c71a41a7a6fb8e66` |

The actual isolated probe used `/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python` with `-I -S -B`; it reports Python **3.12.14**, and its executable SHA-256 is the selected `30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e`. It only read/hashed source and parsed AST/JSON. The original parent span still matches `bd0b9a1d3ee78a759d8005b244d7232d632ea66e13042c412672cf4796af5fd6`. Its exact, unique directory-assignment replacement yields **`8477975205111e476a9963443e0c42a463c5fa49c90668ede62e0357de1af50a`**, matching the corrected selection.

An independent second static probe under the authoring `python3` reports **3.14.3** and reproduces the old digest `dabce7cc843ac56289e528c7c707e8079dff874f5dfd7d92d6e45fe125969f64` from the same source and same mutation. The minimal observation `ast.dump(ast.List(elts=[], ctx=ast.Load()), include_attributes=False)` is `List(elts=[], ctx=Load())` on the selected 3.12 and `List(ctx=Load())` on 3.14. Thus the hash discrepancy is the interpreter-specific AST representation, not a changed parent behavior. The check remains enforced with the correct interpreter-bound value.

Full text comparison shows the enabled-v2 runner changes only `SELECTION-enabled.json` to `SELECTION-enabled-v2.json`; all functions/classes are unchanged. Selection changes only the runner's corresponding name/size/hash, the adapted AST digest, and a descriptive interpreter field. All 16 structured references match current bytes. I also checked the preceding enablement against the original reviewed disabled packet: only selection filename, core binding, true enabled flag, the two exact source/instrument reviews and descriptive limits changed. The two reviews remain `7d8dc24284b1ce0ac1cc17a38d060d031ba224b37c55b072d7dde382eb745237` and `e4813dc71f1e3c0d8496566ea6746ef41ae0045319beec54b7f8c5b75bec71ec`.

The former AST refusal occurs in `reuse()` before the parent function is called; `run01` and the exact parent-cache directory remain absent at review time. This establishes no test result. The corrected invocation must use the same selected interpreter, `-I -S -B`, the absolute rehearsal `parent-pycache-absent` prefix, and these enabled-v2 runner/selection hashes. The exact two whole modules, thirteen methods, thirty-second child kill/reap, import/native/host checks, zero database/network/process allowance inside the child, and all final drift/cache/result conditions remain unchanged. Actual execution and outcome review are still owed.
