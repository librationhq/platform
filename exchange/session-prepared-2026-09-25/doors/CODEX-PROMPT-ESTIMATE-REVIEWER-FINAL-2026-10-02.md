# Prompt-estimate independent review — complete

Saved [the full review](/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/doors/CODEX-PROMPT-ESTIMATE-INDEPENDENT-REVIEW-2026-10-02.md).

**Identity:** 20,080 bytes,161 lines; SHA256 `c831626dff8e636b67ecfcd5cb3c202d72a7d81f7e0da7047d257ade92c576bd`.

## Verdict

**A, B and the corrected composition are supported as bounded static proposals.** Implementation, witness execution, landing and full cost acceptance remain unproved.

- **A** correctly counts system/user Unicode code points separately and preserves bare-string behavior, Prompt structure, callable arguments and seal forwarding.
- **B** independently fixes the overwrite of known output usage when input usage is absent, including known zero.
- The wording erratum correctly distinguishes reaching the worker’s marker from injected callable invocation.

The erratum matches **11818 bytes**, SHA256 `1507adaf2279f6be763c40bbcb4115ed870c93f92e3953fe26d8362efcfaaf1e`.

Its embedded composed diff independently matches **5926 bytes**, SHA256 `a46ed7ddd4e606bb754a72650058e037e460169d134d6596a09ad216cc546a3d`. Strict reconstruction matched every hunk. Its nonblank, non-comment code is identical to A+B.

## Finite mandatory corrections

These are concrete witness-plan/citation corrections, not unresolved source blockers or founder questions:

1. **Bind the common Prompt explicitly.** Before the control table, specify that PE07 and PE09–PE17 use `Prompt(system='S'*1200,user='u'*800)` unless a row declares another input. Expectations of input500 require completed sizing; the marker proves neither sizing nor invocation.
2. **Refine PE15 to actual hard-timeout abstention.** Its failure expectation requires that specific interruption after completed sizing, with missing usage. A card-landing deadline alone lands the card and re-awaits the same active slots; it does not establish step failure. Exact replacement wording is supplied in the review.
3. **Correct the import citation:** Prompt is imported at pipeline68, not67.

All17 proposed controls were reviewed. They meaningfully distinguish the tuple defect, separate output overwrite, Unicode units, supplied usage and zero. Their execution remains future evidence.

Known-input/missing-output remains `317/NULL` with flagfalse. The single flag supplies no per-field provenance; late slot reads remain non-atomic. Character estimates establish neither actual billing nor a spend ceiling. Q22 remains full-cost gated.

Only the named review file was created. Original artifacts remain unchanged. No product patch, import, candidate execution, runtime test, provider/network/paid call or held-source access occurred.

Requested Sol High; served telemetry unavailable. Clock: **2026-10-02 02:02:42–02:16:55 UTC**. Stopped for preservation and root’s implementation decisions.