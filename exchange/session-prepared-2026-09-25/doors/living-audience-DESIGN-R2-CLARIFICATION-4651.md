# A-only r2 — additive consistency clarification, 4651

This supplement governs the three ambiguities identified by the complete independent r2 review. It adds no policy or implementation authority. Frozen r2 remains byte-identical: `living-audience-DESIGN-R2-4651.md`,36,123 bytes, SHA256 `1d5c598b7d62bb49c1d63303ede42b4d9361a662c40be48a0508513e1a158845`. Review basis: `living-audience-DESIGN-R2-REVIEW-4645.md`,11,688 bytes, SHA256 `80bf9befd80b5f4d6b6bf7608ebc40983f8d784f61111803f8d4851574e59592`; read whole. All other r2 rules and limits stand.

**R2-1 — operand-local consistency.** Check B⊆H whenever B and H are complete; independently check P⊆H whenever P and H are complete. Likewise check E⊆H and W⊆H independently when each respective pair is complete. Unknown history, unknown comparator inputs or another unknown set never masks a contradiction whose own operands are known. Equality checks on repeated declared context/epoch/generation/window identities follow the same rule: validate the operands that are present, regardless of unrelated unknowns. This does not extend subset policy to partial/unknown universes. Existing structural checks on each supplied reason/context association still apply.

The review's literal counterexamples both refuse structurally: complete B={f001,f002}, complete H={f001}, P=Unknown gives B-not-subset-H; B=Unknown, complete P={f002}, complete H={f001} gives P-not-subset-H. These do not produce an unknown-bearing success result. Unknown W does not erase a known A∩E diagnostic, and unknown E does not erase a known A∩W. No aggregate verdict is introduced.

**R2-2 — exact attachments and provenance equality.** Use one simple generation namespace for B/P/C and their respective views:

| Set role | Required attachment for a complete or partial set |
|---|---|
| B | Its generation equals approval view generation. |
| P | Its generation equals prior view generation. |
| C | Its generation equals candidate view generation. |

Role determines the associated view_id; no alternative set-to-view mapping is accepted. The repeated context must already agree. An Unknown set has no claimed set generation or members; its result binding records role, unknown completeness/reason and the corresponding view_id/generation separately, without pretending that view supplies a known set. Result binding for each complete/partial set records role, completeness, set generation and associated view_id/generation. Thus candidate view generation v2 with C generation s1 is structural stale-set-attachment refusal even when candidate reason links correctly name v2. Distinct namespaces are not an alternative interpretation of this version.

When H has a declared generation and history names its H generation, they must be equal independently of other unknowns. Result binding retains H completeness/generation, history's declared H generation, epoch and basis, with unknown tags preserved. Matching generations alone never establish complete or authenticated history. E/W retain their own separately declared diagnostic generations in result binding; they are not silently attached to the candidate view or authenticated by it.

After all reason context/view attachments have been validated, provenance equality for each exact member compares the deduped semantic association set: member_ref, kind, immutable reason_ref, source_ref and origin_generation. Exclude role, view_id and view generation from this equality projection; those coordinates have already been checked. For example, P attached to prior-view/v1 and C attached to candidate-view/v2 may both associate f001 with membership reason r001, source sis-fixture, origin batch1. The provenance comparison is equal. Changing the semantic reason to r002 changes provenance but not the member set. Changing r001's member/source/origin inconsistently still triggers r2's conflicting-reason-binding refusal; excluding attachment coordinates does not weaken that check.

**R2-3 — finite fixture coverage.** Common F(n) explicitly declares complete reason_coverage for B,P,C and supplies a consistent reason for every member. For an ordinary case changing a role's set, update both its links and coverage:

- Complete nonempty: declared-complete coverage and consistent links for all members.
- Complete empty: declared-complete coverage and no links; this is a known empty universe.
- Partial: declared-partial coverage, with consistent links only for the supplied members. Case22 therefore has partial C={f001}, candidate declared-partial coverage and its f001 link.
- Unknown: unknown coverage and no links. Case23 therefore has Unknown C, unknown candidate coverage and no candidate links.

The same updates apply to the variants in case40 and to B/P changes. They do not override deliberately invalid cases. Add the deliberate contradiction case: either partial C={f001} or Unknown C accompanied by declared-complete candidate universe coverage is structurally refused, even if the available links are internally consistent. No arithmetic result is returned. These are literal design cases, not executed tests or observed reds.

**Practical confidentiality scope.** Opaque local input/result records, controlled nonsensitive repr/errors and safe stock serialization failures for a fixed local type satisfy r2. One universal custom exception sentence from every generic encoder is not required. No global encoder monkey-patch, export helper or promise to prevent deliberate caller extraction is introduced. The safe-stock-failure reading does not permit sensitive values in an exception or repr.

T0 report-only on exact R10; no source/tests/snippets, imports, evaluation runtime, DB/Docker/network, agents, sends, refs or ledger/admission action. W2 remains clean452. A is still an unused non-authorizing preparatory evaluator; no caller or G-A14-a completion is claimed. All source/token/external/admission holds remain. No resources acquired; stop for bounded independent verification.
