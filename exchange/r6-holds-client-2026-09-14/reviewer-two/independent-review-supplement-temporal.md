# Controlling supplement — retained review state is not labelled in time

15 September 2026. Independent reviewer two; T0/off-cliff; same report-only scope.

**This supplement supersedes the bounded SAFE conclusion in `independent-review.md` for the unchanged candidate.** That first report remains byte-identical at SHA-256 `1d96c3b5630e22a1948078c553fce16f251c2e0447d70e3771b9922769119dac`; its verification remains `53fe49fcd8f290ee25211f4e64c47450a8e95a9c7a32c9c7e7f689ce9a56985d`. Its initial custom-parent focus failures and the actual-Shell scope correction remain valid. They are not the reason for this refusal.

Exact current subject is still own seven-file patch `f2d88e169cfafe6ecacbd2e871b32c1181c8ea4ad5bc1aa11f04730c588d5476`, cumulative 46-file patch `6d01d0cd8d2bba3063bec480e127427d43cd60e332faa98550123eee41e28d47`, source manifest `920179e9ac3b3e06a45e015c14c39957cb483668ee90514e689663eb2a6d707c`, Holds.tsx `3635bb8c96a2219ba76d0e48793621a3ee18f7d9f2ae4dd5c095d619dd5003aa`, and holdsReview.ts `a8c36f922ab3ae86ee6ee4982d9ca89a823c13fca117d0285b9a399b51999e4a`. All source, server, shared component, CSS, Q6 and D10 bindings in the first report remain unchanged. No candidate edit or service operation occurred.

## P2 — earlier review/proposal fields appear as current or resulting state in retained outcome records

Root raised the temporal-copy boundary after my first report was frozen. I independently checked the source and reproduced it in two focused DOM cases, rather than adopting a browser report or another reviewer's verdict.

`Holds.tsx:401–407` renders every retained pending/refused/uncertain/completed attempt with the same `ReviewFacts` used during preparation. Lines 230–270 contain labels such as `Current obligation status`, `Resulting obligation status`, `Current notice state`, `Current audience status`, `Current open tasks`, and `Recorded hold after this action`. There is no visible heading or scoped label in a retained record identifying these as state seen during the earlier review or its proposed effect.

The two independent cases prepare and finalize an audience discharge, then observe a fresh Holds read with that obligation absent:

1. The final response is 502, so the correct primary message is `The action result could not be verified. This attempt will not be repeated here.` The retained record nevertheless labels the old review fields `Current obligation status: unserved` and `Resulting obligation status: discharged`. The latter is only the proposed effect; no matching result has established it.
2. The final response is the exact valid 200 receipt, so the correct primary message is `The obligation discharge was recorded.` The same retained record still says `Current obligation status: unserved`, although the accepted receipt identifies the discharge and the next read no longer lists the obligation. The value is explicitly the earlier review's state, not a current query.

The absence of an obligation on the read is **not** used as proof of what happened to the unknown request. It only demonstrates that the current read and retained review coexist. The defect is that the retained fields are not located in time or separated from an actual result. Correct top-level pending/uncertain/success messaging does not supply that missing field context. The analogous notice/task fields are shared through the same renderer, including a future hold value labelled `Recorded hold after this action` even when no result is established.

`temporal-copy.test.tsx` confirms the exact two label/value pairs and one final request in each case, then requires some visible heading/field indication of reviewed/proposed context. **Both tests fail** on the frozen source; output preserves the complete tested label strings. The assertion deliberately accepts several ordinary forms of contextual wording rather than prescribing a new exact product sentence. These are jsdom/HTTP-fixture reproductions, not real browser or server evidence.

## Required cure and copy classification correction

The first report's neutral-field D10 classification established the intended category and value/producer binding, but overstated truthfulness of that presentation. Being a neutral label does not make a temporally misleading use acceptable. In retained records, distinguish the earlier reviewed state and proposed change from actual receipt fields. A concise reviewed-snapshot heading with unambiguous scoped labels is sufficient if the whole visible branch makes that distinction; do not add an outcome claim, infer success from a reread, alter the latch, or imply an independently authenticated historical snapshot.

This is a correction of **existing implementation truth and temporal attribution**, within the selected D10 routine boundary, not a new policy choice or a reason to widen the server contract. Exact successor wording still needs review for truth and classification. The four approval-consequence branches remain reserved exactly as the first report classifies them; this correction does not ratify those sentences. Their prospective wording should also remain visibly attached to the reviewed proposal when retained after failure/uncertainty.

The review should therefore not treat `Current…`, `Resulting…`, `Current open tasks`, or the recorded/proposed hold labels as truthfully admitted for every renderer context merely because their underlying fields are verified. My previous broader classification is corrected by this paragraph.

## Evidence and scope

- Original own suite: 7 passed / 3 custom-parent focus failures; unchanged evidence and supported-Shell correction preserved.
- Exact full Shell focus checks: 3 passed; supported recovery remains an integration dependency.
- Selected existing tests: 13 passed / 124 skipped; unchanged.
- New temporal attribution probes: **2 failed / 0 passed**, exit 1, Vitest duration 1.05s. No candidate modification or test expectation weakening.
- Strict TypeScript including both new probes: exit 0, zero diagnostics, `strict-ts-with-temporal-probes.txt`.

`verification-temporal.json` binds the new test source, captures, prior report and this supplement. A mistaken optional Node-version check used a nonexistent path and exited 127 without running; it supplied no evidence and changed no state. All actual test/typecheck commands used the named existing Node 22.23.2 binary.

The already known public401 generation-loop dependency, reserved enactment, full navigation/unknown-outcome reconciliation, historical proof, actual browser/server qualification, legacy R3 and terminal I1/I5 limits remain open. This is a bounded candidate refusal, not a formal oracle/door decision or a full platform verdict. No cure or landing is authorized by this report.

Recorded stop: preserve this refusal and the unchanged first report; return a versioned candidate for focused recheck after the temporal context is corrected.

NOT SAFE TO LAND
