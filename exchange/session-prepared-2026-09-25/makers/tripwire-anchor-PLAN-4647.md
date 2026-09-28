*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# G-A14-e — bounded implementation plan, independent source review 4647

Date: 2026-09-28. Reviewer: GPT-6 Astra, high; no agents spawned. Basis: source-read-only checkout `~/.codex/worktrees/records-part14/Libration AI Platform`, branch `codex/entrance-resolve-road`, HEAD `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. All source paths below are relative to that absolute root. T2, safety-floor-adjacent; this plan changes no product, evidence, runtime state, promise, capability rating or admission. No product SAFE conclusion is offered.

## Decision

Implement the settled ruling by removing **only the leading word boundary on the `_EXACT` branch**. Keep its trailing boundary, keep the `_STEMS` branch verbatim, and keep every term and normalization operation unchanged. Bump the behavior version and add focused real-boundary witnesses. Preserve the historical Unicode measurements as measurements of the old matcher, with a dated correction that explains precisely which present-tense conclusions no longer describe the revised matcher.

This is execution of an explicit ruling, not permission to choose a broader recall policy. No fresh founder choice is needed for that narrow implementation under ruling100. New stems, taxonomy, language coverage, normalization changes, trailing-boundary changes, or changes to the per-lane false-redirect ceiling are outside this plan. Implementation itself has not been authorized by this planning brief.

## Load-bearing authority and its limits

`exchange/RULINGS_2026-09-02.md:27`, ruling14, says exactly:

> **Q11 the tripwire's aggressiveness — RULED B:** loosen the leading anchor for `_EXACT` as `_STEMS` already lacks a trailing one; accept the false positives; a human reads every hit. (The lane declined to recommend; the recommendation was mine and he took it.)

The grammatical objects matter: leading anchor belongs to `_EXACT`; the reference to `_STEMS` describes an already absent **trailing** anchor. It does not command removal of the stems' leading boundary. `_EXACT = ["gas"]` at `packages/spine/intake/tripwire.py:45`. The current builder at lines291–293 is:

```python
_PATTERN = re.compile(
    "|".join([r"\b" + re.escape(_fold(t)) + r"\b" for t in _EXACT]
             + [r"\b" + re.escape(_fold(t)) for t in _STEMS]))
```

The minimal intended builder is therefore:

```python
_PATTERN = re.compile(
    "|".join([re.escape(_fold(t)) + r"\b" for t in _EXACT]
             + [r"\b" + re.escape(_fold(t)) for t in _STEMS]))
