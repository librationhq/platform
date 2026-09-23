# Independent member/report client review one — candidate07

T0/off-cliff, exchange-only successor review. The reviewer built none of the
candidate product source. This review succeeds REVIEW-candidate06.md without
rewriting its refusal. Both earlier defects are corrected in the exact frozen07
inputs assessed here. No new material finding remains within this bounded review.

Basis remains the full goal objective, INTERFACE.md and the client preparation
scope. REVIEW-INPUTS-v7.json points to captured candidate07/inputs. I verified all
15 named hashes before copying them into client-review-one/candidate07, read the
changed source and tests in full, and compared them with my frozen06 inputs.
Only MemberReport.tsx, memberReporting.ts and their two corresponding test files
changed. All15 source and reviewer-copy hashes remained unchanged after execution.
The captured maker runner was read as evidence and was not executed from its
relocated path.

R1 is resolved: the host exposes Sign out when context is unavailable or an auth
action has failed, as well as for a confirmed member. The unchanged independent
invalid-cookie probe now passes. The carried host recovery case also executes the
stubbed401→logout→context(member:null) sequence. An actual backend cookie/revocation
test remains a separate obligation; the client still cannot infer anonymity from
the original401 or declare failed logout successful.

R2 is resolved: auth-request bookkeeping finishes before the following context
refresh, so a visibility return can supersede an interrupted context request.
The unchanged independent pause/return-during-post-login-context probe now passes.
I added one parameterized declaration, producing two cases: login followed by
logout and logout followed by login, with the first action's context read still
pending. In both, canceling the older read preserves the newer action, ignores
its late context, and publishes only the newly verified scope. Both pass.

## Executed results

| Run | Authorship | Cases | Result |
| --- | --- | --- | --- |
| Carried candidate07 suite | Maker/previous carried tests | 50 | 50 passed; finite TypeScript exit0 |
| Original independent probes | This reviewer;8 declarations, one expanded twice | 9 | 9 passed; finite TypeScript exit0 |
| Successor race probes | This reviewer;1 declaration expanded twice | 2 | 2 passed; finite TypeScript exit0 |

The original independent probe file is byte-identical to its refused06 run:
`672075f6362cc0bffdab4ed9a2a82240500ce2d503e3983a8434a5dd51d81776`.
The two prior failures were not removed, rewritten or relabeled. In this successor
I executed61 total cases;11 are reviewer-authored independent cases. That count
does not turn the carried50 into independent authored coverage.

All three runtime runs used cached Node22.23.2, Vitest4.1.10, explicit finite
includes, --configLoader runner, jsdom and stubbed fetch. There were no services,
app/DB imports, package installation or downloads. There is no whole-filesystem
immutability claim; the dependency symlink is not an enforcement boundary.
No peer report was read and no candidate source was edited.

## Exact scope and evidence

The approval binds REVIEW-INPUTS-v7.json's entire15-input set and the before/after
records under this review's candidate07 directory. The two changed production
source hashes are:

- memberReporting.ts: `0bf0b02540a63b574302b02fc13ada71f40090ed4865c227414aa567c8a71dae`
- MemberReport.tsx: `b24ddd18064b08a0823143a2bc2dc38d5555bfb31fa18e128cd536730c6b65dc`

Commands, exit codes and durations are recorded in candidate07/results.json.
Verbose logs are carried-tests.log, independent-tests.log and successor-tests.log.
source-hashes-before.json and source-hashes-after.json bind every named original
input and its executed reviewer copy. SuccessorRace.test.ts preserves the new
independent cases.

This is approval for bounded preparation only. I did not execute or type-qualify
the router tree, use a native browser/assistive technology, assess visual layout,
or exercise actual cookie/session/report receipt integration. The source manifest
mentions separate candidate06 router execution; I did not independently inspect
or adopt that evidence in this verdict. Current migration, full oracle, required
landing reviews, reserved enactment and real-use acceptance remain separate. Server
receipt identity and scope binding are not established by stubbed client tests.
No service-stopped ground-subject or quarantine-normalizer task was retried.

APPROVED FOR BOUNDED PREPARATION
