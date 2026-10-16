Saved verbatim by Codex, 2026-10-16 16:19:56 IST; reviewer5200 round2 return.

Reviewer5200 round2 — **REVISION REQUIRED: one remaining P1 correction.** Proposal only; T0, off-cliff. I built none of the proposal.

The revision substantially cures the original evidence omission: aggregate fields are mandatory; distinct cases, primary coverage, grading tags and executions are separated; shares, pairing and safety repetitions have explicit counters; missing evidence cannot pass. One language-accounting contradiction remains.

**P1 — Required-language keys cannot represent approved additional languages.**

Evidence: `WORK/5197/REPORT-round2.md:141` defines `L` as the exact required-language keys. Lines192–195 restrict language accounting to `ExactMap<L,…>`, while line276 requires those counts to sum to every distinct case. Lines278–280 correctly preserve the pending registry status and Spanish’s separate target, but do not resolve this accounting restriction.

The adopted AC-6 floor requires coverage of the top three languages; it does not limit every corpus case to those languages. The supplied fictional-language record likewise treats Spanish’s target as additional to existing requirements. Public `grade` records all observed language counts, although its threshold-selection logic remains insufficient.

Falsifiable consequence: approve a tranche containing the required language lanes plus one Spanish case. That case either has no permitted language row, breaks the sum-to-total invariant, or must be falsely classified or omitted. None is acceptable.

Correction: define a closed **approved reported-language vocabulary** `A` and required subset `L ⊆ A`. Export `ExactMap<A,…>`, reconcile totals over `A`, and enforce required minima over `L`. Preserve explicit zero rows for absent required languages. Additional rows must neither replace required lanes nor acquire minimums without authority. Add public fictional witnesses for an approved extra language and an unapproved-label substitution. This is an ordinary engineering correction; no founder question is needed.

**The pairing rule is supported, not an invented all-case threshold.**

Ruling24 expressly requires “a passing positive and a passing near-miss negative per judgment in the same run.” Lines286–290 count judgment obligations, require a matching passing pair for each obligation, and explicitly allow more authored variants without inflating that count.

Requiring those obligation counters to equal `required` therefore does not require every additional non-zero-tolerance variant to pass. Existing macro and per-stratum thresholds still govern those variants. The plan should retain this distinction and scope the obligation mapping appropriately for safety-only repeats.

**Other recheck conclusions**

- Safety pass³ is preserved: three preregistered safety-bearing runs, separately tracked identities and executions, nonempty safety rows, and three passing runs. One full run plus two safety-only repeats is a proposed schedule requiring later exact approval, not authorization now.
- Mandatory closed controls, strict integer types, exact maps, count reconciliation and refusal on unreliable evidence address the original P1. Detailed bounds and refusal serialization can be completed in the engineering plan.
- The proposed receipt exposes fixed aggregates rather than arbitrary metrics or hidden case identifiers. The increased disclosure and residual covert-channel risk are acknowledged honestly.
- Diagnostic completion is separated from floor acceptance. Missing qualification evidence cannot be converted into a pass.
- Idempotency, restart uncertainty, candidate/basis binding and signed receipts remain coherent proposal requirements.
- Sections11 and the preserved restrictions retain R143 exact paid/tranche approval. Later automation may remove recurring manual execution only through an explicitly approved replacement; preparation itself waives nothing.
- Public fictional qualification remains targeted mechanism verification, distinct from the platform’s later comprehensive examination.

**First recommendation:** make the small `A`/`L` correction, then proceed to the engineering implementation plan with the revised mandatory evidence contract. This preserves extra-language coverage without opening arbitrary-label exports.

**Second recommendation:** retain R208’s manual process while preparing that correction and plan. It reduces operational machinery but retains recurring founder effort.

Verified this round:

```text
BRIEF-round2 SHA256
aee3710b4b529db5cafad4fa39539ffb3d18e9c86ced9be93a1f0a8adcd347cb

REPORT-round2 SHA256; bytes
0132a533d78ce2fdfaa66788377c1838f3c2d2341e540c6dd03c92b5184215ff
33626

Saved original review SHA256
beae3d4d9ac41f53d1d4fa1ade572d53bd4a4ea06d894f808793d0197d23df8a

MAIN HEAD; local origin/main
f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4
f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4
```

Scope: complete round2 brief and proposal; saved original review; comparison against the original proposal read in round1; reread R24, adopted AC-6/AC-8, measurement law, R143, public `grade`, and the hash-verified fictional-language record. Earlier bounded source inspection remains as recorded. No runtime, tests, project helpers, network, hidden access, subagents or writes occurred.

**Recorded stop:** recheck complete. Correct language accounting before treating this proposal as ready for the implementation plan. No implementation, custody transfer, concealed access, paid fire, deployment or activation is approved.
