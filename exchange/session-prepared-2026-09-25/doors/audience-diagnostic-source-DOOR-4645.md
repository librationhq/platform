*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# PR64 ordinary source/witness review — 4645

**REFUSED at frozen `52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a`.** Two bounded contract defects remain: incomplete H can yield a Known complete-history binding, and ordinary deletion can destroy either immutable result type. This is an independent ordinary review of root's unused pure diagnostic, not a review of my own implementation. I wrote neither the product nor its committed witnesses. T2, cliff-adjacent review; no actual cliff action. No source cure or broader authority is given.

## Exact boundary and source-first assessment

Reviewed W2 `~/.codex/worktrees/platform-landing/Libration AI Platform`, branch `codex/living-audience-diagnostic-root`, without changing checkout or refs. Base `25b48aef2bdf9ff39e5f97ef9dab211c354ff136`; final tree `5b3b01f0520f8f8c430cfc34b6f9fc81c74aa55a`. The only two commits above base are `bb61cd084e0a8604e7d5d4635c2ea268266377ed` and final `52e3e4b2e1e2c3e7d5cf1ffd87927e1b02299a1a`. Both source files were prepared before the tests-first commit ordering, as the commit message expressly records. The intermediate test-only commit is not runnable by itself. No authored-after-test-commit chronology is inferred.

I read all 701 production lines, all 370 test lines, the complete map diff, and the combined specification before maker runtime receipts. An initially truncated combined tool display was followed by separate reads of the missing portions. The source-first finding was communicated before the witness audit. The independent baseline and literal probes also ran before that audit. Parent subsequently requested the separate ordinary-deletion check; that check's provenance is explicit below.

Specification identities were checked against both existing manifests, including every referenced entry:

- `doors/living-audience-DESIGN-R2-4651.md`: 36,123 bytes, SHA256 `1d5c598b7d62bb49c1d63303ede42b4d9361a662c40be48a0508513e1a158845`.
- `doors/living-audience-DESIGN-R2-CLARIFICATION-4651.md`: 6,006 bytes, SHA256 `eafdeacc6f00730834c038ce3fd83324b615ff82e224ea023128a538628c56c6`.
- Their manifests retain SHA256 `c8f317bacfa17f32d5a8c39afdf228aabc6f83b643f9458807e88f250bdd7eed` and `92894a029bcc55c3da3fbf8c51762461c7631952c18f8fbb8ad9ea1caae3a48c` respectively. Prior design reviews and refusals remain unchanged.

Exact product: `packages/spine/notify/audience_delta.py`, 33,556 bytes, SHA256 `96f1ceb0b3757d2b1ea8eeb86710677669be2cbaf4b9f36a99ff3af66bcc6465`. Exact tests: `packages/spine/tests/test_audience_delta.py`, 20,944 bytes, SHA256 `69e6bb4acf5a6be084c8b36ea7c7d874e89f2b1e136cc88c2d12d0f141fca72a`. Working bytes, final Git blobs and maker preserved original source/test bytes agree.

Git tree-entry comparison independently found 1,475 base paths and 1,477 final paths: two additions, no removals, and only `ARCHITECTURE_MAP.md` changed among existing paths. Thus 1,474 old paths preserve exact blob/mode/type identity, including every incumbent test, caller, migration, generator and guard. This is metadata conservation, not a rerun of those paths. The combined diff is three files, 1,082 insertions and two deletions. Final map is 85,773 bytes, SHA256 `1ef4e0cd5250b87cae8e0614296eb0e99376eafbe32441fd2f6bf9715213b56e`; own static AST/name census agrees with its 94 modules, 448 public symbols, 155 direct test-directory Python files, and 146 names matching the sweep. Full unchanged-generator equality is a maker observation audited below, not my fresh generator execution.

## Blocking findings

