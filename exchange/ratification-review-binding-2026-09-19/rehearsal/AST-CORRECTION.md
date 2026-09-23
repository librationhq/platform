# Runtime-specific AST fingerprint correction

T0 instrument diagnosis, 2026-09-19. No subject, assertion, runtime, lifecycle,
selection or launcher was changed for this diagnosis. No target was imported.
The reported failed invocation stopped in `reuse()` before entering the parent,
creating results or executing the child. Its runner was
`8f34bef0a1f62f56412414224e4da1714f26f98f1da9292dba91a424a50cc4e6` and selection
`de47119b0f24c103d9e0cff7031f07f509c45498f03591e00a768ec0436a1c66`.

The frozen guard used an AST serialization produced by authoring Python **3.14.3**
(`/opt/homebrew/bin/python3`), while the bound execution interpreter is **3.12.14**
(`/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python`, executable
SHA-256 `30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e`).
Their default `ast.dump(..., include_attributes=False)` serializations differ:
3.14 omits empty optional fields, while 3.12 includes, for example, `args=[]`,
`keywords=[]`, `decorator_list=[]` and `type_params=[]`. This is not a missing
`FunctionDef.type_params` field or a difference in the reused source.

Two stdlib-only probes, each with `-I -S -B` and source supplied on stdin,
read and parsed the pinned OIDC baseline-v2 instrument. They selected the
top-level `parent` function, found its single `directory` assignment, checked
the original expression and replaced only its value with the AST name `HERE`.
Neither probe compiled or executed that function. Both reported:

| Input / observation | SHA-256 |
| --- | --- |
| `exchange/oidc-expiry-validation-2026-09-19/baseline-rehearsal-v2/run.py` | `ff8df6eb381e69325b66a97ff777139d251a167ebc56fb968179119980d8d138` |
| Original `parent`, lines 231–306, `ast.get_source_segment` UTF-8 without appended newline | `bd0b9a1d3ee78a759d8005b244d7232d632ea66e13042c412672cf4796af5fd6` |
| Adapted parent AST dump, authoring 3.14.3 | `dabce7cc843ac56289e528c7c707e8079dff874f5dfd7d92d6e45fe125969f64` |
| Same adaptation, selected 3.12.14 | `8477975205111e476a9963443e0c42a463c5fa49c90668ede62e0357de1af50a` |

The original directory expression in both observations was exactly
`PACKET / ('baseline-rehearsal-v2' if variant == 'baseline' else 'cure-rehearsal-v2')`.
The unchanged `helpers` span, lines 27–54, remains independently selected as
`c6dcde8d3a3477e0aa9256d3e925012f19c3d38a96a3e5013409849389d9d883` under the
same source-segment convention.

The smallest correction is a preserved successor selection using the selected
3.12.14 adapted-AST digest and declaring that serialization version. Retain the
full source pin, exact function-span pins, unique original-expression check,
single-expression adaptation and post-adaptation digest refusal. Do not bypass
the guard, accept both arbitrary serializers or rewrite the failed versions.
The successor still requires root review before execution; this diagnosis is
neither a passing rehearsal nor a change to the thirteen test expectations.
