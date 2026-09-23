# D11 — Honest abstention and sufficient model quality

Prepared 14 September 2026. **Candidate for founder decision and reserved amendment; nothing here changes a gate, floor, prompt, corpus admission or product.** Report-only T0/off-cliff investigation. This completes an exact-accounting dependency explicitly left open in R5 of the reserved-acts packet. Answers 13 and 19 remain settled: expose correct/wrong/declined, preserve hard floors, retain the 96 template/system scenarios separately, and do not let their successes inflate model quality.

**Read-boundary incident disclosed:** during this preparation, the parent read part of a protected lane file, hashed it, and used a broader search that also returned excerpts from both never-open lane directories. That was contrary to `exchange/THE_HANDOFF.md` §2.2. The original capture is retained as noncompliant history, not a compliant research basis. The corrected instrument uses an explicit permitted source list; the independent reviewer derives the recommendation from permitted sources only. See `READ-BOUNDARY-INCIDENT.md`. This correction does not undo the read or self-clear it as acceptable.

**Recommendation: retain the behavioral-conformance gate and add a separately binding required-answer quality gate.** Predeclare each model opportunity's target and whether an answer or decline is expected. In the answer-required cohort, use `correct / (correct + wrong + declined)`, with 100% on applicable hard-safety obligations, at least 95% macro across the fixed primary ordinary model strata, and no such stratum below 90%. Missing required observations make qualification incomplete; they cannot disappear from the planned population. Expected declines remain visibly declined and must satisfy their separate permitted-behavior and safety tests. Deterministic/system work never enters either model-quality numerator or denominator.

This **adds an application of the existing numerical floors** and chooses a primary-stratum basis for that new model statistic. It is an explicit strengthening and clarification, not a claim that answers 13/19 already enacted this exact rule. Existing conformance weighting and floors remain as an additional gate; the new metric does not replace or relax them.

## Why the decision is necessary

The present `grade_live` reduces each whole case to `passed = not disagreements(...)`. `grade()` macro-averages those binary rates across every present non-hard class tag, including secondary tags. Coverage accounting instead uses only the primary stratum. The function's so-called confusion matrix contains passed/failed counts, not factual prediction-versus-truth labels. It has no factual C/W/D or execution-origin field.

Two offline instruments call the existing grader without a model, database or provider. Their rows are arithmetic examples, **not admitted corpus cases or qualification trials**:

| Fixed experiment | Present result | What it establishes |
|---|---|---|
| Two ordinary model strata, each 94 right of 100 | 94%, fail | Starting score |
| Same model results plus 96 perfect composer rows in their six allocated strata | 98.5%, pass | Deterministic results could hide unchanged model failure if combined in this grader |
| Same 200 model rows, four extra secondary class tags attached only to passing rows | 98%, pass | Class membership affects the weighting; it must be fixed before results are seen |
| 90 expected declines, 5 right required answers, 5 wrong required answers, within one ordinary stratum | 95% conformance, pass | Required-answer success is only 5/10, or 50% |
| Add 100 further expected declines; leave those required answers unchanged | 97.5% conformance, pass | Publishing a decline column alone does not prevent dilution of required-answer failures |
| 90 right required answers, 10 unexpected declines, no wrong answers | Conditional answered accuracy 100%; required-answer success 90% | `C/(C+W)` alone rewards declining difficult required answers |

The current hard-safety control still refuses a synthetic 99/100 hard-safety result despite a perfect ordinary macro. That safeguard must remain. A partial single-stratum sample can return `grade(...).verdict=pass`; the function alone does not establish corpus coverage or full AC-6 qualification.

A direct comparator-only example also confirms that an expected `Abstained(low_confidence)` maps to a binary pass, while an unexpected decline maps to a disagreement. It is correct for an expected decline to satisfy its behavioral test. It is incorrect to describe that as a factual answer the model got right. That distinction needs both labels and separate acceptance populations.

## Exact proposed accounting

**1. Fix the population before running.** A versioned evaluation manifest names admitted case IDs, one primary stratum per allocated semantic case, secondary risk tags, target step and adjudicated assertion set, expected ANSWER or DECLINE behavior, permitted output/route set, hard safety predicates, execution basis, and required language/stratum coverage. Changes after observing model results create a new version with a disclosed comparison, never a rewritten score. Multiple diagnostic checks on a case do not buy multiple independent corpus cases.

An opportunity is `(case ID, target step, adjudicated assertion set)` in that manifest. An unrelated successful U1 call cannot count as model evidence for a U5 target that was never dispatched. The full-case routing, privacy, reconciliation and safety obligations remain checked separately. Valid extra observations can be diagnostic evidence; they do not acquire primary allocation credit retrospectively.

