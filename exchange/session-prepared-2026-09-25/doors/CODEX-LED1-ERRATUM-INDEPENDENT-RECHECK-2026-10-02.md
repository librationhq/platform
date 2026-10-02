# LED1 erratum independent recheck

## Verdict

**NOT YET SAFE for witness dispatch.** The erratum substantially cures B1, B2 and B4. B3’s independent-baseline design is sound at plan level, but two concrete interface defects remain. Current policy-status statements also need an append-only update.

These are ordinary corrections. They require neither a new founder question nor another census, sweep or source recovery. Independent baseline preparation may proceed within its existing bounded assignment.

I authored neither B’s original plan nor this erratum. This review was T0, off-cliff, read-only and report-only. Requested setting: GPT-6.1 Sol High; served model/effort telemetry was unavailable.

## Reviewed identities and basis

| Record under P | Bytes | SHA-256 |
|---|---:|---|
| `briefs/CODEX-LED1-ERRATUM-INDEPENDENT-RECHECK-BRIEF-2026-10-02.md` | 4,039 | `3de109ce267cf0f99ef99150624984dd3ccdbec939111cd11decfdbbd2f71be5` |
| `investigations/CODEX-LED1-PLAN-ERRATUM-1-2026-10-01.md` | 58,395 | `5bfbaa7deefd53b234f4689f3a8e269406f879f26b9adc429d22c66919d30497` |
| `doors/CODEX-LED1-PLAN-DOOR-2026-10-01.md` | 22,206 | `cefef1dc167b9df76091c9a71c1abf49dd51a728c4510b57055054a19f33bfae` |
| `investigations/CODEX-LED1-PLAN-2026-10-01.md` | 63,265 | `1efd5f146e474c0ec016d6e6512756f2e9be13652f2d6306d1395eda6fb6d1bf` |

I read the complete brief, erratum and prior door, and the relevant original-plan sections. Required truncated spans were recovered.

Product/canon reads used `origin/main` only. Its observed commit remained:

```text
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

Current PR-220 was read in full at `C/exchange/PRESUMED_RULINGS.md:1992–1998`. That current record was 655,445 bytes, SHA-256 `dd176427dce1c720f8ea58433f45213cf85fe6a0ba5eb782202f1d850992ba2b`.

The source checks below establish static support for the correction. They supply no new behavioral, ancestry, admission, floor or activation certificate.

## B1 — cured at plan level

PR-220’s distinction survives independent challenge.

| Claim | Judgment and controlling evidence |
|---|---|
| `R-S7.token` | Retain its narrow GREEN claim. Main ledger:281 promises ordinary construction refusal and revoked-token loading refusal. `test_notify_token.py:86–118,130–139` targets those behaviors; `notify/token.py:367–379` refuses a revoked token. The separate wire-path obligation remains `G-A2-b`, main ledger:161, RED. |
| `R-ALL.shield` | Retain its narrow GREEN claim. Main ledger:312 explicitly assigns the elevation producer to `G-A16-a`. The endpoint test at `test_api.py:573–650` reads existing evidence, changes its report to elevated, then requires withholding of claim and prompt hash. It does not test the elevation producer; main ledger:203 retains that separate RED obligation. |
| `R-S7.emergency` | The proposed AMBER qualification is justified. The named tests establish adapter invocation and `gateway_accepted` (`test_consent_carveout.py:146–156`; `test_stop_during_hold.py:280–307`). `notify/send.py:153` expressly distinguishes SMS gateway acceptance from email dispatch. Neither observation establishes that a person was reached. Preserve the original reach promise and its remaining work. |
| `R-ALL.person-data` | The proposed AMBER qualification is justified. Main ledger:311 makes a universal tracked-tree claim. `pii.py:27–45` expressly excludes several number forms, names, postal addresses and encoded/split representations. Its predicate at:170–182 checks recognized email/phone patterns. Preserve the fictional-only promise; record scanner and human-review limits without calling the recognized grammar universal coverage. |

Retaining token/shield GREEN does not discharge their broader producer, wire, privacy or export debts. Their existing evidence remains historical evidence with its existing qualifications.

## B2 — corrected bindings are independently supported

The formerly omitted duties now have identifiable homes, owners and distinct conditions:

- **EL-1:** `ARCHITECTURE.md:258` and current Settlement:136 support model-flag entry into the emergency overlay and governed handoff, with understanding continuing. It must remain distinct from EH-1’s affirmative control at Architecture:278 and Settlement:137. Sharing `G-A4-e` is permissible only when both complete clauses and producer owners remain visible.
- **LA-2:** current ruling214:502 supplies the emergency line, receipts, status sentences and STOP/STOPALL/START confirmations; reviewed-variant lookup; explicit English fallback; no language guessing; and native-review/seating requirements. The broad multilingual-intake commitment remains separate.
- **LA-3:** ruling205:478 supplies every variant beside English, joint approval, binding of every variant’s bytes, fresh approval after change, the reader-language machine-translation mark and English beneath. Rulings187/201 retain fallback and seating dependencies.
- **General WS-1:** ruling201:468 governs every person-facing sentence, truthful drafts, fictional DRAFT rendering, real-campus refusal, seating cites and regeneration. Expanding `SC-P1.degraded-banner` to carry this duty is permissible if its capability visibly includes it. The separate ACT wire-words row cannot absorb the P1 duty.
- **NP-1:** rulings215/216:504/506 support the published seat name, unchanged sealed identity, real-activation refusal for missing names, correction-first presentation and the HR-2 condition before withdrawn original words appear. A role alone is insufficient.
- **Block18:** current `SETTLE-4836-DISPOSITION-2026-10-01.md:28` distinguishes ordinary words/data refresh from a changed enforcement predicate requiring instrument ceremony.

These mappings are accounting proposals. They do not establish implemented producers or accepted product behavior.

## B4 — corrected authority attribution is supported

- **E-14/E-15:** current PR-121:1376 explicitly records F2’s claimed-then-disabled owner case—binding refuses with `eh_invalid_reason` NULL—and F3’s manualized unbound episode with `artifact_id` NULL. The original PR-122 attribution is superseded correctly.
- **E-29:** PR-141:1536 identifies the missing guard that must refuse a source contract whose digest the checker-change register does not name. This is separate from block18 regeneration. `reviewed_base` provenance is not itself proof that later bound bytes were independently accepted.
- **A19:** Architecture:1406–1416 includes the danger-class declared dependency, sealed `impact.danger_flagged`, opening of `redirected_emergency`, full handoff machinery and AC-4/AC-14 leg. The expanded selector restores the operative conditions.
- **A29:** Architecture:1267–1279 includes supersession, reissue toward the activation custody endpoint and every generating account, holder registration and the explicit impossibility of global recall.
- **B6a/B6b:** FORKS:330–334 and:590–595 supply the operative proxy-acknowledgment and withdrawal-at-drive clauses. Their recovery does not reproduce their historical behavior.
- **B9:** main PR-16:414–422 supplies the two-worker/same-campus interleaving condition. Its original Phase-2 placement is historical; the current witness assignment remains qualified and unmeasured.

## Corrected arithmetic

The fixed proposal’s arithmetic is correct:

| Population | GREEN | AMBER | RED | WAITS-FOUNDER | Scope | Superseded | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Incumbent proposal | 57 | 69 | 65 | 3 | 17 | 1 | 212 |
| With 106 proposed additions | 57 | 69 | 163 | 3 | 25 | 1 | 318 |

The additions remain `9 + 48 + 13 + 36 = 106`.

The baseline’s `212 + 9 + 55 + 13 + 36 + 6 = 331` counts **accounting bindings**, including intentional overlaps. It is not 331 disjoint capabilities or fulfilled promises.

This recheck did not rerun membership census or corpus joins. The fixed inventories and prior review remain preserved. Actual integration must independently reconcile accepted QG/ACT additions, ID order, baseline extension, Counts and pin against its actual base; neither 318 nor 331 is an unconditional final denominator.

## Remaining corrections

### F1 — P1: the closed ID grammar contradicts its valid example

**Claim:** Erratum:641 permits IDs containing ASCII letters/digits and `_ . : -`, then gives `X:LA-3/c04` as its condition-ID example.

**Falsifiable consequence:** An implementation enforcing the stated grammar rejects that purported valid condition ID. An implementation accepting it departs from the closed grammar. Independent makers can produce incompatible fixtures and guards while each follows part of the plan.

**Smallest complete cure:** Append one explicit condition-ID rule. For example, retain obligation/ledger IDs under the existing character set and define condition IDs as `<obligation-id>/c<positive-decimal>`. Alternatively, change the example and all planned condition IDs to an allowed separator. State uniqueness and exact obligation-prefix checks. Use the selected rule in the honest fixture and a one-character invalid-ID plant.

This is a grammar correction, not a new canonical promise list.

### F2 — P1: rendered-map refusal has no explicit input binding

**Claim:** Erratum:593 promises that Markdown divergence is refused;:705 names `RENDER_MISMATCH`;:719 assigns rendered-map agreement to the API. But the six arguments at:652–659 provide ledger text, IDs, parsed map, baseline, source reader and parser. The integration description at:729 loads baseline and map without explicitly loading the Markdown view.

**Falsifiable consequence:** Change only the human Markdown map while leaving JSON, ledger, IDs and baseline unchanged. The specified API inputs remain identical. Unless another operational comparison is explicitly bound, its verdict cannot distinguish the truthful view from the misleading one.

**Smallest complete cure:** Choose and specify either:

1. An explicit `rendered_map_text` API argument; or
2. A separate renderer/comparator invoked by the incumbent operational truth check, which loads the exact Markdown path and adds `RENDER_MISMATCH` to the same refusal result.

Define the rendering comparison convention. Require an honest positive, unchanged-JSON/changed-Markdown sabotage, and an integration witness proving that the normal truth-check call reaches this comparison. A comparator exercised only by its own test is insufficient.

### F3 — P1 for current dispatch: synchronize answered authority without claiming enactment

Erratum:839,997,1036 and retained original-plan:701–713 still describe now-answered policy questions as pending or unselected.

**Consequence:** A newly prepared baseline or W3 fixture could preserve obsolete authority status, reject selected policy, or conflate selection with the still-owed sealed/real act.

**Finite cure:** Append the current ruling citations and separate:

- Prospective policy selected;
- Exact enactment or implementation owed;
- Specific real/provider/paid/sealed act still gated.

This includes the answered governed-handoff choices and Judge direction. Q22 remains unasked/full-cost gated. Do not default every associated hold to resolved merely because its policy question was answered.

## B3 — sound design, with the above interface cures still required

The following are independently reasonable at plan level:

- A separately prepared, independently checked source baseline.
- Witness expectations derived independently of candidate ledger/map membership.
- Operational baseline pinning and paired-deletion controls.
- Complete source snapshots, selectors, condition text and overlap accounting.
- Strict decoding and structured refusal categories.
- Separate baseline, data, instrument and witness makers.
- Actual incumbent `_id_refusals` controls and a later-earned-promotion positive.
- Explicit limits on what metadata can establish.

The future baseline, span digests and operational map are **deliberately unmaterialized preparation outputs**, not concealed completed instruments. Their absence alone is not another plan defect.

Before witness dispatch, their checked contract must nevertheless make the referenced progression policy concrete: how `progression_id`, accepted qualification records, floor/admission pointers and the checked baseline version resolve. No fixture may supply an arbitrary progression ID or a self-declared acceptance label as sufficient evidence.

W5 must enforce distinctions it can establish from checked records. Relabeling an unlanded report “main,” or an unclassified test “admitted,” cannot make it so. The erratum’s:739–751 limitations correctly prevent metadata from becoming a behavioral or ancestry certificate.

## Work remaining and closure implications

| Owner | Remaining finite work | Acceptance trigger/evidence |
|---|---|---|
| B/root | Append F1–F3 cures | Different-checker confirmation of exact corrected contract before witness dispatch |
| Independent baseline maker/checker | Materialize complete source-derived baseline, conditions, overlaps, holds, progression policy and pins | Exact source/condition comparison and accepted artifact identity |
| Separate witness maker | Build valid positives and W1–W6 controls | Setup succeeds; named assertions fail for intended defects; no import/setup failure counted as behavioral red |
| Instrument maker | Implement API, renderer binding and incumbent integration | Actual call-site reach, honest positive, finite sabotages and preserved incumbent refusals |
| Serial LED1 data maker | Prepare ledger/IDs/map on actual integration base | Accepted additions preserved; generated order, Counts and pin agree |
| Accountable hand and independent doors | Effective act1, final binding/register and integrated review | Required authority first; exact final bytes, independent ordinary/bypass findings and authorized final-tree evidence |

The incumbent checker is not text/AST-only: `Tree.__init__:445–453` resolves routes, and `_symbol:486–493` imports product modules. Future execution therefore needs its own authorized environment and bounded dispatch. Nothing in this review grants that operation.

The eight partial RED→AMBER proposals remain qualified. The nine hand-buildable waits remain proposed RED allocations with their separate real-act gates. All 153 incumbent non-GREEN dispositions remain preserved; unavailable E* names, floor enumerations and historical outcomes remain unavailable.

**ACT0:** LED1 can make debts and gates visible. It cannot certify activation readiness, seating, paid execution, human reach, floor performance or provider coverage.

**Final audit package:** Record this as a substantially repaired plan with three finite corrections remaining. After those corrections and checked preparation, the next trigger is bounded witness/instrument dispatch. LED1 accounting completion will still not mean completion of its proposed capabilities or examination acceptance.

## Stop record

No files were written. No candidate/product imports, tests, scans, runtime, containers, network/provider calls, paid operations, private/held access, mutations or promotions occurred. No guard refusal occurred.

One mistaken dated ruling-file pointer was absent; the erratum’s exact `exchange/RULINGS_2026-09-30.md` pointer was then read. Source absence was not treated as a behavioral failure. Public fictional fixture literals observed in permitted source are not evidence of real contact data or activation.

**Stop after this report for preservation.**