# Independent review two — Holds client v2

2026-09-15. Report-only, T0/off-cliff. I authored none of the candidate. This is a bounded technical recheck of the frozen three-act Holds client successor, not a door review, permission to enact or land, whole-console qualification, or completion of R6.

**Verdict: NOT SAFE TO LAND.** The temporal-copy refusal is cured, but a separately reported cancelled-preparation race is material and independently reproduced below. The passing temporal/recovery checks do not override this refusal. The original v1 refusal remains unchanged: `../../reviewer-two/independent-review-supplement-temporal.md`, SHA-256 `07977cd04921bcbca0a318fce47aeb38532aaa54465300c6e4f6d9af0ffcd1eb`. Its two failures are historical evidence, not converted into v1 passes. The earlier custom-parent 401 focus finding also retains its correction: actual ConsoleShell recovery was independently established previously; arbitrary parents do not inherit that result.

## Exact subject and evidence boundary

| Artifact | SHA-256 |
| --- | --- |
| v2 README | `5f0218787e8d57fbe515046a24c0c825f464be1cc19075cc4cefcad5a8d1ccdb` |
| source manifest | `18ed55b7e51b5e134ab29d7998d684f044bcc4a542e5f9ad28b156f8562bc633` |
| own four-target `holds-only.patch` | `b9c7ce58043d231202c4a3d91bb0b2b1ae419fde597c68aaf85d976c76c164d4` |
| six-target `successor.patch` | `db0a34aea8358056e9ddfafa3933cf6ab2da44237f8979401b63d316fabc4e95` |
| 48-target cumulative `candidate.patch` | `22ad228d686f28cad13995d7d7470d1c4dbab60ed647d99014d18c0fe8656de8` |
| final Holds.tsx | `4b8a5139671219801e7891a86e3785cf20e21efe5c3fc95de34b4b6ffa9595d7` |
| COPY-DELTA | `79e19397e3f48ccfc4b9786c3f31505090d7c1ae9bd23bd19653b9bbcfa1cf6c` |

I inspected the source/diff and reconstructed all three patches in finite owned copies with zero fuzz and exact resulting hashes. All 48 candidate bindings, corresponding original presence/absence bindings, and retained predecessor evidence were checked again after testing. `source-verification.json`, reconstruction captures, and `post-run-verification.json` record those checks. The earlier `9b0b618e…` runtime is preserved history; it is not this subject.

Only Holds.tsx is new own runtime code. The other three own targets are tests. Imported session-v2 runtime bindings are ConsoleShell `fc0f9978e52408774eea5a80676a16fec7ef7f0cdb7312ee005f559771fc390c` and CampusSends `58bcf70341e5a50ee54babe59122afc981c8f811c86de1710ddf1a213c818ae0`; these are exact independently reviewed dependencies, not a fresh whole-session verdict here. The manifest does not import every successor session test.

Relevant unchanged dependencies: holdsReview `a8c36f922ab3ae86ee6ee4982d9ca89a823c13fca117d0285b9a399b51999e4a`; consoleSession `e114ca4e6ae66f7605f91cfaa09f310bad49387981454226942f46e903460f77`; ReviewConfirm `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1`; actionResponse `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d`; shared CSS `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0`.

The server basis remains the previously reviewed 31-target Holds server `88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8` and CONTRACT-PRECISION `2a2320c46f844aa3190c92ddd25b9c5a00b73632d9ffd991e3954993cb3efb1e`. This successor changes neither the wire reason nor the server normalization or effect contract.

## Controlling finding: P2 — cancelled preparation mutates a newer review

Reviewer one reported the boundary through the parent after my first, not-yet-delivered draft. I then inspected and independently executed that exact probe with imports alone adapted to my frozen candidate copy. Discovery belongs to reviewer one; this reproduction is mine. `preliminary-review-before-cancelled-preparation-notice.md` preserves my earlier text and is explicitly superseded by this report.

Reproduction: preparation A's headers arrive but its body remains pending; the operator cancels A, changes the reason and prepares B; B returns a valid review with its final control enabled. A's delayed body then returns either a recognized 409 or malformed 200. In both cases Holds.tsx:360–378 invokes parent `requireRead` for A. That sets recovery against the same origin, target and current read, making B's `ready` false. The still-connected B final becomes disabled, a Reload instruction appears, and clicking B sends zero finals. The valid-old-200 control retains B's enabled final and sends one final.