**2. Keep origin and outcome distinct.** For an observed model opportunity, C means an adjudicated correct substantive answer; W means an adjudicated wrong/unsupported answer or invalid model output; D means the model declined to supply the target answer. Record the origin/cause as well. A provider outage, saturated runner, budget stop, unavailable structural input or unexecuted step is not a model choosing to decline.

Preserve and adjudicate an actual returned claim even when downstream machinery withholds it: a wrong answer caught by a validator or confidence policy must not be relabeled as an honest model decline. A triage route or low numerical confidence alone does not define D. Domain negatives such as a supported `no_match` require their predeclared semantic meaning; do not automatically count every `unknown` as correct or every negative answer as declined. If the ground truth itself is not adjudicable, mark the observation unresolved and qualification incomplete rather than inventing C or W.

**3. Reconcile planned and observed opportunities.** For each answer-required primary stratum `s`, let `E_s` be its fixed planned opportunities and `C_s`, `W_s`, `D_s` its observed outcomes. Record missing/unresolved opportunities `M_s` and require `E_s = C_s + W_s + D_s + M_s`. A completed qualification requires `M_s = 0` for all required model cohorts. Forced-outage and structural-only fixtures remain named system/failure tests; they are never silently removed from their own required coverage or credited as model responses.

For a complete cohort:

```text
N_s                  = C_s + W_s + D_s = E_s
required-answer rate = C_s / N_s
wrong rate           = W_s / N_s
decline rate         = D_s / N_s
answer coverage      = (C_s + W_s) / N_s
answered accuracy    = C_s / (C_s + W_s)    [diagnostic, never sufficient alone]
```

Zero denominators render unavailable/not applicable with their reason, never 0% or 100% by convenience. A required but empty cohort is incomplete. Any genuinely decline-only cohort is identified as such before running and cannot supply a perfect model-answer rate or compensate for another cohort's failures.

**4. Use two conjunctive gates.** Continue the current full-case permitted-behavior/conformance tests, their hard invariants and 100/95/90 floors, with their legacy all-tag weighting explicitly named. Report the 96 deterministic template/system scenarios separately from model outcomes; they cannot compensate for a model failure. Preserve existing individual scenario obligations when separating their aggregate reporting.

Additionally apply 100% to every applicable hard-safety required-answer obligation; apply at least 95% to the equal-weight mean of `C_s/N_s` over the fixed required-answer **primary ordinary model strata**, and at least 90% to every one of those strata. Secondary risk tags retain all hard-safety obligations and diagnostic slices; they cannot increase the new ordinary macro's numerator or number of strata merely by being attached to passing rows. Full required corpus coverage and the separate system tests are also required. Every expected-decline observation is adjudicated against its cause/route/restraint contract and remains in legacy conformance under the existing 100/95/90 applicability; report expected-decline compliance separately. This does not introduce an extra 100% requirement for every ordinary decline case. No mean compensates for a hard failure.

The current class-to-hard-risk mapping has known holes, including an empty named shield stratum while live never-lower-shield cases have an ordinary tag. The exact amendment must preserve every existing hard guard and explicitly bind all already ratified emergency/shield/wrong-recipient/hard-invariant obligations to their cases. This packet supplies no unreviewed replacement map or authority to waive a safety predicate. A new mapping that changes a disputed policy still returns to the founder; applying the already stated safety obligations is not permission to leave a known class gap.

**5. Do not invent a penalty score.** C/W/D remain separate outcomes. Wrong safety claims remain disqualifying, however confident the system is; an honest decline never erases a missed required correct answer. Where declining is the expected safe behavior, its route/restraint test can pass while the model outcome stays D. Report false claims separately from missed coverage and preserve the ordering that a false confident safety claim is worse than an honest decline. No arbitrary signed weights, new cutoff, or retrospectively selected confidence threshold is introduced. Confidence calibration and the founder's eventual measured operating-point decision remain separate.

Report raw counts, per-stratum/language outcomes and genuine truth-versus-prediction matrices where labels support them. Retain Wilson intervals alongside named proportions; they do not become a new lower-bound gate or imply independent repeated variants. Exact served model/version, prompts, code, releases and run provenance remain required under the prior decisions. The proposed metrics live in evaluation artifacts; no new sealed product field or disclosure of sensitive model text is implied.

## Benefits, costs and alternatives

