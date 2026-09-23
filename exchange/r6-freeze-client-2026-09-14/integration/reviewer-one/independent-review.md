# Independent review — campus v2 and Shell identity/focus composition

2026-09-14. Reviewer-one, report-only T0/off-cliff. I authored neither submitted cure. I read their actual narrow diffs, final sources, manifests and stated contracts before testing the composition. This is an independent bounded cure review, not implementation enactment, full R6 acceptance, a door review or landing approval.

**A — ACCEPT the campus v2 focus/draft correction within this scope. B — ACCEPT the Dispatch focus-ownership and Quarantine identity-read correction within this scope.** No new blocking defect was established in these exact deltas. Both verdicts require the dependencies and composition below. Neither accepts Quarantine's existing performer as R6-complete.

The original campus refusal remains unchanged at `../../reviewer-one/independent-review.md`, SHA-256 `c63658ddff953c976eff32e0e5389698e3420c0277e1bc3d1f19c717b0a34177`. Its original eight probes remain byte-identical, `e70fda09d423de26532eca56631cef4e6c2234d7381c151b14d3d4b6919d658c`; all eight pass against this composition. The predecessor failure is not rewritten into an earlier approval.

## Exact subjects

All paths in this section are relative to `exchange/r6-freeze-client-2026-09-14/`. SHA-256 values were measured independently.

| Subject | SHA-256 |
|---|---|
| A `v2/README.md` | `d25db564c04699a354de60398886b3ea67c5a601890839bb51658e22633beee6` |
| A `v2/source-manifest.json` | `b86ee04ff9ce9300b66d9535f6119e8003c6929e1c398b913938e8e9323e2fed` |
| A narrow `v2/focus-and-draft-only.patch` | `78792514846d3ff829e57c79b0d22012a83db573a15b7dffd534a12429f8587d` |
| A cumulative `v2/candidate.patch` identity | `90b5689cb2e8a1bf304d851fdb03569b240d44574a2177621f546d7201248df5` |
| A `CampusSends.tsx` | `6a6fd1dacfd85e77d01c15366b3fc87e6d662bde9674b6dd2f13a374267bd2e1` |
| A new `CampusSendsReadRecovery.test.tsx` | `2f4864b803cf6e539e3cbf4df8f0d9991291839af566707ff734a23708dc95fa` |
| B `integration/README.md` | `4684837c87737b2359f76b3a68306716dc954d130eb5858298f3119478b4b2d4` |
| B `integration/source-manifest.json` | `126618e0a2a6936fd36bdcbf165be6e5693deb835954d2867475633bf65cab64` |
| B `integration/cure.patch` | `0e80e158de0af0f4c3171c724eb7db5048c1d7f700caf27c2a9c494c5bb7614d` |
| B `Dispatch.tsx` | `fe013416c8c4ce088ba5420169317e78cb49685ceb638d5ff9fd43bb5279dcf4` |
| B `Quarantine.tsx` | `9cf3d2c808cb1ff002b64ba5ac92117949759085a860431e23e63292fba6ca90` |
| Pre-cure 34-source `live-snapshot-manifest.json` | `a049936b5da902b7dacc9fac1740a63221b682f98a63f901ad4a7fa0555f472e` |

The two-target A and five-target B narrow patches each reconstructed their candidate bytes with zero fuzz and zero offsets in owned directories. The cumulative A patch is an identity reference; this run reconstructed the narrow correction, not all prior cumulative patch history. The B fixture changes were read in the actual diff: the legacy Quarantine read fixtures now supply a seat, and the unseated expectation withholds the guarded record and checks zero reads. The complete predecessor test source remains preserved; its hash was verified against the named original.

`composition.json` (`627c985fb6a11b93f731b31e926e61b04ffbcbe1af2c176bfd99334c90d9bd65`) gives the finite 38-file runtime/test composition: exact frozen 34 sources, A's final sources/new test, and B's five final sources. In particular it keeps the actual newer CaseRoom and Contact dependencies from the full Shell snapshot. Both narrow patches, all 59 recorded input identities and all 38 resulting files were checked again after the run; no drift was found.

Unchanged shared provenance: ReviewConfirm `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1`; actionResponse `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d`; shared CSS `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0`. These are the previously independently reviewed shared bytes, not new helper work authored or newly granted authority by this report. The manifest retains the exact parser, Shell and other dependency identities.

## What the independent checks establish

**A:** `CampusSends.tsx:134–159` captures the exact focused editor/review element only for the current failing read, then consumes that request after disconnection and BODY focus. Existing session/result requests take precedence. My original removed-editor failure now focuses Reload; its outside-draft control still preserves outside focus. Parent draft storage retains exact raw text only for the same visit and act. The maintained cases exercise malformed and failed reads, review heading/final/Back focus, retained receipt focus, newer reads, all identity fields/session changes, stop→lift→stop and success clearing. My additional constant-sessionVersion A–B–A case confirms that the identity key itself, not only a changed session version, rejects the old failed read without clearing the fresh A draft. A late preparation after removal/recovery cannot restore the old review or move focus over current editing. These changes do not clear the attempt latch or use public posture to reconcile an unknown act.