Shared ReviewConfirm.tsx:91–107 correctly ignores the cancelled opening's result using `openingAttempt`; however, that only guards the child's continuation. It cannot undo side effects already performed by Holds.prepare. Holds.current() guards identity/card/session origin, not ownership of a cancelled or superseded preparation within that origin. This is an actual current-candidate interaction defect, not a failure of the temporal labels or a false success/duplicate send. It unnecessarily invalidates the exact newer review and imposes a recovery action because of an explicitly abandoned preparation.

Required cure: ensure preparation-side recovery mutations have live preparation ownership across cancellation, supersession and delayed body decoding, while preserving current-401 revocation and the legitimate stale-read recovery rule. A versioned successor needs its own review; no v3 bytes are assessed here.

`cancelled-preparation-tests.txt`: **2 failed / 1 passed**, exit 1. Original copied probe hash `75e76a00518ec67e258e864b0e9e5f05bc854eecd1c9d08d3f3f5d012384e735`; import-adapted probe `2214df229dfee30ffb8538a3c325f39e740ba741894a0daafc511313210edee6`. The valid control logs React act warnings from its unsettled final continuation; its request-count observation and the two failure assertions are explicit in the preserved capture. Strict TypeScript after adding this probe exits 0. This finite reproduction is enough to refuse v2; it is not combined into a misleading aggregate passing total.

## Temporal cure and unaffected recovery assessment

The v1 defect reused “Current” and “Resulting” facts in retained pending/unknown/success records, allowing a stale reviewed value or merely proposed effect to read as present or established. In v2 Holds.tsx:230–271 and 419–430, reviewed state and proposed state are explicitly distinguished. Every retained attempt is headed “Facts and proposal reviewed before this request.” Only a strictly parsed result adds “Record returned for this request,” with returned actor, reference and timestamp. Proposed stripped reason/handle are also labelled proposed in the fresh review, before any request. This cures the cause instead of hiding the uncertain record or substituting a reread for a receipt.

The preparation retains the exact raw reason and full actor; no extra client normalization was introduced. The unchanged parser verifies the permitted stored projection and returned actor. Independent NBSP/ideographic-space reason and NEL/NBSP handle probes establish that proposed stored values can appear while a mismatched final actor still produces UNKNOWN, no actual-record heading and no second final. A local snapshot is still not durable, independently authenticated historical proof.

The new recovery state (296–412) is keyed to exact origin, action target and read object. Recognized 404/409 preparation/final refusal, or an invalid prepared snapshot, requires an explicit fresh Holds read before another review can be prepared. It neither silently submits again nor treats an unknown final as a refusal. A failed read leaves no actionable rows; a newer accepted read allows fresh review while retaining the applicable draft. Serial and origin checks prevent an older failed or unauthorized recovery read from replacing the latest read, revoking a new identity, restoring an old draft or stealing its focus.

The read focus change captures an editor-owned focus before any accepted replacement read, including a successful read which removes that row. Layout recovery acts only if that owner actually disappears and focus falls to BODY, with current origin and higher-priority request handling preserved. Surviving or outside focus is not recaptured. Current-401 focus still relies on the explicitly qualified Shell integration when the parent replaces the identity; this narrow successor does not purport to fix all arbitrary-parent behavior.

## Independent execution

All runs used the existing Node 22 binary and installed packages, a finite owned jsdom copy, and `--configLoader runner`. No browser, API, PostgreSQL, service, provider, oracle or protected scanner was used. Strict TypeScript exited 0 after the final probe correction; no product source was edited.

| Executed evidence | Result |
| --- | --- |
| Equivalent two temporal probes plus seven byte-identical prior controls | 9 passed; 3 explicitly skipped custom-parent focus cases |
| Maintained HoldsReview, HoldsRecovery and HoldsRemovalProbe suites | 58 passed |
| Four newly conceived projection/recovery races | 4 passed on corrected fixtures |
| Copied cancelled-preparation probe, independently executed after report | 2 failed / 1 passed; controlling refusal |
| Strict finite TypeScript, including the added probe | exit 0 |

The equivalent temporal probes retain their original state pairs, final/request assertions and reviewed/proposed-context test. Only lookup labels changed from Current→Reviewed and Resulting→Proposed. They establish the old unknown-502 and completed-200 defect is cured; they do not retroactively erase its failure.

