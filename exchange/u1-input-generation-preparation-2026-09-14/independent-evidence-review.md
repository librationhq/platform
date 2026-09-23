# Independent evidence review — U1 input generation preparation

2026-09-14 · `/root/approval_code_review_two` · report-only T0, off-cliff.

**Verdict: ACCEPT the stated bounded characterization.** The complete held JSON and stdout bytes independently reproduce. No blocking instrument error or material mismatch was found. This supports describing the current input-reading/rendering/recording seams under the three scripted schedules. It does not establish a live incident, production reachability, a privacy bypass, qualified generation, implementation acceptance or landing authority. I authored neither artifact and did not review or co-author the parent's separate amendment candidate.

## Boundary and reproduction

Before source hashing or product imports, I parsed the instrument's `SOURCES` assignment and validated it against the exact five public paths listed below. Every path was relative, lacked forbidden components and traversal, had no symlink components and resolved within the repository. All five hashes matched the held capture. Before execution, the three package initializers (`packages`, `packages.spine`, `packages.spine.understand`) were checked as nonsymlink zero-byte files. I inspected the imported `runs.py` and `contracts.py` source/import structure: `runs` imports the local `contracts` module plus standard-library/Pydantic dependencies; `contracts` imports typing/Pydantic. No additional local product module is imported by that path.

The unchanged script ran in a separate Python process with bytecode disabled and stdout intercepted in memory. Exit 0; three schedules; exact equality of the entire parsed JSON and of stdout bytes, without excluding fields or timestamps. The held capture remained unchanged. Stdout SHA-256 is `d91bccfd61945fc2e342b49580aa0842f496f0e5cd3c50fcab11d0b497aa26c3`. Both artifact hashes and all five source hashes were checked again before this report was written.

I inspected the extracted worker/prompt functions, the actual imported parser, prompt type/hash and recording behavior, and relevant pipeline source around prompt construction and `_seal`. The worker, prompt and pipeline modules were not imported as a running service. No network, database, provider, real person data, protected/vault/corpus or parked-package content, recursive exchange search, full tests or product changes were used. The only reviewer write is this report.

## Reproduced observations

All schedules begin with one fictional report A and capture `report:A` through the selected `_pending_cards` function. Each builds an initial U1 prompt, then builds another U1 prompt and a U4 prompt after the selected fixture change. The same manually constructed, successfully parsed U1 claim is supplied to U4 in every schedule.

| Schedule | Repeated U1 pair equals initial pair | Later U4 report content | Captured U4 input/source refs |
|---|---|---|---|
| Stable | yes; hash unchanged | one report, original verification tier | report A only |
| Changed report metadata | no; hash changed | one report, authenticated_member tier supplied by fixture | report A only |
| Synthetic added report | no; hash changed | two report blocks, including report B's distinct words | report A only |

In each schedule, the prompt hash captured in the U4 INSERT parameters equals the hash of the actual later U4 prompt pair. Thus the digest correctly distinguishes the changed rendered inputs; no hash failure is demonstrated. The output passed directly to `record_step` validates as the supplied U4 claim, with the rationale withheld from the captured row output and its withholding recorded. The captured event is `understand.step_completed` with the fixture run ID and requested model metadata, and no served-model echo. No model was called.

The marker checks also reproduce: all initial U1 prompts lack the exact substring `REPORTED CONTEXT FOR U1`, and all later U4 prompts contain the fixture U1 campus-relevance field. These are precise string predicates. The missing marker is not proof that every kind of context is absent; current report metadata is visibly rendered. Presence of the prior claim's field is not proof of that claim's provenance or correctness.

## Source semantics and important distinctions

`worker._pending_cards` (`worker.py:332`) obtains report IDs using a tenant-scoped card/report query with explicit receipt-time/ID ordering, then builds report reference strings. `prompts_for` (`prompts.py:636`) independently calls `_reports` on each invocation. `_reports` (`prompts.py:716`) reads the current rows selected for the session tenant and card and returns rendered report blocks containing receipt time, source channel, verification tier and words. It takes no pinned report-ID list or supplied report snapshot. The cursor returns the fixture's current list on each such read; it does not execute the real ordering, predicates or isolation rules.

