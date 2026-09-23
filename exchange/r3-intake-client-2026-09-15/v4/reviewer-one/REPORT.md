# Independent client v4 review

**APPROVED for this exact prospective whitespace correction and the bounded cumulative client behavior reviewed.** No material defect was found in the change. This does not approve complete Unicode compatibility, actual backend integration or reserved enactment. T0/off-cliff; reviewer-owned exchange artifacts only. I authored none of the three selected targets, and no prior review or refusal was edited.

The subject manifest is `094ac728a162c1b9a3250914a2cdc75bc7855fd187d93d1da860876313821d05`. Its three candidate hashes and parent hashes match. `whitespace-cure.patch` (`7fcebf550f7fe752e7e751c1c55b0b6a9a72bbd36513eb25a10eecb8b57aa5dc`) reconstructs both changed targets exactly against v3. ReportPage remains byte-identical, and the entire original 16-test file is an exact prefix of the 18-test successor.

| Target | SHA-256 |
|---|---|
| `ReportPage.tsx` | `a5063a45eadb49107079d9e17117f83038a178089b48824ce9d440bec94ee585` |
| `reportSubmission.ts` | `4ce3bae29a97273319b9a95783af33ba5659007da43022b07c60546d51e07767` |
| `ReportPage.test.tsx` | `164c305e19795887a54be10e9536aaaf8ec494b9eee123865a80fa2f675a95be` |

The supplied contract permits an exact empty string with an affirmative request. The helper now chooses that representation when creating a first frozen request from affirmative trim-empty text. It retains the editing string separately, preserves the original string when non-trim content exists, and does not recreate or renormalize an already prepared retry body. The existing length and nonaffirmative-empty checks run before preparation. No request identity, displayed text, receipt validation, timeout behavior, storage behavior or separate-intent rule changed.

## Actual independent execution

Final `run02` passes TypeScript and **21/21 methods: 18 ordinary plus 3 independently authored methods**. Node 22.23.2 and cached Vitest 4.1.10 were used with explicit `--configLoader runner`, reviewer-local copies/config/cache and stubbed fetch. Fourteen external bound inputs and eight reviewer inputs remained unchanged. The two-target patch reconstruction and original test-prefix comparison passed.

The three independent methods establish:

- Through a real ReportPage mount/unmount/remount in jsdom, an affirmative blank input freezes an empty request body while retaining its editing text. A fake-time timeout keeps the same object and ID; a deliberate retry sends the identical JSON body, and an older late response cannot replace the accepted retry. Both actual client timeout handles are cleared.
- A failed identity preparation does not freeze or send a blank body. Editing afterward to visible fictional text preserves the exact original string, including its surrounding whitespace. Once attempted, retry ignores further edits and reuses that body's bytes and identity.
- Nonaffirmative blank input and oversize affirmative input produce neither an identity nor a request; an exact empty affirmative input can then be submitted.

The ordinary 18 methods include the original 16 and the two new maker methods. The separately supplied maker baseline/candidate results are not additional independent executions. The earlier v3 reviewer probes were inherited review context, not rerun or included in the current 21 count.

## Preserved harness correction

Run01 passed TypeScript, all 18 ordinary methods and two independent methods. The remaining independent method passed its input, frozen-object, identity, retry and late-response assertions but failed a final **global** fake-timer-count assertion: one timer remained. Full input snapshots, the original probe and logs remain under `run01`.

The corrected probe records actual timeout handles instead of assuming every jsdom timer belongs to the client. Run02 measured scheduled delays `[30000, 0, 0, 30000]`, with both 30-second client handles explicitly cleared and a global count still equal to one. Thus the original assertion conflated the client timers with additional zero-delay harness activity. The corrected file retains every body/identity/late-response assertion and adds exact two-handle cleanup assertions. No candidate code was changed. Run02 is the final 21-pass execution; run01 is preserved as 20 passed/1 failed, not relabelled successful.

## Limits

This is the trim-empty affirmative cure. Broader invisible-only and Unicode predicate compatibility remains open, including the known Node Unicode 17 versus Python Unicode 15 difference. This approval does not establish that every string the client can send is accepted by the backend. No new shared Unicode policy or server validation rule is inferred.

No DB/server, actual HTTP persistence, provider, external network, native browser, layout, keyboard/AT or real-data journey was exercised. Fake time does not establish browser scheduling or server cancellation. The existing dependency symlink is not read-only enforcement, and the whole dependency tree was not hash-verified. Root's separate real HTTP whitespace case is outside this evidence.

No displayed copy changed. The existing prospective affirmative/help/consequence text remains subject to its reserved enactment; technical approval does not ratify it. Full R3, protected access, actual emergency response, reload/tab-close recovery and future campus/session scoping remain outside this review. The v3 technical approval and earlier refusal history remain separately bound evidence.

**Recorded stop:** this finite review is complete. No runtime remains active and no further execution is armed.