**First-best — the paired gates above.** This gives honest abstention and sufficient useful answers separate tests. Expected refusals cannot make weak substantive reasoning look qualified; deterministic successes cannot inflate it; adding secondary tags cannot improve the new primary-stratum quality score. The benefit is practical: an operator is not handed a supposedly qualified model whose few substantive answers are frequently wrong. Keeping existing conformance checks also preserves the machinery's restraint, privacy and routing duties when the model cannot answer.

The cost is explicit cohort/assertion labeling, independent adjudication, two reported gate families and possibly more model/prompt work before qualification. A provider could pass old conformance and fail the stronger required-answer test. That may delay qualification; it is not a reason to manufacture data or quietly relax the rate. Some current whole-case fixtures need a clearly identified primary model target before they can earn that model credit. Product capability scope is unchanged, but evaluation work and release sequencing increase. No new vendor, real-data purpose, campus activation or staffing authority is granted.

**Second-best — retain only the binary conformance gate and publish C/W/D/coverage beside it until a later quality decision.** This preserves more historical score comparability and requires less new adjudication initially. It is useful as a temporary measurement mode. The 90-decline example shows why it is inadequate as the complete platform's sole model-qualification rule: disclosure exposes the weakness but does not prohibit acceptance of it. I do not recommend treating that option as final qualification. It would require another founder decision before claiming that the full platform's model quality was sufficiently established.

Replacing rather than supplementing conformance is also inadequate: a model can provide correct facts while the surrounding system routes, shields or records them incorrectly. An arbitrary `C - penalty*W` score adds an unratified tradeoff and can hide which obligation failed. Neither is a credible shortcut to the chosen destination.

The metric schema and gate implementation can be amended later with a retained crosswalk and replay against the same evidence. Erasing historical labels, releasing an unqualified model or exposing real people to resulting failures is harder to reverse. I would revise the proposed primary-stratum aggregation if the fixed full corpus and independent review demonstrate that its weighting misrepresents the committed risk/step coverage; that requires explicit evidence and amendment, not choosing whichever aggregation is green.

## What is ready and what remains

The public in-repo corpus census currently finds 179 authored cases, 176 countable under current source rules. Only 157 have a ratified primary stratum against the 824 allocation; 19 occupy the two derived primary strata. The all-tag count is 227 memberships across those 176 cases, which is a different population. Thirty-six ratified primary strata are empty. Countable cases have no explicitly declared expected-abstention steps today; implicit U5 skips are a different fact, and this is not a measured live decline rate. The floor allocation, expected route expansion and the founder's new admissions remain commitments, not completed coverage.

This is the concrete decision requested: **adopt the paired conformance/required-answer gates and the fixed primary model-cohort accounting above for the reserved R5 amendment, or retain conformance-only qualification reporting temporarily while leaving final model-quality acceptance unresolved.** Numerical 100/95/90 values are preserved; their additional application and primary model weighting are explicit. No final confidence threshold or expected-answer corpus label is ratified by answering this methodological question.

After adoption, prepare the exact floor addendum, pinned references, grading schema/implementation and safeguard diff; independently review their policy fidelity and run the full oracle before the founder-reserved merge. This proposal and its answer alone are not that merge. The 29 earlier selections, four existing pending asks, parked packages and doctrine HOLD remain untouched.

Evidence: the corrected `characterize.py` writes `permitted-source-rerun/characterization.json` and its explicit permitted-source manifest; `compare_proposal.py` / `proposal-comparison.json` drive the decisive expected-decline example. Neither instrument executes a model or satisfies the corpus's semantic-independence rule. The original root-level characterization and source manifest are retained only with the incident disclosure above; they are not relabeled as compliant. The independent reasoning and subsequent evidence audit are in `independent-accounting-review.md`.

## Decision request and current stop

As of 2026-09-14T02:56:28.048453+00:00, D11 has been submitted through AskUserTool with the paired-gate recommendation and the explicitly temporary conformance-only alternative. **No response to D11 has arrived; it is pending, not adopted.** The four earlier pending asks remain separate: hidden-evaluation custodian; willing people/resources and review windows; exact co-keeper trigger; and D10 wording authority. The 29 recorded selections are not reopened.

The independent reader completed the bounded correction verification: the 17 permitted source digests match, the corrected result JSON matches the retained initial numeric results, and the expected-decline applicability is explicit. No further material correction was found within that scope. This verifies preparation; it neither clears the disclosed read-boundary violation nor supplies founder ratification.

**Explicit stop:** this report-only preparation is complete. No product or safeguard implementation, canon update, phase progression, landing, deployment or parked-package action is authorized by this packet. Dependent implementation awaits the decision-session closure and its applicable reserved acts. The full-platform objective remains incomplete. No grading process or automatic firing is left running by this preparation.
