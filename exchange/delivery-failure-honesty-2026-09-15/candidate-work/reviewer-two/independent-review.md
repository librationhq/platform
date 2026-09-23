# Independent failure-honesty review two

15 September 2026. Delegated T0/off-cliff, report-only. Reviewer authored none of the submitted implementation. Scope: failure parser/display compatibility, copy truth, focused client verification and exact composition bindings. The root reported the inherited error-copy counterexample during this review; I independently reproduced it below. This is not an independently originated finding, nor a borrowed verdict.

## Controlling finding F1 — P2: unverifiable populated response is described as absent

**Disposition: NOT SAFE TO LAND for the exact bounded client composition.** The direct failure correction works in the checks below, but its malformed-response journey retains a false absence claim.

Frozen `candidate/web/src/console/CaseRoom.tsx:642` throws `the read answered with no record` when `parseNotices` rejects a response; line669 prefixes every read error with `✕ no case`. A successful HTTP200 containing an actual notice, with one contradictory `failed / presumed / claims_read=true` delivery row, therefore renders:

> ✕ no case — the read answered with no record

The parser correctly rejects the unsupported read assertion and the component exposes no partial delivery panel. That establishes that this response cannot be verified. It does **not** establish that the case or record does not exist. The inherited error branch now also receives the newly rejected `failed / confirmed / claims_read=false` association. An operator can mistake malformed evidence for absence, contrary to the task's truthful uncertainty requirement and D10's prohibition on unsupported completeness/access implications.

Own `FailureReadAbsenceIndependent.test.tsx` sends the populated200, verifies one GET and no partial panel, captures that exact status, and fails its assertion excluding `no case`/`no record`. `read-absence-tests.txt` preserves the red result. This is a deterministic DOM reproduction, not a claimed native-browser result. The existing word strings predate this candidate; the refusal concerns the current composition and does not misattribute their authorship.

Required cure: describe read unavailability/unverifiability and retain explicit reload recovery; do not loosen parsing or replace a rejected body with an empty successful result. Review exact successor words and the same malformed-response probe. No candidate was edited here.

## Exact subject and structural verification

- Cumulative54-target patch: `b810bce609cbe957ca774bff945123ed67579ae2f80ba20605f282e88452b70c`.
- Own10-target delta: `4a5b29576b8dda8ef2d3fcde963243f79efb731568d64c49b300e1f2dbc63ee2`.
- Manifest: `6e0fd6df0c60e27c4ef85924f763e0adac647de2462724bc82c4372bec120569`.
- CaseRoom: `289563ce396f24bcde83d36a603d8666f0ba067e0fbf5dd559de703bf60cd2a6`.
- Parser: `84b8f9ae9108fbfa7409ee86d549d5ef030a5d0b6f2cdc60ae22788747959c9f`.
- Lexicon: `352de7afcc4d9432b8e18a4b328846337fda322e1e53d7a738b2c4b4d1669f99`.
- Reader: `4251644fa8bb41a496373c90638e6ed145db4ee6d0f102959912f9ad26850cf2`.

Independently verified every one of58 submitted file digests, relevant recorded originals, and both patch reconstructions with zero fuzz/no offsets in owned copies. All58 sources reverified after testing. `source-bindings.json` names every unchanged dependency. `query-preservation.json` establishes by Python AST comparison that the reader differs from frozen queryv3 only in module documentation and removal of `failed` from `_DID_NOT_GO`; every other runtime node is unchanged. That is structural evidence, not another query-performance approval. Prior v1/v2 refusals remain preserved; the separate bounded queryv3 review governs that basis.

## Verified direct behavior

The raw `failed` discriminator precedes generic rung/fate presentation. Both old `did_not_go` and corrected `presumed` payloads yield the same neutral row, without rewriting raw evidence or entering Entry's presumed wrapper. The count, channel and existing failure mark survive. Same-channel first-party read rows remain separate; the failure itself never supplies a read claim, cause, non-receipt claim or retry authority.

Absent/null/empty causes remain compatible; nonempty causes, wrong containers, confirmed honesty, claimed reads, extra private fields, wrong booleans and unsafe counts are rejected. A malformed later row rejects the entire multi-notice body. Invalid rereads remove prior delivery data and recover only after a fresh valid read. Deep-frozen input is not mutated; the parser returns the accepted original object. React treats unknown channel markup as inert text. These checks establish the direct paths tested, not arbitrary raw-state consumer correctness.

Executed with existing Node22.23.2/Vitest4.1.10 and local dependencies:

- 65 existing cases across DeliveryFailure, CaseRoom and SuppressionCauses: pass.
- Eight independently authored functional methods: pass. They cover the behaviors above, including all five channel counts, the maximum exactly representable integer, same-channel read separation, and legacy-to-current rereading.
- One independent false-absence counterexample: **fails**, controlling F1.
- Strict TypeScript over the copied54 submitted client sources plus two own probe files: exit0.

Commands/configurations, per-run output and source hashes are bound in `verification.json` SHA `55dfb936bacc3ed9e227c07ad045080337cc25cd47ba0eb7e8746fc0f764dec6`. Functional probe SHA `4a2540d60aa3685797659217e55caf1a1ed27a802726133f3de23414bbb8876a`; refusal probe SHA `72e0fa05be0edd0ac6510c8ec34d9d09f591cc0b7dd08ff93a1a2fddbbaff386`; refusal capture SHA `943bb9bed78f33338d893452cf130686db0b8bf8a72217d6f7a7880db7090778`. The initial probe-creation path error, separate65-case run, and nonfatal existing jsdom canvas warning are disclosed in verification; none are hidden as product defects or counted as independent probes.

## Independent D10 copy classification

| Exact display | Classification and basis |
| --- | --- |
| `failed — this status alone does not establish whether it reached the person` | **Routine factual implementation-limit candidate.** Raw `failed` admits both refusal and failure after acceptance; this wording asserts the status and refuses an unwarranted receipt inference. It neither promises delivery/non-delivery nor instructs protective action, retries or audience changes. It does not alter authority, privacy or legal commitments. Root-authored, independently reviewed here; not founder-authored or enacted. |
| Existing `✕`, count and channel labels | Structural existing display. The explicit status and limitation travel with the mark; the mark is not used alone to claim non-receipt. No new count semantics or recipient identity is introduced. |
| Inherited `✕ no case — the read answered with no record` on populated rejection | **Fails factual truthfulness.** It cannot qualify as routine truthful copy merely because it is inherited or attached to a valid parser refusal. F1 requires a successor. |

Basis: selected D10 boundary in `/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md:38–48`; initial authority/guard enactment remains founder-reserved. The old attributed failed lexicon entry is preserved and not reused as the new sentence's authority.

## Limits

No PostgreSQL, native browser, provider or full oracle run by this reviewer; root's33PG/263client claims are not counted as my verification. No new full-server composition, production load, typography/assistive-technology or actual delivery/read qualification. Compatible client must precede or accompany the server correction; an old client's UX with the new broad category is not qualified. Neither this packet nor the query review closes history, durable navigation reconciliation, all operational uses of failed, or whole-response snapshot work. No enactment, door identity, deployment or parked-package authority is granted. F1 must be cured in new frozen bytes and rechecked; this refusal stays unchanged.

NOT SAFE TO LAND
