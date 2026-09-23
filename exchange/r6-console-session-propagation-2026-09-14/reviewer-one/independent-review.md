# Independent session-propagation review — REFUSE

2026-09-15. Reviewer-one; T0/off-cliff, report-only. I made none of these candidate bytes. **REFUSE the frozen candidate:** repeated public HTTP401 responses create an automatic Shell revocation/read loop. The analogous inherited campus path also takes focus from a surviving outside draft. Passing guarded-route checks do not resolve either finding. Earlier bounded approvals remain evidence for their original subjects, not approval transferred to this composition.

## Exact subject and reconstruction

| Artifact | Independently measured SHA-256 |
|---|---|
| `README.md` | `7a2a350fd759485b9f39deac1f9c13a0469f62b54cfa29c446b05068c4c7d1b1` |
| `TEST-AND-COPY-CHANGES.md` | `1a0115ddfc72a0ced54b5f15a97df49c3893fddde41bf3b225cd342dc6dd1f17` |
| `source-manifest.json` | `44d1e67efdfb2e44d72291cca8baf99e725347d969286c196722ff8c30a5a31e` |
| Cumulative `candidate.patch` | `824aba003d54acff245d8a6f611c8e606f98c064a54e20b1cd4d3cb8ca9c681b` |
| Narrow `session-propagation-only.patch` | `816efb4bf12d2e1f53c09c7c221f7f993c6b8c3f771cd5b7d12db518c868e8b8` |
| 38-file predecessor manifest | `7cbb4b800105e09c4f3e243347da7be672ce5e5e2e83381c833facf958c10c08` |

I read the entire narrow diff, its eight runtime subjects, all changed test premises and both new suites. All41 candidate files and all38 preserved predecessor files match the manifest. The narrow patch reconstructs all41 final targets with zero fuzz/offset in my owned directory. Separately, reversing the cumulative patch yields the frozen manifest's original product hashes; forward application then reconstructs all41 candidate targets at zero fuzz/offset. That second check uses copied bytes and declared original hashes, not a claim that a product checkout was altered or a Git state qualified. `source-verification.json` and `cumulative-reconstruction.json` preserve the exact checks. All recorded input identities and41 owned candidate files were checked again after testing without drift.

The new helper is `consoleSession.ts` `e114ca4e6ae66f7605f91cfaa09f310bad49387981454226942f46e903460f77`. Changed runtime hashes and their source context are bound by the manifest. Shared ReviewConfirm `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1`, actionResponse `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d`, shared CSS `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0`, and CampusSends v2 `6a6fd1dacfd85e77d01c15366b3fc87e6d662bde9674b6dd2f13a374267bd2e1` remain exact dependencies.

## Findings

**F1 — P2, new CaseRoom propagation regression: an unexpected public401 never reaches a stable refusal.** `candidate/web/src/console/CaseRoom.tsx:539–564` treats every session-generation change as a fresh unrevoked visit and forwards current revocation to Shell. Its public notices GET calls that revocation on401 (`:609–634`). `ConsoleShell.tsx:94–101` accepts a matching generation even when already loading, signed out or in error; it increments the generation again. That new generation immediately authorizes another component read, whose401 repeats the cycle. No button activation is needed. The comment that revocation does not itself authorize a reread is false for the composed path.

The bounded `public-states.test.tsx` probe gives each selected public path four additional401 responses after the trigger, then leaves the next request unresolved so the test cannot run an unlimited request storm. For **notices**, requests increase2→7 during startup with WhoAmI unresolved,2→7 after explicit signed-out WhoAmI401, and3→8 after verified sign-in. Each case makes one WhoAmI request and zero POSTs. The difference is five additional GET submissions, the last held at the artificial cap. These are submission counts, not server work or committed actions. All three fail the bounded-convergence assertion. Outside focus remains intact for notices.

The **send-posture** path produces the same2→7,2→7 and3→8 sequence under those three starting states. This analogous interaction already exists in inherited CampusSends plus Shell revocation; adding global propagation exposes the same unresolved convergence requirement. The CaseRoom callback is newly added here; the campus runtime is unchanged. Both public routes are actually public in the inspected route signatures (`packages/spine/api/console_api.py:345–346,887–888`). The injected raw401 is unexpected for those normal routes, but the candidate explicitly handles it and must not turn an error response into unbounded automatic requests or repeatedly invalidate an already-unseated generation.