`record_step` (`runs.py:354`) receives a prompt and reference lists from its caller. It computes the digest from that prompt and uses supplied `source_refs` when truthy, otherwise a copy of `input_refs`; it refuses an empty resulting ancestry list. It does not derive the report membership from the rendered prompt. The probe deliberately omits `source_refs` and calls this function directly with the originally captured references, so the old source-ref list in its output is that fallback behavior. In the pipeline source, `_seal` explicitly passes the original input refs as source refs and appends the taxonomy reference to U2 input refs only. That source relationship was inspected, not run here; the full pipeline's behavior cannot be substituted with this direct helper call.

The U1 claim is fixture data, parsed before the schedules; it is not a model response to the initial U1 prompt, and no U1 run row or generated ancestry is recorded. The repeated U1 prompt is measured for comparison only. No actual round scheduler, prior-round sealing, model response, generation restart or withdrawal occurs. Consequently the captured U4 result cannot be represented as an observed production claim made on unreviewed new content or as a demonstrated U1/U4 generation incident.

`_pending_cards` explicitly comments that the current live writer path makes a fresh card per report and does not yet produce multi-report cards. The prompt reader supports multiple rows, but support at a reader seam is not reachability of the synthetic interleave. I verified that the quoted limit exists in the source; I did not audit every writer to independently establish a repository-wide absence claim. The metadata change is also a direct fixture edit, not a demonstrated authorized update, real writer or live mutation schedule. Whether either changed state would be visible during a real pass depends on writers and database/session behavior outside this experiment.

## Evidence ceilings and instrument quality

- Five public source hashes are an exact-byte source witness, not a versioned report/context snapshot, model qualification, runtime deployment manifest or privacy guarantee. They do not pin report membership, rendered row versions or claim ancestry by themselves.
- The actual selected bodies and imported parser/hash/recording helpers execute. AST extraction removes decorators and supplies globals; unselected prompt branches for taxonomy/graph steps are not exercised. This is U1/U4 prompt construction and direct U4 recording, not all eight steps or the full DAG.
- The cursor matches SQL prefixes, supplies one synthetic card and report lists in fixture order, and records selected INSERT arguments. It does not validate full SQL/parameters, ordering ties, LIMIT, tenancy, privileges, row locks, transaction boundaries, concurrent reads, constraints, commit/rollback or durability. Session checks are substituted. No real input or event is persisted or folded into proof.
- The fictionally changed verification tier is a string presented to the renderer, not an authenticated membership result. There is no authorization, HTTP, identity or reporter-verification test.
- No protected ancestry reader, shield resolver, PII boundary, recipient disclosure, model wire, clinical decision or downstream route is exercised. The captured mismatch between a later two-report prompt and an old one-report reference list at this helper seam is not a privacy-bypass demonstration.
- The script checks unchanged source hashes and emits observations rather than asserting fixed expected outcomes for every schedule. Independent byte-for-byte reproduction establishes this capture, not comprehensive regression protection. Source-selection helpers lack a complete selected-name assertion, but every dependency needed for these exercised branches resolved and executed successfully; this is not an observed failure.

Within those limits, the evidence is suitable for explaining why future multi-report/context work needs explicit consistency and ancestry rules. The experiment does not itself choose, qualify or authorize a particular snapshot/generation design. No probe or capture correction is required for its stated bounded claim.

## Exact-byte binding

SHA-256 of reviewed packet artifacts:

| Artifact | SHA-256 |
|---|---|
| `characterize_current_inputs.py` | `a83ecbb87a540ee394fc4da4585df388acf9a61a7c5fc5dfe88b3ae9594d535b` |
| `characterization.json` | `d91bccfd61945fc2e342b49580aa0842f496f0e5cd3c50fcab11d0b497aa26c3` |

Five-source allowlist:

| Source | SHA-256 |
|---|---|
| `packages/spine/understand/prompts.py` | `de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e` |
| `packages/spine/understand/contracts.py` | `679463cae233fafe3013a8b66f7c5dfb33b545f61d67289d49e3011f8d175839` |
| `packages/spine/understand/runs.py` | `db6ee5b2522cb9da7f0a6859192837b70a67a7be0f6320faed100fbc1d22db0d` |
| `packages/spine/worker.py` | `77f2e680c44b70d0f89690954b5a7640f301292770f84a9d824a1f6518880aef` |
| `packages/spine/understand/pipeline.py` | `5737d224f79f50f9bf5ddafca119b462bef1f2b4d83d0616b4607ab21e3533e4` |