**AD64-1 — P1 within this candidate's diagnostic contract: partial H receives Known complete-history binding.** Production lines 521–546 check the history declaration's supported mode/completeness, epoch bindings and generation/basis knowledge, but lines 539–546 require only that H has a generation. Partial H has one. The validator at lines 377–398 checks history shape/generations but does not resolve the inconsistent completeness declaration. R2 section 5 limits `history_binding` to an agreeing declared-supported complete-history mode; the clarification expressly says matching generations alone never establish complete history and requires preservation of H completeness. Calling this binding Known with `declared-complete-history-not-authenticated` overstates the supplied accounting evidence.

Literal independent fixture: complete B=P=C={f001}; E=W empty; coherent ordinary context, root/view/history epoch, all role attachments and reasons; history claims `complete-distinct-identities-unchanged-epoch-v1`, completeness complete and H generation `H-gen`. Change H to partial `{f001}`, then separately to partial empty, keeping `H-gen`. Both calls are accepted and return `history_binding.status=known` with that complete-history qualification. These are two variants of one defect. They are not a new rule requiring a partial set to pass a subset check: the contradiction is the claimed completeness of its history binding.

The result still exposes partial H in binding/cardinality and lists the set limitation. **B5 correctly remains NotEvaluated (`incomplete-envelope-input`) in both cases** because lines 633–634 independently require complete B/P/C/H. Exact P/C delta remains known. No envelope authorization or send was demonstrated. Unknown H instead produces unevaluated history, as does an explicitly partial history declaration. That makes the erroneous Known result specific and falsifiable, not a general claim that unknown handling fails.

Minimum correction for a future candidate: prevent Known complete-history binding when the supplied H accounting is partial/unknown; preserve the exact raw declaration separately, preserve unknown/unsupported behavior, and refuse any contradictory completeness assertion that the contract treats as structural. Add literal partial-nonempty and partial-empty H witnesses. A checker need not prescribe a new history policy or source implementation; at minimum these two fixtures must cease returning the false Known complete-history claim. No self-fix was made.

**AD64-2 — P1 within the promised immutable-result contract: ordinary attribute deletion succeeds.** `_OpaqueSequence` (lines 52–79) and `Diagnostic` (82–111) override `__setattr__`, but neither controls `__delattr__`. The committed witness and maker mutant cover reassignment, not deletion. On a fresh lawful result, `del result._data` succeeds; subsequent `len(result)` raises AttributeError. On a separate fresh result, `del result['delta']['value']['retained']._items` succeeds; subsequent `len` of that sequence raises AttributeError. Before deletion the lengths were 15 result groups and one retained member respectively.

This used ordinary Python `del`, with no class monkey-patch, `object.__setattr__`, memory access or alternate constructed result. The names are private slots; this is not a claim to resist arbitrary hostile reflection. Nevertheless it is the same normal attribute boundary already covered by the explicit reassignment guard and witness, and contradicts the stated immutability of an obtained result and nested collection. It destroys a shared returned object rather than producing an independent accessor copy. No sensitive exception value, altered input, authority output or contact action was observed. Minimum correction: reject normal deletion on both returned types and add witnesses that the original result remains usable afterward; retain all existing immutability/serialization assertions.

## What the inspected source and witnesses do support

The evaluator is unused: there is no changed production caller or entry-point integration. Its imports and executed paths use standard-library data handling; no clock lookup, DB, network, file output, event, token or permission path was added. The only product effects in this review were ordinary computation and bounded exceptions. All-old-path conservation rules out a hidden caller edit in this change; it does not establish that any future caller would use the API correctly.

Closed record shapes, exact non-boolean integer/ratio checks, finite identifier grammar, explicit knowledge wrappers, set completeness and context checks are present. Set attachments B/P/C use their exact view generations; H/history and prior-generation contradictions are checked independently of unrelated unknown guards. Complete operand-local B/P/E/W subset checks are preserved. Reason attachments and immutable semantic associations are validated before role/view coordinates are removed from the provenance-equality projection. Duplicate links dedupe, identity case is retained, reason changes do not inflate membership counts, and known mismatches survive unrelated unknown quality. Own controls independently confirmed these relevant refusal/unknown boundaries.