**B Dispatch:** `Dispatch.tsx:218–231,259–266` captures focus from its own surface before current401 redaction, and consumes recovery once only after that node disappears and BODY owns focus. The actual Shell regression retains campus session-admission focus across a later background Dispatch401. The existing preparation401 ownership pair passes. My independent final401 pair proves immediate redaction before a deferred JSON body resolves, recovers an owned pending status, leaves an outside draft alone, and does not steal focus when that old body later settles. An old A GET401 after B and fresh A cannot revoke or refocus current editing. The 129 unchanged Dispatch compatibility cases also pass; this delta does not relax its attempt state or retry rules.

**B Quarantine:** `Quarantine.tsx:373–381` withholds the guarded view and makes zero reads without a supplied seat; the keyed inner lifetime prevents old rows from crossing identity visits. The actual strict Shell validates/copies all five WhoAmI fields (`ConsoleShell.tsx:76–97`) and supplies that complete object (`:361`). The old read's `live` guard prevents its later response painting into the new view. My probes additionally show an unfinished legacy hold is cancelled before firing across null/return, and an already-started old POST returning overflowed,401 or a transport loss after A–B–A cannot paint old results, trigger the new view's reread, clear its reason or change its focus. This is callback isolation; it does not cancel an already-started POST or prove its outcome retained elsewhere.

## Actual execution and evidence

One composed run: **357/357 passed in 11 suites, 24.59s**, with existing Node22.23.2 and repository Vitest4.1.10 dependencies. Split:159 original campus/parser/Shell/shared cases +19 A regressions +8 unchanged prior independent probes +129 Dispatch cases +26 disclosed Quarantine compatibility cases +7 B regressions/controls +9 new independent probes. Strict TypeScript, including the full finite source composition and independent probes, exited0 with no diagnostics. No failing execution was suppressed or rerun to get this result. No packages were installed, and no real HTTP/service/provider/database was used.

| Evidence here | SHA-256 |
|---|---|
| `tests.txt` | `62ddc9a4c342f4e073678ab5a9eb405621a6aae60d6fd048636c7da73c1c86a8` |
| `types.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `probes/cure-isolation.test.tsx` | `2b3e545b0e8a7baa86a60e175dcce09a16a629fc82cdadf1e24cb29b0d72006e` |
| `prepare.py` | `4d95bc93f7581cd9b7d39d864474cd2b7798d1fc2046904db668b827f2c904da` |
| `postcheck.json` | `20745e7b752f00018fbfbb503044de8e19b98dc805e2b372d36980fb2636dfe2` |

`evidence-hashes.json` also binds the configuration, preparation output and unchanged copied probes. Commands from repo root:

```text
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --configLoader native --config exchange/r6-freeze-client-2026-09-14/integration/reviewer-one/vitest.config.mjs
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/typescript/bin/tsc --project exchange/r6-freeze-client-2026-09-14/integration/reviewer-one/candidate/web/tsconfig.json
```

All new writes, source copies, configuration and caches are in this assigned reviewer directory. No product/canon/Git/remote writes, protected scans, oracle runs or protected/parked reads were performed.

## Copy classification and release limits

I independently accept the exact new suffix **“a verified operator identity is required to read this record”**, in `Quarantine.tsx:376` bound to source `9cf3d2c…ca90`, as D10 routine explanation of this existing guarded read/UI admission. It adds no class of reader or permission, does not claim the server lacks a cookie while WhoAmI is loading, and does not promise privacy, safety or completeness. This conclusion uses the full source context and the strict Shell branch, not the presence of a marker. The unchanged lead-in retains its existing citation. D10's candidate boundary is `exchange/wording-enactment-2026-09-14/evidence-candidate/files/A43_PANEL_SENTENCES.md:598–642`, previously reviewed SHA `967dcde79ea274c7eca472f5ff2a526e4820c5e7b8b5687768d951abd4227d9b`. This is classification evidence; initial authority/guard enactment remains reserved. A adds no copy. Campus C1–C4 are still unratified consequential candidates; neither verdict approves those sentences or a file-wide wording exemption.

**Composed release remains unsatisfied.** Quarantine still uses its legacy timer and unbound performer. Its pending/unknown readmission is not retained as an actionable obligation across the new inner lifetime; a fresh view can again offer its old row. The independent late-result tests deliberately prove only that an old callback cannot contaminate that view. They do not turn discarding presentation into cancellation, non-execution, reconciliation or a safe retry. Full R6 review/performer binding, current401 propagation to Shell, interrupted readmission reconciliation and durable outcome handling remain owed. This limitation must travel with B; accepting its read-isolation cure cannot certify that performer.

Navigation/document-reload durability and historical full outer-review proof remain unbuilt for the broader composition. Tests used jsdom and fictional mocked responses; served-model behavior, real browser/assistive behavior, actual server composition and destination qualification were not independently exercised in this run. Root's renewed browser work is separate evidence. Axe's missing-canvas color-contrast result is INCOMPLETE, not a pass. Existing timer assertions establish only unchanged compatibility, not acceptance of that timer under the selected untimed design.

Explicit stop: these exact A and B deltas and their tested composition are reviewed at the stated bounded scope. No implementation, authority enactment or landing follows from this report.