**Required correction:** public refusal and global session revocation must converge without authorizing another automatic revocation cycle. Preserve immediate current authenticated refusal, stale-origin rejection and explicit recovery; an old/public failure must not gain fresh authority merely because Shell assigned another generation. Keep startup, already-unseated and signed-in regression witnesses. This is an ordinary implementation correction, not a new founder policy question.

**F2 — P2, inherited campus focus behavior contradicts the composed outside-focus claim.** `CampusSends.tsx:113–120,150–159` always requests its session admission's focus when revoking. In all three send-posture raw401 cases above, the previously focused **surviving input outside ConsoleShell** loses focus to that admission. Their tests fail first on this focus assertion; their logs also record the repeated-read counts. No layout removed that outside input, and no user asked to move focus. The Shell's own ownership check cannot prevent a child from taking focus first. This is separate from F1 and the earlier cured removed-editor BODY failure. The current README's broad statement that background refusals do not steal another draft's focus needs the composed runtime to satisfy it. At minimum, recover only the actually displaced owner for these paths, without losing legitimate owned recovery.

**Distinct retained limit — current wrong-card success is still accepted by legacy Holds/Ledger.** Their new helper binds the lifetime to the requested `cardId`, which correctly rejects a late old-card response. It does not validate the current response's `card_id`. Two diagnostic probes send a complete HTTP200 response for card B to a request for card A; both readers display B's row. `Holds.tsx:599–605` checks broad shape but not that identity; `Ledger.tsx:221–225` accepts any truthy body. Those same acceptance rules are in the preserved predecessor, so this is not attributed to the new session helper. The diagnostic tests assert the observed undesirable behavior to document the limitation; their green result is not acceptance of it. This report does not review the separate unfinished Holds consumer or claim it fails the same test. Legacy read/performer qualification must address the actual served target independently of callback lifetime.

## Passing evidence and test-premise review

The **49 new maintained propagation cases pass** in my finite owned copy,9.87s. They cover the five guarded readers, immediate current401 before unresolved bodies, modern review/final routes, legacy final propagation, null/incomplete seats, same-actor new generations, A–B–A, card visits, retained no-repeat after recovery, public successful rereads, and owned/outside focus for those exercised routes. The whole674-case maker suite was not rerun and is not represented as independent execution.

My additional **12 isolation controls pass**: five late HTTP200 body resolutions after same-actor session replacement, five raw non-JSON HTTP403 failures that do not become global401 evidence, and two old-card late-body controls. The two wrong-card diagnostics above also reproduce as designed. A separate public-notice pair gives **one convergence failure and one successful-read/reread control pass**. The six public-state cases give **six failures** as detailed above. Thus the qualified finite runs contain71 case executions:49 maintained passes,13 independent control passes,2 confirmations of an undesirable legacy behavior, and7 failing expectations. Strict TypeScript including the41-source composition and final independent probes exits0 without diagnostics.

The first two-case public probe fired its second notices401 during initial admission before its intended trigger; it failed while waiting for the actor, not at the intended convergence assertion. Its original source (`public-refusal-initial.tsx`) and capture (`public-refusal.txt`) remain preserved and excluded from qualified totals. The corrected fixture holds every initial public read until the selected startup state is established. No candidate code changed, no failing assertion was removed, and the preserved initial error is not presented as the qualified reproduction.

The five maintained test-premise edits accurately reflect stricter admission rather than concealing the measured loop: seated positive fixtures still exercise their former read behavior; unsigned/incomplete checks now require zero guarded reads and no protected rows; valid UUID changes still exercise actual identity transitions; anonymous GET counts are removed; and an unfocused initial public GET refusal no longer demands stolen focus. The missing case was a **repeated** public401 after global generation change. All predecessor tests remain preserved. No gate or oracle was changed.

## D10 classification and limits

I accept **only the exact reused suffix** “a verified operator identity is required to read this record” as routine factual admission/recovery wording for the following five guarded branches. This is classification evidence despite the overall feature refusal; it grants no blanket source-file exemption or enactment authority.