B2 uses separate additions/removals, strict exact cross-multiplication and strict absolute comparisons, with three-valued OR. It does not promote gross/net churn to policy. B5 uses H union additions, original B baseline, inclusive exact rational comparisons and inclusive absolute limits; no rounding or P-for-H substitution occurs. Withdrawal/suppression never replenish the envelope. Zero denominators keep the computable absolute component. Full B2 remains unevaluated and there is no aggregate approval field.

Calendar checks bind candidate time/view, closed coverage and half-open windows, dedupe identical windows, refuse contradictory window declarations, require declared ratified supported applicability and row20 rules, and leave selection unknown for ambiguous/partial/unverified input. Hypothetical row6/row20 arithmetic remains separate; calendar does not change B5. Applicability, freshness, provenance and sync are caller declarations, not authenticated/current facts. This review adopts no new denominator, mixed-direction, rebasing, source-health or tenant-band policy.

Normal successful result repr/str and tested serialization failures are nonsensitive; validation errors use fixed codes/schema paths. Unsupported objects are rejected without invoking their repr/iterator hooks. Input is defensively copied and results recursively wrapped; ordinary caller mutation and assignment tests pass. Internally validation/calculation use private copied Python containers, not an exposed immutable canonical-input class. No claim is made that arbitrary caller dictionaries acquire safe repr, that a concurrently changing caller graph is atomically captured, or that deliberate extraction/hostile reflection is prevented. The actual deletion defect above remains notwithstanding the other passing confidentiality/independence checks.

## Independent measurements and closure

The only fresh product runtime was three owned Python children, all with `-B`, a 60-second direct-child communication bound and own-child-only timeout handling. No timeout occurred and each child was positively reaped through completed `communicate`/returncode/poll. No global process inspection was used.

| Fresh observation | Measured result | Child / wall |
|---|---|---|
| Exact new unittest module | 12 methods, 0.305s unittest time, zero failures/errors; exit 0 | PID57583; 0.3895001249911729s |
| Independent literal primitive probes | 18 cases, 16 expectations matched, two AD64-1 variants failed expectations; observation collector exits 0 | PID57584; 0.06541595899034292s |
| Requested deletion probes | Two cases, both accepted deletion and then raised AttributeError; observation collector exits 0 | PID57939; 0.043106458004331216s |

The probe exit codes do **not** mean their contract expectations passed. Actual observations and expected predicates are retained separately. The 18-case script imports only the exact product via its path and supplies its own literal fixture; it does not import a maker fixture, seed helper or expected-result helper. The deletion script reuses that saved lawful primitive request, not a maker factory. No prior successful test was repeated for another purpose. The unittest package initializer's local connection tripwire was inspected before the new module run; no connection was exercised.

Raw argv, stdout, stderr, source identity, returncode, elapsed time and direct-child closure are in this report's artifact directory. All three children completed by `2026-09-28T13:47:42.316242+00:00`. The metadata audit's bounded Git children also returned through `check_output`; the tool calls/controllers completed. These are direct-owned-process observations, not a universal descendant census. No DB, Docker/container/image, service, port, provider, network, install, replay, held exercise or runtime lease was acquired; no such cleanup is claimed or needed. W2 remained at the frozen head with empty porcelain status after checks. All writes are this new scratch report and its artifacts.

## Original maker evidence audit, separately scoped

After the independent source assessment, I checked all **55** original artifact entries under `audience-diagnostic-witnesses-r1/` against `audience-diagnostic-witnesses-r1-manifest.json`: every size/digest matched. Manifest SHA256 `0ef352dc51106c55ad1cb53c98e09545bf73328a5514c46d58149e0ad46ebb3d`. Original source and tests equal the frozen Git/working files. I read the child loader, complete result account, all 12 patches, each raw stdout/stderr including assertion tracebacks, and the final unchanged-candidate stdout/stderr. Each preserved mutant was compared in full against source; every one is exactly one replaced line and its stored unified patch exactly matches the independently calculated diff. No redacted repository derivative was used as runtime evidence.