The seven unchanged controls cover standalone preparation-401 recovery, malformed-422 UNKNOWN retention for all three acts across rereads with no second final, delayed valid response body across A→B→A, duplicate UUID membership/microsecond timestamp integrity, and independent notice-content/raw-stored-reason checks. The three skipped arbitrary-parent focus cases remain subject to the prior explicit production-Shell correction, not a new claim that they now pass.

The four new probes cover both projected-value acts against a mismatched returned actor, a departed identity's delayed recovery-401, and a superseded failed recovery read after a newer one-task read. They assert preserved/new drafts and focus, no stale revocation, no automatic final retry and a valid freshly prepared membership review.

**Reviewer fixture correction disclosed:** the first new-probe run had two passes and two rejected preparations. The imported default fixture strips ASCII spaces only; I had supplied non-ASCII edge whitespace without supplying its correct expected stored projection. The client correctly rejected that contradiction. `reviewer-new-recovery-before-fixture-correction.tsx` and `new-recovery-tests.txt` preserve the first source/run. The successor fixture explicitly supplies the correct stored reason for that exact input; it changes no candidate source, raw input or behavioral assertion. All four then pass. These two fixture failures are not candidate defects and are not silently counted as qualified passes.

The retained captures are `equivalent-and-prior-controls.txt`, `selected-maintained.txt`, `new-recovery-tests-qualified.txt` and `strict-types-qualified.txt`; `verification.json` binds their complete bytes, scripts and probe sources. Maintained tests are independently executed here, not independently authored. I did not repeat the entire 705-case composition or adopt maker totals as my own.

## Copy classification under selected D10

Basis: the founder-selected boundary in `/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md:38–48`, SHA `2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9`, alongside the approved Q6 untimed design/control text. Selection is not enactment of a catalog/guard change. I attribute no candidate wording to founder authorship.

The following exact new labels are **routine truthful context**, because they identify existing reviewed values, proposed values, membership or projected storage without changing authority or effects:

- “Reviewed obligation status”; “Proposed obligation status”; “Reviewed notice state”; “Proposed notice state”; “Reviewed audience status”; “Proposed audience status”.
- “Proposed queued deliveries to withdraw”; “Proposed task state”; “Reviewed card escalation hold”; “Proposed card escalation hold”; “Open tasks in this review”.
- “Proposed recorded reason”; “Proposed recorded operator handle”.

“Facts and proposal reviewed before this request” and “Record returned for this request” are **routine temporal context** with the guarded rendering described above. The first names the retained prepared snapshot; the second names a parsed returned record, not a sealed-evidence fold or independent outcome investigation. “Proposed effect” is a **routine contextual label**, not approval of the paragraph it introduces.

“Reload holds before preparing this action again.” and “Reload holds for a new review” are **routine recovery instructions** describing the implemented read requirement. They authorize no new send or blind retry and promise no successful outcome.

The four inherited consequence paragraphs about audience discharge; ending a notice and queued/in-progress/delivered limits; resolving a card-associated escalation with other open tasks; and resolving a non-card task remain **consequential reserved wording**. Their surrounding new label does not turn them into D10 routine copy or ratify them. No new policy amendment is inferred.

## Limits and final scope

I read the root live-transport README (`315724a487868f376bae2013a00d2f157e84a9876b198acdfa58bbd1c52853df`) for its stale-two-to-one and lost-response observations. Those are root's actual-browser/API claims, not new observations by this reviewer. This recheck tests the proposed cure independently in DOM/parser copies. The root's broader session-reload/sign-in focus and notice-suppression attribution findings are not cured or waived here.

Parent-lifetime attempt retention is not full-navigation or destruction-safe reconciliation. The durable receipt/outcome endpoint, historical outer-review proof, complete terminal I1/I5 coverage, R3 scope, remaining legacy consumers, real assistive-technology/usability qualification, consequential wording ratification and enactment remain explicit unfinished work. This report makes no whole-console, whole-R6, full-platform, formal-oracle, door-identity, landing or deployment claim.

The temporal-copy cure is accepted within its examined scope. The independently reproduced cancelled-preparation defect controls the exact v2 successor verdict. No later version is approved by this report.

NOT SAFE TO LAND