| Branch using `GUARDED_ADMISSION` | Complete consumer source SHA-256 |
|---|---|
| Dispatch without an admitted seat | `031726ff957e883b569133cfb63c1f903652ddd723af84c188a864e2260250fa` |
| Contact/Escalations without an admitted seat | `a63298d2e7d99eba0f42467edc2f471ba5aaced65c7a4977f5de8972d414f40e` |
| Quarantine without an admitted/current seat | `7356529d5b7255ab3ccb14d314d5e1024a10c3446c0bca72f688905aff9a7542` |
| Holds without an admitted/current seat | `7e8911e21f4480d2a43de0babac53cbd7dd7313a1496fee656c31cd5326a8f52` |
| Ledger without an admitted/current seat | `ad873edf3bd61d7a856d67cc8f7f1f88dfb6ff3d9ea16e49655cc5e44701f5a3` |

The source declaration is bound by the helper hash above. Each use describes the existing requirement rather than adding a reader class or claiming no cookie exists. I independently checked the actual guarded route signatures at `console_api.py:577–578,646–647,850–852,1282–1284,2647–2648`, full-file SHA `bf25e61fff33a614443d194f0e06a13506a3f69133b2df0de255e21e0b2183fe`; Ledger's older public-read comment is not the operative signature. Existing reader-specific leads keep their attribution. D10's selected bounded wording policy and its reserved initial guard/enactment remain as previously reviewed; reused text needs these specific new-context classifications. Campus C1–C4 remain unratified consequential candidates.

Global hiding is not cancellation. Legacy Quarantine and Holds still lack required exact review/performer binding and retained outcome reconciliation. Modern parent latches survive the tested session recovery, but component memory is not durable across full navigation. Historical full outer-review proof remains incomplete. Direct export is still navigation whose401 JavaScript does not observe. None of these independent observations establish a complete R6 destination.

This run used Node22.23.2/Vitest4.1.10, jsdom and fictional mocked transport. It made no real service, provider, account, database, browser or served-model call. No full oracle, protected scanner, Git action, candidate/product/canon edit or protected/parked read was performed. The only actual product source read was the finite public `console_api.py` route-signature check above; all writes and test caches are inside this assigned reviewer directory. Root's actual-browser verification remains separate.

## Durable evidence and reproduction

`evidence-hashes.json` binds all scripts, configurations, original/corrected probes, logs and the final verification record. Principal witnesses:

| Evidence here | SHA-256 |
|---|---|
| `probes/public-refusal.test.tsx` | `7aacdd718a4733e8ecba7b094560075171763a43317f2987acdf8f7bc2359480` |
| `public-refusal-qualified.txt` | `3339502611f9a52f69c3cd05d91aa9293c6b7e85147db847ae98d6299e779b40` |
| `probes/public-states.test.tsx` | `0a2c0c5cd1ff40ae32fc428575d593137f72f4cc9398ff09b04d6c05e650811a` |
| `public-states.txt` | `18b86c177cc7b264ac05e86ab579937666e4c9a27f7b240c0e8f71bbe768942d` |
| `probes/session-isolation.test.tsx` | `f94556428007aeb64432ad10cd959d999522b88a3991c952ebc82a676e5e9f53` |
| `maintained.txt` | `afe759036b25a98ec35ba1c17e40f23ac4a487b07ba5eb63dadea7f5d0b1506e` |
| `types-final.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

From repository root, existing Node executable `/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node` followed by:

```text
web/node_modules/vitest/vitest.mjs run --configLoader native --config exchange/r6-console-session-propagation-2026-09-14/reviewer-one/vitest.config.mjs
web/node_modules/vitest/vitest.mjs run --configLoader native --config exchange/r6-console-session-propagation-2026-09-14/reviewer-one/maintained.config.mjs
web/node_modules/typescript/bin/tsc -p exchange/r6-console-session-propagation-2026-09-14/reviewer-one/candidate/web/tsconfig.json
```

Explicit stop: refusal/evidence frozen for an ordinary maker correction and later independent recheck. No permission to enact, merge or land is supplied.