| Named maker mutant | Actual assertion distinction |
|---|---|
| identity-net-only | Empty additions instead of literal f0101 in a same-count swap |
| b2-or-to-and | Five subtest failures: true directional OR replaced by false |
| b5-rounded-allowance | 255/26 yields true within instead of false |
| history-reset-to-live | Growth 1 instead of 21 |
| unknown-as-empty | Partial delta instead of NotEvaluated |
| known-subset-skipped | Expected DiagnosticError absent |
| set-attachment-skipped | Expected stale-set refusal absent |
| context-check-skipped | Expected context refusal absent |
| unknown-comparator-defaulted | Known instead of NotEvaluated supplied comparator |
| boolean-is-integer | Expected structural rejection absent |
| result-reassignment | Expected immutable TypeError absent |
| nested-identity-repr | Sensitive mapping repr instead of fixed opaque label |

These are 12 named one-method observations, **16 assertion failures total** because the OR mutation has five subtest failures; all have zero test errors and recorded exit 1. They are genuine assertion discriminations, not missing imports or mere expected flags. The separately retained unchanged candidate discovers/runs 12 methods with zero failures/errors, 0.308s unittest time, exit 0, recorded child wall 0.366327083989745s. The maker records each direct child reaped and no timeouts. I audited those historical records; I did not retrospectively probe their processes or claim complete descendant closure. The known passing mutants were not rerun.

I read `audience-diagnostic-root-local-commit/result.json` and the complete map/all-five/diff logs and commit text. They record map regeneration equality, all five landing checks clean over the named two commits/three paths, and diff-check exit 0. The map digest agrees with my independent bytes; the generator's Git identity is unchanged. These remain maker checks, not a new full-oracle run or my own fresh all-five execution. The 12-method suite and 12 mutants do not amount to exhaustive execution of all 40 design cases, every invalid shape, or either missing contract witness found here.

## Disposition and receipts

Require an additive source/test correction and independent recheck for AD64-1 and AD64-2 before approving this unused diagnostic candidate. Preserve this exact-source refusal and all raw evidence. No source edit, new test commit, status/register/ledger admission, source grant, landing, external act, held PR63 retry or token/real-use permission follows. No E* or full SIGNAL qualification is established; current `reassess_notice`, G-A14-a, durable evidence, production reader authorization/currentness and later acceptance duties remain unfulfilled. R10's old full-oracle/replay evidence is not borrowed as PR64 qualification. Historical failures, original refusals and the complete-ceremony/admission holds remain intact.

All companion paths below are under `doors/audience-diagnostic-source-DOOR-4645-artifacts/` beside this report. `audit.json` binds both specification manifests, all 55 original witness files and all local-commit artifacts by exact path/size/hash, plus Git conservation and map census. SHA256 `e3c3d13087943fc33e5b3899fd9700c309fab55f8fb6e87c610689849b51940f`. Own original counterexamples/output: `probes.py` and `literal-probes.stdout` (output SHA256 `6bda33488affbe745c4b68a203faa0e89d208f4b008950363922ee420390c522`); normal deletion: `deletion-probes.py` and `deletion-probes.stdout` (output SHA256 `a96ba9bdffbb21a630bfc4e0bdf8a90cd3f637a0933d85908f89359f0c8fafe3`). Runtime receipts are `runtime-results.json` and `deletion-runtime.json`; the new-module raw stderr is SHA256 `461ac78e9e5afc74e0f00e2364a82d828fa699a7ee67b2167073214dd41696a4`. The final adjacent manifest binds this report and every own companion without self-inclusion.

Bounded review complete; no owned runtime resource remains. Stop for parent disposition of the frozen refusal.