```

`exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md:339–373` contains the original Q11, examples and the recorded choice, including its final ruling at370. Its discussion uses “gasoline” as an illustration of lost precision. That illustration is not an accurate consequence of the chosen leading-only operation: gasoline still fails the retained trailing boundary. Do not broaden the explicit choice to make the illustration come true. The final ruling and its separately recorded September2 text agree on the narrow operation.

Later named sources inspected: `exchange/RULINGS_2026-09-03.md:41` (ruling23, separate six-category taxonomy release); `exchange/RULINGS_2026-09-24.md:815–838` (ruling84 and its different Q11/Q12, custody/native-speaker qualification); `exchange/RULINGS_2026-09-25.md:5–6` (ruling100, engineering inside the existing promises); and targeted references in `exchange/PRESUMED_RULINGS.md`. No later explicit override of this exact anchor instruction was found in those named sources. This is a bounded finding, not an exhaustive search of all campaign history. The September25 investigation `evidence/investigations/for-the-co-founder-2026-09-25/INV-JP-1.md:210` flags this exact still-unimplemented mismatch and explicitly disclaims tracing a later refutation; it is corroborating investigation, not independent authority.

Source history supports the timing: the latest five logged changes to tripwire.py start with `9670845f` dated2026-08-31, followed by the August1 v1.5/v1.4 work. The present builder predates the September2 ruling. The existing comment at271–281 saying the founder's anchoring fork is deliberately not taken therefore cannot be treated as a veto on that later ruling.

## Expected matching changes, not runtime results

These are source-derived expectations. No matcher, test or corpus was executed during this review.

| Ordinary text fragment | Current v1.5 | Planned next version | Reason |
|---|---:|---:|---|
| `gas` | hit | hit | Existing exact positive |
| `-gas` | hit | hit | Existing punctuation boundary |
| `xgas`, `9gas`, `_gas`, `agas` | miss | hit | Ruled leading-boundary removal |
| `gasket`, `gasoline` | miss | miss | Exact trailing boundary remains |
| `fire`, `weapons`, `fires` | hit | hit | Existing stem recall remains |
| `xfire` | miss | miss | Stem leading boundary remains |

Embed the changed exact positive in an otherwise ordinary phrase such as “I smell xgas in the basement”; avoid another existing tripwire word that would make the witness pass before the change. This plan accepts suffix matches ending in gas even where they create nuisance hits, as the ruling requires. It does not add emergency vocabulary or claim that these examples cover a language lane.

Keep `_fold` at187–189 unchanged. Keep flags, search semantics at296–297, phrase gating, English/Spanish terms, punctuation handling and the fallback paths unchanged. Bump `TRIPWIRE_VERSION` from v1.5 to the next version (v1.6 if still free when implementing). The module's own11–17 explain why version history matters: earlier payloads retain the version that judged them. Do not rewrite stored payloads or relabel prior reports.

## Real production consequences and functional witness

The production effect is larger than a private Boolean, without requiring any new caller:

* `packages/spine/intake/damper.py:409–421` gives lexicon hits `tripwire_lexicon` priority. Its844 branch excludes lexicon hits from the non-emergency content-key burst throttle; the structural cap at823–856 still applies. Newly matched exact suffixes inherit this existing behavior. Do not alter either cap to compensate for recall expansion.
* `packages/spine/intake/intake.py:112–138` recomputes the hit, engages the overlay, raises a stale incoming priority where necessary, and stages `report.received` with `tripwire: {version, hit}`. The report/card/staging writes are in the surrounding transaction at143–176.
* `packages/spine/api/app.py:614–651` supplies `emergency_redirect` for an admitted card from the overlay and, for overflow, directly from `tripwire_hit` at638. The redirect does not wait for promotion from overflow. The SMS path at788 also uses this matcher; no separate policy edit is required.
* `packages/spine/api/app.py:410–466` seals **`redirect.deflection_sealed`**, not an invented `redirect.deflected` event, after the surface's confirmed-render request. The source at413–419 says: “only then does `redirect.deflection_sealed` stage” and refuses a seal where no live deflection exists. Intake alone must not manufacture that event.

Proposed red-first sequence, using existing fixtures and ordinary functional tests:

1. Add a small focused table in `tests/test_intake.py` for the examples above. The new xgas/9gas/_gas/agas expectations must fail on the current builder. Existing gas, gasket, inflection and gated-phrase controls remain. Include an explicit `xfire` miss so the test detects an accidental expansion of `_STEMS` authority; include gasoline miss so it detects accidental trailing-boundary removal.
2. Add a test in the existing `ApiSliceTest` fixture in `tests/test_api.py`. POST “I smell xgas in the basement” through the actual `/api/reports` endpoint. Require admission with `emergency_redirect=true`; read the resulting report/card and staged `report.received` to require `tripwire_lexicon`, engaged overlay, `hit=true`, and the current imported tripwire version. Before acknowledgement, require zero `redirect.deflection_sealed` events for that card. POST its `/deflection-rendered` endpoint, require the seal and the existing contact-attempt transition, repeat, and require a single seal. This fails before the matcher change at a real public boundary rather than at a synthetic authority object.
3. Use a separate ordinary negative report (“the gasket on the door is worn”) as a control: no lexicon redirect; its deflection acknowledgement remains409 as existing tests require. Retain the literal gas positive. These controls ensure the test is sensitive to the intended behavior and not an unrelated always-redirect regression.
4. Add the same newly matched exact phrase to the existing overflow emergency-flag test structure (`tests/test_api.py:128–144`), if the fixture's capacity setup can be reused without new scaffolding. Require immediate redirect while queued; do not claim a card-level deflection seal for an overflow response that has no admitted report/card yet. Keep the ordinary queued control and existing fire positive.
5. Observe the targeted new failures first; change only the matcher/version/comments; rerun the new tests plus the existing focused intake/damper/API/corpus-expectation tests with the repository's normal local fixture oracle. A checker other than the maker reviews the final diff and evidence. Neither these executions nor any oracle setup is part of this read-only task.

The real API intake route is model-free for this operation. These tests require no paid model, corpus firing, hidden-eval access, new attack harness or fabricated seal. A TestClient render acknowledgement tests the API's render-confirmation contract; it does not prove a browser visually rendered or a human saw the page. Likewise this witness does not by itself complete all forced-breaker, affirmative-control or forced-refusal AC14 cases. Keep those distinctions in the evidence report.

## Existing assertions, corpus and historical notes

I found no executable focused assertion that must be weakened to honor this narrow ruling:

* `tests/test_intake.py:145–165` keeps gas positives, gasket negative, accented/curly-apostrophe recall and plural/inflected stems. All remain correct. A message saying “word boundaries still hold” should be clarified to the **retained exact trailing boundary**; preserve the assertion.
* The shooting controls at298–343 and gravest-phrase/stroke controls at350–364 remain unchanged. In particular, the accepted “shooting a video” noise and the negative photo/archery cases cannot be deleted to manufacture a cleaner score.
* Version-bearing payload assertions at92 and128 use imported `TRIPWIRE_VERSION`; no old literal version expectation needs mass replacement.
* The Unicode witness at366–494 tests a combining mark inserted inside a term, its fold, its real intake priority, and an unassigned codepoint surviving the fold. Removing an exact leading boundary does not invalidate those assertions. Keep the executable witness.
* `tests/test_damper.py:1810–1940` uses ordinary lights-out text plus a derived symbol for script evidence; it is not a test that xgas must miss. Keep that executable witness. The `word character` assertion around `tests/test_member_surface_floor.py:168` concerns a separate UI source predicate and should not be touched.
* `tests/test_corpus.py:1458–1479` requires declared tripwire expectations to equal actual matching. Keep the gate. The existing JSON declarations inspected in `tests/corpus/tripwire_lanes.json` and `tests/corpus/t2_tripwire_lanes.json` do not establish a declared-false exact-suffix case that this change must flip. Existing literal gas positive `tw.fires.en.02` and its gasket rationale remain valid. This is static inspection, not a green corpus verdict.

If execution later exposes a previously false corpus row that now matches, do not delete it, flip its truth flag silently, or continue to count it as subtle model-only coverage. Preserve its history, explicitly record the ruled classification change, and separate its new deterministic-reference role from any model-lane coverage it formerly supplied. A genuine replacement coverage case requires its own authorized corpus work. No corpus-data changes are included in this minimum plan because none are yet demonstrated necessary.

Historical comments require an append-style correction, not regenerated numbers. `tripwire.py:201–205` records the old gas-prefix table. Its later Unicode narrative records the measured 5,026 prefix differences, 330/384 and 55/64 leading decorations, and 6/384 trailing cases for the old code/tables. Preserve the measured counts, environments, conclusions-at-the-time and links. Do not subtract gas rows from a total and present that arithmetic as a new measurement; no new sweep was run.

Add a dated v1.6 correction next to the version history and a short dated scope correction near the historical builder note. State: September2 ruling14 is now implemented only for `_EXACT`'s leading boundary; old prefix-miss measurements describe the previous matcher; stems still have a leading boundary, exact terms still have a trailing boundary, and normalization/table dependencies remain. The comments at37–44 describing EXACT as both-bounded must be unmistakably marked as the pre-ruling description with the new rule appended. The historical “fork not taken here” at271–281 remains historical and gets a pointer to the dated resolution. Preserve its original text rather than making the original investigation appear to have known a later ruling.

Apply the same short dated historical-scope pointer to the related docstring in `tests/test_intake.py:366–494`, `packages/spine/intake/damper.py:347–358`, and `tests/test_damper.py:1842–1847`. Do not claim this fixes all interpreter differences, makes matching Unicode-independent, or raises a measured safety floor. The remaining boundary and fold operations still depend on character properties.

## Acceptance boundaries and other ledger rows

The full relevant ledger rows read were `exchange/CAPABILITY_LEDGER.md:195` (G-A14-b),196 (G-A14-c),332 (G-A14-d),334 (G-A14-e), with the AC14 overview at150. They are separate work claims. The row's shorthand cannot extend ruling14 to both leading anchors.

`GROUNDWORK.md:315–319` requires the model-down emergency floor and a genuine sealed deflection; `ARCHITECTURE.md:278` sets out the pre-U1 deterministic leg plus affirmative/refusal/open-breaker legs. The ratified matrix in `exchange/MERGED_FLOORS_PROPOSAL.md:66` requires twelve lanes of200 utterances, per lane100 positive/100 hard-negative, minimum obfuscated/literal-trigger subsets, plus30/30 affirmative and30/30 forced-refusal cases, and **at most10% benign false redirects per lane**. Read the actual source row for its complete matrix; a handful of new tests is not that matrix.

The ruling accepts greater false-positive exposure. It does not repeal G-A14-c's ceiling. Implement the explicit matching rule and leave the per-lane rate unmeasured until a properly admitted lane run measures it. If valid fixed lane evidence later exceeds the ceiling, report the exact conflict for adjudication; do not secretly tighten recall, relabel negatives, average lanes together, or raise the ceiling. No benign-rate estimate can be inferred from this plan's controls.

G-A14-b's missing language/native-speaker qualification remains separate and held under the named ruling84 constraints. G-A14-d remains the separate taxonomy/stem release governed by September2 ruling9 and September3 ruling23; this matcher edit creates no taxonomy rows and adds no founder-held intent stems. The leading-anchor witness may support closing the precise implementation mismatch G-A14-e after actual implementation, independent checking and evidence adjudication; it cannot promote AC14, c, d or b as a side effect. No ledger change is requested here.

## Exact prospective file ownership and stop

Assign one future maker these five existing files only:

1. `packages/spine/intake/tripwire.py` — one matcher-branch edit, behavior-version increment, dated append-style historical/current-rule corrections.
2. `tests/test_intake.py` — additive exact-prefix/trailing/stem controls; preserve executable historical witnesses; clarify dated scope/comments only where necessary.
3. `tests/test_api.py` — additive actual intake/priority/render-confirmation witness and bounded overflow variant using existing fixture helpers.
4. `packages/spine/intake/damper.py` — **comment-only** dated historical-scope pointer at the existing Unicode cross-reference; no executable change.
5. `tests/test_damper.py` — **docstring-only** corresponding pointer; no executable witness changes.

The last two are narrowly justified because their text otherwise points to obsolete present-tense matching conclusions; they are not permission to refactor damper behavior. No corpus JSON, SQL/schema, language list, taxonomy, notices/send code, web surface, workflow, sealed file, canon, ledger or historical evidence edits. The parent's independent fixture-oracle work is not part of this ownership list. If implementation reveals another required file, disclose the concrete dependency and adjust scope before editing it.

Read-only verification at handback: `git status --short` produced no output and `git rev-parse HEAD` returned `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. Pin output previously inspected in this same review session was:

```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/records-part14/Libration AI Platform/1_Vision.md
```

Only this scratchpad plan was authored. No runtime/test/model/database/corpus execution occurred; no capability or product verdict changed. Explicit stop after handback; implementation awaits the parent's next authorized task.
